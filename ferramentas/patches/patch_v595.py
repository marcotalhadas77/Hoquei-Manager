"""V5.95 · Provas das seleções como as outras competições, histórico numa só tabela (pedido do utilizador com imagens da V5.94)
- Menus do continente (Mundo, Europa, América, África) abrem para a esquerda, como o «Países».
- «Taça das Nações de Montreux» passa a chamar-se «Torneio de Montreux».
- Página de cada prova das seleções (Mundial, Intercontinental, Europeu, Pan-Americano, Africano, Torneio de Montreux) igual às das
  ligas e taças: sem a fila de separadores das provas; separadores Jogos e resultados · Fases e regras · Histórico; cabeçalho com
  o nome da prova (`comp-hero`); lista «Fases» (fase de grupos com «Todos os grupos»/Grupo A/Grupo B, cada eliminatória, jogos
  pelos lugares, classificação final) e «Edição» quando há mais de uma; «Fases e regras» com as caixas das fases (datas,
  atual a dourado) e o painel de regras (estrutura, apuramento, datas, pontos, desempate, eliminatórias, convocatórias, regras de
  jogo); «Histórico» numa só tabela (carreira e antes do jogo) + títulos. O menu lateral «Seleções» mostra só a grelha.
- Histórico de todas as competições numa só tabela: as tabelas «… antes do jogo» juntam-se à do jogo (`h95Merge`, ordem do ano
  mais recente para o mais antigo); as tabelas de títulos («Clube · Títulos») passam a contar também os títulos da carreira;
  sai a tabela repetida «World Club Championship» do Mundial de Clubes."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.95 · Provas das seleções como as outras competições; histórico numa só tabela =====
NT92_C.mon.n='Torneio de Montreux';NT92_C.mon.s='Torneio de Montreux';
try{NT94_MENU[1].i[1][2]='Torneio de Montreux';}catch(e){}
const NT95={sel:{}};
const NT95_AB={wm:'CM',ic:'CI',eu:'CE',pan:'PA',afr:'CA',mon:'TM'};
const NT95_WHO={
  wm:'Apuramento: os 5 primeiros do Europeu, os 2 primeiros do Pan-Americano e o campeão africano do ano anterior; as vagas que sobram vão para as seleções mais fortes. Cabeças de série pelo último Mundial.',
  ic:'Seleções que não jogam o Mundial: as melhores da Europa, da América e de África que ficaram de fora, a Austrália e o Japão; as vagas que sobram vão para as seleções mais fortes.',
  eu:'Os 7 primeiros do Europeu anterior e a melhor das restantes seleções europeias. Cabeças de série pelo Europeu anterior.',
  pan:'Seleções da América.',afr:'Seleções de África.',
  mon:'A Suíça (anfitriã), o Montreux HC e as 6 melhores seleções do último Mundial.'};
const NT95_GOES={eu:'Os 5 primeiros apuram-se para o Campeonato do Mundo do ano seguinte.',pan:'Os 2 primeiros apuram-se para o Campeonato do Mundo do ano seguinte.',
  afr:'O campeão apura-se para o Campeonato do Mundo do ano seguinte.',wm:'Joga-se na mesma sede e nos mesmos dias do Campeonato Intercontinental.',
  ic:'Joga-se na mesma sede e nos mesmos dias do Campeonato do Mundo.'};
const NT95_WHEN={wm:'Outubro dos anos pares.',ic:'Outubro dos anos pares.',eu:'Setembro dos anos ímpares (1 a 6).',afr:'Outubro dos anos ímpares.',
  pan:'Novembro dos anos ímpares, na semana a seguir ao Pan-Americano de Clubes.',mon:'Semana da Páscoa dos anos pares, no Pierrier, em Montreux.'};
const NT95_N={qf:4,sf:2,sf58:2,p7:1,p5:1,p3:1,f:1};
function nt95Y(k){
  const ys=nt92Years(k);
  const y=ys.includes(NT92V.y)?NT92V.y:(ys.find(y=>state.nt92?.e?.[k+y]&&!state.nt92.e[k+y].ch)??ys.find(y=>!state.nt92?.e?.[k+y])??ys[0]);
  return [y,ys];
}
function nt95Plan(k,y){
  const E=y!=null?state.nt92?.e?.[k+y]:null;
  if(E)return {E,k,y,f:E.f,sd:E.sd,d0:E.d0,G:E.G,n:E.G.flat().length,venue:E.venue,host:E.host};
  const T=nt92Teams(k,y),n=T.G.flat().length,fm=nt92Fmt(k,y,n);
  return {E:null,k,y,f:fm.f,sd:fm.sd,d0:nt92Start(k,y),G:T.G,n,venue:T.venue,host:T.host};
}
function nt95Phs(P){
  const L=['g'];
  if(P.f==='g2q')L.push('qf','sf','sf58','p7','p5','p3','f');
  else if(P.f==='g2s')L.push('sf','sf58','p7','p5','p3','f');
  else{L.push('sf');if(P.n>=6)L.push('p5');L.push('p3','f');}
  if(P.E)for(const f of P.E.fx)if(!L.includes(f.ph))L.splice(L.length-2,0,f.ph);
  return L;
}
function nt95Step(P,ph){
  if(ph==='g')return 'g';if(ph==='qf')return 'qf';if(ph==='sf'||ph==='sf58')return 'sf';
  if(ph==='p7'||ph==='p5')return P.f==='g2q'?'pl':P.f==='g2s'?'fin':'sf';
  return 'fin';
}
function nt95Span(P,ph){
  const fx=P.E?P.E.fx.filter(f=>f.ph===ph):[];
  if(fx.length){const d=fx.map(f=>f.d);return [Math.min(...d),Math.max(...d)];}
  const st=nt92Steps(P),nm=nt95Step(P,ph),ix=st.map((s,i)=>s===nm?i:-1).filter(i=>i>=0);
  if(!ix.length)return [null,null];
  return [P.d0+P.sd[ix[0]]*NT92_D,P.d0+P.sd[ix.at(-1)]*NT92_D];
}
function nt95GName(P,gi){return P.G.length>1?'Grupo '+'AB'[gi]:'Fase de grupos';}
function nt95Opts(P){
  const L=nt95Phs(P),o=[];
  if(P.G.length>1)o.push({g:'Fase de grupos',v:'g',t:'Todos os grupos'},...P.G.map((_,gi)=>({g:'Fase de grupos',v:'g'+gi,t:'Grupo '+'AB'[gi]})));
  else o.push({v:'g',t:'Fase de grupos'});
  for(const ph of L)if(ph!=='g')o.push({v:ph,t:NT92_PH[ph]??ph});
  if(P.E?.ord)o.push({v:'fin',t:'Classificação final'});
  return o;
}
function nt95Def(P){
  const E=P.E;if(!E)return 'g';
  const L=nt95Phs(P);
  for(const ph of L)if(E.fx.some(f=>f.ph===ph&&f.A==null))return ph;
  if(E.ord)return 'fin';
  return L.find(ph=>!E.fx.some(f=>f.ph===ph))??'g';
}
function nt95D(sp){const d=t=>calendarFormat.format(t).slice(0,5);return sp[0]==null?'':sp[0]===sp[1]||sp[1]==null?d(sp[0]):d(sp[0])+' – '+d(sp[1]);}
function nt95Comp(P,sel){
  const E=P.E;
  if(sel==='g'||/^g\d$/.test(sel)){
    const gis=sel==='g'?P.G.map((_,i)=>i):[Number(sel.slice(1))].filter(i=>P.G[i]);
    if(E)return '<div class="nt92-grid">'+gis.map(gi=>nt92GroupTable(E,gi)+'<section class="fx-month"><header><span>Jogos · '+nt95GName(P,gi)+'</span></header>'+nt92Games(E.fx.filter(f=>f.ph==='g'&&f.gi===gi))+'</section>').join('')+'</div>';
    return '<section class="fx-month fr89-wait"><header><span>Fase de grupos</span></header><p class="fx-empty">Ainda sem jogos. Joga-se de '+nt95D(nt95Span(P,'g'))+'; as convocatórias saem 12 dias antes.</p></section>'+
      '<div class="nt92-grid">'+gis.map(gi=>'<section class="fx-month"><header><span>'+(P.G.length>1?'Grupo '+'AB'[gi]:'Participantes')+'</span></header><div class="scroll"><table class="fx-table"><tbody>'+P.G[gi].map(c=>'<tr><td>'+nt92Tm(c)+'</td></tr>').join('')+'</tbody></table></div></section>').join('')+'</div>';
  }
  if(sel==='fin'&&E?.ord)return '<section class="fx-month"><header><span>Classificação final</span>'+(E.ch?'<small>Campeão: '+esc(E.ch)+'</small>':'')+'</header><div class="scroll"><table class="fx-table nt92-fin"><tbody>'+
    E.ord.map((c,i)=>'<tr><td>'+(i+1)+'.º</td><td>'+nt92Tm(c)+'</td></tr>').join('')+'</tbody></table></div></section>';
  const fx=E?E.fx.filter(f=>f.ph===sel):[];
  if(fx.length)return '<section class="fx-month"><header><span>'+esc(NT92_PH[sel]??sel)+'</span><small>'+nt95D(nt95Span(P,sel))+'</small></header>'+nt92Games(fx)+'</section>';
  const sp=nt95Span(P,sel),past=sp[1]!=null&&sp[1]<state.today;
  return '<section class="fx-month fr89-wait"><header><span>'+esc(NT92_PH[sel]??sel)+'</span></header><p class="fx-empty">'+(past?'Não há jogos desta fase para mostrar.':'Ainda sem jogos. Joga-se a '+nt95D(sp)+'; os jogos ficam definidos quando acabar a fase anterior.')+'</p></section>';
}
function nt95Fr(P){
  const T=state.today,L=nt95Phs(P),k=P.k;
  const boxes=L.map(ph=>{
    const sp=nt95Span(P,ph),sub=[nt95D(sp)];
    if(ph==='g'){const nj=nt92Steps(P).filter(s=>s==='g').length;sub[0]+=' · '+nj+' jornadas';sub.push(P.G.length>1?P.G.length+' grupos de '+P.G[0].length:'1 grupo de '+P.n);}
    else sub.push('jogo único');
    return {ph,name:ph==='g'?'Fase de grupos':NT92_PH[ph]??ph,sp,sub,wide:ph==='g'};
  });
  for(const b of boxes)b.st=b.sp[1]!=null&&b.sp[1]<T?'done':b.sp[0]!=null&&b.sp[0]<=T&&T<=b.sp[1]?'cur':'';
  if(!boxes.some(b=>b.st==='cur')){const nx=boxes.filter(b=>b.sp[0]!=null&&b.sp[0]>T).sort((a,b)=>a.sp[0]-b.sp[0])[0];if(nx)nx.st='cur';}
  const btn=b=>'<button type="button" class="fr87-ph'+(b.wide?' wide':'')+(b.st?' '+b.st:'')+'" data-nt95-ph="'+b.ph+'">'+esc(b.name)+b.sub.filter(Boolean).map(t=>'<small>'+esc(t)+'</small>').join('')+'</button>';
  const main=boxes.filter(b=>['g','qf','sf','f'].includes(b.ph)),pl=boxes.filter(b=>!['g','qf','sf','f'].includes(b.ph));
  const row=(lab,bs)=>bs.length?'<div class="fr87-row"><span class="fr87-lab">'+lab+'</span><div class="fr87-chain">'+bs.map(btn).join('<span class="fr87-arr"></span>')+'</div></div>':'';
  const a=Math.min(...boxes.map(b=>b.sp[0]).filter(x=>x!=null)),z=Math.max(...boxes.map(b=>b.sp[1]).filter(x=>x!=null));
  const dates=Number.isFinite(a)?'<div class="fr87-dates"><div><small>Data de início</small><b>'+FR87_DF.format(a)+'</b></div><div><small>Data de fim</small><b>'+FR87_DF.format(z)+'</b></div></div>':'';
  const blk=(t,lines,w)=>{lines=lines.filter(Boolean);return lines.length?'<div class="fr87-b'+(w?' w2':'')+'"><h4>'+t+'</h4>'+lines.map(l=>'<p>'+l+'</p>').join('')+'</div>':'';};
  const gs=P.G[0]?.length??0,est=P.f==='g2q'?P.n+' seleções em 2 grupos de '+gs+', a uma volta. Todas passam aos quartos de final (1.º de um grupo contra o 4.º do outro, 2.º contra 3.º); os vencidos dos quartos jogam pelos 5.º a 8.º lugares.':
    P.f==='g2s'?P.n+' seleções em 2 grupos de '+gs+', a uma volta. Os 2 primeiros de cada grupo passam às meias-finais (1.º de um grupo contra o 2.º do outro); o 3.º e o 4.º jogam pelos 5.º a 8.º lugares.':
    P.n+' seleções num só grupo, a uma volta. Meias-finais: 1.º contra 4.º e 2.º contra 3.º'+(P.n>=6?'; o 5.º e o 6.º jogam pelo 5.º lugar':'')+'. Depois, jogo do 3.º lugar e final.';
  let games=0;for(const g of P.G)games+=g.length*(g.length-1)/2;for(const ph of L)if(ph!=='g')games+=NT95_N[ph]??1;
  const rules='<div class="fr87-rules">'+
    blk('Estrutura',[esc(est),esc(NT95_WHO[k]??'')],true)+
    blk('Datas',[esc(NT95_WHEN[k]??''),Number.isFinite(a)?'Edição '+P.y+': '+FR87_DF.format(a)+' a '+FR87_DF.format(z)+'.':''])+
    blk('Sede',[P.venue?esc(P.venue)+(P.host&&!String(P.venue).includes(P.host)?' ('+esc(P.host)+')':''):'Sorteada entre os países participantes, no maior pavilhão desse país.'])+
    blk('Pontos',['Vitória – 3','Empate – 1','Derrota – 0'])+
    blk('Número de seleções',[String(P.n)])+
    blk('Jogos',[games+' jogos ('+nt92Steps(P).filter(s=>s==='g').length+' jornadas na fase de grupos)'])+
    blk('Critérios de desempate',['1. Pontos','2. Diferença de golos','3. Golos marcados'])+
    blk('Apuramento para outras provas',[esc(NT95_GOES[k]??'')])+
    blk('Eliminatórias',['Jogo único. Empatado: prolongamento e, se continuar empatado, penáltis.'],true)+
    blk('Convocatórias',['Cada seleção convoca 12 jogadores (3 guarda-redes); 10 vão à ficha de cada jogo. As convocatórias saem 12 dias antes.',
      'Os convocados falham os jogos do clube; as 1.ªs divisões dos países que jogam param nestes dias.'],true)+
    blk('Regras de jogo',['2 partes de 25 minutos','Cartão azul: 2 minutos com menos um, sem substituir; o 3.º azul do mesmo jogador é vermelho','2.º amarelo: expulso','Vermelho direto: expulso'],true)+
    '</div>';
  return '<section class="fx-month fr87"><header><span>Fases da competição</span></header><div class="fr87-flow">'+row('Competição',main)+row('Jogos pelos lugares',pl)+'</div>'+dates+'</section>'+
    '<section class="fx-month fr87"><header><span>Regras · '+esc(NT92_C[k].n)+'</span></header>'+rules+'</section>';
}
function nt95Hist(k){
  const car=Object.values(state.nt92?.e??{}).filter(E=>E.k===k&&E.ch).sort((a,b)=>b.y-a.y);
  const H=(NT92_H[k]??[]).map(x=>x.split('|')).reverse();
  const tit=new Map();for(const x of H)if(x[2]&&x[2]!=='—')tit.set(x[2],(tit.get(x[2])??0)+1);for(const E of car)tit.set(E.ch,(tit.get(E.ch)??0)+1);
  const n=car.length+H.length;
  return '<div class="nt92-grid nt95-h"><section class="fx-month"><header><span>Histórico · '+esc(NT92_C[k].n)+'</span><small>'+n+' edições</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Ano</th><th>Sede</th><th>🏆 Campeão</th><th>🥈 2.º</th><th>🥉 3.º</th></tr></thead><tbody>'+
    car.map(E=>'<tr><td><b>'+E.y+'</b></td><td>'+esc(E.venue)+'</td><td>'+nt92Tm(E.ord[0])+'</td><td>'+nt92Tm(E.ord[1])+'</td><td>'+nt92Tm(E.ord[2])+'</td></tr>').join('')+
    H.map(x=>'<tr><td>'+x[0]+'</td><td>'+esc(x[1])+'</td><td>'+nt92Hc(x[2])+'</td><td>'+nt92Hc(x[3])+'</td><td>'+nt92Hc(x[4])+'</td></tr>').join('')+
    (n?'':'<tr><td colspan="5" class="muted">Sem edições.</td></tr>')+'</tbody></table></div></section>'+
    '<section class="fx-month"><header><span>Títulos</span></header><div class="scroll"><table class="fx-table"><thead><tr><th>Seleção</th><th class="c">🏆 Títulos</th></tr></thead><tbody>'+
    [...tit].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).map(([c,v])=>'<tr><td>'+(FLAG_DEF[c]?nt92Tm(c):esc(c))+'</td><td class="c"><b>'+v+'</b></td></tr>').join('')+'</tbody></table></div></section></div>';
}
function nt95View(){
  const k=NT92V.k&&NT92_C[NT92V.k]?NT92V.k:nt92DefK(),[y,ys]=nt95Y(k);
  if(!['comp','fr','hist'].includes(compView))compView='comp';
  const v=compView,P=y!=null?nt95Plan(k,y):null;
  const sw='<div class="fx-switch comp-switch" data-fr87="1">'+[['comp','Jogos e resultados'],['fr','Fases e regras'],['hist','Histórico']].map(([x,t])=>'<button data-comp-view="'+x+'"'+(x===v?' class="on"':'')+'>'+t+'</button>').join('')+'</div>';
  const kick='Seleções'+(y!=null?' · Edição '+y:'')+(P?.venue?' · '+P.venue:'');
  const hero='<section class="fx-hero comp-hero"><div class="fx-hero-id"><span class="comp-logo mono" style="width:72px;height:72px;font-size:22px">'+NT95_AB[k]+'</span><div><span class="fx-kicker">'+esc(kick)+'</span><h2>'+esc(NT92_C[k].n)+'</h2></div></div></section>';
  if(v==='hist')return sw+hero+nt95Hist(k);
  if(!P)return sw+hero+'<p class="fx-empty">Esta prova ainda não tem edições marcadas.</p>';
  if(v==='fr')return sw+hero+nt95Fr(P);
  const opts=nt95Opts(P);let sel=NT95.sel[k+y];if(!opts.some(o=>o.v===sel))sel=nt95Def(P);if(!opts.some(o=>o.v===sel))sel=opts[0].v;
  let og='',sh='';
  for(const o of opts){
    if(o.g!==og){if(og)sh+='</optgroup>';if(o.g)sh+='<optgroup label="'+esc(o.g)+'">';og=o.g??'';}
    sh+='<option value="'+o.v+'"'+(o.v===sel?' selected':'')+'>'+esc(o.t)+'</option>';
  }
  if(og)sh+='</optgroup>';
  const bar='<div class="fr87-bar"><b>Fases</b><select id="nt95Phase" aria-label="Fases">'+sh+'</select>'+
    (ys.length>1?'<b>Edição</b><select id="nt95Year" aria-label="Edição">'+ys.map(x=>'<option value="'+x+'"'+(x===y?' selected':'')+'>'+x+'</option>').join('')+'</select>':'')+'</div>';
  return sw+hero+bar+nt95Comp(P,sel);
}
international=(prev=>function(){
  try{
    if(!(NT91.c&&FLAG_DEF[NT91.c])&&Number.isInteger(state.nt92s)){
      if(NT94.mode==='comp')return nt95View();
      return nt91Grid();
    }
  }catch(e){console.error(e);}
  return prev();
})(international);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-nt95-ph]');if(!b||!state)return;
  e.preventDefault();e.stopPropagation();
  try{const k=NT92V.k&&NT92_C[NT92V.k]?NT92V.k:nt92DefK(),[y]=nt95Y(k);NT95.sel[k+y]=b.dataset.nt95Ph;compView='comp';render();}catch(err){console.error(err);}
},true);
document.addEventListener('change',e=>{
  const t=e.target;if(t?.id!=='nt95Phase'&&t?.id!=='nt95Year')return;
  e.stopPropagation();
  try{
    const k=NT92V.k&&NT92_C[NT92V.k]?NT92V.k:nt92DefK();
    if(t.id==='nt95Year')NT92V.y=Number(t.value);
    else{const [y]=nt95Y(k);NT95.sel[k+y]=t.value;}
    render();
  }catch(err){console.error(err);}
},true);

// ---- histórico de todas as competições numa só tabela ----
const H95_TABS=new Set(['Ligas','Taças','Europa-WSE','América-CPRS','World']);
function h95Col(t){
  t=String(t).replace(/[\u{1F947}\u{1F948}\u{1F949}\u{1F3C6}]/gu,'').trim();
  if(/^(Época|Ano|Torneio|Edição)$/.test(t))return 'y';
  if(/^(1\.º|Vencedor|Campeão)$/.test(t))return 'a';
  if(/^(2\.º|Finalista vencido|Finalista|Vice-campeão)$/.test(t))return 'b';
  if(t==='3.º')return 'c';
  if(t==='Prova')return 'p';
  if(t==='Sede')return 's';
  return null;
}
function h95Read(sec){
  const tb=sec.querySelector('table.fx-table');if(!tb)return null;
  const ths=[...tb.querySelectorAll('thead th')];if(!ths.length)return null;
  const cols=ths.map(th=>h95Col(th.textContent));if(!cols.includes('y')||!cols.includes('a'))return null;
  const rows=[];
  for(const tr of tb.querySelectorAll('tbody tr')){
    const r={cells:{},wide:null};let i=0;
    for(const td of tr.children){const sp=Number(td.getAttribute('colspan')||1);if(sp>1&&i>0)r.wide=td;else if(cols[i])r.cells[cols[i]]=td;i+=sp;}
    if(!r.cells.y)continue;
    r.yt=r.cells.y.textContent.trim();const m=/(\d{4})/.exec(r.yt);r.yr=m?Number(m[1]):0;
    rows.push(r);
  }
  return {tb,ths,cols,rows};
}
function h95Title(s){return (s.querySelector(':scope>header>span')?.textContent??'').trim();}
function h95Merge(){
  if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary||compView!=='hist'||!H95_TABS.has(tab))return;
  const c=document.querySelector('#app .app-content');if(!c||c.dataset.h95)return;
  c.dataset.h95='1';
  const secs=[...c.querySelectorAll('section.fx-month')].filter(s=>!s.parentElement.closest('section.fx-month')&&!s.classList.contains('ue-panel'));
  let car=secs.filter(s=>/^Histórico · /.test(h95Title(s)));
  // Mundial de Clubes: o registo antigo repete o novo
  if(car.length>1){for(const s of car)if(/World Club Championship/.test(h95Title(s))){s.remove();}car=car.filter(s=>s.isConnected);}
  const CAR=new Map(car.map(s=>[s,h95Read(s)]));
  const ante=secs.filter(s=>s.isConnected&&!car.includes(s)&&/antes do jogo/i.test(h95Title(s)));
  const pick=a=>{const t=h95Title(a);return car.find(s=>t.includes(h95Title(s).slice(12)))??car[0]??null;};
  const counts=[];
  for(const a of ante){
    const A=h95Read(a);
    if(!A){counts.push(a);continue;}
    const tgt=pick(a);
    if(!tgt){const sp=a.querySelector(':scope>header>span');if(sp)sp.textContent=sp.textContent.replace(/\s*antes do jogo/i,'').trim()||'Histórico';continue;}
    const C=h95Read(tgt),cname=h95Title(tgt).slice(12);
    const keys=['y','p','a','b','c','s'].filter(x=>C?.cols.includes(x)||A.cols.includes(x));
    const head=x=>{const S=C&&C.cols.includes(x)?C:A;return S.ths[S.cols.indexOf(x)].innerHTML;};
    const carRows=(C?.rows??[]).map(r=>({...r,car:1}));
    const rows=[...carRows,...A.rows.filter(r=>!carRows.some(x=>x.yt===r.yt&&(x.cells.p?.textContent??'')===(r.cells.p?.textContent??'')))];
    rows.sort((x,y)=>y.yr-x.yr);
    const tb=document.createElement('table');tb.className=(C?.tb.className||A.tb.className||'fx-table')+' h95';
    tb.innerHTML='<thead><tr>'+keys.map(x=>'<th>'+head(x)+'</th>').join('')+'</tr></thead><tbody></tbody>';
    const body=tb.tBodies[0];
    for(const r of rows){
      const tr=document.createElement('tr');
      if(r.wide){tr.append(r.cells.y.cloneNode(true));const w=r.wide.cloneNode(true);w.setAttribute('colspan',String(keys.length-1));tr.append(w);}
      else for(const x of keys){
        let td=r.cells[x]?.cloneNode(true);
        if(!td){td=document.createElement('td');if(x==='p'&&r.car)td.textContent=cname;else td.innerHTML='<span class="muted">—</span>';}
        tr.append(td);
      }
      body.append(tr);
    }
    if(C)C.tb.replaceWith(tb);
    else{for(const p of tgt.querySelectorAll(':scope>p.fx-empty,:scope>.fx-empty'))p.remove();const w=document.createElement('div');w.className='scroll';w.append(tb);tgt.append(w);}
    const yl=(C??A).ths[(C??A).cols.indexOf('y')].textContent.trim();
    let sm=tgt.querySelector(':scope>header>small');if(!sm){sm=document.createElement('small');tgt.querySelector(':scope>header')?.append(sm);}
    sm.textContent=rows.length+' '+(yl==='Época'?'épocas':yl==='Torneio'?'torneios':'edições');
    CAR.set(tgt,CAR.get(tgt)??{rows:[]});
    a.remove();
  }
  // tabelas de títulos (clube · títulos): juntam os títulos ganhos no jogo
  for(const a of counts){
    const tb=a.querySelector('table.fx-table'),ths=[...(tb?.querySelectorAll('thead th')??[])];
    const sp=a.querySelector(':scope>header>span');
    if(!tb||ths.length!==2||!/Títulos/.test(ths[1].textContent)){if(sp)sp.textContent=sp.textContent.replace(/\s*antes do jogo/i,'').trim();continue;}
    const tgt=pick(a),C=tgt?CAR.get(tgt):null;
    const rows=[...tb.tBodies[0].rows];
    for(const r of C?.rows??[]){
      const w=r.cells.a;if(!w)continue;const nm=w.textContent.trim();if(!nm||nm==='—')continue;
      let row=rows.find(x=>x.cells[0]?.textContent.trim()===nm);
      if(!row){row=document.createElement('tr');const td=w.cloneNode(true);td.removeAttribute('colspan');row.append(td);const n=document.createElement('td');n.className=ths[1].className||'c';n.innerHTML='<b>0</b>';row.append(n);rows.push(row);}
      const cell=row.cells[1],v=Number((cell.textContent.match(/\d+/)??['0'])[0])+1;
      if(cell.querySelector('b'))cell.querySelector('b').textContent=String(v);else cell.textContent=String(v);
    }
    rows.sort((x,y)=>Number((y.cells[1]?.textContent.match(/\d+/)??['0'])[0])-Number((x.cells[1]?.textContent.match(/\d+/)??['0'])[0]));
    tb.tBodies[0].append(...rows);
    if(sp)sp.textContent='Títulos';
  }
}
frFit=(prev=>function(...a){try{h95Merge();}catch(e){console.error(e);}return prev.apply(this,a);})(frFit);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
# o menu do continente abre as provas das seleções no separador «Jogos e resultados»
once("NT94.mode='comp';NT92V.k=k;NT92V.y=null;", "NT94.mode='comp';NT92V.k=k;NT92V.y=null;compView='comp';", 'nav-comp')
# título do treinador (base de treinadores reais)
once("Taça das Nações (seleção)", "Torneio de Montreux (seleção)", 'coach-title')

CSS = """
/* V5.95 · menus para a esquerda; provas das seleções */
.cn94{left:auto!important;right:0}
#app .fr87-bar>b+select+b{margin-left:14px}
#app .fr87-bar #nt95Year{min-width:110px}
.nt95-h{grid-template-columns:minmax(0,2fr) minmax(260px,1fr)}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V5.95 aplicado: provas das seleções como as outras competições, histórico numa só tabela, menus para a esquerda, Torneio de Montreux")
