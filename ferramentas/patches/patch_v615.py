"""V6.15 · As 3 melhorias da 4.ª análise (prévia aprovada `versoes/previa_ecras_particulares_projecao.html`, «aprovo tudo»).
1. Ecrãs das competições: na vista com 2+ grupos/zonas visíveis as tabelas ficam lado a lado (`u615Layout`, grelha
   `.u615-g`; com 3+ colunas saem GM/GS); fase com uma tabela grande e a jornada → jornada ao lado da tabela quando a página
   desce; «Fases e regras» com as fases numa coluna à esquerda e as regras em 3 colunas (`.u615-fr`). Corre no início do
   `frFit` (depois do fr87/fr89, antes de encolher as listas); se a página ficar mais alta, desfaz.
2. Particulares dos outros clubes (`scheduleAiFriendlies` refeito): adversários até 800 km (primeiro fora da liga, senão da
   própria liga), os 6 mais perto sorteados; cada clube marca até 4 e aceita convites até 6; nunca o mesmo adversário duas
   vezes. Clube com menos de 2 particulares e ninguém a 800 km faz um estágio (`u615Camp`): 2–3 particulares em 4–6 dias na
   zona do clube mais perto (anfitriões até 300 km uns dos outros), só se a viagem custar até 15% do saldo; paga uma viagem e
   depois só hotel e refeições (`f.est`, 2 noites × 1 210 € entre jogos); notícia se for do teu país.
3. Finanças › Projeção: quem acaba contrato conta como renovado com +5% por época; as épocas seguintes usam as receitas e
   despesas da última época completa (na 1.ª época da carreira, o ritmo desta)."""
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


# ---------- 1 · ecrãs: gancho no início do frFit (antes de medir e encolher) ----------
once("    const c=document.querySelector('#app .app-content');if(!c||!FR493())return;\n    const over=()=>c.scrollHeight-c.clientHeight;\n    const SEL='.scroll,.vs-obj,.fx-round-games,.of-list,.ix-pm';",
     "    const c=document.querySelector('#app .app-content');if(!c||!FR493())return;\n    try{u615Layout(c);}catch(e){console.error(e);}\n    const over=()=>c.scrollHeight-c.clientHeight;\n    const SEL='.scroll,.vs-obj,.fx-round-games,.of-list,.ix-pm';", 'frfit')

# ---------- 2 · custo dos particulares em estágio ----------
once("  let cost=0;try{cost=journeyCost(travelBudget(f.away,gameVenue({home:f.home,away:f.away,label:'Jogo particular'})));}catch{}\n"
     "  if(cost&&state.finances[f.away])postFinance(state,f.away,'travel',-cost,'Deslocação · jogo particular em '+club(f.home));",
     "  let cost=0;\n"
     "  if(f.est&&f.est.i>0){cost=(f.est.n??2)*U615.night;if(state.finances[f.away]){postFinance(state,f.away,'hotel',-(f.est.n??2)*860,'Estágio · '+club(f.home));postFinance(state,f.away,'meals',-(f.est.n??2)*350,'Estágio · '+club(f.home));}}\n"
     "  else{try{cost=journeyCost(travelBudget(f.away,gameVenue({home:f.home,away:f.away,label:'Jogo particular'})));}catch{}\n"
     "  if(cost&&state.finances[f.away])postFinance(state,f.away,'travel',-cost,(f.est?'Deslocação · estágio em casa d':'Deslocação · jogo particular em ')+(f.est?(jrFem(f.home)?'a ':'o '):'')+club(f.home));}", 'custo')

# ---------- 3 · Projeção ----------
once("  const incF=inc/el*335,othF=oth/el*335;let s=endY;",
     "  let incF=inc/el*335,othF=oth/el*335;\n"
     "  if(F.py){incF=0;othF=0;for(const [t,v] of Object.entries(F.py)){if(F613_TRANSFER.has(t)||t==='payroll')continue;if(v>0)incF+=v;else othF+=-v;}}\n"
     "  let s=endY;", 'proj-ritmo')
once("    const wage=P.rows.filter(r=>r.p.contractEnd>=S||r.g==='out').reduce((a,r)=>a+r.pay,0)+(P.coach?.wage??0);",
     "    const wage=P.total*Math.pow(1.05,S-Y);", 'proj-sal')
once("'<p class=\"f613-hint\">Estimativa: receitas e despesas ao ritmo desta época, salários dos contratos assinados (quem acaba contrato deixa de contar, por isso os salários descem), sem compras, vendas nem renovações novas. O orçamento",
     "'<p class=\"f613-hint\">Estimativa: esta época ao ritmo de agora; as seguintes com as receitas e despesas da '+(F.py?'última época completa':'época atual')+' e quem acaba contrato renovado com +5% por época, sem compras nem vendas. O orçamento", 'proj-texto')

