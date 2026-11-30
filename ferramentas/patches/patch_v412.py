"""V4.12 · Depois de tratares de uma tarefa aberta pela caixa de correio (numeração, patrocinadores,
treino, contratos, propostas…), o jogo volta sozinho às mensagens.
Se fores para outro menu por tua conta, deixa de voltar."""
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
// ===== V4.12 · Voltar às mensagens depois de tratar de uma tarefa =====
let ibBack=null;
ibOpenTask=(prev=>function(t){
  ibBack=null;prev(t);
  if(t&&state&&!state.match)ibBack={text:t.text,target:t.target,tab};
})(ibOpenTask);
function ibBackCheck(){
  const B=ibBack;if(!B||!state)return;
  if(state.match||state.matchSummary){ibBack=null;return;}
  // o utilizador foi para outro menu por conta própria (ou já está nas mensagens): esquece
  if(tab!==B.tab){ibBack=null;return;}
  const still=ibTasks().some(x=>x.text===B.text&&x.target===B.target);
  if(still)return;
  // uma janela por cima (renovação, negociação, empréstimo, conversa) ainda aberta: espera que a feches
  const modal=()=>[typeof rnOpen!=='undefined'?rnOpen:null,typeof tnOpen!=='undefined'?tnOpen:null,typeof lnAsk!=='undefined'?lnAsk:null,typeof ixOpen!=='undefined'?ixOpen:null].some(x=>x!=null);
  if(modal())return;
  ibBack=null;
  setTimeout(()=>{
    if(!state||state.match||state.matchSummary||modal())return;
    tab=tabs[0];playerPageId=null;ibSel=null;ibUserPick=false;render();scrollTo(0,0);
    const left=ibBlockers().length;
    message(left?'Feito. Ainda falta resolver '+left+(left===1?' coisa':' coisas')+' antes de avançar.':'Feito. De volta à caixa de correio.');
  },0);
}
renderView=(prev=>function(){prev();try{ibBackCheck();}catch(e){console.error(e);}})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
