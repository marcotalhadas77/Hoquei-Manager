// ===================== pavilhão especial: FC Porto — Dragão Arena (feito pelas fotos do utilizador) =====================
// Topos com bancadas grandes atrás das balizas (três setores, escadas brancas); lado da mesa com a bancada baixa em quatro setores, o muro
// azul com emblemas a meio e os dois balcões por cima; lado de lá (fotos 127, 131 e 154) com 2 filas ao nível do chão, camarotes envidraçados por
// trás, faixa de betão «DRAGÃO ARENA» e um balcão com gradeamento por cima (o utilizador: «as bancadas estão bem, mas são trocadas»). Por cima dos lados compridos, dois balcões: «1893 · DRAGÃO ARENA · 1893» e
// «FUTEBOL CLUBE DO PORTO», camarotes com cadeiras escuras. Cantos com paredes azuis, emblema e a entrada do túnel. Paredes de tijolo
// branco, janelas lá em cima, teto branco com vigas e luzes em linha; ecrã gigante «DESDE 1893» por cima do topo esquerdo.
// Piso de madeira clara em tábuas, zonas azuis e azul-claro, emblema ao meio; área do hóquei e área do guarda-redes a vermelho-escuro.
{
const D={NZ:13.5,NW:15.6,SZ:13.4,EX:22.2,NR:2,SR:12,ER:15,SD:.85,SH:.45,BASE:1.2,XL:19,EZ:11.4,CN:3.0,WALKE:1.6};
D.dd=i=>.3+i*D.SD+D.SD/2;D.y=(i,s)=>(s&&s.b!=null?s.b:D.BASE)+i*(s&&s.sh!=null?s.sh:D.SH);D.dO=s=>.3+s.rows*D.SD;D.top=s=>D.y(s.rows-1,s);
{const NS=[[-16.6,-10.4],[-8.8,-.8],[.8,8.8],[10.4,16.6]],LS=[[-D.XL,-10.4],[-8.8,-.8],[.8,8.8],[10.4,D.XL]],LG=[[-10.4,-8.8],[-.8,.8],[8.8,10.4]],ES=[[-D.EZ,-4.6],[-3,3],[4.6,D.EZ]],EG=[[-4.6,-3],[3,4.6]];
 // lado de lá (foto 154): 2 filas de cadeiras ao nível do chão, encostadas à parede, sem muro à frente; deixam livres as entradas dos balneários nas pontas
 D.SIDES=[{id:'N',o:[0,-1],fr:D.NZ,rows:D.NR,sec:NS,gaps:LG,span:16.6,b:.12,sh:.33,low:1},{id:'S',o:[0,1],fr:D.SZ,rows:D.SR,sec:LS,gaps:LG,span:D.XL},
  {id:'E',o:[1,0],fr:D.EX,rows:D.ER,sec:ES,gaps:EG,span:D.EZ},{id:'Wt',o:[-1,0],fr:D.EX,rows:D.ER,sec:ES,gaps:EG,span:D.EZ}];}
D.ZN=21.0;D.ZS=D.SZ+D.dO(D.SIDES[1])+D.CN;D.XW=D.EX+D.dO(D.SIDES[2])+D.WALKE;D.CY=14.0;
D.sp2=(s,a,d)=>[s.o[0]*(s.fr+d)-s.o[1]*a,s.o[1]*(s.fr+d)+s.o[0]*a];
D.seatGeo=()=>{const L=[];for(const s of D.SIDES)for(let i=0;i<s.rows;i++)s.sec.forEach((r,k)=>{for(let a=r[0]+.25;a<=r[1]-.249;a+=.5)L.push({sd:s,i,a,k});});return L;};
D.CLUBS=PAVD.clubs.filter(c=>c.pv==='Dragão Arena').map(c=>c.n);if(!D.CLUBS.includes('FC Porto'))D.CLUBS.push('FC Porto');
PAV.SPECIALS=PAV.SPECIALS||{};{const n=D.seatGeo().length;for(const c of D.CLUBS)PAV.SPECIALS[c]=n;}
if(D.CLUBS.includes(PAV.club.n)){
PAV.D10=D;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=D.BASE;PAV.capEst=false;
{const mkS=s=>Object.assign({},PAV.SIDE0[s.id],{front:s.fr,rows:s.rows,span:s.span,aisles:s.gaps.map(g=>(g[0]+g[1])/2)});
 PAV.SIDES=D.SIDES.filter(s=>s.rows).map(mkS);PAV.has=id=>PAV.SIDES.some(s=>s.id===id);PAV.side=id=>PAV.SIDES.find(s=>s.id===id);}
PAV.WD={N:D.ZN,S:D.ZS,E:D.XW,W:D.XW};PAV.RF={c:D.CY,r:0};PAV.NSEATS=PAV.SPECIALS[PAV.club.n];
let ds=1893;const dr=()=>(ds=(ds*16807)%2147483647)/2147483647;
const BL='#1d3e9e',BLD='#13306f';
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
const tb=(r,a,b)=>{const A=new V3(...a),Bv=new V3(...b),g=new THREE.CylinderGeometry(r,r,A.distanceTo(Bv),8);
 return [g,new THREE.Matrix4().compose(A.clone().add(Bv).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),Bv.clone().sub(A).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const ROT=o=>Math.atan2(o[0],o[1]);
const imgFit=(g,im,cx,cy,mw,mh)=>{const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;const k=Math.min(mw/w,mh/h);g.drawImage(im,cx-w*k/2,cy-h*k/2,w*k,h*k);};
const sbox=(s,a1,a2,d1,d2,y1,y2,arr)=>{const [x,z]=D.sp2(s,(a1+a2)/2,(d1+d2)/2);arr.push(bx(a2-a1,y2-y1,d2-d1,x,(y1+y2)/2,z,ROT(s.o)));};
const splate=(s,a,d,y,w,h,mat,par)=>{const [x,z]=D.sp2(s,a,d);return pl(w,h,x,y,z,ROT(s.o)+Math.PI,mat,par);};
const textTex=(txt,w,h,bg,fg,st,font)=>{const [c,g]=cnv(Math.round(256*w/h),256);g.fillStyle=bg;g.fillRect(0,0,c.width,256);g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';
 fit(g,txt,font||900,c.width*.92,170,st||'');g.fillText(txt,c.width/2,134);return T(c);};
const crestTex=(I,bg,w,h)=>{const [c,g]=cnv(Math.round(256*w/h),256);g.fillStyle=bg;g.fillRect(0,0,c.width,256);imgFit(g,I.fcp,c.width/2,128,c.width*.8,210);return T(c);};

// ---------- piso: tábuas de madeira clara, zonas azuis, emblema; linhas do hóquei a vermelho-escuro ----------
floorTex=function(I){const S=100,[c,g]=cnv(4000,2000),X=x=>(x+20)*S,Y=z=>(z+10)*S;
 g.fillStyle='#c9a678';g.fillRect(0,0,4000,2000);
 for(let y=0;y<2000;y+=6){let x=-dr()*180;while(x<4000){const L=90+dr()*200,l=60+dr()*9,h=32+dr()*6,s=48+dr()*12;g.fillStyle=`hsl(${h},${s}%,${l}%)`;g.fillRect(x,y,L,6);g.fillStyle='rgba(120,90,50,.18)';g.fillRect(x,y,1.5,6);x+=L;}
  g.fillStyle='rgba(120,90,50,.10)';g.fillRect(0,y,4000,1);}
 const ln=(col,w,P,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();g.setLineDash([]);};
 const ar=(col,w,x,z,r,a0,a1,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();g.setLineDash([]);};
 const fillA=(col,al)=>{g.globalAlpha=al;g.fillStyle=col;};
 // faixa azul à volta do campo de basquetebol; azul-claro na beira e nas áreas de andebol (6 m)
 fillA('#1f63b0',.97);g.fillRect(0,0,4000,Y(-7.5));g.fillRect(0,Y(7.5),4000,2000-Y(7.5));g.fillRect(0,Y(-7.5),X(-14),15*S);g.fillRect(X(14),Y(-7.5),4000-X(14),15*S);
 fillA('#93c7e2',.97);g.fillRect(0,0,4000,.35*S);g.fillRect(0,2000-.35*S,4000,.35*S);
 for(const s of [1,-1]){const gx=s*20;for(const zc of [-1.5,1.5]){g.beginPath();g.arc(X(gx),Y(zc),6*S,0,7);g.fill();}g.fillRect(s>0?X(14):X(-20),Y(-1.5),6*S,3*S);}
 // garrafões do basquetebol (azul mais claro)
 fillA('#3a8bd0',.97);for(const s of [-1,1])g.fillRect(s>0?X(8.2):X(-14),Y(-2.45),5.8*S,4.9*S);
 g.globalAlpha=1;
 // emblema ao meio e patrocinadores no chão
 PAV.cfit(g,I.fcp,X(0),Y(0),1.65*S,5.4*S); // dentro do círculo branco do basquetebol (1,8 m): no Dragão não há círculo do hóquei ao meio
 const spn=PAV.sp.map(x=>x.nm.toUpperCase());g.textAlign='center';g.textBaseline='middle';
 [[spn[0]||'AZEMAD',-7.2,-5.4,'#c8202e'],[spn[1]||'ROLL LINE',7.2,5.4,'#c8202e'],['AZEMAD',7.2,-5.4,'#1d3e9e']].forEach(([t,x,z,col])=>{g.fillStyle=col;fit(g,t,900,4.2*S,.7*S,'italic');g.fillText(t,X(x),Y(z));});
 // vólei (azul-escuro), basquetebol (branco), andebol (amarelo tracejado), linha do meio amarela
 const NV='#1f2f7a',WH='#f7f7f5',YL='#e6b51c',MR='#8a1b2b';
 ln(NV,5,[[-9,-4.5],[9,-4.5],[9,4.5],[-9,4.5],[-9,-4.5]]);for(const x of [-3,3])ln(NV,5,[[x,-4.5],[x,4.5]]);
 ln(WH,5,[[-14,-7.5],[14,-7.5],[14,7.5],[-14,7.5],[-14,-7.5]]);ar(WH,5,0,0,1.8,0,7);
 for(const s of [-1,1]){const bxk=s*(14-1.575),zc=6.6,dx=Math.sqrt(6.75*6.75-zc*zc),a=Math.asin(zc/6.75);
  ln(WH,5,[[s*14,-2.45],[s*8.2,-2.45],[s*8.2,2.45],[s*14,2.45]]);ar(WH,5,s*8.2,0,1.8,0,7);
  ln(WH,5,[[s*14,-zc],[bxk-s*dx,-zc]]);ln(WH,5,[[s*14,zc],[bxk-s*dx,zc]]);s>0?ar(WH,5,bxk,0,6.75,Math.PI-a,Math.PI+a):ar(WH,5,bxk,0,6.75,-a,a);}
 for(const s of [1,-1]){const gx=s*20;if(s>0){ar(YL,5,gx,-1.5,9,Math.PI,Math.PI*1.5,[30,26]);ar(YL,5,gx,1.5,9,Math.PI/2,Math.PI,[30,26]);}else{ar(YL,5,gx,-1.5,9,-Math.PI/2,0,[30,26]);ar(YL,5,gx,1.5,9,0,Math.PI/2,[30,26]);}
  ln(YL,5,[[gx-s*9,-1.5],[gx-s*9,1.5]],[30,26]);}
 ln(YL,6,[[0,-10],[0,10]]);
 // hóquei (vermelho-escuro): linhas de golo, áreas, área do guarda-redes e marcas
 for(const s of [1,-1]){const gx=s*(20-2.7);ln(MR,6,[[gx,-10],[gx,10]]);g.strokeStyle=MR;g.lineWidth=8;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  {const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar(MR,8,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}
  g.fillStyle=MR;for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 return c;};

// ---------- tabelas azuis com publicidade a branco e «FC Porto» em baixo ----------
adsTex=function(I){const [c,g]=cnv(4096,256);g.fillStyle=BL;g.fillRect(0,0,4096,256);
 const P=['aze','sp0','fcp','lg','sp1','crest','roll','sp2','hm'].filter(a=>!a.startsWith('sp')||PAV.sp[+a[2]]);let x=0,i=0;
 while(x<4096){const a=P[i++%P.length],w=a==='crest'?260:520;g.save();g.beginPath();g.rect(x,0,w,206);g.clip();
  g.fillStyle='#ffffff';g.textAlign='center';g.textBaseline='middle';
  if(a==='aze')imgFit(g,I.aze,x+w/2,104,w-120,120);
  if(a==='fcp'){fit(g,'FC PORTO',900,w-120,92);g.fillText('FC PORTO',x+w/2,108);}
  if(a==='lg'){const t=(PAV.lg||'').toUpperCase();fit(g,t,900,w-70,70);g.fillText(t,x+w/2,108);}
  if(a==='roll'){fit(g,'ROLL LINE',900,w-110,86,'italic');g.fillText('ROLL LINE',x+w/2,108);}
  if(a==='hm'){g.fillStyle='#ffd56e';fit(g,'HOQUEI MANAGER',900,w-80,66);g.fillText('HOQUEI MANAGER',x+w/2,108);}
  if(a.startsWith('sp')){const s=PAV.sp[+a[2]];fit(g,s.nm.toUpperCase(),900,w-110,86);g.fillText(s.nm.toUpperCase(),x+w/2,108);}
  if(a==='crest')imgFit(g,I.fcp,x+w/2,104,170,170);
  g.restore();g.fillStyle='rgba(255,255,255,.25)';g.fillRect(x+w-3,24,3,160);x+=w;}
 g.fillStyle=BLD;g.fillRect(0,206,4096,50);g.fillStyle='#ffffff';g.font='700 30px Archivo';g.textBaseline='middle';g.textAlign='left';for(let k=0;k<4096;k+=150)g.fillText('FC Porto',k+12,232);
 return c;};

// ---------- bancadas: topos grandes, lado de lá baixo com muro azul a meio, lado da mesa com poucas filas ----------
buildStands=function(ad,I){const W=[],ST=[],BW=[],RL=[],GL=[],seats=[];
 const DK=[];for(const s of D.SIDES){if(!s.rows)continue;const R=s.rows,dO=D.dO(s);
  if(s.low){// cadeiras ao nível do chão: estrado escuro baixo em dois degraus, encostado à parede
   for(let i=0;i<R;i++){const d=D.dd(i),h=D.y(i,s);for(const [a0,a1] of s.sec)sbox(s,a0,a1,d-D.SD/2,d+D.SD/2,0,h,DK);}
   sbox(s,-s.span,s.span,dO,D.NW-s.fr,0,D.top(s),DK);continue;}
  for(let i=0;i<R;i++){const d=D.dd(i),h=D.y(i);
   for(const [a0,a1] of s.sec)sbox(s,a0,a1,d-D.SD/2,d+D.SD/2,0,h,W);
   // escadas de betão claro: dois meios-degraus por fila
   for(const [a0,a1] of s.gaps){sbox(s,a0,a1,d,d+D.SD/2,0,h,ST);sbox(s,a0,a1,d-D.SD/2,d,0,h-.22,ST);}}
  // muro da frente azul
  sbox(s,-s.span,s.span,0,.3,0,D.BASE,BW);
  {const p=D.sp2(s,-s.span,.15),q=D.sp2(s,s.span,.15);RL.push(tb(.022,[p[0],D.BASE+1.0,p[1]],[q[0],D.BASE+1.0,q[1]]));
   for(let a=-s.span;a<=s.span+.01;a+=2.4){const r=D.sp2(s,a,.15);RL.push(tb(.018,[r[0],D.BASE,r[1]],[r[0],D.BASE+1.0,r[1]]));}}
  // atrás da última fila: corredor até à parede
  const back=s.id==='N'?D.ZN-D.NZ:s.id==='S'?D.ZS-D.SZ:D.XW-D.EX;sbox(s,-s.span,s.span,dO,back,0,D.top(s),W);}
 // lado da mesa: muro azul com emblemas a meio da bancada (filas de cima dos setores do meio)
 {const s=D.SIDES[1],r=7,d=D.dd(r)-D.SD/2,y=D.y(r-1);sbox(s,-8.8,8.8,d-.16,d,y-.05,y+1.0,BW);
  const cm=std({map:crestTex(I,BL,1,1),roughness:.7});for(const a of [-6.6,-2.2,2.2,6.6])splate(s,a,d-.165,y+.5,.8,.8,cm);}
 // cantos: blocos azuis com o emblema e a entrada do túnel virada para a pista
 const cr=std({map:crestTex(I,BL,1.4,1.6),roughness:.7}),cwall=std({color:BL,roughness:.7,envMapIntensity:.35,emissive:'#081538'});
 const tN=D.top(D.SIDES[2]);
 for(const e of [-1,1])for(const [z0,z1,f] of [[-D.ZN,-D.EZ,1],[D.EZ,D.ZS,-1]]){const x0=D.XL+.3,ht=4.4;
  mk([bx(D.XW-x0,ht,z1-z0,e*(x0+D.XW)/2,ht/2,(z0+z1)/2)],cwall);
  const zf=f>0?z1+.01:z0-.01,xm=e*(x0+D.EX)/2;pl(1.4,1.6,xm,ht-1.05,zf,f>0?0:Math.PI,cr);
  if(f<0){pl(2.2,2.6,xm,1.3,zf-.005,Math.PI,new THREE.MeshBasicMaterial({color:'#121417'}));}
  {const zr=f>0?z1-.15:z0+.15,xa=e*x0,xb=e*(D.EX+.1);RL.push(tb(.024,[xa,ht+1.05,zr],[xb,ht+1.05,zr]),tb(.016,[xa,ht+.55,zr],[xb,ht+.55,zr]));for(let k=0;k<=8;k++){const x=xa+(xb-xa)*k/8;RL.push(tb(.016,[x,ht,zr],[x,ht+1.05,zr]));}}}
 // paredes laterais azuis das bancadas compridas (viradas para os topos)
 for(const s of D.SIDES.slice(0,2)){if(!s.rows||s.low)continue;const dO=D.dO(s),ht=D.top(s)+1.0;for(const e of [-1,1])sbox(s,e>0?D.XL:-D.XL-.3,e>0?D.XL+.3:-D.XL,0,dO,0,ht,BW);}
 PAV.mesh(W,std({color:'#c9cbce',roughness:.9,envMapIntensity:.35,emissive:'#1c1d1f'}),1);PAV.mesh(ST,std({color:'#dcdedf',roughness:.85,envMapIntensity:.35,emissive:'#262626'}),1);
 PAV.mesh(BW,cwall,1);if(DK.length)PAV.mesh(DK,std({color:'#2b2e34',roughness:.8,envMapIntensity:.3,emissive:'#0c0d10'}),1);PAV.mesh(RL,std({color:'#e7e9ec',metalness:.5,roughness:.3}),1);
 // lugares: cadeiras azuis; visitantes no topo direito
 for(const q of D.seatGeo()){const s=q.sd,[x,z]=D.sp2(s,q.a,D.dd(q.i)),o=s.o,h=D.y(q.i,s),rot=ROT(o);
  seats.push({s:PAV.side(s.id),i:q.i,a:q.a,k:0,u:0,v:q.i/(s.rows-1),rot,cp:new V3(x+o[0]*.08,h,z+o[1]*.08),pp:new V3(x+o[0]*.1,h+.44,z+o[1]*.1),
   away:s.id==='E',pri:dr()*.6+(q.i/(s.rows-1))*.3+Math.abs(q.a/s.span)*.1+(s.id==='E'?.05:0),r1:dr(),r2:dr()});}
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.07,.4).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.5,.06).translate(0,.68,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,new THREE.MeshLambertMaterial({color:'#ffffff'}),seats.length),c1=new THREE.Color('#1f2f8f'),c2=new THREE.Color('#283aa3');
 seats.forEach((q,n)=>{SM.setMatrixAt(n,PAV.mat4(q.cp,q.rot));SM.setColorAt(n,dr()<.25?c2:c1);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;PAV.NSEATS=seats.length;
 PAV.crowd(seats,true);};

// ---------- paredes de tijolo branco, janelas lá em cima, balcões com as faixas azuis ----------
PAV.shell=()=>{const XW=D.XW,ZN=D.ZN,ZS=D.ZS,CY=D.CY,WH=CY+.4,ZW=ZN+ZS,zm=(ZS-ZN)/2;
 const back=new THREE.Mesh(new THREE.BoxGeometry(2*XW+.6,26,ZW+.6),std({color:'#1b1d22',roughness:.9,side:THREE.BackSide}));back.position.set(0,12.9,zm);SC.add(back);
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZW),std({color:'#8a8d90',roughness:.9,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(0,-.015,zm);fl.receiveShadow=true;SC.add(fl);
 PAV.sur.material=std({color:'#c9a77a',roughness:.7,envMapIntensity:.3});
 const brick=(Lm,win)=>{const S=32,[c,g]=cnv(Math.round(Lm*S),Math.round(WH*S)),Y=y=>(WH-y)*S;g.fillStyle='#eceae6';g.fillRect(0,0,c.width,c.height);
  g.fillStyle='rgba(150,150,150,.28)';for(let y=0;y<c.height;y+=4){g.fillRect(0,y,c.width,1);const o=(y/4)%2?0:6;for(let x=o;x<c.width;x+=12)g.fillRect(x,y,1,4);}
  if(win){for(let x=1.5*S;x<c.width-1.5*S;x+=3.4*S){const gr=g.createLinearGradient(0,Y(CY-.3),0,Y(CY-2.2));gr.addColorStop(0,'#f6fbff');gr.addColorStop(1,'#cfe2f0');g.fillStyle=gr;g.fillRect(x,Y(CY-.3),2.2*S,1.9*S);g.fillStyle='#9aa3ab';g.fillRect(x+1.1*S-1,Y(CY-.3),2,1.9*S);}}
  return c;};
 const wm=(Lm,win)=>std({map:T(brick(Lm,win)),roughness:.9,envMapIntensity:.3,emissive:'#2a2a28'});
 pl(2*XW,WH,0,WH/2,-ZN,0,wm(2*XW,1));pl(2*XW,WH,0,WH/2,ZS,Math.PI,wm(2*XW,1));pl(ZW,WH,XW,WH/2,zm,-Math.PI/2,wm(ZW,0));pl(ZW,WH,-XW,WH/2,zm,Math.PI/2,wm(ZW,0));
 // balcões dos lados compridos: nível 1 «1893 · DRAGÃO ARENA · 1893», nível 2 «FUTEBOL CLUBE DO PORTO»; camarotes com cadeiras escuras
 const SL=[],GR=[],CO=[],SEA=[];
 const band=(t1,t2)=>{const [c,g]=cnv(4096,128);g.fillStyle=BL;g.fillRect(0,0,4096,128);g.fillStyle='#ffffff';g.textAlign='center';g.textBaseline='middle';
  if(t2){g.fillStyle='#c9cacb';g.beginPath();g.moveTo(1700,0);g.lineTo(2396,0);g.lineTo(2340,128);g.lineTo(1756,128);g.closePath();g.fill();g.fillStyle='#5b4a3d';g.font='700 46px Archivo';g.fillText(t2,2048,68);
   g.fillStyle='#ffffff';g.font='900 78px Archivo';g.fillText(t1,1000,68);g.fillText(t1,3096,68);}
  else{g.font='900 82px Archivo';g.fillText(t1,2048,68);}return T(c);};
 const b1=new THREE.MeshBasicMaterial({map:band('1893','DRAGÃO ARENA')}),b2=new THREE.MeshBasicMaterial({map:band('FUTEBOL CLUBE DO PORTO')});
 const L=2*D.XL+2;
 for(const [zw,sg,yc] of [[ZS,-1,D.top(D.SIDES[1])]]){const z1=zw+sg*4.2,z2=zw+sg*3.2,rot=sg>0?0:Math.PI;
  // laje, faixa da frente, vidro, cadeiras dos camarotes
  SL.push(bx(L,.8,4.2,0,8.3,zw+sg*2.1),bx(L,.8,3.2,0,11.2,zw+sg*1.6));
  pl(L,.8,0,8.3,z1+sg*.005,rot,b1);pl(L,.8,0,11.2,z2+sg*.005,rot,b2);
  for(const [zf,yb] of [[z1,8.7],[z2,11.6]]){const g=pl(L,1.0,0,yb+.5,zf-sg*.15,rot,std({color:'#dcecf5',transparent:true,opacity:.2,roughness:.05,side:THREE.DoubleSide,depthWrite:false}));PAV.noRef.push(g);
   GR.push(tb(.025,[-L/2,yb+1.0,zf-sg*.15],[L/2,yb+1.0,zf-sg*.15]));
   for(let x=-L/2+.8;x<L/2-.5;x+=.55)for(const r of [0,1]){const zz=zf-sg*(.7+r*.9),yy=yb+r*.3;SEA.push(bx(.46,.07,.42,x,yy+.44,zz),bx(.46,.48,.06,x,yy+.68,zz-sg*.2));}
   if(yb>9)for(let x=-L/2+3;x<L/2;x+=6)CO.push(bx(.35,yb-.4-8.7,.35,x,(yb-.4+8.7)/2,zw+sg*2.6));}
  // pilares de betão debaixo do balcão de baixo
  for(let x=-L/2+3;x<L/2;x+=6)CO.push(bx(.45,7.9-yc,.45,x,(7.9+yc)/2,zw+sg*2.6));}
 mk(SL,std({color:'#cfd0d0',roughness:.85,envMapIntensity:.35,emissive:'#262626'}));mk(CO,std({color:'#c2c3c3',roughness:.85}));
 mk(GR,std({color:'#e5e7ea',metalness:.5,roughness:.3}));PAV.noRef.push(mk(SEA,std({color:'#24262c',roughness:.7})));
 // lado de lá: a parede (foto 152; o utilizador: «apenas a parede»; as 2 filas de cadeiras da foto 154 estão nas bancadas): base de betão com portas, camarotes envidraçados vazios, faixa de betão e balcão com gradeamento, sem cadeiras
 {const n0=SC.children.length,sd=D.SIDES[0],w=-1,zf=w*D.NW,zw=w*ZN,y0=D.y(2),yB=4.4,yL=7.4,rot=w<0?0:Math.PI,S2=[],P2=[],G2=[];
  // camarotes: vidro à frente, fundo escuro, divisórias, cadeiras escuras em duas filas
  const gl=pl(L,yB-y0-.15,0,(y0+yB-.15)/2,zf,rot,std({color:'#cfe4f0',transparent:true,opacity:.22,roughness:.05,metalness:.1,side:THREE.DoubleSide,depthWrite:false}));PAV.noRef.push(gl);
  pl(L,yB-y0,0,(y0+yB)/2,zf+w*2.4,rot,new THREE.MeshBasicMaterial({color:'#20242b'}));
  for(let x=-L/2;x<=L/2+.01;x+=4)P2.push(bx(.1,yB-y0,2.4,x,(y0+yB)/2,zf+w*1.2));
  S2.push(bx(L+2,y0,Math.abs(zw-zf),0,y0/2,(zf+zw)/2));
  // entradas para os balneários nas pontas da parede, junto aos topos (foto 153: «a entrada para os balneários é nas laterais»)
  for(const x of [-18.2,18.2]){pl(1.9,y0-.15,x,(y0-.15)/2,zf-w*.012,rot,new THREE.MeshBasicMaterial({color:'#1b1e23'}));
   S2.push(bx(.12,y0-.1,.25,x-1.0,(y0-.1)/2,zf-w*.1),bx(.12,y0-.1,.25,x+1.0,(y0-.1)/2,zf-w*.1),bx(2.12,.14,.25,x,y0-.05,zf-w*.1));}
  // ecrã escuro lá em cima nesta parede, do lado do topo direito (foto 153)
  {const [c,g]=cnv(512,300);g.fillStyle='#141a2e';g.fillRect(0,0,512,300);g.fillStyle='rgba(60,80,140,.18)';for(let y=0;y<300;y+=6)g.fillRect(0,y,512,2);
   mk([bx(5.4,3.2,.25,13.5,11.6,zw-w*.13)],std({color:'#0d0f14',roughness:.5}));pl(5.2,3.0,13.5,11.6,zw-w*.27,rot,std({map:T(c),roughness:.35,metalness:.2,emissive:'#0a0d18'}));}
  // faixa de betão por cima dos camarotes, com «DRAGÃO ARENA» em letras escuras
  S2.push(bx(L,yL-yB,Math.abs(zw-zf),0,(yB+yL)/2,(zf+zw)/2));
  pl(14,1.1,0,(yB+yL)/2,zf-w*.01,rot,new THREE.MeshBasicMaterial({map:textTex('DRAGÃO ARENA',14,1.1,'#cbcbc9','#5b4a3d','',700)}));
  // balcão de cima: gradeamento com vidro e duas filas de cadeiras escuras
  const g2=pl(L,1.0,0,yL+.5,zf+w*.12,rot,std({color:'#dcecf5',transparent:true,opacity:.2,roughness:.05,side:THREE.DoubleSide,depthWrite:false}));PAV.noRef.push(g2);
  G2.push(tb(.025,[-L/2,yL+1.0,zf+w*.12],[L/2,yL+1.0,zf+w*.12]));for(let x=-L/2;x<=L/2+.01;x+=2.4)G2.push(tb(.02,[x,yL,zf+w*.12],[x,yL+1.0,zf+w*.12]));
  mk(S2,std({color:'#cbcbc9',roughness:.85,envMapIntensity:.35,emissive:'#2a2a29'}));mk(P2,std({color:'#e9e9e7',roughness:.8}));
  mk(G2,std({color:'#e5e7ea',metalness:.5,roughness:.3}));
  // com a câmara do outro lado («Mudar de lado») estes camarotes e o balcão ficam por baixo dela e tapavam a pista: escondem-se
  PAV.hideN=(PAV.hideN||[]).concat(SC.children.slice(n0));}
};

// ---------- redes escuras atrás das balizas ----------
PAV.nets=()=>{const [c,g]=cnv(64,64);g.fillStyle='#1a1c20';g.fillRect(0,0,64,2);g.fillRect(0,0,2,64);const t=T(c,true),z0=-D.EZ+.4,z1=D.EZ-.4,wn=z1-z0,hn=7;
 for(const e of [1,-1]){const gm=new THREE.PlaneGeometry(wn,hn),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*wn/.1,uv.getY(i)*hn/.1);
  const m=new THREE.Mesh(gm,std({map:t,transparent:true,alphaTest:.01,side:THREE.DoubleSide,depthWrite:false,roughness:1}));m.position.set(e*20.6,hn/2,0);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  PAV.noRef.push(mk([tb(.025,[e*20.6,hn-.05,z0],[e*20.6,hn-.05,z1]),tb(.03,[e*20.6,.04,z0],[e*20.6,.04,z1])],std({color:'#1a1c20',roughness:1})));}};

// ---------- teto branco com vigas fundas e luzes em linha ----------
PAV.roof=()=>{const XW=D.XW,ZN=D.ZN,ZS=D.ZS,CY=D.CY,ZW=ZN+ZS,zm=(ZS-ZN)/2;
 const ce=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZW),std({color:'#f1f1ef',roughness:.9,side:THREE.DoubleSide,emissive:'#5d5d5b'}));ce.rotation.x=Math.PI/2;ce.position.set(0,CY+.02,zm);SC.add(PAV.ceil(ce,CY-.4));PAV.noRef.push(ce);
 const BM=[],LT=[];for(let x=-XW+1.7;x<XW;x+=3.4){BM.push(bx(.45,1.5,ZW,x,CY-.75,zm));for(const dx of [-1.05,1.05]){const g=new THREE.PlaneGeometry(.12,ZW-2);g.rotateX(Math.PI/2);LT.push([g,PAV.mat4(new V3(x+dx,CY-.03,zm),0)]);}}
 PAV.ceil(PAV.mesh(BM,std({color:'#f4f4f2',roughness:.85,emissive:'#4c4c4a'}),1),CY-.4);PAV.ceil(PAV.mesh(LT,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide})),CY-.4);
 // colunas de som penduradas
 const SP=[];for(const [x,z] of [[-12,-6],[12,-6],[-12,6],[12,6],[0,-9],[0,9]])SP.push(bx(.36,.62,.42,x,CY-1.7,z),bx(.36,.62,.42,x+.45,CY-1.7,z));
 PAV.ceil(PAV.mesh(SP,std({color:'#1d1f23',roughness:.6}),1),CY-.4);};

// ---------- ecrã gigante «DESDE 1893» por cima do topo esquerdo e placa FC PORTO ----------
PAV.post.push(I=>{const XW=D.XW;
 // o teto branco refletia-se muito no piso e desbotava as cores: o piso fica menos espelhado aqui
 for(const m of SC.children)if(m.isMesh&&m.geometry&&m.geometry.parameters&&m.geometry.parameters.width===40&&m.geometry.parameters.height===20&&m.material&&m.material.map){m.material.opacity=.97;m.material.needsUpdate=true;}
 const [cv,g]=cnv(768,288),tex=T(cv),H=PAV.club,A=PAV.awayClub;let last='';
 const draw=()=>{const sc=($('sc')?$('sc').textContent:'2 – 2').replace(/\s/g,''),ck=$('clk')?$('clk').textContent:'38:12',key=sc+ck;if(key===last)return;last=key;
  const [a,b]=sc.split(/[–-]/);const gr=g.createLinearGradient(0,0,768,0);gr.addColorStop(0,'#0e2f8a');gr.addColorStop(1,'#1d4fc4');g.fillStyle=gr;g.fillRect(0,0,768,288);
  // sem o emblema (pedido do utilizador), para caber tudo: «DESDE 1893» e o relógio em cima, equipas e resultado em baixo
  g.fillStyle='#ffffff';g.textAlign='left';g.textBaseline='middle';g.font='800 42px Archivo';g.fillText('DESDE 1893',40,70);
  g.textAlign='right';g.fillStyle='#ffd56e';g.font='900 48px Archivo';g.fillText(ck,728,70);
  g.fillStyle='#ffffff';g.font='900 74px Archivo';g.textAlign='left';g.fillText(PAV.home.ini,40,190);g.textAlign='right';g.fillText(PAV.away.ini,728,190);
  g.textAlign='center';g.font='900 84px Archivo';g.fillText((a||'2')+' – '+(b||'2'),384,190);tex.needsUpdate=true;};
 const G=new THREE.Group();G.position.set(-XW+.4,D.top(D.SIDES[2])+3.0,0);G.rotation.y=Math.PI/2;SC.add(G);
 G.add(new THREE.Mesh(new THREE.BoxGeometry(9.4,3.6,.3),std({color:'#0d0f14',roughness:.6})));
 const p=new THREE.Mesh(new THREE.PlaneGeometry(9.2,3.45),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.16;p.onBeforeRender=draw;draw();G.add(p);PAV.noRef.push(G);
 pl(3.0,1.5,XW-.05,D.top(D.SIDES[2])+3.2,-7,-Math.PI/2,new THREE.MeshBasicMaterial({map:textTex('FC PORTO',3,1.5,BL,'#ffffff')}));
});
}}
