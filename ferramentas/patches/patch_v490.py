"""V4.90 · Tática ao jeito do FM e as outras equipas com as mesmas armas (pedidos do utilizador, com imagem do FM24):
- Sai o «Estilo tático» do ecrã (os 4 estilos continuam por dentro para os treinadores dos outros clubes).
- Coluna da esquerda: Mentalidade e três cartões — Com posse de bola (sistema), Em transição (ao recuperar / ao perder) e
  Sem posse de bola (defesa). «» Mudar» abre uma janela por cima com as opções (desenho na pista para os sistemas e as
  defesas, explicação para as transições), mostra o entrosamento que essa escolha teria e só muda quando carregas em
  «Validar» («Cancelar» ou Esc deixam tudo como estava). Por cima da pista fica só o nome do sistema.
- Outros clubes: alguns treinadores usam 2-1-1 ou 1-3 (pelo treinador, como os outros estilos) e todos escolhem a
  mentalidade em cada jogo (mais fraco → defensiva, mais forte → ofensiva, às vezes surpreendem); no jogo ao vivo, a
  perder no fim → muito ofensiva, a ganhar no fim → defensiva (`opponentAdjustments`).
- Superioridade e inferioridade numérica (cartão azul, 2 minutos) no jogo ao vivo: a equipa com menos um defende quase
  sempre — menos posses (−45%) e muito menos perigo (×0,35); a equipa com mais um tem mais bola (+30%) e mais perigo (×1,35).
  Antes da correção, medido em 24 jogos: a equipa com menos um criava 0,09 lances por minuto e a com mais um 0,045."""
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
// ===== V4.90 · Tática ao jeito do FM (janelas «Mudar» com Validar) e as outras equipas com sistemas novos e mentalidade =====
// --- outras equipas: 2-1-1 / 1-3 pelo treinador e mentalidade em cada jogo ---
coachStyle=(prev=>function(team){
  const p=prev(team);
  try{const c=clubs[team];let co=null;try{co=clubCoach(team);}catch{}
    const seed=Math.abs(co?(co.id*13+String(co.last??'').length*7):(c.id*5+c.seed));
    if(seed%5===2){const alt=p.plan.organizedAttack==='rotation'||p.plan.organizedAttack==='diamond'?'trio':'dbase';return {...p,plan:{...p.plan,organizedAttack:alt}};}
  }catch{}
  return p;
})(coachStyle);
aiMatchPlan=(prev=>function(team,opp,prof){
  const plan=prev(team,opp,prof);
  try{
    let diff=0;try{diff=clubStrength(team)-clubStrength(opp);}catch{}
    const r=Math.random();
    plan.mentality=r<.08?(Math.random()<.5?'mof':'mdef'):diff<=-1.2?(r<.65?'def':'eq'):diff>=1.2?(r<.6?'of':'eq'):(r<.15?'of':r<.3?'def':'eq');
    if(diff<=-2.5&&plan.mentality==='def'&&Math.random()<.4)plan.mentality='mdef';
    if(diff>=2.5&&plan.mentality==='of'&&Math.random()<.4)plan.mentality='mof';
  }catch(e){console.error(e);}
  return plan;
})(aiMatchPlan);
try{opponentAdjustments.protect.plan.mentality='def';opponentAdjustments.chase.plan.mentality='mof';}catch{}
strength=(prev=>function(team,five,plan,instructions){
  const r=prev(...arguments);
  try{
    if(team!==state.team&&r&&plan&&MENT487[plan.mentality]){const m=MENT487[plan.mentality];
      if(m.a!==1){for(const k of ['organizedAttack','attackingTransition'])if(Number.isFinite(r[k]))r[k]*=m.a;
        for(const k of ['organizedDefense','defensiveTransition'])if(Number.isFinite(r[k]))r[k]*=m.d;
        if(Number.isFinite(r.atk))r.atk*=m.a;if(Number.isFinite(r.def))r.def*=m.d;if(Number.isFinite(r.load))r.load+=m.load;}}
  }catch(e){console.error(e);}
  return r;
})(strength);
// --- cartão azul: quem fica com menos um defende quase sempre durante o castigo ---
const PP490={shortPoss:-.45,shortRate:.35,advPoss:.3,advRate:1.35};
plRun=(prev=>function(ctx,sides,minutes){
  try{
    if(ctx&&ctx===state?.match&&!ctx.so&&sides?.a&&sides?.b){
      const a=servingSuspensions(ctx,ctx.home).length,b=servingSuspensions(ctx,ctx.away).length;
      if(a!==b){const sh=a>b?sides.a:sides.b,adv=a>b?sides.b:sides.a;
        sh.tac={...sh.tac,poss:(sh.tac.poss??0)+PP490.shortPoss};sh.rate*=PP490.shortRate;
        adv.tac={...adv.tac,poss:(adv.tac.poss??0)+PP490.advPoss};adv.rate*=PP490.advRate;}
    }
  }catch(e){console.error(e);}
  return prev(ctx,sides,minutes);
})(plRun);