JS = r"""
// ===== V6.15 · Ecrãs das competições em colunas, particulares perto/estágios, Projeção com renovações =====
const U615={km:800,mine:4,max:6,campKm:300,campPct:.15,night:1210};
function u615Vis(el){return !el.hidden&&!el.closest('[hidden]')&&getComputedStyle(el).display!=='none';}
function u615Layout(c){
  if(!c.querySelector(':scope>.comp-hero,:scope>section.comp-hero'))return;
  const H=()=>c.scrollHeight;
  // «Fases e regras»: fases à esquerda, regras em 3 colunas
  const fr=[...c.querySelectorAll(':scope>section.fr87')].filter(u615Vis);
  if(fr.length===2&&fr[0].querySelector('.fr87-flow')&&fr[1].querySelector('.fr87-rules')&&!c.querySelector('.u615-fr')){
    const h0=H(),w=document.createElement('div');w.className='u615-fr';fr[0].before(w);w.append(fr[0],fr[1]);
    for(const ch of fr[0].querySelectorAll('.fr87-chain'))if(ch.querySelectorAll('.fr87-ph').length>=3)ch.classList.add('u615-2c');
    if(H()>h0){w.before(fr[0],fr[1]);w.remove();}
  }
  if(typeof compView!=='undefined'&&compView!=='comp')return;
  // grupos/zonas: secções seguidas, cada uma com uma tabela pequena → lado a lado
  if(!c.querySelector('.u615-g')){
    const isG=s=>s.matches('section.fx-month')&&!s.classList.contains('fr87')&&(()=>{const t=s.querySelector('table.fx-table');return t&&t.tBodies[0]&&t.tBodies[0].rows.length>=2&&t.tBodies[0].rows.length<=8;})();
    const runs=[];
    for(const box of [c,...c.querySelectorAll(':scope>.comp-grid')]){
      const kids=[...box.children].filter(u615Vis);let run=[];
      for(const k of kids){if(isG(k))run.push(k);else{if(run.length>=2)runs.push(run);run=[];}}
      if(run.length>=2)runs.push(run);
    }
    for(const R of runs){
      const inGrid=R[0].parentElement!==c,sib=inGrid?[...R[0].parentElement.children].filter(x=>!R.includes(x)):[];
      const h0=H(),n=R.length,cols=n<=4?n:3,w=document.createElement('div');
      w.className='u615-g c'+cols;w.style.gridTemplateColumns='repeat('+cols+',minmax(0,1fr))';R[0].before(w);w.append(...R);
      const hid=[];
      if(cols>=3)for(const t of w.querySelectorAll('table.fx-table')){
        const ix=[...(t.tHead?.rows[0]?.cells??[])].map((x,i)=>/^(GM|GS)$/i.test(x.textContent.trim())?i:-1).filter(i=>i>=0);
        for(const r of t.rows)for(const i of ix)if(r.cells[i]){r.cells[i].style.display='none';hid.push(r.cells[i]);}
      }
      if(inGrid){w.style.gridColumn='1/-1';sib.forEach(x=>{x.dataset.u615s=x.style.gridColumn;x.style.gridColumn='1/-1';});}
      if(H()>h0){w.before(...R);w.remove();hid.forEach(x=>x.style.display='');sib.forEach(x=>{x.style.gridColumn=x.dataset.u615s??'';delete x.dataset.u615s;});continue;}
      // ainda desce com muitos grupos: só as classificações (os jogos de cada grupo vêem-se ao escolher o grupo em «Fases»)
      if(c.scrollHeight>c.clientHeight&&R.length>=3){
        const rb=[...w.querySelectorAll(':scope>section>.fx-round-bar,:scope>section>.fx-round-games')];rb.forEach(x=>x.hidden=true);
        const n=document.createElement('p');n.className='u615-note';n.textContent='Para ver os jogos de um grupo, escolhe-o na lista «Fases».';w.after(n);
        if(!rb.length)n.remove();
      }
    }
  }
  // tabela grande numa secção e os jogos na secção seguinte: lado a lado quando a página desce
  if(c.scrollHeight>c.clientHeight&&!c.querySelector('.u615-side')){
    const kids=[...c.children].filter(u615Vis);
    for(let i=0;i+1<kids.length;i++){
      const A=kids[i],B=kids[i+1];
      if(!A.matches('section.fx-month')||!B.matches('section.fx-month'))continue;
      if((A.querySelector('table.fx-table tbody')?.rows.length??0)<8||B.querySelector('table')||!B.querySelector('.fx-round-games'))continue;
      const h0=H(),w=document.createElement('div');w.className='u615-side u615-side2';A.before(w);w.append(A,B);
      if(H()>=h0){w.before(A,B);w.remove();}else break;
    }
  }
  // uma tabela grande com a jornada por baixo: jornada ao lado quando a página desce
  if(c.scrollHeight>c.clientHeight&&!c.querySelector('.u615-side')){
    for(const s of [...c.querySelectorAll(':scope>section.fx-month')].filter(u615Vis)){
      const t=s.querySelector(':scope>.scroll'),rb=s.querySelector(':scope>.fx-round-bar');
      if(!t||!rb||(t.querySelector('tbody')?.rows.length??0)<8)continue;
      const ch=[...s.children],mid=ch.slice(ch.indexOf(t)+1,ch.indexOf(rb));if(ch.indexOf(rb)<ch.indexOf(t))continue;
      const h0=H(),w=document.createElement('div'),L=document.createElement('div');w.className='u615-side';
      t.before(w);L.append(t,...mid);w.append(L,rb);
      if(H()>=h0){w.before(t,...mid,rb);w.remove();}
    }
  }
}

// ----- particulares dos outros clubes: perto, 4 (até 6 com convites), sem repetir; estágio para quem está longe de todos -----
function u615Near(ids){
  const N=new Map(),gi=new Map();state.groups.forEach((g,i)=>g.forEach(id=>gi.set(id,i)));
  for(const a of ids){
    const L=travelLocations.get(a);if(!L)continue;const ca=clubContinent(clubs[a].country),lst=[];
    for(const b of ids){
      if(a===b||owningClub(a)===owningClub(b)||clubContinent(clubs[b].country)!==ca)continue;
      const M=travelLocations.get(b);if(!M)continue;const km=distanceBetween(L,M);
      lst.push({id:b,km,lg:gi.has(a)&&gi.get(a)===gi.get(b)});
    }
    lst.sort((x,y)=>x.km-y.km);N.set(a,lst);
  }
  return N;
}
function u615Camp(c,N,ctx){
  const {cnt,pairs,free,mk,start,days}=ctx,own=owningClub(state.team);
  const far=(N.get(c)??[]).filter(o=>!o.lg&&owningClub(o.id)!==own);if(!far.length)return;
  const hub=far[0],H=travelLocations.get(hub.id);
  const hosts=far.filter(o=>distanceBetween(H,travelLocations.get(o.id))<=U615.campKm&&(cnt.get(o.id)??0)<U615.max&&!pairs.has(Math.min(c,o.id)+'-'+Math.max(c,o.id)));
  if(!hosts.length)return;
  let trip=0;try{trip=journeyCost(travelBudget(c,gameVenue({home:hosts[0].id,away:c,label:'Jogo particular'})));}catch{return;}
  if(!(trip>0)||trip>U615.campPct*Math.max(0,trBal(c)))return;
  const pick=hosts.slice(0,3).sort(()=>Math.random()-.5),k=Math.min(pick.length,2+Math.floor(Math.random()*2));
  const H2=pick.slice(0,k);if(!H2.length)return;
  for(let t=0;t<12;t++){
    const span=(H2.length-1)*2;if(days<=span)return;
    const d0=start+Math.floor(Math.random()*(days-span))*DAY,ds=H2.map((_,i)=>d0+i*2*DAY);
    if(ds.some((d,i)=>!free(c,d)||!free(H2[i].id,d)))continue;
    H2.forEach((o,i)=>{mk(c,ds[i]);mk(o.id,ds[i]);pairs.add(Math.min(c,o.id)+'-'+Math.max(c,o.id));cnt.set(c,(cnt.get(c)??0)+1);cnt.set(o.id,(cnt.get(o.id)??0)+1);
      state.friendlies.push({day:ds[i],home:o.id,away:c,played:false,mine:false,est:{id:c,i,n:i?2:0}});});
    const nd=(H2.length-1)*2+2,dt=x=>new Date(x).toLocaleDateString('pt-PT',{day:'2-digit',month:'2-digit',timeZone:'UTC'});
    try{prjNews(c,'Estágio de pré-época: '+of41Art(c)+' vai estar '+nd+' dias fora, de '+dt(ds[0])+' a '+dt(ds[ds.length-1]+DAY)+', e joga particulares frente '+H2.map(o=>of41Ao(o.id)).join(H2.length>2?', ':' e ').replace(/, ([^,]*)$/,' e $1')+'.');}catch{}
    return;
  }
}
scheduleAiFriendlies=function(){
  state.friendlies??=[];
  if(state.friendlyYear===state.year)return;
  state.friendlyYear=state.year;
  state.friendlies=state.friendlies.filter(f=>f.mine||f.day>=Date.UTC(state.year,6,1));
  const start=state.today+6*DAY,end=Date.UTC(state.year,9,29)-7*DAY;
  if(end<=start)return;
  const days=Math.floor((end-start)/DAY),own=owningClub(state.team);
  const ids=clubs.map(c=>c.id).filter(id=>owningClub(id)!==own);
  const N=u615Near(ids),taken=new Map(),cnt=new Map(),pairs=new Set();
  const mk=(t,d)=>{const s=taken.get(t)??new Set();s.add(d);taken.set(t,s);};
  const free=(t,d)=>!taken.get(t)?.has(d);
  for(const f of state.friendlies){if(f.day<start)continue;mk(f.home,f.day);mk(f.away,f.day);}
  const order=ids.slice().sort(()=>Math.random()-.5);
  for(let round=0;round<U615.mine;round++)for(const c of order){
    if((cnt.get(c)??0)>=U615.mine)continue;
    const ok=o=>o.km<=U615.km&&(cnt.get(o.id)??0)<U615.max&&!pairs.has(Math.min(c,o.id)+'-'+Math.max(c,o.id));
    const L=N.get(c)??[];let pool=L.filter(o=>!o.lg&&ok(o));if(!pool.length)pool=L.filter(o=>o.lg&&ok(o));
    pool=pool.slice(0,6);if(!pool.length)continue;
    const opp=pool[Math.floor(Math.random()*pool.length)].id;
    let day=null;for(let t=0;t<8&&day==null;t++){const d=start+Math.floor(Math.random()*days)*DAY;if(free(c,d)&&free(opp,d))day=d;}
    if(day==null)continue;
    mk(c,day);mk(opp,day);pairs.add(Math.min(c,opp)+'-'+Math.max(c,opp));cnt.set(c,(cnt.get(c)??0)+1);cnt.set(opp,(cnt.get(opp)??0)+1);
    const home=Math.random()<.5?c:opp;
    state.friendlies.push({day,home,away:home===c?opp:c,played:false,mine:false});
  }
  const ctx={cnt,pairs,free,mk,start,days};
  for(const c of order){
    if((cnt.get(c)??0)>=2)continue;
    if((N.get(c)??[]).some(o=>o.km<=U615.km))continue;
    u615Camp(c,N,ctx);
  }
};
"""
CSS = """
.u615-g{display:grid;gap:10px;align-items:start;margin:0 0 10px}
.u615-g>section{margin:0!important;min-width:0}
.u615-g .fx-round-bar .fx-bug .fx-team strong{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.u615-side{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:14px;align-items:start}
.u615-side>.fx-round-bar{margin-top:0}
#app .u615-fr{display:grid;grid-template-columns:400px minmax(0,1fr);gap:10px;align-items:start}
#app .u615-fr .fr87-chain.u615-2c{display:grid;grid-template-columns:1fr 1fr;gap:6px}
#app .u615-fr .fr87-chain.u615-2c .fr87-arr{display:none}
.u615-side2>section{margin:0!important;min-width:0}
.u615-note{margin:0 0 8px;color:#9aa7b5}
#app .u615-fr>section{margin:0!important;min-width:0}
#app .u615-fr .fr87-flow{gap:10px;padding:8px 4px 4px}
#app .u615-fr .fr87-row{flex-direction:column;align-items:stretch;gap:6px}
#app .u615-fr .fr87-lab{width:auto}
#app .u615-fr .fr87-chain{flex-direction:column;align-items:stretch;flex-wrap:nowrap;row-gap:0}
#app .u615-fr .fr87-ph,#app .u615-fr .fr87-ph.wide{min-width:0;width:100%;padding:4px 10px}
#app .u615-fr .fr87-arr{width:2px;height:12px;margin:2px auto 6px}
#app .u615-fr .fr87-arr:after{right:auto;left:-5px;top:auto;bottom:-7px;border:6px solid transparent;border-top-color:#6b7886}
#app .u615-fr .fr87-dates{flex-direction:column;gap:4px;margin-top:10px}
#app .u615-fr .fr87-dates div+div{text-align:left}
#app .u615-fr .fr87-rules{display:block;column-count:3;column-gap:24px}
#app .u615-fr .fr87-rules .fr87-b{break-inside:avoid;margin-bottom:12px}
#app .u615-fr .fr87-ph small{font-size:.8rem}
#app .u615-fr .fr87-row{gap:4px}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.15 aplicado: ecrãs em colunas, particulares perto e estágios, Projeção com renovações")
