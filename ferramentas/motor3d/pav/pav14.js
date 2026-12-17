// ===================== pavilhão especial: HC Braga — Pavilhão das Goladas, feito pelas fotos do utilizador =====================
// Fotos 146–150 (16/12/2026). Pavilhão novo e claro: só duas bancadas, as duas com cadeiras azuis em degraus de betão claro — uma no lado
// comprido de lá (com a parede das janelas de lamelas e dois painéis) e outra no topo da esquerda (atrás da baliza, painéis na parede, túnel
// azul com o emblema no canto do lado das câmaras). Do lado das câmaras não há bancada: parede cinzenta com o recanto da mesa e, por cima,
// galeria com vidro, cadeiras azuis soltas, colunas brancas, painéis de contraplacado e uma sala envidraçada. Topo da direita: parede branca
// com rodapé cinzento, ecrã com o resultado e caixa azul no canto. Teto bege com claraboias em faixas, treliças de aço cinzentas e campânulas
// redondas. Piso de tábuas claras: basquetebol a branco, hóquei a azul, andebol a amarelo; fora da pista parquet castanho. Tabelas de
// contraplacado claro com a publicidade em branco por cima. Redes pretas atrás das balizas. Painéis com os patrocinadores do jogo (não os das fotos).
{
const O={SD:.85,CY:10.8,EAVE:8.6,GZ:13.6,GB:3.0};
O.dO=s=>.3+s.rows*O.SD;O.dd=i=>.3+i*O.SD+O.SD/2;O.y=(s,i)=>s.b+i*s.sh;O.top=s=>O.y(s,s.rows-1);
{const N1={id:'N',o:[0,-1],fr:11.6,rows:6,b:.7,sh:.42,span:21,sec:[[-21,-11.25],[-10.15,-.55],[.55,10.15],[11.25,21]],gaps:[[-11.25,-10.15],[-.55,.55],[10.15,11.25]]},
  W1={id:'Wt',o:[-1,0],fr:22.4,rows:7,b:.7,sh:.42,span:10.5,sec:[[-10.5,-.55],[.55,10.5]],gaps:[[-.55,.55]]},
  E1={id:'E',o:[1,0],fr:22.4,rows:6,b:.7,sh:.42,span:10.5,sec:[[-10.5,-.55],[.55,10.5]],gaps:[[-.55,.55]]},
  G1={id:'S',o:[0,1],fr:O.GZ,rows:2,b:O.GB,sh:0,span:21,sec:[[-21,1.2],[8.8,21]],gaps:[],gal:1}  // na galeria x = −a: a sala envidraçada (x −8,6…−1,4) fica entre as duas secções;
 O.LOW=[N1,W1,E1,G1];}
O.ZN=O.LOW[0].fr+O.dO(O.LOW[0])+.4;O.XW=O.LOW[1].fr+O.dO(O.LOW[1])+.4;O.XE=O.LOW[2].fr+O.dO(O.LOW[2])+.4;O.ZS=17.0;
O.sp2=(s,a,d)=>[s.o[0]*(s.fr+d)-s.o[1]*a,s.o[1]*(s.fr+d)+s.o[0]*a];
O.seatGeo=()=>{const L=[];for(const s of O.LOW)for(let i=0;i<s.rows;i++)s.sec.forEach((r,k)=>{let c=0;for(let a=r[0]+.25;a<=r[1]-.249;a+=.5)L.push({sd:s,i,a,k,c:c++});});return L;};
O.CLUBS=PAVD.clubs.filter(c=>c.pv==='Pavilhão das Goladas').map(c=>c.n);if(!O.CLUBS.includes('HC Braga'))O.CLUBS.push('HC Braga');
PAV.SPECIALS=PAV.SPECIALS||{};{const n=O.seatGeo().length;for(const c of O.CLUBS)PAV.SPECIALS[c]=n;}
if(O.CLUBS.includes(PAV.club.n)){
PAV.O14=O;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=.7;PAV.capEst=false;
{const mkS=s=>Object.assign({},PAV.SIDE0[s.id],{front:s.fr,rows:s.rows,span:s.span,aisles:s.gaps.map(g=>(g[0]+g[1])/2)});
 PAV.SIDES=O.LOW.map(mkS);PAV.has=id=>PAV.SIDES.some(s=>s.id===id);PAV.side=id=>PAV.SIDES.find(s=>s.id===id);}
PAV.WD={N:O.ZN,S:O.ZS,E:O.XE,W:O.XW};PAV.RF={c:O.CY,r:0};PAV.NSEATS=PAV.SPECIALS[PAV.club.n];
let os=2014;const orr=()=>(os=(os*16807)%2147483647)/2147483647;
const NAVY='#0b2a6e',BLUE='#1f4fc4',HBL='#2756c5',YEL='#e7b42c',GREY='#8e959c',PLY='#dcc7a2';
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
const tb=(r,a,b)=>{const A=new V3(...a),Bv=new V3(...b),g=new THREE.CylinderGeometry(r,r,A.distanceTo(Bv),6);
 return [g,new THREE.Matrix4().compose(A.clone().add(Bv).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),Bv.clone().sub(A).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const ROT=o=>Math.atan2(o[0],o[1]);
const imgFit=(g,im,cx,cy,mw,mh)=>{if(!im)return;const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;const k=Math.min(mw/w,mh/h);g.drawImage(im,cx-w*k/2,cy-h*k/2,w*k,h*k);};
const sbox=(s,a1,a2,d1,d2,y1,y2,arr)=>{const [x,z]=O.sp2(s,(a1+a2)/2,(d1+d2)/2);arr.push(bx(a2-a1,y2-y1,d2-d1,x,(y1+y2)/2,z,ROT(s.o)));};
// nomes para os painéis: patrocinadores do jogo (não os das fotos)
const SPN=()=>{const L=(PAV.sp||[]).map(s=>s.nm);return L.length?L:['AZEMAD'];};

// ---------- piso: tábuas claras (fotos 146 e 150), basquetebol branco, hóquei azul, andebol amarelo ----------
floorTex=function(I){const S=100,[c,g]=cnv(4000,2000),X=x=>(x+20)*S,Y=z=>(z+10)*S;
 g.fillStyle='#b4864f';g.fillRect(0,0,4000,2000);
 for(let y=0;y<2000;y+=7){let x=-orr()*220;while(x<4000){const L=60+orr()*230,l=46+orr()*13,h=28+orr()*7,s=48+orr()*16;
   g.fillStyle=`hsl(${h},${s}%,${l}%)`;g.fillRect(x,y,L,7);g.fillStyle='rgba(110,78,40,.2)';g.fillRect(x,y,1.2,7);x+=L;}
  g.fillStyle='rgba(125,95,55,.08)';g.fillRect(0,y,4000,1);}
 const ln=(col,w,P,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();g.setLineDash([]);};
 const ar=(col,w,x,z,r,a0,a1,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();g.setLineDash([]);};
 {const sp=SPN(),flg=(t,x,z,w,h,bg,fg)=>{if(!t)return;t=String(t).toUpperCase();g.save();g.translate(X(x),Y(z));g.rotate(Math.PI);g.fillStyle=bg;g.fillRect(-w*S/2,-h*S/2,w*S,h*S);
   g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';fit(g,t,900,(w-.5)*S,h*.6*S);g.fillText(t,0,h*.04*S);g.restore();};
  flg(sp[0],0,-7.2,5.6,1.15,'#9c0820','#ffffff');flg(sp[1]||sp[0],9.6,-7.7,4.6,1.0,'#f4f4f2','#123f9c');flg(sp[2]||'AZEMAD',-9.6,-7.6,4.6,1.0,'#0b6a37','#ffffff');
  flg(sp[0],.6,7.7,3.6,.55,'#9c0820','#ffffff');flg(sp[2]||'AZEMAD',6.5,8.7,3.2,.42,'#1d7c4a','#ffffff');flg('HC BRAGA',-8,8.7,3.2,.42,'#0b2a6e','#ffffff');}
 // andebol a amarelo: linhas exteriores junto às tabelas, áreas de 6 m e linhas de 9 m tracejadas
 ln(YEL,5,[[-19.8,-9.8],[19.8,-9.8],[19.8,9.8],[-19.8,9.8],[-19.8,-9.8]]);
 for(const s of [1,-1]){const gx=s*19.8;for(const [R,dash,w] of [[6,null,5],[9,[24,22],4]]){if(s>0){ar(YEL,w,gx,-1.5,R,Math.PI,Math.PI*1.5,dash);ar(YEL,w,gx,1.5,R,Math.PI/2,Math.PI,dash);}else{ar(YEL,w,gx,-1.5,R,-Math.PI/2,0,dash);ar(YEL,w,gx,1.5,R,0,Math.PI/2,dash);}
  ln(YEL,w,[[gx-s*R,-1.5],[gx-s*R,1.5]],dash);}}
 // basquetebol a branco
 const WH='#f7f6f2';ln(WH,5,[[-14,-7.5],[14,-7.5],[14,7.5],[-14,7.5],[-14,-7.5]]);ln(WH,5,[[0,-7.5],[0,7.5]]);ar(WH,5,0,0,1.8,0,7);
 for(const s of [-1,1]){const bk=s*(14-1.575),zc=6.6,dx=Math.sqrt(6.75*6.75-zc*zc),a=Math.asin(zc/6.75);
  ln(WH,5,[[s*14,-2.45],[s*8.2,-2.45],[s*8.2,2.45],[s*14,2.45]]);
  s>0?ar(WH,5,8.2,0,1.8,Math.PI/2,Math.PI*1.5):ar(WH,5,-8.2,0,1.8,-Math.PI/2,Math.PI/2);
  ln(WH,5,[[s*14,-zc],[bk-s*dx,-zc]]);ln(WH,5,[[s*14,zc],[bk-s*dx,zc]]);s>0?ar(WH,5,bk,0,6.75,Math.PI-a,Math.PI+a):ar(WH,5,bk,0,6.75,-a,a);}
 // hóquei a azul: linha do meio, círculo central, linhas de golo de lado a lado, áreas, área do guarda-redes e marcas
 ln(HBL,7,[[0,-10],[0,10]]);ar(HBL,7,0,0,3,0,7);
 for(const s of [1,-1]){const gx=s*(20-2.7);ln(HBL,7,[[gx,-10],[gx,10]]);g.strokeStyle=HBL;g.lineWidth=8;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  {const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar(HBL,8,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}
  g.fillStyle=HBL;for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 return c;};

// ---------- tabelas de contraplacado claro com a publicidade em branco por cima (foto 147) ----------
adsTex=function(I){const [c,g]=cnv(4096,256);
 g.fillStyle=PLY;g.fillRect(0,0,4096,256);for(let y=0;y<256;y+=3){g.fillStyle=`rgba(150,115,70,${.04+orr()*.06})`;g.fillRect(0,y,4096,1);}
 g.fillStyle='#fbfbf9';g.fillRect(0,0,4096,168);g.fillStyle='rgba(0,0,0,.08)';g.fillRect(0,166,4096,3);
 const P=['aze','sp0','crest','lg','sp1','roll','sp2','hcb','hm'].filter(a=>!a.startsWith('sp')||PAV.sp[+a[2]]);let x=0,i=0;
 while(x<4096){const a=P[i++%P.length],w=a==='crest'?240:520;g.save();g.beginPath();g.rect(x+10,8,w-20,152);g.clip();g.textAlign='center';g.textBaseline='middle';
  if(a==='aze')imgFit(g,I.aze,x+w/2,84,w-140,100);
  if(a==='hcb'){g.fillStyle=NAVY;fit(g,'HC BRAGA',900,w-100,72);g.fillText('HC BRAGA',x+w/2,88);}
  if(a==='lg'){const t=(PAV.lg||'').toUpperCase();g.fillStyle='#2b2f36';fit(g,t,900,w-80,58);g.fillText(t,x+w/2,88);}
  if(a==='roll'){g.fillStyle='#c4161c';fit(g,'ROLL LINE',900,w-110,78,'italic');g.fillText('ROLL LINE',x+w/2,88);}
  if(a==='hm'){g.fillStyle='#b58a12';fit(g,'HOQUEI MANAGER',900,w-90,58);g.fillText('HOQUEI MANAGER',x+w/2,88);}
  if(a.startsWith('sp')){const s=PAV.sp[+a[2]];g.fillStyle=['#1f4fae','#2b2f36','#c4161c'][+a[2]%3];fit(g,s.nm.toUpperCase(),900,w-110,76);g.fillText(s.nm.toUpperCase(),x+w/2,88);}
  if(a==='crest')imgFit(g,I.fcp,x+w/2,84,140,140);
  g.restore();g.fillStyle='#e4e4e0';g.fillRect(x+w-2,8,2,152);x+=w;}
 return c;};

// ---------- bancadas: lado de lá e topo da esquerda (cadeiras azuis em degraus claros); galeria do lado das câmaras ----------
buildStands=function(ad,I){const W=[],ST=[],FW=[],RL=[],WB=[],BL=[],GL=[],seats=[];
 for(const s of O.LOW){const dO=O.dO(s),tp=O.top(s);
  if(s.gal)continue;
  for(let i=0;i<s.rows;i++){const d=O.dd(i),h=O.y(s,i);
   for(const [a0,a1] of s.sec)sbox(s,a0,a1,d-O.SD/2,d+O.SD/2,0,h,W);
   for(const [a0,a1] of s.gaps){sbox(s,a0,a1,d,d+O.SD/2,0,h,ST);sbox(s,a0,a1,d-O.SD/2,d,0,h-s.sh/2,ST);}}
  // muro baixo da frente (betão claro) e corredor atrás da última fila até à parede
  sbox(s,-s.span,s.span,0,.3,0,s.b,FW);
  const wk=({N:O.ZN,Wt:O.XW,E:O.XE})[s.id]-s.fr;sbox(s,-s.span,s.span,dO,wk,0,tp,W);}
 // cantos: lado de lá × topo da esquerda (betão), túnel azul (topo da esquerda, lado das câmaras, foto 148), caixa azul no canto do topo da direita (foto 150)
 const XW=O.XW,XE=O.XE,ZN=O.ZN,ZS=O.ZS,GZ=O.GZ,GB=O.GB;
 W.push(bx(XW-21,3.2,ZN-10.5,(-XW-21)/2,1.6,(-ZN-10.5)/2));
 W.push(bx(XW-24.6,3.2,GZ-10.5,(-XW-24.6)/2,1.6,(GZ+10.5)/2));
 BL.push(bx(3.8,GB,GZ-10.6,-22.7,GB/2,(GZ+10.6)/2));
 W.push(bx(XE-23.5,3.2,ZN-10.5,(XE+23.5)/2,1.6,(-ZN-10.5)/2),bx(2.5,3.2,ZN-13.2,22.25,1.6,(-ZN-13.2)/2),bx(XE-21,3.2,GZ-10.5,(XE+21)/2,1.6,(GZ+10.5)/2));
 BL.push(bx(2.4,GB,2.6,22.3,GB/2,-11.9));
 // galeria (lado das câmaras): bloco cinzento por baixo, laje, vidro com corrimão, colunas brancas e viga, sala envidraçada
 WB.push(bx(XW+XE,GB,ZS-GZ,(XE-XW)/2,GB/2,(GZ+ZS)/2));
 // parte de cima da galeria num grupo à parte: escondida quando a câmara está do lado das câmaras (tapava a pista na Vista Alta)
 const G=new THREE.Group();SC.add(G);PAV.g14=G;const GF=[],GR=[];
 {const g=pl(XW+XE,1.05,(XE-XW)/2,GB+.52,GZ+.15,0,std({color:'#d8e8ee',transparent:true,opacity:.18,roughness:.05,side:THREE.DoubleSide,depthWrite:false}),G);PAV.noRef.push(g);}
 GR.push(tb(.025,[-XW,GB+1.05,GZ+.15],[XE,GB+1.05,GZ+.15]));for(let x=-XW+.5;x<XE;x+=1.6)GR.push(tb(.018,[x,GB,GZ+.15],[x,GB+1.05,GZ+.15]));
 for(let x=-24;x<=XE-.5;x+=6.2)GF.push(bx(.2,3.0,.2,x,GB+1.5,GZ+.15));GF.push(bx(XW+XE,.28,.35,(XE-XW)/2,GB+3.0,GZ+.15));
 // sala envidraçada na galeria
 GF.push(bx(7.4,.16,ZS-15.3,-5,GB+3.0,(15.3+ZS)/2));
 {const gm=std({color:'#dfeef3',transparent:true,opacity:.28,roughness:.05,side:THREE.DoubleSide,depthWrite:false});
  PAV.noRef.push(pl(7.2,2.9,-5,GB+1.45,15.3,0,gm,G),pl(ZS-15.3,2.9,-8.6,GB+1.45,(15.3+ZS)/2,Math.PI/2,gm,G),pl(ZS-15.3,2.9,-1.4,GB+1.45,(15.3+ZS)/2,Math.PI/2,gm,G));
  for(const x of [-8.6,-6.2,-3.8,-1.4])GR.push(tb(.02,[x,GB,15.3],[x,GB+2.9,15.3]));}
 {const SPg=SPN(),bn=(t,x,w,h,y,col,sub)=>{const [c,g]=cnv(Math.round(w*90),Math.round(h*90));g.fillStyle='#fbfbf9';g.fillRect(0,0,c.width,c.height);g.strokeStyle='#d6d6d2';g.lineWidth=4;g.strokeRect(2,2,c.width-4,c.height-4);
   g.textAlign='center';g.textBaseline='middle';g.fillStyle=col;fit(g,t,900,c.width-40,c.height*(sub?.42:.62));g.fillText(t,c.width/2,c.height*(sub?.38:.52));
   if(sub){g.fillStyle='#c4161c';fit(g,sub,900,c.width*.5,c.height*.26);g.fillText(sub,c.width/2,c.height*.76);}
   pl(w,h,x,y,GZ+.06,Math.PI,std({map:T(c),roughness:.8,envMapIntensity:.3,emissive:'#2a2a2a',side:THREE.DoubleSide}),G);};
  bn('HÓQUEI CLUBE DE BRAGA',0,5.6,1.5,GB+.45,NAVY,(SPg[0]||'AZEMAD').toUpperCase());
  [[-6.4,SPg[1]],[-12.6,SPg[2]],[6.4,SPg[0]],[12.6,'HOQUEI MANAGER'],[-18.6,'AZEMAD'],[18.6,SPg[1]]].forEach(([x,t],i)=>{if(t)bn(String(t).toUpperCase(),x,4.2,.72,GB+.62,['#1f4fae','#2b2f36','#c4161c'][i%3]);});}
 PAV.noRef.push(mk(GF,std({color:'#f3f3f0',roughness:.8,envMapIntensity:.35,emissive:'#262626'}),G),mk(GR,std({color:'#c9ccd0',metalness:.5,roughness:.35}),G));
 // frente do bloco por baixo da galeria: painéis cinzentos, faixa branca em cima, recanto da mesa
 {const L=XW+XE,ppm=48,[c,g]=cnv(Math.round(L*ppm),Math.round(GB*ppm)),A=x=>(XE-x)*ppm;g.fillStyle=GREY;g.fillRect(0,0,c.width,c.height);
  g.fillStyle='rgba(0,0,0,.16)';for(let x=0;x<c.width;x+=1.2*ppm)g.fillRect(x,0,2,c.height);
  g.fillStyle='#5d6369';g.fillRect(A(2.2),.55*ppm,4.4*ppm,c.height);g.fillStyle='#71777d';g.fillRect(A(2.05),.67*ppm,4.1*ppm,c.height);g.fillStyle='#f1f1ee';g.fillRect(A(2.05),c.height-1.05*ppm,4.1*ppm,.12*ppm);
  g.fillStyle='#f4f4f1';g.fillRect(0,0,c.width,.32*ppm);
  pl(L,GB,(XE-XW)/2,GB/2,GZ-.01,Math.PI,std({map:T(c),roughness:.85,envMapIntensity:.3,emissive:'#202020'}));}
 // túnel azul: abertura escura virada para o corredor da frente da bancada do topo, emblema por cima
 {const [c,g]=cnv(384,288);g.fillStyle='#1f45a8';g.fillRect(0,0,384,288);g.fillStyle='#08090c';g.fillRect(122,96,140,192);g.fillStyle='#2b6b3f';g.fillRect(170,104,44,14);
  imgFit(g,I.fcp,192,48,76,76);pl(3.8,GB,-22.7,GB/2,10.59,Math.PI,std({map:T(c),roughness:.6,envMapIntensity:.4,emissive:'#14182a'}));}
 {const [c,g]=cnv(256,288);g.fillStyle='#1f45a8';g.fillRect(0,0,256,288);g.fillStyle='#08090c';g.fillRect(70,80,116,208);pl(2.6,GB,21.09,GB/2,-11.9,-Math.PI/2,std({map:T(c),roughness:.6,envMapIntensity:.4,emissive:'#14182a'}));}
 PAV.mesh(W,std({color:'#cfd0cc',roughness:.9,envMapIntensity:.3,emissive:'#1e1e1e'}),1);PAV.mesh(ST,std({color:'#e2e2de',roughness:.85,envMapIntensity:.3,emissive:'#222222'}),1);
 PAV.mesh(FW,std({color:'#f3f3f0',roughness:.8,envMapIntensity:.35,emissive:'#262626'}),1);PAV.mesh(WB,std({color:'#e9e9e6',roughness:.85,envMapIntensity:.35,emissive:'#242424'}),1);
 PAV.mesh(BL,std({color:'#1f45a8',roughness:.6,envMapIntensity:.4,emissive:'#0c1024'}),1);PAV.mesh(RL,std({color:'#c9ccd0',metalness:.5,roughness:.35}),1);
 // lugares: cadeiras azuis; visitantes na ponta do lado de lá junto ao topo da direita
 for(const q of O.seatGeo()){const s=q.sd,[x,z]=O.sp2(s,q.a,O.dd(q.i)),o=s.o,h=O.y(s,q.i),rot=ROT(o);
  seats.push({s:PAV.side(s.id),i:q.i,a:q.a,k:0,u:0,v:s.rows>1?q.i/(s.rows-1):0,rot,cp:new V3(x+o[0]*.08,h,z+o[1]*.08),pp:new V3(x+o[0]*.1,h+.44,z+o[1]*.1),
   away:s.id==='N'&&q.a>11,pri:orr()*.6+(s.rows>1?q.i/(s.rows-1):.5)*.3+Math.abs(q.a/s.span)*.1+(s.gal?.25:0),r1:orr(),r2:orr()});}
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.07,.4).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.36,.06).translate(0,.62,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,new THREE.MeshLambertMaterial({color:'#ffffff'}),seats.length),cB=new THREE.Color('#1d4fc4'),cB2=new THREE.Color('#2a5cd2');
 seats.forEach((q,n)=>{SM.setMatrixAt(n,PAV.mat4(q.cp,q.rot));SM.setColorAt(n,orr()<.25?cB2:cB);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;PAV.NSEATS=seats.length;
 PAV.crowd(seats,true);};

// ---------- paredes: brancas com rodapé cinzento, janelas de lamelas, painéis dos patrocinadores, ecrã, colunas de som ----------
PAV.shell=()=>{const XW=O.XW,XE=O.XE,ZN=O.ZN,ZS=O.ZS,CY=O.CY,ZW=ZN+ZS,XL=XW+XE,zm=(ZS-ZN)/2,xm=(XE-XW)/2,ppm=40;
 const back=new THREE.Mesh(new THREE.BoxGeometry(XL+.6,26,ZW+.6),std({color:'#ecebe8',roughness:.9,side:THREE.BackSide}));back.position.set(xm,12.9,zm);SC.add(back);
 // parquet castanho fora da pista (foto 148)
 const pq=(()=>{const [c,g]=cnv(256,256);for(let y=0;y<256;y+=16)for(let x=0;x<256;x+=64){const l=27+orr()*8,h=17+orr()*6;g.fillStyle=`hsl(${h},42%,${l}%)`;g.fillRect(x+((y/16)%2)*32,y,64,16);g.fillStyle='rgba(40,20,10,.12)';g.fillRect(x+((y/16)%2)*32,y,1,16);}
  g.fillStyle='rgba(40,20,10,.1)';for(let y=0;y<256;y+=16)g.fillRect(0,y,256,1);const t=T(c,true);return t;})();
 {const t=pq.clone();t.needsUpdate=true;t.repeat.set(XL/2.5,ZW/2.5);const fl=new THREE.Mesh(new THREE.PlaneGeometry(XL,ZW),std({map:t,roughness:.6,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(xm,-.015,zm);fl.receiveShadow=true;SC.add(fl);}
 {const t=pq.clone();t.needsUpdate=true;t.repeat.set(20,12);PAV.sur.material=std({map:t,roughness:.6,envMapIntensity:.3});}
 const wall=(L,draw)=>{const [c,g]=cnv(Math.round(L*ppm),Math.round(CY*ppm)),Y=y=>(CY-y)*ppm;g.fillStyle='#f2f2ef';g.fillRect(0,0,c.width,c.height);
  draw(g,c.width,Y);return std({map:T(c),roughness:.88,envMapIntensity:.3,emissive:'#262626'});};
 const plinth=(g,w,Y)=>{g.fillStyle=GREY;g.fillRect(0,Y(2.4),w,2.4*ppm);g.fillStyle='rgba(0,0,0,.15)';for(let x=0;x<w;x+=1.2*ppm)g.fillRect(x,Y(2.4),2,2.4*ppm);};
 const banner=(g,cx,y0,w,h,t,col,sub)=>{g.fillStyle='#fbfbf9';g.fillRect(cx-w*ppm/2,Y0(y0+h),w*ppm,h*ppm);g.strokeStyle='#cfcfcb';g.lineWidth=3;g.strokeRect(cx-w*ppm/2,Y0(y0+h),w*ppm,h*ppm);
  g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';fit(g,t,900,(w-.4)*ppm,Math.min(h*.3,.8)*ppm);g.fillText(t,cx,Y0(y0+h*.58));
  if(sub){g.fillStyle='#5a5f66';fit(g,sub,600,(w-.6)*ppm,.26*ppm);g.fillText(sub,cx,Y0(y0+h*.3));}};
 let Y0;
 const louvre=(g,cx,y0,w,h)=>{g.fillStyle='#d9d9d6';g.fillRect(cx-w*ppm/2,Y0(y0+h),w*ppm,h*ppm);g.fillStyle='#8a8d90';for(let k=0;k<8;k++)g.fillRect(cx-w*ppm/2+3,Y0(y0+h)+4+k*h*ppm/8,w*ppm-6,h*ppm/16);};
 const sp=SPN();
 // lado de lá (N): janelas de lamelas e dois painéis por cima da bancada (foto 149)
 pl(XL,CY,xm,CY/2,-ZN,0,wall(XL,(g,w,Y)=>{Y0=Y;const A=x=>(x+XW)*ppm;
  for(const x of [-15.5,-11,-6.5,6.5,11,15.5])louvre(g,A(x),4.9,1.8,1.0);
  banner(g,A(-1.9),4.2,2.4,2.4,(sp[0]||'AZEMAD').toUpperCase(),'#1f4fae','');banner(g,A(2.1),4.2,2.4,2.4,(sp[1]||'ROLL LINE').toUpperCase(),'#c4161c','');}));
 // lado das câmaras (S): por cima da galeria, painéis de contraplacado e janelas com árvores lá fora (foto 146)
 pl(XL,CY,xm,CY/2,ZS,Math.PI,wall(XL,(g,w,Y)=>{Y0=Y;const A=x=>(XE-x)*ppm;
  for(let x=-XW+1;x<XE-1;x+=4.6){const tree=orr()<.45;g.fillStyle=tree?'#5f7a52':PLY;g.fillRect(A(x+3.9),Y(5.0),3.9*ppm,1.9*ppm);if(!tree){g.fillStyle='rgba(120,90,50,.12)';g.fillRect(A(x+3.9),Y(4.1),3.9*ppm,2);}else{g.fillStyle='#3e5636';g.fillRect(A(x+3.9),Y(5.0),3.9*ppm,.25*ppm);g.fillStyle='#2b2f33';g.fillRect(A(x+3.9),Y(5.0),3.9*ppm,4);}}}));
 // topo da direita (E): rodapé cinzento, parede branca (o ecrã vem a seguir, com o resultado)
 pl(ZW,CY,XE,CY/2,zm,-Math.PI/2,wall(ZW,(g,w,Y)=>{Y0=Y;const A=z=>(z+ZN)*ppm;plinth(g,w,Y);
  banner(g,A(-1.2),4.4,3.6,2.0,(sp[1]||sp[0]||'AZEMAD').toUpperCase(),'#1f4fae','');banner(g,A(4.4),4.4,2.6,2.6,(sp[2]||sp[0]||'AZEMAD').toUpperCase(),'#c4161c','');
  g.fillStyle='#ffffff';g.fillRect(A(8.2),Y(6.6),1.9*ppm,.08*ppm);g.fillRect(A(8.2),Y(5.5),1.9*ppm,.08*ppm);g.fillRect(A(8.2),Y(6.6),.08*ppm,1.1*ppm);g.fillRect(A(10.02),Y(6.6),.08*ppm,1.1*ppm);}));
 // topo da esquerda (W): painéis grandes dos patrocinadores por cima da bancada (fotos 147 e 148), ventilador preto
 pl(ZW,CY,-XW,CY/2,zm,Math.PI/2,wall(ZW,(g,w,Y)=>{Y0=Y;const A=z=>(ZS-z)*ppm;
  banner(g,A(4.8),4.4,2.6,3.6,(sp[2]||sp[0]||'AZEMAD').toUpperCase(),'#2b2f36','');
  banner(g,A(-1.6),4.6,5.6,3.2,'HC BRAGA',NAVY,(PAV.lg||'')+' · '+(PAV.club.city||'Braga'));
  banner(g,A(-8.6),4.6,2.6,3.6,(sp[0]||'AZEMAD').toUpperCase(),'#1f4fae','');
  g.fillStyle='#14161a';g.fillRect(A(10.2),Y(8.0),1.2*ppm,1.2*ppm);g.fillStyle='#2c3036';g.beginPath();g.arc(A(10.2)+.6*ppm,Y(7.4),.48*ppm,0,7);g.fill();}));
 // colunas de som pretas por baixo do beiral
 const SPK=[];for(let x=-XW+4;x<XE-2;x+=7.5){SPK.push(bx(.42,.6,.35,x,7.9,-ZN+.2),bx(.42,.6,.35,x,7.9,ZS-.2));}
 for(const z of [-9,0,9])SPK.push(bx(.35,.6,.42,XE-.2,7.9,z),bx(.35,.6,.42,-XW+.2,7.9,z));
 mk(SPK,std({color:'#121316',roughness:.5}));};

// ---------- redes pretas atrás das balizas (fotos 148 e 149) ----------
PAV.nets=()=>{const [c,g]=cnv(64,64);g.fillStyle='#16171a';g.fillRect(0,0,64,4);g.fillRect(0,0,4,64);const t=T(c,true),z0=-11.4,z1=O.GZ-.2,wn=z1-z0,hn=7.4,zc=(z0+z1)/2;
 for(const e of [1,-1]){const gm=new THREE.PlaneGeometry(wn,hn),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*wn/.12,uv.getY(i)*hn/.12);
  const m=new THREE.Mesh(gm,std({map:t,transparent:true,alphaTest:.01,side:THREE.DoubleSide,depthWrite:false,roughness:1}));m.position.set(e*20.6,hn/2,zc);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  PAV.noRef.push(mk([tb(.025,[e*20.6,hn-.05,z0],[e*20.6,hn-.05,z1]),tb(.03,[e*20.6,.04,z0],[e*20.6,.04,z1])],std({color:'#202226',roughness:1})));}};

// ---------- teto bege com claraboias em faixas, treliças de aço cinzentas e campânulas redondas (fotos 146, 149, 150) ----------
PAV.roof=()=>{const XW=O.XW,XE=O.XE,ZN=O.ZN,ZS=O.ZS,CY=O.CY,ZW=ZN+ZS,XL=XW+XE,zm=(ZS-ZN)/2,xm=(XE-XW)/2,yb=O.EAVE-.1,yt=CY-.25;
 {const [c,g]=cnv(512,512);g.fillStyle='#d8d0c2';g.fillRect(0,0,512,512);g.fillStyle='rgba(255,255,255,.55)';for(let i=0;i<512;i+=128)g.fillRect(i,0,6,512);g.fillStyle='rgba(120,110,95,.18)';for(let i=64;i<512;i+=128)g.fillRect(i,0,2,512);
  const t=T(c,true);t.repeat.set(XL/6,ZW/6);const ce=new THREE.Mesh(new THREE.PlaneGeometry(XL,ZW),std({map:t,roughness:.95,side:THREE.DoubleSide,emissive:'#3c3832'}));
  ce.rotation.x=Math.PI/2;ce.position.set(xm,CY,zm);SC.add(PAV.ceil(ce,CY-.4));PAV.noRef.push(ce);}
 // claraboias: faixas claras de lado a lado, duas por vão entre treliças
 const xs=[];for(let x=-XW+3.6;x<=XE-1.5;x+=7.5)xs.push(x);
 const SK=[];for(let i=0;i<xs.length-1;i++)for(const f of [.3,.7]){const g=new THREE.PlaneGeometry(1.3,ZW-2.4);g.rotateX(Math.PI/2);SK.push([g,PAV.mat4(new V3(xs[i]+(xs[i+1]-xs[i])*f,CY-.03,zm),0)]);}
 {const m=PAV.mesh(SK,new THREE.MeshBasicMaterial({color:'#f3f8fd',side:THREE.DoubleSide}),1);PAV.ceil(m,CY-.4);}
 // treliças de lado a lado (banzos e diagonais) e madres ao comprido
 const TR=[];for(const x of xs){TR.push(tb(.09,[x,yb,-ZN],[x,yb,ZS]),tb(.09,[x,yt,-ZN],[x,yt,ZS]));let up=0;for(let z=-ZN;z<ZS-.01;z+=2.3){const z2=Math.min(ZS,z+2.3);TR.push(tb(.05,[x,up?yt:yb,z],[x,up?yb:yt,z2]));up^=1;}}
 for(let z=-ZN+2.4;z<ZS-1;z+=3.2)TR.push(tb(.05,[-XW,yt,z],[XE,yt,z]));
 for(const z of [-ZN+8,ZS-8]){TR.push(tb(.07,[-XW,yb+.9,z],[XE,yb+.9,z]));for(let i=0;i<xs.length-1;i++)TR.push(tb(.04,[xs[i],yb+.9,z],[xs[i+1],yt,z]));}
 PAV.ceil(PAV.mesh(TR,std({color:'#b9bdc1',roughness:.4,metalness:.55,envMapIntensity:.6}),1),CY-.4);
 // calha de cabos e campânulas redondas
 const CB=[],LD=[],LG=[];for(const z of [-ZN+5,ZS-5])CB.push(bx(XL,.08,.3,xm,yb-.25,z));
 for(let x=-XW+5.5;x<XE-2;x+=5)for(let z=-ZN+4;z<ZS-2;z+=6.5){LD.push([new THREE.CylinderGeometry(.16,.32,.28,12),PAV.mat4(new V3(x,yb-.55,z),0)]);
  const g=new THREE.CircleGeometry(.29,14);g.rotateX(Math.PI/2);LG.push([g,PAV.mat4(new V3(x,yb-.7,z),0)]);}
 PAV.ceil(PAV.mesh(CB,std({color:'#2a2c30',roughness:.6}),1),CY-.4);PAV.ceil(PAV.mesh(LD,std({color:'#3a3d42',roughness:.4,metalness:.5}),1),CY-.4);
 PAV.ceil(PAV.mesh(LG,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide}),1),CY-.4);};

frame=(prev=>function(t,cam){if(PAV.g14){const v=cam.e[2]<13.2;if(PAV.g14.visible!==v)PAV.g14.visible=v;}prev(t,cam);})(frame);
// o teto claro refletia-se no piso e desbotava as linhas: o piso fica menos espelhado
PAV.post.push(()=>{for(const m of SC.children)if(m.isMesh&&m.geometry&&m.geometry.parameters&&m.geometry.parameters.width===40&&m.geometry.parameters.height===20&&m.material&&m.material.map){m.material.opacity=.97;m.material.roughness=.5;m.material.envMapIntensity=.22;m.material.needsUpdate=true;}});
// ---------- ecrã no topo da direita com o resultado e o tempo (foto 150) ----------
PAV.post.push(I=>{const XE=O.XE,[cv,g]=cnv(768,432),tex=T(cv);let last='';
 const draw=()=>{const sc=($('sc')?$('sc').textContent:'2 – 2').replace(/\s/g,''),ck=$('clk')?$('clk').textContent:'38:12',key=sc+ck;if(key===last)return;last=key;
  const [a,b]=sc.split(/[–-]/),gr=g.createLinearGradient(0,0,0,432);gr.addColorStop(0,'#2f7fd8');gr.addColorStop(1,'#123c86');g.fillStyle=gr;g.fillRect(0,0,768,432);
  g.fillStyle='rgba(255,255,255,.12)';g.fillRect(0,0,768,92);g.textBaseline='middle';g.textAlign='center';g.fillStyle='#ffffff';g.font='900 66px Archivo';g.fillText(ck,384,48);
  imgFit(g,I.fcp,110,190,120,120);g.font='900 54px Archivo';g.fillText(PAV.home.ini,110,300);g.fillText(PAV.away.ini,658,300);
  g.fillStyle='#ffffff';g.font='900 130px Archivo';g.fillText((a||'2')+' – '+(b||'2'),384,215);g.font='600 30px Archivo';g.fillStyle='#d6e6fa';fit(g,(PAV.lg||'').toUpperCase(),600,520,30);g.fillText((PAV.lg||'').toUpperCase(),384,370);tex.needsUpdate=true;};
 const n0=SC.children.length,G=new THREE.Group();G.position.set(XE-.12,6.9,-7.6);G.rotation.y=-Math.PI/2;SC.add(G);
 G.add(new THREE.Mesh(new THREE.BoxGeometry(4.5,2.6,.16),std({color:'#0d0e12',roughness:.5})));
 const p=new THREE.Mesh(new THREE.PlaneGeometry(4.3,2.42),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.09;p.onBeforeRender=draw;draw();G.add(p);
 PAV.noRef.push(...SC.children.slice(n0));});
}}
