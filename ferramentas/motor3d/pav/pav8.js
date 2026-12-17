// ===================== pavilhão especial: OC Barcelos — Pavilhão Municipal de Barcelos (feito pelas fotos do utilizador) =====================
// Bancadas a toda a volta com os cantos curvos (9 filas): cadeiras azuis em degraus claros, escadas com o degrau intermédio amarelo.
// À frente, muro com a faixa azul «BARCELOS · MUNICÍPIO APOIA O DESPORTO» e corrimão; corredor cinzento à volta da pista; tabelas azuis.
// Topo esquerdo: bloco do meio sem cadeiras (de pé), faixas do clube (#OMAIORDEPORTUGAL, OC BARCELOS, emblemas) e o ecrã gigante por cima.
// Lado de lá: camarote envidraçado ao canto; paredes com cortinas azuis entre pilares brancos e faixas de patrocinadores do jogo.
// Piso azul com as linhas do hóquei a branco e as do andebol a amarelo, autocolantes; redes pretas do chão ao teto;
// teto escuro com treliças pretas e muitas campânulas penduradas.
{
const B={AX:23,AZ:13.25,RC:4.25,N:9,SD:.85,SH:.42,BASE:1.25,WALK:2.2,WALKN:4.2,LA:[-15,-9,-3,3,9,15],EA:[-7.6,-2.9,2.9,7.6],ST:2.9};
B.spN=B.AX-B.RC;B.spE=B.AZ-B.RC;B.d=i=>.3+i*B.SD+B.SD/2;B.y=i=>B.BASE+i*B.SH;B.dO=.3+B.N*B.SD;B.top=B.y(B.N-1);
B.XW=B.AX+B.dO+B.WALK;B.ZS=B.AZ+B.dO+B.WALK;B.ZN=B.AZ+B.dO+B.WALKN;B.CY=B.top+6.2;
// canto curvo (sx,sz): ângulo f de 0 (virado para o topo) a π/2 (virado para o lado comprido); d = distância para fora a partir do muro
B.cp=(sx,sz,f,d)=>{const o=[sx*Math.cos(f),sz*Math.sin(f)],r=B.RC+d;return [sx*B.spN+r*o[0],sz*B.spE+r*o[1],o];};
B.SIDES=[{id:'N',o:[0,-1],sp:B.spN,ais:B.LA,fr:B.AZ},{id:'S',o:[0,1],sp:B.spN,ais:B.LA,fr:B.AZ},{id:'E',o:[1,0],sp:B.spE,ais:B.EA,fr:B.AX},{id:'Wt',o:[-1,0],sp:B.spE,ais:B.EA,fr:B.AX}];
B.CORN=[[1,-1],[1,1],[-1,1],[-1,-1]];
B.sp2=(s,a,d)=>[s.o[0]*(s.fr+d)-s.o[1]*a,s.o[1]*(s.fr+d)+s.o[0]*a];
// bloco sem cadeiras no meio do topo esquerdo (de pé, por baixo das faixas do clube)
B.stand=(s,a)=>s.id==='Wt'&&Math.abs(a)<B.ST;
B.seatGeo=()=>{const L=[];
 for(let i=0;i<B.N;i++){const d=B.d(i);
  for(const s of B.SIDES)for(let a=-s.sp+.25;a<=s.sp-.249;a+=.5){if(s.ais.some(x=>Math.abs(a-x)<.55)||B.stand(s,a))continue;L.push({sd:s,i,a});}
  for(const [sx,sz] of B.CORN){const r=B.RC+d,Lc=r*Math.PI/2,n=Math.floor(Lc/.5);
   for(let k=0;k<n;k++){const s0=(k+.5)*Lc/n;if(Math.abs(s0-Lc/2)<.55)continue;L.push({sx,sz,f:s0/r,i,a:s0});}}}
 return L;};
// volta completa ao muro (lado de lá → canto → topo direito → …), com a normal para fora; serve para a faixa e o corrimão
B.path=(d,K)=>{const P=[],sp=B.spN,se=B.spE;K=K||12;
 const arc=(sx,sz,up)=>{for(let k=1;k<K;k++)P.push(B.cp(sx,sz,Math.PI/2*(up?k/K:1-k/K),d));};
 P.push([-sp,-(B.AZ+d),[0,-1]],[sp,-(B.AZ+d),[0,-1]]);arc(1,-1,false);
 P.push([B.AX+d,-se,[1,0]],[B.AX+d,se,[1,0]]);arc(1,1,true);
 P.push([sp,B.AZ+d,[0,1]],[-sp,B.AZ+d,[0,1]]);arc(-1,1,false);
 P.push([-(B.AX+d),se,[-1,0]],[-(B.AX+d),-se,[-1,0]]);arc(-1,-1,true);return P;};
// a equipa B joga no mesmo pavilhão
B.CLUBS=['OC Barcelos','OC Barcelos B'];PAV.SPECIALS=PAV.SPECIALS||{};{const n=B.seatGeo().length;for(const c of B.CLUBS)PAV.SPECIALS[c]=n;}
if(B.CLUBS.includes(PAV.club.n)){
PAV.B8=B;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=B.BASE;PAV.capEst=false;
{const mkS=(id,front,span,ais)=>Object.assign({},PAV.SIDE0[id],{front,rows:B.N,span,aisles:ais});
 PAV.SIDES=[mkS('S',B.AZ,B.spN,B.LA),mkS('N',B.AZ,B.spN,B.LA),mkS('E',B.AX,B.spE,B.EA),mkS('Wt',B.AX,B.spE,B.EA)];
 PAV.has=id=>PAV.SIDES.some(s=>s.id===id);PAV.side=id=>PAV.SIDES.find(s=>s.id===id);}
PAV.WD={N:B.ZN,S:B.ZS,E:B.XW,W:B.XW};PAV.RF={c:B.CY,r:0};PAV.NSEATS=PAV.SPECIALS[PAV.club.n];
let bs=2027;const br=()=>(bs=(bs*16807)%2147483647)/2147483647;
const I4=new THREE.Matrix4(),NV='#262a7a';
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
const tb=(r,a,b)=>{const A=new V3(...a),Bv=new V3(...b),g=new THREE.CylinderGeometry(r,r,A.distanceTo(Bv),8);
 return [g,new THREE.Matrix4().compose(A.clone().add(Bv).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),Bv.clone().sub(A).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const ROT=o=>Math.atan2(o[0],o[1]);
// sector de coroa circular num canto (de r0 a r1, ângulos f0 a f1), levantado de y0 a y0+h
const sec=(sx,sz,r0,r1,f0,f1,y0,h,n)=>{n=n||Math.max(2,Math.ceil((f1-f0)/(Math.PI/40)));const sh=new THREE.Shape(),cx=sx*B.spN,cz=sz*B.spE,P=(r,f)=>[cx+r*sx*Math.cos(f),cz+r*sz*Math.sin(f)];
 for(let k=0;k<=n;k++){const [x,z]=P(r1,f0+(f1-f0)*k/n);k?sh.lineTo(x,z):sh.moveTo(x,z);}
 for(let k=n;k>=0;k--){const [x,z]=P(r0,f0+(f1-f0)*k/n);sh.lineTo(x,z);}
 const g=new THREE.ExtrudeGeometry(sh,{depth:h,bevelEnabled:false});g.rotateX(Math.PI/2);g.translate(0,y0+h,0);return [g,I4];};
// fita ao longo de uma volta (faixa de publicidade do muro): u em metros/período
const ribbon=(P,y0,y1,per)=>{const pos=[],nor=[],uv=[];let u=0;const Q=P.concat([P[0]]);
 for(let k=0;k<Q.length-1;k++){const [x1,z1,o1]=Q[k],[x2,z2,o2]=Q[k+1],l=Math.hypot(x2-x1,z2-z1),u1=u/per,u2=(u+l)/per;u+=l;
  for(const [x,y,z,a,v,o] of [[x1,y0,z1,u1,0,o1],[x2,y0,z2,u2,0,o2],[x2,y1,z2,u2,1,o2],[x1,y0,z1,u1,0,o1],[x2,y1,z2,u2,1,o2],[x1,y1,z1,u1,1,o1]]){pos.push(x,y,z);nor.push(-o[0],0,-o[1]);uv.push(a,v);}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));return g;};
const imgFit=(g,im,cx,cy,mw,mh)=>{const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;const k=Math.min(mw/w,mh/h);g.drawImage(im,cx-w*k/2,cy-h*k/2,w*k,h*k);};
// texto com letras afastadas (como «B A R C E L O S» na faixa)
const spaced=(g,txt,x,y,gap)=>{let cx=x;for(const ch of txt){g.fillText(ch,cx,y);cx+=g.measureText(ch).width+gap;}return cx-gap;};
const spacedW=(g,txt,gap)=>[...txt].reduce((s,ch)=>s+g.measureText(ch).width+gap,0)-gap;

// ---------- piso: azul, linhas do hóquei a branco, do andebol a amarelo, autocolantes de patrocinadores ----------
floorTex=function(I){const S=100,[c,g]=cnv(4000,2000),X=x=>(x+20)*S,Y=z=>(z+10)*S;
 g.fillStyle='#1e66ad';g.fillRect(0,0,4000,2000);
 {const gr=g.createLinearGradient(0,0,4000,2000);gr.addColorStop(0,'rgba(255,255,255,.05)');gr.addColorStop(.5,'rgba(255,255,255,0)');gr.addColorStop(1,'rgba(0,30,70,.06)');g.fillStyle=gr;g.fillRect(0,0,4000,2000);}
 for(let k=0;k<30;k++){const x=br()*4000,y=br()*2000,r=160+br()*420,gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(255,255,255,${.02+br()*.04})`);gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r);}
 const ln=(col,w,P,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();g.setLineDash([]);};
 const ar=(col,w,x,z,r,a0,a1,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();g.setLineDash([]);};
 // autocolantes (por baixo das linhas): uns para cada lado, como no piso real
 const nm=[...PAV.sp.map(s=>s.nm.toUpperCase()),'AZEMAD','HOQUEI MANAGER','ROLL LINE','MENEGHINI'];
 const dec=(x,z,w,h,rot,bg,fg,txt)=>{g.save();g.translate(X(x),Y(z));g.rotate(rot);g.fillStyle=bg;g.fillRect(-w*S/2,-h*S/2,w*S,h*S);
  g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';fit(g,txt,900,w*S*.84,h*S*.6);g.fillText(txt,0,h*S*.04);g.restore();};
 [[-4.6,-6.6,0],[4.6,-6.6,Math.PI],[-12.2,-6.9,Math.PI],[12.2,-6.9,0],[-4.6,6.6,0],[4.6,6.6,Math.PI],[-12.2,6.9,0],[12.2,6.9,Math.PI],[-9.6,-1.9,0],[9.6,1.9,Math.PI],[-9.6,1.9,Math.PI],[9.6,-1.9,0]]
  .forEach(([x,z,r],k)=>{const dark=k===3||k===9,red=k===6;dec(x,z,3.1,.82,r,dark?'#1b1d22':red?'#c62828':'#f4f4f2',dark||red?'#ffffff':k%2?'#c62828':'#1d2a6e',nm[k%nm.length]);});
 // andebol (amarelo): áreas dos 6 m, linha tracejada dos 9 m, marca dos 7 m
 const YL='#f2c51d';
 for(const s of [1,-1]){const gx=s*20;
  for(const [R,dash] of [[6,null],[9,[34,30]]]){if(s>0){ar(YL,5,gx,-1.5,R,Math.PI,Math.PI*1.5,dash);ar(YL,5,gx,1.5,R,Math.PI/2,Math.PI,dash);}
   else{ar(YL,5,gx,-1.5,R,-Math.PI/2,0,dash);ar(YL,5,gx,1.5,R,0,Math.PI/2,dash);}ln(YL,5,[[gx-s*R,-1.5],[gx-s*R,1.5]],dash);}
  ln(YL,5,[[gx-s*7,-.5],[gx-s*7,.5]]);}
 // hóquei (branco): linha do meio, círculo, linhas de golo, áreas, marcas de penálti e de livre direto
 const WH='#f4f6f8';ln(WH,8,[[0,-10],[0,10]]);ar(WH,8,0,0,3,0,7);
 for(const s of [1,-1]){const gx=s*(20-2.7);ln(WH,8,[[gx,-10],[gx,10]]);{const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar(WH,8,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}g.strokeStyle=WH;g.lineWidth=8;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  g.fillStyle=WH;for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 g.fillStyle=WH;g.beginPath();g.arc(X(0),Y(0),10,0,7);g.fill();return c;};

// ---------- tabelas azuis com publicidade a branco ----------
adsTex=function(I){const [c,g]=cnv(4096,256);g.fillStyle=NV;g.fillRect(0,0,4096,256);
 const P=['mun','sp0','aze','lg','sp1','crest','roll','sp2','bar','hm'].filter(a=>!a.startsWith('sp')||PAV.sp[+a[2]]);let x=0,i=0;
 while(x<4096){const a=P[i++%P.length],w=a==='crest'?300:560;g.save();g.beginPath();g.rect(x,0,w,256);g.clip();g.fillStyle=NV;g.fillRect(x,0,w,256);
  g.fillStyle='#ffffff';g.textAlign='left';g.textBaseline='alphabetic';
  if(a==='mun'){fit(g,'MUNICÍPIO APOIA',800,w-80,64);g.fillText('MUNICÍPIO APOIA',x+40,112);fit(g,'O DESPORTO',900,w-80,84);g.fillText('O DESPORTO',x+40,206);}
  if(a==='bar'){g.font='600 96px Georgia,serif';const tw=spacedW(g,'BARCELOS',18);spaced(g,'BARCELOS',x+(w-tw)/2,160,18);}
  if(a==='aze')imgFit(g,I.aze,x+w/2,128,w-110,170);
  if(a==='lg'){const L=(PAV.lg||'').toUpperCase().split(' '),top=L.length>1?L[0]:'',big=L.length>1?L.slice(1).join(' '):L[0];
   if(top){fit(g,top,700,w-100,48);g.fillText(top,x+50,98);}fit(g,big,900,w-100,top?100:120);g.fillText(big,x+50,top?204:170);}
  if(a==='roll'){fit(g,'ROLL',900,230,120,'italic');const w1=g.measureText('ROLL ').width;g.fillText('ROLL',x+50,168);g.font=g.font.replace('900','400');g.fillText('LINE',x+50+w1,168);}
  if(a==='hm'){g.fillStyle='#ffd56e';fit(g,'HOQUEI',900,w-140,100);g.fillText('HOQUEI',x+70,140);g.fillStyle='#b3121f';g.fillRect(x+150,160,260,52);g.fillStyle='#fff';g.font='800 40px Archivo';g.fillText('MANAGER',x+186,200);}
  if(a.startsWith('sp')){const s=PAV.sp[+a[2]];g.fillStyle='#ffffff';g.fillRect(x+24,34,w-48,188);
   if(s.im.complete&&s.im.naturalWidth)imgFit(g,s.im,x+w/2,128,w-100,160);else{g.fillStyle='#14171c';g.textAlign='center';fit(g,s.nm.toUpperCase(),900,w-100,96);g.fillText(s.nm.toUpperCase(),x+w/2,160);}}
  if(a==='crest')imgFit(g,I.fcp,x+150,128,210,210);
  g.restore();g.fillStyle='rgba(255,255,255,.14)';g.fillRect(x+w-3,0,3,256);x+=w;}
 return c;};
// faixa do muro das bancadas (16 m): «B A R C E L O S» com o emblema, «MUNICÍPIO APOIA O DESPORTO», AZEMAD
const parTex=I=>{const [c,g]=cnv(4096,256);g.fillStyle=NV;g.fillRect(0,0,4096,256);g.fillStyle='#ffffff';g.textBaseline='middle';
 const bar=x=>{imgFit(g,I.fcp,x+80,128,150,150);g.font='500 104px Georgia,serif';return spaced(g,'BARCELOS',x+180,136,26);};
 let x=bar(30)+120;g.font='500 112px Georgia,serif';x=spaced(g,'MUNICÍPIO APOIA O DESPORTO',x,136,8)+120;
 imgFit(g,I.aze,x+300,128,560,150);return c;};

// ---------- bancadas a toda a volta, com os cantos curvos ----------
buildStands=function(ad,I){const W=[],YW=[],PA=[],RL=[],seats=[];
 for(let i=0;i<B.N;i++){const d=B.d(i),h=B.y(i);
  for(const s of B.SIDES){const cut=[-s.sp,...s.ais.flatMap(x=>[x-.55,x+.55]),s.sp];
   for(let k=0;k<cut.length;k+=2){const a0=cut[k],a1=cut[k+1],[x,z]=B.sp2(s,(a0+a1)/2,d);W.push(bx(a1-a0,h,B.SD,x,h/2,z,ROT(s.o)));}
   for(const a of s.ais){const [xb,zb]=B.sp2(s,a,d+B.SD/4),[xf,zf]=B.sp2(s,a,d-B.SD/4);W.push(bx(1.1,h,B.SD/2,xb,h/2,zb,ROT(s.o)));YW.push(bx(1.1,h-.21,B.SD/2,xf,(h-.21)/2,zf,ROT(s.o)));}}
  for(const [sx,sz] of B.CORN){const r=B.RC+d,dl=.55/r,m=Math.PI/4;
   W.push(sec(sx,sz,r-B.SD/2,r+B.SD/2,0,m-dl,0,h),sec(sx,sz,r-B.SD/2,r+B.SD/2,m+dl,Math.PI/2,0,h),sec(sx,sz,r,r+B.SD/2,m-dl,m+dl,0,h,2));
   YW.push(sec(sx,sz,r-B.SD/2,r,m-dl,m+dl,0,h-.21,2));}}
 // corredor lá em cima até às paredes (mais largo do lado de lá, onde fica o camarote)
 const top=B.top,dO=B.dO;
 W.push(bx(2*B.spN,top,B.ZN-B.AZ-dO,0,top/2,-(B.AZ+dO+B.ZN)/2),bx(2*B.spN,top,B.ZS-B.AZ-dO,0,top/2,(B.AZ+dO+B.ZS)/2));
 for(const e of [1,-1])W.push(bx(B.XW-B.AX-dO,top,2*B.spE,e*(B.AX+dO+B.XW)/2,top/2,0));
 for(const [sx,sz] of B.CORN){const zw=sz<0?B.ZN:B.ZS,cx=sx*B.spN,cz=sz*B.spE,r=B.RC+dO,sh=new THREE.Shape();
  sh.moveTo(cx+sx*r,cz);sh.lineTo(sx*B.XW,cz);sh.lineTo(sx*B.XW,sz*zw);sh.lineTo(cx,sz*zw);sh.lineTo(cx,cz+sz*r);
  for(let k=1;k<20;k++){const f=Math.PI/2*(1-k/20);sh.lineTo(cx+sx*r*Math.cos(f),cz+sz*r*Math.sin(f));}
  const g=new THREE.ExtrudeGeometry(sh,{depth:top,bevelEnabled:false});g.rotateX(Math.PI/2);g.translate(0,top,0);W.push([g,I4]);}
 // muro à frente (com os cantos curvos), corrimão em inox por cima e a faixa azul virada para a pista
 PA.push(bx(2*B.spN,B.BASE,.3,0,B.BASE/2,-(B.AZ+.15)),bx(2*B.spN,B.BASE,.3,0,B.BASE/2,B.AZ+.15));
 for(const e of [1,-1])PA.push(bx(.3,B.BASE,2*B.spE,e*(B.AX+.15),B.BASE/2,0));
 for(const [sx,sz] of B.CORN)PA.push(sec(sx,sz,B.RC,B.RC+.3,0,Math.PI/2,0,B.BASE));
 {const Q=B.path(.15,12);Q.push(Q[0]);let acc=0,next=0;
  for(let k=0;k<Q.length-1;k++){const [x1,z1]=Q[k],[x2,z2]=Q[k+1],l=Math.hypot(x2-x1,z2-z1);
   for(const [y,r] of [[B.BASE+.95,.026],[B.BASE+.5,.017]])RL.push(tb(r,[x1,y,z1],[x2,y,z2]));
   while(next<=acc+l){const t=(next-acc)/l,x=x1+(x2-x1)*t,z=z1+(z2-z1)*t;RL.push(tb(.02,[x,B.BASE,z],[x,B.BASE+.95,z]));next+=1.9;}acc+=l;}}
 PAV.mesh(W,std({color:'#d9dbd8',roughness:.9,envMapIntensity:.35,emissive:'#1d1e1d'}),1);
 PAV.mesh(YW,std({color:'#f0b21c',roughness:.6,envMapIntensity:.4,emissive:'#2b1e00'}),1);
 PAV.mesh(PA,std({color:'#c9cccf',roughness:.7,envMapIntensity:.35}),1);PAV.mesh(RL,std({color:'#c9ced6',metalness:.6,roughness:.3}),1);
 {const bt=T(parTex(I),true),m=new THREE.Mesh(ribbon(B.path(-.006,16),.18,B.BASE-.03,16),new THREE.MeshBasicMaterial({map:bt,color:'#d9d9d9',side:THREE.DoubleSide}));SC.add(m);PAV.noRef.push(m);}
 // lugares: cadeira azul em cada lugar; adeptos sentados (visitantes no topo direito)
 for(const q of B.seatGeo()){let x,z,o;if(q.sd){[x,z]=B.sp2(q.sd,q.a,B.d(q.i));o=q.sd.o;}else[x,z,o]=B.cp(q.sx,q.sz,q.f,B.d(q.i));
  const h=B.y(q.i),rot=ROT(o);
  seats.push({s:q.sd?PAV.side(q.sd.id):{id:'C',rot},i:q.i,a:q.a,k:0,u:0,v:q.i/(B.N-1),rot,cp:new V3(x+o[0]*.08,h,z+o[1]*.08),pp:new V3(x+o[0]*.1,h+.44,z+o[1]*.1),
   away:!!q.sd&&q.sd.id==='E',pri:br()*.6+(q.i/(B.N-1))*.3+(q.sd?Math.abs(q.a/q.sd.sp)*.1:.12)+(q.sd&&q.sd.id==='E'?.05:0),r1:br(),r2:br()});}
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.07,.4).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.46,.06).translate(0,.66,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,new THREE.MeshLambertMaterial({color:'#ffffff'}),seats.length),cA=new THREE.Color('#1f3f9f'),cB=new THREE.Color('#2a4fb4');
 seats.forEach((q,n)=>{SM.setMatrixAt(n,PAV.mat4(q.cp,q.rot));SM.setColorAt(n,br()<.15?cB:cA);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;PAV.NSEATS=seats.length;
 PAV.crowd(seats,true);};

// ---------- paredes: cortinas azuis entre pilares brancos, corredor cinzento, chão ----------
PAV.shell=()=>{const XW=B.XW,ZN=B.ZN,ZS=B.ZS,CY=B.CY,WH=CY+1.9,ZW=ZN+ZS,zm=(ZS-ZN)/2;
 const back=new THREE.Mesh(new THREE.BoxGeometry(2*XW+.6,26,ZW+.6),std({color:'#1b1d22',roughness:.9,side:THREE.BackSide}));back.position.set(0,12.9,zm);SC.add(back);
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZW),std({color:'#7d8285',roughness:.9,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(0,-.015,zm);fl.receiveShadow=true;SC.add(fl);
 PAV.sur.material=std({color:'#8f9497',roughness:.8,envMapIntensity:.3});
 const wallTex=Lm=>{const S=32,[c,g]=cnv(Math.round(Lm*S),Math.round(WH*S)),Y=y=>(WH-y)*S,y0=B.top+1.5,y1=B.top+4.5;
  g.fillStyle='#d3d4d0';g.fillRect(0,0,c.width,c.height);g.fillStyle='#e6e6e1';g.fillRect(0,Y(y0),c.width,(y0-B.top)*S);
  g.fillStyle='#2b2a70';g.fillRect(0,Y(y1),c.width,(y1-y0)*S);
  for(let x=0;x<c.width;x+=5+br()*7){g.fillStyle=br()<.5?`rgba(0,0,0,${.06+br()*.1})`:`rgba(150,150,255,${.04+br()*.07})`;g.fillRect(x,Y(y1),2+br()*4,(y1-y0)*S);}
  for(let k=0;k<Lm/7;k++){const x=br()*c.width,w=(.12+br()*.4)*S,gr=g.createLinearGradient(0,Y(y1),0,Y(y0));gr.addColorStop(0,'#eef3f6');gr.addColorStop(1,'#c3d0d9');g.fillStyle=gr;g.fillRect(x,Y(y1),w,(y1-y0)*S);}
  g.fillStyle='#3a3d44';g.fillRect(0,Y(y1+.1),c.width,.14*S);g.fillStyle='#2b2e33';g.fillRect(0,Y(CY+.25),c.width,.5*S);return c;};
 const wm=Lm=>std({map:T(wallTex(Lm)),roughness:.9,envMapIntensity:.3,emissive:'#1c1c1a'});
 pl(2*XW,WH,0,WH/2,-ZN,0,wm(2*XW));pl(2*XW,WH,0,WH/2,ZS,Math.PI,wm(2*XW));
 pl(ZW,WH,XW,WH/2,zm,-Math.PI/2,wm(ZW));pl(ZW,WH,-XW,WH/2,zm,Math.PI/2,wm(ZW));
 // pilares brancos de 5,2 em 5,2 m e viga por cima
 const CN=[],h0=B.top,hc=CY-h0;
 for(let k=-6;k<=6;k++){const x=2.6+5.2*k;if(Math.abs(x)<XW-.6)for(const [z,e] of [[-ZN,1],[ZS,-1]])CN.push(bx(.55,hc,.35,x,h0+hc/2,z+e*.175));}
 for(let k=-6;k<=6;k++){const z=2.6+5.2*k;if(z>-ZN+.6&&z<ZS-.6)for(const e of [1,-1])CN.push(bx(.35,hc,.55,e*(XW-.175),h0+hc/2,z));}
 CN.push(bx(2*XW,.5,.4,0,CY-.25,-ZN+.2),bx(2*XW,.5,.4,0,CY-.25,ZS-.2));for(const e of [1,-1])CN.push(bx(.4,.5,ZW,e*(XW-.2),CY-.25,zm));
 mk(CN,std({color:'#ebeae4',roughness:.85,envMapIntensity:.35,emissive:'#202020'}));};

// ---------- redes pretas atrás das balizas, do chão ao teto, de muro a muro ----------
PAV.nets=()=>{const [c,g]=cnv(64,64);g.fillStyle='#15171a';g.fillRect(0,0,64,2);g.fillRect(0,0,2,64);const t=T(c,true),z0=-B.AZ+.2,z1=B.AZ-.2,wn=z1-z0,hn=B.CY;
 for(const e of [1,-1]){const gm=new THREE.PlaneGeometry(wn,hn),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*wn/.1,uv.getY(i)*hn/.1);
  const m=new THREE.Mesh(gm,std({map:t,transparent:true,alphaTest:.01,side:THREE.DoubleSide,depthWrite:false,roughness:1}));m.position.set(e*20.6,hn/2,0);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  PAV.noRef.push(mk([tb(.025,[e*20.6,hn-.05,z0],[e*20.6,hn-.05,z1]),tb(.03,[e*20.6,.04,z0],[e*20.6,.04,z1])],std({color:'#15171a',roughness:1})));}};

// ---------- teto: chapa azul-acinzentada, treliças pretas, campânulas penduradas ----------
PAV.roof=()=>{const XW=B.XW,ZN=B.ZN,ZS=B.ZS,CY=B.CY,HT=1.5,Bm=[],add=(p,q,t)=>Bm.push([p,q,t]);
 const nz=Math.round((ZN+ZS)/2.6),dz=(ZN+ZS)/nz;
 for(let x=-29.25;x<=29.26;x+=6.5)for(let k=0;k<=nz;k++){const z=-ZN+k*dz,b=new V3(x,CY,z),t=new V3(x,CY+HT,z);add(b,t,.07);
  if(k<nz){const b2=new V3(x,CY,z+dz),t2=new V3(x,CY+HT,z+dz);add(b,b2,.2);add(t,t2,.2);add(k%2?b:t,k%2?t2:b2,.07);}}
 {const nx=Math.round(2*XW/3.25),dx=2*XW/nx;for(const z of [-18,-9,0,9,18])for(let k=0;k<=nx;k++){const x=-XW+k*dx,b=new V3(x,CY+.15,z),t=new V3(x,CY+1.35,z);add(b,t,.05);
  if(k<nx){const b2=new V3(x+dx,CY+.15,z),t2=new V3(x+dx,CY+1.35,z);add(b,b2,.12);add(t,t2,.12);add(k%2?b:t,k%2?t2:b2,.05);}}}
 for(let z=-ZN;z<=ZS+.01;z+=3)add(new V3(-XW,CY+HT+.08,z),new V3(XW,CY+HT+.08,z),.09);
 const IM=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),std({color:'#17191d',roughness:.55,metalness:.35,envMapIntensity:.5}),Bm.length),dm=new THREE.Object3D();
 Bm.forEach(([p,q,t],k)=>{dm.position.copy(p).add(q).multiplyScalar(.5);dm.rotation.set(0,0,0);dm.lookAt(q);dm.scale.set(t,t,p.distanceTo(q));dm.updateMatrix();IM.setMatrixAt(k,dm.matrix);});
 IM.frustumCulled=false;SC.add(PAV.ceil(IM,CY-.4));PAV.noRef.push(IM);
 {const [c,g]=cnv(256,256);g.fillStyle='#4d5867';g.fillRect(0,0,256,256);for(let x=0;x<256;x+=32){g.fillStyle='rgba(0,0,0,.22)';g.fillRect(x,0,8,256);g.fillStyle='rgba(255,255,255,.12)';g.fillRect(x+12,0,5,256);}
  const t=T(c,true);t.repeat.set(2*XW/4,(ZN+ZS)/4);const ce=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZN+ZS),std({map:t,roughness:.9,envMapIntensity:.3,side:THREE.DoubleSide,emissive:'#3b4656',emissiveMap:t}));
  ce.rotation.x=Math.PI/2;ce.position.set(0,CY+HT+.2,(ZS-ZN)/2);SC.add(PAV.ceil(ce,CY-.4));PAV.noRef.push(ce);}
 const SHp=[],LT=[],CD=[];for(let x=-30.5;x<=30.6;x+=3.05)for(let z=-ZN+2;z<=ZS-1.4;z+=3.3){const y=CY-.55-br()*.6;
  SHp.push([new THREE.CylinderGeometry(.1,.27,.4,12,1,true),PAV.mat4(new V3(x,y,z),0)],[new THREE.CylinderGeometry(.06,.1,.12,10),PAV.mat4(new V3(x,y+.26,z),0)]);
  LT.push([new THREE.CircleGeometry(.24,14).rotateX(Math.PI/2),PAV.mat4(new V3(x,y-.17,z),0)]);CD.push(tb(.01,[x,y+.32,z],[x,CY,z]));}
 PAV.ceil(PAV.mesh(SHp,std({color:'#22262b',roughness:.5,metalness:.4,side:THREE.DoubleSide}),1),CY-.4);PAV.ceil(PAV.mesh(CD,std({color:'#111214'}),1),CY-.4);
 // a luz das campânulas não entra no reflexo do chão quando estão escondidas (fazia pintas brancas na vista alta)
 PAV.ceil(PAV.mesh(LT,new THREE.MeshBasicMaterial({color:'#f1f5ff',side:THREE.DoubleSide})),CY-.4);};

// ---------- faixas do clube e ecrã gigante (topo esquerdo), camarote envidraçado, faixas de patrocinadores ----------
PAV.post.push(I=>{const XW=B.XW,ZN=B.ZN,ZS=B.ZS,top=B.top,CY=B.CY;
 const canv=(w,h)=>cnv(512,Math.round(512*h/w));
 // faixas grandes do clube no topo esquerdo (lidas da pista: da esquerda para a direita)
 const club=(kind,w,h)=>{const [c,g]=canv(w,h),Wc=c.width,Hc=c.height;g.fillStyle=NV;g.fillRect(0,0,Wc,Hc);g.textBaseline='middle';
  if(kind==='crest')imgFit(g,I.fcp,Wc/2,Hc/2,Wc*.55,Hc*.84);
  if(kind==='omaior'){g.fillStyle='#f6b81f';g.textAlign='center';fit(g,'#OMAIORDE',900,Wc*.6,Hc*.26,'italic');g.fillText('#OMAIORDE',Wc*.36,Hc*.38);
   fit(g,'PORTUGAL',900,Wc*.6,Hc*.3,'italic');g.fillText('PORTUGAL',Wc*.36,Hc*.66);imgFit(g,I.fcp,Wc*.82,Hc/2,Wc*.28,Hc*.78);}
  if(kind==='ocb'){imgFit(g,I.fcp,Wc*.15,Hc/2,Wc*.24,Hc*.78);g.fillStyle='#ffffff';g.textAlign='center';fit(g,'OC BARCELOS',900,Wc*.68,Hc*.34);g.fillText('OC BARCELOS',Wc*.62,Hc*.53);}
  return std({map:T(c),roughness:.85,envMapIntensity:.4,emissive:'#0d0f26'});};
 const bw=4.85,bh=2.7,by=top+.5+bh/2;
 [['crest',10.4],['omaior',5.2],['crest',0],['ocb',-5.2],['crest',-10.4]].forEach(([k,z])=>pl(bw,bh,-XW+.37,by,z,Math.PI/2,club(k,bw,bh)));
 // ecrã gigante por cima das faixas: plantéis, emblema, resultado e relógio do lance
 {const [cv,g]=cnv(512,288),tex=T(cv),H=PAV.club,A=PAV.awayClub,hs=(H.sq||[]).slice(0,5),as=(A&&A.sq||[]).slice(0,5);let last='';
  const draw=()=>{const sc=($('sc')?$('sc').textContent:'2 – 2').replace(/\s/g,''),ck=$('clk')?$('clk').textContent:'38:12',key=sc+ck;if(key===last)return;last=key;
   const [a,b]=sc.split(/[–-]/);g.fillStyle='#061127';g.fillRect(0,0,512,288);g.fillStyle='#0d2350';g.fillRect(0,0,512,196);
   g.font='700 17px Archivo';g.textBaseline='middle';
   hs.forEach((p,k)=>{g.fillStyle='#ffd56e';g.textAlign='right';g.fillText(String(p[1]||''),30,24+k*32);g.fillStyle='#fff';g.textAlign='left';g.fillText(PAV.short(p[0]).toUpperCase().slice(0,15),38,24+k*32);});
   as.forEach((p,k)=>{g.fillStyle='#ffd56e';g.textAlign='left';g.fillText(String(p[1]||''),484,24+k*32);g.fillStyle='#fff';g.textAlign='right';g.fillText(PAV.short(p[0]).toUpperCase().slice(0,15),476,24+k*32);});
   imgFit(g,I.fcp,256,78,96,96);g.fillStyle='#fff';g.textAlign='center';g.font='800 16px Archivo';g.fillText('BARCELOS',256,148);
   g.fillStyle='#1a3a86';g.fillRect(0,204,512,84);g.font='900 26px Archivo';g.fillStyle='#fff';g.textAlign='left';g.fillText(PAV.home.ini,14,246);g.textAlign='right';g.fillText(PAV.away.ini,498,246);
   g.textAlign='center';g.font='900 46px Archivo';g.fillStyle='#ff4a3d';g.fillText(a||'2',150,246);g.fillText(b||'2',362,246);g.fillStyle='#ffd56e';g.font='900 40px Archivo';g.fillText(ck,256,246);tex.needsUpdate=true;};
  const G=new THREE.Group();G.position.set(-XW+.5,top+4.75,0);G.rotation.y=Math.PI/2;SC.add(G);
  G.add(new THREE.Mesh(new THREE.BoxGeometry(5.5,3.2,.3),std({color:'#0d0e11',roughness:.6})));
  const p=new THREE.Mesh(new THREE.PlaneGeometry(5.24,2.95),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.16;p.onBeforeRender=draw;draw();G.add(p);PAV.noRef.push(G);}
 // faixas de patrocinadores por baixo das cortinas (lado de lá, topo direito e lado de cá)
 const sban=(kind,w,h)=>{const [c,g]=canv(w,h),Wc=c.width,Hc=c.height,tex=T(c);const s=kind[0]==='s'?PAV.sp[+kind[1]]:null;if(kind[0]==='s'&&!s)kind='bar';
  const paint=()=>{g.textAlign='center';g.textBaseline='middle';
   if(s){g.fillStyle='#ffffff';g.fillRect(0,0,Wc,Hc);if(s.im.complete&&s.im.naturalWidth)imgFit(g,s.im,Wc/2,Hc/2,Wc-50,Hc-24);else{g.fillStyle='#1a1d24';fit(g,s.nm.toUpperCase(),900,Wc-60,Hc*.6);g.fillText(s.nm.toUpperCase(),Wc/2,Hc/2);}}
   else{g.fillStyle=NV;g.fillRect(0,0,Wc,Hc);g.fillStyle='#ffffff';
    if(kind==='aze')imgFit(g,I.aze,Wc/2,Hc/2,Wc-70,Hc-30);
    if(kind==='bar'){g.font='600 64px Georgia,serif';const tw=spacedW(g,'BARCELOS',10);g.textAlign='left';spaced(g,'BARCELOS',(Wc-tw)/2,Hc/2+3,10);}
    if(kind==='mun'){fit(g,'MUNICÍPIO APOIA O DESPORTO',800,Wc-50,Hc*.4);g.fillText('MUNICÍPIO APOIA O DESPORTO',Wc/2,Hc/2);}}
   tex.needsUpdate=true;};
  paint();if(s&&!(s.im.complete&&s.im.naturalWidth))s.im.addEventListener('load',paint,{once:true});
  return std({map:tex,roughness:.85,envMapIntensity:.4});};
 const yb=top+.85,sw=4.2,sh=1.0;
 [['sp0',-26],['aze',-20.8],['sp1',-15.6],['bar',-10.4],['sp2',-5.2],['mun',0],['sp0',5.2],['bar',10.4]].forEach(([k,x])=>pl(sw,sh,x,yb,-ZN+.38,0,sban(k,sw,sh)));
 [['sp1',-5.2],['bar',0],['sp2',5.2]].forEach(([k,z])=>pl(sw,sh,XW-.37,yb,z,-Math.PI/2,sban(k,sw,sh)));
 [['sp2',-10.4],['mun',0],['sp0',10.4]].forEach(([k,x])=>pl(sw,sh,x,yb,ZS-.38,Math.PI,sban(k,sw,sh)));
 // camarote envidraçado ao canto do lado de lá (sala branca com duas filas de cadeiras)
 {const x0=13.6,x1=25,zf=-(B.AZ+B.dO+.35),zb=-ZN,y0=top,H2=2.7,dz=zf-zb,xm=(x0+x1)/2,P=[],ST=[];
  P.push(bx(.2,H2,dz,x0,y0+H2/2,(zf+zb)/2),bx(.2,H2,dz,x1,y0+H2/2,(zf+zb)/2),bx(x1-x0+.2,.25,dz+.2,xm,y0+H2+.125,(zf+zb)/2),bx(x1-x0,.9,.15,xm,y0+.45,zf),bx(x1-x0,.35,1.5,xm,y0+.175,zb+.85));
  mk(P,std({color:'#eceae4',roughness:.85,envMapIntensity:.35,emissive:'#202020'}));
  pl(x1-x0-.2,H2,xm,y0+H2/2,zb+.36,0,new THREE.MeshBasicMaterial({color:'#e3e0d6'}));
  const lt=pl(x1-x0-.6,.3,xm,y0+H2-.02,(zf+zb)/2,0,new THREE.MeshBasicMaterial({color:'#fffaf0',side:THREE.DoubleSide}));lt.rotation.x=Math.PI/2;
  const gl=pl(x1-x0-.2,H2-.9,xm,y0+.9+(H2-.9)/2,zf,0,std({color:'#cfe7f5',transparent:true,opacity:.18,roughness:.05,metalness:.1,side:THREE.DoubleSide,depthWrite:false}));PAV.noRef.push(gl);
  for(const [z,y] of [[zf-.75,y0],[zb+.85,y0+.35]])for(let x=x0+.7;x<x1-.5;x+=.58)ST.push(bx(.46,.07,.42,x,y+.44,z),bx(.46,.45,.06,x,y+.68,z-.2),bx(.08,.4,.08,x,y+.2,z));
  mk(ST,std({color:'#4f5d57',roughness:.7}));}
});
}}
