"""V5.14 · Conferências de imprensa revistas (pedido do utilizador; ideias do CM4 lidas nos textos do programa:
o treinador adversário comenta depois do jogo, críticas/elogios públicos a jogadores e ao ídolo, sondagens, guerras de
palavras nos jornais — só ideias, textos escritos de raiz).
A · Treinadores adversários
  - Antevisão: na véspera o treinador do adversário (nome real) fala aos jornais (respeito / favorito / equilíbrio /
    provocação, conforme o feitio dele, a diferença entre as equipas, rivalidade e clima). Aparece na caixa de correio
    nos jogos grandes, rivais, com clima quente ou provocação (e às vezes nos outros) e sempre na convocatória.
  - Provocação → pergunta na tua conferência («Quer responder?»).
  - Ele responde às tuas palavras (prometeste ganhar ou respondeste à provocação): notícia e caixa na convocatória;
    a resposta mexe na motivação da equipa dele.
  - Depois do jogo comenta (admite, orgulho, sorte, árbitro, humildade, gozo, empate justo/amargo): secção
    «Comentário do treinador adversário» no resumo; se for polémico vai à caixa de correio e entra na tua conferência.
  - Clima com o adversário (`cw.heat`, níveis 1–3): sobe com provocações e polémicas, conta até ao jogo seguinte
    entre os dois (motivação para as duas equipas, mais provocações).
B · Perguntas com sentido: séries de vitórias/derrotas, jogador em grande forma ou em baixo (últimas notas), lesão
  de um titular, jogador que quer sair, rumores, ídolo dos adeptos, árbitro com fama. Elogiar/criticar um jogador
  mexe na confiança e inquietação dele; criticar o ídolo irrita os adeptos (notícia).
C · Efeitos
  - As palavras ficam guardadas (`cw.L`, uma entrada por conferência) e vão variando: as respostas seguintes somam e
    os resultados confirmam ou desmentem — palavras ambiciosas sobem com vitórias e viram-se contra ti com derrotas;
    respostas más são esquecidas com vitórias e lembradas com derrotas; boas respostas pesam menos depois de derrotas.
    Imprensa e Direção = valor de antes + soma das palavras (±25). Lista em Visão do clube › Imprensa («As tuas
    palavras», com o clima com os rivais). Os antigos `pressMod`/`boardMod` passam a uma entrada «Conferências anteriores»
    (±25) que as vitórias fazem esquecer ao dobro da velocidade.
  - Motivação para o jogo (`cw.mot`): antevisão boa/má e trocas de palavras dão ±0,5…3% de força só nesse jogo,
    à tua equipa e à do adversário (clima quente +0,5% por nível às duas).
  - Sondagem dos adeptos depois de uma derrota por 4+ ou com um rival: % que ainda confia no treinador; abaixo de
    metade a direção fica mais impaciente."""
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
// ===== V5.14 · Conferências: treinadores adversários, perguntas com sentido, palavras que variam =====
newsKinds.coach=['Treinadores','“'];
Object.assign(IX_BANK,{
  cw_provoca:[
    ['O treinador do {adv}, {treinador}, disse: "{frase}" Quer responder?','Não comento o que dizem os outros treinadores. Falo do meu trabalho.','A resposta vamos dá-la dentro da pista.','Ele que se preocupe com a equipa dele.','Fico contente por ele pensar tanto em nós.'],
    ['{treinador} deixou recados ao {clube} na antevisão. Sentiu-se provocado?','Não. Cada um diz o que entende e eu respeito.','Os meus jogadores ouviram. Ficaram com ainda mais vontade de jogar.','Senti falta de respeito, e o balneário também.','Provocado? Só pelo café desta manhã, que estava frio.'],
    ['As palavras de {treinador} vão aquecer o jogo com o {adv}?','Espero um jogo duro, mas correto.','Que aqueçam. A minha equipa joga melhor assim.','Quem atira lenha para a fogueira depois não se pode queixar.','Só se o pavilhão não tiver aquecimento.']],
  cw_post_arbitro:[
    ['O treinador do {adv} queixou-se da arbitragem. Concorda?','Os árbitros têm uma tarefa difícil. Não comento.','O resultado foi construído pelos jogadores, não pelos árbitros.','Desculpas de quem não sabe aceitar o resultado.','Se ele quiser, empresto-lhe os meus óculos.'],
    ['{treinador} disse que houve decisões que mudaram o jogo. O que responde?','Cada um vê o jogo à sua maneira. Eu vi a minha equipa a trabalhar.','Houve uma equipa melhor em pista, e não foi por causa do apito.','Falar do árbitro é o caminho mais fácil.','O árbitro não marcou nenhum golo, que eu tenha visto.']],
  cw_post_sorte:[
    ['{treinador} diz que a sorte esteve do vosso lado. Comenta?','Respeito a opinião dele. Nós fizemos o nosso trabalho.','A sorte dá muito trabalho, e os meus jogadores mereceram-na.','Quem perde fala sempre da sorte.','Sorte é ter o guarda-redes que temos.'],
    ['O treinador do {adv} acha que merecia mais deste jogo. Concorda?','Foi um jogo equilibrado. Aceito a opinião dele.','Merecer é marcar golos, e nós marcámos.','Merecia mais quem fez mais. E fomos nós.','Eu também acho que mereço um aumento.']],
  cw_post_gozo:[
    ['{treinador} disse que a pista pôs cada um no seu lugar. Como responde?','Ganharam bem. Damos os parabéns.','O campeonato é longo. Voltamos a encontrar-nos.','Fala muito para quem só ganhou um jogo.','Está no direito dele de festejar. Que aproveite.'],
    ['O treinador do {adv} lembrou as vossas palavras antes do jogo. Arrepende-se?','Não. Disse o que sentia e hoje não correu bem.','Não me arrependo. Vamos continuar a lutar pelas vitórias.','Ele que se preocupe com o que diz, que eu preocupo-me com o que digo.','Arrependo-me de não ter trazido um casaco mais quente.']],
  cw_serie_v:[
    ['São {n} vitórias seguidas. O que mudou na equipa?','Nada de especial. Trabalho e humildade.','Esta equipa pode ganhar a qualquer um.','Ainda não ganhámos nada. Há muito por melhorar.','Mudou o pequeno-almoço do estágio.'],
    ['Com {n} vitórias seguidas, o {clube} já é candidato?','Pensamos jogo a jogo.','Somos candidatos a tudo, sim.','Candidatos são os que ganham no fim. Ainda falta muito.','Candidatos só ao prémio de simpatia.']],
  cw_serie_d:[
    ['São {n} derrotas seguidas. O seu lugar está em risco?','Estou concentrado no trabalho. O resto não depende de mim.','Esta equipa vai dar a volta, e é já no próximo jogo.','Os jogadores têm de olhar para o espelho. E eu também.','Ainda ninguém me pediu as chaves do gabinete.'],
    ['O que se passa com o {clube}? Já são {n} jogos a perder.','Fases menos boas acontecem a todos. Vamos sair disto.','É uma questão de tempo até voltarmos a ganhar.','Falta atitude. Assim não pode continuar.','Se eu soubesse, já tinha resolvido.']],
  cw_arbitro:[
    ['O jogo com o {adv} vai ser apitado por {arbitro}, que tem fama de {perfil}. Preocupa-o?','Confio nos árbitros. Nós fazemos o nosso jogo.','Adaptamo-nos a qualquer critério e vamos ganhar na mesma.','Espero o mesmo critério para as duas equipas, o que nem sempre acontece.','Desde que não marque golos contra nós…']],
  cw_lesao:[
    ['A lesão do {jog} é um golpe duro para o {clube}?','Temos plantel para responder.','Vamos ganhar por ele.','É, e chega na pior altura possível.','Para ele é. Para nós é mais trabalho.']],
  cw_forma:[
    ['O {jog} está a jogar a um nível altíssimo. É o melhor da equipa?','Está bem, como o grupo todo. O coletivo vem primeiro.','Neste momento é dos melhores do campeonato.','Está bem, mas ainda pode dar muito mais.','É o melhor, sim. Só não lhe digam que fui eu que disse.'],
    ['As notas do {jog} nos últimos jogos são impressionantes. O que lhe disse?','Que continue a trabalhar assim, com os pés no chão.','Que é decisivo e que a equipa precisa dele assim.','Que não se deslumbre. O mais difícil é manter.','Que me pague um jantar com o prémio de jogo.']],
  cw_baixo:[
    ['O {jog} parece longe da melhor forma. Continua a contar com ele?','Conto com todos. Fases menos boas acontecem.','É dos melhores do plantel e vai prová-lo já.','Tem de render mais, e ele sabe disso.','Conto com ele, nem que seja para carregar as bolas.'],
    ['Os adeptos criticam o rendimento do {jog}. Defende-o?','Defendo todos os meus jogadores. O trabalho é coletivo.','Defendo, claro. Vai voltar a ser decisivo.','Não. Tem de dar mais, como todos.','Defendo, mas não lhe empresto o meu stick.']],
  cw_sair:[
    ['Diz-se que o {jog} quer sair do clube. É verdade?','É um assunto interno e fica cá dentro.','É um jogador importante e conto com ele.','Quem não quer estar aqui sabe onde fica a porta.','Quer sair? Só se for para jantar.']],
  cw_rumor:[
    ['Há clubes interessados no {jog}. Ele vai sair?','Não comento rumores.','Conto com ele até ao fim da época, pelo menos.','Aqui ninguém é intocável. Se vier uma boa proposta, vamos ouvir.','O único interessado que conheço é a mãe dele.']],
  cw_idolo:[
    ['O {jog} é o ídolo dos adeptos. É intocável na equipa?','Ninguém é intocável, mas ele dá muito ao grupo.','É a alma desta equipa.','Joga quem merece. Ele também tem de o provar todos os dias.','Intocável só o meu lugar no autocarro.']]
});
const CW_PLAYER_CATS=['cw_forma','cw_baixo','cw_sair','cw_rumor','cw_idolo'];
const CW_PLAYER_TXT=[['{jog} gostou de se sentir protegido.','{jog} esperava palavras mais fortes do treinador.'],
  ['{jog} ficou orgulhoso com o elogio público.','Os adeptos não perceberam tanto elogio a {jog}.'],
  ['{jog} ouviu o recado e respondeu no treino.','{jog} não gostou de ser criticado em público.'],
  ['A sala riu-se, e {jog} também.','{jog} não achou graça nenhuma.']];
