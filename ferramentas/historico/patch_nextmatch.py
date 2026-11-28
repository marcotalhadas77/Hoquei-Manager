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

# ---------- menu e páginas novas ----------
once("'Ranking Clubes','Calendário'];", "'Ranking Clubes','Calendário','Adversário','Bilheteira e viagem','Recuperação'];", "tabs")
once("const navGroups=[['Equipa',['Gabinete','Calendário','Plantel']],",
     "const navGroups=[['Equipa',['Gabinete','Calendário','Plantel']],['Próximo jogo',['Adversário','Bilheteira e viagem','Recuperação']],", "nav")
once("clubRankingPanel,calendarPage][tabs.indexOf(tab)]()", "clubRankingPanel,calendarPage,scoutPage,financePage,recoveryPage][tabs.indexOf(tab)]()", "views")

# ---------- Gabinete: atalhos para as três páginas ----------
once("""    (!pause&&next?recoveryAlerts(calendar,next)+
      foldPanel('office-budget','Previsão financeira do próximo jogo',matchBudgetPanel(next,state.team))+
      foldPanel('office-scout','Observação do próximo adversário',scoutingReport(next)):'')+""",
     """    (!pause&&next?nextMatchLinks(calendar,next):'')+""", "office")

once("    case 'calendar-close':calendarGame=null;render();break;",
     "    case 'calendar-close':calendarGame=null;render();break;\n"
     "    case 'scout-view':scoutView=id===1?'defense':'attack';render();break;", "handlers")

