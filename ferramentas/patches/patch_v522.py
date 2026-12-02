"""V5.22 · Dia de jogo em passos, como no FM (pedido do utilizador com imagens): «quando carregas em jogo, vai direto para
as táticas para escolher quem joga; depois de escolheres a equipa e carregar para jogar aparece um painel com o resumo
das equipas; quando tens a equipa pronta, falas com o plantel».
1. JOGO abre a Tática (escolher quem joga) com a barra «Dia de jogo» e «Continuar ▶».
2. Ficha de jogo oficial: ao centro as duas equipas (números, capitão C, cinco inicial e suplentes), competição, data,
   hora, pavilhão e árbitros; à esquerda as notas do adjunto sobre o adversário (estilo, forma, jogadores perigosos,
   ausências); à direita as odds e a imprensa (conferência de antevisão, enquanto não passa para as notícias).
   O cinco e os suplentes do adversário mostrados são mesmo os que jogam.
3. Balneário: os teus jogadores em cartões à volta (número, posição e estado: Motivado, Confiante, Sereno, Nervoso,
   Descontraído a mais, Desmotivado, Irritado — tirado de coisas reais: jogo grande, idade, confiança, moral, forma,
   felicidade, adversário mais fraco, disciplina, liderança), frases ao centro e depois a reação de cada um.
   O estado conta só nesse jogo (Motivado +2%, Confiante +1%, Nervoso/Descontraído/Desmotivado −2%, Irritado −3%):
   «cada palestra, cada efeito» — a palestra deixa de mexer na confiança para os jogos seguintes.
4. Ao intervalo o mesmo balneário: o estado muda com o resultado e há nova palestra para a 2.ª parte (sem efeito depois do jogo).
JOGO carregado outra vez também avança para o passo seguinte."""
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
// ===== V5.22 · Dia de jogo em passos: Tática → Ficha de jogo oficial → Balneário =====
const PM22={on:false,key:null,step:'tatica',sheet:null,st:null,why:null,talk:null};
function pm22Friendly(){try{return typeof friendlyToday==='function'?friendlyToday():null;}catch{return null;}}
function pm22Next(){
  const f=pm22Friendly();if(f)return friendlyFixture(f);
  try{return managedFixtures()[0]??null;}catch{return null;}
}
function pm22Key(n){return n?[state.year,state.today,n.home,n.away,n.label].join('|'):'';}
function pm22Sync(){
  const n=pm22Next(),k=pm22Key(n);
  if(PM22.key!==k)Object.assign(PM22,{on:false,key:k,step:'tatica',sheet:null,st:null,why:null,talk:null});
  return n;
}
function pm22Day(n){try{return fixtureDay(n);}catch{return healthDay();}}
function pm22OnTactics(){return PM22.on&&tab==='Tática'&&!state.match&&!state.matchSummary&&!prematchOpen&&!playerPageOpen();}
function pm22Bar(n,step){
  const S=[['tatica','Tática'],['ficha','Ficha de jogo'],['balneario','Balneário']],i=S.findIndex(s=>s[0]===step);
  const steps=S.map(([k,l],j)=>'<button type="button" data-pm22="'+k+'" class="'+(j===i?'on':j<i?'done':'')+'"><b>'+(j<i?'✓':j+1)+'</b>'+l+'</button>').join('<i>›</i>');
  let ko='';try{ko=n.friendly?'18:00':kickoff(n)??'';}catch{}
  const game='<div class="pm22-game">'+crestBadge(n.home,28)+'<span>'+esc(club(n.home))+' <em>×</em> '+esc(club(n.away))+'</span>'+crestBadge(n.away,28)+
    '<small>'+esc(n.friendly?'Jogo particular':n.label)+(ko?' · '+esc(ko):'')+'</small></div>';
  const go=step==='balneario'?'<button id="pmStart" class="primary pm-start pm22-go">Começar o jogo ▶</button>':'<button type="button" class="primary pm22-go" data-pm22="next">Continuar ▶</button>';
  return '<div class="pm22-bar"><span class="pm22-kick">Dia de jogo</span><nav class="pm22-steps">'+steps+'</nav>'+game+go+'</div>';
}
// ---------- equipas da ficha (as mesmas que vão jogar) ----------
function pm22Line(team,day,ex){
  const five=selection(team,day,ex).map(p=>p?.id).filter(x=>x!=null);
  const called=matchSquad(squad(team),five,team===state.team?state.bench:[],day,ex);
  return {team,five,called};
}
function pm22Ex(n){return new Set([...squad(n.home),...squad(n.away)].filter(p=>{try{return bannedFor(p,n.label);}catch{return false;}}).map(p=>p.id));}
function pm22Sheet(n){
  const day=pm22Day(n),ex=pm22Ex(n),opp=n.home===state.team?n.away:n.home;
  if(!PM22.sheet||PM22.sheet.key!==PM22.key)PM22.sheet={key:PM22.key,opp:pm22Line(opp,day,ex)};
  return {opp:PM22.sheet.opp,mine:pm22Line(state.team,day,ex),day};
}
function pm22Captain(team,ids){
  const c=state.leadership?.[team]?.captain;if(c!=null&&ids.includes(c))return c;
  return ids.map(id=>state.players[id]).filter(p=>p&&p.role!=='GR').sort((a,b)=>attrOf(b,'Liderança',10)-attrOf(a,'Liderança',10)||(b.age??0)-(a.age??0))[0]?.id;
}
const PM22_POS={GR:'GR',DefesaMedio:'D/M',Avancado:'AV'};
function pm22TeamSheet(L){
  const cap=pm22Captain(L.team,L.called);
  const row=id=>{const p=state.players[id];if(!p)return '';
    return '<li><span class="n">'+(p.shirt??'')+'</span><span class="nm">'+playerLink(p)+(id===cap?' <b class="pm22-c" title="Capitão">C</b>':'')+'</span><small>'+(PM22_POS[p.role]??'')+'</small></li>';};
  const bench=L.called.filter(id=>!L.five.includes(id));
  return '<div class="pm22-ts'+(L.team===state.team?' mine':'')+'"><h4>'+crestBadge(L.team,34)+'<span>'+esc(club(L.team))+'</span></h4>'+
    '<h6>Cinco inicial</h6><ul>'+L.five.map(row).join('')+'</ul><h6>Suplentes</h6><ul>'+(bench.map(row).join('')||'<li class="muted">—</li>')+'</ul></div>';
}
// ---------- notas do adjunto ----------
function pm22Recent(team,k=5){
  const seen=new Set(),out=[];
  let all=[];try{all=gsAll();}catch{all=state.games??[];}
  for(const g of all){
    if(!g||g.friendly||![g.home,g.away].includes(team)||!isPlayed(g))continue;
    const key=gsKey(g);if(seen.has(key))continue;seen.add(key);
    let d=0;try{d=fixtureDay(g);}catch{}
    out.push([d,g]);
  }
  return out.sort((a,b)=>b[0]-a[0]).slice(0,k).map(x=>x[1]);
}
function pm22Absent(team,day,label){
  const li=[];
  for(const p of squad(team).filter(p=>!p.retired)){
    try{
      if(injuredOn(p,day))li.push([0,p,'lesionado']);
      else if(bannedFor(p,label))li.push([1,p,'castigado']);
      else if(returningOn(p,day))li.push([2,p,'em dúvida']);
    }catch{}
  }
  return li.sort((a,b)=>a[0]-b[0]||b[1].rating-a[1].rating);
}
function pm22Notes(n,opp,day,L){
  const out=[];
  try{
    const st=coachStyle(opp),co=clubCoach(opp),sys=attackSystems[st.plan?.organizedAttack]?.label;
    out.push('<div class="pm22-nb"><h5>Como joga</h5><p>'+(co?'<b>'+esc(((co.first??'')+' '+(co.last??'')).trim())+'</b> · ':'')+esc(st.label)+(sys?' · '+esc(sys):'')+'</p>'+(st.hint?'<p class="muted">'+esc(st.hint)+'</p>':'')+'</div>');
  }catch{}
  const rec=pm22Recent(opp);
  if(rec.length)out.push('<div class="pm22-nb"><h5>Últimos jogos</h5><div class="pm22-form">'+rec.map(g=>{
    const me=g.home===opp,r=g.winner==null?'e':g.winner===opp?'v':'d',other=me?g.away:g.home;
    return '<span class="'+r+'" title="'+esc(club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+' · '+g.label)+'"><b>'+r.toUpperCase()+'</b>'+crestBadge(other,18)+'<small>'+(me?g.a+'–'+g.b:g.b+'–'+g.a)+'</small></span>';}).join('')+'</div></div>');
  const avail=L.called.map(id=>state.players[id]).filter(p=>p&&p.role!=='GR');
  const dang=avail.sort((a,b)=>(b.goals??0)-(a.goals??0)||b.rating-a.rating).slice(0,3);
  if(dang.length)out.push('<div class="pm22-nb"><h5>A vigiar</h5><ul>'+dang.map(p=>'<li>'+playerLink(p)+' <small>'+(PM22_POS[p.role]??'')+' · '+(p.goals??0)+' golo'+((p.goals??0)===1?'':'s')+'</small></li>').join('')+'</ul></div>');
  const ab=t=>{const li=pm22Absent(t,day,n.label);return li.length?li.slice(0,4).map(([k,p,w])=>'<li><i class="k'+k+'">'+(k===0?'+':k===1?'■':'?')+'</i>'+playerLink(p)+' <small>'+w+'</small></li>').join(''):'<li class="muted">Ninguém</li>';};
  out.push('<div class="pm22-nb"><h5>Ausências</h5><div class="pm22-ab"><div><small>'+esc(club(opp))+'</small><ul>'+ab(opp)+'</ul></div><div><small>'+esc(club(state.team))+'</small><ul>'+ab(state.team)+'</ul></div></div></div>');
  let tip='';try{const d=clubStarValue(state.team)-clubStarValue(opp);
    tip=d>=1?'Somos favoritos. O maior perigo é entrarmos a achar que o jogo está ganho.':d<=-1?'Eles são mais fortes. Paciência, organização e aproveitar as transições.':'Jogo equilibrado. Os pormenores vão decidir: bolas paradas e disciplina.';}catch{}
  if(tip)out.push('<p class="pm22-tip">'+esc(tip)+'</p>');
  return out.join('');
}
// ---------- página: ficha de jogo oficial ----------
function pm22Ficha(n,old){
  const {opp:L2,mine:L1,day}=pm22Sheet(n),opp=L2.team;
  const H=n.home===state.team?L1:L2,A=n.home===state.team?L2:L1;
  let ko='';try{ko=n.friendly?'18:00':kickoff(n)??'';}catch{}
  let venue='';try{const v=gameVenue(n);venue=v?.name??('Pavilhão de '+(v?.city??'—'));}catch{}
  let refs='';try{const r=typeof gameReferees==='function'?gameReferees(n):null;if(r)refs=r.map(x=>esc(x[1])).join(' e ')+refTag(r);}catch{}
  let date='';try{date=n.friendly?shortDate(n.day):matchDate(n);}catch{}
  const meta=[esc(n.friendly?'Jogo particular':n.label)+(n.stage?' · '+esc(n.stage):''),esc(date)+(ko?' · '+esc(ko):''),venue?'🏟 '+esc(venue):'',refs?'Árbitros · '+refs:''].filter(Boolean).map(x=>'<span>'+x+'</span>').join('');
  const centre='<section class="panel pm22-sheet"><h2>Ficha de jogo oficial</h2><div class="pm22-meta">'+meta+'</div><div class="pm22-ts2">'+pm22TeamSheet(H)+'<div class="pm22-vs">VS</div>'+pm22TeamSheet(A)+'</div></section>';
  const left='<section class="panel pm22-notes"><h2>Notas do adjunto</h2>'+pm22Notes(n,opp,day,L2)+'</section>';
  let odds='';
  if(!n.friendly)try{const [o1,ox,o2]=jrOdds(n);odds='<section class="panel pm22-odds"><h2>Odds</h2><div class="pmf-odds"><span><small>'+esc(club(n.home))+'</small><b>'+o1+'</b></span><span><small>Empate</small><b>'+ox+'</b></span><span><small>'+esc(club(n.away))+'</small><b>'+o2+'</b></span></div></section>';}catch{}
  let press='';
  try{const tpl=document.createElement('template');tpl.innerHTML=old;const s=tpl.content.querySelector('.ix-press');if(s){s.classList.add('pm22-press');press=s.outerHTML.replace('<h2>Conferência de antevisão</h2>','<h2>Imprensa</h2><h5 class="pm22-sub">Conferência de antevisão</h5>');}}catch(e){console.error(e);}
  if(!press)press='<section class="panel pm22-press"><h2>Imprensa</h2><p class="muted">'+(n.friendly?'Jogo particular: não há conferência de imprensa.':'Sem conferência neste jogo.')+'</p></section>';
  return '<div class="fx-page pm-page pm22-page">'+pm22Bar(n,'ficha')+'<div class="pm22-grid"><div class="pm22-col">'+left+'</div><div class="pm22-col">'+centre+'</div><div class="pm22-col">'+odds+press+'</div></div></div>';
}
// ---------- balneário: estado de cada jogador ----------
const LR_ST={motivado:['Motivado','g',2],confiante:['Confiante','g',1],sereno:['Sereno','n',0],nervoso:['Nervoso','y',-2],descontraido:['Descontraído a mais','y',-2],desmotivado:['Desmotivado','r',-2],irritado:['Irritado','r',-3]};
function lrRnd(seed){let s=0;for(const ch of String(seed))s=(Math.imul(s,31)+ch.charCodeAt(0))|0;s>>>=0;return ()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296;};}
function lrCtx(n){
  const opp=n.home===state.team?n.away:n.home;let diff=0,rival=false,big=false;
  try{diff=clubStarValue(state.team)-clubStarValue(opp);}catch{}
  try{rival=frRival(state.team,opp);}catch{}
  if(!n.friendly){big=!!n.knockout||/final/i.test(n.stage??'')||/Supertaça|Elite Cup/i.test(n.label??'')||rival;try{if(clubStarValue(opp)>=4.5&&diff<=.5)big=true;}catch{}}
  return {opp,diff,big,rival,friendly:!!n.friendly};
}
function lrState(p,ctx,r){
  const conf=p.confidence??70,mor=moraleOf(p),form=playerForm(p),age=p.age??25;
  const conc=attrOf(p,'Concentração',10),disc=attrOf(p,'Disciplina',10),lead=attrOf(p,'Liderança',10);
  let hap=60;try{hap=hapOf(p).s;}catch{}
  const W={nervoso:[],descontraido:[],desmotivado:[],confiante:[],motivado:[]},S={nervoso:0,descontraido:0,desmotivado:0,confiante:0,motivado:0};
  const add=(k,v,why)=>{S[k]+=v;if(why&&v>0)W[k].push(why);};
  if(ctx.big)add('nervoso',1.4,'Jogo grande');
  if(age<=21)add('nervoso',ctx.big?1.2:.7,'Jovem');
  if(conf<58)add('nervoso',1,'Pouca confiança');
  if(conc<=8)add('nervoso',.6,'Pouca concentração');
  if(lead>=14)S.nervoso-=1;if(age>=30)S.nervoso-=.6;if(ctx.friendly)S.nervoso-=1;
  if(ctx.diff>=1.2)add('descontraido',1.6,'Adversário mais fraco');else if(ctx.diff>=.6)add('descontraido',.8,'Adversário mais fraco');
  if(conf>=86)add('descontraido',.7,'Confiança a mais');
  if(disc<=8)add('descontraido',.6,'Pouca disciplina');
  if(conc>=14)S.descontraido-=.8;if(ctx.big)S.descontraido-=1;if(ctx.friendly)add('descontraido',.6,'É só um particular');
  if(hap<45)add('desmotivado',1.8,'Descontente no clube');else if(hap<55)add('desmotivado',.6,'Pouco contente');
  if(mor<45)add('desmotivado',1,'Moral em baixo');
  if(form<=-2)add('desmotivado',.8,'Em baixo de forma');
  if(form>=2)add('confiante',1.3,'Em boa forma');
  if(conf>=80)add('confiante',1,'Muita confiança');
  if(mor>=75)add('confiante',.7,'Moral alta');
  if(ctx.big)add('motivado',1,'Jogo grande');
  if(ctx.rival)add('motivado',.8,'Jogo com um rival');
  if(lead>=14)add('motivado',.6,'Líder do grupo');
  for(const k in S)S[k]+=(r()-.5)*1.2;
  const best=Object.entries(S).sort((a,b)=>b[1]-a[1])[0];
  if(best[1]<1.5)return ['sereno',['Sem nada a apontar']];
  return [best[0],W[best[0]].length?W[best[0]]:['Feitio do jogador']];
}
function lrEnsure(n,ids){
  const ctx=lrCtx(n);PM22.st??={};PM22.why??={};
  for(const id of ids){if(PM22.st[id])continue;const p=state.players[id];if(!p)continue;const [s,w]=lrState(p,ctx,lrRnd(PM22.key+'|'+id));PM22.st[id]=s;PM22.why[id]=w;}
  return ctx;
}
const LR_TALKS=[
  {k:'calma',t:'Acalmar',q:'Sem pressão. Joguem o nosso jogo e o resultado aparece.'},
  {k:'exigir',t:'Exigir garra',q:'Quero intensidade do primeiro ao último minuto. Ninguém se poupa!'},
  {k:'acreditar',t:'Mostrar confiança',q:'Acredito em cada um de vocês. Somos capazes de ganhar a qualquer um.'},
  {k:'respeito',t:'Avisar para o adversário',q:'O {adv} é perigoso. Um momento de desatenção e pagamos caro.'},
  {k:'capitao',t:'Dar a palavra ao capitão',q:'{cap}, fala tu com eles.'}
];
function lrCaptain(){const ids=state.match?.called??squad(state.team).map(p=>p.id);return pm22Captain(state.team,ids);}
function lrQuote(o,ctx,half){
  let q=o.q;
  if(half){const d=ctx.lead??0;
    q={calma:d<0?'Calma, está tudo em aberto. Cabeça fria e vamos dar a volta.':'Calma. Continuem a fazer o que estão a fazer.',
      exigir:'Quero mais! Mais pressão e mais vontade na segunda parte!',
      acreditar:d<0?'Acredito em vocês. Ainda dá para virar isto.':'Grande primeira parte. Estou orgulhoso de vocês.',
      respeito:d>0?'Ainda não ganhámos nada. Um momento de desatenção e deitamos tudo a perder.':'Eles estão a crescer no jogo. Atenção máxima atrás.',
      capitao:o.q}[o.k]??q;}
  let cap='Capitão';try{const p=state.players[lrCaptain()];if(p)cap=p.name;}catch{}
  return q.replace('{adv}',club(ctx.opp)).replace('{cap}',cap);
}
const LR_T={
  calma:{nervoso:[['sereno',.7]],desmotivado:[['sereno',.35]],descontraido:[['sereno',.3]],motivado:[['sereno',.3]],irritado:[['sereno',.5]]},
  exigir:{descontraido:[['motivado',.7]],sereno:[['motivado',.5]],confiante:[['motivado',.45]],nervoso:[['motivado',.25],['irritado',.15]],desmotivado:[['motivado',.3],['irritado',.35]],irritado:[['motivado',.2]]},
  acreditar:{desmotivado:[['motivado',.55],['sereno',.3]],nervoso:[['confiante',.5],['sereno',.3]],sereno:[['confiante',.5]],irritado:[['sereno',.4]]},
  respeito:{descontraido:[['motivado',.6],['sereno',.3]],confiante:[['sereno',.45],['motivado',.35]],nervoso:[['sereno',.25]],sereno:[['motivado',.35]],desmotivado:[['sereno',.3]]}
};
function lrReact(k,s,p,ctx,r){
  let opts=LR_T[k]?.[s]??[];
  if(k==='acreditar'&&s==='confiante')opts=[['descontraido',(ctx.half?(ctx.lead??0)>=2:ctx.diff>=.6)?.4:.1]];
  if(k==='respeito'&&s==='nervoso'&&(ctx.half?(ctx.lead??0)<0:ctx.diff<=-.6))opts=[];
  if(k==='capitao'){
    let L=10;try{const c=state.players[lrCaptain()];L=c?attrOf(c,'Liderança',10):10;}catch{}
    const q=L>=14?.55:L>=10?.3:.15,up={nervoso:'sereno',desmotivado:'motivado',descontraido:'motivado',irritado:'sereno',sereno:'motivado'};
    opts=up[s]?[[up[s],s==='sereno'?q*.6:q]]:[];
  }
  const x=r();let acc=0,to=s;
  for(const [t,pr] of opts){acc+=pr;if(x<acc){to=t;break;}}
  const disc=attrOf(p,'Disciplina',10),lead=attrOf(p,'Liderança',10);
  if(to==='irritado'&&disc>=14)to=s;
  if(LR_ST[to][2]<LR_ST[s][2]&&lead>=15&&r()<.5)to=s;
  return to;
}
function lrSay(from,to,r){
  const pick=a=>a[Math.floor(r()*a.length)%a.length];
  if(to===from)return LR_ST[to][2]>0?pick(['Concentrado','Acena com a cabeça','Pronto para jogar']):to==='sereno'?pick(['Ouve em silêncio','Tranquilo']):pick(['Olha para o chão','Não reagiu','Continua igual']);
  if(to==='irritado')return pick(['Não gostou do tom','Responde entre dentes','Atira a toalha ao chão']);
  if(to==='descontraido')return pick(['Já acha o jogo ganho','Sorri demasiado']);
  if(to==='motivado')return pick(['Bate palmas','Grita «vamos!»','Levanta-se de punhos cerrados']);
  if(to==='confiante')return pick(['Sorri, confiante','Acena, convencido']);
  if(to==='sereno')return pick(['Respira fundo','Mais tranquilo','Acalmou-se']);
  if(to==='nervoso')return pick(['Ficou mais tenso','Mexe nas luvas, nervoso']);
  return pick(['Abana a cabeça','Desanimado']);
}
// aplica uma palestra a um conjunto de estados {pid: estado}; devolve as reações
function lrTalk(k,st,ctx,seed){
  const r=lrRnd(seed),res={};let up=0,down=0;
  for(const id of Object.keys(st)){
    const p=state.players[id];if(!p)continue;const from=st[id],to=lrReact(k,from,p,ctx,r);
    if(LR_ST[to][2]>LR_ST[from][2])up++;else if(LR_ST[to][2]<LR_ST[from][2]&&LR_ST[to][2]<0)down++;
    st[id]=to;res[id]=[from,to,lrSay(from,to,r)];
  }
  const text=up>=down*2&&up>=2?'A mensagem passou. O balneário reagiu bem.':down>up?'A mensagem caiu mal em parte do grupo.':up||down?'Reações divididas no balneário.':'O grupo ouviu em silêncio. Pouco mudou.';
  return {res,up,down,text};
}
function lrAvg(st,ids){const v=ids.map(id=>LR_ST[st[id]]?.[2]??0);return v.length?v.reduce((a,b)=>a+b,0)/v.length:0;}
function lrPct(v){return (v>0?'+':v<0?'−':'')+String(Math.abs(Math.round(v*10)/10)).replace('.',',')+'%';}
function lrCard(id,st,why,react){
  const p=state.players[id];if(!p)return '';const s=st[id]??'sereno',L=LR_ST[s];
  const rc=react?.[id];
  return '<div class="lr-card '+L[1]+(rc&&rc[0]!==rc[1]?' changed':'')+'"><span class="lr-num">'+(p.shirt??'')+'</span><div class="lr-who">'+playerLink(p)+'<small>'+(PM22_POS[p.role]??'')+'</small></div>'+
    '<span class="lr-st '+L[1]+'" title="'+esc((why?.[id]??[]).join(' · '))+'">'+L[0]+'</span>'+(rc?'<p class="lr-re">'+(rc[0]!==rc[1]?'<s>'+LR_ST[rc[0]][0]+'</s> ':'')+esc(rc[2])+'</p>':'')+'</div>';
}
function lrRoom(o){
  // o: {five, bench, st, why, done, ctx, half, attr, title, hint}
  const five=o.five,bench=o.bench,st=o.st,done=o.done;
  const cnt={};for(const id of [...five,...bench])cnt[st[id]]=(cnt[st[id]]??0)+1;
  const mood=Object.entries(cnt).sort((a,b)=>b[1]-a[1]).map(([s,c])=>'<span class="lr-st '+LR_ST[s][1]+'">'+c+' '+LR_ST[s][0]+'</span>').join('');
  const fx='<p class="lr-fx">Efeito neste jogo · cinco inicial <b class="'+(lrAvg(st,five)>=0?'g':'r')+'">'+lrPct(lrAvg(st,five))+'</b> · todos <b>'+lrPct(lrAvg(st,[...five,...bench]))+'</b></p>';
  const centre=done?'<div class="lr-said"><p class="lr-you">Tu: «'+esc(done.q)+'»</p><p class="lr-out '+(done.down>done.up?'bad':'ok')+'">'+esc(done.text)+'</p>'+fx+'<p class="muted">'+(o.half?'Carrega em «▶ 2.ª parte» para voltar ao jogo.':'Carrega em «Começar o jogo ▶» quando estiveres pronto.')+'</p></div>':
    '<div class="lr-opts">'+LR_TALKS.map((t,i)=>'<button type="button" '+o.attr+'="'+i+'"><b>'+esc(t.t)+'</b><span>«'+esc(lrQuote(t,o.ctx,o.half))+'»</span></button>').join('')+'</div>'+fx;
  return '<section class="panel lr-room'+(o.half?' lr-half':'')+'"><h2>'+esc(o.title)+'</h2><div class="lr-grid"><div class="lr-side"><h6>Cinco inicial</h6>'+five.map(id=>lrCard(id,st,o.why,done?.res)).join('')+'</div>'+
    '<div class="lr-mid"><div class="lr-mood">'+mood+'</div><p class="lr-hint">'+esc(o.hint)+'</p>'+centre+'<p class="lr-note">O estado de cada jogador conta só neste jogo: Motivado +2%, Confiante +1%, Nervoso, Descontraído a mais e Desmotivado −2%, Irritado −3%.</p></div>'+
    '<div class="lr-side"><h6>Suplentes</h6>'+bench.map(id=>lrCard(id,st,o.why,done?.res)).join('')+'</div></div></section>';
}
function lrHint(ctx,half){
  if(half){const d=ctx.lead??0;return d<=-2?'A perder por '+(-d)+'. Há cabeças baixas no balneário.':d<0?'A perder pela margem mínima. Tudo em aberto.':d===0?'Empate ao intervalo.':d>=3?'A ganhar por '+d+'. Cuidado com quem já acha o jogo ganho.':'A ganhar por '+d+'. Ainda falta a segunda parte.';}
  if(ctx.friendly)return 'Jogo particular. Alguns jogadores podem entrar descontraídos demais.';
  if(ctx.big)return 'Jogo grande'+(ctx.rival?' contra um rival':'')+'. Há nervos e vontade no balneário.';
  if(ctx.diff>=1)return 'Somos favoritos. Atenção a quem já acha o jogo ganho.';
  if(ctx.diff<=-1)return 'O adversário é mais forte. O grupo precisa de acreditar.';
  return 'Jogo equilibrado. O balneário está tranquilo.';
}
function pm22Room(n){
  const {mine}=pm22Sheet(n),ctx=lrCtx(n);lrEnsure(n,mine.called);
  const bench=mine.called.filter(id=>!mine.five.includes(id));
  return '<div class="fx-page pm-page pm22-page">'+pm22Bar(n,'balneario')+
    lrRoom({five:mine.five,bench,st:PM22.st,why:PM22.why,done:PM22.talk,ctx,half:false,attr:'data-lr',title:'Balneário · palestra antes do jogo',hint:lrHint(ctx,false)})+'</div>';
}
// ---------- páginas ----------
prematchPage=(prev=>function(){
  const old=prev();
  try{
    if(state.match||state.matchSummary)return old;
    const n=pm22Sync();if(!n)return old;
    PM22.on=true;if(PM22.step==='tatica')PM22.step='ficha';
    return PM22.step==='balneario'?pm22Room(n):pm22Ficha(n,old);
  }catch(e){console.error(e);return old;}
})(prematchPage);
tacticsPage=(prev=>function(){
  const h=prev();
  try{
    if(!pm22OnTactics())return h;
    const n=pm22Sync();if(!n||!PM22.on)return h;
    const bar=pm22Bar(n,'tatica');
    return h.startsWith('<div class="fx-page')?h.replace(/^(<div class="fx-page[^>]*>)/,'$1'+bar):bar+h;
  }catch(e){console.error(e);return h;}
})(tacticsPage);
function pm22Go(step){
  PM22.on=true;playerPageId=null;
  if(step==='tatica'){PM22.step='tatica';prematchOpen=false;tab='Tática';}
  else{PM22.step=step;prematchOpen=true;}
  render();window.scrollTo(0,0);
}
window.addEventListener('click',e=>{
  if(typeof state==='undefined'||!state||state.match||state.matchSummary)return;
  const t=e.target.closest?.('#advanceDay,[data-pm22],[data-lr]');if(!t)return;
  if(t.id==='advanceDay'){
    if(prematchGo||t.textContent.trim()!=='JOGO')return;
    try{if(nationalPause(state))return;}catch{}
    const n=pm22Sync();if(!n)return;
    e.preventDefault();e.stopImmediatePropagation();
    if(prematchOpen&&PM22.on&&PM22.step==='balneario'){document.getElementById('pmStart')?.click();return;}
    if(prematchOpen&&PM22.on)return pm22Go('balneario');
    if(pm22OnTactics())return pm22Go('ficha');
    return pm22Go('tatica');
  }
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.lr!=null){
    const n=pm22Sync();if(!n||PM22.talk)return;
    const o=LR_TALKS[Number(t.dataset.lr)];if(!o)return;
    const {mine}=pm22Sheet(n),ctx=lrCtx(n);lrEnsure(n,mine.called);
    const st={};for(const id of mine.called)st[id]=PM22.st[id];
    const r=lrTalk(o.k,st,ctx,PM22.key+'|talk|'+o.k);
    Object.assign(PM22.st,st);PM22.talk={k:o.k,q:lrQuote(o,ctx,false),...r};
    render();return;
  }
  const s=t.dataset.pm22;
  if(s==='next')return pm22Go(pm22OnTactics()?'ficha':'balneario');
  return pm22Go(s);
},true);
// ---------- o jogo usa a ficha e o estado do balneário ----------
createLiveMatch=(prev=>function(fixture){
  const live=prev(fixture);
  try{
    const n=pm22Next(),k=pm22Key(n);
    if(n&&k===PM22.key&&n.home===live.home&&n.away===live.away){
      const S=PM22.sheet,opp=live.home===state.team?live.away:live.home,day=pm22Day(live);
      if(S?.opp?.team===opp&&S.opp.five.length===5&&S.opp.called.every(id=>{const p=state.players[id];return p&&p.team===opp&&!playerUnavailable(p,day);})){
        live.opponent=S.opp.five.slice();live.opponentCalled=S.opp.called.slice();
        live.openingEnergy=matchEnergy([...live.called,...live.opponentCalled]);
      }
      lrEnsure(n,live.called);
    }else{PM22.key=null;pm22Sync();PM22.key=pm22Key(n);lrEnsure(n??live,live.called);}
    const st={};for(const id of live.called)if(PM22.st?.[id])st[id]=PM22.st[id];
    live.lr22={st,k:PM22.talk?.k??null};
    PM22.on=false;
  }catch(e){console.error(e);}
  return live;
})(createLiveMatch);
playerMult=(prev=>function(p){
  const m=prev(p);
  try{const s=state?.match?.lr22?.st?.[p.id];if(s&&p.team===state.team)return m*(1+(LR_ST[s]?.[2]??0)/100);}catch{}
  return m;
})(playerMult);
// ---------- intervalo: o mesmo balneário ----------
function lrHalfCtx(live){const lead=live.home===state.team?live.a-live.b:live.b-live.a;let c={};try{c=lrCtx(live);}catch{}return {...c,half:true,lead};}
function lrHalfShift(live){
  const L=live.lr22??={st:{},k:null};const ctx=lrHalfCtx(live),d=ctx.lead,r=lrRnd(pm22Key(live)+'|ht|'+live.a+'-'+live.b);
  for(const id of live.called){
    let s=L.st[id]??'sereno';const x=r();
    if(d<=-2)s=x<.45?(s==='motivado'||s==='confiante'?'sereno':'desmotivado'):s==='confiante'?'sereno':s;
    else if(d===-1)s=x<.3?'nervoso':s==='descontraido'?'sereno':s;
    else if(d>=3)s=x<.4?'descontraido':s;
    else if(d>=1)s=x<.25&&s!=='irritado'?'confiante':s;
    else s=x<.2?'nervoso':s;
    if(s==='irritado'&&r()<.5)s='sereno';
    L.st[id]=s;
  }
  L.ht={done:null};
}
lvStep=(prev=>function(live){
  try{if(live&&!live.et&&!live.so&&atHalfTime(live)&&!live.htStop&&live.halfTimeTalk==null){live.halfTimeTalk=-1;lrHalfShift(live);}}catch(e){console.error(e);}
  return prev(live);
})(lvStep);
lv2View=(prev=>function(live){
  const h=prev(live);
  try{
    if(!live.lr22?.ht||!live.htStop||!atHalfTime(live)||live.et||live.so)return h;
    const tpl=document.createElement('template');tpl.innerHTML=h;
    const grid=tpl.content.querySelector('.lv2-grid');if(!grid)return h;
    const five=activeFive(live,state.team).filter(id=>id!=null),bench=live.called.filter(id=>!five.includes(id));
    const why={};
    const room=document.createElement('div');room.className='lr-ht';
    room.innerHTML=lrRoom({five,bench,st:live.lr22.st,why,done:live.lr22.ht.done,ctx:lrHalfCtx(live),half:true,attr:'data-lrh',title:'Balneário · intervalo',hint:lrHint(lrHalfCtx(live),true)});
    grid.replaceWith(room);
    return tpl.innerHTML;
  }catch(e){console.error(e);return h;}
})(lv2View);
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-lrh]');if(!t||typeof state==='undefined'||!state?.match)return;
  e.preventDefault();e.stopImmediatePropagation();
  const live=state.match,L=live.lr22;if(!L?.ht||L.ht.done)return;
  const o=LR_TALKS[Number(t.dataset.lrh)];if(!o)return;
  const ctx=lrHalfCtx(live),st={};for(const id of live.called)st[id]=L.st[id]??'sereno';
  const r=lrTalk(o.k,st,ctx,pm22Key(live)+'|ht|'+o.k+'|'+live.a+'-'+live.b);
  L.st=st;L.ht.done={k:o.k,q:lrQuote(o,ctx,true),...r};
  try{plCache=new Map();}catch{}
  commit();
},true);
"""
CSS = r"""
/* ===== V5.22 · Dia de jogo em passos ===== */
.pm22-bar{display:flex;align-items:center;gap:16px;padding:10px 14px;margin:0 0 12px;border:1px solid rgba(255,213,110,.28);border-radius:10px;background:linear-gradient(90deg,rgba(255,213,110,.10),rgba(255,255,255,.03))}
.pm22-kick{font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:#ffd56e;font-weight:800}
.pm22-steps{display:flex;align-items:center;gap:6px}
.pm22-steps i{color:#6b7484;font-style:normal}
.pm22-steps button{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:7px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.04);color:#c5ccd8;font-weight:600;cursor:pointer}
.pm22-steps button b{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:rgba(255,255,255,.12);font-size:.72rem}
.pm22-steps button.on{border-color:#ffd56e;color:#ffd56e}
.pm22-steps button.on b{background:#ffd56e;color:#111}
.pm22-steps button.done b{background:#3f8f5c;color:#fff}
.pm22-game{display:flex;align-items:center;gap:8px;margin-left:auto;font-weight:700}
.pm22-game em{font-style:normal;color:#9aa4b2;margin:0 4px}
.pm22-game small{color:#9aa4b2;font-weight:500;margin-left:6px}
.pm22-go{white-space:nowrap}
.pm22-grid{display:grid;grid-template-columns:minmax(260px,1fr) minmax(420px,1.45fr) minmax(260px,1fr);gap:14px;align-items:start}
.pm22-col{display:flex;flex-direction:column;gap:14px;min-width:0}
.pm22-col .panel{margin:0}
.pm22-meta{display:flex;flex-wrap:wrap;gap:6px 14px;color:#c5ccd8;font-size:.85rem;margin:-2px 0 10px}
.pm22-ts2{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:start}
.pm22-vs{align-self:center;font-weight:900;color:#ffd56e;font-size:1.1rem}
.pm22-ts h4{display:flex;align-items:center;gap:8px;margin:0 0 6px;font-size:1rem}
.pm22-ts.mine h4 span{color:#ffd56e}
.pm22-ts h6{margin:8px 0 2px;font-size:.7rem;text-transform:uppercase;letter-spacing:.06em;color:#9aa4b2}
.pm22-ts ul{list-style:none;margin:0;padding:0}
.pm22-ts li{display:grid;grid-template-columns:28px 1fr auto;align-items:center;gap:4px;padding:3px 0;border-bottom:1px solid rgba(255,255,255,.05)}
.pm22-ts li .n{color:#ffd56e;font-weight:800;text-align:center}
.pm22-ts li small{color:#9aa4b2}
.pm22-c{display:inline-grid;place-items:center;width:16px;height:16px;border-radius:4px;background:#ffd56e;color:#111;font-size:.66rem;margin-left:4px}
.pm22-nb{margin:0 0 10px}
.pm22-nb h5,.pm22-sub{margin:0 0 4px;font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;color:#ffd56e}
.pm22-nb p{margin:0 0 3px}
.pm22-nb ul{list-style:none;margin:0;padding:0}
.pm22-nb li{padding:2px 0}
.pm22-nb li small{color:#9aa4b2}
.pm22-nb li i{display:inline-block;width:14px;font-style:normal;font-weight:800;color:#ff8a7a}
.pm22-nb li i.k1{color:#7fb2ff}.pm22-nb li i.k2{color:#ffd56e}
.pm22-form{display:flex;gap:6px;flex-wrap:wrap}
.pm22-form span{display:flex;flex-direction:column;align-items:center;gap:2px;padding:4px 6px;border-radius:6px;background:rgba(255,255,255,.05);min-width:38px}
.pm22-form span b{font-size:.72rem;padding:0 5px;border-radius:4px;color:#111}
.pm22-form span.v b{background:#7ee2a0}.pm22-form span.e b{background:#c5ccd8}.pm22-form span.d b{background:#ff8a7a}
.pm22-form small{color:#9aa4b2;font-size:.7rem}
.pm22-ab{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.pm22-ab small{color:#9aa4b2}
.pm22-tip{margin:6px 0 0;padding:8px 10px;border-left:3px solid #ffd56e;background:rgba(255,213,110,.07);border-radius:0 6px 6px 0}
.pm22-odds .pmf-odds{display:flex;gap:8px}
.pm22-odds .pmf-odds span{flex:1;display:flex;flex-direction:column;align-items:center;padding:8px;border-radius:8px;background:rgba(255,255,255,.05)}
.pm22-odds .pmf-odds b{font-size:1.25rem;color:#ffd56e}
.pm22-odds .pmf-odds small{color:#9aa4b2;text-align:center}
/* balneário */
.lr-grid{display:grid;grid-template-columns:minmax(230px,1fr) minmax(360px,1.5fr) minmax(230px,1fr);gap:14px;align-items:start}
.lr-side{display:flex;flex-direction:column;gap:8px}
.lr-side h6{margin:0;font-size:.7rem;text-transform:uppercase;letter-spacing:.06em;color:#9aa4b2}
.lr-card{display:grid;grid-template-columns:40px 1fr auto;grid-template-rows:auto auto;align-items:center;gap:2px 8px;padding:7px 10px;border-radius:9px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);border-left:4px solid #6b7484}
.lr-card.g{border-left-color:#7ee2a0}.lr-card.y{border-left-color:#ffd56e}.lr-card.r{border-left-color:#ff8a7a}
.lr-card.changed{box-shadow:0 0 0 1px rgba(255,213,110,.35)}
.lr-num{grid-row:1/3;font-size:1.45rem;font-weight:900;color:#ffd56e;text-align:center}
.lr-who{display:flex;flex-direction:column;min-width:0}
.lr-who small{color:#9aa4b2;font-size:.72rem}
.lr-st{display:inline-block;padding:2px 8px;border-radius:999px;font-size:.74rem;font-weight:700;background:rgba(255,255,255,.08);color:#c5ccd8;white-space:nowrap;cursor:help}
.lr-st.g{background:rgba(126,226,160,.16);color:#7ee2a0}.lr-st.y{background:rgba(255,213,110,.16);color:#ffd56e}.lr-st.r{background:rgba(255,138,122,.16);color:#ff8a7a}
.lr-re{grid-column:2/4;margin:0;font-size:.78rem;color:#c5ccd8;font-style:italic}
.lr-re s{color:#6b7484;font-style:normal;margin-right:4px}
.lr-mid{display:flex;flex-direction:column;gap:10px;padding:4px 6px}
.lr-mood{display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
.lr-hint{margin:0;text-align:center;color:#e8ecf3;font-weight:600}
.lr-opts{display:flex;flex-direction:column;gap:8px}
.lr-opts button{display:flex;flex-direction:column;align-items:flex-start;gap:3px;text-align:left;padding:10px 12px;border-radius:9px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.05);color:#e8ecf3;cursor:pointer}
.lr-opts button:hover{border-color:#ffd56e;background:rgba(255,213,110,.08)}
.lr-opts button b{color:#ffd56e;text-transform:uppercase;font-size:.75rem;letter-spacing:.06em}
.lr-opts button span{font-size:.9rem}
.lr-said{display:flex;flex-direction:column;gap:6px;text-align:center}
.lr-you{margin:0;font-size:1rem;font-style:italic}
.lr-out{margin:0;font-weight:700}.lr-out.ok{color:#7ee2a0}.lr-out.bad{color:#ff8a7a}
.lr-fx{margin:0;text-align:center;color:#c5ccd8}
.lr-fx b.g{color:#7ee2a0}.lr-fx b.r{color:#ff8a7a}
.lr-note{margin:0;font-size:.74rem;color:#8b95a5;text-align:center}
.lr-ht{margin-top:10px}
.lr-ht .lr-room>h2{text-transform:uppercase;letter-spacing:.08em;font-size:.85rem;display:flex;align-items:center;gap:8px}
.lr-ht .lr-room>h2::before{content:'';width:7px;height:7px;border-radius:50%;background:#ffd56e}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
