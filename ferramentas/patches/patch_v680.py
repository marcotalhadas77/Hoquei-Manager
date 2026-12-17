"""V6.80 — lances reais no jogo («Sim, põe no jogo»; prévia aprovada `versoes/previa_lances_reais.html`).
Os lances copiados dos vídeos do YouTube (`base/lances/catalogo.jsonl`, 220; só os movimentos) passam a ser os lances do teu
jogo ao vivo, na pista 2D e no 3D (o 3D grava a pista 2D).
- O motor do jogo continua a decidir tudo como antes: o tipo de jogada (`e.style`, `e.fase486`), quem remata, a assistência
  e o desfecho (golo, defesa, ao lado). O lance real só dá os movimentos dos 8 jogadores de campo e da bola.
- Escolha (`lr80Pick`): lances do mesmo tipo (ataque organizado, contra-ataque, ataque rápido, recuperação lá à frente,
  livre direto, penálti, superioridade/inferioridade numérica com o mesmo número de jogadores em pista), com pontos para o
  pormenor do estilo (`LR80_SUB`: por trás da baliza, cruzado, individual, tabela de fundo…), o remate (picadinha, finta,
  recarga = lances com mais de um remate), o mesmo desfecho (um lance de golo serve para uma defesa: só muda o fim), a
  forma de partida igual ao sistema da equipa que ataca (`LR80_FORMA`: 2-2, 1-2-1, 3-1, 4-0) e sem repetir os últimos 30
  do jogo (`live.lr80r`); sorteio entre os 6 melhores. Sem lance que sirva (5 contra 4 com o GR fora, baliza deserta,
  3 contra 3…) fica o lance do motor.
- Preparação (`lr80Prep`): começa depois da última posse da defesa e no máximo 6 s antes do remate final (`LR80_CAP`);
  passa a ações do jogo — conduzir (`move`), passe (`pass`), remate (`shot`), remates pelo meio com defesa (`out:'defesa'`)
  e bola que sobra (`pass` sem quem passa, `loose`, com o ressalto `via`); fica no remate final (o desfecho é o do motor).
- Jogadores (`lr80Apply`): o rematador no lugar de quem remata no lance real, a assistência no de quem lhe passa, os
  outros pela profundidade (defesas atrás); a defesa pela proximidade da baliza. Espelhado ao acaso (lado da câmara).
  Livre direto e penálti: só o marcador segue o lance real; os outros ficam na área do outro meio-campo (regra da V6.78).
- A cada passo da pista (`lr80Sync`, embrulho do `p2Step`) todos os jogadores ficam no sítio do lance real ao ritmo das
  ações; o 3D recebe também os remates pelo meio e a bola que sobra (`m3dRec` embrulhado; `ferramentas/motor3d/jogo3d.js`).
- Proteções: um lance sem ação por desenhar dá-se por acabado (o 3D ficava à espera dele e o relógio parava); «Novo jogo»
  enquanto o pavilhão 3D se preparava deixava um erro na consola (`m3dStart` com `state?.match`).
Gravações e carreiras não mudam.
"""
import sys, json, os

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


def r2(v):
    return round(v, 2) if isinstance(v, float) else v


dados = []
for linha in open(os.path.join(RAIZ, "base", "lances", "catalogo.jsonl"), encoding="utf-8"):
    if not linha.strip():
        continue
    c = json.loads(linha)
    k = []
    for f in c["k"]:
        q = {"t": r2(f["t"]), "b": f["b"], "A": [[r2(x), r2(y)] for x, y in f["A"]], "D": [[r2(x), r2(y)] for x, y in f["D"]]}
        if "bola" in f:
            q["bola"] = [r2(f["bola"][0]), r2(f["bola"][1])]
        k.append(q)
    ev = []
    for e in c["ev"]:
        if "p" in e:
            ev.append({"t": r2(e["t"]), "p": e["p"]})
        elif "r" in e:
            ev.append({"t": r2(e["t"]), "r": e["r"], "z": e.get("z", "ce")})
    d = {"id": c["id"], "tipo": c["tipo"], "sub": c.get("sub", ""), "desf": c["desf"], "rem": c.get("rem", ""), "k": k, "ev": ev}
    if c.get("ausA"):
        d["ausA"] = c["ausA"]
    if c.get("ausD"):
        d["ausD"] = c["ausD"]
    dados.append(d)

