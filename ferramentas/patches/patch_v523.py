"""V5.23 · Conferência de imprensa com notícia e sala própria (pedido do utilizador com imagem do FM: «conferência de imprensa
antes do jogo, em notícia, e depois vais para um painel com a conferência de imprensa (fazer animação parada por trás)»).
- Na véspera do jogo (ou no próprio dia, se não houve véspera) chega a notícia «Conferência de imprensa de antevisão» com o
  botão «Ir à conferência ›». Fica «Deve responder» e o «Avançar dia» pede que vás (como os outros pedidos).
- A conferência abre numa sala de imprensa desenhada (parede com o emblema do clube, luzes, mesa com microfones): cartão do
  jornalista (nome e órgão de comunicação inventados), a pergunta ao centro, as respostas em colunas em baixo, a reação à
  resposta anterior e, ao lado, os últimos resultados do adversário (antes do jogo) ou o resultado e a tua forma (depois).
- A conferência depois do jogo (separador «Conferência de imprensa» do resumo) usa a mesma sala.
- A decisão de haver conferência fica presa ao dia do jogo (antes era decidida de novo em cada dia)."""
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
// ===== V5.23 · Conferência de imprensa: notícia na véspera e sala de imprensa =====
newsKinds.press23=['Imprensa','✎'];
const PC23_PRESS=k=>k==='press_pre'||k==='press_post';
// haver ou não conferência decide-se uma vez por jogo (dia do jogo)
ixConfHeld=(prev=>function(opp){
  let fd=null;try{const n=ixNextOfficial();if(n&&(n.home===opp||n.away===opp))fd=fixtureDay(n);}catch{}
  if(fd==null||fd===state.today)return prev(opp);
  const s=ixState(),key=opp+'|'+fd;s.confPlan??={};
  if(!(key in s.confPlan))s.confPlan[key]=ixConfImportant(opp)||Math.random()<.3;
  return s.confPlan[key];
})(ixConfHeld);
function pc23Day(day){
  if(!state?.coachProfileDone||state.match||unempSafe())return;
  const s=ixState();
  for(const x of [...s.pending])if(x.kind==='press_pre'&&x.pc23&&x.pc23.due<day){
    s.pending=s.pending.filter(y=>y!==x);
    const n=state.dailyNews?.find(m=>m.ix===x.id);if(n&&!n.answered)n.answered='Não foste à conferência de antevisão.';
  }
  const next=ixNextOfficial();if(!next)return;
  let fd;try{fd=fixtureDay(next);}catch{return;}
  if(fd<day||fd-day>DAY)return;
  const opp=next.home===state.team?next.away:next.home;
  if(s.pre&&s.pre.ctx.opp===opp&&(s.pre.pc23?.due===fd||s.pre.step>0||s.pre.done)&&state.today-s.pre.day<=3*DAY)return;
  if(!ixConfHeld(opp))return;
  s.pre=ixNew('press_pre','Conferência de antevisão',['imprensa_antes','imprensa_antes','imprensa_antes'],ixCtx({opp}));
  s.pre.pc23={due:fd};
  s.pending.push(s.pre);
  const when=fd===day?'de hoje':'de amanhã';
  pushNews({kind:'press23',mine:true,team:state.team,ix:s.pre.id,text:'Conferência de imprensa de antevisão do jogo '+when+' com o '+club(opp)+'. Os jornalistas esperam por ti na sala de imprensa.'});
}
moodDay=(prev=>function(day){prev(day);try{pc23Day(day);}catch(e){console.error(e);}})(moodDay);
// notícia: botão «Ir à conferência», conta como «Deve responder»
newsButtons=(prev=>function(n){
  const h=prev(n);
  try{if(n?.ix!=null&&!n.answered){const x=ixFind(n.ix);if(x&&PC23_PRESS(x.kind))return h.replace('>Responder</button>','>Ir à conferência ›</button>');}}catch{}
  return h;
})(newsButtons);
ibPending=(prev=>function(n){
  if(prev(n))return true;
  try{return Boolean(n&&n.kind==='press23'&&!n.answered&&ixState().pending.some(x=>x.id===n.ix));}catch{return false;}
})(ibPending);
ibTasks=(prev=>function(){
  const rows=prev();
  try{
    const vis=new Set(ibVisibleNews().filter(n=>n.kind==='press23').map(n=>'ix:'+n.ix));
    return rows.filter(t=>!vis.has(t.target));
  }catch(e){return rows;}
})(ibTasks);
portalTasks=(prev=>function(){
  const rows=prev();
  try{for(const r of rows){const m=String(r.target??'').match(/^ix:(\d+)$/);if(!m)continue;const x=ixFind(Number(m[1]));
    if(x?.kind==='press_pre'&&x.pc23){r.text='Conferência de imprensa de antevisão';r.due='Antes do jogo de '+shortDate(x.pc23.due);r.urgent=true;}}}catch(e){console.error(e);}
  return rows;
})(portalTasks);
// na ficha do jogo e no resumo: em vez das perguntas, o botão para a sala de imprensa
ixQuestionHtml=(prev=>function(sess,attr){
  if(attr!=='data-ix-inline'||!sess||!PC23_PRESS(sess.kind)||sess.done||!sess.items?.[sess.step])return prev(sess,attr);
  const n=sess.items.length,k=sess.step;
  return '<div class="pc-go"><p>'+(k?'Respondeste a '+k+' de '+n+' perguntas. ':'')+'Os jornalistas esperam por ti na sala de imprensa ('+n+' pergunta'+(n>1?'s':'')+').</p>'+
    '<div class="ix-opts"><button class="primary" data-ix-open="'+sess.id+'">Ir à conferência ›</button></div></div>';
})(ixQuestionHtml);
// ---------- a sala de imprensa ----------
const PC23_FIRST=['Ana','Rui','Marta','Pedro','Sofia','Nuno','Inês','Tiago','Carla','Miguel','Joana','Hugo','Rita','Bruno'];
const PC23_LAST=['Moreira','Teixeira','Lopes','Antunes','Vieira','Correia','Matos','Freitas','Pinto','Carvalho','Sardinha','Barros'];
function pc23Journalist(sess,k){
  const r=lrRnd('pc|'+sess.id+'|'+k),f=PC23_FIRST[Math.floor(r()*PC23_FIRST.length)],l=PC23_LAST[Math.floor(r()*PC23_LAST.length)];
  let city='';try{city=clubs[state.team]?.city??'';}catch{}
  const outs=['Diário do Hóquei','Rádio Stique','Jornal da Pista','Canal Desporto 24','Gazeta do Rinque',city?'Rádio '+city:'Rádio Local',city?'Notícias de '+city:'Jornal Regional'];
  return {name:f+' '+l,outlet:outs[Math.floor(r()*outs.length)],ini:f[0]+l[0]};
}
function pc23Crest(id){const m=String(crestBadge(id,40)).match(/src="([^"]+)"/);return m?m[1]:null;}
function pc23Game(sess){
  if(sess.kind==='press_pre'){try{const n=ixNextOfficial();if(n)return n;}catch{}return null;}
  return state.matchSummary?.game??state.matchSummary??null;
}
function pc23Res(g,team){
  const me=g.home===team,r=g.winner==null?'e':g.winner===team?'v':'d',other=me?g.away:g.home;
  return '<li class="'+r+'"><b>'+r.toUpperCase()+'</b>'+crestBadge(g.home,20)+'<span>'+esc(club(g.home))+'</span><em>'+g.a+'–'+g.b+'</em><span>'+esc(club(g.away))+'</span>'+crestBadge(g.away,20)+'</li>';
}
function pc23Side(sess){
  const opp=sess.ctx.opp,g=pc23Game(sess);let h='';
  if(sess.kind==='press_pre'){
    if(g){let ko='';try{ko=matchDate(g)+' · '+(kickoff(g)??'');}catch{}
      h+='<section class="pc-box"><h4>Próximo jogo</h4><div class="pc-vs">'+crestBadge(g.home,40)+'<em>×</em>'+crestBadge(g.away,40)+'</div><p>'+esc(club(g.home))+' – '+esc(club(g.away))+'</p><small>'+esc(g.label)+(ko?' · '+esc(ko):'')+'</small></section>';}
    if(opp!=null){const rec=pm22Recent(opp,5);h+='<section class="pc-box"><h4>Últimos jogos do '+esc(club(opp))+'</h4>'+(rec.length?'<ul class="pc-res">'+rec.map(x=>pc23Res(x,opp)).join('')+'</ul>':'<p class="muted">Sem jogos.</p>')+'</section>';}
  }else{
    if(g&&Number.isFinite(g.a))h+='<section class="pc-box"><h4>Resultado</h4><div class="pc-vs">'+crestBadge(g.home,40)+'<b>'+g.a+' – '+g.b+'</b>'+crestBadge(g.away,40)+'</div><small>'+esc(g.label??'')+'</small></section>';
    const rec=pm22Recent(state.team,5);if(rec.length)h+='<section class="pc-box"><h4>Forma do '+esc(club(state.team))+'</h4><ul class="pc-res">'+rec.map(x=>pc23Res(x,state.team)).join('')+'</ul></section>';
  }
  return h;
}
function pc23Room(sess){
  const ctx=sess.ctx,it=sess.items[sess.step],done=sess.done||!it,pre=sess.kind==='press_pre';
  const crest=pc23Crest(state.team),tint=crestTint(state.team).club||'#ffd56e';
  const scene='<div class="pc-scene" style="--tint:'+tint+(crest?';--crest:url(\''+crest+'\')':'')+'"><div class="pc-wall"><div class="pc-banner">'+esc(club(state.team))+' · Sala de imprensa</div></div><div class="pc-lights"></div>'+
    '<div class="pc-desk"><i class="pc-mic m1"></i><i class="pc-mic m2"></i><i class="pc-mic m3"></i><i class="pc-mic m4"></i><i class="pc-mic m5"></i><span class="pc-plate">'+esc(club(state.team))+'</span></div></div>';
  const g=pc23Game(sess);
  const head='<header class="pc-head"><div><span class="pc-kick">Sala de imprensa</span><h2>'+(pre?'Conferência de antevisão':'Conferência de imprensa')+'</h2>'+
    (g?'<div class="pc-match">'+crestBadge(g.home,22)+'<span>'+esc(club(g.home))+' × '+esc(club(g.away))+'</span>'+crestBadge(g.away,22)+'</div>':'')+'</div><button class="pc-x" data-ix-close aria-label="Fechar">×</button></header>';
  const R=x=>'<p class="pc-you">Tu: «'+esc(ixFill(x.a,ctx))+'»</p><p class="pc-react">'+esc(ixFill(x.t,ctx))+'</p><p class="ix-fx">'+ixFxChips(x.fx,ctx)+'</p>';
  const last=sess.results.at(-1);
  let main='',answers='';
  if(sess.note&&!sess.results.length)main+='<p class="pc-memo">'+esc(sess.note)+'</p>';
  if(!done){
    const cq={...ctx,...(it.x??{})},row=IX_BANK[it.cat][it.i],J=pc23Journalist(sess,sess.step);
    if(last)main+='<div class="pc-last '+(last.good?'ok':'bad')+'"><small>Resposta anterior</small>'+R(last)+'</div>';
    main+='<div class="pc-q"><div class="pc-jr"><span class="pc-av">'+esc(J.ini)+'</span><div><b>'+esc(J.name)+'</b><small>'+esc(J.outlet)+'</small></div><span class="pc-step">Pergunta '+(sess.step+1)+' de '+sess.items.length+'</span></div>'+
      '<p class="pc-qt">«'+esc(ixFill(row[0],cq))+'»</p></div>';
    answers='<div class="pc-answers">'+it.ord.map((tone,pos)=>'<button type="button" data-ix-ans="'+sess.id+':'+pos+'"><span>«'+esc(ixFill(row[1+tone],cq))+'»</span><small>Efeito desconhecido</small></button>').join('')+'</div>';
  }else{
    main+='<div class="pc-end"><h3>Conferência terminada</h3><div class="pc-sum">'+sess.results.map(x=>'<div class="pc-item '+(x.good?'ok':'bad')+'"><p class="pc-qs">«'+esc(ixFill(x.q,ctx))+'»</p>'+R(x)+'</div>').join('')+'</div>'+
      '<button type="button" class="primary" data-ix-close>Sair da sala</button></div>';
  }
  return '<div class="ix-overlay pc-ov" role="dialog" aria-modal="true" aria-label="Conferência de imprensa">'+scene+head+
    '<div class="pc-body"><div class="pc-main">'+main+'</div><aside class="pc-side">'+pc23Side(sess)+'</aside></div>'+answers+'</div>';
}
ixModal=(prev=>function(){
  try{const sess=ixFind(ixOpen);if(sess&&PC23_PRESS(sess.kind))return pc23Room(sess);}catch(e){console.error(e);}
  return prev();
})(ixModal);
document.addEventListener('keydown',e=>{
  if(e.key!=='Escape'||!document.querySelector('.pc-ov')||typeof state==='undefined'||!state)return;
  ixOpen=null;render();
});
"""
CSS = r"""
/* ===== V5.23 · Sala de imprensa ===== */
.pc-go p{margin:0 0 8px;color:#c5ccd8}
.pc-ov{position:fixed;inset:0;z-index:90;display:flex;flex-direction:column;overflow:hidden;background:#07090f;color:#e8ecf3}
.pc-scene{position:absolute;inset:0;z-index:0;pointer-events:none}
.pc-wall{position:absolute;left:0;right:0;top:0;height:66%;background:linear-gradient(180deg,color-mix(in srgb,var(--tint) 34%,#0b0f18) 0%,#0b0f18 100%);overflow:hidden}
.pc-wall::before{content:'';position:absolute;inset:-20px;background-image:var(--crest,none);background-repeat:space;background-size:58px 58px;background-position:0 0;opacity:.13;filter:grayscale(.2)}
.pc-wall::after{content:'';position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 2px,transparent 2px 156px)}
.pc-banner{position:absolute;left:50%;top:18px;transform:translateX(-50%);padding:6px 22px;border-radius:4px;background:rgba(0,0,0,.45);border:1px solid rgba(255,213,110,.35);color:#ffd56e;font-weight:800;letter-spacing:.14em;text-transform:uppercase;font-size:.78rem;z-index:1}
.pc-lights{position:absolute;inset:0;background:radial-gradient(ellipse 22% 38% at 22% 0%,rgba(255,240,200,.16),transparent 70%),radial-gradient(ellipse 22% 38% at 78% 0%,rgba(255,240,200,.16),transparent 70%),radial-gradient(ellipse 40% 30% at 50% 66%,rgba(0,0,0,.0),rgba(0,0,0,.35))}
.pc-desk{position:absolute;left:0;right:0;bottom:0;height:34%;background:linear-gradient(180deg,#1b2231 0%,#0d111a 18%,#070a10 100%);border-top:3px solid color-mix(in srgb,var(--tint) 70%,#ffd56e)}
.pc-plate{position:absolute;left:50%;top:-34px;transform:translateX(-50%);padding:5px 18px;background:#0d111a;border:1px solid rgba(255,255,255,.14);border-radius:3px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-size:.75rem;color:#c5ccd8}
.pc-mic{position:absolute;top:-58px;width:4px;height:56px;background:linear-gradient(#3a4252,#1a1f2a);border-radius:2px}
.pc-mic::before{content:'';position:absolute;left:-7px;top:-14px;width:18px;height:22px;border-radius:9px;background:radial-gradient(circle at 40% 35%,#5b6475,#1c212c 70%)}
.pc-mic.m1{left:41%;transform:rotate(-14deg)}.pc-mic.m2{left:45%;transform:rotate(-6deg)}.pc-mic.m3{left:50%}.pc-mic.m4{left:55%;transform:rotate(7deg)}.pc-mic.m5{left:59%;transform:rotate(15deg)}
.pc-head{position:relative;z-index:1;display:flex;justify-content:space-between;align-items:flex-start;padding:22px 32px 0}
.pc-kick{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:#ffd56e;font-weight:800}
.pc-head h2{margin:2px 0 6px;font-size:1.6rem;text-transform:uppercase;letter-spacing:.04em}
.pc-match{display:flex;align-items:center;gap:8px;color:#c5ccd8;font-weight:600}
.pc-x{width:40px;height:40px;border-radius:50%;border:1px solid rgba(255,255,255,.2);background:rgba(0,0,0,.4);color:#e8ecf3;font-size:1.4rem;cursor:pointer}
.pc-x:hover{border-color:#ffd56e;color:#ffd56e}
.pc-body{position:relative;z-index:1;flex:1;min-height:0;display:grid;grid-template-columns:1fr 360px;gap:24px;padding:14px 32px;overflow:auto}
.pc-main{display:flex;flex-direction:column;gap:14px;justify-content:center;max-width:880px;margin:0 auto;width:100%}
.pc-q{padding:18px 22px;border-radius:14px;background:rgba(8,11,18,.82);border:1px solid rgba(255,213,110,.3);box-shadow:0 18px 50px rgba(0,0,0,.5)}
.pc-jr{display:flex;align-items:center;gap:12px;margin-bottom:10px}
.pc-av{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:#ffd56e;color:#111;font-weight:900}
.pc-jr b{display:block}.pc-jr small{color:#9aa4b2}
.pc-step{margin-left:auto;color:#9aa4b2;font-size:.8rem}
.pc-qt{margin:0;font-size:1.35rem;line-height:1.4;font-weight:600}
.pc-last,.pc-item{padding:10px 14px;border-radius:10px;background:rgba(8,11,18,.7);border-left:4px solid #6b7484}
.pc-last.ok,.pc-item.ok{border-left-color:#7ee2a0}.pc-last.bad,.pc-item.bad{border-left-color:#ff8a7a}
.pc-last small{color:#9aa4b2;text-transform:uppercase;font-size:.68rem;letter-spacing:.08em}
.pc-you{margin:2px 0;font-style:italic}.pc-react{margin:2px 0;color:#c5ccd8}.pc-qs{margin:0 0 2px;color:#9aa4b2}
.pc-memo{margin:0;padding:8px 12px;border-radius:8px;background:rgba(255,213,110,.1);color:#ffd56e}
.pc-end{display:flex;flex-direction:column;gap:10px;align-items:stretch;padding:16px 20px;border-radius:14px;background:rgba(8,11,18,.85);border:1px solid rgba(255,213,110,.3)}
.pc-end h3{margin:0;text-transform:uppercase;letter-spacing:.06em;color:#ffd56e}
.pc-end .primary{align-self:center;min-width:200px}
.pc-sum{display:flex;flex-direction:column;gap:8px;max-height:46vh;overflow:auto}
.pc-side{display:flex;flex-direction:column;gap:12px}
.pc-box{padding:12px 14px;border-radius:12px;background:rgba(8,11,18,.82);border:1px solid rgba(255,255,255,.1)}
.pc-box h4{margin:0 0 8px;font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:#ffd56e}
.pc-box p{margin:6px 0 0;font-weight:700;text-align:center}.pc-box>small{display:block;text-align:center;color:#9aa4b2}
.pc-vs{display:flex;align-items:center;justify-content:center;gap:14px}
.pc-vs em{font-style:normal;color:#9aa4b2}.pc-vs b{font-size:1.6rem}
.pc-res{list-style:none;margin:0;padding:0}
.pc-res li{display:grid;grid-template-columns:22px 20px 1fr auto 1fr 20px;align-items:center;gap:6px;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.06);font-size:.82rem}
.pc-res li b{display:grid;place-items:center;width:20px;height:18px;border-radius:4px;color:#111;font-size:.68rem}
.pc-res li.v b{background:#7ee2a0}.pc-res li.e b{background:#c5ccd8}.pc-res li.d b{background:#ff8a7a}
.pc-res li span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pc-res li span:nth-of-type(2){text-align:right}
.pc-res li em{font-style:normal;font-weight:800}
.pc-answers{position:relative;z-index:1;display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:12px 32px 26px}
.pc-answers button{display:flex;flex-direction:column;justify-content:space-between;gap:8px;min-height:96px;text-align:left;padding:12px 14px;border-radius:12px;border:1px solid rgba(255,255,255,.16);background:rgba(10,14,22,.9);color:#e8ecf3;cursor:pointer;font-size:.95rem}
.pc-answers button:hover{border-color:#ffd56e;background:rgba(40,34,14,.92)}
.pc-answers small{color:#9aa4b2;font-size:.72rem}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
