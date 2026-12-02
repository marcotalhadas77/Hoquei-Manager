"""V4.94 · Sem mensagens antigas em baixo (pedido do utilizador, com imagem: «cá em baixo aparece as coisas antigas…
GOLO… jogada… etc»):
- No jogo ao vivo (ecrã novo, prolongamento e penáltis) a linha de mensagens de baixo deixa de mostrar «Golo!», «Livre
  direto sem golo.», «Jogada…» e afins — o relato no cabeçalho já diz tudo.
- Fora do jogo, as mensagens («Jogo gravado…», «Tática atualizada.») continuam, mas desaparecem sozinhas ao fim de
  5 segundos em vez de ficarem lá até à mensagem seguinte."""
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
// ===== V4.94 · Sem mensagens antigas na linha de baixo =====
message=(prev=>function(text){
  const el=document.getElementById('notice');clearTimeout(message.t);
  try{if(state?.match&&document.querySelector('.match-screen')){if(el)el.textContent='';return;}}catch{}
  prev(text);
  if(text&&el)message.t=setTimeout(()=>{if(el.textContent===text)el.textContent='';},5000);
})(message);
renderView=(prev=>function(){prev();try{if(state?.match&&document.querySelector('.match-screen')){const el=document.getElementById('notice');if(el)el.textContent='';}}catch{}})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
