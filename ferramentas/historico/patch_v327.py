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

def replace_function(name, body):
    global html
    m = re.search(r"function " + name + r"\(.*?\n\}\n", html, re.S)
    if not m:
        raise SystemExit("function " + name)
    html = html[:m.start()] + body.strip("\n") + "\n" + html[m.end():]

# Separadores: Fichas de jogo passa a ser o painel central
once("const matchPanels={team:'A tua equipa',tactics:'Tática',opponent:'Adversário',sheets:'Fichas de jogo',feed:'Jogada a jogada'}",
     "const matchPanels={sheets:'Fichas de jogo',tactics:'Tática',feed:'Jogada a jogada'}", "panels")
once("    activeMatchPanel='team';", "    activeMatchPanel='sheets';", "default-panel")
once("'<section class=\"panel match-feed\"><h2>Jogada a jogada <small>· o lance mais recente aparece primeiro</small></h2><div class=\"feed-list\">'+matchEvents(live)+'</div></section>'",
     "'<section class=\"panel match-feed pf-panel\"><h2>Jogada a jogada</h2>'+centeredFeed(live,false)+'</section>'", "feed")

replace_function("teamSheets", r"""
function teamSheets(g){
  const d=sheetData(g);
  if(!Array.isArray(d.called)||!Array.isArray(d.opponentCalled))return '';
  const live=state.match===g?g:null;
  const roleShort={GR:'GR',DefesaMedio:'DM',Avancado:'AV'};
  const bench=live?live.called.filter(id=>!live.five.includes(id)&&id!==live.extraAttacker&&canEnterLive(state.players[id],live)).map(id=>state.players[id]):[];
  const sheet=team=>{
    const own=team===state.team,called=own?d.called:d.opponentCalled,onCourt=(own?d.five:d.opponent).filter(id=>called.includes(id));
    const ev=d.events.filter(e=>e.team===team);
    const captain=own&&live?captainInPlay(live)?.id:null;
    const row=(id,courtIndex)=>{
      const p=state.players[id];
      if(!p)return '';
      const cards=ev.filter(e=>e.type==='card'&&(e.playerId===id||e.name===p.name)).map(e=>'<i class="sh-card '+esc(e.color)+'" title="Cartão '+({yellow:'amarelo',blue:'azul',red:'vermelho'}[e.color]??'')+' · '+e.minute+'′"></i>').join('');
      const goals=ev.filter(e=>e.type==='goal'&&e.name===p.name).length;
      const flag=live?(isExpelled(live,id)?'Expulso':isSuspended(live,id)?'Suspenso':injuredOn(p,fixtureDay(live))?'Lesionado':''):'';
      let sub='';
      if(own&&live&&courtIndex>=0){
        const candidates=bench.filter(q=>(q.role==='GR')===(p.role==='GR'));
        sub='<select data-sub="'+courtIndex+'" aria-label="Substituir '+esc(p.name)+'" '+(!candidates.length||live.pendingChance||live.pendingDirect||isSuspended(live,id)||courtIndex===0&&extraSkater(live)?'disabled':'')+'>'+
          option('','Substituir…','')+candidates.map(q=>option(q.id,q.name+' · '+Math.round(q.fitness)+'%')).join('')+'</select>';
      }
      return '<tr'+(courtIndex>=0?' class="starter"':'')+'><td>'+cards+'</td><td><span class="role-pill">'+(roleShort[p.role]??'')+'</span></td>'+
        '<td><strong>'+esc(p.name)+'</strong>'+(id===captain?' <small>(C)</small>':'')+(flag?' <small class="sh-flag">'+flag+'</small>':'')+'</td>'+
        '<td class="sh-energy">'+energyBar(p.fitness)+'<span>'+Math.round(p.fitness)+'%</span></td><td class="sh-count">'+(goals||'')+'</td>'+
        (own&&live?'<td class="sh-sub">'+sub+'</td>':'')+'</tr>';
    };
    const cols=own&&live?6:5;
    const coach=own?'Treinador · tu':'Treinador · estilo '+opponentProfile(team).label.toLowerCase();
    return '<section class="panel sheet"><header class="sheet-head">'+crestBadge(team,28)+'<strong>'+esc(club(team))+'</strong><small>'+called.length+' convocados</small></header>'+
      '<div class="scroll"><table class="sheet-table"><thead><tr><th>Cart.</th><th>Pos.</th><th>Jogador</th><th>Energia</th><th>Golos</th>'+(own&&live?'<th></th>':'')+'</tr></thead><tbody>'+
      '<tr class="sh-group"><td colspan="'+cols+'">5 inicial</td></tr>'+onCourt.map((id,i)=>row(id,own?d.five.indexOf(id):i)).join('')+
      '<tr class="sh-group"><td colspan="'+cols+'">Suplentes</td></tr>'+called.filter(id=>!onCourt.includes(id)).map(id=>row(id,-1)).join('')+
      '<tr class="coach"><td></td><td><i class="sh-half coach-t">T</i></td><td colspan="'+(cols-2)+'"><em>'+esc(coach)+'</em></td></tr></tbody></table></div></section>';
  };
  return '<div class="sheets-grid">'+sheet(d.home)+sheet(d.away)+'</div>';
}
""")

