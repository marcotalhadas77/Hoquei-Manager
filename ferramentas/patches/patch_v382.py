"""V3.82 · Mensagens por ler com outra cor; ao ler uma (clicar nela ou responder), o ecrã passa para a próxima por ler."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("(n.id>(state.newsNewFrom??Infinity)?' unread':'')", "(ixUnread(n)?' unread':'')", "unreadclass")

JS = r"""
// ===== V3.82 · Mensagens por ler =====
function ixUnread(n){
  const base=state?.newsReadBase;
  if(base==null||!n||!Number.isFinite(n.id)||n.id<=base)return false;
  return !(state.newsRead??[]).includes(n.id);
}
function ixMarkRead(id){
  if(!state||!Number.isFinite(id))return;
  const r=state.newsRead??=[];
  if(!r.includes(id))r.push(id);
  const alive=new Set((state.dailyNews??[]).map(n=>n.id));
  state.newsRead=r.filter(x=>alive.has(x));
}
function ixUnreadEls(){return [...document.querySelectorAll('.news-day:not(.news-tasks) .news-item.unread[data-nid]')];}
function ixScrollTo(el){if(!el)return;const y=el.getBoundingClientRect().top+scrollY-110;scrollTo({top:Math.max(0,y),behavior:'smooth'});}
// ao avançar o dia: desce até à primeira por ler
function ixShowUnread(){
  if(!state||state.match||state.matchSummary)return;
  if(tab!==tabs[0]||playerPageId!=null)return;
  const first=ixUnreadEls()[0];
  if(first)ixScrollTo(first);else scrollTo(0,0);
}
// ler uma mensagem: clicar nela (ou num botão dela) marca como lida e passa para a próxima por ler
window.addEventListener('click',e=>{
  if(!state||state.match)return;
  if(e.target.closest?.('[data-news-readall]')){
    e.preventDefault();e.stopImmediatePropagation();
    for(const n of state.dailyNews??[])if(ixUnread(n))ixMarkRead(n.id);
    commit();return;
  }
  const item=e.target.closest?.('.news-day:not(.news-tasks) .news-item[data-nid]');
  if(!item||!item.classList.contains('unread'))return;
  const id=Number(item.dataset.nid);
  const all=[...document.querySelectorAll('.news-day:not(.news-tasks) .news-item[data-nid]')].map(x=>Number(x.dataset.nid));
  const pos=all.indexOf(id);
  ixMarkRead(id);
  item.classList.remove('unread');
  const onButton=Boolean(e.target.closest('button,a,select,input'));
  const goNext=()=>{
    const els=ixUnreadEls();if(!els.length)return;
    const after=els.find(x=>all.indexOf(Number(x.dataset.nid))>pos);
    ixScrollTo(after??els[0]);
  };
  if(onButton)setTimeout(goNext,350);           // o botão faz a sua ação e depois passa à seguinte
  else{try{commit();}catch{}setTimeout(goNext,60);}
},true);
// primeira vez: as mensagens que já existiam contam como lidas
renderView=(prev=>function(){
  if(state&&state.newsReadBase==null){state.newsReadBase=state.newsSeq??0;state.newsRead=[];}
  prev();
  try{
    if(!state||state.match||tab!==tabs[0]||playerPageId!=null)return;
    const bar=document.querySelector('.daily-feed .bar'),n=ixUnreadEls().length;
    if(bar&&n&&!bar.querySelector('[data-news-readall]')){
      const b=document.createElement('button');b.type='button';b.className='news-readall';b.dataset.newsReadall='1';
      b.textContent='Marcar '+n+(n===1?' mensagem':' mensagens')+' como lida'+(n===1?'':'s');bar.append(b);
    }
  }catch(e){console.error(e);}
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.82 · mensagens por ler ===== */
.news-item.unread{background:linear-gradient(90deg,#ffd56e1f,#ffd56e08)!important;border-color:#ffd56e66!important;box-shadow:inset 4px 0 0 #ffd56e;cursor:pointer}
.news-item.unread>div>small::after{content:' · POR LER';color:#ffd56e;font-weight:800}
.news-item:not(.unread){opacity:.92}
.news-readall{margin-left:auto;font-size:.78rem;padding:6px 12px;border-radius:999px;border:1px solid #ffd56e66;background:#ffd56e14;color:#ffd56e;font-weight:700}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
