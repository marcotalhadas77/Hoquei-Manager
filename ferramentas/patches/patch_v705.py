"""V7.05 · Pedidos do utilizador com imagens (19/12/2026):
1. Conferências de imprensa: sai a barra «Pergunta seguinte…»; depois de responderes aparece logo a pergunta seguinte
   (na última, logo o fim). A reação do jornalista à resposta anterior fica numa linha pequena por cima da pergunta nova
   (e por cima do fim, no dia de jogo) e os efeitos continuam a voar para a ficha do lado.
2. Ficha do clube › Informação do clube: sai a linha «Equipa B» (está no Plantel) e o «(tu)» depois do nome do
   treinador (em todo o jogo).
3. Plantel › Promessas em dois separadores: Em curso · Histórico.
4. Plantel › Empréstimos em separadores: Emprestados a outros clubes · Emprestados ao teu clube (se houver) ·
   Histórico · Cláusulas.
5. Calendário: a caixa «Jogos particulares» fica só para marcar (botão ou prazo, e os pedidos à espera de resposta); os
   particulares aparecem nos meses, como os outros jogos. Os particulares da época passada deixam de aparecer no
   Calendário (a lista de cima e os meses «SET 2027/OUT 2027» na época 2028/29 vinham daí).
6. Perfil do jogador: os prémios saem do cartão «Notas e prémios» (passa a «Notas») e vão para Histórico › «Prémios»,
   ao lado de Troféus (Época · Prémio · Prova · Equipa).
7. Clubes sem emblema (letra num escudo) ficam ao lado do nome nas tabelas e listas (antes ocupavam uma linha
   inteira e o nome descia, ex.: VizelaSkating no histórico dos empréstimos)."""
import sys
SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)

# 1) conferência: sem o passo da reação; a pergunta seguinte aparece logo
once("Object.assign(CF51,{sid:sess.id,ack:sess.results.length,inn:false,typed:{},fl:{},fly:null,flash:0});",
     "Object.assign(CF51,{sid:sess.id,ack:sess.results.length,inn:false,typed:{},fl:{},fly:null,flash:0,pv:-1});",
     "cf-reset")
once("const mode=n>CF51.ack?'ans':(!sess.done&&sess.items[sess.step])?'q':'end';",
     "let fly=null;if(n>CF51.ack){if(!CF51.fl[n]){fly=R[n-1].fx??{};CF51.fl[n]=1;}CF51.ack=n;CF51.pv=n;}\n"
     "  const mode=(!sess.done&&sess.items[sess.step])?'q':'end';",
     "cf-mode")
once("  const L=S.L??[];\n  let fly=null;if(mode==='ans'&&!CF51.fl[n]){fly=R[n-1].fx??{};CF51.fl[n]=1;CF51.flash=n;}",
     "  const L=S.L??[];\n"
     "  let pvR='';if(CF51.pv===n&&n>0)try{const J=pc23Journalist(sess,n-1);pvR='<p class=\"reac pv705\"><b>'+esc(J.name)+':</b> '+esc(fill(R[n-1].t,ctx))+'</p>';}catch(e){console.error(e);}",
     "cf-fly")
once("q=(sess.note&&!n?'<p class=\"memo\">'+esc(sess.note)+'</p>':'')+jr(i)+",
     "q=(sess.note&&!n?'<p class=\"memo\">'+esc(sess.note)+'</p>':'')+pvR+jr(i)+",
     "cf-q")
once("    cf52Head(sess)+side+'<div class=\"pcx-q\">'+q+'</div></div>';",
     "    cf52Head(sess)+side+'<div class=\"pcx-q\">'+(mode==='end'&&I.flow?pvR:'')+q+'</div></div>';",
     "cf-end")

# 2) Ficha do clube: sem a linha «Equipa B»; sem o «(tu)» do treinador
once("['Equipa B',reserves.length?reserves.map(t=>esc(club(t))).join(', '):parent!==id?'É a equipa B de '+esc(club(parent)):'Não tem'],\n    ['Treinador',coachLinkFor(id)]]);",
     "['Treinador',coachLinkFor(id)]]);",
     "info-b")
once("return c?coachLink(c)+(c.user?' <span class=\"muted\">(tu)</span>':''):'—';}",
     "return c?coachLink(c):'—';}",
     "coach-tu")

# 6) cartão «Notas e prémios» → «Notas»
once("card('Notas e prémios',ppNotesCard(p))", "card('Notas',ppNotesCard(p))", "notes-card")

