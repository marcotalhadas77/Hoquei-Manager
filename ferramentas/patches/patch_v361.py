"""V3.61 · Portal/Clube/Visão do clube no menu, Finanças em separadores, competições sem seletores,
info da taça numa caixa pequena, ficha do adversário com 3 quadros iguais, patrocínios sem logos,
Mercado sem Plantéis (proposta/empréstimo/alvo no perfil do jogador)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ficha do adversário: "Jogador Fundamental"
once("<h2>Jogador-estrela</h2>", "<h2>Jogador Fundamental</h2>", "star")
# taças: a descrição sai do quadro e vai para uma caixa pequena depois dos jogos
once("""    '<div class="comp-text"><p>'+rule.title+'</p>'+intro+'</div></section>';
  return compHero(rule.label,season,controls,champ)+""", """    '</section>';
  return compHero(rule.label,season,controls,champ)+""", "cupinfo1")
once("""'<div class="comp-grid">'+left+'<section class="fx-month"><header><span>Jogos e resultados</span><small>Dia, hora e resultados</small></header>'+resultTabs(rule.label,cupEntries(cup,rule))+'</section></div>';""",
     """'<div class="comp-grid">'+left+'<div class="comp-col"><section class="fx-month"><header><span>Jogos e resultados</span><small>Dia, hora e resultados</small></header>'+resultTabs(rule.label,cupEntries(cup,rule))+'</section>'+
    '<section class="fx-month comp-note"><header><span>Sobre a taça</span></header><div class="comp-text"><p>'+rule.title+'</p>'+intro+'</div></section></div></div>';""", "cupinfo2")
once("""    '<section class="fx-month comp-info"><header><span>Sobre a competição</span></header><div class="comp-text"><p>'+rule.title+'</p>'+intro+'</div></section>'+
    (groupTables?'<div class="comp-groups">'+groupTables+'</div>':'')+
    '<section class="fx-month"><header><span>Jogos e resultados</span><small>Dia, hora e resultados</small></header>'+resultTabs(rule.label,entries)+'</section>';""",
     """    (groupTables?'<div class="comp-groups">'+groupTables+'</div>':'')+
    '<section class="fx-month"><header><span>Jogos e resultados</span><small>Dia, hora e resultados</small></header>'+resultTabs(rule.label,entries)+'</section>'+
    '<section class="fx-month comp-note"><header><span>Sobre a competição</span></header><div class="comp-text"><p>'+rule.title+'</p>'+intro+'</div></section>';""", "clubcupinfo")
# páginas novas no fim da lista de páginas
once("tacticsPage][tabs.indexOf(tab)]())", "tacticsPage,ourClubPage,clubVisionPage][tabs.indexOf(tab)]())", "pages")

JS = r"""
// ===== V3.61 =====
tabs.push('Clube','Visão do clube');
let navFixed=false;
function fixNav(){if(navFixed)return;navFixed=true;navGroups.splice(0,navGroups.length,
  ['',['Gabinete','Clube','Visão do clube']],
  ['Equipa',['Plantel','Calendário','Tática','Treino']],
  ['Próximo jogo',['Adversário','Bilheteira e viagem']],
  ['Provas internacionais',['Europa-WSE','América-CPRS','World','Seleções']],
  ['Gestão',['Finanças','Mercado']],
  ['Carreira',['Treinador','Ranking Clubes']]);}
const NAV_LABELS={'Gabinete':'Portal','World':'Internacional'};

// competições: sem os seletores da direita (a navegação faz-se pela barra de cima)
function compHero(label,subtitle,controls='',extra=''){
  return '<section class="fx-hero comp-hero"><div class="fx-hero-id">'+compLogo(label,72)+'<div><span class="fx-kicker">'+esc(subtitle)+'</span><h2>'+esc(label)+'</h2>'+extra+'</div></div></section>';
}
// patrocínios: só nome e país
function sponsorBadge(){return '';}

