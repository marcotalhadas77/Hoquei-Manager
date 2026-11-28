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

# ---------- Forma entra na força da equipa ----------
once("*(.65+.0035*p.fitness)*(1+((p.confidence??70)-70)*.0018);",
     "*(.65+.0035*p.fitness)*(1+((p.confidence??70)-70)*.0018+playerForm(p)*.006);", "form-skater")
once("const keeping=average([goalie.reflexes,goalie.positioning,goalie.oneOnOne])*5*(.65+.0035*keeper.fitness);",
     "const keeping=average([goalie.reflexes,goalie.positioning,goalie.oneOnOne])*5*(.65+.0035*keeper.fitness)*(1+playerForm(keeper)*.006);", "form-keeper")

# ---------- Notícias com identificador e ações ----------
once("function pushNews(item){state.dailyNews.push({day:state.today,...item});}",
     "function pushNews(item){state.newsSeq=(state.newsSeq??0)+1;const n={id:state.newsSeq,day:state.today,...item};state.dailyNews.push(n);return n;}", "push")
once("      pushNews({kind:'rumour',mine:ownTarget,team:s.id,text:text+(market?'':' Negócio só na próxima janela.')});",
     "      pushNews({kind:'rumour',mine:ownTarget,team:s.id,pid:ownTarget?p.id:undefined,suitor:s.id,actions:ownTarget?['keep','listen','ignore']:undefined,text:text+(market?'':' Negócio só na próxima janela.')});\n"
     "      if(ownTarget)rumourHit(p,s.id);", "rumour")
once("    pushNews({kind:'birthday',mine:true,team:state.team,text:",
     "    birthdayBoost(p),pushNews({kind:'birthday',mine:true,team:state.team,pid:p.id,text:", "birthday")
once("    if(expiring.length)pushNews({kind:'contract',mine:true,team:state.team,text:newsRandom(expiring).name+' continua sem renovação. O contrato termina no fim da época.'});",
     "    const open=expiring.filter(p=>!mood(p).refuseRenew&&!mood(p).retireAtEnd);\n"
     "    for(const p of open)moodShift(p,{unrest:2});\n"
     "    if(open.length){const p=newsRandom(open);pushNews({kind:'contract',mine:true,team:state.team,pid:p.id,actions:['renew','wait'],text:p.name+' continua sem renovação. O contrato termina no fim da época.'});}", "contract")
once("    if(p)pushNews({kind:'training',mine:true,team:state.team,text:newsRandom([",
     "    if(p)moodShift(p,{confidence:2,form:1}),pushNews({kind:'training',mine:true,team:state.team,pid:p.id,text:newsRandom([", "training")
once("      pushNews({kind:'return',mine:true,team:p.team,text:p.name+' recebeu alta clínica e volta a treinar com o grupo.'});",
     "      moodShift(p,{confidence:-4,form:-2}),pushNews({kind:'return',mine:true,team:p.team,pid:p.id,text:p.name+' recebeu alta clínica e volta a treinar com o grupo. Vai precisar de tempo para recuperar o ritmo.'});", "return")
once("  dayNews(state.today);\n", "  dayNews(state.today);\n  moodDay(state.today);\n", "mood-day")
# Botões nas notícias
once("        '<div><small>'+label+'</small><p>'+esc(n.text)+'</p></div></div>';",
     "        '<div><small>'+label+'</small><p>'+esc(n.text)+'</p>'+newsButtons(n)+'</div></div>';", "buttons")
once("const newsKinds={transfer:['Transferência','T'],",
     "const newsKinds={unrest:['Balneário','!'],offer:['Proposta','€'],retire:['Fim de carreira','◐'],form:['Forma','F'],transfer:['Transferência','T'],", "kinds")
once("    case 'news-filter':", "    case 'news-answer':newsAnswer(Number(button.dataset.news),button.dataset.choice);break;\n"
     "    case 'mood-talk':moodTalk(id);break;\n    case 'news-filter':", "click")
