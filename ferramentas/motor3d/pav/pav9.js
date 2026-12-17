// ===================== pavilhão especial: Benfica — Pavilhão Fidelidade (feito pelas fotos do utilizador) =====================
// Lado de lá: bancada grande em três setores com «S L B» em cadeiras brancas no meio das vermelhas, dois vomitórios a meio da bancada
// com a placa FIDELIDADE e escadas cinzentas dos lados; lado da mesa com «1904»; topos mais baixos atrás de vidro, com
// «E PLURIBUS UNUM» e «SPORT LISBOA E BENFICA» no muro; paredes brancas com a FIDELIDADE nos cantos; faixa vermelha FIDELIDADE lá em cima.
// Piso de tacos em espinha claro com moldura mais escura, áreas e círculo do meio a vermelho, linhas de basquetebol a preto e de andebol
// a amarelo, «SPORT LISBOA E BENFICA» no chão do lado da mesa. Teto em arco com treliças vermelhas, claraboias e projetores;
// ecrãs vermelhos com os plantéis nos topos; faixas com números pendurados; redes brancas do chão ao teto atrás das balizas.
{
const F={NZ:11.9,SZ:13.3,EX:22.2,NR:14,SR:10,ER:8,SD:.8,SH:.42,BASE:1.15,X0:21.6,EZ:11.5,WALKN:1.9,WALKS:1.5,WALKE:1.4};
F.dd=i=>.3+i*F.SD+F.SD/2;F.y=i=>F.BASE+i*F.SH;F.dO=s=>.3+s.rows*F.SD;F.top=s=>F.y(s.rows-1);
// gaps: 'st' escada a toda a altura; 'vom' saída a meio da bancada (caixa com a porta) com escadas dos lados e cadeiras à frente e atrás;
// 'tun' entrada dos balneários ao nível do chão (filas 0..T abertas), cadeiras por cima
{const ES=[[-F.EZ,-4.55],[-3.45,3.45],[4.55,F.EZ]],est=[{t:'st',a0:-4.55,a1:-3.45},{t:'st',a0:3.45,a1:4.55}];
 F.SIDES=[{id:'N',o:[0,-1],fr:F.NZ,rows:F.NR,sec:[[-F.X0,-9.6],[-5.2,5.2],[9.6,F.X0]],lt:['S','L','B'],gaps:[{t:'vom',c:-7.4,V0:5,V1:10},{t:'vom',c:7.4,V0:5,V1:10}],span:F.X0},
  {id:'S',o:[0,1],fr:F.SZ,rows:F.SR,sec:[[-F.X0,-11.6],[-10.4,-1.6],[2.7,10.4],[11.6,F.X0]],lt:['1','9','0','4'],
   gaps:[{t:'st',a0:-11.6,a1:-10.4},{t:'tun',a0:-1.6,a1:1.6,T:5},{t:'st',a0:1.6,a1:2.7},{t:'st',a0:10.4,a1:11.6}],span:F.X0},
  {id:'E',o:[1,0],fr:F.EX,rows:F.ER,sec:ES,lt:null,gaps:est,span:F.EZ},
  {id:'Wt',o:[-1,0],fr:F.EX,rows:F.ER,sec:ES,lt:null,gaps:est,span:F.EZ}];
 for(const s of F.SIDES)for(const g of s.gaps)if(g.t==='vom'){g.a0=g.c-2.2;g.a1=g.c+2.2;}}
F.ZN=F.NZ+F.dO(F.SIDES[0])+F.WALKN;F.ZS=F.SZ+F.dO(F.SIDES[1])+F.WALKS;F.XW=F.EX+F.dO(F.SIDES[2])+F.WALKE;
F.CY=F.top(F.SIDES[0])+3.8;F.AH=3.6;
F.sp2=(s,a,d)=>[s.o[0]*(s.fr+d)-s.o[1]*a,s.o[1]*(s.fr+d)+s.o[0]*a];
F.seatGeo=()=>{const L=[];for(const s of F.SIDES)for(let i=0;i<s.rows;i++){s.sec.forEach((r,k)=>{let c=0;for(let a=r[0]+.25;a<=r[1]-.249;a+=.5)L.push({sd:s,i,a,k,c:c++});});
 for(const g of s.gaps){let m0=null,m1=null;if(g.t==='vom'&&(i<g.V0||i>g.V1)){m0=g.c-1.2;m1=g.c+1.2;}if(g.t==='tun'&&i>g.T){m0=g.a0;m1=g.a1;}
  if(m0!=null)for(let a=m0+.25;a<=m1-.249;a+=.5)L.push({sd:s,i,a,k:-1,c:0});}}return L;};
F.CLUBS=PAVD.clubs.filter(c=>c.pv==='Pavilhão Fidelidade').map(c=>c.n);if(!F.CLUBS.includes('Benfica'))F.CLUBS.push('Benfica');
PAV.SPECIALS=PAV.SPECIALS||{};{const n=F.seatGeo().length;for(const c of F.CLUBS)PAV.SPECIALS[c]=n;}
if(F.CLUBS.includes(PAV.club.n)){
PAV.F9=F;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=F.BASE;PAV.capEst=false;
{const mkS=(s)=>Object.assign({},PAV.SIDE0[s.id],{front:s.fr,rows:s.rows,span:s.span,aisles:s.gaps.map(g=>(g.a0+g.a1)/2)});
 PAV.SIDES=F.SIDES.map(mkS);PAV.has=id=>PAV.SIDES.some(s=>s.id===id);PAV.side=id=>PAV.SIDES.find(s=>s.id===id);}
PAV.WD={N:F.ZN,S:F.ZS,E:F.XW,W:F.XW};PAV.RF={c:F.CY,r:0};PAV.NSEATS=PAV.SPECIALS[PAV.club.n];
let fs=1904;const fr=()=>(fs=(fs*16807)%2147483647)/2147483647;
const I4=new THREE.Matrix4(),RED='#c8102e',WHT='#f3f3f1';
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
const tb=(r,a,b)=>{const A=new V3(...a),Bv=new V3(...b),g=new THREE.CylinderGeometry(r,r,A.distanceTo(Bv),8);
 return [g,new THREE.Matrix4().compose(A.clone().add(Bv).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),Bv.clone().sub(A).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const ROT=o=>Math.atan2(o[0],o[1]);
const imgFit=(g,im,cx,cy,mw,mh)=>{const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;const k=Math.min(mw/w,mh/h);g.drawImage(im,cx-w*k/2,cy-h*k/2,w*k,h*k);};
// caixa entre a1..a2 (ao longo da bancada) e d1..d2 (para fora), de y1 a y2
const sbox=(s,a1,a2,d1,d2,y1,y2,arr)=>{const [x,z]=F.sp2(s,(a1+a2)/2,(d1+d2)/2);arr.push(bx(a2-a1,y2-y1,d2-d1,x,(y1+y2)/2,z,ROT(s.o)));};
// placa de texto encostada a uma face virada para a pista (centro a, d, y)
const splate=(s,a,d,y,w,h,mat,par)=>{const [x,z]=F.sp2(s,a,d);return pl(w,h,x,y,z,ROT(s.o)+Math.PI,mat,par);};
const textTex=(txt,w,h,bg,fg,st)=>{const [c,g]=cnv(Math.round(256*w/h),256);g.fillStyle=bg;g.fillRect(0,0,c.width,256);g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';
 fit(g,txt,900,c.width*.9,170,st||'');g.fillText(txt,c.width/2,134);return T(c);};
// letras feitas de cadeiras brancas: desenha o texto numa grelha (colunas × filas) e lê cada lugar
const letterMask=(txt,cols,rows)=>{const k=10,[c,g]=cnv(cols*k,rows*k);g.fillStyle='#000';g.textAlign='center';g.textBaseline='middle';
 const hh=(rows-2)*k;g.font=`900 ${hh*1.32}px Archivo`;const tw=g.measureText(txt).width,sx=Math.min(1,cols*k*.84/tw);
 g.save();g.translate(cols*k/2,rows*k/2+k*.1);g.scale(sx,1);g.fillText(txt,0,hh*.06);g.strokeStyle='#000';g.lineWidth=k*(rows<12?1.5:.9);g.lineJoin='round';g.strokeText(txt,0,hh*.06);g.restore();
 const d=g.getImageData(0,0,cols*k,rows*k).data;return (col,row)=>d[(((rows-1-row)*k+k/2|0)*cols*k+(col*k+k/2|0))*4+3]>110;};

// «1904» com poucas filas: algarismos desenhados lugar a lugar (cada ponto = 2 cadeiras de largura, 1 fila de altura)
const GL9={'1':["..#..",".##..","..#..","..#..","..#..","..#..",".###."],'4':["...#.","..##.",".#.#.","#..#.","#####","...#.","...#."],
 '9':[".##.","#..#","#..#",".###","...#","...#",".##."],'0':[".##.","#..#","#..#","#..#","#..#","#..#",".##."]};
const pixMask=(txt,cols,rows)=>{const gs=[...txt].map(ch=>GL9[ch]),W=gs.reduce((s,g)=>s+g[0].length*2,0)+2*(gs.length-1),top=rows-3,M=new Set();let x=Math.floor((cols-W)/2);
 for(const g of gs){g.forEach((ln,r)=>[...ln].forEach((c,k)=>{if(c==='#'){M.add((x+2*k)+','+(top-r));M.add((x+2*k+1)+','+(top-r));}}));x+=g[0].length*2+2;}
 return (col,row)=>M.has(col+','+row);};

// ---------- piso: tacos em espinha (claros no meio, moldura mais escura), áreas e círculo a vermelho ----------
const herr=(W,H,bw,n,pick)=>{const [c,g]=cnv(W,H),im=g.createImageData(W,H),d=im.data,s2=Math.SQRT1_2/bw;
 const hs=(a,b)=>{let h=(Math.imul(a,374761393)+Math.imul(b,668265263))|0;h=Math.imul(h^(h>>>13),1274126177);return ((h^(h>>>16))>>>0)/4294967296;};
 for(let py=0,o=0;py<H;py++)for(let px=0;px<W;px++,o+=4){const [C,v]=pick(px,py);
  const x=(px+py)*s2,y=(py-px)*s2,r=Math.floor(y),k=Math.floor((x-r+n)/(2*n)),xx=x-k*n,yy=y+k*n,rr=r+k*n;let j,e,o2=1;
  if(xx>=rr){j=hs(k,rr);const fv=yy-rr,fu=xx-rr;e=Math.min(fv,1-fv,fu,n-fu);}
  else{const t=Math.floor(xx);o2=.96;j=hs(k+911,t);const fu=xx-t,fv=yy-t-1;e=Math.min(fu,1-fu,fv,n-fv);}
  // cada taco com o seu tom (sem riscas); juntas mais escuras
  const f=o2*(1+(j-.5)*v+(hs(px,py)-.5)*.04)*(e*bw<.75?.8:1);
  d[o]=Math.min(255,C[0]*f);d[o+1]=Math.min(255,C[1]*f);d[o+2]=Math.min(255,C[2]*f);d[o+3]=255;}
 g.putImageData(im,0,0);return [c,g];};
floorTex=function(I){const S=100,X=x=>(x+20)*S,Y=z=>(z+10)*S;
 // tacos claros (acinzentados) no campo de basquetebol e atrás das balizas; castanhos nos lados e entre o basquetebol e as balizas
 const IN=[[204,196,183],.16],OUT=[[134,92,60],.24],x14=X(14),xm14=X(-14),z75=Y(7.5),zm75=Y(-7.5),xe=X(18.45),xw=X(-18.45);
 const [c,g]=herr(4000,2000,7,5,(px,py)=>((px>=xm14&&px<=x14&&py>=zm75&&py<=z75)||px>=xe||px<=xw)?IN:OUT);
 for(let k=0;k<28;k++){const x=fr()*4000,y=fr()*2000,r=180+fr()*420,gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(255,255,255,${.03+fr()*.05})`);gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r);}
 const ln=(col,w,P,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();g.setLineDash([]);};
 const ar=(col,w,x,z,r,a0,a1,dash)=>{g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash||[]);g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();g.setLineDash([]);};
 // garrafões do basquetebol e círculo do meio pintados de vermelho (como nas fotos)
 g.fillStyle='rgba(200,16,46,.93)';for(const s of [-1,1])g.fillRect(s>0?X(8.2):X(-14),Y(-2.45),5.8*S,4.9*S);
 g.beginPath();g.arc(X(0),Y(0),1.8*S,0,7);g.fill();
 // basquetebol (preto): limites, garrafões e linhas de 3 pontos
 const BK='#1d1c1b';ln(BK,5,[[-14,-7.5],[14,-7.5],[14,7.5],[-14,7.5],[-14,-7.5]]);
 for(const s of [-1,1]){const bxk=s*(14-1.575),zc=6.6,dx=Math.sqrt(6.75*6.75-zc*zc),a=Math.asin(zc/6.75);
  ln(BK,5,[[s*14,-2.45],[s*8.2,-2.45],[s*8.2,2.45],[s*14,2.45]]);ar(BK,5,s*8.2,0,1.8,0,7);
  ln(BK,5,[[s*14,-zc],[bxk-s*dx,-zc]]);ln(BK,5,[[s*14,zc],[bxk-s*dx,zc]]);
  s>0?ar(BK,5,bxk,0,6.75,Math.PI-a,Math.PI+a):ar(BK,5,bxk,0,6.75,-a,a);}
 // hóquei: linha do meio e círculo central; áreas, área do guarda-redes, linhas de golo e marcas a amarelo (como no pavilhão)
 ln('#d8c25c',6,[[0,-10],[0,10]]);ar(BK,8,0,0,3,0,7);
 const YL='#e8c21c';
 for(const s of [1,-1]){const gx=s*(20-2.7);ln(YL,6,[[gx,-10],[gx,10]]);g.strokeStyle=YL;g.lineWidth=8;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  {const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar(YL,8,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}
  g.fillStyle=YL;for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 g.fillStyle=BK;g.beginPath();g.arc(X(0),Y(0),10,0,7);g.fill();
 // atrás das balizas, dentro da pista: «E PLURIBUS UNUM» (topo direito) e «SPORT LISBOA E BENFICA» (topo esquerdo), letras vermelhas nos tacos claros
 g.save();g.translate(X(19.2),Y(0));g.rotate(Math.PI/2);g.fillStyle=RED;g.textAlign='center';g.textBaseline='middle';fit(g,'E PLURIBUS UNUM',900,16*S,.72*S,'italic');g.fillText('E PLURIBUS UNUM',0,0);g.restore();
 // topo esquerdo igual ao direito (pedido do utilizador): letras vermelhas nos tacos claros, viradas para a pista (lidas de dentro, como o outro lado)
 g.save();g.translate(X(-19.2),Y(0));g.rotate(-Math.PI/2);g.fillStyle=RED;g.textAlign='center';g.textBaseline='middle';fit(g,'SPORT LISBOA E BENFICA',900,17*S,.72*S,'italic');g.fillText('SPORT LISBOA E BENFICA',0,0);g.restore();
 return c;};

// ---------- tabelas brancas com painéis de publicidade ----------
adsTex=function(I){const [c,g]=cnv(4096,256);g.fillStyle='#f4f4f2';g.fillRect(0,0,4096,256);
 const P=['fid','sp0','aze','lg','sp1','crest','roll','sp2','slb','hm'].filter(a=>!a.startsWith('sp')||PAV.sp[+a[2]]);let x=0,i=0;
 while(x<4096){const a=P[i++%P.length],w=a==='crest'?300:540,dark=['aze','lg','hm','slb'].includes(a),red=a==='fid'||a==='crest';
  g.save();g.beginPath();g.rect(x,0,w,256);g.clip();g.fillStyle=dark?'#1e2025':red?RED:'#f6f6f4';g.fillRect(x+6,20,w-12,216);
  g.fillStyle=dark||red?'#ffffff':'#16181c';g.textAlign='center';g.textBaseline='middle';
  if(a==='fid'){fit(g,'FIDELIDADE',900,w-90,96);g.fillText('FIDELIDADE',x+w/2,134);}
  if(a==='slb'){fit(g,'SPORT LISBOA E BENFICA',800,w-60,60);g.fillText('SPORT LISBOA E BENFICA',x+w/2,130);}
  if(a==='aze')imgFit(g,I.aze,x+w/2,128,w-110,150);
  if(a==='lg'){const t=(PAV.lg||'').toUpperCase();fit(g,t,900,w-70,80);g.fillText(t,x+w/2,132);}
  if(a==='roll'){g.fillStyle='#d71920';g.textAlign='left';fit(g,'ROLL',900,220,110,'italic');const w1=g.measureText('ROLL ').width;g.fillText('ROLL',x+60,134);g.font=g.font.replace('900','400');g.fillText('LINE',x+60+w1,134);}
  if(a==='hm'){g.fillStyle='#ffd56e';fit(g,'HOQUEI MANAGER',900,w-80,74);g.fillText('HOQUEI MANAGER',x+w/2,132);}
  if(a.startsWith('sp')){const s=PAV.sp[+a[2]];if(s.im.complete&&s.im.naturalWidth)imgFit(g,s.im,x+w/2,128,w-90,150);else{fit(g,s.nm.toUpperCase(),900,w-90,90);g.fillText(s.nm.toUpperCase(),x+w/2,134);}}
  if(a==='crest')imgFit(g,I.fcp,x+w/2,128,200,200);
  g.restore();x+=w;}
 return c;};

// ---------- bancadas: três setores nos lados compridos com vomitórios, topos mais baixos; cadeiras vermelhas com letras brancas ----------
buildStands=function(ad,I){const W=[],GR=[],RD=[],PW=[],RL=[],seats=[];
 for(const s of F.SIDES){const R=s.rows,dO=F.dO(s);
  for(let i=0;i<R;i++){const d=F.dd(i),h=F.y(i);
   // escadas cinzentas: dois meios-degraus por fila
   const stair=(a0,a1)=>{sbox(s,a0,a1,d,d+F.SD/2,0,h,GR);sbox(s,a0,a1,d-F.SD/2,d,0,h-.21,GR);},step=(a0,a1)=>sbox(s,a0,a1,d-F.SD/2,d+F.SD/2,0,h,W);
   for(const [a0,a1] of s.sec)step(a0,a1);
   for(const g of s.gaps){
    if(g.t==='st')stair(g.a0,g.a1);
    else if(g.t==='vom'){stair(g.a0,g.a0+1);stair(g.a1-1,g.a1);if(i<g.V0||i>g.V1)step(g.c-1.2,g.c+1.2);}
    else if(g.t==='tun'){if(i>g.T)step(g.a0,g.a1);
     // muretes vermelhos dos lados da entrada dos balneários, a acompanhar os degraus
     else for(const [b0,b1] of [[g.a0,g.a0+.14],[g.a1-.14,g.a1]])sbox(s,b0,b1,d-F.SD/2,d+F.SD/2,0,h+1.0,RD);}}}
  for(const g of s.gaps){
   // saída a meio da bancada: caixa branca com a porta escura e a placa FIDELIDADE por cima; cadeiras à frente e atrás, escadas dos lados
   if(g.t==='vom'){const df=F.dd(g.V0)-F.SD/2,db=F.dd(g.V1)+F.SD/2,yf=F.y(g.V0-1),yt=F.y(g.V1)+.25;
    sbox(s,g.c-1.2,g.c+1.2,df,db,0,yt,PW);
    splate(s,g.c,df-.01,yf+1.0,1.5,2.0,new THREE.MeshBasicMaterial({color:'#141518'}));
    splate(s,g.c,df-.012,yt-.3,2.3,.48,new THREE.MeshBasicMaterial({map:textTex('FIDELIDADE',2.3,.48,RED,'#fff')}));
    {const p=F.sp2(s,g.c-1.2,df+.05),q=F.sp2(s,g.c+1.2,df+.05);RL.push(tb(.022,[p[0],yt+.95,p[1]],[q[0],yt+.95,q[1]]));
     for(const a of [g.c-1.15,g.c,g.c+1.15]){const r=F.sp2(s,a,df+.05);RL.push(tb(.02,[r[0],yt,r[1]],[r[0],yt+.95,r[1]]));}}}
   // entrada dos balneários ao nível do chão: parede branca ao fundo com a porta
   if(g.t==='tun'){const db=F.dd(g.T)+F.SD/2,yb=F.y(g.T+1),am=(g.a0+g.a1)/2;
    splate(s,am,db-.008,yb/2,g.a1-g.a0-.3,yb,std({color:'#f1f1ef',roughness:.8,emissive:'#2a2a2a'}));
    splate(s,am,db-.016,1.2,1.7,2.4,new THREE.MeshBasicMaterial({color:'#17181b'}));}}
  // corredor lá em cima até à parede
  const wk=s.id==='N'?F.WALKN:s.id==='S'?F.WALKS:F.WALKE;sbox(s,-s.span,s.span,dO,dO+wk+.02,0,F.top(s),W);
  // muro da frente (branco), corrimão no lado de lá, vidro nos outros
  let segs=[[-s.span,s.span]];for(const g of s.gaps)if(g.t==='tun')segs=segs.flatMap(([u,v])=>g.a0>u&&g.a1<v?[[u,g.a0],[g.a1,v]]:[[u,v]]);
  for(const [u,v] of segs)sbox(s,u,v,0,.3,0,F.BASE,PW);
  if(s.id==='N'){for(const [y,r] of [[F.BASE+.95,.026],[F.BASE+.5,.016]]){const p=F.sp2(s,-s.span,.15),q=F.sp2(s,s.span,.15);RL.push(tb(r,[p[0],y,p[1]],[q[0],y,q[1]]));}
   for(let a=-s.span;a<=s.span+.01;a+=1.8){const p=F.sp2(s,a,.15);RL.push(tb(.02,[p[0],F.BASE,p[1]],[p[0],F.BASE+.95,p[1]]));}}
  else for(const [u,v] of segs){const g=splate(s,(u+v)/2,.15,F.BASE+.65,v-u,1.3,std({color:'#d9eef6',transparent:true,opacity:.16,roughness:.05,metalness:.1,side:THREE.DoubleSide,depthWrite:false}));PAV.noRef.push(g);
   const p=F.sp2(s,u,.15),q=F.sp2(s,v,.15);RL.push(tb(.022,[p[0],F.BASE+1.3,p[1]],[q[0],F.BASE+1.3,q[1]]));}
  // muro dos topos: «E PLURIBUS UNUM» e «SPORT LISBOA E BENFICA» a vermelho
  if(s.lt==null){const m1=new THREE.MeshBasicMaterial({map:textTex('E PLURIBUS UNUM',9.6,.8,RED,'#fff')}),m2=new THREE.MeshBasicMaterial({map:textTex('SPORT LISBOA E BENFICA',9.6,.8,RED,'#fff')});
   splate(s,-6.1,-.012,F.BASE*.55,9.6,.8,s.id==='E'?m1:m2);splate(s,6.1,-.012,F.BASE*.55,9.6,.8,s.id==='E'?m2:m1);}
  else{const m=new THREE.MeshBasicMaterial({map:textTex('FIDELIDADE',4,.5,WHT,RED)});for(const a of s.id==='S'?[-15.6,6.5,15.6]:[-15.6,0,15.6])splate(s,a,-.012,F.BASE*.6,4,.5,m);}}
 // cantos: paredes brancas nos topos das bancadas compridas (com a FIDELIDADE) e blocos até às paredes
 const fid=(()=>{const [c,g]=cnv(768,512);g.fillStyle='#f2f2f0';g.fillRect(0,0,768,512);
  g.fillStyle=RED;g.beginPath();g.moveTo(150,470);g.bezierCurveTo(230,250,420,120,640,70);g.lineTo(660,150);g.bezierCurveTo(470,200,320,320,270,470);g.closePath();g.fill();
  g.beginPath();g.moveTo(330,470);g.bezierCurveTo(390,360,500,290,620,260);g.lineTo(630,320);g.bezierCurveTo(540,350,460,400,420,470);g.closePath();g.fill();
  g.fillStyle=RED;g.textAlign='center';g.textBaseline='middle';fit(g,'FIDELIDADE',900,560,64);g.fillText('FIDELIDADE',400,44);return T(c);})();
 for(const s of F.SIDES.slice(0,2)){const dO=F.dO(s),ht=F.top(s)+1.6,D=dO+(s.id==='N'?F.WALKN:F.WALKS);
  for(const e of [-1,1]){sbox(s,e>0?F.X0:-F.X0-.3,e>0?F.X0+.3:-F.X0,-.0,D,0,ht,PW);
   const [x,z]=F.sp2(s,e*(F.X0+.31),D/2);pl(D,ht,x+Math.sign(x)*.002,ht/2,z,x>0?Math.PI/2:-Math.PI/2,std({map:fid,roughness:.8,envMapIntensity:.3}));}
  // bloco do canto (à altura do corredor dos topos) entre a parede branca e a parede do fundo
  for(const e of [-1,1]){const zf=s.o[1]*F.EZ,zb=s.o[1]*(s.id==='N'?F.ZN:F.ZS),x0=F.X0+.3,ht2=F.top(F.SIDES[2]);
   W.push(bx(F.XW-x0,ht2,Math.abs(zb-zf),e*(x0+F.XW)/2,ht2/2,(zf+zb)/2));}}
 PAV.mesh(W,std({color:'#c9cbcd',roughness:.9,envMapIntensity:.35,emissive:'#1b1c1d'}),1);
 PAV.mesh(GR,std({color:'#5d6168',roughness:.85,envMapIntensity:.3}),1);PAV.mesh(RD,std({color:'#c8102e',roughness:.6,envMapIntensity:.35}),1);
 PAV.mesh(PW,std({color:'#efefed',roughness:.8,envMapIntensity:.35,emissive:'#262626'}),1);PAV.mesh(RL,std({color:'#c9ced6',metalness:.6,roughness:.3}),1);
 // lugares: cadeira vermelha, branca onde passam as letras; visitantes no topo direito
 const masks={};for(const s of F.SIDES)if(s.lt)s.sec.forEach((r,k)=>{let n=0;for(let a=r[0]+.25;a<=r[1]-.249;a+=.5)n++;masks[s.id+k]=(s.id==='S'?pixMask:letterMask)(s.lt[k],n,s.rows);});
 for(const q of F.seatGeo()){const s=q.sd,[x,z]=F.sp2(s,q.a,F.dd(q.i)),o=s.o,h=F.y(q.i),rot=ROT(o),wht=s.lt&&q.k>=0?masks[s.id+q.k](q.c,q.i):false;
  seats.push({s:PAV.side(s.id),i:q.i,a:q.a,k:0,u:0,v:q.i/(s.rows-1),rot,wht,cp:new V3(x+o[0]*.08,h,z+o[1]*.08),pp:new V3(x+o[0]*.1,h+.44,z+o[1]*.1),
   away:s.id==='E',pri:fr()*.6+(q.i/(s.rows-1))*.3+Math.abs(q.a/s.span)*.1+(s.id==='E'?.05:0),r1:fr(),r2:fr()});}
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.07,.4).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.46,.06).translate(0,.66,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,new THREE.MeshLambertMaterial({color:'#ffffff'}),seats.length),cR=new THREE.Color('#c41126'),cR2=new THREE.Color('#d0162c'),cW=new THREE.Color('#f1f1ef');
 seats.forEach((q,n)=>{SM.setMatrixAt(n,PAV.mat4(q.cp,q.rot));SM.setColorAt(n,q.wht?cW:fr()<.2?cR2:cR);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;PAV.NSEATS=seats.length;
 PAV.crowd(seats,true);};

// ---------- paredes: chapa cinzenta, faixa FIDELIDADE lá em cima nos lados compridos, porta iluminada ----------
PAV.shell=()=>{const XW=F.XW,ZN=F.ZN,ZS=F.ZS,CY=F.CY,WH=CY+F.AH+.6,ZW=ZN+ZS,zm=(ZS-ZN)/2;
 const back=new THREE.Mesh(new THREE.BoxGeometry(2*XW+.6,26,ZW+.6),std({color:'#1b1d22',roughness:.9,side:THREE.BackSide}));back.position.set(0,12.9,zm);SC.add(back);
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZW),std({color:'#7b7e81',roughness:.9,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(0,-.015,zm);fl.receiveShadow=true;SC.add(fl);
 PAV.sur.material=std({color:'#6a6d71',roughness:.8,envMapIntensity:.3});
 const wallTex=(Lm,band,y0)=>{const S=32,[c,g]=cnv(Math.round(Lm*S),Math.round(WH*S)),Y=y=>(WH-y)*S;
  g.fillStyle='#b8bcc0';g.fillRect(0,0,c.width,c.height);
  for(let x=0;x<c.width;x+=9){g.fillStyle='rgba(0,0,0,.10)';g.fillRect(x,0,2,c.height);g.fillStyle='rgba(255,255,255,.10)';g.fillRect(x+4,0,2,c.height);}
  g.fillStyle='#e9e9e6';g.fillRect(0,Y(y0+.2),c.width,(y0+.2)*S);
  if(band){g.fillStyle=RED;g.fillRect(0,Y(y0+1.05),c.width,.85*S);g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';g.font=`900 ${.55*S}px Archivo`;
   for(let x=3.2*S;x<c.width;x+=6.4*S)g.fillText('FIDELIDADE',x,Y(y0+.62));}
  g.fillStyle='#5b5f65';g.fillRect(0,Y(CY+.05),c.width,.35*S);return c;};
 const wm=(Lm,band,y0)=>std({map:T(wallTex(Lm,band,y0)),roughness:.9,envMapIntensity:.3,emissive:'#1c1c1c'});
 const tN=F.top(F.SIDES[0]),tS=F.top(F.SIDES[1]),tE=F.top(F.SIDES[2]);
 pl(2*XW,WH,0,WH/2,-ZN,0,wm(2*XW,1,tN));pl(2*XW,WH,0,WH/2,ZS,Math.PI,wm(2*XW,1,tS));
 pl(ZW,WH,XW,WH/2,zm,-Math.PI/2,wm(ZW,0,tE));pl(ZW,WH,-XW,WH/2,zm,Math.PI/2,wm(ZW,0,tE));
 // porta iluminada ao meio, lá em cima, no lado de lá
 pl(1.7,2.3,0,tN+1.15,-ZN+.03,0,new THREE.MeshBasicMaterial({color:'#f7f3e6'}));
 mk([bx(2.0,.12,.12,0,tN+2.36,-ZN+.07),bx(.12,2.4,.12,-.92,tN+1.2,-ZN+.07),bx(.12,2.4,.12,.92,tN+1.2,-ZN+.07)],std({color:'#d7d8d6',roughness:.6}));};

// ---------- redes brancas atrás das balizas, do chão ao teto ----------
PAV.nets=()=>{const [c,g]=cnv(64,64);g.fillStyle='#f1f1ee';g.fillRect(0,0,64,3);g.fillRect(0,0,3,64);const t=T(c,true),z0=-F.EZ,z1=F.EZ,wn=z1-z0,hn=F.CY+.4;
 for(const e of [1,-1]){const gm=new THREE.PlaneGeometry(wn,hn),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*wn/.12,uv.getY(i)*hn/.12);
  const m=new THREE.Mesh(gm,std({map:t,transparent:true,alphaTest:.01,side:THREE.DoubleSide,depthWrite:false,roughness:1,emissive:'#3a3a3a'}));m.position.set(e*20.6,hn/2,0);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  PAV.noRef.push(mk([tb(.025,[e*20.6,hn-.05,z0],[e*20.6,hn-.05,z1]),tb(.03,[e*20.6,.04,z0],[e*20.6,.04,z1])],std({color:'#e4e4e0',roughness:1})));}};

// ---------- teto em arco: treliças vermelhas, chapa cinzenta, claraboias e projetores ----------
F.arc=(z,h)=>{const zm=(F.ZS-F.ZN)/2,hz=(F.ZS+F.ZN)/2,u=(z-zm)/hz;return F.CY+h*(1-u*u);};
PAV.roof=()=>{const XW=F.XW,ZN=F.ZN,ZS=F.ZS,CY=F.CY,AH=F.AH,Bm=[],add=(p,q,t)=>Bm.push([p,q,t]),nz=22,dz=(ZN+ZS)/nz,XS=[];
 for(let x=-27;x<=27.01;x+=6.75)XS.push(x);
 for(const x of XS)for(let k=0;k<=nz;k++){const z=-ZN+k*dz,t=new V3(x,F.arc(z,AH),z),b=new V3(x,F.arc(z,AH-1.4)-.05,z);if(k>0&&k<nz)add(b,t,.07);
  if(k<nz){const z2=z+dz,t2=new V3(x,F.arc(z2,AH),z2),b2=new V3(x,F.arc(z2,AH-1.4)-.05,z2);add(t,t2,.22);add(b,b2,.18);add(k%2?b:t,k%2?t2:b2,.08);}}
 // madres e contraventamentos entre as treliças
 for(let k=0;k<=nz;k+=2){const z=-ZN+k*dz;add(new V3(-XW,F.arc(z,AH)+.12,z),new V3(XW,F.arc(z,AH)+.12,z),.1);}
 for(let j=0;j<XS.length-1;j++)for(const z of [-ZN+3*dz,ZS-3*dz]){const x0=XS[j],x1=XS[j+1];add(new V3(x0,F.arc(z,AH),z),new V3(x1,F.arc(z+dz,AH),z+dz),.07);}
 const IM=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),std({color:'#c3161e',roughness:.5,metalness:.3,envMapIntensity:.5,emissive:'#2a0406'}),Bm.length),dm=new THREE.Object3D();
 Bm.forEach(([p,q,t],k)=>{dm.position.copy(p).add(q).multiplyScalar(.5);dm.rotation.set(0,0,0);dm.lookAt(q);dm.scale.set(t,t,p.distanceTo(q));dm.updateMatrix();IM.setMatrixAt(k,dm.matrix);});
 IM.frustumCulled=false;SC.add(PAV.ceil(IM,CY-.4));PAV.noRef.push(IM);
 // chapa do teto (segue o arco) com as claraboias de dois em dois vãos
 {const [c,g]=cnv(256,256);g.fillStyle='#aeb2b7';g.fillRect(0,0,256,256);for(let y=0;y<256;y+=32){g.fillStyle='rgba(0,0,0,.18)';g.fillRect(0,y,256,7);g.fillStyle='rgba(255,255,255,.12)';g.fillRect(0,y+12,256,5);}
  const t=T(c,true);t.repeat.set(2*XW/4,(ZN+ZS)/4);const gm=new THREE.PlaneGeometry(2*XW,ZN+ZS,1,40);gm.rotateX(Math.PI/2);
  const P=gm.attributes.position;for(let i=0;i<P.count;i++){const z=P.getZ(i)+(ZS-ZN)/2;P.setZ(i,z);P.setY(i,F.arc(z,AH)+.3);}gm.computeVertexNormals();
  const ce=new THREE.Mesh(gm,std({map:t,roughness:.9,envMapIntensity:.3,side:THREE.DoubleSide,emissive:'#5c6066',emissiveMap:t}));SC.add(PAV.ceil(ce,CY-.4));PAV.noRef.push(ce);
  const SK=[];for(let j=0;j<XS.length-1;j+=2){const x=(XS[j]+XS[j+1])/2;for(let k=0;k<8;k++){const z0=-4+k,z1=z0+1;
   const g2=new THREE.PlaneGeometry(2.6,1.02);g2.rotateX(Math.PI/2);const y0=F.arc(z0,AH)+.25,y1=F.arc(z1,AH)+.25;SK.push([g2,new THREE.Matrix4().compose(new V3(x,(y0+y1)/2,z0+.5),new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.atan2(y0-y1,1),0,0)),new V3(1,1,1))]);}}
  PAV.ceil(PAV.mesh(SK,new THREE.MeshBasicMaterial({color:'#c6d0da',side:THREE.DoubleSide})),CY-.4);}
 // projetores por baixo das treliças
 const LB=[],LT=[];for(const x of XS)for(const z of [-13,-7,-1.5,4,10]){const y=F.arc(z,AH-1.4)-.35;LB.push(bx(.55,.22,.4,x+.6,y,z),bx(.55,.22,.4,x-.6,y,z));
  for(const dx of [.6,-.6]){const c=new THREE.PlaneGeometry(.46,.32);c.rotateX(Math.PI/2);LT.push([c,PAV.mat4(new V3(x+dx,y-.115,z),0)]);}}
 PAV.ceil(PAV.mesh(LB,std({color:'#2a2c30',roughness:.5,metalness:.4}),1),CY-.4);PAV.ceil(PAV.mesh(LT,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide})),CY-.4);};

// ---------- ecrãs vermelhos com os plantéis nos topos e faixas com números pendurados ----------
PAV.post.push(I=>{const XW=F.XW,CY=F.CY;
 const board=(team,crest,e)=>{const [cv,g]=cnv(300,480),tex=T(cv),sq=(team&&team.sq||[]).slice(0,5);let last='';
  const draw=()=>{const sc=($('sc')?$('sc').textContent:'2 – 2').replace(/\s/g,''),ck=$('clk')?$('clk').textContent:'38:12',key=sc+ck;if(key===last)return;last=key;
   const [a,b]=sc.split(/[–-]/);g.fillStyle='#b80d1c';g.fillRect(0,0,300,480);g.fillStyle='#d71a2b';g.fillRect(0,0,300,120);
   imgFit(g,crest,60,60,90,90);g.fillStyle='#fff';g.font='900 22px Archivo';g.textAlign='left';g.textBaseline='middle';g.fillText((team?.ini||'').slice(0,4),118,48);
   g.font='700 15px Archivo';g.fillText(PAV.short(team?.n||'').toUpperCase().slice(0,16),118,80);
   g.font='700 19px Archivo';sq.forEach((p,k)=>{g.fillStyle='#ffd56e';g.textAlign='right';g.fillText(String(p[1]||''),46,160+k*44);g.fillStyle='#fff';g.textAlign='left';g.fillText(PAV.short(p[0]).toUpperCase().slice(0,14),58,160+k*44);});
   g.fillStyle='#7d0712';g.fillRect(0,392,300,88);g.textAlign='center';g.font='900 44px Archivo';g.fillStyle='#fff';g.fillText(e<0?(a||'2'):(b||'2'),70,436);
   g.fillStyle='#ffd56e';g.font='900 34px Archivo';g.fillText(ck,196,436);tex.needsUpdate=true;};
  const G=new THREE.Group();G.position.set(e*(XW-.5),CY-3.2,-13.5);G.rotation.y=-e*Math.PI/2;SC.add(G);
  G.add(new THREE.Mesh(new THREE.BoxGeometry(3.3,5.2,.3),std({color:'#151619',roughness:.6})));
  const p=new THREE.Mesh(new THREE.PlaneGeometry(3.1,4.96),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.16;p.onBeforeRender=draw;draw();G.add(p);PAV.noRef.push(G);};
 board(PAV.club,I.fcp,-1);board(PAV.awayClub,I.scp,1);
 // faixas vermelhas com números, penduradas por cima da bancada do lado de lá
 const ban=n=>{const [c,g]=cnv(256,448);g.fillStyle=RED;g.fillRect(0,0,256,448);g.strokeStyle='#ffffff';g.lineWidth=6;g.strokeRect(10,10,236,428);
  g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';g.font='900 220px Archivo';g.fillText(String(n),128,220);imgFit(g,I.fcp,128,372,90,90);return std({map:T(c),roughness:.8,side:THREE.DoubleSide,emissive:'#300509'});};
 const z=-20,y=F.arc(z,F.AH-1.4)-1.7;
 [[7,-3.4],[2,3.4],[5,19.5]].forEach(([n,x])=>{const m=pl(1.25,2.2,x,y,z,0,ban(n));PAV.ceil(m,CY-.4);PAV.noRef.push(m);});
});
}}
