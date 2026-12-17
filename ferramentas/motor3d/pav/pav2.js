// ===================== passo 2: teto com vigas treliçadas na cor do clube, holofotes, claraboias, cubo de vídeo e bandeiras nas paredes =====================
// O teto, as claraboias e o cubo escondem-se com a câmara acima do teto (vista alta sem teto); os holofotes ficam até 16,5 m (dão o brilho no chão).
PAV.ceil=(o,vy)=>{o.userData.vy=vy!=null?vy:PAV.RF.c-.4;LAMPS.push(o);return o;};
// só no reflexo do chão: objetos escondidos na imagem (câmara acima do teto) mas que continuam a dar brilho no chão
PAV.refOnly=[];
PAV.roof=()=>{const W=PAV.WD,{c:CY,r:RS}=PAV.RF,zc=(W.S-W.N)/2,TZ=(W.S+W.N)/2,XW=W.E+W.W,xm=(W.E-W.W)/2,trussX=[];
 const nT=Math.max(2,Math.floor((XW-3)/6)+1);for(let k=0;k<nT;k++)trussX.push(xm+(k-(nT-1)/2)*6);
 const topY=z=>CY+1.2+RS*(1-Math.abs(z-zc)/TZ);PAV.topY=topY;
 // vigas: banzo de baixo, de cima em arco, montantes e diagonais; madres de lado a lado por cima
 const beams=[],nz=Math.max(4,Math.round(2*TZ/2.7)),dz=2*TZ/nz;
 for(const x of trussX){const zs=[];for(let k=0;k<=nz;k++)zs.push(zc-TZ+k*dz);
  zs.forEach((z,k)=>{const b=new V3(x,CY,z),t=new V3(x,topY(z),z);beams.push([b,t,.08,1]);
   if(k<zs.length-1){const z2=zs[k+1],b2=new V3(x,CY,z2),t2=new V3(x,topY(z2),z2);beams.push([b,b2,.16,1],[t,t2,.16,1],k%2?[b,t2,.08,1]:[t,b2,.08,1]);}});}
 const x1=trussX[0]-.6,x2=trussX[nT-1]+.6;
 for(let k=0;k<=nz;k+=2){const z=zc-TZ+k*dz;beams.push([new V3(x1,topY(z)+.1,z),new V3(x2,topY(z)+.1,z),.1,0]);}
 const BM=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),std({color:'#ffffff',roughness:.5,metalness:.3,envMapIntensity:.5}),beams.length);
 const dm=new THREE.Object3D(),c1=new THREE.Color(PAV.home.c1),cg=new THREE.Color('#555a63');
 beams.forEach(([p,q,t,club],k)=>{dm.position.copy(p).add(q).multiplyScalar(.5);dm.rotation.set(0,0,0);dm.lookAt(q);dm.scale.set(t,t,p.distanceTo(q));dm.updateMatrix();BM.setMatrixAt(k,dm.matrix);BM.setColorAt(k,club?c1:cg);});
 BM.frustumCulled=false;SC.add(PAV.ceil(BM));
 // cobertura em duas águas e claraboias
 const roofM=std({color:'#2b2f36',roughness:.9,envMapIntensity:.4,side:THREE.DoubleSide}),sky=new THREE.MeshBasicMaterial({color:'#dfefff',side:THREE.DoubleSide});
 for(const s of [1,-1]){const zE=s>0?W.S+2:-(W.N+2),y1=topY(zc)+.25,y2=topY(zE)+.25,run=Math.abs(zE-zc),len=Math.hypot(run,y1-y2),ang=Math.atan2(y1-y2,run);
  const r=new THREE.Mesh(new THREE.PlaneGeometry(XW+2,len),roofM);r.position.set(xm,(y1+y2)/2,(zc+zE)/2);r.rotation.x=-Math.PI/2+s*ang;SC.add(PAV.ceil(r));
  const kz=Math.min(9,TZ*.45);for(const x of [-12,12].filter(x=>Math.abs(x)+3<XW/2-2)){const k=new THREE.Mesh(new THREE.PlaneGeometry(6,Math.min(10,TZ*.5)),sky);k.position.set(x,topY(zc+s*kz)+.18,zc+s*kz);k.rotation.x=-Math.PI/2+s*ang;SC.add(PAV.ceil(k));}}
 // holofotes por baixo das vigas: caixa escura com a luz virada para baixo; com a câmara acima do teto só aparecem no reflexo do chão
 const LP=[],LH=[];for(const x of trussX)if(Math.abs(x)<24)for(const z of [-9,-3,3,9]){LH.push([new THREE.BoxGeometry(.66,.2,.66),PAV.mat4(new V3(x,CY-.12,z),0)]);
  LP.push([new THREE.PlaneGeometry(.56,.56).rotateX(Math.PI/2),PAV.mat4(new V3(x,CY-.225,z),0)]);}
 PAV.ceil(PAV.mesh(LH,std({color:'#2a2e35',roughness:.5,metalness:.4})));const lit=PAV.ceil(PAV.mesh(LP,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide})));PAV.refOnly.push(lit);
 if(PAV.TYPE==='C'||PAV.TYPE==='D')PAV.cube();else PAV.board();PAV.banners();};
