"""V6.47 · Objetivos da direção em todos os clubes e nas entrevistas (prévia aprovada versoes/previa_objetivos.html,
«A, A, A»; ideia do CM4: cada clube tem expectativas da direção e dos adeptos para a época):
- todos os clubes (principais e equipas B) passam a ter objetivos para a época (`state.ob47`): campeonato pela força
  do plantel na sua liga e pelas regras da liga (play-off, vagas europeias, descidas, subidas), corrigido pela época
  passada (boa época = um degrau acima, má = «melhorar») e pelo projeto com investidor; formação (% de minutos a
  jogadores até 21 anos: 10%; formadores 20%, formadores grandes 15%, grandes 5%, equipas B 40%); contas (sem exigências / não fechar com prejuízo /
  baixar a folha salarial); adeptos com o seu objetivo (mais exigente nos grandes) e o rival;
- Ficha do clube com o separador «Direção» (objetivos, taças, formação, contas, treinador, adeptos e porquê);
  notícia no início da época com os objetivos de todos os clubes da tua liga; avaliação da direção a meio da época e
  balanço no fim; Centro de emprego com a coluna «A direção quer»; convites com o objetivo; Segurança do emprego com o
  objetivo por extenso;
- os treinadores dos outros clubes são julgados pelo objetivo do seu clube (escada da direção, despedimentos,
  reputação), e o teu objetivo da direção passa a vir daqui;
- entrevista: o presidente diz o objetivo da direção e respondes Aceito / Prometo mais / Peço menos / Projeto; o que
  prometes fica na proposta e no contrato e é por isso que és julgado nessa época (seleções: objetivo da federação)."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


def every(old, new, count, label):
    global html
    n = html.count(old)
    if n != count:
        sys.exit(f"[{label}] encontrado {n} vezes (esperado {count})")
    html = html.replace(old, new)


# ---- o objetivo dos jovens do teu clube passa a vir do objetivo da direção (antes 10% fixo) ----
every("youth<10", "youth<ob47Yo()", 4, "jovens <10")
every("youth>=10", "youth>=ob47Yo()", 4, "jovens >=10")
once("objRow('Formação','Dar 10% dos minutos a jogadores até 21 anos'",
     "objRow('Formação','Dar '+ob47Yo()+'% dos minutos a jogadores até 21 anos'", "painel jovens")
once("dá pelo menos 10% dos minutos aos jovens", "dá pelo menos '+ob47Yo()+'% dos minutos aos jovens", "aviso jovens")
once("(objetivo: 10%)", "(objetivo: '+ob47Yo()+'%)", "visão jovens")
once("Math.min(100,progress.youth*10)", "Math.min(100,Math.round(progress.youth*100/ob47Yo()))", "barra jovens")
# ---- texto do objetivo do campeonato no painel da direção e na Visão do clube ----
once("const target=board.goal==='title'?(", "let target=board.goal==='title'?(", "painel alvo let")
once("'Terminar entre os primeiros '+board.target;",
     "'Terminar entre os primeiros '+board.target;\n  try{const O47=ob47Of(state.team);if(O47&&board.ob47)target=ob47Txt(O47)+(O47.prom>0?' · prometido por ti':O47.prom<0?' · pedido por ti':'');}catch{}",
     "painel alvo texto")
once("resT=g.place+'.º lugar · objetivo: '+(b.goal==='title'?'título':b.goal==='survival'?'manutenção':'top '+b.target)+'. '",
     "resT=g.place+'.º lugar · objetivo: '+ob47UserTxt(b)+'. '", "visão alvo")
# ---- Segurança do emprego: objetivo por extenso ----
once("'</td><td>'+I.exp+'.º</td><td>'+sg33Badge(I)", "'</td><td>'+esc(I.ol??(I.exp+'.º'))+'</td><td>'+sg33Badge(I)", "segurança objetivo")

JS = r"""
// ===== V6.47 · Objetivos da direção em todos os clubes (CM4) e nas entrevistas =====
const OB47={feat:null,st:null,ntc:null,nts:0};
const OB47_PO={0:8,1:8,4:10,5:4,18:4,48:4,49:4};
// ligas principais do seu país (ou regionais sem subida) que o division() não põe na 1.ª
const OB47_TOP=new Set([17,18,19,20,21,22,48,49,50]);
const OB47_DN={5:1};
const OB47_L={campeao:'Ser campeão',titulo:'Lutar pelo título',cl:'Lugar na Liga dos Campeões',eu:'Lugar europeu',po:'Chegar ao play-off',metade:'Ficar na metade de cima',
  meio:'Meio da tabela tranquilo',manter:'Garantir a manutenção',descida:'Lutar contra a descida',digna:'Fazer uma época digna',subir:'Subir de divisão',lsubir:'Lutar pela subida',formar:'Formar jogadores'};
