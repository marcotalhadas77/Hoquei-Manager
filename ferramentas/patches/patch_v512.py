"""V5.12 · Substituições dos treinadores adversários no jogo ao vivo (pedido do utilizador: «vejo os treinadores
adversários a mexer muito pouco na equipa mesmo quando os jogadores estão cansados»).
Antes: só olhavam aos minutos 10, 20, 25, 35 e 45 e só para o melhor suplente (se ele também estivesse cansado, não
entrava ninguém). Agora, como no hóquei a sério (rotação constante):
- olham de 3 em 3 minutos (e ao intervalo), começando pelos mais cansados, no máximo 2 trocas de cada vez;
- comparam o valor de cada jogador com o cansaço (abaixo de 72% de energia vale menos e abaixo de 50% muito menos,
  cada treinador com a sua paciência) e escolhem o suplente que mais rende agora — mesmo que seja mais fraco, se estiver fresco;
- preferem a mesma posição; quem acabou de entrar fica pelo menos 4 minutos; os melhores voltam quando recuperam
  energia no banco.
Equipas com bom banco aguentam o ritmo; com banco fraco, ou jogam com os melhores cansados ou com suplentes mais fracos.
A tua equipa e os jogos simulados não mudam."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("if([10,20,25,35,45].includes(live.minute)&&", "if(aiRotateMinute(live)&&", "minutes")

JS = r"""
// ===== V5.12 · Rotação dos treinadores adversários no jogo ao vivo =====
function aiRotateMinute(live){const m=live.minute;return m>=3&&m<matchLength&&(m%3===0||m===matchLength/2);}
function aiRotQ(p,k){const f=p.fitness??100;return (p.rating??50)-Math.max(0,72-f)*k-Math.max(0,50-f)*k*1.5;}
function aiRotateLive(ids,five,live){
  const k=live.aiRotK??=(.55+Math.random()*.2);
  live.aiIn??={};let changes=0;
  const order=five.map((id,i)=>i).filter(i=>i>0&&five[i]!=null).sort((a,b)=>(state.players[five[a]]?.fitness??100)-(state.players[five[b]]?.fitness??100));
  for(const i of order){
    if(changes>=2)break;
    const out=state.players[five[i]];if(!out||out.role==='GR'||isSuspended(live,out.id))continue;
    if(live.minute-(live.aiIn[out.id]??-99)<4)continue;
    let best=null,bs=-1e9;
    for(const id of ids){
      const p=state.players[id];
      if(!p||five.includes(id)||p.role==='GR'||!canEnterLive(p,live)||p.fitness<out.fitness+10)continue;
      const s=aiRotQ(p,k)-(p.role!==out.role?3:0);
      if(s>bs){bs=s;best=p;}
    }
    if(best&&bs>aiRotQ(out,k)+1.5){substituteLive(live,five,i,best);live.aiIn[best.id]=live.minute;changes++;}
  }
}
rotateAI=(prev=>function(ids,five,live=null){
  if(!live)return prev(ids,five,live);
  try{return aiRotateLive(ids,five,live);}catch(e){console.error(e);return prev(ids,five,live);}
})(rotateAI);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