// --- Clube (como a ficha de clube do FM, no nosso estilo) ---
function clubRows(rows){return '<dl class="ck-rows">'+rows.filter(r=>r[1]!==null&&r[1]!==undefined&&r[1]!=='').map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('')+'</dl>';}
function homeAttendance(team){
  const games=[...state.games,...state.cups.flatMap(c=>c.games),...(state.clubCups??[]).flatMap(c=>c.games),...domesticCupEditions().flatMap(c=>c.games)]
    .filter(g=>g.finance&&g.home===team&&!g.neutral);
  if(!games.length)return null;
  const att=average(games.map(g=>g.finance.attendance??0)),cap=average(games.map(g=>g.finance.capacity??1));
  return {att:Math.round(att),fill:Math.round(100*att/Math.max(1,cap)),n:games.length};
}
function ourClubPage(){
  const id=state.team,c=clubs[id],info=realDb.info[id]??[],arena=clubArenas.get(id),loc=travelLocations.get(id);
  const tint=crestTint(id).club,rank=worldRanking[c.name];
  const tier=clubTier(state,id),status=c.country===0?(tier===1?'Profissional':tier===2?'Semiprofissional':'Amador'):'Profissional';
  const reserves=reserveTeams(id).slice(1),parent=owningClub(id);
  const titles=clubTitles(id).concat((state.compHistory??[]).filter(h=>h.podium[0]===id).map(h=>({year:h.year,label:h.label})));
  const seen=new Set(),palm=titles.filter(t=>{const k=t.label+t.year;if(seen.has(k))return false;seen.add(k);return true;}).sort((a,b)=>b.year-a.year);
  const att=homeAttendance(id);
  const hero='<section class="fx-hero ck-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(id,84)+'<div><span class="fx-kicker">Clube</span><h2>'+esc(c.name)+'</h2>'+
    '<p class="ck-sub">'+flagIcon(countries[c.country])+' '+esc(countries[c.country])+(info[0]?' · '+esc(info[0]):'')+'</p><div class="hero-stars">'+clubStars(id)+'</div></div></div>'+
    '<div class="fx-tiles"><div class="fx-tile"><b>'+(info[3]??'—')+'</b><small>Fundação</small></div><div class="fx-tile"><b>'+(rank?rank[0]+'.º':'—')+'</b><small>Ranking mundial</small></div>'+
    '<div class="fx-tile"><b>'+palm.length+'</b><small>Títulos na carreira</small></div></div></section>';
  const general='<section class="fx-month"><header><span>Informação do clube</span></header>'+clubRows([
    ['Ano de fundação',info[3]??'—'],['Cidade',esc(info[0]??loc?.city??'—')],['País',flagIcon(countries[c.country])+' '+esc(countries[c.country])],
    ['Divisão',esc(leagues[teamGroup()]??leagues[c.group])],['Estatuto',status],['Orçamento inicial',info[5]?cash(info[5]):'—'],
    ['Saldo atual',cash(state.finances[id].balance)],['Pontos no ranking mundial',rank?rank[1].toLocaleString('pt-PT')+' pts':'—'],
    ['Equipa B',reserves.length?reserves.map(t=>esc(club(t))).join(', '):parent!==id?'É a equipa B de '+esc(club(parent)):'Não tem'],
    ['Treinador','Tu · desde '+(state.coach.appointments.filter(a=>a.team===id).at(-1)?.year??state.year)]])+'</section>';
  const venue='<section class="fx-month"><header><span>Pavilhão principal</span></header><p class="ck-arena">🏟 <b>'+esc(arena?.name??'Por confirmar')+'</b></p>'+clubRows([
    ['Lugares',arena?.capacity?arena.capacity.toLocaleString('pt-PT'):'Por confirmar'],['Localidade',esc(loc?.city??'—')],
    ['Pista','40 m × 20 m (regulamentar)'],['Preço dos bilhetes',cash(ticketPrice(id))],
    ['Média de espectadores',att?att.att.toLocaleString('pt-PT')+' ('+att.fill+'% de ocupação)':'Ainda sem jogos em casa'],
    ['Jogos em casa nesta época',att?att.n:0]])+'</section>';
  const trophies='<section class="fx-month"><header><span>Palmarés</span><small>Conquistas desde o início da tua carreira</small></header>'+(palm.length?'<div class="pp-trophies">'+palm.map(t=>
    '<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t.label)+'</b><small>'+t.year+'/'+String(t.year+1).slice(-2)+'</small></div></div>').join('')+'</div>':'<p class="fx-empty">Ainda sem títulos conquistados.</p>')+'</section>';
  let memory='';try{memory=clubMemoryPanel(id);}catch{}
  return '<div class="fx-page">'+hero+'<div class="ck-grid">'+general+venue+'</div>'+trophies+(memory?'<section class="fx-month"><header><span>Memória do clube</span></header><div class="ck-memory">'+memory+'</div></section>':'')+'</div>';
}

// --- Visão do clube: Direção e Adeptos ---
let visionView='direcao';
function clubVisionPage(){
  const tint=crestTint(state.team).club;
  const sw='<div class="fx-switch vs-switch"><button data-vision="direcao"'+(visionView==='direcao'?' class="on" aria-pressed="true"':'')+'>Direção</button><button data-vision="adeptos"'+(visionView==='adeptos'?' class="on" aria-pressed="true"':'')+'>Adeptos e imprensa</button></div>';
  return '<div class="fx-page vs-page"><section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Visão do clube</span><h2>'+esc(club(state.team))+'</h2>'+
    '<p class="ck-sub">'+(visionView==='direcao'?'O que a direção espera de ti esta época':'Como os adeptos e a imprensa veem a equipa')+'</p></div></div>'+sw+'</section>'+
    (visionView==='direcao'?boardPage():pressPage())+'</div>';
}

// --- Finanças em separadores: Resumo · Patrocínio · Bilhetes ---
let finView='resumo';
function finances(){
  const id=state.team;financeTeam=null;
  const account=state.finances[id],totals=account.years[state.year]??{};
  const activity=Object.entries(totals).filter(([code])=>code!=='opening');
  const income=activity.reduce((s,[,a])=>s+Math.max(0,a),0),expenses=activity.reduce((s,[,a])=>s+Math.max(0,-a),0);
  const summary=list=>list.map(([type,amount])=>'<div class="fin-row"><span>'+financeTypes[type]+'</span><b class="'+(amount>=0?'pos':'neg')+'">'+cash(amount)+'</b></div>').join('');
  const tint=crestTint(id).club;
  const sw='<div class="fx-switch fin-switch">'+[['resumo','Resumo'],['patrocinio','Patrocínio'],['bilhetes','Preço dos bilhetes']].map(([k,v])=>'<button data-fin="'+k+'"'+(finView===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(id,64)+'<div><span class="fx-kicker">Finanças · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span><h2>'+esc(club(id))+'</h2>'+sw+'</div></div>'+
    '<div class="fx-tiles"><div class="fx-tile"><b>'+cash(account.balance)+'</b><small>Saldo</small></div><div class="fx-tile"><b>'+cash(income)+'</b><small>Receitas</small></div><div class="fx-tile d"><b>'+cash(expenses)+'</b><small>Despesas</small></div></div></section>';
  let body='';
  if(finView==='patrocinio')body=sponsorPanel(id);
  else if(finView==='bilhetes'){
    const att=homeAttendance(id),arena=clubArenas.get(id);
    body='<div class="ck-grid">'+ticketControls()+'<section class="fx-month"><header><span>Bilheteira em casa</span></header>'+clubRows([
      ['Pavilhão',esc(arena?.name??'Por confirmar')],['Lugares',arena?.capacity?arena.capacity.toLocaleString('pt-PT'):'Estimada'],['Preço atual',cash(ticketPrice(id))],
      ['Média de espectadores',att?att.att.toLocaleString('pt-PT'):'Ainda sem jogos em casa'],['Ocupação média',att?att.fill+'%':'—']])+'</section></div>';
  }else{
    const entries=state.financeJournal.filter(e=>(e.team??state.coach.appointments[0].team)===id);
    const history=Object.keys(account.years).map(Number).filter(y=>y!==state.year).sort((a,b)=>b-a)
      .map(y=>'<details class="fixture"><summary>'+y+'/'+(y+1)+'</summary>'+summary(Object.entries(account.years[y]))+'</details>').join('');
    body='<div class="ck-grid"><section class="fx-month"><header><span>Receitas</span><small>'+cash(income)+'</small></header><div class="fin-list">'+(summary(activity.filter(([,a])=>a>0))||'<p class="fx-empty">Sem receitas registadas.</p>')+'</div></section>'+
      '<section class="fx-month"><header><span>Despesas</span><small>'+cash(expenses)+'</small></header><div class="fin-list">'+(summary(activity.filter(([,a])=>a<0))||'<p class="fx-empty">Sem despesas registadas.</p>')+'</div></section></div>'+
      gameAccounts(id)+(history?'<section class="fx-month"><header><span>Épocas anteriores</span></header><div class="fin-list">'+history+'</div></section>':'')+
      (entries.length?'<section class="fx-month"><header><span>Extrato do clube</span></header><div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>Movimento</th><th>Valor</th><th>Saldo</th></tr></thead><tbody>'+
        entries.slice().reverse().map(e=>'<tr><td>'+e.year+'/'+(e.year+1)+'</td><td>'+financeTypes[e.type]+(e.note?' · '+esc(e.note):'')+'</td><td>'+cash(e.amount)+'</td><td>'+cash(e.balance)+'</td></tr>').join('')+'</tbody></table></div></section>':'');
  }
  return '<div class="fx-page fin-page">'+hero+body+'</div>';
}

// --- Mercado sem "Plantéis": proposta, empréstimo e alvos no perfil do jogador ---
function marketFree(){
  const canBuy=windowOpen()&&squad().length<22;
  const list=state.players.filter(p=>p.team===freeAgent&&!p.retired).sort((a,b)=>b.rating-a.rating);
  return '<section class="fx-month"><header><span>Jogadores livres</span><small>'+list.length+' sem clube · '+(windowOpen()?'mercado aberto':'mercado fechado')+'</small></header>'+
    (list.length?squadTable(list,{action:p=>'<button data-act="buy" data-id="'+p.id+'"'+(canBuy?'':' disabled')+'>Contratar</button> '+targetButton(p)}):'<p class="fx-empty">Não há jogadores sem clube.</p>')+'</section>';
}
function market(){
  if(!['targets','free','loans','transfers'].includes(marketView))marketView='targets';
  const options=[['targets','Lista de alvos'],['free','Jogadores livres'],['loans','Empréstimos'],['transfers','Todas as transferências']];
  return '<nav class="actions" aria-label="Mercado">'+options.map(([id,name])=>
    '<button type="button" data-act="market-tab" data-view="'+id+'" aria-current="'+(marketView===id)+'">'+name+'</button>').join('')+'</nav>'+
    '<p class="tr-how">Para contratar ou pedir emprestado um jogador de outro clube, clica no nome dele (em qualquer plantel, tabela ou notícia) e usa os botões do perfil.</p>'+
    transferProposal()+loanProposal()+{targets:marketTargets,free:marketFree,loans:loanView,transfers:allTransfers}[marketView]();
}
playerPage=(prev=>function(p){
  const html=prev(p);
  if(!p||p.team===state.team||owningClub(p.team)===owningClub(state.team)||!isTransferable(p))return html;
  const canBuy=windowOpen()&&squad().length<22&&p.lastMove!==state.year&&(p.team===freeAgent||canRelease(p));
  const acts='<div class="pp-market"><span>'+(windowOpen()?'Mercado aberto':'Mercado fechado')+' · valor '+cash(price(p))+'</span>'+
    '<button class="primary" data-act="buy" data-id="'+p.id+'"'+(canBuy?'':' disabled')+'>'+(p.team===freeAgent?'Contratar':'Fazer proposta · '+cash(minimumFee(p)))+'</button>'+
    (p.team!==freeAgent&&canLoan(p)?'<button data-act="loan-open" data-id="'+p.id+'">Pedir empréstimo</button>':'')+targetButton(p)+'</div>';
  return html.replace('<section class="fx-hero pp-hero"',acts+'<section class="fx-hero pp-hero"');
})(playerPage);

// --- rótulos do menu, cliques novos ---
renderView=(prev=>function(){fixNav();prev();for(const b of document.querySelectorAll('.side-nav button')){const t=b.firstChild?.nodeType===3?b.firstChild.nodeValue.trim():b.textContent.trim();if(NAV_LABELS[t])b.firstChild.nodeValue=NAV_LABELS[t];}})(renderView);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-vision],[data-fin],[data-target="sponsors"],.pp-page [data-act="buy"],.pp-page [data-act="loan-open"]');
  if(!t||!state)return;
  if(t.dataset.vision){e.preventDefault();e.stopImmediatePropagation();visionView=t.dataset.vision;render();return;}
  if(t.dataset.fin){e.preventDefault();e.stopImmediatePropagation();finView=t.dataset.fin;render();return;}
  if(t.dataset.target==='sponsors'){finView='patrocinio';return;}
  if(t.dataset.act==='buy'||t.dataset.act==='loan-open'){playerPageId=null;tab='Mercado';marketView='targets';window.scrollTo(0,0);}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.61 ===== */
.club-grid{grid-template-columns:repeat(3,minmax(0,1fr))!important;align-items:stretch}
.club-grid>.panel{height:100%;margin:0}
.comp-col{display:flex;flex-direction:column;gap:12px;min-width:0}
.comp-note .comp-text,.comp-note .comp-text p{font-size:.76rem;line-height:1.45}
.side-group-label:empty{display:none}
.ck-hero .ck-sub,.vs-page .ck-sub{margin:2px 0 4px;color:var(--muted);display:flex;align-items:center;gap:6px}
.ck-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:12px 0}
.ck-rows{margin:0;padding:4px 14px 12px}
.ck-rows>div{display:grid;grid-template-columns:minmax(150px,42%) 1fr;gap:10px;padding:9px 12px;border-radius:6px}
.ck-rows>div:nth-child(odd){background:#ffffff08}
.ck-rows dt{color:var(--muted)}.ck-rows dd{margin:0;font-weight:600;display:flex;align-items:center;gap:6px}
.ck-arena{margin:12px 14px 4px;font-size:1rem}
.ck-memory{padding:8px 14px 14px}.ck-memory .panel{background:transparent;border:0;box-shadow:none;padding:0}
.vs-switch,.fin-switch{margin-top:10px}
.vs-page .panel{margin-top:12px}
.fin-list{padding:6px 14px 12px}
.fin-row{display:flex;justify-content:space-between;padding:8px 10px;border-radius:6px}
.fin-row:nth-child(odd){background:#ffffff08}
.fin-row .pos{color:#7be0a0}.fin-row .neg{color:#ff8f8f}
.fin-page .ck-grid>.panel{margin:0}
.pp-market{display:flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:flex-end;margin:0 0 10px}
.pp-market span{color:var(--muted);font-size:.85rem;margin-right:auto}
.sp-cell{white-space:nowrap}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
