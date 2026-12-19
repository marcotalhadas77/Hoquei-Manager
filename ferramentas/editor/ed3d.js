// ===== Editor de equipamentos · boneco 3D do jogo (mesmo modelo e mesma pintura por zonas do jogo, mais as zonas novas) =====
// Feito a partir da prévia aprovada (versoes/previa_editor_equipamentos.html). Usado por ferramentas/editor/fazer_editor.py.
const E3={ok:false,rot:0,drag:null};
const b64=b=>Uint8Array.from(atob(b),c=>c.charCodeAt(0)).buffer;
E3.smooth=geo=>{const p=geo.attributes.position,n=p.count,ix=geo.index?geo.index.array:null,T=ix?ix.length:n;
 const key=new Int32Array(n),ids=new Map();let k=0;
 for(let i=0;i<n;i++){const s=Math.round(p.getX(i)*50)+'|'+Math.round(p.getY(i)*50)+'|'+Math.round(p.getZ(i)*50);let v=ids.get(s);if(v==null){v=k++;ids.set(s,v);}key[i]=v;}
 const acc=new Float32Array(k*3),A=new THREE.Vector3(),B=new THREE.Vector3(),C=new THREE.Vector3();
 for(let t=0;t<T;t+=3){const a=ix?ix[t]:t,b=ix?ix[t+1]:t+1,c=ix?ix[t+2]:t+2;A.fromBufferAttribute(p,a);B.fromBufferAttribute(p,b);C.fromBufferAttribute(p,c);
  C.sub(B);A.sub(B);C.cross(A);for(const v of [a,b,c]){const q=key[v]*3;acc[q]+=C.x;acc[q+1]+=C.y;acc[q+2]+=C.z;}}
 const out=new Float32Array(n*3);for(let i=0;i<n;i++){const q=key[i]*3;A.set(acc[q],acc[q+1],acc[q+2]).normalize();out[i*3]=A.x;out[i*3+1]=A.y;out[i*3+2]=A.z;}
 geo.setAttribute('normal',new THREE.BufferAttribute(out,3));};
E3.load=k=>{const g=new THREE.FBXLoader().parse(b64(MXB[k]),'');let map=null;
 g.traverse(o=>{if(o.isMesh){if(!o.geometry.attributes.normal)E3.smooth(o.geometry);const m=Array.isArray(o.material)?o.material[0]:o.material;map=m.map;if(map){map.encoding=THREE.sRGBEncoding;map.anisotropy=8;}o.castShadow=true;o.frustumCulled=false;}});
 g.userData.map=map;return g;};
const cnv2=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')];};
const TX=c=>{const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=8;return t;};
function numTex(n,o){const [c,g]=cnv2(256,256);g.font='900 200px Archivo, "Arial Black", Arial';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
 const oc=o.oc||ink(o.fill);
 if(o.st==='duplo'){g.lineWidth=34;g.strokeStyle=o.fill;g.strokeText(n,128,140);g.lineWidth=17;g.strokeStyle=oc;g.strokeText(n,128,140);}
 else if(o.st!=='sem'){g.lineWidth=14;g.strokeStyle=oc;g.strokeText(n,128,140);}
 g.fillStyle=o.fill;g.fillText(n,128,140);return c;}
function nameTex(s,fill,o){o=o||{};const [c,g]=cnv2(512,120);g.textAlign='center';g.textBaseline='middle';let f=84;g.font=`800 ${f}px Archivo, Arial`;while(g.measureText(s).width>470&&f>10){f-=2;g.font=`800 ${f}px Archivo, Arial`;}
 g.lineJoin='round';const oc=o.oc||ink(fill);
 if(o.st==='duplo'){g.lineWidth=12;g.strokeStyle=fill;g.strokeText(s,256,64);g.lineWidth=6;g.strokeStyle=oc;g.strokeText(s,256,64);}
 else if(o.st!=='sem'){g.lineWidth=6;g.strokeStyle=oc;g.strokeText(s,256,64);}
 g.fillStyle=fill;g.fillText(s,256,64);return c;}