const CW_PROV_TXT=[['A imprensa gostou da elegância: não entraste no jogo dele.','Os adeptos queriam uma resposta à altura.'],
  ['O balneário vibrou com a resposta.','A resposta deu ainda mais força ao balneário adversário.'],
  ['Os adeptos adoraram. A pressão passa para o outro lado.','Polémica: a direção não gostou e o adversário ganhou motivação.'],
  ['Gargalhada geral. A provocação ficou sem efeito.','A piada não pegou. Os jornais acharam que fugiste.']];
const CW_POST_TXT=[['Resposta serena. A imprensa elogiou o fair-play.','Os adeptos queriam ver-te defender a equipa.'],
  ['Os adeptos gostaram de ver a equipa defendida.','Soou a arrogância. Os jornais não perdoaram.'],
  ['Os adeptos aplaudiram. O clima com o {adv} aquece.','Polémica nos jornais. A direção pede calma.'],
  ['A piada correu as redes sociais. Bem jogado.','A piada caiu mal. Pareceu desrespeito.']];
const CW_PRE={
  respeito:['O {m} tem mais plantel, mas no hóquei cada bola vale o mesmo. Vamos dificultar-lhes a vida.','Sabemos que no papel somos o lado mais fraco. Por isso mesmo não temos nada a perder.','Respeito muito o trabalho que se faz no {m}. Vamos com humildade e sem medo.'],
  favorito:['Jogamos para ganhar, em casa ou fora. É isso que se espera do {c}.','Estamos num bom momento e queremos continuar. O {m} é um adversário sério, mas o objetivo é vencer.','Temos a obrigação de ganhar e assumimos isso.'],
  equilibrio:['Vai ser um jogo de pormenores: um livre direto, uma bola parada. Quem errar menos ganha.','Duas equipas que gostam de ter a bola. Espero um grande jogo e espero sair com a vitória.','Conhecemos bem o {m}. Preparámos o jogo ao pormenor.'],
  provoca:['O {m} fala muito, mas o que conta é o que se faz na pista.','A pressão está toda do lado deles. Nós vamos divertir-nos.','Ouvi dizer que o {m} se acha favorito. Ainda bem: gostamos de jogos assim.','Com todo o respeito, já ganhámos jogos mais difíceis do que este.']};
