"""V4.96 · Tática nova também durante o jogo, com as substituições (pedido do utilizador: «no jogo, a tática que aparece
quando mudamos é a antiga… quero que apareça a do princípio para fazer substituições, e assim tiras as que aparecem no
painel de jogo»):
- O botão «Tática» do jogo ao vivo abre a Tática nova (a do menu): faixa de cima com «◀ Voltar ao jogo», minuto e
  resultado; à esquerda Mentalidade, cartões Com posse / Em transição / Sem posse com «» Mudar» (janela com «Validar», muda
  a tática do jogo e fica no relato) e, a partir do minuto 40, «Últimos minutos» (abordagem e guarda-redes fora); ao centro
  entrosamento, intensidade, a pista com quem está em pista e os suplentes do jogo; à direita a tabela: em cada posição a
  lista do jogador faz a substituição (só entram suplentes convocados que podem jogar) e a lista da instrução individual
  vale para este jogo; por baixo os suplentes com a energia.
- Saem as listas «Substituir…» das fichas das equipas no ecrã do jogo (as substituições fazem-se na Tática)."""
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
// ===== V4.96 · Tática nova durante o jogo (com substituições) =====
function tqLiveSubSel(live,idx,p){
  const extra=extraSkater(live);
  const bench=live.called.filter(id=>!live.five.includes(id)&&id!==live.extraAttacker).map(id=>state.players[id]).filter(q=>q&&canEnterLive(q,live)&&(q.role==='GR')===(p.role==='GR'));
  const off=!bench.length||live.pendingChance||live.pendingDirect||isSuspended(live,p.id)||idx===0&&extra;
  return '<select class="tq-tsel" data-sub="'+idx+'" aria-label="Substituir '+esc(p.name)+'"'+(off?' disabled':'')+'>'+option(p.id,p.name+' · '+Math.round(p.fitness)+'%',p.id)+
    bench.map(q=>option(q.id,'⇄ '+q.name+' · '+Math.round(q.fitness)+'%','')).join('')+'</select>';
}
function tqLivePage(live){
  const plan=live.tactic??state.tactic,T=tacticalPhases,ment=state.mentality??'eq';
  const fiveP=live.five.map(id=>state.players[id]).filter(Boolean),slots=tqAssign(plan,fiveP);
  const rulesLive=live.instructions??{};
  const own=live.home===state.team,gf=own?live.a:live.b,ga=own?live.b:live.a,rival=own?live.away:live.home;
  // pista e suplentes: mostram a equipa em pista neste momento (instruções deste jogo)
  const savedI=state.instructions?.[state.team];state.instructions??={};state.instructions[state.team]=rulesLive;
  let rink='';try{rink=tqRink(plan,slots,fiveP);}finally{state.instructions[state.team]=savedI;}
  const benchIds=live.called.filter(id=>!live.five.includes(id));
  const flag=p=>isExpelled(live,p.id)?'Expulso':isSuspended(live,p.id)?'Suspenso':injuredOn(p,fixtureDay(live))?'Lesionado':p.id===live.extraAttacker?'Em pista (GR fora)':'';
  const bench='<div class="tq-bench"><h4>Suplentes <small>'+benchIds.length+'</small></h4>'+benchIds.map(id=>{const p=state.players[id];if(!p)return '';
    return '<div class="tq-sub"><i class="tq-shirt sm'+(p.role==='GR'?' gk':'')+'">'+(p.shirt??'')+'</i><div>'+tqLink(p)+'<small>'+esc(flag(p)||roles[p.role])+' · '+Math.round(p.fitness)+'%</small></div></div>';}).join('')+'</div>';
  let v=60;try{v=famOf(plan);}catch{}const [fl,fc]=famLabel(v);
  let load=70;try{load=Math.round(strength(state.team,fiveP,plan,rulesLive).load);}catch{}
  const il=load>=92?'Muito alta':load>=82?'Alta':load>=70?'Média':'Baixa';
  const sys=attackSystems[plan.organizedAttack],def=defenseSystems[plan.organizedDefense];
  const card=(k,lines)=>tqCard490(k,lines).replace('data-tqm="open:','data-tqml="open:');
  const left='<div class="tq-left">'+
    '<section class="tq-card tq-style"><h4>Mentalidade</h4><select data-tq-ment aria-label="Mentalidade">'+Object.entries(MENT487).map(([k,m])=>option(k,m.l,ment)).join('')+'</select></section>'+
    card('oa',[['Sistema · '+sys.label,'']])+
    card('tr',[['Ao recuperar a bola',T.attackingTransition.options[plan.attackingTransition]],['Ao perder a bola',T.defensiveTransition.options[plan.defensiveTransition]]])+
    card('od',[['Defesa · '+def.label,'']])+'</div>';
  const mid='<div class="tq-mid"><div class="tq-meters">'+tqBar('Entrosamento',v,v+'% · '+fl,fc)+tqBar('Intensidade',(load-45)*1.6,il,load>=92?'r':load>=82?'y':'g')+'</div>'+
    '<div class="tq-field"><div class="tq-form"><small>Sistema</small><b>'+esc(sys.label)+'</b></div>'+rink+bench+'</div></div>';
  // tabela: a lista do jogador faz a substituição
  const iSel=p=>'<select class="tq-tins" data-tql-instr="'+p.id+'" aria-label="Instrução individual">'+option('','Sem instrução',rulesLive[p.id]??'')+Object.entries(individualRoles).map(([k,x])=>option(k,x,rulesLive[p.id]??'')).join('')+'</select>';
  const goals=p=>live.events.filter(e=>e.type==='goal'&&e.team===state.team&&e.name===p.name).length;
  const mor=p=>{const m=moraleOf(p);return '<span class="tq-mor '+(m>=65?'g':m>=50?'y':'r')+'"><i></i>'+m+'</span>';};
  const nat=p=>({GR:'GR',DefesaMedio:'D/M',Avancado:'AV'}[p.role]??'');
  const en=p=>'<span class="tq-cond">'+energyBar(p.fitness)+'<b>'+Math.round(p.fitness)+'%</b></span>';
  const row=(pos,fun,p,cell,cls)=>'<tr class="'+cls+'"><td class="tq-pos">'+pos+'</td><td class="tq-fun">'+fun+'</td><td>'+stars(p.rating)+'</td><td class="tq-pl">'+cell+'</td><td>'+en(p)+'</td><td>'+mor(p)+'</td><td>'+nat(p)+'</td><td>'+goals(p)+'</td><td>'+mrCell(p)+'</td></tr>';
  const gk=fiveP[0];
  const rows=(gk?row('GR','Guarda-redes'+(flag(gk)?'<small>'+flag(gk)+'</small>':''),gk,tqLiveSubSel(live,0,gk),'tq-start'):'')+
    slots.filter(s=>s.p).map(s=>row(s.short,'<span>'+esc(s.label)+'</span>'+iSel(s.p)+(flag(s.p)?'<small>'+flag(s.p)+'</small>':''),s.p,tqLiveSubSel(live,live.five.indexOf(s.p.id),s.p),'tq-start')).join('')+
    benchIds.map((id,i)=>{const p=state.players[id];return p?row('S'+(i+1),'Suplente'+(flag(p)?'<small>'+flag(p)+'</small>':''),p,tqLink(p),'tq-bench-row'):'';}).join('');
  const table='<section class="fx-month tq-table"><header><span>Em pista e suplentes</span><small>Escolhe um suplente na lista do jogador para fazer a substituição</small></header><div class="tq-scroll"><table class="fx-table"><thead><tr><th>Pos.</th><th>Função</th><th>Nível</th><th>Jogador</th><th>Energia</th><th>Moral</th><th>Nat.</th><th title="Golos neste jogo">G</th><th>Nota</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
  const strip='<div class="tq-live-bar"><button class="primary" data-act="match-panel" data-view="main">◀ Voltar ao jogo</button>'+
    '<span class="tq-live-t">Tática · '+formatClock(Math.round((live.minute??0)*60))+'</span>'+
    '<span class="tq-live-s">'+crestBadge(state.team,26)+'<b>'+esc(club(state.team))+'</b><em>'+gf+' – '+ga+'</em><b>'+esc(club(rival))+'</b>'+crestBadge(rival,26)+'</span>'+
    '<button data-act="live-timeout"'+(live.timeoutAt?.[matchHalf(live)]!=null?' disabled':'')+'>Desconto de tempo</button></div>'+
    (live.timeoutAt?.[matchHalf(live)]===live.minute?'<div class="timeout-banner"><strong>Desconto de tempo</strong><span>Os jogadores em pista recuperaram 6% de energia. Aproveita para ajustar a tática e as substituições.</span></div>':'');
  let modal='';
  if(TQ.modal&&TQ.live&&TQ.draft){const sv=state.tactic;state.tactic=plan;try{modal=tqModal().replace(/data-tqm="/g,'data-tqml="');}finally{state.tactic=sv;}}
  const right='<div class="tq-right">'+table+(live.minute>=40?'<div class="tq-closing">'+closingControls(live)+'</div>':'')+'</div>';
  return '<div class="match-screen tq-page tq-live">'+strip+'<div class="tq-grid">'+left+mid+right+'</div>'+modal+'</div>';
}
matchPage=(prev=>function(live){
  if(activeMatchPanel==='tactics'&&live===state.match&&!live.so&&!live.et){try{return tqLivePage(live);}catch(e){console.error(e);}}
  return prev(live);
})(matchPage);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-tqml]');if(!t||!state?.match)return;
  const [k,a,b]=t.dataset.tqml.split(':');const live=state.match;
  if(k==='bg'&&e.target!==t)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(k==='open'&&TQ_GROUPS[a]){TQ.modal=a;TQ.live=true;TQ.draft={...(live.tactic??state.tactic)};}
  else if(k==='pick'&&TQ.draft&&Object.hasOwn(tacticalPhases[a]?.options??{},b))TQ.draft[a]=b;
  else if(k==='ok'&&TQ.draft&&TQ.modal){
    live.tactic??={...state.tactic};
    const ch=TQ_GROUPS[TQ.modal].filter(ph=>TQ.draft[ph]!==live.tactic[ph]);
    for(const ph of ch){live.tactic[ph]=TQ.draft[ph];live.events.push({type:'phase',minute:live.minute,team:state.team,phase:ph,value:TQ.draft[ph]});}
    TQ.modal=null;TQ.draft=null;TQ.live=false;if(ch.length){commit('');return;}}
  else{TQ.modal=null;TQ.draft=null;TQ.live=false;}
  render();
},true);
document.addEventListener('change',e=>{
  const el=e.target;if(!state?.match||el?.dataset?.tqlInstr===undefined)return;
  const live=state.match,id=Number(el.dataset.tqlInstr),value=el.value;
  if(state.players[id]?.team!==state.team||state.players[id].role==='GR'||value!==''&&!Object.hasOwn(individualRoles,value))return;
  const rules=live.instructions??={};if(value)rules[id]=value;else delete rules[id];save();render();
});
"""
CSS = r"""
/* ===== V4.96 · Tática nova no jogo ao vivo ===== */
.tq-live{display:flex;flex-direction:column;gap:10px}
.tq-live-bar{display:flex;align-items:center;gap:16px;padding:8px 14px;border-radius:14px;border:1px solid #ffffff1a;background:#0c121bcc}
.tq-live-t{font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e;font-size:.82rem}
.tq-live-s{display:flex;align-items:center;gap:10px;margin:0 auto;font-size:.95rem}
.tq-live-s em{font-style:normal;font-weight:900;font-size:1.3rem;padding:2px 12px;border-radius:8px;background:#ffffff10}
.tq-live .tq-grid{margin:0}
.tq-closing .closing-panel{margin:0;padding:10px 12px}
.tq-closing .closing-panel h2{font-size:.9rem;margin:0}
.tq-right{display:flex;flex-direction:column;gap:12px;min-width:0}
.tq-closing .tactic-phases{grid-template-columns:1fr 1fr!important;gap:8px}
.tq-closing .phase-options{flex-wrap:wrap}
.tq-table td.tq-fun small{display:block;color:#ff9a90;font-size:.66rem}
/* as substituições saem das fichas do ecrã do jogo */
.lv2 .sheet-table td.sh-sub,.lv2 .sheet-table thead th:nth-child(6){display:none}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
