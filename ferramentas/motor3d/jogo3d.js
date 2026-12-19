// ===================== V6.73 · lances do jogo em 3D (fase 1) =====================
// O jogo grava o lance da pista 2D (posições de todos, passes, remates, desfecho) e entrega-o aqui (M3.load).
// O lance passa para os acontecimentos da prévia (EV: condução, passe, remate, bola solta, rede) e para caminhos
// (KO) de cada jogador; a simulação da prévia (simulate) dá-lhes andamento de patinador e os bonecos fazem o resto.
// Equipas: 1 = casa (TEAM[1], ataca para a direita, +x), 0 = visitante (TEAM[0]). WIN = equipa que marcou (-1 = sem golo).
const M3={};
M3.ready=new Promise((a,b)=>{M3.ok=a;M3.fail=b;});M3.ready.catch(()=>{});
M3.AH=['p1','p5','p3','p11','p7'];M3.AA=['s1','s6','s4','s11','s8'];
Object.assign(MX.ANIM,{s4:'rally',s6:'fist',s8:'victory',s11:'fist'});
VIEW.k='all';VIEW.z=1;
// equipamento alternativo do visitante quando as cores chocam (o jogo diz quando: CFG.clash)
if(CFG.clash){const M=PAV.main(PAV.awayClub),hl=PAV.light(TEAM[1].a)||PAV.lum(TEAM[1].a)>.55,W='#f2f2f0',K='#1b1f27';
 const ink=PAV.lum(M)>.6?'#111111':M;
 Object.assign(TEAM[0],hl?{shirt:'s',a:K,b:K,slv:M,shorts:K,sock:K,sock2:M,num:PAV.lum(M)<.25?W:M,ns:K,tr1:K,tr2:W}
  :{shirt:'s',a:W,b:W,slv:M,shorts:M,sock:M,sock2:W,num:ink,ns:W,tr1:M,tr2:W});}
// adeptos: quando marca o visitante, festejam os do visitante e os da casa ficam desagradados
{const _st=FANS.state;FANS.state=(s,t,C)=>{if(WIN===0&&(s.side===1||s.side===0)){const q=Object.create(s);q.side=1-s.side;return _st(q,t,C);}return _st(s,t,C);};}
// número e nome nas costas de um boneco (quando muda o jogador que ele faz)
M3.tex=p=>{const o=p.o;if(!o||!o.root)return;const t=TEAM[p.team],f=p.gk?'#111':t.num,s=p.gk?'#fff':t.ns;
 const seen=new Set();o.root.traverse(m=>{if(!m.isMesh)return;const U=m.material&&m.material.userData&&m.material.userData.U;if(!U||!U.uNum||seen.has(U))return;seen.add(U);
  const old=[U.uNum.value,U.uName.value];U.uNum.value=T_(numTex(String(p.num||''),f,s));U.uName.value=T_(nameTex(p.sur||'',f,s));
  for(const x of old)if(x&&x.dispose)x.dispose();});};
// bonecos que não entram no lance (equipa com menos jogadores em pista): escondidos
pose=(prev=>function(p,t){const o=p.o;
 if(p.hid){if(o){if(o.grp)o.grp.visible=false;if(o.stick)o.stick.visible=false;if(o.blob)o.blob.visible=false;}return;}
 if(o&&o.grp&&!o.grp.visible){o.grp.visible=true;if(o.stick)o.stick.visible=true;if(o.blob)o.blob.visible=true;}
 prev(p,t);})(pose);
// posição de um boneco no caminho que lhe foi dado (antes de simular), para os festejos
function basePos0(id,t){const k=(KO[id]||[])[0];if(k)return k.f(clamp(t,k.a,k.b));return BYID[id].start;}
M3.R=null;M3.tEnd=0;M3.TS=1;
// ritmo (V6.75): pausa antes do remate (s), velocidade da bola nos passes (curtos; os longos vão até 14) e nos remates (m/s), preparação do remate (s)
M3.HOLD=.3;M3.PV=8;M3.SV=15;M3.WU=.42;M3.inv=t=>t;
// remates de primeira (V6.85): receção até M3.PRIC s antes do remate conta como «de primeira»; M3.WUP = preparação do remate (s)
M3.PRIC=.4;M3.WUP=.55;
// picadinha (V6.86): altura da bola por cima do guarda-redes (m, golo / defendida) e tempos do gesto (preparação, levantar)
M3.LOBH=[1.3,1.0];M3.LOBW=.3;M3.LOBF=.32;
// ===================== V6.81 · festejos variados =====================
// O jogo diz o contexto do golo (R.cel): t = normal · grande (empate ou vantagem nos últimos minutos, prolongamento, hat-trick) ·
// calmo (já ganhava por 3 ou mais) · vamos (continua a perder por 2 ou mais); so = desempate (dec = decide, win = quem ganha);
// sid = quem marcou. Cada jogador tem o seu festejo preferido (tirado do id), que sai 2 vezes em 3; o resto é ao acaso.
M3.hash=s=>{let h=2166136261;for(const c of String(s))h=Math.imul(h^c.charCodeAt(0),16777619);return h>>>0;};
M3.CR=['canto','joelhos','adeptos','canto','joelhos','banco'];   // caminho do marcador
M3.CG=['victory','rally','fist','victory','rally'];               // gesto do marcador
M3.CT=['victory','fist','sclap','cclap','hug','hug','rally'];      // colegas ('hug' = abraço, sem animação; sclap/cclap = aplaudir)
M3.CB=['victory','victory','rally','hug','hug','sclap'];           // colegas num golo grande
M3.CL=['defeat','defeat','cdis','none'];                          // quem sofreu
M3.celStyle=R=>{const C=R.cel||{},r=Math.random,pick=a=>a[Math.floor(r()*a.length)];
 const sh=R.acts.filter(a=>a.k==='shot').pop(),h=M3.hash(C.sid!=null?C.sid:sh?sh.f:'x');
 if(R.outc!=='golo')return C.so&&C.dec&&C.win===1-R.att?{st:'defesa',route:'gr',tail:6.4,gkG:'rally',so:1,h}:null;
 const st=C.so?(C.dec?'grande':'pen'):(C.t||'normal');let route;
 if(C.so)route=C.dec?'pilha':'pen';else if(st==='vamos')route='meio';else if(st==='calmo')route='calmo';
 else{route=r()<.67?M3.CR[h%M3.CR.length]:pick(M3.CR);if(st==='grande'&&route==='canto')route=r()<.5?'joelhos':'adeptos';}
 const gest=st==='calmo'||st==='pen'?'fist':st==='vamos'?'rally':route==='adeptos'&&r()<.6?'rally':M3.CG[(h>>>5)%M3.CG.length];
 let tail={normal:4.4,grande:5.6,calmo:3.6,vamos:3.4,pen:2.8}[st]||4.4;if(route==='banco'||route==='adeptos')tail=Math.max(tail,5.4);
 return {st,route,gest,tail,gkG:{grande:'victory',normal:'rally',calmo:'fist',pen:'fist'}[st]||null,free:route==='meio'||route==='calmo'||route==='pen',so:!!C.so,h};};
// junto dos adeptos: os da casa na bancada do outro lado da pista; os de fora (e os de cada metade em campo neutro) onde estão sentados
M3.fanSpot=(team,AD)=>{const far=[AD*8.5,-8.55];if(typeof FANS==='undefined'||!FANS.seats||(team===1&&!CFG.neutral))return far;
 let n=0,x=0,z=0;for(const s of FANS.seats)if(s.side===(team?1:0)&&s.c){x+=s.c.x;z+=s.c.z;n++;}
 if(n<20)return far;x/=n;z/=n;return [clamp(x,-14,14),(Math.abs(z)<2?-1:Math.sign(z))*8.55];};
// caminhos depois do golo (S = estilo; o marcador, os colegas e quem sofreu)
M3.celPaths=(S,last,AD)=>{
 const r=Math.random,rr=(a,b)=>a+r()*(b-a),pick=a=>a[Math.floor(r()*a.length)];
 const W=WIN?M3.AH:M3.AA,Lo=WIN?M3.AA:M3.AH,t0=GOAL_T+.15;
 const sc=S.st==='defesa'?W[0]:last.id;S.sc=sc;S.g={};S.d={};S.l={};S.knee=null;
 const set=(id,ta,pts)=>{const q=basePos0(id,ta),f0=KO[id][0].f;let pv=ta;const P=pts.map(p=>{const t=Math.min(T1-.02,Math.max(pv+.05,p[0]));pv=t;return [t,p[1],p[2]];});
  const E=P[P.length-1];KO[id]=[{a:T0,b:ta,f:f0},{a:ta,b:T1,f:trk([[ta,...q],...P,[T1+.01,E[1],E[2]]])}];};
 const ok=id=>{const p=BYID[id];return !!(p&&!p.gk&&!p.hid&&KO[id]);};
 const sp=basePos0(sc,GOAL_T),side=sp[1]>=0?1:-1,R=S.route;
 // ponto de encontro
 let M=null;
 if(R==='canto')M=[AD*13.6,side*7.55];
 else if(R==='joelhos')M=[AD*12.4,side*6.2];
 else if(R==='adeptos')M=M3.fanSpot(WIN,AD);
 else if(R==='banco')M=[(WIN?-1:1)*6.5,8.35];
 else if(R==='pilha')M=[AD*4.5,rr(-1.5,1.5)];
 else if(R==='gr'){M=[sp[0]-AD*3,sp[1]*.4];   // V6.87: o guarda-redes levanta-se e avança 3 m; os colegas vêm ter com ele
  const ta=GOAL_T+.75;KO[sc]=[{a:ta,b:T1,f:trk([[ta,...sp],[ta+1.5,...M],[T1+.01,...M]])}];if(BYID[sc])BYID[sc].cel=1;}
 // o marcador
 if(S.st!=='defesa'&&ok(sc)){const q=basePos0(sc,t0);
  if(R==='joelhos'){const d=Math.hypot(M[0]-q[0],M[1]-q[1])||1,u=Math.max(0,(d-3.4)/d),P1=[q[0]+(M[0]-q[0])*u,q[1]+(M[1]-q[1])*u];
   const ts=t0+Math.max(.3,d*u/7.2);set(sc,t0,[[ts,...P1],[ts+1.1,...M]]);S.knee={id:sc,t0:ts-.12};}   // desliza de joelhos os últimos 3 m
  else if(R==='meio')set(sc,t0,[[T1,-AD*1.2,q[1]*.3]]);                                                      // volta logo para o meio
  else if(R==='calmo'){M=[q[0]-AD*3.2,q[1]*.65];set(sc,t0,[[t0+1.8,...M],[T1,q[0]-AD*5,q[1]*.5]]);}
  else if(R==='pen')set(sc,t0,[[T1,AD*5,q[1]*.4]]);
  else{const d=Math.hypot(M[0]-q[0],M[1]-q[1]);set(sc,t0,[[t0+.1+d/(R==='pilha'?6:6.6),...M]]);}
  BYID[sc].cel=R==='meio'?0:1;}
 // os colegas
 const mates=W.filter(id=>id!==sc&&ok(id)),c0=M||sp;
 mates.sort((a,b)=>{const qa=basePos0(a,t0),qb=basePos0(b,t0);return Math.hypot(qa[0]-c0[0],qa[1]-c0[1])-Math.hypot(qb[0]-c0[0],qb[1]-c0[1]);});
 const L0=M?Math.hypot(M[0],M[1])||1:1,inw=M?[-M[0]/L0,-M[1]/L0]:[0,0],perp=[-inw[1],inw[0]];
 const offs=S.knee?[[.9,.25],[-.9,.25],[0,1],[.6,1.5],[-.6,1.5]]:[[0,1],[1.05,.55],[-1.05,.55],[.55,1.7],[-.55,1.7]];
 const big=S.st==='grande'||R==='pilha'||R==='gr';let k=0;
 for(const id of mates){const p=BYID[id],q=basePos0(id,t0);S.d[id]=rr(0,.7);
  if(R==='meio'){S.g[id]=r()<.6?pick(['sclap','cclap']):'none';set(id,t0,[[T1,-AD*rr(2.5,7),q[1]*.7]]);continue;}
  if(R==='pen'){p.cel=1;S.g[id]=pick(['victory','fist','sclap','rally']);continue;}   // desempate: ficam na área do outro meio-campo
  if(R==='calmo'){if(k<2){const o=offs[1+k++],T=[M[0]+perp[0]*o[0]*.8+AD*.4,M[1]+perp[1]*o[0]*.8],d=Math.hypot(T[0]-q[0],T[1]-q[1]);
    set(id,t0,[[Math.max(t0+1.4,t0+.3+d/6.5),...T],[T1,T[0]-AD*2.5,T[1]*.7]]);p.cel=1;S.g[id]='hug';}
   else{set(id,t0,[[T1,q[0]-AD*rr(3,6),q[1]*.7]]);S.g[id]=r()<.5?'sclap':'none';}continue;}
  p.cel=1;const o=offs[k++%offs.length],T=[M[0]+inw[0]*o[1]+perp[0]*o[0],M[1]+inw[1]*o[1]+perp[1]*o[0]];
  const d=Math.hypot(T[0]-q[0],T[1]-q[1]);set(id,t0,[[t0+.45+d/(R==='gr'?8.6:big?7.2:6.2),...T]]);
  S.g[id]=pick(big?M3.CB:M3.CT);}
 // quem sofreu: o mais perto do meio vai logo para a saída de bola; os outros param, desanimados ou não
 const los=Lo.filter(ok).sort((a,b)=>Math.abs(basePos0(a,t0)[0])-Math.abs(basePos0(b,t0)[0]));let first=true;
 for(const id of los){const p=BYID[id],q=basePos0(id,GOAL_T+.3);S.d[id]=rr(0,.8);
  if(S.so){S.l[id]=S.st==='pen'?'none':pick(['defeat','defeat','cdis']);if(S.l[id]==='none')p.up=1;continue;}
  if(S.st==='vamos'){S.l[id]='none';p.up=1;set(id,GOAL_T+.3,[[T1,q[0]+AD*rr(1,3),q[1]*.8]]);continue;}
  if(first){first=false;S.l[id]='none';p.up=1;set(id,GOAL_T+.3,[[GOAL_T+1.2,q[0]-AD*.4,q[1]],[T1,AD*rr(.5,1),rr(-.5,.5)]]);continue;}
  S.l[id]=pick(M3.CL);if(S.l[id]==='none')p.up=1;
  set(id,GOAL_T+.3,[[GOAL_T+2,q[0]-AD*.8,q[1]*.9],[T1,q[0]-AD*1.1,q[1]*.85]]);}};
