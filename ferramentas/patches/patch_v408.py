"""V4.08 · Visão do clube numa só página (modelo «Job Status / Club Confidence» do CM4, visto com o REA) e restos antigos:
- sem separadores: Situação do treinador → Direção (veredicto em 7 níveis, preocupações, áreas, objetivos)
  → Adeptos (veredicto, o que esperam em cada competição e como está a correr, ídolo, rivais e derbies)
  → Próximo jogo → Imprensa (tom e últimas manchetes) → Reunião com a direção → Clube em números → Histórico;
- no fecho da época a revisão da época aparece no topo;
- o sistema antigo de «Convites de clubes» (meio e fim da época, sem olhar à reputação) fica desligado:
  os convites vêm só do mercado de treinadores; se a direção não renovar no fim da época, ficas sem clube;
- separador Treinador: a caixa «Convites de clubes» mostra os convites novos e leva às vagas no Mercado."""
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
// ===== V4.08 · Restos antigos: convites de treinador =====
syncCoachOffers=function(){if(state?.coach)state.coach.offers=[];};
advanceSeason=(prev=>function(destination=null,...rest){
  try{
    if(state&&destination===null&&!unemp()&&state.round===seasonLength){
      const d=boardDecision();
      if(d&&!d.renew){
        const old=state.team,uc=userCoach();
        pushNews({kind:'board',mine:true,team:old,text:'A direção do '+club(old)+' não renovou o teu contrato. Ficas sem clube: os convites chegam conforme a tua reputação.'});
        if(uc&&uc.team!=null)closeStint(uc,'Contrato não renovado');
        state.unemployed={since:state.today,old,offers:[],refused:[]};state.bdLadder={stage:0};
        cvOpen(old,'saída');
      }
    }
  }catch(e){console.error(e);}
  return prev(destination,...rest);
})(advanceSeason);
renderView=(prev=>function(){
  prev();
  try{
    if(!state||tab!=='Treinador'||playerPageId!=null)return;
    const sec=[...document.querySelectorAll('#app section.panel')].find(s=>s.querySelector('h2')?.textContent.trim()==='Convites de clubes');if(!sec)return;
    const offers=unemp()?unemp().offers:(state.coachJobOffers??[]);const vac=(state.coachVac??[]).filter(v=>!clubCoach(v.team)).length;
    sec.innerHTML='<h2>Convites de clubes</h2><p>Os convites chegam quando um clube fica sem treinador e a tua reputação ('+Math.round(userCoach()?.rep??0)+'/100) chega para esse clube. Também te podes candidatar às vagas.</p>'+
      (offers.length?offers.map(o=>'<div class="fixture bar"><span>'+crestBadge(o.team,18)+' '+esc(club(o.team))+' · responde até '+shortDate(o.expires)+'</span></div>').join('')+'<p class="muted">Responde no '+(unemp()?'quadro «Sem clube»':'Gabinete (quadro «Interesse noutro clube»)')+'.</p>':'<p>Sem convites neste momento.</p>')+
      '<div class="actions"><button data-mk="coaches">Ver clubes à procura de treinador'+(vac?' ('+vac+')':'')+'</button></div>';
  }catch(e){console.error(e);}
})(renderView);

