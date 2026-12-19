// ===================== V6.90 · equipamentos do editor no 3D =====================
// O editor de equipamentos (ferramentas/editor, à parte do jogo) exporta equipamentos.json; o jogo põe em cada clube
// do 3D o seu equipamento (PAVD.clubs[i].eq = {m: principal, alt: alternativo, gk: guarda-redes}). Quem tem equipamento
// do editor é pintado com a mesma pintura do boneco do editor (ferramentas/editor/ed3d.js: desenhos, faixas no peito,
// gola e punhos medidos no boneco, calções com número e emblema, meias, joelheiras, número com contorno/caixa/tamanho);
// os outros ficam como antes. As cores passam pela conversão sRGB (como no editor).
const EQ3={tu:{},gu:{}};
EQ3.SC=h=>new THREE.Color(h||'#000000').convertSRGBToLinear();
EQ3.rgb=h=>{const v=parseInt(String(h||'#888888').slice(1),16);return [v>>16&255,v>>8&255,v&255];};
EQ3.lum=h=>{const [r,g,b]=EQ3.rgb(h);return (.2126*r+.7152*g+.0722*b)/255;};
EQ3.ink=h=>EQ3.lum(h)>.6?'#141414':'#ffffff';
EQ3.near=(a,b)=>{if(!a||!b)return false;const A=EQ3.rgb(a),B=EQ3.rgb(b);return Math.hypot(A[0]-B[0],A[1]-B[1],A[2]-B[2])<120;};
EQ3.GKALT=['#f2b21b','#25b8e8','#7b3fe4','#1d6b3a','#ff7a1a','#e8e8e8','#c2185b'];
EQ3.gkPick=(want,avoid)=>{if(!avoid.some(a=>EQ3.near(a,want)))return want;for(const c of EQ3.GKALT)if(!avoid.some(a=>EQ3.near(a,c)))return c;return want;};
// o que faltar no ficheiro vem do mesmo modelo automático do editor
EQ3.def=a=>{const W='#ffffff',K='#111111',ink=EQ3.ink(a),lu=EQ3.lum(a);
 const m={d:'lisa',a,b:ink,mangas:null,gola:{c:null,f:'redonda',w:'media'},ombros:{n:0,modo:'ombro',c:W},punho:null,faixa:{dir:'d',w:'media'},rw:'med',lg:'fina',mp:'meio',inv:0,
  pe:{n:0,c:['#f2c200','#1b3f9c','#ffffff'],w:'media',f:'volta'},lado:{n:0,c:W,w:'media'},bm:{n:0,c:W,w:'media',onde:'punho'},gd:{dir:'v',onde:'meio',w:'media'},nf:'nao',nomeS:'simples',nomeC:null,num:ink,nome:null,numC:null,costas:'igual',numS:'simples',numZ:'medio',cx:{f:'nao',r:'quadrada',c:W},
  cal:{c:lu>.6?K:a,risca:{n:0,c:W},bainha:null,num:false,numC:null,emb:true},mei:{c:a,cano:null,riscas:{n:0,c:W}},joe:null,sp:{c:'auto',cc:null,s:'auto',sc:null}};
 const alt=JSON.parse(JSON.stringify(m));alt.a=lu>.6?'#1b2a5a':W;alt.b=a;alt.num=EQ3.ink(alt.a);alt.cal.c=alt.a;alt.mei.c=alt.a;alt.gola.c=a;
 return {m,alt,gk:{cam:lu>.55?'#1d6b3a':'#f2b21b',cal:K,can:lu>.55?'#1d6b3a':'#f2b21b',num:K,numS:'simples',numC:null,nomeS:'simples',nomeC:null}};};
EQ3.fill=(t,s)=>{if(s==null||typeof s!=='object'||Array.isArray(s))return s===undefined?t:s;const o={...t};for(const k of Object.keys(s))o[k]=t&&t[k]&&typeof t[k]==='object'&&!Array.isArray(t[k])?EQ3.fill(t[k],s[k]):s[k];return o;};
EQ3.full=(e,c)=>{const a=(e.m&&e.m.a)||PAV.main(c),D=EQ3.def(a);return {m:EQ3.fill(D.m,e.m||{}),alt:EQ3.fill(D.alt,e.alt||{}),gk:EQ3.fill(D.gk,e.gk||{})};};
// número, nome e número dos calções (como no editor)
EQ3.cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')];};
EQ3.num=(n,o)=>{const [c,g]=EQ3.cv(256,256);if(!n)return c;g.font='900 200px Archivo, "Arial Black", Arial';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
 const oc=o.oc||EQ3.ink(o.fill);
 if(o.st==='duplo'){g.lineWidth=34;g.strokeStyle=o.fill;g.strokeText(n,128,140);g.lineWidth=17;g.strokeStyle=oc;g.strokeText(n,128,140);}
 else if(o.st!=='sem'){g.lineWidth=14;g.strokeStyle=oc;g.strokeText(n,128,140);}
 g.fillStyle=o.fill;g.fillText(n,128,140);return c;};
