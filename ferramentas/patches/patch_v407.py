"""V4.07 · Guarda-redes com prémio por jogo sem sofrer golos + Visão do clube refeita (modelo CM4):
- negociações (compra e renovação): guarda-redes têm «Prémio por jogo sem sofrer golos» em vez de «Prémio por golo»;
- os prémios passam a ser pagos: golos oficiais (jogadores de campo) e jogos oficiais sem sofrer em que o GR jogou;
- Visão do clube ganha o separador «Situação» (abre por defeito), inspirado no ecrã de confiança do CM4:
  situação do teu lugar (seguro / sob observação / sob pressão / voto de confiança / último aviso), contrato e reputação;
  confiança do clube por áreas (resultados, formação, finanças, mercado, adeptos, imprensa) com barras e frases;
  o que esperam de ti (direção, adeptos, imprensa); números do clube (verba, salários, assistência, ídolo, rivais)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

GB = "(p.role==='GR'?'Prémio por jogo sem sofrer golos':'Prémio por golo')"
once("'<label>Prémio por golo'+sel('tnGb'", "'<label>'+" + GB + "+sel('tnGb'", "tngb")
once("'<label>Prémio por golo'+sel('rnGb'", "'<label>'+" + GB + "+sel('rnGb'", "rngb")
once("let visionView='direcao';", "let visionView='geral';", "vv")
once("""const sw='<div class="fx-switch vs-switch"><button data-vision="direcao"'""",
     """const sw='<div class="fx-switch vs-switch"><button data-vision="geral"'+(visionView==='geral'?' class="on" aria-pressed="true"':'')+'>Situação</button><button data-vision="direcao"'""", "sw")
once("""'<p class="ck-sub">'+(visionView==='direcao'?'O que a direção espera de ti esta época':'Como os adeptos e a imprensa veem a equipa')+'</p></div></div>'+sw+'</section>'+
    (visionView==='direcao'?boardPage():pressPage())+'</div>';""",
     """'<p class="ck-sub">'+(visionView==='geral'?'A tua situação no clube e a confiança de cada parte':visionView==='direcao'?'O que a direção espera de ti esta época':'Como os adeptos e a imprensa veem a equipa')+'</p></div></div>'+sw+'</section>'+
    (visionView==='geral'?vsGeneral():visionView==='direcao'?boardPage():pressPage())+'</div>';""", "body")

JS = r"""
// ===== V4.07 · Prémios de jogo pagos =====
function bonusDay(){
  if(!state?.players||unemp?.())return;
  let goals=0,amount=0;const who=[];
  for(const p of squad()){
    if(p.retired||!p.goalBonus||p.role==='GR')continue;
    if(p.gbSeen==null||p.goals<p.gbSeen){p.gbSeen=p.goals??0;continue;}
    const d=(p.goals??0)-p.gbSeen;if(d>0){goals+=d;amount+=d*p.goalBonus;who.push(p.name+' ('+d+')');}
    p.gbSeen=p.goals??0;
  }
  if(amount>0){postFinance(state,owningClub(state.team),'playerDeal',-amount,'Prémios por golo · '+who.join(', '));}
}
moodDay=(prev=>function(day){try{bonusDay();}catch(e){console.error(e);}prev(day);})(moodDay);
finishLive=(prev=>function(){
  const live=state?.match;
  const info=live&&!live.friendly?{home:live.home,away:live.away,apps:[...(live.appearances??[])]}:null;
  const r=prev();
  try{
    const s=state.matchSummary;
    if(info&&s&&!s.friendly&&[s.home,s.away].includes(state.team)){
      const ga=s.home===state.team?s.b:s.a;
      if(ga===0){
        let amount=0;const who=[];
        for(const id of info.apps){const p=state.players[id];if(p&&p.team===state.team&&p.role==='GR'&&p.goalBonus){amount+=p.goalBonus;who.push(p.name);}}
        if(amount)postFinance(state,owningClub(state.team),'playerDeal',-amount,'Prémio por jogo sem sofrer golos · '+who.join(', '));
      }
    }
  }catch(e){console.error(e);}
  return r;
})(finishLive);

