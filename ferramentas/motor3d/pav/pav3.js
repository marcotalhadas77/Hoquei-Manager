// ===================== passo 3: redes de proteção atrás das balizas e lotação à escolha =====================
// rede de malha quadrada com nós (fio branco), quadrados de 6 cm
PAV.netTex=(cell,line)=>{const [c,g]=cnv(64,64);g.fillStyle='#f4f4f4';
 g.fillRect(0,0,64,line);g.fillRect(0,64-line,64,line);g.fillRect(0,0,line,64);g.fillRect(64-line,0,line,64);
 for(const [x,y] of [[0,0],[64,0],[0,64],[64,64]]){g.beginPath();g.arc(x,y,line*1.6,0,Math.PI*2);g.fill();}
 const t=T(c,true);t.userData.cell=cell;return t;};
// atrás de cada baliza, logo a seguir à tabela: do chão aos 6,5 m, de bancada a bancada, moldura branca, pendurada no teto por cabos
PAV.nets=()=>{const base=PAV.netTex(.06,2.5),fr=std({color:'#f4f4f4',roughness:.4}),nw=2*(PAV.FRONT-.25),ny=6.5,parts=[],cab=[];
 const cyl=(L,r,h,x,y,z,rx)=>L.push([new THREE.CylinderGeometry(r,r,h,8),new THREE.Matrix4().makeRotationX(rx||0).setPosition(x,y,z)]);
 for(const s of [1,-1]){const px=s*20.35,t=base.clone();t.needsUpdate=true;t.repeat.set(nw/base.userData.cell,ny/base.userData.cell);
  const m=new THREE.Mesh(new THREE.PlaneGeometry(nw,ny),new THREE.MeshStandardMaterial({map:t,transparent:true,alphaTest:.02,side:THREE.DoubleSide,roughness:.9,depthWrite:false}));
  m.position.set(px,ny/2,0);m.rotation.y=Math.PI/2;SC.add(m);PAV.noRef.push(m);
  cyl(parts,.07,nw+.2,px,ny,0,Math.PI/2);cyl(parts,.035,nw,px,.04,0,Math.PI/2);
  for(const z of [-nw/2,nw/2])cyl(parts,.07,ny,px,ny/2,z);
  for(const z of [-nw/4,0,nw/4])cyl(parts,.018,ny,px,ny/2,z);
  for(const z of [-nw/2+.5,-nw/4,0,nw/4,nw/2-.5])cyl(cab,.012,PAV.RF.c-ny,px,(PAV.RF.c+ny)/2,z);}
 PAV.mesh(parts,fr,1);PAV.ceil(PAV.mesh(cab,fr,1));};
// lotação: enche primeiro a frente e o centro; quem fica de fora desaparece (adeptos e bandeiras); as cadeiras ficam
PAV.setOcc=o=>{o=Math.max(0,Math.min(1,o));PAV.occ=o;const S=PAV.seats,n=Math.round(S.length*o);
 S.slice().sort((a,b)=>a.pri-b.pri).forEach((q,j)=>q.on=j<n);PAV.nFans=n;
 for(const F of PAV.flagSets){let c=0;for(const f of F.L)if(f.q.on){F.FM.setMatrixAt(c,f.M);F.PMo.setMatrixAt(c,f.M);c++;}
  F.FM.count=F.PMo.count=c;F.FM.instanceMatrix.needsUpdate=F.PMo.instanceMatrix.needsUpdate=true;}
 const F=typeof FANS!=='undefined'&&FANS.on&&FANS.ALL?FANS:null;
 if(F){for(const s of FANS.ALL){s.off=!PAV.pi[s.i].on;const h=FANS.far[s.v].geometry.attributes.aHide;h.array[s.k]=s.off?1:0;h.needsUpdate=true;}
  FANS.seats=FANS.ALL.filter(s=>!s.off);FANS.nearSet=[];for(const N of FANS.near)N.IM.count=0;FANS.last=0;FANS.lastP.set(1e9,0,0);}
 else if(/publico=antigo/.test(location.search)&&PAV.PM.count>PAV.pi.length){const A=PAV.PM.instanceMatrix.array;A.set(PAV.pm0);PAV.pi.forEach((q,i)=>{if(!q.on)A.fill(0,i*16,i*16+16);});PAV.PM.instanceMatrix.needsUpdate=true;}
 const l=document.querySelector('.pv-occ');if(l){l.querySelector('b').textContent=Math.round(o*100)+'%';l.title=n.toLocaleString('pt-PT')+' adeptos em '+S.length.toLocaleString('pt-PT')+' lugares';}};
PAV.post.push(()=>{PAV.nets();
 // comando nos botões de cima
 const st=document.createElement('style');st.textContent='.ctl .pv-occ{display:flex;align-items:center;gap:7px;padding:0 6px 0 4px;font-weight:700;font-size:.8rem;color:#e8ecf3;cursor:default}'+
  '.ctl .pv-occ input{width:96px;accent-color:#ffd56e;cursor:pointer}.ctl .pv-occ b{color:#ffd56e;min-width:36px;text-align:right}';document.head.appendChild(st);
 $('ctl').insertAdjacentHTML('beforeend','<i></i><label class="pv-occ">Lotação <input type="range" min="0" max="100" step="1"><b></b></label>');
 const r=document.querySelector('.pv-occ input');r.value=Math.round(PAV.occ*100);r.addEventListener('input',()=>PAV.setOcc(r.value/100));
 PAV.setOcc(PAV.occ);});
// os adeptos novos (outro bloco do código, montados depois) recebem a lotação logo que ficam prontos
frame=(prev=>function(t,cam){if(typeof FANS!=='undefined'&&FANS.on&&!FANS.ALL){FANS.ALL=FANS.seats;PAV.setOcc(PAV.occ);}prev(t,cam);})(frame);
