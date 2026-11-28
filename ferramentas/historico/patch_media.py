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

CSS = """
/* ===== V3.3 · Comentador, imprensa e adeptos ===== */
.commentator{background:var(--club-soft);border-color:color-mix(in srgb,var(--club) 25%,var(--line))}
.commentator h2,.media-panel h3{font-size:.8rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:0 0 .4rem}
.commentator p{margin:0;font-size:1.08rem;line-height:1.55;max-width:70ch}
.media-grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:16px;margin:16px 0}
.media-grid>.panel{margin:0}
.media-verdict{margin:0 0 1rem;font-size:1.02rem;line-height:1.55;max-width:70ch}
.press-outlet{font-size:.85rem;color:var(--muted)}
.press-headline{font-size:clamp(1.2rem,2vw,1.5rem);font-weight:800;line-height:1.2;letter-spacing:-.01em;margin:.2rem 0 .5rem;text-wrap:balance}
.press-lead{margin:0;color:var(--ink);max-width:65ch}
.fan-comments{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.fan-comments li{display:grid;gap:2px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--bg)}
.fan-comments strong{font-size:.85rem;color:var(--club-text)}
.press-question{font-weight:700;margin:0 0 .7rem}
.press-answers{display:flex;flex-wrap:wrap;gap:8px}
.press-result{margin:.2rem 0 0;padding:10px 12px;border-radius:10px;background:var(--bg);border:1px solid var(--line)}
.fan-mood{display:grid;gap:6px;margin:.2rem 0 1rem}
.fan-mood-row{display:flex;justify-content:space-between;gap:12px;font-variant-numeric:tabular-nums}
.fan-mood-bar{height:8px;border-radius:99px;background:var(--line);overflow:hidden}
.fan-mood-bar span{display:block;height:100%;border-radius:99px;background:var(--club)}
.press-feed{display:grid;gap:8px}
.press-feed div{display:grid;gap:1px;padding-top:8px;border-top:1px solid var(--line)}
@media(max-width:900px){.media-grid{grid-template-columns:minmax(0,1fr)}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

JS = r"""
// ===== V3.3 · Comentador, imprensa e adeptos =====
// Os textos são escolhidos a partir do estado do jogo; a mesma situação dá sempre o mesmo texto.
function textSeed(...parts){
  let hash=2166136261;
  for(const char of parts.join('|')){hash^=char.codePointAt(0);hash=Math.imul(hash,16777619);}
  return hash>>>0;
}
function pickLine(lines,...seed){return lines[textSeed(...seed)%lines.length];}
function plainName(name){return String(name??'').replace(/[“”"«»]/g,'');}
function squadStrength(team){
  const ratings=squad(team).filter(p=>!p.retired).map(p=>p.rating).sort((a,b)=>b-a).slice(0,8);
  return ratings.length?ratings.reduce((sum,v)=>sum+v,0)/ratings.length:0;
}
function rivalOf(game,team){return team===game.home?game.away:game.home;}
function sideScore(game,team){return team===game.home?game.a:game.b;}
function goalsBy(game,team){return game.events.filter(e=>e.type==='goal'&&e.team===team);}
function savesBy(game,team){
  const rival=rivalOf(game,team);
  return game.events.filter(e=>e.team===rival&&(e.type==='chance'||e.type==='direct'&&!e.scored&&e.keeper));
}
function topScorer(game,team){
  const tally=new Map();
  for(const e of goalsBy(game,team))tally.set(e.name,(tally.get(e.name)??0)+1);
  return [...tally].sort((a,b)=>b[1]-a[1])[0]??null;
}

// ---------- Comentador ao vivo ----------
function commentatorBox(live){
  const text=commentatorLine(live);
  return text?'<section class="panel commentator" aria-live="polite"><h2>Comentador</h2><p>'+text+'</p></section>':'';
}
function commentatorLine(live){
  const H=esc(club(live.home)),A=esc(club(live.away));
  const minute=live.minute;
  let seed=[live.label,live.round,live.home,minute];
  const diff=live.a-live.b,leader=diff>0?H:A,trailer=diff>0?A:H,remaining=matchLength-minute;
  if(minute===0&&!live.events.length){
    const gap=squadStrength(live.home)-squadStrength(live.away),favourite=Math.abs(gap)<2?null:gap>0?H:A;
    return favourite?pickLine([
      'Bem-vindos a '+H+' contra '+A+'. No papel, '+favourite+' parte em vantagem, mas no hóquei em patins o papel vale pouco quando a bola começa a correr.',
      'Tudo pronto para começar. '+favourite+' tem o plantel mais forte. Resta saber se o mostra na pista.',
      'Ambiente a aquecer no pavilhão. '+favourite+' é favorito, e quem é favorito tem sempre mais a perder.'
    ],...seed):pickLine([
      'Equipas muito parecidas, pelo menos nos números. Hoje pode decidir-se nos pormenores: uma bola parada, uma grande defesa.',
      H+' e '+A+' chegam com argumentos semelhantes. Espero um jogo de paciência e muita intensidade.',
      'Não há favorito claro. Quem errar menos nos primeiros minutos vai ganhar confiança.'
    ],...seed);
  }
  if(atHalfTime(live)){
    const shots=team=>live.events.filter(e=>e.team===team&&['goal','chance','miss','direct'].includes(e.type)&&!(e.type==='goal'&&e.direct)).length;
    const sh=shots(live.home),sa=shots(live.away),busier=sh>sa+3?H:sa>sh+3?A:null;
    if(diff===0)return pickLine([
      'Intervalo com tudo empatado. '+(busier?busier+' rematou bastante mais e merecia outra coisa.':'Primeira parte muito equilibrada, decidida a meio-campo.')+' Os treinadores têm vinte e cinco minutos para mexer no jogo.',
      'Empate ao intervalo. '+(busier?busier+' tem sido mais perigoso, mas falta pontaria.':'Poucas ocasiões claras de parte a parte.')
    ],...seed);
    return pickLine([
      'Intervalo. '+leader+' vai à frente'+(Math.abs(diff)>=3?' com uma vantagem confortável':'')+'. '+(busier===trailer?'Curioso: '+trailer+' até rematou mais. Falta eficácia.':trailer+' precisa de uma segunda parte muito diferente.'),
      leader+' chega ao intervalo em vantagem. '+(Math.abs(diff)===1?'Mas um golo de diferença no hóquei é quase nada.':'A tarefa de '+trailer+' complica-se.')
    ],...seed);
  }
  const last=live.events.at(-1);
  const recentGoal=[...live.events].reverse().find(e=>e.type==='goal'&&e.minute>=minute-1);
  if(recentGoal){
    seed=[live.label,live.round,live.home,recentGoal.minute,recentGoal.a,recentGoal.b];
    const scorer='<strong>'+reportName(recentGoal.name)+'</strong>',team=esc(club(recentGoal.team));
    const ahead=recentGoal.team===live.home?recentGoal.a-recentGoal.b:recentGoal.b-recentGoal.a;
    const tally=goalsBy(live,recentGoal.team).filter(e=>e.name===recentGoal.name).length;
    if(tally===3)return pickLine(['Hat-trick! '+scorer+' está imparável e já leva três golos nesta partida.','Três golos para '+scorer+'! Uma noite para guardar na memória.'],...seed);
    if(tally===2&&ahead!==0)return pickLine(['Bis de '+scorer+'! Está com o pé quente esta noite.','Segundo golo de '+scorer+' no jogo. Quando está assim, é difícil de travar.'],...seed);
    if(ahead===0)return pickLine(['Tudo empatado outra vez! '+team+' não desiste e o jogo volta à estaca zero.','Golo do empate! '+scorer+' devolve a esperança a '+team+'.'],...seed);
    if(ahead===1&&recentGoal.a+recentGoal.b===1)return pickLine(['Abre-se o marcador! O primeiro golo muda sempre a forma como as equipas jogam.',team+' adianta-se. Agora o adversário vai ter de arriscar mais.'],...seed);
    if(ahead===1)return pickLine([team+' volta para a frente! Que reação.','Nova vantagem para '+team+'. Este jogo não dá descanso a ninguém.'],...seed);
    if(ahead>=3)return pickLine([team+' dilata a vantagem. Começa a ser difícil imaginar uma reviravolta.','Mais um! '+team+' está a transformar isto numa exibição de gala.'],...seed);
    if(ahead===2)return pickLine(['Dois golos de diferença. No hóquei não é decisivo, mas dá muito conforto a '+team+'.',team+' ganha margem. O adversário precisa de reagir depressa.'],...seed);
    return pickLine([team+' reduz a diferença! Ainda há jogo.','Golo de '+team+'. Será o início da reviravolta?'],...seed);
  }
  if(last?.type==='foul'){
    const side=last.team===live.home?'a':'b',count=live.fouls[side];
    if(isDirectFoul(count+1))return pickLine([
      'Atenção: '+esc(club(last.team))+' está a uma falta do livre direto. Os defesas têm de medir bem cada entrada.',
      'Mais uma falta e há livre direto contra '+esc(club(last.team))+'. No banco já se pede calma.'
    ],...seed);
  }
  if(remaining>0&&remaining<=5){
    if(diff===0)return pickLine(['Últimos minutos e tudo empatado. Quem arriscar primeiro pode ganhar, ou perder tudo.','Reta final com o marcador igualado. Os nervos estão à flor da pele no pavilhão.'],...seed);
    if(Math.abs(diff)===1)return pickLine(['Só um golo separa as equipas e o relógio corre contra '+trailer+'.',leader+' defende a vantagem mínima. Cada bola dividida vale ouro.'],...seed);
    return pickLine(['O jogo parece decidido. '+leader+' só tem de gerir os últimos minutos.','Vantagem confortável para '+leader+'. Agora é deixar o tempo correr.'],...seed);
  }
  const {home,hasShots}=recentMatchControl(live);
  if(hasShots&&(home>=70||home<=30)){
    const top=home>=70?H:A,under=home>=70?A:H;
    return pickLine([top+' está a carregar. '+under+' mal consegue sair do seu meio-campo.','Domínio claro de '+top+' nos últimos minutos. O guarda-redes de '+under+' vai ter muito trabalho.'],...seed);
  }
  const busyKeeper=[live.home,live.away].find(team=>savesBy(live,team).length>=5);
  if(busyKeeper!==undefined)return pickLine([
    'Grande noite do guarda-redes de '+esc(club(busyKeeper))+'. Já soma '+savesBy(live,busyKeeper).length+' defesas.',
    'Sem o guarda-redes, '+esc(club(busyKeeper))+' estaria a perder por mais. Que exibição entre os postes.'
  ],...seed);
  if(diff===0)return pickLine(['Jogo equilibrado. Nenhuma das equipas quer cometer o primeiro erro.','Muita luta a meio-campo e poucas ocasiões claras. Falta aqui um rasgo individual.','Bola de um lado para o outro, mas sem pontaria. O primeiro golo vai valer muito.'],...seed);
  return pickLine([leader+' controla o resultado, mas '+trailer+' continua a tentar.','O marcador sorri a '+leader+'. Vamos ver que ajustes faz '+trailer+'.'],...seed);
}

// ---------- Resultado visto pela imprensa e pelos adeptos ----------
const pressOutlets=['Diário do Rinque','Stique Desportivo','Bola Rolante','Pista Azul','Jornal do Patim'];
const fanHandles=['@adepto_desde_1987','@bancada_central','@claque_do_norte','@stique_de_ouro','@avo_do_hoquei','@patins_e_paixao','@sócio_n_1442','@rinque_em_chamas','@guarda_redes_frustrado','@balneario_aberto'];
function matchOutcome(game){
  const us=state.team,them=rivalOf(game,us),ours=sideScore(game,us),theirs=sideScore(game,them);
  const decided=game.winner!=null&&Boolean(clubs[game.winner]);
  const won=decided?game.winner===us:ours>theirs,lost=decided?game.winner!==us:ours<theirs;
  const gap=squadStrength(us)-squadStrength(them),margin=ours-theirs;
  let trailed=0;
  for(const e of goalsBy(game,us).concat(goalsBy(game,them)).sort((a,b)=>a.minute-b.minute||(a.a+a.b)-(b.a+b.b))){
    const diff=us===game.home?e.a-e.b:e.b-e.a;
    trailed=Math.min(trailed,diff);
  }
  const kind=won?(margin>=4?'thrashing':gap<-2?'upset':trailed<=-2?'comeback':'win'):
    lost?(margin<=-4?'collapse':gap>2?'shock':'defeat'):(gap>2?'drawFavourite':gap<-2?'drawUnderdog':'draw');
  return {us,them,ours,theirs,won,lost,margin,gap,kind,scorer:topScorer(game,us)};
}
function pressStory(game,o){
  const U=club(o.us),T=club(o.them),score=o.ours+'–'+o.theirs,seed=[game.label,game.round,o.us,o.them,score];
  const star=o.scorer?plainName(o.scorer[0]):null;
  const headlines={
    thrashing:['Chapa '+score+'! '+U+' arrasa '+T,U+' passeia frente a '+T+' ('+score+')','Noite de festa: '+U+' goleia '+T],
    upset:['Surpresa! '+U+' derruba '+T,U+' faz tremer o favorito e vence '+T,'Ninguém apostava: '+U+' ganha a '+T],
    comeback:['Reviravolta! '+U+' dá a volta a '+T,U+' perdia, mas não desistiu: '+score+' a '+T],
    win:[U+' vence '+T+' por '+score,'Vitória para '+U+' diante de '+T,U+' cumpre frente a '+T],
    drawFavourite:[U+' tropeça e não passa do empate com '+T,'Empate amargo para '+U+' frente a '+T],
    drawUnderdog:[U+' arranca empate valioso a '+T,'Ponto de ouro para '+U+' frente a '+T],
    draw:['Tudo igual entre '+U+' e '+T+' ('+score+')','Empate justo entre '+U+' e '+T],
    defeat:[U+' perde com '+T+' ('+score+')',T+' leva a melhor sobre '+U,'Noite difícil para '+U+' frente a '+T],
    shock:['Escândalo no rinque: '+U+' cai frente a '+T,U+' surpreendido por '+T+' ('+score+')'],
    collapse:['Pesadelo! '+U+' afunda-se perante '+T,T+' humilha '+U+' com um '+score]
  }[o.kind];
  const leads={
    thrashing:'Exibição de sentido único. '+(star?star+' liderou o ataque e ':'')+U+' nunca deixou '+T+' entrar no jogo.',
    upset:'Poucos acreditavam, mas '+U+' foi mais organizado e aproveitou as oportunidades.'+(star?' '+star+' foi decisivo.':''),
    comeback:U+' esteve a perder por dois golos, mas reagiu com carácter e acabou por virar o resultado.',
    win:'Vitória '+(o.margin===1?'sofrida':'segura')+'.'+(star?' '+star+' voltou a aparecer na hora certa.':' A equipa mostrou-se sólida do princípio ao fim.'),
    drawFavourite:'Com o plantel que tem, '+U+' esperava mais. Faltou eficácia frente a um adversário muito fechado.',
    drawUnderdog:'Frente a um adversário mais forte no papel, '+U+' soube sofrer e leva um resultado positivo.',
    draw:'Jogo equilibrado, com poucas ocasiões e muita luta. O empate acaba por refletir o que se viu.',
    defeat:'Faltou acerto na finalização e '+T+' soube aproveitar os erros. Há trabalho a fazer.',
    shock:U+' entrou como favorito, mas mostrou pouca inspiração. Os adeptos saíram do pavilhão desiludidos.',
    collapse:'Uma das piores noites da temporada. A defesa nunca encontrou resposta e o resultado fala por si.'
  }[o.kind];
  return {outlet:pickLine(pressOutlets,...seed),headline:pickLine(headlines,...seed,'h'),lead:leads};
}
function fanComments(game,o){
  const U=club(o.us),seed=[game.label,game.round,o.us,o.ours,o.theirs];
  const star=o.scorer?plainName(o.scorer[0]):null;
  const happy=['Que noite! Valeu cada cêntimo do bilhete.','Esta equipa joga com alma. Assim dá gosto!',(star?star+' é o melhor do campeonato, não me digam que não!':'Toda a equipa esteve impecável.'),'O treinador acertou em cheio na tática.','Já estou a contar os dias para o próximo jogo.'];
  const calm=['Nem bom, nem mau. Há que continuar a trabalhar.','Faltou um bocadinho de ousadia lá à frente.','Um ponto é um ponto. Siga.','O meio-campo precisa de mais ideias.','Gostei da entrega, mas falta qualidade no último passe.'];
  const upset=['Assim não vamos a lado nenhum.','Mudanças precisam-se! O cinco inicial não está a resultar.','Paguei bilhete para isto? Exijo mais!','A defesa hoje parecia de manteiga.','Treinador, acorda! Esta não é a equipa que eu conheço.'];
  const lines=o.won?happy:o.lost?upset:calm;
  const handles=[...fanHandles].sort((a,b)=>textSeed(a,...seed)-textSeed(b,...seed)).slice(0,3);
  const picked=[...lines].sort((a,b)=>textSeed(a,...seed,'f')-textSeed(b,...seed,'f')).slice(0,3);
  return handles.map((handle,i)=>({handle,text:picked[i]}));
}
function commentatorVerdict(game,o){
  const U=esc(club(o.us)),T=esc(club(o.them));
  const keeperSaves=savesBy(game,o.us).length,theirSaves=savesBy(game,o.them).length;
  const star=o.scorer&&o.scorer[1]>=2?'<strong>'+reportName(o.scorer[0])+'</strong> marcou '+o.scorer[1]+' golos e foi a figura do jogo. ':'';
  const keeper=keeperSaves>=6?'O guarda-redes de '+U+' fez '+keeperSaves+' defesas e segurou a equipa nos piores momentos. ':
    theirSaves>=6?'O guarda-redes de '+T+' fez '+theirSaves+' defesas e complicou muito a vida a '+U+'. ':'';
  const opening={thrashing:'Exibição de luxo de '+U+'. ',upset:'Que resultado de '+U+'! ',comeback:'Que reviravolta! ',win:'Vitória de '+U+'. ',
    drawFavourite:'Empate que sabe a pouco a '+U+'. ',drawUnderdog:'Empate com sabor a vitória para '+U+'. ',draw:'Empate entre '+U+' e '+T+'. ',
    defeat:'Derrota de '+U+'. ',shock:'Noite para esquecer de '+U+'. ',collapse:'Derrota pesada de '+U+'. '}[o.kind];
  return opening+star+keeper+(o.lost?'Agora é preciso levantar a cabeça e preparar o próximo jogo.':o.won?'Resultado para dar confiança ao grupo.':'Ficam lições para os dois lados.');
}
const pressAnswers=[
  {id:'praise',label:'Elogiar a equipa',quote:'Estou orgulhoso dos meus jogadores. Deram tudo o que tinham.',confidence:3,fansWin:2,fansLoss:-2},
  {id:'responsibility',label:'Assumir a responsabilidade',quote:'Quando as coisas correm mal, a responsabilidade é minha. Os jogadores têm a minha confiança.',confidence:2,fansWin:1,fansLoss:1},
  {id:'demand',label:'Exigir mais aos jogadores',quote:'Isto não chega. Quero ver mais intensidade e mais concentração.',confidence:-3,fansWin:-1,fansLoss:3}
];
function pressQuestion(o){
  return {thrashing:'Foi a melhor exibição da época?',upset:'Esperava vencer um adversário tão forte?',comeback:'O que disse aos jogadores quando estavam a perder?',
    win:'Está satisfeito com a vitória?',drawFavourite:'O empate é um mau resultado para uma equipa com este plantel?',drawUnderdog:'Este empate sabe a vitória?',
    draw:'Que balanço faz deste empate?',defeat:'O que falhou hoje?',shock:'Como explica esta derrota frente a um adversário teoricamente mais fraco?',
    collapse:'Os adeptos merecem uma explicação. O que aconteceu?'}[o.kind];
}
function fansState(){
  if(!state.fans||state.fans.team!==state.team)state.fans={team:state.team,mood:60,feed:[]};
  return state.fans;
}
function moodLabel(mood){return mood>=80?'Eufóricos':mood>=60?'Satisfeitos':mood>=40?'Divididos':mood>=20?'Desconfiados':'Revoltados';}
function changeFanMood(delta){const fans=fansState();fans.mood=Math.max(5,Math.min(95,Math.round(fans.mood+delta)));}
function recordMatchReaction(game){
  if(!game||game.mediaRecorded||![game.home,game.away].includes(state.team))return;
  const o=matchOutcome(game),story=pressStory(game,o);
  changeFanMood({thrashing:8,upset:10,comeback:7,win:5,drawFavourite:-3,drawUnderdog:4,draw:0,defeat:-5,shock:-9,collapse:-10}[o.kind]);
  const fans=fansState();
  fans.feed.push({year:state.year,round:state.round,outlet:story.outlet,headline:story.headline,label:game.label});
  fans.feed=fans.feed.slice(-8);
  game.mediaRecorded=true;
}
function answerPress(index){
  const game=state.matchSummary,answer=pressAnswers[index];
  if(!game||!answer||game.press!=null)return;
  const o=matchOutcome(game);
  const played=Object.entries(game.managedMinutes??{}).filter(([,minutes])=>minutes>0).map(([id])=>state.players[Number(id)]).filter(Boolean);
  const group=(played.length?played:squad().filter(isTransferable)).filter(p=>p.team===state.team);
  for(const p of group)p.confidence=Math.max(25,Math.min(100,(p.confidence??70)+answer.confidence));
  changeFanMood(o.won?answer.fansWin:o.lost?answer.fansLoss:Math.round((answer.fansWin+answer.fansLoss)/2));
  game.press=index;
  commit('Resposta dada na conferência de imprensa.');
}
function pressEffectText(answer,o){
  const fans=o.won?answer.fansWin:o.lost?answer.fansLoss:Math.round((answer.fansWin+answer.fansLoss)/2);
  return 'Confiança dos jogadores '+(answer.confidence>0?'+':'')+answer.confidence+' · Adeptos '+(fans>0?'+':'')+fans;
}
function mediaPanels(game){
  if(![game.home,game.away].includes(state.team))return '';
  const o=matchOutcome(game),story=pressStory(game,o),answered=pressAnswers[game.press];
  return '<section class="panel"><h2>Análise do comentador</h2><p class="media-verdict">'+commentatorVerdict(game,o)+'</p>'+
    '<h3>Conferência de imprensa</h3><p class="press-question">«'+pressQuestion(o)+'»</p>'+
    (answered?'<p class="press-result"><strong>'+esc(answered.label)+'.</strong> «'+esc(answered.quote)+'»<br><small>'+pressEffectText(answered,o)+'</small></p>':
      '<div class="press-answers">'+pressAnswers.map((a,i)=>'<button data-act="press" data-id="'+i+'" title="'+esc(a.quote)+'">'+esc(a.label)+'</button>').join('')+'</div>'+
      '<p><small>A resposta mexe na confiança dos jogadores que entraram em jogo e no humor dos adeptos.</small></p>')+'</section>'+
    '<div class="media-grid"><section class="panel media-panel"><h3>Imprensa</h3><div class="press-outlet">'+esc(story.outlet)+'</div>'+
    '<p class="press-headline">'+esc(story.headline)+'</p><p class="press-lead">'+esc(story.lead)+'</p></section>'+
    '<section class="panel media-panel"><h3>Adeptos</h3><ul class="fan-comments">'+fanComments(game,o).map(c=>
      '<li><strong>'+esc(c.handle)+'</strong><span>'+esc(c.text)+'</span></li>').join('')+'</ul></section></div>';
}
function officeMediaPanel(){
  const fans=fansState(),feed=fans.feed.slice(-3).reverse();
  return '<section class="panel media-panel"><h2>Imprensa e adeptos</h2>'+
    '<div class="fan-mood"><div class="fan-mood-row"><span>Humor dos adeptos</span><strong>'+moodLabel(fans.mood)+' · '+fans.mood+'/100</strong></div>'+
    '<div class="fan-mood-bar" role="img" aria-label="Humor dos adeptos: '+fans.mood+' em 100"><span style="width:'+fans.mood+'%"></span></div></div>'+
    (feed.length?'<div class="press-feed">'+feed.map(f=>'<div><small>'+esc(f.outlet)+' · '+esc(f.label)+'</small><strong>'+esc(f.headline)+'</strong></div>').join('')+'</div>':
      '<p>As notícias e as reações dos adeptos aparecem depois do primeiro jogo.</p>')+'</section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

once("halfTimeReport(live)+suspensionPanel(live)", "commentatorBox(live)+halfTimeReport(live)+suspensionPanel(live)", "live")
once("'</button></section>'+\n    matchBudgetPanel(game,state.team,true)", "'</button></section>'+mediaPanels(game)+\n    matchBudgetPanel(game,state.team,true)", "summary")
once("    case 'close-summary':state.matchSummary=null;tab=tabs[0];commit();break;",
     "    case 'close-summary':recordMatchReaction(state.matchSummary);state.matchSummary=null;tab=tabs[0];commit();break;\n"
     "    case 'press':answerPress(id);break;", "close")
once("'</div>'+officeNumbers()+confidenceAlerts()", "'</div>'+officeNumbers()+officeMediaPanel()+confidenceAlerts()", "office")

OUT.write_text(html, encoding="utf-8")
print("ok", OUT, len(html))
