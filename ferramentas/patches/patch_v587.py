"""V5.87 · Fases e regras em todas as competições
(prévia `versoes/previa_fases_regras.html`; utilizador: «B, recomendado»; ideia: ecrã «Fases da competição»/«Regras específicas» do FM24).

- Separadores de cada competição: Classificação (ligas) ou Jogos e resultados (taças) · Fases e regras · Histórico.
- No primeiro separador, a lista «Fases» mostra uma fase de cada vez (fase regular, play-off, play-out, série 9.º × 10.º,
  fase final, Clausura/Apertura, paradas…); por omissão a primeira (a classificação). Antes estava tudo empilhado.
- As frases pequenas ao lado dos títulos («Os 8 primeiros vão ao play-off…») saem dali e passam para o painel de regras;
  por baixo das classificações fica só a legenda das cores.
- «Fases e regras»: diagrama das fases (caixas com setas, fase atual a dourado, fases jogadas apagadas, clicar abre a fase)
  com a data de início e de fim, e por baixo o painel de regras (estrutura, datas, pontos, equipas, desempate, vagas
  europeias, eliminatórias, subidas e descidas, regras de jogo).
Tudo é montado depois de a página estar desenhada (`fr87Apply`, chamado no `frFit`), a partir das secções que cada página
já tem, por isso vale para todas as ligas, taças, Europa, América e Mundo. Não muda nenhuma regra, data ou resultado.
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.87 · Fases e regras em todas as competições (separador próprio, lista «Fases», notas pequenas no painel de regras) =====
const FR87={rt:[],sel:{},sw:null,key:''};
const FR87_TABS=new Set(['Ligas','Taças','Europa-WSE','América-CPRS','World']);
const FR87_MAIN=new Set(['Classificação','Jornadas','Quadro da taça','Jogos e resultados','Ranking Nacional','Clubes apurados','Fase de liga']);
const FR87_RULES=new Set(['Sobre a taça','Sobre a competição']);
const FR87_KEEP=/^(Em disputa|Dia, hora e resultados)$/;
const FR87_DF=new Intl.DateTimeFormat('pt-PT',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
const FR87_GEN={top:'Sobe ou passa à fase seguinte',po:'Play-off ou eliminatória',down:'Zona de descida'};
const FR87_LEG={0:{top:'Play-off do título',down:'Descem à 2.ª Divisão'},1:{top:'Play-off do título',down:'Descem à OK Liga Plata'},
  2:{po:'Superliga da próxima época',down:'Descem à Serie A2'},4:{top:'Quartos de final do play-off',po:'Pré-eliminatória do play-off',down:'Play-out'},
  18:{po:'Play-off do título'},48:{po:'Superliga da próxima época'},49:{po:'Campeonato Argentino'},
  3:{top:'Campeão de França',down:'Descem à Nationale 2'},5:{po:'Play-off do título'},6:{top:'Diretos às meias-finais do play-off',po:'Quartos de final do play-off',down:'Desce à 2. Bundesliga'},
  7:{top:'Campeão',down:'Desce'},21:{po:'Final do Nacional USARS'},
  23:{top:'Sobe à OK Liga',po:'Eliminatória de subida',down:'Descem à OK Liga Bronce'},24:{top:'Sobe à OK Liga',po:'Eliminatória de subida',down:'Descem à OK Liga Bronce'},
  25:{top:'Sobe à OK Liga Plata',po:'Eliminatória de subida'},26:{top:'Sobe à OK Liga Plata',po:'Eliminatória de subida'},
  27:{top:'Play-off de subida',down:'Play-out'},28:{top:'Play-off de subida',down:'Play-out'},
  35:{top:'Sobem à Nationale 1',down:'Descem à Nationale 3'},51:{po:'Play-off da NLB'}};
for(const g of [29,30,31,32,33,34])FR87_LEG[g]={top:'Final Six'};
for(const g of [36,37,38,39,40])FR87_LEG[g]={top:'Fase final'};
document.head.insertAdjacentHTML('beforeend','<style>'+
  '#app .fr87-bar{display:flex;align-items:center;gap:12px;margin:0 0 10px}'+
  '#app .fr87-bar>b{color:#ffd56e;font-weight:800;text-transform:uppercase;letter-spacing:.06em}'+
  '#app .fr87-bar select{min-width:260px;background:#1d2732;color:#e8ecf1;border:1px solid #31404f;border-radius:6px;padding:4px 10px;font:inherit;font-weight:600}'+
  '#app .fr87-leg{display:flex;flex-wrap:wrap;gap:6px 16px;margin:8px 2px 0;color:#9aa7b5;font-size:.85rem}'+
  '#app .fr87-leg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}'+
  '#app .fr87-flow{display:flex;flex-direction:column;gap:14px;padding:14px 6px 6px}'+
  '#app .fr87-row{display:flex;align-items:center;gap:14px}'+
  '#app .fr87-lab{flex:none;width:190px;color:#ffd56e;font-weight:700;text-transform:uppercase;letter-spacing:.04em;font-size:.85rem}'+
  '#app .fr87-chain{display:flex;align-items:center;flex-wrap:wrap;row-gap:10px}'+
  '#app .fr87-ph{border:1.5px solid #e8ecf1;border-radius:6px;padding:6px 16px;min-width:120px;text-align:center;font:inherit;font-weight:600;background:#10151c;color:#e8ecf1;cursor:pointer}'+
  '#app .fr87-ph small{display:block;color:#9aa7b5;font-weight:400;font-size:.85rem}'+
  '#app .fr87-ph.wide{min-width:320px}#app .fr87-ph:hover{background:#1d2732}'+
  '#app .fr87-ph.cur{border-color:#ffd56e;color:#ffd56e}#app .fr87-ph.done{opacity:.55}'+
  '#app .fr87-arr{flex:none;width:30px;height:2px;background:#6b7886;position:relative;margin:0 3px}'+
  '#app .fr87-arr:after{content:"";position:absolute;right:-2px;top:-5px;border:6px solid transparent;border-left-color:#6b7886}'+
  '#app .fr87-dates{display:flex;justify-content:space-between;border-top:1px solid #2a3440;margin-top:18px;padding-top:6px}'+
  '#app .fr87-dates small{display:block;color:#9aa7b5;font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;font-weight:700}'+
  '#app .fr87-dates b{font-size:1.1rem}#app .fr87-dates div+div{text-align:right}'+
  '#app .fr87-rules{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px 28px;padding:8px 4px}'+
  '#app .fr87-rules h4{margin:0 0 4px;color:#ffd56e;font-size:.85rem;text-transform:uppercase;letter-spacing:.06em}'+
  '#app .fr87-rules p{margin:0 0 3px}#app .fr87-rules .w2{grid-column:span 2}'+
  '</style>');
// --- jornadas e eliminatórias de cada página (para as datas e para abrir a ronda certa) ---
renderView=(prev=>function(...a){FR87.rt=[];return prev.apply(this,a);})(renderView);
resultTabs=(prev=>function(scope,entries,...a){
  const html=prev(scope,entries,...a);
  try{
    if(!Array.isArray(entries)||FR87.rt.length>400||typeof html!=='string')return html;
    let E=entries;const m=/^liga-(\d+)$/.exec(String(scope));
    if(m){const g=Number(m[1]);let n=0;try{n=ch63Is(g)?ch63N(g):ar69G(g)?ar69N(g):0;}catch{}
      if(n)E=entries.map((e,i)=>({...e,label:(i<n?'Clausura · J':'Apertura · J')+(i<n?i+1:i-n+1)}));}
    const i=FR87.rt.push({key:state.year+':'+scope,entries:E})-1;
    return '<i hidden data-rt87="'+i+'"></i>'+html;
  }catch(e){console.error(e);return html;}
})(resultTabs);
it59BracketSection=(prev=>function(k,...a){const h=prev(k,...a);return typeof h==='string'?h.replace('<section ','<section data-k87="'+k+'" '):h;})(it59BracketSection);
it59MLSection=(prev=>function(k,...a){const h=prev(k,...a);return typeof h==='string'?h.replace('<section ','<section data-k87="'+k+'" '):h;})(it59MLSection);
// --- datas ---
function fr87Day(g){try{const d=fixtureDay(g);return Number.isFinite(d)?d:null;}catch{return null;}}
function fr87U(x,y){return [x[0]==null?y[0]:y[0]==null?x[0]:Math.min(x[0],y[0]),x[1]==null?y[1]:y[1]==null?x[1]:Math.max(x[1],y[1])];}
function fr87Span(games){let r=[null,null];for(const g of games??[]){const d=fr87Day(g);if(d!=null)r=fr87U(r,[d,d]);}return r;}
function fr87NoteSpan(t){
  let r=[null,null];
  for(const m of String(t??'').matchAll(/\b(\d{2})\/(\d{2})(?:\/(\d{4}))?\b/g)){
    const d=Number(m[1]),mo=Number(m[2]);if(mo<1||mo>12||d<1||d>31)continue;
    const y=m[3]?Number(m[3]):mo>=8?state.year:state.year+1,x=Date.UTC(y,mo-1,d);r=fr87U(r,[x,x]);
  }
  return r;
}
function fr87SpecSpan(k,st){
  const sp=IT59_S[k]?.[st],L=sp?.DS??sp?.D??[];if(!L.length)return [null,null];
  const o=it59Get(k)??{y:state.year};return [it59D(L[0],o),it59D(L.at(-1),o)];
}
function fr87Kind(sp){return !sp?'':sp.t==='bo'?'à melhor de '+(2*sp.W-1):sp.t==='agg'?'a duas mãos':sp.t==='one'?'jogo único':'';}
// --- fases da página ---
function fr87Name(h){
  if(FR87_MAIN.has(h))return '';
  if(FR87_RULES.has(h))return null;
  if(/^(Grupo|Poule) \S+$/.test(h))return 'Fase de grupos';
  if(/^Zona \S+$/.test(h))return 'Fase de zonas';
  const i=h.indexOf(' · ');return i>0?h.slice(0,i):h;
}
function fr87MainName(h){return h==='Ranking Nacional'||h==='Clubes apurados'||h==='Fase de liga'?h:tab==='Ligas'?'Fase regular':'Eliminatórias';}
function fr87Recs(el){return [...el.querySelectorAll('[data-rt87]')].map(x=>FR87.rt[Number(x.dataset.rt87)]).filter(Boolean);}
function fr87Bracket(s){
  const k=s.dataset.k87,head=(s.querySelector(':scope>header>span')?.textContent??'').trim(),S=k?IT59_S[k]:null;
  let names=[...s.querySelectorAll('.po54-col>h4')].map(h=>h.textContent.trim());
  // play-off do título do Placard (V5.54) e da OK Liga (V5.55): fases e datas mesmo antes de o quadro existir
  let K=null;
  try{if(tab==='Ligas'&&head==='Play-off do título'&&!k){
    if(league===0)K={n:PO54_ST,D:PO54_D,W:PO54_W};
    else{const c=PL55.find(x=>x.g===league);if(c)K={n:PL55_ST,D:c.D,W:c.W};}
  }}catch{}
  if(!names.length&&S)names=S.map(x=>x.name);
  if(!names.length&&K)names=K.n.slice();
  if(!names.length)return {label:head,boxes:[{name:head,sp:fr87NoteSpan(s.dataset.fr87n),wide:true}]};
  const recs=fr87Recs(s);
  return {label:head,boxes:names.map((nm,st)=>{
    let sp=S?fr87SpecSpan(k,st):[null,null],go=null;
    if(K&&K.D[st]?.length){const sh=ld52Shift(state.year),L=K.D[st];sp=[Date.parse(L[0]+'T00:00:00Z')+sh,Date.parse(L.at(-1)+'T00:00:00Z')+sh];}
    for(const r of recs){const i=r.entries.findIndex(e=>e.label===nm);if(i>=0){sp=fr87U(sp,fr87Span(r.entries[i].games));go={k:r.key,i};}}
    return {name:nm,sp,go,kind:S?fr87Kind(S[st]):K?'à melhor de '+(2*K.W[st]-1):''};
  })};
}
// taças com datas próprias (V5.53/V5.55/V5.79): todas as rondas, mesmo as que ainda não foram sorteadas
const FR87_LD={por:['Regional · 1.ª eliminatória','Regional · 2.ª eliminatória','32 avos de final','16 avos de final','Oitavos de final','Quartos de final','Final Four · meias-finais','Final Four · final'],
  wc:['Oitavos de final','Oitavos de final','Quartos de final','Quartos de final','Final Four','Final Four'],esp:['Quartos de final','Meias-finais','Final']};
function fr87LdNames(c){
  if(c.k==='cl')return c.slots.length===12?[...Array(6).fill('Fase de liga'),'Play-in','Play-in','Final Eight','Final Eight','Final Eight','Final Eight']:
    c.slots.length===9?[...Array(6).fill('Fase de grupos'),'Quartos de final','Meias-finais','Final']:null;
  const n=FR87_LD[c.k];return n&&n.length===c.slots.length?n:null;
}
function fr87LdBoxes(cname){
  if(tab==='Ligas')return null;
  let c=null;try{c=LD53.find(x=>x.label===cname&&x.cup?.());}catch{}
  if(!c){
    // Elite Cup e Supertaças da abertura da época: dia 1 = 29/10
    try{const r=openingCupRules.find(x=>x.label===cname);if(!r)return null;
      const D=openingStageDays(r,state.year),N=[['Final'],['Meias-finais','Final'],['Quartos de final','Meias-finais','Final']][D.length-1];if(!N)return null;
      return D.map((d,i)=>{const t=Date.UTC(state.year,9,28+d);return {name:N[i],sp:[t,t],n:1,kind:'jogo único'};});
    }catch{return null;}
  }
  const names=fr87LdNames(c);if(!names)return null;
  const sh=ld52Shift(state.year),out=[];
  names.forEach((nm,i)=>{
    const t=Date.parse(c.d[i]+'T00:00:00Z')+sh,sp=[t,c.k==='esp'&&i===0?t+86400000:t],l=out.at(-1);
    if(l&&l.name===nm){l.sp=fr87U(l.sp,sp);l.n++;}else out.push({name:nm,sp,n:1,kind:nm==='Play-in'||c.k==='wc'&&/Oitavos|Quartos/.test(nm)?'a duas mãos':''});
  });
  for(const b of out)if(b.name==='Fase de liga'||b.name==='Fase de grupos'){b.j=true;}
  return out;
}
function fr87Rows(p){
  const rows=[];
  if(p.sw.length){
    const recs=p.secs.flatMap(fr87Recs);
    rows.push({boxes:p.sw.map((b,j)=>{
      const t=b.textContent.trim(),w=t.split(' ')[0];let sp=[null,null],n=0;
      for(const r of recs)for(const e of r.entries)if(String(e.label).startsWith(w+' · ')){sp=fr87U(sp,fr87Span(e.games));n++;}
      try{if(b.dataset.co71){const P=CO71_P.find(x=>x.n===Number(b.dataset.co71));if(P)sp=[it59D(P.d[0],{y:state.year}),it59D(P.d.at(-1),{y:state.year})];}}catch{}
      return {name:t,sp,n,sw:j};
    })});
    return rows;
  }
  const J={name:p.name,sp:[null,null],n:0,wide:true,go:null},runs=[];
  for(const s of p.secs){
    if(s.classList.contains('po54')||s.querySelector('.po54-grid')){rows.push(fr87Bracket(s));continue;}
    const k=s.dataset.k87;
    try{if(k&&IT59_ML[k]){const D=IT59_ML[k].D,o=it59Get(k)??{y:state.year};J.sp=fr87U(J.sp,[it59D(D[0],o),it59D(D.at(-1),o)]);}}catch{}
    for(const r of fr87Recs(s)){
      let last=null,nj=0;
      r.entries.forEach((e,i)=>{
        const lb=String(e.label??''),sp=fr87Span(e.games);
        if(/^(J|Jornada )\d+$/.test(lb)){J.sp=fr87U(J.sp,sp);nj++;if(!J.go)J.go={k:r.key,i};last=null;return;}
        const m=/^(.*) · (J|Jornada )\d+$/.exec(lb),base=m?m[1]:lb;
        if(last&&last.name===base){last.sp=fr87U(last.sp,sp);last.n++;return;}
        runs.push(last={name:base,sp,n:1,go:{k:r.key,i},j:!!m});
      });
      J.n=Math.max(J.n,nj);
    }
  }
  let first=(J.n||J.sp[0]!=null&&!runs.length?[J]:[]).concat(runs);
  const LB=p.main?fr87LdBoxes(FR87.cname):null;
  if(LB){
    const all=[J,...runs].filter(b=>b.go);
    for(const b of LB){const m=all.find(r=>r.name===b.name||String(r.name).startsWith(b.name)||b.name.startsWith(String(r.name))&&r!==J||r===J&&b.j);if(m){b.go=m.go;if(m!==J)b.sp=fr87U(b.sp,m.sp);}}
    first=LB;
  }
  try{if(!first.length&&!rows.length&&tab==='World'&&p.main&&FR87.nph===1&&Array.isArray(MW82_D?.d)){
    const D=MW82_D.d.map(x=>it59D(x,{y:state.year}));
    first=[{name:'Fase de grupos',sp:[D[0],D[2]],kind:'2 grupos de 4'},{name:'Meias-finais',sp:[D[3],D[3]],kind:'jogo único'},{name:'Finais',sp:[D[4],D[4]],kind:'1.º ao 8.º lugar'}];
  }}catch{}
  if(first.length)rows.unshift({boxes:first});
  if(!rows.length)rows.push({boxes:[{name:p.name,sp:p.secs.reduce((a,s)=>fr87U(a,fr87NoteSpan(s.dataset.fr87n)),[null,null]),wide:true}]});
  return rows;
}
// --- regras ---
function fr87ND(){
  if(tab!=='Ligas')return false;
  try{if(DE62_ND.includes(league)&&de62On())return true;}catch{}
  try{if((league===5||league===51)&&sw74Active())return true;}catch{}
  return false;
}
function fr87Euro(){
  if(tab!=='Ligas'||![0,1,3,4,5,6,7].includes(league))return [];
  try{
    const Y=state.year+1,Q=w79Quotas(Y,state),c=standingCountry(league);if(!Array.isArray(Q))return [];
    const L=['WSE Champions League','WSE Cup','WSE Trophy'].map((n,k)=>{const v=Q[k]?.[c]??0;return v?v+(v===1?' equipa – ':' equipas – ')+n:'';}).filter(Boolean);
    if(!L.length)return [];
    return ['<b>Época '+Y+'/'+String(Y+1).slice(-2)+'</b>',...L,'Pela classificação final; as equipas B não contam.'];
  }catch(e){return [];}
}
function fr87Rules(x){
  const B=[],add=(t,lines,w)=>{lines=[...new Set(lines.filter(Boolean))];if(lines.length)B.push('<div class="fr87-b'+(w?' w2':'')+'"><h4>'+t+'</h4>'+lines.map(l=>'<p>'+l+'</p>').join('')+'</div>');};
  const est=[],sub=[],intl=[],elim=[];
  if(x.N)est.push('Fase regular: '+x.N+' equipas'+(x.V?', a '+(x.V===1?'uma volta':x.V+' voltas'):'')+(x.J?' ('+x.J+' jornadas)':'')+'.');
  for(const n of x.notes)for(const s0 of n.t.split(/(?<=[.!])\s+(?=[A-ZÀ-Ý0-9«(])/)){
    const s=s0.trim();if(!s)continue;const pre=n.lab?'<b>'+esc(n.lab)+'</b> — ':'';
    if(/(desce|descem|sobe |sobem|descida|subida|subir|descer)/i.test(s))sub.push(esc(s));
    else if(/(Liga dos Campeões|WSE|Champions|Pan-Americano|Sul-Americano|Mundial de Clubes|Superliga|Campeonato Argentino|Copa do Brasil)/i.test(s))intl.push(pre+esc(s));
    else if(/(prolongamento|penáltis|melhor de|duas mãos|jogo único|num só jogo|em casa d|agregado|mãos)/i.test(s))elim.push(pre+esc(s));
    else est.push(pre+esc(s));
  }
  add('Estrutura',est.concat(x.descr),true);
  add('Datas',[x.sp[0]!=null?'Início: '+FR87_DF.format(x.sp[0]):'',x.sp[1]!=null?'Fim: '+FR87_DF.format(x.sp[1]):'']);
  if(x.table)add('Pontos',x.nd?['Vitória – 3','Vitória no prolongamento ou nos penáltis – 2','Derrota no prolongamento ou nos penáltis – 1','Derrota – 0']:['Vitória – 3','Empate – 1','Derrota – 0']);
  if(x.teams)add('Número de equipas',[String(x.teams)]);
  if(x.J)add('Jogos',[x.J+' jornadas'+(x.N?' na fase regular':'')]);
  if(x.table&&!x.noTie)add('Critérios de desempate',['1. Pontos','2. Diferença de golos','3. Golos marcados']);
  add('Vagas europeias',x.euro);
  add('Apuramento para outras provas',intl);
  const kinds=x.ks.map(k=>{const S=IT59_S[k];return S?.length?S.map(sp=>sp.name+': '+fr87Kind(sp)).join(' · '):'';});
  const bo=x.ks.some(k=>(IT59_S[k]??[]).some(sp=>sp.t==='bo'));
  add('Eliminatórias',elim.concat(kinds,x.ko?['Jogo único empatado: prolongamento e, se continuar empatado, penáltis.']:[],bo?['Nas séries «à melhor de», cada jogo tem sempre vencedor.']:[]),true);
  add('Subidas e descidas',sub);
  add('Regras de jogo',['2 partes de 25 minutos',x.nd?'Sem empates: prolongamento e, se for preciso, penáltis':'',
    'Cartão azul: 2 minutos com menos um, sem substituir; o 3.º azul do mesmo jogador é vermelho',
    '2.º amarelo: expulso, sem castigo no jogo seguinte','Vermelho direto: expulso e 1 jogo de castigo, cumprido nesta competição'],true);
  return '<div class="fr87-rules">'+B.join('')+'</div>';
}
// --- montar a página ---
function fr87Box(b,pi,T){
  const st=b.st??'',sp=b.sp,dd=t=>calendarFormat.format(t).slice(0,5);
  const date=sp[0]==null?'':sp[0]===sp[1]||sp[1]==null?dd(sp[0]):dd(sp[0])+' – '+dd(sp[1]);
  const sub=[date+(b.n>1&&(b.wide||b.j||b.sw!=null)?' · '+b.n+' jornadas':''),b.kind].filter(Boolean);
  return '<button type="button" class="fr87-ph'+(b.wide?' wide':'')+(st?' '+st:'')+'" data-fr87-p="'+pi+'" data-fr87-k="'+esc(b.go?.k??'')+'" data-fr87-i="'+(b.go?.i??'')+'" data-fr87-s="'+(b.sw??'')+'">'+
    esc(b.name)+sub.map(t=>'<small>'+esc(t)+'</small>').join('')+'</button>';
}
function fr87Legend(t,ov){
  const has=['top','po','down'].filter(z=>t.querySelector('tr.z-'+z));if(!has.length)return;
  const col={top:'#2f9a5d',po:'#b8892c',down:'#d2443b'},d=document.createElement('div');d.className='fr87-leg';
  d.innerHTML=has.map(z=>'<span><i style="background:'+col[z]+'"></i>'+esc(ov?.[z]??FR87_GEN[z])+'</span>').join('');
  (t.closest('.scroll')??t).after(d);
}
function fr87Apply(){
  if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary||!FR87_TABS.has(tab))return;
  const c=document.querySelector('#app .app-content');if(!c)return;
  const cs=c.querySelector(':scope>.comp-switch');if(!cs||cs.dataset.fr87)return;
  cs.dataset.fr87='1';
  if(!['comp','hist','fr'].includes(compView))compView='comp';
  const b0=cs.querySelector('[data-comp-view="comp"]');
  if(b0){b0.textContent=tab==='Ligas'?'Classificação':'Jogos e resultados';
    const fb=document.createElement('button');fb.dataset.compView='fr';fb.textContent='Fases e regras';
    b0.classList.toggle('on',compView==='comp');if(compView==='fr')fb.className='on';b0.after(fb);}
  if(compView==='hist')return;
  const hero=c.querySelector(':scope>.comp-hero');
  const cname=(hero?.querySelector('h2')?.textContent??'').trim();
  const key=FR87.key=tab+'|'+cname,T=state.today;FR87.cname=cname;
  // secções → fases
  const phases=[],descr=[],notes=[],ks=[];let sticky=null;
  const all=[...c.querySelectorAll('section.fx-month')].filter(s=>!s.parentElement.closest('section.fx-month'));
  for(const s of all){
    const h=(s.querySelector(':scope>header>span')?.textContent??'').trim();if(!h)continue;
    const n=fr87Name(h);
    if(n===null){const t=s.querySelector('.comp-text')??s;descr.push(...[...t.querySelectorAll(':scope>p')].map(p=>p.innerHTML));s.dataset.fr87r='1';continue;}
    let p=sticky;
    if(!p&&n===''){p=phases.find(x=>x.main);if(!p&&phases.length===1)(p=phases[0]).main=true;if(!p)phases.push(p={name:fr87MainName(h),main:true,secs:[]});}
    if(!p&&/lugar$/.test(n)&&/lugar(es)?$/.test(phases.at(-1)?.name??'')){p=phases.at(-1);p.name='Jogos pelos lugares';}
    if(!p&&phases.at(-1)?.name===n)p=phases.at(-1);
    if(!p)phases.push(p={name:n,secs:[]});
    if(n==='Paradas')sticky=p;
    p.secs.push(s);
    if(s.dataset.k87&&!ks.includes(s.dataset.k87))ks.push(s.dataset.k87);
    const sm=s.querySelector(':scope>header>small'),t=(sm?.textContent??'').trim();
    if(t&&!FR87_KEEP.test(t)){s.dataset.fr87n=t;notes.push({t,lab:h==='Classificação'?'':h});sm.remove();}
  }
  for(const p of c.querySelectorAll(':scope>p.fx-empty'))if(p.textContent.length>140){descr.push(p.innerHTML);p.dataset.fr87r='1';}
  for(const p of phases)p.sw=p.secs.flatMap(s=>[...s.querySelectorAll('.fx-switch button')]).filter(b=>!b.closest('.comp-switch'));
  // caixas das fases e estado (jogada / atual / por jogar)
  FR87.nph=phases.length;
  for(const p of phases)p.rows=fr87Rows(p);
  const boxes=phases.flatMap(p=>p.rows.flatMap(r=>r.boxes));
  let span=[null,null];for(const b of boxes){span=fr87U(span,b.sp);b.st=b.sp[1]!=null&&b.sp[1]<T?'done':b.sp[0]!=null&&b.sp[0]<=T&&T<=(b.sp[1]??b.sp[0])?'cur':'';}
  if(!boxes.some(b=>b.st==='cur')){const nx=boxes.filter(b=>b.sp[0]!=null&&b.sp[0]>T).sort((a,b)=>a.sp[0]-b.sp[0])[0];if(nx)nx.st='cur';}
  const main=phases.find(p=>p.main);
  let N=0,J=0,V=0;
  if(tab==='Ligas'&&main){
    try{N=groupTeams(league).length;}catch{}
    J=main.rows[0]?.boxes.find(b=>b.wide&&b.name===main.name)?.n??0;
    if(N>1&&J&&!main.sw.length&&league!==17&&league!==19){const per=N%2?N:N-1,v=J/per;if(Number.isInteger(v)&&v>=1&&v<=4)V=v;}
  }
  if(compView==='fr'){
    for(const el of [...c.children])if(el!==cs&&el!==hero&&!el.matches('.fx-round-bar'))el.hidden=true;
    const showLab=phases.length>1||phases.some(p=>p.rows.length>1);
    const lab=(p,r,ri)=>{const t=ri===0||!r.label?p.name:r.label;return r.boxes.length===1&&r.boxes[0].name===t?'':t;};
    const flow=phases.map((p,pi)=>p.rows.map((r,ri)=>'<div class="fr87-row">'+(showLab?'<span class="fr87-lab">'+esc(lab(p,r,ri))+'</span>':'')+
      '<div class="fr87-chain">'+r.boxes.map(b=>fr87Box(b,pi,T)).join('<span class="fr87-arr"></span>')+'</div></div>').join('')).join('');
    const dates=span[0]==null?'':'<div class="fr87-dates"><div><small>Data de início</small><b>'+FR87_DF.format(span[0])+'</b></div><div><small>Data de fim</small><b>'+FR87_DF.format(span[1]??span[0])+'</b></div></div>';
    const teams=tab==='Ligas'?N:new Set(phases.flatMap(p=>p.secs.flatMap(fr87Recs)).flatMap(r=>r.entries.flatMap(e=>(e.games??[]).flatMap(g=>[g.home,g.away]))).filter(id=>id!=null)).size;
    const hasTable=phases.some(p=>p.secs.some(s=>s.querySelector('table.fx-table th:last-child')?.textContent==='Pts'));
    const rules=fr87Rules({N,J,V,notes,descr,sp:span,table:hasTable,nd:fr87ND(),teams,noTie:tab==='Ligas'&&league===19,euro:fr87Euro(),ks,
      ko:tab!=='Ligas'||ks.some(k=>(IT59_S[k]??[]).some(sp=>sp.t==='one'))});
    const html=(phases.length?'<section class="fx-month fr87"><header><span>Fases da competição</span></header><div class="fr87-flow">'+flow+'</div>'+dates+'</section>':'')+
      '<section class="fx-month fr87"><header><span>Regras · '+esc(cname)+'</span></header>'+rules+'</section>';
    const wrap=document.createElement('div');wrap.innerHTML=html;
    const at=hero??cs;at.after(...wrap.children);
    return;
  }
  // primeiro separador: uma fase de cada vez
  for(const el of c.querySelectorAll('[data-fr87r]'))el.hidden=true;
  const opts=[];
  phases.forEach((p,pi)=>{if(p.sw.length)p.sw.forEach((b,j)=>opts.push({v:pi+':'+j,t:b.textContent.trim(),pi,on:b.classList.contains('on')}));else opts.push({v:String(pi),t:p.name,pi});});
  let sel=FR87.sel[key]??0;if(!phases[sel])sel=0;
  if(FR87.sw&&FR87.sw.p===sel){const b=phases[sel]?.sw[FR87.sw.j];FR87.sw=null;if(b&&!b.classList.contains('on'))setTimeout(()=>b.click(),0);}
  if(opts.length>1){
    phases.forEach((p,pi)=>p.secs.forEach(s=>{s.hidden=pi!==sel;}));
    for(const p of phases)for(const b of p.sw)b.closest('.fx-switch').hidden=true;
    for(const g of c.querySelectorAll('.comp-grid,.comp-groups'))g.hidden=![...g.querySelectorAll(':scope>section')].some(s=>!s.hidden);
    const cur=opts.find(o=>o.pi===sel&&(o.on||!o.v.includes(':')))??opts.find(o=>o.pi===sel);
    const bar=document.createElement('div');bar.className='fr87-bar';
    bar.innerHTML='<b>Fases</b><select id="fr87Phase" aria-label="Fases">'+opts.map(o=>'<option value="'+o.v+'"'+(o===cur?' selected':'')+'>'+esc(o.t)+'</option>').join('')+'</select>';
    (hero??cs).after(bar);
  }
  // classificação: número de equipas e jornadas no título; só a legenda das cores por baixo
  if(tab==='Ligas'&&main&&N){const s=main.secs.find(x=>x.querySelector(':scope>header>span')?.textContent.trim()==='Classificação');
    const hd=s?.querySelector(':scope>header');if(hd&&!hd.querySelector('small')){const sm=document.createElement('small');sm.textContent=N+' equipas'+(J?' · '+J+' jornadas':'');hd.append(sm);}}
  const sw=main?.sw.find(b=>b.classList.contains('on'))?.textContent??'';
  const ov=tab==='Ligas'?(main?.sw.length&&!/Tabela do ano/.test(sw)?{top:'1.º lugar',po:'Meias-finais do torneio'}:FR87_LEG[league]):null;
  phases.forEach(p=>p.secs.forEach(s=>{if(!s.hidden)for(const t of s.querySelectorAll('table.fx-table'))fr87Legend(t,p.main?ov:null);}));
}
frFit=(prev=>function(...a){try{fr87Apply();}catch(e){console.error(e);}return prev.apply(this,a);})(frFit);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-fr87-p]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  try{
    const p=Number(b.dataset.fr87P),k=b.dataset.fr87K,i=b.dataset.fr87I,s=b.dataset.fr87S;
    FR87.sel[FR87.key]=p;
    if(k&&i!=='')resultSelections.set(k,Number(i));
    FR87.sw=s!==''?{p,j:Number(s)}:null;
    compView='comp';render();
  }catch(err){console.error(err);}
},true);
document.addEventListener('change',e=>{
  const t=e.target;if(t?.id!=='fr87Phase')return;
  e.stopPropagation();
  try{const [p,s]=t.value.split(':');FR87.sel[FR87.key]=Number(p);FR87.sw=s!=null?{p:Number(p),j:Number(s)}:null;render();}catch(err){console.error(err);}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.87 aplicado: fases e regras em todas as competições")