// contorno do nome = o do número (V6.91: sem / simples / duplo, com a cor do contorno)
EQ3.name=(s,fill,o)=>{o=o||{};const [c,g]=EQ3.cv(512,120);if(!s)return c;g.textAlign='center';g.textBaseline='middle';let f=84;g.font=`800 ${f}px Archivo, Arial`;while(g.measureText(s).width>470&&f>10){f-=2;g.font=`800 ${f}px Archivo, Arial`;}
 g.lineJoin='round';const oc=o.oc||EQ3.ink(fill);
 if(o.st==='duplo'){g.lineWidth=12;g.strokeStyle=fill;g.strokeText(s,256,64);g.lineWidth=6;g.strokeStyle=oc;g.strokeText(s,256,64);}
 else if(o.st!=='sem'){g.lineWidth=6;g.strokeStyle=oc;g.strokeText(s,256,64);}
 g.fillStyle=fill;g.fillText(s,256,64);return c;};
EQ3.small=(n,fill)=>{const [c,g]=EQ3.cv(128,128);if(!n)return c;g.font='900 96px Archivo, "Arial Black", Arial';g.textAlign='center';g.textBaseline='middle';g.fillStyle=fill;g.fillText(n,64,70);return c;};
EQ3.blankT=()=>EQ3.blank||(EQ3.blank=T(EQ3.cv(4,4)[0]));
EQ3.crest=t=>t===1?CREST.fcp:t===0?CREST.scp:CREST.none;
// medidas do boneco (tiradas no editor: gola pela linha do pescoço, punhos pela ponta de cada manga)
EQ3.RE=[0.0679,0.0684,0.0689,0.0692,0.0695,0.0696,0.0706,0.0726,0.074,0.0736,0.0721,0.0708,0.0703,0.0708,0.0721,0.0736,0.074,0.0726,0.0706,0.0696,0.0695,0.0692,0.0689,0.0684];EQ3.HE=[1.4744,1.4769,1.4838,1.4937,1.5048,1.5148,1.5224,1.5265,1.5273,1.5256,1.5228,1.5204,1.5195,1.5204,1.5228,1.5256,1.5273,1.5265,1.5224,1.5148,1.5048,1.4937,1.4838,1.4769];EQ3.AL=[0.3503,0.3495,0.3466,0.3413,0.3341,0.3264,0.3186,0.3107,0.3057,0.3074,0.3145,0.3226,0.3307,0.3389,0.3455,0.3492];EQ3.AR=[0.3546,0.3522,0.3502,0.3506,0.3533,0.3533,0.3491,0.3431,0.3383,0.3381,0.3438,0.3522,0.3594,0.3638,0.3634,0.3588];
EQ3.NSZ={pequeno:.85,medio:1,grande:1.3};
// cores e escolhas de um equipamento (iguais para todos os jogadores da equipa)
EQ3.teamU=(k,t)=>{const V=v=>({value:v}),z=EQ3.NSZ[k.numZ||'medio'],bx=k.cx||{f:'nao'},pe=k.pe||{n:0},nw=null;
 const U={uA:V(EQ3.SC(k.a)),uB:V(EQ3.SC(k.b||k.a)),uB2:V(EQ3.SC(k.b2||k.b||k.a)),uB3:V(EQ3.SC(k.b3||k.b||k.a)),uSlv:V(EQ3.SC(k.mangas||k.a)),uSlvOn:V(k.mangas?1:0),
  uMode:V({lisa:0,riscas:1,listas:2,metade:3,faixa1:4,faixa2:4,meio:5,meio2:5,meio3:5,linv:6,linh:8,linx:9,degrade:10}[k.d]||0),uMn:V(k.d==='meio3'?3:k.d==='meio2'?2:1),
  uFnOn:V(k.nf&&k.nf!=='nao'?1:0),uFnR:V(k.nf==='meio'?new THREE.Vector4(-.045,.045,1.27,1.36):new THREE.Vector4(-.14,-.05,1.30,1.39)),
  uGdH:V(k.gd&&k.gd.dir==='h'?1:0),uGdC:V(k.gd&&k.gd.dir==='h'?0:{cima:1.30,meio:1.19,baixo:1.08}[(k.gd&&k.gd.onde)||'meio']),uGdW:V((k.gd&&k.gd.dir==='h'?{curta:.06,media:.16,longa:.3}:{curta:.08,media:.22,longa:.42})[(k.gd&&k.gd.w)||'media']),uRw:V({est:.6,med:1,lar:1.5}[k.rw||'med']),
  uMp:V({meio:0,esq:-1,dir:1,dois:2}[k.mp||'meio']),uInv:V(k.inv?1:0),uLg:V(k.lg==='grossa'?.011:.006),
  uLdN:V((k.lado&&k.lado.n)||0),uLdW:V({fina:.005,media:.008,larga:.012,muito:.024}[(k.lado&&k.lado.w)||'media']),uLdC:V(EQ3.SC((k.lado&&k.lado.c)||'#ffffff')),uLdC2:V(EQ3.SC((k.lado&&(k.lado.c2||k.lado.c))||'#ffffff')),uLdC3:V(EQ3.SC((k.lado&&(k.lado.c3||k.lado.c))||'#ffffff')),
  uCbN:V(pe.n||0),uCbW:V({fina:.026,media:.04,larga:.06}[pe.w||'media']),uCbF:V(pe.f==='frente'?1:0),
  uCb0:V(EQ3.SC((pe.c||[])[0]||'#f2c200')),uCb1:V(EQ3.SC((pe.c||[])[1]||'#1b3f9c')),uCb2:V(EQ3.SC((pe.c||[])[2]||'#ffffff')),
  uFx:V(k.faixa&&k.faixa.dir==='e'?1:-1),uFw:V({fina:.036,media:.063,larga:.095}[(k.faixa&&k.faixa.w)||'media']),uFn:V(k.d==='faixa2'?2:1),uBackPlain:V(k.costas==='lisa'?1:0),
  uGol:V(EQ3.SC(k.gola&&k.gola.c||'#ffffff')),uGolOn:V(k.gola&&k.gola.c?1:0),uGolW:V({fina:.018,media:.028,larga:.04}[(k.gola&&k.gola.w)||'media']),
  uOmbN:V(k.ombros?k.ombros.n||0:0),uOmbW:V({fina:.006,media:.012,grossa:.022,faixa:.042}[(k.ombros&&k.ombros.w)||'fina']),uOmbM:V(k.ombros&&k.ombros.modo==='volta'?1:0),uOmbC:V(EQ3.SC(k.ombros&&k.ombros.c||'#ffffff')),uOmbC2:V(EQ3.SC(k.ombros&&(k.ombros.c2||k.ombros.c)||'#ffffff')),uOmbC3:V(EQ3.SC(k.ombros&&(k.ombros.c3||k.ombros.c)||'#ffffff')),
  uBmN:V(k.bm?k.bm.n||0:0),uBmW:V({fina:.006,media:.012,larga:.022,muito:.034}[(k.bm&&k.bm.w)||'media']),uBmP:V({punho:0,meio:1,ombro:2}[(k.bm&&k.bm.onde)||'punho']),uBmC:V(EQ3.SC(k.bm&&k.bm.c||'#ffffff')),uBmC2:V(EQ3.SC(k.bm&&(k.bm.c2||k.bm.c)||'#ffffff')),uBmC3:V(EQ3.SC(k.bm&&(k.bm.c3||k.bm.c)||'#ffffff')),
  uPun:V(EQ3.SC(k.punho||'#ffffff')),uPunOn:V(k.punho?1:0),uPun2:V(EQ3.SC(k.punho2||'#ffffff')),uPun2On:V(k.punho2?1:0),
  uBox:V(bx.f==='nao'?0:1),uBoxR:V(0),uBoxC:V(EQ3.SC(bx.c||'#ffffff')),uBoxS:V(new THREE.Vector4(.1,1.2,.1,.01)),
  uNumR:V(new THREE.Vector4(.12*z,1.215-.115*z,1.215+.115*z,0)),uNameR:V(new THREE.Vector4(.15,1.345,1.41,0)),uCrestR:V(new THREE.Vector4(.05,.14,1.30,1.39)),
  uCrest:V(EQ3.crest(t)||EQ3.blankT()),uSNumOn:V(k.cal&&k.cal.num?1:0),uSEmbOn:V(k.cal&&k.cal.emb===false?0:1),uSNumS:V(k.cal&&k.cal.numL==='d'?1:0),uKnee:V(EQ3.SC(k.joe||'#ffffff')),uKneeOn:V(k.joe?1:0),
  uSh:V(EQ3.SC(k.cal.c)),uShN:V(k.cal.risca?k.cal.risca.n||0:0),uShC:V(EQ3.SC(k.cal.risca&&k.cal.risca.c||'#ffffff')),uShC2:V(EQ3.SC(k.cal.risca&&(k.cal.risca.c2||k.cal.risca.c)||'#ffffff')),uShC3:V(EQ3.SC(k.cal.risca&&(k.cal.risca.c3||k.cal.risca.c)||'#ffffff')),uHem:V(EQ3.SC(k.cal.bainha||'#ffffff')),uHemOn:V(k.cal.bainha?1:0),
  uSo:V(EQ3.SC(k.mei.c)),uCano:V(EQ3.SC(k.mei.cano||'#ffffff')),uCanoOn:V(k.mei.cano?1:0),uSoN:V(k.mei.riscas&&k.mei.riscas.n==='todas'?4:(k.mei.riscas&&k.mei.riscas.n)||0),uSoC:V(EQ3.SC(k.mei.riscas&&k.mei.riscas.c||'#ffffff')),uSoC2:V(EQ3.SC(k.mei.riscas&&(k.mei.riscas.c2||k.mei.riscas.c)||'#ffffff')),uSoC3:V(EQ3.SC(k.mei.riscas&&(k.mei.riscas.c3||k.mei.riscas.c)||'#ffffff')),
  uY:V(new THREE.Vector4(.955,.62,.47,.27)),uSl:V(.215),uSE:V(.365),uArmC:V(new THREE.Vector4(1.4137,-0.0459,1.4194,-0.0415)),uAL:V(EQ3.AL),uAR:V(EQ3.AR),
  uNeckC:V(new THREE.Vector3(0.01,-0.0165,0.075)),uRe:V(EQ3.RE),uHe:V(EQ3.HE),uWr:V(.8),uDbg:V(0)};
 {const dh=.115*z*.62;
  if(bx.f==='tudo'){const hx=Math.max(.118,.105*z+.02),y0=1.215-dh-.03,y1=1.435;U.uBoxS.value.set(hx,(y0+y1)/2,(y1-y0)/2,bx.r==='redonda'?.03:.004);}
  else if(bx.f==='num'){const hx=.105*z+.018,hy=dh+.028;U.uBoxS.value.set(hx,1.215,hy,bx.r==='redonda'?.03:.004);}}
 return U;};