function smallNum(n,fill){const [c,g]=cnv2(128,128);g.font='900 96px Archivo, "Arial Black", Arial';g.textAlign='center';g.textBaseline='middle';g.fillStyle=fill;g.fillText(n,64,70);return c;}
E3.blank=TX(cnv2(4,4)[0]);
// troca a textura do número/nome e liberta a anterior (cada escolha desenha uma nova)
E3.sw=(u,t)=>{const o=u.value;if(o&&o!==E3.blank&&!Object.values(E3.crestTex).includes(o))o.dispose();u.value=t;};
E3.crestTex={};
E3.crest=(src,flag)=>new Promise(res=>{if(!src)return res(E3.blank);if(E3.crestTex[src])return res(E3.crestTex[src]);const im=new Image();im.onload=()=>{const [c,g]=cnv2(256,256);
  if(flag){const h=256*im.height/im.width;g.drawImage(im,0,(256-h)/2,256,h);}else{const s=Math.min(256/im.width,256/im.height);g.drawImage(im,(256-im.width*s)/2,(256-im.height*s)/2,im.width*s,im.height*s);}
  res(E3.crestTex[src]=TX(c));};im.onerror=()=>res(E3.blank);im.src=src;});
const C3=c=>new THREE.Color(c||'#000000');
// zonas (metros, boneco de pé como no jogo): camisola desde .955, calções .62–.955, meias .27–.47; manga a partir de |x| .215 e acaba em .365
E3.U={uA:{value:C3('#c00')},uB:{value:C3('#fff')},uSlv:{value:C3('#c00')},uSlvOn:{value:0},uMode:{value:0},uRw:{value:1},uMp:{value:0},uInv:{value:0},uLg:{value:.006},uCbN:{value:0},uOmbW:{value:.006},uBmN:{value:0},uBmW:{value:.012},uBmP:{value:0},uBmC:{value:C3('#fff')},uMn:{value:1},uFnOn:{value:0},uFnR:{value:new THREE.Vector4(-.14,-.05,1.30,1.39)},uSNumS:{value:0},uGdH:{value:0},uGdC:{value:1.19},uGdW:{value:.22},uLdN:{value:0},uLdW:{value:.008},uLdC:{value:C3('#fff')},uCbW:{value:.04},uCbF:{value:0},uCb0:{value:C3('#f2c200')},uCb1:{value:C3('#1b3f9c')},uCb2:{value:C3('#fff')},uFx:{value:1},uFw:{value:.063},uFn:{value:1},uBackPlain:{value:0},
 uGol:{value:C3('#fff')},uGolOn:{value:0},uGolW:{value:.028},uOmbN:{value:0},uOmbM:{value:0},uOmbC:{value:C3('#fff')},uPun:{value:C3('#fff')},uPunOn:{value:0},uPun2:{value:C3('#fff')},uPun2On:{value:0},uB2:{value:C3('#fff')},uB3:{value:C3('#fff')},uLdC2:{value:C3('#fff')},uLdC3:{value:C3('#fff')},uBmC2:{value:C3('#fff')},uBmC3:{value:C3('#fff')},uOmbC2:{value:C3('#fff')},uOmbC3:{value:C3('#fff')},uShC2:{value:C3('#fff')},uShC3:{value:C3('#fff')},uSoC2:{value:C3('#fff')},uSoC3:{value:C3('#fff')},
 uBox:{value:0},uBoxR:{value:0},uBoxC:{value:C3('#fff')},uBoxS:{value:new THREE.Vector4(.1,1.2,.1,.01)},
 uNumR:{value:new THREE.Vector4(.12,1.10,1.33,0)},uNameR:{value:new THREE.Vector4(.15,1.345,1.41,0)},uCrestR:{value:new THREE.Vector4(.05,.14,1.30,1.39)},
 uNum:{value:E3.blank},uName:{value:E3.blank},uCrest:{value:E3.blank},uSNum:{value:E3.blank},uSNumOn:{value:0},uSEmbOn:{value:0},uKnee:{value:C3('#fff')},uKneeOn:{value:0},
 uSh:{value:C3('#fff')},uShN:{value:0},uShC:{value:C3('#fff')},uHem:{value:C3('#fff')},uHemOn:{value:0},
 uSo:{value:C3('#c00')},uCano:{value:C3('#fff')},uCanoOn:{value:0},uSoN:{value:0},uSoC:{value:C3('#fff')},
 uY:{value:new THREE.Vector4(.955,.62,.47,.27)},uSl:{value:.215},uSE:{value:.365},uArmC:{value:new THREE.Vector4(1.414,-.046,1.419,-.042)},uAL:{value:new Array(16).fill(.34)},uAR:{value:new Array(16).fill(.355)},uNeckC:{value:new THREE.Vector3(.01,-.0165,.075)},uRe:{value:new Array(24).fill(.072)},uHe:{value:new Array(24).fill(1.5)},uWr:{value:.8},uDbg:{value:0}};