// animações que a prévia não usava nos jogadores (aplaudir sentado/do treinador, desaprovar): feitas na primeira vez
// (as dos adeptos — cheer, scheer, stclap — foram feitas para outro boneco e dobram os jogadores: não se usam)
M3.clip=(k,gk)=>{const ck=gk?k+'_gk':k;if(MX.CLIP[ck])return k;const src=MXB[k];if(!src)return gk?'rally':'fist';
 const c=MX.fbx(src).animations[0];let keep=t=>t.name.endsWith('.quaternion');
 if(gk){const g=PL.find(p=>p.gk&&p.o&&p.o.bl),n=new Set(g?g.o.bl.map(b=>b.name):[]);keep=t=>t.name.endsWith('.quaternion')&&n.has(t.name.split('.')[0]);}
 c.tracks=c.tracks.filter(keep);MX.CLIP[ck]=c;return k;};
// de joelhos: o corpo inteiro na posição de joelhos (pernas e anca), por cima da postura de patinar
M3.kneel=(p,t,k)=>{const o=p.o,bl=o.bl;let c=MX.CLIP.kneel_full;
 if(!c){c=MX.fbx(MXB.kneelidle).animations[0];const n=new Set(bl.map(b=>b.name));c.tracks=c.tracks.filter(x=>n.has(x.name.split('.')[0]));MX.CLIP.kneel_full=c;}
 for(let i=0;i<bl.length;i++){o.sq[i].copy(bl[i].quaternion);o.sp[i].copy(bl[i].position);}
 let a=o.act.kneel_full;if(!a)a=o.act.kneel_full=o.mixer.clipAction(c);
 o.mixer.stopAllAction();a.play();a.time=.5;o.mixer.update(0);o.cur=null;
 const H=o.B.pelvis;H.position.x=H.userData.p0.x;H.position.z=H.userData.p0.z;
 const q=new THREE.Quaternion(),v=new THREE.Vector3();
 for(let i=0;i<bl.length;i++){const b=bl[i];q.copy(b.quaternion);v.copy(b.position);b.quaternion.copy(o.sq[i]).slerp(q,k);b.position.copy(o.sp[i]).lerp(v,k);}
 o.root.updateMatrixWorld(true);};
MX.after=(prev=>(p,t)=>{const S=M3.CS;if(S&&S.knee&&S.knee.id===p.id&&WIN>=0&&t>S.knee.t0&&p.o&&p.o.mx)M3.kneel(p,t,sm((t-S.knee.t0)/.35));prev(p,t);})(MX.after);
// o gesto de cada um (com o estilo do golo); sem estilo fica como antes
MX.plan=(prev=>(p,t)=>{const S=M3.CS;if(!S||WIN<0||p.ref||t<GOAL_T+.25)return prev(p,t);
 const v=velOf(p,t),spd=Math.hypot(v[0],v[1]),sl=sm((2.6-spd)/1.2);
 if(p.gk){if(p.team!==WIN)return S.st==='pen'||S.st==='vamos'||S.st==='calmo'?null:prev(p,t);
  if(!S.gkG)return null;const t0=GOAL_T+(S.st==='defesa'?.3:.6),w=sm((t-t0)/.6);return w>0?{c:M3.clip(S.gkG,1),tc:t-t0+.2,w}:null;}
 if(p.team===WIN){const g=p.id===S.sc?S.gest:S.g[p.id];if(!g||g==='hug'||g==='none')return null;
  const kn=S.knee&&S.knee.id===p.id,t0=p.id===S.sc?(kn?S.knee.t0+.3:GOAL_T+(S.st==='pen'?.35:.9)):GOAL_T+1.1+(S.d[p.id]||0);
  const w=sm((t-t0)/.5)*(kn||S.free?1:sl);return w>0?{c:M3.clip(g),tc:t-t0,w}:null;}
 const g=S.l[p.id];if(!g||g==='none')return null;if(g==='defeat')return prev(p,t);
 const t0=GOAL_T+.9+(S.d[p.id]||0),w=sm((t-t0)/.8)*sl;return w>0?{c:M3.clip(g),tc:t-t0,w,once:1}:null;})(MX.plan);
