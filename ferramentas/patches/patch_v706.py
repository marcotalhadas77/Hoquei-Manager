"""V7.06 · Escolhas do utilizador na prévia `versoes/previa_conferencia_medico.html` («Ideia 2, 4 separadores»):
1. Resumo da conferência de imprensa = ideia 2, «notícia curta»: a mensagem da assessoria deixa de ter o artigo comprido
   com todas as perguntas e respostas e o quadro do lado; fica um recorte de jornal com o órgão, o título, um parágrafo
   (o que aconteceu e como caiu, junto de quem), a frase principal em destaque, a promessa feita (se houver) e os
   efeitos. Vale para antevisão, depois do jogo, apresentação e seleção, e também para as mensagens já recebidas.
2. Departamento médico: botão novo no menu da esquerda, por baixo do Treino (pedido do utilizador; com o número de
   lesionados), com 4
   separadores — Visão geral (lesionados com onde e quando se lesionaram, dias e jogos que falham; em recuperação com o
   limite de minutos; próximo jogo), Risco de lesão (cada jogador com risco Baixo/Médio/Alto, porquê e conselho, pelas
   mesmas contas das lesões do jogo), Historial (lesões no clube) e Equipa médica (preparador físico, condições de
   treino e o efeito no risco e nos dias de paragem, lesões no treino e em jogo face à média). O Boletim clínico e o
   aviso de disponibilidade saem do Plantel (o Treino › Condição continua com o Boletim).
3. O jogo passa a guardar as lesões de cada jogador (`p.ih`, as 12 últimas: lesão, de, até, onde, adversário, minuto,
   equipa); perfil › Histórico com o separador «Lesões» (só quem tem). Antes só havia a última lesão de cada jogador
   (`p.injury`, que fica depois de curada): entra também no historial, no clube onde estava nesse dia (pelas
   transferências)."""
import sys
SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)

once("ourClubPage,clubVisionPage,ce25View,u33Home,u33Safety,u33Favs,u35View][tabs.indexOf(tab)]()",
     "ourClubPage,clubVisionPage,ce25View,u33Home,u33Safety,u33Favs,u35View,md706View][tabs.indexOf(tab)]()", "vistas")
once("  return transferProposal()+(hasPatients?medicalPanel():'')+squadTableBlock()+retiredPlayerHistory();",
     "  return transferProposal()+squadTableBlock()+retiredPlayerHistory();", "plantel-boletim")