CSS = r"""
/* ===== V3.8 · Páginas do próximo jogo ===== */
@property --count{syntax:'<integer>';initial-value:0;inherits:false}
.match-banner{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:16px;text-align:center}
.banner-team{display:grid;justify-items:center;gap:6px;min-width:0}
.banner-team strong{font-size:clamp(1.1rem,2vw,1.5rem);line-height:1.15;overflow-wrap:anywhere}
.banner-mid{display:grid;gap:4px;justify-items:center}
.banner-mid .vs{font-size:2rem;font-weight:800;color:var(--muted)}
.crest-badge{width:72px;height:72px;object-fit:contain;filter:drop-shadow(0 4px 10px #0008)}
.crest-fallback{display:grid;place-items:center;border-radius:12px 12px 40% 40%;background:var(--club-wash);border:1px solid var(--line-strong);font-weight:800}
.scout-grid{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:16px;align-items:start}
.scout-grid>.panel{margin:0}
.rink-board{width:100%;height:auto;display:block}
.rink-toggle{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}
.rink-toggle button[aria-pressed=true]{background:var(--club);color:var(--club-ink);border-color:var(--club)}
.rink-legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.85rem;color:var(--muted);margin-top:8px}
.key-player{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:10px 0;border-top:1px solid var(--line)}
.key-player:first-of-type{border-top:0}
.key-player small{grid-column:1/-1}
.energy{height:6px;border-radius:99px;background:var(--line);overflow:hidden;grid-column:1/-1}
.energy span{display:block;height:100%;border-radius:99px;background:#2f9a5d}
.energy.mid span{background:#d9a21b}.energy.low span{background:#d2443b}
.compare-row{display:grid;grid-template-columns:minmax(0,1fr) 3rem;gap:4px 10px;align-items:center;margin:6px 0}
.compare-row .bar-track{grid-column:1/-1;height:8px;border-radius:99px;background:var(--line);overflow:hidden}
.compare-row .bar-track span{display:block;height:100%;border-radius:99px}
.advice{background:var(--club-wash);border:1px solid color-mix(in srgb,var(--club) 45%,var(--line));border-radius:12px;padding:14px 16px;margin-top:12px}
.advice p{margin:.3rem 0 .8rem}
.stage-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}
.stage-grid>.panel{margin:0}
.ticket-fan{position:relative;height:150px;margin:6px 0 10px}
.ticket{position:absolute;left:50%;top:22px;width:160px;height:72px;margin-left:-80px;animation:ticket-in .9s cubic-bezier(.2,.8,.2,1) both}
.ticket:nth-child(1){--r:-9deg;--x:-126px;animation-delay:.05s}
.ticket:nth-child(2){--r:-3deg;--x:-42px;animation-delay:.2s}
.ticket:nth-child(3){--r:3deg;--x:42px;animation-delay:.35s}
.ticket:nth-child(4){--r:9deg;--x:126px;animation-delay:.5s}
.ticket{transform:translateX(var(--x)) rotate(var(--r))}
@keyframes ticket-in{from{transform:translate(-340px,-40px) rotate(-30deg);opacity:0}to{transform:translateX(var(--x)) rotate(var(--r));opacity:1}}
.count{--count:var(--to);animation:count-up 1.8s cubic-bezier(.16,1,.3,1) both;counter-reset:n var(--count);font-variant-numeric:tabular-nums}
.count::after{content:counter(n)}
@keyframes count-up{from{--count:0}}
.big-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px 18px}
.big-stats dt{font-size:.82rem;color:var(--muted)}
.big-stats dd{margin:2px 0 0;font-size:1.5rem;font-weight:800}
.fill-track{height:12px;border-radius:99px;background:var(--line);overflow:hidden;margin:12px 0 4px}
.fill-track span{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--club),var(--club-glow));transform-origin:left;animation:fill-in 1.8s cubic-bezier(.16,1,.3,1) both}
@keyframes fill-in{from{transform:scaleX(0)}}
.trip-map{width:100%;height:auto;display:block;margin:4px 0 8px}
.balance{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:baseline;font-size:1.1rem}
.balance strong{font-size:1.6rem}
.balance .pos{color:#82dcb0}.balance .neg{color:#ff9caa}
.week-strip{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px}
.day-cell{display:grid;gap:4px;align-content:start;justify-items:center;text-align:center;padding:10px 6px;border:1px solid var(--line);border-radius:12px;background:var(--bg);min-height:118px}
.day-cell small{font-size:.75rem}
.day-cell.game{background:var(--club-wash);border-color:color-mix(in srgb,var(--club) 50%,var(--line))}
.day-cell.travel{border-style:dashed;border-color:var(--line-strong)}
.day-cell img{width:36px;height:36px;object-fit:contain}
.day-tag{font-size:.75rem;font-weight:700;padding:2px 8px;border-radius:99px;background:#ffffff14}
.energy-table td{vertical-align:middle}
.energy-table .energy{width:140px;grid-column:auto}
.status-pill{font-size:.75rem;font-weight:700;padding:3px 9px;border-radius:99px;white-space:nowrap}
.status-pill.ready{background:rgb(47 154 93 / .2);color:#82dcb0}
.status-pill.manage{background:rgb(217 162 27 / .2);color:#ffd56e}
.status-pill.rest{background:rgb(210 68 59 / .22);color:#ff9caa}
.status-pill.out{background:#ffffff14;color:var(--muted)}
.link-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.link-card{display:grid;gap:4px;text-align:left;padding:14px 16px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong)}
.link-card strong{font-size:1.05rem}
.link-card span{color:var(--muted);font-size:.9rem}
.link-card:hover:not(:disabled){background:var(--club-wash)}
@media(max-width:1000px){.scout-grid,.stage-grid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:700px){.week-strip{grid-template-columns:repeat(4,minmax(0,1fr))}.match-banner{grid-template-columns:minmax(0,1fr)}}
@media(prefers-reduced-motion:reduce){.ticket,.count,.fill-track span{animation:none}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

JS = r"""
// ===== V3.8 · Páginas do próximo jogo: adversário, bilheteira e viagem, recuperação =====
let scoutView='attack';
const tintLoading=new Set();
function crestTint(team){
  if(clubTints.has(team))return clubTints.get(team);
  const src=crestFor(team);
  if(!src){clubTints.set(team,neutralTint);return neutralTint;}
  if(!tintLoading.has(team)){
    tintLoading.add(team);
    const img=new Image();
    img.onload=()=>{
      let t=neutralTint;
      try{
        const canvas=document.createElement('canvas');canvas.width=canvas.height=48;
        const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(img,0,0,48,48);
        t=tintFromRgb(dominantCrestColour(ctx.getImageData(0,0,48,48).data));
      }catch{}
      clubTints.set(team,t);
      if(tab==='Adversário')render();
    };
    img.onerror=()=>clubTints.set(team,neutralTint);
    img.src=src;
  }
  return neutralTint;
}
function crestBadge(team,size=72){
  const src=crestFor(team);
  if(src)return '<img class="crest-badge" src="'+src+'" alt="Emblema de '+esc(club(team))+'" width="'+size+'" height="'+size+'" style="width:'+size+'px;height:'+size+'px">';
  const initials=club(team).split(/\s+/).filter(w=>/^[A-ZÀ-Ý]/.test(w)).map(w=>w[0]).join('').slice(0,3)||club(team).slice(0,2);
  return '<span class="crest-badge crest-fallback" style="width:'+size+'px;height:'+size+'px" aria-hidden="true">'+esc(initials)+'</span>';
}
function nextFixtureInfo(){
  const calendar=teamCalendar(),finished=state.round===seasonLength;
  const next=finished||nationalPause(state)?null:managedFixtures()[0]??calendar.find(g=>g.a===undefined)??null;
  return {calendar,next};
}
function noNextMatch(title){
  return '<section class="panel open-panel"><h2>'+title+'</h2><p>Não há jogo marcado para a tua equipa neste momento. '+
    (nationalPause(state)?'O calendário está em pausa para as seleções.':'Volta ao Gabinete para avançar no calendário.')+'</p></section>';
}
function matchBanner(next){
  const venue=gameVenue(next);
  const side=team=>next.neutral?'Recinto neutro':team===next.home?'Equipa da casa':'Visitante';
  return '<section class="panel match-banner">'+
    '<div class="banner-team">'+crestBadge(next.home)+'<strong>'+esc(club(next.home))+'</strong><small>'+side(next.home)+'</small></div>'+
    '<div class="banner-mid"><span class="eyebrow">'+esc(next.label)+(next.stage?' · '+esc(next.stage):'')+'</span><span class="vs">×</span>'+
    '<span>'+matchDate(next)+'</span><small>'+esc(venue.name??venue.city??'')+(venue.name&&venue.city?' · '+esc(venue.city):'')+'</small></div>'+
    '<div class="banner-team">'+crestBadge(next.away)+'<strong>'+esc(club(next.away))+'</strong><small>'+side(next.away)+'</small></div></section>';
}
function surname(name){const parts=plainName(name).trim().split(/\s+/);return parts.length>1?parts.at(-1):parts[0];}
function energyBar(fitness){
  const v=Math.round(fitness);
  return '<div class="energy'+(v<65?' low':v<80?' mid':'')+'" role="img" aria-label="Energia '+v+'%"><span style="width:'+v+'%"></span></div>';
}

