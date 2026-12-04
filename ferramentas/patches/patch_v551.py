"""V5.51 · Tática a meio de uma jogada (pergunta do utilizador: «quando faço uma substituição, quando volto é golo»).
O jogo decide o minuto inteiro de uma vez e a pista mostra depois as jogadas desse minuto; quem carregava em «Tática»
(ou «Desconto de tempo») enquanto a pista desenhava uma jogada via o golo ao voltar e parecia culpa da substituição.
Agora o relógio pára, a jogada que está a ser desenhada acaba (o botão fica a piscar «a acabar a jogada…») e só depois
abre a Tática. Máximo 15 s; no modo Rápido ou com a pista desligada abre logo, como antes.
Correção (indicação do utilizador): as fichas dos jogos simulados voltam a mostrar as substituições e a nota de quem
entrou — a rotação do V5.31 (troca abaixo de 80%) já não passava pelo registo das substituições do V5.21."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.51 · A jogada acaba antes de abrir a Tática =====
const LV51={sel:null,t0:0,timer:0,go:false};
function lv51Busy(live){
  try{
    if(!live||live.so||live.et||!lvShowsPista())return false;
    if(P2.lance&&!P2.lance.done)return true;
    if(P2.queue?.length)return true;
    return lvHoldIndex(live)<live.events.length;
  }catch{return false;}
}
function lv51Done(){
  clearInterval(LV51.timer);LV51.timer=0;document.body.classList.remove('lv51-wait');
  const sel=LV51.sel;LV51.sel=null;if(!sel||!state?.match)return;
  const b=document.querySelector(sel);if(!b||b.disabled)return;
  LV51.go=true;try{b.click();}finally{LV51.go=false;}
}
window.addEventListener('click',e=>{
  if(LV51.go||!state?.match)return;
  const b=e.target.closest?.('[data-lv="tactics"],[data-act="live-timeout"]');if(!b||b.disabled)return;
  if(LV51.sel){e.preventDefault();e.stopImmediatePropagation();return;}// já está à espera
  const live=state.match;if(!lv51Busy(live))return;
  e.preventDefault();e.stopImmediatePropagation();
  LV.paused=true;clearTimeout(LV.timer);LV.timer=0;
  LV51.sel=b.dataset.lv==='tactics'?'[data-lv="tactics"]':'[data-act="live-timeout"]';LV51.t0=performance.now();
  document.body.classList.add('lv51-wait');
  LV51.timer=setInterval(()=>{
    if(!state?.match){clearInterval(LV51.timer);LV51.timer=0;LV51.sel=null;document.body.classList.remove('lv51-wait');return;}
    if(!lv51Busy(state.match)||performance.now()-LV51.t0>15000)lv51Done();
  },150);
},true);
// ===== V5.51 · Fichas dos jogos simulados voltam a ter as substituições (e a nota de quem entrou) =====
// a rotação dos jogos simulados do V5.31 já não passava pelo registo do V5.21: as trocas aconteciam mas não ficavam na ficha
rotateAI=(prev=>function(ids,five,live=null){
  const C=GS.cur;
  if(live||!C||!five?.length)return prev(ids,five,live);
  const before=five.slice();
  const r=prev(ids,five,live);
  try{
    const n=(GS21.get(five)??0)+1;GS21.set(five,n);
    const t=state.players[before[0]]?.team,s=t===C.home?0:t===C.away?1:-1;
    if(s>=0){C.subs??=[];for(let i=0;i<five.length;i++)if(five[i]!==before[i])C.subs.push([Math.max(1,Math.min(50,n*10-Math.floor(Math.random()*4))),s,before[i],five[i]]);}
  }catch(e){console.error(e);}
  return r;
})(rotateAI);
"""

CSS = """
body.lv51-wait .lv2 [data-lv="tactics"],body.lv51-wait .lv2 [data-act="live-timeout"]{outline:2px solid #ffd56e;outline-offset:2px;animation:lv51 1s ease-in-out infinite}
body.lv51-wait .lv2 [data-lv="tactics"]::after{content:' · a acabar a jogada…';font-weight:600;color:#ffd56e}
@keyframes lv51{50%{outline-color:transparent}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v551-js")
once("</style>\n</head>", CSS + "</style>\n</head>", "v551-css")
OUT.write_text(html, encoding="utf-8")
