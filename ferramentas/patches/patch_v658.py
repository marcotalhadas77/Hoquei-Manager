"""V6.58 · Conferências de imprensa que andam sozinhas (pedido do utilizador: «todas as conferências de imprensa passam
automático à próxima pergunta e os flashes na animação só aparecem ao princípio, quando começa»).
1. Depois de responderes, a reação do jornalista e os efeitos ficam ≈ 3 s no ecrã (um pouco mais nas reações
   compridas, máx. 4,5 s) e a pergunta seguinte aparece sozinha; na última, o fim da conferência também. Sai o botão
   «Pergunta seguinte ›» / «Terminar a conferência ›»; fica uma linha dourada que enche até à pergunta seguinte.
   Os botões que saem da sala («Avançar ▶», «Sair da sala», «×») ficam.
2. Flashes das máquinas fotográficas só uma vez, quando a sala abre (antes também depois de cada resposta).
Vale para todas as conferências na sala animada: antevisão, depois do jogo, apresentação do treinador e seleção."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)


# 1) sem o botão «Pergunta seguinte ›»: linha que enche até à pergunta seguinte (cf51Room antiga e cf52Room)
once("<button type=\"button\" class=\"nx\" data-cf51=\"next\">'+(last?'Terminar a conferência ›':'Pergunta seguinte ›')+'</button>",
     "<div class=\"nx58\" aria-hidden=\"true\"><span>'+(last?'Fim da conferência…':'Pergunta seguinte…')+'</span><i><em></em></i></div>",
     "nx-button", 2)

# 2) flashes só quando a sala abre (já não depois de cada resposta)
once("  if(CF51.flash){const k=CF51.flash;CF51.flash=0;cf51Flash(k%2?12:8);}\n",
     "  CF51.flash=0;\n", "flash-answer")

# 3) a pergunta seguinte aparece sozinha
once("  try{cf51Run();}catch(e){console.error(e);}\n",
     "  try{cf51Run();}catch(e){console.error(e);}\n  try{cf58Auto();}catch(e){console.error(e);}\n", "auto-hook")

JS = r"""
// ===== V6.58 · Conferências que passam sozinhas à pergunta seguinte =====
// tempo da reação no ecrã: ≈ 3 s, um pouco mais nas reações compridas (máx. 4,5 s)
const CF58={base:2400,perChar:12,max:4500};
function cf58Next(sid){
  sid??=CF51.sid;if(sid==null||CF51.sid!==sid)return;
  const s=ixFind(sid),n=s?.results?.length??0;if(!s||n<=CF51.ack)return;
  CF51.ack=n;render();
}
function cf58Auto(){
  const nx=document.querySelector('.pcx51 .pcx-q .nx58');if(!nx)return;
  const reac=nx.parentElement?.querySelector('.reac')?.textContent??'';
  const ms=Math.min(CF58.max,CF58.base+reac.length*CF58.perChar),sid=CF51.sid;
  nx.style.setProperty('--d',ms+'ms');
  CF51.T.push(setTimeout(()=>{try{cf58Next(sid);}catch(e){console.error(e);}},ms));
}
"""

CSS = """
/* ===== V6.58 · conferência passa sozinha à pergunta seguinte ===== */
.pcx51 .nx58{clear:both;display:flex;align-items:center;gap:10px;margin:10px 2px 0;color:#c9d1de;font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;animation:pcx51u .3s ease-out}
.pcx51 .nx58 i{flex:1;height:3px;border-radius:3px;background:#ffffff1f;overflow:hidden}
.pcx51 .nx58 em{display:block;height:100%;width:0;background:#ffd56e;animation:nx58f var(--d,3000ms) linear forwards}
@keyframes nx58f{to{width:100%}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