E3.kitMat=map=>{const m=new THREE.MeshStandardMaterial({map,roughness:.72,metalness:0});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,E3.U);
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
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.86,wm*z);');};
 m.customProgramCacheKey=()=>'edkit';return m;};
// guarda-redes novo do jogo (V6.84): camisola, calças, caneleiras, luvas pretas, queixo do capacete branco
E3.G={uA:{value:C3('#f2b21b')},uSh:{value:C3('#111')},uPad:{value:C3('#f2b21b')},uGl:{value:C3('#111')},uNum:{value:E3.blank},uName:{value:E3.blank},uCrest:{value:E3.blank},
 uG:{value:new THREE.Vector4(.86,.76,.05,.485)},uTop:{value:1.53},uCh:{value:new THREE.Vector3(.1,1.435,.105)},
 uNumR:E3.U.uNumR,uNameR:E3.U.uNameR,uCrestR:E3.U.uCrestR,uWr:E3.U.uWr};
E3.gkMat=map=>{const m=new THREE.MeshStandardMaterial({map,roughness:.72,metalness:0});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,E3.G);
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
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.8,wm*z);');};
 m.customProgramCacheKey=()=>'edgk';return m;};
// braços para baixo (o modelo vem em T): roda o braço à volta do eixo da frente até a mão descer
E3.armsDown=(root,ang)=>{root.updateMatrixWorld(true);const B={};root.traverse(o=>{if(o.isBone)B[o.name.replace(/^mixamorig:?_?/,'')]=o;});
 for(const s of ['Left','Right']){const arm=B[s+'Arm'],hand=B[s+'Hand'];if(!arm||!hand)continue;
  const try1=sg=>{const q0=arm.quaternion.clone();const ax=new THREE.Vector3(0,0,1);const pw=new THREE.Quaternion();arm.parent.getWorldQuaternion(pw);ax.applyQuaternion(pw.clone().invert());
   arm.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(ax,sg*ang));root.updateMatrixWorld(true);const y=new THREE.Vector3().setFromMatrixPosition(hand.matrixWorld).y;arm.quaternion.copy(q0);root.updateMatrixWorld(true);return y;};
  const sg=try1(1)<try1(-1)?1:-1;const ax=new THREE.Vector3(0,0,1);const pw=new THREE.Quaternion();arm.parent.getWorldQuaternion(pw);ax.applyQuaternion(pw.clone().invert());
  arm.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(ax,sg*ang));root.updateMatrixWorld(true);}};
E3.neckOf=g=>{try{const map=g.userData.map,img=map.image;let m;g.traverse(o=>{if(o.isMesh)m=o;});const [c,x]=cnv2(img.width,img.height);x.drawImage(img,0,0);const D=x.getImageData(0,0,img.width,img.height).data;
 const P=m.geometry.attributes.position,U=m.geometry.attributes.uv,lin=v=>{v/=255;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);},sm=(a,b,v)=>{const t=Math.min(1,Math.max(0,(v-a)/(b-a)));return t*t*(3-2*t);};
 const CX=E3.U.uNeckC.value.x,CZ=E3.U.uNeckC.value.y,R=new Array(24).fill(9),Hh=new Array(24).fill(-1);
 for(let i=0;i<P.count;i++){const y=P.getY(i)*.01;if(y<1.40||y>1.62)continue;const X=P.getX(i)*.01,Z=P.getZ(i)*.01,rr=Math.hypot(X-CX,Z-CZ);if(rr>.16)continue;
  const px=Math.min(img.width-1,Math.max(0,Math.floor(U.getX(i)*img.width))),py=Math.min(img.height-1,Math.max(0,Math.floor((1-U.getY(i))*img.height))),q=(py*img.width+px)*4;
  const r=lin(D[q]),gg=lin(D[q+1]),b=lin(D[q+2]),mx=Math.max(r,gg,b),mn=Math.min(r,gg,b),lum=.2126*r+.7152*gg+.0722*b,sat=(mx-mn)/Math.max(mx,.001);
  if(sm(.06,.16,lum)*(1-sm(.35,.55,sat))<.6)continue;let th=Math.atan2(X-CX,Z-CZ);if(th<0)th+=2*Math.PI;const k=Math.round(th/(2*Math.PI/24))%24;if(rr<R[k])R[k]=rr;if(y>Hh[k])Hh[k]=y;}
 const sm3=a=>a.map((v,k)=>(a[(k+23)%24]+2*v+a[(k+1)%24])/4);
 // simétrica (esquerda = direita) e lisa: raio pelo espelho, altura por uma curva suave (sem bico atrás)
 const Rs=R.map((v,k)=>(v+R[(24-k)%24])/2);let A=0,B=0,C=0;Hh.forEach((v,k)=>{const t=k*Math.PI/12;A+=v/24;B+=v*Math.cos(t)/12;C+=v*Math.cos(2*t)/12;});
 E3.U.uRe.value=sm3(sm3(Rs));E3.U.uHe.value=Hh.map((v,k)=>{const t=k*Math.PI/12;return A+B*Math.cos(t)+C*Math.cos(2*t);});}catch(e){console.error(e);}};
