// ===================== pavilhão novo (prévia do utilizador feita noutro PC): bancadas baixas, cadeiras nas cores da casa, paredes e cantos =====================
// A pista (piso, linhas, tabelas, chão azul à volta, bancos, mesa, balizas) fica igual; muda tudo o que está à volta.
const PAV={STEP_D:.85,STEP_H:.42,BASE:1.2,FRONT:13.25,ENDF:23,GAP:2.4,
 occ:(()=>{const q=new URLSearchParams(location.search).get('lotacao');return q!=null&&q!==''?Math.max(0,Math.min(100,+q))/100:.92;})(),
 home:{c1:'#1d4fa6',c2:'#ffffff',ini:'FCP'},away:{c1:'#0b7a3f',c2:'#ffffff',ini:'SCP'},CEIL:[],noRef:[]};
// luz B (17/12/2026): multiplica a luz antiga; spot = projetores por cima da pista, brancos (os amarelados punham o chão cor de laranja)
PAV.LUZ={exp:.9,hemi:.25,sun:.35,fill:.25,spot:3.2,env:.3,ang:.5,pen:.85,spotCol:'#fbfbff'};
// emblema do centro da pista (17/12/2026, pedido do utilizador «sempre dentro do círculo, para não perder qualidade»): a parte que se vê do
// emblema (sem o transparente à volta) fica dentro de um círculo de raio PAV.CR metros (o círculo central do hóquei tem 3 m); box = o tamanho
// máximo que o pavilhão já usava (nunca fica maior do que era). Os emblemas do jogo têm ≈150 pontos: maiores ficavam esborratados.
PAV.CR=2.6;PAV.cfitM=new WeakMap();
PAV.cfit=(g,im,cx,cy,R,box,al)=>{if(!im)return;const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;
 let m=PAV.cfitM.get(im);
 if(!m){const n=Math.min(1,256/Math.max(w,h)),cw=Math.max(1,Math.round(w*n)),ch=Math.max(1,Math.round(h*n)),cv=document.createElement('canvas');cv.width=cw;cv.height=ch;
  const q=cv.getContext('2d');q.drawImage(im,0,0,cw,ch);let d=null;try{d=q.getImageData(0,0,cw,ch).data;}catch(e){}
  let x0=cw,y0=ch,x1=-1,y1=-1;if(d)for(let y=0;y<ch;y++)for(let x=0;x<cw;x++)if(d[(y*cw+x)*4+3]>40){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
  if(x1<0){x0=0;y0=0;x1=cw-1;y1=ch-1;d=null;}
  const bx=(x0+x1+1)/2,by=(y0+y1+1)/2;let r=0;
  if(d){for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)if(d[(y*cw+x)*4+3]>40){const dx=Math.max(Math.abs(x-bx),Math.abs(x+1-bx)),dy=Math.max(Math.abs(y-by),Math.abs(y+1-by)),rr=dx*dx+dy*dy;if(rr>r)r=rr;}r=Math.sqrt(r);}
  else r=Math.hypot(x1-x0+1,y1-y0+1)/2;
  m={bx:bx/n,by:by/n,r:r/n};PAV.cfitM.set(im,m);}
 let k=R/m.r;if(box)k=Math.min(k,box/Math.max(w,h));
 g.save();if(al!=null)g.globalAlpha=al;g.imageSmoothingQuality='high';g.drawImage(im,cx-m.bx*k,cy-m.by*k,w*k,h*k);g.restore();};
// ---------- um pavilhão para cada clube: o tamanho vem dos lugares do pavilhão na base do jogo ----------
// todos os clubes do jogo (pav0.js); escolhe-se na lista «Clube da casa» (?clube=…); sem lugares na base, uma estimativa pela divisão
PAV.CLUBS=PAVD.clubs;
PAV.club=(()=>{const q=new URLSearchParams(location.search).get('clube');return PAVD.clubs.find(c=>c.n===q)||PAVD.clubs.find(c=>c.n==='FC Porto');})();
PAV.capEst=!PAV.club.cap;
PAV.CAP=PAV.club.cap||(PAV.club.par!=null?300:PAV.club.div===1?1000:PAV.club.div===2?500:300);
PAV.pavName=PAV.club.pv||(PAV.club.city?'Pavilhão de '+PAV.club.city:'Pavilhão do '+PAV.club.n);
// A: até 600 lugares, uma só bancada do lado de lá · B: até 1 500, bancadas nos dois lados compridos · C: até 3 000, a toda a volta · D: mais, com anel de cima
PAV.TYPE=PAV.CAP<=600?'A':PAV.CAP<=1500?'B':PAV.CAP<=3000?'C':'D';
PAV.TYPES={A:'Pavilhão pequeno',B:'Pavilhão médio',C:'Pavilhão grande',D:'Arena'};
// lados: S = lado de cá (bancos), N = lado de lá (iniciais do clube nas cadeiras), E = topo direito (visitantes), Wt = topo esquerdo (claque da casa)
PAV.SIDE0={S:{id:'S',out:[0,0,1],tan:[1,0,0],rot:0},N:{id:'N',out:[0,0,-1],tan:[1,0,0],rot:Math.PI},
 E:{id:'E',out:[1,0,0],tan:[0,0,1],rot:Math.PI/2},Wt:{id:'Wt',out:[-1,0,0],tan:[0,0,1],rot:-Math.PI/2}};
