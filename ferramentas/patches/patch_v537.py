"""V5.37 · Apresentação do treinador e numeração na semana antes do 1.º jogo oficial (pedido do utilizador, com imagem do FM24).
- Tarefa «Escolher a numeração da época»: só aparece (e só bloqueia o «Avançar dia») na semana antes do primeiro jogo
  oficial do clube; nesse dia chega a mensagem «Está na altura de escolher a numeração…» com o botão «Escolher os números ›».
  O prazo continua a ser a véspera do primeiro jogo oficial.
- Apresentação do treinador (nova carreira e cada mudança de clube): em vez da notícia curta, mensagem da assessoria de
  imprensa do clube com o artigo do jornal («<Clube> contrata <nome> como treinador»): texto conforme a experiência do
  treinador e a dimensão do clube, treinador substituído, cartão «Biografia» e «Marcos na carreira» (`ap537Html`).
- Logo a seguir, a «Conferência de imprensa de apresentação» (`press_ap`), obrigatória como as outras (bloqueia o
  «Avançar dia»), na sala de imprensa do clube: perguntas sobre objetivos, experiência, treinador anterior, ideia de jogo,
  plantel ou chegada a meio da época (`IX_BANK.ap_*`). Direção e imprensa entram em «As tuas palavras»
  («Apresentação como treinador»); confiança do plantel e adeptos mudam logo.
- Correção: a regra de segurança do jogo (Content-Security-Policy) bloqueava as imagens blob: da parede da sala de
  imprensa (emblema e logótipos dos patrocinadores ficavam em branco desde a V5.30); passa a aceitar `blob:`."""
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
// ===== V5.37 · Numeração só na semana antes do 1.º jogo oficial =====
function nb537Show(){try{const d=numbersDeadline();return d!=null&&state.today>=d-6*DAY;}catch{return true;}}
portalTasks=(prev=>function(){
  const rows=prev();
  try{if(!nb537Show())return rows.filter(r=>r.target!=='numbers');}catch(e){console.error(e);}
  return rows;
})(portalTasks);
function nb537Day(){
  if(!state?.coachProfileDone||state.match||unempSafe())return;
  const d=numbersDeadline();if(d==null||!nb537Show()||!numbersOpen()||state.numbersConfirmed===state.year)return;
  if(state.nb537===state.year)return;
  state.nb537=state.year;
  pushNews({kind:'club',mine:true,team:state.team,text:'Está na altura de escolher a numeração da época: o primeiro jogo oficial é a '+shortDate(d+DAY)+' e os números fecham na véspera ('+shortDate(d)+'). Plantel › Numeração e capitães.'});
}
moodDay=(prev=>function(day){prev(day);try{nb537Day();}catch(e){console.error(e);}})(moodDay);

