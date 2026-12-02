"""V4.98 · Emblema da equipa da casa no círculo central da pista 2D (pedido do utilizador):
- Em todos os jogos ao vivo, o emblema da equipa que joga em casa aparece pintado no chão, dentro do círculo central (como
  o logótipo ao meio na foto do pavilhão), por cima da linha do meio-campo; o AZEMAD continua dos dois lados.
- O AZEMAD passa a estar deitado, ao comprido da pista, por cima e por baixo do círculo central, cada um virado para a
  sua bancada (como na foto, pedido do utilizador: «é nas horizontais da pista»).
- Correção: nos separadores do resumo do jogo, caixas como a «Comunicação social» apareciam noutros separadores;
  agora ficam mesmo escondidas.
- A Tática do jogo abre sempre a página nova, mesmo no momento de um lance (antes aparecia o ecrã antigo «1 contra 1 ·
  Rematar!», pedido do utilizador: «isto tem que sair do jogo»); o lance decide-se sozinho ao voltar ao jogo.
- Em campo neutro (finais, Elite Cup…) não há equipa da casa: fica só o AZEMAD."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("c.beginPath();c.moveTo(W/2,6);c.lineTo(W/2,H-6);c.stroke();c.beginPath();c.arc(W/2,H/2,3*S,0,7);c.stroke();\n  c.fillStyle=WL;c.beginPath();c.arc(W/2,H/2,5,0,7);c.fill();",
     "c.beginPath();c.moveTo(W/2,6);c.lineTo(W/2,H-6);c.stroke();c.beginPath();c.arc(W/2,H/2,3*S,0,7);c.stroke();\n  c.fillStyle=WL;c.beginPath();c.arc(W/2,H/2,5,0,7);c.fill();\n  try{p2HomeCrest(c,W,H,S);}catch{}", "centre")

JS = r"""
// ===== V4.98 · Emblema da equipa da casa no círculo central =====
const P2_CREST={};
function p2CrestImg(team){
  if(P2_CREST[team])return P2_CREST[team];
  const m=/src="([^"]+)"/.exec(crestBadge(team,128)??'');if(!m)return null;
  const im=new Image();im.onload=()=>{try{if(P2.cv&&(!P2.lance||P2.lance.done))p2Draw();}catch{}};im.src=m[1];
  return P2_CREST[team]=im;
}
function p2HomeCrest(c,W,H,S){
  const live=state?.match;if(!live||live.neutral)return;
  const im=p2CrestImg(live.home);if(!im?.complete||!im.naturalWidth)return;
  const sz=S*4.3,r=im.naturalWidth/im.naturalHeight,w=r>=1?sz:sz*r,h=r>=1?sz/r:sz;
  c.save();c.globalAlpha=.9;c.shadowColor='rgba(60,30,10,.35)';c.shadowBlur=3;c.drawImage(im,W/2-w/2,H/2-h/2,w,h);c.restore();
}
// a Tática do jogo abre sempre a página nova, mesmo no momento de um lance por decidir (antes aparecia o ecrã antigo
// «1 contra 1 · Rematar!»); o lance é decidido sozinho quando se volta ao jogo
liveView=(prev=>function(){
  const live=state?.match;
  if(live&&activeMatchPanel==='tactics'&&!live.so&&!live.et&&(live.pendingChance||live.pendingDirect)){try{return tqLivePage(live);}catch(e){console.error(e);}}
  return prev.apply(this,arguments);
})(liveView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
# AZEMAD deitado ao comprido da pista, por cima e por baixo do círculo central (cada um virado para a sua bancada)
once("    for(const side of [-1,1]){c.save();c.translate(W/2+side*off,H/2);c.rotate(side*Math.PI/2);",
     "    for(const side of [-1,1]){c.save();c.translate(W/2,H/2+side*off);c.rotate(side<0?Math.PI:0);", "logo-horizontal")
# o que está escondido fica mesmo escondido (separadores do resumo do jogo e das listas)
once("</style>\n</head>", "#app [hidden]{display:none!important}\n</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
