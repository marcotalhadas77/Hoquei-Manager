import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ---------- 1. Página inicial sem animações ----------
once('<div class="title-lights" aria-hidden="true"><i></i><i></i></div>', '', "title-lights")
m = re.search(r"\n    '<svg class=\"title-rink\".*?</svg>'\+", html, re.S)
if not m: raise SystemExit("title-rink")
html = html[:m.start()] + "\n    " + html[m.end():]
once("Versão 3.9", "Versão 3.10", "version")

# ---------- 2. Objetivos para todas as competições ----------
once("goalBar('Progresso da época',state.round+' de '+seasonLength+' rondas',Math.round(100*state.round/seasonLength),false)+",
     "goalBar('Progresso da época',state.round+' de '+seasonLength+' rondas',Math.round(100*state.round/seasonLength),false)+competitionGoals()+",
     "board")

# ---------- 3. Página de treino ----------
once("'Bilheteira e viagem','Recuperação'];", "'Bilheteira e viagem','Recuperação','Treino'];", "tabs")
once("const navGroups=[['Equipa',['Gabinete','Calendário','Plantel']]", "const navGroups=[['Equipa',['Gabinete','Calendário','Plantel','Treino']]", "nav")
once("calendarPage,scoutPage,financePage,recoveryPage][tabs.indexOf(tab)]()", "calendarOverview,scoutPage,financePage,recoveryPage,trainingPage][tabs.indexOf(tab)]()", "views")
once("""function trainingPanel(){
  return '<section class="panel"><h2>Treino semanal</h2><label>Foco para a próxima ronda <select id="trainingFocus">'+
    Object.entries(trainingPlans).map(([id,p])=>option(id,p.label,state.training??'recovery')).join('')+
    '</select></label><p id="trainingDescription" aria-live="polite">'+esc(trainingPlans[state.training??'recovery'].description)+
    '</p><small>O treino aplica-se à próxima ronda.</small></section>';
}""", """function trainingPanel(){
  const plan=trainingPlans[state.training??'recovery'],done=trainingValidated();
  return '<section class="panel"><h2>Treino semanal</h2><div class="bar"><span><strong>'+esc(plan.label)+'</strong> · '+esc(plan.description)+'</span>'+
    '<span class="status-pill '+(done?'ready':'manage')+'">'+(done?'Validado':'Por validar')+'</span></div>'+
    '<p><button data-act="tab" data-id="'+tabs.indexOf('Treino')+'">Abrir o treino</button></p></section>';
}""", "trainingPanel")
once("    case 'scout-view':",
     "    case 'training-pick':if(Object.hasOwn(trainingPlans,button.dataset.key)){trainingDraft=button.dataset.key;render();}break;\n"
     "    case 'training-validate':validateTraining();break;\n"
     "    case 'scout-view':", "handlers")