// ---------- Ringue tático ----------
const rinkAttack={
  square:{spots:[[245,65],[245,135],[300,55],[300,145]],arrows:['M245 65 C262 40 284 38 298 52','M300 145 C284 166 262 160 247 138','M302 57 L338 92']},
  diamond:{spots:[[235,100],[278,48],[278,152],[315,100]],arrows:['M237 98 C246 66 258 54 274 49','M280 150 C298 140 310 122 314 104','M317 100 L340 100']},
  perimeter:{spots:[[240,100],[282,36],[282,164],[316,100]],arrows:['M284 38 C300 52 310 78 315 96','M242 102 C252 140 266 158 280 162','M243 98 L338 96']},
  rotation:{spots:[[250,64],[250,136],[300,70],[300,130]],arrows:['M250 62 C268 32 290 40 299 66','M300 132 C290 166 264 164 251 139','M303 73 C320 92 320 110 303 127']}
};
const rinkDefense={
  individual:{spots:[[100,46],[100,154],[160,74],[160,126]],zone:''},
  zone:{spots:[[85,72],[85,128],[135,72],[135,128]],zone:'<rect x="68" y="55" width="86" height="90" rx="10" class="zone-shape"/>'},
  zoneDiamond:{spots:[[78,100],[112,56],[112,144],[150,100]],zone:'<polygon points="64,100 112,40 166,100 112,160" class="zone-shape"/>'},
  mixed:{spots:[[84,72],[84,128],[128,100],[185,100]],zone:'<rect x="68" y="58" width="76" height="84" rx="10" class="zone-shape"/><circle cx="185" cy="100" r="17" class="mark-ring"/>'}
};
function rinkSvg(players,plan,mode,tint){
  const lines='#e6eef7';
  const field='<rect x="0" y="0" width="400" height="200" rx="24" fill="#18466d" stroke="'+lines+'" stroke-width="2.5"/>'+
    '<line x1="200" y1="0" x2="200" y2="200" stroke="'+lines+'" stroke-width="1.5"/>'+
    '<circle cx="200" cy="100" r="22" fill="none" stroke="'+lines+'" stroke-width="1.5"/><circle cx="200" cy="100" r="2" fill="'+lines+'"/>'+
    '<rect x="55" y="55" width="54" height="90" fill="none" stroke="'+lines+'" stroke-width="1.5"/>'+
    '<rect x="291" y="55" width="54" height="90" fill="none" stroke="'+lines+'" stroke-width="1.5"/>'+
    '<rect x="46" y="91" width="9" height="18" fill="none" stroke="#ff8f7a" stroke-width="2"/>'+
    '<rect x="345" y="91" width="9" height="18" fill="none" stroke="#ff8f7a" stroke-width="2"/>'+
    '<circle cx="109" cy="100" r="2" fill="'+lines+'"/><circle cx="129" cy="100" r="2" fill="'+lines+'"/>'+
    '<circle cx="291" cy="100" r="2" fill="'+lines+'"/><circle cx="271" cy="100" r="2" fill="'+lines+'"/>';
  const attack=rinkAttack[plan.organizedAttack]??rinkAttack.square;
  const defense=rinkDefense[plan.organizedDefense]??rinkDefense.zone;
  const spots=mode==='attack'?attack.spots:defense.spots;
  const extras=mode==='attack'?attack.arrows.map(d=>'<path d="'+d+'" class="move-arrow" marker-end="url(#arrow)"/>').join(''):defense.zone;
  const dot=(p,[x,y],keeper)=>p?'<g><circle cx="'+x+'" cy="'+y+'" r="10" fill="'+(keeper?'#f4f6f9':tint.club)+'" stroke="#fff" stroke-width="2"/>'+
    '<text x="'+x+'" y="'+(y+3.5)+'" text-anchor="middle" class="dot-num" fill="'+(keeper?'#18202b':tint.ink)+'">'+(keeper?'GR':scale20(p.rating))+'</text>'+
    '<text x="'+x+'" y="'+(y+22)+'" text-anchor="middle" class="dot-name">'+esc(surname(p.name))+'</text></g>':'';
  return '<svg class="rink-board" viewBox="-8 -8 416 216" role="img" aria-label="Ringue com a disposição provável do adversário em '+(mode==='attack'?'ataque':'defesa')+'">'+
    '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#ffd56e"/></marker>'+
    '<style>.move-arrow{fill:none;stroke:#ffd56e;stroke-width:2;stroke-dasharray:5 4}.zone-shape{fill:rgb(255 255 255 / .08);stroke:rgb(255 255 255 / .45);stroke-dasharray:4 4}'+
    '.mark-ring{fill:none;stroke:#ffd56e;stroke-width:2;stroke-dasharray:3 3}.dot-num{font:700 8.5px Archivo,system-ui,sans-serif}.dot-name{font:600 8px Archivo,system-ui,sans-serif;fill:#fff}</style></defs>'+
    field+extras+dot(players[0],[64,100],true)+players.slice(1).map((p,i)=>dot(p,spots[i],false)).join('')+'</svg>';
}
const scoutAdvice={
  'Pressão alta':'Pressionam logo depois de perder a bola. Usa uma transição segura e passes curtos para a base, e evita arriscar na saída de bola.',
  'Bloco baixo e contra-ataque':'Fecham o centro e saem muito rápido. Circula com paciência, procura o remate de fora (3-1) e deixa sempre um jogador de cobertura.',
  'Posse e circulação':'Gostam de ter a bola. Pressiona alto, com defesa individual, para lhes cortar as linhas de passe.',
  'Jogo pelas alas':'Atacam pelas alas e procuram o pivô. Defende à zona em losango para fechar as alas e proteger o meio.'
};
function scoutPage(){
  const {calendar,next}=nextFixtureInfo();
  if(!next)return noNextMatch('Observação do adversário');
  const opponent=next.home===state.team?next.away:next.home,day=fixtureDay(next);
  const available=sortPlayers(squad(opponent).filter(p=>!playerUnavailable(p,day)&&!bannedFor(p,next.label)));
  const five=[available.find(p=>p.role==='GR'),...available.filter(p=>p.role!=='GR').slice(0,4)];
  const profile=opponentProfile(opponent),tint=crestTint(opponent);
  const takers=[...available].sort((a,b)=>b.directFreeHit-a.directFreeHit||b.rating-a.rating).slice(0,3);
  const keyPlayers=[...available].sort((a,b)=>b.rating-a.rating).slice(0,4);
  const recent=state.games.filter(g=>[g.home,g.away].includes(opponent)&&isPlayed(g)).slice(-5);
  const group=membership(state.groups,opponent),rows=group>=0?table(group):[],row=rows.find(r=>r.id===opponent),place=rows.indexOf(row)+1;
  const meetings=calendar.filter(g=>isPlayed(g)&&[g.home,g.away].includes(opponent));
  const ours=squadStrength(state.team),theirs=squadStrength(opponent);
  const plan=profile.plan;
  const compare=(team,value,colour)=>'<div class="compare-row"><span>'+esc(club(team))+'</span><strong>'+scale20(value)+'/20</strong>'+
    '<div class="bar-track"><span style="width:'+Math.min(100,Math.round(value))+'%;background:'+colour+'"></span></div></div>';
  return matchBanner(next)+
    '<div class="scout-grid"><section class="panel open-panel"><h2>Ringue tático · '+esc(club(opponent))+'</h2>'+
    '<div class="rink-toggle" role="group" aria-label="Fase do jogo"><button data-act="scout-view" data-id="0" aria-pressed="'+(scoutView==='attack')+'">Ataque organizado</button>'+
    '<button data-act="scout-view" data-id="1" aria-pressed="'+(scoutView==='defense')+'">Defesa organizada</button></div>'+
    rinkSvg(five,plan,scoutView,tint)+
    '<div class="rink-legend"><span>'+(scoutView==='attack'?esc(tacticalPhases.organizedAttack.options[plan.organizedAttack]):esc(tacticalPhases.organizedDefense.options[plan.organizedDefense]))+'</span>'+
    '<span>Número no círculo · nível do jogador (0 a 20)</span><span>'+(scoutView==='attack'?'Setas · movimentos mais frequentes':'Área tracejada · zona que defendem')+'</span></div>'+
    '<p>'+esc(scoutView==='attack'?attackSystems[plan.organizedAttack]?.hint??'':defenseSystems[plan.organizedDefense]?.hint??'')+'</p></section>'+
    '<section class="panel open-panel"><h2>Ficha do adversário</h2>'+
    '<p><strong>'+esc(profile.label)+'</strong> · '+esc(profile.hint)+'</p>'+
    (row?'<p>'+esc(leagues[group])+' · '+(row.j?place+'.º lugar · '+row.p+' pontos · '+row.f+' golos marcados, '+row.a+' sofridos':'ainda sem jogos')+'</p>':'')+
    '<div class="office-form"><span>Últimos jogos</span>'+(recent.length?'<ol>'+recent.map(g=>{
      const home=g.home===opponent,gf=home?g.a:g.b,ga=home?g.b:g.a,r=gf>ga?'v':gf<ga?'d':'e';
      return '<li class="form-'+r+'" title="'+esc(club(home?g.away:g.home))+' '+gf+'–'+ga+'">'+r.toUpperCase()+'</li>';
    }).join('')+'</ol>':'<small>Sem jogos na liga.</small>')+'</div>'+
    '<h3>Força dos plantéis</h3>'+compare(state.team,ours,'var(--club)')+compare(opponent,theirs,tint.club)+
    '<h3>Confronto direto</h3>'+(meetings.length?meetings.map(g=>'<div class="fixture">'+matchDate(g)+' · '+result(g)+'</div>').join(''):'<p>Primeiro encontro desta época.</p>')+
    '<div class="advice"><strong>Conselho do adjunto</strong><p>'+esc(scoutAdvice[profile.label]??'Mantém o plano e ajusta durante o jogo.')+'</p>'+
    '<button data-act="tab" data-id="'+tabs.indexOf('Plantel')+'">Ajustar a tática</button></div></section></div>'+
    '<div class="scout-grid"><section class="panel open-panel"><h2>Jogadores-chave</h2>'+keyPlayers.map(p=>
      '<div class="key-player"><strong>'+esc(p.name)+'</strong><span>'+scale20(p.rating)+'/20</span><small>'+roles[p.role]+' · '+(p.goals??0)+' golos esta época · '+Math.round(p.fitness)+'% de energia</small>'+energyBar(p.fitness)+'</div>').join('')+'</section>'+
    '<section class="panel open-panel"><h2>Livres diretos</h2>'+takers.map(p=>'<div class="key-player"><strong>'+esc(p.name)+'</strong><span>'+scale20(p.directFreeHit)+'/20</span><small>'+roles[p.role]+'</small></div>').join('')+
    '<p><small>Um bom guarda-redes nos livres diretos pode valer um golo. Confirma quem defende na tua convocatória.</small></p></section></div>';
}

