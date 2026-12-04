"""V5.40 · Uma notícia no fim de cada resposta e pequenos textos nas notícias (pedidos do utilizador).
- Quando uma proposta/pedido/patrocínio/conversa/conferência fica resolvida (recusada, retirada, sem resposta, o
  jogador não quis ir, conferência terminada…), sai uma notícia nova com o desfecho (`r40Sweep`, corre em cada
  `render`); os passos pelo meio (contrapropostas, proposta final) não dão notícia. A linha amarela «↳ …» deixa de
  aparecer nessas mensagens (`n.r40===1`). Vendas, empréstimos e patrocínios assinados já tinham notícia própria
  («Oficial…», «Patrocínio fechado…»). Conferências: notícia com o resumo (perguntas, reações, como foi recebida).
  Depois de uma resposta dada no Portal, a caixa abre a notícia nova.
- Notícias só com título ganham um pequeno texto diferente do título (`nb40Gen`, guardado em `n.b40`): transferências
  oficiais, empréstimos, patrocínios fechados, treinos, rumores, sondagens, fecho do mercado, voto de confiança…
- O título já não corta nomes com abreviaturas («A. Talleres», «Emilio M. Viale»): `ibSubject` refeito.
- Jogo particular: a página do dia de jogo mostrava a conferência de antevisão do próximo jogo oficial (semanas depois);
  agora a conferência só aparece quando o jogo oficial é hoje ou amanhã."""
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
// ===== V5.40 · Notícia no fim de cada resposta + pequenos textos =====
const R40={before:null};
function r40Cap(s){s=String(s??'').trim();return s?s.charAt(0).toUpperCase()+s.slice(1):s;}
function r40Dot(s){s=String(s??'').trim();return !s||/[.!?…»]$/.test(s)?s:s+'.';}
function r40Seed(n){return Math.abs(((n?.id??0)*2654435761)|0);}
function r40Pick(arr,n,k=0){return arr[(r40Seed(n)+k)%arr.length];}
// título: não corta em abreviaturas («A. Talleres», «Emilio M. Viale»); notícias com título próprio (`subj`)
ibSubject=(prev=>function(t){
  try{const L=state?.dailyNews;if(L)for(let i=L.length-1;i>=0;i--){const n=L[i];if(n.subj&&n.text===t)return n.subj;}}catch{}
  const s=String(t??'').replace(/\s+/g,' ').trim();
  const m=s.match(/^(.{25,110}?(?:[!?:]|(?<![\s('.][A-ZÁÉÍÓÚÇ])(?<!^[A-ZÁÉÍÓÚÇ])\.))(\s|$)/);
  if(!m)return prev(t);
  return m[1].replace(/[.:]$/,'');
})(ibSubject);
// ---------- jogadores e países ----------
const NB40_ART={'Brasil':'o','Chile':'o','México':'o','Japão':'o','Uruguai':'o','Paraguai':'o','Peru':'o','Canadá':'o','Egito':'o','Luxemburgo':'o',
  'Argentina':'a','Suíça':'a','Alemanha':'a','Inglaterra':'a','Colômbia':'a','Áustria':'a','Holanda':'a','Bélgica':'a','Escócia':'a','Austrália':'a','África do Sul':'a','Índia':'a','China':'a',
  'Estados Unidos':'os','EUA':'os'};
function nb40Para(c){const a=NB40_ART[c];return 'para '+(a==='o'?'o ':a==='a'?'a ':a==='os'?'os ':'')+c;}
function nb40Em(c){const a=NB40_ART[c];return (a==='o'?'no ':a==='a'?'na ':a==='os'?'nos ':'em ')+c;}
function nb40Pos(p){return p.role==='GR'?'guarda-redes':p.role==='Avancado'?'avançado':'defesa/médio';}
function nb40Who(p){return 'O '+nb40Pos(p)+' de '+p.age+' anos';}
function nb40Avg(p){const m=p?.mr;return m&&typeof m==='object'&&m.n?m.s/m.n:null;}
function nb40Stats(p){
  const j=p.gamesPlayed??0,g=p.goals??0,a=p.assists??0,av=nb40Avg(p);
  if(j>=3){
    if(p.role==='GR')return 'Esta época leva '+j+' jogos'+(av?', com nota média de '+av.toFixed(1).replace('.',','):'')+'.';
    return 'Esta época leva '+g+(g===1?' golo':' golos')+(a?' e '+a+(a===1?' assistência':' assistências'):'')+' em '+j+' jogos.';
  }
  let s=3;try{s=Math.round(starsFromRating(p.rating));}catch{}
  if(p.age>=34&&s>=3)return 'Aos '+p.age+' anos, continua a jogar a bom nível.';
  if(p.age<=21)return s>=3?'É um dos jovens mais promissores da modalidade.':'É uma aposta para o futuro.';
  return s>=5?'É um dos melhores jogadores do mundo na posição.':s>=4?'É um jogador de primeira linha.':s>=3?'É um jogador de qualidade, habituado a jogar a bom nível.':'É um jogador de rotação, útil para dar profundidade ao plantel.';
}
function nb40Team(nm){for(const k in clubs){const i=Number(k);if(clubs[i]&&club(i)===nm)return i;}return null;}
function nb40Ctry(id){try{return countries[clubs[id].country]??'';}catch{return '';}}
function nb40Money(txt){return Number(String(txt??'').replace(/[^\d]/g,''))||0;}
function nb40NextWindow(){const m=new Date(state.today).getUTCMonth();return m>=6&&m<=11?'2 de janeiro':'1 de agosto';}
function nb40Rest(n){
  const t=String(n.text??'').replace(/\s+/g,' ').trim(),sub=ibSubject(n.text);
  const rx=new RegExp('^'+sub.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/ /g,'\\s+'));
  const m=t.match(rx);return m?t.slice(m[0].length).replace(/^[.:!?]?\s*/,''):t;
}
// ---------- pequeno texto de cada notícia ----------
function nb40Gen(n){
  if(!n||n.r40src||n.ap||n.jr||n.ix!=null)return '';
  const t=String(n.text??'').replace(/\s+/g,' ').trim(),me=state.team,mine=club(me);
  const pl=state.players[n.pid];
  let m;
  // transferência entre clubes
  if((m=t.match(/^Oficial: (.+?) troca o (.+?) pelo (.+?) por (.+?)\.$/))){
    const [,nm,A,B,F]=m,a=nb40Team(A),b=nb40Team(B);
    const p=(b!=null?state.players.find(x=>x.name===nm&&x.team===b):null)??state.players.find(x=>x.name===nm)??pl;
    const ca=a!=null?nb40Ctry(a):'',cb=b!=null?nb40Ctry(b):'';
    const who=p?nb40Who(p):nm;
    const s1=cb&&ca&&ca!==cb?who+' muda-se '+nb40Para(cb)+'.':cb?who+' continua a jogar '+nb40Em(cb)+', mas com outras cores.':who+' começa uma nova etapa na carreira.';
    const fee=nb40Money(F);
    const s3=A===mine?r40Pick(['A venda reforça as contas do clube.','O dinheiro da venda entra já nas contas do clube.'],n):
      fee>=100000?'É um dos negócios mais altos do mercado.':fee>=25000?r40Pick(['Um negócio de valor médio para a modalidade.','O '+A+' fica com uma boa compensação pela saída.'],n):
      fee<=3000?'Um valor quase simbólico pela transferência.':r40Pick(['O '+A+' recebe uma compensação modesta pela saída.','Um negócio de valor baixo, como é habitual na modalidade.'],n);
    return s1+' '+(p?nb40Stats(p)+' ':'')+s3;
  }
  // reforço do teu clube
  if(pl&&/^Oficial: .+ é reforço do /.test(t)){
    return nb40Who(pl)+' junta-se ao plantel e já pode ser utilizado. '+nb40Stats(pl)+' '+r40Pick(['Os adeptos esperam que seja uma ajuda imediata.','A equipa técnica conta com ele para acrescentar qualidade ao grupo.'],n);
  }
  // empréstimos
  if(pl&&(m=t.match(/^Oficial: .+ vai emprestado ao (.+?) até ao fim da época/))){
    const b=nb40Team(m[1]),c=b!=null?nb40Ctry(b):'';
    return nb40Who(pl)+' vai ganhar minutos'+(c&&c!==nb40Ctry(me)?' '+nb40Em(c):' noutro clube')+' e regressa no fim da época, a 30/06/'+(state.year+1)+'. '+r40Pick(['A ideia é que volte mais rodado.','Jogar com regularidade é o que mais precisa nesta fase.'],n);
  }
  if(pl&&/^Oficial: .+ chega por empréstimo do /.test(t)){
    return nb40Who(pl)+' reforça o plantel até 30/06/'+(state.year+1)+'. '+nb40Stats(pl);
  }
  // patrocínio fechado (o teu clube)
  if((m=t.match(/^Patrocínio fechado: (.+?) fica com o patrocínio (da camisola|dos calções|de uma placa no pavilhão)\. (.+?) por época até (\S+?)(?:, com (.+?) se formos campeões e (.+?) por cada taça ganha)?\.$/))){
    const [,co,what,val,season,bt,bc]=m;
    const where=what==='da camisola'?'na camisola':what==='dos calções'?'nos calções':'numa placa do pavilhão';
    return 'A marca '+co+' passa a estar '+where+' do '+mine+' até ao fim da época '+season+'. O contrato rende '+val+' por época'+(bt?', mais '+bt+' se formos campeões e '+bc+' por cada taça ganha':'')+
      '. O dinheiro entra em dez prestações, de setembro a junho.';
  }
  // patrocínio fechado (outro clube)
  if((m=t.match(/^(.+?) fecha o patrocínio (da camisola|dos calções) com (.+?): (.+?) por época, até (\S+?)\.$/))){
    const [,cl,what,co,val,season]=m,id=nb40Team(cl),c=id!=null?nb40Ctry(id):'';
    return 'A marca '+co+' vai estar '+(what==='da camisola'?'na camisola':'nos calções')+' do '+cl+' até '+season+'. O contrato vale '+val+' por época'+
      (nb40Money(val)>=50000?', um dos maiores do hóquei'+(c?' '+nb40Em(c):'')+'.':'.');
  }
  // treinos
  if(pl&&n.kind==='training'){
    const tit=(state.lineup??[]).includes(pl.id);
    if(/esteve em destaque/.test(t))return nb40Who(pl)+(tit?' continua a mostrar porque é titular.':' quer ganhar um lugar no cinco inicial.')+' '+r40Pick(['A equipa técnica gostou da intensidade e da concentração.','Foi dos mais rápidos nos exercícios de transição.','Esteve certeiro nos exercícios de finalização.'],n);
    if(/elogiou a atitude/.test(t))return (pl.age>=28?'Chegou cedo, trabalhou forte e ajudou os colegas mais novos. É este o compromisso que a equipa técnica quer ver em todo o plantel.':'Aos '+pl.age+' anos, mostra vontade de aprender e de ganhar espaço no plantel. A equipa técnica gosta do que vê.');
    if(/Treino intenso/.test(t))return 'A sessão foi exigente para todo o grupo. '+pl.name+' ficou mais tempo a trabalhar '+(pl.role==='GR'?'com o treinador de guarda-redes':pl.role==='Avancado'?'o remate':'a saída de bola')+', a pedido da equipa técnica.';
  }
  // a partir daqui só para notícias que ficavam só com o título
  if(nb40Rest(n))return '';
  if(/^Falta uma semana para o fecho do mercado/.test(t))return 'Os clubes aceleram as negociações e quem tem jogadores a mais tenta despachá-los. Depois do fecho, o mercado só volta a abrir a '+nb40NextWindow()+'.';
  if(/^Último dia do mercado/.test(t))return 'Até ao fim do dia ainda se podem fechar negócios. Depois, os plantéis ficam como estão até '+nb40NextWindow()+'.';
  if(/^Voto de confiança/.test(t))return 'A direção continua contigo, mas a paciência tem limites. Se os resultados não aparecerem, o passo seguinte é o último aviso.';
  if(pl&&/^Sondagem de um jornal: .+ no cinco inicial/.test(t))return nb40Who(pl)+' tem o apoio das bancadas. '+nb40Stats(pl)+' Os adeptos vão estar atentos às próximas escolhas.';
  if(pl&&/ignoraste a sondagem/.test(t))return pl.name+' continuou fora do cinco inicial e a paciência das bancadas baixou. Os próximos resultados vão pesar ainda mais.';
  if(pl&&n.kind==='rumour')return nb40Who(pl)+' está a ser observado. '+nb40Stats(pl)+' Para já, não há nenhuma proposta formal.';
  if(pl)return nb40Who(pl)+(pl.team&&clubs[pl.team]?' joga no '+club(pl.team):'')+'. '+nb40Stats(pl);
  return '';
}
pushNews=(prev=>function(item){
  const n=prev(item);
  try{if(n&&n.id===state.newsSeq&&n.b40==null)n.b40=nb40Gen(n)||'';}catch(e){console.error(e);n.b40='';}
  return n;
})(pushNews);
// ---------- desfecho das respostas ----------
function r40Outcome(n){
  if(n.answered)return n.answered;
  if(n.ofLink){const o=ofFor(n);if(!o||o.status==='open'||o.status==='final')return null;return n.outcome||ofOutcomeText(o)||'A proposta terminou.';}
  if(n.lnLink){const o=lnFor(n);if(!o||o.status==='open')return null;return n.outcome||'O pedido terminou.';}
  if(n.kind==='sp7'){const o=sp7Find(n.sp7);if(o&&o.st==='open')return null;return n.outcome||o?.out||'A proposta terminou.';}
  return n.outcome??null;
}
function r40Art(id){try{return (jrFem(id)?'a ':'o ')+club(id);}catch{return 'o '+club(id);}}
function r40Verdict(rs){const k=rs.length,g=rs.filter(x=>x.good).length;return !k?0:g/k>=.7?1:g/k<=.3?-1:0;}
function r40Conf(n,s){
  const v=r40Verdict(s.results),ctx=s.ctx??{},opp=ctx.opp!=null&&clubs[ctx.opp]?r40Art(ctx.opp):null,k=s.kind,N=s.results.length;
  const reac=[...new Set(s.results.flatMap(x=>r40Dot(ixFill(x.t,ctx)).match(/[^.!?]+[.!?»]+/g)??[]).map(x=>x.trim()))].join(' ');
  const close=['No geral, as tuas palavras não caíram bem.','No geral, as reações ficaram divididas.','No geral, as tuas palavras foram bem recebidas.'][v+1];
  const q=N+(N===1?' pergunta':' perguntas');
  let subj,intro='';
  if(k==='press_ap'){subj=['A imprensa não gostou da apresentação do novo treinador','A apresentação do novo treinador deixou a imprensa dividida','A imprensa gostou da apresentação do novo treinador'][v+1];intro='Na conferência de apresentação respondeste a '+q+' dos jornalistas.';}
  else if(k==='press_pre'){const g=opp?' do jogo com '+opp:'';subj=['A imprensa não gostou da antevisão'+g,'A antevisão'+g+' deixou a imprensa dividida','A imprensa gostou da antevisão'+g][v+1];intro='Na conferência de antevisão respondeste a '+q+'.';}
  else if(k==='press_post'){const g=opp?' depois do jogo com '+opp:' depois do jogo';subj=['A imprensa não gostou das declarações'+g,'As declarações'+g+' deixaram a imprensa dividida','A imprensa gostou das declarações'+g][v+1];intro='Na conferência depois do jogo respondeste a '+q+'.';}
  else if(k==='board'){subj=['A reunião com a direção correu mal','A reunião com a direção ficou a meio termo','A reunião com a direção correu bem'][v+1];intro='A direção ouviu as tuas respostas.';}
  else{const p=state.players[ctx.pid??n.pid];subj=(p?'A conversa com '+p.name:'A conversa')+[' correu mal',' ficou a meio termo',' correu bem'][v+1];}
  return {kind:n.kind,team:n.team??state.team,pid:k==='player'?n.pid:null,subj,body:(intro?intro+' ':'')+reac+' '+close};
}
function r40Build(n,out){
  const p=state.players[n.pid],P=p?.name??'o jogador',inClub=p&&p.team===state.team;
  if(n.ofLink){const o=ofFor(n);if(!o)return null;const S=club(o.suitor),R={kind:'transfer',team:o.suitor,pid:o.pid};
    const fee='O '+S+' oferecia '+cash(o.fee)+'.',stay=inClub?' '+P+' continua no clube.':'';
    if(o.status==='accepted')return false;
    if(o.status==='refused'){const r=String(o.r40msg??'').replace(/^Proposta recusada\.\s*/,'').trim();return {...R,subj:'Recusaste a proposta do '+S+' por '+P,body:fee+(r?' '+r:stay)};}
    if(o.status==='expired')return {...R,subj:'A proposta do '+S+' por '+P+' acabou sem resposta',body:fee+stay};
    if(o.status==='playerNo'){const t=String(n.outcome??''),i=t.indexOf(': ');return {...R,subj:P+' recusou mudar-se para o '+S,body:(i>0?r40Cap(t.slice(i+2)):'O negócio caiu.')+' '+fee};}
    if(o.status==='withdrawn'){const last=o.log?.[o.log.length-1]??'',why=last.includes(':')?last.split(':').slice(1).join(':').trim():last.replace(' · ',' e ');
      return {...R,subj:'O '+S+' retirou a proposta por '+P,body:(why?r40Dot(r40Cap(why))+' ':'')+fee+stay};}
    return {...R,subj:'A proposta do '+S+' por '+P+' terminou',body:r40Dot(out)+stay};
  }
  if(n.lnLink){const o=lnFor(n);if(!o)return null;const B=club(o.borrower),R={kind:'transfer',team:o.borrower,pid:o.pid};
    const cond='O '+B+' queria-o até ao fim da época e pagava '+o.share+'% do salário.';
    if(o.status==='accepted')return false;
    if(o.status==='refused'){let it={};try{it=lnInterest(o);}catch{}return {...R,subj:'Recusaste emprestar '+P+' ao '+B,body:cond+(it.lvl==='yes'?' '+P+' queria ir e ficou desagradado.':inClub?' '+P+' continua no plantel.':'')};}
    if(o.status==='playerNo'){const t=String(n.outcome??''),i=t.indexOf(': ');return {...R,subj:P+' recusou ir emprestado para o '+B,body:(i>0?r40Dot(r40Cap(t.slice(i+2))):'O empréstimo caiu.')+' '+cond};}
    return {...R,subj:'O pedido de empréstimo do '+B+' por '+P+' acabou sem resposta',body:cond+(inClub?' '+P+' continua no plantel.':'')};
  }
  if(n.kind==='sp7'){const o=sp7Find(n.sp7);if(o?.st==='ok'||/^Assinaste com /.test(out))return false;
    const co=o?.co??'A empresa',where=o?(o.slot==='b'?'uma placa do pavilhão':o.slot==='shirt'?'a camisola':'os calções'):'o patrocínio';
    const val=o?'A proposta era de '+cash(o.th)+' por época para '+where+'.':'';
    let subj,extra='';
    const free=o?(o.slot==='b'?'A placa continua disponível para outra empresa.':o.slot==='shirt'?'O lugar na camisola continua disponível para outra empresa.':'O lugar nos calções continua disponível para outra empresa.'):'';
    if(/^Recusaste/.test(out)){subj='Patrocínio recusado · '+co;extra='Disseste não à marca '+co+'. '+free;}
    else if(/^Desististe/.test(out)){subj='Desististe do patrocínio · '+co;extra='A negociação não chegou a acordo. '+free;}
    else if(/retirou a proposta/.test(out)){subj=co+' retirou a proposta de patrocínio';extra='Pediste demasiado e a empresa preferiu sair da negociação.';}
    else if(/sem resposta/.test(out)){subj='Proposta de patrocínio sem resposta · '+co;extra='A empresa vai procurar outro clube.';}
    else{subj='Proposta de patrocínio sem efeito · '+co;extra=r40Dot(out);}
    return {kind:'sp7n',team:n.team,subj,body:val+(extra?' '+extra:'')};
  }
  if(n.ix!=null){const s=ixFind(n.ix);if(s&&s.done&&s.results?.length)return r40Conf(n,s);
    if(/^Não foste à conferência/.test(out)){const g=String(n.text??'').match(/ com o (.+?)\. /);
      return {kind:n.kind,team:n.team??state.team,subj:'Faltaste à conferência de antevisão'+(g?' do jogo com '+(()=>{const id=nb40Team(g[1]);return id!=null?r40Art(id):'o '+g[1];})():''),
        body:r40Pick(['Os jornalistas ficaram à espera na sala de imprensa e o lugar do treinador ficou vazio.','A sala de imprensa estava cheia, mas o treinador não apareceu. Os jornalistas falaram com outros elementos do clube.'],n)};}
  }
  if(n.intId!=null){let it=null;try{it=rmList().find(i=>i.id===n.intId);}catch{}
    const X=it&&clubs[it.suitor]?club(it.suitor):'clube interessado',R={kind:n.kind,team:it?.suitor??n.team,pid:n.pid};
    const rest=String(out).replace(/^[^.]+\.\s*/,'');
    if(/retira-se/.test(out))return {...R,subj:'O '+X+' desiste de '+P,body:'Disseste que '+P+' não está à venda. '+rest};
    if(/^Disseste que ouves propostas/.test(out))return {...R,subj:P+' fica disponível para ouvir propostas',body:'O '+X+' vai apresentar proposta '+(/logo que o mercado abrir/.test(out)?'logo que o mercado abrir':'nos próximos dias')+'. A proposta chega à tua caixa de correio.'};
    if(/^Sem comentários/.test(out))return {...R,subj:'Não comentaste o interesse do '+X+' em '+P,body:'O '+X+' pode avançar com uma proposta ou desistir. Vais saber pelas notícias.'};
    if(/^Sem resposta/.test(out))return {...R,subj:'O rumor sobre '+P+' continua a circular',body:'Não respondeste aos jornalistas. O '+X+' pode avançar com uma proposta ou desistir.'};
  }
  return null;
}
function r40Gen(n,out){
  const sub=ibSubject(n.text),o=String(out??'').trim(),m=o.match(/^(.{8,90}?[.!?])(\s|$)/),first=m?m[1]:o;
  const rest=m?o.slice(m[0].length).trim():'';
  const subj=(sub+' · '+first.replace(/[.]$/,'')).length<=120?sub+' · '+first.replace(/[.]$/,''):sub;
  let body=subj===sub?o:rest;
  const p=state.players[n.pid];
  if(!body&&p)try{body=nb40Who(p)+(p.team&&clubs[p.team]?' joga no '+club(p.team):'')+'. '+nb40Stats(p);}catch{}
  return {kind:n.kind,team:n.team,pid:n.pid,subj,body:body||''};
}
function r40Sweep(){
  const L=state?.dailyNews;if(!L)return;
  if(!state.r40){state.r40=1;for(const n of L){try{if(r40Outcome(n))n.r40=2;}catch{}}return;}
  for(const n of [...L]){
    if(n.r40||n.r40src)continue;
    if(!(n.answered||n.outcome||n.ofLink||n.lnLink||n.kind==='sp7'||n.ix!=null))continue;
    let out;try{out=r40Outcome(n);}catch{continue;}
    if(!out)continue;
    n.r40=1;
    let r;try{r=r40Build(n,out);}catch(e){console.error(e);r=null;}
    if(r===false)continue;
    if(!r)r=r40Gen(n,out);
    if(!n.outcome&&(n.ofLink||n.lnLink))n.outcome=out; // assim a V4.16 não junta a notícia nova à original
    const text=r40Dot(r.subj)+(r.body?' '+r.body:'');
    pushNews({kind:r.kind??n.kind,mine:true,team:r.team??n.team,pid:r.pid??undefined,subj:r.subj,text,r40src:n.id,b40:''});
  }
}
ofRefuse=(prev=>function(o){const r=prev(o);try{o.r40msg=r;}catch{}return r;})(ofRefuse);
// sem a linha amarela quando o desfecho já saiu numa notícia
newsButtons=(prev=>function(n){
  const h=prev(n);
  try{if(n?.r40===1&&typeof h==='string')return h.replace(/<p class="news-answer">[\s\S]*?<\/p>/g,'');}catch{}
  return h;
})(newsButtons);
// depois de responder no Portal, abre a notícia nova
// (no pointerdown: alguns botões tratam o clique antes deste código)
function r40Mark(e){
  try{if(typeof state==='undefined'||!state)return;
    R40.sel=null;
    R40.before=e.target.closest?.('.ib-read,.ib-feed,#of39Ov,.sp7-ng,#sp7Ov,.ix-overlay,.pc-ov')?(state.newsSeq??0):null;}catch{}
}
window.addEventListener('pointerdown',r40Mark,true);
window.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' ')r40Mark(e);},true);
render=(prev=>function(...a){
  try{if(typeof state!=='undefined'&&state&&state.dailyNews){
    r40Sweep();
    if(R40.before!=null){const b=R40.before;R40.before=null;
      const nw=state.dailyNews.filter(x=>x.id>b&&x.mine&&!x.actions&&!x.ofLink&&!x.lnLink&&x.kind!=='sp7'&&x.ix==null);
      if(nw.length){R40.sel=nw[nw.length-1].id;R40.until=Date.now()+1500;}}
    // outras partes do jogo voltam às mensagens logo a seguir: a notícia nova fica escolhida
    if(R40.sel!=null){if(Date.now()>R40.until)R40.sel=null;else if(tab===tabs[0]&&!playerPageId){ibSel='n'+R40.sel;ibUserPick=true;}}
  }}catch(e){console.error(e);}
  return prev.apply(this,a);
})(render);
// texto da notícia aberta
renderView=(prev=>function(){
  prev();
  try{
    const el=document.querySelector('.ib-read[data-ib-open]');if(!el)return;
    const n=(state.dailyNews??[]).find(x=>x.id===Number(el.dataset.ibOpen));if(!n)return;
    if(n.b40==null){try{n.b40=nb40Gen(n)||'';}catch{n.b40='';}}
    if(!n.b40)return;
    const body=el.querySelector('.ib-body');if(!body)return;
    let p=body.querySelector(':scope > p:not(.news-answer)');
    if(!p){p=document.createElement('p');body.prepend(p);}
    p.textContent=n.b40;
  }catch(e){console.error(e);}
})(renderView);
"""

# jogo particular: a conferência de antevisão do próximo jogo oficial aparecia na página do particular (pedido do utilizador)
once("if(!next||!state?.coachProfileDone)return html;",
     "if(!next||!state?.coachProfileDone)return html;\n  try{if(fixtureDay(next)-state.today>DAY)return html;}catch{}", "conf-particular")
once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