# Assuntos pendentes
once("  if(finished)rows.push(['Rever o fecho da época','season-review']);",
     "  const waiting=openNews().length;\n"
     "  if(waiting)rows.push([waiting+(waiting===1?' notícia à espera da tua resposta':' notícias à espera da tua resposta'),'news']);\n"
     "  const rebels=squad().filter(p=>mood(p).wantsOut).length;\n"
     "  if(rebels)rows.push([rebels+(rebels===1?' jogador quer sair':' jogadores querem sair'),'dressing']);\n"
     "  if(finished)rows.push(['Rever o fecho da época','season-review']);", "pending")
once("      else if(target==='season-review'){",
     "      else if(target==='news'){document.querySelector('.news-actions')?.scrollIntoView?.({block:'center'});}\n"
     "      else if(target==='dressing'){tab='Plantel';render();$('dressing')?.scrollIntoView?.({block:'start'});}\n"
     "      else if(target==='season-review'){", "pending-open")
# Renovação e reforma
once("  if(end<=p.contractEnd)return message('O contrato já cobre esse período.');",
     "  if(end<=p.contractEnd)return message('O contrato já cobre esse período.');\n"
     "  if(p.team===state.team&&mood(p).retireAtEnd)return message(p.name+' já anunciou que termina a carreira no fim da época.');\n"
     "  if(p.team===state.team&&mood(p).refuseRenew)return message(p.name+' recusa renovar. Quer jogar noutro clube.');", "renew")
once("    if(age<40)continue;", "    if(age<40&&!s.playerMood?.[p.id]?.retireAtEnd)continue;", "retire")
once("  s.today=seasonDate(s.year,8,1);s.newsDay=s.today;",
     "  s.today=seasonDate(s.year,8,1);s.newsDay=s.today;\n"
     "  for(const m of Object.values(s.playerMood??{})){m.refuseRenew=false;m.retireAtEnd=false;m.wantsOut=false;m.unrest=Math.round((m.unrest??0)/3);m.form=0;}", "season")
once("function squadPage(){return confidenceAlerts()+medicalAlerts()+plantel();}",
     "function squadPage(){return dressingRoom()+confidenceAlerts()+medicalAlerts()+plantel();}", "squad")

