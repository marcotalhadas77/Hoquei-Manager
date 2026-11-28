import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("function squadPage(){return dressingRoom()+confidenceAlerts()+medicalAlerts()+plantel();}",
     "function squadPage(){return '<div class=\"fx-page\">'+plantelHero()+dressingRoom()+confidenceAlerts()+medicalAlerts()+plantelTv()+'</div>';}", "page")

JS = r"""
// ===== V3.54 · Plantel no estilo de transmissão =====
let squadFilter='all';
function plantelHero(){
  const players=squad().filter(p=>!p.retired),day=healthDay();
  const avg=f=>players.length?average(players.map(f)):0;
  const tint=crestTint(state.team).club;
  const tile=(v,l,c='')=>'<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const out=players.filter(p=>injuredOn(p,day)).length;
  return '<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Plantel · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span>'+
    '<h2>'+esc(club(state.team))+'</h2><div class="fx-switch">'+[['all','Todos'],['GR','Guarda-redes'],['DefesaMedio','Defesas/Médios'],['Avancado','Avançados']].map(([k,v])=>
      '<button data-act="squad-filter" data-kind="'+k+'"'+(squadFilter===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div></div></div>'+
    '<div class="fx-tiles">'+tile(players.length,'Jogadores')+tile(avg(p=>p.age).toFixed(1),'Idade média')+tile(avg(p=>scale20(p.rating)).toFixed(1),'Nível médio')+
    tile(Math.round(avg(p=>p.fitness))+'%','Energia')+tile(out,'Lesionados',out?'d':'')+'</div></section>';
}
function callupTv(){
  const slots=callupSlots(),players=sortPlayers(squad().filter(p=>!playerUnavailable(p,healthDay())));
  const next=managedFixtures()[0];
  const suspended=next?players.filter(p=>bannedFor(p,next.label)):[];
  const count=slots.filter(id=>id!==null).length;
  const side=(group,title)=>'<div class="cu-side"><div class="cu-head"><span>'+title+'</span></div>'+slots.slice(group*5,group*5+5).map((id,i)=>{
    const number=group*5+i,p=state.players[id];
    const candidates=players.filter(x=>(x.role==='GR')===(i===0));
    const label=i===0?'GR':'P'+i;
    return '<div class="cu-row"><i class="cu-num'+(i===0?' gk':'')+'">'+label+'</i><select data-callup="'+number+'" aria-label="'+title+' · '+(i===0?'Guarda-redes':'Jogador de pista '+i)+'">'+
      (id===null?option('','Sem jogador disponível',''):'')+candidates.map(x=>option(x.id,x.name+' · '+scale20(x.rating)+'/20',id)).join('')+'</select>'+
      (p?'<span class="cu-energy">'+energyBar(p.fitness)+'<b>'+Math.round(p.fitness)+'%</b></span>':'<span></span>')+'</div>';
  }).join('')+'</div>';
  return '<section class="fx-month cu-panel"><header><span>Convocatória'+(next?' · '+esc(club(next.home))+' × '+esc(club(next.away)):'')+'</span>'+
    '<div class="cu-tools"><small>'+count+'/10 convocados · '+slots.filter(id=>state.players[id]?.role==='GR').length+'/2 GR</small><button data-act="callup-auto">Escolher automaticamente</button></div></header>'+
    (suspended.length?'<p class="cu-alert">Fora do próximo jogo por suspensão · '+suspended.map(p=>esc(p.name)).join(', ')+'</p>':'')+
    '<div class="cu-grid">'+side(0,'Cinco inicial')+side(1,'Suplentes')+'</div></section>';
}
function playerCard(p){
  const day=healthDay(),inj=injuredOn(p,day),m=state.playerMood?.[p.id],conf=p.confidence??70;
  const sellable=!(!isTransferable(p)||p.lastMove===state.year||!windowOpen()||squad().length<=6||!canRelease(p));
  const bar=(v,cls='')=>'<div class="pc-bar'+cls+'"><span style="width:'+Math.max(0,Math.min(100,v))+'%"></span></div>';
  return '<article class="pcard'+(inj?' out':'')+(p.squadRole==='starter'?' starter':'')+'">'+
    '<div class="pc-head"><div class="pc-rating"><b>'+scale20(p.rating)+'</b><small>/20</small>'+levelArrow(p.ratingChange)+'</div><span class="pc-role">'+roles[p.role]+'</span></div>'+
    '<h3>'+esc(p.name)+'</h3><div class="pc-badges">'+medicalBadge(p)+disciplineBadge(p)+(activeLoan(p)?' <small>Emprestado</small>':'')+(p.academy||p.real?'':' <small>Reserva anónima</small>')+
      (m&&m.form>=1.5?' <i class="mood-tag good">Em forma</i>':m&&m.form<=-1.5?' <i class="mood-tag bad">Fora de forma</i>':'')+(m?.wantsOut?' <i class="mood-tag bad">Quer sair</i>':'')+'</div>'+
    '<p class="pc-sub">'+esc(p.nationality??'Por confirmar')+' · '+p.age+' anos</p>'+
    '<div class="pc-meters"><div><small>Energia</small>'+bar(p.fitness,p.fitness<65?' low':'')+'<b>'+Math.round(p.fitness)+'%</b></div>'+
      '<div><small>Confiança</small>'+bar(conf,conf<50?' low':'')+'<b>'+conf+'</b></div></div>'+
    '<div class="pc-stats"><div><b>'+(p.gamesPlayed??0)+'</b><small>Jogos</small></div><div><b>'+p.goals+'</b><small>Golos</small></div><div><b>'+p.assists+'</b><small>Assist.</small></div><div><b>'+p.minutes+'</b><small>Min.</small></div></div>'+
    '<div class="pc-contract"><small>Contrato</small><b>'+contractLabel(p)+'</b></div>'+attributePanel(p)+
    '<div class="pc-actions">'+(p.real||p.academy?'<button data-act="player-history" data-id="'+p.id+'">Histórico</button>':'')+
      (isTransferable(p)&&p.contractEnd===state.year?'<button data-act="renew" data-id="'+p.id+'">Renovar</button>':'')+
      '<button data-act="sell" data-id="'+p.id+'"'+(sellable?'':' disabled')+'>Propor venda</button></div></article>';
}
function squadCards(){
  const order=['GR','DefesaMedio','Avancado'],names={GR:'Guarda-redes',DefesaMedio:'Defesas e médios',Avancado:'Avançados'};
  return order.filter(r=>squadFilter==='all'||squadFilter===r).map(r=>{
    const list=squad().filter(p=>p.role===r&&!p.retired).sort((a,b)=>b.rating-a.rating||a.name.localeCompare(b.name,'pt'));
    if(!list.length)return '';
    return '<section class="fx-month" '+(r==='GR'?'id="squad-list"':'')+'><header><span>'+names[r]+'</span><small>'+list.length+(list.length===1?' jogador':' jogadores')+' · a seta junto ao nível mostra a evolução da última época</small></header>'+
      '<div class="pc-grid">'+list.map(playerCard).join('')+'</div></section>';
  }).join('');
}
function plantelTv(){
  const day=healthDay(),hasPatients=squad().some(p=>injuredOn(p,day)||returningOn(p,day));
  const linked=linkedSquadsPanel();
  return callupTv()+transferProposal()+playerHistory()+(hasPatients?medicalPanel():'')+squadCards()+reserveOverview()+
    (linked?foldPanel('linked-squads','Equipas A e B',linked):'')+squadConfidence()+retiredPlayerHistory();
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("    case 'cal-month':", "    case 'squad-filter':squadFilter=button.dataset.kind||'all';render();break;\n    case 'cal-month':", "click")

CSS = r"""
/* ===== V3.54 · Plantel ===== */
.fx-page>.panel,.fx-page .panel{background:#0c121bcc;border:1px solid #ffffff1a;border-radius:16px;box-shadow:none}
.fx-page .panel>h2,.fx-page .panel>.bar>h2{display:flex;align-items:center;gap:8px;font-size:.88rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.fx-page .panel>h2::before,.fx-page .panel>.bar>h2::before{content:"";width:8px;height:8px;border-radius:50%;background:#ffd56e;box-shadow:0 0 0 3px #ffd56e33}
.fx-page table:not(.fx-table) th{font-size:.68rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);border-bottom:1px solid #ffffff14}
.fx-page table:not(.fx-table) td{border-bottom:1px solid #ffffff0a}
.fx-page select{background:#00000066;border:1px solid #ffffff26;color:var(--ink);border-radius:10px}
.fx-month>header .cu-tools{display:flex;align-items:center;gap:10px}
.cu-tools button{padding:6px 12px;font-size:.8rem}
.cu-alert{margin:0;padding:8px 16px;background:rgb(255 90 95 / .12);color:#ff8a8e;font-weight:700}
.cu-grid{display:grid;grid-template-columns:1fr 1fr}
.cu-side+.cu-side{border-left:1px solid #ffffff14}
.cu-head{padding:8px 16px;font-size:.72rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e;background:#ffffff06}
.cu-row{display:grid;grid-template-columns:34px minmax(0,1fr) 120px;align-items:center;gap:10px;padding:8px 16px;border-top:1px solid #ffffff0a}
.cu-num{display:grid;place-items:center;width:30px;height:30px;border-radius:8px;background:#ffffff14;font-style:normal;font-weight:800;font-size:.75rem}
.cu-num.gk{background:#ffd56e;color:#1a1200}
.cu-row select{width:100%;padding:7px 10px;font-weight:700}
.cu-energy{display:flex;align-items:center;gap:6px}
.cu-energy .energy{flex:1}
.cu-energy b{font-size:.78rem;font-variant-numeric:tabular-nums}
.pc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;padding:14px}
.pcard{position:relative;display:grid;gap:8px;padding:14px;border-radius:14px;border:1px solid #ffffff1a;
  background:linear-gradient(160deg,color-mix(in srgb,var(--club) 22%,#121a26) 0%,#0c121b 55%);box-shadow:0 12px 24px -18px #000}
.pcard.out{opacity:.7;border-color:#ff5a5f66}
.pc-head{display:flex;align-items:center;justify-content:space-between}
.pc-rating{display:flex;align-items:baseline;gap:2px}
.pc-rating b{font-size:2rem;line-height:1;color:#ffd56e;font-variant-numeric:tabular-nums}
.pc-rating small{color:var(--muted);font-weight:700}
.pc-role{padding:3px 10px;border-radius:99px;background:#00000066;border:1px solid #ffffff1f;font-size:.7rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase}
.pcard h3{margin:0;font-size:1.08rem;line-height:1.2}
.pc-badges{display:flex;flex-wrap:wrap;gap:4px;min-height:0}
.pc-badges:empty{display:none}
.pc-sub{margin:0;color:var(--muted);font-size:.82rem}
.pc-meters{display:grid;gap:6px}
.pc-meters>div{display:grid;grid-template-columns:70px 1fr 34px;align-items:center;gap:8px}
.pc-meters small{font-size:.68rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.pc-meters b{font-size:.8rem;text-align:right;font-variant-numeric:tabular-nums}
.pc-bar{height:6px;border-radius:99px;background:#ffffff14;overflow:hidden}
.pc-bar span{display:block;height:100%;background:linear-gradient(90deg,#3ddc84,#9be37a)}
.pc-bar.low span{background:linear-gradient(90deg,#ff5a5f,#ffb067)}
.pc-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;padding:8px 0;border-top:1px solid #ffffff14;border-bottom:1px solid #ffffff14}
.pc-stats div{display:grid;justify-items:center}
.pc-stats b{font-size:1.05rem;font-variant-numeric:tabular-nums}
.pc-stats small{font-size:.62rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.pc-contract{display:flex;justify-content:space-between;align-items:center;font-size:.85rem}
.pc-contract small{color:var(--muted)}
.pcard details summary{font-size:.8rem;color:var(--muted);cursor:pointer}
.pcard .attributes{display:grid;grid-template-columns:1fr 1fr;gap:2px 10px;font-size:.78rem;margin:6px 0 0}
.pc-actions{display:flex;flex-wrap:wrap;gap:6px}
.pc-actions button{padding:5px 10px;font-size:.76rem}
@media(max-width:1000px){.cu-grid{grid-template-columns:1fr}.cu-side+.cu-side{border-left:0;border-top:1px solid #ffffff14}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.53", "Versão 3.54")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