CSS = r"""
/* ===== V3.10 · Treino, objetivos por competição, calendário ===== */
.title-logo,.title-tagline,.title-menu,.title-facts{animation:none}
.goal-track.fail span{background:#d2443b}
.goal-group{margin:4px 0 10px;font-size:.8rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.train-head{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.train-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.train-card{display:grid;gap:8px;align-content:start;text-align:left;padding:14px;border-radius:14px;background:var(--bg);border:1px solid var(--line-strong);color:var(--ink);transition:transform .25s cubic-bezier(.16,1,.3,1),border-color .2s}
.train-card:hover:not(:disabled){transform:translateY(-3px);background:var(--bg)}
.train-card[aria-pressed=true]{border-color:var(--club-glow);background:var(--club-wash);box-shadow:0 0 0 2px color-mix(in srgb,var(--club) 60%,transparent),0 16px 30px -18px #000}
.train-card svg{width:100%;height:auto;border-radius:10px;background:#0e2236}
.train-card strong{font-size:1.1rem}
.train-card span{color:var(--muted);font-size:.9rem;line-height:1.4}
.train-chip{justify-self:start;font-size:.78rem;font-weight:800;padding:3px 10px;border-radius:99px;background:#ffffff14;color:var(--ink)}
.train-card:not(:hover):not([aria-pressed=true]) .anim{animation:none}
.a-ecg{stroke-dasharray:260;stroke-dashoffset:0;animation:ecg 1.8s linear infinite}
@keyframes ecg{from{stroke-dashoffset:260}to{stroke-dashoffset:0}}
.a-fill{transform-origin:bottom;animation:charge 1.8s ease-in-out infinite}
@keyframes charge{0%{transform:scaleY(.25)}60%,100%{transform:scaleY(1)}}
.a-dot1{animation:d1 2.4s ease-in-out infinite}.a-dot2{animation:d2 2.4s ease-in-out infinite}.a-dot3{animation:d3 2.4s ease-in-out infinite}
@keyframes d1{50%{transform:translate(40px,18px)}}@keyframes d2{50%{transform:translate(-30px,22px)}}@keyframes d3{50%{transform:translate(10px,-24px)}}
.a-shot{animation:shot 1.6s cubic-bezier(.3,0,.2,1) infinite}
@keyframes shot{0%{transform:translate(0,0)}70%,100%{transform:translate(118px,-14px)}}
.a-net{animation:net 1.6s ease-out infinite;transform-origin:center}
@keyframes net{0%,65%{transform:scale(1)}75%{transform:scale(1.08)}100%{transform:scale(1)}}
.a-stick{transform-origin:62px 22px;animation:swing 1.6s ease-in-out infinite}
@keyframes swing{0%,20%{transform:rotate(-38deg)}40%{transform:rotate(12deg)}100%{transform:rotate(-38deg)}}
.a-ball{animation:fly 1.6s ease-in infinite}
@keyframes fly{0%,38%{transform:translate(0,0)}80%,100%{transform:translate(112px,0)}}
.train-preview{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:16px;align-items:start}
.train-preview>.panel{margin:0}
.stamp{display:inline-block;padding:6px 14px;border:2px solid #82dcb0;color:#82dcb0;border-radius:8px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;transform:rotate(-4deg);animation:stamp .45s cubic-bezier(.2,1.6,.4,1) both}
@keyframes stamp{from{transform:rotate(-4deg) scale(1.8);opacity:0}}
.validate-row{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:12px}
.validate-row .primary{font-size:1.05rem;padding:12px 22px}
.cal-next{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:12px;margin:10px 0}
.cal-next .side{display:flex;align-items:center;gap:10px;min-width:0}
.cal-next .side:last-child{justify-content:flex-end;text-align:right}
.cal-next strong{font-size:clamp(1.1rem,2vw,1.5rem);overflow-wrap:anywhere}
.cal-next .x{font-size:1.4rem;color:var(--muted);font-weight:800}
.record{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:8px 0 12px}
.record div{display:grid;justify-items:center;gap:2px;padding:10px 6px;border-radius:12px;background:var(--bg);border:1px solid var(--line)}
.record b{font-size:1.6rem;font-variant-numeric:tabular-nums}
.record .v b{color:#82dcb0}.record .d b{color:#ff9caa}
.cal-row{display:grid;grid-template-columns:7.5rem minmax(0,1.1fr) minmax(0,1fr) 4.5rem minmax(0,1fr) 8rem;gap:10px;align-items:center;padding:10px 0;border-top:1px solid var(--line)}
.cal-row:first-of-type{border-top:0}
.cal-row.open{background:var(--club-wash);border-radius:10px;padding-inline:8px}
.cal-date{display:grid;line-height:1.2}
.cal-date small{text-transform:capitalize}
.cal-team{display:flex;align-items:center;gap:8px;min-width:0}
.cal-team.away{justify-content:flex-end;text-align:right}
.cal-team span{overflow-wrap:anywhere}
.cal-team.mine span{font-weight:800;color:var(--club-glow)}
.cal-score{text-align:center;font-weight:800;font-size:1.1rem;font-variant-numeric:tabular-nums}
.cal-score .chip{display:inline-block;margin-left:4px;width:20px;height:20px;line-height:20px;border-radius:5px;font-size:.7rem;color:#fff}
.cal-score .form-v{background:#2f9a5d}.cal-score .form-e{background:#6f7a8a}.cal-score .form-d{background:#d2443b}
.cal-action{justify-self:end}
@media(max-width:900px){.train-preview{grid-template-columns:minmax(0,1fr)}.cal-row{grid-template-columns:minmax(0,1fr) minmax(0,1fr);}.cal-row .cal-comp,.cal-row .cal-action{grid-column:1/-1;justify-self:start}}
@media(prefers-reduced-motion:reduce){.train-card .anim,.stamp{animation:none}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

JS = r"""
// ===== V3.10 · Objetivos por competição, página de treino e calendário =====
function stageDepth(stage=''){
  if(/Meias/i.test(stage))return 4;
  if(/^Final\b/i.test(stage))return 5;
  if(/Quartos/i.test(stage))return 3;
  if(/Oitavos/i.test(stage))return 2;
  return 1;
}
const stageGoalLabels={3:'Chegar aos quartos de final',4:'Chegar às meias-finais',5:'Chegar à final',6:'Vencer a competição'};
function allCupEditions(){
  return [...(state.clubCups??[]),...domesticCupEditions(),...(state.cups??[]).map((c,i)=>({...c,label:cups[i]}))].filter(c=>c&&c.label);
}
function competitionGoals(){
  const calendar=teamCalendar(),leagueLabels=new Set(leagues);
  const labels=[...new Set(calendar.map(g=>g.label))].filter(label=>!leagueLabels.has(label));
  const editions=allCupEditions();
  const bars=labels.map(label=>{
    const cup=editions.find(c=>c.label===label),games=calendar.filter(g=>g.label===label);
    const entrants=Array.isArray(cup?.entrants)&&cup.entrants.length?cup.entrants:[...new Set(games.flatMap(g=>[g.home,g.away]))];
    const ranked=[...entrants].sort((a,b)=>squadStrength(b)-squadStrength(a));
    const rank=Math.max(0,ranked.indexOf(state.team)),share=rank/Math.max(1,ranked.length);
    let target=share<.13?6:share<.26?5:share<.51?4:3;
    if(entrants.length<=2)target=rank===0?6:5;
    else if(entrants.length<=4)target=Math.max(target,4);
    const champion=cup?.champion===state.team;
    const reached=champion?6:Math.max(1,...games.map(g=>stageDepth(g.stage)));
    const pending=games.some(g=>!isPlayed(g));
    const last=[...games].reverse().find(isPlayed);
    const out=(cup?.champion!=null&&!champion)||(!pending&&last&&clubs[last.winner]&&last.winner!==state.team&&(last.knockout||stageDepth(last.stage)>=2));
    const ok=champion||reached>=target;
    const nextGame=games.find(g=>!isPlayed(g));
    const status=champion?'Vencedor':out?'Eliminado'+(last?.stage?' · '+last.stage.replace(/ · .*/,''):''):
      nextGame?'Em prova · '+(nextGame.stage?nextGame.stage.replace(/ · .*/,''):'próximo jogo '+matchDate(nextGame)):'À espera da próxima fase';
    const fill=champion?100:Math.min(100,Math.round(100*reached/target));
    return '<div class="goal-bar"><div class="fan-mood-row"><span><strong>'+esc(label)+'</strong> · '+stageGoalLabels[target]+'</span><strong>'+esc(status)+'</strong></div>'+
      '<div class="fan-mood-bar goal-track'+(ok?' ok':out?' fail':'')+'" role="img" aria-label="'+esc(label)+': '+fill+'%"><span style="width:'+fill+'%"></span></div></div>';
  });
  return bars.length?'<div class="goal-group">Taças e competições</div>'+bars.join(''):'';
}