// --- ecrã: sem «Estilo tático», cartões com «Mudar» que abrem uma janela ---
TQ.modal=null;TQ.draft=null;
const TQ_TR_TXT={
  secure:'Segura a bola depois de a recuperar e organiza o ataque com calma. Menos contra-ataques, mas também menos bolas perdidas.',
  quick:'Sai logo para a baliza adversária. Mais contra-ataques e mais perigo, mas a equipa cansa-se mais.',
  wide:'Abre o jogo e sai pelas alas. Contra-ataques mais seguros, pelos corredores laterais.',
  recover:'Recua depressa para a frente da tua baliza. Sofres menos contra-ataques, mas recuperas menos bolas lá à frente.',
  counterpress:'Pressiona logo quem ganhou a bola. Recuperas mais bolas perto da baliza adversária, mas cansa e dá mais faltas.',
  delay:'Trava o portador da bola e dá tempo à equipa para se reorganizar. Um meio-termo entre recuar e pressionar.'};
const TQ_GROUPS={oa:['organizedAttack'],tr:['attackingTransition','defensiveTransition'],od:['organizedDefense']};
const TQ_TITLES={oa:'Com posse de bola',tr:'Em transição',od:'Sem posse de bola'};
function tqModal(){
  const k=TQ.modal,d=TQ.draft;if(!k||!d)return '';
  const tint=crestTint(state.team),players=selection(state.team),T=tacticalPhases;
  const cards=ph=>{const P=T[ph];return '<div class="tqm-group"><h5>'+esc(ph==='attackingTransition'?'Ao recuperar a bola':ph==='defensiveTransition'?'Ao perder a bola':P.label)+'</h5><div class="tqm-cards'+(ph==='organizedAttack'||ph==='organizedDefense'?' pics':'')+'">'+
    Object.entries(P.options).map(([v,l])=>{const on=d[ph]===v;
      const pic=ph==='organizedAttack'?rinkSvg(players,{...d,organizedAttack:v},'attack',tint):ph==='organizedDefense'?rinkSvg(players,{...d,organizedDefense:v},'defense',tint):'';
      const txt=ph==='organizedAttack'?attackSystems[v]?.hint:ph==='organizedDefense'?defenseSystems[v]?.hint:TQ_TR_TXT[v];
      return '<button type="button" class="tqm-card'+(on?' on':'')+'" data-tqm="pick:'+ph+':'+v+'" aria-pressed="'+on+'">'+pic+'<b>'+esc(l)+'</b><small>'+esc(txt??'')+'</small></button>';}).join('')+'</div></div>';};
  const now=famOf(state.tactic),then=famOf(d),changed=TQ_GROUPS[k].some(ph=>d[ph]!==state.tactic[ph]);
  const fam='<div class="tqm-fam"><span>Entrosamento</span><b>'+now+'%</b>'+(changed?' → <b class="'+(then<now?'r':'g')+'">'+then+'%</b><small>'+(then<now?'A equipa ainda não conhece bem esta combinação: rende menos até a treinar e a jogar.':'A equipa já conhece esta combinação.')+'</small>':'<small>Sem mudanças.</small>')+'</div>';
  return '<div class="tq-ov" data-tqm="bg"><div class="tq-modal" role="dialog" aria-modal="true" aria-label="'+esc(TQ_TITLES[k])+'">'+
    '<header><span>'+esc(TQ_TITLES[k])+'</span><button type="button" class="tqm-x" data-tqm="close" aria-label="Fechar">✕</button></header>'+
    '<div class="tqm-body">'+TQ_GROUPS[k].map(cards).join('')+'</div>'+
    '<footer>'+fam+'<div class="tqm-act"><button type="button" data-tqm="close">Cancelar</button><button type="button" class="primary" data-tqm="ok"'+(changed?'':' disabled')+'>Validar</button></div></footer></div></div>';
}
function tqCard490(k,lines){
  return '<section class="tq-card"><h4>'+esc(TQ_TITLES[k])+'</h4>'+lines.map(([b,t])=>'<p><b>'+esc(b)+'</b>'+(t?'<span>'+esc(t)+'</span>':'')+'</p>').join('')+
    '<button class="tq-change" data-tqm="open:'+k+'">» Mudar</button></section>';
}
tacticsPage=(prev=>function(){
  if(TQ.sub!=='geral')return prev();
  const html=prev();
  try{
    const plan=state.tactic,five=selection(state.team),slots=tqAssign(plan,five),ment=state.mentality??'eq',T=tacticalPhases;
    const v=famOf(plan),[fl,fc]=famLabel(v);
    let load=70;try{load=Math.round(strength(state.team).load);}catch{}
    const il=load>=92?'Muito alta':load>=82?'Alta':load>=70?'Média':'Baixa';
    const sys=attackSystems[plan.organizedAttack],def=defenseSystems[plan.organizedDefense];
    const bul=h=>(h??'').split(/\.\s+/).map(s=>s.replace(/\.$/,'')).filter(Boolean).map(s=>[s,'']);
    const left='<div class="tq-left">'+
      '<section class="tq-card tq-style"><h4>Mentalidade</h4><select data-tq-ment aria-label="Mentalidade">'+Object.entries(MENT487).map(([k,m])=>option(k,m.l,ment)).join('')+'</select>'+
        '<p class="tq-hint">'+(ment==='eq'?'Equilíbrio entre atacar e defender.':ment.includes('of')?'Mais gente na frente: mais força no ataque, menos na defesa e mais cansaço.':'Mais cuidado atrás: defesa mais forte, ataque mais fraco e menos cansaço.')+'</p></section>'+
      tqCard490('oa',[['Sistema · '+sys.label,''],...bul(sys.hint)])+
      tqCard490('tr',[['Ao recuperar a bola',T.attackingTransition.options[plan.attackingTransition]],['Ao perder a bola',T.defensiveTransition.options[plan.defensiveTransition]]])+
      tqCard490('od',[['Defesa · '+def.label,''],...bul(def.hint)])+'</div>';
    const mid='<div class="tq-mid"><div class="tq-meters">'+tqBar('Entrosamento',v,v+'% · '+fl,fc)+tqBar('Intensidade',(load-45)*1.6,il,load>=92?'r':load>=82?'y':'g')+'</div>'+
      '<div class="tq-field"><div class="tq-form"><small>Sistema</small><b>'+esc(sys.label)+'</b></div>'+tqRink(plan,slots,five)+tqBench()+'</div></div>';
    const i=html.indexOf('<div class="tq-grid">');if(i<0)return html;
    return html.slice(0,i)+'<div class="tq-grid">'+left+mid+tqTable(slots,five)+'</div>'+tqModal()+'</div>';
  }catch(e){console.error(e);return html;}
})(tacticsPage);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-tqm]');if(!t||!state)return;
  const [k,a,b]=t.dataset.tqm.split(':');
  if(k==='bg'&&e.target!==t)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(k==='open'&&TQ_GROUPS[a]){TQ.modal=a;TQ.draft={...state.tactic};}
  else if(k==='pick'&&TQ.draft&&Object.hasOwn(tacticalPhases[a]?.options??{},b))TQ.draft[a]=b;
  else if(k==='ok'&&TQ.draft&&TQ.modal){const ch=TQ_GROUPS[TQ.modal].filter(ph=>TQ.draft[ph]!==state.tactic[ph]);
    for(const ph of ch)state.tactic[ph]=TQ.draft[ph];TQ.modal=null;TQ.draft=null;if(ch.length){commit('Tática atualizada.');return;}}
  else{TQ.modal=null;TQ.draft=null;}
  render();
},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&TQ.modal){TQ.modal=null;TQ.draft=null;render();}});
"""
CSS = r"""
/* ===== V4.90 · Janela «Mudar» da Tática ===== */
.tq-ov{position:fixed;inset:0;z-index:200;display:grid;place-items:center;background:#000a;backdrop-filter:blur(3px);padding:24px}
.tq-modal{width:min(1180px,96vw);max-height:92vh;display:flex;flex-direction:column;border-radius:18px;border:1px solid #ffd56e55;background:#0c121b;box-shadow:0 24px 60px #000c;overflow:hidden}
.tq-modal>header{display:flex;align-items:center;justify-content:space-between;padding:12px 18px;border-bottom:1px solid #ffffff14;background:#ffffff08}
.tq-modal>header span{display:flex;align-items:center;gap:8px;font-weight:800;letter-spacing:.1em;text-transform:uppercase}
.tq-modal>header span::before{content:"";width:8px;height:8px;border-radius:50%;background:#ffd56e;box-shadow:0 0 0 3px #ffd56e33}
.tqm-x{background:transparent;border:0;font-size:1.1rem;color:var(--muted)}
.tqm-body{overflow:auto;padding:16px 18px;display:grid;gap:18px}
.tqm-group h5{margin:0 0 10px;font-size:.78rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e}
.tqm-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.tqm-cards.pics{grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.tqm-card{display:flex;flex-direction:column;gap:6px;align-items:stretch;text-align:left;padding:10px 12px;border-radius:12px;border:1px solid #ffffff1f;background:#ffffff08;color:#fff;cursor:pointer}
.tqm-card:hover{border-color:#ffd56e88}
.tqm-card.on{border-color:#ffd56e;background:#ffd56e1a;box-shadow:0 0 0 2px #ffd56e55}
.tqm-card b{font-size:.9rem}.tqm-card.on b{color:#ffd56e}
.tqm-card small{font-size:.74rem;color:var(--muted);line-height:1.35}
.tqm-card .rink-board{width:100%;height:auto;pointer-events:none}
.tq-modal>footer{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:12px 18px;border-top:1px solid #ffffff14;background:#ffffff08}
.tqm-fam{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;font-size:.85rem}
.tqm-fam span{font-size:.72rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e}
.tqm-fam b.g{color:#3ccf7a}.tqm-fam b.r{color:#ff6b5e}.tqm-fam small{color:var(--muted);font-size:.74rem}
.tqm-act{display:flex;gap:10px}
.tqm-act .primary{background:#ffd56e;color:#1a1200;border-color:#ffd56e;font-weight:800;padding:8px 22px}
.tqm-act .primary:disabled{opacity:.45}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
