"""V6.26 · Correções da 5.ª análise ao jogo todo («Sim, corrige tudo»).
- «JOGO» no lado da seleção: no modo «Clube e seleção», em dia de jogo do clube com o lado da seleção à vista
  (abre sozinho quando a mensagem mais antiga por ler é da seleção), «JOGO» avançava a Tática, a Ficha e o Balneário
  sem os mostrar e depois deixava de fazer efeito. Agora cada passo do dia de jogo passa para o lado do clube; no
  Balneário sem o botão «Começar o jogo» à vista, «JOGO» mostra o Balneário; com o dia de jogo aberto, uma mensagem
  da seleção já não muda sozinha de lado.
- Seleção › Observação: a coluna «Nota» mostrava «NaN» (a nota é guardada por jogos); passa a média da época.
- Ecrãs sem descer (1900×1010): no lado da seleção as listas passam a descer dentro da sua caixa (Convocatória,
  Observação), a caixa de correio encolhe pelo cabeçalho da seleção e Jogos e provas põe as provas lado a lado;
  página de cada seleção: Convocados com as listas lado a lado e camisola mais pequena na Visão geral quando não cabe;
  Tática (muitos jovens da equipa B), Palmarés, Plantel › Estatuto e felicidade, quadros dos play-offs, «Jogos pelos
  lugares» do Brasileiro (quadros lado a lado) e «Fases e regras» do Mundial de Clubes descem dentro da sua caixa.
- «Rever o fecho da época» abre a Visão do clube (a revisão aparece no topo da Situação) em vez da página antiga
  «Objetivos da direção»; a revisão passa ao desenho das outras páginas (Fecho da época com receitas, despesas,
  saldo e decisão da direção · Contratos a terminar · Evolução dos jovens), sem descer.
- Rapidez: «a época já começou?» e «qual é o 1.º jogo oficial?» refaziam o calendário inteiro da tua equipa ≈ 50
  vezes por dia; passam a ser calculados uma vez por dia (ou quando muda algum jogo). Medido: ≈ 25% mais rápido.
"""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.26 · 5.ª análise: «JOGO» no lado da seleção, «NaN» na Observação, ecrãs sem descer, dias mais rápidos =====
// dia de jogo do clube: cada passo (Tática › Ficha › Balneário) mostra-se do lado do clube
function x626Club(){try{if(nt23Dual()&&NT23.side==='nt'){NT23.side='club';NT23.on=false;}}catch{}}
pm22Go=(prev=>function(step){x626Club();return prev(step);})(pm22Go);