// ---------- Treino ----------
let trainingDraft=null;
function trainingValidated(){
  const c=state.trainingConfirmed;
  return Boolean(c&&c.year===state.year&&c.round===state.round&&c.team===state.team&&c.focus===(state.training??'recovery'));
}
function validateTraining(){
  const focus=trainingDraft??state.training??'recovery';
  if(!Object.hasOwn(trainingPlans,focus)||state.match)return;
  state.training=focus;
  state.trainingConfirmed={year:state.year,round:state.round,team:state.team,focus};
  trainingDraft=null;
  commit('Treino validado: '+trainingPlans[focus].label+'.');
}
const trainingArt={
  recovery:'<svg viewBox="0 0 200 90" aria-hidden="true"><path class="anim a-ecg" d="M10 50 H60 L70 30 L82 72 L94 18 L104 60 L112 50 H190" fill="none" stroke="#82dcb0" stroke-width="3" stroke-linejoin="round"/>'+
    '<rect x="160" y="14" width="22" height="62" rx="5" fill="none" stroke="#e6eef7" stroke-width="2"/><rect class="anim a-fill" x="164" y="18" width="14" height="54" rx="3" fill="#82dcb0"/></svg>',
  tactics:'<svg viewBox="0 0 200 90" aria-hidden="true"><rect x="10" y="8" width="180" height="74" rx="14" fill="#18466d" stroke="#e6eef7" stroke-width="1.5"/><line x1="100" y1="8" x2="100" y2="82" stroke="#e6eef7" stroke-width="1"/>'+
    '<circle cx="100" cy="45" r="11" fill="none" stroke="#e6eef7" stroke-width="1"/><circle class="anim a-dot1" cx="52" cy="28" r="6" fill="#ffd56e"/><circle class="anim a-dot2" cx="132" cy="30" r="6" fill="#ffd56e"/>'+
    '<circle class="anim a-dot3" cx="88" cy="64" r="6" fill="#ffd56e"/><path d="M52 28 Q80 20 92 44" fill="none" stroke="#fff" stroke-width="1.5" stroke-dasharray="4 4"/></svg>',
  finishing:'<svg viewBox="0 0 200 90" aria-hidden="true"><line x1="10" y1="78" x2="190" y2="78" stroke="#e6eef7" stroke-width="1.5"/>'+
    '<g class="anim a-net"><rect x="150" y="34" width="30" height="44" fill="none" stroke="#ff8f7a" stroke-width="3"/><path d="M150 44H180M150 56H180M150 68H180M160 34V78M170 34V78" stroke="#ff8f7a" stroke-opacity=".45"/></g>'+
    '<circle class="anim a-shot" cx="40" cy="70" r="6" fill="#ffd56e"/><path d="M14 40 L36 66" stroke="#e6eef7" stroke-width="4" stroke-linecap="round"/></svg>',
  direct:'<svg viewBox="0 0 200 90" aria-hidden="true"><line x1="10" y1="78" x2="190" y2="78" stroke="#e6eef7" stroke-width="1.5"/>'+
    '<rect x="164" y="40" width="24" height="38" fill="none" stroke="#ff8f7a" stroke-width="3"/><circle cx="176" cy="59" r="9" fill="none" stroke="#ffd56e" stroke-width="1.5" stroke-dasharray="3 3"/>'+
    '<g class="anim a-stick"><path d="M62 22 L70 68 Q72 76 82 74" fill="none" stroke="#e6eef7" stroke-width="4" stroke-linecap="round"/></g>'+
    '<circle class="anim a-ball" cx="62" cy="70" r="6" fill="#ffd56e"/></svg>'
};
const trainingChips={recovery:'+12 de energia',tactics:'+4 a defender',finishing:'+4 a atacar',direct:'+1 nos livres diretos'};
function trainingAdvice(){
  const tired=squad().filter(p=>!p.retired&&p.fitness<65).length;
  if(tired>=3)return ['recovery',tired+' jogadores estão abaixo de 65% de energia. Recuperar é a prioridade.'];
  const row=table(teamGroup()).find(r=>r.id===state.team);
  if(row&&row.j>=3&&row.a>row.f)return ['tactics','A equipa sofreu mais golos do que marcou na liga. Vale a pena trabalhar a organização defensiva.'];
  if(row&&row.j>=3&&row.f<row.j*3)return ['finishing','Marcamos menos de três golos por jogo na liga. Um treino de finalização pode ajudar.'];
  return ['direct','O plantel está fresco. Aproveita para afinar os livres diretos, que decidem muitos jogos.'];
}
function trainingPage(){
  const current=state.training??'recovery',draft=trainingDraft??current,plan=trainingPlans[draft];
  const done=trainingValidated()&&draft===current;
  const {next}=nextFixtureInfo();
  const [adviceKey,adviceText]=trainingAdvice();
  const players=squad().filter(p=>!p.retired);
  const avg=players.length?Math.round(players.reduce((s,p)=>s+p.fitness,0)/players.length):0;
  const after=players.length?Math.round(players.reduce((s,p)=>s+Math.min(100,p.fitness+plan.energy),0)/players.length):0;
  return '<section class="panel open-panel"><div class="train-head"><h2 style="margin:0">Treino semanal</h2>'+
    (done?'<span class="stamp">Treino validado</span>':'<span class="status-pill manage">Por validar</span>')+'</div>'+
    '<p>'+(next?'Preparação para '+esc(club(next.home))+' × '+esc(club(next.away))+' · '+matchDate(next)+'.':'Sem jogo marcado nesta ronda.')+' Escolhe o foco da semana e valida o plano.</p>'+
    '<div class="train-grid" role="group" aria-label="Foco do treino">'+Object.entries(trainingPlans).map(([id,p])=>
      '<button class="train-card" data-act="training-pick" data-key="'+id+'" aria-pressed="'+(id===draft)+'">'+trainingArt[id]+
      '<strong>'+esc(p.label)+'</strong><span class="train-chip">'+trainingChips[id]+'</span><span>'+esc(p.description)+'</span>'+
      (id===adviceKey?'<span class="train-chip" style="background:var(--club-wash)">Sugestão do adjunto</span>':'')+'</button>').join('')+'</div></section>'+
    '<div class="train-preview"><section class="panel open-panel"><h2>Plano escolhido · '+esc(plan.label)+'</h2><p>'+esc(plan.description)+'</p>'+
    (plan.energy?'<div class="goal-bar"><div class="fan-mood-row"><span>Energia média do plantel</span><strong>'+avg+'% → '+after+'%</strong></div>'+
      '<div class="fan-mood-bar goal-track ok"><span style="width:'+after+'%"></span></div></div>':
      '<p><small>Este treino não recupera energia. Energia média atual: '+avg+'%.</small></p>')+
    '<div class="validate-row"><button class="primary" data-act="training-validate"'+(state.match?' disabled':'')+'>'+(done?'Validar de novo':'Validar treino')+'</button>'+
    '<small>'+(done?'O plano está fechado para a próxima ronda.':'O treino só conta depois de validado e aplica-se à próxima ronda.')+'</small></div></section>'+
    '<section class="panel open-panel advice"><strong>Sugestão do adjunto</strong><p>'+esc(adviceText)+'</p>'+
    (adviceKey!==draft?'<button data-act="training-pick" data-key="'+adviceKey+'">Escolher '+esc(trainingPlans[adviceKey].label)+'</button>':'<small>Já escolheste o treino sugerido.</small>')+'</section></div>';
}

