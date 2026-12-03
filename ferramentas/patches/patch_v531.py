"""V5.31 · Superioridade numérica decisiva e treinadores que rodam a partir dos 80% (indicações do utilizador).
- Cartão azul (2 minutos com menos um): a equipa com mais um marca em ~65% dos castigos, contando o livre direto
  quando o há (antes ~25%). No jogo ao vivo, em cada minuto de superioridade a equipa com mais um pode ter uma
  oportunidade extra de golo (`PP531.extra`, `q` alto), com o rematador e quem assiste escolhidos pelos atributos.
  O castigo acaba quando sofrem golo (`powerPlayGoal`, já existia).
- Rotação dos treinadores adversários no jogo ao vivo: só tiram jogadores abaixo de 80% de energia (`PP531.rot`),
  e a partir daí trocam pelo melhor suplente com +10 de energia, desde que não seja mais de 12 pontos pior
  (`PP531.gap`; o cansaço também pesa mais em `aiRotQ`).
- Para a média de golos por jogo não subir (+1 golo/jogo com a superioridade), fora da superioridade 14% das
  oportunidades ao vivo não chegam a acontecer (`PP531.cut`).
- O treinador adversário olha para o cansaço de 2 em 2 minutos (antes de 3 em 3).
- Jogos simulados: os treinadores trocam quem está abaixo de 80% por um suplente com +10 de energia (antes +16)."""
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
// ===== V5.31 · Superioridade numérica decisiva e rotação a partir dos 80% =====
const PP531={extra:.82,q:1.12,rot:80,gap:12,cut:.14};
function pp531Adv(live){
  if(!live||live.so)return null;
  const a=servingSuspensions(live,live.home).length,b=servingSuspensions(live,live.away).length;
  return a===b?null:(a>b?'b':'a');
}
queueMinute=(prev=>function(live){
  const n0=live?.actionQueue?.length??0;
  const r=prev(live);
  try{
    const side=pp531Adv(live);
    // fora da superioridade há um pouco menos de perigo, para a média de golos por jogo não subir
    if(!side&&live?.actionQueue&&PP531.cut>0){const q=live.actionQueue;
      for(let i=q.length-1;i>=n0;i--)if(q[i]?.type==='shot'&&!q[i].pp531&&Math.random()<PP531.cut)q.splice(i,1);}
    if(side&&Math.random()<PP531.extra){
      const team=side==='a'?live.home:live.away;
      const sk=activeFive(live,team).slice(1).map(id=>state.players[id]).filter(Boolean);
      if(sk.length){
        const sh=plPick(sk,p=>{const s=plSk(p);return s.finishing+s.shooting+2;});
        const others=sk.filter(p=>p!==sh),as=others.length?plPick(others,p=>{const s=plSk(p);return s.passing+s.vision+2;}):null;
        (live.actionQueue??=[]).push({side,type:'shot',buildUp:'organized',scorer:sh.id,assist:as?.id??null,q:PP531.q,pp531:true});
        plAdd(live,sh.id,'rem');plAdd(live,sh.id,'remP');plTeam(live,side).rem++;
      }
    }
  }catch(e){console.error(e);}
  return r;
})(queueMinute);
// treinador adversário ao vivo: o cansaço conta a partir dos 80% (olha de 2 em 2 minutos)
aiRotateMinute=function(live){const m=live.minute;return m>=2&&m<matchLength&&(m%2===0||m===matchLength/2);};
aiRotQ=function(p,k){const f=p.fitness??100;return (p.rating??50)-Math.max(0,PP531.rot-f)*k*1.6-Math.max(0,50-f)*k*1.5;};
aiRotateLive=function(ids,five,live){
  const k=live.aiRotK??=(.55+Math.random()*.2);
  live.aiIn??={};let changes=0;
  const order=five.map((id,i)=>i).filter(i=>i>0&&five[i]!=null).sort((a,b)=>(state.players[five[a]]?.fitness??100)-(state.players[five[b]]?.fitness??100));
  for(const i of order){
    if(changes>=2)break;
    const out=state.players[five[i]];if(!out||out.role==='GR'||isSuspended(live,out.id))continue;
    if((out.fitness??100)>=PP531.rot)continue;
    if(live.minute-(live.aiIn[out.id]??-99)<4)continue;
    let best=null,bs=-1e9;
    for(const id of ids){
      const p=state.players[id];
      if(!p||five.includes(id)||p.role==='GR'||!canEnterLive(p,live)||p.fitness<out.fitness+10)continue;
      const s=aiRotQ(p,k)-(p.role!==out.role?3:0);
      if(s>bs){bs=s;best=p;}
    }
    if(best&&(bs>aiRotQ(out,k)+.5||(best.rating??50)>=(out.rating??50)-PP531.gap)){substituteLive(live,five,i,best);live.aiIn[best.id]=live.minute;changes++;}
  }
};
// jogos simulados: troca quem está abaixo de 80% por um suplente mais fresco
rotateAI=(prev=>function(ids,five,live=null){
  if(live)return prev(ids,five,live);
  try{
    for(let i=1;i<five.length;i++){
      const inPlay=state.players[five[i]];if(!inPlay||(inPlay.fitness??100)>=PP531.rot)continue;
      const bench=ids.filter(id=>!five.includes(id)&&state.players[id].role!=='GR');
      const fresh=sortPlayers(bench.map(id=>state.players[id]).filter(p=>p.fitness>=inPlay.fitness+10))[0];
      if(fresh)five[i]=fresh.id;
    }
  }catch(e){console.error(e);return prev(ids,five,live);}
})(rotateAI);
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