PAV.post=[];
// t2 = 1.ª fila do anel de cima (só na arena): fica atrás do corredor da bancada de baixo e mais alta (jump)
PAV.up=(s,i)=>s.t2!=null&&i>=s.t2;
PAV.dRow=(s,i)=>s.front+.3+i*PAV.STEP_D+PAV.STEP_D/2+(PAV.up(s,i)?PAV.GAP:0);
PAV.yRow=(i,s)=>PAV.BASE+i*PAV.STEP_H+(s&&PAV.up(s,i)?s.jump:0);
PAV.low=s=>s.t2!=null?s.t2:s.rows;
// no anel de cima as filas dos lados compridos vão até aos cantos e as dos topos param antes delas
PAV.spanAt=(s,i)=>{if(!(s.ring||PAV.up(s,i)))return s.span;const o=s.other,j=PAV.up(s,i)?i-s.t2+o.t2:i;return s.id==='S'||s.id==='N'?PAV.dRow(o,j)+PAV.STEP_D/2:PAV.dRow(o,j)-PAV.STEP_D/2;};
PAV.seatAs=(s,i)=>{const sp=PAV.spanAt(s,i),ai=PAV.up(s,i)?s.aisles2:s.aisles,L=[];
 for(let a=-sp+.25;a<=sp-.24;a+=.5){if(ai.some(x=>Math.abs(a-x)<.55))continue;L.push(a);}return L;};
PAV.count=sides=>{let n=0;for(const s of sides)for(let i=0;i<s.rows;i++)n+=PAV.seatAs(s,i).length;return n;};
PAV.wallD=s=>PAV.dRow(s,s.rows-1)+PAV.STEP_D/2+2.4;
PAV.layout=()=>{const cap=PAV.CAP,T=PAV.TYPE,mk=(id,o)=>Object.assign({},PAV.SIDE0[id],o);
 const lng=(id,rows,span)=>mk(id,{front:PAV.FRONT,rows,span,aisles:span>12?[-7,7]:[0]}),end=(id,rows)=>mk(id,{front:PAV.ENDF,rows,span:11.5,aisles:[0]});
 // acerta o comprimento das bancadas compridas para ficar o mais perto possível dos lugares do clube
 const fit=(sides,lo)=>{let best=null;for(let sp=lo;sp<=21.001;sp+=.25){for(const s of sides)if(s.front===PAV.FRONT)s.span=sp,s.aisles=sp>12?[-7,7]:[0];
   const d=Math.abs(PAV.count(sides)-cap);if(!best||d<best[0])best=[d,sp];}
  for(const s of sides)if(s.front===PAV.FRONT)s.span=best[1],s.aisles=best[1]>12?[-7,7]:[0];return sides;};
 let S;
 if(T==='A'){const r=Math.max(2,Math.min(10,Math.ceil(cap/80)));S=fit([lng('N',r,21)],6);}
 else if(T==='B'){const r=Math.max(3,Math.min(14,Math.ceil(cap/160)));S=fit([lng('S',r,21),lng('N',r,21)],10);}
 else if(T==='C'){let best=null;for(let r=4;r<=14;r++){const t=[lng('S',r,21),lng('N',r,21),end('E',Math.max(3,Math.round(r*.72))),end('Wt',Math.max(3,Math.round(r*.72)))],d=Math.abs(PAV.count(t)-cap);if(!best||d<best[0])best=[d,t];}S=fit(best[1],16);}
 else{// arena: bancada de baixo em anel (12 filas a toda a volta, cantos cheios) e um anel de cima por trás do corredor
  const RL=12,yU0=PAV.yRow(RL-1)+2.0;let best=null;
  for(let ru=1;ru<=24;ru++){const s=lng('S',RL+ru,21),n=lng('N',RL+ru,21),e=end('E',RL+ru),w=end('Wt',RL+ru);
   for(const x of [s,n])Object.assign(x,{t2:RL,ring:1,other:e,aisles:[-14,-7,0,7,14],aisles2:[-21,-14,-7,0,7,14,21]});
   for(const x of [e,w])Object.assign(x,{t2:RL,ring:1,other:s,aisles:[-6,0,6],aisles2:[-16,-8,0,8,16]});
   for(const x of [s,n,e,w])x.jump=yU0-(PAV.BASE+x.t2*PAV.STEP_H);
   const t=[s,n,e,w],d=Math.abs(PAV.count(t)-cap);if(!best||d<best[0])best=[d,t];}
  S=best[1];}
 PAV.SIDES=S;PAV.has=id=>S.some(s=>s.id===id);PAV.side=id=>S.find(s=>s.id===id);
 // paredes: atrás das bancadas; sem bancada, perto da pista (do lado dos bancos fica um corredor)
 PAV.WD={N:PAV.has('N')?PAV.wallD(PAV.side('N')):18.5,S:PAV.has('S')?PAV.wallD(PAV.side('S')):18.5,E:PAV.has('E')?PAV.wallD(PAV.side('E')):25.5,W:PAV.has('Wt')?PAV.wallD(PAV.side('Wt')):25.5};
 // teto: mais baixo nos pavilhões pequenos; na arena fica acima da última fila
 const top=Math.max(...S.map(s=>PAV.yRow(s.rows-1,s)));
 PAV.RF={c:T==='A'?8.6:T==='B'?10.6:T==='C'?13:Math.max(13,top+3.4),r:T==='A'?1.5:T==='B'?2.1:T==='C'?2.6:3.2};
 PAV.NSEATS=PAV.count(S);};