// ---------- Calendário ao estilo do Gabinete ----------
const monthFormat=new Intl.DateTimeFormat('pt-PT',{month:'long',year:'numeric',timeZone:'UTC'});
const weekdayFormat=new Intl.DateTimeFormat('pt-PT',{weekday:'long',timeZone:'UTC'});
function teamResult(g){
  const home=g.home===state.team,gf=home?g.a:g.b,ga=home?g.b:g.a;
  return {gf,ga,r:g.winner!=null&&clubs[g.winner]?(g.winner===state.team?'v':'d'):gf>ga?'v':gf<ga?'d':'e'};
}
function calendarOverview(){
  const calendar=teamCalendar(),played=calendar.filter(isPlayed),info=nextFixtureInfo(),next=info.next;
  const selected=calendarGame?calendar.find(g=>calendarKey(g)===calendarGame&&isPlayed(g)&&Array.isArray(g.events)):null;
  const tally={v:0,e:0,d:0,gf:0,ga:0};
  for(const g of played){const t=teamResult(g);tally[t.r]++;tally.gf+=t.gf;tally.ga+=t.ga;}
  const comps=new Set(calendar.map(g=>g.label)).size;
  const side=(team,away)=>'<div class="side">'+(away?'<strong>'+esc(club(team))+'</strong>'+crestBadge(team,44):crestBadge(team,44)+'<strong>'+esc(club(team))+'</strong>')+'</div>';
  const nextCard='<section class="panel hero office-next"><div class="eyebrow">'+(next?'Próximo jogo · '+matchDate(next):'Calendário')+'</div>'+
    (next?'<div class="cal-next">'+side(next.home,false)+'<span class="x">×</span>'+side(next.away,true)+'</div><p>'+esc(next.label)+(next.stage?' · '+esc(next.stage):'')+'</p>'+officeForm()+
      '<button data-act="tab" data-id="'+tabs.indexOf('Adversário')+'">Observar o adversário</button> <button data-act="tab" data-id="'+tabs.indexOf('Gabinete')+'">Ir para o Gabinete</button>':
      '<p>Sem jogos marcados neste momento.</p>')+'</section>';
  const seasonCard='<section class="panel"><h2>Balanço da época</h2><div class="record"><div class="v"><b>'+tally.v+'</b><small>Vitórias</small></div>'+
    '<div><b>'+tally.e+'</b><small>Empates</small></div><div class="d"><b>'+tally.d+'</b><small>Derrotas</small></div></div>'+
    '<div class="fan-mood-row"><span>Golos marcados / sofridos</span><strong>'+tally.gf+' – '+tally.ga+'</strong></div></section>';
  const numbers='<section class="panel office-numbers"><dl><div><dt>Jogos disputados</dt><dd>'+played.length+' de '+calendar.length+'</dd></div>'+
    '<div><dt>Diferença de golos</dt><dd>'+(tally.gf-tally.ga>0?'+':'')+(tally.gf-tally.ga)+'</dd></div><div><dt>Competições</dt><dd>'+comps+'</dd></div></dl></section>';
  const months=new Map();
  for(const g of calendar){const key=monthFormat.format(fixtureDay(g));if(!months.has(key))months.set(key,[]);months.get(key).push(g);}
  const row=g=>{
    const done=isPlayed(g),open=selected===g,t=done?teamResult(g):null;
    const team=(id,away)=>'<div class="cal-team'+(away?' away':'')+(id===state.team?' mine':'')+'">'+(away?'<span>'+esc(club(id))+'</span>'+crestBadge(id,28):crestBadge(id,28)+'<span>'+esc(club(id))+'</span>')+'</div>';
    return '<div class="cal-row'+(open?' open':'')+'"><div class="cal-date"><strong>'+matchDate(g).slice(0,5)+'</strong><small>'+weekdayFormat.format(fixtureDay(g))+'</small></div>'+
      '<div class="cal-comp"><small>'+esc(g.label)+(g.stage?' · '+esc(g.stage):'')+'</small></div>'+team(g.home,false)+
      '<div class="cal-score">'+(done?g.a+'–'+g.b+'<span class="chip form-'+t.r+'">'+t.r.toUpperCase()+'</span>':'×')+'</div>'+team(g.away,true)+
      '<div class="cal-action">'+(done&&Array.isArray(g.events)?'<button data-act="calendar-game" data-key="'+esc(calendarKey(g))+'"'+(open?' aria-pressed="true"':'')+'>Ver resumo</button>':
        done?'<small>Sem resumo</small>':'<small>Por jogar</small>')+'</div></div>';
  };
  return '<div class="office-top">'+nextCard+seasonCard+'</div>'+numbers+(selected?calendarSummary(selected):'')+
    [...months].map(([month,games])=>'<section class="panel open-panel"><h2>'+month.charAt(0).toUpperCase()+month.slice(1)+'</h2>'+games.map(row).join('')+'</section>').join('');
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