JS = r"""
// ===== V7.05 · pedidos do utilizador: separadores, calendário, prémios, ficha do clube =====
const X705={pr:'open',ln:'out',ph:{id:null,on:false}};
function x705Pick(h,names){const S=x628Secs(h),m=new Map(S);return names.map(n=>m.get(n)??null);}
function x705Html(el){return el?el.outerHTML:'';}
// 3) Plantel › Promessas: Em curso · Histórico
promisesPage=(prev=>function(){
  const h=prev();
  try{
    const [open,hist]=x705Pick(h,['Promessas em curso','Histórico de promessas']);if(!open||!hist)return h;
    const how=hist.querySelector('.tr-how');if(how)how.remove();
    const n=(state.promiseLog??[]).filter(x=>x.status==='open').length;
    const cur=X705.pr==='hist'?'hist':'open';
    return x628Switch('x705p',cur,[['open','Em curso'+(n?' ('+n+')':'')],['hist','Histórico']])+x705Html(cur==='hist'?hist:open)+x705Html(how);
  }catch(e){console.error(e);return h;}
})(promisesPage);
// 4) Plantel › Empréstimos: um tipo de cada vez
loansSquadPage=(prev=>function(){
  const h=prev();
  try{
    const T=[['out','Emprestados a outros clubes'],['in','Emprestados ao teu clube'],['hist','Histórico de empréstimos'],['cl','Cláusulas dos empréstimos']];
    const S=x705Pick(h,T.map(x=>x[1])),L=T.map((x,i)=>[x[0],x[1],S[i]]).filter(x=>x[2]);
    if(L.length<2)return h;
    if(!L.some(x=>x[0]===X705.ln))X705.ln=L[0][0];
    const lab={out:'Emprestados',in:'Ao teu clube',hist:'Histórico',cl:'Cláusulas'};
    const t=document.createElement('template');t.innerHTML=h;const how=t.content.querySelector('.tr-how');
    return x628Switch('x705l',X705.ln,L.map(x=>[x[0],lab[x[0]]]))+x705Html(L.find(x=>x[0]===X705.ln)[2])+x705Html(how);
  }catch(e){console.error(e);return h;}
})(loansSquadPage);
// 5) Calendário: a caixa dos particulares só serve para marcar; os jogos aparecem nos meses (só os desta época)
function x705Season0(){return Date.UTC(state.year,6,1);}
friendlyPanel=function(){
  state.friendlies??=[];
  const me=state.team,w=frWindow(),open=w.to!=null&&w.from<=w.to&&state.round===0;
  const pend=frReqs().filter(r=>r.status==='pending').sort((a,b)=>a.day-b.day);
  const wait=pend.length?'<ul class="x705-wait">'+pend.map(r=>{const home=r.venue==='casa'?me:r.opp,away=r.venue==='casa'?r.opp:me;
    return '<li><b>'+shortDate(r.day)+'</b> '+crestBadge(home,18)+' '+esc(club(home))+' × '+esc(club(away))+' '+crestBadge(away,18)+' <span class="frm-wait">À espera de resposta</span></li>';}).join('')+'</ul>':'';
  const n=state.friendlies.filter(f=>(f.home===me||f.away===me)&&f.mine&&f.day>=x705Season0()).length;
  const top=open?'<div class="frm-open"><p>Escolhe um dia livre no calendário e o adversário. O clube responde no dia seguinte. Os jogos marcados aparecem no mês respetivo.</p><button class="primary" data-frm="open">Marcar jogo particular</button></div>':
    '<p class="fx-empty">'+(w.to==null?'Sem competições marcadas.':'O prazo para marcar jogos particulares terminou a '+shortDate(w.to)+' (uma semana antes do primeiro jogo oficial).'+(n?' Os '+n+' particulares desta época estão nos meses respetivos.':''))+'</p>';
  return '<section class="fx-month fr-sec"><header><span>Jogos particulares</span><small>'+(w.to!=null?'Marcações até '+shortDate(w.to)+' · uma semana antes do primeiro jogo oficial':'')+'</small></header>'+top+wait+'</section>';
};
teamCalendar=(prev=>function(...a){
  const list=prev.apply(this,a);
  try{if(calWithFriendlies&&state?.year!=null){const d0=x705Season0();return list.filter(g=>!g.friendly||fixtureDay(g)>=d0);}}catch(e){console.error(e);}
  return list;
})(teamCalendar);
// 6) Perfil: notas sem os prémios; os prémios vão para Histórico › Prémios
ppNotesCard=function(p){
  const L=p.mrL??[];
  if(!L.length)return '';
  return '<p class="muted pp-avg">Média da época: <b>'+mrText(p)+'</b></p>'+
    '<div class="pp-lastn">'+L.map(r=>'<b class="pl-r '+(r>=7.2?'g':r>=6.2?'y':'r')+'">'+String(r.toFixed(1)).replace('.',',')+'</b>').join('')+'<small>últimos jogos</small></div>';
};
function x705PrizeParts(t){
  t=String(t??'');let i=t.indexOf(' — ');if(i<0)i=t.indexOf(' · ');
  return i<0?[t,'']:[t.slice(0,i),t.slice(i+3)];
}
function x705PrizeTeam(p,y,prova){
  try{if(prova&&Object.values(NT92_C).some(c=>c?.n&&prova.startsWith(c.n))){const c=playerNationality(p);if(c)return flagIcon(c)+' '+esc(c);}}catch{}
  let t=null;
  if(y===state.year&&!p.retired&&p.team>=0)t=p.team;
  else{const row=(state.playerSeasons??[]).find(r=>r.id===p.id&&r.year===y);if(row?.clubs?.length)t=row.clubs[row.clubs.length-1];}
  return t!=null&&t>=0&&clubs[t]?crestBadge(t,18)+' '+esc(club(t)):'—';
}
function x705PrizeSec(p){
  const L=(p.prizes??[]).map((x,i)=>({...x,i})).sort((a,b)=>b.y-a.y||b.i-a.i);
  if(!L.length)return '';
  const rows=L.map(x=>{const [pr,prova]=x705PrizeParts(x.t);
    return '<tr><td>'+x.y+'/'+String(x.y+1).slice(-2)+'</td><td><b>🏅 '+esc(pr)+'</b></td><td>'+(prova?esc(prova):'—')+'</td><td>'+x705PrizeTeam(p,x.y,prova)+'</td></tr>';}).join('');
  return '<section class="fx-month x705-pr"><header><span>Prémios</span><small>'+L.length+(L.length===1?' prémio individual':' prémios individuais')+'</small></header>'+
    '<div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>Prémio</th><th>Prova</th><th>Equipa</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
}
playerHistoryPage=(prev=>function(p){
  if(p?.id!==X705.ph.id){X705.ph.id=p?.id;X705.ph.on=false;}
  const h=prev(p);
  try{
    const sec=x705PrizeSec(p);if(!sec){X705.ph.on=false;return h;}
    const t=document.createElement('template');t.innerHTML=h;
    const sw=t.content.querySelector('.x628-sw');if(!sw)return h;
    const b=document.createElement('button');b.dataset.ph705='pr';b.textContent='Prémios';
    const after=sw.querySelector('[data-ph628="tro"]')??sw.querySelector('[data-ph702]')??sw.querySelector('[data-ph628="hist"]');
    if(after)after.after(b);else sw.append(b);
    if(X705.ph.on){
      sw.querySelectorAll('button').forEach(x=>{x.classList.remove('on');x.removeAttribute('aria-pressed');});
      b.classList.add('on');b.setAttribute('aria-pressed','true');
      const wrap=sw.parentElement;[...wrap.children].forEach(ch=>{if(ch!==sw)ch.remove();});
      wrap.insertAdjacentHTML('beforeend',sec);
    }
    const d=document.createElement('div');d.appendChild(t.content);return d.innerHTML;
  }catch(e){console.error(e);return h;}
})(playerHistoryPage);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-x705p],[data-x705l],[data-ph705],[data-ph702],[data-ph628]');if(!b)return;
  if(b.dataset.ph628||b.dataset.ph702){if(X705.ph.on){X705.ph.on=false;render();}return;}
  e.preventDefault();e.stopPropagation();
  if(b.dataset.x705p)X705.pr=b.dataset.x705p==='hist'?'hist':'open';
  else if(b.dataset.x705l)X705.ln=b.dataset.x705l;
  else{X705.ph.on=true;try{PH702.on=false;}catch{}}
  render();
},true);
"""

CSS = """
/* ===== V7.05 · conferência, separadores, calendário, prémios ===== */
.pcx51 .pcx-q .reac.pv705{margin:0 0 8px;padding:6px 10px;font-size:.82rem;opacity:.9;border-left:3px solid #ffd56e66;animation:none}
#app .x705-wait{list-style:none;margin:0;padding:4px 14px 10px}
#app .x705-wait li{display:flex;align-items:center;gap:6px;padding:4px 0}
#app td .crest-fallback,#app li .crest-fallback{display:inline-grid;vertical-align:middle}
#app .x705-pr th,#app .x705-pr td{text-align:left}
#app .x705-pr th:nth-child(1){width:110px}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
