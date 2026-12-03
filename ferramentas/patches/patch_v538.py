"""V5.38 · Mensagens sem repetições (pedido do utilizador).
- Proposta de patrocínio assinada: sai a linha a amarelo «↳ Assinaste com …» (a notícia «Patrocínio fechado: …» já diz o
  que aconteceu). Recusadas/terminadas mantêm a linha (não há outra notícia).
- O texto da mensagem não repete a frase que já está no título (assunto): `renderView` tira-a do início do texto
  (em todas as mensagens; se não sobrar nada, o parágrafo sai)."""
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
// ===== V5.38 · Mensagens sem repetições =====
newsButtons=(prev=>function(n){
  try{if(n?.kind==='sp7'){const o=sp7Find(n.sp7);if((o&&o.st==='ok'&&o.team===state.team)||/^Assinaste com /.test(n.outcome??''))return '';}}catch{}
  return prev(n);
})(newsButtons);
renderView=(prev=>function(){
  prev();
  try{
    const el=document.querySelector('.ib-read[data-ib-open]');if(!el)return;
    const sub=(el.querySelector('header h3')?.textContent??'').trim(),p=el.querySelector('.ib-body > p');
    if(!sub||!p)return;
    // o assunto troca os espaços especiais (ex.: nos valores em euros) por espaços normais
    const t=p.textContent,rx=new RegExp('^'+sub.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/ /g,'\\s+'));
    const m=t.match(rx);if(!m)return;
    let rest=t.slice(m[0].length).replace(/^[.:!?]?\s*/,'');
    if(!rest){p.remove();return;}
    p.textContent=rest.charAt(0).toUpperCase()+rest.slice(1);
  }catch(e){console.error(e);}
})(renderView);
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
