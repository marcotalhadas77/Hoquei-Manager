"""V4.93 · Tudo sem descer, parte 1: moldura fixa (pedido do utilizador: «quero tudo sem descer», monitor 1920×1080):
- A página inteira nunca desce: o cabeçalho (logótipo, datas, Avançar dia) e o menu da esquerda ficam sempre parados;
  só a zona do conteúdo tem barra própria quando um ecrã ainda é maior do que a janela (como no FM).
- A zona do conteúdo lembra-se de onde estava ao carregar num botão do mesmo ecrã (antes cada clique voltava ao topo da
  janela) e volta ao topo ao mudar de ecrã; os «ir para o topo» do jogo também a levam ao topo.
- A linha de mensagens («Tática atualizada.», «Jogo gravado…») passa a aparecer por cima, no canto de baixo, sem ocupar
  espaço.
- Só em janelas com pelo menos 1100×600 (em janelas pequenas fica como antes)."""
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
// ===== V4.93 · Moldura fixa: só a zona do conteúdo desce =====
const FR493=()=>matchMedia('(min-width:1100px) and (min-height:600px)').matches;
function frKey(){
  try{const c=document.querySelector('#app .app-content');
    return String(tab)+'|'+String(typeof playerPageId!=='undefined'?playerPageId:'')+'|'+(c?.querySelector('h2,h1')?.textContent??'').trim().slice(0,60);}catch{return '';}
}
// listas compridas (tabelas dentro de .scroll) encolhem e descem dentro da sua caixa até a página caber na janela
function frFit(){
  try{
    const c=document.querySelector('#app .app-content');if(!c||!FR493())return;
    const boxes=[...c.querySelectorAll('.scroll,.vs-obj')].filter(b=>!b.closest('.tq-ov,.tk-overlay'));
    boxes.forEach(b=>{if(b.dataset.fr){b.style.maxHeight='';b.style.overflowY='';delete b.dataset.fr;}});
    let over=c.scrollHeight-c.clientHeight;if(over<=0)return;
    // duas ou mais listas grandes no mesmo ecrã (ex.: Finanças): ficam em separadores, uma de cada vez
    const secs=[...new Set(boxes.filter(b=>b.getBoundingClientRect().height>300).map(b=>b.closest('section')).filter(Boolean))];
    if(secs.length>=2&&!c.querySelector('.fr-tabs')){
      const k=frKey();FRT[k]??=0;const bar=document.createElement('div');bar.className='fx-switch vs-switch fr-tabs';
      secs.forEach((s,i)=>{const b=document.createElement('button');b.type='button';b.textContent=(s.querySelector('header span,h2,h3')?.textContent??'Lista '+(i+1)).trim();
        if(i===FRT[k])b.className='on';s.hidden=i!==FRT[k];
        b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();FRT[k]=i;secs.forEach((q,j)=>q.hidden=j!==i);[...bar.children].forEach((x,j)=>x.classList.toggle('on',j===i));frFit();});bar.append(b);});
      secs[0].before(bar);over=c.scrollHeight-c.clientHeight;if(over<=0)return;
    }
    const MIN=160,big=boxes.map(b=>({b,h:b.getBoundingClientRect().height})).filter(x=>x.h>MIN+20);
    const room=big.reduce((s,x)=>s+(x.h-MIN),0);if(room<=0)return;
    for(const x of big){const cut=Math.min(x.h-MIN,Math.ceil(over*(x.h-MIN)/room));x.b.style.maxHeight=Math.floor(x.h-cut)+'px';x.b.style.overflowY='auto';x.b.dataset.fr='1';}
  }catch(e){console.error(e);}
}
const FRT={};
// Treino › Planos: um plano de cada vez, escolhido em separadores (antes eram 4 caixas umas por baixo das outras)
const TPV={i:0};
function tpFit(){
  try{
    const g=document.querySelector('#app .tp-plans');if(!g||!FR493())return;
    const plans=[...g.querySelectorAll(':scope>.tp-plan')];if(plans.length<2||g.previousElementSibling?.classList.contains('tp-pick'))return;
    TPV.i=Math.min(TPV.i,plans.length-1);plans.forEach((p,i)=>p.hidden=i!==TPV.i);g.classList.add('tp-one');
    const bar=document.createElement('div');bar.className='fx-switch vs-switch tp-pick';
    plans.forEach((p,i)=>{const b=document.createElement('button');b.type='button';b.textContent=(p.querySelector('header span')?.textContent??'Plano '+(i+1)).trim();
      if(i===TPV.i)b.className='on';b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();TPV.i=i;plans.forEach((q,j)=>q.hidden=j!==i);[...bar.children].forEach((x,j)=>x.classList.toggle('on',j===i));frFit();});bar.append(b);});
    g.before(bar);
    const nw=g.nextElementSibling;if(nw?.classList.contains('tp-new')){nw.classList.add('tp-new-in');bar.append(nw);}
  }catch(e){console.error(e);}
}
renderView=(prev=>function(){
  const c0=document.querySelector('#app .app-content'),top=c0?.scrollTop??0,key=c0?frKey():null;
  prev();tpFit();frFit();
  try{const c=document.querySelector('#app .app-content');if(c&&key!=null&&frKey()===key&&top)c.scrollTop=top;}catch{}
})(renderView);
addEventListener('resize',()=>{clearTimeout(frFit.t);frFit.t=setTimeout(frFit,150);});
{const st=window.scrollTo.bind(window);
  window.scrollTo=function(...a){st(...a);try{const y=typeof a[0]==='object'?a[0]?.top:a[1];if(y===0||y==null){const c=document.querySelector('#app .app-content');if(c)c.scrollTop=0;}}catch{}};}
