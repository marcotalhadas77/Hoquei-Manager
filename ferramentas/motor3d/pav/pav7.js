// ===================== pavilhão especial: UD Vilafranquense (feito pelas fotos do utilizador) =====================
// Lado de lá: bancada corrida a todo o comprimento, encostada às paredes dos topos (degraus brancos com a faixa vermelha onde se senta, sem cadeiras; túnel ao centro com
// a placa AZEMAD; escadas pintadas de amarelo dos lados do túnel, ao meio e nas pontas, com corrimãos vermelhos; patamar com porta no topo esquerdo), por cima a faixa de janelas com caixilhos verdes e pilares.
// Lado de cá (o das câmaras): galeria com portas no rés-do-chão, varanda com grade vermelha e faixas, janelões em cima.
// Topos brancos com duas filas de janelas, canos, tabela de basquetebol no poste laranja, marcador pequeno, quadro preto e faixas.
// Redes escuras atrás das balizas, do chão ao teto. Teto de treliças verdes (malha espacial) com projetores e campânulas.
// Piso de tacos em espinha com as linhas de várias modalidades; vedação vermelha com rede em vez das tabelas com publicidade.
// Só para este clube; os outros ficam com o pavilhão do tipo. A galeria esconde-se quando a câmara está nela ou atrás dela.
PAV.SPECIALS={Vilafranquense:844};
if(PAV.club.n==='Vilafranquense'){
const V={X:24.2,ZN:22.8,ZS:17.6,CY:9.8,F:12.3,ROWS:10,SPAN:23,SE:24.18,TW:1.25,SW:2.45,CW:.6,TR:5,GF:14.8,BF:14.3,BH:3.4,CUT:14,BAY:4.84};
PAV.V=V;PAV.TYPE='V';PAV.TYPES.V='Pavilhão especial (fotos)';PAV.BASE=.42;
{const N=Object.assign({},PAV.SIDE0.N,{front:V.F,rows:V.ROWS,span:V.SPAN,aisles:[]});
 PAV.SIDES=[N];PAV.has=id=>id==='N';PAV.side=id=>id==='N'?N:undefined;}
PAV.WD={N:V.ZN,S:V.ZS,E:V.X,W:V.X};PAV.RF={c:V.CY,r:0};PAV.NSEATS=PAV.count(PAV.SIDES);PAV.capEst=false;
let vs=977;const vr=()=>(vs=(vs*16807)%2147483647)/2147483647;
const bx=(w,h,d,x,y,z,ry)=>[new THREE.BoxGeometry(w,h,d),PAV.mat4(new V3(x,y,z),ry||0)];
// tubo de a até b (pontos [x,y,z])
const tb=(r,a,b)=>{const A=new V3(...a),B=new V3(...b),g=new THREE.CylinderGeometry(r,r,A.distanceTo(B),8);
 return [g,new THREE.Matrix4().compose(A.clone().add(B).multiplyScalar(.5),new THREE.Quaternion().setFromUnitVectors(new V3(0,1,0),B.clone().sub(A).normalize()),new V3(1,1,1))];};
const mk=(parts,mat,par)=>{const m=new THREE.Mesh(PAV.merge(parts),mat);m.matrixAutoUpdate=false;(par||SC).add(m);return m;};
const pl=(w,h,x,y,z,ry,mat,par)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=ry;(par||SC).add(m);return m;};
const conc=()=>std({color:'#e6e3db',roughness:.9,envMapIntensity:.35,emissive:'#2a2925'});
const REDM=()=>std({color:'#c8161d',roughness:.45,metalness:.25,envMapIntensity:.5});

// ---------- tacos em espinha (como no piso real): as filas de «V» alternam de 4 em 4 madeira clara e escura (riscas em ziguezague ao comprido);
// a direção do taco muda um pouco o tom; per = repetição sem costura ----------
V.herr=(W,H,bw,n,lt,dk,per,mb)=>{mb=mb||4;const [c,g]=cnv(W,H),im=g.createImageData(W,H),d=im.data,s2=Math.SQRT1_2/bw,P=per||[1<<20,1<<20];
 const hs=(a,b)=>{let h=(Math.imul(a,374761393)+Math.imul(b,668265263))|0;h=Math.imul(h^(h>>>13),1274126177);return ((h^(h>>>16))>>>0)/4294967296;};
 const m=(v,p)=>((v%p)+p)%p;
 for(let py=0,o=0;py<H;py++)for(let px=0;px<W;px++,o+=4){
  const x=(px+py)*s2,y=(py-px)*s2,r=Math.floor(y),k=Math.floor((x-r+n)/(2*n)),xx=x-k*n,yy=y+k*n,rr=r+k*n;let C,j,e;
  let o2=1;if(xx>=rr){C=Math.floor(rr/mb)&1?dk:lt;j=hs(m(k,P[0]),m(rr,P[1]));const fv=yy-rr,fu=xx-rr;e=Math.min(fv,1-fv,fu,n-fu);}
  else{const t=Math.floor(xx);C=Math.floor(t/mb)&1?dk:lt;o2=.92;j=hs(m(k,P[0])+911,m(t,P[1]));const fu=xx-t,fv=yy-t-1;e=Math.min(fu,1-fu,fv,n-fv);}
  const f=o2*(1+(j-.5)*.16+(hs(px,py)-.5)*.05)*(e*bw<.75?.7:1);
  d[o]=C[0]*f;d[o+1]=C[1]*f;d[o+2]=C[2]*f;d[o+3]=255;}
 g.putImageData(im,0,0);return [c,g];};