// desenho do marcador (resultado, relógio, repetição): o cubo e o marcador de parede usam o mesmo
PAV.scoreDraw=(g,tex)=>{let last='';return ()=>{const sc=($('sc')?$('sc').textContent:'2 – 2').replace(/\s/g,''),ck=$('clk')?$('clk').textContent:'38:12',rp=$('rep')&&$('rep').classList.contains('on'),key=sc+ck+rp;
  if(key===last)return;last=key;const H=PAV.home,A=PAV.away;
  g.fillStyle='#05070a';g.fillRect(0,0,512,256);g.fillStyle=H.c1;g.fillRect(16,22,150,92);g.fillStyle=A.c1;g.fillRect(346,22,150,92);
  g.textAlign='center';g.textBaseline='middle';g.font='900 60px Archivo';g.fillStyle=H.c2;g.fillText(H.ini,91,70);g.fillStyle=A.c2;g.fillText(A.ini,421,70);
  g.fillStyle='#ffffff';g.font='900 84px Archivo';g.fillText(sc,256,72);
  g.fillStyle='#ffcf3a';g.font='900 74px Archivo';g.fillText(ck,256,176);
  g.fillStyle=rp?'#ffcf3a':'#8a929e';g.font='700 26px Archivo';g.fillText(rp?'REPETIÇÃO':'2.ª PARTE',256,234);tex.needsUpdate=true;};};
// cubo de vídeo pendurado ao centro: resultado e relógio do lance (os mesmos do marcador do ecrã), anel de publicidade
PAV.cube=()=>{const [cv,g]=cnv(512,256),tex=T(cv),G=new THREE.Group();G.position.set(0,PAV.RF.c-3.4,0);if(PAV.TYPE==='D')G.scale.setScalar(1.3);SC.add(PAV.ceil(G));
 G.add(new THREE.Mesh(new THREE.BoxGeometry(4.2,2.4,4.2),std({color:'#111318',roughness:.6})));
 const scr=new THREE.MeshBasicMaterial({map:tex});const draw=PAV.scoreDraw(g,tex);
 draw();
 for(let k=0;k<4;k++){const a=k*Math.PI/2,p=new THREE.Mesh(new THREE.PlaneGeometry(4,2),scr);p.position.set(Math.sin(a)*2.11,0,Math.cos(a)*2.11);p.rotation.y=a;if(!k)p.onBeforeRender=draw;G.add(p);}
 const t=PAV.adTex.clone();t.needsUpdate=true;t.repeat.set(4.3/(16*.4),1);
 const ring=new THREE.Mesh(new THREE.BoxGeometry(4.3,.4,4.3),new THREE.MeshBasicMaterial({map:t,color:'#d8d8d8'}));ring.position.y=-1.45;G.add(ring);
 const post=std({color:'#9aa0a8',metalness:.6,roughness:.35});
 for(const [x,z] of [[1.8,1.8],[-1.8,1.8],[1.8,-1.8],[-1.8,-1.8]]){const c=new THREE.Mesh(new THREE.CylinderGeometry(.02,.02,2.2,6),post);c.position.set(x,2.3,z);G.add(c);}};
