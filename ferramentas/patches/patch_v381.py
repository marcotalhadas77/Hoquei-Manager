"""V3.81 · Conversas em duas perguntas (a segunda depende da primeira resposta), jogadores que se lembram do tom
(relação com o treinador), conferências só em alguns jogos, Plantel › Promessas com tudo o que foi prometido,
«Conversar» usa o banco de perguntas, confirmar a numeração volta ao Portal."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# «Conversar» no balneário passa a usar as conversas novas
once("talkOpen={pid:p.id,topic:talkTopic(p)};render();", "ixTalkStart(p);", "talkstart")
# promessas à imprensa ficam registadas
once("s.claim=null;", "ixLogPress(claim,o.won);s.claim=null;", "presslog")
# faltar à antevisão só conta quando houve conferência
once("if(skipped){ixApply({press:-1});", "if(skipped&&ixConfHeld(opp)){ixApply({press:-1});", "skip")
# categoria da pergunta atual (para a segunda pergunta da conversa)
once("sess.ctx.qtext=IX_BANK[it.cat][it.i][0];const out=ixResolve(sess,tone);",
     "sess.ctx.qtext=IX_BANK[it.cat][it.i][0];sess.ctx.cat2=it.cat;const out=ixResolve(sess,tone);", "cat2")
# numeração confirmada: volta ao Portal
once("if(t.dataset.num==='confirm'){state.numbersConfirmed=state.year;",
     "if(t.dataset.num==='confirm'){setTimeout(()=>{squadSub=null;tab=tabs[0];playerPageId=null;render();scrollTo(0,0);},150);state.numbersConfirmed=state.year;", "numportal")
# Plantel › Promessas
once("<button data-squad-sub=\"numeros\">Numeração e capitães</button>",
     "<button data-squad-sub=\"numeros\">Numeração e capitães</button><button data-squad-sub=\"promessas\">Promessas</button>", "sqbtn")
once("[['numeros','Numeração'],['capitaes','Capitães']]", "[['numeros','Numeração'],['capitaes','Capitães'],['promessas','Promessas']]", "sqsw")
once("(squadSub==='capitaes'?captainsPage():numbersPage())", "(squadSub==='capitaes'?captainsPage():squadSub==='promessas'?promisesPage():numbersPage())", "sqpage")
once("Plantel · Numeração e capitães</span>", "'+(squadSub==='promessas'?'Plantel · Promessas':'Plantel · Numeração e capitães')+'</span>", "sqkick")

once("if(topic==='capitao'){try{", "if(topic==='capitao'&&/ser capit|braçadeira|não sou capit|devia ser capit|seja o novo capit|capitão na próxima|capitão no jogo/i.test(c.qtext??'')){try{", "capfix")

JS = r"""
// ===== V3.81 =====
// --- relação com cada jogador: lembra-se do tom das conversas ---
function ixRel(p){return p?mood(p).rel??0:0;}
function ixRelLabel(v){return v>=4?['Boa','g']:v<=-3?['Tensa','r']:['Normal','n'];}
ixResolve=(prev=>function(sess,tone){
  const p=state.players[sess.ctx.pid];
  if(sess.kind!=='player'||!p)return prev(sess,tone);
  const follow=String(sess.ctx.cat2??'').startsWith('jogador_seguimento');
  const rel=ixRel(p),bias=rel*.025;
  let out;
  if(follow)out=ixFollowResolve(sess,tone,p,bias);
  else{
    const R=Math.random;let first=true;
    Math.random=()=>{const v=R();if(first){first=false;return Math.min(.999,Math.max(0,v-bias));}return v;};
    try{out=prev(sess,tone);}finally{Math.random=R;}
  }
  const m=mood(p);
  m.rel=Math.max(-10,Math.min(10,(m.rel??0)+(out.good?1:-1)+(tone===2&&!out.good?-1:0)));
  if(rel<=-3&&!out.good)out.text+=' Ainda se lembra de conversas anteriores.';
  if(rel>=4&&out.good)out.text+=' A boa relação entre os dois ajudou.';
  return out;
})(ixResolve);
function ixFollowResolve(sess,tone,p,bias){
  const r=Math.random()-bias,disc=attrOf(p,'Disciplina',10),fx={pid:p.id};let good;
  if(tone===0){good=r<.7;fx.p1=good?{c:2,u:-4}:{u:2};}
  if(tone===1){good=r<.65;fx.p1=good?{c:3,u:-6}:{c:1,u:-2};
    if(['minutos','jovem','posicao'].includes(sess.ctx.topic)&&!p.promise){p.promise={type:'play',left:3};fx.note='Promessa: jogar nos próximos 3 jogos';}}
  if(tone===2){good=disc>=13||r<.35;fx.p1=good?{c:-1,u:1}:{c:-4,u:8};}
  if(tone===3){good=r<.45;fx.p1=good?{c:2,u:-2}:{c:-3,u:5};}
  const T=IX_FOLLOW[tone][good?0:1];
  return {good,fx,text:T[Math.floor(Math.random()*T.length)]};
}
const IX_FOLLOW=[
  [['{jog} acena com a cabeça e sai mais sereno.','A conversa acabou bem. {jog} sente que tem apoio.','{jog} agradece e promete dar tudo no próximo treino.'],
   ['{jog} esperava mais do que palavras bonitas.','{jog} sai calado. Não ficou convencido.','{jog} acha que a conversa não resolveu nada.']],
  [['{jog} aperta-te a mão. Vai cobrar a palavra dada.','{jog} sai entusiasmado com o que ouviu.','{jog} fica motivado, mas vai estar atento ao que prometeste.'],
   ['{jog} aceitou, mas sem grande convicção.','{jog} já ouviu muitas promessas na carreira. Desconfia.','{jog} sorri, mas não parece acreditar.']],
  [['{jog} engole em seco e aceita. É profissional.','{jog} percebe a mensagem e vai trabalhar mais.','A firmeza resultou. {jog} sai focado.'],
   ['{jog} bate com a porta ao sair do gabinete.','{jog} sente-se desrespeitado. O ambiente ficou pesado.','{jog} vai contar aos colegas que foste injusto.']],
  [['{jog} ri-se e a tensão desaparece.','O humor ajudou. {jog} sai mais leve.','{jog} acha graça e despede-se bem-disposto.'],
   ['{jog} não achou graça nenhuma.','{jog} sente que gozaste com um assunto sério.','{jog} sai do gabinete irritado com a brincadeira.']]
];
// --- conversas em duas perguntas: a segunda depende da primeira resposta ---
ixAnswer=(prev=>function(sess,pos){
  if(sess.kind==='player'&&!sess.followed&&sess.step===0&&sess.items.length===1){
    const tone=sess.items[0].ord[pos],cat='jogador_seguimento_'+(tone+1),i=ixPick(cat);
    if(i!=null){sess.items.push({cat,i,ord:ixShuffle()});sess.followed=true;}
  }
  return prev(sess,pos);
})(ixAnswer);
// a relação aparece na janela da conversa e no aviso
ixModal=(prev=>function(){
  const html=prev(),sess=ixFind(ixOpen);
  if(!html||sess?.kind!=='player')return html;
  const p=state.players[sess.ctx.pid];if(!p)return html;
  const [lab,c]=ixRelLabel(ixRel(p));
  return html.replace('</b></div><button class="tk-x"','</b><span class="ix-rel '+c+'">Relação contigo: '+lab+'</span></div><button class="tk-x"');
})(ixModal);
ixQueue=(prev=>function(sess,text,pid){
  if(sess.kind==='player'){const p=state.players[pid],v=ixRel(p);if(v<=-3)text=text.replace(' pede para falar contigo no gabinete.',' pede para falar contigo. Chega tenso ao gabinete.');else if(v>=4)text=text.replace(' pede para falar contigo no gabinete.',' pede uma conversa contigo, com confiança.');}
  return prev(sess,text,pid);
})(ixQueue);
// «Conversar» (balneário/plantel) abre uma conversa do banco
function ixTalkStart(p){
  const s=ixState();
  let sess=s.pending.find(x=>x.kind==='player'&&x.ctx.pid===p.id&&!x.done);
  if(!sess){
    const topic=ixPlayerTopic(p),ctx=ixCtx({pid:p.id,extra:{topic}});
    sess=ixNew('player','Conversa no gabinete',['jogador_'+topic],ctx);
    if(!sess.items.length)return;
    s.pending.push(sess);
  }
  ixOpen=sess.id;render();
}
// --- conferências só em alguns jogos: os importantes e alguns ao acaso ---
function ixConfImportant(opp){
  try{
    const g=state.groups.findIndex(x=>x.includes(state.team));
    const rows=table(g),i=rows.findIndex(r=>r.id===opp),me=rows.findIndex(r=>r.id===state.team);
    if(i>=0&&i<4)return true;
    if(i>=0&&me>=0&&Math.abs(i-me)<=1&&rows[me].j>0)return true;
  }catch{}
  try{const n=managedFixtures()[0];if(n&&(n.knockout||n.stage||/Final|Supertaça|Taça/.test(n.label??'')))return true;}catch{}
  return false;
}
function ixConfHeld(opp){
  const s=ixState(),key=opp+'|'+state.today;
  s.confPlan??={};
  if(!(key in s.confPlan)){
    s.confPlan[key]=ixConfImportant(opp)||Math.random()<.3;
    const keys=Object.keys(s.confPlan);if(keys.length>30)for(const k of keys.slice(0,keys.length-30))delete s.confPlan[k];
  }
  return s.confPlan[key];
}
prematchPage=(prev=>function(){
  const html=prev();
  let next=null;try{next=ixNextOfficial();}catch{}
  if(!next)return html;
  const opp=next.home===state.team?next.away:next.home;
  if(ixConfHeld(opp))return html;
  return html.replace(/<section class="panel ix-press">[\s\S]*?<\/section>/,'<section class="panel ix-press ix-off"><h2>Conferência de antevisão</h2><p class="tr-how">Neste jogo não há conferência de imprensa. As conferências acontecem nos jogos grandes (adversários do topo, taças, finais) e de vez em quando nos outros.</p></section>');
})(prematchPage);
mediaPanels=(prev=>function(game){
  const html=prev(game);
  if(![game.home,game.away].includes(state.team)||game.friendly)return html;
  const opp=rivalOf(game,state.team);
  if(ixConfHeld(opp))return html;
  return html.replace(/<section class="panel ix-press">[\s\S]*?<\/section>/,'');
})(mediaPanels);
// --- promessas à imprensa ---
function ixLogPress(claim,won){
  const log=state.promiseLog??=[];
  log.push({pid:null,type:'press',day:claim.day,status:won?'kept':'broken',end:state.today,opp:claim.opp});
}
IX_PROM.press='Prometer à imprensa ganhar';
// --- Plantel › Promessas ---
function promisesPage(){
  try{ixPromiseScan();}catch{}
  const log=(state.promiseLog??[]).slice().reverse();
  const open=log.filter(x=>x.status==='open'),closed=log.filter(x=>x.status!=='open');
  const kept=closed.filter(x=>x.status==='kept').length,broken=closed.filter(x=>x.status==='broken').length;
  const who=x=>x.pid==null?'<span class="muted">Imprensa'+(x.opp!=null&&clubs[x.opp]?' · contra '+esc(club(x.opp)):'')+'</span>':state.players[x.pid]?playerLink(state.players[x.pid]):'—';
  const st=x=>x.status==='open'?'<span class="pr-st y">Em curso</span> <small class="muted">'+(x.type==='renew'?'até ao fim da época':x.left!=null?'faltam '+x.left+' jogo'+(x.left===1?'':'s'):'')+'</small>':
    x.status==='kept'?'<span class="pr-st g">Cumprida</span>':x.status==='broken'?'<span class="pr-st r">Quebrada</span>':'<span class="pr-st n">Substituída</span>';
  const row=x=>'<tr><td>'+who(x)+'</td><td>'+esc(IX_PROM[x.type]??x.type)+'</td><td>'+shortDate(x.day)+'</td><td>'+st(x)+'</td><td>'+(x.end?shortDate(x.end):'—')+'</td></tr>';
  const tableHtml=list=>'<div class="scroll"><table class="fx-table"><thead><tr><th>Jogador</th><th>Promessa</th><th>Feita</th><th>Estado</th><th>Fechada</th></tr></thead><tbody>'+list.map(row).join('')+'</tbody></table></div>';
  const total=kept+broken,rate=total?Math.round(100*kept/total):null;
  return '<section class="fx-month"><header><span>Promessas em curso</span><small>'+open.length+' por cumprir</small></header>'+(open.length?tableHtml(open):'<p class="fx-empty">Não tens promessas por cumprir.</p>')+'</section>'+
    '<section class="fx-month"><header><span>Histórico de promessas</span><small>'+kept+' cumpridas · '+broken+' quebradas'+(rate!=null?' · '+rate+'% cumpridas':'')+'</small></header>'+(closed.length?tableHtml(closed.slice(0,60)):'<p class="fx-empty">Ainda não há promessas fechadas.</p>')+
    '<p class="tr-how">As promessas nascem nas conversas do gabinete e nas conferências de imprensa. Cumprir dá confiança; quebrar deixa o jogador inquieto e os adeptos e a imprensa desconfiados.</p></section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.81 ===== */
.ix-rel{display:inline-block;margin-top:4px;font-size:.75rem;font-weight:700;padding:2px 9px;border-radius:999px;background:#ffffff0d;width:max-content}
.ix-rel.g{color:#7be0a0}.ix-rel.r{color:#ff8f8f}.ix-rel.n{color:var(--muted)}
.ix-off{opacity:.75}
.sq-sub{display:flex;gap:8px;flex-wrap:wrap}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
