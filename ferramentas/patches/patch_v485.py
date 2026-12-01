"""V4.85 · Jogo ainda mais lento e pista 2D mais calma (pedidos do utilizador):
- Relógio: 1× = 15 s por minuto de jogo (antes 8 s), 2× = 7,5 s, 4× = 3,75 s; Rápido igual (0,15 s). Uma parte de
  25 minutos a 1× dura cerca de 6 minutos, mais os lances desenhados.
- O relógio conta os segundos logo desde o pontapé de saída (antes ficava em 00:00 até ao 1.º minuto) e, depois de uma
  pausa, continua de onde ficou (`LV.resumeFrac`).
- Pista 2D a metade da velocidade («a bola anda muito rápido»): bola e jogadores mexem-se mais devagar (`P2_SLOW`)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("LV_DELAY[8]=150;LV_DELAY[1]=8000;LV_DELAY[2]=4000;LV_DELAY[4]=2000;",
     "LV_DELAY[8]=150;LV_DELAY[1]=15000;LV_DELAY[2]=7500;LV_DELAY[4]=3750;", "slower")

JS = r"""
// ===== V4.85 · Relógio desde o início, retoma depois da pausa, pista mais calma =====
lvSchedule=(prev=>function(ms){
  if(!LV.paused&&state?.match){const d=LV_DELAY[lvSpeed()]||1500;
    if(LV.resumeFrac!=null){LV.lastTick=performance.now()-LV.resumeFrac*d;ms=Math.max(150,(1-LV.resumeFrac)*d);LV.resumeFrac=null;}
    else if(!LV.lastTick)LV.lastTick=performance.now();}
  return prev(ms);
})(lvSchedule);
setInterval(()=>{
  try{
    const live=state?.match;if(!live)return;
    if(LV.paused&&LV.lastTick&&LV.resumeFrac==null&&!atHalfTime(live))LV.resumeFrac=Math.min(.98,(performance.now()-LV.lastTick)/(LV_DELAY[lvSpeed()]||1500));
    if(LV.paused&&LV.resumeFrac!=null){const el=document.querySelector('.lv2 .bug-clock b');if(el&&!live.et&&!live.so)el.textContent=formatClock(Math.floor((live.minute+LV.resumeFrac)*60));}
  }catch{}
},150);
const P2_SLOW=.5;
p2Step=(prev=>function(L,dt){return prev(L,dt*P2_SLOW);})(p2Step);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
