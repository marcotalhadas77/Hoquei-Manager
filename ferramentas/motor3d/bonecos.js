// ===== Jogadores novos (Mixamo) · passo 5: público novo (adeptos) =====
// MXB (base64 dos FBX) vem antes deste código. Usa bin(), pose(), buildPlayerRB(), camAt(), frame(), TEAM, numTex(), nameTex(), CREST da prévia.
const MX={ok:false,spot:[-12.6,-5.2],gap:1.2,clock:performance.now(),P:[],rb:[]};
MX.fbx=b=>new THREE.FBXLoader().parse(bin(b),'');
MX.height=o=>{o.updateMatrixWorld(true);const bb=new THREE.Box3().setFromObject(o);return bb.max.y-bb.min.y;};
// o FBX não traz normais: calcula-as suaves (soma das faces à volta de cada ponto, juntando os pontos repetidos nas costuras)
MX.smooth=geo=>{const p=geo.attributes.position,n=p.count,ix=geo.index?geo.index.array:null,T=ix?ix.length:n;
 const key=new Int32Array(n),ids=new Map();let k=0;
 for(let i=0;i<n;i++){const s=Math.round(p.getX(i)*50)+'|'+Math.round(p.getY(i)*50)+'|'+Math.round(p.getZ(i)*50);let v=ids.get(s);if(v==null){v=k++;ids.set(s,v);}key[i]=v;}
 const acc=new Float32Array(k*3),A=new THREE.Vector3(),B=new THREE.Vector3(),C=new THREE.Vector3();
 for(let t=0;t<T;t+=3){const a=ix?ix[t]:t,b=ix?ix[t+1]:t+1,c=ix?ix[t+2]:t+2;A.fromBufferAttribute(p,a);B.fromBufferAttribute(p,b);C.fromBufferAttribute(p,c);
  C.sub(B);A.sub(B);C.cross(A);for(const v of [a,b,c]){const q=key[v]*3;acc[q]+=C.x;acc[q+1]+=C.y;acc[q+2]+=C.z;}}
 const out=new Float32Array(n*3);for(let i=0;i<n;i++){const q=key[i]*3;A.set(acc[q],acc[q+1],acc[q+2]).normalize();out[i*3]=A.x;out[i*3+1]=A.y;out[i*3+2]=A.z;}
 geo.setAttribute('normal',new THREE.BufferAttribute(out,3));};
MX.prep=g=>{g.traverse(o=>{if(o.isMesh){if(!o.geometry.attributes.normal)MX.smooth(o.geometry);const m=Array.isArray(o.material)?o.material[0]:o.material;
 o.userData.map=m.map;if(m.map){m.map.encoding=THREE.sRGBEncoding;m.map.anisotropy=8;}o.castShadow=o.receiveShadow=true;o.frustumCulled=false;}});return g;};

// --- equipamento: o modelo vem de branco; pinta só o que é branco/claro e pouco saturado, por zonas do corpo (em metros, boneco de pé) ---
// MXZ é partilhado por todos (afinar na consola): uY = [camisola desde, calções desde, meias até, meias desde]; uSl = manga a partir de |x|
const MXZ={uY:{value:new THREE.Vector4(.955,.62,.47,.27)},uSl:{value:.215},uWr:{value:.8},uDbg:{value:0},
 uNumR:{value:new THREE.Vector4(.12,1.10,1.33,0)},uNameR:{value:new THREE.Vector4(.15,1.345,1.41,0)},uCrestR:{value:new THREE.Vector4(.05,.14,1.30,1.39)}};
MX.kitMat=(map,p)=>{const t=TEAM[p.team],C=c=>({value:new THREE.Color(c)});
 const mode=t.shirt==='h'?1:t.shirt==='v'?2:3;
 const tx={num:T_(numTex(String(p.num),t.num,t.ns)),name:T_(nameTex(p.sur||'',t.num,t.ns))};
 const U={uA:C(t.a),uB:C(t.b),uSlv:C(t.slv||t.a),uSh:C(t.shorts),uSo:C(t.sock),uSo2:C(t.sock2),uMode:{value:mode},
  uNum:{value:tx.num},uName:{value:tx.name},uCrest:{value:p.team===1?CREST.fcp:p.team===0?CREST.scp:CREST.none}};
 const m=new THREE.MeshStandardMaterial({map,roughness:.72,metalness:0});m.userData.U=U;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,MXZ,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vB;').replace('#include <begin_vertex>','#include <begin_vertex>\nvB=position*.01;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vB;uniform sampler2D uNum,uName,uCrest;uniform vec3 uA,uB,uSlv,uSh,uSo,uSo2;uniform float uMode,uSl,uWr,uDbg;uniform vec4 uY,uNumR,uNameR,uCrestR;')
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 tx=diffuseColor.rgb;float mx=max(tx.r,max(tx.g,tx.b)),mn=min(tx.r,min(tx.g,tx.b));
    float lum=dot(tx,vec3(.2126,.7152,.0722)),sat=(mx-mn)/max(mx,.001);
    float wm=smoothstep(.06,.16,lum)*(1.-smoothstep(.35,.55,sat));
    float y=vB.y,ax=abs(vB.x);
    float zSh=step(uY.x,y)*step(y,1.62)*step(ax,.5),zPa=step(uY.y,y)*step(y,uY.x),zSo=step(uY.w,y)*step(y,uY.z);
    vec3 sh=uA;
    if(uMode>1.5&&uMode<2.5){float w=uSl/3.5;sh=mix(uA,uB,step(.5,fract((ax+w*.5)/(2.*w))));}// riscas verticais centradas: a última acaba onde começa a manga
    else if(uMode>.5&&uMode<1.5)sh=mix(uA,uB,step(.5,fract(vB.y*6.4+.25)));
    if(ax>uSl)sh=uSlv;
    if(vB.z<0.&&ax<uNumR.x&&y>uNumR.y&&y<uNumR.z){vec4 n=texture2D(uNum,vec2((uNumR.x-vB.x)/(2.*uNumR.x),(y-uNumR.y)/(uNumR.z-uNumR.y)));sh=mix(sh,n.rgb,n.a);}
    if(vB.z<0.&&ax<uNameR.x&&y>uNameR.y&&y<uNameR.z){vec4 n=texture2D(uName,vec2((uNameR.x-vB.x)/(2.*uNameR.x),(y-uNameR.y)/(uNameR.z-uNameR.y)));sh=mix(sh,n.rgb,n.a);}
    if(vB.z>.04&&vB.x>uCrestR.x&&vB.x<uCrestR.y&&y>uCrestR.z&&y<uCrestR.w){vec4 c=texture2D(uCrest,vec2((vB.x-uCrestR.x)/(uCrestR.y-uCrestR.x),(y-uCrestR.z)/(uCrestR.w-uCrestR.z)));sh=mix(sh,c.rgb,c.a);}
    vec3 so=mix(uSo,uSo2,step(.5,fract(y*11.)));
    vec3 kit=sh*zSh+uSh*zPa+so*zSo;float z=clamp(zSh+zPa+zSo,0.,1.);
    if(uDbg>.5)kit=zSh*(ax>uSl?vec3(1,1,0):vec3(1,0,0))+zPa*vec3(0,1,0)+zSo*vec3(0,0,1);
    float shd=pow(clamp(lum/uWr,0.,1.1),.75);
    diffuseColor.rgb=mix(tx,kit*shd,wm*z);`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.86,wm*z);');};
 m.customProgramCacheKey=()=>'mxkit';return m;};

// --- guarda-redes: camisola na cor de guarda-redes da equipa (GKC.a), calças pretas, caneleiras na cor, luvas pretas; capacete e patins ficam como vêm ---
// MXG.uG = [camisola desde, calças desde, caneleiras desde, luvas a partir de |x|]; uTop = camisola até (o capacete começa aí)
const MXG={uG:{value:new THREE.Vector4(.97,.76,.05,.58)},uTop:{value:1.53}};
MX.gkMat=(map,p)=>{const g=GKC[p.team],t=TEAM[p.team],C=c=>({value:new THREE.Color(c)});
 const tx={num:T_(numTex(String(p.num),'#111','#fff')),name:T_(nameTex(p.sur||'','#111','#fff'))};
 const U={uA:C(g.a),uPad:C(g.a),uSh:C(g.b),uGl:C(g.b),uNum:{value:tx.num},uName:{value:tx.name},uCrest:{value:p.team===1?CREST.fcp:p.team===0?CREST.scp:CREST.none}};
 const m=new THREE.MeshStandardMaterial({map,roughness:.72,metalness:0});m.userData.U=U;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,MXZ,MXG,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vB;').replace('#include <begin_vertex>','#include <begin_vertex>\nvB=position*.01;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vB;uniform sampler2D uNum,uName,uCrest;uniform vec3 uA,uPad,uSh,uGl;uniform float uWr,uDbg,uTop;uniform vec4 uG,uNumR,uNameR,uCrestR;')
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 tx=diffuseColor.rgb;float mx=max(tx.r,max(tx.g,tx.b)),mn=min(tx.r,min(tx.g,tx.b));
    float lum=dot(tx,vec3(.2126,.7152,.0722)),sat=(mx-mn)/max(mx,.001);
    float wm=smoothstep(.06,.16,lum)*(1.-smoothstep(.35,.55,sat));
    float y=vB.y,ax=abs(vB.x);
    float zGl=step(uG.w,ax)*step(1.,y),zSh=step(uG.x,y)*step(y,uTop)*(1.-zGl),zPa=step(uG.y,y)*step(y,uG.x),zPd=step(uG.z,y)*step(y,uG.y);
    vec3 sh=uA;
    if(vB.z<0.&&ax<uNumR.x&&y>uNumR.y&&y<uNumR.z){vec4 n=texture2D(uNum,vec2((uNumR.x-vB.x)/(2.*uNumR.x),(y-uNumR.y)/(uNumR.z-uNumR.y)));sh=mix(sh,n.rgb,n.a);}
    if(vB.z<0.&&ax<uNameR.x&&y>uNameR.y&&y<uNameR.z){vec4 n=texture2D(uName,vec2((uNameR.x-vB.x)/(2.*uNameR.x),(y-uNameR.y)/(uNameR.z-uNameR.y)));sh=mix(sh,n.rgb,n.a);}
    if(vB.z>.04&&vB.x>uCrestR.x&&vB.x<uCrestR.y&&y>uCrestR.z&&y<uCrestR.w){vec4 c=texture2D(uCrest,vec2((vB.x-uCrestR.x)/(uCrestR.y-uCrestR.x),(y-uCrestR.z)/(uCrestR.w-uCrestR.z)));sh=mix(sh,c.rgb,c.a);}
    vec3 kit=sh*zSh+uSh*zPa+uPad*zPd+uGl*zGl;float z=clamp(zSh+zPa+zPd+zGl,0.,1.);
    if(uDbg>.5)kit=zSh*vec3(1,0,0)+zPa*vec3(0,1,0)+zPd*vec3(0,0,1)+zGl*vec3(1,1,0);
    float shd=pow(clamp(lum/uWr,0.,1.1),.75);
    diffuseColor.rgb=mix(tx,kit*shd,wm*z);`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.8,wm*z);');};
 m.customProgramCacheKey=()=>'mxgk';return m;};