const CW_REPLY={
  calmo:[['Respeito as palavras do colega. A conversa acaba quando o jogo começar.',1],['Não vou responder. Os meus jogadores falam dentro da pista.',1]],
  frontal:[['Prometer é fácil. No fim dos 50 minutos vemos quem tinha razão.',1.5],['Ouvi o que disseram. Foi a melhor palestra que os meus jogadores podiam ter.',1.5]],
  provocador:[['Quem fala muito antes do jogo costuma calar-se depois.',2],['Ainda bem que estão tão confiantes. Gostamos de estragar festas.',2]],
  incomodado:[['Não percebo tanta conversa. Nós só queremos jogar.',-1],['Não vou entrar nessa guerra.',-1]]};
const CW_POST={
  admite:['O {m} foi melhor e mereceu ganhar. Temos de aprender com isto.','Não há desculpas. Fomos inferiores e o resultado diz tudo.'],
  orgulho:['Perdemos, mas os meus jogadores deram tudo. Saio daqui orgulhoso.','O resultado não mostra o que a equipa trabalhou. Estou orgulhoso deles.'],
  sorte:['Tivemos as melhores oportunidades. Hoje a sorte escolheu o outro lado.','Merecíamos mais. Bolas no poste, defesas impossíveis… não era o nosso dia.'],
  arbitro:['Houve decisões que mudaram o jogo. Não percebo alguns critérios.','Não gosto de falar de arbitragem, mas hoje é impossível não falar.'],
  humilde:['Ganhámos a uma grande equipa. É o prémio pelo trabalho da semana.','Vitória muito importante frente a um adversário difícil. Os parabéns são dos jogadores.'],
  satisfeito:['Fizemos o jogo que tínhamos preparado. Estou satisfeito.','Controlámos o jogo quase sempre. Foi uma vitória justa.'],
  gozo:['Antes do jogo ouvi muita conversa. A pista pôs cada um no seu lugar.','Falou-se muito durante a semana. Nós preferimos responder a jogar.'],
  justo:['Empate justo entre duas boas equipas.','Um ponto que se aceita. Os dois lados tiveram oportunidades.'],
  queixa:['Merecíamos mais. Saímos com um sabor amargo.','Fizemos o suficiente para ganhar. Fica a frustração.']};