nucleo = r"""
// ===== V6.80 · lances reais (base/lances) na pista 2D e no 3D — núcleo (preparação dos lances) =====
const LR80_CAP=6;            // segundos máximos antes do remate final
const lr80Att=b=>typeof b==='number'&&b>=0;
function lr80Pos(P,rt){
  const K=P.k;let i=0;while(i<K.length-2&&K[i+1].t<=rt)i++;
  const a=K[i],b=K[Math.min(K.length-1,i+1)],u=b.t>a.t?Math.max(0,Math.min(1,(rt-a.t)/(b.t-a.t))):0;
  const L=(p,q)=>[p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u];
  return {A:a.A.map((p,j)=>L(p,b.A[j])),D:a.D.map((p,j)=>L(p,b.D[j]))};
}
function lr80Prep(P){
  const K=P.k,ev=(P.ev||[]).slice().sort((a,b)=>a.t-b.t);
  const shots=ev.filter(e=>e.r!=null);if(!shots.length)return null;
  const fin=shots[shots.length-1],tl=fin.t;
  // começa depois da última posse da defesa antes do remate final, com um atacante com a bola
  let tDef=-1;for(const f of K)if(f.t<=tl&&typeof f.b==='string')tDef=f.t;
  let s0=K.findIndex(f=>f.t>tDef&&f.t<tl&&lr80Att(f.b));if(s0<0)return null;
  if(tl-K[s0].t>LR80_CAP){const j=K.findIndex((f,i)=>i>=s0&&f.t>=tl-LR80_CAP&&f.t<tl&&lr80Att(f.b));if(j>=0)s0=j;}
  const T0=K[s0].t,evs=ev.filter(e=>(e.p||e.r!=null)&&e.t>T0+1e-6&&e.t<=tl+1e-6);
  const acts=[];let o=K[s0].b,tc=T0;
  const push=a=>{a.t0=Math.max(a.t0,acts.length?acts[acts.length-1].t1:T0);a.t1=Math.max(a.t1,a.t0+.15);acts.push(a);tc=a.t1;};
  const recvT=(who,after,lim)=>{for(const f of K)if(f.t>after+1e-6&&f.b===who)return lim!=null?Math.min(f.t,lim):f.t;return lim;};
  for(let n=0;n<evs.length;n++){const e=evs[n],nx=evs[n+1];
    // mudanças de quem tem a bola sem passe registado: passe curto antes do momento
    for(const f of K)if(f.t>tc+.3&&f.t<e.t-.1&&lr80Att(f.b)&&f.b!==o){
      const tp=Math.max(tc,f.t-.4);if(tp-tc>.08)push({k:'move',o,t0:tc,t1:tp});
      push({k:'pass',f:o,to:f.b,t0:tp,t1:f.t,syn:1});o=f.b;}
    if(e.p){const [a,b]=e.p;
      if(a!==o){push({k:'pass',f:null,to:a,t0:tc,t1:Math.max(tc+.2,e.t),loose:1});o=a;}
      else if(e.t-tc>.08)push({k:'move',o,t0:tc,t1:e.t});
      let tr=recvT(b,e.t,nx?nx.t:null);if(tr==null)tr=e.t+.6;tr=Math.min(Math.max(tr,e.t+.25),e.t+2.2);
      push({k:'pass',f:a,to:b,t0:e.t,t1:tr});o=b;
    }else{const r=e.r,last=e===fin;
      if(r!==o){push({k:'pass',f:null,to:r,t0:tc,t1:Math.max(tc+.2,e.t),loose:1});o=r;}
      else if(e.t-tc>.08)push({k:'move',o,t0:tc,t1:e.t});
      const sp=lr80Pos(P,e.t).A[r],sd=Math.max(.25,Math.min(.5,Math.hypot(37.3-sp[0],10-sp[1])/15));
      push({k:'shot',f:r,t0:e.t,t1:e.t+sd,out:last?null:'defesa',z:e.z,fin:last?1:0});
      if(last)break;
      // ressalto: a bola sobra para o próximo atacante que a tem
      let f2=null;for(const f of K)if(f.t>e.t+1e-6&&lr80Att(f.b)){f2=f;break;}
      let to=null,t1=null;
      if(f2&&(!nx||f2.t<=nx.t+1e-6)){to=f2.b;t1=f2.t;}else if(nx){to=nx.p?nx.p[0]:nx.r;t1=nx.t;}
      if(to==null)return null;
      const vb=K.find(f=>f.t>e.t+.05&&f.t<t1-.05&&f.bola);
      push({k:'pass',f:null,to,t0:tc,t1:Math.max(t1,tc+.3),via:vb?vb.bola:null,loose:1});o=to;
    }
  }
  const L=acts[acts.length-1];if(!L||L.k!=='shot'||!L.fin)return null;
  const A0=K[s0].A,inA=[0,1,2,3].filter(j=>!(P.ausA||[]).includes(j)),inD=[0,1,2,3].filter(j=>!(P.ausD||[]).includes(j));
  // forma de partida (como na prévia): quantos atacantes já estão perto da baliza
  let forma=null;if(inA.length===4){const xs=inA.map(j=>A0[j][0]).sort((a,b)=>a-b),dentro=xs.filter(x=>x>=31).length;
    forma=dentro===0?'4-0':dentro>=2?'2-2':(xs[1]-xs[0]>3?'1-2-1':'3-1');}
  // quem passa ao rematador no fim (para pôr lá o jogador da assistência)
  let assistSlot=null;for(let j=acts.length-2;j>=0;j--){const a=acts[j];if(a.k==='pass'&&a.to===L.f){assistSlot=a.f;break;}if(a.k==='shot')break;}
  return {id:P.id,tipo:P.tipo,sub:P.sub,desf:P.desf,rem:P.rem,P,T0,TL:L.t1,acts,shooter:L.f,assistSlot,forma,inA,inD,
    nShots:acts.filter(a=>a.k==='shot').length};
}
"""

