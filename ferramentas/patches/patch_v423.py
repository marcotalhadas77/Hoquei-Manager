"""V4.23 · Depois de aceitar ou recusar um pedido de empréstimo (ou uma proposta de transferência) em
Mercado › Propostas, o jogo volta sozinho às mensagens. «Pedir mais» fica no Mercado (a proposta continua aberta)."""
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
// ===== V4.23 · Aceitar/recusar pedidos e propostas → volta às mensagens =====
function ibWatchReturn(e){
  if(!state||state.match)return;
  const b=e.target.closest?.('[data-ln-accept],[data-ln-refuse],[data-of="accept"],[data-of="refuse"]');if(!b||b.disabled||b.dataset.ibWatch)return;
  let o=null;
  if(b.dataset.lnAccept||b.dataset.lnRefuse)o=lnOffers().find(x=>x.id===Number(b.dataset.lnAccept??b.dataset.lnRefuse));
  else o=ofIn().find(x=>x.id===Number(b.dataset.id));
  if(!o)return;
  const before=o.status;
  setTimeout(()=>{
    if(!state||state.match||o.status===before)return; // nada mudou (ex.: mercado fechado): fica no Mercado
    const note=document.getElementById('notice')?.textContent??'';
    tab=tabs[0];playerPageId=null;ibSel=null;ibUserPick=false;render();scrollTo(0,0);
    if(note)message(note);
  },0);
}
window.addEventListener('click',ibWatchReturn,true);
"""
# o pedido de empréstimo tem um tratamento próprio (V4.18) que pára o clique: avisa antes
once("const b=e.target.closest?.('[data-ln-accept],[data-ln-refuse]');if(!b)return;",
     "const b=e.target.closest?.('[data-ln-accept],[data-ln-refuse]');if(!b)return;ibWatchReturn(e);", "ln-hook")
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