E3.armOf=g=>{try{const img=g.userData.map.image;let m;g.traverse(o=>{if(o.isMesh)m=o;});const [c,x]=cnv2(img.width,img.height);x.drawImage(img,0,0);const D=x.getImageData(0,0,img.width,img.height).data;
 const P=m.geometry.attributes.position,U=m.geometry.attributes.uv,lin=v=>{v/=255;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);},sm=(a,b,v)=>{const t=Math.min(1,Math.max(0,(v-a)/(b-a)));return t*t*(3-2*t);};
 const S={L:{sh:[],sk:[]},R:{sh:[],sk:[]}};
 for(let i=0;i<P.count;i++){const X=P.getX(i)*.01,y=P.getY(i)*.01,Z=P.getZ(i)*.01,ax=Math.abs(X);if(ax<.26||ax>.46||y<1.28||y>1.62)continue;
  const px=Math.min(img.width-1,Math.max(0,Math.floor(U.getX(i)*img.width))),py=Math.min(img.height-1,Math.max(0,Math.floor((1-U.getY(i))*img.height))),q=(py*img.width+px)*4;
  const r=lin(D[q]),gg=lin(D[q+1]),b=lin(D[q+2]),mx=Math.max(r,gg,b),mn=Math.min(r,gg,b),lum=.2126*r+.7152*gg+.0722*b,sat=(mx-mn)/Math.max(mx,.001),wm=sm(.06,.16,lum)*(1-sm(.35,.55,sat));
  const s=S[X<0?'L':'R'];if(wm>.6)s.sh.push([ax,y,Z]);else if(wm<.2&&ax<.42)s.sk.push([ax,y,Z]);}
 const C=E3.U.uArmC.value,out={};
 for(const k of ['L','R']){const s=S[k];if(!s.sk.length)continue;const cy=s.sk.reduce((a,p)=>a+p[1],0)/s.sk.length,cz=s.sk.reduce((a,p)=>a+p[2],0)/s.sk.length;
  const E=new Array(16).fill(0);for(const p of s.sh){let f=Math.atan2(p[2]-cz,p[1]-cy);if(f<0)f+=2*Math.PI;const b=Math.round(f/(2*Math.PI/16))%16;if(p[0]>E[b])E[b]=p[0];}
  for(let n=0;n<16;n++)if(!E[n]){let a=1;while(!E[(n+a)%16]&&a<8)a++;E[n]=E[(n+a)%16]||.35;}
  const sm3=a=>a.map((v,i)=>(a[(i+15)%16]+2*v+a[(i+1)%16])/4);out[k]=sm3(sm3(E));if(k==='L'){C.x=cy;C.y=cz;}else{C.z=cy;C.w=cz;}}
 if(out.L)E3.U.uAL.value=out.L;if(out.R)E3.U.uAR.value=out.R;}catch(e){console.error(e);}};
