"""V6.16 · Restos de ecrã das competições (prévia aprovada `versoes/previa_restos_ecra.html`, «Aprovo as 3»).
1. «Fases e regras» que ainda descem (Pan-Americano, Brasileiro): o jogo experimenta outras arrumações — coluna das
   fases mais larga com 3 caixas por linha, regras em 3 ou 2 colunas — e fica com a primeira que cabe (`u616Fr`).
2. Grupos lado a lado com a mesma legenda: uma só legenda por baixo dos grupos (`u616Leg`), com a nota
   «Para ver os jogos de um grupo…» na mesma linha.
3. Fase com grupos e quadro (paradas da Colômbia): quando a página desce, separadores «Grupos · Fase final» (`u616Tabs`),
   abre na fase final se já começou; na fase final o quadro fica à esquerda e os jogos à direita; sai o título vazio."""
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


# 1. «Fases e regras»: arrumações alternativas quando ainda desce
once("    if(H()>h0){w.before(fr[0],fr[1]);w.remove();}\n  }",
     "    if(H()>h0){w.before(fr[0],fr[1]);w.remove();}\n    else if(c.scrollHeight>c.clientHeight)u616Fr(c,w,fr);\n  }", 'fr')

# 2. uma só legenda por baixo dos grupos, com a nota na mesma linha
once("""      if(H()>h0){w.before(...R);w.remove();hid.forEach(x=>x.style.display='');sib.forEach(x=>{x.style.gridColumn=x.dataset.u615s??'';delete x.dataset.u615s;});continue;}""",
     """      if(H()>h0){w.before(...R);w.remove();hid.forEach(x=>x.style.display='');sib.forEach(x=>{x.style.gridColumn=x.dataset.u615s??'';delete x.dataset.u615s;});continue;}
      const lg=u616Leg(w,inGrid);""", 'leg')
once("""        const n=document.createElement('p');n.className='u615-note';n.textContent='Para ver os jogos de um grupo, escolhe-o na lista «Fases».';w.after(n);
        if(!rb.length)n.remove();""",
     """        if(rb.length){
          if(lg){const s=document.createElement('span');s.className='u616-nt';s.textContent=' · Para ver os jogos de um grupo, escolhe-o na lista «Fases».';lg.append(s);}
          else{const n=document.createElement('p');n.className='u615-note';n.textContent='Para ver os jogos de um grupo, escolhe-o na lista «Fases».';if(inGrid)n.style.gridColumn='1/-1';(lg??w).after(n);}
        }""", 'note')

# 3. grupos + quadro: separadores
once("  // tabela grande numa secção e os jogos na secção seguinte: lado a lado quando a página desce\n",
     "  try{u616Tabs(c);}catch(e){console.error(e);}\n  // tabela grande numa secção e os jogos na secção seguinte: lado a lado quando a página desce\n", 'tabs')