JS = r"""
// ===== V3.27 · Jogada a jogada centrada (casa à esquerda, visitante à direita) =====
function openingFiveOf(g,team){
  const d=sheetData(g),own=team===state.team,called=(own?d.called:d.opponentCalled)??[];
  if(own&&d.openingFive?.length)return [...d.openingFive];
  const idBy=name=>called.find(id=>state.players[id]?.name===name);
  const five=[...((own?d.five:d.opponent)??[])];
  for(const e of d.events.filter(x=>x.type==='sub'&&x.team===team).reverse()){const k=five.indexOf(idBy(e.in)),out=idBy(e.out);if(k>=0&&out!=null)five[k]=out;}
  return five;
}
function feedLine(e,g){
  const n=reportName,cardWord={yellow:'amarelo',blue:'azul',red:'vermelho'};
  switch(e.type){
    case 'goal':return {icon:'<i class="sh-ball'+(e.direct?' ld':'')+'"></i>',text:'<b>'+e.a+'–'+e.b+'</b> '+n(e.name)+(e.direct?' (livre direto)':typeof e.assist==='string'&&e.assist?', com assistência de '+n(e.assist):'')};
    case 'card':return {icon:'<i class="sh-card '+esc(e.color)+'"></i>',text:'Cartão '+(cardWord[e.color]??'')+' '+n(e.name)+(e.doubleYellow?' (segundo amarelo)':'')};
    case 'direct':return e.scored?null:{icon:'<i class="sh-bp miss">L</i>',text:'Livre direto falhado por '+n(e.name)+(e.keeper?' · defesa de '+n(e.keeper):'')};
    case 'chance':return {icon:'<i class="pf-ico save">D</i>',text:'Remate de '+n(e.name)+' · defesa de '+n(e.keeper)};
    case 'miss':return {icon:'<i class="pf-ico miss">R</i>',text:'Remate de '+n(e.name)+' sem pontaria'};
    case 'foul':return isDirectFoul(e.count)?{icon:'<i class="pf-ico foul">F</i>',text:e.count+'.ª falta de equipa · livre direto'}:null;
    case 'sub':return {icon:'<i class="pf-ico sub">S</i>',text:'Sai '+n(e.out)+' · entra '+n(e.in)};
    case 'injury':return {icon:'<i class="pf-ico injury">+</i>',text:'Lesão de '+n(e.name)+' · '+e.days+' dias de paragem'};
    case 'phase':{const phase=tacticalPhases[e.phase];return phase?{icon:'<i class="pf-ico tactic">T</i>',text:esc(phase.label)+' · '+esc(phase.options[e.value]??legacyAttackLabels?.[e.value]??'')}:null;}
    case 'tactic':return {icon:'<i class="pf-ico tactic">T</i>',text:'Tática · '+esc(tactics[e.tactic]??'')};
    case 'coach-adjustment':return {icon:'<i class="pf-ico tactic">T</i>',text:esc(opponentAdjustments[e.mode]?.label??'Ajuste tático')};
    case 'closing-plan':return {icon:'<i class="pf-ico tactic">T</i>',text:'Últimos minutos · '+esc(closingPlans[e.mode]?.label??'')};
    case 'empty-net':return {icon:'<i class="pf-ico sub">S</i>',text:'Jogador extra · sai '+n(e.out)+' · entra '+n(e.in)};
    default:return null;
  }
}
function centeredFeed(g,final){
  const half=matchLength/2,label=m=>m+'′ '+(m<=half?'1.ª P':'2.ª P');
  const sideOf=e=>e.team===g.away?'away':e.team===g.home?'home':'home';
  const item=(line,side)=>'<div class="pf-item">'+(side==='home'?'<span>'+line.text+'</span>'+line.icon:line.icon+'<span>'+line.text+'</span>')+'</div>';
  const five=team=>openingFiveOf(g,team).map(id=>state.players[id]).filter(Boolean).map(p=>'<div>'+esc(p.name)+'</div>').join('');
  let out='<div class="pf-center">Início do jogo</div>'+
    '<div class="pf-row pf-start"><div class="pf-side home"><div class="pf-cap"><i class="sh-half">1</i> Cinco inicial</div>'+five(g.home)+'</div><span class="pf-min"></span>'+
    '<div class="pf-side away"><div class="pf-cap"><i class="sh-half">1</i> Cinco inicial</div>'+five(g.away)+'</div></div>';
  let row=null,halfShown=false;
  const flush=()=>{if(row&&(row.home.length||row.away.length))out+='<div class="pf-row"><div class="pf-side home">'+row.home.join('')+'</div><span class="pf-min">'+label(row.minute)+'</span><div class="pf-side away">'+row.away.join('')+'</div></div>';row=null;};
  for(const e of g.events){
    const line=feedLine(e,g);
    if(!line)continue;
    if(!halfShown&&e.minute>half){flush();out+='<div class="pf-center">Intervalo</div>';halfShown=true;}
    if(!row||row.minute!==e.minute){flush();row={minute:e.minute,home:[],away:[]};}
    const side=sideOf(e);
    row[side].push(item(line,side));
  }
  flush();
  if(!halfShown&&(final||(g.minute??0)>=half&&atHalfTime(g)))out+='<div class="pf-center">Intervalo</div>';
  if(final||(g.minute??0)>=matchLength)out+='<div class="pf-center">Fim do jogo</div>';
  return '<div class="pf-feed"><div class="pf-teams"><span>'+crestBadge(g.home,22)+esc(club(g.home))+'</span><span>'+esc(club(g.away))+crestBadge(g.away,22)+'</span></div>'+out+'</div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.27 · Fichas centrais e jogada a jogada centrada ===== */
.sheet-table tr.sh-group td{background:#ffffff08;font-size:.72rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--club-glow);padding:6px 10px}
.sh-energy{min-width:120px}
.sh-energy .energy{display:inline-block;width:70px;height:6px;vertical-align:middle;margin-right:6px}
.sh-energy span{font-size:.8rem;font-variant-numeric:tabular-nums}
.sh-flag{color:#ff9caa;font-weight:700}
.sh-sub select{width:100%;min-width:150px;padding:5px 8px;font-size:.8rem}
.pf-panel h2{margin-bottom:10px}
.pf-feed{display:grid;gap:0;font-size:.9rem}
.pf-teams{display:grid;grid-template-columns:1fr 1fr;gap:110px;padding:6px 0 10px;border-bottom:1px solid var(--line);font-weight:800}
.pf-teams span{display:flex;align-items:center;gap:8px}
.pf-teams span:first-child{justify-content:flex-end}
.pf-center{text-align:center;padding:10px;border-bottom:1px solid var(--line);color:var(--muted);font-weight:700;background:#ffffff06}
.pf-row{display:grid;grid-template-columns:minmax(0,1fr) 96px minmax(0,1fr);gap:14px;align-items:start;padding:9px 0;border-bottom:1px solid var(--line)}
.pf-side{display:grid;gap:5px;min-width:0}
.pf-side.home{justify-items:end;text-align:right}
.pf-item{display:flex;align-items:center;gap:8px;line-height:1.35}
.pf-item span{overflow-wrap:anywhere}
.pf-min{justify-self:center;align-self:start;padding:3px 10px;border-radius:8px;background:#ffffff14;font-size:.78rem;font-weight:800;white-space:nowrap;font-variant-numeric:tabular-nums}
.pf-start .pf-side{gap:3px;color:var(--ink)}
.pf-cap{display:flex;align-items:center;gap:6px;font-size:.72rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-bottom:2px}
.pf-ico{display:inline-grid;place-items:center;flex:none;width:18px;height:18px;border-radius:50%;font-size:.62rem;font-weight:800;font-style:normal;background:#ffffff1f;color:var(--ink)}
.pf-ico.save{background:#8bd8ef;color:#0b2a35}.pf-ico.injury{background:#ff8c95;color:#3a0a0e;font-size:.9rem}.pf-ico.tactic{background:#ffffff26}
.pf-item .sh-ball,.pf-item .sh-card,.pf-item .sh-bp{flex:none}
@media(max-width:700px){.pf-row{grid-template-columns:minmax(0,1fr) 70px minmax(0,1fr);gap:8px}.pf-teams{gap:70px}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.26", "Versão 3.27")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
