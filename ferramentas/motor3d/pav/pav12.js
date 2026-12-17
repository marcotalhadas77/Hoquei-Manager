// ===================== pavilhão especial: Sporting — Pavilhão João Rocha (feito pelas fotos do utilizador) =====================
// Interior escuro: teto preto com riscas de luz, paredes e muros pretos, pilares de betão. Bancadas de cadeiras verdes em dois andares a toda
// a volta (escadas claras); túnel no canto do lado da câmara com o topo esquerdo; no lado de lá camarotes envidraçados entre os dois andares, faixa escura «SPORTING CLUBE DE PORTUGAL» e os painéis
// dos títulos pendurados. Piso de tábuas de madeira clara, áreas de andebol em madeira mais escura, basquetebol a preto, emblema no círculo
// do meio, «SPORTING CLUBE DE PORTUGAL» no chão do lado de lá; área do hóquei, área do guarda-redes e marcas a VERDE (indicação do utilizador).
{
const J={BASE:1.2,SD:.85,SH:.45,XL:19,EZ:11.4};
J.dO=s=>.3+s.rows*J.SD;J.dd=i=>.3+i*J.SD+J.SD/2;J.y=(s,i)=>(s.y0||0)+J.BASE+i*J.SH;J.top=s=>J.y(s,s.rows-1);
{const LS=[[-J.XL,-14.4],[-13.2,-7.2],[-6,-.6],[.6,6],[7.2,13.2],[14.4,J.XL]],LG=[[-14.4,-13.2],[-7.2,-6],[-.6,.6],[6,7.2],[13.2,14.4]],
  ES=[[-J.EZ,-4.6],[-3,3],[4.6,J.EZ]],EG=[[-4.6,-3],[3,4.6]];
 const N1={id:'N',o:[0,-1],fr:12.0,rows:11,sec:LS,gaps:LG,span:J.XL,y0:0},S1={id:'S',o:[0,1],fr:13.4,rows:10,sec:LS,gaps:LG,span:J.XL,y0:0},
  E1={id:'E',o:[1,0],fr:22.2,rows:8,sec:ES,gaps:EG,span:J.EZ,y0:0},W1={id:'Wt',o:[-1,0],fr:22.2,rows:8,sec:ES,gaps:EG,span:J.EZ,y0:0};
 const up=(s,rows,dy)=>({id:s.id,o:s.o,fr:s.fr+J.dO(s)+.5,rows,sec:s.sec,gaps:s.gaps,span:s.span,y0:J.top(s)+dy,up:1});
 // lados compridos com uma segunda bancada pequena (pedido do utilizador: «não têm uma 2.ª fila pequena?»)
 J.LOW=[N1,S1,E1,W1];J.UP=[up(N1,3,2.9),up(S1,3,2.8),up(E1,6,2.8),up(W1,6,2.8)];J.ALL=J.LOW.concat(J.UP);}
J.ZN=J.UP[0].fr+J.dO(J.UP[0])+1.4;J.ZS=J.UP[1].fr+J.dO(J.UP[1])+1.3;J.XW=J.UP[2].fr+J.dO(J.UP[2])+1.3;J.CY=15.5;
J.sp2=(s,a,d)=>[s.o[0]*(s.fr+d)-s.o[1]*a,s.o[1]*(s.fr+d)+s.o[0]*a];
J.seatGeo=()=>{const L=[];for(const s of J.ALL)for(let i=0;i<s.rows;i++)for(const r of s.sec)for(let a=r[0]+.25;a<=r[1]-.249;a+=.5)L.push({sd:s,i,a});return L;};
J.CLUBS=PAVD.clubs.filter(c=>c.pv==='Pavilhão João Rocha').map(c=>c.n);if(!J.CLUBS.includes('Sporting'))J.CLUBS.push('Sporting');
PAV.SPECIALS=PAV.SPECIALS||{};{const n=J.seatGeo().length;for(const c of J.CLUBS)PAV.SPECIALS[c]=n;}
if(J.CLUBS.includes(PAV.club.n)){
PAV.J12=J;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=J.BASE;PAV.capEst=false;
{const mkS=s=>Object.assign({},PAV.SIDE0[s.id],{front:s.fr,rows:s.rows,span:s.span,aisles:s.gaps.map(g=>(g[0]+g[1])/2)});
 PAV.SIDES=J.LOW.map(mkS);PAV.has=id=>PAV.SIDES.some(s=>s.id===id);PAV.side=id=>PAV.SIDES.find(s=>s.id===id);}
PAV.WD={N:J.ZN,S:J.ZS,E:J.XW,W:J.XW};PAV.RF={c:J.CY,r:0};PAV.NSEATS=PAV.SPECIALS[PAV.club.n];
let js=1906;const jr=()=>(js=(js*16807)%2147483647)/2147483647;
const GRN='#0e8a45',DKG='#0b5a33',BLK='#17181b';
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
const tb=(r,a,b)=>{const A=new V3(...a),Bv=new V3(...b),g=new THREE.CylinderGeometry(r,r,A.distanceTo(Bv),8);
 return [g,new THREE.Matrix4().compose(A.clone().add(Bv).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),Bv.clone().sub(A).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const ROT=o=>Math.atan2(o[0],o[1]);
const imgFit=(g,im,cx,cy,mw,mh)=>{const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;const k=Math.min(mw/w,mh/h);g.drawImage(im,cx-w*k/2,cy-h*k/2,w*k,h*k);};
const sbox=(s,a1,a2,d1,d2,y1,y2,arr)=>{const [x,z]=J.sp2(s,(a1+a2)/2,(d1+d2)/2);arr.push(bx(a2-a1,y2-y1,d2-d1,x,(y1+y2)/2,z,ROT(s.o)));};
const splate=(s,a,d,y,w,h,mat,par)=>{const [x,z]=J.sp2(s,a,d);return pl(w,h,x,y,z,ROT(s.o)+Math.PI,mat,par);};

// ---------- piso: tábuas de madeira clara; hóquei a verde ----------
floorTex=function(I){const S=100,[c,g]=cnv(4000,2000),X=x=>(x+20)*S,Y=z=>(z+10)*S;
 g.fillStyle='#cfae80';g.fillRect(0,0,4000,2000);
 for(let y=0;y<2000;y+=6){let x=-jr()*180;while(x<4000){const L=90+jr()*220,l=63+jr()*9,h=33+jr()*5,s=44+jr()*12;g.fillStyle=`hsl(${h},${s}%,${l}%)`;g.fillRect(x,y,L,6);g.fillStyle='rgba(110,80,45,.18)';g.fillRect(x,y,1.5,6);x+=L;}
  g.fillStyle='rgba(110,80,45,.10)';g.fillRect(0,y,4000,1);}
 const ln=(col,w,P,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();g.setLineDash([]);};
 const ar=(col,w,x,z,r,a0,a1,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();g.setLineDash([]);};
 // áreas de andebol (6 m) em madeira mais escura
 g.fillStyle='rgba(150,96,30,.32)';for(const s of [1,-1]){const gx=s*20;g.beginPath();for(const zc of [-1.5,1.5]){g.moveTo(X(gx)+6*S,Y(zc));g.arc(X(gx),Y(zc),6*S,0,2*Math.PI);}g.rect(s>0?X(14):X(-20),Y(-1.5),6*S,3*S);g.fill('nonzero');}
 // emblema ao meio
 PAV.cfit(g,I.fcp,X(0),Y(0),PAV.CR*S,2.7*S);
 // basquetebol (preto), andebol (preto: 6 m cheio, 9 m tracejado), vólei (preto fino)
 const BK='#1b1b1a',WH='#f4f4f2';
 ln(BK,5,[[-14,-7.5],[14,-7.5],[14,7.5],[-14,7.5],[-14,-7.5]]);
 for(const s of [-1,1]){const bxk=s*(14-1.575),zc=6.6,dx=Math.sqrt(6.75*6.75-zc*zc),a=Math.asin(zc/6.75);
  ln(BK,5,[[s*14,-2.45],[s*8.2,-2.45],[s*8.2,2.45],[s*14,2.45]]);ar(BK,5,s*8.2,0,1.8,0,7);
  ln(BK,5,[[s*14,-zc],[bxk-s*dx,-zc]]);ln(BK,5,[[s*14,zc],[bxk-s*dx,zc]]);s>0?ar(BK,5,bxk,0,6.75,Math.PI-a,Math.PI+a):ar(BK,5,bxk,0,6.75,-a,a);}
 for(const s of [1,-1]){const gx=s*20;for(const [R,dash] of [[6,null],[9,[22,20]]]){if(s>0){ar(BK,5,gx,-1.5,R,Math.PI,Math.PI*1.5,dash);ar(BK,5,gx,1.5,R,Math.PI/2,Math.PI,dash);}else{ar(BK,5,gx,-1.5,R,-Math.PI/2,0,dash);ar(BK,5,gx,1.5,R,0,Math.PI/2,dash);}
  ln(BK,5,[[gx-s*R,-1.5],[gx-s*R,1.5]],dash);}}
 ln(WH,4,[[-9,-4.5],[9,-4.5],[9,4.5],[-9,4.5],[-9,-4.5]]);
 // hóquei a verde: linha do meio, círculo central, linhas de golo, áreas, área do guarda-redes e marcas
 const GR='#0e8a45';ln(GR,7,[[0,-10],[0,10]]);ar(GR,8,0,0,3,0,7);
 for(const s of [1,-1]){const gx=s*(20-2.7);ln(GR,6,[[gx,-10],[gx,10]]);g.strokeStyle=GR;g.lineWidth=8;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  {const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar(GR,8,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}
  g.fillStyle=GR;for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 // «SPORTING CLUBE DE PORTUGAL» no chão ao longo do lado de lá
 g.fillStyle=BK;g.textAlign='center';g.textBaseline='middle';fit(g,'SPORTING CLUBE DE PORTUGAL',800,12*S,.55*S);g.fillText('SPORTING CLUBE DE PORTUGAL',X(0),Y(-8.75));
 return c;};

// ---------- tabelas verde-escuras com publicidade a branco ----------
adsTex=function(I){const [c,g]=cnv(4096,256);g.fillStyle=DKG;g.fillRect(0,0,4096,256);
 const P=['aze','sp0','scp','lg','sp1','crest','roll','sp2','hm'].filter(a=>!a.startsWith('sp')||PAV.sp[+a[2]]);let x=0,i=0;
 while(x<4096){const a=P[i++%P.length],w=a==='crest'?260:520;g.save();g.beginPath();g.rect(x,0,w,256);g.clip();
  g.fillStyle='#ffffff';g.textAlign='center';g.textBaseline='middle';
  if(a==='aze')imgFit(g,I.aze,x+w/2,128,w-120,130);
  if(a==='scp'){fit(g,'SPORTING CP',900,w-110,86);g.fillText('SPORTING CP',x+w/2,132);}
  if(a==='lg'){const t=(PAV.lg||'').toUpperCase();fit(g,t,900,w-70,70);g.fillText(t,x+w/2,132);}
  if(a==='roll'){fit(g,'ROLL LINE',900,w-110,86,'italic');g.fillText('ROLL LINE',x+w/2,132);}
  if(a==='hm'){g.fillStyle='#ffd56e';fit(g,'HOQUEI MANAGER',900,w-80,66);g.fillText('HOQUEI MANAGER',x+w/2,132);}
  if(a.startsWith('sp')){const s=PAV.sp[+a[2]];fit(g,s.nm.toUpperCase(),900,w-110,86);g.fillText(s.nm.toUpperCase(),x+w/2,132);}
  if(a==='crest')imgFit(g,I.fcp,x+w/2,128,190,190);
  g.restore();g.fillStyle='rgba(255,255,255,.2)';g.fillRect(x+w-3,30,3,196);x+=w;}
 return c;};

// ---------- bancadas em dois andares, cadeiras verdes, muros pretos ----------
buildStands=function(ad,I){const W=[],ST=[],BW=[],RL=[],DK=[],seats=[];
 for(const s of J.ALL){const y0=s.y0||0;
  for(let i=0;i<s.rows;i++){const d=J.dd(i),h=J.y(s,i);
   for(const [a0,a1] of s.sec)sbox(s,a0,a1,d-J.SD/2,d+J.SD/2,y0,h,W);
   for(const [a0,a1] of s.gaps){sbox(s,a0,a1,d,d+J.SD/2,y0,h,ST);sbox(s,a0,a1,d-J.SD/2,d,y0,h-.22,ST);}}
  // muro da frente preto; vidro nos andares de baixo do lado da mesa e dos topos
  sbox(s,-s.span,s.span,0,.3,y0,y0+J.BASE,BW);
  if(!s.up&&s.id!=='N'){const g=splate(s,0,.15,J.BASE+.6,2*s.span,1.2,std({color:'#cfe6ee',transparent:true,opacity:.14,roughness:.05,side:THREE.DoubleSide,depthWrite:false}));PAV.noRef.push(g);}
  {const p=J.sp2(s,-s.span,.15),q=J.sp2(s,s.span,.15);RL.push(tb(.02,[p[0],y0+J.BASE+(s.up?1.0:1.2),p[1]],[q[0],y0+J.BASE+(s.up?1.0:1.2),q[1]]));}}
 // entre os dois andares: camarotes envidraçados no lado de lá; nos outros lados parede escura; por trás do andar de cima, corredor até à parede
 for(let k=0;k<4;k++){const lo=J.LOW[k],hi=J.UP[k],dl=J.dO(lo),yl=J.top(lo),dh=hi.fr-lo.fr;
  if(lo.id==='N'){const L=2*lo.span,[x0,z0]=J.sp2(lo,0,dl+.02);
   const g=pl(L,hi.y0-yl-.3,x0,(yl+hi.y0-.3)/2,z0,0,std({color:'#cfe6ee',transparent:true,opacity:.2,roughness:.05,metalness:.1,side:THREE.DoubleSide,depthWrite:false}));PAV.noRef.push(g);
   const [x1,z1]=J.sp2(lo,0,dh+2.4);pl(L,hi.y0-yl,x1,(yl+hi.y0)/2,z1,0,new THREE.MeshBasicMaterial({color:'#121315'}));
   sbox(lo,-lo.span,lo.span,dl,dh+J.dO(hi),0,yl,W);
   for(let a=-lo.span;a<=lo.span+.01;a+=4.2)sbox(lo,a-.05,a+.05,dl,dh+2.4,yl,hi.y0,DK);}
  else sbox(lo,-lo.span,lo.span,dl,dh+J.dO(hi),0,hi.y0,DK);
  const wk=lo.id==='N'?J.ZN:lo.id==='S'?J.ZS:J.XW;sbox(hi,-hi.span,hi.span,J.dO(hi),wk-hi.fr+.02,hi.y0,J.top(hi),W);}
 // faixa escura com «SPORTING CLUBE DE PORTUGAL» e emblemas na frente do andar de cima do lado de lá
 {const hi=J.UP[0],[c,g]=cnv(4096,160);g.fillStyle='#101113';g.fillRect(0,0,4096,160);g.fillStyle='#ffffff';g.textAlign='center';g.textBaseline='middle';
  for(const x of [700,2048,3396]){g.font='900 74px Archivo';g.fillText('SPORTING CLUBE DE PORTUGAL',x,84);}for(const x of [80,1374,2722,4016])imgFit(g,I.fcp,x,80,120,120);
  splate(hi,0,-.012,hi.y0+J.BASE/2,2*hi.span,J.BASE,new THREE.MeshBasicMaterial({map:T(c)}));}
 // cantos: blocos escuros até à parede e pilares de betão
 const tE=J.top(J.UP[2]);
 for(const e of [-1,1])for(const [z0,z1] of [[-J.ZN,-J.EZ],[J.EZ,J.ZS]]){const x0=J.XL+.3;DK.push(bx(J.XW-x0,tE,z1-z0,e*(x0+J.XW)/2,tE/2,(z0+z1)/2));}
 // túnel no canto do lado da câmara com o topo esquerdo (foto do cartaz): passagem ao nível do chão com moldura preta
 {const xm=-(J.XL+.3+22.2)/2;pl(2.9,4.2,xm,2.1,J.EZ-.006,Math.PI,std({color:'#5a5c60',roughness:.9,envMapIntensity:.3,emissive:'#1c1c1d'}));pl(2.4,2.8,xm,1.4,J.EZ-.012,Math.PI,new THREE.MeshBasicMaterial({color:'#050506'}));BW.push(bx(2.9,.25,.2,xm,2.92,J.EZ-.1),bx(.25,2.9,.2,xm-1.33,1.45,J.EZ-.1),bx(.25,2.9,.2,xm+1.33,1.45,J.EZ-.1));
  const sg=new THREE.Mesh(new THREE.PlaneGeometry(.5,.22),new THREE.MeshBasicMaterial({color:'#18c25a'}));sg.position.set(xm,3.25,J.EZ-.21);sg.rotation.y=Math.PI;SC.add(sg);}
 for(const s of J.LOW.slice(0,2))for(const e of [-1,1])sbox(s,e>0?J.XL:-J.XL-.3,e>0?J.XL+.3:-J.XL,0,J.dO(s)+.5,0,J.top(s)+1.0,BW);
 const CO=[];for(const e of [-1,1])for(const f of [-1,1])CO.push(bx(1.2,J.CY,1.2,e*(J.XL+1.2),J.CY/2,f*(J.EZ+1.4)));
 PAV.mesh(W,std({color:'#5e6064',roughness:.9,envMapIntensity:.3,emissive:'#111111'}),1);PAV.mesh(ST,std({color:'#c9cbcd',roughness:.85,envMapIntensity:.3,emissive:'#1e1e1e'}),1);
 PAV.mesh(BW,std({color:BLK,roughness:.7,envMapIntensity:.3}),1);PAV.mesh(DK,std({color:'#1f2124',roughness:.9,envMapIntensity:.25}),1);
 PAV.mesh(RL,std({color:'#8a8f96',metalness:.5,roughness:.35}),1);PAV.mesh(CO,std({color:'#8d8e8c',roughness:.9,envMapIntensity:.3,emissive:'#161616'}),1);
 // lugares: cadeiras verdes; visitantes no topo direito de baixo
 for(const q of J.seatGeo()){const s=q.sd,[x,z]=J.sp2(s,q.a,J.dd(q.i)),o=s.o,h=J.y(s,q.i),rot=ROT(o);
  seats.push({s:PAV.side(s.id),i:q.i,a:q.a,k:0,u:0,v:q.i/(s.rows-1),rot,cp:new V3(x+o[0]*.08,h,z+o[1]*.08),pp:new V3(x+o[0]*.1,h+.44,z+o[1]*.1),
   away:s.id==='E'&&!s.up,pri:jr()*.6+(q.i/(s.rows-1))*.3+Math.abs(q.a/s.span)*.1+(s.up?.12:0)+(s.id==='E'&&!s.up?.05:0),r1:jr(),r2:jr()});}
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.07,.4).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.5,.06).translate(0,.68,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,new THREE.MeshLambertMaterial({color:'#ffffff'}),seats.length),c1=new THREE.Color('#0f8a3e'),c2=new THREE.Color('#14a14b');
 seats.forEach((q,n)=>{SM.setMatrixAt(n,PAV.mat4(q.cp,q.rot));SM.setColorAt(n,jr()<.3?c2:c1);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;PAV.NSEATS=seats.length;
 PAV.crowd(seats,true);};

// ---------- paredes escuras ----------
PAV.shell=()=>{const XW=J.XW,ZN=J.ZN,ZS=J.ZS,CY=J.CY,WH=CY+.4,ZW=ZN+ZS,zm=(ZS-ZN)/2;
 const back=new THREE.Mesh(new THREE.BoxGeometry(2*XW+.6,26,ZW+.6),std({color:'#0e0f11',roughness:.9,side:THREE.BackSide}));back.position.set(0,12.9,zm);SC.add(back);
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZW),std({color:'#3a3c40',roughness:.9,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(0,-.015,zm);fl.receiveShadow=true;SC.add(fl);
 PAV.sur.material=std({color:'#c2a073',roughness:.7,envMapIntensity:.3});
 const wm=std({color:'#1c1d20',roughness:.9,envMapIntensity:.25,emissive:'#0b0b0c'});
 pl(2*XW,WH,0,WH/2,-ZN,0,wm);pl(2*XW,WH,0,WH/2,ZS,Math.PI,wm);pl(ZW,WH,XW,WH/2,zm,-Math.PI/2,wm);pl(ZW,WH,-XW,WH/2,zm,Math.PI/2,wm);
 // focos por baixo do teto, por cima das bancadas de cima
 const FO=[],FL=[];for(const [zz,ry] of [[-ZN+.6,0],[ZS-.6,Math.PI]])for(let x=-30;x<=30.01;x+=3){FO.push(bx(.45,.25,.3,x,CY-1.0,zz));const g=new THREE.PlaneGeometry(.36,.18);FL.push([g,PAV.mat4(new V3(x,CY-1.0,zz+(ry?-.16:.16)),ry)]);}
 PAV.mesh(FO,std({color:'#202226',roughness:.5,metalness:.4}),1);PAV.mesh(FL,new THREE.MeshBasicMaterial({color:'#fff8ea',side:THREE.DoubleSide}),1);};

// ---------- redes escuras ----------
PAV.nets=()=>{const [c,g]=cnv(64,64);g.fillStyle='#141518';g.fillRect(0,0,64,2);g.fillRect(0,0,2,64);const t=T(c,true),z0=-J.EZ+.4,z1=J.EZ-.4,wn=z1-z0,hn=7;
 for(const e of [1,-1]){const gm=new THREE.PlaneGeometry(wn,hn),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*wn/.1,uv.getY(i)*hn/.1);
  const m=new THREE.Mesh(gm,std({map:t,transparent:true,alphaTest:.01,side:THREE.DoubleSide,depthWrite:false,roughness:1}));m.position.set(e*20.6,hn/2,0);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  PAV.noRef.push(mk([tb(.025,[e*20.6,hn-.05,z0],[e*20.6,hn-.05,z1]),tb(.03,[e*20.6,.04,z0],[e*20.6,.04,z1])],std({color:'#141518',roughness:1})));}};

// ---------- teto preto com riscas de luz em grelha ----------
PAV.roof=()=>{const XW=J.XW,ZN=J.ZN,ZS=J.ZS,CY=J.CY,ZW=ZN+ZS,zm=(ZS-ZN)/2;
 const ce=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZW),std({color:'#0d0e10',roughness:.95,side:THREE.DoubleSide}));ce.rotation.x=Math.PI/2;ce.position.set(0,CY,zm);SC.add(PAV.ceil(ce,CY-.4));PAV.noRef.push(ce);
 const LT=[],add=(x1,z1,x2,z2)=>{const L=Math.hypot(x2-x1,z2-z1),g=new THREE.PlaneGeometry(L,.12);g.rotateX(Math.PI/2);LT.push([g,PAV.mat4(new V3((x1+x2)/2,CY-.05,(z1+z2)/2),-Math.atan2(z2-z1,x2-x1))]);};
 for(let k=-5;k<=5;k++){const x=k*6.5;add(x-9,-ZN+1,x+9,ZS-1);add(x+9,-ZN+1,x-9,ZS-1);}
 for(const z of [-14,-7,0,7,14])add(-XW+1,z,XW-1,z);
 PAV.ceil(PAV.mesh(LT,new THREE.MeshBasicMaterial({color:'#eef6ff',side:THREE.DoubleSide})),CY-.4);};

// ---------- painéis dos títulos pendurados por cima do lado de lá ----------
PAV.post.push(I=>{const NUM=[2,21,17,3,9,8,2,2,2,18,9,11,4],n0=SC.children.length;
 const pan=(n,k)=>{const [c,g]=cnv(128,256);const gr=g.createLinearGradient(0,0,0,256);gr.addColorStop(0,'#2fe0c4');gr.addColorStop(1,'#0e9c86');g.fillStyle=gr;g.fillRect(0,0,128,256);
  g.fillStyle='rgba(255,255,255,.92)';g.beginPath();const cx=64;
  if(k%3===0){g.moveTo(cx-26,40);g.lineTo(cx+26,40);g.quadraticCurveTo(cx+24,96,cx+6,108);g.lineTo(cx+6,130);g.lineTo(cx+22,140);g.lineTo(cx-22,140);g.lineTo(cx-6,130);g.lineTo(cx-6,108);g.quadraticCurveTo(cx-24,96,cx-26,40);}
  else if(k%3===1){g.moveTo(cx-14,36);g.lineTo(cx+14,36);g.lineTo(cx+18,92);g.lineTo(cx+8,104);g.lineTo(cx+8,132);g.lineTo(cx+20,142);g.lineTo(cx-20,142);g.lineTo(cx-8,132);g.lineTo(cx-8,104);g.lineTo(cx-18,92);}
  else{g.arc(cx,72,26,0,7);g.moveTo(cx-8,96);g.lineTo(cx+8,96);g.lineTo(cx+16,142);g.lineTo(cx-16,142);}
  g.closePath();g.fill();g.fillStyle='#ffffff';g.font='900 64px Archivo';g.textAlign='center';g.textBaseline='middle';g.fillText(String(n),64,200);return T(c);};
 const z=-16.2,y=11.6,w=1.05,gap=.3,tot=NUM.length*w+(NUM.length-1)*gap;
 NUM.forEach((n,k)=>{const x=-tot/2+w/2+k*(w+gap);pl(w,2.4,x,y,z,0,new THREE.MeshBasicMaterial({map:pan(n,k)}));
  mk([tb(.01,[x,y+1.2,z],[x,J.CY,z])],std({color:'#222'}));});
 // com a câmara do outro lado («Mudar de lado») os painéis ficavam por cima dela: escondem-se
 PAV.hideN=(PAV.hideN||[]).concat(SC.children.slice(n0));
});
}}
