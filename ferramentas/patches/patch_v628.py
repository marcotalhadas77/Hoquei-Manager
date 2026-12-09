"""V6.28 · Pedidos do utilizador com imagens (ecrã de escolha, histórico do treinador e do jogador).
- Ecrã de escolha (Novo jogo): sai a camisola da caixa «A tua seleção»; caixas mais juntas e mais baixas (cabeçalho,
  modos, países, clubes/seleções, caixa de baixo com os dados numa só linha) para caber tudo sem descer com o rato
  nos 4 modos (Só clube, Só seleção, Clube e seleção, Começar sem clube) e em todos os países/divisões.
- Treinador › Meu histórico (e Histórico de qualquer treinador): separadores «Histórico de trabalho» · «Seleções»,
  um de cada vez a toda a largura; sai a caixa «Entradas e saídas».
- Perfil do jogador › Histórico: separadores «Histórico» (época a época) · «Troféus» · «Transferências» (com as
  alterações ao contrato, quando as há), um de cada vez.
"""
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


JS = r"""
// ===== V6.28 · Ecrã de escolha sem descer, separadores no histórico do treinador e do jogador =====
function x628Secs(h){const t=document.createElement('template');t.innerHTML=h;
  return [...t.content.querySelectorAll('section.fx-month')].map(s=>[s.querySelector(':scope>header>span')?.textContent.trim()??'',s]);}
function x628Switch(attr,cur,L){return '<div class="fx-switch comp-switch x628-sw">'+L.map(([k,v])=>'<button data-'+attr+'="'+k+'"'+(cur===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';}
// treinador: Histórico de trabalho · Seleções (sai «Entradas e saídas»); a página pode desenhar mais de um treinador, por isso volta ao 1.º separador só ao abrir outro perfil ou outra aba
const CT628={t:'job'};
ct25History=(prev=>function(c){
  const h=prev(c);
  try{
    const S=x628Secs(h),pick=n=>S.find(x=>x[0]===n)?.[1];
    const job=pick('Histórico de trabalho'),nt=pick('Seleções');if(!job||!nt)return h;
    return x628Switch('ct628',CT628.t,[['job','Histórico de trabalho'],['nt','Seleções']])+(CT628.t==='nt'?nt:job).outerHTML;
  }catch(e){console.error(e);return h;}
})(ct25History);
// jogador: Histórico · Troféus · Transferências
const PH628={t:'hist',id:null};
playerHistoryPage=(prev=>function(p){
  const h=prev(p);
  if(p?.id!==PH628.id){PH628.id=p?.id;PH628.t='hist';}
  try{
    const S=x628Secs(h),pick=n=>S.find(x=>x[0]===n)?.[1];
    const hist=pick('Época a época'),tro=pick('Troféus'),tr=pick('Transferências'),dl=pick('Alterações ao contrato');
    if(!hist)return h;
    const L=[['hist','Histórico']].concat(tro?[['tro','Troféus']]:[],tr?[['tr','Transferências']]:[]);
    if(!L.some(x=>x[0]===PH628.t))PH628.t='hist';
    const body=PH628.t==='tro'?tro.outerHTML:PH628.t==='tr'?tr.outerHTML+(dl?dl.outerHTML:''):hist.outerHTML;
    return '<div class="pp-hist">'+x628Switch('ph628',PH628.t,L)+body+'</div>';
  }catch(e){console.error(e);return h;}
})(playerHistoryPage);
window.addEventListener('click',e=>{
  if(e.target.closest?.('[data-coach],[data-ct25]'))CT628.t='job';
  const b=e.target.closest?.('[data-ct628],[data-ph628]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  if(b.dataset.ct628)CT628.t=b.dataset.ct628==='nt'?'nt':'job';
  else PH628.t=['tro','tr'].includes(b.dataset.ph628)?b.dataset.ph628:'hist';
  render();
},true);
"""

CSS = r"""
/* ===== V6.28 · ecrã de escolha sem descer; separadores dos históricos ===== */
body.setup-mode .su-hero{padding-top:10px!important;padding-bottom:10px!important;min-height:0!important}
body.setup-mode .su-hero h2{font-size:1.35rem!important;margin:2px 0!important}
body.setup-mode .su-hero .ck-sub{margin:0!important}
body.setup-mode .su23-modes{margin-top:8px!important}
body.setup-mode .su23-mode{padding:8px 12px!important}
body.setup-mode .su-sec,body.setup-mode .su-body{margin-top:8px!important}
body.setup-mode .su-sec>header,body.setup-mode .su-preview>header{padding-top:8px!important;padding-bottom:8px!important}
body.setup-mode .su-countries{padding:8px 14px!important;gap:6px!important}
body.setup-mode .su-flag{padding:5px 10px!important}
body.setup-mode .su-division{padding:0 14px 8px!important}
body.setup-mode .su-clubs{padding:8px 14px 10px!important;gap:6px!important}
body.setup-mode .su-club{padding:6px 10px!important}
body.setup-mode .su-prev{padding:8px 14px!important;gap:12px!important}
body.setup-mode .su-prev>.crest-badge{width:72px!important;height:72px!important}
body.setup-mode .su-prev .ck-rows{padding:0!important;display:flex!important;gap:8px!important}
body.setup-mode .su-prev .ck-rows>div{flex:1 1 auto;min-width:120px;padding:6px 10px!important;gap:2px!important}
body.setup-mode .su23-bar{margin-top:8px!important;padding:6px 14px!important}
body.setup-mode .su23-bar .su-start,body.setup-mode .su-prev .su-start{padding-top:10px!important;padding-bottom:10px!important}
body.setup-mode .su23-big .flag{width:84px!important;height:56px!important}
#app .x628-sw{margin:0 0 10px}
"""

# sai a camisola da caixa «A tua seleção» no ecrã de escolha
once("""      (img?'<figure class="su23-kit"><img src="'+img+'" alt="Camisola principal da seleção '+esc(nt91De(c))+'"><figcaption>Equipamento principal</figcaption></figure>':'')+\n""",
     "", 'kit')
once(".su23-kit{margin:10px 0 0;text-align:center}\n.su23-kit img{width:140px;height:140px;object-fit:contain}\n.su23-kit figcaption{font-size:.8rem;opacity:.75}\n",
     "", 'kit-css')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.28 aplicado: ecrã de escolha sem descer e sem camisola, separadores no histórico do treinador e do jogador")