// ---------- Bilheteira e viagem ----------
function ticketSvg(teamName,price,i){
  return '<svg class="ticket" viewBox="0 0 190 86" aria-hidden="true">'+
    '<path d="M8 0H182a8 8 0 0 1 8 8V30a13 13 0 0 0 0 26V78a8 8 0 0 1-8 8H8a8 8 0 0 1-8-8V56a13 13 0 0 0 0-26V8a8 8 0 0 1 8-8z" fill="'+(i%2?'#f4ede0':'#fbf7ef')+'"/>'+
    '<line x1="140" y1="8" x2="140" y2="78" stroke="#c4b89f" stroke-width="1.5" stroke-dasharray="4 4"/>'+
    '<rect x="12" y="12" width="8" height="62" rx="2" style="fill:var(--club)"/>'+
    '<text x="30" y="30" font-family="Archivo,system-ui,sans-serif" font-size="10" font-weight="700" fill="#6b5f4a" letter-spacing="1.5">BILHETE</text>'+
    '<text x="30" y="50" font-family="Archivo,system-ui,sans-serif" font-size="13" font-weight="800" fill="#1d222a">'+esc(teamName.slice(0,16))+'</text>'+
    '<text x="30" y="68" font-family="Archivo,system-ui,sans-serif" font-size="10" fill="#6b5f4a">Bancada · Fila '+String.fromCharCode(65+i*3)+' · Lugar '+(12+i*7)+'</text>'+
    '<text x="165" y="50" text-anchor="middle" font-family="Archivo,system-ui,sans-serif" font-size="15" font-weight="800" fill="#1d222a">'+price+'€</text></svg>';
}
function vehicleSvg(kind){
  if(kind==='plane')return '<g><path d="M-22 -2 L6 -3 L16 -16 L22 -16 L16 -3 L26 -2 C32 -1 32 2 26 3 L16 4 L22 16 L16 16 L6 4 L-22 3 L-28 10 L-32 10 L-28 0 L-32 -9 L-28 -9 Z" fill="#f4f6f9" stroke="#18202b" stroke-width="1"/></g>';
  return '<g transform="translate(-30,-30)"><rect x="0" y="6" width="60" height="22" rx="5" style="fill:var(--club)" stroke="#0b1016" stroke-width="1"/>'+
    '<rect x="5" y="10" width="9" height="8" rx="1.5" fill="#cfe3f5"/><rect x="17" y="10" width="9" height="8" rx="1.5" fill="#cfe3f5"/>'+
    '<rect x="29" y="10" width="9" height="8" rx="1.5" fill="#cfe3f5"/><rect x="41" y="10" width="9" height="8" rx="1.5" fill="#cfe3f5"/>'+
    '<rect x="52" y="10" width="6" height="12" rx="1.5" fill="#cfe3f5"/>'+
    '<circle cx="14" cy="29" r="5" fill="#111" stroke="#bbb" stroke-width="1.5"/><circle cx="46" cy="29" r="5" fill="#111" stroke="#bbb" stroke-width="1.5"/></g>';
}
function tripMap(trip,from,to){
  const reduce=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const plane=/Avião/.test(trip.mode),ferry=/ferry/.test(trip.mode);
  const path=plane?'M50 120 Q300 -20 550 120':'M50 120 L550 120';
  const ground=plane?'<path d="'+path+'" fill="none" stroke="rgb(255 255 255 / .5)" stroke-width="2" stroke-dasharray="6 6"/>':
    '<line x1="40" y1="134" x2="560" y2="134" stroke="#2a3442" stroke-width="16" stroke-linecap="round"/>'+
    '<line x1="40" y1="134" x2="560" y2="134" stroke="#ffd56e" stroke-width="2" stroke-dasharray="14 12"/>'+
    (ferry?'<rect x="250" y="122" width="100" height="24" rx="6" fill="#2b6c9e"/><path d="M256 140 q8 -6 16 0 t16 0 t16 0 t16 0 t16 0 t16 0" fill="none" stroke="#cfe3f5" stroke-width="1.5"/>':'');
  const vehicle=reduce?'<g transform="translate(550,'+(plane?120:104)+')">'+vehicleSvg(plane?'plane':'bus')+'</g>':
    '<g>'+vehicleSvg(plane?'plane':'bus')+'<animateMotion dur="'+(plane?'3.2s':'3.6s')+'" fill="freeze" '+(plane?'rotate="auto" ':'')+'calcMode="spline" keyTimes="0;1" keySplines=".45 0 .2 1" path="'+(plane?path:'M50 104 L550 104')+'"/></g>';
  const pin=(x,label,sub)=>'<circle cx="'+x+'" cy="120" r="7" style="fill:var(--club)" stroke="#fff" stroke-width="2"/>'+
    '<text x="'+x+'" y="160" text-anchor="middle" font-family="Archivo,system-ui,sans-serif" font-size="13" font-weight="700" fill="#e8edf4">'+esc(label)+'</text>'+
    '<text x="'+x+'" y="176" text-anchor="middle" font-family="Archivo,system-ui,sans-serif" font-size="11" fill="#a7b4c5">'+sub+'</text>';
  return '<svg class="trip-map" viewBox="0 0 600 185" role="img" aria-label="'+esc(trip.mode)+' de '+esc(from)+' para '+esc(to)+', '+trip.km+' km">'+
    ground+pin(50,from,'Partida')+pin(550,to,'Chegada')+vehicle+'</svg>';
}
function financePage(){
  const {next}=nextFixtureInfo();
  if(!next)return noNextMatch('Bilheteira e viagem');
  const e=gameEconomics(next),i=state.team===next.home?0:1,trip=e.costs[i];
  const fill=Math.min(100,Math.round(100*e.attendance/Math.max(1,e.capacity)));
  const income=e.shares[i]+e.support[i],cost=journeyCost(trip),balance=income-cost;
  const hostName=club(next.home);
  const from=travelLocations.get(state.team)?.city??club(state.team);
  return matchBanner(next)+
    '<div class="stage-grid"><section class="panel open-panel"><h2>Bilheteira</h2>'+
    '<div class="ticket-fan">'+[0,1,2,3].map(n=>ticketSvg(hostName,e.price,n)).join('')+'</div>'+
    '<dl class="big-stats"><div><dt>Espectadores previstos</dt><dd><span class="count" style="--to:'+e.attendance+'"></span></dd></div>'+
    '<div><dt>Lotação '+(e.capacityPublished?'publicada':'estimada')+'</dt><dd>'+e.capacity+'</dd></div>'+
    '<div><dt>Receita para o clube</dt><dd><span class="count" style="--to:'+e.shares[i]+'"></span> €</dd></div></dl>'+
    '<div class="fill-track" role="img" aria-label="Pavilhão '+fill+'% cheio"><span style="width:'+fill+'%"></span></div>'+
    '<small>Pavilhão '+fill+'% cheio · '+cash(e.price)+' por bilhete'+(next.neutral?' · Bilheteira repartida a 50/50':'')+'</small>'+
    (next.home===state.team&&!next.neutral?'<p><button data-act="tab" data-id="'+tabs.indexOf('Finanças')+'">Alterar o preço dos bilhetes</button></p>':'')+'</section>'+
    '<section class="panel open-panel"><h2>Deslocação</h2>'+
    (trip?tripMap(trip,from,e.venue)+'<dl class="big-stats"><div><dt>Transporte</dt><dd style="font-size:1.1rem">'+esc(trip.mode)+'</dd></div>'+
      '<div><dt>Distância por trajeto</dt><dd><span class="count" style="--to:'+trip.km+'"></span> km</dd></div>'+
      '<div><dt>Noites de estágio</dt><dd>'+trip.nights+'</dd></div><div><dt>Custo total</dt><dd><span class="count" style="--to:'+cost+'"></span> €</dd></div></dl>':
      '<p>Jogo em casa. O autocarro fica na garagem e não há custos de deslocação.</p><svg class="trip-map" viewBox="0 0 600 120" aria-hidden="true">'+
      '<line x1="40" y1="96" x2="560" y2="96" stroke="#2a3442" stroke-width="16" stroke-linecap="round"/><g transform="translate(300,80)">'+vehicleSvg('bus')+'</g></svg>')+
    '</section></div>'+
    '<section class="panel open-panel"><div class="balance"><span>Saldo previsto do jogo</span><strong class="'+(balance>=0?'pos':'neg')+'">'+cash(balance)+'</strong></div>'+
    '<small>Receita '+cash(e.shares[i])+' · Apoios '+cash(e.support[i])+(cost?' · Deslocação −'+cash(cost):'')+'</small></section>'+
    matchBudgetPanel(next,state.team);
}

