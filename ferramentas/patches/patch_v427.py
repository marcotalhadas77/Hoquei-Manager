"""V4.27 · Sai o «Responde em Mercado › Propostas» das mensagens de propostas e pedidos de empréstimo
(o botão «Ver propostas» / «Ver pedidos» já leva lá). As mensagens antigas da gravação também são limpas."""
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
// ===== V4.27 · Mensagens sem «Responde em Mercado › …» =====
const RESP_RX=/\s*Responde em Mercado › [^.]*\./g;
pushNews=(prev=>function(item){const n=prev(item);try{if(n&&typeof n.text==='string')n.text=n.text.replace(RESP_RX,'');}catch{}return n;})(pushNews);
renderView=(prev=>function(){
  try{if(state?.dailyNews&&!state.respFix427){state.respFix427=true;for(const n of state.dailyNews)if(typeof n.text==='string')n.text=n.text.replace(RESP_RX,'');}}catch{}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