// ===== V4.08 · Visão do clube (uma página) =====
function vsBoardWord(v){return v>=85?'está encantada com':v>=72?'está muito satisfeita com':v>=60?'está satisfeita com':v>=50?'está razoavelmente satisfeita com':v>=40?'não está satisfeita com':v>=25?'está desiludida com':'está muito desiludida com';}
function vsFansWord(v,early){
  if(early)return 'Os adeptos estão à espera de ver o efeito do teu trabalho.';
  return v>=90?'Os adeptos estão rendidos ao teu trabalho.':v>=78?'Os adeptos estão encantados com o teu trabalho.':v>=66?'Os adeptos estão muito satisfeitos com o teu trabalho.':v>=55?'Os adeptos estão satisfeitos com o teu trabalho.':
    v>=45?'Os adeptos estão expectantes, mas ainda não convencidos.':v>=35?'Os adeptos não estão satisfeitos com o teu trabalho.':v>=22?'Os adeptos estão desiludidos com o teu trabalho.':'Os adeptos acham que é preciso um novo treinador.';
}
function vsOfficial(){try{return teamCalendar().filter(g=>isPlayed(g)&&!g.friendly);}catch{return [];}}
function vsRes(g){const me=state.team,gf=g.home===me?g.a:g.b,ga=g.home===me?g.b:g.a;const w=g.winner!=null?g.winner===me:gf>ga,l=g.winner!=null?g.winner!==me&&[g.home,g.away].includes(g.winner):gf<ga;return w?'V':l?'D':'E';}
function vsComps(){
  const out=[];
  try{
    const grp=state.groups[teamGroup()]??[],rows=[...grp].sort((a,b)=>clubStarValue(b)-clubStarValue(a)),r=rows.indexOf(state.team)+1,n=rows.length;
    const [exp,tgt]=r<=1?['Ganhar o campeonato',1]:r<=3?['Lutar pelo título',3]:r<=Math.ceil(n/2)?['Ficar na primeira metade da tabela',Math.ceil(n/2)]:['Garantir a manutenção',Math.max(1,n-2)];
    let place=null;try{const g=boardProgress(false);place=g.place;}catch{}
    out.push({label:leagues[teamGroup()],exp,status:place==null?'À espera do início':place+'.º lugar',fan:place==null?['y','À espera do início']:place<=tgt?['g','Satisfeitos com a posição']:place<=tgt+2?['y','Acham que a equipa devia estar melhor']:['r','Desiludidos com a posição']});
  }catch{}
  try{
    const calendar=teamCalendar(),leagueLabels=new Set(leagues);
    const labels=[...new Set(calendar.map(g=>g.label))].filter(l=>!leagueLabels.has(l)&&l!=='Jogo particular');
    const editions=allCupEditions();
    for(const label of labels){
      const cup=editions.find(c=>c.label===label),games=calendar.filter(g=>g.label===label);
      const entrants=Array.isArray(cup?.entrants)&&cup.entrants.length?cup.entrants:[...new Set(games.flatMap(g=>[g.home,g.away]))];
      const ranked=[...entrants].sort((a,b)=>squadStrength(b)-squadStrength(a));
      const rank=Math.max(0,ranked.indexOf(state.team)),share=rank/Math.max(1,ranked.length);
      let target=share<.13?6:share<.26?5:share<.51?4:3;
      if(entrants.length<=2)target=rank===0?6:5;else if(entrants.length<=4)target=Math.max(target,4);
      const champion=cup?.champion===state.team,reached=champion?6:Math.max(1,...games.map(g=>stageDepth(g.stage)));
      const pending=games.some(g=>!isPlayed(g)),last=[...games].reverse().find(isPlayed);
      const outd=(cup?.champion!=null&&!champion)||(!pending&&last&&clubs[last.winner]&&last.winner!==state.team&&(last.knockout||stageDepth(last.stage)>=2));
      const nextGame=games.find(g=>!isPlayed(g));
      const status=champion?'Vencedor':outd?'Eliminado'+(last?.stage?' · '+last.stage.replace(/ · .*/,''):''):nextGame?'Em prova'+(nextGame.stage?' · '+nextGame.stage.replace(/ · .*/,''):''):'À espera da próxima fase';
      const fan=champion?['g','Encantados com a conquista']:outd?(reached>=target?['y','Satisfeitos com a campanha']:['r','Desiludidos com a eliminação']):!games.some(isPlayed)?['y','À espera da estreia']:reached>=target?['g','Satisfeitos com a campanha']:['g','Confiantes'];
      out.push({label,exp:(stageGoalLabels[target]??'Fazer boa figura'),status,fan});
    }
  }catch(e){console.error(e);}
  return out;
}
function vsConcerns(){
  const c=[];
  try{const tb=trBudgetGet();if(trWageTotal()>tb.wage)c.push('A massa salarial passou o limite combinado e tem de ser controlada.');}catch{}
  try{if(trBal(state.team)<0)c.push('As contas estão no vermelho: não há dinheiro para contratar.');}catch{}
  const lg=vsOfficial().filter(g=>leagues.includes(g.label)).slice(-5);
  if(lg.length>=4&&lg.filter(g=>vsRes(g)==='D').length>=3)c.push('A equipa tem de ser mais regular no campeonato.');
  try{const g=boardProgress(false);if(state.round>=8&&g.youth!=null&&g.youth<10)c.push('Quer ver mais jovens da formação a jogar.');}catch{}
  const riv=vsRivals(),lastDerby=[...vsOfficial()].reverse().find(g=>riv.includes(g.home===state.team?g.away:g.home));
  if(lastDerby){const opp=lastDerby.home===state.team?lastDerby.away:lastDerby.home,r=vsRes(lastDerby);
    if(r==='D')c.push('Ficou desagradada com a derrota frente ao rival '+club(opp)+'.');else if(r==='V')c.push('Gostou da vitória frente ao rival '+club(opp)+'.');}
  return c;
}
function vsSec(title,sub,body,cls=''){return '<section class="fx-month vs-sec '+cls+'"><header><span>'+title+'</span><small>'+sub+'</small></header>'+body+'</section>';}
clubVisionPage=function(){
  const tint=crestTint(state.team).club,uc=userCoach(),sat=boardSatisfaction(),fm=fansState().mood;
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Visão do clube</span><h2>'+esc(club(state.team))+'</h2><p class="ck-sub">A tua situação no clube e o que pensam a direção, os adeptos e a imprensa</p></div></div></section>';
  let review='';try{if(state.round===seasonLength)review=seasonReview();}catch{}
  // situação do treinador
  const [tone,title,txt]=vsJob();
  let seasons=0;try{seasons=new Set((state.coach.appointments??[]).filter(a=>a.team===state.team).map(a=>a.year)).size;const first=(state.coach.appointments??[]).find(a=>a.team===state.team);if(first)seasons=state.year-first.year+1;}catch{}
  const loyal=seasons>=3&&sat>=70?' A direção está encantada com a tua lealdade ao clube ('+seasons+' épocas).':'';
  const job=vsSec('Situação do treinador',uc?esc(coachName(uc))+' · contrato até 30/06/'+((uc.contractEnd??state.year)+1)+' · reputação '+Math.round(uc.rep??0)+'/100':'',
    '<div class="vs-job-body"><span class="cr-ring vs-ring" style="--v:'+sat+'"><b>'+sat+'</b></span><div><b class="vs-job-t">'+title+'</b><p>'+txt+loyal+'</p></div></div>','vs-job vs-job-'+tone);
  // direção
  const areas=vsAreas().filter(([l])=>['Resultados','Formação','Finanças','Mercado'].includes(l));
  const conc=vsConcerns();
  let objectives='';try{objectives=boardPanel().replace(/^<section class="panel"><h2>Objetivos da direção<\/h2>/,'').replace(/<\/section>$/,'');}catch{}
  const board=vsSec('Direção','Confiança '+sat+'/100 · avaliação todas as segundas-feiras',
    '<div class="vs-verdict"><span class="cr-ring" style="--v:'+sat+'"><b>'+sat+'</b></span><div><p class="vs-say">A direção do '+esc(club(state.team))+' '+vsBoardWord(sat)+' o teu trabalho como treinador.</p>'+
      '<ul class="vs-conc">'+(conc.length?conc.map(t=>'<li>'+esc(t)+'</li>').join(''):'<li class="ok">Sem preocupações de momento.</li>')+'</ul></div></div>'+
    '<div class="vs-grid vs-grid4">'+areas.map(([l,v,t])=>'<div class="vs-area"><div class="vs-area-h"><b>'+l+'</b><span class="vs-'+vsTone(v)+'-t">'+Math.round(v)+'</span></div>'+vsBar(v,vsTone(v))+'<p>'+esc(t)+'</p></div>').join('')+'</div>'+
    '<div class="vs-obj">'+objectives+'</div>');
  // adeptos
  const early=vsOfficial().length===0&&(state.coach.appointments??[]).filter(x=>x.team===state.team).every(x=>x.year===state.year);
  const comps=vsComps();
  let idol=null;try{idol=state.players[idolOf()];}catch{}
  const riv=vsRivals();const der=vsOfficial().filter(g=>riv.includes(g.home===state.team?g.away:g.home)).map(vsRes);
  const fans=vsSec('Adeptos','Humor: '+esc(moodLabel(fm).toLowerCase())+' · '+fm+'/100',
    '<div class="vs-verdict"><span class="cr-ring" style="--v:'+fm+'"><b>'+fm+'</b></span><div><p class="vs-say">'+vsFansWord(fm,early)+'</p>'+
      '<p class="muted">'+esc(vsFansExpect())+'</p></div></div>'+
    (comps.length?'<div class="scroll"><table class="fx-table vs-comp"><thead><tr><th>Competição</th><th>Os adeptos esperam</th><th>Situação</th><th>Como estão</th></tr></thead><tbody>'+
      comps.map(c=>'<tr><td>'+esc(c.label)+'</td><td>'+esc(c.exp)+'</td><td>'+esc(c.status)+'</td><td><span class="vs-'+c.fan[0]+'-t">'+esc(c.fan[1])+'</span></td></tr>').join('')+'</tbody></table></div>':'')+
    '<div class="vs-fanrow"><div><small>Ídolo dos adeptos</small><b>'+(idol?playerLink(idol):'—')+'</b><p class="muted">Vendê-lo deixa os adeptos furiosos.</p></div>'+
      '<div><small>Rivais</small><b>'+(riv.length?riv.map(id=>crestBadge(id,18)+' '+esc(club(id))).join(' · '):'—')+'</b><p class="muted">'+(der.length?'Esta época: '+der.filter(x=>x==='V').length+'V '+der.filter(x=>x==='E').length+'E '+der.filter(x=>x==='D').length+'D frente aos rivais.':'Ainda sem jogos frente aos rivais esta época.')+'</p></div></div>');
  // próximo jogo e imprensa
  let next='';try{next=fanExpectation();}catch{}
  let pr=55;try{pr=pressTone();}catch{}
  const feed=(fansState().feed??[]).slice(-5).reverse();
  const press=vsSec('Imprensa','Tom: '+(pr>=60?'elogia':pr>=40?'morno':'crítico')+' · '+pr+'/100 · últimos 5 jogos',
    '<div class="vs-verdict"><span class="cr-ring" style="--v:'+pr+'"><b>'+pr+'</b></span><div><p class="vs-say">'+(pr>=60?'A imprensa elogia a equipa e o treinador.':pr>=40?'A imprensa está morna: espera mais da equipa.':'A imprensa critica a equipa e o treinador.')+'</p>'+
      '<p class="muted">Muda com os resultados e com as tuas respostas nas conferências de imprensa.</p></div></div>'+
    (feed.length?'<ul class="vs-feed">'+feed.map(f=>'<li><small>'+esc(f.outlet??'')+(f.label?' · '+esc(f.label):'')+'</small>'+esc(f.headline??'')+'</li>').join('')+'</ul>':'<p class="fx-empty">As manchetes aparecem depois do primeiro jogo oficial.</p>'));
  // reunião e histórico (do ecrã da direção)
  let bp='';try{bp=boardPage();}catch{}
  const meet=(bp.match(/<section class="panel ix-meet">[\s\S]*?<\/section>/)??[''])[0];
  const hist=(bp.match(/<section class="panel open-panel"><h2>Histórico da carreira<\/h2>[\s\S]*?<\/section>/)??[''])[0];
  // números
  let tb=null;try{tb=trBudgetGet();}catch{}
  const tile=(v,l)=>'<div class="fx-tile"><b>'+v+'</b><small>'+l+'</small></div>';
  const nums=vsSec('O clube em números','Orçamentos da época',
    '<div class="fx-tiles vs-tiles">'+tile(tb?cash(Math.max(0,tb.transfer+tb.earned-tb.spent)):'—','Verba para transferências')+
    tile(tb?trWageTotal().toLocaleString('pt-PT')+' / '+tb.wage.toLocaleString('pt-PT')+' €':'—','Salários por mês / limite')+
    tile(cash(trBal(state.team)),'Saldo do clube')+tile(tb?tb.pct+'%':'—','Das vendas reinvestido')+'</div>');
  return '<div class="fx-page vs-page">'+hero+review+job+board+fans+next+press+meet+nums+hist+'</div>';
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.08 · Visão do clube ===== */
.vs-sec{margin-bottom:14px}
.vs-verdict{display:flex;align-items:flex-start;gap:16px;padding:14px 18px}
.vs-verdict .cr-ring{flex:none}
.vs-say{font-size:1.05rem;font-weight:700;margin:2px 0 6px}
.vs-conc{margin:0;padding-left:18px;color:var(--muted);font-size:.88rem}
.vs-conc li{margin:2px 0}.vs-conc li.ok{color:#7be0a0;list-style:none;margin-left:-18px}
.vs-grid4{grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
.vs-obj{padding:0 16px 12px}
.vs-obj .obj-title{margin:10px 0 6px}
.vs-comp td,.vs-comp th{text-align:left}
.vs-fanrow{display:grid;grid-template-columns:1fr 2fr;gap:12px;padding:12px 16px}
.vs-fanrow>div{background:#ffffff08;border:1px solid #ffffff14;border-radius:12px;padding:10px 12px}
.vs-fanrow small{color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-size:.7rem;display:block}
.vs-fanrow b{display:block;margin:4px 0}.vs-fanrow p{margin:0;font-size:.84rem}
.vs-feed{list-style:none;margin:0;padding:0 18px 14px}
.vs-feed li{padding:8px 0;border-top:1px solid #ffffff10}
.vs-feed small{display:block;color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.06em}
.vs-page .ix-meet,.vs-page .open-panel{margin-bottom:14px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