PAV.layout();
PAV.at=(s,a,d,y)=>new V3(s.tan[0]*a+s.out[0]*d,y,s.tan[2]*a+s.out[2]*d);
PAV.mat4=(p,ry)=>new THREE.Matrix4().compose(p,new THREE.Quaternion().setFromAxisAngle(new V3(0,1,0),ry),new V3(1,1,1));
// junta várias peças num só desenho (menos chamadas à placa gráfica, também no reflexo do chão)
PAV.merge=parts=>{const P=[],N=[],U=[];
 for(const [g0,m] of parts){const g=(g0.index?g0.toNonIndexed():g0.clone()).applyMatrix4(m);const p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv;
  for(let i=0;i<p.count;i++){P.push(p.getX(i),p.getY(i),p.getZ(i));N.push(n.getX(i),n.getY(i),n.getZ(i));U.push(u?u.getX(i):0,u?u.getY(i):0);}}
 const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.Float32BufferAttribute(P,3));o.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));o.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));return o;};
PAV.mesh=(parts,mat,noRef)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;SC.add(m);if(noRef)PAV.noRef.push(m);return m;};
// parede revestida: painéis na cor do clube (escurecida), janelas em cima, faixa nas cores do clube
PAV.wallTex=t=>{const [c,g]=cnv(256,1024),H=1024,Wd=256;
 g.fillStyle=new THREE.Color(t.c1).lerp(new THREE.Color('#1b1d22'),.6).getStyle();g.fillRect(0,0,Wd,H);
 g.fillStyle='rgba(0,0,0,.35)';g.fillRect(0,0,3,H);g.fillRect(127,0,3,H);
 g.fillStyle='rgba(255,255,255,.05)';for(let y=0;y<H;y+=90)g.fillRect(0,y,Wd,2);
 g.fillStyle='#a9cde4';for(const x of [14,142])g.fillRect(x,60,100,120);
 g.fillStyle='rgba(0,0,0,.45)';for(const x of [14,142]){g.fillRect(x+48,60,4,120);g.fillRect(x,118,100,4);}
 g.fillStyle=t.c1;g.fillRect(0,250,Wd,44);g.fillStyle=t.c2;g.fillRect(0,294,Wd,10);return c;};
