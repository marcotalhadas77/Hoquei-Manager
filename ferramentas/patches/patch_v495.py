"""V4.95 · Tudo sem descer, parte 2 (pedido do utilizador):
- As listas de jogos e resultados das competições («Jogos e resultados», Liga dos Campeões, WSE Cup, América, taças)
  também descem dentro da sua caixa quando o ecrã não chega.
- Ecrãs com várias caixas empilhadas (Seleções, Internacional, perfil do jogador, ligas…) que ainda não cabem passam a
  duas colunas, lado a lado; se as duas colunas não ajudarem (ou alguma tabela não couber), fica como estava.
- Resumo depois do jogo: resultado sempre em cima e o resto em separadores (Estatísticas e fichas, Análise e comunicação
  social, Conferência de imprensa, Palestra, Jogada a jogada); o que está por responder aparece primeiro, marcado com «•».
- Tudo isto é feito sozinho em cada ecrã, por isso também serve para fases da época em que as listas crescem."""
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
// ===== V4.95 · Tudo sem descer (parte 2): listas de jogos com barra própria e duas colunas quando não cabe =====
frFit=function(){
  try{
    const c=document.querySelector('#app .app-content');if(!c||!FR493())return;
    const over=()=>c.scrollHeight-c.clientHeight;
    const SEL='.scroll,.vs-obj,.fx-round-games,.of-list,.ix-pm';
    const boxesOf=()=>[...c.querySelectorAll(SEL+',[data-frs]')].filter(b=>!b.closest('.tq-ov,.tk-overlay')&&!b.parentElement.closest(SEL));
    // volta ao estado sem ajustes
    for(const b of c.querySelectorAll('[data-fr]')){b.style.maxHeight='';b.style.overflowY='';delete b.dataset.fr;}
    for(const b of c.querySelectorAll('[data-frs]'))delete b.dataset.frs;
    for(const w of c.querySelectorAll('.fr-colwrap')){while(w.firstChild)w.before(w.firstChild);w.remove();}
    if(over()<=0)return;
    // duas ou mais listas grandes: separadores, uma de cada vez
    const secs=[...new Set(boxesOf().filter(b=>b.getBoundingClientRect().height>300).map(b=>b.closest('section')).filter(Boolean))];
    if(secs.length>=2&&!c.querySelector('.fr-tabs')){
      const k=frKey();FRT[k]??=0;const bar=document.createElement('div');bar.className='fx-switch vs-switch fr-tabs';
      secs.forEach((s,i)=>{const b=document.createElement('button');b.type='button';b.textContent=(s.querySelector('header span,h2,h3')?.textContent??'Lista '+(i+1)).trim();
        if(i===FRT[k])b.className='on';s.hidden=i!==FRT[k];
        b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();FRT[k]=i;secs.forEach((q,j)=>q.hidden=j!==i);[...bar.children].forEach((x,j)=>x.classList.toggle('on',j===i));frFit();});bar.append(b);});
      secs[0].before(bar);if(over()<=0)return;
    }
    const shrink=()=>{for(let k=0;k<5&&over()>0;k++)shrink1();};
    const shrink1=()=>{
      let o=over();if(o<=0)return;
      const MIN=160,big=boxesOf().filter(b=>!b.closest('[hidden]')).map(b=>({b,h:b.getBoundingClientRect().height})).filter(x=>x.h>MIN+20);
      const room=big.reduce((s,x)=>s+(x.h-MIN),0);if(room<=0)return;
      for(const x of big){const cut=Math.min(x.h-MIN,Math.ceil((o+3)*(x.h-MIN)/room));x.b.style.maxHeight=(Math.floor(x.h-cut)-1)+'px';x.b.style.overflowY='auto';x.b.dataset.fr='1';}
    };
    shrink();if(over()<=0)return;
    // caixas altas sem lista própria (ex.: quadro da taça) também descem por dentro
    for(const sct of c.querySelectorAll('section.fx-month,section.panel'))if(!sct.hidden&&sct.getBoundingClientRect().height>420&&!sct.querySelector(SEL)&&!sct.closest(SEL))sct.dataset.frs='1';
    shrink();if(over()<=0)return;
    // ainda não cabe: as caixas (menos o cabeçalho) passam a duas colunas
    const root=c.children.length===1&&c.firstElementChild.children.length>2?c.firstElementChild:c;
    const kids=[...root.children].filter(x=>!x.hidden&&getComputedStyle(x).display!=='none');
    let head=0;while(head<kids.length&&(/fx-hero|hero|match-banner|comp-hero|fx-switch|mk-nav|sq-sub/.test(kids[head].className)||kids[head].tagName==='NAV'))head++;
    const flow=kids.slice(head).filter(x=>!x.classList.contains('fr-tabs'));
    if(flow.length<2||root.querySelector('.fr-tabs'))return;
    const before=over();
    for(const b of c.querySelectorAll('[data-fr]')){b.style.maxHeight='';b.style.overflowY='';delete b.dataset.fr;}
    const w=document.createElement('div');w.className='fr-colwrap';flow[0].before(w);for(const x of flow)w.append(x);
    shrink();
    const wide=[...w.querySelectorAll('table,.scroll')].some(t=>t.scrollWidth>t.clientWidth+4&&!t.classList.contains('scroll'))||w.scrollWidth>w.clientWidth+4;
    if(wide||over()>=before){while(w.firstChild)w.before(w.firstChild);w.remove();for(const b of c.querySelectorAll('[data-fr]')){b.style.maxHeight='';b.style.overflowY='';delete b.dataset.fr;}shrink();}
  }catch(e){console.error(e);}
};