JS = r"""
// ===== V7.06 · resumo da conferência em notícia curta, Departamento médico, historial das lesões =====
// ---------- 1) conferência: notícia curta ----------
// promessas feitas durante a conferência (para a notícia)
ixAnswer=(prev=>function(sess,pos){
  const n0=(state.promiseLog??[]).length;
  const r=prev(sess,pos);
  try{const L=state.promiseLog??[];if(sess&&L.length>n0){for(const x of L.slice(n0)){const nm=x.pid!=null?state.players[x.pid]?.name:null;(sess.pm706??=[]).push((IX_PROM[x.type]??x.type)+(nm?' ('+nm+')':''));}}}catch(e){console.error(e);}
  return r;
})(ixAnswer);
cf50Article=(prev=>function(n,s){
  const A=prev(n,s);
  try{if(A){const R=s.results??[],ctx=s.ctx??{};
    A.q=R[0]?String(ixFill(R[0].a,ctx)):'';A.v=r40Verdict(R);if(s.pm706?.length)A.pm=s.pm706.slice(0,3);
    let f=0,a=0;for(const x of R)if(x.fx?.nt50){f+=x.fx.nt50.f;a+=x.fx.nt50.a;}A.fxn={f,a};}}catch(e){console.error(e);}
  return A;
})(cf50Article);
function n706List(L){return L.length>1?L.slice(0,-1).join(', ')+' e '+L.at(-1):L[0]??'';}
function n706Lead(a){
  const T=cf50Coach(),n=a.nJ||0,jor=n+(n===1?' jornalista':' jornalistas'),pv=a.pv?' ('+a.pv+')':'';
  try{
    if(a.k==='ap')return 'Na apresentação como treinador '+jrDo(a.team)+', '+T+' respondeu a '+jor+'.';
    if(a.k==='nt')return (a.res?'Depois do jogo ':'Na antevisão do jogo ')+cf50CDo(a.c)+' frente '+cf50CAo(a.opp)+', '+T+' respondeu a '+jor+'.';
    if(a.k==='pre')return 'Na antevisão do jogo com '+jrO(a.opp)+pv+', '+T+' respondeu a '+jor+'.';
    const [gf,ga]=a.res??[0,0];
    return 'Depois '+(gf>ga?'da vitória por '+gf+'–'+ga+' sobre ':gf<ga?'da derrota por '+ga+'–'+gf+' com ':'do empate a '+gf+'–'+ga+' com ')+jrO(a.opp)+pv+', '+T+' respondeu a '+jor+'.';
  }catch(e){return T+' respondeu a '+jor+'.';}
}
function n706Groups(a){
  const G=[],add=(v,de,lab)=>{if(v)G.push({v,de,lab});};
  const fx=a.fx??{};add(fx.board,'da direção','Direção');add(fx.press,'da imprensa','Imprensa');add(fx.fans,'dos adeptos','Adeptos');add(fx.team,'do plantel','Plantel');
  let f=a.fxn?.f,ad=a.fxn?.a;
  if(f==null&&ad==null&&a.nt){const m1=/Federação ([+−-]?\d+)/.exec(a.nt),m2=/Adeptos da seleção ([+−-]?\d+)/.exec(a.nt);f=m1?Number(m1[1].replace('−','-')):0;ad=m2?Number(m2[1].replace('−','-')):0;}
  add(f,'da federação','Federação');add(ad,'dos adeptos da seleção','Adeptos da seleção');
  return G;
}
function n706Verdict(a){
  let v=a.v;
  if(v==null){const t=(a.p??[]).at(-1)??'';v=/não caíram bem/.test(t)?-1:/bem recebidas/.test(t)?1:0;}
  const G=n706Groups(a),pos=G.filter(g=>g.v>0).map(g=>g.de),neg=G.filter(g=>g.v<0).map(g=>g.de);
  if(v<0)return 'As palavras não caíram bem'+(neg.length?' junto '+n706List(neg):'')+'.';
  if(v>0)return 'As palavras foram bem recebidas'+(pos.length?' junto '+n706List(pos):'')+'.';
  return 'As reações ficaram divididas'+(pos.length&&neg.length?': caíram bem junto '+n706List(pos)+' e mal junto '+n706List(neg):'')+'.';
}
function n706Quote(a){
  if(a.q)return a.q;
  const m=/«([^«»]+)»\s*$/.exec(String(a.p?.[1]??''));return m?m[1]:'';
}
cf50Html=function(n){
  const a=n.cf50;if(!a)return '';
  const q=n706Quote(a);
  const pm=a.pm?.length?a.pm:a.prom?['disse que a equipa vai ganhar']:[];
  const G=n706Groups(a);
  const chips=G.length?G.map(g=>'<span class="n706-c '+(g.v>0?'g':'r')+'">'+esc(g.lab)+' '+(g.v>0?'+':'−')+Math.abs(g.v)+'</span>').join(''):'<span class="n706-c n">Sem efeito</span>';
  return '<div class="cf50 n706"><article class="cf50-art n706-art">'+(a.o?'<span class="cf50-src">'+esc(a.o)+'</span>':'')+'<h4>'+esc(a.h)+'</h4>'+
    '<p>'+esc(n706Lead(a))+' '+esc(n706Verdict(a))+'</p>'+
    (q?'<blockquote class="n706-q">«'+esc(q.replace(/^«|»$/g,''))+'»</blockquote>':'')+
    (pm.length?'<p class="n706-pm"><b>Promessa:</b> '+esc(pm.join('; '))+'.</p>':'')+
    '<div class="n706-fx">'+chips+'</div></article></div>';
};

// ---------- 3) historial das lesões ----------
registerInjury=(prev=>function(p,day,kind,src){
  const r=prev(p,day,kind,src);
  try{if(r&&p?.injury){const e={k:p.injury.kind,d:p.injury.from,u:p.injury.until,w:src?.w??'',t:p.team};
    if(src?.vs!=null)e.vs=src.vs;if(src?.min)e.m=src.min;if(src?.c)e.c=src.c;
    (p.ih??=[]).push(e);if(p.ih.length>12)p.ih.splice(0,p.ih.length-12);}}catch(e){console.error(e);}
  return r;
})(registerInjury);
// lesões do jogador (as guardadas + a atual, se ainda não estiver guardada)
// clube em que estava no dia da lesão (a lesão atual ainda não guardada pode ser de antes de uma transferência)
function md706TM(){const M=new Map();for(const t of state.transfers??[]){if(!Number.isInteger(t?.player))continue;let a=M.get(t.player);if(!a)M.set(t.player,a=[]);a.push(t);}return M;}
function md706TeamAt(p,day,TM){
  const L=TM?TM.get(p.id)??[]:(state.transfers??[]).filter(t=>t.player===p.id);
  let after=null;for(const t of L)if(Number.isFinite(t.day)&&t.day>day&&(!after||t.day<after.day))after=t;
  return after?after.seller:p.team;
}
function md706Ih(p,TM){
  const L=(p.ih??[]).slice();
  const j=p.injury;if(j&&Number.isFinite(j.from)&&!L.some(e=>e.d===j.from&&e.k===j.kind)){const s=j.src??{};L.push({k:j.kind,d:j.from,u:j.until,w:s.w??'',vs:s.vs,m:s.min,c:s.c,t:md706TeamAt(p,j.from,TM),cur:1});}
  return L;
}
function md706Lab(k){return injuryTypes[k]?.label??'Lesão';}
function md706Where(e,short){
  const w=e.w;
  if(w==='jogo'){let o='';try{o=Number.isInteger(e.vs)&&clubs[e.vs]?club(e.vs):String(e.vs??'');}catch{}return (short?'Jogo':'no jogo')+(o?(short?' · ':' com ')+o:'')+(e.m?(short?', ':', aos ')+e.m+'′':'');}
  if(w==='treino')return short?'Treino':'no treino';
  if(w==='selecao')return (short?'Seleção':'ao serviço da seleção')+(e.c?(short?' · ':' (')+e.c+(short?'':')'):'');
  if(w==='sub19')return short?'Sub-19':'num jogo dos Sub-19';
  return short?'—':'';
}
function md706Days(e){return Math.max(1,Math.round(((e.u??e.d)-e.d)/calendarDay));}
// perfil › Histórico › Lesões
const X706={t:'geral',ph:{id:null,on:false}};
function md706ProfSec(p){
  const L=md706Ih(p).sort((a,b)=>b.d-a.d);if(!L.length)return '';
  const rows=L.map(e=>'<tr><td>'+new Date(e.d).toLocaleDateString('pt-PT',{timeZone:'UTC',day:'2-digit',month:'2-digit',year:'numeric'})+'</td><td>'+medicalCross()+' '+esc(md706Lab(e.k))+(e.cur&&injuredOn(p,healthDay())?' <span class="md706-now">atual</span>':'')+'</td><td>'+esc(md706Where(e,true))+'</td><td>'+(clubs[e.t]?crestBadge(e.t,18)+' '+esc(club(e.t)):'—')+'</td><td class="n">'+md706Days(e)+'</td></tr>').join('');
  return '<section class="fx-month md706-ph"><header><span>Lesões</span><small>'+L.length+(L.length===1?' lesão':' lesões')+' · todas desde a versão 7.06; antes, só a última</small></header>'+
    '<div class="scroll"><table class="fx-table"><thead><tr><th>Data</th><th>Lesão</th><th>Onde</th><th>Equipa</th><th>Dias fora</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
}
playerHistoryPage=(prev=>function(p){
  if(p?.id!==X706.ph.id){X706.ph.id=p?.id;X706.ph.on=false;}
  const h=prev(p);
  try{
    const sec=md706ProfSec(p);if(!sec){X706.ph.on=false;return h;}
    const t=document.createElement('template');t.innerHTML=h;
    const sw=t.content.querySelector('.x628-sw');if(!sw)return h;
    const b=document.createElement('button');b.dataset.ph706='ls';b.textContent='Lesões';sw.append(b);
    if(X706.ph.on){
      sw.querySelectorAll('button').forEach(x=>{x.classList.remove('on');x.removeAttribute('aria-pressed');});
      b.classList.add('on');b.setAttribute('aria-pressed','true');
      const wrap=sw.parentElement;[...wrap.children].forEach(ch=>{if(ch!==sw)ch.remove();});
      wrap.insertAdjacentHTML('beforeend',sec);
    }
    const d=document.createElement('div');d.appendChild(t.content);return d.innerHTML;
  }catch(e){console.error(e);return h;}
})(playerHistoryPage);

// ---------- 2) Departamento médico ----------
tabs.push('Departamento médico');
medicalAlerts=function(){return '';};
sideNav=(prev=>function(){
  try{fixNav();const g=navGroups.find(x=>x[0]==='Equipa');if(g&&!g[1].includes('Departamento médico')){const i=g[1].indexOf('Treino');g[1].splice(i<0?g[1].length:i+1,0,'Departamento médico');}}catch(e){console.error(e);}
  let h=prev();
  try{const i=tabs.indexOf('Departamento médico'),day=healthDay(),n=squad(state.team).filter(p=>injuredOn(p,day)).length;
    if(n)h=h.replace(new RegExp('(<button data-act="tab" data-id="'+i+'"[^>]*>Departamento médico)(?!<span)'),'$1<span class="side-badge md706-b">'+n+'</span>');}catch(e){console.error(e);}
  return h;
})(sideNav);
function md706Season0(){return Date.UTC(state.year,6,1);}
function md706Club(){
  const fam=new Set(reserveTeams(state.team)),L=[],TM=md706TM();
  for(const p of state.players){if(!p||(!p.ih&&!p.injury))continue;for(const e of md706Ih(p,TM))if(fam.has(e.t))L.push({...e,p});}
  return L.sort((a,b)=>b.d-a.d);
}
function md706Games(p,day,until){
  try{return teamCalendar().filter(g=>!isPlayed(g)&&fixtureDay(g)>=day&&fixtureDay(g)<until).length;}catch{return 0;}
}
function md706Risk(p,day,C){
  let m=1;try{m=inj54Mods(p,day,{},C);}catch{}
  const why=[];
  const e=Math.round(p.fitness??80);if(e<60)why.push('Energia '+e+'%');
  if((p.age??25)>=31)why.push(p.age+' anos');
  let pr=1;try{pr=injuryProneness(p)/inj54Pn();}catch{}
  if(pr>=1.15)why.push('Propenso a lesões');
  const back=returningOn(p,day);if(back)why.push('Acabou de voltar de lesão');
  const lv=m>=1.5?'a':m>=1.12?'m':'b';
  let adv='—';
  if(back){const c=returnCap(p,day);adv=c<50?'Até '+c+' minutos':'Regresso gradual';}
  else if(e<60)adv='Poupar no próximo jogo';
  else if(lv!=='b'&&(p.age??25)>=31)adv='Gerir os minutos';
  else if(pr>=1.15&&lv!=='b')adv='Treino mais leve';
  return {m,lv,why,adv};
}
function md706Tile(v,l,c=''){return '<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';}
function md706Geral(sq,day){
  const hurt=sq.filter(p=>injuredOn(p,day)).sort((a,b)=>a.injury.until-b.injury.until),back=sq.filter(p=>!injuredOn(p,day)&&returningOn(p,day));
  const lin=hurt.map(p=>{const j=p.injury,d=Math.ceil((j.until-day)/calendarDay),g=md706Games(p,day,j.until),s=j.src??{};const wh=md706Where({w:s.w,vs:s.vs,m:s.min,c:s.c});
    return '<tr><td>'+medicalCross()+' '+playerLink(p)+'</td><td>'+esc(md706Lab(j.kind))+(wh?'<small class="md706-w">'+esc(wh)+(j.from?', a '+shortDate(j.from):'')+'</small>':'')+'</td><td>em '+d+(d===1?' dia':' dias')+' · '+calendarFormat.format(j.until)+'</td><td class="n">'+g+'</td></tr>';}).join('');
  const rec=back.map(p=>{const c=returnCap(p,day);
    return '<tr><td>'+playerLink(p)+'</td><td>'+esc(md706Lab(p.injury.kind))+'</td><td>Regresso gradual · '+(p.injury.games??0)+'/2 jogos</td><td><select data-return-player="'+p.id+'">'+
      [[0,'Adiar o regresso'],[20,'Até 20 min'],[35,'Até 35 min'],[50,'Sem limite']].map(([id,label])=>option(id,label,c)).join('')+'</select></td></tr>';}).join('');
  let next='';
  try{const g=teamCalendar().find(x=>!isPlayed(x)&&fixtureDay(x)>=day);
    if(g){const opp=g.home===state.team?g.away:g.home,d=fixtureDay(g);
      const out=hurt.filter(p=>p.injury.until>d).map(p=>p.name),lim=back.map(p=>p.name+' (até '+returnCap(p,day)+' min)'),ok=hurt.filter(p=>p.injury.until<=d).map(p=>p.name);
      next='<section class="fx-month"><header><span>Próximo jogo</span><small>'+shortDate(d)+' · '+esc(club(opp))+'</small></header><div class="md706-in">'+
        '<p><b class="md706-r">Fora:</b> '+(out.length?esc(n706List(out)):'ninguém')+'</p>'+
        (lim.length?'<p><b class="md706-y">Com limite de minutos:</b> '+esc(n706List(lim))+'</p>':'')+
        (ok.length?'<p><b class="md706-g">Recuperam a tempo:</b> '+esc(n706List(ok))+'</p>':'')+'</div></section>';}}catch(e){console.error(e);}
  return '<section class="fx-month"><header><span>Lesionados</span><small>'+hurt.length+(hurt.length===1?' jogador':' jogadores')+'</small></header>'+
      (lin?'<div class="scroll"><table class="fx-table md706-t"><thead><tr><th>Jogador</th><th>Lesão</th><th>Volta</th><th>Jogos que falha</th></tr></thead><tbody>'+lin+'</tbody></table></div>':'<p class="fx-empty">Sem jogadores lesionados.</p>')+'</section>'+
    '<section class="fx-month"><header><span>Em recuperação</span><small>Regresso gradual: escolhe quantos minutos pode jogar</small></header>'+
      (rec?'<div class="scroll"><table class="fx-table md706-t"><thead><tr><th>Jogador</th><th>Lesão</th><th>Situação</th><th>Utilização</th></tr></thead><tbody>'+rec+'</tbody></table></div>':'<p class="fx-empty">Ninguém em regresso gradual.</p>')+'</section>'+next;
}
function md706RiskPage(sq,day){
  const C=new Map(),L=sq.filter(p=>!injuredOn(p,day)).map(p=>({p,...md706Risk(p,day,C)})).sort((a,b)=>b.m-a.m);
  const lab={a:'Alto',m:'Médio',b:'Baixo'};
  const rows=L.map(x=>'<tr><td>'+playerLink(x.p)+'</td><td>'+esc(roles[x.p.role]??'')+'</td><td class="n">'+Math.round(x.p.fitness??80)+'%</td><td><span class="md706-k '+x.lv+'">'+lab[x.lv]+'</span></td><td>'+(x.why.length?esc(x.why.join(' · ')):'—')+'</td><td>'+esc(x.adv)+'</td></tr>').join('');
  const n=L.filter(x=>x.lv==='a').length;
  return '<section class="fx-month"><header><span>Risco de lesão</span><small>'+(n?n+(n===1?' jogador com risco alto':' jogadores com risco alto'):'Ninguém com risco alto')+'</small></header>'+
    '<div class="scroll"><table class="fx-table md706-t"><thead><tr><th>Jogador</th><th>Posição</th><th>Energia</th><th>Risco</th><th>Porquê</th><th>Conselho do médico</th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<p class="tr-how">O risco usa as mesmas contas das lesões do jogo: cansaço (abaixo de 60% de energia), idade (31 anos ou mais), propensão a lesões, regresso de lesão, preparador físico e condições de treino.</p></section>';
}
function md706HistPage(H){
  const rows=H.slice(0,80).map(e=>'<tr><td>'+new Date(e.d).toLocaleDateString('pt-PT',{timeZone:'UTC',day:'2-digit',month:'2-digit',year:'numeric'})+'</td><td>'+playerLink(e.p)+'</td><td>'+esc(md706Lab(e.k))+'</td><td>'+esc(md706Where(e,true))+'</td><td class="n">'+md706Days(e)+'</td></tr>').join('');
  return '<section class="fx-month"><header><span>Historial</span><small>'+H.length+(H.length===1?' lesão':' lesões')+' no clube</small></header>'+
    (rows?'<div class="scroll"><table class="fx-table md706-t"><thead><tr><th>Data</th><th>Jogador</th><th>Lesão</th><th>Onde</th><th>Dias fora</th></tr></thead><tbody>'+rows+'</tbody></table></div>':'<p class="fx-empty">Ainda sem lesões registadas.</p>')+
    '<p class="tr-how">O jogo guarda todas as lesões a partir da versão 7.06; das anteriores só conhece a última de cada jogador. Também no perfil de cada jogador › Histórico › Lesões.</p></section>';
}
function md706Team(H,day){
  const t=state.team,s=staffOf(t)??{},pf=s.pf,q=inj54Q(t),f=facilOf(t),s0=md706Season0();
  let tot={treino:0,jogo:0},cl=0;
  for(const c of clubs)if(!c.nt22&&owningClub(c.id)===c.id)cl++;
  for(const p of state.players){if(!p||(!p.ih&&!p.injury))continue;for(const e of md706Ih(p))if(e.d>=s0&&(e.w==='treino'||e.w==='jogo'))tot[e.w]++;}
  const mine={treino:H.filter(e=>e.d>=s0&&e.w==='treino').length,jogo:H.filter(e=>e.d>=s0&&e.w==='jogo').length};
  const avg=k=>cl?(tot[k]/cl).toFixed(1).replace('.',','):'0';
  const star='★'.repeat(f)+'☆'.repeat(Math.max(0,5-f));
  const row=(k,v)=>'<tr><td>'+k+'</td><td>'+v+'</td></tr>';
  let btn='';try{if(f<5)btn=bm64FacilBtn(facilCost(t));}catch{}
  return '<section class="fx-month"><header><span>Equipa médica</span><small>Quem trata e o efeito</small></header>'+
    '<div class="scroll"><table class="fx-table md706-t md706-team"><tbody>'+
    row('Preparador físico',pf?'<b>'+esc([pf.first,pf.last].filter(Boolean).join(' ')||pf.name||'—')+'</b> · Físico '+Math.round(pf.q?.fis??stAreaQ(t,'fis'))+'/20':'—')+
    row('Condições de treino','<span class="md706-st">'+star+'</span>')+
    row('Efeito no risco de lesão',q>0?'<b class="md706-g">−'+Math.round(20*q)+'%</b>':'Sem efeito')+
    row('Efeito nos dias de paragem',q>0?'<b class="md706-g">−'+Math.round(10*q)+'%</b>':'Sem efeito')+
    row('Lesões no treino esta época',mine.treino+' <span class="muted">(média dos clubes: '+avg('treino')+')</span>')+
    row('Lesões em jogo esta época',mine.jogo+' <span class="muted">(média dos clubes: '+avg('jogo')+')</span>')+
    '</tbody></table></div>'+(btn?'<div class="md706-in">'+btn+'</div>':'')+
    '<p class="tr-how">Um bom preparador físico e boas condições de treino baixam o risco de lesão (até −20%) e os dias de paragem (até −10%). Contam as lesões que o jogo conhece: todas a partir da versão 7.06 e, antes disso, a última de cada jogador.</p></section>';
}
function md706View(){
  const t=state.team;
  if(t==null||!clubs[t]||unemp?.())return '<div class="fx-page"><p class="fx-empty">Sem clube.</p></div>';
  const day=healthDay(),sq=squad(t).filter(p=>!p.retired),H=md706Club(),s0=md706Season0(),S=H.filter(e=>e.d>=s0);
  const hurt=sq.filter(p=>injuredOn(p,day)).length,back=sq.filter(p=>!injuredOn(p,day)&&returningOn(p,day)).length;
  const lost=Math.round(S.reduce((a,e)=>a+Math.max(0,Math.min(e.u??e.d,state.today)-e.d),0)/calendarDay);
  const tint=crestTint(t).club;
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(t,64)+'<div><span class="fx-kicker">Departamento médico · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span><h2>'+esc(club(t))+'</h2></div></div>'+
    '<div class="fx-tiles">'+md706Tile(hurt,'Lesionados',hurt?'d':'')+md706Tile(back,'Em recuperação')+md706Tile(lost,'Dias perdidos')+md706Tile(S.length,'Lesões na época')+'</div></section>';
  const T=[['geral','Visão geral'],['risco','Risco de lesão'],['hist','Historial'],['equipa','Equipa médica']];
  if(!T.some(x=>x[0]===X706.t))X706.t='geral';
  const body=X706.t==='risco'?md706RiskPage(sq,day):X706.t==='hist'?md706HistPage(H):X706.t==='equipa'?md706Team(H,day):md706Geral(sq,day);
  return '<div class="fx-page md706">'+hero+x628Switch('md706',X706.t,T)+body+'</div>';
}
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-md706],[data-ph706],[data-ph705],[data-ph702],[data-ph628]');if(!b)return;
  if(b.dataset.md706){e.preventDefault();e.stopPropagation();X706.t=b.dataset.md706;render();return;}
  if(b.dataset.ph706){e.preventDefault();e.stopPropagation();X706.ph.on=true;try{X705.ph.on=false;PH702.on=false;}catch{}render();return;}
  if(X706.ph.on){X706.ph.on=false;render();}
},true);
"""