// --- passo 3: o jogador novo no lugar de cada jogador de campo; os movimentos são os da prévia (pose: patinar, passe, remate, condução, festejo) ---
// nomes dos ossos da prévia -> ossos do Mixamo (o FBXLoader tira os ':' dos nomes: mixamorig:Hips -> mixamorigHips)
MX.ALIAS=(()=>{const A={pelvis:'Hips',spine_01:'Spine',spine_02:'Spine1',spine_03:'Spine2',neck_01:'Neck',Head:'Head'};
 for(const [s,S] of [['l','Left'],['r','Right']])Object.assign(A,{['thigh_'+s]:S+'UpLeg',['calf_'+s]:S+'Leg',['foot_'+s]:S+'Foot',['ball_'+s]:S+'ToeBase',
  ['clavicle_'+s]:S+'Shoulder',['upperarm_'+s]:S+'Arm',['lowerarm_'+s]:S+'ForeArm',['hand_'+s]:S+'Hand',['middle_01_'+s]:S+'HandIndex1'});return A;})();
MX.bone=(R,n)=>R['mixamorig'+n]||R['mixamorig:'+n]||R['mixamorig_'+n]||R[n];
MX.swap=(p,base,mat)=>{const old=p.o;SC.remove(old.grp);
 const pl=THREE.SkeletonUtils.clone(base);
 pl.traverse(o=>{if(o.isMesh)o.material=(mat||MX.kitMat)(base.userData.map,p);});
 // os patins já vêm no modelo: o corpo desce os 7 cm que a prévia sobe para os patins dos jogadores atuais
 pl.scale.setScalar(.01*(p.h||1));pl.position.y=-.07;
 const grp=new THREE.Group();grp.add(pl);SC.add(grp);grp.updateMatrixWorld(true);
 const R={};pl.traverse(o=>{if(o.isBone){R[o.name]=o;o.userData.q0=o.quaternion.clone();o.userData.p0=o.position.clone();}});
 const B={...R};for(const k in MX.ALIAS){const b=MX.bone(R,MX.ALIAS[k]);if(!b)throw new Error('osso em falta: '+MX.ALIAS[k]);B[k]=b;}
 const ank=(wp(B.foot_l).y+wp(B.foot_r).y)/2;// tornozelo de pé, com o boneco no chão
 const bl=[];pl.traverse(o=>{if(o.isBone)bl.push(o);});
 // peso de cada osso nas animações de festejo/derrota: só a parte de cima do corpo (as pernas continuam a patinar)
 const wt=bl.map(o=>{const n=o.name.replace(/^mixamorig:?_?/,'');return n==='Spine'?.4:n==='Spine1'?.8:/^(Spine2|Neck|Head)/.test(n)||/(Shoulder|Arm|Hand)/.test(n)?1:0;});
 p.o={grp,root:pl,B,stick:old.stick,blob:old.blob,ank,mx:1,bl,wt,mixer:new THREE.AnimationMixer(pl),act:{},sq:bl.map(()=>new THREE.Quaternion()),sp:bl.map(()=>new THREE.Vector3())};
 MX.P.push(p);return p;};
// --- festejo e derrota com as animações do Mixamo (só tronco, braços e cabeça; o stick passa a ir na mão direita) ---
MX.CLIP={};MX.ANIM={p11:'rally',p7:'fist',p5:'victory',p3:'fist'};MX.OFF={p11:0,p7:.4,p5:.2,p3:1.9,s4:0,s6:1.1,s11:2.3,s8:3.2};
MX.plan=(p,t)=>{if(t<GOAL_T+.8)return null;const v=velOf(p,t),spd=Math.hypot(v[0],v[1]);
 if(p.gk){const t0=GOAL_T+(p.team===1?.6:1.1);const w=sm((t-t0)/.7);return w>0?(p.team===1?{c:'rally',tc:t-t0+.3,w}:{c:'defeat',tc:t-t0+1.5,w,once:1}):null;}
 if(p.cel){const t0=GOAL_T+1.2;const w=sm((t-t0)/.6)*sm((2.4-spd)/1.2);return w>0?{c:MX.ANIM[p.id]||'fist',tc:t-t0+(MX.OFF[p.id]||0),w}:null;}
 if(p.team===0){const t0=GOAL_T+.8;const w=sm((t-t0)/.9)*sm((2.6-spd)/1.2);return w>0?{c:'defeat',tc:t-t0+(MX.OFF[p.id]||0),w,once:1}:null;}
 return null;};
MX.after=(p,t)=>{const o=p.o,pl=o.root,hr=o.B.hand_r;const pn=MX.plan(p,t);
 if(!o.rel){pl.updateMatrixWorld(true);o.stick.updateMatrixWorld(true);o.rel=hr.matrixWorld.clone().invert().multiply(o.stick.matrixWorld);}
 if(!pn){if(o.cur){o.mixer.stopAllAction();o.cur=null;}return;}
 const bl=o.bl;for(let i=0;i<bl.length;i++){o.sq[i].copy(bl[i].quaternion);o.sp[i].copy(bl[i].position);}
 const ck=p.gk?pn.c+'_gk':pn.c,c=MX.CLIP[ck];let a=o.act[ck];if(!a)a=o.act[ck]=o.mixer.clipAction(c);
 if(o.cur!==ck){o.mixer.stopAllAction();a.play();o.cur=ck;}
 a.time=pn.once?Math.min(pn.tc,c.duration-.02):pn.tc%c.duration;o.mixer.update(0);
 for(let i=0;i<bl.length;i++){const k=o.wt[i]*pn.w,b=bl[i];if(k<1)b.quaternion.slerpQuaternions(o.sq[i],b.quaternion.clone(),k);b.position.copy(o.sp[i]);}
 pl.updateMatrixWorld(true);
 const M=hr.matrixWorld.clone().multiply(o.rel),P=new THREE.Vector3(),Q=new THREE.Quaternion(),S=new THREE.Vector3();M.decompose(P,Q,S);
 o.stick.position.lerp(P,pn.w);o.stick.quaternion.slerp(Q,pn.w);o.stick.updateMatrixWorld(true);};
