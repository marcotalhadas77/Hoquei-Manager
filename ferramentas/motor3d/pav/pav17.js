// ===================== pavilhão especial: AD Sanjoanense — Pavilhão dos Desportos, feito pelas fotos do utilizador =====================
// Fotos 162–168 (16/12/2026). Lado de lá (N): bancada da Força Negra, uma só encosta de cadeiras pretas em degraus claros, escadas amarelas,
// muro da frente com placas e corrimão de tubos cinzentos; na parede de trás a faixa «SOMOS O QUE SONHAMOS…», o «FORÇA NEGRA» gigante com a
// caveira e duas filas de placas. Lado dos bancos (S): bancada de dois pisos — em baixo 4 filas com a escadaria do meio (cadeiras vermelhas e
// o púlpito), parede branca com guarda de grades; em cima 6 filas com o vomitório branco, degraus pretos na ponta da direita, a cabine preta com
// o emblema, a galeria das cadeiras brancas, janelas com fotografias antigas e a clarabóia por baixo do telhado. Topos sem bancada: rede alta
// com faixas em três filas (AZEMAD em baixo); no da esquerda (W) o marcador vermelho, as campanhas e os emblemas; no da direita (E)
// «VISITE S. JOÃO DA MADEIRA» e a faixa da Taça de Portugal 2012/2013; nos dois a faixa de fotografias antigas «desde 1924».
// Piso de tacos claros em espinha com o hóquei a vermelho e o emblema num círculo branco; tabelas com placas pretas pequenas; telhado em arco
// de chapa castanha com treliças escuras em arco, luzes redondas e um cartaz pendurado. A câmara da televisão (Mudar de lado) fica na bancada
// da Força Negra (é de lá que foram tiradas as fotos 162 e 166–168); a Vista Alta olha para ela (fotos 163–165).
// Placas e faixas com os patrocinadores do jogo (não os das fotos); textos do clube e da cidade podem ficar.
{
const A={SD:.8,EV:10.2,CY:14.2,XE:22.4,XW:22.4,XR:21.6,ZS:25.0};
A.dO=s=>.3+s.rows*A.SD;A.dd=i=>.3+i*A.SD+A.SD/2;A.y=(s,i)=>s.b+i*s.sh;A.top=s=>A.y(s,s.rows-1);
// secções em x (de W para E); nas bancadas compridas não há rotação de eixo: N fica em z = −(fr+d), S em z = fr+d
{const N1={id:'N',o:[0,-1],fr:11.2,rows:11,b:1.3,sh:.42,span:22.2,
  sec:[[-22.2,-15.0],[-14.0,-3.0],[-2.0,9.0],[10.0,19.6],[20.6,22.2]],gaps:[[-15.0,-14.0],[-3.0,-2.0],[9.0,10.0],[19.6,20.6]]},
 // piso de baixo: escadaria do meio sem cadeiras (púlpito e cadeiras vermelhas); escadas amarelas nas duas pontas
 S1={id:'S',o:[0,1],fr:13.6,rows:4,b:.75,sh:.4,span:22.2,sec:[[-20.4,-4.6],[1.0,21.4]],gaps:[[-22.2,-20.4],[21.4,22.2]],blk:[[-4.6,1.0]]},
 // piso de cima: vomitório branco em x −4…0, escada amarela logo a seguir e outra na ponta do topo da esquerda
 S2={id:'S',o:[0,1],fr:17.4,rows:6,b:3.2,sh:.42,span:22.2,sec:[[-20.6,-4.0],[1.0,22.2]],gaps:[[-22.2,-20.6],[0,1.0]],up:1,vom:[-4.0,0]};
 A.LOW=[N1,S1,S2];}
A.ZN=A.LOW[0].fr+A.dO(A.LOW[0])+.9;A.ZB=A.LOW[2].fr+A.dO(A.LOW[2]);A.GAL=[-20.3,-5.9];A.CAB=[-5.4,1.4];A.BLK=14;
A.ZC=(A.ZS-A.ZN)/2;A.HZ=(A.ZS+A.ZN)/2;A.ry=z=>A.EV+(A.CY-A.EV)*(1-Math.pow((z-A.ZC)/A.HZ,2));
A.zOf=(s,d)=>s.o[1]*(s.fr+d);
A.seatGeo=()=>{const L=[];for(const s of A.LOW)for(let i=0;i<s.rows;i++)for(const [x0,x1] of s.sec)for(let x=x0+.25;x<=x1-.249;x+=.5)L.push({sd:s,i,x});
 for(let r=0;r<2;r++)for(let x=A.GAL[0];x<=A.GAL[1]+.001;x+=.55)L.push({gal:r,x});return L;};
A.CLUBS=PAVD.clubs.filter(c=>c.pv==='Pavilhão dos Desportos AD Sanjoanense').map(c=>c.n);if(!A.CLUBS.includes('AD Sanjoanense'))A.CLUBS.push('AD Sanjoanense');
PAV.SPECIALS=PAV.SPECIALS||{};{const n=A.seatGeo().length;for(const c of A.CLUBS)PAV.SPECIALS[c]=n;}
if(A.CLUBS.includes(PAV.club.n)){
PAV.A17=A;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=1.3;PAV.capEst=false;
{const mkS=s=>Object.assign({},PAV.SIDE0[s.id],{front:s.fr,rows:s.rows,span:s.span,aisles:s.gaps.map(g=>(g[0]+g[1])/2)});
 PAV.SIDES=[mkS(A.LOW[0]),mkS(A.LOW[1])];PAV.has=id=>PAV.SIDES.some(s=>s.id===id);PAV.side=id=>PAV.SIDES.find(s=>s.id===id);}
PAV.WD={N:A.ZN,S:A.ZS,E:A.XE,W:A.XW};PAV.RF={c:A.CY,r:0};PAV.NSEATS=PAV.SPECIALS[PAV.club.n];
let as=2417;const arr=()=>(as=(as*16807)%2147483647)/2147483647;
const RED='#c8161d',LRED='#c00a12',WHT='#efefec',BLK='#141517';
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
const tb=(r,a,b,seg)=>{const P=new V3(...a),Q=new V3(...b),g=new THREE.CylinderGeometry(r,r,P.distanceTo(Q),seg||6);
 return [g,new THREE.Matrix4().compose(P.clone().add(Q).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),Q.clone().sub(P).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const ROT=o=>Math.atan2(o[0],o[1]);
const imgFit=(g,im,cx,cy,mw,mh)=>{if(!im)return;const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height;if(!w||!h)return;const k=Math.min(mw/w,mh/h);g.drawImage(im,cx-w*k/2,cy-h*k/2,w*k,h*k);};
// caixa de uma bancada comprida entre x0 e x1, de d0 a d1 (a contar da frente), de y0 a y1
const lb=(s,x0,x1,d0,d1,y0,y1,L)=>{const z0=A.zOf(s,d0),z1=A.zOf(s,d1);L.push(bx(x1-x0,y1-y0,Math.abs(z1-z0),(x0+x1)/2,(y0+y1)/2,(z0+z1)/2));};
// imagens: o emblema do clube e o AZEMAD (branco com fundo transparente; pinta-se da cor da faixa)
const LI={};const li=(k,src)=>{if(!LI[k]){const i=new Image();i.src=src||'';LI[k]=i;}return LI[k];};
const when=(im,fn,re)=>{if(!im)return;if(im.complete&&im.naturalWidth)fn();else im.addEventListener('load',()=>{fn();if(re)re();});};
const tint=(im,col)=>{const w=im.naturalWidth||im.width,h=im.naturalHeight||im.height,[c,g]=cnv(w,h);g.drawImage(im,0,0);g.globalCompositeOperation='source-in';g.fillStyle=col;g.fillRect(0,0,w,h);return c;};
const SPN=()=>{const L=(PAV.sp||[]).map(s=>s.nm);return L.length?L:['AZEMAD'];};
const SP=i=>{const L=SPN();return String(L[((i%L.length)+L.length)%L.length]).toUpperCase();};
const txt=(g,t,cx,cy,mw,mh,col,wt,st)=>{g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';fit(g,t,wt||900,mw,mh,st||'');g.fillText(t,cx,cy);};
const BG=[['#ffffff','#1d4a9e'],['#ffffff',RED],['#1d2a5c','#ffffff'],['#f2c919','#1b1d21'],['#ffffff','#1f8a3a'],['#141517','#ffffff'],['#e9eef5','#1d4a9e'],['#ffffff','#2b2f36'],[RED,'#ffffff']];
const plate=(g,x,y,w,h,t,c)=>{g.fillStyle=c[0];g.fillRect(x,y,w,h);g.strokeStyle='rgba(0,0,0,.18)';g.lineWidth=2;g.strokeRect(x+1,y+1,w-2,h-2);txt(g,t,x+w/2,y+h*.53,w*.86,h*.56,c[1]);};
// fotografia antiga (sépia, figuras em silhueta) e faixa larga de fotografias com o emblema e «desde 1924» (fotos 162, 166–168)
const photo=(g,x,y,w,h,seed)=>{let s=seed;const r=()=>(s=(s*16807)%2147483647)/2147483647;
 const gr=g.createLinearGradient(x,y,x,y+h);gr.addColorStop(0,'#d3cbb9');gr.addColorStop(1,'#6c6355');g.fillStyle=gr;g.fillRect(x,y,w,h);
 const n=5+Math.floor(r()*9);for(let k=0;k<n;k++){const fh=h*(.35+r()*.5),fw=fh*.3,fx=x+fw/2+r()*(w-fw),fy=y+h-fh*(.92+r()*.12);
  g.fillStyle=`rgba(${30+r()*40|0},${28+r()*34|0},${24+r()*28|0},.86)`;g.fillRect(fx-fw/2,fy+fh*.2,fw,fh*.8);g.beginPath();g.arc(fx,fy+fh*.1,fw*.4,0,7);g.fill();}
 for(let k=0;k<w*h/70;k++){g.fillStyle=`rgba(${r()<.5?'255,255,255':'0,0,0'},${.05+r()*.07})`;g.fillRect(x+r()*w,y+r()*h,2,2);}
 g.strokeStyle='#0c0c0c';g.lineWidth=3;g.strokeRect(x,y,w,h);};
const band=(g,x0,x1,y0,y1,crest,re)=>{const w=x1-x0,h=y1-y0,m=h*.06,cw=h*.92,cx=x0+w*.6;g.fillStyle='#111111';g.fillRect(x0,y0,w,h);let sd=17;
 for(const [a,b] of [[x0+m,cx-cw/2-m],[cx+cw/2+m,x1-m]]){const n=Math.max(1,Math.round((b-a)/(h*1.35))),pw=(b-a-(n-1)*m)/n;for(let k=0;k<n;k++)photo(g,a+k*(pw+m),y0+m,pw,h-2*m,sd+=97);}
 g.fillStyle='#1b1b1b';g.fillRect(cx-cw/2,y0+m,cw,h-2*m);when(crest,()=>imgFit(g,crest,cx,y0+h*.42,cw*.62,h*.6),re);
 g.fillStyle='#ecebe6';g.textAlign='center';g.textBaseline='middle';g.font=`italic 700 ${Math.round(h*.11)}px Georgia`;g.fillText('desde 1924',cx,y1-m-h*.1);};
// caveira de pirata dentro de um anel dourado (emblema da Força Negra)
const skull=(g,cx,cy,r)=>{g.save();g.translate(cx,cy);g.fillStyle='#c9a24a';g.beginPath();g.arc(0,0,r,0,7);g.fill();g.fillStyle='#121214';g.beginPath();g.arc(0,0,r*.86,0,7);g.fill();
 g.strokeStyle='#ece6d8';g.lineCap='round';g.lineWidth=r*.11;g.beginPath();g.moveTo(-r*.56,r*.18);g.lineTo(r*.56,r*.62);g.moveTo(r*.56,r*.18);g.lineTo(-r*.56,r*.62);g.stroke();
 g.fillStyle='#ece6d8';for(const [x,y] of [[-.56,.18],[.56,.62],[.56,.18],[-.56,.62]]){g.beginPath();g.arc(x*r,y*r,r*.08,0,7);g.fill();}
 g.beginPath();g.arc(0,-r*.06,r*.38,0,7);g.fill();g.fillRect(-r*.22,r*.16,r*.44,r*.2);
 g.fillStyle='#121214';for(const s of [-1,1]){g.beginPath();g.arc(s*r*.15,-r*.06,r*.1,0,7);g.fill();}g.beginPath();g.moveTo(0,r*.04);g.lineTo(-r*.05,r*.13);g.lineTo(r*.05,r*.13);g.fill();
 for(let k=-2;k<=2;k++)g.fillRect(k*r*.08-r*.015,r*.2,r*.03,r*.14);
 g.fillStyle='#0b0b0c';g.beginPath();g.moveTo(-r*.6,-r*.36);g.quadraticCurveTo(0,-r*.95,r*.6,-r*.36);g.quadraticCurveTo(0,-r*.5,-r*.6,-r*.36);g.fill();
 g.strokeStyle='#c9a24a';g.lineWidth=r*.04;g.stroke();g.restore();};
// faixa «FORÇA NEGRA»: letras brancas gastas, caveira ao meio (fotos 163 e 165)
const fnBan=(g,x0,x1,yT,yB)=>{const w=x1-x0,h=yB-yT,cy=yT+h*.54;g.fillStyle='#0e0e10';g.fillRect(x0,yT,w,h);
 g.save();g.textBaseline='middle';g.textAlign='center';g.lineJoin='round';
 for(const [t,cx] of [['FORÇA',x0+w*.235],['NEGRA',x0+w*.775]]){fit(g,t,900,w*.4,h*.7);g.lineWidth=h*.06;g.strokeStyle='#4a4740';g.strokeText(t,cx,cy);g.fillStyle='#f1eee6';g.fillText(t,cx,cy);}
 g.restore();for(let k=0;k<w*h/80;k++){g.fillStyle=`rgba(14,14,16,${.25+arr()*.4})`;g.fillRect(x0+arr()*w,yT+arr()*h,1+arr()*4,1+arr()*3);}
 skull(g,x0+w*.505,cy,h*.36);};

// ---------- piso: tacos claros em espinha, hóquei a vermelho, emblema num círculo branco, publicidade em placas brancas ----------
const herr=(W,H,bw,n,pick)=>{const [c,g]=cnv(W,H),im=g.createImageData(W,H),d=im.data,s2=Math.SQRT1_2/bw;
 const hs=(a,b)=>{let h=(Math.imul(a,374761393)+Math.imul(b,668265263))|0;h=Math.imul(h^(h>>>13),1274126177);return ((h^(h>>>16))>>>0)/4294967296;};
 for(let py=0,o=0;py<H;py++)for(let px=0;px<W;px++,o+=4){const [C,v]=pick(px,py);
  const x=(px+py)*s2,y=(py-px)*s2,r=Math.floor(y),k=Math.floor((x-r+n)/(2*n)),xx=x-k*n,yy=y+k*n,rr=r+k*n;let j,e,o2=1;
  if(xx>=rr){j=hs(k,rr);const fv=yy-rr,fu=xx-rr;e=Math.min(fv,1-fv,fu,n-fu);}
  else{const t=Math.floor(xx);o2=.95;j=hs(k+911,t);const fu=xx-t,fv=yy-t-1;e=Math.min(fu,1-fu,fv,n-fv);}
  const f=o2*(1+(j-.5)*v+(hs(px,py)-.5)*.04)*(e*bw<.75?.82:1);
  d[o]=Math.min(255,C[0]*f);d[o+1]=Math.min(255,C[1]*f);d[o+2]=Math.min(255,C[2]*f);d[o+3]=255;}
 g.putImageData(im,0,0);return [c,g];};
floorTex=function(I){const S=100,X=x=>(x+20)*S,Y=z=>(z+10)*S;
 // tacos claros, uns mais pálidos e outros cor de mel (fotos 166–168)
 const [c,g]=herr(4000,2000,8,5,()=>[[208,166,104],.3]);
 for(let k=0;k<30;k++){const x=arr()*4000,y=arr()*2000,r=200+arr()*420,gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(255,255,255,${.03+arr()*.05})`);gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r);}
 const ln=(col,w,P)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();};
 const ar=(col,w,x,z,r,a0,a1)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();};
 // publicidade no chão: placas brancas, lidas do lado da câmara alta (fotos 163 e 165)
 {const az=I.aze?tint(I.aze,'#1f5a3c'):null,fl=(t,x,z,w,h,col)=>{g.fillStyle='rgba(250,250,247,.95)';g.fillRect(X(x-w/2),Y(z-h/2),w*S,h*S);g.strokeStyle='rgba(0,0,0,.10)';g.lineWidth=3;g.strokeRect(X(x-w/2),Y(z-h/2),w*S,h*S);
   if(t==='aze'){if(az)imgFit(g,az,X(x),Y(z),(w-.5)*S,h*.62*S);return;}t=String(t).toUpperCase();g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';fit(g,t,900,(w-.45)*S,h*.58*S);g.fillText(t,X(x),Y(z)+h*.03*S);};
  fl(SP(0),-8.2,-8.35,3.6,.8,'#1f2a44');fl(SP(1),-3.6,-8.35,3.4,.8,RED);fl(SP(2),3.6,-8.35,3.4,.8,'#1d4a9e');fl(SP(3),8.2,-8.35,3.6,.8,'#2b2f36');
  fl(SP(4),-8.2,8.35,3.6,.8,'#2b2f36');fl('aze',-3.6,8.35,3.4,.8);fl(SP(1),3.6,8.35,3.4,.8,RED);fl(SP(0),8.2,8.35,3.6,.8,'#1f2a44');
  for(const s of [1,-1])for(const z of [-7.0,7.0])fl('aze',s*14.6,z,3.0,.75);}
 // círculo branco com o emblema e o círculo central vermelho
 g.fillStyle='#f8f8f5';g.beginPath();g.arc(X(0),Y(0),2.85*S,0,7);g.fill();PAV.cfit(g,I.fcp,X(0),Y(0),PAV.CR*S,4.1*S);
 // hóquei a vermelho: linha do meio, círculo central, linhas de golo, áreas, área do guarda-redes e marcas (fotos 166–168)
 ln(LRED,10,[[0,-10],[0,-3]]);ln(LRED,10,[[0,3],[0,10]]);ar(LRED,10,0,0,3,0,7);
 for(const s of [1,-1]){const gx=s*(20-2.7);ln(LRED,10,[[gx,-10],[gx,10]]);g.strokeStyle=LRED;g.lineWidth=10;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  {const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar(LRED,10,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}
  g.fillStyle=LRED;for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 return c;};

// ---------- tabelas brancas cobertas de placas pequenas, quase todas pretas (fotos 165–168) ----------
adsTex=function(I){const [c,g]=cnv(4096,256);g.fillStyle='#f4f4f2';g.fillRect(0,0,4096,256);
 const az=I.aze?tint(I.aze,'#ffffff'):null,P=['s','s','aze','s','crest','s','s','hm','s','roll','s','club','s','s'];let x=0,i=0;
 while(x<4096){const a=P[i%P.length],w=a==='crest'?190:a==='club'?560:a==='aze'?420:300+((i*37)%5)*36,wh=a==='s'&&i%5===2;
  g.save();g.beginPath();g.rect(x,0,w,256);g.clip();g.fillStyle=wh?'#fafaf8':'#141517';g.fillRect(x+4,16,w-8,224);g.textAlign='center';g.textBaseline='middle';
  if(a==='s'){const t=SP(i);g.fillStyle=wh?'#16181c':(i%3?'#ffffff':'#f2c919');fit(g,t,900,w-60,74);g.fillText(t,x+w/2,130);}
  if(a==='aze'&&az)imgFit(g,az,x+w/2,128,w-90,96);
  if(a==='crest')imgFit(g,I.fcp,x+w/2,128,150,170);
  if(a==='hm'){g.fillStyle='#e0b24a';fit(g,'HOQUEI MANAGER',900,w-50,56);g.fillText('HOQUEI MANAGER',x+w/2,130);}
  if(a==='roll'){g.fillStyle=RED;fit(g,'ROLL LINE',900,w-70,74,'italic');g.fillText('ROLL LINE',x+w/2,130);}
  if(a==='club'){g.fillStyle='#ffffff';fit(g,'AD SANJOANENSE',900,w-60,70);g.fillText('AD SANJOANENSE',x+w/2,130);}
  g.restore();x+=w;i++;}
 return c;};

// ---------- bancadas: Força Negra (N) e os dois pisos do lado dos bancos (S) ----------
buildStands=function(ad,I){const W=[],BK=[],YS=[],ST=[],FW=[],BL=[],RL=[],seats=[];const [N1,S1,S2]=A.LOW;
 for(const s of A.LOW){const dO=A.dO(s);
  for(let i=0;i<s.rows;i++){const d=A.dd(i),h=A.y(s,i);
   // degraus: no piso de cima a ponta da direita tem os degraus pintados de preto (fotos 162 e 166)
   for(const [x0,x1] of s.sec){if(s.up&&x0<A.BLK&&x1>A.BLK){lb(s,x0,A.BLK,d-A.SD/2,d+A.SD/2,0,h,W);lb(s,A.BLK,x1,d-A.SD/2,d+A.SD/2,0,h,BK);}
    else lb(s,x0,x1,d-A.SD/2,d+A.SD/2,0,h,s.up&&x0>=A.BLK?BK:W);}
   // escadas amarelas (meio degrau)
   for(const [x0,x1] of s.gaps){lb(s,x0,x1,d,d+A.SD/2,0,h,YS);lb(s,x0,x1,d-A.SD/2,d,0,h-s.sh/2,YS);}
   for(const [x0,x1] of (s.blk||[])){lb(s,x0,x1,d,d+A.SD/2,0,h,ST);lb(s,x0,x1,d-A.SD/2,d,0,h-s.sh/2,ST);}
   // vomitório: paredes brancas dos dois lados, a subir com as filas
   if(s.vom){lb(s,s.vom[0],s.vom[0]+.2,d-A.SD/2,d+A.SD/2,0,h+.95,FW);lb(s,s.vom[1]-.2,s.vom[1],d-A.SD/2,d+A.SD/2,0,h+.95,FW);}}
  if(s.vom)lb(s,s.vom[0]+.2,s.vom[1]-.2,.3,dO,0,s.b,ST);}
 // frentes: muro da Força Negra (placas), muro baixo do piso de baixo, parede branca do piso de cima
 lb(N1,-22.2,22.2,0,.3,0,N1.b,FW);lb(S1,-22.2,22.2,0,.3,0,1.0,FW);lb(S2,-22.2,22.2,0,.3,0,S2.b+.1,FW);
 // corredores atrás da última fila
 lb(N1,-22.2,22.2,A.dO(N1),A.ZN-N1.fr,0,A.top(N1),W);lb(S1,-22.2,22.2,A.dO(S1),S2.fr-S1.fr,0,A.top(S1),W);
 // atrás do piso de cima: banda preta, galeria (cadeiras brancas a oeste da cabine) e a cabine preta com o emblema
 lb(S2,-22.2,22.2,A.dO(S2),A.dO(S2)+.3,0,6.3,BL);
 {const z0=A.ZB+.3,z1=A.ZS;W.push(bx(44.4,5.5,z1-z0,0,2.75,(z0+z1)/2));W.push(bx(A.CAB[0]+22.2,.35,z1-23.8,(A.CAB[0]-22.2)/2,5.675,(23.8+z1)/2));
  BL.push(bx(A.CAB[1]-A.CAB[0],7.8,A.ZS-A.ZB,(A.CAB[0]+A.CAB[1])/2,3.9,(A.ZB+A.ZS)/2));}
 // pontas das bancadas encostadas às paredes dos topos
 for(const sx of [1,-1]){FW.push(bx(.2,A.top(N1)+.8,A.ZN-N1.fr,sx*22.3,(A.top(N1)+.8)/2,-(A.ZN+N1.fr)/2));FW.push(bx(.2,6.3,A.ZS-S1.fr,sx*22.3,3.15,(A.ZS+S1.fr)/2));}
 // corrimão de tubos cinzentos à frente da Força Negra; guarda de grades no piso de cima; tubos da galeria e do vomitório
 {const z=-(N1.fr+.15),yb=N1.b;for(const y of [yb+.35,yb+.7,yb+1.05])RL.push(tb(.03,[-22.2,y,z],[22.2,y,z]));for(let x=-22.2;x<=22.21;x+=2.22)RL.push(tb(.035,[x,yb,z],[x,yb+1.05,z]));}
 {const z=S2.fr+.15,yb=S2.b+.1;RL.push(tb(.035,[-22.2,yb+1.0,z],[22.2,yb+1.0,z]),tb(.025,[-22.2,yb+.06,z],[22.2,yb+.06,z]));for(let x=-22.2;x<=22.21;x+=1.48)RL.push(tb(.03,[x,yb,z],[x,yb+1.0,z]));}
 {const z=A.ZB+.15;for(const y of [6.55,6.9])RL.push(tb(.028,[-22.2,y,z],[22.2,y,z]));for(let x=-22.2;x<=22.21;x+=1.85)RL.push(tb(.03,[x,6.3,z],[x,6.9,z]));}
 for(const x of [S2.vom[0]+.1,S2.vom[1]-.1])RL.push(tb(.03,[x,S2.b+1.05,A.zOf(S2,.3)],[x,A.top(S2)+.95,A.zOf(S2,A.dO(S2)-.1)]));
 PAV.mesh(W,std({color:'#d4d6d7',roughness:.88,envMapIntensity:.3,emissive:'#1e1e1e'}),1);PAV.mesh(BK,std({color:'#1d1e21',roughness:.8,envMapIntensity:.3}),1);
 PAV.mesh(YS,std({color:'#e2bd1c',roughness:.7,envMapIntensity:.3,emissive:'#2a2304'}),1);PAV.mesh(ST,std({color:'#b8bbbd',roughness:.85,envMapIntensity:.3,emissive:'#1c1c1c'}),1);
 PAV.mesh(FW,std({color:WHT,roughness:.8,envMapIntensity:.35,emissive:'#262626'}),1);PAV.mesh(BL,std({color:BLK,roughness:.7,envMapIntensity:.3}),1);
 PAV.mesh(RL,std({color:'#9a9fa5',metalness:.6,roughness:.4,envMapIntensity:.6}),1);
 // caixotes do lixo azuis no fundo das escadas da Força Negra (fotos 162, 166 e 168)
 {const B=[];for(const x of [-14.5,9.5]){B.push([new THREE.CylinderGeometry(.24,.22,.62,14),PAV.mat4(new V3(x,N1.b+.31,-(N1.fr+.9)),0)]);}PAV.mesh(B,std({color:'#1f5fa8',roughness:.45}),1);}
 // escadaria do meio do piso de baixo: púlpito branco com o nome do clube e duas cadeiras vermelhas (foto 162)
 {const h1=A.y(S1,1),z1=A.zOf(S1,A.dd(1)),h2=A.y(S1,2),z2=A.zOf(S1,A.dd(2));
  PAV.mesh([bx(.95,1.1,.55,-3.3,h1+.55,z1)],std({color:'#f2f2ef',roughness:.7,emissive:'#262626'}),1);
  const [c,g]=cnv(256,96);g.fillStyle='#16181b';g.fillRect(0,0,256,96);txt(g,'SANJOANENSE',128,50,230,44,'#ffffff');pl(.9,.34,-3.3,h1+.88,z1-.28,Math.PI,new THREE.MeshBasicMaterial({map:T(c)}));
  const ch=mergeG([[new THREE.BoxGeometry(.46,.08,.42).translate(0,.44,0),0],[new THREE.BoxGeometry(.46,.42,.07).translate(0,.68,.2),0],[new THREE.BoxGeometry(.08,.4,.08).translate(0,.2,0),0]]);
  for(const x of [-1.5,-.9]){const m=new THREE.Mesh(ch,std({color:'#b3141b',roughness:.4}));m.position.set(x,h2,z2);SC.add(m);}}
 // lugares: cadeiras pretas em concha (N e S), cadeiras brancas de plástico na galeria; visitantes na ponta oeste do piso de cima
 for(const q of A.seatGeo()){
  if(q.gal!=null){const z=q.gal?24.25:23.35,y=q.gal?5.85:5.5;seats.push({s:PAV.side('S'),i:q.gal,a:-q.x,k:0,u:0,v:1,rot:0,wht:1,cp:new V3(q.x,y,z+.08),pp:new V3(q.x,y+.44,z+.1),
    away:q.x<-14,pri:arr()*.6+.55,r1:arr(),r2:arr()});continue;}
  const s=q.sd,o=s.o,h=A.y(s,q.i),z=A.zOf(s,A.dd(q.i)),v=s.rows>1?q.i/(s.rows-1):0;
  seats.push({s:PAV.side(s.id),i:q.i,a:s.id==='N'?q.x:-q.x,k:0,u:0,v,rot:ROT(o),cp:new V3(q.x,h,z+o[1]*.08),pp:new V3(q.x,h+.44,z+o[1]*.1),
   away:!!(s.up&&q.x<-14),pri:arr()*.6+v*.3+(s.up?.12:0)+Math.abs(q.x)/22*.1,r1:arr(),r2:arr()});}
 const seatG=mergeG([[new THREE.BoxGeometry(.44,.08,.42).translate(0,.42,0),0],[new THREE.BoxGeometry(.44,.3,.06).translate(0,.6,.19),0],[new THREE.BoxGeometry(.08,.38,.08).translate(0,.2,0),0]]);
 const SM=new THREE.InstancedMesh(seatG,std({color:'#ffffff',roughness:.45,metalness:0,envMapIntensity:.3}),seats.length),c1=new THREE.Color('#26282c'),c2=new THREE.Color('#34373c'),cw=new THREE.Color('#e7e7e3');
 seats.forEach((q,n)=>{SM.setMatrixAt(n,PAV.mat4(q.cp,q.rot));SM.setColorAt(n,q.wht?cw:arr()<.35?c2:c1);});
 SM.frustumCulled=false;SC.add(SM);PAV.noRef.push(SM);PAV.seats=seats;PAV.SM=SM;PAV.NSEATS=seats.length;
 PAV.crowd(seats,true);};

// ---------- paredes: Força Negra (N), janelas e clarabóia (S), topos com fotografias, campanhas, marcador e «VISITE S. JOÃO DA MADEIRA» ----------
PAV.shell=()=>{const XW=A.XW,XE=A.XE,ZN=A.ZN,ZS=A.ZS,CY=A.CY,EV=A.EV,ZW=ZN+ZS,XL=XW+XE,zm=(ZS-ZN)/2,xm=(XE-XW)/2,ppm=40,[N1,S1,S2]=A.LOW;
 const back=new THREE.Mesh(new THREE.BoxGeometry(XL+.6,30,ZW+.6),std({color:'#d6d4cd',roughness:.9,side:THREE.BackSide}));back.position.set(xm,14.9,zm);SC.add(back);
 {const fl=new THREE.Mesh(new THREE.PlaneGeometry(XL,ZW),std({color:'#bdbfbf',roughness:.85,envMapIntensity:.3}));fl.rotation.x=-Math.PI/2;fl.position.set(xm,-.015,zm);fl.receiveShadow=true;SC.add(fl);}
 PAV.sur.material=std({color:'#c5c7c7',roughness:.75,envMapIntensity:.3});
 const crest=li('crest',IMG.fcp);
 // parede de betão gasto (manchas e escorridos), com o desenho por cima
 const wall=(L,H,base,draw)=>{const [c,g]=cnv(Math.round(L*ppm),Math.round(H*ppm)),Y=y=>(H-y)*ppm;g.fillStyle=base;g.fillRect(0,0,c.width,c.height);
  for(let k=0;k<L*H*1.1;k++){const x=arr()*c.width,y=arr()*c.height,r=(.3+arr()*1.6)*ppm,a=.03+arr()*.06,gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(92,88,80,${a})`);gr.addColorStop(1,'rgba(92,88,80,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r);}
  for(let k=0;k<L*.8;k++){g.fillStyle=`rgba(84,80,72,${.04+arr()*.05})`;g.fillRect(arr()*c.width,arr()*c.height*.7,1+arr()*3,(.5+arr()*2.5)*ppm);}
  const t=T(c);draw(g,c.width,Y,()=>{t.needsUpdate=true;});return std({map:t,roughness:.9,envMapIntensity:.3,emissive:'#262626'});};
 const shade=(g,w,Y,y0,y1,a)=>{const sg=g.createLinearGradient(0,Y(y1),0,Y(y0));sg.addColorStop(0,`rgba(38,36,34,${a})`);sg.addColorStop(1,'rgba(38,36,34,0)');g.fillStyle=sg;g.fillRect(0,Y(y1),w,(y1-y0)*ppm);};
 // lado de lá (N), por trás da Força Negra (fotos 163–165)
 pl(XL,EV,xm,EV/2,-ZN,0,wall(XL,EV,'#e2e0da',(g,w,Y,re)=>{const P=x=>(x+XW)*ppm;shade(g,w,Y,9.75,EV,.85);
  fnBan(g,P(-22.2),P(-8.3),Y(9.55),Y(6.15));
  {const x0=P(-8.0),x1=P(-6.2),y0=Y(9.6),y1=Y(7.1),hh=y1-y0;g.fillStyle='#fbfbf9';g.fillRect(x0,y0,x1-x0,hh);
   txt(g,'OBRIGADO',(x0+x1)/2,y0+hh*.11,(x1-x0)*.86,hh*.1,'#1b1d21');txt(g,'GUERREIROS',(x0+x1)/2,y0+hh*.22,(x1-x0)*.86,hh*.1,'#1b1d21');
   when(crest,()=>imgFit(g,crest,(x0+x1)/2,y0+hh*.62,(x1-x0)*.78,hh*.56),re);}
  {const x0=P(-6.0),x1=P(17.6),y0=Y(7.7),y1=Y(6.86),hh=y1-y0;g.fillStyle='#111214';g.fillRect(x0,y0,x1-x0,hh);
   txt(g,'SOMOS O QUE SONHAMOS. POR ISSO SEREMOS TANTO MAIORES QUANTO FOR O QUE PROJECTAMOS',(x0+x1)/2,(y0+y1)/2+1,(x1-x0)-hh*3.2,hh*.5,'#f1f1ee',800);
   for(const cx of [x0+hh*.8,x1-hh*.8])when(crest,()=>imgFit(g,crest,cx,(y0+y1)/2,hh*.88,hh*.88),re);}
  let k=0;for(const [ya,yb] of [[7.85,8.7],[8.8,9.65]]){let x=P(-5.8);const xe=P(22.1);while(x<xe-30){const wd=Math.min(xe-x,(2.4+((k*7)%4)*.4)*ppm);plate(g,x+3,Y(yb),wd-6,(yb-ya)*ppm,SP(k+3),BG[(k*5+(ya>7?3:0))%BG.length]);x+=wd;k++;}}}));
 // lado dos bancos (S): parede do fundo da galeria, janelas antigas com fotografias (fotos 162 e 166)
 pl(XL,EV,xm,EV/2,ZS,Math.PI,wall(XL,EV,'#e6e4df',(g,w,Y)=>{const P=x=>(XE-x)*ppm;
  g.fillStyle='#c9c7c1';g.fillRect(0,Y(8.62),w,.32*ppm);let sd=31;
  for(let x=21.9;x>-21.9;x-=3.1){const a=x,b=x-2.9;g.fillStyle='#2a2c2f';g.fillRect(P(a),Y(8.3),(a-b)*ppm,1.75*ppm);
   const pw=((a-b)-.3)/3;for(let k=0;k<3;k++){const px=P(a-.15-k*pw);if(arr()<.72)photo(g,px+3,Y(8.15),pw*ppm-6,1.45*ppm,sd+=53);
    else{const gg=g.createLinearGradient(0,Y(8.15),0,Y(6.7));gg.addColorStop(0,'#8d939a');gg.addColorStop(1,'#3d4247');g.fillStyle=gg;g.fillRect(px+3,Y(8.15),pw*ppm-6,1.45*ppm);}}}
  shade(g,w,Y,6.3,6.6,.25);}));
 // clarabóia: faixa de vidro com muita luz, entre a viga e o telhado (fotos 162 e 166)
 {const H=EV-8.62,[c,g]=cnv(Math.round(XL*30),Math.round(H*60));const gg=g.createLinearGradient(0,0,0,c.height);gg.addColorStop(0,'#fffaf0');gg.addColorStop(.6,'#fbf0da');gg.addColorStop(1,'#efdcb6');g.fillStyle=gg;g.fillRect(0,0,c.width,c.height);
  g.fillStyle='rgba(120,110,95,.55)';for(let x=0;x<c.width;x+=1.25*30)g.fillRect(x,0,3,c.height);g.fillRect(0,c.height*.48,c.width,3);
  pl(XL,H,xm,8.62+H/2,ZS-.02,Math.PI,new THREE.MeshBasicMaterial({map:T(c)}));}
 // topo da direita (E): «VISITE S. JOÃO DA MADEIRA», fotografias «desde 1924», faixa da Taça de Portugal 2012/2013 (foto 168)
 pl(ZW,CY,XE,CY/2,zm,-Math.PI/2,wall(ZW,CY,'#dddbd4',(g,w,Y,re)=>{const P=z=>(z+ZN)*ppm;
  band(g,P(-10.4),P(11.6),Y(11.0),Y(7.55),crest,re);
  {const x0=P(-11.0),x1=P(11.4),y0=Y(7.3),y1=Y(5.25),hh=y1-y0,ww=x1-x0;g.fillStyle='#f7f7f4';g.fillRect(x0,y0,ww,hh);g.strokeStyle='rgba(0,0,0,.2)';g.lineWidth=2;g.strokeRect(x0,y0,ww,hh);
   const tile=(tx,lab,kind)=>{const tw=hh*1.05,ty=y0+hh*.1,th=hh*.8;const gg=g.createLinearGradient(tx,ty,tx,ty+th);gg.addColorStop(0,'#3a2d24');gg.addColorStop(1,'#15110e');g.fillStyle=gg;g.fillRect(tx,ty,tw,th);
    g.fillStyle=kind===0?'#7a4b2a':kind===1?'#2b2b2f':'#8a6a3a';g.beginPath();
    if(kind===0){g.moveTo(tx+tw*.15,ty+th*.75);g.lineTo(tx+tw*.55,ty+th*.72);g.quadraticCurveTo(tx+tw*.9,ty+th*.66,tx+tw*.88,ty+th*.82);g.lineTo(tx+tw*.15,ty+th*.84);}
    else if(kind===1){g.ellipse(tx+tw*.5,ty+th*.72,tw*.36,th*.07,0,0,7);g.rect(tx+tw*.32,ty+th*.42,tw*.36,th*.3);}
    else{g.arc(tx+tw*.5,ty+th*.55,tw*.28,0,7);}
    g.fill();g.fillStyle='#ffffff';g.textAlign='left';g.textBaseline='top';fit(g,lab,700,tw*.8,th*.1);g.fillText(lab,tx+tw*.08,ty+th*.06);};
   tile(x0+hh*.12,'Museu da Chapelaria',1);tile(x0+hh*1.27,'Museu do Calçado',0);tile(x1-hh*2.32,'Turismo Industrial',2);tile(x1-hh*1.17,'Turismo Industrial',2);
   const cx=(x0+hh*2.4+x1-hh*2.4)/2;g.fillStyle='#3a3d42';g.textAlign='right';g.textBaseline='middle';g.font=`500 ${Math.round(hh*.3)}px Archivo`;g.fillText('VISITE',cx-ww*.13,y0+hh*.46);
   g.textAlign='left';g.font=`800 ${Math.round(hh*.3)}px Archivo`;g.fillText('S. JOÃO DA MADEIRA',cx-ww*.11,y0+hh*.46);}
  {const x0=P(11.8),x1=P(13.4),y0=Y(9.6),y1=Y(5.3),hh=y1-y0,ww=x1-x0;g.fillStyle='#121214';g.fillRect(x0,y0,ww,hh);
   const L=[['HÓQUEI PATINS',.05,.045],['AD SANJOANENSE',.1,.05],['VENCEDORAS',.16,.05],['TAÇA DE PORTUGAL',.22,.05],['2012/2013',.28,.045]];
   for(const [t,yy,sz] of L)txt(g,t,(x0+x1)/2,y0+hh*yy,ww*.84,hh*sz,'#ecebe6',800);photo(g,x0+ww*.08,y0+hh*.34,ww*.84,hh*.56,903);txt(g,'PARABÉNS',(x0+x1)/2,y0+hh*.95,ww*.7,hh*.04,'#ecebe6',800);}}));
 // topo da esquerda (W): emblemas, campanhas, marcador (3D) e fotografias «desde 1924» (fotos 162, 166 e 167)
 pl(ZW,CY,-XW,CY/2,zm,Math.PI/2,wall(ZW,CY,'#dddbd4',(g,w,Y,re)=>{const P=z=>(ZS-z)*ppm;
  band(g,P(12.0),P(-10.0),Y(11.0),Y(7.45),crest,re);
  {const x0=P(13.2),x1=P(9.4),y0=Y(6.95),y1=Y(5.15),hh=y1-y0,ww=x1-x0;g.fillStyle='#16181b';g.fillRect(x0,y0,ww,hh);
   for(let k=0;k<3;k++)when(crest,()=>imgFit(g,crest,x0+ww*(.2+k*.3),y0+hh*.42,ww*.26,hh*.66),re);txt(g,'DESDE 1924 A FORMAR CAMPEÕES',(x0+x1)/2,y0+hh*.88,ww*.84,hh*.1,'#e8e8e4',700);}
  const camp=(z0,z1,l1,l2,l3,c1)=>{const x0=P(z0),x1=P(z1),y0=Y(6.95),y1=Y(5.15),hh=y1-y0,ww=x1-x0;g.fillStyle='#18191c';g.fillRect(x0,y0,ww,hh);
   const sx=x0+ww*.2;const gg=g.createLinearGradient(sx,y0+hh*.2,sx,y1);gg.addColorStop(0,'#6b6e73');gg.addColorStop(1,'#2f3135');g.fillStyle=gg;
   g.beginPath();g.arc(sx,y0+hh*.38,hh*.15,0,7);g.fill();g.beginPath();g.ellipse(sx,y1,hh*.32,hh*.42,0,Math.PI,0);g.fill();
   txt(g,l1,x0+ww*.66,y0+hh*.22,ww*.58,hh*.17,c1);txt(g,l2,x0+ww*.66,y0+hh*.45,ww*.58,hh*.22,'#ffffff');txt(g,l3,x0+ww*.66,y0+hh*.78,ww*.58,hh*.11,RED,800);};
  camp(9.2,3.2,'NÃO REPROVE','APOIE','RESPEITE O SEU FILHO',RED);camp(-.8,-7.2,'NÃO SEJA','TREINADOR DE BANCADA','RESPEITE O SEU FILHO','#ffffff');
  {const x0=P(-7.5),x1=P(-10.6),y0=Y(7.7),y1=Y(5.15),hh=y1-y0,ww=x1-x0;g.fillStyle='#16181b';g.fillRect(x0,y0,ww,hh);when(crest,()=>imgFit(g,crest,(x0+x1)/2,y0+hh*.42,ww*.7,hh*.62),re);
   txt(g,'AD SANJOANENSE',(x0+x1)/2,y0+hh*.86,ww*.84,hh*.1,'#e8e8e4',800);}}));
 // muro da Força Negra coberto de placas, em duas filas (fotos 164 e 165)
 {const R=90,L=44.4,H=N1.b,[c,g]=cnv(Math.round(L*R),Math.round(H*R));g.fillStyle='#f4f4f2';g.fillRect(0,0,c.width,c.height);let k=0;
  for(const [y0,y1] of [[.04,.62],[.68,1.26]]){let x=0;while(x<c.width-20){const wd=Math.min(c.width-x,(1.9+((k*11)%5)*.35)*R);plate(g,x+3,(H-y1)*R,wd-6,(y1-y0)*R,SP(k+1),BG[(k*7+(y0>.5?4:0))%BG.length]);x+=wd;k++;}}
  pl(L,H,0,H/2,-N1.fr+.012,0,std({map:T(c),roughness:.8,emissive:'#2a2a2a'}));
  // faixa da claque pendurada no corrimão, na ponta da esquerda (fotos 165 e 167)
  const [fc,fg]=cnv(560,116);fnBan(fg,0,560,0,116);pl(6.8,1.4,-17.0,1.65,-N1.fr+.05,0,std({map:T(fc),roughness:.85,emissive:'#202020',side:THREE.DoubleSide}));}
 // muro baixo do piso de baixo do lado dos bancos, com placas (foto 166)
 {const R=90,L=44.4,H=1.0,[c,g]=cnv(Math.round(L*R),Math.round(H*R));g.fillStyle='#f4f4f2';g.fillRect(0,0,c.width,c.height);let x=0,k=0;
  while(x<c.width-20){const wd=Math.min(c.width-x,(2.2+((k*5)%4)*.4)*R),b=k%3===1?['#fafaf8','#16181c']:['#16181b',k%2?'#ffffff':'#f2c919'];plate(g,x+3,.06*R,wd-6,.84*R,SP(k+2),b);x+=wd;k++;}
  pl(L,H,0,H/2,S1.fr-.012,Math.PI,std({map:T(c),roughness:.8,emissive:'#2a2a2a'}));}
 // guarda de grades verticais à frente do piso de cima (fotos 162 e 166)
 {const [c,g]=cnv(16,64);g.clearRect(0,0,16,64);g.fillStyle='#b4b8bd';g.fillRect(6,0,4,64);const t=T(c,true);t.repeat.set(44.4/.12,1);
  const m=pl(44.4,.98,0,S2.b+.1+.5,S2.fr+.15,Math.PI,std({map:t,transparent:true,alphaTest:.5,side:THREE.DoubleSide,metalness:.5,roughness:.4}));PAV.noRef.push(m);}
 // cabine preta por cima do vomitório: emblema e porta escura (foto 162)
 {const cx=(A.CAB[0]+A.CAB[1])/2,[c,g]=cnv(256,256);g.clearRect(0,0,256,256);when(crest,()=>imgFit(g,crest,128,128,236,236),()=>{m.material.map.needsUpdate=true;});
  const m=pl(1.15,1.15,cx,6.75,A.ZB-.012,Math.PI,new THREE.MeshBasicMaterial({map:T(c),transparent:true}));
  pl(3.4,2.15,(S2.vom[0]+S2.vom[1])/2,S2.b+1.08,A.ZB-.012,Math.PI,new THREE.MeshBasicMaterial({color:'#08090a'}));}
 // marcador vermelho por cima da rede do topo da esquerda, com o tempo e o resultado (foto 167)
 {const [cv,g]=cnv(512,288),tex=T(cv);let last='';
  const draw=()=>{const sc=($('sc')?$('sc').textContent:'2 – 2').replace(/\s/g,''),ck=$('clk')?$('clk').textContent:'17:03',key=sc+ck;if(key===last)return;last=key;const [a,b]=sc.split(/[–-]/);
   g.fillStyle='#c9161c';g.fillRect(0,0,512,288);g.fillStyle='#0b0b0d';g.fillRect(64,20,384,172);g.fillStyle='#3a0d0d';for(let k=0;k<6;k++){g.fillRect(78,34+k*25,18,14);g.fillRect(416,34+k*25,18,14);}
   g.textAlign='center';g.textBaseline='middle';g.fillStyle='#ff2a14';g.font='900 96px Archivo';g.fillText(ck,256,92);
   g.fillStyle='#ffb21a';g.font='800 42px Archivo';g.fillText(PAV.home.ini+'  '+(a||'2')+' - '+(b||'2')+'  '+PAV.away.ini,256,162);
   g.fillStyle='#ffffff';fit(g,SP(4),900,420,60);g.fillText(SP(4),256,240);tex.needsUpdate=true;};
  const n0=SC.children.length,Gs=new THREE.Group();Gs.position.set(-XW+.13,5.95,1.2);Gs.rotation.y=Math.PI/2;SC.add(Gs);
  Gs.add(new THREE.Mesh(new THREE.BoxGeometry(3.3,1.86,.2),std({color:'#b9141a',roughness:.5})));
  const p=new THREE.Mesh(new THREE.PlaneGeometry(3.24,1.82),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.105;p.onBeforeRender=draw;draw();Gs.add(p);PAV.noRef.push(...SC.children.slice(n0));}};

// ---------- redes altas dos topos com as faixas em três filas (fotos 162, 166–168) ----------
PAV.nets=()=>{const z0=-A.LOW[0].fr,z1=A.LOW[1].fr,L=z1-z0,zc=(z0+z1)/2,H=4.9,aze=li('aze',IMG.aze);
 const [mc,mg]=cnv(64,64);mg.clearRect(0,0,64,64);mg.strokeStyle='#a9adb1';mg.lineWidth=4;mg.beginPath();mg.moveTo(0,32);mg.lineTo(32,0);mg.lineTo(64,32);mg.lineTo(32,64);mg.closePath();mg.stroke();const mt=T(mc,true);
 // faixas de uma rede: e = 1 (E, a tela começa no lado de lá) ou −1 (W, começa no lado dos bancos)
 const netBan=e=>{const R=60,[c,g]=cnv(Math.round(L*R),Math.round(H*R)),Y=y=>(H-y)*R,tw=c.width/3,t=T(c);g.clearRect(0,0,c.width,c.height);
  const ban=(k,y0,y1,st,name)=>{const x0=k*tw+4,w=tw-8,yT=Y(y1)+3,h=(y1-y0)*R-6;
   const C={azeD:['#1f4a33'],azeL:['rgba(226,240,232,.93)'],del:['#ffffff','#2b2f36'],fil:['#1d2a5c','#ffffff'],oli:['#141517','#ffffff'],dio:['#2b2d31','#ffffff'],
    vD:['#141517','#ffffff'],vW:['#f7f7f5','#141517'],tra:['#ffffff','#1d4a9e'],sod:['#141517','#ffffff'],per:['#14463f','#a8ded4']}[st];
   g.fillStyle=C[0];g.fillRect(x0,yT,w,h);g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=2;g.strokeRect(x0+2,yT+2,w-4,h-4);
   if(st==='azeD'||st==='azeL'){when(aze,()=>{imgFit(g,tint(aze,st==='azeD'?'#ffffff':'#1f4a33'),x0+w/2,yT+h/2,w*.7,h*.56);t.needsUpdate=true;});return;}
   let tx=x0+w/2,mw=w*.84;
   if(st==='del'||st==='tra'||st==='sod'){const r=h*.3,cx=x0+w*.13;g.fillStyle=st==='tra'?'#1d4a9e':RED;g.beginPath();g.arc(cx,yT+h/2,r,0,7);g.fill();
    g.fillStyle='#ffffff';g.textAlign='center';g.textBaseline='middle';g.font=`900 ${Math.round(r*1.3)}px Archivo`;g.fillText(name[0],cx,yT+h/2+1);tx=x0+w*.57;mw=w*.68;}
   txt(g,name,tx,yT+h*.5,mw,h*(st==='vD'||st==='vW'?.62:.5),C[1]);
   if(st==='vD'||st==='vW'||st==='fil'){g.fillStyle=C[1];g.globalAlpha=.75;g.fillRect(x0+w*.3,yT+h*.84,w*.4,2);g.globalAlpha=1;}};
  const B=[.95,2.35,3.75,4.65];
  if(e>0){ban(0,B[2],B[3],'tra',SP(1));ban(2,B[2],B[3],'sod',SP(2));for(let k=0;k<3;k++)ban(k,B[1],B[2],k===1?'vW':'vD',SP(0));ban(0,B[0],B[1],'azeL');ban(1,B[0],B[1],'per',SP(3));ban(2,B[0],B[1],'azeL');}
  else{ban(0,B[2],B[3],'oli',SP(2));ban(2,B[2],B[3],'dio',SP(3));ban(0,B[1],B[2],'del',SP(1));ban(1,B[1],B[2],'fil',SP(0));ban(2,B[1],B[2],'del',SP(1));ban(0,B[0],B[1],'azeD');ban(1,B[0],B[1],'azeL');ban(2,B[0],B[1],'azeD');}
  return t;};
 for(const e of [1,-1]){const x=e*A.XR,gm=new THREE.PlaneGeometry(L,H),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*L/.09,uv.getY(i)*H/.09);
  const m=new THREE.Mesh(gm,std({map:mt,transparent:true,alphaTest:.2,side:THREE.DoubleSide,depthWrite:false,roughness:.6,metalness:.4}));m.position.set(x,H/2,zc);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  const P=[];for(let k=0;k<=8;k++){const z=z0+L*k/8;P.push(tb(.04,[x,0,z],[x,H,z]));}P.push(tb(.035,[x,H,z0],[x,H,z1]),tb(.03,[x,.03,z0],[x,.03,z1]),tb(.025,[x,2.35,z0],[x,2.35,z1]));
  PAV.noRef.push(mk(P,std({color:'#8f949a',metalness:.6,roughness:.4})));
  const bm=new THREE.Mesh(new THREE.PlaneGeometry(L,H),std({map:netBan(e),transparent:true,alphaTest:.5,roughness:.75,emissive:'#202020'}));bm.position.set(x-e*.05,H/2,zc);bm.rotation.y=-e*Math.PI/2;SC.add(bm);PAV.noRef.push(bm);}};

// ---------- telhado em arco de chapa castanha clara, treliças escuras em arco, luzes redondas e um cartaz pendurado (fotos 162 e 166) ----------
PAV.roof=()=>{const XW=A.XW,XE=A.XE,ZN=A.ZN,ZS=A.ZS,XL=XW+XE,ry=A.ry,vy=A.EV-.4,NZ=48;
 {const [c,g]=cnv(256,256);g.fillStyle='#a99173';g.fillRect(0,0,256,256);for(let x=0;x<256;x+=16){g.fillStyle='rgba(255,240,215,.13)';g.fillRect(x,0,4,256);g.fillStyle='rgba(60,40,20,.2)';g.fillRect(x+9,0,3,256);}
  g.fillStyle='rgba(70,50,30,.25)';g.fillRect(0,0,256,3);const t=T(c,true);t.repeat.set(XL/2.2,(ZN+ZS)/6);
  const P=[],U=[],I2=[];for(let k=0;k<=NZ;k++){const z=-ZN+(ZN+ZS)*k/NZ,y=ry(z);P.push(-XW,y,z,XE,y,z);U.push(0,k/NZ,1,k/NZ);if(k<NZ){const a=2*k;I2.push(a,a+1,a+3,a,a+3,a+2);}}
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(P,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));geo.setIndex(I2);geo.computeVertexNormals();
  const m=new THREE.Mesh(geo,std({map:t,roughness:.85,side:THREE.DoubleSide,emissive:'#2a241c'}));SC.add(PAV.ceil(m,vy));PAV.noRef.push(m);}
 // treliças em arco (banzo de cima, banzo de baixo, diagonais) de lado a lado; madres ao comprido
 const TR=[],xs=[];for(let x=-XW+2.2;x<=XE-2.1;x+=4.5)xs.push(x);const zz=[];for(let z=-ZN;z<ZS-.01;z+=1.5)zz.push(z);zz.push(ZS);
 for(const x of xs)for(let i=0;i<zz.length-1;i++){const a=zz[i],b=zz[i+1];
  TR.push(tb(.06,[x,ry(a)-.12,a],[x,ry(b)-.12,b]),tb(.06,[x,ry(a)-1.25,a],[x,ry(b)-1.25,b]),tb(.03,[x,ry(a)-.12,a],[x,ry(a)-1.25,a]));
  TR.push(i%2?tb(.03,[x,ry(a)-.12,a],[x,ry(b)-1.25,b]):tb(.03,[x,ry(a)-1.25,a],[x,ry(b)-.12,b]));}
 for(let i=0;i<zz.length;i+=2){const z=zz[i];TR.push(tb(.045,[-XW,ry(z)-.1,z],[XE,ry(z)-.1,z]));}
 for(const z of [-ZN+4.5,A.ZC,ZS-4.5])for(let i=0;i<xs.length-1;i++)TR.push(tb(.03,[xs[i],ry(z)-1.25,z],[xs[i+1],ry(z)-1.25,z]));
 PAV.ceil(PAV.mesh(TR,std({color:'#2b2622',roughness:.55,metalness:.4,envMapIntensity:.5}),1),vy);
 // luzes redondas penduradas por baixo das treliças
 const LD=[],LG=[];for(let i=0;i<xs.length-1;i++){const x=(xs[i]+xs[i+1])/2;for(const z of [-16,-10.5,-5,.5,6,11.5,17]){const y=ry(z)-1.55;
  LD.push([new THREE.CylinderGeometry(.26,.3,.1,16),PAV.mat4(new V3(x,y,z),0)],tb(.012,[x,y+.05,z],[x,ry(z)-.12,z],4));const g=new THREE.CircleGeometry(.25,16);g.rotateX(Math.PI/2);LG.push([g,PAV.mat4(new V3(x,y-.052,z),0)]);}}
 PAV.ceil(PAV.mesh(LD,std({color:'#2a2c30',roughness:.4,metalness:.5}),1),vy);PAV.ceil(PAV.mesh(LG,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide}),1),vy);
 // cartaz pendurado ao meio, com um patrocinador do jogo (lê-se dos dois lados)
 {const [c,g]=cnv(320,224);g.fillStyle='#f1e8c6';g.fillRect(0,0,320,224);g.strokeStyle='#8a7a4a';g.lineWidth=6;g.strokeRect(3,3,314,218);
  txt(g,SP(5),160,96,280,64,'#1d2a5c');g.fillStyle='#4a4f56';g.font='600 22px Archivo';g.textAlign='center';g.fillText('PATROCINADOR OFICIAL',160,160);
  const z=3.6,x=-1.2,y=ry(z)-2.7,m=new THREE.Mesh(new THREE.BoxGeometry(2.2,1.54,.05),std({map:T(c),roughness:.8,emissive:'#303030'}));m.position.set(x,y,z);SC.add(PAV.ceil(m,vy));
  PAV.ceil(PAV.mesh([tb(.01,[x-.9,y+.77,z],[x-.9,ry(z)-1.25,z],4),tb(.01,[x+.9,y+.77,z],[x+.9,ry(z)-1.25,z],4)],std({color:'#333'}),1),vy);}};

// piso de tacos claro: menos espelhado, para as linhas vermelhas não desbotarem
PAV.post.push(()=>{for(const m of SC.children)if(m.isMesh&&m.geometry&&m.geometry.parameters&&m.geometry.parameters.width===40&&m.geometry.parameters.height===20&&m.material&&m.material.map){m.material.opacity=.97;m.material.roughness=.66;m.material.envMapIntensity=.1;m.material.needsUpdate=true;}});
}}