// ===== V4.07 · Visão do clube › Situação =====
function vsBar(v,tone){return '<div class="vs-bar"><span class="vs-'+tone+'" style="width:'+Math.max(4,Math.min(100,v))+'%"></span></div>';}
function vsTone(v){return v>=60?'g':v>=40?'y':'r';}
function vsAreas(){
  const out=[];const b=state.board;let g={place:null,league:false,youth:null};try{g=boardProgress(false);}catch{}
  // resultados
  let res=60,resT='A época ainda não começou: a direção espera para ver.';
  if(g.place!=null){const gap=g.place-(b.target??1);res=Math.max(5,Math.min(95,70-gap*10));
    resT=g.place+'.º lugar · objetivo: '+(b.goal==='title'?'título':b.goal==='survival'?'manutenção':'top '+b.target)+'. '+(gap<=0?'A direção está agradada com a posição.':gap<=2?'Um pouco abaixo do que se esperava.':'Muito abaixo do objetivo: a paciência está a acabar.');}
  out.push(['Resultados',res,resT]);
  // formação
  let yo=60,yoT='Ainda sem minutos contados para os jovens.';
  if(g.youth!=null){yo=Math.max(5,Math.min(95,40+g.youth*3));yoT=g.youth+'% dos minutos para jogadores até 21 anos (objetivo: 10%). '+(g.youth>=10?'A direção aprecia a aposta nos jovens.':'A direção quer ver mais jovens a jogar.');}
  let fac='';try{fac=' Instalações de formação: '+facilityWord(youthFacility(state.team)).toLowerCase()+'.';}catch{}
  out.push(['Formação',yo,yoT+fac]);
  // finanças
  let bal=0,wages=1;try{bal=trBal(state.team);wages=Math.max(1,trWageTotal());}catch{}
  const months=bal/wages;
  const fin=bal<0?10:months>=12?90:months>=6?75:months>=3?60:months>=2?45:25;
  out.push(['Finanças',fin,bal<0?'As contas estão no vermelho: a direção está alarmada e não deixa contratar.':months>=12?'A direção está encantada com a situação financeira do clube.':months>=6?'A direção está contente com as contas do clube.':months>=3?'A direção está satisfeita com as contas, mas atenta.':'A direção está preocupada: o saldo cobre poucos meses de salários.']);
  // mercado
  let mk=60,mkT='Ainda sem movimentos no mercado esta época.';
  try{const tb=trBudgetGet(),left=tb.transfer+tb.earned-tb.spent,ws=trWageTotal();
    mk=Math.max(10,Math.min(90,60+(left<0?-30:0)+(ws>tb.wage?-20:0)+(tb.earned>tb.spent?10:0)));
    mkT=(left<0?'Gastaste mais do que a verba de transferências. ':'Ainda tens '+cash(Math.max(0,left))+' para transferências. ')+(ws>tb.wage?'A massa salarial passou o limite combinado.':'Os salários estão dentro do limite ('+ws.toLocaleString('pt-PT')+' / '+tb.wage.toLocaleString('pt-PT')+' €/mês).');}catch{}
  out.push(['Mercado',mk,mkT]);
  // adeptos
  const fm=fansState().mood;
  out.push(['Adeptos',fm,'Os adeptos estão '+moodLabel(fm).toLowerCase()+'.'+(fm<40?' Mais derrotas podem trazer protestos.':fm>=80?' O pavilhão está em festa.':'')]);
  // imprensa
  let pr=55;try{pr=pressTone();}catch{}
  out.push(['Imprensa',pr,pr>=60?'A imprensa elogia a equipa.':pr>=40?'A imprensa está morna: espera mais.':'A imprensa critica a equipa e o treinador.']);
  return out;
}
function vsJob(){
  const sat=boardSatisfaction();let L={stage:0};try{L=bdLadder();}catch{}
  if(L.stage===1)return ['r','Voto de confiança','A direção exige pelo menos 2 vitórias nos próximos 4 jogos oficiais.'];
  if(L.stage>=2)return ['r','Último aviso','Mais um mau resultado e és despedido.'];
  if(sat>=60)return ['g','Lugar seguro','A direção confia no teu trabalho.'];
  if(sat>=40)return ['y','Sob observação','A direção quer ver melhores resultados.'];
  return ['r','Sob pressão','A direção está preocupada com o rumo da equipa.'];
}
function vsFansExpect(){
  const st=clubStarValue(state.team);let pos='';
  try{const rows=[...state.groups[teamGroup()]].sort((a,b)=>clubStarValue(b)-clubStarValue(a));const r=rows.indexOf(state.team)+1,n=rows.length;
    pos=r<=1?'Os adeptos esperam o título.':r<=3?'Os adeptos esperam lutar pelos primeiros lugares.':r<=Math.ceil(n/2)?'Os adeptos esperam uma época tranquila na primeira metade da tabela.':'Os adeptos só pedem a manutenção sem sofrimento.';}catch{}
  return pos||(st>=4?'Os adeptos esperam títulos.':'Os adeptos esperam uma época digna.');
}
function vsRivals(){
  try{const me=state.team,grp=state.groups[teamGroup()]??[];
    const same=clubs.filter(c=>c.id!==me&&!parentOf.has(c.id)&&c.country===clubs[me].country&&c.city&&c.city===clubs[me].city).map(c=>c.id);
    const top=grp.filter(id=>id!==me&&!parentOf.has(id)).sort((a,b)=>Math.abs(clubStarValue(a)-clubStarValue(me))-Math.abs(clubStarValue(b)-clubStarValue(me))||clubStarValue(b)-clubStarValue(a)).slice(0,3);
    return [...new Set([...same,...top])].slice(0,3);}catch{return [];}
}
function vsGeneral(){
  const uc=userCoach(),sat=boardSatisfaction(),[tone,title,txt]=vsJob();
  const tile=(v,l)=>'<div class="fx-tile"><b>'+v+'</b><small>'+l+'</small></div>';
  const job='<section class="fx-month vs-job vs-job-'+tone+'"><header><span>Situação do treinador</span><small>Confiança da direção: '+sat+'/100</small></header><div class="vs-job-body">'+
    '<span class="cr-ring vs-ring" style="--v:'+sat+'"><b>'+sat+'</b></span><div><b class="vs-job-t">'+title+'</b><p>'+txt+'</p>'+
    '<small class="muted">'+(uc?esc(coachName(uc))+' · contrato até 30/06/'+((uc.contractEnd??state.year)+1)+' · reputação '+Math.round(uc.rep??0)+'/100':'')+'</small></div></div></section>';
  const areas='<section class="fx-month vs-areas"><header><span>Confiança do clube</span><small>Como cada área vê o teu trabalho</small></header><div class="vs-grid">'+
    vsAreas().map(([l,v,t])=>'<div class="vs-area"><div class="vs-area-h"><b>'+l+'</b><span class="vs-'+vsTone(v)+'-t">'+Math.round(v)+'</span></div>'+vsBar(v,vsTone(v))+'<p>'+esc(t)+'</p></div>').join('')+'</div></section>';
  let objective='';try{const b=state.board;objective=b.goal==='title'?'Conquistar o título da liga.':b.goal==='survival'?'Garantir a manutenção.':'Terminar no top '+b.target+' da liga.';}catch{}
  let press=55;try{press=pressTone();}catch{}
  const expect='<section class="fx-month"><header><span>O que esperam de ti</span></header><div class="vs-exp">'+
    '<div><small>Direção</small><b>'+esc(objective)+'</b><p>Avaliação todas as segundas-feiras; resumo mensal nas notícias.</p></div>'+
    '<div><small>Adeptos</small><b>'+esc(vsFansExpect())+'</b><p>Humor atual: '+esc(moodLabel(fansState().mood).toLowerCase())+'.</p></div>'+
    '<div><small>Imprensa</small><b>'+(press>=60?'Elogia a equipa':press>=40?'Espera mais da equipa':'Critica a equipa')+'</b><p>Muda com os resultados e com as tuas respostas nas conferências.</p></div></div></section>';
  let tb=null;try{tb=trBudgetGet();}catch{}
  let idol=null;try{idol=state.players[idolOf()];}catch{}
  const riv=vsRivals();
  const nums='<section class="fx-month"><header><span>O clube em números</span></header><div class="fx-tiles vs-tiles">'+
    tile(tb?cash(Math.max(0,tb.transfer+tb.earned-tb.spent)):'—','Verba para transferências')+
    tile(tb?trWageTotal().toLocaleString('pt-PT')+' / '+tb.wage.toLocaleString('pt-PT')+' €':'—','Salários por mês / limite')+
    tile(cash(trBal(state.team)),'Saldo do clube')+
    tile(idol?playerLink(idol):'—','Ídolo dos adeptos')+'</div>'+
    (riv.length?'<p class="vs-riv"><small>Rivais</small> '+riv.map(id=>crestBadge(id,18)+' '+esc(club(id))).join(' · ')+' <span class="muted">— a direção não gosta de vender jogadores a rivais</span></p>':'')+'</section>';
  return job+areas+expect+nums;
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.07 · Visão do clube › Situação ===== */
.vs-job-body{display:flex;align-items:center;gap:18px;padding:14px 18px}
.vs-ring{--size:74px;width:74px;height:74px}
.vs-job-t{font-size:1.5rem;display:block;margin-bottom:4px}
.vs-job-g .vs-job-t{color:#7be0a0}.vs-job-y .vs-job-t{color:#ffd56e}.vs-job-r .vs-job-t{color:#ff8f8f}
.vs-job p{margin:0 0 4px}
.vs-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;padding:12px 16px}
.vs-area{background:#ffffff08;border:1px solid #ffffff14;border-radius:12px;padding:10px 12px}
.vs-area-h{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px}
.vs-area p{margin:8px 0 0;color:var(--muted);font-size:.86rem}
.vs-bar{height:8px;border-radius:6px;background:#ffffff14;overflow:hidden}
.vs-bar span{display:block;height:100%;border-radius:6px}
.vs-g{background:#7be0a0}.vs-y{background:#ffd56e}.vs-r{background:#ff8f8f}
.vs-g-t{color:#7be0a0;font-weight:800}.vs-y-t{color:#ffd56e;font-weight:800}.vs-r-t{color:#ff8f8f;font-weight:800}
.vs-exp{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;padding:12px 16px}
.vs-exp div{background:#ffffff08;border:1px solid #ffffff14;border-radius:12px;padding:10px 12px}
.vs-exp small{color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-size:.7rem}
.vs-exp b{display:block;margin:4px 0}.vs-exp p{margin:0;color:var(--muted);font-size:.84rem}
.vs-tiles{padding:12px 16px}
.vs-riv{padding:0 16px 14px;margin:0}.vs-riv small{color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-size:.7rem;margin-right:6px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