MX.gkPose=(p,t)=>{const o=p.o,B=o.B,bl=o.bl,pl=o.root;const sv=saveAmt(p,t);
 for(let i=0;i<bl.length;i++){o.sq[i].copy(bl[i].quaternion);o.sp[i].copy(bl[i].position);}
 const c=MX.CLIP.kneelidle;let a=o.act.kneelidle;if(!a)a=o.act.kneelidle=o.mixer.clipAction(c);
 o.mixer.stopAllAction();a.play();a.time=(t+(p.team?0:1.7))%c.duration;o.mixer.update(0);o.cur=null;
 const H=B.pelvis;H.position.x=H.userData.p0.x;H.position.z=H.userData.p0.z;// sem andar: o jogo é que põe o guarda-redes no sítio
 const k=sm(sv*1.15);for(let i=0;i<bl.length;i++){const b=bl[i];b.quaternion.slerp(o.sq[i],k);b.position.lerp(o.sp[i],k);}
 pl.updateMatrixWorld(true);
 // braços outra vez pela postura da prévia: mão direita no stick, luva à espera ou a ir à bola
 const yaw=yawOf(p,t),F=new V3(Math.cos(yaw),0,Math.sin(yaw)),Rt=new V3(-F.z,0,F.x),U=new V3(0,1,0),base=wp(o.grp);
 const toW=v=>base.clone().add(Rt.clone().multiplyScalar(v[0])).add(F.clone().multiplyScalar(v[1])).add(new V3(0,v[2],0));
 const armTo=(sd,T,pole)=>{const L=sd>0?'l':'r';ik2(B['upperarm_'+L],B['lowerarm_'+L],B['hand_'+L],T,pole);};
 const st=o.stick,dir=new V3(0,1,0).applyQuaternion(st.quaternion),top=st.position.clone().add(dir.clone().multiplyScalar(st.userData.L));
 const hT=top.clone().sub(dir.clone().multiplyScalar(.06)),hL=top.clone().sub(dir.clone().multiplyScalar(.3));
 const act=actionOf(p,t);act.arms(armTo,toW,hT,hL,Rt,F);
 const h=B.hand_r;aim(h,B.middle_01_r,wp(h).add(F.clone().multiplyScalar(.6)).add(dir.clone().multiplyScalar(-.2)).add(Rt.clone().multiplyScalar(.3)));
 const b=ballRaw(t),look=new V3(b[0],b[1],b[2]).sub(wp(B.Head)),la=Math.atan2(look.dot(Rt),look.dot(F));
 bend(B.neck_01,U.clone(),-clamp(la,-1,1)*.45);bend(B.Head,U.clone(),-clamp(la,-1,1)*.35);};
pose=(prev=>function(p,t){prev(p,t);if(p.o&&p.o.mx&&MX.ok){if(p.gk)MX.gkPose(p,t);MX.after(p,t);}})(pose);
MX.init=async()=>{while(!window.READY)await new Promise(r=>setTimeout(r,60));
 try{
  const base=MX.prep(MX.fbx(MXB.jogador));base.scale.setScalar(.01);
  base.traverse(o=>{if(o.isMesh)base.userData.map=o.userData.map;});
  for(const k of ['fist','victory','rally','defeat']){const c=MX.fbx(MXB[k]).animations[0];c.tracks=c.tracks.filter(t=>t.name.endsWith('.quaternion'));MX.CLIP[k]=c;}
  for(const p of PL)if(!p.gk&&!p.ref)MX.swap(p,base);
  const gkb=MX.prep(MX.fbx(MXB.gk));gkb.scale.setScalar(.01);gkb.traverse(o=>{if(o.isMesh)gkb.userData.map=o.userData.map;});
  const gkn=new Set();gkb.traverse(o=>{if(o.isBone)gkn.add(o.name);});
  {const c=MX.fbx(MXB.kneelidle).animations[0];c.tracks=c.tracks.filter(t=>gkn.has(t.name.split('.')[0]));MX.CLIP.kneelidle=c;}
  for(const k of ['rally','defeat']){const c=MX.CLIP[k].clone();c.tracks=c.tracks.filter(t=>gkn.has(t.name.split('.')[0]));MX.CLIP[k+'_gk']=c;}
  for(const p of PL)if(p.gk)MX.swap(p,gkb,MX.gkMat);
  // posição do stick na mão direita: tirada da postura normal de jogo
  const oa=actionOf;actionOf=()=>({stick:{b:[.22,.5,.03],t:[-.05,.12,.93],bl:0}});// postura normal, com as duas mãos no stick
  for(const p of MX.P){pose(p,.5);const o=p.o;o.root.updateMatrixWorld(true);o.stick.updateMatrixWorld(true);o.rel=o.B.hand_r.matrixWorld.clone().invert().multiply(o.stick.matrixWorld);}
  actionOf=oa;
  MX.ok=true;
  if(!/publico=antigo/.test(location.search))await FANS.init();
  await P5.init();
 }catch(e){console.error(e);MX.err=String(e);}};
// câmara só para testes: segue um jogador de perto (window.FIXC='mxf', MX.fid = id do jogador)
MX.fid='p5';MX.fa=.6;MX.fd=3.2;
camAt=(prev=>function(k,t){
 if(k==='mxf'){const p=BYID[MX.fid],q=basePos(p,t),y=yawOf(p,t)+MX.fa;return {e:[q[0]+Math.cos(y)*MX.fd,1.45,q[1]+Math.sin(y)*MX.fd],c:[q[0],.8,q[1]],f:30};}
 return prev(k,t);})(camAt);