// ===== V5.37 · Apresentação do treinador (notícia ao jeito do FM) + conferência de imprensa =====
newsKinds.ap537=['Assessoria de imprensa','✎'];
const AP_F=['Mariana Ferreira','Catarina Sousa','Beatriz Almeida','Inês Rocha','Sara Monteiro','Patrícia Gomes'];
const AP_M=['Ricardo Nogueira','João Valente','Duarte Cardoso','André Fonseca','Luís Brandão','Filipe Coelho'];
const AP_OUT=['Diário do Hóquei','Jornal da Pista','Gazeta do Rinque','Canal Desporto 24','Rádio Stique'];
const apEp=y=>y+'/'+String(y+1).slice(-2);
function apAge(c){return c?.birth?state.year-Number(String(c.birth).slice(0,4)):null;}
function apPrevCoach(team){
  const L=(state.coaches??[]).filter(c=>!c.user&&c.leftTeam===team&&c.team!==team&&c.freeSince!=null).sort((a,b)=>b.freeSince-a.freeSince);
  return L[0]&&state.today-L[0].freeSince<=60*DAY?coachName(L[0]):null;
}
// experiente = pelo menos 30 jogos como treinador ou reputação 25+
function apGames(c){try{const {rows,tot}=coachTotals(c);return {g:tot.w+tot.d+tot.l,seasons:new Set(rows.filter(r=>r.w+r.d+r.l>0).map(r=>r.year)).size};}catch{return {g:0,seasons:0};}}
function apExperienced(c){return apGames(c).g>=30||(c?.rep??0)>=25;}
function apSize(team){
  try{const me=clubBase(clubs[team]),all=clubs.filter(k=>!parentOf.has(k.id)),above=all.filter(k=>clubBase(k)>me).length;
    const share=above/Math.max(1,all.length);return share<.06?'big':share<.3?'mid':'small';}catch{return 'mid';}
}
function apObjective(){
  try{const b=state.board;if(!b)return 'cumprir os objetivos da época';
    return b.goal==='title'?'lutar pelo título':b.goal==='survival'?'garantir a manutenção':'terminar entre os '+b.target+' primeiros';}catch{return 'cumprir os objetivos da época';}
}
function apMilestones(c,team){
  const out=[];
  const apps=state.coach?.appointments??[{team,year:state.year}];
  apps.forEach((a,i)=>{if(clubs[a.team])out.push({y:a.year,team:a.team,t:'Contratado como treinador '+jrDo(a.team),d:i===apps.length-1&&a.team===team&&a.year===state.year?state.today:null,k:'in',o:i});});
  (c?.trophies??[]).forEach((t,i)=>{if(clubs[t.team])out.push({y:t.year,team:t.team,t:'Título: '+t.label,d:null,k:'cup',o:100+i});});
  // mais recente em cima (no mesmo ano, a última contratação primeiro)
  return out.sort((a,b)=>b.y-a.y||b.o-a.o);
}
function apMake(team){
  const c=userCoach(),name=c?coachName(c):'O novo treinador',age=apAge(c),exp=apExperienced(c),size=apSize(team);
  const r=Math.random,fem=r()<.5,ass=(fem?AP_F:AP_M)[Math.floor(r()*6)],outlet=AP_OUT[Math.floor(r()*AP_OUT.length)];
  const prev=apPrevCoach(team),arena=clubArenas.get(team)?.name??null;
  const head=club(team)+' contrata '+name+' como treinador';
  const p=[jrO(team,true)+' confirmou hoje a contratação de '+name+' como novo treinador, com contrato de uma época.'];
  const ageTxt=age?', de '+age+' anos,':'';
  const where=arena?' na apresentação no '+arena:' na apresentação';
  if(!exp){
    if(size==='big')p.push('A escolha de um treinador sem experiência'+ageTxt+' foi recebida com grande ceticismo no meio do hóquei em patins, e o novo técnico vai certamente enfrentar muitas perguntas dos jornalistas'+where+'.');
    else if(size==='mid')p.push('A escolha de um treinador sem experiência'+ageTxt+' foi recebida com alguma desconfiança pelos adeptos, que querem ver depressa o trabalho do novo técnico na pista. As primeiras respostas chegam'+where+'.');
    else p.push('A aposta num treinador sem experiência'+ageTxt+' foi recebida com curiosidade pelos adeptos, que veem nesta escolha um sinal de mudança. O novo técnico fala aos jornalistas'+where+'.');
  }else{
    const seasons=Math.max(1,apGames(c).seasons),tit=(c?.trophies??[]).length;
    const cv='Com '+seasons+(seasons===1?' época':' épocas')+' como treinador'+(tit?' e '+tit+(tit===1?' título':' títulos'):'');
    const good=(c?.rep??0)>=(size==='big'?60:size==='mid'?35:15);
    p.push(cv+', '+name+(good?' foi recebido com entusiasmo pelos adeptos, que esperam ver '+jrO(team)+' a lutar pelos objetivos.':' divide opiniões: há quem confie no seu percurso e quem esperasse um nome mais sonante.')+' O treinador fala aos jornalistas'+where+'.');
  }
  if(prev)p.push('Substitui '+prev+' no comando técnico da equipa.');
  const intro=head+'. Bem-vindo '+jrAo(team)+'. Chamo-me '+ass+' e sou '+(fem?'a assessora':'o assessor')+' de imprensa do clube. Vou mantê-lo a par de tudo o que se escreve sobre o clube e sobre o hóquei em patins. Segue o artigo publicado hoje no '+outlet+' sobre a sua contratação.';
  const ap={team,outlet,ass,head,p,name,age,nat:c?.nationality??null,rep:c?.rep??0,ms:apMilestones(c,team),prev,exp};
  return {intro,ap};
}
function ap537Html(A){
  const ms=A.ms??[];let lastY=null,rows='';
  for(const m of ms){
    if(m.y!==lastY){rows+='<li class="ap-y"><b>'+apEp(m.y)+'</b></li>';lastY=m.y;}
    rows+='<li class="ap-m'+(m.k==='cup'?' cup':'')+'">'+(clubs[m.team]?crestBadge(m.team,20):'')+'<span>'+(clubs[m.team]?jrC(m.team):'')+'</span><em>'+esc(m.t)+'</em><small>'+(m.d?shortDate(m.d)+'/'+new Date(m.d).getUTCFullYear():apEp(m.y))+'</small></li>';
  }
  const ini=String(A.name??'').split(/\s+/).filter(Boolean).map(w=>w[0]).slice(0,2).join('').toUpperCase();
  const bio='<div class="ap-bio"><h5>Biografia</h5><div class="ap-pic"><span class="ap-ini">'+esc(ini)+'</span><span class="ap-crest">'+(clubs[A.team]?crestBadge(A.team,58):'')+'</span></div>'+
    '<b>'+esc(A.name)+'</b><small>Treinador'+(A.age?' · '+A.age+' anos':'')+'</small><span class="ap-nat">'+natCell(A.nat)+'</span><span class="ap-rep">'+starRow(repStars(A.rep))+'</span></div>';
  return '<article class="ap-art"><span class="ap-src">'+esc(A.outlet)+'</span><h4>'+esc(A.head)+'</h4>'+A.p.map(t=>'<p>'+esc(t)+'</p>').join('')+
    '<div class="ap-grid">'+bio+'<div class="ap-ms"><h5>Marcos na carreira</h5><ul>'+rows+'</ul></div></div></article>';
}
// o assunto já mostra o título: o texto da mensagem começa logo no «Bem-vindo…»
renderView=(prev=>function(){
  prev();
  try{const el=document.querySelector('.ib-read[data-ib-open]');if(!el)return;
    const n=state.dailyNews?.find(x=>x.id===Number(el.dataset.ibOpen));if(!n?.ap)return;
    const p=el.querySelector('.ib-body > p');const pre=n.ap.head+'. ';
    if(p&&p.textContent.startsWith(pre))p.textContent=p.textContent.slice(pre.length);}catch(e){console.error(e);}
})(renderView);
ibCard=(prev=>function(n){
  if(n?.ap){try{return ap537Html(n.ap);}catch(e){console.error(e);return '';}}
  return prev(n);
})(ibCard);

