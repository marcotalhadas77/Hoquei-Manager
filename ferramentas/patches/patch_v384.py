"""V3.84 · Mensagens lidas saem do Portal: ao ler uma, ela desaparece e a seguinte sobe para o lugar dela.
Botão «Mostrar lidas» para as voltar a ver. Mensagens que ainda pedem resposta ficam sempre visíveis."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("else{try{commit();}catch{}setTimeout(goNext,60);}",
     "else{item.classList.add('ix-leaving');setTimeout(()=>{try{commit();}catch{}goNext();},240);}", "leave")
once("ixScrollTo(after??els[0]);", "ixKeepVisible(after??els[0]);", "keep")

JS = r"""
// ===== V3.84 · mensagens lidas saem do Portal =====
let ixShowRead=false;
function ixKeepVisible(el){
  if(!el)return;
  const r=el.getBoundingClientRect();
  if(r.top<90||r.bottom>innerHeight-20)ixScrollTo(el);
}
renderView=(prev=>function(){
  prev();
  try{
    if(!state||state.match||tab!==tabs[0]||playerPageId!=null)return;
    const feed=document.querySelector('.daily-feed');if(!feed)return;
    feed.classList.toggle('hide-read',!ixShowRead);
    let read=0,visible=0;
    for(const day of feed.querySelectorAll('.news-day:not(.news-tasks)')){
      let dayVisible=0;
      for(const it of day.querySelectorAll('.news-item')){
        const act=Boolean(it.querySelector('.news-actions button'));
        it.classList.toggle('has-act',act);
        if(it.classList.contains('unread')||act)dayVisible++;else read++;
      }
      day.classList.toggle('ix-empty',!dayVisible);
      visible+=dayVisible;
    }
    const bar=feed.querySelector('.bar');
    if(bar&&read&&!bar.querySelector('[data-news-showread]')){
      const b=document.createElement('button');b.type='button';b.className='news-readall news-showread';b.dataset.newsShowread='1';
      b.textContent=ixShowRead?'Esconder as lidas':'Mostrar as lidas ('+read+')';bar.append(b);
    }
    if(!ixShowRead&&!visible&&!feed.querySelector('.ix-allread')){
      const p=document.createElement('p');p.className='tb-empty ix-allread';p.textContent='Não há mensagens por ler. Carrega em «Avançar dia» para seguires o dia a dia do clube.';feed.append(p);
    }
  }catch(e){console.error(e);}
})(renderView);
window.addEventListener('click',e=>{
  if(!state||!e.target.closest?.('[data-news-showread]'))return;
  e.preventDefault();e.stopImmediatePropagation();
  ixShowRead=!ixShowRead;render();
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.84 ===== */
.daily-feed.hide-read .news-day:not(.news-tasks) .news-item:not(.unread):not(.has-act){display:none}
.daily-feed.hide-read .news-day.ix-empty{display:none}
.news-item.ix-leaving{opacity:0;transform:translateY(-8px);transition:opacity .22s,transform .22s}
.news-showread{margin-left:8px;border-color:#ffffff33!important;background:#ffffff0d!important;color:var(--text,#fff)!important}
.daily-feed .bar{flex-wrap:wrap;gap:8px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