EQ3.gkU=(g,t)=>{const V=v=>({value:v});
 return {uA:V(EQ3.SC(g.cam)),uSh:V(EQ3.SC(g.cal)),uPad:V(EQ3.SC(g.can)),uGl:V(EQ3.SC('#111111')),uCrest:V(EQ3.crest(t)||EQ3.blankT()),
  uG:V(new THREE.Vector4(.86,.76,.05,.485)),uTop:V(1.53),uCh:V(new THREE.Vector3(.1,1.435,.105)),
  uNumR:V(new THREE.Vector4(.12,1.10,1.33,0)),uNameR:V(new THREE.Vector4(.15,1.345,1.41,0)),uCrestR:V(new THREE.Vector4(.05,.14,1.30,1.39)),uWr:V(.8)};};
// número e nome de um jogador (quando muda quem o boneco faz, M3.tex troca-os)
// os uniformes de textura são objetos próprios de cada material (o shader compilado lê-os por referência: muda-se o valor)
EQ3.tex=(U,p,k,gk)=>{const old=[U.uNum&&U.uNum.value,U.uName&&U.uName.value,U.uSNum&&U.uSNum.value],n=String(p.num||''),put=(q,v)=>{if(U[q])U[q].value=v;else U[q]={value:v};};
 // contornos do número e do nome escolhidos em separado (V6.91)
 const o={st:k.numS||'simples',oc:k.numC},on={st:k.nomeS||'simples',oc:k.nomeC};
 if(gk){put('uNum',T(EQ3.num(n,{fill:k.num,...o})));put('uName',T(EQ3.name(p.sur||'',k.num,on)));}
 else{put('uNum',T(EQ3.num(n,{fill:k.num,...o})));put('uName',T(EQ3.name(p.sur||'',k.nome||k.num,on)));
  put('uSNum',k.cal&&k.cal.num?T(EQ3.small(n,k.cal.numC||EQ3.ink(k.cal.c))):EQ3.blankT());}
 for(const x of old)if(x&&x!==EQ3.blank&&x.dispose)x.dispose();};
