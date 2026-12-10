"""V6.43 · Competições Sub-19 visíveis logo no 1.º dia (relato do utilizador: «comecei agora e não tem sub19»).
O u35Day só criava as provas ao avançar o 1.º dia; numa carreira nova (01/09) o menu Países › Formação ficava vazio.
Agora são criadas ao desenhar o ecrã quando ainda não existem para a época (sem jogar nada)."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.43 · Sub-19 criadas logo no início =====
function u43Ensure(){
  if(!state?.u19?.on||state.match||titleOpen)return;
  const S=state.u35;if(S&&S.y===state.year)return;
  const T=state.u35??={y:null,c:{},h:{}};T.h??={};
  T.y=state.year;T.c={};
  for(let c=0;c<countries.length;c++){try{const C=u35Make(c);if(C)T.c[c]=C;}catch(e){console.error(e);}}
}
renderView=(prev=>function(){try{u43Ensure();}catch(e){console.error(e);}return prev();})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.43 · Sub-19 logo no 1.º dia")