// piso da pista: espinha clara, linhas do hóquei e de outras modalidades (basquetebol, voleibol), sem áreas azuis nem emblemas
floorTex=function(I){const S=100,[c,g]=V.herr(4000,2000,6.5,4,[216,168,116],[176,122,78]);
 const X=x=>(x+20)*S,Y=z=>(z+10)*S;
 // zonas gastas e mais claras (sol que entra pelos janelões)
 for(let k=0;k<26;k++){const x=vr()*4000,y=vr()*2000,r=150+vr()*420,gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(255,236,205,${.05+vr()*.07})`);gr.addColorStop(1,'rgba(255,236,205,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r);}
 const ln=(col,w,P)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();P.forEach(([x,z],i)=>i?g.lineTo(X(x),Y(z)):g.moveTo(X(x),Y(z)));g.stroke();};
 const ar=(col,w,x,z,r,a0,a1)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.arc(X(x),Y(z),r*S,a0,a1);g.stroke();};
 // voleibol (azul-claro)
 ln('#64b4e2',5,[[-9,-4.5],[9,-4.5],[9,4.5],[-9,4.5],[-9,-4.5]]);for(const x of [-3,3])ln('#64b4e2',5,[[x,-4.5],[x,4.5]]);
 // basquetebol: limites amarelos, garrafões e linhas de 3 pontos a preto
 ln('#e3be22',5,[[-14,-7.5],[14,-7.5],[14,7.5],[-14,7.5],[-14,-7.5]]);ln('#e3be22',5,[[0,-7.5],[0,7.5]]);
 ar('#1b1b1b',5,0,0,1.8,0,7);
 for(const s of [-1,1]){const bxk=s*(14-1.575),zc=6.6,dx=Math.sqrt(6.75*6.75-zc*zc),a=Math.asin(zc/6.75);
  ln('#1b1b1b',5,[[s*14,-2.45],[s*8.2,-2.45],[s*8.2,2.45],[s*14,2.45]]);ar('#1b1b1b',5,s*8.2,0,1.8,0,7);
  ln('#1b1b1b',5,[[s*14,-zc],[bxk-s*dx,-zc]]);ln('#1b1b1b',5,[[s*14,zc],[bxk-s*dx,zc]]);
  s>0?ar('#1b1b1b',5,bxk,0,6.75,Math.PI-a,Math.PI+a):ar('#1b1b1b',5,bxk,0,6.75,-a,a);}
 // hóquei (por cima): linhas vermelhas, áreas brancas, marcas de penálti e de livre direto
 g.strokeStyle='#c4202a';g.fillStyle='#c4202a';g.lineWidth=8;
 ln('#c4202a',8,[[0,-10],[0,10]]);ar('#c4202a',8,0,0,3,0,7);
 for(const s of [-1,1]){const gx=s*(20-2.7);ln('#c4202a',8,[[gx,-10],[gx,10]]);
  g.strokeStyle='#f4f4f4';g.lineWidth=9;g.strokeRect(s>0?X(gx-5.4):X(gx),Y(-4.5),5.4*S,9*S);
  {const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);ar('#c4202a',8,gx-s*gc,0,gr,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);}
  g.fillStyle='#f4f4f4';for(const d of [5.4,7.4]){g.beginPath();g.arc(X(gx-s*d),Y(0),9,0,7);g.fill();}}
 g.fillStyle='#c4202a';g.beginPath();g.arc(X(0),Y(0),10,0,7);g.fill();
 return c;};
// chão à volta da pista: a mesma espinha, mais escura e gasta (repete-se sem costura de 5,88 em 5,88 m)
V.surTex=()=>{const [c]=V.herr(1024,1024,11.3137,4,[124,85,55],[98,66,42],[16,64],4);const t=T(c,true);t.repeat.set(2*V.X/5.883,(V.ZN+V.ZS)/5.883);return t;};

// ---------- vedação vermelha à volta da pista: rodapé de madeira, rede, corrimão e prumos ----------
PAV.fence=(ad,I)=>{const r=1,RD=[],WD=[],MP=[],seg=[],P=(a,b)=>seg.push([a,b]);
 P([-19,-10.04],[19,-10.04]);P([-19,10.04],[19,10.04]);P([20.04,-9],[20.04,9]);P([-20.04,-9],[-20.04,9]);
 for(const sx of [-1,1])for(const sz of [-1,1])for(let k=0;k<6;k++){const p=a=>[sx*(20-r+Math.sin(a)*(r+.04)),sz*(10-r+Math.cos(a)*(r+.04))];P(p(k/6*Math.PI/2),p((k+1)/6*Math.PI/2));}
 for(const [[x1,z1],[x2,z2]] of seg){const L=Math.hypot(x2-x1,z2-z1),ry=-Math.atan2(z2-z1,x2-x1),cx=(x1+x2)/2,cz=(z1+z2)/2;
  WD.push(bx(L+.012,.22,.05,cx,.11,cz,ry));
  const g=new THREE.PlaneGeometry(L,.74),uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*L/.07,uv.getY(i)*.74/.07);MP.push([g,PAV.mat4(new V3(cx,.59,cz),ry)]);
  RD.push(tb(.03,[x1,1,z1],[x2,1,z2]),tb(.018,[x1,.23,z1],[x2,.23,z2]));
  const np=Math.max(1,Math.round(L/2));for(let k=0;k<np;k++){const t=k/np;RD.push(tb(.024,[x1+(x2-x1)*t,0,z1+(z2-z1)*t],[x1+(x2-x1)*t,1,z1+(z2-z1)*t]));}}
 mk(RD,REDM());mk(WD,std({color:'#6e4a2d',roughness:.8}));
 const [c,g]=cnv(64,64);g.fillStyle='#e2e4e6';g.fillRect(0,0,64,5);g.fillRect(0,0,5,64);const t=T(c,true);
 const m=mk(MP,std({map:t,transparent:true,alphaTest:.02,side:THREE.DoubleSide,depthWrite:false,roughness:.55,metalness:.3}));m.renderOrder=1;
 // placas «SAÍDA» e «PORTA» na vedação do lado da bancada (viradas para a pista)
 for(const [x,txt] of [[-6.2,'SAÍDA'],[11.6,'PORTA']]){const [pc,pg]=cnv(256,96);pg.fillStyle='#f2f2ee';pg.fillRect(0,0,256,96);pg.strokeStyle='#202020';pg.lineWidth=5;pg.strokeRect(5,5,246,86);
  pg.fillStyle='#1d1d1d';pg.textAlign='center';pg.textBaseline='middle';fit(pg,txt,900,210,62);pg.fillText(txt,128,52);
  pl(.62,.23,x,.72,-10.0,0,std({map:T(pc),roughness:.7}));}};

// ---------- bancada corrida (lado de lá), pela foto de frente: túnel ao centro com a placa AZEMAD, escadas pintadas de amarelo
// (uma de cada lado do túnel até ao patamar por cima dele e uma ao meio daí para cima; nas pontas, a toda a altura) ----------
buildStands=function(ad,I){const s=PAV.SIDES[0],SD=PAV.STEP_D,R=s.rot,W=[],RB=[],YW=[],YL=[],RL=[],TB=[],TI=[],seats=[],yR=i=>PAV.yRow(i,s),dR=i=>PAV.dRow(s,i),at=(a,d,y)=>PAV.at(s,a,d,y);
 const TW=V.TW,SW=V.SW,CW=V.CW,TR=V.TR,wS=V.SE-V.SPAN;
 // degraus brancos com a faixa vermelha, de x0 a x1
 const step=(x0,x1,i)=>{const h=yR(i),d=dR(i),w=x1-x0,a=(x0+x1)/2;W.push([new THREE.BoxGeometry(w,h,SD),PAV.mat4(at(a,d,h/2),R)]);
  RB.push([new THREE.BoxGeometry(w,.03,.4),PAV.mat4(at(a,d-SD/2+.2,h+.015),R)],[new THREE.BoxGeometry(w,.13,.03),PAV.mat4(at(a,d-SD/2-.014,h-.065),R)]);};
 // escada amarela: dois degraus por fila, canto de cada degrau mais escuro
 const stair=(x0,x1,i)=>{const h=yR(i),d=dR(i),w=x1-x0,a=(x0+x1)/2;
  YW.push([new THREE.BoxGeometry(w,h,SD/2),PAV.mat4(at(a,d+SD/4,h/2),R)],[new THREE.BoxGeometry(w,h-.21,SD/2),PAV.mat4(at(a,d-SD/4,(h-.21)/2),R)]);
  YL.push([new THREE.BoxGeometry(w,.02,.05),PAV.mat4(at(a,d+.025,h+.01),R)],[new THREE.BoxGeometry(w,.02,.05),PAV.mat4(at(a,d-SD/2+.025,h-.2),R)]);};
 for(let i=0;i<s.rows;i++){const cut=i<=TR?SW:CW;step(-V.SPAN,-cut,i);step(cut,V.SPAN,i);stair(-V.SE,-V.SPAN,i);stair(V.SPAN,V.SE,i);
  if(i<=TR){stair(-SW,-TW,i);stair(TW,SW,i);}else stair(-CW,CW,i);}
 // túnel: paredes e laje (cinzento-claro), por dentro escuro, placa AZEMAD por cima da entrada, grade vermelha no patamar
 const d0=dR(0)-SD/2,dT=dR(TR)+SD/2,HT=yR(TR),dm=(d0+dT)/2,dl=dT-d0,HD=2.2,IW=2*TW-.6;
 TB.push([new THREE.BoxGeometry(.3,HT,dl),PAV.mat4(at(-TW+.15,dm,HT/2),R)],[new THREE.BoxGeometry(.3,HT,dl),PAV.mat4(at(TW-.15,dm,HT/2),R)],
  [new THREE.BoxGeometry(IW,HT-HD,dl),PAV.mat4(at(0,dm,HD+(HT-HD)/2),R)]);
 for(const sx of [-1,1])TI.push([new THREE.PlaneGeometry(dl,HD),PAV.mat4(at(sx*(IW/2-.005),dm,HD/2),R+sx*Math.PI/2)]);
 TI.push([new THREE.PlaneGeometry(IW,dl).rotateX(Math.PI/2),PAV.mat4(at(0,dm,HD-.005),R)]);
 {const bk=new THREE.Mesh(new THREE.PlaneGeometry(IW,HD),new THREE.MeshBasicMaterial({color:'#121418'}));bk.position.copy(at(0,d0+2.6,HD/2));bk.rotation.y=R+Math.PI;SC.add(bk);PAV.noRef.push(bk);}
 {const [c,g]=cnv(768,208);g.fillStyle='#f6f6f3';g.fillRect(0,0,768,208);g.strokeStyle='#c9ccd0';g.lineWidth=6;g.strokeRect(3,3,762,202);
  const im=I.aze,sc=Math.min(560/im.width,98/im.height);g.filter='invert(1)';g.drawImage(im,384-im.width*sc/2,24,im.width*sc,im.height*sc);g.filter='none';
  g.fillStyle='#24418f';g.textAlign='center';g.textBaseline='middle';fit(g,'UNIÃO DESPORTIVA VILAFRANQUENSE',700,620,30);g.fillText('UNIÃO DESPORTIVA VILAFRANQUENSE',384,166);
  const sg=new THREE.Mesh(new THREE.PlaneGeometry(2.36,.64),std({map:T(c),roughness:.6}));sg.position.copy(at(0,d0-.025,HD+.4));sg.rotation.y=R+Math.PI;SC.add(sg);}
 RL.push(tb(.026,at(-TW,d0+.06,HT+1).toArray(),at(TW,d0+.06,HT+1).toArray()),tb(.018,at(-TW,d0+.06,HT+.5).toArray(),at(TW,d0+.06,HT+.5).toArray()));
 for(const a of [-TW+.05,0,TW-.05])RL.push(tb(.022,at(a,d0+.06,HT).toArray(),at(a,d0+.06,HT+1).toArray()));
 // corrimãos vermelhos: escadas das pontas (dos dois lados) e escadas do túnel (do lado das bancadas)
 const d1=dR(s.rows-1)+SD/2,y1=yR(s.rows-1),rail=(a,da,ya,db,yb,step)=>{RL.push(tb(.028,at(a,da,ya+.95).toArray(),at(a,db,yb+.95).toArray()));
  for(let i=0;i<s.rows;i+=step){const d=dR(i);if(d<da||d>db)continue;const p=at(a,d,yR(i));RL.push(tb(.022,p.toArray(),[p.x,ya+.95+(d-da)/(db-da)*(yb-ya),p.z]));}};
 for(const sx of [-1,1]){rail(sx*(V.SPAN+.06),d0,0,d1,y1,2);rail(sx*(V.SE-.06),d0,0,d1,y1,2);rail(sx*(SW-.06),d0,0,dT,HT,2);}
 // corredor lá em cima, encostado à parede, com grade à frente das janelas
 W.push(bx(2*V.X,y1,V.ZN-d1,0,y1/2,-(d1+V.ZN)/2));
 RL.push(tb(.024,[-V.X,y1+1,-V.ZN+.2],[V.X,y1+1,-V.ZN+.2]),tb(.016,[-V.X,y1+.5,-V.ZN+.2],[V.X,y1+.5,-V.ZN+.2]));
 for(let x=-V.X+.3;x<V.X;x+=2.42)RL.push(tb(.02,[x,y1,-V.ZN+.2],[x,y1+1,-V.ZN+.2]));
 // topo esquerdo: patamar ao nível de cima do túnel com porta na parede e grade vermelha (como na foto)
 {const zc=-dR(TR),wl=V.SE-V.SPAN+.04,xm=-(V.SPAN+wl/2-.02);YW.push(bx(wl,HT,1.8,xm,HT/2,zc));
  YL.push(bx(wl,.02,.05,xm,HT+.01,zc+.875));
  RL.push(tb(.026,[-V.X,HT+1,zc+.86],[-V.SPAN,HT+1,zc+.86]),tb(.018,[-V.X,HT+.5,zc+.86],[-V.SPAN,HT+.5,zc+.86]));
  for(const x of [-V.X+.05,xm,-V.SPAN+.05])RL.push(tb(.022,[x,HT,zc+.86],[x,HT+1,zc+.86]));
  RL.push(bx(.07,.1,1.28,-V.X+.04,HT+2.2,zc),bx(.07,2.2,.09,-V.X+.04,HT+1.1,zc-.6),bx(.07,2.2,.09,-V.X+.04,HT+1.1,zc+.6));
  pl(1.12,2.12,-V.X+.03,HT+1.06,zc,Math.PI/2,new THREE.MeshBasicMaterial({color:'#1a1d21'}));}
 // lugares: sentados na faixa vermelha, com os pés no degrau de baixo (sem lugares nas escadas nem por cima do túnel)
 for(let i=0;i<s.rows;i++){let k=0;const cut=(i<=TR?SW:CW)+.22;for(let a=-V.SPAN+.25;a<=V.SPAN-.24;a+=.5){if(Math.abs(a)<cut)continue;
  seats.push({s,i,a,k:k++,pp:at(a+(vr()-.5)*.09,dR(i)-.21,yR(i)+.03),away:a>V.SPAN*.55,u:0,v:0,pri:vr()*.6+(i/(s.rows-1))*.3+Math.abs(a/V.SPAN)*.1,r1:vr(),r2:vr()});}}
 PAV.mesh(W,conc(),1);PAV.mesh(RB,std({color:'#c3171d',roughness:.6,envMapIntensity:.4}),1);PAV.mesh(YW,std({color:'#f1c31c',roughness:.65,envMapIntensity:.4,emissive:'#2a2000'}),1);
 PAV.mesh(YL,std({color:'#c99a0a',roughness:.6}),1);PAV.mesh(RL,REDM(),1);PAV.mesh(TB,std({color:'#cfd1ce',roughness:.85,envMapIntensity:.35,emissive:'#1e1f1d'}),1);
 PAV.mesh(TI,new THREE.MeshLambertMaterial({color:'#3b3f45'}),1);PAV.NSEATS=seats.length;
 PAV.seats=seats;PAV.crowd(seats,false);};

// ---------- texturas das paredes ----------
// janelas grandes (vidro claro com caixilhos): mul = largura de cada vidro (m), tr = altura da travessa (0..1)
V.glass=(wm,hm,mul,tr,fr)=>{const pxm=40,Wc=Math.min(4096,Math.round(wm*pxm)),Hc=Math.round(hm*pxm),[c,g]=cnv(Wc,Hc),k=Wc/wm;
 const gr=g.createLinearGradient(0,0,0,Hc);gr.addColorStop(0,'#f6fafb');gr.addColorStop(1,'#d5e4ea');g.fillStyle=gr;g.fillRect(0,0,Wc,Hc);
 for(let x=0;x<Wc;x+=mul*k){g.fillStyle=`rgba(${vr()<.5?255:170},${vr()<.5?255:190},${vr()<.5?255:200},${vr()*.3})`;g.fillRect(x,0,mul*k,Hc);}
 g.fillStyle=fr;for(let x=0;x<=Wc+1;x+=mul*k)g.fillRect(x-3,0,6,Hc);g.fillRect(0,0,Wc,9);g.fillRect(0,Hc-9,Wc,9);if(tr)g.fillRect(0,Hc*tr-3,Wc,6);return c;};
// parede pintada (u = metros ao longo da parede, y = metros do chão)
V.wall=(wm,hm,draw)=>{const pxm=42,Wc=Math.min(4096,Math.round(wm*pxm)),Hc=Math.round(hm*pxm),[c,g]=cnv(Wc,Hc),kx=Wc/wm,ky=Hc/hm;
 g.fillStyle='#e7e3d9';g.fillRect(0,0,Wc,Hc);
 const gr=g.createLinearGradient(0,Hc,0,Hc-1.4*ky);gr.addColorStop(0,'rgba(90,80,60,.22)');gr.addColorStop(1,'rgba(90,80,60,0)');g.fillStyle=gr;g.fillRect(0,Hc-1.4*ky,Wc,1.4*ky);
 for(let k=0;k<60;k++){const x=vr()*Wc,w=2+vr()*14,h=(.4+vr()*2.5)*ky;g.fillStyle=`rgba(120,110,90,${.02+vr()*.05})`;g.fillRect(x,vr()*(Hc-h),w,h);}
 const R=(u0,y0,u1,y1,col)=>{g.fillStyle=col;g.fillRect(u0*kx,Hc-y1*ky,(u1-u0)*kx,(y1-y0)*ky);};
 draw(R,g,kx,ky,Hc);return c;};
// janela pequena dos topos (vidro escuro, caixilho branco, travessa)
V.win=(R,u,y0,w,h)=>{R(u-w/2-.05,y0-.05,u+w/2+.05,y0+h+.05,'#f3f2ee');const lit=vr()<.3;R(u-w/2,y0,u+w/2,y0+h,lit?'#9fb3c0':'#2e3842');
 R(u-w/2,y0+h*.48,u+w/2,y0+h*.52,'#f3f2ee');R(u-.025,y0,u+.025,y0+h,'#f3f2ee');};
V.door=(R,u,w,h,col)=>{R(u-w/2-.08,0,u+w/2+.08,h+.08,'#8e9196');R(u-w/2,0,u+w/2,h,col||'#16191d');};

// ---------- paredes, galeria e topos ----------
PAV.shell=()=>{const X=V.X,ZN=V.ZN,ZS=V.ZS,H=V.CY,HW=H+1.75,zm=(ZS-ZN)/2,ZW=ZS+ZN;
 const back=new THREE.Mesh(new THREE.BoxGeometry(2*X+.6,24,ZW+.6),std({color:'#1b1d22',roughness:.9,side:THREE.BackSide}));back.position.set(0,11.9,zm);SC.add(back);
 // lado de lá: parede atrás da bancada, faixa de janelas com caixilhos verdes, pilares e viga
 pl(2*X,HW,0,HW/2,-ZN,0,std({map:T(V.wall(2*X,HW,R=>{R(0,8.95,2*X,9.05,'rgba(0,0,0,.08)');})),roughness:.9,envMapIntensity:.3,emissive:'#24231f'}));
 pl(2*X,3.5,0,7.2,-ZN+.04,0,new THREE.MeshBasicMaterial({map:T(V.glass(2*X,3.5,.8,.36,'#4b8b3a')),color:'#e8ecec'}));
 const CN=[];for(let k=0;k<=10;k++)CN.push(bx(.55,H-4.2,.45,-X+k*V.BAY,4.2+(H-4.2)/2,-ZN+.24));CN.push(bx(2*X,.75,.5,0,H-.37,-ZN+.25));mk(CN,conc());
 // topos: duas filas de janelas, portas e uma faixa de betão
 const ZWIN=[-11,-8.4,-5.8,-3.2,-.6,2,4.6,7.2,9.8,12.4];
 const end=e=>V.wall(ZW,HW,R=>{const U=z=>e>0?z+ZN:ZS-z;R(0,3.1,ZW,3.25,'rgba(0,0,0,.07)');R(0,9.0,ZW,9.12,'rgba(0,0,0,.07)');
  for(const z of ZWIN){V.win(R,U(z),4.15,.85,1.35);V.win(R,U(z),6.7,.85,1.5);}
  if(e>0){V.door(R,U(-2),3.6,2.7);V.door(R,U(9),1.1,2.2,'#4a4f55');}else{V.door(R,U(11.2),1.1,2.2,'#4a4f55');V.door(R,U(-9.6),1.1,2.2,'#4a4f55');}});
 for(const e of [1,-1])pl(ZW,HW,e*X,HW/2,zm,-e*Math.PI/2,std({map:T(end(e)),roughness:.9,envMapIntensity:.3,emissive:'#24231f'}));
 // canos ao longo dos topos (por baixo da fila de janelas de baixo)
 const PP=[];for(const e of [1,-1])for(const [y,r] of [[3.42,.05],[3.55,.04],[3.66,.032]])PP.push(tb(r,[e*(X-.1-r),y,-12.4],[e*(X-.1-r),y,14.1]));
 for(const e of [1,-1])PP.push(tb(.04,[e*(X-.12),0,13.9],[e*(X-.12),3.6,13.9]));
 mk(PP,std({color:'#d6d7d1',roughness:.5,metalness:.3}));
 // galeria (lado de cá): esconde-se quando a câmara está nela ou atrás dela
 const G=new THREE.Group();SC.add(G);PAV.sGal=G;
 const GD=[-19,-10.5,-3,4.5,12,19.5],UG=x=>X-x;
 pl(2*X,V.BH,0,V.BH/2,V.GF,Math.PI,std({map:T(V.wall(2*X,V.BH,R=>{R(0,0,2*X,.14,'#7b7d80');
  for(const x of GD){V.door(R,UG(x),1.9,2.35,'#2c3a46');R(UG(x)-.02,0,UG(x)+.02,2.35,'#8e9196');R(UG(x)-.25,2.55,UG(x)+.25,2.75,'#1f9d55');}
  for(const x of [-14.7,-6.7,.8,8.2,15.8])for(const dx of [-1,1])V.win(R,UG(x+dx*1.1),1.3,1.0,.95);})),roughness:.9,envMapIntensity:.3,emissive:'#24231f'}),G);
 const GC=[];GC.push(bx(2*X,.3,ZS-V.BF,0,V.BH+.15,(V.BF+ZS)/2),bx(2*X,.6,.6,0,6.9,14.6),bx(2*X,2.15,.6,0,H+.875-.2,14.6));
 for(let k=0;k<=10;k++)GC.push(bx(.55,H,.6,-X+k*V.BAY,H/2,14.6));mk(GC,conc(),G);
 pl(2*X,2.9,0,V.BH+.3+1.45,ZS,Math.PI,std({map:T(V.wall(2*X,2.9,R=>{for(const x of [-21,-13,-5,3,11,19])V.door(R,UG(x),1.0,2.15,'#3b434c');
  for(const x of [-17,-9,-1,7,15,22])V.win(R,UG(x),1.0,1.6,1.2);})),roughness:.9,envMapIntensity:.3,emissive:'#24231f'}),G);
 const ce=pl(2*X,ZS-V.BF,0,6.6,(V.BF+ZS)/2,0,std({color:'#cfcbc2',roughness:.95}),G);ce.rotation.x=Math.PI/2;
 pl(2*X,2.2,0,8.3,14.7,Math.PI,new THREE.MeshBasicMaterial({map:T(V.glass(2*X,2.2,1.2,0,'#6b7068')),color:'#eef1ef'}),G);
 // grade vermelha da varanda
 const RG=[],zr=V.BF+.06,yb=V.BH+.3;for(const [y,r] of [[yb+1.02,.032],[yb+.55,.02],[yb+.08,.02]])RG.push(tb(r,[-X,y,zr],[X,y,zr]));
 for(let x=-X+.6;x<X;x+=1.21)RG.push(tb(.022,[x,yb,zr],[x,yb+1.02,zr]));mk(RG,REDM(),G);};
// a galeria fica do lado das câmaras: escondida quando a câmara está nela ou atrás dela (como numa transmissão)
frame=(prev=>function(t,cam){if(PAV.sGal){const v=cam.e[2]<V.CUT;if(PAV.sGal.visible!==v)PAV.sGal.visible=v;}prev(t,cam);})(frame);

// ---------- redes escuras atrás das balizas, do chão ao teto ----------
PAV.nets=()=>{const [c,g]=cnv(64,64);g.fillStyle='#1d2a21';g.fillRect(0,0,64,2);g.fillRect(0,0,2,64);const t=T(c,true),z0=-V.F-.2,z1=V.BF-.1,wn=z1-z0,hn=V.CY;
 for(const e of [1,-1]){const gm=new THREE.PlaneGeometry(wn,hn),uv=gm.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*wn/.11,uv.getY(i)*hn/.11);
  const m=new THREE.Mesh(gm,std({map:t,transparent:true,alphaTest:.01,side:THREE.DoubleSide,depthWrite:false,roughness:1}));m.position.set(e*21.25,hn/2,(z0+z1)/2);m.rotation.y=Math.PI/2;m.renderOrder=2;SC.add(m);PAV.noRef.push(m);
  PAV.noRef.push(mk([tb(.02,[e*21.25,hn-.05,z0],[e*21.25,hn-.05,z1]),tb(.025,[e*21.25,.03,z0],[e*21.25,.03,z1])],std({color:'#1d2a21',roughness:1})));}};

// ---------- teto: malha espacial de treliças verdes, chapas claras com claraboias, projetores e campânulas ----------
PAV.roof=()=>{const X=V.X,ZN=V.ZN,ZS=V.ZS,CY=V.CY,HT=1.5,nx=16,nz=13,dx=2*X/nx,dz=(ZN+ZS)/nz,B=[];
 const bn=(i,j)=>new V3(-X+i*dx,CY,-ZN+j*dz),tn=(i,j)=>new V3(-X+(i+.5)*dx,CY+HT,-ZN+(j+.5)*dz);
 for(let i=0;i<=nx;i++)for(let j=0;j<=nz;j++){if(i<nx)B.push([bn(i,j),bn(i+1,j),.09]);if(j<nz)B.push([bn(i,j),bn(i,j+1),i%2?.09:.16]);}
 for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){const t=tn(i,j);if(i<nx-1)B.push([t,tn(i+1,j),.085]);if(j<nz-1)B.push([t,tn(i,j+1),.085]);
  for(const [a,b] of [[0,0],[1,0],[0,1],[1,1]])B.push([t,bn(i+a,j+b),.055]);}
 const IM=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),std({color:'#5ea442',roughness:.55,metalness:.2,envMapIntensity:.5,emissive:'#1f3d16'}),B.length),dm=new THREE.Object3D();
 B.forEach(([p,q,t],k)=>{dm.position.copy(p).add(q).multiplyScalar(.5);dm.rotation.set(0,0,0);dm.lookAt(q);dm.scale.set(t,t,p.distanceTo(q));dm.updateMatrix();IM.setMatrixAt(k,dm.matrix);});
 IM.frustumCulled=false;SC.add(PAV.ceil(IM,CY-.4));PAV.noRef.push(IM);
 // chapas onduladas e claraboias
 const [c,g]=cnv(256,256);g.fillStyle='#dadfd0';g.fillRect(0,0,256,256);for(let x=0;x<256;x+=32){g.fillStyle='rgba(60,70,50,.18)';g.fillRect(x,0,7,256);g.fillStyle='rgba(255,255,255,.35)';g.fillRect(x+10,0,4,256);}
 const t=T(c,true);t.repeat.set(2*X/1.6,(ZN+ZS)/6);
 const rf=pl(2*X,ZN+ZS,0,CY+HT+.12,(ZS-ZN)/2,0,new THREE.MeshBasicMaterial({map:t,color:'#c4cab8'}));rf.rotation.x=Math.PI/2;PAV.ceil(rf,CY-.4);
 for(const z of [-13,-3.4,6.2]){const k=pl(2*X-1,1.3,0,CY+HT+.1,z,0,new THREE.MeshBasicMaterial({color:'#f3f7ee'}));k.rotation.x=Math.PI/2;PAV.ceil(k,CY-.4);}
 // projetores quadrados por cima da pista e campânulas por cima da bancada e da galeria
 const LH=[],LP=[],BL=[],BD=[],CB=[];
 for(const x of [-15,-9,-3,3,9,15])for(const z of [-9,-3,3,9]){LH.push(bx(.62,.12,.62,x,CY-.08,z));LP.push([new THREE.PlaneGeometry(.52,.52).rotateX(Math.PI/2),PAV.mat4(new V3(x,CY-.145,z),0)]);}
 for(const z of [-17.4,12.2])for(const x of [-19.2,-11.5,-3.8,3.8,11.5,19.2]){const y=CY-1.25;CB.push(tb(.008,[x,CY,z],[x,y+.17,z]));
  BL.push([new THREE.CylinderGeometry(.09,.34,.34,14,1,true),PAV.mat4(new V3(x,y,z),0)]);BD.push([new THREE.CircleGeometry(.3,14).rotateX(Math.PI/2),PAV.mat4(new V3(x,y-.15,z),0)]);}
 PAV.ceil(mk(LH,std({color:'#2a2e35',roughness:.5,metalness:.4})),CY-.4);PAV.ceil(mk(CB,std({color:'#333'})),CY-.4);
 PAV.ceil(mk(BL,std({color:'#9aa1a7',roughness:.35,metalness:.7,side:THREE.DoubleSide})),CY-.4);
 const lit=PAV.ceil(mk(LP,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide})),CY-.4),lit2=PAV.ceil(mk(BD,new THREE.MeshBasicMaterial({color:'#fff2d2',side:THREE.DoubleSide})),CY-.4);
 PAV.refOnly.push(lit,lit2);};

// ---------- faixas, tabelas de basquetebol, marcador, quadro preto e emblema emoldurado (precisam dos emblemas: depois de montar) ----------
// faixa: fundo de cor, quadro branco com o logótipo (patrocinador 0..2, 'aze', 'roll', 'men') ou a faixa do clube
V.ban=(kind,bg,w,h,I)=>{const Wc=512,Hc=Math.max(72,Math.round(512*h/w)),[c,g]=cnv(Wc,Hc),t=T(c);
 const paint=()=>{g.fillStyle=kind==='club'?'#c3161c':kind==='men'?'#14171c':bg||'#ffffff';g.fillRect(0,0,Wc,Hc);g.textAlign='center';g.textBaseline='middle';
  const p=Math.round(Math.min(Wc,Hc)*.09),iw=Wc-2*p,ih=Hc-2*p;
  if(kind==='club'){const im=I.fcp,s=Math.min(ih*1.05/im.height,Wc*.22/im.width),ww=im.width*s,hh=im.height*s;g.drawImage(im,p,(Hc-hh)/2,ww,hh);
   g.fillStyle='#ffffff';fit(g,'UD VILAFRANQUENSE',900,Wc-ww-3*p,ih*.6);g.fillText('UD VILAFRANQUENSE',(p+ww+Wc)/2,Hc/2+2);return;}
  if(kind==='men'){g.fillStyle='#fff';fit(g,'MENEGHINI',900,iw*.9,ih*.55);g.fillText('MENEGHINI',Wc/2,Hc/2+2);return;}
  if(bg&&bg!=='#ffffff'){g.fillStyle='#ffffff';g.fillRect(p,p,iw,ih);}
  if(kind==='roll'){g.fillStyle='#d71920';fit(g,'ROLL LINE',900,iw*.85,ih*.5,'italic');g.fillText('ROLL LINE',Wc/2,Hc/2+2);return;}
  if(kind==='aze'){const im=I.aze,s=Math.min(iw*.8/im.width,ih*.6/im.height);g.filter='invert(1)';g.drawImage(im,(Wc-im.width*s)/2,(Hc-im.height*s)/2,im.width*s,im.height*s);g.filter='none';return;}
  const sp=PAV.sp[kind];if(!sp){g.fillStyle='#d71920';fit(g,'ROLL LINE',900,iw*.85,ih*.5,'italic');g.fillText('ROLL LINE',Wc/2,Hc/2);return;}
  // faixa ao alto: logótipo deitado, a ler de baixo para cima
  const up=Hc>Wc*1.4,bw=up?ih:iw,bh=up?iw:ih;g.save();g.translate(Wc/2,Hc/2);if(up)g.rotate(-Math.PI/2);
  const im=sp.im;if(im.complete&&im.naturalWidth){const s=Math.min(bw*.84/im.naturalWidth,bh*.74/im.naturalHeight);g.drawImage(im,-im.naturalWidth*s/2,-im.naturalHeight*s/2,im.naturalWidth*s,im.naturalHeight*s);}
  else{g.fillStyle='#1b1d22';fit(g,sp.nm.toUpperCase(),900,bw*.84,bh*.5);g.fillText(sp.nm.toUpperCase(),0,2);}g.restore();};
 paint();if(typeof kind==='number'&&PAV.sp[kind]&&!PAV.sp[kind].im.complete)PAV.sp[kind].im.addEventListener('load',()=>{paint();t.needsUpdate=true;});
 return std({map:t,roughness:.85,envMapIntensity:.3});};
PAV.post.push(I=>{
 // chão à volta da pista: espinha escura até às paredes
 const s=PAV.sur;s.geometry.dispose();s.geometry=new THREE.PlaneGeometry(2*V.X,V.ZN+V.ZS);s.position.set(0,-.01,(V.ZS-V.ZN)/2);s.material=std({map:V.surTex(),roughness:.6,envMapIntensity:.3});
 const X=V.X,G=PAV.sGal;
 // faixas penduradas na grade da varanda (lado de cá)
 for(const [x,k,bg,w] of [[-20.6,1,'#ffffff',2.6],[-16.6,'club',0,3.2],[-12.4,0,'#e87424',2.8],[-8.3,'aze','#ffffff',2.6],[-4.2,2,'#2e9b4e',2.8],[0,'roll','#ffffff',2.6],
   [4.2,0,'#ffffff',2.8],[8.3,'men',0,2.6],[12.4,1,'#1f5aa8',2.8],[16.6,'club',0,3.2],[20.6,2,'#ffffff',2.6]])
  pl(w,.74,x,V.BH+.3+.52,V.BF-.01,Math.PI,V.ban(k,bg,w,.74,I),G);
 // topo esquerdo (o das fotos com o marcador): faixas, emblema emoldurado, quadro preto
 const WX=-X+.05,EX=X-.05,R2=Math.PI/2;
 for(const [z,y,w,h,k,bg] of [[5.3,4.6,3.0,1.6,0,'#2e9b4e'],[2.75,4.6,.95,1.7,1,'#e87424'],[-.15,4.6,.95,1.7,1,'#e87424'],[-2.9,4.55,2.1,1.25,2,'#1f5aa8'],[-2.2,7.75,2.4,.62,'aze','#ffffff'],[-6.9,4.4,3.2,.85,'club',0]])
  pl(w,h,WX,y,z,R2,V.ban(k,bg,w,h,I));
 for(const [z,y,w,h,k,bg] of [[-6.2,4.5,2.6,1.3,2,'#1f5aa8'],[6.4,4.45,3.2,.85,'club',0]])pl(w,h,EX,y,z,-R2,V.ban(k,bg,w,h,I));
 {const fr=new THREE.Mesh(new THREE.BoxGeometry(.06,.92,.8),std({color:'#3b2a1e',roughness:.7}));fr.position.set(-X+.04,4.75,1.3);SC.add(fr);
  const [c,g]=cnv(256,256);g.fillStyle='#f4f2ec';g.fillRect(0,0,256,256);const im=I.fcp,s=Math.min(200/im.width,200/im.height);g.drawImage(im,128-im.width*s/2,128-im.height*s/2,im.width*s,im.height*s);
  pl(.64,.74,-X+.08,4.75,1.3,R2,std({map:T(c),roughness:.6}));}
 // quadro preto com os emblemas dos clubes do campeonato
 {const [c,g]=cnv(640,400),t=T(c),L=PAVD.clubs.filter(q=>q.lg===PAV.club.lg).slice(0,18),ims=L.map(q=>{const im=new Image();im.src=PAV.crestSrc(q);return im;});
  const paint=()=>{g.fillStyle='#121314';g.fillRect(0,0,640,400);g.strokeStyle='#3a3b3d';g.lineWidth=8;g.strokeRect(4,4,632,392);g.fillStyle='#f2f2f2';g.textAlign='center';g.textBaseline='middle';
   fit(g,(PAV.lg||'').toUpperCase(),800,560,40);g.fillText((PAV.lg||'').toUpperCase(),320,44);
   const cols=6,cw=96,rh=104;ims.forEach((im,i)=>{if(!(im.complete&&im.naturalWidth))return;const cx=320+(i%cols-(cols-1)/2)*cw,cy=128+Math.floor(i/cols)*rh,s=Math.min(78/im.naturalWidth,78/im.naturalHeight);
    g.drawImage(im,cx-im.naturalWidth*s/2,cy-im.naturalHeight*s/2,im.naturalWidth*s,im.naturalHeight*s);});t.needsUpdate=true;};
  paint();ims.forEach(im=>im.addEventListener('load',paint));
  const b=new THREE.Mesh(new THREE.BoxGeometry(.06,2.0,3.2),std({color:'#121314'}));b.position.set(-X+.04,2.3,7.7);SC.add(b);pl(3.1,1.94,-X+.08,2.3,7.7,R2,std({map:t,roughness:.6}));}
 // tabelas de basquetebol levantadas, no poste laranja, nos dois topos; marcador pequeno ao lado da do topo esquerdo
 const OR=std({color:'#e2561d',roughness:.5}),bb=(()=>{const [c,g]=cnv(256,150);g.fillStyle='rgba(235,240,244,.55)';g.fillRect(0,0,256,150);g.strokeStyle='#c8161d';g.lineWidth=9;g.strokeRect(5,5,246,140);g.lineWidth=6;g.strokeRect(92,66,72,54);return T(c);})();
 for(const e of [1,-1]){const wx=e*X,P=[];P.push(bx(.2,2.3,.2,wx-e*.12,7.85,0),bx(.9,.1,.1,wx-e*.55,6.55,-.5),bx(.9,.1,.1,wx-e*.55,6.55,.5),bx(.9,.1,.1,wx-e*.55,5.7,0));mk(P,OR);
  const bd=pl(1.8,1.05,wx-e*1.0,6.12,0,-e*R2,std({map:bb,transparent:true,roughness:.2,side:THREE.DoubleSide}));
  const rim=new THREE.Mesh(new THREE.TorusGeometry(.23,.018,8,24),OR);rim.rotation.x=Math.PI/2;rim.position.set(wx-e*1.27,5.75,0);SC.add(rim);}
 {const [cv,g]=cnv(512,256),tex=T(cv),draw=PAV.scoreDraw(g,tex),Gs=new THREE.Group();Gs.position.set(-X+.12,6.15,-1.9);Gs.rotation.y=R2;SC.add(Gs);
  Gs.add(new THREE.Mesh(new THREE.BoxGeometry(1.9,.98,.18),std({color:'#111318',roughness:.6})));
  const p=new THREE.Mesh(new THREE.PlaneGeometry(1.76,.88),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.095;p.onBeforeRender=draw;draw();Gs.add(p);}
});
}
