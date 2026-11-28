"""V3.77 · Interações: conferências de imprensa (antes e depois), balneário com vida própria, pedidos dos jogadores,
reuniões com a direção, palestras antes e no fim do jogo e adeptos. Banco de +1000 perguntas em base/interacoes/."""
import pathlib, sys, json, collections

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[2]
PASTA = ROOT / "base" / "interacoes"

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ---- banco de perguntas ----
bank, seen, total = {}, collections.Counter(), 0
for f in sorted(PASTA.glob("*.txt")):
    if f.name == "LEIA-ME.txt":
        continue
    cat = f.stem
    rows = []
    for line in f.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if cat == "palestra_antes":
            if len(parts) != 2: raise SystemExit(f"{f.name}: linha inválida: {line[:60]}")
            rows.append([int(parts[0]) - 1, parts[1]]); key = parts[1]
        elif cat == "palestra_fim":
            if len(parts) != 3: raise SystemExit(f"{f.name}: linha inválida: {line[:60]}")
            rows.append([parts[0], int(parts[1]) - 1, parts[2]]); key = parts[2]
        else:
            if len(parts) != 5: raise SystemExit(f"{f.name}: linha inválida: {line[:60]}")
            rows.append(parts); key = parts[0]
        seen[key] += 1
    bank[cat] = rows
    total += len(rows)
dups = [k for k, c in seen.items() if c > 1]
if dups:
    raise SystemExit("Perguntas repetidas: " + "; ".join(dups[:5]))
print("banco de interações:", total, "entradas")

