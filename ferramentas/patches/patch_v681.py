"""V6.81 — festejos variados no 3D (fase 2 do 3D, passo 5; «Sim, avança»).
O jogo diz ao 3D o contexto de cada golo (`m3dCel` no `m3dRec` embrulhado → `R.cel`) e o 3D escolhe o festejo
(`ferramentas/motor3d/jogo3d.js`, entra pelo patch v673):
- Contexto: normal · grande (golo do empate ou da vantagem nos últimos 5 minutos, golo no prolongamento, hat-trick) ·
  calmo (já ganhava por 3 ou mais) · vamos (continua a perder por 2 ou mais); desempate por penáltis: penálti normal,
  penálti decisivo (`soDecided` com os penáltis até este) e defesa decisiva (ou penálti falhado que decide).
- Aviso de golo do 3D com a frase do golo: Abre o marcador, Golo do empate, Passa para a frente, Bis, Hat-trick, Póquer,
  Mão cheia; «Penálti decisivo · X ganha»; na defesa decisiva «DEFESA!» em vez de «GOLO!» e o marcador não muda.
- 3D: caminho do marcador (canto, de joelhos a deslizar, junto dos adeptos, ao banco; cada jogador tem o seu preferido,
  que sai 2 vezes em 3), gestos do marcador e de cada colega (braços no ar, punho, chamar o público, aplaudir, abraço),
  quem sofreu (desanimado, desaprovar, ou vai logo para o meio para a saída de bola); «vamos» = o marcador volta logo
  para o meio a chamar os colegas; calmo = dois colegas cumprimentam e voltam; penálti no desempate = punho e volta;
  penálti decisivo = todos correm para o marcador; defesa decisiva = todos correm para o guarda-redes.
- Correção (V6.80): nos penáltis do desempate o lance real escolhido para o livre direto ficava «pendurado» (os passos
  eram trocados pelos do penálti) e um jogador ficava sem posição no 3D; agora tira-se e o desempate usa um lance real de
  penálti (ou um livre direto real encolhido para os 5,4 m), como os penáltis durante o jogo.
Gravações e carreiras não mudam.
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


JS = r"""
// ===================== V6.81 · festejos variados no 3D =====================
// O 3D recebe o contexto do golo (R.cel) e escolhe o festejo: t = normal · grande (empate ou vantagem nos últimos
// 5 minutos, golo no prolongamento, hat-trick) · calmo (já ganhava por 3 ou mais) · vamos (continua a perder por 2 ou mais);
// no desempate: so, dec (este penálti decide) e win (1 = ganha a casa, 0 = o visitante). lab = frase para o aviso de golo.
function m3dCel(L,R){
  const live=state?.match,ev=L?.ev;if(!live||!ev||!R)return null;
  const sh=R.acts.filter(a=>a.k==='shot').pop(),sid=sh?.f??null;
  if(live.so&&L.so79!=null){
    const S=live.so.shots.slice(0,L.so79+1),hs=S.filter(x=>x.scored&&x.team===live.home).length,as=S.filter(x=>x.scored&&x.team===live.away).length;
    let dec=false;try{dec=!!soDecided({shots:S,score:[hs,as]});}catch{}
    return {so:1,dec,sid,win:dec?(hs>as?1:0):-1};
  }
  if(R.outc!=='golo')return {sid};
  const att=R.att,me=R.sc?.[att?0:1]??0,op=R.sc?.[att?1:0]??0,d0=me-op,d1=d0+1;
  const isG=e=>e&&(e.type==='goal'||(e.type==='direct'&&e.scored));
  const inET=!!live.et&&!live.events.includes(ev),late=inET||(R.min??0)>=45;
  // golos de quem marcou neste jogo, com este (no prolongamento também os do prolongamento)
  const k=live.events.indexOf(ev),bef=k>=0?live.events.slice(0,k):live.events.slice();
  let n=1+bef.filter(e=>isG(e)&&e.team===ev.team&&e.name===ev.name).length;
  if(inET){const log=live.et?.log||[];let j=log.indexOf(ev);if(j<0)j=log.length;n+=log.slice(0,j).filter(x=>x.scored&&x.team===ev.team&&x.name===ev.name).length;}
  let t='normal';
  if(d0>=3)t='calmo';else if(d1<=-2)t='vamos';
  if(n===3||inET||(late&&(d1===0||d1===1)))t='grande';
  let lab='';
  if(n===3)lab='Hat-trick';else if(n===4)lab='Póquer';else if(n>=5)lab='Mão cheia';
  else if(d1===0)lab='Golo do empate';
  else if(d0===0)lab=me+op===0?'Abre o marcador':'Passa para a frente';
  else if(n===2)lab='Bis';
  return {t,sid,n,lab,late};
}
m3dRec=(prev=>function(L){
  const R=prev(L);
  try{
    if(R){const C=m3dCel(L,R),live=state?.match;R.cel=C;
      if(C?.lab&&R.gSub)R.gSub=/ · [^·]*′$/.test(R.gSub)?R.gSub.replace(/ · ([^·]*′)$/,' · '+C.lab+' · $1'):R.gSub+' · '+C.lab;
      if(C?.so&&C.dec&&live){
        if(R.outc==='golo')R.gSub='Penálti decisivo · '+club(C.win?live.home:live.away)+' ganha';
        else if(C.win===1-R.att){const gk=R.ents.find(e=>e.gk&&e.team!==R.att),sv=R.outc==='defesa';
          R.gBig=sv?'DEFESA!':'VITÓRIA!';R.gWho=(sv&&gk?String(gk.name).replace(/[“”"«»]/g,'')+' · ':'')+club(C.win?live.home:live.away);
          R.gSub=sv?'Defesa decisiva · ganha o desempate':'Penálti falhado · ganha o desempate';}
      }
    }
  }catch(e){console.error(e);}
  return R;
})(m3dRec);
// V6.81: penáltis com lance real. Dentro do p2PenLance o lance real escolhido para o livre direto ficava pendurado
// (os passos eram trocados pelos do penálti): no desempate um jogador ficava sem posição no 3D. Agora tira-se e,
// no desempate, escolhe-se um lance real de penálti (ou um livre direto real encolhido para os 5,4 m), como durante o jogo.
p2PenLance=(prev=>function(live,s,minute){
  const L=prev(live,s,minute);
  try{
    if(L){
      if(L.lr80&&!L.acts.some(a=>a.rt0!=null))L.lr80=null;
      if(L.so79!=null&&LR80.on&&!lr80Apply(live,{type:'direct',pen:true,team:s.team,name:s.name,keeper:s.keeper,scored:s.scored,minute},L))L.lr80=null;
    }
  }catch(e){console.error(e);if(L)L.lr80=null;}
  return L;
})(p2PenLance);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "JS")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