CSS = """
/* ===== V7.06 · notícia curta da conferência, Departamento médico ===== */
.cf50.n706{max-width:860px}
.n706-art p{margin:0 0 8px}
.n706-q{margin:8px 0 10px;padding:9px 12px;border-left:4px solid #b8000f;background:#e9e1cf;color:#222;font-style:italic;font-size:1rem;border-radius:0 6px 6px 0}
.n706-pm{font-size:.92rem}
.n706-fx{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 6px}
.n706-c{font-size:.78rem;font-weight:800;padding:2px 9px;border-radius:99px}
.n706-c.r{background:#ffdede;color:#a2141c}.n706-c.g{background:#d9f5e2;color:#13723a}.n706-c.n{background:#e4e0d6;color:#555}
#app .md706 .x628-sw{margin:10px 0}
#app .md706-t th,#app .md706-t td{text-align:left}
#app .md706-t td.n,#app .md706-ph td.n{text-align:center}
#app .md706-w{display:block;color:var(--muted);font-size:.78rem}
#app .md706-in{padding:8px 14px}
#app .md706-in p{margin:4px 0}
#app .md706-r{color:#ff7a7a}#app .md706-y{color:#ffd56e}#app .md706-g{color:#6fe39a}
#app .md706-k{font-size:.74rem;font-weight:900;padding:2px 9px;border-radius:99px}
#app .md706-k.a{background:#ff5a5a22;color:#ff8a8a}#app .md706-k.m{background:#ffd56e22;color:#ffd56e}#app .md706-k.b{background:#3ecf6e22;color:#7ee2a0}
#app .md706-team td:first-child{width:260px;color:var(--muted)}
#app .md706-st{color:#ffd56e;letter-spacing:2px}
#app .md706-now{font-size:.7rem;font-weight:800;color:#ff8a8a;margin-left:4px}
#app .md706-ph th,#app .md706-ph td{text-align:left}
.side-badge.md706-b{background:#e5112b}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
