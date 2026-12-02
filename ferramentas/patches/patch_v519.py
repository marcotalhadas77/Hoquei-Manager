"""V5.19 · Ficha de todos os jogos (pedido do utilizador: «os jogos de todos os campeonatos têm fichas se clicarmos?»
→ «Sim, faz para todos os jogos do jogo»; e «assim não fica mais fácil quando vemos os resultados ao vivo em dia de jogo?»).
- Os jogos simulados (todas as ligas, taças, Europa, Elite Cup…) passam a guardar a ficha: marcadores com o minuto e quem
  assistiu (livres diretos/penáltis marcados como «ld»), cartões com o minuto (azul, amarelo, vermelho por 2.º amarelo),
  cinco inicial e suplentes de cada equipa e a nota de cada jogador. Os golos e cartões são os mesmos que contam para as
  estatísticas (o jogo regista-os quando os dá); só os minutos são sorteados.
- Os teus jogos ao vivo usam o que já ficava guardado (relato, convocados, notas).
- Carregar num resultado (páginas Jogos das competições, Calendário, quadros das taças, resultados do clube, confronto
  direto, resumo da jornada nas mensagens) abre uma janela com a ficha: competição, fase, data e hora, pavilhão, público,
  árbitros, golos com o resultado a cada golo, cartões, equipas e notas.
- «Outros jogos» no jogo ao vivo: só o resultado certo ao minuto certo (os golos entram nos minutos da ficha); sem nomes
  nem fichas aí (indicação do utilizador: «nos jogos ao vivo só queria o resultado certo ao minuto certo»).
- Corrige o resumo da jornada (V5.18), que não aparecia quando um jogador da Equipa da jornada ficou sem clube.
Jogos jogados antes desta versão só mostram o que tinham (resultado, cartões e faltas em números)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V5.19 · Ficha de todos os jogos =====
const GS={cur:null};
function gsRand(n){return Array.from({length:n},()=>1+Math.floor(Math.random()*matchLength)).sort((x,y)=>x-y);}
creditGoal=(prev=>function(shooter,assist=null){
  const C=GS.cur;
  if(C&&shooter){C.goals.push([shooter.id,assist?.id??-1,C.direct?1:0,shooter.team]);C.direct=false;}
  return prev(shooter,assist);
})(creditGoal);
directScores=(prev=>function(...a){const r=prev(...a);if(GS.cur&&r)GS.cur.direct=true;return r;})(directScores);
simulateCards=function(skaters,fouls,label){
  const cautions=new Set(),dismissed=new Set(),C=GS.cur,team=skaters[0]?.team;
  let yellow=0,blue=0;
  for(let i=0;i<fouls;i++){
    const eligible=skaters.filter(p=>!dismissed.has(p.id));
    if(!eligible.length)break;
    const draw=Math.random();
    if(draw>=.21)continue;
    const p=state.players[disciplinePick(eligible.map(q=>q.id))];
    if(draw<.075){blue++;if(C)C.cards.push([p.id,'b',team]);}
    else{
      yellow++;
      if(cautions.has(p.id)){dismissed.add(p.id);banPlayer(p,label);if(C)C.cards.push([p.id,'r',team]);}
      else{cautions.add(p.id);if(C)C.cards.push([p.id,'y',team]);}
    }
  }
  return {yellow,blue,red:dismissed.size};
};
matchSquad=(prev=>function(players,five,...r){
  const out=prev(players,five,...r),C=GS.cur;
  if(C&&five?.length){const t=state.players[five[0]]?.team,s=t===C.home?0:t===C.away?1:-1;if(s>=0)C.lin[s]=[five.slice(),out.filter(id=>!five.includes(id))];}
  return out;
})(matchSquad);
plRecordGame=(prev=>function(list,info){
  const C=GS.cur;if(C&&Array.isArray(list))C.rt=list.map(x=>[x.id,Math.round(x.r*10)/10]);
  return prev(list,info);
})(plRecordGame);
function gsStore(g,C){
  const side=t=>t===g.home?0:t===g.away?1:-1;
  const goals=C.goals.map(x=>({s:side(x[3]),pid:x[0],aid:x[1],k:x[2]})).filter(x=>x.s>=0);
  for(let i=goals.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[goals[i],goals[j]]=[goals[j],goals[i]];}
  const gm=gsRand(goals.length),cards=C.cards.map(x=>({s:side(x[2]),pid:x[0],c:x[1]})).filter(x=>x.s>=0),cm=gsRand(cards.length);
  g.sh={g:goals.map((x,i)=>[gm[i],x.s,x.pid,x.aid,x.k]),c:cards.map((x,i)=>[cm[i],x.s,x.pid,x.c]),l:C.lin,r:C.rt};
}
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  if(GS.cur)return prev(home,away,label,round,knockout,fixture);
  const C=GS.cur={home,away,goals:[],cards:[],lin:[null,null],rt:null,direct:false};
  let g;
  try{g=prev(home,away,label,round,knockout,fixture);}
  finally{GS.cur=null;}
  try{if(g&&!g.events&&!g.sh&&isPlayed(g))gsStore(g,C);}catch(e){console.error(e);}
  return g;
})(play);
// ---------- procurar o jogo ----------
function gsKey(g){return [g.label,g.round??'',g.slot??'',g.home,g.away].join('|');}
function gsAll(){
  const out=[...(state.games??[]),...(state.playedMatches??[])];
  for(const c of state.cups??[])out.push(...(c?.games??[]));
  try{for(const c of [...(state.clubCups??[]),...domesticCupEditions()])out.push(...(c?.games??[]));}catch(e){console.error(e);}
  try{if(OTH.shown)out.push(...OTH.shown.values());}catch{}
  return out;
}
function gsFind(key){
  const [label,round,slot,home,away]=String(key).split('|');
  const all=gsAll().filter(g=>g&&isPlayed(g)&&g.label===label&&String(g.home)===home&&String(g.away)===away&&
    (round==='*'||String(g.round??'')===round)&&(slot==='*'||String(g.slot??'')===slot));
  if(round==='*')return all.at(-1)??null;
  return all.find(g=>g.events)??all.find(g=>g.sh)??all.at(-1)??null;
}
// ---------- dados da ficha ----------
function gsData(g){
  const P=id=>state.players[id];
  if(Array.isArray(g.events)){
    const S=t=>t===g.home?0:1;
    const goals=g.events.filter(e=>e.type==='goal').map(e=>({m:e.minute,s:S(e.team),pid:e.scorerId,name:e.name,aid:e.assistId,k:e.pen?2:e.direct?1:0}));
    const cards=g.events.filter(e=>e.type==='card').map(e=>({m:e.minute,s:S(e.team),pid:e.playerId,name:e.name,c:(e.color??'y')[0]}));
    let lin=[null,null];
    const sh=g.sheet;
    if(sh?.called){
      const mine=sh.called.map(P).find(Boolean)?.team,ms=mine===g.home?0:mine===g.away?1:(g.home===state.team?0:1);
      const op=sh.opponentCalled??[],f1=sh.openingFive??sh.called.slice(0,5);
      lin[ms]=[f1,sh.called.filter(id=>!f1.includes(id))];
      lin[1-ms]=[op.slice(0,5),op.slice(5)];
    }
    const rt=new Map((g.ratings??[]).map(x=>[x.id,x.r]));
    return {goals,cards,lin,rt,full:true};
  }
  if(g.sh){
    const goals=g.sh.g.map(x=>({m:x[0],s:x[1],pid:x[2],aid:x[3]>=0?x[3]:null,k:x[4]}));
    const cards=g.sh.c.map(x=>({m:x[0],s:x[1],pid:x[2],c:x[3]}));
    return {goals,cards,lin:g.sh.l??[null,null],rt:new Map(g.sh.r??[]),full:true};
  }
  return {goals:[],cards:[],lin:[null,null],rt:new Map(),full:false};
}
function gsName(pid,name){const p=state.players[pid];return p?playerLink(p):esc(name??'—');}
function gsNum(v){return String(v).replace('.',',');}
function gsHtml(g,lim=Infinity){
  const D0=gsData(g),P=id=>state.players[id],live=lim<Infinity;
  const D=live?{...D0,goals:D0.goals.filter(x=>x.m<=lim),cards:D0.cards.filter(x=>x.m<=lim),rt:new Map()}:D0;
  const sa=live?D.goals.filter(x=>x.s===0).length:g.a,sb=live?D.goals.filter(x=>x.s===1).length:g.b;
  const notes=live?'':[g.extraTime?'Prolongamento '+g.extraTime.join('–'):'',g.penaltyScore?'Penáltis '+g.penaltyScore.join('–'):'',g.aggregate?'Agregado '+g.aggregate.join('–'):'',
    g.penalties&&g.winner!=null?esc(club(g.winner))+' venceu nos penáltis':''].filter(Boolean).join(' · ');
  let stage='';try{stage=fxStage(g);}catch{}
  let when='';try{when=matchDate(g)+' · '+kickoff(g);}catch{}
  const team=(id,s)=>'<div class="gs-team'+(s?' a':'')+(id===state.team?' mine':'')+'">'+crestBadge(id,52)+'<strong>'+esc(club(id))+'</strong></div>';
  const f=g.finance??{};
  let venue='';try{venue=f.arena?f.arena+(f.venue?' ('+f.venue+')':''):(gameVenue(g)?.name??'');}catch{}
  let refs='';try{refs=(gameReferees(g)??[]).map(r=>r[1]).filter(Boolean).join(' e ');}catch{}
  const info=[venue?'Pavilhão: '+esc(venue)+(g.neutral?' · campo neutro':''):'',f.attendance?'Público: '+f.attendance.toLocaleString('pt-PT')+(f.capacity?' / '+f.capacity.toLocaleString('pt-PT'):''):'',refs?'Árbitros: '+esc(refs):''].filter(Boolean).join(' · ');
  // golos
  let ra=0,rb=0;
  const goals=[...D.goals].sort((x,y)=>x.m-y.m).map(x=>{
    if(x.s===0)ra++;else rb++;
    const who=gsName(x.pid,x.name)+(x.k===2?' <small>(pen.)</small>':x.k===1?' <small>(ld)</small>':'')+(x.aid!=null&&P(x.aid)?'<small class="gs-as">assist. '+esc(P(x.aid).name)+'</small>':'');
    return '<div class="gs-ev"><span class="h">'+(x.s===0?who:'')+'</span><b>'+Math.max(1,Math.round(x.m))+'′<small>'+ra+'–'+rb+'</small></b><span class="a">'+(x.s===1?who:'')+'</span></div>';
  }).join('');
  const goalsSec=D.full?(goals||'<p class="gs-empty">Sem golos.</p>')+(g.extraTime&&!live&&!Array.isArray(g.events)?'<p class="gs-empty">Prolongamento: '+g.extraTime.join('–')+'</p>':''):
    '<p class="gs-empty">Este jogo foi jogado antes de os marcadores ficarem registados nas fichas.</p>';
  const CN={y:'Amarelo',b:'Azul',r:'Vermelho'};
  const cards=[...D.cards].sort((x,y)=>x.m-y.m).map(x=>{
    const who='<i class="gs-card '+x.c+'" title="'+(CN[x.c]??'')+'"></i>'+gsName(x.pid,x.name);
    return '<div class="gs-ev"><span class="h">'+(x.s===0?who:'')+'</span><b>'+Math.max(1,Math.round(x.m))+'′</b><span class="a">'+(x.s===1?who:'')+'</span></div>';
  }).join('');
  let cardsSec=cards;
  if(!D.full&&g.cards){const c=k=>{const o=g.cards[k]??{};return ['y','b','r'].map(x=>'<i class="gs-card '+x+'"></i>'+(o[{y:'yellow',b:'blue',r:'red'}[x]]??0)).join(' ');};cardsSec='<div class="gs-ev"><span class="h">'+c('a')+'</span><b></b><span class="a">'+c('b')+'</span></div>';}
  if(!cardsSec)cardsSec='<p class="gs-empty">Sem cartões.</p>';
  const fouls=g.fouls&&!live?'<p class="gs-fouls">Faltas de equipa: '+g.fouls.a+' – '+g.fouls.b+'</p>':'';
  // equipas
  const gm=new Map();for(const x of D.goals)gm.set(x.pid,(gm.get(x.pid)??0)+1);
  const cm=new Map();for(const x of D.cards)cm.set(x.pid,x.c);
  const row=(id,i)=>{const p=P(id);if(!p)return '';const r=D.rt.get(id);
    return '<li><span class="n">'+(p.shirt??'')+'</span><span class="nm">'+playerLink(p)+(i===0||p.role==='GR'&&i<0?' <small>GR</small>':'')+
      (gm.get(id)?' <em class="gs-g">'+'●'.repeat(Math.min(gm.get(id),5))+'</em>':'')+(cm.get(id)?'<i class="gs-card '+cm.get(id)+'"></i>':'')+'</span><b>'+(r!=null?gsNum(r):'')+'</b></li>';};
  const side=s=>{const L=D.lin[s];const id=s?g.away:g.home;
    if(!L)return '<div><h5>'+esc(club(id))+'</h5><p class="gs-empty">—</p></div>';
    return '<div><h5>'+crestBadge(id,18)+' '+esc(club(id))+'</h5><h6>Cinco inicial</h6><ul>'+L[0].map((x,i)=>row(x,i)).join('')+'</ul>'+
      (L[1]?.length?'<h6>Suplentes</h6><ul>'+L[1].map(x=>row(x,-1)).join('')+'</ul>':'')+'</div>';};
  const lin=D.lin[0]||D.lin[1]?'<section class="gs-sec"><h4>Equipas</h4><div class="gs-lin">'+side(0)+side(1)+'</div></section>':'';
  return '<div class="gs-box" role="dialog" aria-label="Ficha do jogo"><button class="gs-x" data-gs-close aria-label="Fechar">×</button>'+
    '<div class="gs-eyebrow">'+esc(g.label)+(stage?' · '+esc(stage):'')+(when?' · '+esc(when):'')+(live?' · <span class="gs-live">Ao vivo · '+lim+'′</span>':'')+'</div>'+
    '<div class="gs-score">'+team(g.home,0)+'<div class="gs-big">'+sa+'<span>–</span>'+sb+'</div>'+team(g.away,1)+'</div>'+
    (notes?'<p class="gs-notes">'+notes+'</p>':'')+(info?'<p class="gs-info">'+info+'</p>':'')+
    '<div class="gs-grid"><section class="gs-sec"><h4>Golos</h4>'+goalsSec+'</section><section class="gs-sec"><h4>Cartões</h4>'+cardsSec+fouls+'</section></div>'+lin+'</div>';
}
function gsLiveLimit(g){
  try{
    const L=state.match;if(!L||(L.minute??0)>=matchLength||!OTH.shown||![...OTH.shown.values()].includes(g))return Infinity;
    const d=fixtureDay({home:g.home,away:g.away,label:g.label,round:g.round}),day=fixtureDay(L);
    if(d>day)return -1;
    return d===day?Math.max(0,Math.floor(L.minute??0)):Infinity;
  }catch(e){return Infinity;}
}
function gsOpen(key){
  const g=gsFind(key);if(!g)return;
  const lim=gsLiveLimit(g);if(lim<0)return;
  document.getElementById('gsOv')?.remove();
  const ov=document.createElement('div');ov.id='gsOv';ov.className='gs-ov';
  try{ov.innerHTML=gsHtml(g,lim);}catch(e){console.error(e);return;}
  document.body.appendChild(ov);
}
window.addEventListener('click',e=>{
  const ov=document.getElementById('gsOv');
  if(ov){
    if(e.target===ov||e.target.closest?.('[data-gs-close]')){e.preventDefault();e.stopPropagation();ov.remove();return;}
    if(ov.contains(e.target)){if(e.target.closest('[data-player]'))ov.remove();return;}
  }
  const t=e.target.closest?.('[data-gs]');if(!t||typeof state==='undefined'||!state)return;
  const inner=e.target.closest('button,select,input,a,[data-act],[data-player]');
  if(inner&&inner!==t&&t.contains(inner))return;
  e.preventDefault();e.stopPropagation();gsOpen(t.dataset.gs);
},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'){const ov=document.getElementById('gsOv');if(ov){ov.remove();e.stopPropagation();}}},true);
// ---------- resultados clicáveis ----------
result=(prev=>function(g){
  const h=prev(g);
  if(!g||!isPlayed(g)||typeof g.home!=='number')return h;
  return h.replace('<strong>','<strong class="gs-link" data-gs="'+esc(gsKey(g))+'" title="Ver a ficha do jogo">');
})(result);
fxBug=(prev=>function(g,o){
  const h=prev(g,o);
  if(!g||!isPlayed(g)||typeof g.home!=='number')return h;
  return h.replace('<div class="fx-bug','<div data-gs="'+esc(gsKey(g))+'" title="Ver a ficha do jogo" class="gs-click fx-bug');
})(fxBug);
cupBracket=function(cup,rule){
  const stages=[];
  for(const g of [...cup.schedule].sort((a,b)=>a.slot-b.slot)){
    if(g.stage.startsWith('Grupo'))continue;
    let s=stages.find(x=>x.name===g.stage);
    if(!s)stages.push(s={name:g.stage,games:[]});
    const r=cup.games.find(x=>compareCupGame(g,x));
    s.games.push(r?{...g,...r}:g);
  }
  if(!stages.length)return '';
  return stages.map(s=>'<div class="fx-dayhead">'+esc(s.name)+'</div>'+s.games.map(g=>{
    const done=isPlayed(g),w=g.winner??(done?(g.a>g.b?g.home:g.b>g.a?g.away:null):null);
    const side=id=>'<span class="ko-team'+(w===id?' win':'')+(id===state.team?' mine':'')+'">'+crestBadge(id,22)+'<b>'+esc(club(id))+'</b></span>';
    return '<div class="ko-tie'+(done?' gs-click" data-gs="'+esc(gsKey(g))+'" title="Ver a ficha do jogo':'')+'">'+side(g.home)+'<span class="ko-score">'+(done?g.a+'–'+g.b+(g.penaltyScore?'<small>pen. '+g.penaltyScore.join('–')+'</small>':''):'vs')+'</span>'+side(g.away)+'</div>';
  }).join('')).join('');
};
jrRsHtml=(prev=>function(J){
  let h=prev(J),i=0;
  return h.replace(/<div class="jr-row/g,m=>{const r=J.res?.[i++];return r?'<div data-gs="'+esc([J.label,'*','*',r.h,r.a].join('|'))+'" title="Ver a ficha do jogo" class="gs-click jr-row':m;});
})(jrRsHtml);
// ---------- outros jogos ao vivo: minutos e marcadores da ficha ----------
othMinutes=(prev=>function(g,n,salt){
  const s=salt===1?0:1;
  if(g?.sh){const m=g.sh.g.filter(x=>x[1]===s).map(x=>x[0]).sort((x,y)=>x-y);if(m.length===n)return m;}
  return prev(g,n,salt);
})(othMinutes);
"""
CSS = r"""
/* ===== V5.19 · Ficha do jogo ===== */
.gs-click{cursor:pointer}
.gs-click:hover{outline:1px solid rgba(255,213,110,.45);outline-offset:-1px}
.gs-link{cursor:pointer;text-decoration:underline dotted rgba(255,213,110,.6);text-underline-offset:3px}
.gs-link:hover{color:#ffd56e}
.gs-ov{position:fixed;inset:0;z-index:9000;background:rgba(4,7,12,.74);display:flex;align-items:center;justify-content:center}
.gs-box{position:relative;width:min(1000px,94vw);max-height:90vh;overflow:auto;background:#111725;border:1px solid rgba(255,213,110,.35);border-radius:10px;padding:18px 24px 22px;box-shadow:0 24px 70px rgba(0,0,0,.6);color:#e8ecf3}
.gs-x{position:absolute;top:10px;right:12px;width:32px;height:32px;border-radius:50%;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:#e8ecf3;font-size:1.3rem;line-height:1;cursor:pointer}
.gs-x:hover{border-color:#ffd56e;color:#ffd56e}
.gs-eyebrow{color:#ffd56e;text-transform:uppercase;font-size:.78rem;letter-spacing:.08em;font-weight:700;padding-right:40px}
.gs-score{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:22px;margin:14px 0 6px}
.gs-team{display:flex;align-items:center;gap:12px;font-size:1.25rem}
.gs-team.a{flex-direction:row-reverse;text-align:right}
.gs-team.mine strong{color:#ffd56e}
.gs-big{font-size:2.6rem;font-weight:800;display:flex;gap:10px;align-items:center}
.gs-big span{color:#9aa4b2;font-weight:400}
.gs-live{color:#7ee2a0}
.gs-notes{text-align:center;color:#ffd56e;margin:2px 0}
.gs-info{text-align:center;color:#9aa4b2;font-size:.85rem;margin:4px 0 10px}
.gs-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.gs-sec{margin-top:10px}
.gs-sec h4{text-transform:uppercase;font-size:.8rem;letter-spacing:.08em;margin:0 0 6px;padding-bottom:6px;border-bottom:1px solid rgba(255,255,255,.1)}
.gs-sec h4::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#ffd56e;margin-right:8px;vertical-align:1px}
.gs-ev{display:grid;grid-template-columns:1fr 74px 1fr;align-items:center;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.05)}
.gs-ev .h{text-align:right}
.gs-ev>b{text-align:center;font-weight:700}
.gs-ev>b small{display:block;color:#9aa4b2;font-weight:400;font-size:.72rem}
.gs-as{display:block;color:#9aa4b2;font-size:.72rem}
.gs-card{display:inline-block;width:9px;height:13px;border-radius:2px;vertical-align:-2px;margin:0 5px}
.gs-card.y{background:#f2c94c}.gs-card.b{background:#3b82f6}.gs-card.r{background:#e5484d}
.gs-empty{color:#9aa4b2;font-size:.85rem;margin:6px 0}
.gs-fouls{color:#9aa4b2;font-size:.82rem;margin:8px 0 0;text-align:center}
.gs-lin{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.gs-lin h5{margin:4px 0;font-size:.95rem;display:flex;align-items:center;gap:6px}
.gs-lin h6{margin:8px 0 2px;font-size:.72rem;text-transform:uppercase;color:#9aa4b2;letter-spacing:.06em}
.gs-lin ul{list-style:none;margin:0;padding:0}
.gs-lin li{display:grid;grid-template-columns:30px 1fr 40px;align-items:center;padding:3px 0;border-bottom:1px solid rgba(255,255,255,.05)}
.gs-lin li .n{color:#9aa4b2;text-align:center}
.gs-lin li b{text-align:right;color:#ffd56e}
.gs-lin li small{color:#9aa4b2}
.gs-g{color:#7ee2a0;font-style:normal;font-size:.7rem;margin-left:4px}
"""
# V5.18: club(undefined) dava erro com jogadores sem clube na Equipa da jornada e o resumo ficava em branco
once("playerLink(p)+' <small>'+esc(club(p.team))+'</small><b>'+String(x.r",
     "playerLink(p)+' <small>'+esc(clubs[p.team]?club(p.team):'Sem clube')+'</small><b>'+String(x.r", "jr-tm-clube")
_old = "(p?.name??'?')+' ('+club(p?.team)+', '"
if html.count(_old) != 2:
    raise SystemExit(f"[tor-clube] expected 2 matches, found {html.count(_old)}")
html = html.replace(_old, "(p?.name??'?')+' ('+(clubs[p?.team]?club(p.team):'sem clube')+', '")
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