jogo = r"""
// ----- escolha do lance real: o motor do jogo decide o tipo de jogada, quem remata e o desfecho; o lance real dá os movimentos -----
const LR80={on:true,T:null,last:null,use:{}};
const LR80_SUB={tras:['tras'],cruzado:['cruzado'],individual:['ind','conducao'],tabelafundo:['fundo','tabela'],combinacao:['circ','tabela','centro'],
  bomba:['meia','remate'],bloqueio:['centro','meia','remate'],desvio:['centro','cruzado'],meiavolta:['centro'],picadinha:['1x0','ind','conducao'],
  isolado:['1x0','ind','conducao'],transicao:['2x1','cruzado'],ca:['2x1','conducao','cruzado'],rapido:['conducao','centro','lateral','cruzado','ind'],
  aclaramento:['ind','conducao'],bloqueioind:['centro','circ'],fintasembola:['circ','centro','lateral'],canto:['canto'],pressao:['lateral','canto','conducao'],
  saida:['conducao','centro'],livreind:['centro','remate'],powerplay:['circ','cruzado','canto'],remate:['remate'],finta:['conducao'],cueca:['conducao']};
const LR80_REM={picadinha:'picadinha',bomba:'bomba',desvio:'desvio',finta:'finta',recarga:'recarga'};
const LR80_FORMA={square:'2-2',diamond:'1-2-1',perimeter:'3-1',rotation:'4-0',dbase:'1-2-1',trio:'2-2'};
function lr80All(){if(!LR80.T){LR80.T=[];for(const P of LR80_DATA){try{const T=lr80Prep(P);if(T)LR80.T.push(T);}catch(e){console.error(e);}}}return LR80.T;}
function lr80Field(side){return (side||[]).filter(q=>q.p&&q.p.role!=='GR');}
function lr80Tipos(live,e,L){
  if(e.type==='direct')return e.pen?['pen']:['ld'];
  if(e.direct||e.pen)return null;
  const s=e.style;if(s==='grfora'||s==='deserta')return null;
  const nA=lr80Field(L.st.A).length,nD=lr80Field(L.st.D).length;
  if(nA>nD)return ['pp'];if(nA<nD)return ['ip'];
  let f=e.fase486;if(!f&&typeof lvFase486==='function')try{f=lvFase486(live,e);}catch{}
  if(s==='pressao')return ['rec','ar'];
  if(f==='CA'||s==='ca'||s==='transicao'||(s==='isolado'||s==='picadinha')&&e.via?.c)return ['ca','ar'];
  if(f==='AR'||s==='rapido')return ['ar','ca'];
  return ['ao'];
}
function lr80Forma(live,e){
  try{const own=e.team===state.team,rival=live.home===state.team?live.away:live.home;
    const plan=own?(live.tactic??state.tactic):opponentPlan(live,rival);return LR80_FORMA[plan?.organizedAttack]??null;}catch{return null;}
}
function lr80Pick(live,e,L){
  const tipos=lr80Tipos(live,e,L);if(!tipos)return null;
  const ld=tipos[0]==='ld'||tipos[0]==='pen',nA=lr80Field(L.st.A).length,nD=lr80Field(L.st.D).length;
  const s=e.style,outc=L.outc,post=outc==='fora'&&s==='poste';
  const rel=e.rel486,subs=[...(LR80_SUB[s]??[]),...(rel==='1×GR'?['1x0']:rel==='2×1'?['2x1']:[])];
  const rem=LR80_REM[s]??null,forma=ld?null:lr80Forma(live,e),assist=typeof e.assist==='string'&&e.assist?e.assist:null;
  const recent=live.lr80r??[],last8=recent.slice(-8);
  // sem lances que começam já em cima do remate (menos de 1,2 s antes), a não ser livres diretos e penáltis
  // nem um dos últimos 8 lances do jogo (com poucos lances desse tipo, p. ex. com um a menos, fica o lance do motor)
  const pen=tipos[0]==='pen',C=lr80All().filter(T=>(tipos.includes(T.tipo)||pen&&T.tipo==='ld')&&!last8.includes(T.id)&&(ld||T.inA.length===nA&&T.inD.length===nD&&T.acts.at(-1).t0-T.T0>=1.2));
  if(!C.length)return null;
  const sc=T=>{let v=T.tipo===tipos[0]?3:pen?2:0;
    if(subs.includes(T.sub))v+=2.5;if(rem&&T.rem===rem)v+=2;
    if(s==='recarga')v+=T.nShots>1?3:-2;
    const d=T.desf;
    if(outc==='golo')v+=d==='golo'?2.5:0;
    else if(outc==='defesa')v+=d==='defesa'?2.5:d==='corte'?1:0;
    else if(outc==='fora')v+=post?(d==='poste'?3.5:0):(d==='fora'?2.5:d==='poste'?1.5:0);
    if(forma&&T.forma===forma)v+=2;
    if(!ld)v+=assist?(T.assistSlot!=null?1:-.5):(T.assistSlot==null?.5:0);
    if(recent.includes(T.id))v-=6;
    v-=.5*Math.min(10,LR80.use[T.id]??0);
    return v+Math.random()*.6;};
  const R=C.map(T=>[T,sc(T)]).sort((a,b)=>b[1]-a[1]).slice(0,6),mx=R[0][1];
  let w=R.map(([,v])=>Math.exp(v-mx)),r=Math.random()*w.reduce((a,b)=>a+b,0);
  let T=R[0][0];for(let i=0;i<R.length;i++){r-=w[i];if(r<=0){T=R[i][0];break;}}
  LR80.use[T.id]=(LR80.use[T.id]??0)+1;
  // livre direto real usado num penálti: tudo encolhido para a baliza (o ponto dos 7,4 m passa ao dos 5,4 m)
  return {T,k:pen&&T.tipo==='ld'?P2_PEN/P2_FREE:1};
}
// ----- liga o lance real aos jogadores do jogo (o rematador e a assistência nos lugares certos, defesas atrás) -----
function lr80Apply(live,e,L){
  if(!L?.st||!L.acts?.length)return false;
  const pk=lr80Pick(live,e,L);if(!pk)return false;
  const T=pk.T,k=pk.k,P=T.P,my=Math.random()<.5,Y=y=>my?20-y:y,pt=p=>[P2_GX-(P2_GX-p[0])*k,Y(10+(p[1]-10)*k)];
  const ld=T.tipo==='ld'||T.tipo==='pen';
  const fa=lr80Field(L.st.A),fd=lr80Field(L.st.D);if(!fa.length)return false;
  const shP=L.acts.findLast?.(a=>a.k==='shot')?.f??L.shooter;
  const byName=n=>n?fa.find(q=>q.p?.name===n):null;
  const shQ=fa.find(q=>q.p===shP)??(ld?null:fa.find(q=>q.p===L.shooter)??byName(e.name))??fa.at(-1);
  const sA=[null,null,null,null],sD=[null,null,null,null];
  sA[T.shooter]=shQ;
  const pos0=lr80Pos(P,T.T0);
  if(!ld){
    const asQ=typeof e.assist==='string'?byName(e.assist):null;
    if(T.assistSlot!=null&&asQ&&asQ!==shQ)sA[T.assistSlot]=asQ;
    const rest=fa.filter(q=>!sA.includes(q)),free=T.inA.filter(j=>!sA[j]).sort((i,j)=>pos0.A[i][0]-pos0.A[j][0]);
    free.forEach((j,k)=>{sA[j]=rest[k]??null;});
    const freeD=T.inD.slice().sort((i,j)=>pos0.D[j][0]-pos0.D[i][0]);freeD.forEach((j,k)=>{sD[j]=fd[k]??null;});
    if(fa.some(q=>!sA.includes(q))||fd.some(q=>!sD.includes(q)))return false;
  }
  // posições de partida: as do lance real (no livre direto e no penálti só o marcador; os outros ficam na área do outro meio-campo)
  const put=[];
  sA.forEach((q,j)=>{if(q&&(!ld||j===T.shooter))put.push([q,pt(pos0.A[j])]);});
  if(!ld)sD.forEach((q,j)=>{if(q)put.push([q,pt(pos0.D[j])]);});
  const pl=j=>j==null?null:sA[j]?.p??null;
  const acts=T.acts.map(a=>{
    const end=lr80Pos(P,a.t1),m=[];
    sA.forEach((q,j)=>{if(q&&(!ld||j===T.shooter))m.push([q.p,...pt(end.A[j])]);});
    const o={k:a.k,d:Math.max(.12,a.t1-a.t0),m,rt0:a.t0,rt1:a.t1};
    if(a.k==='move')o.o=pl(a.o);
    else if(a.k==='pass'){o.f=a.f!=null?pl(a.f):null;o.to=pl(a.to);o.o=o.f;if(a.via){const v=pt(a.via);o.via={x:v[0],y:v[1]};}if(a.loose)o.loose=1;}
    else{o.f=pl(a.f);if(a.out)o.out=a.out;}
    return o;});
  if(acts.some(a=>a.k==='move'&&!a.o||a.k==='pass'&&!a.to||a.k==='shot'&&!a.f))return false;
  if(acts[0].k!=='move')acts[0].o=acts[0].o??pl(T.acts[0].f??T.acts[0].to);
  const fs=acts[acts.length-1],sp=pt(lr80Pos(P,T.acts[T.acts.length-1].t0).A[T.shooter]),dist=Math.hypot(P2_GX-sp[0],10-sp[1]);
  if(e.style==='picadinha'||T.rem==='picadinha'&&L.outc!=='fora')fs.lob=true;
  if(e.style==='cueca')fs.low=true;
  if(dist<3.2||T.rem==='finta'||e.style==='finta')fs.near=true;
  if(L.outc==='fora'&&(e.style==='poste'||T.desf==='poste'))fs.post=true;
  if(e.style==='poste'&&L.outc==='golo')fs.post=true;
  const lm=acts.length>1?acts[acts.length-2]:null;
  if(lm&&lm.k==='move'&&lm.o===fs.f){
    if(T.rem==='finta'||e.style==='finta')lm.fake=20-pt(lr80Pos(P,T.acts[T.acts.length-2].t1).A[T.shooter])[1];
    else if(!ld&&(T.sub==='1x0'||e.style==='isolado')&&dist<7)lm.gkOut=1.2;
  }
  for(const [q,p] of put){q.x=p[0];q.y=p[1];}
  L.acts=acts;delete L.ballStart;
  L.shooter=fs.f;
  L.lr80={id:T.id,T,k,my,sA:sA.map(q=>q?.p??null),sD:sD.map(q=>q?.p??null),ld,
    pin:ld?[...L.st.A,...L.st.D].filter(q=>q.p&&q.p.role!=='GR'&&q.p!==fs.f).map(q=>[q.p,q.x,q.y]):null};
  live.lr80r=[...(live.lr80r??[]),T.id].slice(-30);LR80.last=T.id;
  return true;
}
p2Build=(prev=>function(live,e){
  const L=prev(live,e);
  try{if(L&&LR80.on&&e&&L.so79==null)lr80Apply(live,e,L);}catch(err){console.error(err);if(L)L.lr80=null;}
  return L;
})(p2Build);
// ----- a cada passo da pista: todos os jogadores no sítio do lance real (ao ritmo das ações), a bola com quem a tem -----
function lr80Sync(L){
  const R=L.lr80,T=R.T,P=T.P,n=L.acts.length;
  const A=L.done?L.acts[n-1]:L.acts[Math.min(L.i,n-1)],u=L.done?1:Math.max(0,Math.min(1,L.t/(A.d||1)));
  const rt=A.rt0+(A.rt1-A.rt0)*u,pos=lr80Pos(P,rt),k=R.k??1,Y=y=>R.my?20-y:y;
  const put=(arr,p,xy)=>{const q=arr.find(r=>r.p===p);if(q){q.x=P2_GX-(P2_GX-xy[0])*k;q.y=Y(10+(xy[1]-10)*k);}};
  R.sA.forEach((p,j)=>{if(p&&(!R.ld||j===T.shooter))put(L.A,p,pos.A[j]);});
  if(R.ld){for(const [p,x,y] of R.pin){const q=L.A.find(r=>r.p===p)??L.D.find(r=>r.p===p);if(q){q.x=x;q.y=y;}}}
  else R.sD.forEach((p,j)=>{if(p)put(L.D,p,pos.D[j]);});
  if(L.done)return;
  if(A.k==='move'){const o=L.A.find(q=>q.p===A.o);if(o){L.ball.x=o.x+.55;L.ball.y=o.y+.2;}}
  else if(A.k==='pass'&&A.b0){const t=L.A.find(q=>q.p===A.to);if(t){
    if(A.via){if(u<.5){L.ball.x=A.b0.x+(A.via.x-A.b0.x)*u*2;L.ball.y=A.b0.y+(A.via.y-A.b0.y)*u*2;}else{const q=(u-.5)*2;L.ball.x=A.via.x+(t.x+.4-A.via.x)*q;L.ball.y=A.via.y+(t.y-A.via.y)*q;}}
    else{L.ball.x=A.b0.x+(t.x+.4-A.b0.x)*u;L.ball.y=A.b0.y+(t.y-A.b0.y)*u;}}}
}
p2Step=(prev=>function(L,dt){
  // proteção: um lance sem ação por desenhar (nunca arrancado) dá-se por acabado em vez de dar erro (o 3D esperava por ele)
  if(L&&!L.done&&!L.m3&&L.acts&&!L.acts[L.i]){L.done=true;L.doneAt=performance.now();return;}
  if(!L||L.m3||!L.lr80||L.done)return prev(L,dt);
  prev(L,dt);
  try{lr80Sync(L);}catch(err){console.error(err);L.lr80=null;}
})(p2Step);
p2Start=(prev=>function(L){prev(L);try{if(L?.lr80)lr80Sync(L);}catch(err){console.error(err);L.lr80=null;}})(p2Start);
// a pista corta qualquer lance ao fim de 12 s (segurança); os lances reais mais compridos podem ir até ≈ 20 s
p2Loop=(prev=>function(ts){const L=P2.lance;
  if(L&&L.lr80&&!L.done&&(L.age??0)>10){L.ageX=(L.ageX??0)+L.age-10;L.age=L.ageX>8?13:10;}
  return prev(ts);})(p2Loop);
// ----- 3D: os remates pelo meio (defendidos) e a bola que sobra também passam para o 3D -----
m3dRec=(prev=>function(L){
  const R=prev(L);
  try{if(R&&L?.lr80){const off=R.acts[0]?.k==='wait'?1:0;
    L.acts.forEach((A,i)=>{const a=R.acts[i+off];if(!a)return;if(A.out)a.out=A.out;if(A.loose)a.loose=1;});R.lr80=L.lr80.id;
    // no lance real o marcador já está parado antes do apito: espera curta
    if(off&&L.lr80.ld)R.acts[0].w=.35;}}catch(e){console.error(e);}
  return R;
})(m3dRec);
"""

JS = ("\n// ===== V6.80 · lances reais (vídeos do YouTube, só os movimentos) na pista 2D e no 3D =====\n"
      "const LR80_DATA=" + json.dumps(dados, ensure_ascii=False, separators=(",", ":")) + ";\n"
      + nucleo + "\n" + jogo + "\n")
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "JS")

# 3D (V6.73): «Novo jogo» enquanto o pavilhão 3D ainda se preparava deixava um erro (a carreira já não existia)
once("if(state.match!==live)throw new Error('o jogo acabou');", "if(state?.match!==live)throw new Error('o jogo acabou');", "m3dStart a", n=2)
once("const gone=state.match!==live;", "const gone=state?.match!==live;", "m3dStart b")
once("if(state.match===live){LV.paused=wasP;", "if(state?.match===live){LV.paused=wasP;", "m3dStart c")

open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(dados), "lances")