// ---------- Calendário e recuperação ----------
function recoveryPage(){
  const {calendar,next}=nextFixtureInfo();
  if(!next)return noNextMatch('Calendário e recuperação')+trainingPanel();
  const day=fixtureDay(next),week=7*calendarDay,weekday=new Intl.DateTimeFormat('pt-PT',{weekday:'short',timeZone:'UTC'});
  const upcoming=calendar.filter(g=>g.a===undefined&&fixtureDay(g)>=day&&fixtureDay(g)<day+week);
  if(!upcoming.includes(next))upcoming.unshift(next);
  const cells=Array.from({length:7},(_,d)=>{
    const date=day+d*calendarDay;
    const game=upcoming.find(g=>Math.floor((fixtureDay(g)-day)/calendarDay)===d);
    const label=calendarFormat.format(date);
    if(game){
      const rival=game.home===state.team?game.away:game.home,away=game.neutral||game.home!==state.team;
      const trip=away?travelBudget(state.team,gameVenue(game)):null;
      return '<div class="day-cell game"><small>'+weekday.format(date)+'</small><strong>'+label.slice(0,5)+'</strong>'+crestBadge(rival,36)+
        '<small>'+(game.home===state.team&&!game.neutral?'Em casa':'Fora')+' · '+esc(club(rival))+'</small>'+
        (trip&&trip.nights?'<span class="day-tag">'+trip.nights+(trip.nights===1?' noite':' noites')+'</span>':'')+'</div>';
    }
    const before=upcoming.find(g=>Math.floor((fixtureDay(g)-day)/calendarDay)===d+1&&(g.neutral||g.home!==state.team));
    const longTrip=before&&travelBudget(state.team,gameVenue(before)).nights;
    return '<div class="day-cell'+(longTrip?' travel':'')+'"><small>'+weekday.format(date)+'</small><strong>'+label.slice(0,5)+'</strong>'+
      '<span class="day-tag">'+(longTrip?'Viagem':'Descanso')+'</span></div>';
  }).join('');
  const loads=new Map();
  for(const g of calendar){
    const date=fixtureDay(g);
    if(date<day-week||date>day||!g.managedMinutes)continue;
    for(const [id,minutes] of Object.entries(g.managedMinutes))if(Number.isFinite(minutes))loads.set(Number(id),(loads.get(Number(id))??0)+minutes);
  }
  const today=healthDay();
  const players=squad().filter(p=>!p.retired).sort((a,b)=>a.fitness-b.fitness);
  const status=p=>injuredOn(p,today)?['out','Lesionado']:p.fitness<65||(loads.get(p.id)??0)>=75?['rest','Poupar']:p.fitness<80?['manage','Gerir minutos']:['ready','Pronto'];
  const tired=players.filter(p=>status(p)[0]==='rest').length;
  const trips=upcoming.filter(g=>(g.neutral||g.home!==state.team)&&travelBudget(state.team,gameVenue(g)).nights).length;
  return '<section class="panel open-panel"><div class="bar"><h2>Próximos sete dias</h2><span>'+upcoming.length+(upcoming.length===1?' jogo':' jogos')+
    (trips?' · '+trips+(trips===1?' viagem com estágio':' viagens com estágio'):'')+' · '+tired+(tired===1?' jogador a poupar':' jogadores a poupar')+'</span></div>'+
    '<div class="week-strip">'+cells+'</div></section>'+
    (tired>=3?'<section class="panel open-panel advice"><strong>Sugestão do departamento médico</strong><p>Há '+tired+' jogadores cansados. Um treino de recuperação esta semana ajuda a chegar ao próximo jogo com mais energia.</p></section>':'')+
    trainingPanel()+
    '<section class="panel open-panel"><h2>Energia do plantel</h2><div class="scroll"><table class="energy-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Energia</th><th></th><th>Minutos na última semana</th><th>Estado</th></tr></thead><tbody>'+
    players.map(p=>{const [cls,label]=status(p);return '<tr><td>'+esc(p.name)+medicalBadge(p)+'</td><td>'+roles[p.role]+'</td><td>'+energyBar(p.fitness)+'</td><td>'+Math.round(p.fitness)+'%</td><td>'+(loads.get(p.id)??0)+'</td><td><span class="status-pill '+cls+'">'+label+'</span></td></tr>';}).join('')+
    '</tbody></table></div></section>';
}

// ---------- Gabinete: atalhos ----------
function nextMatchLinks(calendar,next){
  const opponent=next.home===state.team?next.away:next.home,profile=opponentProfile(opponent);
  const e=gameEconomics(next),i=state.team===next.home?0:1,balance=e.shares[i]+e.support[i]-journeyCost(e.costs[i]);
  const tired=squad().filter(p=>!p.retired&&p.fitness<65).length;
  const card=(name,title,line)=>'<button class="link-card" data-act="tab" data-id="'+tabs.indexOf(name)+'"><strong>'+title+'</strong><span>'+line+'</span></button>';
  return '<section class="panel open-panel"><h2>Preparar o próximo jogo</h2><div class="link-grid">'+
    card('Adversário','Observar o adversário',esc(club(opponent))+' · '+esc(profile.label))+
    card('Bilheteira e viagem','Bilheteira e viagem','Saldo previsto '+cash(balance)+(e.costs[i]?' · '+esc(e.costs[i].mode):' · Jogo em casa'))+
    card('Recuperação','Calendário e recuperação',tired?tired+(tired===1?' jogador cansado':' jogadores cansados'):'Plantel com boa energia')+
    '</div></section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