JS = r"""
// ===== V3.47 · Balneário: notícias com efeito nos jogadores =====
function mood(p){
  state.playerMood??={};
  return state.playerMood[p.id]??={form:0,unrest:0};
}
function playerForm(p){return state?.playerMood?.[p?.id]?.form??0;}
function moodShift(p,{confidence=0,form=0,unrest=0,fitness=0}){
  if(!p)return;
  const m=mood(p);
  if(confidence)p.confidence=Math.round(Math.max(25,Math.min(100,(p.confidence??70)+confidence)));
  if(form)m.form=Math.max(-10,Math.min(10,Math.round((m.form+form)*2)/2));
  if(unrest)m.unrest=Math.max(0,Math.min(100,m.unrest+unrest));
  if(fitness)p.fitness=Math.max(5,Math.min(100,p.fitness+fitness));
}
function playerAgeNow(p){return p.birth?state.year-Number(p.birth.slice(0,4)):p.age??25;}
function rumourHit(p,suitor){
  const bigger=clubBase(clubs[suitor])>clubBase(clubs[state.team])+3;
  const m=mood(p);
  m.rumourClub=suitor;
  moodShift(p,{unrest:bigger?20:12,confidence:-2});
}
function birthdayBoost(p){
  moodShift(p,{confidence:3});
  for(const q of squad())if(q.id!==p.id)moodShift(q,{confidence:1});
}
const newsActions={keep:'Não está à venda',listen:'Ouvir propostas',ignore:'Não comentar',renew:'Propor renovação',wait:'Deixar para depois',
  talk:'Conversar com ele',fine:'Multar',sell:'Aceitar a venda',refuse:'Recusar a proposta',scold:'Chamar à atenção',let:'Deixar passar',
  convince:'Tentar convencê-lo',accept:'Aceitar a decisão'};
function openNews(){
  return (state.dailyNews??[]).filter(n=>n.actions&&!n.answered&&state.today-n.day<=7*calendarDay&&state.players[n.pid]?.team===state.team);
}
function newsButtons(n){
  if(n.answered)return '<p class="news-answer">↳ '+esc(n.answered)+'</p>';
  if(!n.actions||state.today-n.day>7*calendarDay||state.players[n.pid]?.team!==state.team)return '';
  return '<div class="news-actions">'+n.actions.map(k=>'<button data-act="news-answer" data-news="'+n.id+'" data-choice="'+k+'">'+newsActions[k]+'</button>').join('')+'</div>';
}
function wantsOutNews(p){
  const m=mood(p);
  if(m.wantsOut)return;
  m.wantsOut=true;
  const dest=clubs[m.rumourClub]?m.rumourClub:null;
  pushNews({kind:'unrest',mine:true,team:dest??state.team,pid:p.id,suitor:dest,actions:windowOpen()&&dest!==null?['talk','fine','listen']:['talk','fine'],
    text:'Birra no balneário! '+p.name+' pede para sair'+(dest!==null?' e quer o '+club(dest):'')+'. Anda desconcentrado e a treinar mal.'});
}
function offerNews(p,suitor){
  const fee=Math.round(minimumFee(p)*(1.05+Math.random()*.3)/250)*250;
  pushNews({kind:'offer',mine:true,team:suitor,pid:p.id,suitor,fee,actions:['sell','refuse'],
    text:'O '+club(suitor)+' oferece '+cash(fee)+' por '+p.name+'.'});
}
function moodDay(day){
  for(const p of squad()){
    const m=state.playerMood?.[p.id];
    if(!m)continue;
    if(m.wantsOut){
      m.form=Math.max(-8,m.form-.5);
      if(Math.random()<.2){p.confidence=Math.max(25,(p.confidence??70)-1);
        pushNews({kind:'form',mine:true,team:state.team,pid:p.id,actions:['scold','let'],text:p.name+' treinou mal outra vez. A cabeça parece estar noutro sítio.'});}
      if(m.unrest<30){m.wantsOut=false;pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' está mais calmo e voltou a focar-se na equipa.'});}
    }else{
      m.unrest=Math.max(0,m.unrest-1);
      if(m.form>0)m.form=Math.max(0,m.form-.25);else if(m.form<0)m.form=Math.min(0,m.form+.25);
      if(m.unrest>=60)wantsOutNews(p);
    }
  }
  const low=squad().filter(p=>(p.confidence??70)<45&&!state.playerMood?.[p.id]?.wantsOut&&!injuredOn(p,day));
  if(low.length&&Math.random()<.15){
    const p=newsRandom(low);
    moodShift(p,{form:-2,confidence:-1});
    pushNews({kind:'form',mine:true,team:state.team,pid:p.id,actions:['scold','let'],text:p.name+' teve um treino para esquecer. Anda em baixo de confiança.'});
  }
}
function newsAnswer(id,key){
  const n=(state.dailyNews??[]).find(x=>x.id===id),p=state.players[n?.pid];
  if(!n||n.answered||!n.actions?.includes(key)||!p)return;
  if(p.team!==state.team){n.answered='Já não está no clube.';return commit();}
  const m=mood(p),name=p.name,chance=Math.random();
  let out='';
  switch(key){
    case 'keep':{
      const bigger=clubs[n.suitor]&&clubBase(clubs[n.suitor])>clubBase(clubs[state.team])+3;
      if(bigger&&chance<.35){moodShift(p,{unrest:15,confidence:-2});out=name+' queria ouvir o '+club(n.suitor)+' e ficou desagradado com a resposta.';}
      else{moodShift(p,{unrest:-20,confidence:4,form:1});out=name+' agradece a confiança e diz estar focado no clube.';}
      break;
    }
    case 'listen':
      moodShift(p,{unrest:-10,confidence:-5});
      out='Disseste que ouves propostas. '+name+' fica atento e o balneário nota a tua abertura.';
      if(windowOpen()&&clubs[n.suitor]&&canRelease(p)&&chance<.7){offerNews(p,n.suitor);out+=' Chegou uma proposta.';}
      else if(!windowOpen())out+=' Qualquer proposta só pode chegar na próxima janela de mercado.';
      break;
    case 'ignore':moodShift(p,{unrest:4});out='Sem comentários. O rumor continua a circular.';break;
    case 'sell':
      if(!windowOpen()||!canRelease(p)){out='Não é possível vender agora (mercado fechado ou plantel curto).';break;}
      completeTransfer(p,n.suitor,n.fee,2);
      delete state.playerMood?.[p.id];
      pushNews({kind:'transfer',mine:true,team:n.suitor,text:'Oficial: '+name+' troca o '+club(state.team)+' pelo '+club(n.suitor)+' por '+cash(n.fee)+'.'});
      state.newsCursor=(state.transfers??[]).length;
      out='Venda fechada por '+cash(n.fee)+'.';
      break;
    case 'refuse':
      if(m.wantsOut){moodShift(p,{unrest:12,confidence:-4,form:-1});out=name+' ficou furioso por não o deixares sair.';}
      else{moodShift(p,{confidence:2});out='Proposta recusada. '+name+' continua no plantel.';}
      break;
    case 'talk':{
      const ok=chance<.5+((p.confidence??70)-60)/200-(m.unrest-60)/200;
      if(ok){moodShift(p,{unrest:-35,confidence:3,form:1});if(m.unrest<40)m.wantsOut=false;out='Boa conversa. '+name+' aceita ficar e promete empenho.';}
      else{moodShift(p,{unrest:5,confidence:-2});out='A conversa não correu bem. '+name+' mantém que quer sair.';}
      break;
    }
    case 'fine':moodShift(p,{confidence:-6,unrest:-5,form:1});out=name+' foi multado. O balneário percebeu a mensagem, mas ele ficou ressentido.';break;
    case 'scold':
      if(chance<.5){moodShift(p,{form:2,confidence:-1});out=name+' reagiu bem e esteve mais concentrado no treino seguinte.';}
      else{moodShift(p,{confidence:-4,unrest:8});out=name+' não gostou de ser chamado à atenção.';}
      break;
    case 'let':moodShift(p,{form:-1});out='Deixaste passar. A forma de '+name+' continua a cair.';break;
    case 'renew':{
      const age=playerAgeNow(p);
      if(age>=33&&chance<.35){m.retireAtEnd=true;out=name+' agradece, mas vai terminar a carreira no fim da época.';
        pushNews({kind:'retire',mine:true,team:state.team,pid:p.id,actions:['convince','accept'],text:name+' anuncia que vai pendurar os patins no fim da época.'});break;}
      const accept=chance<.75-m.unrest/150+((p.confidence??70)-70)/200-(m.wantsOut?.5:0);
      if(accept){p.contractEnd=state.year+1;moodShift(p,{confidence:4,unrest:-15});out=name+' renovou até ao fim de '+(state.year+1)+'/'+(state.year+2)+'.';}
      else{m.refuseRenew=true;moodShift(p,{unrest:10});const dest=clubs[m.rumourClub]?' e já fala com o '+club(m.rumourClub):'';
        out=name+' recusa renovar: quer jogar noutro clube'+dest+'. Sai a custo zero no fim da época.';}
      break;
    }
    case 'wait':moodShift(p,{unrest:5});out=name+' esperava mais atenção do clube.';break;
    case 'convince':
      if(chance<.4){m.retireAtEnd=false;moodShift(p,{confidence:3});out='Conseguiste! '+name+' adia a reforma. Podes propor a renovação.';}
      else{out=name+' agradece, mas a decisão está tomada.';}
      break;
    case 'accept':moodShift(p,{confidence:2});out='Decisão respeitada. '+name+' quer despedir-se em grande.';break;
  }
  n.answered=out;
  commit(out);
}
function moodTalk(id){
  const p=state.players[id];
  if(!p||p.team!==state.team)return;
  const m=mood(p);
  if(m.talkedDay===state.today)return message('Já falaste hoje com '+p.name+'.');
  m.talkedDay=state.today;
  const ok=Math.random()<.55+((p.confidence??70)-60)/200-(m.unrest-50)/200;
  if(ok){moodShift(p,{unrest:-20,confidence:3});if(m.unrest<30)m.wantsOut=false;commit('Conversa positiva com '+p.name+'.');}
  else{moodShift(p,{unrest:4,confidence:-1});commit(p.name+' não ficou convencido.');}
}
function dressingRoom(){
  const rows=squad().filter(p=>{const m=state.playerMood?.[p.id];return m&&(m.wantsOut||m.refuseRenew||m.retireAtEnd||Math.abs(m.form)>=1.5||m.unrest>=25);});
  if(!rows.length)return '';
  const tags=(p,m)=>[m.wantsOut?'<i class="mood-tag bad">Quer sair</i>':'',m.refuseRenew?'<i class="mood-tag bad">Não renova</i>':'',m.retireAtEnd?'<i class="mood-tag">Termina a carreira</i>':'',
    m.form>=1.5?'<i class="mood-tag good">Em forma</i>':m.form<=-1.5?'<i class="mood-tag bad">Fora de forma</i>':''].join('');
  return '<section class="panel" id="dressing"><h2>Balneário</h2><p class="tb-empty">Rumores, birras, treinos e contratos mexem com a confiança, a forma e a vontade de ficar. A forma conta nos jogos.</p>'+
    '<div class="scroll"><table class="mood-table"><thead><tr><th>Jogador</th><th>Confiança</th><th>Forma</th><th>Inquietação</th><th>Estado</th><th></th></tr></thead><tbody>'+
    rows.map(p=>{const m=mood(p);return '<tr><td><strong>'+esc(p.name)+'</strong></td><td>'+(p.confidence??70)+'</td><td class="'+(m.form>0?'up':m.form<0?'down':'')+'">'+(m.form>0?'+':'')+m.form+'</td>'+
      '<td><div class="unrest"><span style="width:'+m.unrest+'%"></span></div></td><td>'+tags(p,m)+'</td>'+
      '<td><button data-act="mood-talk" data-id="'+p.id+'"'+(m.talkedDay===state.today?' disabled':'')+'>Conversar</button></td></tr>';}).join('')+'</tbody></table></div></section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.47 · Balneário ===== */
.news-actions{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.news-actions button{padding:5px 12px;font-size:.8rem}
.news-actions button:first-child{background:var(--club);border-color:var(--club);color:var(--club-ink)}
.news-answer{margin:6px 0 0!important;font-size:.85rem;color:#ffd56e}
.k-unrest .news-ico{background:#f97316}
.k-offer .news-ico{background:#10b981}
.k-retire .news-ico{background:#94a3b8;color:#1a1200}
.k-form .news-ico{background:#e11d48}
.mood-table td,.mood-table th{vertical-align:middle}
.mood-table td.up{color:#3ddc84;font-weight:800}
.mood-table td.down{color:#ff5a5f;font-weight:800}
.unrest{width:110px;height:8px;border-radius:99px;background:#ffffff1a;overflow:hidden}
.unrest span{display:block;height:100%;background:linear-gradient(90deg,#ffd56e,#ff5a5f)}
.mood-tag{display:inline-block;margin:2px 4px 2px 0;padding:2px 8px;border-radius:99px;font-style:normal;font-size:.72rem;font-weight:800;background:#ffffff1a}
.mood-tag.bad{background:rgb(255 90 95 / .2);color:#ff8a8e}
.mood-tag.good{background:rgb(61 220 132 / .2);color:#3ddc84}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.46", "Versão 3.47")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