// ---------- conferência de imprensa de apresentação ----------
Object.assign(IX_BANK,{
  ap_obj:[
    ['A direção pede-lhe para {objetivo}. Está à altura?','É um objetivo claro e vamos trabalhar todos os dias para o cumprir.','Vamos cumprir e, se for possível, ir mais longe.','Quem não estiver preparado para esta exigência não tem lugar no {clube}.','Os objetivos falam-se dentro do clube. Agora é tempo de trabalhar.'],
    ['Quais são os seus objetivos para esta época?','Fazer crescer a equipa jogo a jogo e honrar esta camisola.','Ganhar. O {clube} entra em todas as provas para ganhar.','Exijo o máximo a todos, a começar por mim.','Prefiro responder no fim da época, com resultados.'],
    ['Os adeptos do {clube} são exigentes. Que mensagem lhes deixa?','Que contem com trabalho e honestidade da nossa parte.','Que encham o pavilhão, porque vão ter motivos para festejar.','Que nos apoiem também nos dias maus. É aí que se vê quem está connosco.','Que nos deem tempo. O trabalho vai aparecer na pista.']],
  ap_novato:[
    ['É um treinador sem experiência neste nível. Porque deve o {clube} confiar em si?','Porque vou trabalhar mais do que ninguém e rodear-me de boas pessoas.','Porque tenho ideias claras e vou prová-lo com resultados.','A experiência não ganha jogos. O trabalho ganha.','Julguem-me no fim da época, não hoje.'],
    ['Muitos adeptos receberam a sua contratação com desconfiança. Compreende?','Compreendo. É normal, e cabe-me a mim conquistá-los.','Daqui a uns meses vão estar do nosso lado.','Quem desconfia que venha ver os treinos.','Respeito todas as opiniões. Vou concentrar-me no trabalho.'],
    ['Aos {idade} anos, sente que esta é a grande oportunidade da sua carreira?','É uma oportunidade enorme e encaro-a com humildade.','É a oportunidade que esperava e não a vou desperdiçar.','Não vim aqui para aprender. Vim para ganhar.','Prefiro falar do clube do que de mim.']],
  ap_veterano:[
    ['Chega com currículo. O que traz de diferente para o {clube}?','Trago trabalho e conhecimento. O resto faz-se com os jogadores.','Trago a mentalidade de quem já ganhou e quer voltar a ganhar.','Trago exigência. Aqui vai trabalhar-se a outro ritmo.','O passado não joga. O que conta é o que fizermos aqui.'],
    ['Porque aceitou o convite do {clube}?','Pelo projeto e pelas pessoas que me convidaram.','Porque é um clube com ambição de ganhar, como eu.','Porque gosto de desafios difíceis.','Foi uma decisão pessoal e bem pensada.']],
  ap_anterior:[
    ['Substitui {anterior}. Que análise faz do trabalho dele?','Fez um bom trabalho e merece respeito. Agora começa um novo ciclo.','Respeito o trabalho dele, mas quero levar o {clube} mais longe.','Os resultados não foram os desejados. Por isso estou aqui.','Não comento o trabalho de colegas.'],
    ['O que herda de {anterior}?','Uma base de trabalho que vamos aproveitar.','Um grupo com potencial para muito mais.','Herdo problemas que temos de resolver depressa.','Herdo um plantel. O resto é passado.']],
  ap_estilo:[
    ['Que hóquei podemos esperar da sua equipa?','Uma equipa equilibrada, solidária a defender e a atacar.','Uma equipa que ataca, que pressiona e que quer a bola.','Uma equipa intensa. Quem não correr não joga.','Vão ver na pista. Não gosto de prometer estilos antes de treinar.'],
    ['Vai mudar muito em relação ao que a equipa fazia?','Vamos manter o que estava bem e corrigir o resto com calma.','Vai mudar bastante. Quero uma equipa mais ambiciosa.','Vai mudar tudo o que for preciso, custe o que custar.','É cedo. Primeiro quero conhecer bem os jogadores.'],
    ['Qual é a sua ideia de jogo sem bola?','Organização e entreajuda. Defende-se com os cinco.','Pressão alta. Quero recuperar a bola perto da baliza deles.','Disciplina total. Um erro de posição custa golos.','Isso fica para os treinos. Não vou entregar o jogo aos adversários.']],
  ap_plantel:[
    ['O {jog} é uma das figuras do plantel. Conta com ele?','Conto com todos, e o {jog} é muito importante para nós.','O {jog} vai ter uma grande época comigo.','Ninguém tem lugar garantido, nem o {jog}.','Ainda não falei com os jogadores. Falo primeiro com eles.'],
    ['O plantel precisa de reforços?','Vou avaliar com calma e falar com a direção.','Sim. Para lutarmos por tudo precisamos de mais qualidade.','Precisa de mais compromisso, antes de precisar de reforços.','Isso trata-se dentro do clube, não numa conferência de imprensa.'],
    ['Já falou com os jogadores? Com que impressão ficou?','Fiquei com uma boa impressão. É um grupo com vontade de trabalhar.','É um grupo com muita qualidade. Vamos fazer coisas grandes.','Deixei claro o que exijo. Agora quero ver isso nos treinos.','As conversas com os jogadores ficam entre nós.']],
  ap_meio:[
    ['Chega a meio da época. O que é possível mudar?','Muita coisa, com tempo e trabalho diário.','Tudo. Ainda vamos a tempo de cumprir os objetivos.','A mentalidade, antes de mais. Isso muda já amanhã.','Vamos ver. Não faço promessas a meio da época.'],
    ['A equipa está longe do que se esperava. Como se dá a volta?','Com calma, confiança e muito trabalho.','A ganhar o próximo jogo. E o seguinte.','Com exigência. Acabou o tempo das desculpas.','Primeiro quero conhecer o grupo. Depois falamos.']]
});
const AP_TXT=[
  ['Os jornalistas gostaram da serenidade do novo treinador.','A resposta soube a pouco. Os jornalistas esperavam mais do novo treinador.'],
  ['A ambição caiu bem junto dos adeptos.','A promessa pareceu exagerada. A imprensa vai lembrar-se dela.'],
  ['A firmeza agradou: chegou um treinador com ideias claras.','O tom duro não caiu bem logo no primeiro dia.'],
  ['A prudência foi bem aceite. Primeiro o trabalho, depois as palavras.','A resposta evasiva deixou os jornalistas desconfiados.']];