E3.init=async()=>{const host=$('game');host.innerHTML='<div class="none" style="color:#8a93a6">A preparar o boneco 3D…</div>';
 await new Promise(r=>setTimeout(r,30));
 const R=new THREE.WebGLRenderer({antialias:true,alpha:true});R.outputEncoding=THREE.sRGBEncoding;R.setPixelRatio(Math.min(2,devicePixelRatio));R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
 R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=.95;
 const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(26,1,.1,50);cam.position.set(0,1.0,7.2);cam.lookAt(0,.86,0);
 S.add(new THREE.HemisphereLight(0xdde6ff,0x2a2f3a,.95));const dl=new THREE.DirectionalLight(0xffffff,1.25);dl.position.set(2.5,5,4.5);dl.castShadow=true;dl.shadow.mapSize.set(2048,2048);
 Object.assign(dl.shadow.camera,{left:-3,right:3,top:3,bottom:-1,near:.5,far:20});S.add(dl);const fl=new THREE.DirectionalLight(0xbfd0ff,.45);fl.position.set(-3,2,-4);S.add(fl);
 const fl2=new THREE.Mesh(new THREE.CircleGeometry(2.6,64),new THREE.ShadowMaterial({opacity:.35}));fl2.rotation.x=-Math.PI/2;fl2.receiveShadow=true;S.add(fl2);
 const jb=E3.load('jogador'),gb=E3.load('gk');const mk=(base,mat,x,ry)=>{const r=THREE.SkeletonUtils.clone(base);r.scale.setScalar(.01);r.traverse(o=>{if(o.isMesh){o.material=mat;o.castShadow=true;}});
  E3.armsDown(r,1.15);const g=new THREE.Group();g.add(r);g.position.x=x;g.rotation.y=ry;S.add(g);return g;};
 for(let i=0;i<60&&!(jb.userData.map&&jb.userData.map.image&&jb.userData.map.image.width);i++)await new Promise(r=>setTimeout(r,50));E3.neckOf(jb);E3.armOf(jb);
 const km=SP96.inject(E3.kitMat(jb.userData.map),E3.SPU=SP96.U()),gm=SP96.inject(E3.gkMat(gb.userData.map),E3.SPG=SP96.U());
 E3.pl=[mk(jb,km,-.62,0),mk(jb,km,.62,Math.PI)];E3.gk=[mk(gb,gm,-.62,0),mk(gb,gm,.62,Math.PI)];
 host.innerHTML='';host.appendChild(R.domElement);R.domElement.style.cssText='width:100%;height:100%;display:block;cursor:grab;touch-action:none';
 const size=()=>{const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;R.setSize(w,h,false);cam.aspect=w/h;const t=Math.tan(cam.fov/2*Math.PI/180)*2,d=Math.max(2.08/t,2.55/(t*cam.aspect));cam.position.set(0,.98,d);cam.lookAt(0,.9,0);cam.updateProjectionMatrix();};
 new ResizeObserver(size).observe(host);size();
 R.domElement.addEventListener('pointerdown',e=>{E3.drag={x:e.clientX,r:E3.rot};R.domElement.setPointerCapture(e.pointerId);R.domElement.style.cursor='grabbing';});
 R.domElement.addEventListener('pointermove',e=>{if(E3.drag)E3.rot=E3.drag.r+(e.clientX-E3.drag.x)*.01;});
 R.domElement.addEventListener('pointerup',()=>{E3.drag=null;R.domElement.style.cursor='grab';});
 E3.R=R;E3.S=S;E3.cam=cam;E3.ok=true;E3.apply();
 const loop=()=>{const gk=tab==='gk';for(const g of E3.pl)g.visible=!gk;for(const g of E3.gk)g.visible=gk;
  if(E3.spin&&!E3.drag)E3.rot+=.006;E3.pl[0].rotation.y=E3.gk[0].rotation.y=E3.rot;E3.pl[1].rotation.y=E3.gk[1].rotation.y=Math.PI+E3.rot;
  R.render(S,cam);requestAnimationFrame(loop);};loop();};
