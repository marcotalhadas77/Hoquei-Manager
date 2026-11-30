"""V4.14 · Caixa de correio sem repetições:
- se a proposta (ou a notícia à espera de resposta) já aparece na lista, a tarefa «1 proposta por um jogador teu» /
  «N notícias à espera da tua resposta» deixa de aparecer em «A fazer»; a própria mensagem fica marcada «Deve responder»;
- continua a bloquear o «Avançar dia» até responderes; «DEVE RESPONDER» abre a mensagem certa;
- «Ver propostas» numa mensagem também volta sozinho às mensagens depois de responderes."""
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
// ===== V4.14 · Sem tarefas repetidas na caixa de correio =====
function ibOfferNews(o){let r=null;for(const n of state.dailyNews??[])if(n.kind==='offer'&&n.pid===o.pid&&n.team===o.suitor&&n.day>=(o.day??0)-DAY)r=n;return r;}
function ibOpenOfferOf(n){try{return n?.kind==='offer'&&n.ofLink?ofOpenIn().find(o=>o.pid===n.pid&&o.suitor===n.team&&ibOfferNews(o)===n)??null:null;}catch{return null;}}
ibPending=(prev=>function(n){return prev(n)||Boolean(ibOpenOfferOf(n));})(ibPending);
function ibVisibleNews(){
  return (state.dailyNews??[]).filter(n=>newsFilter==='all'||(newsFilter==='mine'?n.mine:newsFilter==='injury'?['injury','return'].includes(n.kind):n.kind===newsFilter))
    .filter(n=>state.today-n.day<=ibDays*calendarDay);
}
const ibAllTasks=ibTasks;
ibTasks=function(){
  const all=ibAllTasks();
  try{
    const vis=new Set(ibVisibleNews().map(n=>n.id));
    return all.filter(t=>{
      if(t.target==='offers')return !ofOpenIn().every(o=>{const n=ibOfferNews(o);return n&&vis.has(n.id);});
      if(t.target==='news')return !openNews().every(n=>vis.has(n.id));
      return true;
    });
  }catch(e){console.error(e);return all;}
};
ibBlockers=function(){if(window.__ibBypass||(typeof unemp==='function'&&unemp()))return [];return ibAllTasks().filter(IB_BLOCK);};
// voltar às mensagens: conta com todas as tarefas (também as que não aparecem na lista)
ibBackCheck=function(){
  const B=ibBack;if(!B||!state)return;
  if(state.match||state.matchSummary){ibBack=null;return;}
  if(tab!==B.tab){ibBack=null;return;}
  if(ibAllTasks().some(x=>x.text===B.text&&x.target===B.target))return;
  const modal=()=>[typeof rnOpen!=='undefined'?rnOpen:null,typeof tnOpen!=='undefined'?tnOpen:null,typeof lnAsk!=='undefined'?lnAsk:null,typeof ixOpen!=='undefined'?ixOpen:null].some(x=>x!=null);
  if(modal())return;
  ibBack=null;
  setTimeout(()=>{
    if(!state||state.match||state.matchSummary||modal())return;
    tab=tabs[0];playerPageId=null;ibSel=null;ibUserPick=false;render();scrollTo(0,0);
    const left=ibBlockers().length;
    message(left?'Feito. Ainda falta resolver '+left+(left===1?' coisa':' coisas')+' antes de avançar.':'Feito. De volta à caixa de correio.');
  },0);
};
// «Ver propostas» numa mensagem: depois de responder volta às mensagens
window.addEventListener('click',e=>{
  if(!state||state.match)return;
  if(!e.target.closest?.('[data-open-offers]'))return;
  setTimeout(()=>{try{const t=ibAllTasks().find(x=>x.target==='offers');if(t&&tab==='Mercado')ibBack={text:t.text,target:t.target,tab};}catch{}},0);
},true);
dailyFeed=(prev=>function(){return prev().split(' · <em>Responder</em>').join(' · <em class="ib-mustx">Deve responder</em>');})(dailyFeed);
// «DEVE RESPONDER»: abre a tarefa ou a própria mensagem que falta responder
dayAction=(prev=>function(...a){
  if(state&&!state.match&&!state.matchSummary&&!(typeof seasonOver==='function'&&seasonOver())){
    const b=ibBlockers();
    if(b.length){
      message('Antes de avançar tens de resolver: '+b.map(x=>x.text).join(' · ')+'.');
      tab=tabs[0];playerPageId=null;
      const t=b[0],shown=ibTasks(),i=shown.findIndex(x=>x.text===t.text&&x.target===t.target);
      let key=i>=0?'t'+i:null;
      if(!key&&t.target==='offers'){const o=ofOpenIn()[0],n=o&&ibOfferNews(o);if(n)key='n'+n.id;}
      if(!key&&t.target==='news'){const n=openNews()[0];if(n)key='n'+n.id;}
      ibSel=key;ibUserPick=true;render();scrollTo(0,0);
      return;
    }
  }
  return prev(...a);
})(dayAction);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.14 ===== */
.ib-item em.ib-mustx{color:#ff8f8f;font-style:normal;font-weight:800}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