const CW_POLEMIC=['arbitro','sorte','gozo'];
const cwPick=a=>a[Math.floor(Math.random()*a.length)];
const cwRound=v=>Math.round(v*10)/10;
const cwPct=v=>(v>0?'+':'')+String(cwRound(v)).replace('.',',')+'%';
const IXW={sess:null,tone:null,good:null,cat:null};
function cwS(){
  const s=ixState();
  if(!s.cw){
    s.cw={L:[],heat:{},mot:null,pre:null,reply:null,post:null,poll:0,seq:0};
    // respostas antigas: passam a variar com os resultados como as novas (até ±25, como o total)
    if(s.pressMod||s.boardMod){const P=ixClamp(s.pressMod??0,-25,25),B=ixClamp(s.boardMod??0,-25,25);s.cw.L.push({sid:-1,old:1,day:state.today,opp:null,when:'old',press:P,board:B,p0:P,b0:B,amb:false,g:99,tr:0});s.pressMod=0;s.boardMod=0;}
  }
  return s.cw;
}
function cwCoach(team){
  let c=null;try{c=clubCoach(team);}catch{}
  const name=c?((c.first??'')+' '+(c.last??'')).trim():'';
  const h=c?((c.id*2654435761)>>>0)%100:50;
  return {name:name||('o treinador do '+club(team)),rep:c?.rep??40,temper:h<45?'calmo':h<80?'frontal':'provocador',real:Boolean(name)};
}
function cwFill(t,opp){return String(t).replace(/\{m\}/g,club(state.team)).replace(/\{c\}/g,club(opp));}
function cwHeatLvl(opp){return cwS().heat[opp]?.lvl??0;}
function cwHeatAdd(opp,n){if(opp==null)return;const h=cwS().heat[opp]??={lvl:0};h.lvl=Math.min(3,h.lvl+n);h.day=state.today;}
function cwMotAdd(opp,day,me,them){
  if(opp==null||day==null)return;const cw=cwS();
  if(!cw.mot||cw.mot.opp!==opp||cw.mot.day!==day)cw.mot={opp,day,me:0,them:0};
  cw.mot.me=ixClamp(cwRound(cw.mot.me+(me||0)),-3,3);cw.mot.them=ixClamp(cwRound(cw.mot.them+(them||0)),-3,3);
}
function cwNextDay(){const n=ixNextOfficial();try{return n?fixtureDay(n):null;}catch{return null;}}
// ---- A1 · antevisão do treinador adversário ----
function cwEnsurePre(next){
  const cw=cwS(),opp=next.home===state.team?next.away:next.home;let day;try{day=fixtureDay(next);}catch{return null;}
  if(cw.pre&&cw.pre.opp===opp&&cw.pre.day===day)return cw.pre;
  const co=cwCoach(opp);let diff=0;try{diff=clubStrength(opp)-clubStrength(state.team);}catch{}
  let rival=false;try{rival=frRival(state.team,opp);}catch{}
  const heat=cwHeatLvl(opp),myRep=userCoach()?.rep??0;
  const pProv=Math.min(.7,.05+(co.temper==='provocador'?.25:co.temper==='frontal'?.08:0)+(rival?.12:0)+heat*.12+(co.rep-myRep>=40?.06:0));
  const tone=Math.random()<pProv?'provoca':diff<=-.8?'respeito':diff>=.8?'favorito':'equilibrio';
  cw.pre={opp,day,tone,txt:cwFill(cwPick(CW_PRE[tone]),opp),name:co.name};
  if(tone==='provoca')cwMotAdd(opp,day,0,.5);
  let big=false;try{big=ixConfImportant(opp);}catch{}
  if(big||rival||heat||tone==='provoca'||Math.random()<.4)
    pushNews({kind:'coach',mine:true,team:state.team,text:'Antevisão do jogo com o '+club(opp)+' · '+co.name+', treinador do '+club(opp)+': «'+cw.pre.txt+'»'+(tone==='provoca'?' Os jornais leem as palavras como uma provocação ao '+club(state.team)+'.':'')});
  return cw.pre;
}
function cwDay(day){
  if(!state?.coachProfileDone||state.match||unempSafe())return;
  const next=ixNextOfficial();if(!next)return;
  let fd;try{fd=fixtureDay(next);}catch{return;}
  if(fd>day&&fd-day<=2*DAY)cwEnsurePre(next);
}
moodDay=(prev=>function(day){prev(day);try{cwDay(day);}catch(e){console.error(e);}})(moodDay);
// ---- A2 · o treinador adversário responde às tuas palavras ----
function cwReply(S){
  const T=S.cwT??[],opp=S.ctx.opp,day=cwNextDay();if(opp==null||day==null)return;
  const prov=T.find(x=>x.cat==='cw_provoca'),claim=T.some(x=>x.tone===1&&x.cat!=='cw_provoca');
  const pr=prov?({2:.9,1:.6,3:.25,0:.1})[prov.tone]:claim?.5:0;
  if(Math.random()>=pr)return;
  const co=cwCoach(opp),landed=prov?prov.good&&prov.tone===2:T.some(x=>x.tone===1&&x.good);
  const type=landed&&Math.random()<.5?'incomodado':co.temper;
  const [txt,eff]=cwPick(CW_REPLY[type]);
  const cw=cwS();cw.reply={opp,day,txt,type,them:eff,name:co.name};
  cwMotAdd(opp,day,0,eff);if(type==='provocador')cwHeatAdd(opp,1);
  pushNews({kind:'coach',mine:true,team:state.team,text:co.name+', treinador do '+club(opp)+', respondeu às tuas palavras: «'+txt+'»'+(type==='incomodado'?' Pareceu incomodado.':'')});
}
// ---- A3 · comentário depois do jogo ----
function cwPostKey(g){return g?[g.home,g.away,g.label,g.round,state.today].join('|'):'';}
function cwPostFor(game){
  if(!game||game.friendly||![game.home,game.away].includes(state.team))return null;
  const cw=cwS(),key=cwPostKey(game);if(cw.post?.key===key)return cw.post;
  const opp=rivalOf(game,state.team),co=cwCoach(opp),o=matchOutcome(game);
  const margin=Math.abs(sideScore(game,state.team)-sideScore(game,opp));
  const tense=cwHeatLvl(opp)>0||(cw.pre?.opp===opp&&cw.pre.tone==='provoca')||cw.reply?.opp===opp;
  const hot=co.temper==='provocador'?.15:co.temper==='frontal'?.08:0;
  const r=Math.random();let kind;
  if(o.won){kind=margin>=3?(r<.55?'admite':r<.85-hot?'orgulho':'arbitro'):(r<.3?'sorte':r<.5+hot+(tense?.1:0)?'arbitro':r<.8?'orgulho':'admite');}
  else if(o.lost){kind=tense&&co.temper!=='calmo'&&r<.6?'gozo':r<.55?'humilde':'satisfeito';}
  else kind=r<.5?'justo':r<.8-hot?'queixa':'arbitro';
  const txt=cwFill(cwPick(CW_POST[kind]),opp),polemic=CW_POLEMIC.includes(kind);
  cw.post={key,opp,kind,txt,name:co.name,polemic};
  if(polemic){cwHeatAdd(opp,1);pushNews({kind:'coach',mine:true,team:state.team,text:'Depois do jogo, '+co.name+' (treinador do '+club(opp)+'): «'+txt+'»'});}
  return cw.post;
}
// ---- B · perguntas sobre o que se passa ----
function cwTopic(kind){
  const sq=ixSquad(),top=[...sq].sort((a,b)=>b.rating-a.rating),c=[];
  const pl=nwOfficial();let w=0,l=0;
  for(let i=pl.length-1;i>=0&&nwWon(pl[i]);i--)w++;
  for(let i=pl.length-1;i>=0&&nwLost(pl[i]);i--)l++;
  if(w>=3)c.push([3,{cat:'cw_serie_v',x:{n:w}}]);
  if(l>=3)c.push([4,{cat:'cw_serie_d',x:{n:l}}]);
  const avg3=p=>{const L=p.mrL??[];return L.length>=3?L.slice(-3).reduce((a,b)=>a+b,0)/3:null;};
  const hot=sq.map(p=>[p,avg3(p)]).filter(([,a])=>a!=null&&a>=7.4).sort((a,b)=>b[1]-a[1])[0];
  if(hot)c.push([3,{cat:'cw_forma',x:{jog:hot[0].name,pid:hot[0].id,form:'hot'}}]);
  const cold=top.slice(0,8).map(p=>[p,avg3(p)]).filter(([,a])=>a!=null&&a<=5.9).sort((a,b)=>a[1]-b[1])[0];
  if(cold)c.push([3,{cat:'cw_baixo',x:{jog:cold[0].name,pid:cold[0].id,form:'cold'}}]);
  const inj=top.slice(0,6).find(p=>{try{return injuredOn(p,state.today);}catch{return false;}});
  if(inj)c.push([2,{cat:'cw_lesao',x:{jog:inj.name,pid:inj.id}}]);
  const out=sq.find(p=>{try{return mood(p).wantsOut;}catch{return false;}});
  if(out)c.push([3,{cat:'cw_sair',x:{jog:out.name,pid:out.id}}]);
  let rum=null;try{rum=rmList().filter(i=>i.stage!=='closed').map(i=>state.players[i.pid]).find(p=>p&&p.team===state.team&&p!==out);}catch{}
  if(rum)c.push([2,{cat:'cw_rumor',x:{jog:rum.name,pid:rum.id}}]);
  let idol=null;try{idol=state.players[idolOf()];}catch{}
  if(idol&&idol.team===state.team)c.push([1,{cat:'cw_idolo',x:{jog:idol.name,pid:idol.id}}]);
  if(kind==='press_pre'){try{const next=ixNextOfficial(),refs=next&&gameReferees(next),pf=refs&&refProfile(refs[0]?.[1]);
    const P={'rigoroso':'ser rigoroso','deixa jogar':'deixar jogar','mostra muitos cartões':'mostrar muitos cartões'};
    if(pf&&P[pf.label])c.push([2,{cat:'cw_arbitro',x:{arbitro:refs[0][1],perfil:P[pf.label]}}]);}catch{}}
  if(!c.length)return null;
  let tot=c.reduce((s,x)=>s+x[0],0),r=Math.random()*tot;
  for(const [wt,x] of c){if((r-=wt)<0)return x;}
  return c[0][1];
}
function cwInject(sess){
  const extras=[];
  if(sess.kind==='press_pre'){const next=ixNextOfficial(),pre=next?cwEnsurePre(next):null;
    if(pre&&pre.opp===sess.ctx.opp&&pre.tone==='provoca')extras.push({cat:'cw_provoca',x:{treinador:pre.name,frase:pre.txt}});}
  else{const cp=cwPostFor(state.matchSummary);if(cp?.polemic&&cp.opp===sess.ctx.opp)extras.push({cat:'cw_post_'+cp.kind,x:{treinador:cp.name}});}
  if(Math.random()<.75){const tp=cwTopic(sess.kind);if(tp)extras.push(tp);}
  if(!extras.length)return;
  const keep=sess.items.filter(it=>/promessa/.test(it.cat)),gen=sess.items.filter(it=>!/promessa/.test(it.cat));
  const add=extras.map(e=>({cat:e.cat,i:ixPick(e.cat),ord:ixShuffle(),x:e.x})).filter(x=>x.i!=null);
  sess.items=[...keep,...add,...gen].slice(0,Math.max(3,keep.length+add.length));
}
ixNew=(prev=>function(kind,title,cats,ctx){
  const sess=prev(kind,title,cats,ctx);
  if(kind==='press_pre'||kind==='press_post'){try{if(!unempSafe())cwInject(sess);}catch(e){console.error(e);}}
  return sess;
})(ixNew);
ixFill=(prev=>function(t,c){return prev(String(t).replace(/\{(treinador|frase|arbitro|perfil|n)\}/g,(m,k)=>c?.[k]??m),c);})(ixFill);
ixQuestionHtml=(prev=>function(sess,attr){
  const it=sess?.items?.[sess.step];
  return it?.x?prev({...sess,ctx:{...sess.ctx,...it.x}},attr):prev(sess,attr);
})(ixQuestionHtml);
ixAnswer=(prev=>function(sess,pos){
  const it=sess?.items?.[sess?.step];
  if(!it||sess.done)return prev(sess,pos);
  const press=sess.kind==='press_pre'||sess.kind==='press_post',orig=sess.ctx,n0=sess.results.length;
  if(it.x)sess.ctx={...orig,...it.x};
  IXW.sess=press?sess:null;IXW.tone=it.ord[pos];IXW.cat=it.cat;IXW.good=null;
  try{prev(sess,pos);}
  finally{IXW.sess=null;
    if(it.x){const merged=sess.ctx;sess.ctx=orig;orig.qtext=merged.qtext;orig.cat2=merged.cat2;const r=sess.results[n0];if(r){r.q=ixFill(r.q,merged);r.a=ixFill(r.a,merged);r.t=ixFill(r.t,merged);}}}
})(ixAnswer);
ixResolve=(prev=>function(sess,tone){
  const cat=sess?.ctx?.cat2,c=sess?.ctx??{},r=Math.random();let out=null;
  if(cat==='cw_provoca'){
    const good=r<[.75,.6,.45,.55][tone],fx={};
    if(tone===0)Object.assign(fx,good?{press:1,motMe:1}:{fans:-1});
    if(tone===1)Object.assign(fx,good?{team:1,motMe:2,motThem:1}:{press:-1,motThem:2});
    if(tone===2)Object.assign(fx,good?{fans:3,motMe:2,motThem:-1,heat:1}:{board:-2,press:-3,motThem:2,heat:1});
    if(tone===3)Object.assign(fx,good?{press:2,motMe:1}:{press:-2});
    out={good,fx,text:CW_PROV_TXT[tone][good?0:1]};
  }else if(/^cw_post_/.test(cat)){
    const good=r<[.75,.6,.4,.5][tone],fx={};
    if(tone===0)Object.assign(fx,good?{press:2,board:1}:{fans:-2});
    if(tone===1)Object.assign(fx,good?{fans:2,team:1}:{press:-2});
    if(tone===2)Object.assign(fx,good?{fans:3,heat:1}:{press:-3,board:-2,heat:1});
    if(tone===3)Object.assign(fx,good?{press:2,fans:1}:{press:-2});
    out={good,fx,text:CW_POST_TXT[tone][good?0:1]};
  }else if(CW_PLAYER_CATS.includes(cat)){
    const p=state.players[c.pid],disc=p?attrOf(p,'Disciplina',10):10;let idol=false;try{idol=p&&p.id===idolOf();}catch{}
    const fx={pid:c.pid};let good;
    if(tone===0){good=r<.75;fx.p1=good?{c:2,u:-3}:{u:2};if(good)fx.press=1;}
    if(tone===1){good=r<(c.form==='cold'?.45:.75);if(good){fx.p1={c:4,u:-5};fx.fans=1;}else{fx.p1={c:2};fx.fans=-2;fx.press=-1;}}
    if(tone===2){good=disc>=13?r<.6:r<.35;if(good){fx.p1={c:-1,u:2,f:1};fx.team=1;}else{fx.p1={c:-5,u:10};fx.team=-1;}
      if(idol){fx.fans=(fx.fans??0)-4;fx.note='Criticaste o ídolo dos adeptos';fx.idolHit=1;}}
    if(tone===3){good=r<.5;if(good){fx.p1={c:1};fx.press=1;}else fx.p1={c:-2,u:3};}
    out={good,fx,text:CW_PLAYER_TXT[tone][good?0:1]};
  }
  if(!out)out=prev(sess,tone);
  IXW.good=out.good;return out;
})(ixResolve);
ixApply=(prev=>function(fx){
  const S=IXW.sess;
  if(!S||!fx)return prev(fx);
  const d={press:fx.press??0,board:fx.board??0};
  if(S.kind==='press_pre'&&fx.motMe==null&&fx.motThem==null)fx.motMe=IXW.good?(IXW.tone===1?1:.5):(IXW.tone===1?-1:-.5);
  prev({...fx,press:0,board:0});
  try{
    cwLedgerAdd(S,IXW.tone,d);
    const opp=S.ctx.opp;
    if(S.kind==='press_pre'&&(fx.motMe||fx.motThem))cwMotAdd(opp,cwNextDay(),fx.motMe??0,fx.motThem??0);
    if(fx.heat)cwHeatAdd(opp,fx.heat);
    if(fx.idolHit){const p=state.players[fx.pid];if(p)pushNews({kind:'fans',mine:true,team:state.team,pid:p.id,text:'Os adeptos não gostaram das críticas públicas a '+p.name+', o ídolo da casa. Nas redes sociais e na rádio pede-se respeito por quem tanto deu ao clube.'});}
    (S.cwT??=[]).push({cat:IXW.cat,tone:IXW.tone,good:IXW.good});
    if(S.kind==='press_pre'&&S.step>=S.items.length-1)cwReply(S);
  }catch(e){console.error(e);}
})(ixApply);
ixFxChips=(prev=>function(fx,ctx){
  let h=prev(fx,ctx);
  try{
    if(fx?.motMe)h+='<span class="'+(fx.motMe>0?'g':'r')+'">Motivação do '+esc(ctx?.clube??club(state.team))+' '+cwPct(fx.motMe)+'</span>';
    if(fx?.motThem)h+='<span class="'+(fx.motThem>0?'r':'g')+'">Motivação do '+esc(ctx?.adv??'adversário')+' '+cwPct(fx.motThem)+'</span>';
    if(fx?.heat)h+='<span class="r">Clima com o '+esc(ctx?.adv??'adversário')+' aquece</span>';
  }catch{}
  return h;
})(ixFxChips);
// ---- C7 · as palavras ficam e vão variando com as respostas e os resultados ----
function cwLedgerAdd(S,tone,d){
  const cw=cwS();let e=cw.L.find(x=>x.sid===S.id&&x.day===S.day);
  if(!e){e={sid:S.id,day:S.day??state.today,opp:S.ctx.opp,when:S.kind==='press_pre'?'pre':'post',press:0,board:0,p0:0,b0:0,amb:false,g:0,tr:0};cw.L.push(e);}
  e.press+=d.press;e.board+=d.board;e.p0=e.press;e.b0=e.board;if(tone===1)e.amb=true;
  e.tr=Math.sign(d.press+d.board);
  if(!e.amb&&!e.press&&!e.board)cw.L=cw.L.filter(x=>x!==e);
  while(cw.L.length>12){const i=cw.L.reduce((bi,x,i,a)=>Math.abs(x.press)+Math.abs(x.board)<Math.abs(a[bi].press)+Math.abs(a[bi].board)?i:bi,0);cw.L.splice(i,1);}
}
function cwStep(v,v0,amb,res,big){
  if(amb){
    if(res==='v')return Math.min(v+(big?1:.5),Math.max(big?4:2,v0+(big?4:2)));
    if(res==='d')return Math.max(v-(big?2:1),big?-8:-4);
    return v>0?Math.max(0,v-.5):v;
  }
  if(v<0){if(res==='v')return Math.min(0,v+1);if(res==='e')return Math.min(0,v+.5);return Math.max(v-.5,Math.min(v,2*v0));}
  if(v>0){if(res==='d')return Math.max(0,v-1);if(res==='e')return Math.max(0,v-.5);}
  return v;
}
function cwResult(res){
  const cw=cwS();
  for(const e of cw.L){
    e.g++;const amb=e.amb&&e.g<=8,before=e.press+e.board;
    // respostas de antes da V5.14 (acumuladas sem limite de tempo): esquecem-se ao dobro da velocidade
    for(let k=0;k<(e.old?2:1);k++){e.press=cwRound(cwStep(e.press,e.p0,amb,res,true));e.board=cwRound(cwStep(e.board,e.b0,amb,res,false));}
    e.tr=Math.sign(cwRound(e.press+e.board-before));if(e.amb&&e.g>8)e.amb=false;
  }
  cw.L=cw.L.filter(e=>e.amb||Math.abs(e.press)+Math.abs(e.board)>=.25);
}
function cwSum(k){try{const L=state?.ix?.cw?.L;if(!L?.length)return 0;return ixClamp(Math.round(L.reduce((s,e)=>s+(e[k]??0),0)),-25,25);}catch{return 0;}}
pressTone=(prev=>function(){return ixClamp(prev()+cwSum('press'),0,100);})(pressTone);
boardSatisfaction=(prev=>function(){return ixClamp(prev()+cwSum('board'),0,100);})(boardSatisfaction);
function cwWhy(e){
  const pos=e.press+e.board>=0;
  if(e.old)return pos?'respostas de antes que ainda contam a teu favor':'respostas de antes: as vitórias vão-nas fazendo esquecer';
  if(e.amb)return e.tr>0?'palavras ambiciosas e a equipa está a confirmá-las':e.tr<0?'palavras ambiciosas que os resultados estão a desmentir':'palavras ambiciosas: os jornais esperam pelos resultados';
  if(!pos)return e.tr>0?'resposta má que as vitórias vão fazendo esquecer':e.tr<0?'os jornais voltaram a lembrá-la depois das derrotas':'resposta que ainda pesa';
  return e.tr<0?'boa resposta que já pesa menos':'boa resposta';
}
function cwWordsList(max=6){
  const L=[...(state?.ix?.cw?.L??[])].reverse().slice(0,max);if(!L.length)return '';
  const ch=(v,t)=>{v=Math.round(v);return v?'<span class="'+(v>0?'g':'r')+'">'+t+' '+(v>0?'+':'')+v+'</span>':'';};
  return '<ul class="cw-words">'+L.map(e=>'<li><b>'+(e.old?'Conferências anteriores':(e.when==='pre'?'Antevisão':'Depois do jogo')+(e.opp!=null&&clubs[e.opp]?' com o '+esc(club(e.opp)):'')+' · '+shortDate(e.day))+'</b><small>'+cwWhy(e)+'</small><span class="ix-fx">'+(ch(e.press,'Imprensa')+ch(e.board,'Direção')||'<span>sem efeito agora</span>')+'</span></li>').join('')+'</ul>';
}
function cwHeatList(){
  const H=Object.entries(state?.ix?.cw?.heat??{}).filter(([,h])=>h.lvl>0);if(!H.length)return '';
  return '<p class="cw-heat">'+H.map(([id,h])=>'Clima '+(h.lvl>=3?'escaldante':h.lvl>=2?'muito quente':'quente')+' com o '+esc(club(Number(id)))).join(' · ')+' <small>(conta até ao próximo jogo entre os dois)</small></p>';
}
clubVisionPage=(prev=>function(){
  const h=prev();
  try{if(vsTab!=='imprensa'||!state?.ix?.cw)return h;
    const p=cwSum('press'),b=cwSum('board'),list=cwWordsList(8)+cwHeatList();if(!list)return h;
    const sec=vsSec('As tuas palavras','Contam agora · Imprensa '+(p>0?'+':'')+p+' · Direção '+(b>0?'+':'')+b,'<p class="muted">O que disseste nas conferências continua a contar: as respostas seguintes somam, as vitórias confirmam as palavras ambiciosas e fazem esquecer as más, as derrotas viram-nas contra ti.</p>'+list,'cw-sec');
    const i=h.lastIndexOf('</div>');return h.slice(0,i)+sec+h.slice(i);
  }catch(e){console.error(e);return h;}
})(clubVisionPage);
// ---- C8 · motivação para o jogo ----
const CW_FD=new WeakMap();
function cwMotFor(team){
  const live=state?.match;if(!live||live.friendly||live.so)return 0;
  if(![live.home,live.away].includes(state.team)||(team!==live.home&&team!==live.away))return 0;
  const cw=state.ix?.cw;if(!cw)return 0;
  const opp=live.home===state.team?live.away:live.home;
  let fd=CW_FD.get(live);if(fd==null){try{fd=fixtureDay(live);}catch{fd=-1;}CW_FD.set(live,fd);}
  let v=0;const M=cw.mot;
  if(M&&M.opp===opp&&M.day===fd)v+=team===state.team?M.me:M.them;
  v+=(cw.heat?.[opp]?.lvl??0)*.5;
  return ixClamp(v,-3,3);
}
strength=(prev=>function(team,...a){
  const r=prev(team,...a);
  try{const k=r?cwMotFor(team):0;
    if(k){const f=1+k/100;for(const key of ['organizedAttack','attackingTransition','organizedDefense','defensiveTransition'])if(Number.isFinite(r[key]))r[key]*=f;
      if(Number.isFinite(r.atk))r.atk*=f;if(Number.isFinite(r.def))r.def*=f;}}catch{}
  return r;
})(strength);
// caixa da antevisão na convocatória
function cwPreBox(next){
  const pre=cwEnsurePre(next);if(!pre)return '';
  const cw=cwS(),opp=pre.opp,q=(name,role,txt,cls)=>'<div class="cw-quote '+(cls??'')+'">'+crestBadge(opp,28)+'<div><small>'+esc(role)+' · '+esc(name)+'</small><p>«'+esc(txt)+'»</p></div></div>';
  let h=q(pre.name,'Antevisão do treinador do '+club(opp),pre.txt,pre.tone==='provoca'?'cw-prov':'');
  if(cw.reply&&cw.reply.opp===opp&&cw.reply.day===pre.day)h+=q(cw.reply.name,'Resposta às tuas palavras',cw.reply.txt,'cw-reply');
  const M=cw.mot&&cw.mot.opp===opp&&cw.mot.day===pre.day?cw.mot:{me:0,them:0},heat=cwHeatLvl(opp);
  const me=M.me+heat*.5,them=M.them+heat*.5;
  const chip=(v,name,mine)=>'<span class="'+(!v?'':(v>0)===mine?'g':'r')+'">Motivação do '+esc(name)+' '+(v?cwPct(v):'normal')+'</span>';
  h+='<p class="ix-fx cw-mot">'+chip(me,club(state.team),true)+chip(them,club(opp),false)+(heat?'<span class="r">Clima '+(heat>=3?'escaldante':heat>=2?'muito quente':'quente')+' com o '+esc(club(opp))+'</span>':'')+'</p>';
  return '<div class="cw-box">'+h+'</div>';
}
prematchPage=(prev=>function(){
  const html=prev();
  try{const next=ixNextOfficial();if(!next||!state?.coachProfileDone||unempSafe())return html;
    const box=cwPreBox(next);if(!box)return html;
    const h2='<h2>Conferência de antevisão</h2>';
    return html.includes(h2)?html.replace(h2,h2+box):html;
  }catch(e){console.error(e);return html;}
})(prematchPage);
mediaPanels=(prev=>function(game){
  const html=prev(game);
  try{if(!game||game.friendly||![game.home,game.away].includes(state.team)||!state.coachProfileDone||unempSafe())return html;
    const cp=cwPostFor(game);if(!cp)return html;
    return html+'<section class="panel cw-post"><h2>Comentário do treinador adversário</h2><div class="cw-quote'+(cp.polemic?' cw-prov':'')+'">'+crestBadge(cp.opp,34)+'<div><small>'+esc(cp.name)+' · treinador do '+esc(club(cp.opp))+'</small><p>«'+esc(cp.txt)+'»</p></div></div>'+
      (cp.polemic?'<p class="muted">As palavras dele vão dar que falar. O clima com o '+esc(club(cp.opp))+' aqueceu.</p>':'')+'</section>';
  }catch(e){console.error(e);return html;}
})(mediaPanels);
// ---- depois de cada jogo oficial: palavras, clima e sondagem ----
updateSquadConfidence=(prev=>function(live,result){
  prev(live,result);
  try{
    if(!live||live.friendly||unempSafe()||![live.home,live.away].includes(state.team)||!state.coachProfileDone)return;
    const res=result?.winner===state.team?'v':result?.winner!=null?'d':'e',opp=live.home===state.team?live.away:live.home,cw=cwS();
    cwResult(res);
    if(cw.heat[opp]){cw.heat[opp].lvl--;if(cw.heat[opp].lvl<=0)delete cw.heat[opp];}
    const my=live.home===state.team?live.a:live.b,their=live.home===state.team?live.b:live.a;
    let rival=false;try{rival=frRival(state.team,opp);}catch{}
    if(res==='d'&&(their-my>=4||rival)&&state.today-(cw.poll??0)>=21*DAY){
      cw.poll=state.today;
      const pct=ixClamp(Math.round(fansState().mood*.75+15+cwSum('press')/3+(Math.random()*10-5)),10,92);
      const s=ixState();let tail='';
      if(pct<50){s.boardMod=(s.boardMod??0)-3;tail=' Menos de metade: a direção está atenta e fica mais impaciente.';}
      else if(pct>=70){s.boardMod=(s.boardMod??0)+1;tail=' Os adeptos continuam do teu lado.';}
      pushNews({kind:'fans',mine:true,team:state.team,text:'Sondagem de um jornal depois da derrota com o '+club(opp)+' ('+my+'–'+their+'): '+pct+'% dos adeptos ainda confiam no treinador.'+tail});
    }
  }catch(e){console.error(e);}
})(updateSquadConfidence);
"""
CSS = r"""
/* ===== V5.14 · Conferências e treinadores adversários ===== */
.cw-box{display:grid;gap:8px;margin:0 0 12px}
.cw-quote{display:flex;gap:10px;align-items:flex-start;padding:8px 12px;border-radius:10px;background:#ffffff08;border-left:3px solid #9aa4b2}
.cw-quote small{display:block;color:#9aa4b2;font-size:.75rem;text-transform:uppercase;letter-spacing:.03em}
.cw-quote p{margin:2px 0 0;font-style:italic;line-height:1.4}
.cw-quote.cw-prov{border-left-color:#ff8f8f}
.cw-quote.cw-reply{border-left-color:#ffd56e;margin-left:24px}
.cw-mot{margin:0;display:flex;flex-wrap:wrap;gap:6px}
.cw-mot span:not(.g):not(.r){color:#c9d1dc}
.cw-words{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:6px}
.cw-words li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:8px 12px;border-radius:10px;background:#ffffff08}
.cw-words li b{font-weight:700}.cw-words li small{grid-column:1;color:#9aa4b2}
.cw-words li .ix-fx{grid-column:2;grid-row:1/span 2;align-self:center;display:flex;gap:6px}
.cw-heat{margin:10px 0 0;color:#ff8f8f}.cw-heat small{color:#9aa4b2}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