const SC=(u,h)=>u.value.set(h).convertSRGBToLinear();
E3.apply=async()=>{if(!E3.ok)return;const c=C_(),K=kitOf(cur),U=E3.U;{const gk=tab==='gk';for(const g of E3.pl)g.visible=!gk;for(const g of E3.gk)g.visible=gk;}
 const crest=await E3.crest(c.crest,c.t==='nt');
 if(tab==='gk'){const g=K.gk,G=E3.G;SC(G.uA,g.cam);SC(G.uSh,g.cal);SC(G.uPad,g.can);G.uCrest.value=crest;
  E3.sw(G.uNum,TX(numTex('1',{fill:g.num,st:g.numS||'simples',oc:g.numC})));E3.sw(G.uName,TX(nameTex('SILVA',g.num,{st:g.nomeS||'simples',oc:g.nomeC})));U.uNumR.value.set(.12,1.10,1.33,0);E3.sp(c,K);return;}
 const k=tab==='alt'?K.alt:K.m;
 SC(U.uA,k.a);SC(U.uB,k.b||k.a);SC(U.uB2,k.b2||k.b||k.a);SC(U.uB3,k.b3||k.b||k.a);U.uMode.value={lisa:0,riscas:1,listas:2,metade:3,faixa1:4,faixa2:4,meio:5,meio2:5,meio3:5,linv:6,linh:8,linx:9,degrade:10}[k.d];U.uMn.value=k.d==='meio3'?3:k.d==='meio2'?2:1;{const nf=k.nf||'nao';U.uFnOn.value=nf==='nao'?0:1;if(nf==='meio')U.uFnR.value.set(-.045,.045,1.27,1.36);else U.uFnR.value.set(-.14,-.05,1.30,1.39);}{const gd=k.gd||{};U.uGdH.value=gd.dir==='h'?1:0;U.uGdC.value=gd.dir==='h'?0:{cima:1.30,meio:1.19,baixo:1.08}[gd.onde||'meio'];U.uGdW.value=(gd.dir==='h'?{curta:.06,media:.16,longa:.3}:{curta:.08,media:.22,longa:.42})[gd.w||'media'];}U.uRw.value={est:.6,med:1,lar:1.5}[k.rw||'med'];U.uMp.value={meio:0,esq:-1,dir:1,dois:2}[k.mp||'meio'];U.uInv.value=k.inv?1:0;U.uLg.value=k.lg==='grossa'?.011:.006;
 {const ld=k.lado||{n:0};U.uLdN.value=ld.n||0;U.uLdW.value={fina:.005,media:.008,larga:.012,muito:.024}[ld.w||'media'];SC(U.uLdC,ld.c||'#ffffff');SC(U.uLdC2,ld.c2||ld.c||'#ffffff');SC(U.uLdC3,ld.c3||ld.c||'#ffffff');}
 {const pe=k.pe||{n:0};U.uCbN.value=pe.n||0;if(pe.n){SC(U.uCb0,pe.c[0]);SC(U.uCb1,pe.c[1]);SC(U.uCb2,pe.c[2]);}U.uCbW.value={fina:.026,media:.04,larga:.06}[pe.w||'media'];U.uCbF.value=pe.f==='frente'?1:0;}U.uFn.value=k.d==='faixa2'?2:1;
 U.uFx.value=k.faixa.dir==='d'?-1:1;U.uFw.value={fina:.036,media:.063,larga:.095}[k.faixa.w];U.uBackPlain.value=k.costas==='lisa'?1:0;
 U.uSlvOn.value=k.mangas?1:0;if(k.mangas)SC(U.uSlv,k.mangas);
 U.uGolOn.value=k.gola.c?1:0;if(k.gola.c)SC(U.uGol,k.gola.c);U.uGolW.value={fina:.018,media:.028,larga:.04}[k.gola.w||'media'];
 U.uOmbN.value=k.ombros.n;U.uOmbW.value={fina:.006,media:.012,grossa:.022,faixa:.042}[k.ombros.w||'fina'];U.uOmbM.value=k.ombros.modo==='volta'?1:0;SC(U.uOmbC,k.ombros.c);SC(U.uOmbC2,k.ombros.c2||k.ombros.c);SC(U.uOmbC3,k.ombros.c3||k.ombros.c);
 {const bm=k.bm||{n:0};U.uBmN.value=bm.n||0;U.uBmW.value={fina:.006,media:.012,larga:.022,muito:.034}[bm.w||'media'];U.uBmP.value={punho:0,meio:1,ombro:2}[bm.onde||'punho'];SC(U.uBmC,bm.c||'#ffffff');SC(U.uBmC2,bm.c2||bm.c||'#ffffff');SC(U.uBmC3,bm.c3||bm.c||'#ffffff');}
 U.uPunOn.value=k.punho?1:0;if(k.punho)SC(U.uPun,k.punho);U.uPun2On.value=k.punho2?1:0;if(k.punho2)SC(U.uPun2,k.punho2);
 const z=NSZ[k.numZ||'medio'];U.uNumR.value.set(.12*z,1.215-.115*z,1.215+.115*z,0);
 E3.sw(U.uNum,TX(numTex('10',{fill:k.num,st:k.numS||'simples',oc:k.numC})));E3.sw(U.uName,TX(nameTex('NOME',k.nome||k.num,{st:k.nomeS||'simples',oc:k.nomeC})));
 const bx=k.cx||{f:'nao'};U.uBox.value=bx.f==='nao'?0:1;SC(U.uBoxC,bx.c||'#ffffff');
 {const nw=.03*z*2*.62+.012,dh=.115*z*.62;// meia largura dos algarismos e meia altura (≈ como o desenho)
  if(bx.f==='tudo'){const hx=Math.max(.118,.105*z+.02),y0=1.215-dh-.03,y1=1.435;U.uBoxS.value.set(hx,(y0+y1)/2,(y1-y0)/2,bx.r==='redonda'?.03:.004);}
  else if(bx.f==='num'){const hx=.105*z+.018,hy=dh+.028;U.uBoxS.value.set(hx,1.215,hy,bx.r==='redonda'?.03:.004);}}
 U.uCrest.value=crest;
 SC(U.uSh,k.cal.c);U.uShN.value=k.cal.risca.n;SC(U.uShC,k.cal.risca.c);SC(U.uShC2,k.cal.risca.c2||k.cal.risca.c);SC(U.uShC3,k.cal.risca.c3||k.cal.risca.c);U.uHemOn.value=k.cal.bainha?1:0;if(k.cal.bainha)SC(U.uHem,k.cal.bainha);
 U.uSEmbOn.value=k.cal.emb===false?0:1;U.uSNumS.value=k.cal.numL==='d'?1:0;U.uKneeOn.value=k.joe?1:0;if(k.joe)SC(U.uKnee,k.joe);U.uSNumOn.value=k.cal.num?1:0;if(k.cal.num)E3.sw(U.uSNum,TX(smallNum('10',k.cal.numC||ink(k.cal.c))));
 SC(U.uSo,k.mei.c);U.uCanoOn.value=k.mei.cano?1:0;if(k.mei.cano)SC(U.uCano,k.mei.cano);U.uSoN.value=k.mei.riscas.n==='todas'?4:k.mei.riscas.n;SC(U.uSoC,k.mei.riscas.c);SC(U.uSoC2,k.mei.riscas.c2||k.mei.riscas.c);SC(U.uSoC3,k.mei.riscas.c3||k.mei.riscas.c);E3.sp(c,K);};