M3.load=R=>{
 M3.R=R;const AD=R.att===1?1:-1;
 const X=x=>AD*(x-20),Zc=y=>y-10;
 // velocidade: o lance da pista 2D passa para segundos de 3D ao ritmo real (patinador mais rápido ≈8,5 m/s; não contam o guarda-redes,
 // o primeiro instante nem os saltos da pista 2D, que antes deixavam o lance sempre no mais depressa)
 // o ritmo é o de quem leva a bola (média do troço mais rápido ≈6,5 m/s, um contra-ataque a sério);
 // se ninguém conduz a bola, o do patinador mais rápido
 let vcar=0,vmax=0;
 for(const a of R.acts){if(a.k!=='move'||a.t1-a.t0<.2)continue;const e=R.ents.find(x=>x.pid===a.o);if(!e)continue;let d=0;
  for(let i=Math.max(1,Math.ceil(a.t0/R.dt));i*R.dt<=a.t1&&i<R.n;i++){const v=Math.hypot(e.x[i]-e.x[i-1],e.y[i]-e.y[i-1]);if(v/R.dt<40)d+=v;}
  vcar=Math.max(vcar,d/(a.t1-a.t0));}
 if(!vcar)for(const e of R.ents){if(e.gk)continue;for(let i=3;i<R.n;i+=3){if(i*R.dt<.15)continue;const v=Math.hypot(e.x[i]-e.x[i-3],e.y[i]-e.y[i-3])/(3*R.dt);if(v<40&&v>vmax)vmax=v;}}
 // lances reais (V6.80): os tempos já são os do vídeo, passam ao ritmo real e sem a travagem antes do remate
 const TS=M3.TS=R.lr80?1:vcar?clamp(vcar/6.5,1.25,2.8):clamp(vmax/8.5,1.8,2.8),Rend=(R.n-1)*R.dt;
 const at=(e,t)=>{const f=clamp(t/R.dt,0,R.n-1),i=Math.min(R.n-2,Math.floor(f)),u=f-i;return [X(e.x[i]+(e.x[i+1]-e.x[i])*u),Zc(e.y[i]+(e.y[i+1]-e.y[i])*u)];};
 // sem o salto dos defesas e do guarda-redes no primeiro instante da pista 2D
 const atK=(e,t)=>at(e,Math.max(t,.12));
 // tempo do 2D → tempo do 3D, ação a ação: passes e remates à velocidade da bola, travagem antes do remate
 const pos2=(pid,t)=>{const e=R.ents.find(x=>x.pid===pid);if(!e)return null;const f=clamp(t/R.dt,0,R.n-1),i=Math.min(R.n-2,Math.floor(f)),u=f-i;return [e.x[i]+(e.x[i+1]-e.x[i])*u,e.y[i]+(e.y[i+1]-e.y[i])*u];};
 const SEG=[],T3=[],H3=[];let c3=0;const seg=(t0,t1,d)=>{SEG.push({t0,t1,a:c3,b:c3+Math.max(0,d)});c3+=Math.max(0,d);};
 R.acts.forEach((a,j)=>{const n=R.acts[j+1],dur=Math.max(0,a.t1-a.t0),base=dur*TS,s0=c3;
  if(a.k==='move'){const hold=n&&n.k==='shot'&&n.f===a.o&&!n.lob&&!R.fk&&!R.lr80,dl=hold?Math.min(.15,dur/3):0;seg(a.t0,a.t1-dl,(dur-dl)*TS);if(hold){H3[j]=c3;seg(a.t1-dl,a.t1,dl*TS+M3.HOLD);}}
  else if(a.k==='pass'&&(a.loose||a.f==null))seg(a.t0,a.t1,clamp(base,.35,1.3));   // bola que sobra (lances reais, V6.80)
  else if(a.k==='pass'){const p=pos2(a.f,a.t0),q=pos2(a.to,a.t1);let d=0;
   if(p&&q)d=a.via?Math.hypot(a.via.x-p[0],a.via.y-p[1])+Math.hypot(q[0]-a.via.x,q[1]-a.via.y):Math.hypot(q[0]-p[0],q[1]-p[1]);const pv=clamp(M3.PV+d*.25,M3.PV,14);seg(a.t0,a.t1,Math.min(Math.max(base,d/pv,.4),Math.max(d/7,.45)));}
  else if(a.k==='shot'){const p=pos2(a.f,a.t0),g=a.tg||{x:38.4,y:10},d=p?Math.hypot(g.x-p[0],g.y-p[1]):6;seg(a.t0,a.t1,a.lob?Math.max(base,.85):clamp(d/M3.SV,.24,.8));}
  else if(a.k==='wait')seg(a.t0,a.t1,a.w!=null?a.w:base);   // livres e penáltis: o marcador espera pelo apito
  else seg(a.t0,a.t1,base);
  T3.push([s0,c3]);});
 const LS=SEG[SEG.length-1];
 const fwd=t=>{if(!LS||t<=0)return Math.max(0,t)*TS;for(const q of SEG)if(q.t1>q.t0&&t>=q.t0-1e-9&&t<=q.t1+1e-9)return q.a+(q.b-q.a)*(t-q.t0)/(q.t1-q.t0);return t>LS.t1?LS.b+(t-LS.t1)*TS:t*TS;};
 const inv=M3.inv=u=>{if(!LS||u<=0)return Math.max(0,u)/TS;for(const q of SEG)if(u<=q.b)return q.b>q.a&&q.t1>q.t0?q.t0+(q.t1-q.t0)*(u-q.a)/(q.b-q.a):q.t0;return LS.t1+(u-LS.b)/TS;};
 const R3=fwd(Rend);
 // ---- quem é quem: cada jogador do lance num boneco (o mesmo boneco enquanto o jogador continuar em pista) ----
 const MAP={};
 const asg=(team,ids)=>{const es=R.ents.filter(e=>e.team===team),gk=es.find(e=>e.gk)||null,fs=es.filter(e=>!e.gk),free=ids.slice(1),left=[];
  MAP[ids[0]]=gk;for(const e of fs){const k=free.find(id=>BYID[id].pid===e.pid);if(k){MAP[k]=e;free.splice(free.indexOf(k),1);}else left.push(e);}
  for(const e of left){const k=free.shift();if(k)MAP[k]=e;}for(const k of free)MAP[k]=null;};
 asg(1,M3.AH);asg(0,M3.AA);
 const ACT={};
 for(const id of [...M3.AH,...M3.AA]){const p=BYID[id],e=MAP[id];p.cel=0;p.up=0;
  if(!e){p.hid=true;p.start=[(p.team?-1:1)*19.2,(p.gk?-1:1)*9.3];continue;}
  p.hid=false;ACT[e.pid]=id;p.start=atK(e,0);
  if(p.pid!==e.pid||p.name!==e.name||p.num!==e.num){p.pid=e.pid;p.name=e.name;p.num=e.num;p.lk=e.lk||0;p.chg=1;}}
 for(const team of [1,0]){const ids=team?M3.AH:M3.AA,S=ids.map(id=>PAV.last(BYID[id].name||'').toUpperCase());
  ids.forEach((id,i)=>{const p=BYID[id];if(p.hid)return;const sur=S.filter(x=>x===S[i]).length>1&&String(p.name).includes(' ')?String(p.name)[0].toUpperCase()+'. '+S[i]:S[i];
   if(p.sur!==sur){p.sur=sur;p.chg=1;}if(p.chg){p.chg=0;M3.tex(p);M3.look(p);}});}
 const pOf=pid=>pid!=null&&ACT[pid]?ACT[pid]:null,eOf=pid=>R.ents.find(e=>e.pid===pid);
 // ---- acontecimentos da bola ----
 EV.length=0;SAVES.length=0;LINES.length=0;M3.FK=[];M3.DRB=[];for(const k in KO)delete KO[k];for(const k in SLOW)delete SLOW[k];
 WIN=-1;GOAL_T=1e9;T0=-.4;let tLast=0;const gkDef=pOf((R.ents.find(e=>e.gk&&e.team!==R.att)||{}).pid);
 const rr=(a,b)=>a+Math.random()*(b-a);
 for(let j=0;j<R.acts.length;j++){const a=R.acts[j],[t0,t1]=T3[j];tLast=t1;
  if(a.k==='move'){const id=pOf(a.o),e=eOf(a.o);if(!id||!e)continue;if(a.fake!=null)M3.FK.push({id,t0,t1,z:Zc(a.fake)});const path=[],af=j===0?atK:at;for(let u=t0;u<t1-.001;u+=.08)path.push([u,...af(e,inv(u))]);path.push([t1,...at(e,a.t1)]);
   const pv=EV[EV.length-1];if(pv&&pv.k==='carry'&&pv.id===id&&Math.abs(pv.t1-t0)<.03){pv.path.push(...path.slice(1));pv.t1=t1;if(H3[j]!=null)pv.hs=H3[j];}
   else EV.push({k:'carry',id,t0,t1,path,hs:H3[j]});}
  else if(a.k==='pass'&&(a.loose||a.f==null)){const to=pOf(a.to),et=eOf(a.to);const dest=et?at(et,a.t1):[0,0];
   // bola que sobra depois de uma defesa (lances reais, V6.80): ninguém a passa, ressalta e vai ter com quem a apanha
   if(a.via){const tm=(t0+t1)/2;EV.push({k:'loose',t0,t1:tm,to:[X(a.via.x),Zc(a.via.y)],by:null});EV.push({k:'loose',t0:tm,t1,to:dest,by:to});}
   else EV.push({k:'loose',t0,t1,to:dest,by:to});}
  else if(a.k==='pass'){const id=pOf(a.f),to=pOf(a.to),et=eOf(a.to);const dest=et?at(et,a.t1):[0,0];
   if(a.via){const tm=(t0+t1)/2;EV.push({k:'pass',id,to:null,t0,t1:tm,dest:[X(a.via.x),Zc(a.via.y)]});EV.push({k:'loose',t0:tm,t1,to:dest,by:to});}
   else EV.push({k:'pass',id,to,t0,t1,dest});}
  else if(a.k==='shot'){const id=pOf(a.f);const tz=a.tg?Zc(a.tg.y):0;const arc=a.lob?1.25:.12,pw=a.near?.6:1;let to;
   // remate pelo meio do lance (lances reais, V6.80): tem o seu desfecho (defendido); o último tem o do lance
   const out=a.out||R.outc;
   if(out==='golo')to=[AD*17.38,a.lob?.5:a.low?.07:rr(.14,.55),clamp(tz,-.7,.7)];
   else if(out==='defesa'){to=[AD*16.45,rr(.25,.6),clamp(tz,-.8,.8)];}
   else{const sd=tz>=0?1:-1;to=a.post?[AD*17.25,rr(.3,.6),sd*.84]:[AD*17.3,rr(.15,.55),sd*rr(1.05,1.6)];}
   EV.push({k:'shot',id,t0,t1,to,p:pw,arc,goal:out==='golo'?1:0,out,lob:!!a.lob,low:!!a.low,near:!!a.near,post:!!a.post});}}
 if(!EV.length)EV.push({k:'stop',t0:0,t1:99});
 // ===== V6.85 · remates de primeira: quem recebe o passe e remata logo já está virado para a baliza com o stick atrás,
 // a bola não pára (a receção curta até M3.PRIC deixa de existir) e vai direta à pá do stick no instante do remate =====
 M3.PRI=[];if(!R.fk&&!R.so)for(let i=1;i<EV.length;i++){const S=EV[i];if(S.k!=='shot'||S.lob||!S.id)continue;let P=EV[i-1],C=null;
  if(P.k==='carry'&&P.id===S.id&&P.t1-P.t0<=M3.PRIC&&i>=2&&EV[i-2].k==='pass'&&EV[i-2].to===S.id){C=P;P=EV[i-2];}
  if(P.k!=='pass'||P.to!==S.id||!P.dest)continue;
  const Q=C?C.path[C.path.length-1].slice(1):P.dest.slice();   // onde está o corpo quando bate na bola (o do lance do jogo)
  let fx=S.to[0]-Q[0],fz=S.to[2]-Q[1];const L=Math.hypot(fx,fz)||1;fx/=L;fz/=L;
  if(C){EV.splice(i-1,1);i--;P.t1=S.t0;}
  // a bola acaba na pá do stick: à frente (F × 0,5) e à direita (Rt × 0,2) de quem remata virado para a baliza
  P.dest=[Q[0]+fx*.5-fz*.2,Q[1]+fz*.5+fx*.2];P.pri=1;S.pri={Q,y:Math.atan2(fz,fx)};M3.PRI.push({id:S.id,a:P.t0-1.4,a2:P.t0-1,b:P.t1,Q,P,S});}
 M3PRI=null;
 // ===== V6.86 · picadinha: a bola sobe logo do stick, passa alta por cima do guarda-redes e cai na baliza (antes saía quase
 // rasteira e passava-lhe pelo corpo); o pico fica onde costuma estar o guarda-redes (1,5 m antes da baliza, entre 30% e 62% do caminho) =====
 for(let i=0;i<EV.length;i++){const S=EV[i];if(S.k!=='shot'||!S.lob)continue;const pv=EV[i-1];
  const Q=pv&&pv.k==='carry'&&pv.path&&pv.path.length?pv.path[pv.path.length-1].slice(1):pv&&pv.dest?pv.dest:[S.to[0]-AD*3,S.to[2]];
  const d=Math.hypot(S.to[0]-Q[0],S.to[2]-Q[1])||3;S.lp=clamp(1-1.5/d,.3,.62);S.arc=(S.out==='golo'?M3.LOBH[0]:M3.LOBH[1])*rr(.95,1.1);}
 // guarda-redes (V6.82): cada remate tem a sua reação (deitar-se, luva, mancha, picadinha) e a bola vai para onde ele não chega
 M3.GKR=[];if(gkDef)EV.forEach((e,i)=>{if(e.k==='shot')M3.gkPlan(e,EV[i-1],gkDef,AD,!!(R.fk||R.so),R);});
 // a bola começa no stick de quem a tem
 // (V6.83) em jogo corrido quem tem a bola já vem a patinar quando o lance abre (antes estava parado e arrancava de repente);
 // nos livres diretos e penáltis fica parado à espera do apito
 if(EV[0].k==='carry'){const P=EV[0].path,q0=P[0];let st=q0.slice(1);
  if(!R.fk&&!R.so&&R.acts[0]&&R.acts[0].k!=='wait'){const qk=P.find(q=>q[0]>=q0[0]+.4)||P[P.length-1],dt=qk[0]-q0[0];
   if(dt>.1){let vx=(qk[1]-q0[1])/dt,vz=(qk[2]-q0[2])/dt;const v=Math.hypot(vx,vz),k=v>4.5?4.5/v:1;vx*=k;vz*=k;
    // pontos de 0,08 em 0,08 s, como o resto do caminho (o alisamento junta vizinhos e dobrava o caminho aqui)
    const pts=[];for(let u=q0[0]-.08;u>T0-1e-6;u-=.08){const b=q0[0]-u;pts.unshift([u,clamp(q0[1]-vx*b,-19.2,19.2),clamp(q0[2]-vz*b,-9.3,9.3)]);}
    if(pts.length){if(pts[0][0]>T0+1e-6)pts.unshift([T0,...pts[0].slice(1)]);else pts[0][0]=T0;st=pts[0].slice(1);P.unshift(...pts);BYID[EV[0].id].start=st;EV[0].t0=T0;}}}
  if(EV[0].t0>T0){P.unshift([T0,...st]);EV[0].t0=T0;}}
 {const e=EV.find(x=>x.id),p=e?BYID[e.id]:null;M3B0=p?[p.start[0]+AD*.6,.036,p.start[1]]:[0,.036,0];}
 // ---- desfecho ----
 // festejos (V6.81): o estilo depende do golo (o jogo diz o contexto em R.cel)
 const CS=M3.CS=M3.celStyle(R);M3.ng=0;
 let tail=1.8;const last=EV[EV.length-1];const by0={};
 if(last&&last.k==='shot'){const t1=last.t1;
  if(R.outc==='golo'){WIN=R.att;GOAL_T=t1;const z=last.to[2];EV.push({k:'net',t0:t1,t1:t1+.2,to:[AD*17.98,last.to[1]*.85,z*1.08]});
   M3REST=[AD*17.86,z*.7];EV.push({k:'rest',t0:t1+.2,t1:99});tail=CS?CS.tail:4.4;}
  else if(R.outc==='defesa'&&R.fk){const P=R.after?[X(R.after.x),Zc(R.after.y)]:[AD*13.5,rr(-2.5,2.5)];
   // livre direto ou penálti defendido: os outros estão longe, na área do outro meio-campo; a bola fica solta junto à baliza
   EV.push({k:'loose',t0:t1,t1:t1+.9,to:P,by:null});EV.push({k:'stop',t0:t1+.9,t1:99});tail=2.1;}
  else if(R.outc==='defesa'){const P=R.after?[X(R.after.x),Zc(R.after.y)]:[AD*13.5,rr(-2.5,2.5)];
   let by=null,bd=1e9,bq=null;for(const id of [...M3.AH,...M3.AA]){const p=BYID[id];if(p.hid||p.gk||p.team===R.att)continue;const e=eOf(p.pid),q=e?at(e,Rend):p.start,d=Math.hypot(q[0]-P[0],q[1]-P[1]);if(d<bd){bd=d;by=id;bq=q;}}
   // o defesa vai buscar a bola a patinar (≈6,5 m/s), sem ser puxado de repente até ela
   const tl=clamp(bd/6.5,.55,1.6);
   EV.push({k:'loose',t0:t1,t1:t1+tl,to:P,by});
   if(by){const P2=[P[0]-AD*2.6,P[1]*.6];EV.push({k:'carry',id:by,t0:t1+tl,t1:t1+tl+1.05,path:[[t1+tl,P[0]-AD*.5,P[1]],[t1+tl+1.05,...P2]]});by0[by]=[t1,bq,t1+tl,P,P2];}
   EV.push({k:'stop',t0:t1+tl+1.05,t1:99});tail=tl+1.55;}
  else{const z=last.to[2],s=z>=0?1:-1;
   EV.push({k:'loose',t0:t1,t1:t1+.6,to:Math.abs(z)<.9?[AD*14.2,s*rr(2,3.5)]:[AD*19.15,s*rr(1.8,2.8)],by:null});
   EV.push({k:'stop',t0:t1+.6,t1:99});tail=1.9;}}
 else EV.push({k:'stop',t0:tLast,t1:99});
 // desempate decidido por uma defesa (ou remate falhado): festeja a equipa do guarda-redes, sem golo no marcador (M3.ng)
 if(CS&&CS.st==='defesa'&&last&&last.k==='shot'){WIN=1-R.att;GOAL_T=last.t1;M3.ng=1;tail=CS.tail;}
 EV.forEach((e,i)=>{e.i=i;e.team=e.id?BYID[e.id].team:undefined;});
 // caminho de quem leva a bola: suavizado nas curvas e seguido à letra (M3EX), a entrar devagar quando recebe a bola
 // quem leva a bola patina a velocidade certa (sem os acelerões de cada troço da pista 2D) até travar para rematar
 for(const e of EV)if(e.k==='carry'&&e.path.length>2){const P=e.path,tb=e.hs!=null?e.hs:P[P.length-1][0];let n1=P.findIndex(q=>q[0]>=tb-1e-6);if(n1<0)n1=P.length-1;
  // parado no início (à espera do apito nos livres): a corrida só começa quando ele arranca
  let i0=0;while(i0+1<n1&&Math.hypot(P[i0+1][1]-P[0][1],P[i0+1][2]-P[0][2])<.02)i0++;if(n1-i0<2)continue;
  const L=[0];for(let i=i0+1;i<=n1;i++)L.push(L[L.length-1]+Math.hypot(P[i][1]-P[i-1][1],P[i][2]-P[i-1][2]));const tot=L[n1-i0],ta=P[i0][0],tz=P[n1][0];if(tot<.3||tz-ta<.2)continue;
  const Q=[];for(let i=i0+1;i<n1;i++){const sT=tot*(P[i][0]-ta)/(tz-ta);let k=1;while(k<n1-i0&&L[k]<sT)k++;const u=(sT-L[k-1])/((L[k]-L[k-1])||1),A=P[i0+k-1],B=P[i0+k];Q.push([P[i][0],A[1]+(B[1]-A[1])*u,A[2]+(B[2]-A[2])*u]);}
  for(let i=i0+1;i<n1;i++)P[i]=Q[i-i0-1];}
 for(const e of EV)if(e.k==='carry'){let P=e.path;for(let k=0;k<2;k++)P=P.map((q,i)=>i===0||i===P.length-1?q:[q[0],P[i-1][1]*.25+q[1]*.5+P[i+1][1]*.25,P[i-1][2]*.25+q[2]*.5+P[i+1][2]*.25]);e.path=P;e.f=trk(P);}
 // quem recebe a bola vai até ao caminho a patinar, sem esticões (V6.83: antes ia a 7,5 m/s logo no 1.º instante e
 // parecia dar um salto): a diferença entre onde está e o caminho desaparece aos poucos (0,3–0,7 s, com arranque suave)
 M3EX=(p,t,e,s)=>{if(e.k!=='carry'||e.id!==p.id||!e.f)return null;const P=e.f(t);if(e.t0<=T0+.001)return P;
  if(!e.o3||t<e.o3.t-1e-6){const P0=e.f(t),dx=s.x-P0[0],dz=s.z-P0[1],d=Math.hypot(dx,dz);e.o3={t,dx,dz,tau:clamp(d/1.1,.3,.7)};}
  const w=1-sm((t-e.o3.t)/e.o3.tau);return w<=0?P:[P[0]+e.o3.dx*w,P[1]+e.o3.dz*w];};
 // (V6.85) quem remata de primeira vai para o seu caminho do lance do jogo e segue-o à letra no último segundo antes do
 // remate (antes ia para um ponto e nos contra-ataques chegava tarde: a bola passava-lhe ao lado)
 // (caminho alisado: o da pista 2D tem pequenos saltos de ponto para ponto)
 if(M3.PRI.length){const ex=M3EX,trk0=(id,t)=>{const k=(KO[id]||[]).find(q=>t>=q.a&&t<=q.b);return k?k.f(t):null;},
  trkAt=M3.trkS=(id,t)=>{let x=0,z=0;const W=[1,2,3,2,1];for(let k=-2;k<=2;k++){const P=trk0(id,t+k*.08);if(!P)return trk0(id,t);x+=P[0]*W[k+2];z+=P[1]*W[k+2];}return [x/9,z/9];};
  M3PRI=(id,t)=>{for(const o of M3.PRI)if(o.id===id&&t>=o.a&&t<=o.b)return trkAt(id,Math.min(t+.12,o.b));return null;};
  // a entrada no caminho respeita onde está e a velocidade que traz (sem esticões): a diferença desaparece em 0,45–0,9 s
  M3EX=(p,t,e,s)=>{const r=ex(p,t,e,s);if(r)return r;const o=M3.PRI.find(q=>q.id===p.id&&t>=q.a2-.05&&t<=q.b);if(!o)return null;
   if(t<o.a2){o.ps=[s.x,s.z,t];return null;}const P=trkAt(p.id,t);if(!P)return null;
   if(!o.o3||t<o.o3.t-1e-6){const dx=s.x-P[0],dz=s.z-P[1],A=trkAt(p.id,t-.02)||P,B=trkAt(p.id,t+.02)||P;let vx=(B[0]-A[0])/.04,vz=(B[1]-A[1])/.04;
    if(o.ps&&t-o.ps[2]>1e-4){vx=(s.x-o.ps[0])/(t-o.ps[2])-vx;vz=(s.z-o.ps[1])/(t-o.ps[2])-vz;}else{vx=0;vz=0;}
    o.o3={t,dx,dz,vx,vz,tau:clamp(Math.hypot(dx,dz)/1.1+.3,.45,.9)};}
   const u=t-o.o3.t,w=1-sm(u/o.o3.tau);return w<=0?P:[P[0]+(o.o3.dx+o.o3.vx*u)*w,P[1]+(o.o3.dz+o.o3.vz*u)*w];};}
 SWING.length=0;for(const e of EV)if(e.k==='pass'||e.k==='shot')SWING.push({id:e.id,lob:!!e.lob,ws:e.t0-(e.k==='shot'?(e.lob?M3.LOBW:e.pri?M3.WUP:M3.WU):.2),st:e.t0,fe:e.t0+(e.k==='shot'?.26:.16),p:e.k==='shot'?(e.p||1):.42});
 CARRY.length=0;for(const e of EV)if(e.k==='carry')CARRY.push([e.id,e.t0,e.t1]);
 // (V6.85) quem remata fica virado para onde vai a bola enquanto prepara o remate e bate na bola
 M3.SHY=EV.filter(e=>e.k==='shot'&&e.id).map(e=>{const pv=EV[EV.indexOf(e)-1],c=!e.pri&&pv&&pv.k==='carry'&&pv.id===e.id&&pv.path&&pv.path.length;
  const Q=c?pv.path[pv.path.length-1]:null;   // depois de conduzir: vira-se a partir de onde acaba a condução
  return {id:e.id,ws:e.t0-(e.pri?M3.WUP:M3.WU),st:e.t0,fe:e.t0+.26,to:e.to,y:e.pri?e.pri.y:c?Math.atan2(e.to[2]-Q[2],e.to[0]-Q[1]):null,pri:!!e.pri,c:!!c};});
 // a bola que leva no stick acompanha a viragem (no fim da preparação está à frente, na pá do stick do remate)
 M3STK=(id,t,y)=>{if(M3.TURN!==2)return null;const s=M3.SHY.find(o=>o.c&&o.id===id&&t>=o.ws-.15&&t<=o.st+.02);if(!s)return null;
  const u=sm((t-s.ws+.15)/(s.st-s.ws+.15));let d=s.y-y;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;return [y+d*u,u];};
 M3.tEnd=tLast+tail;T1=M3.tEnd+.6;N=Math.round((T1-T0)/DT)+1;
 // ---- caminhos de quem não tem a bola: os da pista 2D; depois do lance ficam onde estão ----
 for(const id of [...M3.AH,...M3.AA]){const p=BYID[id];if(p.gk)continue;
  if(p.hid){KO[id]=[{a:T0,b:T1,f:trk([[T0,...p.start],[T1,...p.start]])}];continue;}
  const e=eOf(p.pid),K=[[T0,...p.start]];for(let u=0;u<R3;u+=.1)K.push([u,...atK(e,inv(u))]);const lp=at(e,Rend);K.push([R3+.001,...lp],[T1,...lp]);
  if(by0[id]){const [ts,q0,ta,P,P2]=by0[id];KO[id]=[{a:T0,b:ts,f:trk(K)},{a:ts,b:T1,f:trk([[ts,...q0],[ta,P[0]-AD*.5,P[1]],[ta+1.05,...P2],[T1,...P2]])}];}
  else KO[id]=[{a:T0,b:T1,f:trk(K)}];}
 // ---- golo: festejos variados (V6.81) — caminho e gesto do marcador, colegas, quem sofreu ----
 if(WIN>=0&&CS)M3.celPaths(CS,last,AD);
 for(const [t,x] of R.lines||[])LINES.push([fwd(t),x]);if(R.fin)LINES.push([(last&&last.k==='shot'?last.t1:tLast)+.02,R.fin]);
 M3.dribles();
 CROWDU.uWS.value=WIN===0?0:1;
 // (V6.85) remates de primeira: a bola vai à pá do stick no sítio onde o corpo vai estar (caminho alisado) e o corpo vira-se para o alvo
 for(const o of M3.PRI||[]){const Q=M3.trkS(o.id,o.b);if(!Q)continue;let fx=o.S.to[0]-Q[0],fz=o.S.to[2]-Q[1];const L=Math.hypot(fx,fz)||1;fx/=L;fz/=L;
  o.Q=Q;o.P.dest=[Q[0]+fx*.5-fz*.2,Q[1]+fz*.5+fx*.2];o.S.pri.y=Math.atan2(fz,fx);const h=(M3.SHY||[]).find(q=>q.id===o.id&&Math.abs(q.st-o.S.t0)<1e-6);if(h)h.y=o.S.pri.y;}
 // ---- simular e acertar o resto (árbitros, treinadores, rede) ----
 simulate();
 for(const p of PL)if(p.ref&&p.o&&p.o.full){p.o.tr=P5.track(p);p.o.lt=null;p.o.yaw=null;p.o.lb=null;}
 P5.stop15=0;for(const o of P5.coach||[]){o.lt=null;o.yaw=null;}
 for(const n of P5.nets||[])if(n.dirty){n.geo.attributes.position.array.set(n.rest);n.geo.attributes.position.needsUpdate=true;n.dirty=false;}
 P5.hit=null;if(WIN>=0&&!M3.ng&&P5.nets){let th=GOAL_T,best=-1;for(let t=GOAL_T-.2;t<GOAL_T+1.2;t+=.01){const b=ballRaw(t),d=Math.abs(b[0])-17.3;if(d>best){best=d;th=t;}}
  const hb=ballRaw(th);P5.hit={t:th,net:P5.nets.find(n=>Math.sign(hb[0])===n.s),p:[hb[0]-Math.sign(hb[0])*17.3,hb[1],hb[2]]};}
 for(const p of PL)if(p.o&&p.o.mx){p.o.cur=null;try{p.o.mixer.stopAllAction();}catch(e){}}
 // marcador e aviso de golo
 const gb=M3S('#goal .n b'),gs=M3S('#goal .n small'),gg=M3S('#goal .g');if(gb)gb.textContent=R.gWho||'';if(gs)gs.textContent=R.gSub||'';if(gg)gg.textContent=R.gBig||'GOLO!';
 return {TS,tEnd:M3.tEnd,goal:WIN>=0,goalT:GOAL_T};};