const OB47_FIN={livre:'Sem exigências',lucro:'Não fechar a época com prejuízo',folha:'Baixar a folha salarial em 10%'};
function ob47S(){const S=state.ob47??={y:null,c:{},h:{},u:null,nt:null,nw:{},me:{},end:{}};S.c??={};S.h??={};S.nw??={};S.me??={};S.end??={};return S;}
function ob47Div(g){if(OB47_TOP.has(g))return 1;try{return division(g);}catch{return 1;}}
// regras da liga: descidas, subidas, play-off e vagas europeias
function ob47Feat(g){
  if(OB47.st!==state){OB47.st=state;OB47.feat=null;}
  OB47.feat??=new Map();if(OB47.feat.has(g))return OB47.feat.get(g);
  const ids=state.groups[g]??[],n=ids.length,dv=ob47Div(g);let dn=0,up=0,upo=0,zp=0;
  if(g===0)dn=3;
  else{let z=null;try{z=es56Zones(g);}catch{}
    if(typeof z==='function')for(let i=0;i<n;i++){let c='';try{c=z(i,n)??'';}catch{}if(c==='z-down')dn++;else if(c==='z-top')up++;else if(c==='z-po')upo++;}}
  if(OB47_DN[g]!=null)dn=OB47_DN[g];
  if(dv===1){zp=upo;up=0;upo=0;}
  let cl=0,eu=0;
  if(dv===1){try{const ct=clubs[ids[0]]?.country;if(W79_C.includes(ct)){const Q=w79Quotas(state.year+1);cl=Q[0]?.[ct]??0;eu=cl+(Q[1]?.[ct]??0)+(Q[2]?.[ct]??0);}}catch{}}
  const F={g,n,dv,dn:Math.min(dn,Math.max(0,n-3)),up,upo,po:OB47_PO[g]??(OB47_TOP.has(g)&&zp>=3?zp:0),cl,eu};
  OB47.feat.set(g,F);return F;
}
// degraus do campeonato, do mais exigente ao menos exigente (t = pior lugar que ainda cumpre)
function ob47Ladder(F){
  const {n,dv,dn,up,upo,po,cl,eu}=F,C=[],L=[];let last=0;
  if(dv>1){
    if(up>=3||(up===0&&upo>0))C.push(['campeao',1],['lsubir',Math.min(n-1,up+upo)]);
    else C.push(['subir',Math.max(1,up)],['lsubir',Math.min(n-1,upo>0?Math.max(1,up)+upo:Math.max(1,up)+2)]);
  }
  else{C.push(['campeao',1],['titulo',2]);if(cl>=3&&cl<=Math.ceil(n/2))C.push(['cl',cl]);if(eu>cl&&eu>=3&&eu<=Math.ceil(n*.6))C.push(['eu',eu]);if(po>=3&&po<n)C.push(['po',po]);}
  C.push(['metade',Math.ceil(n/2)]);
  if(dn>0)C.push(['meio',n-dn-2],['manter',n-dn]);else C.push(['meio',n-2]);
  C.map((x,i)=>[x[0],Math.round(x[1]),i]).sort((a,b)=>a[1]-b[1]||a[2]-b[2]).forEach(([k,t])=>{if(t>last&&t>=1&&t<=n){L.push({k,t});last=t;}});
  L.push(dn>0?{k:'descida',t:n-dn}:{k:'digna',t:n});
  return L;
}
function ob47Gof(team){return state.groups.findIndex((x,g)=>!promotionGroups.includes(g)&&x.includes(team));}
function ob47Pick(team,F,R,sc,prev){
  const n=F.n,r=R.indexOf(team)+1,why=[];
  if(parentOf.has(team))return {k:'formar',t:F.dn>0?n-F.dn:n,r,why};
  let rr=r;
  try{if(prjOf(team)){rr-=2;why.push('inv');}}catch{}
  if(prev&&prev[3]!=null&&prev[3]>=0&&ob47Div(prev[3])!==F.dv)why.push(ob47Div(prev[3])>F.dv?'subiu':'desceu');
  else if(prev&&prev[2]&&(prev[3]==null||prev[3]<0||ob47Div(prev[3])===F.dv)){if(prev[2]<=prev[1]-3){rr-=1;why.push('bom');}else if(prev[2]>=prev[1]+3)why.push('mau');}
  rr=Math.max(1,rr);
  if(F.dv===1&&rr<=3){
    const top=sc.get(R[0])??0,me=sc.get(team)??0,sec=R[1]!=null?sc.get(R[1])??0:0;
    if(rr===1&&team===R[0]&&top-sec>=3)return {k:'campeao',t:1,r,why};
    if(rr===1||top-me<=4)return {k:'titulo',t:Math.max(2,rr),r,why};
  }
  if(F.dn>0&&rr>n-F.dn)return {k:'descida',t:n-F.dn,r,why};
  const L=ob47Ladder(F),st=L.find(x=>x.t>=rr&&x.k!=='campeao'&&x.k!=='titulo')??L.at(-1);
  return {k:st.k,t:st.t,r,why};
}
function ob47Group(S,g,ids,by,prevH){
  if(!by){by=new Map();const set=new Set(ids);for(const p of state.players){if(!p||p.retired||!set.has(p.team)||(p.u19&&!p.b86))continue;let a=by.get(p.team);if(!a){a=[];by.set(p.team,a);}a.push(p);}}
  const F=ob47Feat(g),sc=new Map(),star=new Map();
  for(const id of ids){const r=(by.get(id)??[]).map(p=>p.rating).sort((a,b)=>b-a).slice(0,8);star.set(id,clubStarValue(id));sc.set(id,(r.length?r.reduce((s,x)=>s+x,0)/r.length:0)+star.get(id)*1.2);}
  const R=[...ids].sort((a,b)=>sc.get(b)-sc.get(a)||a-b),byStar=[...ids].filter(id=>!parentOf.has(id)).sort((a,b)=>star.get(b)-star.get(a)||a-b);
  const L=ob47Ladder(F);
  for(const team of ids){
    const O=ob47Pick(team,F,R,sc,prevH?.[team]);
    O.n=F.n;O.why=O.why.join(',');
    O.yo=parentOf.has(team)?40:formadorOf(team)?(star.get(team)>=4?15:20):star.get(team)>=4.5?5:10;
    const own=owningClub(team),bal=state.finances?.[own]?.balance??0,w=(by.get(team)??[]).reduce((s,p)=>s+(p.wage||0),0);
    if(parentOf.has(team))O.fi='livre';
    else{const m=bal/Math.max(1,w);O.fi=state.crisis?.[own]||bal<0||m<2?'folha':m<6?'lucro':'livre';}
    O.b0=Math.round(bal);if(O.fi==='folha')O.w0=Math.round(w);
    if(!parentOf.has(team)){
      const big=star.get(team)>=4||(F.dv===1&&byStar.indexOf(team)<2);
      let i=L.findIndex(x=>x.k===O.k);if(O.k==='descida')i=L.length-1;if(i<0)i=L.findIndex(x=>x.t>=O.t);if(i<0)i=L.length-1;
      const fx=big&&i>0?L[i-1]:{k:O.k,t:O.t};O.fk=fx.k;O.ft=fx.k==='titulo'?Math.min(O.t,2):fx.t;
      const rv=ids.find(id=>id!==team&&!parentOf.has(id)&&(()=>{try{return frRival(team,id);}catch{return false;}})());if(rv!=null)O.rv=rv;
    }
    S.c[team]=O;
  }
}
function ob47Compute(S){
  S.y=state.year;S.c={};OB47.feat=new Map();
  const by=new Map();
  for(const p of state.players){if(!p||p.retired||p.team==null||(p.u19&&!p.b86))continue;let a=by.get(p.team);if(!a){a=[];by.set(p.team,a);}a.push(p);}
  const prevH=S.h[state.year-1]??{},seen=new Set();
  for(let g=0;g<state.groups.length;g++){
    if(promotionGroups.includes(g))continue;
    const ids=(state.groups[g]??[]).filter(id=>clubs[id]&&!seen.has(id));if(ids.length<2)continue;
    ids.forEach(id=>seen.add(id));
    try{ob47Group(S,g,ids,by,prevH);}catch(e){console.error(e);}
  }
}
function ob47Ensure(){const S=ob47S();if(S.y!==state.year)ob47Compute(S);return S;}
// objetivo de um clube; o teu clube com o que prometeste na entrevista (base = sem a promessa)
function ob47Of(team,base){
  if(team==null||!clubs[team]||!state?.groups)return null;
  const S=ob47Ensure();let O=S.c[team];
  if(!O){const g=ob47Gof(team);if(g<0)return null;try{ob47Group(S,g,state.groups[g].filter(id=>clubs[id]),null,S.h[state.year-1]??{});}catch(e){console.error(e);}O=S.c[team];if(!O)return null;}
  if(base)return O;
  const u=S.u;
  if(u&&u.team===team&&u.y===state.year&&state.team===team&&!unemp()){
    let X=O;
    if(u.s){const P=ob47Shift(team,O,u.s);if(P)X={...O,k:P.k,t:P.t,prom:u.s,bk:O.k,bt:O.t};}
    if(u.yo)X={...X,yo:u.yo};
    return X;
  }
  return O;
}
function ob47Shift(team,O,s){
  const g=ob47Gof(team);if(g<0)return null;const L=ob47Ladder(ob47Feat(g));
  let i=O.k==='descida'||O.k==='digna'?L.length-1:L.findIndex(x=>x.k===O.k);if(i<0)i=L.findIndex(x=>x.t>=O.t);if(i<0)i=L.length-1;
  const x=L[Math.max(0,Math.min(L.length-1,i-s))];return {k:x.k,t:x.t};
}
function ob47Tol(O){return O?.k==='descida'?2:O?.k==='formar'?99:0;}
function ob47Txt(O){
  if(!O)return '—';const L=OB47_L[O.k]??String(O.k),t=O.t,n=O.n;
  if(O.k==='titulo')return L+' (acabar nos '+t+' primeiros)';
  if(['cl','eu','po','metade','lsubir'].includes(O.k))return L+' ('+t+' primeiros)';
  if(O.k==='subir')return L+(t>1?' ('+t+' primeiros)':'');
  if(O.k==='meio')return L+' (até ao '+t+'.º lugar)';
  if(O.k==='manter'||O.k==='descida')return L+(n&&n>t?' (fora dos '+(n-t)+' últimos)':'');
  if(O.k==='formar')return L+(n&&n>t?' e garantir a manutenção':'');
  return L;
}
function ob47Fans(O){return O&&O.fk?{k:O.fk,t:O.ft,n:O.n}:null;}
function ob47Lc(s){return String(s).replace(/^./,c=>c.toLowerCase());}
function ob47UserTxt(b){try{const O=ob47Of(state.team);if(O&&b?.ob47)return ob47Lc(ob47Txt(O));}catch{}return b.goal==='title'?'título':b.goal==='survival'?'manutenção':'top '+b.target;}
function ob47Yo(){try{return ob47Of(state.team)?.yo??10;}catch{return 10;}}
function ob47Pos(team){
  const g=ob47Gof(team);if(g<0)return null;let rows=[];try{rows=table(g)??[];}catch{}
  const i=rows.findIndex(r=>r.id===team);return {g,pos:i>=0&&rows.some(r=>(r.j??0)>0)?i+1:null,j:rows[i]?.j??0};
}
function ob47V(O,pos){
  if(!O||!pos)return ['gr','Por começar'];if(O.k==='formar')return ['gr','A formar'];
  if(pos<=O.t-2&&O.t>2)return ['up','Acima'];
  if(pos<=O.t)return ['ok','Cumpre'];
  if(pos<=O.t+ob47Tol(O)+1)return ['warn','Perto'];
  return ['bad','Abaixo'];
}
function ob47Tag(v){return '<span class="ob47-v '+v[0]+'">'+esc(v[1])+'</span>';}
// o teu painel da direção usa este objetivo
function ob47SyncBoard(){
  const b=state?.board;if(!b||unemp()||b.team!==state.team||b.year!==state.year)return;
  const O=ob47Of(state.team);if(!O||O.k==='formar')return;
  b.target=Math.max(1,Math.round(O.t));b.goal=O.k==='campeao'?'title':(O.k==='manter'||O.k==='descida')?'survival':'place';b.ob47=O.k;
}
// ---- taças de qualquer clube (o mesmo cálculo do teu painel) ----
function ob47CupRows(team){
  const out=[],old=state.team,H=[typeof PO54C!=='undefined'?PO54C:null,typeof PL55C!=='undefined'?PL55C:null,typeof ES56C!=='undefined'?ES56C:null,typeof IT59C!=='undefined'?IT59C:null].filter(Boolean);
  const was=H.map(x=>x.hide);
  try{
    state.team=team;H.forEach(x=>x.hide=true);
    const calendar=teamCalendar(),leagueLabels=new Set(leagues);
    const labels=[...new Set(calendar.map(g=>g.label))].filter(l=>l&&!leagueLabels.has(l)&&l!=='Jogo particular');
    const editions=allCupEditions();
    for(const label of labels){
      const cup=editions.find(c=>c.label===label),games=calendar.filter(g=>g.label===label);
      const entrants=Array.isArray(cup?.entrants)&&cup.entrants.length?cup.entrants:[...new Set(games.flatMap(g=>[g.home,g.away]))];
      const ranked=[...entrants].sort((a,b)=>squadStrength(b)-squadStrength(a));
      const rank=Math.max(0,ranked.indexOf(team)),share=rank/Math.max(1,ranked.length);
      let target=share<.13?6:share<.26?5:share<.51?4:3;
      if(entrants.length<=2)target=rank===0?6:5;else if(entrants.length<=4)target=Math.max(target,4);
      const champion=cup?.champion===team,reached=champion?6:Math.max(1,...games.map(g=>stageDepth(g.stage)));
      const pending=games.some(g=>!isPlayed(g)),last=[...games].reverse().find(isPlayed);
      const outd=(cup?.champion!=null&&!champion)||(!pending&&last&&clubs[last.winner]&&last.winner!==team&&(last.knockout||stageDepth(last.stage)>=2));
      const ok=champion||reached>=target,nx=games.find(g=>!isPlayed(g));
      const status=champion?'Vencedor':outd?'Eliminado'+(last?.stage?' · '+last.stage.replace(/ · .*/,''):''):nx?'Em prova'+(nx.stage?' · '+nx.stage.replace(/ · .*/,''):''):'À espera da próxima fase';
      out.push({label,goal:stageGoalLabels[target]??'Fazer boa figura',status,v:champion?['up','Vencedor']:ok?['ok','Cumpre']:outd?['bad','Eliminado']:['gr','Em prova']});
    }
  }catch(e){console.error(e);}
  finally{state.team=old;H.forEach((x,i)=>x.hide=was[i]);}
  return out.slice(0,5);
}
function ob47YouthNow(team){
  if(team===state.team&&!unemp()){try{return boardProgress(false).youth;}catch{return null;}}
  let a=0,y=0;for(const p of state.players){if(!p||p.retired||p.team!==team||!p.minutes)continue;a+=p.minutes;if(p.age<=21)y+=p.minutes;}
  return a?Math.floor(y/a*100):null;
}
function ob47Fin(team,O){
  const bal=trBal(team),now=bal-(O.b0??bal),txt=(now>=0?'+':'−')+cash(Math.abs(now))+' na época';
  if(O.fi==='folha'){let w=0;for(const p of state.players)if(p&&!p.retired&&p.team===team)w+=p.wage||0;const ok=O.w0?w<=O.w0*.9:false;return {now:cash(w)+' / mês'+(O.w0?' (eram '+cash(O.w0)+')':''),v:ok?['ok','Cumpre']:['warn','Por cumprir']};}
  if(O.fi==='lucro')return {now:txt,v:now>=0?['ok','Cumpre']:now>=-Math.abs(O.b0||0)*.1?['warn','Perto']:['bad','Com prejuízo']};
  return {now:txt,v:bal>=0?['ok','Sem problemas']:['warn','No vermelho']};
}
// ---- Ficha do clube › Direção ----
function ob47WhyList(id,O){
  const L=[],g=ob47Gof(id),n=O.n;
  if(O.k==='formar')L.push('Equipa B: o objetivo é formar jogadores para a equipa principal.');
  else L.push((O.r===1?'É o plantel mais forte':'É o '+O.r+'.º plantel mais forte')+(g>=0?' da liga':'')+' (de '+n+').');
  const w=String(O.why||'');
  if(w.includes('inv'))L.push('Projeto com investidor: a direção quer mais.');
  if(w.includes('bom'))L.push('A época passada correu acima do esperado: a direção quer confirmá-la.');
  if(w.includes('mau'))L.push('A época passada correu abaixo do esperado: a direção quer melhorar.');
  if(w.includes('subiu'))L.push('Acabou de subir de divisão: a direção quer consolidar o clube.');
  if(w.includes('desceu'))L.push('Desceu de divisão: a direção quer voltar a subir depressa.');
  if(O.fi==='folha')L.push('Contas apertadas: a direção quer baixar os salários.');
  if(O.prom>0)L.push('Prometeste mais na entrevista: a direção pedia «'+ob47Lc(ob47Txt({k:O.bk,t:O.bt,n}))+'».');
  if(O.prom<0)L.push('Pediste menos na entrevista: a direção pedia «'+ob47Lc(ob47Txt({k:O.bk,t:O.bt,n}))+'».');
  return L;
}
function ob47ClubBody(id){
  const O=ob47Of(id),P=ob47Pos(id),c=clubCoach(id),yy=state.year+'/'+String(state.year+1).slice(-2);
  if(!O)return '<section class="fx-month ck-one"><header><span>Direção</span></header><p class="fx-empty">Este clube não joga nenhum campeonato esta época.</p></section>';
  let I=null;try{SG33T=null;I=sg33Info(id);}catch{}
  const rows=[['<b>'+esc(leagues[P?.g]??'Campeonato')+'</b>',esc(ob47Txt(O))+(O.prom>0?' <small class="muted">· prometido por ti</small>':O.prom<0?' <small class="muted">· pedido por ti</small>':''),P?.pos?P.pos+'.º':'—',ob47Tag(ob47V(O,P?.pos))]];
  for(const r of ob47CupRows(id))rows.push(['<b>'+esc(r.label)+'</b>',esc(r.goal),esc(r.status),ob47Tag(r.v)]);
  const yn=ob47YouthNow(id);
  rows.push(['<b>Formação</b>',O.yo+'% dos minutos a jogadores até 21 anos',yn==null?'—':yn+'%',ob47Tag(yn==null?['gr','Por começar']:yn>=O.yo?['ok','Cumpre']:yn>=O.yo*.6?['warn','Perto']:['bad','Abaixo'])]);
  if(!parentOf.has(id)){const f=ob47Fin(id,O);rows.push(['<b>Contas</b>',esc(OB47_FIN[O.fi]??'—'),esc(f.now),ob47Tag(f.v)]);}
  const tbl='<table class="fx-table ob47-t"><thead><tr><th>Competição</th><th>Objetivo da direção</th><th>Agora</th><th>Situação</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+r.join('</td><td>')+'</td></tr>').join('')+'</tbody></table>';
  const since=c&&Number.isFinite(c.hiredDay)?' · desde '+(()=>{try{return ct25Date(c.hiredDay);}catch{return '';}})():'';
  const coach='<section class="fx-month"><header><span>Treinador</span></header><p>'+(c?coachLink(c)+since:'<span class="muted">'+(cvOf(id)?'Interino · à procura de treinador':'—')+'</span>')+'</p>'+(I?'<p>Situação: '+sg33Badge(I)+'</p>':'')+'</section>';
  const F=ob47Fans(O);let fans='';
  if(F){const fv=ob47V(F,P?.pos);fans='<section class="fx-month"><header><span>Adeptos</span></header><p>Querem: <b>'+esc(ob47Lc(ob47Txt(F)))+'</b>'+(O.rv!=null&&clubs[O.rv]?' e ganhar ao rival '+crestBadge(O.rv,16)+' <button class="plink" data-act="club" data-id="'+O.rv+'">'+esc(club(O.rv))+'</button>':'')+'</p><p>'+ob47Tag(fv)+'</p></section>';}
  const why='<section class="fx-month"><header><span>Porquê este objetivo</span></header><ul class="ob47-why">'+ob47WhyList(id,O).map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul></section>';
  return '<div class="ob47-grid"><section class="fx-month"><header><span>Objetivos da direção</span><small>Época '+yy+'</small></header>'+tbl+'</section><div class="ob47-side">'+coach+fans+why+'</div></div>';
}
clubTabsPage=(prev=>function(id,own,extra={}){
  const cur=own?clubTab:oppTab;let html;
  if(cur==='direcao'){if(own)clubTab='info';else oppTab='info';try{html=prev(id,own,extra);}finally{if(own)clubTab='direcao';else oppTab='direcao';}}
  else html=prev(id,own,extra);
  try{
    const a=own?'club-tab':'opp-tab';
    html=html.replace(new RegExp('(<button data-'+a+'="info"[^>]*>Informação do clube</button>)'),'$1<button data-'+a+'="direcao"'+(cur==='direcao'?' class="on" aria-pressed="true"':'')+'>Direção</button>');
    if(cur==='direcao'){
      html=html.replace('<button data-'+a+'="info" class="on" aria-pressed="true">','<button data-'+a+'="info">');
      const h0=html.indexOf('fx-hero'),i=h0>=0?html.indexOf('</section>',h0):-1;
      if(i>=0)html=html.slice(0,i+10)+ob47ClubBody(id)+'</div>';
    }
  }catch(e){console.error(e);}
  return html;
})(clubTabsPage);
// ---- os outros treinadores julgados pelo objetivo do seu clube ----
sg33Info=function(team){
  const g=state.groups.findIndex(x=>x.includes(team));if(g<0)return null;
  const T=sg33Tab(g),i=T.rows.findIndex(r=>r.id===team),row=T.rows[i],size=T.ranked.length;
  const c=clubCoach(team);let O=null;try{O=ob47Of(team,!c?.user);}catch{}
  const exp=O&&O.k!=='formar'?O.t:T.ranked.indexOf(team)+1,tol=O&&O.k!=='formar'?ob47Tol(O):0;
  const j=row?.j??0,pos=row&&T.rows.some(r=>(r.j??0)>0)?i+1:null,gap=pos?pos-exp-tol:0,lim=Math.max(2,Math.round(size*.33));
  let s=0;if(c&&!c.user)s=c.sg33?.s??0;else if(c?.user)s=state.bdLadder?.stage??0;
  let lab,cls;
  if(!c){lab=cvOf(team)?'Sem treinador':'Interino';cls='x';}
  else if(s>=2){lab='Último aviso';cls='u';}
  else if(s===1){lab='Voto de confiança';cls='v';}
  else if(pos&&gap>=1&&j>=3){lab='Abaixo do objetivo';cls='a';}
  else{lab='Seguro';cls='s';}
  return {c,g,pos,exp,size,gap,lim,s,j,lab,cls,O,ol:O?ob47Txt(O):exp+'.º'};
};
sg33Week=function(day){
  if(state.sg33w===day)return;state.sg33w=day;SG33T=null;
  const S=u33On()?u33S():null;
  for(let g=0;g<state.groups.length;g++){
    const T=sg33Tab(g),size=T.ranked.length;if(size<4)continue;
    const lim=Math.max(2,Math.round(size*.33));
    let dv=1;try{dv=division(g);}catch{}
    T.rows.forEach((row,i)=>{
      const team=row.id,c=clubCoach(team);
      if(!c||c.user||parentOf.has(team)||cvOf(team))return;
      if((c.hiredDay??-1e15)>day-60*DAY)return;
      if(!((row.j??0)>=5))return;
      let O=null;try{O=ob47Of(team,true);}catch{}if(!O||O.k==='formar')return;
      const gap=i+1-O.t-ob47Tol(O),L=c.sg33??={s:0,d:0},fav=S&&S.pf.includes(team),ob=ob47Lc(OB47_L[O.k]??'');
      if(gap<=0){if(L.s>0){L.s=0;L.d=day;if(fav)u33Alert(team,'A direção '+jrDo(team)+' voltou a confiar em '+coachName(c)+': a equipa está no objetivo ('+(i+1)+'.º lugar).',false);}return;}
      if(gap<(L.s>=2?Math.max(1,Math.ceil(lim/2)):lim))return;
      if(L.s<2&&gap>=lim&&day-(L.d??0)>=28*DAY){
        L.s++;L.d=day;
        const t=L.s===1?'A direção '+jrDo(team)+' deu um voto de confiança ao treinador '+coachName(c)+' ('+(i+1)+'.º lugar; objetivo: '+ob+').':
          'Último aviso ao treinador '+coachName(c)+' '+jrDo(team)+': mais umas semanas assim e é despedido ('+(i+1)+'.º lugar; objetivo: '+ob+').';
        if(fav)u33Alert(team,t,true);else if(dv===1)cvNews(team,t);
        return;
      }
      if(L.s>=2&&day-(L.d??0)>=28*DAY&&Math.random()<.4){
        closeStint(c,'Despedido');c.sg33=null;c.rep=Math.max(0,c.rep-RP68.fired);cvOpen(team,'despedimento');
        const t=club(team)+' despediu o treinador '+coachName(c)+' depois do último aviso ('+(i+1)+'.º lugar; objetivo: '+ob+'). O adjunto fica como interino enquanto o clube procura treinador.';
        if(fav){S.al[team+'v']=state.today;u33Alert(team,t+' A vaga está aberta no Centro de emprego.',true);}else cvNews(team,t);
      }
    });
  }
  SG33T=null;
};
fireCheck=function(final){
  if(state.round<8&&!final)return;
  for(const c of state.coaches??[]){
    if(c.user||c.team==null||parentOf.has(c.team))continue;
    let O=null;try{O=ob47Of(c.team,true);}catch{}if(!O||O.k==='formar')continue;
    const g=ob47Gof(c.team);if(g<0)continue;
    let place;try{place=table(g).findIndex(r=>r.id===c.team)+1;}catch{continue;}
    if(!place)continue;
    const gap=place-O.t-ob47Tol(O);
    if((final&&gap>=2&&Math.random()<.5)||(!final&&gap>=Math.max(3,Math.round(O.n*.3))&&Math.random()<.3)){
      const team=c.team;closeStint(c,'Despedido');c.rep=Math.max(0,c.rep-RP68.fired);cvOpen(team,'despedimento');
      cvNews(team,club(team)+' despediu o treinador '+coachName(c)+' ('+place+'.º lugar; objetivo: '+ob47Lc(OB47_L[O.k]??'')+'). O adjunto fica como interino enquanto o clube procura treinador.');
    }
  }
};
rp68Objective=function(c){
  const g=state.groups.findIndex(x=>x.includes(c.team));if(g<0)return 0;
  const rows=table(g),place=rows.findIndex(r=>r.id===c.team)+1;
  if(!place||!rows.some(r=>r.id===c.team&&r.j>0))return 0;
  let exp,O=null;try{O=c.user&&c.team===state.team?ob47Of(c.team):ob47Of(c.team,true);}catch{}
  if(O&&O.k!=='formar')exp=O.t+ob47Tol(O);
  else if(c.user&&state.board?.team===c.team&&Number.isFinite(state.board.target))exp=state.board.target;
  else exp=expectedPlace(c.team)?.exp;
  if(!exp)return 0;
  const diff=exp-place;
  return (diff>=0?RP68.goal:0)+Math.max(-RP68.placeMax,Math.min(RP68.placeMax,diff*RP68.place));
};
ct25Goal=function(c){
  try{
    const g=ct25G(c.team);if(g<0)return null;
    const O=c.user?ob47Of(c.team):ob47Of(c.team,true),p=ct25Pos(c.team);
    return {comp:leagues[g],goal:O?ob47Txt(O):'—',pos:p?.pos?p.pos+'.º lugar':'Por começar'};
  }catch{return null;}
};
// ---- adeptos ----
vsFansExpect=function(){
  try{const O=ob47Of(state.team),F=ob47Fans(O);if(F)return 'Os adeptos querem: '+ob47Lc(ob47Txt(F))+(O.rv!=null&&clubs[O.rv]?' e ganhar ao rival '+club(O.rv):'')+'.';}catch{}
  return 'Os adeptos esperam uma época digna.';
};
vsComps=(prev=>function(){
  const out=prev();
  try{const O=ob47Of(state.team),F=ob47Fans(O),r=out[0];
    if(F&&r&&leagues.includes(r.label)){const P=ob47Pos(state.team);r.exp=ob47Txt(F);
      r.fan=!P?.pos?['y','À espera do início']:P.pos<=F.t?['g','Satisfeitos com a posição']:P.pos<=F.t+2?['y','Acham que a equipa devia estar melhor']:['r','Desiludidos com a posição'];}}
  catch(e){console.error(e);}
  return out;
})(vsComps);
// ---- notícias: objetivos da época, avaliação a meio e balanço no fim ----
function ob47NewsG(){
  if(!unemp()&&state.team!=null){const g=ob47Gof(state.team);return g>=0?g:null;}
  let c=null;try{c=u33Ctry();}catch{}if(c==null)return null;
  for(let g=0;g<state.groups.length;g++){if(promotionGroups.includes(g))continue;const id=state.groups[g]?.[0];if(id!=null&&clubs[id]?.country===c&&ob47Div(g)===1)return g;}
  return null;
}
function ob47SeasonNews(g){
  const S=ob47S(),yy=state.year+'/'+String(state.year+1).slice(-2),mine=!unemp()&&state.groups[g].includes(state.team);
  const O=mine?ob47Of(state.team):null,top=[...state.groups[g]].filter(id=>S.c[id]).sort((a,b)=>S.c[a].r-S.c[b].r)[0];
  pushNews({kind:mine?'board':'club',mine,team:mine?state.team:top,ob47n:{g,y:state.year},b40:'',subj:leagues[g]+': as direções apontam os objetivos',
    text:'As direções dos clubes apontaram os objetivos para '+yy+'.'+(O?' A direção '+jrDo(state.team)+' quer: '+ob47Lc(ob47Txt(O))+'.':'')+' Os adeptos também têm as suas expectativas.'});
}
function ob47NewsHtml(n){
  const S=ob47S(),{g,y}=n.ob47n;
  if(y!==state.year||S.y!==state.year)return '<p class="muted">Objetivos da época '+y+'/'+String(y+1).slice(-2)+'.</p>';
  const ids=(state.groups[g]??[]).filter(id=>S.c[id]).sort((a,b)=>S.c[a].r-S.c[b].r);
  return '<div class="ob47-news"><table class="fx-table ob47-t"><thead><tr><th>Clube</th><th>Dimensão</th><th>Objetivo da direção</th><th>Os adeptos querem</th></tr></thead><tbody>'+ids.map(id=>{
    const O=ob47Of(id),F=ob47Fans(O);
    return '<tr'+(id===state.team&&!unemp()?' class="me"':'')+'><td>'+crestBadge(id,18)+' <button class="plink" data-act="club" data-id="'+id+'">'+esc(club(id))+'</button></td><td>'+clubStars(id)+'</td><td>'+esc(ob47Txt(O))+'</td><td>'+esc(F?ob47Txt(F):'—')+'</td></tr>';
  }).join('')+'</tbody></table></div>';
}
function ob47Rows(team){
  const O=ob47Of(team),P=ob47Pos(team),R=[];if(!O)return R;
  R.push([leagues[P?.g]??'Campeonato',ob47Txt(O),P?.pos?P.pos+'.º lugar':'—',...ob47V(O,P?.pos)]);
  for(const r of ob47CupRows(team))R.push([r.label,r.goal,r.status,...r.v]);
  const yn=ob47YouthNow(team);R.push(['Formação',O.yo+'% dos minutos a jovens',yn==null?'—':yn+'%',...(yn==null?['gr','Por começar']:yn>=O.yo?['ok','Cumpre']:['warn','Abaixo'])]);
  if(!parentOf.has(team)){const f=ob47Fin(team,O);R.push(['Contas',OB47_FIN[O.fi]??'—',f.now,...f.v]);}
  return R;
}
function ob47MidNews(){
  const R=ob47Rows(state.team);if(!R.length)return;
  const good=R.filter(r=>r[3]==='ok'||r[3]==='up').length,bad=R.filter(r=>r[3]==='bad').length;
  const mood=bad===0&&good>=R.length-1?'está satisfeita':bad>=2||R[0][3]==='bad'?'está desiludida':'está dividida';
  pushNews({kind:'board',mine:true,team:state.team,b40:'',ob47e:{y:state.year,rows:R},subj:'A direção avalia a primeira metade da época',
    text:'A direção '+jrDo(state.team)+' fez o balanço da primeira metade da época e '+mood+': '+good+' de '+R.length+' objetivos dentro do esperado.'});
}
function ob47EvalHtml(n){
  const R=n.ob47e?.rows??[];
  return '<table class="fx-table ob47-t"><thead><tr><th>Competição</th><th>Objetivo</th><th>Agora</th><th>Situação</th></tr></thead><tbody>'+
    R.map(r=>'<tr><td><b>'+esc(r[0])+'</b></td><td>'+esc(r[1])+'</td><td>'+esc(r[2])+'</td><td>'+ob47Tag([r[3],r[4]])+'</td></tr>').join('')+'</tbody></table>';
}
function ob47EndNews(O,P){
  const uc=userCoach(),T=ob47Txt(O),n=O.n,bt=O.bt??O.t,B=O.prom?ob47Txt({k:O.bk,t:bt,n}):T;
  let subj,text,dr=0;
  if(O.prom>0){
    if(P.pos<=O.t){subj='Cumpriste o que prometeste';text='Na entrevista prometeste mais do que a direção pedia ('+ob47Lc(T)+') e cumpriste: '+P.pos+'.º lugar. A direção está encantada e a tua reputação sobe.';dr=2;}
    else if(P.pos<=bt){subj='Ficaste aquém do que prometeste';text='Prometeste '+ob47Lc(T)+' e acabaste em '+P.pos+'.º. É o que a direção pedia ('+ob47Lc(B)+'), mas a direção nota que prometeste mais do que deste.';dr=-1;}
    else{subj='Longe do que prometeste';text='Prometeste '+ob47Lc(T)+' e acabaste em '+P.pos+'.º, abaixo também do que a direção pedia ('+ob47Lc(B)+').';}
  }else if(O.prom<0){
    if(P.pos<=bt){subj='Melhor do que pediste';text='Na entrevista pediste menos ('+ob47Lc(T)+'), mas fizeste o que a direção queria: '+P.pos+'.º lugar. A tua reputação sobe.';dr=1;}
    else if(P.pos<=O.t+ob47Tol(O)){subj='Objetivo combinado cumprido';text='Cumpriste o objetivo combinado na entrevista ('+ob47Lc(T)+'): '+P.pos+'.º lugar.';}
    else{subj='Abaixo do objetivo combinado';text='Nem o objetivo que pediste na entrevista ('+ob47Lc(T)+') foi cumprido: '+P.pos+'.º lugar.';}
  }else{
    const v=ob47V(O,P.pos);
    subj=v[0]==='up'?'Época acima do objetivo':v[0]==='ok'?'Objetivo cumprido':v[0]==='warn'?'Perto do objetivo':'Abaixo do objetivo';
    text='O objetivo da direção era '+ob47Lc(T)+'. A equipa acabou em '+P.pos+'.º lugar.';
  }
  if(dr&&uc)uc.rep=Math.max(0,Math.min(100,(uc.rep??0)+dr));
  pushNews({kind:'board',mine:true,team:state.team,b40:'',subj:'Balanço da época: '+ob47Lc(subj),text:subj+'. '+text});
}
function ob47Close(){
  if(!state?.groups)return;
  const S=ob47S();if(S.end[state.year]||S.y!==state.year)return;S.end[state.year]=1;
  const H={};
  for(let g=0;g<state.groups.length;g++){
    if(promotionGroups.includes(g))continue;let rows=[];try{rows=table(g)??[];}catch{}
    rows.forEach((r,i)=>{const O=S.c[r.id];if(O&&H[r.id]==null)H[r.id]=[O.k,O.t,(r.j??0)>0?i+1:0,g];});
  }
  S.h[state.year]=H;for(const y of Object.keys(S.h))if(Number(y)<state.year-1)delete S.h[y];
  try{if(!unemp()&&state.team!=null){const O=ob47Of(state.team),P=ob47Pos(state.team);if(O&&P?.pos&&O.k!=='formar')ob47EndNews(O,P);}}catch(e){console.error(e);}
  for(const k of Object.keys(S.nw))if(Number(k)<state.year-1)delete S.nw[k];
}
advanceSeason=(prev=>function(...a){try{ob47Close();}catch(e){console.error(e);}const r=prev(...a);try{const S=state?.ob47;if(S){if(S.u&&S.u.y<state.year)S.u=null;S.y=null;}OB47.feat=null;}catch(e){console.error(e);}return r;})(advanceSeason);
function ob47Day(day){
  if(!state?.groups||!state.coachProfileDone)return;
  const S=ob47Ensure();ob47SyncBoard();
  if(!S.nw[state.year]){const g=ob47NewsG();if(g!=null){S.nw[state.year]=1;ob47SeasonNews(g);}}
  if(!nwMonday(day)||unemp()||state.team==null)return;
  const O=ob47Of(state.team),F=ob47Fans(O),P=ob47Pos(state.team);
  if(F&&P?.pos&&P.j>=5){if(P.pos<=F.t)changeFanMood(1);else if(P.pos>F.t+1)changeFanMood(-2);}
  const m=new Date(day).getUTCMonth();
  if(!S.me[state.year]&&m>=1&&m<=6&&P?.j>=3){S.me[state.year]=1;ob47MidNews();}
}
moodDay=(prev=>function(day){prev(day);try{ob47Day(day);}catch(e){console.error(e);}})(moodDay);
renderView=(prev=>function(){try{if(state?.groups&&!titleOpen)ob47SyncBoard();}catch(e){console.error(e);}prev();try{if(state&&tab==='Centro de emprego'&&!titleOpen)ob47CeDom();}catch(e){console.error(e);}})(renderView);
// ---- Centro de emprego: coluna «A direção quer» ----
function ob47CeDom(){
  const t=document.querySelector('#app .ce25-sec table');if(!t||t.dataset.ob47)return;t.dataset.ob47='1';
  const hr=t.querySelector('thead tr');if(!hr)return;
  const th=document.createElement('th');th.textContent='A direção quer';hr.insertBefore(th,hr.children[4]??null);
  for(const tr of t.querySelectorAll('tbody tr')){
    const td=document.createElement('td');td.className='ob47-ce';let txt='—';
    const cb=tr.querySelector('[data-act="club"][data-id]'),nb=tr.querySelector('[data-nat91]');
    if(cb){const O=ob47Of(Number(cb.dataset.id),true);if(O)txt=ob47Txt(O);}
    else if(nb){const T=NT20_T[nt20Tier(nb.dataset.nat91)];if(T)txt=T.goal;}
    td.textContent=txt;tr.insertBefore(td,tr.children[4]??null);
  }
}
// ---- mensagens ----
ibCard=(prev=>function(n){
  let h=prev(n);
  try{
    if(n?.iv32inv!=null&&clubs[n.iv32inv]){const O=ob47Of(n.iv32inv,true);if(O)h='<p class="ob47-inv">A direção quer: <b>'+esc(ob47Txt(O))+'</b></p>'+h;}
    if(n?.ob47n)h=ob47NewsHtml(n)+h;
    if(n?.ob47e)h=ob47EvalHtml(n)+h;
  }catch(e){console.error(e);}
  return h;
})(ibCard);
// ---- entrevista: o presidente diz o objetivo e tu respondes ----
function ob47IvQ(it){
  const P=iv32Prof(it);
  if(it.k==='nt'){
    const c=it.t,T=nt20Tier(c),pr=nt20TargetLabel(state.nt20.m[c]?.t)||'próxima grande prova',G=i=>ob47Lc(NT20_T[i].goal);
    return ['obj','Presidente da federação','«A federação quer: '+G(T)+' no '+pr+'. É isso que nos promete?»',[
      ['Aceito','É um objetivo justo para esta seleção. Conte com isso.',1],
      T>0?['Prometo mais','Esta seleção pode ir mais longe: '+G(T-1)+'.',T<=1?2:1]:['Confirmo','É para isso que venho: lutar pelo título.',2],
      T<3?['Peço menos','É um ciclo de renovação. Para já: '+G(T+1)+'.',-1]:['Peço tempo','É um grupo em construção. Vamos crescer prova a prova.',0],
      ['Jovens','Levar jovens a cada prova e preparar o futuro; o resultado vem depois.',P.jov?2:T<=1?-2:0]]];
  }
  const team=it.t,O=ob47Of(team,true);if(!O)return null;
  const g=ob47Gof(team),L=ob47Ladder(ob47Feat(g));
  let i=O.k==='descida'||O.k==='digna'?L.length-1:L.findIndex(x=>x.k===O.k);if(i<0)i=L.length-1;
  const up=i>0?{...L[i-1],n:O.n}:null,dn=i<L.length-1?{...L[i+1],n:O.n}:null;
  const A=(()=>{try{return !!prjOf(team);}catch{return false;}})()||clubStarValue(team)>=4||P.amb==='titulo'||P.amb==='subir';
  const C=!!state.crisis?.[owningClub(team)]||P.din==='pobre',real=up?up.t>=O.r-1:true;
  let next=false;try{next=!!seasonOver();}catch{}
  return ['obj','Presidente','«Para '+(next?'a próxima época':'esta época')+', a direção quer: '+ob47Lc(ob47Txt(O))+'. É isso que nos promete?»',[
    ['Aceito','É um objetivo justo para este plantel. Conte com isso.',1],
    up?['Prometo mais','Com este plantel podemos ir mais longe: '+ob47Lc(ob47Txt(up))+'.',real?(A?2:1):0]:['Confirmo','É para isso que venho. Não aceito outra coisa.',A?2:1],
    dn?['Peço menos','O plantel precisa de tempo. Este ano: '+ob47Lc(ob47Txt(dn))+'.',C?1:A?-2:-1]:['Peço tempo','É uma época difícil. Vamos lutar até ao fim, jogo a jogo.',C?1:0],
    ['Projeto',(dn?'Este ano '+ob47Lc(OB47_L[dn.k])+' com jovens da casa; daqui a duas épocas, mais.':'Este ano lançar jovens da casa e crescer; daqui a duas épocas, mais.'),P.jov?2:A?-2:0]]];
}
iv32Q=(prev=>function(it,topic){
  if(topic==='obj'){try{const q=ob47IvQ(it);if(q)return q;}catch(e){console.error(e);}}
  return prev(it,topic);
})(iv32Q);
function ob47IvStrip(it){
  if(it.k==='nt'){const T=NT20_T[nt20Tier(it.t)];return '<div class="ob47-iv"><div><small>Objetivo da federação</small><b>'+esc(T?.goal??'—')+'</b></div><div><small>Prova</small><b>'+esc(nt20TargetLabel(state.nt20.m[it.t]?.t))+'</b></div></div>';}
  const O=ob47Of(it.t,true);if(!O)return '';
  let cup=null;try{cup=ob47CupRows(it.t)[0];}catch{}
  const cells=[['Objetivo da direção',ob47Txt(O)],cup?[cup.label,cup.goal]:null,['Formação',O.yo+'% dos minutos a jovens'],!parentOf.has(it.t)?['Contas',OB47_FIN[O.fi]??'—']:null].filter(Boolean);
  return '<div class="ob47-iv">'+cells.map(([a,b])=>'<div><small>'+esc(a)+'</small><b>'+esc(b)+'</b></div>').join('')+'</div>';
}
iv32Panel=(prev=>function(it){
  let h=prev(it);
  try{
    if(IV32.view==='q'&&it.q[it.a.length]==='obj')h=h.replace('<h3 class="iv32-qt">',ob47IvStrip(it)+'<h3 class="iv32-qt">');
    const ob=it.off?.ob47;
    if(IV32.view==='off'&&ob&&ob.s)h=h.replace('<p class="muted">Válida até','<p class="ob47-note">'+(ob.s>0?'Prometeste mais do que '+(it.k==='club'?'a direção':'a federação')+' pedia':'Pediste menos do que '+(it.k==='club'?'a direção':'a federação')+' pedia')+' ('+esc(ob47Lc(ob.base))+'). É por isto que vais ser julgado.</p><p class="muted">Válida até');
  }catch(e){console.error(e);}
  return h;
})(iv32Panel);
// o que respondeste à pergunta do objetivo
function ob47Prom(it){
  const qi=it.q.indexOf('obj');if(qi<0)return null;const a=it.a[qi];if(a==null)return null;
  if(it.k==='nt'){const T=nt20Tier(it.t),s=a===1?(T>0?1:0):(a===2||a===3)?(T<3?-1:0):0;return {s,yo:null,txt:NT20_T[Math.max(0,Math.min(3,T-s))].goal,base:NT20_T[T].goal};}
  const O=ob47Of(it.t,true);if(!O)return null;
  const L=ob47Ladder(ob47Feat(ob47Gof(it.t)));let i=O.k==='descida'||O.k==='digna'?L.length-1:L.findIndex(x=>x.k===O.k);if(i<0)i=L.length-1;
  const s=a===1?(i>0?1:0):(a===2||a===3)?(i<L.length-1?-1:0):0,X=s?ob47Shift(it.t,O,s):O;
  return {s,yo:a===3?Math.max(20,O.yo):null,txt:ob47Txt({...O,k:X.k,t:X.t}),base:ob47Txt(O)};
}
iv32Decide=(prev=>function(it){
  prev(it);
  try{if(it.st==='offer'&&it.off&&!it.off.ob47){const p=ob47Prom(it);if(p){it.off.goal=p.txt+(p.s>0?' · prometido por ti':p.s<0?' · pedido por ti':'')+(p.yo?' · '+p.yo+'% de minutos a jovens':'');it.off.ob47={s:p.s,yo:p.yo,base:p.base};}}}
  catch(e){console.error(e);}
})(iv32Decide);
iv32Sign=(prev=>function(it){
  const ob=it?.off?.ob47,k=it?.k,t=it?.t;
  prev(it);
  try{
    if(!ob||it.st!=='done')return;const S=ob47S();
    if(k==='club'&&!unemp()&&state.team===t){let y=state.year;try{if(seasonOver())y++;}catch{}S.u={team:t,y,s:ob.s,yo:ob.yo??null};ob47SyncBoard();}
    else if(k==='nt')S.nt={c:t,s:ob.s};
  }catch(e){console.error(e);}
})(iv32Sign);
// seleções: a avaliação usa o objetivo prometido
nt20Tier=(prev=>function(c){const t=prev(c);return OB47.ntc!=null&&OB47.ntc===c?Math.max(0,Math.min(3,t-OB47.nts)):t;})(nt20Tier);
nt21Judge=(prev=>function(E,c,final){
  const S=state?.ob47,p=S?.nt;if(!p||p.c!==c||!p.s)return prev(E,c,final);
  OB47.ntc=c;OB47.nts=p.s;
  try{return prev(E,c,final);}finally{OB47.ntc=null;OB47.nts=0;if(final)S.nt=null;}
})(nt21Judge);
"""

CSS = r"""
/* V6.47 · objetivos da direção */
.ob47-v{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.72rem;font-weight:800;white-space:nowrap}
.ob47-v.up{background:#2a6fb0;color:#e2f0ff}.ob47-v.ok{background:#1f6f43;color:#d8ffe8}.ob47-v.warn{background:#8a6a00;color:#fff3c4}
.ob47-v.bad{background:#8e1d1d;color:#ffe0e0}.ob47-v.gr{background:#2b3346;color:#c9cfdb}
#app .ob47-grid{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:12px;align-items:start}
#app .ob47-side{display:flex;flex-direction:column;gap:12px}
#app .ob47-side p{margin:6px 12px}
#app .ob47-why{margin:6px 0 8px;padding-left:28px}#app .ob47-why li{margin:3px 0}
.ob47-t td{vertical-align:middle}#app .ob47-t th:nth-child(-n+2),#app .ob47-t td:nth-child(-n+2){text-align:left}.ob47-t tr.me td{background:#ffd56e14}
.ob47-iv{display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 10px}
.ob47-iv div{background:#0d0f14cc;border:1px solid #ffd56e55;border-radius:8px;padding:5px 10px}
.ob47-iv small{display:block;font-size:.62rem;letter-spacing:.06em;text-transform:uppercase;color:#aab3c5;font-weight:700}
.ob47-iv b{color:#ffd56e}
.ob47-inv{margin:6px 0;padding:6px 10px;border-left:3px solid #ffd56e;background:#ffd56e12}
.ob47-note{margin:6px 0;padding:6px 10px;border-left:3px solid #6fb3ff;background:#2a6fb022}
.ob47-ce{font-size:.8rem}
.ob47-news{margin-top:6px}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