const AP={sess:null,tone:null};
function apOpenConf(team,A){
  const s=ixState();
  const mid=(()=>{try{const f=firstOfficialDay();return f!=null&&state.today>f;}catch{return false;}})();
  const cats=['ap_obj',A.exp?'ap_veterano':'ap_novato'];
  if(A.prev)cats.push('ap_anterior');
  cats.push('ap_estilo',mid?'ap_meio':'ap_plantel');
  const ctx=ixCtx({extra:{anterior:A.prev??'o treinador anterior',objetivo:apObjective(),idade:A.age??''}});
  ctx.opp=null;ctx.adv='adversário';
  const sess=ixNew('press_ap','Conferência de imprensa de apresentação',cats,ctx);
  sess.ap=1;s.pending.push(sess);
  pushNews({kind:'press23',mine:true,team,ix:sess.id,text:'Conferência de imprensa de apresentação: os jornalistas esperam por ti na sala de imprensa '+jrDo(team)+' para conhecer o novo treinador.'});
}
pushNews=(prev=>function(item){
  if(item?.mine&&!item.ap&&/^Apresentação oficial/.test(item.text??'')&&typeof state!=='undefined'&&state&&!state.match){
    try{
      const team=item.team??state.team,{intro,ap}=apMake(team);
      const n=prev({kind:'ap537',mine:true,team,ap,text:intro});
      try{apOpenConf(team,ap);}catch(e){console.error(e);}
      return n;
    }catch(e){console.error(e);}
  }
  return prev(item);
})(pushNews);
ixFill=(prev=>function(t,c){return prev(String(t).replace(/\{(anterior|objetivo|idade)\}/g,(m,k)=>c?.[k]??m),c);})(ixFill);
ixResolve=(prev=>function(sess,tone){
  if(sess?.kind!=='press_ap')return prev(sess,tone);
  const cat=sess.ctx?.cat2,r=Math.random();
  const P=[.75,cat==='ap_novato'?.5:.6,cat==='ap_anterior'?.35:.45,.55][tone],good=r<P,fx={};
  if(tone===0)Object.assign(fx,good?{press:2,board:1}:{press:-1});
  if(tone===1)Object.assign(fx,good?{fans:3,team:1}:{press:-2,board:-1});
  if(tone===2)Object.assign(fx,good?{fans:2,team:1}:{press:-3,board:-2});
  if(tone===3)Object.assign(fx,good?{press:1}:{press:-2});
  return {good,fx,text:AP_TXT[tone][good?0:1]};
})(ixResolve);
ixAnswer=(prev=>function(sess,pos){
  const it=sess?.items?.[sess?.step];
  if(sess?.kind!=='press_ap'||!it||sess.done)return prev(sess,pos);
  AP.sess=sess;AP.tone=it.ord[pos];
  try{return prev(sess,pos);}finally{AP.sess=null;}
})(ixAnswer);
ixApply=(prev=>function(fx){
  const S=AP.sess;
  if(!S||!fx)return prev(fx);
  prev({...fx,press:0,board:0});
  try{
    cwLedgerAdd(S,AP.tone,{press:fx.press??0,board:fx.board??0});
    const e=cwS().L.find(x=>x.sid===S.id);if(e)e.when='ap';
  }catch(e){console.error(e);}
})(ixApply);
pc23Game=(prev=>function(sess){return sess?.kind==='press_ap'?null:prev(sess);})(pc23Game);
pc23Side=(prev=>function(sess){
  if(sess?.kind!=='press_ap')return prev(sess);
  const c=userCoach(),t=state.team,age=apAge(c);
  let h='<section class="pc-box"><h4>Novo treinador</h4><div class="pc-vs">'+crestBadge(t,48)+'</div><p>'+esc(c?coachName(c):'')+'</p><small>'+(c?.nationality?esc(c.nationality):'')+(age?' · '+age+' anos':'')+'</small></section>';
  h+='<section class="pc-box"><h4>Objetivo da direção</h4><p>'+esc(apObjective().replace(/^./,x=>x.toUpperCase()))+'</p></section>';
  try{const n=ixNextOfficial();if(n)h+='<section class="pc-box"><h4>Próximo jogo</h4><div class="pc-vs">'+crestBadge(n.home,36)+'<em>×</em>'+crestBadge(n.away,36)+'</div><p>'+esc(club(n.home))+' – '+esc(club(n.away))+'</p><small>'+esc(n.label)+' · '+esc(matchDate(n))+'</small></section>';}catch{}
  return h;
})(pc23Side);
ixModal=(prev=>function(){
  try{const sess=ixFind(ixOpen);
    if(sess?.kind==='press_ap')return pc23Room(sess).replace('<h2>Conferência de imprensa</h2>','<h2>Apresentação do treinador</h2>').replace('aria-label="Conferência de imprensa"','aria-label="Conferência de imprensa de apresentação"');}
  catch(e){console.error(e);}
  return prev();
})(ixModal);
newsButtons=(prev=>function(n){
  const h=prev(n);
  try{if(n?.ix!=null&&!n.answered){const x=ixFind(n.ix);if(x?.kind==='press_ap')return h.replace('>Responder</button>','>Ir à conferência ›</button>');}}catch{}
  return h;
})(newsButtons);
portalTasks=(prev=>function(){
  const rows=prev();
  try{for(const r of rows){const m=String(r.target??'').match(/^ix:(\d+)$/);if(!m)continue;const x=ixFind(Number(m[1]));
    if(x?.kind==='press_ap'){r.text='Conferência de imprensa de apresentação';r.due='Os jornalistas esperam por ti';r.urgent=true;}}}catch(e){console.error(e);}
  return rows;
})(portalTasks);
"""

CSS = r"""
/* ===== V5.37 · Apresentação do treinador ===== */
.ap-art{margin:12px 0 4px;padding:14px 18px 16px;border-radius:12px;background:rgba(8,11,18,.6);border:1px solid rgba(255,255,255,.08);border-top:3px solid #ffd56e;position:relative}
.ap-src{position:absolute;right:14px;top:10px;font-size:.7rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#ffd56e}
.ap-art h4{margin:2px 0 10px;font-size:1.25rem;padding-right:150px}
.ap-art p{margin:0 0 8px;line-height:1.5;color:#d5dbe5}
.ap-grid{display:grid;grid-template-columns:230px 1fr;gap:14px;margin-top:12px}
.ap-bio,.ap-ms{padding:12px;border-radius:10px;background:rgba(0,0,0,.28);border:1px solid rgba(255,255,255,.07)}
.ap-bio h5,.ap-ms h5{margin:0 0 10px;font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:#ffd56e}
.ap-bio{display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center}
.ap-pic{position:relative;width:110px;height:110px;margin-bottom:6px}
.ap-ini{display:grid;place-items:center;width:100px;height:100px;border-radius:50%;background:linear-gradient(160deg,#2b3446,#141a26);border:2px solid rgba(255,213,110,.5);font-size:2rem;font-weight:900;color:#ffd56e}
.ap-crest{position:absolute;right:-8px;bottom:-2px}
.ap-bio b{font-size:1.05rem;color:#7fc4ff}
.ap-bio small{color:#9aa4b2}
.ap-ms ul{list-style:none;margin:0;padding:0 0 0 14px;border-left:2px solid rgba(255,255,255,.18)}
.ap-ms li.ap-y{margin:4px 0 6px -21px;display:flex;align-items:center;gap:8px}
.ap-ms li.ap-y::before{content:'';width:12px;height:12px;border-radius:50%;background:#fff}
.ap-ms li.ap-y b{font-size:1rem}
.ap-ms li.ap-m{display:grid;grid-template-columns:22px minmax(90px,auto) 1fr auto;align-items:center;gap:8px;padding:5px 0;border-bottom:1px solid rgba(255,255,255,.05)}
.ap-ms li.ap-m em{font-style:normal;color:#7ee2a0}
.ap-ms li.ap-m.cup em{color:#ffd56e}
.ap-ms li.ap-m small{color:#9aa4b2}
"""

# a parede da sala de imprensa (V5.29/5.30) usa imagens blob: — a regra de segurança só deixava data: e https:
once("img-src data: https:;", "img-src data: blob: https:;", "csp")
once("(e.when==='pre'?'Antevisão':'Depois do jogo')", "(e.when==='ap'?'Apresentação como treinador':e.when==='pre'?'Antevisão':'Depois do jogo')", "ledger")
once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