EQ3.retex=(m,p,k,gk)=>EQ3.tex(m.userData.U,p,k,gk);
EQ3.mat=(map,p)=>{const k=TEAM[p.team].eq,TU=EQ3.tu[p.team]||(EQ3.tu[p.team]=EQ3.teamU(k,p.team));
 const U=Object.assign({},TU);EQ3.tex(U,p,k,false);
 const m=new THREE.MeshStandardMaterial({map,roughness:.72,metalness:0});m.userData.U=U;m.userData.eq=1;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vB;').replace('#include <begin_vertex>','#include <begin_vertex>\nvB=position*.01;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vB;uniform sampler2D uNum,uName,uCrest,uSNum;uniform vec3 uKnee,uA,uB,uSlv,uGol,uOmbC,uPun,uBoxC,uSh,uShC,uHem,uSo,uCano,uSoC;
uniform vec3 uB2,uB3,uLdC2,uLdC3,uBmC2,uBmC3,uOmbC2,uOmbC3,uShC2,uShC3,uSoC2,uSoC3,uPun2;uniform float uPun2On;uniform vec4 uFnR;uniform vec3 uCb0,uCb1,uCb2,uLdC,uBmC;uniform float uBmN,uBmW,uBmP,uOmbW,uMn,uFnOn,uLdN,uLdW,uSNumS,uGdH,uGdC,uGdW,uInv,uMp,uRw,uLg,uCbN,uCbW,uCbF,uKneeOn,uSEmbOn,uSlvOn,uMode,uFx,uFw,uFn,uBackPlain,uGolOn,uGolW,uOmbN,uOmbM,uPunOn,uBox,uBoxR,uSNumOn,uShN,uHemOn,uCanoOn,uSoN,uSl,uSE,uWr,uDbg;uniform vec3 uNeckC;uniform float uRe[24],uHe[24],uAL[16],uAR[16];uniform vec4 uArmC;
uniform vec4 uY,uNumR,uNameR,uCrestR,uBoxS;
float dLine(vec2 p,vec2 a,vec2 b){vec2 d=normalize(b-a);return abs((p.x-a.x)*d.y-(p.y-a.y)*d.x);}`)
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 tx=diffuseColor.rgb;float mx=max(tx.r,max(tx.g,tx.b)),mn=min(tx.r,min(tx.g,tx.b));
    float lum=dot(tx,vec3(.2126,.7152,.0722)),sat=(mx-mn)/max(mx,.001);
    float wm=smoothstep(.06,.16,lum)*(1.-smoothstep(.35,.55,sat));
    float y=vB.y,x=vB.x,ax=abs(x);bool bk=vB.z<0.;bool sl=ax>uSl;
    float zSh=step(uY.x,y)*step(y,1.62)*step(ax,.5),zPa=step(uY.y,y)*step(y,uY.x),zSo=step(uY.w,y)*step(y,uY.z);
    float pat=0.,ri=0.;
    if(!(bk&&uBackPlain>.5)){
     if(uMode>.5&&uMode<1.5){float w=uSl/3.5*uRw;pat=step(.5,fract((ax+w*.5)/(2.*w)));}
     else if(uMode>1.5&&uMode<2.5)pat=step(.5,fract(y*6.4/uRw+.25));
     else if(uMode>4.5&&uMode<5.5){float hw=.035*uRw;float d=uMp>1.5?ax-.075:x-uMp*.075;if(uMn>2.5){float h=hw*.5;float q=clamp(floor((d+h*4.2)/(h*2.8)),0.,2.);pat=step(abs(d-(q-1.)*h*2.8),h);ri=q;}else if(uMn>1.5){float h=hw*.55;pat=step(abs(abs(d)-h*1.6),h);ri=step(0.,d);}else pat=step(abs(d),hw);}
     else if(uMode>5.5&&uMode<6.5){float s=.045*uRw;pat=step(abs(fract(ax/s+.5)-.5)*s,uLg*.5);}
     else if(uMode>9.5){if(uGdH>.5)pat=smoothstep(uGdC-uGdW*.5,uGdC+uGdW*.5,x);else if(sl)pat=smoothstep(0.,1.,(ax-uSl)/(uSE-uSl));else pat=1.-smoothstep(uGdC-uGdW*.5,uGdC+uGdW*.5,y);}
     else if(uMode>7.5){float s=.045*uRw;float pv=step(abs(fract(ax/s+.5)-.5)*s,uLg*.5),ph=step(abs(fract(y/s)-.5)*s,uLg*.5);pat=uMode>8.5?max(pv,ph):ph;}
     else if(uMode>2.5&&uMode<3.5)pat=step(0.,x);
     else if(uMode>3.5&&uMode<4.5&&!sl){vec2 a=vec2(-.2*uFx,1.50),b=vec2(.2*uFx,.98);vec2 nrm=normalize(vec2(b.y-a.y,a.x-b.x));
      for(int i=0;i<2;i++){if(float(i)>=uFn)break;float off=uFn>1.5?(float(i)*2.-1.)*uFw*.75:0.;vec2 p=vec2(x,y)-nrm*off;if(dLine(p,a,b)<uFw*.5){pat=1.;ri=float(i);}}}
    }
    if(uInv>.5&&((uMode>.5&&uMode<3.5)||uMode>9.5))pat=1.-pat;
    if(sl&&((uMode>.5&&uMode<1.5)||(uMode>4.5&&uMode<9.5)))pat=0.;
    vec3 sh=mix(uA,uB,pat);if(pat>.5&&ri>.5)sh=ri>1.5?uB3:uB2;
    if(sl&&uSlvOn>.5)sh=uSlv;
    if(uCbN>.5&&!sl&&!(bk&&uCbF>.5)){for(int i=0;i<3;i++){if(float(i)>=uCbN)break;float y1=1.362-float(i)*uCbW,y0=y1-uCbW;if(y>y0&&y<=y1)sh=i==0?uCb0:(i==1?uCb1:uCb2);}}
    if(uLdN>.5&&!sl&&ax>.10&&y>uY.x&&y<1.29){for(int i=0;i<3;i++){if(float(i)>=uLdN)break;float off=(float(i)-(uLdN-1.)*.5)*(uLdW*2.+.009);if(abs(vB.z+.012-off)<uLdW){float j=uLdN-1.-float(i);sh=j<.5?uLdC:(j<1.5?uLdC2:uLdC3);}}}
    bool fx=uOmbN<1.5&&uOmbW>.03;if(uOmbN>.5&&uOmbM<.5&&ax>.085&&ax<uSE&&(y>1.455||(sl&&fx))){float zz=vB.z+.035,ow=uOmbN>1.5?.006:uOmbW;if(sl&&fx){float cy=x<0.?uArmC.x:uArmC.z,cz=x<0.?uArmC.y:uArmC.w;zz=atan(vB.z-cz,y-cy)*.048+cz+.035;}for(int i=0;i<3;i++){if(float(i)>=uOmbN)break;float off=(float(i)-(uOmbN-1.)*.5)*.024;if(abs(zz-off)<ow+.0005){float j=uOmbN-1.-float(i);sh=j<.5?uOmbC:(j<1.5?uOmbC2:uOmbC3);}}}
    float sE=uSE;if(sl){float cy=x<0.?uArmC.x:uArmC.z,cz=x<0.?uArmC.y:uArmC.w;float f=atan(vB.z-cz,y-cy);if(f<0.)f+=6.2831853;float ff=f/6.2831853*16.;int k0=int(floor(ff));float t=ff-float(k0);if(k0>15)k0=15;int k1=k0+1;if(k1>15)k1=0;float e0=0.,e1=0.;
     for(int i=0;i<16;i++){if(i==k0)e0=x<0.?uAL[i]:uAR[i];if(i==k1)e1=x<0.?uAL[i]:uAR[i];}sE=mix(e0,e1,t);}
    if(uBmN>.5&&sl){float e1=sE-.032,g=.008,T=uBmN*2.*uBmW+(uBmN-1.)*g,s0=uBmP<.5?e1-T:uBmP<1.5?(uSl+.01+uSE-.032-T)*.5:uSl+.012;for(int i=0;i<3;i++){if(float(i)>=uBmN)break;float c=s0+uBmW+float(i)*(uBmW*2.+g);if(abs(ax-c)<uBmW)sh=i==0?uBmC:(i==1?uBmC2:uBmC3);}}
    if(uOmbN>.5&&uOmbM>.5&&sl){for(int i=0;i<3;i++){if(float(i)>=uOmbN)break;float c=sE-.039-uOmbW-float(i)*(uOmbW*2.+.008);if(abs(ax-c)<uOmbW)sh=uOmbC;}}
    if(sl&&ax>sE-.025){if(x<0.&&uPun2On>.5)sh=uPun2;else if(uPunOn>.5)sh=uPun;}
    if(uGolOn>.5&&!sl&&y>1.40){vec2 nd=vec2(x-uNeckC.x,vB.z-uNeckC.y);float rr=length(nd),th=atan(nd.x,nd.y);if(th<0.)th+=6.2831853;
     float f=th/6.2831853*24.;int k0=int(floor(f));float t=f-float(k0);if(k0>23)k0=23;int k1=k0+1;if(k1>23)k1=0;float r0=0.,r1=0.,h0=0.,h1=0.;
     for(int i=0;i<24;i++){if(i==k0){r0=uRe[i];h0=uHe[i];}if(i==k1){r1=uRe[i];h1=uHe[i];}}
     float dR=max(rr-mix(r0,r1,t),0.),dY=max(mix(h0,h1,t)-y,0.);if(length(vec2(dR,dY))<uGolW*1.1)sh=uGol;}
    if(bk&&uBox>.5){vec2 p=vec2(x,y-uBoxS.y);vec2 q=abs(p)-vec2(uBoxS.x,uBoxS.z)+uBoxS.w;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-uBoxS.w;if(d<0.)sh=uBoxC;}
    if(bk&&ax<uNumR.x&&y>uNumR.y&&y<uNumR.z){vec4 n=texture2D(uNum,vec2((uNumR.x-x)/(2.*uNumR.x),(y-uNumR.y)/(uNumR.z-uNumR.y)));sh=mix(sh,n.rgb,n.a);}
    if(bk&&ax<uNameR.x&&y>uNameR.y&&y<uNameR.z){vec4 n=texture2D(uName,vec2((uNameR.x-x)/(2.*uNameR.x),(y-uNameR.y)/(uNameR.z-uNameR.y)));sh=mix(sh,n.rgb,n.a);}
    if(vB.z>.04&&x>uCrestR.x&&x<uCrestR.y&&y>uCrestR.z&&y<uCrestR.w){vec4 c=texture2D(uCrest,vec2((x-uCrestR.x)/(uCrestR.y-uCrestR.x),(y-uCrestR.z)/(uCrestR.w-uCrestR.z)));sh=mix(sh,c.rgb,c.a);}
    if(uFnOn>.5&&vB.z>.04&&x>uFnR.x&&x<uFnR.y&&y>uFnR.z&&y<uFnR.w){vec4 n=texture2D(uNum,vec2((x-uFnR.x)/(uFnR.y-uFnR.x),(y-uFnR.z)/(uFnR.w-uFnR.z)));sh=mix(sh,n.rgb,n.a);}
    vec3 pa=uSh;
    if(uShN>.5&&ax>.15){for(int i=0;i<3;i++){if(float(i)>=uShN)break;float off=(float(i)-(uShN-1.)*.5)*.02;if(abs(vB.z+.025-off)<.006){float j=uShN-1.-float(i);pa=j<.5?uShC:(j<1.5?uShC2:uShC3);}}}
    if(uHemOn>.5&&y<uY.y+.028)pa=uHem;
    float nx0=uSNumS>.5?.095:-.185,ex0=uSNumS>.5?-.185:.095;
    if(uSNumOn>.5&&vB.z>0.&&x>nx0&&x<nx0+.09&&y>.66&&y<.75){vec4 n=texture2D(uSNum,vec2((x-nx0)/.09,(y-.66)/.09));pa=mix(pa,n.rgb,n.a);}
    if(uSEmbOn>.5&&vB.z>0.&&x>ex0&&x<ex0+.09&&y>.66&&y<.75){vec4 c=texture2D(uCrest,vec2((x-ex0)/.09,(y-.66)/.09));pa=mix(pa,c.rgb,c.a);}
    vec3 so=uSo;
    if(uSoN>3.5)so=mix(uSo,uSoC,step(.5,fract(y*22.)));
    else if(uSoN>.5){for(int i=0;i<3;i++){if(float(i)>=uSoN)break;float c=uY.z-.06-float(i)*.022;if(abs(y-c)<.006)so=i==0?uSoC:(i==1?uSoC2:uSoC3);}}
    if(uCanoOn>.5&&y>uY.z-.04)so=uCano;
    float zKn=uKneeOn*step(uY.z,y)*step(y,uY.y);
    vec3 kit=sh*zSh+pa*zPa+so*zSo+uKnee*zKn;float z=clamp(zSh+zPa+zSo+zKn,0.,1.);
    if(uDbg>.5)kit=zSh*(sl?vec3(1,1,0):vec3(1,0,0))+zPa*vec3(0,1,0)+zSo*vec3(0,0,1);
    float zCl=clamp(zSh+zPa,0.,1.);wm=max(wm,zCl*smoothstep(.025,.06,lum)*(1.-smoothstep(.3,.5,sat)));
    float shd=pow(clamp(lum/uWr,0.,1.1),.75);shd=max(shd,zCl*.42);
    diffuseColor.rgb=mix(tx,kit*shd,wm*z);`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.86,wm*z);');
 };
 m.customProgramCacheKey=()=>'eqkit';return m;};