JS = r"""
// ===== V3.77 · Interações (imprensa, balneário, jogadores, direção, palestras, adeptos) =====
const IX_BANK=__BANK__;
const IX_TOTAL=__TOTAL__;
let ixOpen=null;
function ixState(){state.ix??={pending:[],used:{},seq:0,boardMod:0,pressMod:0};return state.ix;}
function ixPick(cat,filter){
  const bank=IX_BANK[cat];if(!bank?.length)return null;
  const s=ixState(),used=s.used[cat]??=[];
  let free=bank.map((_,i)=>i).filter(i=>!used.includes(i)&&(!filter||filter(bank[i])));
  if(!free.length){s.used[cat]=used.filter(i=>filter&&!filter(bank[i]));free=bank.map((_,i)=>i).filter(i=>!filter||filter(bank[i]));}
  if(!free.length)return null;
  const i=free[Math.floor(Math.random()*free.length)];s.used[cat].push(i);return i;
}
function ixShuffle(){const a=[0,1,2,3];for(let i=3;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
function ixFill(t,c){return String(t).replace(/\{(adv|clube|jog|jog2)\}/g,(m,k)=>c?.[k]??m);}
function ixSquad(){return squad().filter(p=>!p.retired&&p.team===state.team);}
function ixCtx(o={}){
  const sq=ixSquad(),top=[...sq].sort((a,b)=>b.rating-a.rating).slice(0,6);
  let next=null;try{next=managedFixtures()[0];}catch{}
  const opp=o.opp??(next?(next.home===state.team?next.away:next.home):null);
  const p=o.pid!=null?state.players[o.pid]:newsRandom(top.length?top:sq);
  const q=o.pid2!=null?state.players[o.pid2]:newsRandom(sq.filter(x=>x!==p));
  return {clube:club(state.team),adv:opp!=null&&clubs[opp]?club(opp):'adversário',opp,jog:p?.name??'o capitão',jog2:q?.name??'um colega',pid:p?.id??null,pid2:q?.id??null,...o.extra};
}
function ixNew(kind,title,cats,ctx){
  const s=ixState();s.seq++;
  const items=cats.map(c=>({cat:c,i:ixPick(c),ord:ixShuffle()})).filter(x=>x.i!=null);
  return {id:s.seq,kind,title,items,step:0,results:[],ctx,day:state.today};
}
const ixClamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function ixTeamConf(d){if(!d)return;for(const p of ixSquad())p.confidence=ixClamp(Math.round((p.confidence??70)+d),25,100);}
function ixApply(fx){
  const s=ixState();
  ixTeamConf(fx.team);
  if(fx.fans)changeFanMood(fx.fans);
  if(fx.board)s.boardMod=ixClamp((s.boardMod??0)+fx.board,-30,30);
  if(fx.press)s.pressMod=ixClamp((s.pressMod??0)+fx.press,-30,30);
  if(fx.money){try{postFinance(state,owningClub(state.team),'boardBudget',fx.money,'Reforço de orçamento aprovado pela direção');}catch(e){console.error(e);}}
  for(const [k,pk] of [['p1','pid'],['p2','pid2']]){
    const d=fx[k],p=state.players[fx[pk]];
    if(d&&p&&p.team===state.team)moodShift(p,{confidence:d.c??0,unrest:d.u??0,form:d.f??0,fitness:d.e??0});
  }
}
function ixFxChips(fx,ctx){
  const out=[],ch=(v,t,inv)=>{if(!v)return;const good=inv?v<0:v>0;out.push('<span class="'+(good?'g':'r')+'">'+t+' '+(v>0?'+':'')+v+'</span>');};
  ch(fx.team,'Confiança do plantel');ch(fx.fans,'Adeptos');ch(fx.board,'Direção');ch(fx.press,'Imprensa');
  if(fx.money)out.push('<span class="g">Orçamento +'+cash(fx.money)+'</span>');
  for(const [k,pk] of [['p1','pid'],['p2','pid2']]){const d=fx[k],p=state.players[fx[pk]];if(!d||!p)continue;
    ch(d.c,esc(p.name)+' · confiança');ch(d.u,esc(p.name)+' · inquietação',true);ch(d.f,esc(p.name)+' · forma');}
  if(fx.note)out.push('<span class="n">'+esc(fx.note)+'</span>');
  return out.join('');
}
const IX_TXT={
  press:[['A imprensa gostou da serenidade.','Os jornais acharam a resposta morna e pouco ambiciosa.'],
    ['A confiança passou para os adeptos e para o balneário.','Soou a arrogância. Vai haver quem cobre estas palavras.'],
    ['A frontalidade agradou aos adeptos.','Polémica! A direção não gostou do tom.'],
    ['A sala riu-se. Boa disposição no ar.','Os jornalistas acharam que fugiste à pergunta.']],
  locker:[['Os dois aceitaram a conversa. O ambiente acalmou.','Houve quem achasse que foste brando demais.'],
    ['{jog} sentiu-se protegido. O grupo aceitou.','O balneário achou que tomaste partido. {jog2} ficou magoado.'],
    ['O balneário percebeu a mensagem: há regras.','O castigo caiu mal. O ambiente ficou pesado.'],
    ['O grupo riu-se e seguiu em frente.','A tua autoridade ficou em causa. Há quem tenha reparado.']],
  player:[['{jog} sentiu-se ouvido e saiu mais tranquilo.','{jog} queria mais do que palavras.'],
    ['{jog} sai satisfeito. Mas vai lembrar-se do que prometeste.','{jog} aceitou, mas não ficou convencido.'],
    ['{jog} é profissional e aceitou a decisão.','{jog} reagiu mal. Ficou ressentido.'],
    ['{jog} riu-se e aliviou a pressão.','{jog} sentiu que não levaste o assunto a sério.']],
  board:[['A direção gostou da forma como falaste.','A direção achou a resposta pouco convincente.'],
    ['A ambição convenceu a direção.','A direção achou que estás a pedir demais.'],
    ['A direção respeitou a firmeza.','A direção não gostou do tom de ultimato.'],
    ['O presidente riu-se. Ambiente leve.','A direção achou que não estás a levar a reunião a sério.']],
  fans:[['Os adeptos agradeceram a proximidade.','Alguns adeptos acharam a resposta fria.'],
    ['Os adeptos ficaram entusiasmados.','Os adeptos vão cobrar esta promessa.'],
    ['A firmeza foi respeitada.','A resposta caiu muito mal entre os adeptos.'],
    ['Os adeptos acharam piada.','Os adeptos sentiram-se gozados.']]
};
function ixResolve(sess,tone){
  const c=sess.ctx,r=Math.random(),k=sess.kind;
  const res=c.res;// 'v','e','d' depois do jogo
  let good,fx={pid:c.pid,pid2:c.pid2};
  const p1=state.players[c.pid],disc=p1?attrOf(p1,'Disciplina',10):10;
  if(k==='press_pre'||k==='press_post'){
    const post=k==='press_post';
    good=r<([.75,.6,.45,.5][tone]+(post&&res==='v'?.1:0)-(post&&res==='d'&&tone===1?.15:0));
    if(tone===0)Object.assign(fx,good?{team:1,press:2}:{fans:-1,press:-1});
    if(tone===1){Object.assign(fx,good?{team:2,fans:3}:{team:-1,press:-2});if(!post&&c.opp!=null)ixState().claim={opp:c.opp,day:state.today};}
    if(tone===2)Object.assign(fx,good?{fans:3,team:post&&res==='d'?2:1}:{board:-3,press:-4});
    if(tone===3)Object.assign(fx,good?{press:1,fans:1}:{press:-3});
    return {good,fx,text:IX_TXT.press[tone][good?0:1]};
  }
  if(k==='locker'){
    if(tone===0){good=r<.7;fx.p1={c:good?3:0,u:good?-5:3};fx.p2={c:good?2:0,u:good?-4:0};fx.team=good?1:0;}
    if(tone===1){good=r<.5;fx.p1={c:5,u:-10};fx.p2={c:-3,u:6};fx.team=good?1:-1;}
    if(tone===2){good=r<.55;fx.p1={c:disc>=14?-2:-4,u:disc>=14?3:8};fx.p2={c:-1,u:2};fx.team=good?2:-2;}
    if(tone===3){good=r<.4;fx.team=good?1:-2;if(!good)fx.p1={u:3};}
    return {good,fx,text:IX_TXT.locker[tone][good?0:1]};
  }
  if(k==='player'){
    const topic=c.topic,m=p1?mood(p1):null;
    if(tone===0){good=r<.65;fx.p1=good?{c:3,u:-8}:{u:4};}
    if(tone===1){good=r<.75;fx.p1=good?{c:6,u:-15}:{c:2,u:-4};
      if(p1){
        if(['minutos','jovem','posicao','capitao'].includes(topic)){p1.promise={type:'play',left:3};fx.note='Promessa: jogar nos próximos 3 jogos';}
        if(topic==='aumento'&&p1.wage){p1.wage=Math.round(p1.wage*1.1);fx.note='Salário de '+p1.name+' sobe 10%';fx.board=-2;}
        if(topic==='sair'&&m){m.wantsOut=false;p1.promise={type:'renew',year:state.year};fx.note=p1.name+' fica, à espera de renovação';}
        if(topic==='pessoal'){fx.p1.e=5;fx.p1.f=1;}
      }}
    if(tone===2){good=disc>=13||r<.3;fx.p1=good?{c:-1,u:2}:{c:-5,u:topic==='sair'?15:12};if(!good&&topic==='sair'&&m&&m.unrest>=50)m.wantsOut=true;}
    if(tone===3){good=r<.45;fx.p1=good?{c:2,u:-3}:{c:-3,u:8};}
    if(p1){p1.talkCooldownUntil=state.today+28*DAY;p1.benchStreak=0;mood(p1).talkedDay=state.today;}
    return {good,fx,text:IX_TXT.player[tone][good?0:1]};
  }
  if(k==='board'||k==='board_ask'){
    const sat=(boardSatisfaction()-50)/150;
    if(k==='board_ask'){
      good=r<[.7,.55,.35,.35][tone]+sat;
      fx.board=good?[3,5,2,1][tone]:[-1,-2,-6,-4][tone];
      return {good,fx,text:IX_TXT.board[tone][good?0:1]};
    }
    good=r<[.45,.4,.3,.2][tone]+sat;
    const req=c.req;
    if(good){
      if(req==='orcamento'){const bal=Math.abs(state.finances?.[owningClub(state.team)]?.balance??100000);fx.money=Math.round(ixClamp(bal*.06,10000,120000)/1000)*1000;fx.note='Pedido aprovado';}
      if(req==='pavilhao'){fx.fans=5;fx.team=2;fx.note='Obras aprovadas: melhores condições no pavilhão';}
      if(req==='formacao'){fx.board=4;fx.fans=2;fx.note='Mais apoio à formação aprovado';}
      if(req==='contrato'){const co=userCoach();if(co){co.contractEnd=Math.max(co.contractEnd??state.year,state.year)+1;fx.note='Contrato renovado até '+(co.contractEnd+1);}fx.board=2;}
    }else{fx.board=tone===2?-6:tone===3?-4:-3;fx.note='Pedido recusado';}
    return {good,fx,text:IX_TXT.board[tone][good?0:1]};
  }
  // adeptos
  const angry=c.cat==='adeptos_protesto';
  if(tone===0){good=r<.7;fx.fans=good?4:-1;}
  if(tone===1){good=r<.6;Object.assign(fx,good?{fans:6,team:1}:{fans:-2});}
  if(tone===2){good=r<(angry?.35:.5);Object.assign(fx,angry?{fans:good?3:-7}:good?{board:2}:{fans:-3});}
  if(tone===3){good=r<.45;fx.fans=good?3:-4;}
  return {good,fx,text:IX_TXT.fans[tone][good?0:1]};
}
function ixAnswer(sess,pos){
  const it=sess.items[sess.step];if(!it||sess.done)return;
  const tone=it.ord[pos];
  const out=ixResolve(sess,tone);
  ixApply(out.fx);
  sess.results.push({q:IX_BANK[it.cat][it.i][0],a:IX_BANK[it.cat][it.i][1+tone],t:out.text,good:out.good,fx:out.fx});
  sess.step++;
  if(sess.step>=sess.items.length){
    sess.done=true;
    const s=ixState();s.pending=s.pending.filter(x=>x.id!==sess.id);if(!['press_pre','press_post'].includes(sess.kind))s.lastDone=sess;
    const n=state.dailyNews?.find(x=>x.ix===sess.id);
    if(n)n.answered=sess.results.map(x=>ixFill(x.t,sess.ctx)).join(' ');
  }
  commit();
}
function ixQuestionHtml(sess,attr){
  const res=sess.results.map(x=>'<div class="ix-done '+(x.good?'ok':'bad')+'"><p class="ix-q">«'+esc(ixFill(x.q,sess.ctx))+'»</p><p class="ix-a">Tu: «'+esc(ixFill(x.a,sess.ctx))+'»</p><p class="ix-r">'+esc(ixFill(x.t,sess.ctx))+'</p><p class="ix-fx">'+ixFxChips(x.fx,sess.ctx)+'</p></div>').join('');
  const it=sess.items[sess.step];
  if(!it)return res;
  const row=IX_BANK[it.cat][it.i];
  return res+(sess.items.length>1?'<small class="ix-step">Pergunta '+(sess.step+1)+' de '+sess.items.length+'</small>':'')+
    '<p class="ix-q ix-now">«'+esc(ixFill(row[0],sess.ctx))+'»</p><div class="ix-opts">'+
    it.ord.map((tone,pos)=>'<button '+attr+'="'+sess.id+':'+pos+'">«'+esc(ixFill(row[1+tone],sess.ctx))+'»<small>Efeito desconhecido</small></button>').join('')+'</div>';
}
function ixFind(id){const s=ixState();return s.pending.find(x=>x.id===id)??[s.pre,s.post,s.lastDone].find(x=>x?.id===id)??null;}
function ixModal(){
  const sess=ixFind(ixOpen);if(!sess)return '';
  const p=state.players[sess.ctx.pid];
  return '<div class="tk-overlay ix-overlay" role="dialog" aria-modal="true"><div class="tk-box ix-box"><header>'+(sess.kind==='player'&&p?crestBadge(p.team,34):crestBadge(state.team,34))+
    '<div><small>'+esc(sess.title)+'</small><b>'+(sess.kind==='player'&&p?playerLink(p):esc(club(state.team)))+'</b></div><button class="tk-x" data-ix-close aria-label="Fechar">×</button></header>'+
    ixQuestionHtml(sess,'data-ix-ans')+(sess.done?'<div class="tk-actions"><button class="primary" data-ix-close>Fechar</button></div>':'')+'</div></div>';
}
// ---- acontecimentos diários ----
function ixQueue(sess,text,pid){
  const s=ixState();s.pending.push(sess);
  pushNews({kind:sess.kind==='locker'?'unrest':sess.kind==='player'?'ixask':sess.kind==='fans'?'fans':'board',mine:true,team:state.team,pid,ix:sess.id,text});
}
function ixPlayerTopic(p){
  const m=mood(p),age=playerAgeNow(p);
  if(m.wantsOut)return 'sair';
  if((p.benchStreak??0)>=2)return 'minutos';
  if(age<=21&&Math.random()<.6)return 'jovem';
  if(p.contractEnd===state.year&&Math.random()<.6)return 'aumento';
  if(attrOf(p,'Liderança',10)>=14&&Math.random()<.3)return 'capitao';
  return newsRandom(['pessoal','treino','posicao','aumento','minutos','pessoal']);
}
function ixDaily(day){
  if(!state?.players||!state.coachProfileDone||state.match)return;
  const s=ixState();
  if(new Date(day).getUTCDay()===1){s.boardMod=Math.round((s.boardMod??0)*.85);s.pressMod=Math.round((s.pressMod??0)*.85);}
  // pedidos sem resposta há mais de 7 dias
  for(const p of [...s.pending]){
    if(day-p.day<=7*DAY)continue;
    s.pending=s.pending.filter(x=>x!==p);
    const n=state.dailyNews?.find(x=>x.ix===p.id);if(n)n.answered='Ficou sem resposta.';
    const fx={pid:p.ctx.pid};
    if(p.kind==='player')fx.p1={c:-2,u:6};else if(p.kind==='locker')fx.team=-1;else if(p.kind==='fans')fx.fans=-2;else fx.board=-3;
    ixApply(fx);
    pushNews({kind:'board',mine:true,team:state.team,text:'Ficou sem resposta: '+p.title.toLowerCase()+'.'+(p.kind==='player'&&state.players[p.ctx.pid]?' '+state.players[p.ctx.pid].name+' sentiu-se ignorado.':'')});
  }
  if(s.pending.length>=3)return;
  const sq=ixSquad().filter(p=>isTransferable(p));
  const r=Math.random();
  if(r<.12&&sq.length>=2){
    const a=newsRandom(sq),b=newsRandom(sq.filter(x=>x!==a));
    const ctx=ixCtx({pid:a.id,pid2:b.id}),sess=ixNew('locker','Balneário',['balneario'],ctx);
    if(sess.items.length)ixQueue(sess,'Balneário: '+ixFill(IX_BANK.balneario[sess.items[0].i][0],ctx).replace(/\s*(O que fazes\?|Como reages\?)$/,''),a.id);
  }else if(r<.24){
    const free=sq.filter(p=>!(p.talkCooldownUntil&&day<p.talkCooldownUntil));
    if(free.length){
      const p=newsRandom(free),topic=ixPlayerTopic(p),ctx=ixCtx({pid:p.id,extra:{topic}});
      const sess=ixNew('player','Pedido de conversa',['jogador_'+topic],ctx);
      if(sess.items.length)ixQueue(sess,p.name+' pede para falar contigo no gabinete.',p.id);
    }
  }else if(r<.31){
    const mood=fansState().mood,cat=mood<40?'adeptos_protesto':mood>=70?'adeptos_festa':'adeptos_geral';
    const ctx=ixCtx({extra:{cat}}),sess=ixNew('fans','Adeptos',[cat],ctx);
    if(sess.items.length)ixQueue(sess,'Adeptos: '+ixFill(IX_BANK[cat][sess.items[0].i][0],ctx).replace(/\s*(O que fazes\?|Aceitas\?|Vais ter com eles\?)$/,''),ctx.pid);
  }else if(r<.35){
    const ctx=ixCtx(),sess=ixNew('board_ask','A direção quer falar contigo',['direcao_avaliacao'],ctx);
    if(sess.items.length)ixQueue(sess,'A direção chama-te ao gabinete do presidente.',null);
  }
}
moodDay=(prev=>function(day){prev(day);try{ixDaily(day);}catch(e){console.error(e);}})(moodDay);
newsKinds.ixask=['Pedido de jogador','?'];
newsButtons=(prev=>function(n){
  if(n.ix==null)return prev(n);
  if(n.answered)return '<p class="news-answer">↳ '+esc(n.answered)+'</p>';
  return ixState().pending.some(x=>x.id===n.ix)?'<div class="news-actions"><button data-ix-open="'+n.ix+'">Responder</button></div>':'';
})(newsButtons);
portalTasks=(prev=>function(){
  const rows=prev();
  try{for(const s of ixState().pending)rows.unshift({text:s.title+(s.kind==='player'&&state.players[s.ctx.pid]?' · '+state.players[s.ctx.pid].name:''),due:'Prazo: '+shortDate(s.day+7*DAY),urgent:state.today-s.day>=5*DAY,target:'ix:'+s.id});}catch(e){console.error(e);}
  return rows;
})(portalTasks);
// a direção e a imprensa contam no Gabinete
boardSatisfaction=(prev=>function(){return ixClamp(Math.round(prev()+(state?.ix?.boardMod??0)),0,100);})(boardSatisfaction);
pressTone=(prev=>function(){return ixClamp(Math.round(prev()+(state?.ix?.pressMod??0)),0,100);})(pressTone);
// ---- reunião pedida à direção ----
const IX_REQ={orcamento:'Mais orçamento para reforços',pavilhao:'Obras no pavilhão',formacao:'Apostar na formação',contrato:'Renovar o meu contrato'};
boardPage=(prev=>function(){
  const s=ixState(),wait=s.boardNext&&state.today<s.boardNext;
  return prev()+'<section class="panel ix-meet"><h2>Reunião com a direção</h2><p class="tr-how">Pede uma reunião ao presidente. A resposta depende da satisfação da direção e da forma como falares. Uma reunião de cada vez, de 30 em 30 dias.</p>'+
    (wait?'<p class="muted">Próxima reunião possível a '+shortDate(s.boardNext)+'.</p>':'<div class="ix-req">'+Object.entries(IX_REQ).map(([k,v])=>'<button data-ix-board="'+k+'">'+v+'</button>').join('')+'</div>')+'</section>';
})(boardPage);
// ---- palestras (antes e no fim do jogo) ----
function ixTalkOptions(lines){
  const out=[];for(let t=0;t<4;t++){const c=lines.map((l,i)=>[l,i]).filter(([l])=>l.tone===t);if(c.length)out.push(newsRandom(c));}
  return out;
}
function ixTalkMake(kind,res,opp){
  const s=ixState(),cat=kind==='pre'?'palestra_antes':'palestra_fim';
  const bank=IX_BANK[cat].map((r,i)=>kind==='pre'?{tone:r[0],text:r[1],i}:{res:r[0],tone:r[1],text:r[2],i}).filter(l=>kind==='pre'||l.res===res);
  const used=s.used[cat]??=[];
  let pool=bank.filter(l=>!used.includes(l.i));
  if(ixTalkOptions(pool).length<4){s.used[cat]=used.filter(i=>!bank.some(l=>l.i===i));pool=bank;}
  const opts=ixTalkOptions(pool).map(([l])=>l);
  for(const l of opts)s.used[cat].push(l.i);
  return {kind,res,opp,day:state.today,opts:opts.map(l=>({tone:l.tone,text:l.text})),done:null};
}
function ixTalkResolve(t,pos){
  const o=t.opts[pos];if(!o||t.done)return;
  const r=Math.random(),lastLost=(()=>{try{const g=teamCalendar().filter(g=>isPlayed(g)&&!g.friendly).slice(-1)[0];return g?matchOutcome(g).lost:false;}catch{return false;}})();
  let base,good;
  if(o.tone===0){good=r<.75;base=good?2:0;}
  if(o.tone===1){good=r<(t.kind==='end'&&t.res==='d'?.6:.7);base=good?4:-1;}
  if(o.tone===2){good=r<((t.kind==='pre'&&lastLost)||(t.kind==='end'&&t.res!=='v')?.6:.35);base=good?3:-4;}
  if(o.tone===3){good=r<.5;base=good?3:-2;}
  const rows=[];
  for(const p of ixSquad()){
    const disc=attrOf(p,'Disciplina',10),lead=attrOf(p,'Liderança',10);
    let d=base+Math.round((Math.random()-.5)*3);
    if(base<0&&disc>=14)d=Math.round(d/2);
    if(o.tone===2&&disc<=7)d-=2;
    if(o.tone===3&&lead>=15)d-=1;
    p.confidence=ixClamp(Math.round((p.confidence??70)+d),25,100);
    if(t.kind==='pre')moodShift(p,{form:d>=3?.5:d<=-3?-.5:0});
    rows.push([p,d]);
  }
  const word=d=>d>=4?['Motivado','g']:d>=1?['Concentrado','g']:d===0?['Indiferente','n']:d>=-3?['Nervoso','y']:['Irritado','r'];
  t.done={pos,good,text:good?['O grupo ouviu com atenção. A mensagem passou.','O balneário explodiu de energia.','A exigência acordou a equipa.','Risos no balneário. A tensão desapareceu.'][o.tone]:['A mensagem passou ao lado de muitos.','Soou a promessas vazias.','A dureza caiu mal. Há caras fechadas.','Ninguém levou a palestra a sério.'][o.tone],
    rows:rows.sort((a,b)=>b[1]-a[1]).slice(0,10).map(([p,d])=>[p.id,...word(d)]),avg:Math.round(rows.reduce((s,x)=>s+x[1],0)/Math.max(1,rows.length))};
  commit();
}
function ixTalkPanel(t,attr,title){
  const ctx=ixCtx({opp:t.opp});
  if(t.done){const o=t.opts[t.done.pos];
    return '<section class="panel ix-talk"><h2>'+title+'</h2><p class="ix-a">Tu: «'+esc(ixFill(o.text,ctx))+'»</p><p class="ix-r '+(t.done.good?'ok':'bad')+'">'+esc(t.done.text)+' <span class="ix-fx"><span class="'+(t.done.avg>=0?'g':'r')+'">Confiança média '+(t.done.avg>=0?'+':'')+t.done.avg+'</span></span></p>'+
      '<div class="ix-body">'+t.done.rows.map(([id,w,c])=>{const p=state.players[id];return p?'<span class="ix-bl '+c+'">'+esc(p.name)+' · '+w+'</span>':'';}).join('')+'</div></section>';}
  return '<section class="panel ix-talk"><h2>'+title+'</h2><p class="tr-how">O efeito só se sabe depois de falares. Depois vês a reação de cada jogador.</p><div class="ix-opts">'+
    t.opts.map((o,i)=>'<button '+attr+'="'+i+'">«'+esc(ixFill(o.text,ctx))+'»<small>Efeito desconhecido</small></button>').join('')+'</div></section>';
}
// ---- antes do jogo: conferência de antevisão + palestra ----
function ixNextOfficial(){let n=null;try{n=managedFixtures()[0];}catch{}return n&&!n.friendly&&[n.home,n.away].includes(state.team)?n:null;}
prematchPage=(prev=>function(){
  const html=prev(),next=ixNextOfficial();
  if(!next||!state?.coachProfileDone)return html;
  const s=ixState(),opp=next.home===state.team?next.away:next.home;
  if(!s.pre||s.pre.ctx.opp!==opp||state.today-s.pre.day>3*DAY)s.pre=ixNew('press_pre','Conferência de antevisão',['imprensa_antes','imprensa_antes','imprensa_antes'],ixCtx({opp}));
  if(!s.preTalk||s.preTalk.opp!==opp||state.today-s.preTalk.day>3*DAY)s.preTalk=ixTalkMake('pre',null,opp);
  const panels='<div class="ix-pm"><section class="panel ix-press"><h2>Conferência de antevisão</h2><p class="tr-how">Três perguntas dos jornalistas. As respostas mexem com o plantel, os adeptos, a direção e a imprensa. Se prometeres ganhar, vão lembrar-se.</p>'+ixQuestionHtml(s.pre,'data-ix-inline')+'</section>'+
    ixTalkPanel(s.preTalk,'data-ix-pretalk','Palestra antes do jogo')+'</div>';
  return html.replace('<div class="pm-actions">',panels+'<div class="pm-actions">');
})(prematchPage);
// ---- depois do jogo: conferência com memória + palestra final ----
mediaPanels=(prev=>function(game){
  const html=prev(game);
  if(![game.home,game.away].includes(state.team)||game.friendly||!state.coachProfileDone)return html;
  const s=ixState(),o=matchOutcome(game),opp=rivalOf(game,state.team),res=o.won?'v':o.lost?'d':'e';
  if(!s.post||s.post.ctx.opp!==opp||s.post.day!==state.today){
    const cats=[],cat={v:'imprensa_vitoria',d:'imprensa_derrota',e:'imprensa_empate'}[res];
    const claim=s.claim&&s.claim.opp===opp&&state.today-s.claim.day<=4*DAY?s.claim:null;
    let note='';
    if(claim){
      cats.push(o.won?'imprensa_promessa_cumprida':'imprensa_promessa_falhada');
      ixApply(o.won?{fans:4,board:2,press:3}:{fans:-5,board:-3,press:-4});
      note=o.won?'Prometeste ganhar e cumpriste. Adeptos +4 · Direção +2 · Imprensa +3.':'Prometeste ganhar e falhaste. Adeptos −5 · Direção −3 · Imprensa −4.';
      s.claim=null;
    }
    const skipped=!(s.pre&&s.pre.ctx.opp===opp&&s.pre.step>0);
    if(skipped){ixApply({press:-1});note+=(note?' ':'')+'Não fizeste a conferência de antevisão: Imprensa −1.';}
    while(cats.length<3)cats.push(cat);
    s.post=ixNew('press_post','Conferência de imprensa',cats,ixCtx({opp,extra:{res}}));s.post.note=note;
    s.postTalk=ixTalkMake('end',res,opp);
  }
  const press='<section class="panel ix-press"><h2>Conferência de imprensa</h2>'+(s.post.note?'<p class="ix-memo">'+esc(s.post.note)+'</p>':'')+ixQuestionHtml(s.post,'data-ix-inline')+'</section>';
  const talk=ixTalkPanel(s.postTalk,'data-ix-endtalk','Palestra no fim do jogo');
  return html.replace(/<h3>Conferência de imprensa<\/h3>[\s\S]*?<\/section>/,'</section>'+press+talk);
})(mediaPanels);
// ---- cliques ----
renderView=(prev=>function(){prev();document.body.querySelector('.ix-overlay')?.remove();if(state&&ixOpen!=null&&!state.match){const d=document.createElement('div');d.innerHTML=ixModal();if(d.firstChild)document.body.append(d.firstChild);else ixOpen=null;}})(renderView);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-ix-open],[data-ix-close],[data-ix-ans],[data-ix-inline],[data-ix-pretalk],[data-ix-endtalk],[data-ix-board],[data-act="open-pending"][data-view^="ix:"]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const s=ixState();
  if(t.dataset.view?.startsWith('ix:')){ixOpen=Number(t.dataset.view.slice(3));render();return;}
  if(t.dataset.ixOpen){ixOpen=Number(t.dataset.ixOpen);render();return;}
  if(t.hasAttribute('data-ix-close')){ixOpen=null;render();return;}
  const ans=t.dataset.ixAns??t.dataset.ixInline;
  if(ans){const [id,pos]=ans.split(':').map(Number);const sess=ixFind(id);if(sess)ixAnswer(sess,pos);return;}
  if(t.dataset.ixPretalk!=null&&s.preTalk){ixTalkResolve(s.preTalk,Number(t.dataset.ixPretalk));return;}
  if(t.dataset.ixEndtalk!=null&&s.postTalk){ixTalkResolve(s.postTalk,Number(t.dataset.ixEndtalk));return;}
  if(t.dataset.ixBoard){
    if(s.boardNext&&state.today<s.boardNext)return message('Ainda não podes pedir outra reunião.');
    const req=t.dataset.ixBoard,sess=ixNew('board','Reunião com a direção · '+IX_REQ[req],['direcao_'+req],ixCtx({extra:{req}}));
    if(!sess.items.length)return;
    s.boardNext=state.today+30*DAY;s.pending.push(sess);ixOpen=sess.id;commit();return;
  }
},true);
"""
JS = JS.replace("__BANK__", json.dumps(bank, ensure_ascii=False)).replace("__TOTAL__", str(total))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.77 · Interações ===== */
.ix-pm{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0}
.ix-q{font-style:italic;margin:6px 0;padding:10px 12px;border-radius:10px;background:#ffffff08}
.ix-q.ix-now{font-size:1.02rem;border-left:3px solid #ffd56e}
.ix-a{color:var(--muted);margin:4px 0}
.ix-r{margin:4px 0}
.ix-r.ok,.ix-done.ok{border-left:3px solid #7be0a0;padding-left:10px}
.ix-r.bad,.ix-done.bad{border-left:3px solid #ff8f8f;padding-left:10px}
.ix-done{margin:0 0 12px}
.ix-done .ix-q{background:none;padding:0}
.ix-step{display:block;color:#ffd56e;text-transform:uppercase;letter-spacing:.08em;font-size:.7rem;margin-top:6px}
.ix-opts{display:grid;gap:8px;margin-top:8px}
.ix-opts button{display:flex;flex-direction:column;align-items:flex-start;gap:4px;padding:11px 13px;border-radius:12px;background:#ffffff0a;border:1px solid #ffffff1a;text-align:left;font-weight:600}
.ix-opts button:hover{border-color:#ffd56e}
.ix-opts small{color:var(--muted);font-weight:500}
.ix-fx{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0}
.ix-fx span{font-size:.78rem;padding:2px 8px;border-radius:999px;background:#ffffff0d}
.ix-fx .g{color:#7be0a0}.ix-fx .r{color:#ff8f8f}.ix-fx .n{color:#ffd56e}
.ix-memo{padding:8px 12px;border-radius:10px;background:#ffd56e14;border-left:3px solid #ffd56e}
.ix-body{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.ix-bl{font-size:.8rem;padding:3px 9px;border-radius:999px;background:#ffffff0d}
.ix-bl.g{color:#7be0a0}.ix-bl.y{color:#ffd56e}.ix-bl.r{color:#ff8f8f}.ix-bl.n{color:var(--muted)}
.ix-req{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.ix-box{max-height:88vh;overflow:auto}
@media (max-width:900px){.ix-pm{grid-template-columns:1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