// resumo do jogo: o que vem depois do resultado fica em separadores (como no FM), cada um com barra própria
const SMV={sel:null,sum:null};
function smFit(){
  try{
    const app=document.getElementById('app'),sb=app?.querySelector(':scope>.match-scoreboard');if(!sb||!FR493()||app.querySelector(':scope>.sm-tabs'))return;
    if(SMV.sum!==state?.matchSummary){SMV.sum=state?.matchSummary;SMV.sel=null;}
    const kids=[...app.children];let st=kids.indexOf(sb)+1;if(kids[st]?.classList.contains('trophy-banner'))st++;
    const rest=kids.slice(st).filter(x=>x.offsetHeight>0);if(rest.length<2)return;
    const label=el=>{const c=el.className||'',h=(el.querySelector('h2,h3,header span')?.textContent??'').trim();
      if(/summary-overview/.test(c))return 'Estatísticas e fichas';if(/ix-press/.test(c))return 'Conferência de imprensa';if(/ix-talk/.test(c))return 'Palestra';
      if(/match-feed|pf-panel/.test(c))return 'Jogada a jogada';if(/media-grid/.test(c)||/coment/i.test(h))return 'Análise e comunicação social';return h||'Mais';};
    const groups=new Map();for(const el of rest){const l=label(el);if(!groups.has(l))groups.set(l,[]);groups.get(l).push(el);}
    const pendOf=l=>/Conferência|Palestra/.test(l)&&groups.get(l).some(e=>e.querySelector('.ix-opts button:not([disabled])'));
    const names=[...groups.keys()],pend=names.find(pendOf);
    if(!SMV.sel||!groups.has(SMV.sel))SMV.sel=pend??(groups.has('Estatísticas e fichas')?'Estatísticas e fichas':names[0]);
    const bar=document.createElement('div');bar.className='fx-switch vs-switch sm-tabs';
    const body=document.createElement('div');body.className='sm-body';
    const show=()=>{for(const [l,els] of groups)for(const e of els)e.hidden=l!==SMV.sel;[...bar.children].forEach(b=>b.classList.toggle('on',b.dataset.l===SMV.sel));body.scrollTop=0;};
    for(const l of names){const b=document.createElement('button');b.type='button';b.dataset.l=l;b.textContent=l+(pendOf(l)?' •':'');if(pendOf(l))b.classList.add('sm-pend');
      b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();SMV.sel=l;show();});bar.append(b);}
    rest[0].before(bar);bar.after(body);for(const el of rest)body.append(el);show();
    body.style.maxHeight=Math.max(240,Math.floor(app.getBoundingClientRect().bottom-body.getBoundingClientRect().top-4))+'px';
  }catch(e){console.error(e);}
}
renderView=(prev=>function(){prev();smFit();})(renderView);
"""
CSS = r"""
@media (min-width:1100px) and (min-height:600px){
  #app>.match-bug{margin-bottom:8px!important;padding-top:8px!important;padding-bottom:8px!important;row-gap:8px!important}
  #app>.match-bug .bug-comp{font-size:.74rem;line-height:1.2}
  #app>.match-scoreboard{padding-top:8px!important;padding-bottom:8px!important;margin-bottom:8px!important}
  #app>.trophy-banner{padding-top:8px!important;padding-bottom:8px!important;margin-bottom:8px!important}
  #app>.sm-tabs{margin:0 0 8px}
  #app>.sm-tabs .sm-pend{color:#ffd56e}
  #app>.sm-tabs .sm-pend.on{color:#1a1200}
  #app>.sm-body{overflow-y:auto;scrollbar-width:thin;scrollbar-color:#ffffff40 transparent;padding-right:6px}
  #app>.sm-body>*{margin-top:0}
}
/* ===== V4.95 · Duas colunas quando o ecrã não cabe ===== */
.fr-colwrap{column-count:2;column-gap:14px}
@media (min-width:1100px) and (min-height:600px){.pp-bottom{grid-template-columns:repeat(auto-fit,minmax(170px,1fr))!important}}
.fr-colwrap>*{break-inside:avoid;width:100%;box-sizing:border-box;margin-top:0!important;margin-bottom:12px!important}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
