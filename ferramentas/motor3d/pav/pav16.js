// ===================== pavilhão especial: Alenquer e Benfica — Pavilhão Zeca Carmo e João Lota, feito pelas fotos e pelo vídeo =====================
// Fotos 155–161 e vídeo Alenquer–Benfica B (16/12/2026). Lado de lá (N): bancada comprida de cadeiras vermelhas, com rede e corrimão vermelhos
// à frente e, por trás, a parede branca com riscas vermelhas, «SPORT ALENQUER E BENFICA» e os emblemas. Topo da direita (E): bancada de cadeiras
// vermelhas com as faixas dos adeptos e o marcador na parede. Topo da esquerda (W): degraus de betão sem cadeiras e um bloco branco no canto.
// Lado dos bancos (S): edifício de dois pisos com colunas e placas, sala envidraçada com «SPORT ALENQUER E BENFICA», o painel pintado da vila
// e um camarote aberto. Piso cinzento claro com as linhas do hóquei a vermelho e o emblema ao meio; teto escuro em duas águas com treliças
// de aço escuras e luzes redondas. A câmara da televisão fica na bancada comprida: é a vista com «Mudar de lado».
// Placas e painéis com os patrocinadores do jogo (não os das fotos); textos do clube e da vila podem ficar.
{
const A={SD:.8,EAVE:8.6,CY:11.2,ZS:14.2,UP:2.6,RD:1.6,TOP:7.6};
// lado dos bancos: colunas (de E para W), troços com recuo aberto em baixo e o bloco do meio (azulejos, sala envidraçada, faixa, varanda)
A.PIL=[21.0,17.6,14.0,10.4,6.8,3.2,-.5,-8.1,-11.7,-15.3,-19.3,-21.0];A.OPEN=[[-.5,21.2],[-21.2,-8.1]];A.BLK=[-8.1,-.5];
A.recGeo=()=>{const L=[];for(const [x0,x1] of A.OPEN)for(let x=x0+.35;x<=x1-.3;x+=.5){if(A.PIL.some(c=>Math.abs(c-x)<.42))continue;L.push(x);}return L;};
A.dO=s=>.3+s.rows*A.SD;A.dd=i=>.3+i*A.SD+A.SD/2;A.y=(s,i)=>s.b+i*s.sh;A.top=s=>A.y(s,s.rows-1);
{const N1={id:'N',o:[0,-1],fr:11.0,rows:8,b:1.1,sh:.4,span:20.6,sec:[[-20.6,-10.6],[-9.6,-.5],[.5,9.6],[10.6,20.6]],gaps:[[-10.6,-9.6],[-.5,.5],[9.6,10.6]],mesh:1},
  E1={id:'E',o:[1,0],fr:21.2,rows:10,b:1.1,sh:.45,span:9.6,lo:-9.6,hi:9.6,sec:[[-9.6,5.9],[7.1,9.6]],gaps:[[5.9,7.1]]},
  // topo da esquerda: degraus sem cadeiras; em z vai de −9,6 (lado de lá) a +4,6 (bloco do canto); para o W, a = −z
  W1={id:'Wt',o:[-1,0],fr:21.2,rows:8,b:1.1,sh:.45,span:9.6,lo:-4.6,hi:9.6,sec:[[-4.6,2.0],[3.0,9.6]],gaps:[[2.0,3.0]],bare:1};
 A.LOW=[N1,E1,W1];}
A.ZN=A.LOW[0].fr+A.dO(A.LOW[0])+1.2;A.XE=A.LOW[1].fr+A.dO(A.LOW[1])+.8;A.XW=A.LOW[2].fr+A.dO(A.LOW[2])+.8;
A.ZR=(A.ZS-A.ZN)/2;A.ry=z=>A.EAVE+(A.CY-A.EAVE)*(1-Math.abs(z-A.ZR)/((A.ZS+A.ZN)/2));
A.sp2=(s,a,d)=>[s.o[0]*(s.fr+d)-s.o[1]*a,s.o[1]*(s.fr+d)+s.o[0]*a];
A.seatGeo=()=>{const L=[];for(const s of A.LOW)for(let i=0;i<s.rows;i++)s.sec.forEach((r,k)=>{for(let a=r[0]+.25;a<=r[1]-.249;a+=.5)L.push({sd:s,i,a,k});});return L;};
A.CLUBS=PAVD.clubs.filter(c=>c.pv==='Pavilhão Zeca Carmo e João Lota').map(c=>c.n);if(!A.CLUBS.includes('Alenquer e Benfica'))A.CLUBS.push('Alenquer e Benfica');
PAV.SPECIALS=PAV.SPECIALS||{};{const n=A.seatGeo().length+A.recGeo().length;for(const c of A.CLUBS)PAV.SPECIALS[c]=n;}
if(A.CLUBS.includes(PAV.club.n)){
PAV.A16=A;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=1.1;PAV.capEst=false;
{const mkS=s=>Object.assign({},PAV.SIDE0[s.id],{front:s.fr,rows:s.rows,span:s.span,aisles:s.gaps.map(g=>(g[0]+g[1])/2)});
 PAV.SIDES=A.LOW.map(mkS);PAV.has=id=>PAV.SIDES.some(s=>s.id===id);PAV.side=id=>PAV.SIDES.find(s=>s.id===id);}
PAV.WD={N:A.ZN,S:A.ZS,E:A.XE,W:A.XW};PAV.RF={c:A.CY,r:0};PAV.NSEATS=PAV.SPECIALS[PAV.club.n];
let as=1931;const arr=()=>(as=(as*16807)%2147483647)/2147483647;
const RED='#c8161d',RDK='#9e0f15',LRED='#d9302c',WHT='#f3f3f0',CONC='#c3c6c7',STEEL='#4f3532';
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
const tb=(r,a,b,seg)=>{const P=new V3(...a),Q=new V3(...b),g=new THREE.CylinderGeometry(r,r,P.distanceTo(Q),seg||6);
 return [g,new THREE.Matrix4().compose(P.clone().add(Q).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),Q.clone().sub(P).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const ROT=o=>Math.atan2(o[0],o[1]);
const imgFit=(g,im,cx,cy,mw,mh)=>{if(!im)return;const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;const k=Math.min(mw/w,mh/h);g.drawImage(im,cx-w*k/2,cy-h*k/2,w*k,h*k);};
const sbox=(s,a1,a2,d1,d2,y1,y2,arr)=>{const [x,z]=A.sp2(s,(a1+a2)/2,(d1+d2)/2);arr.push(bx(a2-a1,y2-y1,d2-d1,x,(y1+y2)/2,z,ROT(s.o)));};
const SPN=()=>{const L=(PAV.sp||[]).map(s=>s.nm);return L.length?L:['AZEMAD'];};
const CLUB='SPORT ALENQUER E BENFICA';

// ---------- piso: cinzento claro, hóquei a vermelho, emblema num círculo branco ao meio, publicidade (vídeo) ----------
floorTex=function(I){const S=100,[c,g]=cnv(4000,2000),X=x=>(x+20)*S,Y=z=>(z+10)*S;
 g.fillStyle='#d3d6d5';g.fillRect(0,0,4000,2000);
 for(let k=0;k<2600;k++){const x=arr()*4000,y=arr()*2000,r=20+arr()*90;g.fillStyle=`rgba(${arr()<.5?'255,255,255':'120,125,125'},${.025+arr()*.035})`;g.beginPath();g.arc(x,y,r,0,7);g.fill();}
 const ln=(col,w,P)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();};
 const ar=(col,w,x,z,r,a0,a1)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();};
 // publicidade no chão, virada para a câmara da televisão (lado de lá)
 {const sp=SPN(),flg=(t,x,z,w,h,bg,fg,bd)=>{if(!t)return;t=String(t).toUpperCase();g.save();g.translate(X(x),Y(z));g.rotate(Math.PI);
   if(bg){g.fillStyle=bg;g.fillRect(-w*S/2,-h*S/2,w*S,h*S);}if(bd){g.strokeStyle=bd;g.lineWidth=6;g.strokeRect(-w*S/2+3,-h*S/2+3,w*S-6,h*S-6);}
   g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';fit(g,t,900,(w-.5)*S,h*.62*S,bg?'':'italic');g.fillText(t,0,h*.04*S);g.restore();};
  flg(sp[0],-7.6,-2.6,9.4,1.15,null,'#2a2d33');
  flg(sp[1]||sp[0],8.6,-6.6,4.8,1.1,'#1d4a9e','#ffffff');
  flg(sp[2]||'AZEMAD',-8.4,-8.4,4.6,.9,RED,'#ffffff');
  flg(sp[1]||'AZEMAD',-11.2,8.2,4.4,.95,'#f7f7f5','#1f8a3a','#e0662a');flg(sp[0],11.2,8.2,4.4,.95,'#f7f7f5','#1f8a3a','#e0662a');}
 // círculo branco com o emblema
 g.fillStyle='#f8f8f6';g.beginPath();g.arc(X(0),Y(0),3.0*S,0,7);g.fill();PAV.cfit(g,I.fcp,X(0),Y(0),PAV.CR*S,4.4*S);
 // hóquei a vermelho: linha do meio, círculo central, linhas de golo, áreas, área do guarda-redes e marcas
 ln(LRED,7,[[0,-10],[0,10]]);ar(LRED,7,0,0,3,0,7);
 for(const s of [1,-1]){const gx=s*(20-2.7);ln(LRED,7,[[gx,-10],[gx,10]]);g.strokeStyle=LRED;g.lineWidth=8;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  {const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar(LRED,8,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}
  g.fillStyle=LRED;for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 return c;};

// ---------- tabelas brancas com a publicidade e uma risca vermelha em baixo ----------
adsTex=function(I){const [c,g]=cnv(4096,256);g.fillStyle='#f6f6f3';g.fillRect(0,0,4096,256);g.fillStyle=RED;g.fillRect(0,214,4096,42);
 const P=['aze','sp0','crest','sab','sp1','roll','sp2','lg','hm'].filter(a=>!a.startsWith('sp')||PAV.sp[+a[2]]);let x=0,i=0;
 while(x<4096){const a=P[i++%P.length],w=a==='crest'?230:a==='sab'?640:520;g.save();g.beginPath();g.rect(x+10,10,w-20,196);g.clip();g.textAlign='center';g.textBaseline='middle';
  if(a==='aze')imgFit(g,I.aze,x+w/2,108,w-140,110);
  if(a==='sab'){g.fillStyle=RDK;fit(g,CLUB,900,w-60,58);g.fillText(CLUB,x+w/2,110);}
  if(a==='lg'){const t=(PAV.lg||'').toUpperCase();g.fillStyle='#2b2f36';fit(g,t,900,w-80,58);g.fillText(t,x+w/2,110);}
  if(a==='roll'){g.fillStyle=RED;fit(g,'ROLL LINE',900,w-110,80,'italic');g.fillText('ROLL LINE',x+w/2,110);}
  if(a==='hm'){g.fillStyle='#b58a12';fit(g,'HOQUEI MANAGER',900,w-90,58);g.fillText('HOQUEI MANAGER',x+w/2,110);}
  if(a.startsWith('sp')){const s=PAV.sp[+a[2]];g.fillStyle=['#1d4a9e',RED,'#2b2f36'][+a[2]%3];fit(g,s.nm.toUpperCase(),900,w-110,80);g.fillText(s.nm.toUpperCase(),x+w/2,110);}
  if(a==='crest')imgFit(g,I.fcp,x+w/2,108,150,150);
  g.restore();g.fillStyle='#dcdcd8';g.fillRect(x+w-2,14,2,190);x+=w;}
 return c;};

// ---------- bancadas: comprida (N) e topo da direita (E) com cadeiras vermelhas, topo da esquerda (W) com degraus; cantos ----------
buildStands=function(ad,I){const W=[],ST=[],FW=[],RL=[],WB=[],SW=[],seats=[];
 for(const s of A.LOW){const dO=A.dO(s),tp=A.top(s),lo=s.id==='N'?-s.span:s.lo,hi=s.id==='N'?s.span:s.hi;
  for(let i=0;i<s.rows;i++){const d=A.dd(i),h=A.y(s,i);
   for(const [a0,a1] of s.sec)sbox(s,a0,a1,d-A.SD/2,d+A.SD/2,0,h,W);
   for(const [a0,a1] of s.gaps){sbox(s,a0,a1,d,d+A.SD/2,0,h,ST);sbox(s,a0,a1,d-A.SD/2,d,0,h-s.sh/2,ST);}}
  // muro branco da frente; rede e corrimão vermelho só na bancada comprida (fotos 155 e 160); atrás das balizas não há vedação
  sbox(s,lo,hi,0,.3,0,s.b,FW);
  if(s.mesh){const p=A.sp2(s,lo,.15),q=A.sp2(s,hi,.15),yt=s.b+(s.mesh?1.1:1.0);RL.push(tb(.035,[p[0],yt,p[1]],[q[0],yt,q[1]]),tb(.025,[p[0],s.b+.06,p[1]],[q[0],s.b+.06,q[1]]));
   for(let a=lo;a<=hi+.01;a+=s.mesh?2.06:2.4){const r=A.sp2(s,Math.min(a,hi),.15);RL.push(tb(.03,[r[0],s.b,r[1]],[r[0],yt,r[1]]));}
   if(s.mesh){const L=hi-lo,[c,g]=cnv(Math.round(L*40),42);g.clearRect(0,0,c.width,42);g.fillStyle='rgba(214,217,219,.5)';
    for(let x=0;x<c.width;x+=4)g.fillRect(x,0,1,42);for(let y=0;y<42;y+=4)g.fillRect(0,y,c.width,1);
    const t=T(c);const m=new THREE.Mesh(new THREE.PlaneGeometry(L,1.04),std({map:t,transparent:true,alphaTest:.05,side:THREE.DoubleSide,depthWrite:false,roughness:.6,metalness:.3}));
    const [mx,mz]=A.sp2(s,(lo+hi)/2,.15);m.position.set(mx,s.b+.55,mz);m.rotation.y=ROT(s.o);SC.add(m);PAV.noRef.push(m);}}
  // corredor atrás da última fila até à parede
  const wk=({N:A.ZN,E:A.XE,Wt:A.XW})[s.id]-s.fr;sbox(s,lo,hi,dO,wk,0,tp,W);
  // paredes brancas dos lados dos topos (viradas para o lado de lá e para o lado dos bancos)
  if(s.id!=='N')for(const a of [lo,hi])sbox(s,a-(a===lo?.3:0),a+(a===hi?.3:0),.3,dO+.1,0,tp+1.0,SW);}
 const XW=A.XW,XE=A.XE,ZN=A.ZN,ZS=A.ZS,N1=A.LOW[0],tN=A.top(N1);
 // cantos do lado de lá: betão até ao alto da bancada comprida
 W.push(bx(XE-20.6,tN,ZN-9.6,(XE+20.6)/2,tN/2,(-ZN-9.6)/2),bx(XW-20.6,tN,ZN-9.6,(-XW-20.6)/2,tN/2,(-ZN-9.6)/2));
 // canto do topo da direita × lado dos bancos: bloco branco com porta; canto do topo da esquerda × lado dos bancos: bloco de dois pisos (vídeo)
 const tE=A.top(A.LOW[1])+1.0;WB.push(bx(XE-21.2,tE,ZS-9.6,(XE+21.2)/2,tE/2,(ZS+9.6)/2));
 WB.push(bx(XW-21.2,6.0,ZS-4.6,(-XW-21.2)/2,3.0,(ZS+4.6)/2));
 {const dk=new THREE.MeshBasicMaterial({color:'#17191c'});pl(1.4,2.2,21.19,1.1,12.4,-Math.PI/2,dk);pl(1.5,2.3,-21.19,1.15,11.6,Math.PI/2,dk);pl(1.3,1.0,-21.19,4.4,8.0,Math.PI/2,std({color:'#9fb3c0',roughness:.2,metalness:.3}));
  const [c,g]=cnv(512,160);g.fillStyle='#ffffff';g.fillRect(0,0,512,160);imgFit(g,I.aze,256,80,440,110);pl(3.0,.95,-21.18,4.6,11.4,Math.PI/2,std({map:T(c),roughness:.8,emissive:'#303030'}));}
 // relógio dos 45 segundos (ataque) na frente das bancadas dos topos (vídeo)
 {const [c,g]=cnv(256,128);g.fillStyle='#0d0d0f';g.fillRect(0,0,256,128);g.fillStyle='#ff3b1f';g.font='900 96px Archivo';g.textAlign='center';g.textBaseline='middle';g.fillText('45',128,68);
  const m=new THREE.MeshBasicMaterial({map:T(c)});for(const [x,z,r] of [[21.05,5.2,-Math.PI/2],[-21.05,-5.2,Math.PI/2]]){mk([bx(.12,.5,1.0,x+(x>0?.07:-.07),1.65,z)],std({color:'#0d0d0f'}));pl(.92,.46,x,1.65,z,r,m);}}
 PAV.mesh(W,std({color:CONC,roughness:.9,envMapIntensity:.3,emissive:'#1e1e1e'}),1);PAV.mesh(ST,std({color:'#d2d4d4',roughness:.85,envMapIntensity:.3,emissive:'#232323'}),1);
 PAV.mesh(FW,std({color:WHT,roughness:.8,envMapIntensity:.35,emissive:'#262626'}),1);PAV.mesh(WB,std({color:'#eeeeea',roughness:.85,envMapIntensity:.35,emissive:'#252525'}),1);
 PAV.mesh(SW,std({color:'#ecebe7',roughness:.85,envMapIntensity:.35,emissive:'#242424'}),1);PAV.mesh(RL,std({color:RED,metalness:.35,roughness:.45,emissive:'#2a0406'}),1);
 // lugares: cadeiras vermelhas (N e E); no topo da esquerda o público senta-se nos degraus; visitantes na ponta do topo da esquerda do lado de lá
 for(const q of A.seatGeo()){const s=q.sd,o=s.o,h=A.y(s,q.i),rot=ROT(o),v=s.rows>1?q.i/(s.rows-1):0;
  if(s.bare){const [x,z]=A.sp2(s,q.a+(arr()-.5)*.08,A.dd(q.i)-.21);seats.push({s:PAV.side(s.id),i:q.i,a:q.a,k:0,u:0,v,rot,bare:1,pp:new V3(x,h+.03,z),
    away:q.a>5.5,pri:arr()*.6+v*.3+Math.abs(q.a-2.5)/7*.1+.05,r1:arr(),r2:arr()});continue;}
  const [x,z]=A.sp2(s,q.a,A.dd(q.i));
  seats.push({s:PAV.side(s.id),i:q.i,a:q.a,k:0,u:0,v,rot,cp:new V3(x+o[0]*.08,h,z+o[1]*.08),pp:new V3(x+o[0]*.1,h+.44,z+o[1]*.1),
   away:false,pri:arr()*.6+v*.3+Math.abs(q.a/s.span)*.1,r1:arr(),r2:arr()});}
 // recuo aberto do lado dos bancos: uma fila de cadeiras vermelhas com gente sentada (fotos 155, 161 e vídeo)
 for(const x of A.recGeo())seats.push({s:PAV.SIDE0.S,i:0,a:x,k:0,u:0,v:0,rot:0,cp:new V3(x,0,A.ZS+1.13),pp:new V3(x,.44,A.ZS+1.15),away:false,pri:arr()*.6+.25,r1:arr(),r2:arr(),rec16:1});
 const ch=seats.filter(q=>!q.bare);
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.07,.4).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.4,.06).translate(0,.64,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,new THREE.MeshLambertMaterial({color:'#ffffff'}),ch.length),c1=new THREE.Color('#c4161c'),c2=new THREE.Color('#ad1219');
 ch.forEach((q,n)=>{SM.setMatrixAt(n,PAV.mat4(q.cp,q.rot));SM.setColorAt(n,arr()<.3?c2:c1);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;PAV.NSEATS=seats.length;
 PAV.crowd(seats,true);};

// ---------- paredes: N branca com riscas vermelhas e o nome do clube; topos com faixas; edifício do lado dos bancos ----------
PAV.shell=()=>{const XW=A.XW,XE=A.XE,ZN=A.ZN,ZS=A.ZS,CY=A.CY,EV=A.EAVE,ZW=ZN+ZS,XL=XW+XE,zm=(ZS-ZN)/2,xm=(XE-XW)/2,ppm=40,I=IMG;
 const RD=A.RD,back=new THREE.Mesh(new THREE.BoxGeometry(XL+.6,26,ZW+RD+.7),std({color:'#e9e8e4',roughness:.9,side:THREE.BackSide}));back.position.set(xm,12.9,zm+(RD+.1)/2);SC.add(back);
 {const fl=new THREE.Mesh(new THREE.PlaneGeometry(XL,ZW+RD),std({color:'#b9bcbc',roughness:.85,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(xm,-.015,zm+RD/2);fl.receiveShadow=true;SC.add(fl);}
 PAV.sur.material=std({color:'#c7cac9',roughness:.75,envMapIntensity:.3});
 const im={};{const ld=(k,src)=>{if(!src)return;const i=new Image();i.src=src;im[k]=i;};ld('crest',I&&I.fcp);ld('aze',I&&I.aze);}
 const wall=(L,H,draw)=>{const [c,g]=cnv(Math.round(L*ppm),Math.round(H*ppm)),Y=y=>(H-y)*ppm;g.fillStyle=WHT;g.fillRect(0,0,c.width,c.height);
  g.fillStyle='rgba(150,150,145,.10)';for(let y=0;y<c.height;y+=.4*ppm)g.fillRect(0,y,c.width,1);
  const t=T(c);draw(g,c.width,Y,()=>{t.needsUpdate=true;});return std({map:t,roughness:.88,envMapIntensity:.3,emissive:'#272727'});};
 const stripe=(g,w,Y,y,h)=>{g.fillStyle=RED;g.fillRect(0,Y(y+h),w,h*ppm);};
 const board=(g,Y,cx,y0,w,h,t,col,bg,sub)=>{g.fillStyle=bg||'#fbfbf9';g.fillRect(cx-w*ppm/2,Y(y0+h),w*ppm,h*ppm);g.strokeStyle='rgba(0,0,0,.18)';g.lineWidth=2;g.strokeRect(cx-w*ppm/2,Y(y0+h),w*ppm,h*ppm);
  g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';fit(g,t,900,(w-.3)*ppm,Math.min(h*(sub?.42:.58),1.1)*ppm);g.fillText(t,cx,Y(y0+h*(sub?.62:.5)));
  if(sub){g.fillStyle='#4a4f56';fit(g,sub,700,(w-.4)*ppm,h*.22*ppm);g.fillText(sub,cx,Y(y0+h*.24));}};
 const sp=SPN(),S=i=>String(sp[i%sp.length]).toUpperCase();
 const crestAt=(g,Y,cx,y,s,redraw)=>{const draw=()=>imgFit(g,im.crest,cx,Y(y),s*ppm,s*ppm);if(im.crest&&im.crest.complete)draw();else if(im.crest)im.crest.addEventListener('load',()=>{draw();redraw();});};
 // lado de lá (N): parede branca com duas riscas vermelhas, «SPORT ALENQUER E BENFICA» e dois emblemas (fotos 158 e 159); faixa da vila no canto (foto 157)
 pl(XL,EV,xm,EV/2,-ZN,0,wall(XL,EV,(g,w,Y,re)=>{const P=x=>(x+XW)*ppm;stripe(g,w,Y,7.95,.14);stripe(g,w,Y,6.95,.1);
  g.fillStyle=RDK;g.textAlign='center';g.textBaseline='middle';g.font=`700 ${.62*ppm}px Archivo`;g.fillText(CLUB,P(0),Y(6.3));
  crestAt(g,Y,P(-7.3),6.35,.95,re);crestAt(g,Y,P(7.3),6.35,.95,re);
  g.fillStyle=RED;g.fillRect(P(-26),Y(7.6),4.2*ppm,2.6*ppm);g.fillStyle='#ffffff';g.textAlign='center';g.font=`900 ${.62*ppm}px Archivo`;g.fillText('ALENQUER',P(-23.9),Y(6.95));
  g.font=`700 ${.36*ppm}px Archivo`;g.fillText('PRESÉPIO DE PORTUGAL',P(-23.9),Y(6.35));g.fillStyle='rgba(255,255,255,.7)';g.fillRect(P(-25.4),Y(5.55),3.0*ppm,.04*ppm);}));
 // lado dos bancos (S), refeito pelas fotos 155, 156, 161 e pelo vídeo. Em baixo: recuo aberto com gente sentada atrás de um muro baixo com placas
 // (só o bloco do meio é parede, com o painel de azulejos da vila). Por cima: entre colunas brancas, placas em três filas; um cartaz alto na ponta
 // da direita e um grande na da esquerda; no bloco do meio a sala envidraçada, a faixa do clube (3D) e a varanda aberta por cima.
 const up=A.UP,tp=A.TOP,PIL=A.PIL;let kk=0;const nx=()=>S(kk++);
 const BG=[['#fbfbf9','#1d4a9e'],['#fbfbf9',RED],['#1f7a3a','#ffffff'],['#fbfbf9','#2b2f36'],['#2b2f36','#f4c21a'],['#fbfbf9','#1f8a3a'],['#e8eef6','#1d4a9e'],['#fbfbf9','#b06a12']];
 // placa: nomes compridos em placas estreitas vão em duas linhas (não saem da placa)
 const bd=(g,Y,P,x0,x1,y0,h,t,i)=>{const c=BG[(i==null?kk:i)%BG.length],w=Math.abs(x0-x1),cx=P((x0+x1)/2),wd=String(t).split(' ');
  g.font=`900 ${Math.round(h*.5*ppm)}px Archivo`;const one=fit(g,t,900,(w-.3)*ppm,Math.min(h*.58,1.1)*ppm);
  if(one>=h*.3*ppm||wd.length<2){board(g,Y,cx,y0,w,h,t,c[1],c[0]);return;}
  board(g,Y,cx,y0,w,h,'',c[1],c[0]);const k=Math.ceil(wd.length/2),L=[wd.slice(0,k).join(' '),wd.slice(k).join(' ')];g.fillStyle=c[1];g.textAlign='center';g.textBaseline='middle';
  const f=Math.min(...L.map(l=>fit(g,l,900,(w-.25)*ppm,h*.36*ppm)));g.font=`900 ${f}px Archivo`;g.fillText(L[0],cx,Y(y0+h*.7));g.fillText(L[1],cx,Y(y0+h*.3));};
 {const H=EV-up;pl(XL,H,xm,up+H/2,ZS,Math.PI,wall(XL,H,(g,w,Yh,re)=>{const P=x=>(XE-x)*ppm,Y=y=>Yh(y-up);
  g.fillStyle='rgba(0,0,0,.13)';g.fillRect(0,Y(2.72),w,.1*ppm);
  const bays=[];for(let i=0;i<PIL.length-1;i++)bays.push([PIL[i]-.22,PIL[i+1]+.22]);
  bays.forEach(([a,b],i)=>{const m=(a+b)/2,half=(x0,x1,y0,h)=>{bd(g,Y,P,x0,m+.04,y0,h,nx());bd(g,Y,P,m-.04,x1,y0,h,nx());};
   if(i===0){board(g,Y,P(m),3.15,a-b-.5,3.75,nx(),'#ffffff','#1d4a9e');return;}            // cartaz alto (vídeo)
   if(i===6){ // bloco do meio
    g.fillStyle='#eceae6';g.fillRect(P(a),Y(4.42),(a-b)*ppm,(4.42-2.78)*ppm);
    const gx0=a-.35,gx1=b+.35,gy0=2.98,gy1=4.28,gr=g.createLinearGradient(0,Y(gy1),0,Y(gy0));gr.addColorStop(0,'#f1e6cf');gr.addColorStop(.25,'#7d8a94');gr.addColorStop(1,'#39424a');
    g.fillStyle=gr;g.fillRect(P(gx0),Y(gy1),(gx0-gx1)*ppm,(gy1-gy0)*ppm);
    for(let k=0;k<9;k++){const hx=gx0-.5-k*.78-arr()*.25;g.fillStyle='rgba(28,30,34,.75)';g.fillRect(P(hx)-.17*ppm,Y(3.75),.34*ppm,.62*ppm);g.beginPath();g.arc(P(hx),Y(3.88),.12*ppm,0,7);g.fill();}
    g.fillStyle='rgba(255,255,255,.16)';g.beginPath();g.moveTo(P(gx0),Y(gy1));g.lineTo(P(gx0-1.6),Y(gy1));g.lineTo(P(gx0-.6),Y(gy0));g.lineTo(P(gx0),Y(gy0));g.fill();
    g.fillStyle=RED;g.fillRect(P(gx0),Y(gy0+.07),(gx0-gx1)*ppm,.07*ppm);g.fillRect(P(gx0),Y(gy1),(gx0-gx1)*ppm,.07*ppm);
    for(let k=0;k<=6;k++){const x=gx0-k*(gx0-gx1)/6;g.fillRect(P(x)-.04*ppm,Y(gy1),.08*ppm,(gy1-gy0)*ppm);}
    // varanda aberta por cima da faixa: parede do fundo à sombra, teto, colunas de som
    const vy0=5.35,vy1=7.3,vg=g.createLinearGradient(0,Y(vy1),0,Y(vy0));vg.addColorStop(0,'#7f858b');vg.addColorStop(.3,'#b9bec2');vg.addColorStop(1,'#d3d6d8');
    g.fillStyle=vg;g.fillRect(P(a),Y(vy1),(a-b)*ppm,(vy1-vy0)*ppm);g.fillStyle='#55595e';g.fillRect(P(a),Y(vy1),(a-b)*ppm,.12*ppm);
    for(const x of [a-.9,b+.9]){g.fillStyle='#1c1f23';g.fillRect(P(x)-.22*ppm,Y(6.75),.44*ppm,.62*ppm);}
    g.fillStyle='rgba(40,40,44,.55)';for(let k=0;k<4;k++){const hx=a-1.8-k*1.3;g.fillRect(P(hx)-.15*ppm,Y(6.05),.3*ppm,.7*ppm);g.beginPath();g.arc(P(hx),Y(6.18),.11*ppm,0,7);g.fill();}
    return;}
   if(i===7){bd(g,Y,P,a,b,5.65,1.15,nx(),2);bd(g,Y,P,a,b,4.45,1.15,nx(),0);                 // placas por cima de uma galeria aberta (foto 161)
    const gg=g.createLinearGradient(0,Y(4.32),0,Y(3.0));gg.addColorStop(0,'#2e3338');gg.addColorStop(1,'#5b6167');g.fillStyle=gg;g.fillRect(P(a),Y(4.32),(a-b)*ppm,1.32*ppm);
    g.fillStyle='rgba(255,255,255,.55)';g.fillRect(P(a),Y(3.95),(a-b)*ppm,.05*ppm);return;}
   if(i===9){board(g,Y,P(m),3.1,a-b-.4,4.0,nx(),'#ffffff',RED);return;}                     // cartaz grande (foto 155)
   if(i===10){const gg=g.createLinearGradient(0,Y(6.7),0,Y(3.0));gg.addColorStop(0,'#2b3035');gg.addColorStop(1,'#5d6369');g.fillStyle=gg;g.fillRect(P(a),Y(6.7),(a-b)*ppm,3.7*ppm);
    g.fillStyle='rgba(255,255,255,.6)';for(const y of [3.95,4.5])g.fillRect(P(a),Y(y),(a-b)*ppm,.05*ppm);return;}
   // placas em três filas: em cima e ao meio duas lado a lado, em baixo uma comprida (vídeo e foto 161)
   half(a,b,5.65,1.15);half(a,b,4.45,1.15);if(i===8||i===3)half(a,b,3.2,1.1);else bd(g,Y,P,a,b,3.2,1.1,nx());});
  g.fillStyle='rgba(0,0,0,.08)';g.fillRect(0,Y(6.9),w,.06*ppm);stripe(g,w,Y,tp,.1);}));}
 // rés-do-chão do bloco do meio: painel de azulejos azuis e brancos com a vila (fotos 155, 161 e vídeo)
 {const L=A.BLK[1]-A.BLK[0],cx=(A.BLK[0]+A.BLK[1])/2;pl(L,up,cx,up/2,ZS,Math.PI,wall(L,up,(g,w,Y)=>{const P=x=>(A.BLK[1]-x)*ppm;
  const x0=P(-.95),x1=P(-7.65),y0=Y(2.45),y1=Y(.62),W=x1-x0,H=y1-y0;g.fillStyle='#24345a';g.fillRect(x0-5,y0-5,W+10,H+10);
  g.fillStyle='#f4f6f8';g.fillRect(x0,y0,W,H);const B1='#1f4f9e',B2='#7aa0d8';
  g.fillStyle='#dfe9f6';g.fillRect(x0,y0,W,H*.32);
  g.strokeStyle=B2;g.lineWidth=2;for(let k=0;k<4;k++){g.beginPath();g.moveTo(x0+W*(.05+k*.24),y0+H*.12);g.quadraticCurveTo(x0+W*(.12+k*.24),y0+H*.05,x0+W*(.2+k*.24),y0+H*.12);g.stroke();}
  g.fillStyle=B2;g.beginPath();g.moveTo(x0,y1);g.quadraticCurveTo(x0+W*.3,y0+H*.25,x0+W*.62,y0+H*.3);g.quadraticCurveTo(x0+W*.85,y0+H*.33,x1,y0+H*.5);g.lineTo(x1,y1);g.closePath();g.globalAlpha=.35;g.fill();g.globalAlpha=1;
  // castelo no alto e casas pela encosta
  g.fillStyle=B1;const cxx=x0+W*.6,cy=y0+H*.3;g.fillRect(cxx-26,cy-22,52,22);for(let k=0;k<5;k++)g.fillRect(cxx-26+k*12,cy-28,7,7);g.fillRect(cxx-8,cy-40,16,18);
  for(let k=0;k<190;k++){const u=arr(),hx=x0+u*W,top=y0+H*(.32+.4*Math.abs(u-.6)),hy=top+arr()*(y1-top-12),hw=9+arr()*12,hh=7+arr()*7;
   g.fillStyle='#f4f6f8';g.fillRect(hx,hy,hw,hh);g.strokeStyle=B1;g.lineWidth=1.4;g.strokeRect(hx,hy,hw,hh);g.fillStyle=B1;g.fillRect(hx-1,hy-3,hw+2,3);
   if(arr()<.5){g.fillRect(hx+hw*.3,hy+hh*.35,2.5,3.5);}}
  g.fillStyle=B1;g.fillRect(x0+W*.3,y0+H*.36,8,H*.2);g.beginPath();g.moveTo(x0+W*.3-2,y0+H*.36);g.lineTo(x0+W*.3+4,y0+H*.28);g.lineTo(x0+W*.3+10,y0+H*.36);g.fill();
  g.strokeStyle='rgba(120,140,170,.35)';g.lineWidth=1;for(let x=x0;x<x1;x+=.15*ppm){g.beginPath();g.moveTo(x,y0);g.lineTo(x,y1);g.stroke();}for(let y=y0;y<y1;y+=.15*ppm){g.beginPath();g.moveTo(x0,y);g.lineTo(x1,y);g.stroke();}
  g.fillStyle='#c9ccce';g.fillRect(0,Y(.12),w,.12*ppm);}));}
 // fundo do recuo: parede branca com risca vermelha, portas, sombra por baixo do piso de cima; teto do recuo
 {const x0=A.OPEN[1][0],x1=A.OPEN[0][1],L=x1-x0;pl(L,up,(x0+x1)/2,up/2,ZS+RD,Math.PI,wall(L,up,(g,w,Y)=>{const P=x=>(x1-x)*ppm;
  g.fillStyle=RED;g.fillRect(0,Y(1.2),w,.12*ppm);
  for(const x of [16.0,9.0,1.6,-12.6,-17.6]){g.fillStyle='#4b5157';g.fillRect(P(x+.6),Y(2.15),1.2*ppm,2.15*ppm);g.fillStyle='#2c3136';g.fillRect(P(x+.52),Y(2.07),1.04*ppm,2.07*ppm);}
  const sg=g.createLinearGradient(0,0,0,Y(1.2));sg.addColorStop(0,'rgba(0,0,0,.32)');sg.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=sg;g.fillRect(0,0,w,Y(1.2));}));
  const so=new THREE.Mesh(new THREE.PlaneGeometry(L,RD),std({color:'#cfd2d3',roughness:.9,envMapIntensity:.2,emissive:'#202020'}));so.rotation.x=Math.PI/2;so.position.set((x0+x1)/2,up,ZS+RD/2);SC.add(so);}
 // topo da direita (E): faixa azul de um patrocinador, faixa dos adeptos, «ESTAMOS JUNTOS» (fotos 157 e 161)
 pl(ZW,CY,XE,CY/2,zm,-Math.PI/2,wall(ZW,CY,(g,w,Y)=>{const P=z=>(z+ZN)*ppm;stripe(g,w,Y,EV-.2,.12);
  board(g,Y,P(-4.8),6.4,7.4,2.2,S(1),'#ffffff','#1d4a9e',CLUB);
  g.fillStyle='#ffffff';g.fillRect(P(.6),Y(8.6),6.8*ppm,1.1*ppm);g.fillStyle=RED;g.fillRect(P(.6),Y(8.6),6.8*ppm,.14*ppm);g.fillRect(P(.6),Y(7.64),6.8*ppm,.14*ppm);
  g.fillStyle=RDK;g.textAlign='center';g.textBaseline='middle';g.font=`900 ${.62*ppm}px Archivo`;g.fillText('ULTRAS ALENQUER',P(4.0),Y(8.05));
  board(g,Y,P(-12.0),6.3,3.6,.75,'ESTAMOS JUNTOS','#1b1d21');}));
 // topo da esquerda (W): parede branca com risca vermelha e dois painéis por cima dos degraus
 pl(ZW,CY,-XW,CY/2,zm,Math.PI/2,wall(ZW,CY,(g,w,Y)=>{const P=z=>(ZS-z)*ppm;stripe(g,w,Y,EV-.2,.12);
  board(g,Y,P(-6.2),5.7,4.6,1.4,S(2),RED);board(g,Y,P(.2),5.7,4.6,1.4,'HOQUEI MANAGER','#b58a12');}));
 // lado dos bancos (escondidos com a câmara desse lado): colunas, muro baixo com placas à frente do recuo, faixa do clube do bloco do meio,
 // paredes dos lados do recuo
 const G=new THREE.Group();SC.add(G);PAV.g16=G;const GF=[];
 for(const x of A.PIL)GF.push(bx(Math.abs(x)>20?.4:.44,A.TOP,.44,x,A.TOP/2,ZS-.12));
 GF.push(bx(A.BLK[1]-A.BLK[0]+.5,1.0,.5,(A.BLK[0]+A.BLK[1])/2,4.88,ZS-.3));
 {const [c,g]=cnv(1024,128);g.fillStyle='#fbfbf9';g.fillRect(0,0,1024,128);g.fillStyle=RDK;g.textAlign='center';g.textBaseline='middle';fit(g,CLUB,900,940,74);g.fillText(CLUB,512,68);
  pl(A.BLK[1]-A.BLK[0]+.4,.92,(A.BLK[0]+A.BLK[1])/2,4.88,ZS-.56,Math.PI,std({map:T(c),roughness:.8,emissive:'#303030'}),G);}
 for(const [x0,x1] of A.OPEN){const L=x1-x0;GF.push(bx(L,.85,.14,(x0+x1)/2,.425,ZS-.05));
  const R=90,[c,g]=cnv(Math.round(L*R),Math.round(.85*R));g.fillStyle='#f6f6f3';g.fillRect(0,0,c.width,c.height);let k=0;
  for(let x=0;x+2.0*R<=c.width;x+=2.2*R){const t=S(kk+k),cl=BG[(k+3)%BG.length];g.fillStyle=cl[0];g.fillRect(x+8,10,2.0*R-16,c.height-20);g.strokeStyle='rgba(0,0,0,.15)';g.lineWidth=2;g.strokeRect(x+8,10,2.0*R-16,c.height-20);
   g.fillStyle=cl[1];g.textAlign='center';g.textBaseline='middle';fit(g,t,800,2.0*R-40,.36*R);g.fillText(t,x+R,c.height/2+2);k++;}
  g.fillStyle=RED;g.fillRect(0,0,c.width,6);pl(L,.85,(x0+x1)/2,.425,ZS-.125,Math.PI,std({map:T(c),roughness:.8,emissive:'#2a2a2a'}),G);}
 {const sm=std({color:'#ecebe7',roughness:.88,envMapIntensity:.3,emissive:'#242424',side:THREE.DoubleSide});
  for(const x of [A.OPEN[0][1],A.OPEN[1][0],A.BLK[0],A.BLK[1]])pl(RD,up,x,up/2,ZS+RD/2,Math.PI/2,sm,G);}
 PAV.noRef.push(mk(GF,std({color:'#f1f1ee',roughness:.85,envMapIntensity:.35,emissive:'#262626'}),G));
 // marcador pequeno na parede do topo da direita, por baixo da faixa dos adeptos (foto 157)
 {const [cv,g]=cnv(512,192),tex=T(cv);let last='';
  const draw=()=>{const sc=($('sc')?$('sc').textContent:'2 – 2').replace(/\s/g,''),ck=$('clk')?$('clk').textContent:'38:12',key=sc+ck;if(key===last)return;last=key;
   const [a,b]=sc.split(/[–-]/);g.fillStyle='#0b0b0d';g.fillRect(0,0,512,192);g.textBaseline='middle';g.textAlign='center';
   g.fillStyle='#ffb21a';g.font='900 64px Archivo';g.fillText(ck,256,52);g.fillStyle='#ff3b1f';g.font='900 86px Archivo';g.fillText((a||'2')+' - '+(b||'2'),256,138);
   g.fillStyle='#e8e8e8';g.font='800 36px Archivo';g.fillText(PAV.home.ini,64,138);g.fillText(PAV.away.ini,448,138);tex.needsUpdate=true;};
  const n0=SC.children.length,Gs=new THREE.Group();Gs.position.set(XE-.1,6.75,4.0);Gs.rotation.y=-Math.PI/2;SC.add(Gs);
  Gs.add(new THREE.Mesh(new THREE.BoxGeometry(2.7,1.05,.14),std({color:'#0b0b0d',roughness:.5})));
  const p=new THREE.Mesh(new THREE.PlaneGeometry(2.6,.97),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.08;p.onBeforeRender=draw;draw();Gs.add(p);PAV.noRef.push(...SC.children.slice(n0));}};

// ---------- redes escuras atrás das balizas (foto 158) ----------
PAV.nets=()=>{const [c,g]=cnv(64,64);g.fillStyle='#1c1d20';g.fillRect(0,0,64,3);g.fillRect(0,0,3,64);const t=T(c,true),z0=-10.6,z1=10.6,wn=z1-z0,hn=6.6;
 for(const e of [1,-1]){const gm=new THREE.PlaneGeometry(wn,hn),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*wn/.12,uv.getY(i)*hn/.12);
  const m=new THREE.Mesh(gm,std({map:t,transparent:true,alphaTest:.01,side:THREE.DoubleSide,depthWrite:false,roughness:1}));m.position.set(e*20.75,hn/2,0);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  PAV.noRef.push(mk([tb(.025,[e*20.75,hn-.05,z0],[e*20.75,hn-.05,z1]),tb(.03,[e*20.75,.04,z0],[e*20.75,.04,z1])],std({color:'#202226',roughness:1})));}};

// ---------- teto escuro em duas águas, treliças de aço escuras em malha e luzes redondas (fotos 155, 157, 160) ----------
PAV.roof=()=>{const XW=A.XW,XE=A.XE,ZN=A.ZN,ZS=A.ZS,ZR=A.ZR,EV=A.EAVE,CY=A.CY,XL=XW+XE,xm=(XE-XW)/2,ry=A.ry,vy=EV-.4;
 // cobertura: duas águas de chapa escura
 {const [c,g]=cnv(256,256);g.fillStyle='#5d6167';g.fillRect(0,0,256,256);for(let x=0;x<256;x+=16){g.fillStyle='rgba(255,255,255,.08)';g.fillRect(x,0,3,256);g.fillStyle='rgba(0,0,0,.18)';g.fillRect(x+8,0,2,256);}
  const t=T(c,true);t.repeat.set(XL/3,6);const mat=std({map:t,roughness:.8,side:THREE.DoubleSide,emissive:'#2c2f34'});
  for(const [za,zb] of [[-ZN,ZR],[ZR,ZS]]){const geo=new THREE.BufferGeometry(),P=[-XW,ry(za),za, XE,ry(za),za, XE,ry(zb),zb, -XW,ry(zb),zb];
   geo.setAttribute('position',new THREE.Float32BufferAttribute(P,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));geo.setIndex([0,1,2,0,2,3]);geo.computeVertexNormals();
   const m=new THREE.Mesh(geo,mat);SC.add(PAV.ceil(m,vy));PAV.noRef.push(m);}}
 // treliças em malha (dois banzos em cima, um em baixo) de lado a lado, a acompanhar as águas; madres e contraventamento ao comprido
 const TR=[],xs=[];for(let x=-XW+2.4;x<=XE-2.3;x+=4.9)xs.push(x);
 const zz=[];for(let z=-ZN;z<ZS-.01;z+=1.65)zz.push(z);zz.push(ZS);
 for(const x of xs){for(const dx of [-.45,.45])for(let i=0;i<zz.length-1;i++)TR.push(tb(.05,[x+dx,ry(zz[i])-.22,zz[i]],[x+dx,ry(zz[i+1])-.22,zz[i+1]]));
  for(let i=0;i<zz.length-1;i++)TR.push(tb(.055,[x,ry(zz[i])-1.35,zz[i]],[x,ry(zz[i+1])-1.35,zz[i+1]]));
  for(let i=0;i<zz.length;i++){const z=zz[i],zb=i%2?z:Math.min(ZS,z+.82);for(const dx of [-.45,.45])TR.push(tb(.03,[x+dx,ry(z)-.22,z],[x,ry(zb)-1.35,zb]));
   TR.push(tb(.025,[x-.45,ry(z)-.22,z],[x+.45,ry(z)-.22,z]));}}
 for(const z of zz.filter((z,i)=>i%2===0))TR.push(tb(.035,[-XW,ry(z)-.22,z],[XE,ry(z)-.22,z]));
 for(const z of [-ZN+3.3,ZR,ZS-3.3])for(let i=0;i<xs.length-1;i++){TR.push(tb(.035,[xs[i],ry(z)-1.35,z],[xs[i+1],ry(z)-1.35,z]),tb(.025,[xs[i],ry(z)-1.35,z],[xs[i+1]-.45,ry(z)-.22,z]),tb(.025,[xs[i]+.45,ry(z)-.22,z],[xs[i+1],ry(z)-1.35,z]));}
 PAV.ceil(PAV.mesh(TR,std({color:STEEL,roughness:.5,metalness:.45,envMapIntensity:.5}),1),vy);
 // luzes redondas penduradas por baixo das treliças
 const LD=[],LG=[];for(let i=0;i<xs.length-1;i++){const x=(xs[i]+xs[i+1])/2;for(const z of [-14.5,-8.6,-2.35,3.6,9.4]){const y=ry(z)-1.55;
  LD.push([new THREE.CylinderGeometry(.2,.28,.14,14),PAV.mat4(new V3(x,y,z),0)],tb(.012,[x,y+.07,z],[x,ry(z)-1.35,z],4));const g=new THREE.CircleGeometry(.24,16);g.rotateX(Math.PI/2);LG.push([g,PAV.mat4(new V3(x,y-.075,z),0)]);}}
 PAV.ceil(PAV.mesh(LD,std({color:'#26282c',roughness:.4,metalness:.5}),1),vy);PAV.ceil(PAV.mesh(LG,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide}),1),vy);};

// a parte de cima do edifício do lado dos bancos tapava a pista com a câmara desse lado (Vista Alta, Pista inteira): esconde-se
// o mesmo para quem está sentado no recuo (ficava a flutuar no fundo da Pista inteira)
PAV.rec16=hide=>{const F=typeof FANS!=='undefined'&&FANS.on&&FANS.ALL?FANS:null;if(!F||!PAV.pi)return;let ch=0;
 for(const s of F.ALL){const q=PAV.pi[s.i];if(!q||!q.rec16)continue;const off=hide||!q.on;if(s.off!==off){s.off=off;ch=1;}const h=F.far[s.v].geometry.attributes.aHide;h.array[s.k]=off?1:0;h.needsUpdate=true;}
 if(ch){F.seats=F.ALL.filter(s=>!s.off);F.nearSet=[];for(const N of F.near)N.IM.count=0;F.last=0;F.lastP.set(1e9,0,0);}};
frame=(prev=>function(t,cam){if(PAV.g16){const v=cam.e[2]<13.2;if(PAV.g16.visible!==v)PAV.g16.visible=v;
 const k=(v?1:0)+'|'+PAV.occ;if(PAV.k16!==k){PAV.k16=k;PAV.rec16(!v);}}prev(t,cam);})(frame);
// piso claro: menos espelhado, para as linhas vermelhas e a publicidade não desbotarem
PAV.post.push(()=>{for(const m of SC.children)if(m.isMesh&&m.geometry&&m.geometry.parameters&&m.geometry.parameters.width===40&&m.geometry.parameters.height===20&&m.material&&m.material.map){m.material.opacity=.97;m.material.roughness=.45;m.material.envMapIntensity=.25;m.material.needsUpdate=true;}});
}}