// marcador do 3D: o resultado e o relógio do lance (o golo conta a partir do momento em que entra)
hud=(prev=>function(t,rep){prev(t,rep);const R=M3.R;if(!R)return;const g=WIN>=0&&!M3.ng&&(rep||t>=GOAL_T);
 // desempate por penáltis: o resultado do jogo fica parado e o relógio dá lugar aos penáltis marcados (PEN 2–1)
 if(R.so){$('sc').textContent=R.sc[0]+' – '+R.sc[1];$('clk').textContent='PEN '+(R.so[0]+(g&&WIN===1?1:0))+'–'+(R.so[1]+(g&&WIN===0?1:0));return;}
 const a=R.sc[0]+(g&&WIN===1?1:0),b=R.sc[1]+(g&&WIN===0?1:0);$('sc').textContent=a+' – '+b;
 const s=Math.round(R.min*60+M3.inv(Math.max(0,rep?Math.min(t,GOAL_T):t)));$('clk').textContent=String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');})(hud);
// ---- passar o lance: lance inteiro na câmara TV e, nos golos, a repetição em câmara lenta ----
M3.st=null;
// (V6.83) a jogada passa um pouco mais devagar do que o tempo real (M3.RATE), para se ver bem quem passa e quem remata;
// o festejo e a repetição ficam como estavam, e o relógio do jogo não muda
M3.RATE=.85;
M3.play=o=>new Promise(res=>{o=o||{};const r=o.rate||M3.RATE||1,g=WIN>=0?Math.min(M3.tEnd,GOAL_T+.3):M3.tEnd;
 const segs=g<M3.tEnd-.01?[{a:-.3,b:g,r},{a:g,b:M3.tEnd,r:1}]:[{a:-.3,b:M3.tEnd,r}];
 if(WIN>=0&&o.rep!==false&&!(M3.R&&M3.R.noRep))segs.push({a:Math.max(-.3,GOAL_T-2.6),b:GOAL_T+.9,r:.5,rep:1});
 VIEW.k='all';VIEW.z=1;M3.st={segs,c:0,seg:-1,res,last:performance.now()};requestAnimationFrame(M3.loop);});
M3.loop=now=>{const S=M3.st;if(!S)return;const dt=clamp((now-S.last)/1000,0,.05);S.last=Math.max(S.last,now);S.c+=dt;
 let c=S.c,i=0;const Q=S.segs;while(i<Q.length&&c>(Q[i].b-Q[i].a)/Q[i].r){c-=(Q[i].b-Q[i].a)/Q[i].r;i++;}
 if(i>=Q.length){M3.stop();return;}
 const q=Q[i],t=q.a+c*q.r;
 if(i!==S.seg){if(S.seg>=0&&q.rep){$('flash').classList.add('on');requestAnimationFrame(()=>requestAnimationFrame(()=>$('flash').classList.remove('on')));}S.seg=i;}
 try{frame(t,camAt(q.rep?'rep':'all',t));hud(t,!!q.rep);}catch(e){console.error(e);M3.stop();return;}
 requestAnimationFrame(M3.loop);};
M3.stop=()=>{const S=M3.st;if(!S)return;M3.st=null;const nm=$('nm');if(nm)nm.style.opacity=0;S.res();};
M3.busy=()=>!!M3.st;
// imagem escondida para os programas da placa gráfica ficarem feitos antes do 1.º lance
// para os testes e afinações: zonas de cor dos bonecos (MXZ jogadores, MXG guarda-redes) e bonecos (MX)
M3.U={MXG,MXZ,MX};
M3.warm=()=>{try{frame(.5,camAt('all',.5));}catch(e){console.error(e);}};
M3.resize=()=>{try{resize();}catch(e){}};
// para os testes: o que o lance carregado tem (quem é quem, bola, festejos)
M3.dbg=()=>({drb:(M3.DRB||[]).map(d=>({...d})),fk:(M3.FK||[]).slice(),gkr:(M3.GKR||[]).map(g=>({...g})),shots:EV.filter(e=>e.k==='shot').map(e=>({t0:e.t0,t1:e.t1,to:e.to.slice(),out:e.out,lob:e.lob})),fans:[FANS.HOME,FANS.AWAY],ev2:EV.map(e=>({k:e.k,t0:e.t0,t1:e.t1,id:e.id})),SW:SWING.slice(),WIN,GOAL_T,T0,T1,ids:[...M3.AH,...M3.AA],ball:t=>ballRaw(t),pos:(id,t)=>basePos(BYID[id],t),p:id=>{const q=BYID[id];return {team:q.team,gk:!!q.gk,hid:!!q.hid,cel:q.cel,name:q.name,num:q.num,sur:q.sur};},TEAM:[{...TEAM[0]},{...TEAM[1]}],ev:EV.map(e=>e.k+':'+(e.id||'')+':'+e.t0.toFixed(2)+'-'+e.t1.toFixed(2))});
// ===== V6.82 · guarda-redes: reage a cada remate (deita-se para o lado, luva, mancha, picadinha) =====
// Antes ficava parado ao meio e a bola entrava ao lado dele (nos penáltis parecia desviar-se). Agora cada remate tem
// uma reação e a bola vai para onde ele não chega (golo) ou para onde ele está (defesa).
M3.GKR=[];
// e = remate, pv = acontecimento anterior (de onde sai a bola), gid = guarda-redes que defende, fk = livre direto ou penálti
M3.gkPlan=(e,pv,gid,AD,fk,R)=>{const rr=(a,b)=>a+Math.random()*(b-a);
 const fr=pv?(pv.k==='carry'?pv.path[pv.path.length-1].slice(1):(pv.dest||pv.to||[0,0])):[0,0];
 const gz=clamp((fr[1]||0)*.25,-.65,.65),to=e.to,out=e.out;   // gz = onde o guarda-redes está (acompanha a bola)
 const side=Math.abs(to[2]-gz)>.12?Math.sign(to[2]-gz):(Math.random()<.5?-1:1);
 let k=null,s=side,ts=e.t0+.07,sv=0;const near=e.near&&!fk&&e.t1-e.t0<.3;   // de muito perto: sem tempo para ir ao chão
 // 18/12/2026 (vídeo Sporting 2–4 FC Porto): os guarda-redes não deitam o corpo; atiram as caneleiras para o lado ('lado',
 // sentados na anca, tronco direito), abrem a perna até ao poste ('abre'), sobem a luva ('luva') ou fecham-se ('mancha')
 const dropT=()=>Math.max(e.t0+.04,e.t1-.34);
 if(out==='golo'){
  if(e.lob){k='picada';ts=e.t0+.12;sv=1;}                                                   // picadinha: levanta-se e a bola passa por cima
  else if(near){k='nada';sv=1;ts=e.t1-.15;to[2]=clamp(gz+side*rr(.42,.7),-.72,.72);}   // de muito perto: só um reflexo, tarde
  else{const r=Math.random();
   if(fk?r<.5:r<.3){k='lado';s=-side;ts=fk?e.t0-.05:dropT();to[2]=clamp(gz+side*rr(.38,.62),-.72,.72);to[1]=rr(.08,.55);}   // caneleiras para o lado errado: a bola entra do outro
   else if(fk?r<.78:r<.58){k='lado';ts=dropT();to[2]=side*rr(.6,.74);to[1]=rr(.74,.9);}                                    // vai bem ao chão, mas a bola entra por cima, ao ângulo
   else if(r<.8){k='abre';ts=dropT();to[2]=clamp(gz+side*rr(.1,.24),-.72,.72);to[1]=rr(.04,.08);}                         // abre a perna e a bola passa entre as pernas
   else{k='luva';sv=1;ts=e.t0+.08;to[2]=side*rr(.62,.74);to[1]=rr(.05,.13);}}}                                              // vai com a luva, a bola entra rasteira
 else if(out==='defesa'){to[0]=AD*16.45;
  if(e.lob){k='luva';sv=1;to[1]=rr(.78,.95);to[2]=clamp(gz+side*rr(0,.3),-.8,.8);}
  else if(near){k='mancha';sv=1;to[1]=rr(.15,.5);to[2]=clamp(gz+side*rr(0,.25),-.8,.8);}
  else{const r=Math.random();
   if(r<(fk?.5:.4)){k='lado';ts=dropT();to[1]=rr(.06,.3);to[2]=clamp(gz+side*rr(.45,.8),-.8,.8);}                         // caneleiras para o lado: a bola bate nas caneleiras
   else if(r<(fk?.72:.6)){k='abre';ts=dropT();to[1]=rr(.04,.14);to[2]=clamp(gz+side*rr(.5,.85),-.8,.8);}                  // abre a perna até ao poste
   else if(r<(fk?.86:.82)){k='luva';sv=1;to[1]=rr(.55,.85);to[2]=clamp(gz+side*rr(.25,.6),-.8,.8);}                        // defesa alta com a luva, de joelhos
   else{k='mancha';sv=1;to[1]=rr(.15,.45);to[2]=clamp(gz+side*rr(0,.25),-.8,.8);}}}                                        // fecha-se e a bola bate-lhe no corpo
 else if(Math.random()<.55){k=Math.random()<.6?'lado':'abre';ts=Math.max(e.t0+.1,e.t1-.3);s=Math.sign(to[2])||side;}   // ao lado ou ao poste: vai ao chão tarde
 // finta ao guarda-redes (V6.83): no golo ele vai para o lado da finta e a bola entra do outro; na defesa não se deixa enganar
 const fm=M3.FK.find(f=>f.id===e.id&&f.t1<=e.t0+.08&&f.t1>e.t0-1.5);
 if(fm&&!e.lob){const fs=Math.sign(fm.z-gz)||1,tc=fm.t1-Math.min(.42,(fm.t1-fm.t0)*.45);sv=0;M3.DRB.push({id:e.id,def:gid,tc,w:[AD*16.4,fm.z],a:.4});
  if(out==='golo'){k='lado';s=fs;ts=tc-.24;to[2]=clamp(-fs*rr(.35,.62),-.72,.72);to[1]=rr(.06,.35);}
  else if(out==='defesa'){k='lado';s=-fs;ts=Math.max(e.t0-.08,e.t1-.32);to[1]=rr(.05,.2);to[2]=clamp(-fs*rr(.45,.8),-.8,.8);}
  else{k='lado';s=fs;ts=tc-.24;}}
 if(!k)return;
 if(sv)SAVES.push({id:gid,t:e.t1});
 const P={lado:[0,0,.3],abre:[0,0,.28],estica:[1.38,.06,.3],luva:[.14,.06,.22],mancha:[0,0,.2],picada:[0,0,.25],nada:[.6,.05,.16]}[k];
 M3.GKR.push({id:gid,k,s,ts,tc:e.t1,A:P[0],sl:P[1],td:P[2],out});};
// deitado, o stick não pode entrar no chão: roda à volta da mão até a ponta ficar no chão
M3.stickFloor=o=>{const st=o.stick,B=st.position.clone(),H=wp(o.B.hand_r);if(B.y>=.03)return;const d=H.clone().sub(B),L=d.length(),dy=H.y-.03;
 const hz=new V3(B.x-H.x,0,B.z-H.z),hl=hz.length();if(hl<1e-4)hz.set(1,0,0);else hz.divideScalar(hl);
 const NB=dy>=L?H.clone().add(new V3(0,-L,0)):H.clone().add(hz.multiplyScalar(Math.sqrt(L*L-dy*dy))).add(new V3(0,-dy,0));
 st.quaternion.premultiply(new Q4().setFromUnitVectors(d.normalize(),H.clone().sub(NB).normalize()));st.position.copy(NB);st.updateMatrixWorld(true);};
// caneleiras para o lado ('lado'): senta-se na anca do lado da bola, as duas pernas deitadas no chão uma em cima da outra
// ao longo da linha da baliza, tronco direito, luva no alto junto ao poste; abrir a perna ('abre'): a perna do lado da bola
// estica-se no chão até ao poste, a outra fica de joelhos. u = 0 (de joelhos) … 1 (no chão)
M3.GKL={lado:{pel:[.14,-.04,.16],ro:.4,lean:.1,f1:[1.02,.06,.09],f2:[.92,.12,.27]},abre:{pel:[.2,0,.28],ro:.12,lean:.05,f1:[1.05,.14,.08]}};
M3.gkLegs=(o,g,u,F,Rt,sR)=>{const B=o.B,U=new V3(0,1,0),base=wp(o.grp),C=M3.GKL[g.k],lado=g.k==='lado';
 const toW=v=>base.clone().add(Rt.clone().multiplyScalar(v[0])).add(F.clone().multiplyScalar(v[1])).add(new V3(0,v[2],0));
 const S=sR>0?'r':'l',O=sR>0?'l':'r';
 const f0={l:wp(B.foot_l),r:wp(B.foot_r)},k0={l:wp(B.calf_l),r:wp(B.calf_r)};
 const pel=B.pelvis,P0=wp(pel),P1=toW([sR*C.pel[0],C.pel[1],C.pel[2]]),PW=P0.clone().lerp(P1,u),dP=PW.clone().sub(P0);
 const pl=PW.clone();pel.parent.worldToLocal(pl);pel.position.copy(pl);pel.updateMatrixWorld(true);
 bend(pel,F.clone(),-sR*C.ro*u);
 const sp=sR*(C.ro-C.lean)*u*.5;bend(B.spine_01,F.clone(),sp);bend(B.spine_02,F.clone(),sp);
 const leg=(L,T,pole)=>ik2(B['thigh_'+L],B['calf_'+L],B['foot_'+L],T,pole);
 if(lado){
  leg(S,f0[S].clone().add(dP).lerp(toW([sR*C.f1[0],C.f1[1],C.f1[2]]),u),k0[S].clone().add(dP).lerp(toW([sR*.5,1.2,.3]),u));
  leg(O,f0[O].clone().add(dP).lerp(toW([sR*C.f2[0],C.f2[1],C.f2[2]]),u),k0[O].clone().add(dP).lerp(toW([sR*.5,1.2,.55]),u));}
 else{leg(S,f0[S].clone().add(dP).lerp(toW([sR*C.f1[0],C.f1[1],C.f1[2]]),u),k0[S].clone().add(dP).lerp(toW([sR*.5,.6,1.2]),u));
  leg(O,f0[O],k0[O].clone().add(dP).add(F.clone().multiplyScalar(.3)));}
 // luva: do lado dela sobe junto ao poste até à altura da bola (nos golos por cima fica curta); do outro lado fica no alto, aberta
 const b=ballRaw(g.tc),bh=b[1],high=g.out==='golo'&&bh>.6;
 const gl=sR<0?[sR*.78,.22,clamp(high?bh-.3:bh+.1,.3,.85)]:[-.55,.25,.82];
 const h=B.hand_l,q0=h.quaternion.clone();
 ik2(B.upperarm_l,B.lowerarm_l,h,wp(h).lerp(toW(gl),u),toW([-.95,-.3,.6]));
 const q1=h.quaternion.clone();M3.handTo(o,'l',U.clone().multiplyScalar(.8).add(Rt.clone().multiplyScalar(-.35)),F.clone());
 h.quaternion.slerpQuaternions(q1,h.quaternion.clone(),u);h.updateMatrixWorld(true);};
M3.gkAt=(p,t)=>{let g=null;for(const x of M3.GKR)if(x.id===p.id&&t>=x.ts-.01)g=x;return g;};
pose=(prev=>function(p,t){const o=p.o;
 if(!p.gk||!o||!o.mx||p.hid)return prev(p,t);
 o.grp.rotation.x=0;o.grp.rotation.z=0;prev(p,t);
 const g=MX.ok?M3.gkAt(p,t):null;if(!g)return;
 // levanta-se: depressa se a equipa dele festeja (defesa decisiva), devagar se sofreu golo
 const win=WIN>=0&&WIN===p.team,gl=g.out==='golo';
 const chao=g.k==='estica'||g.k==='lado'||g.k==='abre',tu=g.tc+(win?.25:gl?.95:chao?.6:.45),te=tu+(chao?.6:.35);
 const u=sm((t-g.ts)/g.td)*(1-sm((t-tu)/(te-tu)));if(u<=0)return;
 const yaw=Math.PI/2-o.grp.rotation.y,F=new V3(Math.cos(yaw),0,Math.sin(yaw)),Rt=new V3(-F.z,0,F.x),sR=Math.sign(Rt.z*g.s)||1;
 if(g.k==='lado'||g.k==='abre'){M3.gkLegs(o,g,u,F,Rt,sR);
  if(o.rel&&o.stick){const M=o.B.hand_r.matrixWorld.clone().multiply(o.rel),P=new V3(),Q=new Q4(),S=new V3();M.decompose(P,Q,S);o.stick.position.copy(P);o.stick.quaternion.copy(Q);o.stick.updateMatrixWorld(true);M3.stickFloor(o);}
  return;}
 // deitado: o braço da luva fica esticado por cima da cabeça (antes de rodar o corpo; depois fica junto ao chão)
 if(g.k==='estica'){const B=o.B,base=wp(o.grp);
  const T=base.clone().add(Rt.clone().multiplyScalar(sR*.42)).add(F.clone().multiplyScalar(.2)).add(new V3(0,1.3,0));
  const pole=base.clone().add(Rt.clone().multiplyScalar(sR*.2)).add(F.clone().multiplyScalar(-.4)).add(new V3(0,1.1,0));
  ik2(B.upperarm_l,B.lowerarm_l,B.hand_l,wp(B.hand_l).lerp(T,u),pole);}
 // o corpo roda de lado à volta do joelho desse lado e escorrega para a bola
 const a=sR*g.A*u,px=-sR*.2;
 const qY=new Q4().setFromAxisAngle(new V3(0,1,0),Math.PI/2-yaw),qR=new Q4().setFromAxisAngle(new V3(0,0,1),a);
 const off=new V3(px*(1-Math.cos(a)),-px*Math.sin(a),0).applyQuaternion(qY);
 o.grp.quaternion.copy(qY).multiply(qR);o.grp.position.add(off).add(Rt.clone().multiplyScalar(sR*g.sl*u));o.grp.updateMatrixWorld(true);
 if(o.rel&&o.stick){const M=o.B.hand_r.matrixWorld.clone().multiply(o.rel),P=new V3(),Q=new Q4(),S=new V3();M.decompose(P,Q,S);o.stick.position.copy(P);o.stick.quaternion.copy(Q);o.stick.updateMatrixWorld(true);M3.stickFloor(o);}
 if(o.blob)o.blob.position.set(o.grp.position.x,.004,o.grp.position.z);
})(pose);
// ===== guarda-redes novo (18/12/2026, Tripo + Mixamo): de joelhos pela animação «Kneeling», tronco inclinado para a frente,
// luva livre aberta ao lado (a placa virada para a bola) e stick deitado no chão a tapar o espaço entre as caneleiras =====
// M3.GKN: lean = inclinação do tronco (rad); glove = luva livre; blade/grip = ponta do stick e mão do stick ([lado, frente, altura], m)
M3.GKN={lean:.25,glove:[-.56,.3,.52],blade:[-.2,.42,.03],grip:[.44,.16,.34]};
// o boneco tem buracos pequenos nos olhos: com as duas faces desenhadas (as de dentro escuras) vê-se o olho escuro e não o fundo
MX.gkMat=(f=>(map,p)=>{const m=f(map,p),ob=m.onBeforeCompile;m.side=THREE.DoubleSide;
 m.onBeforeCompile=s=>{ob(s);s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>','if(!gl_FrontFacing)diffuseColor.rgb*=.05;\n#include <roughnessmap_fragment>');};return m;})(MX.gkMat);
// eixos da mão em pose em T: direção dos dedos (f) e frente da placa da luva (n), no referencial do osso
M3.gkAx=o=>{if(o.gkAx)return o.gkAx;const sv=o.bl.map(b=>[b.quaternion.clone(),b.position.clone()]);
 for(const b of o.bl){b.quaternion.copy(b.userData.q0);b.position.copy(b.userData.p0);}o.root.updateMatrixWorld(true);
 const fw=new V3(0,0,1).applyQuaternion(o.root.getWorldQuaternion(new Q4())),ax={};
 for(const s of ['l','r']){const h=o.B['hand_'+s],Qi=h.getWorldQuaternion(new Q4()).invert();
  ax[s]={f:wp(o.B['middle_01_'+s]).sub(wp(h)).normalize().applyQuaternion(Qi),n:fw.clone().applyQuaternion(Qi)};}
 o.bl.forEach((b,i)=>{b.quaternion.copy(sv[i][0]);b.position.copy(sv[i][1]);});o.root.updateMatrixWorld(true);return o.gkAx=ax;};
M3.handTo=(o,s,fW,nW)=>{const A=M3.gkAx(o)[s],h=o.B['hand_'+s];
 const bas=(f,n)=>{f=f.clone().normalize();n=n.clone().sub(f.clone().multiplyScalar(n.dot(f))).normalize();
  return new Q4().setFromRotationMatrix(new THREE.Matrix4().makeBasis(f,n,f.clone().cross(n)));};
 const Qw=bas(fW,nW).multiply(bas(A.f,A.n).invert());
 h.quaternion.copy(h.parent.getWorldQuaternion(new Q4()).invert().multiply(Qw));h.updateMatrixWorld(true);};
actionOf=(prev=>function(p,t){const a=prev(p,t);if(!p.gk||!a||!a.stick||!(p.o&&p.o.mx&&MX.CLIP.kneel))return a;
 const G=M3.GKN;a.stick={b:G.blade.slice(),t:G.grip.slice(),bl:0};return a;})(actionOf);
// V6.87: na defesa decisiva do desempate o guarda-redes que defendeu levanta-se (antes ficava de joelhos a festejar)
M3.gkUp=(p,t)=>{const S=M3.CS;if(!S||S.st!=='defesa'||WIN<0||p.team!==WIN||p.id!==S.sc)return 0;return sm((t-GOAL_T-.45)/.6);};
MX.gkPose=(prev=>(p,t)=>{const o=p.o;if(!MX.CLIP.kneel&&MXB.kneel){const n=new Set(o.bl.map(b=>b.name)),c=MX.fbx(MXB.kneel).animations[0];
  c.tracks=c.tracks.filter(x=>n.has(x.name.split('.')[0]));MX.CLIP.kneel=c;}
 if(!MX.CLIP.kneel)return prev(p,t);
 const B=o.B,bl=o.bl,pl=o.root,G=M3.GKN,sv=saveAmt(p,t);
 for(let i=0;i<bl.length;i++){o.sq[i].copy(bl[i].quaternion);o.sp[i].copy(bl[i].position);}
 const c=MX.CLIP.kneel;let a=o.act.kneel;if(!a)a=o.act.kneel=o.mixer.clipAction(c);
 o.mixer.stopAllAction();a.play();a.time=(t+(p.team?0:1.7))%c.duration;o.mixer.update(0);o.cur=null;
 const H=B.pelvis;H.position.x=H.userData.p0.x;H.position.z=H.userData.p0.z;// sem andar: o jogo é que põe o guarda-redes no sítio
 const k=Math.max(sm(sv*1.15),M3.gkUp(p,t));for(let i=0;i<bl.length;i++){const b=bl[i];b.quaternion.slerp(o.sq[i],k);b.position.lerp(o.sp[i],k);}
 pl.updateMatrixWorld(true);
 const yaw=yawOf(p,t),F=new V3(Math.cos(yaw),0,Math.sin(yaw)),Rt=new V3(-F.z,0,F.x),Lf=Rt.clone().negate(),U=new V3(0,1,0),base=wp(o.grp);
 // tronco para a frente (menos quando vai à bola) e a cabeça a compensar para continuar a ver o jogo
 const ln=G.lean*(1-k);bend(B.spine_01,Lf.clone(),ln*.3);bend(B.spine_02,Lf.clone(),ln*.4);bend(B.spine_03,Lf.clone(),ln*.3);
 bend(B.neck_01,Lf.clone(),-ln*.45);bend(B.Head,Lf.clone(),-ln*.3);pl.updateMatrixWorld(true);
 const toW=v=>base.clone().add(Rt.clone().multiplyScalar(v[0])).add(F.clone().multiplyScalar(v[1])).add(new V3(0,v[2],0));
 const armTo=(sd,T,pole)=>{const L=sd>0?'l':'r';ik2(B['upperarm_'+L],B['lowerarm_'+L],B['hand_'+L],T,pole);};
 // mão do stick: no sítio do stick (o stick já foi posto pela ponta e pela mão)
 armTo(-1,toW(G.grip),toW([.95,-.25,.55]));
 // luva livre: aberta ao lado; numa defesa vai à bola
 const o0=toW([0,0,0]),b=ballRaw(t),bx=(b[0]-o0.x)*Rt.x+(b[2]-o0.z)*Rt.z,by=(b[0]-o0.x)*F.x+(b[2]-o0.z)*F.z;
 const reach=[clamp(bx,-1,-.25),clamp(by,.2,.6),clamp(b[1]+.15,.35,1.3)],gp=lerp(G.glove,reach,sv);
 armTo(1,toW(gp),toW([-.95,-.15,.55]));
 // placas das luvas viradas para a bola: luva livre com os dedos para cima, a do stick com os dedos à volta do stick
 const hb=new V3(b[0],b[1],b[2]).sub(wp(B.hand_l));hb.y=0;const nL=F.clone().lerp(hb.lengthSq()>1e-6?hb.normalize():F,.5*sv+.2).normalize();
 M3.handTo(o,'l',U.clone().multiplyScalar(.85).add(Lf.clone().multiplyScalar(.3)).add(F.clone().multiplyScalar(.15)),nL);
 const sd=new V3(0,1,0).applyQuaternion(o.stick.quaternion);
 M3.handTo(o,'r',sd.clone().cross(U).normalize().multiplyScalar(Math.sign(sd.clone().cross(U).dot(F))||1).add(new V3(0,-.5,0)),F.clone().add(Rt.clone().multiplyScalar(.45)));
 const look=new V3(b[0],b[1],b[2]).sub(wp(B.Head)),la=Math.atan2(look.dot(Rt),look.dot(F));
 bend(B.neck_01,U.clone(),-clamp(la,-1,1)*.45);bend(B.Head,U.clone(),-clamp(la,-1,1)*.35);})(MX.gkPose);
// para os testes: pá do stick (depois de um snap) e para onde está virado cada um
M3.dbg=(f=>()=>({...f(),bone:(id,b)=>{const o=BYID[id].o;return o&&o.B&&o.B[b]?wp(o.B[b]).toArray():null;},blade:id=>{const o=BYID[id].o;return o&&o.stick?o.stick.position.toArray():null;},yaw:(id,t)=>yawOf(BYID[id],t),pri:(M3.PRI||[]).map(o=>({...o}))}))(M3.dbg);
// ===== V6.85 · remates de primeira (e todos os remates): o corpo vira-se para onde vai a bola =====
// antes ficava virado para a bola que vinha do passe e a bola saía para o lado; agora, da preparação até depois de bater,
// fica virado para o alvo (o stick do remate está desenhado à frente do corpo) e depois volta ao que fazia
M3.TURN=2;   // 0 = desligado, 1 = só os de primeira, 2 = todos os remates
yawRaw=(prev=>function(p,t){const r=prev(p,t);const L=M3.SHY;if(!L||!L.length||p.gk||!M3.TURN)return r;
 // de primeira: vira-se mais cedo, para estar pronto (virado e com o stick atrás) quando a bola chega
 const s=L.find(o=>o.id===p.id&&t>=o.ws-(o.pri?.35:.15)&&t<=o.fe+.45);if(!s||(M3.TURN===1&&!s.pri))return r;const a0=s.ws-(s.pri?.35:.15),a1=s.pri?s.ws+.15:s.st;
 if(s.y==null){const q=basePos(p,s.st);s.y=Math.atan2(s.to[2]-q[1],s.to[0]-q[0]);}
const w=t<a1?sm((t-a0)/(a1-a0)):t<=s.fe?1:1-sm((t-s.fe)/.45);let d=s.y-r;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;return r+d*w;})(yawRaw);
// ===== V6.86 · picadinha: quem remata não dá o remate normal (stick atrás e bem alto no fim) — chega com a bola junta,
// baixa-se um pouco com a pá do stick atrás da bola, mete-a por baixo e levanta-a para a frente e para cima =====
actionOf=(prev=>function(p,t){const a=prev(p,t);if(p.gk||p.ref)return a;const sw=SWING.find(s=>s.lob&&s.id===p.id&&t>=s.ws-.05&&t<=s.st+M3.LOBF+.25);if(!sw)return a;
 const lerp3=(x,y,u)=>x.map((v,i)=>v+(y[i]-v)*u);let b,tp,dr,tw;
 if(t<sw.st){const u=sm((t-sw.ws)/(sw.st-sw.ws));b=lerp3([.14,.6,.03],[.2,.4,.035],sm(u/.6)*(1-sm((u-.6)/.4)));b=lerp3(b,[.2,.5,.02],sm((u-.6)/.4));
  tp=lerp3([-.06,.14,.92],[-.02,.02,.84],u);dr=.07*u;tw=-.05*u;}
 else{const w=sm((t-sw.st)/M3.LOBF),k=1-sm((t-sw.st-M3.LOBF)/.25);b=lerp3([.2,.5,.02],[.06,1.02,.55],w);tp=lerp3([-.02,.02,.84],[-.08,.48,1.12],w);
  if(k<1){b=lerp3([.22,.5,.03],b,k);tp=lerp3([-.05,.12,.93],tp,k);}dr=.07*(1-w)*k;tw=(-.05+.15*w)*k;}
 return {...a,stick:{b,t:tp,bl:0},tw,drop:(a.drop||0)+dr};})(actionOf);
// ===== V6.83 · fintas: a bola vai de um lado para o outro no stick, o corpo inclina e quem defende vai para o lado errado =====
// M3.DRB = [{id (quem leva a bola), def (quem é enganado), tc (momento em que passa), s (lado da finta, à direita = +1), a}]
// fintas ao guarda-redes vêm do jogo (a.fake → M3.FK, em M3.gkPlan); dribles em jogo corrido: quem leva a bola passa perto
// de um adversário que está à frente (até 2 por condução)
M3.dribles=()=>{const out=[],dirAt=(e,t)=>{const a=e.f(Math.max(e.t0,t-.08)),b=e.f(Math.min(e.t1,t+.08));let fx=b[0]-a[0],fz=b[1]-a[1];const L=Math.hypot(fx,fz);
  return {fx:L?fx/L:1,fz:L?fz/L:0,sp:L/((Math.min(e.t1,t+.08)-Math.max(e.t0,t-.08))||1)};};
 for(const d of M3.DRB){const e=EV.find(q=>q.k==='carry'&&q.id===d.id&&q.f&&d.tc>=q.t0-.05&&d.tc<=q.t1+.05);if(!e)continue;
  const C=e.f(d.tc),D=dirAt(e,d.tc);d.s=Math.sign((d.w[0]-C[0])*-D.fz+(d.w[1]-C[1])*D.fx)||1;out.push(d);}
 for(const e of EV){if(e.k!=='carry'||!e.f||e.t1-e.t0<.6)continue;const team=BYID[e.id].team;let n=out.filter(q=>q.id===e.id).length;
  for(const p of [...M3.AH,...M3.AA].map(id=>BYID[id]).filter(q=>q.team!==team&&!q.gk&&!q.hid)){let best=null;
   for(let t=e.t0+.3;t<=e.t1-.1;t+=.04){const D=dirAt(e,t);if(D.sp<2.5)continue;const ko=(KO[p.id]||[]).find(o=>t>=o.a&&t<=o.b);if(!ko)continue;
    const C=e.f(t),Q=ko.f(t),dx=Q[0]-C[0],dz=Q[1]-C[1],dd=Math.hypot(dx,dz);
    if(dd<1.8&&dx*D.fx+dz*D.fz>-.3&&(!best||dd<best.dd))best={t,dd,s:Math.sign(dx*-D.fz+dz*D.fx)||1};}
   if(best&&n<2&&!out.some(q=>q.id===e.id&&Math.abs(q.tc-best.t)<.7)){out.push({id:e.id,def:p.id,tc:best.t,s:best.s,a:.3+Math.random()*.1});n++;}}}
 M3.DRB=out;M3DRB=out.length?M3.drb:null;};
// bola no stick: primeiro mostra-a para o lado da finta, depois puxa-a para o outro (≈0,3 s antes de passar)
M3.drb=(id,t)=>{let v=0;for(const d of M3.DRB)if(d.id===id){const x1=(t-(d.tc-.3))/.15,x2=(t-(d.tc-.02))/.15;v+=d.a*d.s*(Math.exp(-x1*x1)-1.2*Math.exp(-x2*x2));}return v;};
actionOf=(prev=>function(p,t){const a=prev(p,t);if(!M3.DRB||!M3.DRB.length||p.gk||p.ref)return a;
 for(const d of M3.DRB){
  // quem finta: o corpo vai com a bola (primeiro para o lado da finta, depois para o outro)
  if(d.id===p.id){if(carrierAt(t)!==p.id)continue;const x1=(t-(d.tc-.3))/.17,x2=(t-(d.tc-.02))/.17;a.sl=(a.sl||0)+.22*d.s*(Math.exp(-x1*x1)-1.1*Math.exp(-x2*x2));}
  // quem é enganado: estica o stick para o lado da finta e inclina-se, já tarde
  else if(d.def===p.id){const x=(t-(d.tc-.2))/.22,w=Math.exp(-x*x);if(w<.02)continue;
   const q=basePos(p,t),C=basePos(BYID[d.id],t),yaw=yawOf(p,t),sd=Math.sign((C[0]-q[0])*-Math.sin(yaw)+(C[1]-q[1])*Math.cos(yaw))||1;
   const b=a.stick?a.stick.b:[.2,.55,.03],tp=a.stick?a.stick.t:[-.08,.18,.9];
   a.stick=Object.assign({},a.stick||{},{b:lerp(b,[sd*.45,1.05,.03],w),t:lerp(tp,[sd*.12,.42,.72],w),bl:0});a.sl=(a.sl||0)+sd*.2*w;}}
 return a;})(actionOf);
// ===== V6.95 · pele escura nos jogadores de Angola e Moçambique (e.lk = 1 vem do jogo, patch v695) =====
// pele = tons quentes e saturados da textura do boneco (cara, orelhas, pescoço, braços; também a cara do guarda-redes atrás da grade);
// cabelo e sobrancelhas = escuros e quentes acima de 1,67 m (só jogadores de campo). Multiplicador da pele em valores lineares:
// cor média da pele de cada textura (jogador [.70,.27,.12]; o guarda-redes tem outra) -> castanho-escuro sRGB (92,61,46), aprovado
// pelo utilizador («Mais escuro»); M3.SK = multiplicador do jogador, se a textura ainda não estiver pronta
M3.SK=[.153,.171,.225];M3.SKT=[.107,.0467,.0273];M3.HR=[.01,.008,.007];M3.SKC=new Map();
M3.skMul=m=>{const img=m.map&&m.map.image;if(!img||!img.width)return M3.SK;let r=M3.SKC.get(img);if(r)return r;
 try{const cv=document.createElement('canvas'),w=cv.width=Math.min(512,img.width),h=cv.height=Math.round(w*img.height/img.width),cx=cv.getContext('2d');
  cx.drawImage(img,0,0,w,h);const d=cx.getImageData(0,0,w,h).data,L=v=>{v/=255;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);},S=[0,0,0];let n=0;
  for(let i=0;i<d.length;i+=4){const a=L(d[i]),g=L(d[i+1]),b=L(d[i+2]),mx=Math.max(a,g,b),mn=Math.min(a,g,b),l=.2126*a+.7152*g+.0722*b;
   if((mx-mn)/Math.max(mx,.001)>.38&&b<=g&&g<=a&&l>.12){S[0]+=a;S[1]+=g;S[2]+=b;n++;}}
  r=n>50?S.map((v,i)=>Math.min(1,M3.SKT[i]/(v/n))):M3.SK;}catch(e){r=M3.SK;}
 M3.SKC.set(img,r);return r;};
M3.skinIn=(m,hair)=>{if(!m||!m.userData||m.userData.SK)return m;
 const SK=m.userData.SK={uSkM:{value:new THREE.Color(1,1,1)},uHrW:{value:0}},pv=m.onBeforeCompile,ck=m.customProgramCacheKey;
 m.onBeforeCompile=(s,r)=>{pv.call(m,s,r);Object.assign(s.uniforms,SK);
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uSkM;uniform float uHrW;')
   .replace('#include <roughnessmap_fragment>',`{vec3 q=sampledDiffuseColor.rgb;float qx=max(q.r,max(q.g,q.b)),qn=min(q.r,min(q.g,q.b));
    float ql=dot(q,vec3(.2126,.7152,.0722)),qs=(qx-qn)/max(qx,.001);
    float sk=smoothstep(.26,.38,qs)*step(q.b,q.g)*step(q.g,q.r)*smoothstep(.05,.12,ql)*(1.-wm*z);
    diffuseColor.rgb*=mix(vec3(1.),uSkM,sk);`+(hair?`
    float hr=uHrW*step(1.67,vB.y)*(1.-sk)*(1.-smoothstep(.14,.3,ql))*smoothstep(.15,.3,qs)*step(q.b*1.1,q.r);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(${M3.HR.join(',')})*(.35+ql*4.),hr);`:'')+`}
    #include <roughnessmap_fragment>`);};
 m.customProgramCacheKey=()=>(ck?ck.call(m):'')+(hair?'+sk95h':'+sk95');return m;};
{const _k=MX.kitMat,_g=MX.gkMat;MX.kitMat=(a,b)=>M3.skinIn(_k(a,b),1);MX.gkMat=(a,b)=>M3.skinIn(_g(a,b),0);}
M3.look=p=>{const o=p.o;if(!o||!o.root)return;const d=!!p.lk,seen=new Set();
 o.root.traverse(m=>{if(!m.isMesh||!m.material||seen.has(m.material))return;seen.add(m.material);const S=m.material.userData&&m.material.userData.SK;
  if(S){if(d){const k=M3.skMul(m.material);S.uSkM.value.setRGB(k[0],k[1],k[2]);}else S.uSkM.value.setRGB(1,1,1);S.uHrW.value=d?1:0;}});};
// ===== V6.96 · patrocínios: logótipo no peito e atrás nos calções (dados do jogo em PAVD.clubs[].spk, cor do editor em k.sp; patro.js) =====
// equipa t (1 = casa, 0 = visitante): texturas c (peito), s (calções) e g (peito do guarda-redes), feitas uma vez por jogo
M3.SPT=[null,null];
M3.spTeam=t=>{if(M3.SPT[t])return M3.SPT[t];
 const R={c:SP96.tex(SP96.CW),s:SP96.tex(SP96.SW),g:SP96.tex(SP96.CW),on:[0,0]};M3.SPT[t]=R;
 try{const club=t===1?(PAV.team||PAV.club):PAV.awayClub,sp=club&&club.spk,T=TEAM[t],G=GKC[t];if(!sp||!T)return R;
  const k=T.eq,K=k?SP96.ofEd(k):SP96.ofAuto(T),o=SP96.modes(K,k&&k.sp);
  if(sp.c){R.on[0]=1;SP96.put(R.c,sp.c,o.c);SP96.put(R.g,sp.c,SP96.gkMode(G&&G.a||'#f2b21b',K));}
  if(sp.s){R.on[1]=1;SP96.put(R.s,sp.s,o.s);}}catch(e){console.error(e);}
 return R;};
M3.spSet=(m,team,gk)=>{const U=m&&m.userData&&m.userData.SP96;if(!U||(team!==0&&team!==1))return;const R=M3.spTeam(team);
 U.uSpC.value=gk?R.g:R.c;U.uSpCo.value=R.on[0];U.uSpS.value=R.s;U.uSpSo.value=gk?0:R.on[1];};
{const _k=MX.kitMat,_g=MX.gkMat;
 MX.kitMat=(a,p)=>{const m=SP96.inject(_k(a,p),SP96.U());try{M3.spSet(m,p&&p.team,0);}catch(e){console.error(e);}return m;};
 MX.gkMat=(a,p)=>{const m=SP96.inject(_g(a,p),SP96.U());try{M3.spSet(m,p&&p.team,1);}catch(e){console.error(e);}return m;};}
{const _l=M3.look;M3.look=p=>{_l(p);const o=p.o;if(!o||!o.root)return;const seen=new Set();
 o.root.traverse(n=>{if(!n.isMesh||!n.material||seen.has(n.material))return;seen.add(n.material);M3.spSet(n.material,p.team,!!p.gk);});};}
M3.snap=(t,k)=>{frame(t,typeof k==='object'?k:camAt(k||'all',t));hud(t,false);return cv.toDataURL('image/jpeg',.85);};
M3.dispose=()=>{M3.st=null;for(const [t,f,o] of M3L)removeEventListener(t,f,o);M3L.length=0;
 try{SC.traverse(o=>{if(o.geometry)o.geometry.dispose();const m=o.material;if(m)(Array.isArray(m)?m:[m]).forEach(x=>{for(const k in x){const v=x[k];if(v&&v.isTexture)v.dispose();}x.dispose();});});}catch(e){}
 try{for(const k in PP){const v=PP[k];if(v&&v.isWebGLRenderTarget)v.dispose();}}catch(e){}
 try{R.dispose();R.forceContextLoss();}catch(e){}};
