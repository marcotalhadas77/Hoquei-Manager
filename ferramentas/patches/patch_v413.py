"""V4.13 · Correções encontradas no teste completo:
- a notícia «X continua sem renovação» fica resolvida sozinha quando o jogador renova (pelo perfil ou por outra notícia);
  antes continuava «à espera de resposta», bloqueava o «Avançar dia» e «Deixar para depois» ainda deixava o jogador desagradado;
- sem clube, a caixa de correio já não mostra tarefas do clube antigo (treino, notícias) como «Deve responder»."""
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
// ===== V4.13 · Notícias de renovação resolvidas + sem tarefas quando sem clube =====
function rnNewsSync(){
  if(!state)return;
  for(const n of state.dailyNews??[]){
    if(n.answered||!n.actions?.includes('renew'))continue;
    const p=state.players[n.pid];if(!p)continue;
    const y=new Date(n.day).getUTCFullYear(),seasonAtNews=new Date(n.day).getUTCMonth()>=6?y:y-1;
    if((p.contractEnd??0)>seasonAtNews)n.answered=p.name+' já renovou até 30/06/'+((p.contractEnd??0)+1)+'.';
  }
}
ibTasks=(prev=>function(){if(typeof unemp==='function'&&unemp())return [];try{rnNewsSync();}catch(e){console.error(e);}return prev();})(ibTasks);
renderView=(prev=>function(){try{rnNewsSync();}catch(e){console.error(e);}prev();})(renderView);
newsAnswer=(prev=>function(id,key){try{rnNewsSync();}catch{}const n=(state?.dailyNews??[]).find(x=>x.id===id);if(n?.answered){render();return;}return prev(id,key);})(newsAnswer);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