// V6.96 · patrocínio de exemplo no boneco (peito e costas dos calções; guarda-redes no peito) com a cor escolhida (patro.js)
E3.spSeq=0;
E3.sp=async(c,K)=>{const P=E3.SPU,G=E3.SPG;if(!P||!G)return;const seq=++E3.spSeq;
 const T=E3.SPT||(E3.SPT={c:SP96.tex(SP96.CW),s:SP96.tex(SP96.SW),g:SP96.tex(SP96.CW)});
 if(!c||c.t!=='cl'){P.uSpCo.value=P.uSpSo.value=G.uSpCo.value=G.uSpSo.value=0;return;}
 const ex=spEx(c),k=tab==='alt'?K.alt:K.m,o=SP96.modes(SP96.ofEd(k),k.sp),og=SP96.gkMode(K.gk.cam,SP96.ofEd(K.m));
 const [i1,i2]=await Promise.all([SP96.img(ex[0][1]),SP96.img(ex[1][1])]);if(seq!==E3.spSeq)return;
 SP96.draw(T.c.image,o.c,i1,ex[0][0]);SP96.draw(T.s.image,o.s,i2,ex[1][0]);SP96.draw(T.g.image,og,i1,ex[0][0]);
 T.c.needsUpdate=T.s.needsUpdate=T.g.needsUpdate=true;
 P.uSpC.value=T.c;P.uSpS.value=T.s;P.uSpCo.value=1;P.uSpSo.value=1;G.uSpC.value=T.g;G.uSpCo.value=1;G.uSpSo.value=0;};