function buildArena(I){
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(40,20),std({map:T(floorTex(I)),roughness:.3,metalness:0,transparent:true,opacity:.87,envMapIntensity:.45}));
 fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;fl.userData.keep=1;SC.add(fl);
 const mir=new THREE.Reflector(new THREE.PlaneGeometry(40,20),{textureWidth:640,textureHeight:320,color:0x5e5e5e});mir.rotation.x=-Math.PI/2;mir.position.y=-.002;SC.add(mir);
 // com a câmara muito longe o reflexo fazia riscas escuras no chão (já acontecia antes): sem reflexo a partir de 30 m de altura
 mir.userData.vy=30;LAMPS.push(mir);
 // chão à volta da pista (azul, como no Dragão Arena)
 const sur=new THREE.Mesh(new THREE.PlaneGeometry(50,30),std({color:'#1d4e9e',roughness:.55}));sur.rotation.x=-Math.PI/2;sur.position.y=-.01;sur.receiveShadow=true;SC.add(sur);PAV.sur=sur;
 const under=new THREE.Mesh(new THREE.PlaneGeometry(160,120),std({color:'#0c1322',roughness:.9}));under.rotation.x=-Math.PI/2;under.position.y=-.02;SC.add(under);
 // tabelas com publicidade
 const ad=T(adsTex(I),true);PAV.adTex=ad;const H=1.0;
 const board=(x1,z1,x2,z2)=>{const L=Math.hypot(x2-x1,z2-z1);const m=[std({color:'#e9ecef',roughness:.5}),std({color:'#e9ecef',roughness:.5}),std({color:'#f2f3f5',roughness:.4}),std({color:'#cfd3d8'}),
   std({color:'#d9dde2'}),std({map:(()=>{const t=ad.clone();t.needsUpdate=true;t.repeat.set(L/16,1);return t;})(),roughness:.45})];
  const b=new THREE.Mesh(new THREE.BoxGeometry(L,H,.08),m);b.position.set((x1+x2)/2,H/2,(z1+z2)/2);b.rotation.y=-Math.atan2(z2-z1,x2-x1);b.castShadow=true;b.receiveShadow=true;SC.add(b);return b;};
 const r=1.0;
 if(PAV.fence)PAV.fence(ad,I);else{
 board(-20+r,-10.04,20-r,-10.04).rotation.y+=Math.PI;board(-20+r,10.04,20-r,10.04);
 board(20.04,-10+r,20.04,10-r).rotation.y+=Math.PI;board(-20.04,-10+r,-20.04,10-r);
 for(const sx of [-1,1])for(const sz of [-1,1]){for(let k=0;k<6;k++){const a0=k/6*Math.PI/2,a1=(k+1)/6*Math.PI/2;
  const p=a=>[sx*(20-r+Math.sin(a)*r),sz*(10-r+Math.cos(a)*r)];const [x1,z1]=p(a0),[x2,z2]=p(a1);const L=Math.hypot(x2-x1,z2-z1)+.02;
  const b=new THREE.Mesh(new THREE.BoxGeometry(L,H,.08),std({color:'#e9ecef',roughness:.5}));b.position.set((x1+x2)/2,H/2,(z1+z2)/2);b.rotation.y=-Math.atan2(z2-z1,x2-x1);SC.add(b);}}}
 // bancos de suplentes (lado de cá)
 for(const s of [-1,1]){const bn=new THREE.Mesh(new THREE.BoxGeometry(6,.45,.5),std({color:'#20242c',roughness:.6}));bn.position.set(s*6.5,.225,12.6);bn.castShadow=true;SC.add(bn);
  const bk=new THREE.Mesh(new THREE.BoxGeometry(6.2,1.3,.08),std({color:'#15181e',roughness:.6}));bk.position.set(s*6.5,.65,12.95);SC.add(bk);
  const rf=new THREE.Mesh(new THREE.BoxGeometry(6.2,.05,1.4),std({color:new THREE.Color(s<0?PAV.home.k:PAV.away.k).lerp(new THREE.Color('#05070a'),.72).getStyle(),roughness:.15,transparent:true,opacity:.55}));rf.position.set(s*6.5,1.55,12.45);SC.add(rf);}
 // mesa do cronometrista
 const mt=new THREE.Mesh(new THREE.BoxGeometry(3,.8,.8),std({color:'#e8e8e8',roughness:.5}));mt.position.set(0,.4,12.1);mt.castShadow=true;SC.add(mt);
 // bancadas baixas a toda a volta, com cadeiras e público; paredes, corredor e cantos
 buildStands(ad,I);
 PAV.shell();
 for(const f of PAV.post)f(I);
 {const ob=mir.onBeforeRender;mir.onBeforeRender=function(...a){const v=PAV.noRef.map(o=>o.visible),w=(PAV.refOnly||[]).map(o=>o.visible);PAV.noRef.forEach(o=>o.visible=false);(PAV.refOnly||[]).forEach(o=>o.visible=true);
  try{ob.apply(this,a);}finally{PAV.noRef.forEach((o,i)=>o.visible=v[i]);(PAV.refOnly||[]).forEach((o,i)=>o.visible=w[i]);}};}
 // teto (o passo 2 põe o teto novo; sem ele fica o antigo)
 (PAV.roof||PAV.oldRoof)();
 // balizas
 const net=T(netTex(),true);
 for(const s of [-1,1]){const g=new THREE.Group();const gx=s*(20-2.7);const red=std({color:'#e2451b',roughness:.35,metalness:.2});
  const tube=(a,b,rad=.04)=>{const A=new V3(...a),Bv=new V3(...b);const m=new THREE.Mesh(new THREE.CylinderGeometry(rad,rad,A.distanceTo(Bv),12),red);m.position.copy(A).add(Bv).multiplyScalar(.5);m.quaternion.setFromUnitVectors(new V3(0,1,0),Bv.clone().sub(A).normalize());m.castShadow=true;g.add(m);};
  const W=.85,Hh=1.05,D=.92;tube([0,0,-W],[0,Hh,-W]);tube([0,0,W],[0,Hh,W]);tube([0,Hh,-W],[0,Hh,W]);
  tube([0,Hh,-W],[s*.5,Hh*.9,-W],.025);tube([0,Hh,W],[s*.5,Hh*.9,W],.025);tube([s*D,0,-W],[s*D,0,W],.025);tube([0,0,-W],[s*D,0,-W],.025);tube([0,0,W],[s*D,0,W],.025);
  const nm=std({map:net,transparent:true,side:THREE.DoubleSide,alphaTest:.15,roughness:.8});const nt=(w,h)=>{const t=net.clone();t.needsUpdate=true;t.repeat.set(w*8,h*8);const m=nm.clone();m.map=t;return m;};
  const back=new THREE.Mesh(new THREE.PlaneGeometry(2*W,Hh*1.1),nt(2*W,Hh));back.position.set(s*D*.75,Hh*.48,0);back.rotation.y=Math.PI/2;back.rotation.order='YXZ';back.rotation.x=s*.32;g.add(back);
  for(const z of [-W,W]){const sd=new THREE.Mesh(new THREE.PlaneGeometry(D,Hh),nt(D,Hh));sd.position.set(s*D/2,Hh/2,z);g.add(sd);}
  const top=new THREE.Mesh(new THREE.PlaneGeometry(.5,2*W),nt(.5,2*W));top.position.set(s*.25,Hh*.95,0);top.rotation.x=-Math.PI/2;g.add(top);
  g.position.x=gx;SC.add(g);}
 // luzes do pavilhão — luz B (17/12/2026, escolhida pelo utilizador): a luz vem dos projetores brancos por cima da pista e as bancadas
 // ficam na penumbra, como numa transmissão; antes a luz era igual em todo o pavilhão (em pav1_antes_luz.js)
 const LB=PAV.LUZ;R.toneMappingExposure=LB.exp;
 SC.add(new THREE.HemisphereLight('#dfe6ff','#3a2e22',.3*LB.hemi));
 const sun=new THREE.DirectionalLight('#fff4e2',1.05*LB.sun);sun.position.set(3,26,6);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);
 Object.assign(sun.shadow.camera,{left:-26,right:26,top:16,bottom:-16,near:1,far:70});sun.shadow.bias=-.0004;sun.shadow.normalBias=.02;SC.add(sun);
 const fill=new THREE.DirectionalLight('#cfe0ff',.28*LB.fill);fill.position.set(-10,14,-12);SC.add(fill);
 const fill2=new THREE.DirectionalLight('#fff0dc',.22*LB.fill);fill2.position.set(12,12,16);SC.add(fill2);
 for(const x of [-13,0,13])for(const z of [-4,4]){const sp=new THREE.SpotLight(LB.spotCol,.36*LB.spot,0,LB.ang,LB.pen);sp.position.set(x,17,z);sp.target.position.set(x*1.04,0,z*1.15);SC.add(sp);SC.add(sp.target);}
 // reflexos do ambiente (sala de luz) mais fracos: as paredes, as bancadas e as tabelas deixam de ficar brancas
 {const room=new THREE.RoomEnvironment();room.traverse(o=>{if(o.isLight)o.intensity*=LB.env;if(o.material&&o.material.isMeshBasicMaterial)o.material.color.multiplyScalar(LB.env);});
  const pg=new THREE.PMREMGenerator(R);if(PAV.envTex)PAV.envTex.dispose();PAV.envTex=SC.environment=pg.fromScene(room,.04).texture;pg.dispose();}
}
// ---------- bancadas novas ----------
function buildStands(ad,I){
 const S0=PAV.SIDES,{STEP_D,STEP_H,BASE}=PAV,flags={home:[],away:[]};
 const concrete=std({color:'#5d6169',roughness:.95,envMapIntensity:.45}),stairM=std({color:'#7d828b',roughness:.95,envMapIntensity:.45}),railM=std({color:'#c9ced6',metalness:.6,roughness:.3});
 const glass=std({color:'#bfe3ff',transparent:true,opacity:.16,roughness:.05,metalness:.1,side:THREE.DoubleSide,depthWrite:false});
 const C=[],ST=[],RL=[],GL=[],AD=[];const seats=[];const hasE=PAV.has('E');
 for(const s of S0){const nl=PAV.low(s),lg=s.id==='S'||s.id==='N',lenL=s.ring?2*(s.other.front+.3):2*s.span+1,
   hC=s.ring?PAV.dRow(s.other,nl-1)+STEP_D/2+(lg?2.4:0):s.span+.5;
  for(let i=0;i<s.rows;i++){const h=PAV.yRow(i,s),up=PAV.up(s,i),len=up||s.ring?2*PAV.spanAt(s,i)+(s.id==='S'||s.id==='N'?0:-.02):2*s.span+1;
   C.push([new THREE.BoxGeometry(len,h,STEP_D),PAV.mat4(PAV.at(s,0,PAV.dRow(s,i),h/2),s.rot)]);
   for(const a of up?s.aisles2:s.aisles)ST.push([new THREE.BoxGeometry(1.05,.03,STEP_D),PAV.mat4(PAV.at(s,a,PAV.dRow(s,i),h+.01),s.rot)]);}
  // muro à frente com publicidade (só a face virada para a pista), vidro de proteção e corrimão em inox
  const t=ad.clone();t.needsUpdate=true;t.repeat.set(lenL/(16*BASE),1);const dk=new THREE.MeshLambertMaterial({color:'#23262d'});
  const w=new THREE.Mesh(new THREE.BoxGeometry(lenL,BASE,.3),[dk,dk,dk,dk,dk,new THREE.MeshBasicMaterial({map:t,color:'#d8d8d8'})]);
  w.position.copy(PAV.at(s,0,s.front+.15,BASE/2));w.rotation.y=s.rot;SC.add(w);
  GL.push([new THREE.PlaneGeometry(lenL,1.1),PAV.mat4(PAV.at(s,0,s.front+.05,BASE+.55),s.rot)]);
  RL.push([new THREE.BoxGeometry(lenL,.05,.06),PAV.mat4(PAV.at(s,0,s.front+.05,BASE+1.12),s.rot)]);
  // corredor de circulação atrás da bancada de baixo, com guarda-corpos (na arena é o corredor entre os dois anéis)
  const dB=PAV.dRow(s,nl-1)+STEP_D/2,yC=PAV.yRow(nl-1,s);
  C.push([new THREE.BoxGeometry(2*hC,yC,2.4),PAV.mat4(PAV.at(s,0,dB+1.2,yC/2),s.rot)]);
  RL.push([new THREE.BoxGeometry(2*hC,.05,.05),PAV.mat4(PAV.at(s,0,dB+.05,yC+.5),s.rot)]);
  for(let a=-hC+.5;a<=hC-.5;a+=3)RL.push([new THREE.BoxGeometry(.05,.5,.05),PAV.mat4(PAV.at(s,a,dB+.05,yC+.25),s.rot)]);
  if(s.t2!=null){// anel de cima: frente com publicidade por cima do corredor, vidro, corrimão e corredor lá em cima
   const sp=PAV.spanAt(s,s.t2),L2=2*sp,dF=PAV.dRow(s,s.t2)-STEP_D/2,y0=PAV.yRow(s.t2,s),hF=y0-yC;
   AD.push([s,L2,dF,yC,hF]);
   GL.push([new THREE.PlaneGeometry(L2,1.1),PAV.mat4(PAV.at(s,0,dF-.02,y0+.55),s.rot)]);
   RL.push([new THREE.BoxGeometry(L2,.05,.06),PAV.mat4(PAV.at(s,0,dF-.02,y0+1.12),s.rot)]);
   const dT=PAV.dRow(s,s.rows-1)+STEP_D/2,yT=PAV.yRow(s.rows-1,s),spT=PAV.spanAt(s,s.rows-1);
   C.push([new THREE.BoxGeometry(2*spT,yT,2.4),PAV.mat4(PAV.at(s,0,dT+1.2,yT/2),s.rot)]);
   RL.push([new THREE.BoxGeometry(2*spT,.05,.05),PAV.mat4(PAV.at(s,0,dT+.05,yT+.5),s.rot)]);}
  else if(!hasE){// sem topos, as bancadas acabam com uma parede de lado
   for(const sx of [-1,1])C.push([new THREE.BoxGeometry(.25,yC+.6,dB+2.4-s.front),PAV.mat4(PAV.at(s,sx*(s.span+.62),(s.front+dB+2.4)/2,(yC+.6)/2),s.rot)]);}
  // lugares: enche primeiro as filas da frente e o centro
  for(let i=0;i<s.rows;i++){let k=0;const sp=PAV.spanAt(s,i);
   for(const a of PAV.seatAs(s,i)){
    seats.push({s,i,a,k:k++,u:(a+s.span)/(2*s.span),v:i/Math.max(1,nl-1),pri:rnd()*.6+(i/Math.max(1,s.rows-1))*.3+Math.abs(a/sp)*.1+(s.id==='E'?.05:0),r1:rnd(),r2:rnd()});}}}
 PAV.mesh(C,concrete,1);PAV.mesh(ST,stairM,1);PAV.mesh(RL,railM,1);PAV.mesh(GL,glass,1);
 for(const [s,L2,dF,yC,hF] of AD){const t=ad.clone();t.needsUpdate=true;t.repeat.set(L2/(16*Math.min(hF,1.6)),1);
  const m=new THREE.Mesh(new THREE.PlaneGeometry(L2,Math.min(hF,1.6)),new THREE.MeshBasicMaterial({map:t,color:'#d8d8d8'}));
  m.position.copy(PAV.at(s,0,dF-.03,yC+hF-Math.min(hF,1.6)/2-.05));m.rotation.y=s.rot+Math.PI;SC.add(m);PAV.noRef.push(m);}
 // cadeiras nas cores da casa; no lado de lá as iniciais do clube desenhadas com cadeiras brancas
 const MW=420,MH=130,[mc,mg]=cnv(MW,MH);mg.fillStyle='#fff';mg.font=`900 ${MH*.95}px Archivo`;mg.textAlign='center';mg.textBaseline='middle';
 [...PAV.home.ini].forEach((ch,k)=>mg.fillText(ch,MW*(k+.5)/PAV.home.ini.length,MH*.55));
 const md=mg.getImageData(0,0,MW,MH).data,mask=(u,v)=>{const x=Math.min(MW-1,Math.round(u*MW)),y=Math.min(MH-1,Math.round((1-v)*MH));return md[(y*MW+x)*4+3]>128;};
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.07,.4).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.44,.06).translate(0,.66,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,new THREE.MeshLambertMaterial({color:'#ffffff'}),seats.length),c1=new THREE.Color(PAV.home.c1),c2=new THREE.Color(PAV.home.c2);
 seats.forEach((q,n)=>{q.p=PAV.at(q.s,q.a,PAV.dRow(q.s,q.i)+.08,PAV.yRow(q.i,q.s));SM.setMatrixAt(n,PAV.mat4(q.p,q.s.rot));SM.setColorAt(n,q.s.id==='N'&&PAV.low(q.s)>=6&&q.i<PAV.low(q.s)&&mask(q.u,q.v)?c2:c1);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;
 PAV.crowd(seats,hasE);
 // bandeiras dos adeptos (as mesmas de antes)
 const flagTex=home=>{const [c,gx]=cnv(256,160);if(home){gx.fillStyle='#1238b0';gx.fillRect(0,0,256,160);gx.fillStyle='#f4f4f4';gx.fillRect(0,0,256,26);gx.fillRect(0,134,256,26);}
   else{gx.fillStyle='#f4f4f4';gx.fillRect(0,0,256,160);gx.fillStyle='#0b6b35';for(let i=0;i<5;i++)gx.fillRect(0,i*32,256,16);}
   const im=home?I.fcp:I.scp;const h=96,w=h*im.width/im.height;gx.drawImage(im,128-w/2,80-h/2,w,h);return T(c);};
 const pole=new THREE.CylinderGeometry(.018,.018,1.85,5);pole.translate(0,.92,0);
 for(const side of ['home','away']){const Lf=flags[side];if(!Lf.length)continue;
  const g=new THREE.PlaneGeometry(1.25,.8,14,5);g.translate(.645,1.42,0);
  const rn2=new Float32Array(Lf.length);for(let i=0;i<Lf.length;i++)rn2[i]=rnd();g.setAttribute('aRnd',new THREE.InstancedBufferAttribute(rn2,1));
  const m=new THREE.MeshLambertMaterial({map:flagTex(side==='home'),side:THREE.DoubleSide});const uJ={value:side==='home'?1:0};
  m.onBeforeCompile=sh=>{sh.uniforms.uTime=CROWDU.uTime;sh.uniforms.uJump=CROWDU.uJump;sh.uniforms.uJ=uJ;
   sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float aRnd;uniform float uTime,uJump,uJ;')
    .replace('#include <begin_vertex>',`#include <begin_vertex>
     float jj=uJump*uJ;float ph=aRnd*6.2831;float fx=max(0.,transformed.x)/1.29;
     float sw=sin(uTime*(1.6+jj*3.)+ph)*(.35+.5*jj);
     transformed.z+=fx*(sin(transformed.x*3.4-uTime*(5.+jj*4.)+ph)*(.14+.08*jj)+sw*.6);
     transformed.x-=fx*abs(sw)*.18;transformed.y+=jj*(.35+.15*sin(uTime*8.+ph));`);};
  const FM=new THREE.InstancedMesh(g,m,Lf.length),PMo=new THREE.InstancedMesh(pole,new THREE.MeshLambertMaterial({color:'#2a2a2a'}),Lf.length);
  Lf.forEach((f,i)=>{FM.setMatrixAt(i,f.M);PMo.setMatrixAt(i,f.M);});FM.frustumCulled=PMo.frustumCulled=false;SC.add(FM);SC.add(PMo);PAV.flagSets.push({FM,PMo,L:Lf});}
}
// público nos lugares (bonecos simples que os adeptos novos substituem) e suplentes nos bancos
PAV.crowd=(seats,hasE)=>{
 // público só nos lugares ocupados (lotação); visitantes no topo direito
 const people=[],order=seats.slice().sort((a,b)=>a.pri-b.pri),nOcc=Math.round(seats.length*PAV.occ),Ry=new THREE.Matrix4();
 order.forEach((q,j)=>{q.on=j<nOcc;});
 PAV.pi=[];for(const q of seats){const s=q.s,away=q.away!=null?q.away:s.id==='E'||(!hasE&&s.id==='N'&&q.a>s.span*.55);PAV.pi.push(q);
  // q.pp: lugar já calculado (bancada corrida, sem cadeira)
  const p=q.pp?q.pp.clone():PAV.at(s,q.a+(rnd()-.5)*.06,PAV.dRow(s,q.i)+.1,PAV.yRow(q.i,s)+.44);
  const m=PAV.mat4(p,s.rot+(rnd()-.5)*.5);
  const fan=away?(q.r1>.85?.3:0):(q.r1>.9?.3:1);people.push({m,fan});
  // sem bandeiras na bancada (pedido do utilizador)
 }
 PAV.nFans=people.length;
 // suplentes nos bancos
 const L=new THREE.Matrix4();
 for(const s of [-1,1])for(let k=0;k<5;k++){L.makeTranslation(s*6.5-2.2+k*1.1,.45,12.62);people.push({m:L.clone(),fan:s<0?1:0,bench:s<0?PAV.home.k:PAV.away.k});}
 // público simples (os bonecos novos tomam estes lugares; fica só com os suplentes)
 const tor=new THREE.CylinderGeometry(.17,.19,.5,8);tor.scale(1,1,.62);tor.translate(0,.27,.05);
 const sho=new THREE.SphereGeometry(.12,8,6);sho.scale(2.05,.75,1.1);sho.translate(0,.48,.05);
 const aL=new THREE.BoxGeometry(.09,.4,.1);aL.rotateX(.5);aL.translate(-.21,.3,-.02);const aR=aL.clone();aR.translate(.42,0,0);
 const leg=new THREE.BoxGeometry(.34,.13,.44);leg.translate(0,.04,-.2);const shin=new THREE.BoxGeometry(.3,.4,.12);shin.translate(0,-.16,-.4);
 const hd=new THREE.SphereGeometry(.098,10,8);hd.scale(.92,1.05,1);hd.translate(0,.67,.04);
 const hr=new THREE.SphereGeometry(.105,10,6,0,Math.PI*2,0,Math.PI*.55);hr.translate(0,.685,.055);
 const pg=mergeG([[tor,0],[sho,0],[aL,0],[aR,0],[leg,2],[shin,2],[hd,1],[hr,3]]);
 const N=people.length,sk=new Float32Array(N*3),rn=new Float32Array(N),hm=new Float32Array(N);
 const SKIN=['#e0b08c','#c99470','#a87050','#f0c8a8','#7a4e34','#d8a27e'];
 const HOME=['#1d3fa6','#1d3fa6','#2a52c8','#f0f0f0','#e8e8e8','#14204a'],AWAY=['#0b6b35','#0f8a45','#f0f0f0','#0b6b35'],OTH=['#1a1a1a','#2a2a30','#6b6f78','#1a2a55','#8a1c1c','#d8d8d8','#3a3a3a','#5a4632'];
 const PM=new THREE.InstancedMesh(pg,new THREE.MeshLambertMaterial(),N);const c=new THREE.Color();
 people.forEach((q,i)=>{PM.setMatrixAt(i,q.m);
  const pal=q.bench?[q.bench]:q.fan===1?(rnd()<.62?HOME:OTH):q.fan===0?(rnd()<.7?AWAY:OTH):(rnd()<.3?HOME:OTH);
  c.set(pal[Math.floor(rnd()*pal.length)]).multiplyScalar(q.bench?1:.78);PM.setColorAt(i,c);
  c.set(SKIN[Math.floor(rnd()*SKIN.length)]).multiplyScalar(.8);sk[i*3]=c.r;sk[i*3+1]=c.g;sk[i*3+2]=c.b;rn[i]=rnd();hm[i]=q.bench?(q.fan===1?.8:0):q.fan;});
 pg.setAttribute('aSkin',new THREE.InstancedBufferAttribute(sk,3));pg.setAttribute('aRnd',new THREE.InstancedBufferAttribute(rn,1));pg.setAttribute('aHome',new THREE.InstancedBufferAttribute(hm,1));
 PM.material.onBeforeCompile=sh=>{sh.uniforms.uTime=CROWDU.uTime;sh.uniforms.uJump=CROWDU.uJump;
  sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float aPart;attribute vec3 aSkin;attribute float aRnd;attribute float aHome;uniform float uTime,uJump;')
   .replace('#include <begin_vertex>',`#include <begin_vertex>
    float ph=aRnd*6.2831;float jj=uJump*step(.5,aHome)*(.55+.45*aRnd);
    transformed.y+=.012*sin(uTime*(1.1+aRnd)+ph)+jj*(.34+.16*max(0.,sin(uTime*8.+ph)));
    transformed.x+=.025*sin(uTime*(.6+aRnd*.5)+ph*1.7);`)
   .replace('#include <color_vertex>','#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\nvColor=aPart>2.5?mix(vec3(.05,.035,.025),vec3(.22,.15,.08),aRnd*aRnd):aPart>1.5?vec3(.09,.1,.14)*(.7+.6*aRnd):mix(vColor,aSkin,aPart);\n#endif');};
 PM.frustumCulled=false;SC.add(PM);PAV.PM=PM;PAV.pm0=PM.instanceMatrix.array.slice();PAV.flagSets=[];};
PAV.oldRoof=()=>{
 for(const z of [-9,-3,3,9]){const tr=new THREE.Mesh(new THREE.BoxGeometry(48,.5,.5),new THREE.MeshLambertMaterial({color:'#1a1d24'}));tr.position.set(0,17.6,z);SC.add(tr);LAMPS.push(tr);}
 // teto e luzes
 for(let i=-3;i<=3;i++)for(const z of [-6,0,6]){const l=new THREE.Mesh(new THREE.BoxGeometry(1.6,.12,.6),new THREE.MeshBasicMaterial({color:'#fff6e0'}));l.position.set(i*6,17,z);SC.add(l);LAMPS.push(l);}
};
// paredes revestidas à volta (atrás das bancadas ou perto da pista onde não há bancada), chão, caixa do pavilhão e cantos fechados com túnel de entrada
PAV.shell=()=>{const W=PAV.WD,WALL_H=PAV.RF.c+1.7,xm=(W.E-W.W)/2,zm=(W.S-W.N)/2,XW=W.E+W.W,ZW=W.S+W.N;
 // a caixa fica 0,4 m por trás das paredes (pedido do utilizador, 16/12/2026: «as paredes parecem que cintilam»): antes as faces da caixa
 // ficavam no mesmo sítio das paredes e as duas lutavam para aparecer, às riscas e a piscar quando a câmara mexe
 const box=new THREE.Mesh(new THREE.BoxGeometry(XW+.8,24,ZW+.8),std({color:'#1b1d22',roughness:.9,side:THREE.BackSide}));box.position.set(xm,11.9,zm);SC.add(box);
 // chão de betão dentro das paredes, à volta do chão azul
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(XW,ZW),std({color:'#2c3038',roughness:.85,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(xm,-.015,zm);fl.receiveShadow=true;SC.add(fl);
 const base=T(PAV.wallTex(PAV.home));base.wrapS=THREE.RepeatWrapping;
 for(const [id,d,wl,c] of [['S',W.S,XW,xm],['N',W.N,XW,xm],['E',W.E,ZW,zm],['Wt',W.W,ZW,zm]]){const s=PAV.SIDE0[id],t=base.clone();t.needsUpdate=true;t.repeat.set(wl/6,1);
  const w=new THREE.Mesh(new THREE.PlaneGeometry(wl,WALL_H),std({map:t,roughness:.9,envMapIntensity:.35}));w.position.copy(PAV.at(s,c,d,WALL_H/2));w.rotation.y=s.rot+Math.PI;SC.add(w);}
 const DR=[],EX=[],RL=[],CB=[];
 if(PAV.has('E')&&!PAV.side('E').ring){// cantos: blocos até ao fim do corredor da bancada de baixo, com a porta do túnel virada para a pista
  const Sd=PAV.side('S'),Ed=PAV.side('E'),cH=PAV.yRow(PAV.low(Sd)-1,Sd),x0=Sd.span+.52,z0=Ed.span+.52,
   xe=PAV.dRow(Ed,PAV.low(Ed)-1)+PAV.STEP_D/2+2.4,ze=PAV.dRow(Sd,PAV.low(Sd)-1)+PAV.STEP_D/2+2.4,dx=Math.max(x0+.75,22.25);
  for(const sx of [1,-1])for(const sz of [1,-1]){
   CB.push([new THREE.BoxGeometry(xe-x0,cH,ze-z0),PAV.mat4(new V3(sx*(x0+xe)/2,cH/2,sz*(z0+ze)/2),0)]);
   DR.push([new THREE.PlaneGeometry(1.4,2.4),PAV.mat4(new V3(sx*dx,1.2,sz*(z0-.01)),sz>0?Math.PI:0)]);
   EX.push([new THREE.BoxGeometry(.7,.22,.05),PAV.mat4(new V3(sx*dx,2.75,sz*(z0-.04)),0)]);
   RL.push([new THREE.BoxGeometry(xe-x0,.05,.05),PAV.mat4(new V3(sx*(x0+xe)/2,cH+.5,sz*(z0+.05)),0)]);}}
 else if(!PAV.has('E')){// sem topos: duas portas em cada parede de topo
  for(const sx of [1,-1])for(const z of [-7,7]){DR.push([new THREE.PlaneGeometry(1.6,2.4),PAV.mat4(new V3(sx*(sx>0?W.E:W.W)-sx*.02,1.2,z),sx>0?-Math.PI/2:Math.PI/2)]);
   EX.push([new THREE.BoxGeometry(.05,.22,.7),PAV.mat4(new V3(sx*(sx>0?W.E:W.W)-sx*.04,2.75,z),0)]);}}
 const corner=std({color:new THREE.Color(PAV.home.c1).lerp(new THREE.Color('#1b1d22'),.8),roughness:.95,envMapIntensity:.35});
 if(CB.length)PAV.mesh(CB,corner,1);PAV.mesh(DR,new THREE.MeshBasicMaterial({color:'#050608'}));PAV.mesh(EX,new THREE.MeshBasicMaterial({color:'#19c25a'}));
 if(RL.length)PAV.mesh(RL,std({color:'#c9ced6',metalness:.6,roughness:.3}));};