EQ3.gkMat=(map,p)=>{const g=GKC[p.team].eq,GU=EQ3.gu[p.team]||(EQ3.gu[p.team]=EQ3.gkU(g,p.team));
 const U=Object.assign({},GU);EQ3.tex(U,p,g,true);
 const m=new THREE.MeshStandardMaterial({map,roughness:.72,metalness:0});m.userData.U=U;m.userData.eq=2;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vB;').replace('#include <begin_vertex>','#include <begin_vertex>\nvB=position*.01;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vB;uniform sampler2D uNum,uName,uCrest;uniform vec3 uA,uPad,uSh,uGl,uCh;uniform float uWr,uTop;uniform vec4 uG,uNumR,uNameR,uCrestR;')
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 tx=diffuseColor.rgb;float mx=max(tx.r,max(tx.g,tx.b)),mn=min(tx.r,min(tx.g,tx.b));
    float lum=dot(tx,vec3(.2126,.7152,.0722)),sat=(mx-mn)/max(mx,.001);
    float wm=smoothstep(.06,.16,lum)*(1.-smoothstep(.35,.55,sat));
    float y=vB.y,ax=abs(vB.x);
    float zGl=step(uG.w,ax)*step(1.,y),zSh=step(uG.x,y)*step(y,uTop)*(1.-zGl)*(1.-step(ax,uCh.x)*step(uCh.y,y)*step(uCh.z,vB.z)),zPa=step(uG.y,y)*step(y,uG.x),zPd=step(uG.z,y)*step(y,uG.y);
    vec3 sh=uA;
    if(vB.z<0.&&ax<uNumR.x&&y>uNumR.y&&y<uNumR.z){vec4 n=texture2D(uNum,vec2((uNumR.x-vB.x)/(2.*uNumR.x),(y-uNumR.y)/(uNumR.z-uNumR.y)));sh=mix(sh,n.rgb,n.a);}
    if(vB.z<0.&&ax<uNameR.x&&y>uNameR.y&&y<uNameR.z){vec4 n=texture2D(uName,vec2((uNameR.x-vB.x)/(2.*uNameR.x),(y-uNameR.y)/(uNameR.z-uNameR.y)));sh=mix(sh,n.rgb,n.a);}
    if(vB.z>.04&&vB.x>uCrestR.x&&vB.x<uCrestR.y&&y>uCrestR.z&&y<uCrestR.w){vec4 c=texture2D(uCrest,vec2((vB.x-uCrestR.x)/(uCrestR.y-uCrestR.x),(y-uCrestR.z)/(uCrestR.w-uCrestR.z)));sh=mix(sh,c.rgb,c.a);}
    vec3 kit=sh*zSh+uSh*zPa+uPad*zPd+uGl*zGl;float z=clamp(zSh+zPa+zPd+zGl,0.,1.);
    float shd=pow(clamp(lum/uWr,0.,1.1),.75);
    diffuseColor.rgb=mix(tx,kit*shd,wm*z);`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.8,wm*z);');
 };
 m.customProgramCacheKey=()=>'eqgk';return m;};
{const _k=MX.kitMat,_g=MX.gkMat;
 MX.kitMat=(map,p)=>TEAM[p.team]&&TEAM[p.team].eq?EQ3.mat(map,p):_k(map,p);
 MX.gkMat=(map,p)=>GKC[p.team]&&GKC[p.team].eq?EQ3.gkMat(map,p):_g(map,p);}
// equipas: quem tem equipamento do editor veste-o; o visitante veste o alternativo quando as cores chocam
EQ3.use=(t,k)=>{Object.assign(TEAM[t],{shirt:'s',a:k.a,b:k.b||k.a,slv:k.mangas||k.a,shorts:k.cal.c,sock:k.mei.c,sock2:k.mei.cano||k.mei.c,num:k.num,ns:k.numC||EQ3.ink(k.num),eq:k});};
{const H=PAV.team||PAV.club,A=PAV.awayClub;
 const hk=H&&H.eq?EQ3.full(H.eq,H):null,ak=A&&A.eq?EQ3.full(A.eq,A):null;
 EQ3.home=hk;EQ3.away=ak;EQ3.alt=false;
 if(hk)EQ3.use(1,hk.m);
 if(ak){EQ3.alt=EQ3.near(TEAM[1].a,ak.m.a);EQ3.use(0,EQ3.alt?ak.alt:ak.m);CFG.clash=false;}
 else if(hk)CFG.clash=EQ3.near(hk.m.a,TEAM[0].a);
 // guarda-redes: a cor do editor se não for parecida com as camisolas das duas equipas nem com o outro guarda-redes;
 // senão a primeira cor da lista que não choque (o resto do equipamento do editor fica)
 const gk=(g,avoid)=>{const c=EQ3.gkPick(g.cam,avoid);return {a:c,b:'#111111',eq:c===g.cam?g:{...g,cam:c,can:c}};};
 if(hk)GKC[1]=gk(hk.gk,[TEAM[0].a,TEAM[1].a]);
 if(ak)GKC[0]=gk(ak.gk,[TEAM[0].a,TEAM[1].a,GKC[1].a]);
 else if(hk&&EQ3.near(GKC[0].a,GKC[1].a))GKC[0]={...GKC[0],a:EQ3.gkPick(GKC[0].a,[TEAM[0].a,TEAM[1].a,GKC[1].a])};}
// depois do jogo3d.js: M3.tex (número e nome de cada boneco) com as letras do editor
EQ3.after=()=>{const _t=M3.tex;M3.tex=p=>{const o=p.o,k=p.gk?(GKC[p.team]&&GKC[p.team].eq):(TEAM[p.team]&&TEAM[p.team].eq);
 if(!k||!o||!o.root)return _t(p);const seen=new Set();
 o.root.traverse(m=>{if(!m.isMesh||!m.material||!m.material.userData||!m.material.userData.eq||seen.has(m.material))return;seen.add(m.material);EQ3.retex(m.material,p,k,!!p.gk);});};};
