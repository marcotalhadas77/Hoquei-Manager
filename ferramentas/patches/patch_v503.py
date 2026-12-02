"""V5.03 · Letra do tamanho do FM em todo o jogo (pedido do utilizador, com imagem do plantel do FM24: «quero este tamanho
de letra em todo o jogo»; e «ficou muita coisa feia com a alteração de ontem»):
- Letra base de 16 para 13 (como o FM): textos, tabelas, menus, botões, cartões e títulos ficam todos na mesma proporção
  (quase todos os tamanhos do jogo são relativos à letra base). Cabeçalhos das colunas um pouco maiores do que antes
  em proporção (≈10, em maiúsculas, como no FM).
- Linhas das tabelas mais baixas (≈30 em vez de 50): listas e botões dentro das tabelas mais compactos.
- Desfeitos os remendos de ontem que ficavam feios: as listas já não encolhem para caixas pequenas (nunca menos de ≈280),
  e saem as «duas colunas» automáticas (Ligas, Finanças, Seleções…). Com a letra mais pequena tudo cabe naturalmente;
  se algum ecrã ainda for maior, desce só a zona do conteúdo."""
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
// ===== V5.03 · Sem remendos feios: listas nunca muito pequenas e sem duas colunas automáticas =====
frFit=function(){
  try{
    const c=document.querySelector('#app .app-content');if(!c||!FR493())return;
    const over=()=>c.scrollHeight-c.clientHeight;
    const SEL='.scroll,.vs-obj,.fx-round-games,.of-list,.ix-pm';
    const boxesOf=()=>[...c.querySelectorAll(SEL)].filter(b=>!b.closest('.tq-ov,.tk-overlay')&&!b.parentElement.closest(SEL));
    for(const b of c.querySelectorAll('[data-fr]')){b.style.maxHeight='';b.style.overflowY='';delete b.dataset.fr;}
    if(over()<=0)return;
    // duas ou mais listas muito grandes no mesmo ecrã (ex.: Finanças com o extrato todo): separadores, uma de cada vez
    const secs=[...new Set(boxesOf().filter(b=>b.getBoundingClientRect().height>500).map(b=>b.closest('section')).filter(Boolean))];
    if(secs.length>=2&&over()>300&&!c.querySelector('.fr-tabs')){
      const k=frKey();FRT[k]??=0;const bar=document.createElement('div');bar.className='fx-switch vs-switch fr-tabs';
      secs.forEach((s,i)=>{const b=document.createElement('button');b.type='button';b.textContent=(s.querySelector('header span,h2,h3')?.textContent??'Lista '+(i+1)).trim();
        if(i===FRT[k])b.className='on';s.hidden=i!==FRT[k];
        b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();FRT[k]=i;secs.forEach((q,j)=>q.hidden=j!==i);[...bar.children].forEach((x,j)=>x.classList.toggle('on',j===i));frFit();});bar.append(b);});
      secs[0].before(bar);if(over()<=0)return;
    }
    // listas compridas descem dentro da sua caixa, mas nunca ficam pequenas (o resto desce na zona do conteúdo)
    const MIN=280;
    for(let k=0;k<4&&over()>0;k++){
      const o=over(),big=boxesOf().filter(b=>!b.closest('[hidden]')).map(b=>({b,h:b.getBoundingClientRect().height})).filter(x=>x.h>MIN+20);
      const room=big.reduce((s,x)=>s+(x.h-MIN),0);if(room<=0)break;
      for(const x of big){const cut=Math.min(x.h-MIN,Math.ceil((o+3)*(x.h-MIN)/room));x.b.style.maxHeight=(Math.floor(x.h-cut)-1)+'px';x.b.style.overflowY='auto';x.b.dataset.fr='1';}
    }
  }catch(e){console.error(e);}
};
"""
CSS = r"""
/* ===== V5.03 · Letra do tamanho do FM em todo o jogo ===== */
html{font-size:13px}
body{font-size:1rem}
#app table td{padding-top:5px!important;padding-bottom:5px!important;line-height:1.3}
#app table th{padding-top:7px!important;padding-bottom:7px!important;font-size:.78rem!important}
#app table td select,#app table td button:not(.plink){padding-top:2px!important;padding-bottom:2px!important;min-height:0!important;line-height:1.2}
#app table td .energy,#app table td .tq-cond .energy{height:6px}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