// ---- ecrãs sem descer: depois de tudo desenhado (também o lado da seleção, desenhado depois do frFit) ----
function u626Box(c,el,min){
  if(!el)return false;
  const over=c.scrollHeight-c.clientHeight;if(over<=0)return false;
  const h=el.getBoundingClientRect().height,nh=Math.floor(h-over-2);if(nh<(min??220))return false;
  el.style.maxHeight=nh+'px';el.style.overflowY='auto';el.dataset.fr='1';return true;
}
// secções seguidas lado a lado; fica a arrumação mais baixa (desfaz se não ajudar)
function u626Grid(c,secs,cols){
  if(secs.length<2)return false;
  for(let i=1;i<secs.length;i++)if(secs[i-1].nextElementSibling!==secs[i])return false;
  const before=c.scrollHeight,g=document.createElement('div');g.className='u626-g';
  secs[0].before(g);for(const s of secs)g.append(s);
  const set=n=>{g.style.setProperty('--n',n);secs.forEach((s,i)=>s.style.gridColumn=n>1&&secs.length%n===1&&i===secs.length-1?'1/-1':'');};
  let best=0,bh=before;
  for(const n of cols){set(n);const h=c.scrollHeight;if(h<bh-1){bh=h;best=n;}if(h<=c.clientHeight)break;}
  if(!best){secs.forEach(s=>s.style.gridColumn='');g.before(...secs);g.remove();return false;}
  set(best);return true;
}
function u626Fit(){
  if(!state||titleOpen||state.match||state.matchSummary)return;
  const c=document.querySelector('#app .app-content');if(!c||!FR493())return;
  const over=()=>c.scrollHeight-c.clientHeight;
  if(c.querySelector('.nt23-page')){try{frFit();}catch(e){console.error(e);}}
  if(over()<=0)return;
  // caixa de correio da seleção: o cabeçalho da seleção fica por cima
  const ib=[...c.querySelectorAll('.nt23-page .ib-list,.nt23-page .ib-read')];
  if(ib.length){const o=over();for(const e of ib){const h=e.getBoundingClientRect().height;e.style.setProperty('height',Math.max(260,Math.floor(h-o-2))+'px','important');}if(over()<=0)return;}
  // Visão geral da seleção: camisola mais pequena
  const kit=c.querySelector('.nt609-l .ck-kit img,.nt609-l .ck-kit svg');
  if(kit){const o=over(),w=kit.getBoundingClientRect().width;kit.style.maxWidth=Math.max(140,Math.floor(w-o-2))+'px';if(over()<=0)return;}
  // páginas da seleção com várias listas umas por baixo das outras: lado a lado
  const pg=c.querySelector('.fx-page.nt91')||c.querySelector('.nt23-page');
  if(pg){const secs=[...pg.children].filter(e=>e.matches('section.fx-month')&&u615Vis(e));if(secs.length>=2&&u626Grid(c,secs,[2,3])&&over()<=0)return;}
  // vários quadros seguidos (ex.: «Jogos pelos lugares» do Brasileiro): lado a lado
  const po=[...c.querySelectorAll('section.po54')].filter(u615Vis);
  if(po.length>=2&&u626Grid(c,po,[3,2])&&over()<=0)return;
  // o que ainda não couber desce dentro da sua caixa (primeiro as listas e quadros, por fim a secção mais alta)
  const pick=sel=>[...c.querySelectorAll(sel)].filter(e=>u615Vis(e)&&!e.closest('[data-fr]')).map(e=>[e,e.getBoundingClientRect().height]).filter(x=>x[1]>300).sort((a,b)=>b[1]-a[1]);
  for(const sel of ['.tq-scroll,.pl-grid,.st-grid,.po54-grid,.u615-fr>section,.u626-g','.fx-page>section.fx-month']){
    for(let k=0;k<3&&over()>0;k++){const cd=pick(sel);if(!cd.length||!u626Box(c,cd[0][0]))break;}
    if(over()<=0)return;
  }
}
renderView=(prev=>function(...a){const r=prev.apply(this,a);try{u626Fit();}catch(e){console.error(e);}return r;})(renderView);

// ---- rapidez: «a época já começou?» e «1.º jogo oficial» uma vez por dia (antes ≈ 50 calendários por dia) ----
const PF626={s:null,f:null};
function pf626Key(){return state.year+'|'+state.team+'|'+state.today+'|'+(state.playedMatches?.length??0)+'|'+(state.match?1:0)+'|'+(state.matchSummary?1:0);}
ixSeasonStarted=(prev=>function(){
  if(!state)return prev();
  const S=PF626.s,k=pf626Key();
  // depois do 1.º jogo oficial a resposta não muda até à época seguinte
  if(S&&S.st===state&&S.y===state.year&&S.t===state.team&&(S.v===true||S.k===k))return S.v;
  const v=prev();PF626.s={st:state,y:state.year,t:state.team,k,v};return v;
})(ixSeasonStarted);
firstOfficialDay=(prev=>function(){
  if(!state)return prev();
  const F=PF626.f;let k='';try{k=pf626Key()+'|'+ld52Key();}catch{return prev();}
  // já passou: fica igual até à época seguinte
  if(F&&F.st===state&&F.y===state.year&&F.t===state.team&&((F.v!=null&&F.v<state.today)||F.k===k))return F.v;
  const v=prev();PF626.f={st:state,y:state.year,t:state.team,k,v};return v;
})(firstOfficialDay);

