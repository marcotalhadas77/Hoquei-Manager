"""V5.00 · Guarda-redes na Tática do jogo (pedido do utilizador: «o GR não se consegue arrastar»):
- Durante o jogo, quando a Tática abre no momento de um lance por decidir, as substituições ficavam bloqueadas sem
  aviso (as mensagens estão escondidas no ecrã do jogo). Agora, ao arrastar (ou escolher na lista) nesse momento, o jogo
  decide primeiro o lance e logo a seguir faz a troca.
- A Tática do jogo volta a mostrar avisos em baixo (ex.: «O guarda-redes só pode trocar com outro guarda-redes.»,
  «Esta substituição não é possível agora.»).
- Arrastar um guarda-redes para um jogador de campo (ou o contrário) dá esse aviso em vez de não fazer nada."""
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
// ===== V5.00 · Guarda-redes e substituições na Tática do jogo =====
function tqResolvePending(live){
  try{
    if(live.pendingDirect){const b=bestTaker(activeFive(live,state.team).map(id=>state.players[id]).filter(Boolean));if(b)chooseDirect(b.id,true);}
    if(live.pendingChance)resolveChance(-1,true);
  }catch(e){console.error(e);}
}
// avisos visíveis na Tática do jogo (no ecrã do jogo continuam escondidos)
message=(prev=>function(text){
  if(document.querySelector('.tq-live')){const el=document.getElementById('notice');clearTimeout(message.t2);if(el){el.textContent=text??'';if(text)message.t2=setTimeout(()=>{if(el.textContent===text)el.textContent='';},5000);}return;}
  return prev(text);
})(message);
tqDrop=(prev=>function(src,dst){
  const P=state.players;if(!P[src]||!P[dst]||src===dst)return prev(src,dst);
  if((P[src].role==='GR')!==(P[dst].role==='GR'))return message('O guarda-redes só pode trocar com outro guarda-redes.');
  const live=document.querySelector('.tq-live')?state.match:null;
  if(live&&(live.pendingChance||live.pendingDirect))tqResolvePending(live);
  return prev(src,dst);
})(tqDrop);
// a lista do jogador também deixa substituir no momento de um lance (o lance decide-se primeiro)
tqLiveSubSel=(prev=>function(live,idx,p){
  const pc=live.pendingChance,pd=live.pendingDirect;live.pendingChance=null;live.pendingDirect=null;
  try{return prev(live,idx,p);}finally{live.pendingChance=pc;live.pendingDirect=pd;}
})(tqLiveSubSel);
document.addEventListener('change',e=>{
  const el=e.target;if(!el?.matches?.('.tq-live select[data-sub]'))return;
  const live=state?.match;if(live&&(live.pendingChance||live.pendingDirect))tqResolvePending(live);
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