// ===================== passo 5: público novo (adeptos do utilizador, esqueleto Mixamo) =====================
// Perto da câmara: até FANS.N bonecos animados a sério (AnimationMixer), escolhidos de tempos a tempos entre os lugares que a câmara vê.
// O resto: cópias leves (InstancedMesh) dos mesmos 4 bonecos, já "cozinhados" sentados e de pé a festejar, simplificados e com a cor da textura nos vértices.
const FANS={noDepth:1,on:false,N:250,K:['a1','a2','a3','a4'],W:[.35,.3,.2,.15],SZ:[1,1,1,.83],seats:[],near:[],far:[],clips:[],cell:7,last:0,lastP:new THREE.Vector3(1e9,0,0)};
FANS.CL=['sit','sclap','sdis','sthumb','s2s','cheer','scheer','stclap'];
FANS.HOME=[['#1d3fa6',0,.42],['#e9e9e9',0,.18],['#14204a',0,.12],['#1d3fa6',2,.28]];
FANS.AWAY=[['#0b6b35',0,.42],['#e9e9e9',0,.18],['#0a4a26',0,.12],['#0b6b35',1,.28]];
FANS.OTH=['#1a1a1a','#2a2a30','#6b6f78','#1a2a55','#8a1c1c','#d8d8d8','#3a3a3a','#5a4632','#2f5a6a','#4a4a52'];
FANS.rs=1234;FANS.r=()=>(FANS.rs=(FANS.rs*16807)%2147483647)/2147483647;
FANS.pick=L=>{let u=FANS.r();for(const e of L){u-=e[2];if(u<=0)return e;}return L[L.length-1];};
// zonas do corpo (metros, boneco de pé em T): camisola/polo branco e calças
FANS.ZS=new THREE.Vector4(.86,1.56,.56,0);FANS.ZL=new THREE.Vector2(.1,.9);
FANS.wm=(r,g,b)=>{const mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=.2126*r+.7152*g+.0722*b,sat=(mx-mn)/Math.max(mx,.001);return sm((l-.06)/.1)*(1-sm((sat-.35)/.2));};
FANS.pix=im=>{const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');x.drawImage(im,0,0);return {w:c.width,h:c.height,d:x.getImageData(0,0,c.width,c.height).data};};
// material dos bonecos animados: pinta a camisola branca (lisa, às riscas ou às listas) e muda um pouco o tom das calças
FANS.nearMat=(map,bt,W,S)=>{const m=new THREE.MeshStandardMaterial({map,roughness:.8,metalness:0});
 const U={uBones:{value:bt},uBS:{value:new THREE.Vector2(W,S)}};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
    attribute vec4 skinIndex,skinWeight,aI;attribute vec3 aCol;uniform sampler2D uBones;uniform vec2 uBS;varying vec3 vB,vCol;varying vec2 vMT;
    mat4 fbB(float b){float y=(aI.x+.5)/uBS.y,x=b*4.;
     return mat4(texture2D(uBones,vec2((x+.5)/uBS.x,y)),texture2D(uBones,vec2((x+1.5)/uBS.x,y)),texture2D(uBones,vec2((x+2.5)/uBS.x,y)),texture2D(uBones,vec2((x+3.5)/uBS.x,y)));}`)
   .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
    mat4 sk=fbB(skinIndex.x)*skinWeight.x+fbB(skinIndex.y)*skinWeight.y+fbB(skinIndex.z)*skinWeight.z+fbB(skinIndex.w)*skinWeight.w;
    objectNormal=normalize(mat3(sk)*objectNormal);`)
   .replace('#include <begin_vertex>','#include <begin_vertex>\nvB=position*.01;transformed=(sk*vec4(position,1.)).xyz;vCol=aCol;vMT=aI.yz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vB,vCol;varying vec2 vMT;')
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 tx=diffuseColor.rgb;float mx=max(tx.r,max(tx.g,tx.b)),mn=min(tx.r,min(tx.g,tx.b));
    float lum=dot(tx,vec3(.2126,.7152,.0722)),sat=(mx-mn)/max(mx,.001);
    float wm=smoothstep(.06,.16,lum)*(1.-smoothstep(.35,.55,sat));
    float y=vB.y,ax=abs(vB.x),uMode=vMT.x;
    float zS=step(${FANS.ZS.x.toFixed(3)},y)*step(y,${FANS.ZS.y.toFixed(3)})*step(ax,${FANS.ZS.z.toFixed(3)}),zL=step(${FANS.ZL.x.toFixed(3)},y)*step(y,${FANS.ZL.y.toFixed(3)});
    vec3 sh=vCol;if(uMode>.5&&uMode<1.5)sh=mix(sh,vec3(.93),step(.5,fract(y*6.4+.25)));else if(uMode>1.5)sh=mix(sh,vec3(.93),step(.5,fract((ax+.03)/.06)));
    float shd=pow(clamp(lum/.8,0.,1.1),.75);
    diffuseColor.rgb=mix(tx,sh*shd,wm*zS);diffuseColor.rgb*=mix(vec3(1.),vec3(vMT.y),zL*(1.-wm*zS));`);};
 m.customProgramCacheKey=()=>'fannear';return m;};
// geometria com vértices partilhados (o modelo vem com 3 vértices por triângulo)
FANS.indexed=g0=>{const P=g0.attributes.position,n=P.count,map=new Map(),idx=[],keep=[];
 for(let i=0;i<n;i++){const k=[P.getX(i),P.getY(i),P.getZ(i),g0.attributes.uv.getX(i),g0.attributes.uv.getY(i),g0.attributes.normal.getX(i),g0.attributes.normal.getY(i)].map(x=>x.toFixed(3)).join(',');
  let j=map.get(k);if(j==null){j=keep.length;map.set(k,j);keep.push(i);}idx.push(j);}
 const g=new THREE.BufferGeometry();for(const a of ['position','normal','uv','skinIndex','skinWeight']){const A=g0.attributes[a],w=A.itemSize,o=new Float32Array(keep.length*w);
  keep.forEach((i,q)=>{for(let c=0;c<w;c++)o[q*w+c]=A.array[i*w+c];});g.setAttribute(a,new THREE.BufferAttribute(o,w));}
 g.setIndex(idx);return g;};
// animações sem deslocação: o osso Hips não anda em X/Z (o adepto fica no seu lugar)
FANS.fixClip=(c,bones)=>{c.tracks=c.tracks.filter(t=>bones.has(t.name.split('.')[0]));
 for(const t of c.tracks)if(/Hips\.position$/.test(t.name)){const v=t.values;for(let i=0;i<v.length;i+=3){v[i]=0;v[i+2]=0;}}return c;};
// "cozinha" o boneco numa postura (posições de cada vértice com a animação nesse instante)
FANS.bake=(base,clip,time)=>{const root=THREE.SkeletonUtils.clone(base);root.scale.setScalar(1);root.position.set(0,0,0);let m;root.traverse(o=>{if(o.isSkinnedMesh)m=o;});
 const mx=new THREE.AnimationMixer(root);const a=mx.clipAction(clip);a.play();a.time=time;mx.update(0);root.updateMatrixWorld(true);
 const P=m.geometry.attributes.position,out=new Float32Array(P.count*3),v=new THREE.Vector3();
 for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i);m.boneTransform(i,v);v.applyMatrix4(m.matrixWorld);out[i*3]=v.x;out[i*3+1]=v.y;out[i*3+2]=v.z;}return out;};
// cópia leve: junta os vértices em cubos de FANS.cell cm (no boneco em T), cor média da textura em cada um
FANS.light=(base,map,poses)=>{let m;base.traverse(o=>{if(o.isSkinnedMesh)m=o;});const G=m.geometry,P=G.attributes.position,UV=G.attributes.uv,n=P.count,c=FANS.cell;
 const px=FANS.pix(map.image),key=new Int32Array(n),ids=new Map();let k=0;
 for(let i=0;i<n;i++){const s=Math.floor(P.getX(i)/c)+'|'+Math.floor(P.getY(i)/c)+'|'+Math.floor(P.getZ(i)/c);let id=ids.get(s);if(id==null){id=k++;ids.set(s,id);}key[i]=id;}
 const cnt=new Float32Array(k),A=poses.map(()=>new Float32Array(k*3)),col=new Float32Array(k*3),wS=new Float32Array(k),wL=new Float32Array(k),bp=new Float32Array(k*3);
 const lin=x=>Math.pow(x/255,2.2);
 for(let i=0;i<n;i++){const q=key[i];cnt[q]++;poses.forEach((ps,j)=>{A[j][q*3]+=ps[i*3];A[j][q*3+1]+=ps[i*3+1];A[j][q*3+2]+=ps[i*3+2];});
  const X=Math.min(px.w-1,Math.max(0,Math.floor(UV.getX(i)*px.w))),Y=Math.min(px.h-1,Math.max(0,Math.floor((1-UV.getY(i))*px.h))),o=(Y*px.w+X)*4;
  const r=lin(px.d[o]),g=lin(px.d[o+1]),b=lin(px.d[o+2]);col[q*3]+=r;col[q*3+1]+=g;col[q*3+2]+=b;
  const y=P.getY(i)/100,ax=Math.abs(P.getX(i)/100),w=FANS.wm(r,g,b),zs=(y>=FANS.ZS.x&&y<=FANS.ZS.y&&ax<=FANS.ZS.z)?1:0,zl=(y>=FANS.ZL.x&&y<=FANS.ZL.y)?1:0;
  wS[q]+=w*zs;wL[q]+=zl*(1-w*zs);bp[q*3]+=P.getX(i)/100;bp[q*3+1]+=y;bp[q*3+2]+=P.getZ(i)/100;}
 for(let q=0;q<k;q++){const d=cnt[q];for(const a of [...A,col,bp]){a[q*3]/=d;a[q*3+1]/=d;a[q*3+2]/=d;}wS[q]/=d;wL[q]/=d;}
 const idx=[],seen=new Set();for(let t=0;t<n;t+=3){const a=key[t],b=key[t+1],d=key[t+2];if(a===b||b===d||a===d)continue;const s=[a,b,d].sort((x,y)=>x-y).join('|');if(seen.has(s))continue;seen.add(s);idx.push(a,b,d);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(A[0],3));g.setAttribute('aP2',new THREE.BufferAttribute(A[1],3));
 g.setAttribute('color',new THREE.BufferAttribute(col,3));const wl=new Float32Array(k*2);for(let q=0;q<k;q++){wl[q*2]=wS[q];wl[q*2+1]=wL[q];}g.setAttribute('aWL',new THREE.BufferAttribute(wl,2));g.setAttribute('aB',new THREE.BufferAttribute(bp,3));
 g.setIndex(idx);g.computeVertexNormals();return g;};
FANS.farMat=()=>{const m=new THREE.MeshLambertMaterial({vertexColors:true});
 m.onBeforeCompile=sh=>{sh.uniforms.uTime=CROWDU.uTime;sh.uniforms.uJump=CROWDU.uJump;
  sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 aP2,aB;attribute vec2 aWL;attribute vec4 aI;attribute float aHide;uniform float uTime,uJump;')
   .replace('#include <begin_vertex>',`#include <begin_vertex>
    float aRnd=aI.x,aSide=aI.y,ph=aRnd*6.2831,j=clamp(uJump*1.6-aRnd*.6,0.,1.)*step(.9,aSide);
    transformed=mix(position,aP2,j);transformed.y+=j*7.*max(0.,sin(uTime*7.+ph))+1.2*sin(uTime*(1.1+aRnd)+ph);transformed.x+=2.*sin(uTime*(.6+aRnd*.5)+ph*1.7);
    transformed*=1.-aHide;`)
   .replace('#include <color_vertex>',`#ifdef USE_INSTANCING_COLOR
    float aMode=aI.w,aTr=aI.z,aW=aWL.x,aL=aWL.y;vec3 sh=instanceColor;if(aMode>.5&&aMode<1.5)sh=mix(sh,vec3(.93),step(.5,fract(aB.y*6.4+.25)));else if(aMode>1.5)sh=mix(sh,vec3(.93),step(.5,fract((abs(aB.x)+.03)/.06)));
    float lum=dot(color,vec3(.2126,.7152,.0722));vColor=mix(color,sh*pow(clamp(lum/.8,0.,1.1),.75),aW);vColor*=mix(1.,aTr,aL);
    #else
    vColor=color;
    #endif`);};return m;};
FANS.init=async()=>{try{
 // público antigo: fica só com os suplentes dos bancos (os últimos 10); os lugares dos adeptos passam para os bonecos novos
 const old=SC.children.find(o=>o.isInstancedMesh&&o.geometry.attributes.aHome);if(!old)throw new Error('público antigo não encontrado');
 const NB=10,NO=old.count,G=old.geometry,M=new THREE.Matrix4(),home=G.attributes.aHome.array;
 const seatsRaw=[];for(let i=0;i<NO-NB;i++){old.getMatrixAt(i,M);seatsRaw.push({m:M.clone(),side:home[i]});}
 for(let j=0;j<NB;j++){const i=NO-NB+j;old.getMatrixAt(i,M);old.setMatrixAt(j,M);const c=new THREE.Color();old.getColorAt(i,c);old.setColorAt(j,c);
  for(const a of ['aSkin','aRnd','aHome']){const A=G.attributes[a],w=A.itemSize;for(let q=0;q<w;q++)A.array[j*w+q]=A.array[i*w+q];A.needsUpdate=true;}}
 old.count=NB;old.instanceMatrix.needsUpdate=true;if(old.instanceColor)old.instanceColor.needsUpdate=true;
 // grupos: cópias leves (fg) e bonecos animados (grp, só os que estão em uso; posições calculadas uma vez por imagem)
 FANS.fg=new THREE.Group();FANS.grp=new THREE.Group();SC.add(FANS.fg,FANS.grp);
 FANS.grp.updateMatrixWorld=function(){if(this.__f===FANS.fno)return;this.__f=FANS.fno;THREE.Object3D.prototype.updateMatrixWorld.call(this,true);};
 // o chão que reflete e a passagem da profundidade não desenham o público (só a imagem principal)
 const ref=SC.children.find(o=>o.isReflector);if(ref){const ob=ref.onBeforeRender;ref.onBeforeRender=function(...a){FANS.fg.visible=FANS.grp.visible=false;try{ob.apply(this,a);}finally{FANS.fg.visible=FANS.grp.visible=true;}};}
 if(FANS.noDepth&&PP.hide)PP.hide.push(FANS.fg,FANS.grp);
 // bonecos base e texturas
 const bases=FANS.K.map(k=>{const b=MX.prep(MX.fbx(MXB[k]));b.traverse(o=>{if(o.isMesh)b.userData.map=o.userData.map;});return b;});
 for(let i=0;i<200&&!bases.every(b=>b.userData.map&&b.userData.map.image&&b.userData.map.image.width);i++)await new Promise(r=>setTimeout(r,50));
 const src={};for(const k of FANS.CL)src[k]=MX.fbx(MXB[k]).animations[0];
 FANS.clips=bases.map(b=>{const bn=new Set();b.traverse(o=>{if(o.isBone)bn.add(o.name);});const C={};for(const k of FANS.CL)C[k]=FANS.fixClip(src[k].clone(),bn);return C;});
 // lugares: boneco, tamanho, cor da camisola, calças, quando reage ao golo
 const Ry=new THREE.Matrix4().makeRotationY(Math.PI),Tm=new THREE.Matrix4().makeTranslation(0,-.44,0);
 FANS.seats=seatsRaw.map((q,i)=>{let u=FANS.r(),v=0;while(v<3&&u>FANS.W[v]){u-=FANS.W[v];v++;}
  const side=q.side>.9?1:q.side<.05?0:.3;const pal=side===1?FANS.HOME:side===0?FANS.AWAY:(FANS.r()<.35?FANS.HOME:null);let col,mode=0;
  if(pal&&FANS.r()<.85){const e=FANS.pick(pal);col=e[0];mode=e[1];}else col=FANS.OTH[Math.floor(FANS.r()*FANS.OTH.length)];
  const size=FANS.SZ[v]*(.95+.1*FANS.r());const m=q.m.clone().multiply(Tm).multiply(Ry).multiply(new THREE.Matrix4().makeScale(.01*size,.01*size,.01*size));
  const c=new THREE.Vector3().setFromMatrixPosition(q.m);c.y+=.25;
  return {i,v,side,col:new THREE.Color(col).multiplyScalar(.85),mode,tr:.72+.5*FANS.r(),size,m,c,rnd:FANS.r(),d:.15+.7*FANS.r(),clap:FANS.r()<.3,cheer:['cheer','scheer','stclap','scheer'][Math.floor(FANS.r()*4)],rig:null,k:-1};});
 // cópias leves por boneco
 bases.forEach((b,v)=>{const C=FANS.clips[v];
  const sitP=FANS.bake(b,C.sit,0),upP=FANS.bake(b,C.scheer,1.1);
  const g=FANS.light(b,b.userData.map,[sitP,upP]);const L=FANS.seats.filter(s=>s.v===v);
  const IM=new THREE.InstancedMesh(g,FANS.farMat(),L.length);const ai=new Float32Array(L.length*4),hd=new Float32Array(L.length);
  L.forEach((s,k)=>{s.k=k;IM.setMatrixAt(k,s.m);IM.setColorAt(k,s.col);ai.set([s.rnd,s.side,s.tr,s.mode],k*4);});
  g.setAttribute('aI',new THREE.InstancedBufferAttribute(ai,4));g.setAttribute('aHide',new THREE.InstancedBufferAttribute(hd,1));
  IM.frustumCulled=false;IM.castShadow=false;IM.receiveShadow=false;FANS.fg.add(IM);FANS.far[v]=IM;FANS.tris=(FANS.tris||0)+g.index.count/3*L.length;});
 // bonecos animados: cada boneco tem FANS.S esqueletos verdadeiros (Mixamo, com AnimationMixer), cada um com a sua maneira e o seu tempo;
 // os adeptos perto da câmara usam um deles (vários adeptos podem partilhar o mesmo, longe uns dos outros) e são desenhados de uma só vez por boneco
 const SIDES=[[1,13],[0,7],[.3,4]];FANS.S=SIDES.reduce((a,x)=>a+x[1],0);
 bases.forEach((b,v)=>{let mesh;b.traverse(o=>{if(o.isSkinnedMesh)mesh=o;});const nb=mesh.skeleton.bones.length,W=nb*4,S=FANS.S;
  const bt=new THREE.DataTexture(new Float32Array(W*S*4),W,S,THREE.RGBAFormat,THREE.FloatType);bt.magFilter=bt.minFilter=THREE.NearestFilter;bt.generateMipmaps=false;bt.needsUpdate=true;
  const slots=[];for(const [side,n] of SIDES)for(let q=0;q<n;q++){const root=THREE.SkeletonUtils.clone(b);root.scale.setScalar(1);root.position.set(0,0,0);root.rotation.set(0,0,0);let sm_;root.traverse(o=>{if(o.isSkinnedMesh)sm_=o;});
   root.updateMatrixWorld(true);const L=new THREE.Matrix4().multiplyMatrices(sm_.matrixWorld,sm_.bindMatrixInverse);
   const Rb=sm_.skeleton.boneInverses.map(bi=>new THREE.Matrix4().multiplyMatrices(bi,sm_.bindMatrix));
   slots.push({si:slots.length,side,rnd:FANS.r(),d:.15+.7*FANS.r(),clap:FANS.r()<.3,cheer:['cheer','scheer','stclap','scheer'][Math.floor(FANS.r()*4)],root,bones:sm_.skeleton.bones,L,Rb,mixer:new THREE.AnimationMixer(root),act:{},used:false});}
  const cap=Math.min(FANS.N,FANS.seats.filter(s=>s.v===v).length);
  const g=FANS.indexed(mesh.geometry);g.setAttribute('aCol',new THREE.InstancedBufferAttribute(new Float32Array(cap*3),3));g.setAttribute('aI',new THREE.InstancedBufferAttribute(new Float32Array(cap*4),4));
  const IM=new THREE.InstancedMesh(g,FANS.nearMat(b.userData.map,bt,W,S),cap);IM.count=0;IM.frustumCulled=false;IM.castShadow=false;IM.receiveShadow=false;FANS.grp.add(IM);
  FANS.near[v]={IM,g,bt,W,S,slots,cap};
  for(const s of FANS.seats)if(s.v===v){const L2=slots.filter(x=>x.side===s.side);s.slot=L2[Math.floor(FANS.r()*L2.length)].si;}});
 FANS.on=true;}catch(e){console.error(e);FANS.err=String(e);}};
// que adeptos ficam animados: os FANS.N mais perto da câmara entre os que ela vê
FANS.FR=new THREE.Frustum();FANS.PM=new THREE.Matrix4();FANS.SP=new THREE.Sphere(new THREE.Vector3(),1);
FANS.assign=()=>{CAM.updateMatrixWorld();FANS.PM.multiplyMatrices(CAM.projectionMatrix,CAM.matrixWorldInverse);FANS.FR.setFromProjectionMatrix(FANS.PM);
 const cp=CAM.position,cand=[];for(const s of FANS.seats){FANS.SP.center.copy(s.c);if(FANS.FR.intersectsSphere(FANS.SP))cand.push([s.c.distanceToSquared(cp),s]);}
 cand.sort((a,b)=>a[0]-b[0]);const cap=FANS.near.map(x=>x.cap),want=[[],[],[],[]];let n=0;
 for(const [,s] of cand){if(n>=FANS.N)break;if(want[s.v].length<cap[s.v]){want[s.v].push(s);n++;}}
 for(const s of FANS.nearSet||[]){const h=FANS.far[s.v].geometry.attributes.aHide;h.array[s.k]=0;h.needsUpdate=true;}
 FANS.nearSet=[];
 FANS.near.forEach((N,v)=>{const W=want[v],aC=N.g.attributes.aCol,aI=N.g.attributes.aI;for(const sl of N.slots)sl.used=false;
  W.forEach((s,k)=>{N.IM.setMatrixAt(k,s.m);aC.setXYZ(k,s.col.r,s.col.g,s.col.b);aI.setXYZW(k,s.slot,s.mode,s.tr,0);N.slots[s.slot].used=true;
   const h=FANS.far[v].geometry.attributes.aHide;h.array[s.k]=1;h.needsUpdate=true;FANS.nearSet.push(s);});
  N.IM.count=W.length;N.IM.instanceMatrix.needsUpdate=true;aC.needsUpdate=true;aI.needsUpdate=true;});
 FANS.active=n;};
// o que cada adepto faz no instante t (sempre igual para o mesmo t): sentado, palmas, levantar-se e festejar o golo, voltar a sentar, desagrado
const win=(t,a,b,f)=>sm((t-a)/f)*(1-sm((t-b)/f));
FANS.state=(s,t,C)=>{const L=[],add=(c,tm,w)=>{if(w>.001)L.push([c,tm,w]);};const g=GOAL_T+s.d,o=s.rnd*20;
 const sit=(w)=>{const cl=s.clap?win(((t+o)%14),0,4.5,.4):0;add('sit',(t+o)%C.sit.duration,w*(1-cl));add('sclap',(t+o)%C.sclap.duration,w*cl);};
 if(s.side===1){const k=s.cheer;
  if(k==='cheer'){const U=1.3,e=g+U+4.2+s.rnd*2.2,D=1.7,du=C.s2s.duration;   // levanta-se (Stand To Sit ao contrário), festeja (Cheering), volta a sentar-se
   const wUp=win(t,g,g+U,.18),wCh=win(t,g+U-.1,e+.1,.2),wDn=win(t,e,e+D,.18),wS=1-Math.min(1,wUp+wCh+wDn);
   add('s2s',clamp(du*(1-(t-g)/U),0,du-.001),wUp);add('cheer',(t-g-U+o)%C.cheer.duration,wCh);add('s2s',clamp(du*(t-e)/D,0,du-.001),wDn);if(wS>0)sit(wS);}
  else if(k==='scheer'){const b=g+2.15,e=b+2+s.rnd*2.5,f=e+1.3;     // Standing Cheering já se levanta e senta: o meio fica mais tempo com o Cheering
   const w1=win(t,g,b,.15),wC=win(t,b,e,.15),w2=win(t,e,f,.15),wS=1-Math.min(1,w1+wC+w2);
   add('scheer',clamp(t-g,0,2.15),w1);add('cheer',(t-b+o)%C.cheer.duration,wC);add('scheer2',clamp(2.2+(t-e),2.2,C.scheer.duration-.001),w2);if(wS>0)sit(wS);}
  else{const rt=.78+.2*s.rnd,f=g+C.stclap.duration/rt;                // Standing Clap: levanta-se, aplaude de pé e senta-se (um pouco mais devagar)
   const w=win(t,g,f,.15);add('stclap',clamp((t-g)*rt,0,C.stclap.duration-.001),w);sit(1-w);}}
 else if(s.side===0){const a=g+.4,b=a+3.4+s.rnd*2.5;const w=win(t,a,b,.3);add('sdis',(t-a+o)%C.sdis.duration,w);sit(1-w);}
 else{const w=win(t,g+.3,g+3.5,.4),k=s.rnd<.5?'sclap':'sthumb';add(k,(t+o)%C[k].duration,w);sit(1-w);}
 let S=0;for(const q of L)S+=q[2];if(S>0)for(const q of L)q[2]/=S;return L;};
FANS.TM=new THREE.Matrix4();
FANS.animate=t=>{const T=FANS.TM;for(const N of FANS.near){if(!N.IM.count)continue;const C=FANS.clips[FANS.near.indexOf(N)],D=N.bt.image.data;
 for(const r of N.slots){if(!r.used)continue;const L=FANS.state(r,t,C);
  for(const k in r.act)r.act[k].setEffectiveWeight(0);
  const seen={};for(const [c0,tm,w] of L){const c=c0.replace(/2$/,''),key=c0==='s2s'&&seen.s2s?'s2s2':c0;let a=r.act[key];if(!a){a=r.act[key]=r.mixer.clipAction(key!==c?C[c].clone():C[c]);a.play();}
   seen[c0]=1;a.enabled=true;a.setEffectiveWeight(w);a.time=tm;}
  r.mixer.update(0);r.root.updateMatrixWorld(true);const o=r.si*N.W*4;
  for(let b=0;b<r.bones.length;b++){T.multiplyMatrices(r.L,r.bones[b].matrixWorld).multiply(r.Rb[b]);T.toArray(D,o+b*16);}}
 N.bt.needsUpdate=true;}};
frame=(prev=>function(t,cam){
 FANS.fno=(FANS.fno||0)+1;
 if(FANS.on){CAM.position.set(...cam.e);CAM.fov=cam.f;CAM.updateProjectionMatrix();CAM.lookAt(...cam.c);
  const now=performance.now();if(now-FANS.last>300||CAM.position.distanceTo(FANS.lastP)>.8){FANS.assign();FANS.last=now;FANS.lastP.copy(CAM.position);}
  FANS.animate(t);}
 prev(t,cam);})(frame);

// ===================== passo 5b: árbitros, treinadores e suplentes (modelos do utilizador, esqueleto Mixamo) =====================
const P5={ok:false,coach:[],subs:[]};
P5.ad=(a,b)=>Math.atan2(Math.sin(a-b),Math.cos(a-b));
// animação só com os ossos que o boneco tem; a anca não anda em X/Z (o jogo é que põe o boneco no sítio)
P5.clip=(k,bn)=>{const c=MX.fbx(MXB[k]).animations[0];c.tracks=c.tracks.filter(t=>bn.has(t.name.split('.')[0]));
 for(const t of c.tracks)if(/Hips\.position$/.test(t.name)){const v=t.values;for(let i=0;i<v.length;i+=3){v[i]=0;v[i+2]=0;}}return c;};
P5.base=k=>{const b=MX.prep(MX.fbx(MXB[k]));b.traverse(o=>{if(o.isMesh)b.userData.map=o.userData.map;});const bn=new Set();b.traverse(o=>{if(o.isBone)bn.add(o.name);});b.userData.bn=bn;return b;};
// material: tom de pele e cabelo (para os dois árbitros não serem iguais) e fato de treino nas cores do clube (treinadores)
P5.mat=(map,o)=>{const U={uSkin:{value:new THREE.Color(...(o.skin||[1,1,1]))},uHair:{value:new THREE.Vector4(...(o.hair||[0,0,0,0]))},
  uK1:{value:new THREE.Color(o.k1||'#ffffff')},uK2:{value:new THREE.Color(o.k2||'#ffffff')},uKit:{value:o.k1?1:0},uDbg:{value:0}};
 const m=new THREE.MeshStandardMaterial({map,roughness:.75,metalness:0});m.userData.U=U;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vB;').replace('#include <begin_vertex>','#include <begin_vertex>\nvB=position*.01;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vB;uniform vec3 uSkin,uK1,uK2;uniform vec4 uHair;uniform float uKit,uDbg;')
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 tx=diffuseColor.rgb;float mx=max(tx.r,max(tx.g,tx.b)),mn=min(tx.r,min(tx.g,tx.b));
    float lum=dot(tx,vec3(.2126,.7152,.0722)),sat=(mx-mn)/max(mx,.001);
    float skin=smoothstep(.2,.34,sat)*step(tx.b,tx.g)*step(tx.g,tx.r)*smoothstep(.03,.08,lum)*step(1.2,vB.y+step(.35,abs(vB.x)));
    diffuseColor.rgb*=mix(vec3(1.),uSkin,skin);
    float hair=uHair.w*step(1.6,vB.y)*(1.-skin)*(1.-smoothstep(.12,.3,lum));
    diffuseColor.rgb=mix(diffuseColor.rgb,uHair.rgb*(.35+lum*4.),hair);
    if(uKit>.5){float wm=smoothstep(.12,.25,lum)*(1.-smoothstep(.18,.35,sat))*step(.09,vB.y)*step(vB.y,1.52)*(1.-skin);
     float shd=pow(clamp(lum/.8,0.,1.1),.85);vec3 kc=vB.y>.97?uK1:uK2;diffuseColor.rgb=mix(diffuseColor.rgb,kc*shd*1.2,wm);
     if(uDbg>.5)diffuseColor.rgb=vec3(wm,skin,hair);}`);};
 m.customProgramCacheKey=()=>'p5mat';return m;};
P5.rig=(base,mat,scale)=>{const r=THREE.SkeletonUtils.clone(base);r.scale.setScalar(.01*scale);
 r.traverse(o=>{if(o.isMesh){o.material=mat;o.castShadow=true;o.receiveShadow=false;}});
 const R={};r.traverse(o=>{if(o.isBone)R[o.name]=o;});const grp=new THREE.Group();grp.add(r);SC.add(grp);
 return {grp,root:r,neck:MX.bone(R,'Neck'),head:MX.bone(R,'Head'),mixer:new THREE.AnimationMixer(r),act:{},C:{}};};
// mistura de animações (pesos somam 1)
P5.play=(o,L)=>{for(const k in o.act)o.act[k].setEffectiveWeight(0);let S=0;for(const q of L)S+=q[2];
 for(const [c,tm,w] of L){let a=o.act[c];if(!a){a=o.act[c]=o.mixer.clipAction(o.C[c]);a.play();}a.enabled=true;a.setEffectiveWeight(w/S);a.time=Math.max(0,Math.min(tm,o.C[c].duration-.001));}
 o.mixer.update(0);o.grp.updateMatrixWorld(true);};
// cabeça a seguir a bola (pescoço e cabeça), como nos guarda-redes
P5.look=(o,yaw,T,k)=>{if(k<=0)return;const F=new V3(Math.cos(yaw),0,Math.sin(yaw)),Rt=new V3(-F.z,0,F.x),U=new V3(0,1,0);
 const lk=new V3(T[0],T[1],T[2]).sub(wp(o.head)),la=clamp(Math.atan2(lk.dot(Rt),lk.dot(F)),-1.3,1.3);
 bend(o.neck,U.clone(),-la*.5*k);bend(o.head,U.clone(),-la*.4*k);};
P5.yaw=(o,want,t,rate)=>{const dt=t-(o.lt==null?t:o.lt);o.lt=t;if(o.yaw==null||Math.abs(dt)>.5)o.yaw=want;else o.yaw+=P5.ad(want,o.yaw)*Math.min(1,Math.abs(dt)*rate);return o.yaw;};
// ---- árbitros: andam a pé ao longo da tabela; de frente para onde andam, ou de costas se a bola ficar para trás; apontam para o centro no golo ----
// caminho próprio do árbitro: segue o ponto que a prévia lhe dá, mas a andar (no máximo P5.VMAX m/s, sem arranques bruscos)
P5.VMAX=2.1;P5.HZ=30;
P5.track=p=>{const N=Math.ceil((GOAL_T+40)*P5.HZ),dt=1/P5.HZ,X=new Float32Array(N),Z=new Float32Array(N),D=new Float32Array(N);
 let [x,z]=basePos(p,0),vx=0,vz=0,d=0;
 for(let i=0;i<N;i++){const t=i*dt,T=basePos(p,t);let ux=(T[0]-x)*1.6,uz=(T[1]-z)*1.6;const u=Math.hypot(ux,uz);if(u>P5.VMAX){ux*=P5.VMAX/u;uz*=P5.VMAX/u;}
  let ax=(ux-vx)/dt,az=(uz-vz)/dt;const a=Math.hypot(ax,az);if(a>2.5){ax*=2.5/a;az*=2.5/a;}vx+=ax*dt;vz+=az*dt;x+=vx*dt;z+=vz*dt;d+=Math.hypot(vx,vz)*dt;X[i]=x;Z[i]=z;D[i]=d;}
 return {X,Z,D,N};};
P5.at=(tr,t)=>{const f=clamp(t*P5.HZ,0,tr.N-1.001),i=Math.floor(f),u=f-i;return [tr.X[i]+(tr.X[i+1]-tr.X[i])*u,tr.Z[i]+(tr.Z[i+1]-tr.Z[i])*u,tr.D[i]+(tr.D[i+1]-tr.D[i])*u];};
P5.refPose=(p,t)=>{const o=p.o,C=o.C,q=P5.at(o.tr,t),q0=P5.at(o.tr,t-.05),q1=P5.at(o.tr,t+.05),v=[(q1[0]-q0[0])/.1,(q1[1]-q0[1])/.1],spd=Math.hypot(v[0],v[1]),b=ballRaw(t);
 o.grp.position.set(q[0],0,q[1]);if(o.blob)o.blob.position.set(q[0],.004,q[1]);
 const ab=Math.atan2(b[2]-q[1],b[0]-q[0]),av=Math.atan2(v[1],v[0]),back=spd>.3&&Math.cos(av-ab)<-.2;
 const pt=GOAL_T+(p.id==='r1'?.7:1.15),wP=win(t,pt,pt+C.rpoint.duration-.15,.3);
 let want=spd<.3?ab:back?av+Math.PI:av;if(wP>.01){const ac=Math.atan2(-q[1],-q[0]);want+=P5.ad(ac,want)*Math.min(1,wP*1.5);}
 const yaw=P5.yaw(o,want,t,4);o.grp.rotation.y=Math.PI/2-yaw;
 const dt=Math.abs(t-(o.lb==null?t:o.lb));o.lb=t;o.bk=(o.bk==null||dt>.5)?(back?1:0):o.bk+((back?1:0)-o.bk)*Math.min(1,dt*5);
 const wm=sm((spd-.12)/.5)*(1-wP),d=q[2],L=[];const add=(c,tm,w)=>{if(w>.002)L.push([c,tm,w]);};
 add('ridle',(t+o.off)%C.ridle.duration,(1-wm)*(1-wP));add('rwalk',(d/1.45%1)*C.rwalk.duration,wm*(1-o.bk));add('rback',(d/1.1%1)*C.rback.duration,wm*o.bk);add('rpoint',t-pt,wP);
 P5.play(o,L);P5.look(o,yaw,b,1-wP);};
// ---- treinadores: de pé à frente do banco; dão indicações, protestam, aplaudem o golo ou ficam desanimados ----
P5.coachPose=(o,t)=>{const C=o.C,b=ballRaw(t),L=[];const add=(c,tm,w)=>{if(w>.002)L.push([c,tm,w]);};
 const g=GOAL_T+.5;let wA,wG,gc,gt;
 if(o.team===1){wA=win(t,3.5,8,.5);wG=win(t,g,g+5,.35);gc='cclap';gt=(t-g)%C.cclap.duration;}
 else{wA=win(t,9,12.5,.5)+win(t,g+4.3,g+8.5,.5);wG=win(t,g+.1,g+4.3,.35);gc='cdis';gt=t-g-.1;}
 wA=Math.min(1,wA)*(1-wG);add('ctalk',(t+o.off)%C.ctalk.duration,(1-wA)*(1-wG));add('cargue',(t-3+o.off)%C.cargue.duration,wA);add(gc,gt,wG);
 const ab=Math.atan2(b[2]-o.z,b[0]-o.x),base=-Math.PI/2,want=base+clamp(P5.ad(ab,base),-.7,.7)*.6;
 const yaw=P5.yaw(o,want,t,2.5);o.grp.rotation.y=Math.PI/2-yaw;P5.play(o,L);P5.look(o,yaw,b,1-wG*.7);};
// ---- suplentes: sentados no banco; os da casa aplaudem o golo, os de fora ficam desagradados ----
P5.subPose=(o,t)=>{const C=o.C,L=[];const add=(c,tm,w)=>{if(w>.002)L.push([c,tm,w]);};const g=GOAL_T+.3+o.d;
 const w=o.team===1?win(t,g,g+5.5+o.d*2,.3):win(t,g+.3,g+4.5,.4),k=o.team===1?'sclap':'sdis';
 add('sit',(t+o.off)%C.sit.duration,1-w);add(k,(t-g+o.off)%C[k].duration,w);P5.play(o,L);};
P5.init=async()=>{try{
 // árbitros
 const rb=P5.base('ref');const rc={};for(const k of ['ridle','rwalk','rback','rpoint'])rc[k]=P5.clip(k,rb.userData.bn);
 for(const p of PL)if(p.ref){const old=p.o;SC.remove(old.grp);const two=p.id==='r2';
  const o=P5.rig(rb,P5.mat(rb.userData.map,two?{skin:[.84,.76,.68],hair:[.16,.1,.06,1]}:{}),p.h||1);
  o.C=rc;o.blob=old.blob;o.off=two?3.1:0;o.full=1;o.tr=P5.track(p);p.o=o;}
 // treinadores
 const cb=P5.base('coach');const cc={};for(const k of ['ctalk','cargue','cclap','cdis'])cc[k]=P5.clip(k,cb.userData.bn);
 for(const team of [1,0]){const T=TEAM[team],x=team===1?-3.3:3.3,z=11.55;
  const o=P5.rig(cb,P5.mat(cb.userData.map,{k1:T.a,k2:T.tr1||T.a,skin:team?[1,1,1]:[.92,.86,.8],hair:team?[0,0,0,0]:[.2,.15,.1,1]}),team?1:1.02);
  o.C=cc;o.team=team;o.x=x;o.z=z;o.off=team?0:4.7;o.grp.position.set(x,0,z);P5.coach.push(o);}
 // suplentes: o jogador de campo sentado no banco (os 10 lugares que o público antigo usava)
 const jb=MX.prep(MX.fbx(MXB.jogador));jb.traverse(o=>{if(o.isMesh)jb.userData.map=o.userData.map;});const jn=new Set();jb.traverse(o=>{if(o.isBone)jn.add(o.name);});
 const sc={};for(const k of ['sit','sclap','sdis'])sc[k]=P5.clip(k,jn);
 const NUM={1:[2,6,9,13,20],0:[3,7,10,14,22]};
 for(const sd of [-1,1])for(let k=0;k<5;k++){const team=sd<0?1:0,x=sd*6.5-2.2+k*1.1;
  const r=THREE.SkeletonUtils.clone(jb);r.scale.setScalar(.01*(.97+.06*((k*7+sd+3)%5)/4));r.rotation.y=Math.PI;r.position.y=P5.SUBY;
  r.traverse(o=>{if(o.isMesh){o.material=MX.kitMat(jb.userData.map,{team,num:NUM[team][k],sur:''});o.castShadow=true;}});
  const grp=new THREE.Group();grp.add(r);grp.position.set(x,.45-.44,12.62);SC.add(grp);
  P5.subs.push({grp,root:r,mixer:new THREE.AnimationMixer(r),act:{},C:sc,team,off:k*1.7+(sd>0?.9:0),d:((k*3+1)%5)*.15});}
 const old=SC.children.find(o=>o.isInstancedMesh&&o.geometry.attributes.aHome);if(old)old.visible=false;
 P5.goals();
 P5.ok=true;}catch(e){console.error(e);P5.err=String(e);}};
P5.SUBY=.07;
// ---- balizas novas (instruções do utilizador): arco da frente em tubo vermelho 1,70 × 1,05 m, base em tubo branco com as costas em semicírculo (0,92 m),
// rede branca transparente com buracos, que abana quando a bola entra ----
P5.G={W:.85,H:1.05,D:.92,nu:56,nv:16};
P5.goals=()=>{const {W,H,D,nu,nv}=P5.G;
 // tirar as balizas antigas (grupos a ±17,3 m com tubos)
 for(const g of SC.children.slice())if(g.isGroup&&Math.abs(Math.abs(g.position.x)-17.3)<.01&&g.children.some(c=>c.geometry&&c.geometry.type==='CylinderGeometry'))SC.remove(g);
 const red=std({color:'#d8301a',roughness:.35,metalness:.25}),white=std({color:'#f2f2f2',roughness:.45,metalness:.1});
 const nc=document.createElement('canvas');nc.width=nc.height=128;{const x=nc.getContext('2d');x.strokeStyle='rgba(246,246,246,1)';x.lineWidth=17;x.beginPath();for(const q of [0,128]){x.moveTo(q,0);x.lineTo(q,128);x.moveTo(0,q);x.lineTo(128,q);}x.stroke();}
 const nt=T(nc,true);
 P5.nets=[];
 for(const s of [-1,1]){const g=new THREE.Group();g.position.x=s*(20-2.7);
  const tube=(pts,r,m,closed)=>{const c=new THREE.CatmullRomCurve3(pts.map(q=>new V3(...q)),closed,'catmullrom',0);const ms=new THREE.Mesh(new THREE.TubeGeometry(c,pts.length*8,r,12,false),m);ms.castShadow=true;g.add(ms);return ms;};
  // arco da frente (postes e barra) com cantos arredondados
  const R=.06,fr=[[0,0,-W],[0,H-R,-W],[0,H-R*.3,-W+R*.3],[0,H,-W+R],[0,H,W-R],[0,H-R*.3,W-R*.3],[0,H-R,W],[0,0,W]];
  tube(fr,.04,red);
  // base no chão: semicírculo para trás
  const base=[];for(let i=0;i<=24;i++){const th=-Math.PI/2+Math.PI*i/24;base.push([s*D*Math.cos(th),.025,W*Math.sin(th)]);}tube(base,.024,white);
  // rede: liga o arco da frente à base, um pouco cheia (como uma rede de verdade)
  const Lf=2*H+2*W-0.0,F=u=>{let d=u*Lf;if(d<H)return [0,d,-W];d-=H;if(d<2*W)return [0,H,-W+d];d-=2*W;return [0,H-d,W];};
  const Bc=u=>{const th=-Math.PI/2+Math.PI*u;return [s*D*Math.cos(th),.02,W*Math.sin(th)];};
  const P=new Float32Array((nu+1)*(nv+1)*3),UV=new Float32Array((nu+1)*(nv+1)*2),idx=[];
  for(let i=0;i<=nu;i++){const u=i/nu,f=F(u),b=Bc(u);for(let j=0;j<=nv;j++){const v=j/nv,k=i*(nv+1)+j,bul=Math.sin(Math.PI*v)*.07*Math.sin(Math.PI*u);
   const x=f[0]+(b[0]-f[0])*v,y=f[1]+(b[1]-f[1])*v,z=f[2]+(b[2]-f[2])*v;const ln=Math.hypot(x*s,z)||1;
   P[k*3]=x+s*bul*Math.abs(x*s)/ln*1.2+s*bul*.3;P[k*3+1]=y+bul*.2;P[k*3+2]=z+bul*z/ln;UV[k*2]=u*Lf*11;UV[k*2+1]=v*1.25*11;}}
  for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const a=i*(nv+1)+j,b=a+nv+1;idx.push(a,b,a+1,b,b+1,a+1);}
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(P,3));geo.setAttribute('uv',new THREE.BufferAttribute(UV,2));geo.setIndex(idx);geo.computeVertexNormals();
  const net=new THREE.Mesh(geo,std({map:nt,transparent:true,side:THREE.DoubleSide,roughness:.85,depthWrite:false,envMapIntensity:.6}));net.renderOrder=2;g.add(net);
  SC.add(g);P5.nets.push({s,g,geo,rest:P.slice(),cx:g.position.x});}
 // a bola entra: momento em que vai mais fundo na baliza e ponto onde bate na rede
 let th=GOAL_T,best=-1;for(let t=GOAL_T-.2;t<GOAL_T+1.2;t+=.01){const b=ballRaw(t),d=Math.abs(b[0])-17.3;if(d>best){best=d;th=t;}}
 const hb=ballRaw(th);P5.hit={t:th,net:P5.nets.find(n=>Math.sign(hb[0])===n.s),p:[hb[0]-Math.sign(hb[0])*17.3,hb[1],hb[2]]};};
// rede a abanar: empurrada para fora à volta do ponto onde a bola bate, depois oscila e acalma; o resto da rede treme um pouco
P5.netTick=t=>{const H=P5.hit;if(!H||!H.net)return;const n=H.net,dt=t-H.t,on=dt>-.15&&dt<3.2;
 if(!on){if(n.dirty){n.geo.attributes.position.array.set(n.rest);n.geo.attributes.position.needsUpdate=true;n.dirty=false;}return;}
 const P=n.geo.attributes.position.array,R=n.rest,s=n.s,[hx,hy,hz]=H.p;
 const push=dt<0?sm((dt+.15)/.15):1,amp=dt<0?push*.09:.09*Math.exp(-dt*2.6)*(.55+.45*Math.cos(dt*17)),wob=dt<0?0:.018*Math.exp(-dt*2)*Math.sin(dt*23);
 for(let k=0;k<R.length;k+=3){const x=R[k],y=R[k+1],z=R[k+2],d2=(x-hx)**2+(y-hy)**2+(z-hz)**2,g=Math.exp(-d2/.09),fix=Math.min(1,Math.abs(x)*4)*Math.min(1,y*6+.15);
  const ln=Math.hypot(x*s,z)||1,ox=s*Math.abs(x)/ln*.8+s*.4,oz=z/ln;const a=(amp*g+wob*Math.sin(z*7+y*5))*fix;
  P[k]=x+ox*a;P[k+1]=y+a*.15;P[k+2]=z+oz*a;}
 n.geo.attributes.position.needsUpdate=true;n.dirty=true;};
frame=(prev=>function(t,cam){if(P5.ok)P5.netTick(t);prev(t,cam);})(frame);

pose=(prev=>function(p,t){if(p.o&&p.o.full){if(P5.ok)P5.refPose(p,t);return;}prev(p,t);})(pose);
frame=(prev=>function(t,cam){if(P5.ok){for(const o of P5.coach)P5.coachPose(o,t);for(const o of P5.subs)P5.subPose(o,t);}prev(t,cam);})(frame);
// --- passo 6: ficheiro mais leve — animações num formato compacto (MXA) e jogadores antigos fora ---
const MX6={};
MX6.inflate=async b64=>new Uint8Array(await new Response(new Blob([bin(b64)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
MX6.unpack=async()=>{for(const k in MXA){const P=MXA[k],raw=await MX6.inflate(P.d),u=new Uint16Array(raw.buffer,raw.byteOffset,raw.byteLength>>1);
  const T=P.m.t.map(a=>Array.isArray(a)?Float32Array.from(a):Float32Array.from({length:a.n},(_,i)=>a.a+i*a.d));let o=0;const tracks=[];
  for(const [name,ti,mode,A,B] of P.m.k){const q=/\.quaternion$/.test(name),C=q?4:3,times=T[ti],K=times.length,v=new Float32Array(K*C);
   if(mode===0){for(let k=0;k<K;k++)for(let c=0;c<C;c++)v[k*C+c]=A[c];}
   else{for(let c=0;c<C;c++){let acc=0;for(let k=0;k<K;k++){acc=(acc+u[o+c*K+k])&0xffff;v[k*C+c]=A[c]+acc/65535*B[c];}}o+=K*C;}
   if(q)for(let k=0;k<K;k++){const i=k*4,l=Math.hypot(v[i],v[i+1],v[i+2],v[i+3])||1;v[i]/=l;v[i+1]/=l;v[i+2]/=l;v[i+3]/=l;}
   tracks.push(q?new THREE.QuaternionKeyframeTrack(name,times,v):new THREE.VectorKeyframeTrack(name,times,v));}
  MXB[k]={clip:new THREE.AnimationClip(P.m.n||k,P.m.d,tracks)};}};
MX.fbx=(f=>b=>b&&b.clip?{animations:[b.clip.clone()]}:f(b))(MX.fbx);
// copiar um boneco: o three.js copia o userData por texto e com a textura lá dentro fazia uma imagem PNG de cada vez (1,5 s por boneco do público)
{const f=THREE.SkeletonUtils.clone;THREE.SkeletonUtils.clone=src=>{const sv=[];src.traverse(o=>{const u=o.userData;if(u&&u.map&&u.map.isTexture){sv.push([u,u.map]);delete u.map;}});
 try{return f(src);}finally{for(const [u,m] of sv)u.map=m;}};}
// enquanto os bonecos novos não estão prontos não se desenha nada (os antigos já não vêm no ficheiro)
pose=(prev=>function(p,t){if(p.o&&p.o.lite)return;prev(p,t);})(pose);
MX.init=(f=>async()=>{try{await MX6.unpack();}catch(e){console.error('animações',e);}
 try{return await f();}finally{if(window.MXDONE_R)window.MXDONE_R();}})(MX.init);

MX.init();