// ---- fecho da época na Visão do clube › Situação, com o desenho das outras páginas ----
function vs626Review(){
  const g=teamGroup(),place=table(g).findIndex(r=>r.id===state.team)+1,ep=state.year+'/'+String(state.year+1).slice(-2);
  const totals=state.finances[state.team].years[state.year]??{};
  const mv=Object.entries(totals).filter(([t])=>t!=='opening');
  const rev=mv.reduce((n,[,v])=>n+Math.max(0,v),0),cost=mv.reduce((n,[,v])=>n+Math.max(0,-v),0);
  const owned=state.players.filter(p=>!p.retired&&isTransferable(p)&&(activeLoan(p)?.parent??p.team)===state.team);
  const exp=owned.filter(p=>p.contractEnd===state.year),young=owned.filter(p=>p.age<=21).sort((a,b)=>b.minutes-a.minutes);
  const dec=boardDecision(),tile=(v,l)=>'<div class="fx-tile"><b>'+v+'</b><small>'+l+'</small></div>';
  const left='<section class="fx-month vs-sec vs626-rv"><header><span>Fecho da época · '+ep+'</span><small>'+place+'.º lugar · '+esc(leagues[g])+'</small></header>'+
    '<div class="fx-tiles vs-tiles">'+tile(cash(rev),'Receitas')+tile(cash(cost),'Despesas')+tile(cash(state.budget),'Saldo disponível')+'</div>'+
    '<p class="vs626-dec"><b>'+(dec.renew?'Contrato renovado por uma época':'Contrato de treinador não renovado')+'</b> · ajuste no orçamento da próxima época '+cash(dec.adjustment)+'</p>'+
    '<div class="vs626-act">'+(dec.renew?'<button class="primary" data-act="next">Começar nova época</button>':'<span>Escolher novo clube:</span> '+vacancyOptions().map(c=>'<button data-act="board-appointment" data-id="'+c.id+'">'+esc(c.name)+'</button>').join(' '))+'</div></section>';
  const ct='<section class="fx-month vs-sec"><header><span>Contratos a terminar</span><small>'+(exp.length?exp.length+(exp.length===1?' jogador':' jogadores'):'')+'</small></header>'+
    (exp.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th></th></tr></thead><tbody>'+
      exp.map(p=>'<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+(p.age??'—')+'</td><td><button data-act="renew" data-id="'+p.id+'">Renovar…</button></td></tr>').join('')+
      '</tbody></table></div>':'<p class="fx-empty">Sem contratos a terminar.</p>')+'</section>';
  const yg='<section class="fx-month vs-sec"><header><span>Evolução dos jovens</span><small>até 21 anos</small></header>'+
    (young.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Jogador</th><th>Idade</th><th>Minutos</th><th>Nível atual</th><th>Próxima época</th></tr></thead><tbody>'+
      young.map(p=>{const q={...p};developPlayer(q);return '<tr><td>'+playerLink(p)+'</td><td>'+p.age+'</td><td>'+p.minutes+'</td><td>'+scale20(p.rating)+'</td><td>'+scale20(q.rating)+levelArrow(q.ratingChange)+'</td></tr>';}).join('')+
      '</tbody></table></div>':'<p class="fx-empty">Sem jogadores até 21 anos.</p>')+'</section>';
  return '<div class="vs626-g">'+left+'<div class="vs626-col">'+ct+yg+'</div></div>';
}
"""

CSS = r"""
#app .u626-g{display:grid;grid-template-columns:repeat(var(--n,2),minmax(0,1fr));gap:12px;align-items:start}
#app .u626-g>section{margin:0}
#app .nt609 .ck-kit img{aspect-ratio:1/1;object-fit:contain}
#app .vs626-g{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;align-items:start;margin-bottom:12px}
#app .vs626-g .fx-month{margin:0}
#app .vs626-col{display:flex;flex-direction:column;gap:12px}
#app .vs626-dec{padding:6px 14px;margin:0}
#app .vs626-act{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:0 14px 14px}
"""

# «JOGO» no Balneário com o lado da seleção à vista: mostra primeiro o Balneário (do lado do clube)
once("if(prematchOpen&&PM22.on&&PM22.step==='balneario'){document.getElementById('pmStart')?.click();return;}",
     "if(prematchOpen&&PM22.on&&PM22.step==='balneario'){const b=document.getElementById('pmStart');if(!b)return pm22Go('balneario');b.click();return;}",
     'balneario')
# com o dia de jogo do clube aberto, uma mensagem da seleção não muda sozinha de lado
once("if(NT23.side==='club'&&!NT23.on&&n&&nt23IsNt(n)){NT23.side='nt';NT23.on=true;NT23.pg='mail';}",
     "if(NT23.side==='club'&&!NT23.on&&n&&nt23IsNt(n)&&!prematchOpen){NT23.side='nt';NT23.on=true;NT23.pg='mail';}",
     'lado')
# Observação: a nota é um registo por jogos (média da época), não um número
once("(p.mr?Number(p.mr).toFixed(1).replace('.',','):'—')", "mrCell(p)", 'nota')
# «Rever o fecho da época» → Visão do clube (a revisão está no topo da Situação)
once("else if(target==='season-review'){tab='Objetivos da direção';render();scrollTo(0,0);}",
     "else if(target==='season-review'){tab='Visão do clube';vsTab='situacao';render();scrollTo(0,0);}",
     'revisao')
once("review=seasonReview();", "review=vs626Review();", 'revisao-vs')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.26 aplicado: JOGO no lado da seleção, nota na Observação, ecrãs sem descer, dias mais rápidos")