"""
CSS = r"""
/* ===== V4.93 · Moldura fixa (só o conteúdo desce) ===== */
@media (min-width:1100px) and (min-height:600px){
  html,body{height:100%;overflow:hidden}
  body>main{height:100vh;box-sizing:border-box;padding-top:12px!important;padding-bottom:12px!important;display:flex!important;flex-direction:column;gap:10px!important;overflow:hidden}
  body>main>.game-header{flex:none}
  body>main>#app{flex:1 1 auto;min-height:0;overflow:auto;scrollbar-width:thin;scrollbar-color:#ffffff40 transparent}
  body>main>#app:has(>.app-shell){overflow:hidden}
  #app>.app-shell{height:100%;margin-top:0;align-items:stretch;min-height:0}
  #app>.app-shell>.side-nav{position:static;max-height:none;height:100%;box-sizing:border-box;overflow:auto}
  #app>.app-shell>.app-content{height:100%;min-height:0;overflow-y:auto;overflow-x:hidden;padding-right:8px;scrollbar-width:thin;scrollbar-color:#ffffff40 transparent;overscroll-behavior:contain}
  body>main>#notice{position:fixed;left:28px;bottom:10px;margin:0;z-index:300;pointer-events:none;text-shadow:0 1px 6px #000}
  body>main>footer{display:none}
  /* cabeçalho do clube mais baixo em todos os ecrãs */
  .fx-hero{padding:12px 20px!important;margin-bottom:12px!important}
  .fx-hero .crest-badge{width:52px!important;height:52px!important}
  .fx-hero h2{font-size:1.65rem;margin:1px 0 6px}
  .fx-hero .club-facts{margin:0 0 4px}
  /* Portal: a lista de mensagens e a mensagem aberta descem dentro da caixa */
  .ib-wrap .ib-list{max-height:calc(100vh - 510px)!important;min-height:300px}
  .ib-wrap .ib-read{max-height:calc(100vh - 510px);min-height:300px;overflow-y:auto;scrollbar-width:thin}
  #app .app-content .scroll[data-fr] thead th{position:sticky;top:0;z-index:2;background:#111a26}
  .tp-pick{margin:0 0 10px}
  .tp-plans.tp-one{grid-template-columns:minmax(0,1fr)!important}
  .tp-one .tp-areas td{padding-top:3px;padding-bottom:3px}
  .tp-one>.tp-plan{margin-bottom:0!important}
  .tp-pick{display:flex;align-items:center;flex-wrap:wrap}
  .tp-pick .tp-new-in{margin:0 0 0 auto}
  .tp-pick .tp-new-in button{padding:4px 12px;font-size:.78rem;min-height:0}
  .fr-tabs{margin:0 0 10px}
  /* Visão do clube › Direção: reunião com a direção ao lado */
  .vs-page:has(>.ix-meet){display:grid;grid-template-columns:minmax(0,1fr) 400px;gap:12px;align-items:start}
  .vs-page:has(>.ix-meet)>.fx-hero{grid-column:1/-1;margin:0!important}
  .vs-page:has(>.ix-meet)>*{margin:0!important}
  .vs-page:has(>.ix-meet)>.ix-meet .ix-req{grid-template-columns:1fr!important}
  /* Adversário: ringue, ficha e jogadores-chave lado a lado */
  #app .app-content:has(>.match-banner+.scout-grid){display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr) minmax(0,1fr);gap:12px;align-content:start}
  #app .app-content:has(>.match-banner+.scout-grid)>*{margin:0}
  #app .app-content:has(>.match-banner+.scout-grid)>.match-banner{grid-column:1/-1;padding-top:10px;padding-bottom:10px}
  #app .app-content:has(>.match-banner+.scout-grid)>.scout-grid{display:contents}
  #app .app-content:has(>.match-banner+.scout-grid)>.scout-grid>section{margin:0}
  #app .app-content:has(>.match-banner+.scout-grid)>.scout-grid:nth-of-type(1)>section:nth-child(1){grid-column:1;grid-row:2/4}
  #app .app-content:has(>.match-banner+.scout-grid)>.scout-grid:nth-of-type(1)>section:nth-child(2){grid-column:2;grid-row:2/4}
  #app .app-content:has(>.match-banner+.scout-grid)>.scout-grid:nth-of-type(2)>section{grid-column:3;max-height:calc((100vh - 360px)/2);overflow-y:auto;scrollbar-width:thin}
  #app .app-content:has(>.match-banner+.scout-grid)>.scout-grid:nth-of-type(2)>section:nth-child(1){grid-row:2}
  #app .app-content:has(>.match-banner+.scout-grid)>.scout-grid:nth-of-type(2)>section:nth-child(2){grid-row:3}
  /* jogo ao vivo: cabeçalho do jogo mais baixo e fichas das equipas com barra própria */
  #app>.lv2 .match-bug{margin-bottom:8px!important;padding-top:8px!important;padding-bottom:8px!important;row-gap:8px!important}
  #app>.lv2 .bug-comp{font-size:.74rem;line-height:1.2}
  #app>.lv2 .bug-comp .bug-venue{line-height:1.2}
  #app>.lv2 .lv2-ticker.lv2-top{min-height:44px!important;margin-top:4px!important}
  #app>.lv2 .lv2-bar{margin-bottom:6px!important;padding-top:6px;padding-bottom:6px}
  #app>.lv2 .lv2-side>.sheet{max-height:calc(100vh - 480px);overflow-y:auto;scrollbar-width:thin}
  #app .app-content>:last-child,#app .app-content>.fx-page>:last-child{margin-bottom:0!important}
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