// pavilhões pequenos e médios: marcador na parede do lado de lá, por cima da bancada, com publicidade por baixo
PAV.board=()=>{const [cv,g]=cnv(512,256),tex=T(cv),draw=PAV.scoreDraw(g,tex),z=-PAV.WD.N+.18,y=PAV.RF.c-2.3,G=new THREE.Group();G.position.set(0,y,z);SC.add(G);
 G.add(new THREE.Mesh(new THREE.BoxGeometry(4.6,2.5,.3),std({color:'#111318',roughness:.6})));
 const p=new THREE.Mesh(new THREE.PlaneGeometry(4.2,2.1),new THREE.MeshBasicMaterial({map:tex}));p.position.z=.16;p.onBeforeRender=draw;draw();G.add(p);
 const t=PAV.adTex.clone();t.needsUpdate=true;t.repeat.set(4.6/(16*.45),1);
 const ad=new THREE.Mesh(new THREE.PlaneGeometry(4.6,.45),new THREE.MeshBasicMaterial({map:t,color:'#d8d8d8'}));ad.position.set(0,-1.5,.16);G.add(ad);PAV.noRef.push(G);};
// bandeiras nas paredes: iniciais e números de camisola da casa; no topo dos visitantes, a bandeira deles (altura pelo teto de cada pavilhão)
PAV.banners=()=>{const W=PAV.WD,CY=PAV.RF.c,sm=PAV.TYPE==='A'||PAV.TYPE==='B',k=sm?.8:1,N=W.N-.06,S=W.S-.06,E=W.E-.06,Wd=W.W-.06;
 const ban=(x,y,z,ry,w,h,kind,txt)=>{const tm=kind==='away'?PAV.away:PAV.home,[cv,g]=cnv(256,Math.round(256*h/w)),W=cv.width,Hh=cv.height;
  g.fillStyle=tm.c1;g.fillRect(0,0,W,Hh);g.fillStyle=tm.c2;g.fillRect(0,Hh-14,W,14);g.fillRect(0,0,W,6);
  g.textAlign='center';g.textBaseline='middle';g.fillStyle=tm.c2;const nums=PAV.home.nums||['7','2','10','5'];
  if(kind==='num'){g.font='700 30px Archivo';g.fillText(tm.ini,W/2,40);g.font=`900 ${Hh*.55|0}px Archivo`;g.fillText(txt,W/2,Hh*.56);}
  else{g.font=`900 ${Math.min(Hh*.6,W/(tm.ini.length*.66))|0}px Archivo`;g.fillText(tm.ini,W/2,Hh*.52);}
  const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),std({map:T(cv),roughness:.85,envMapIntensity:.5}));m.position.set(x,y,z);m.rotation.y=ry;SC.add(m);};
 const yN=CY-2-(1-k)*1.2,bw=2.4*k,bh=3.6*k;
 ban(-9,yN,-N,0,bw,bh,'num',(PAV.home.nums||['7'])[0]);ban(9,yN,-N,0,bw,bh,'num',(PAV.home.nums||[0,'2'])[1]);if(!sm)ban(0,CY-1.8,-N,0,5,3,'ini');
 ban(-9,yN,S,Math.PI,bw,bh,'num',(PAV.home.nums||[0,0,'10'])[2]);ban(9,yN,S,Math.PI,bw,bh,'num',(PAV.home.nums||[0,0,0,'5'])[3]);
 ban(-Wd,CY-3.5*k,0,Math.PI/2,7*k,3.2*k,'ini');ban(E,CY-3.5*k,0,-Math.PI/2,7*k,3.2*k,'away');};
// câmara livre: não entra nas bancadas (sobe acima dos degraus quando está por cima deles)
PAV.surfAt=(s,d)=>{for(let i=0;i<s.rows;i++)if(d<PAV.dRow(s,i)+PAV.STEP_D/2)return PAV.up(s,i)&&d<PAV.dRow(s,i)-PAV.STEP_D/2?PAV.yRow(s.t2-1,s)+.42:PAV.yRow(i,s)+.42;return PAV.yRow(s.rows-1,s)+.42;};
{const _ca=camAt;camAt=function(k,t){const c=_ca(k,t);if(k!=='free')return c;let e=c.e;
 for(const s of PAV.SIDES){const d=e[0]*s.out[0]+e[2]*s.out[2],a=e[0]*s.tan[0]+e[2]*s.tan[2];
  if(d>s.front+.3&&Math.abs(a)<PAV.spanAt(s,s.rows-1)+1){const surf=PAV.surfAt(s,d);if(e[1]<surf+1.4)e=[e[0],surf+1.4,e[2]];}}
 c.e=e;return c;};}