JS = r"""
// ===== V6.16 · restos de ecrã das competições =====
function u616Fr(c,w,fr){
  const chains=[...fr[0].querySelectorAll('.fr87-chain')].filter(ch=>ch.querySelectorAll('.fr87-ph').length>=3);
  const flow=fr[0].querySelector('.fr87-flow'),rules=fr[1].querySelector('.fr87-rules');
  const set=o=>{
    w.style.gridTemplateColumns=o?o[0]+'px minmax(0,1fr)':'';
    for(const ch of chains)ch.style.gridTemplateColumns=o?'repeat('+o[1]+',minmax(0,1fr))':'';
    if(rules)rules.style.columnCount=o?String(o[2]):'';
    if(flow)flow.style.gap=o?o[3]:'';
  };
  let best=null,bh=c.scrollHeight;
  for(const o of [[480,3,3,'6px'],[520,3,3,'6px'],[480,3,2,'6px'],[520,3,2,'6px'],[640,3,2,'6px']]){
    set(o);const h=c.scrollHeight;
    if(h<=c.clientHeight)return;
    if(h<bh){bh=h;best=o;}
  }
  set(best);
}
function u616Leg(w,inGrid){
  const S=[...w.children],L=S.map(s=>s.querySelector(':scope>.fr87-leg'));
  if(S.length<2||L.some(x=>!x||!u615Vis(x)))return null;
  const h=L[0].innerHTML;if(L.some(x=>x.innerHTML!==h))return null;
  L.forEach(x=>x.hidden=true);
  const d=document.createElement('div');d.className='fr87-leg u616-leg';d.innerHTML=h;
  if(inGrid)d.style.gridColumn='1/-1';w.after(d);return d;
}
const U616={tab:{}};
function u616Tabs(c){
  if(c.querySelector('.u616-tabs')||c.scrollHeight<=c.clientHeight)return;
  for(const box of [c,...c.querySelectorAll(':scope>.comp-grid')]){
    const po=[...box.querySelectorAll(':scope>section.po54')].filter(u615Vis);
    if(po.length!==1)continue;
    const P=po[0],inGrid=box!==c;
    let g=box.querySelector(':scope>.u615-g');
    if(!g){
      // grupos que ficaram por arrumar (dentro de uma grelha de 2 colunas): juntam-se aqui
      const G=[...box.children].filter(s=>u615Vis(s)&&s.matches('section.fx-month')&&!s.matches('.po54,.fr87')&&(()=>{const t=s.querySelector('table.fx-table');return t&&t.tBodies[0]&&t.tBodies[0].rows.length>=2&&t.tBodies[0].rows.length<=8;})());
      if(G.length<2)continue;
      const cols=G.length<=4?G.length:3;g=document.createElement('div');g.className='u615-g c'+cols;g.style.gridTemplateColumns='repeat('+cols+',minmax(0,1fr))';
      G[0].before(g);g.append(...G);if(inGrid)g.style.gridColumn='1/-1';u616Leg(g,inGrid);
    }
    const extra=[...box.children].filter(x=>x.matches('.u616-leg,.u615-note'));
    for(const s of [...box.children])if(s.matches('section')&&u615Vis(s)&&s.querySelector(':scope>header')&&[...s.children].filter(u615Vis).every(x=>x.matches('header')))s.hidden=true;
    const sel=document.querySelector('#fr87Phase,#fr89Phase');
    const key=(typeof frKey==='function'?frKey():'')+'|'+(sel?sel.value:'');
    const bar=document.createElement('div');bar.className='fx-switch comp-switch u616-tabs';
    bar.innerHTML='<button type="button" data-u616="g">Grupos</button><button type="button" data-u616="f">Fase final</button>';
    if(inGrid){bar.style.gridColumn='1/-1';P.style.gridColumn='1/-1';}
    const first=[...box.children].find(x=>x===g||(x.matches('section')&&!x.hidden&&u615Vis(x)));
    (first&&first!==g?first:g).before(bar);
    const show=v=>{
      U616.tab[key]=v;g.hidden=v!=='g';extra.forEach(x=>x.hidden=v!=='g');P.hidden=v!=='f';
      for(const b of bar.querySelectorAll('button')){const on=b.dataset.u616===v;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on?'true':'false');}
    };
    bar.addEventListener('click',e=>{const b=e.target.closest('[data-u616]');if(!b)return;e.stopPropagation();show(b.dataset.u616);});
    // fase final: quadro à esquerda, jogos à direita
    const pg=P.querySelector(':scope>.po54-grid'),rb=P.querySelector(':scope>.fx-round-bar'),rg=P.querySelector(':scope>.fx-round-games');
    if(pg&&rb){const W=document.createElement('div'),R=document.createElement('div');W.className='u616-ko';pg.before(W);R.append(rb);if(rg)R.append(rg);W.append(pg,R);}
    show(U616.tab[key]??(P.querySelector('.fx-round-bar .fx-bug,.fx-round-games .fx-bug')?'f':'g'));
    return;
  }
}
"""
CSS = """
#app .u616-tabs{margin:0 0 10px;justify-self:start}
#app .u616-ko{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:14px;align-items:start}
#app .u616-ko>div>.fx-round-bar{margin-top:0}
#app .u616-leg{margin:0 0 10px}
#app .u616-nt{color:#9aa7b5}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.16 aplicado: restos de ecrã (Fases e regras, legenda única, separadores Grupos · Fase final)")
