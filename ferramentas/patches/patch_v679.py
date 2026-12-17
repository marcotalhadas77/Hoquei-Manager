"""V6.79 — fase 2 do 3D, passo 4: prolongamento e desempate por penáltis também em 3D («Sim, avança»).
Até aqui o `m3dWant` deixava de fora tudo o que acontecia com `live.et` (prolongamento) ou `live.so` (desempate).
- Prolongamento: os lances (`p2Collect` → `p2Build` com o registo `live.et.log`) passam em 3D como os outros. O marcador do 3D
  mostra o resultado certo: golos do tempo regulamentar (`live.a`/`live.b`) + golos do prolongamento antes deste lance (o lance
  é achado no `et.log` pelo minuto, nome e equipa); aviso de golo «Prolongamento · N′».
- Desempate por penáltis: cada penálti (`p2PenLance`, do ponto dos 5,4 m) passa em 3D com a regra dos livres da V6.78 (os outros
  dentro da área de baliza do outro meio-campo, o marcador parado à espera do apito). O `p2PenLance` embrulhado guarda o número
  do penálti (`L.so79`, posição em `live.so.shots`) e volta a arrumar os outros (também na pista 2D: o marcador do desempate
  pode não ser o que o lance de base escolheu). No 3D o resultado do jogo fica parado (tempo regulamentar + prolongamento) e o
  relógio passa a «PEN 2–1» com os penáltis marcados (sobe quando a bola entra); sem a repetição em câmara lenta (`R.noRep`),
  para os penáltis passarem um a seguir ao outro; aviso de golo «Desempate por grandes penalidades».
- Fora do separador Pista os lances do prolongamento e dos penáltis eram deitados fora (o `lvLanceSoon` só olhava para
  `live.events` e no desempate o separador nem mudava). Com o 3D ligado e pronto (`m3dTieOn`), um lance novo no `et.log` ou em
  `so.shots` (mais do que `P2.etN`/`P2.soN`) leva o ecrã à Pista como no tempo normal e o lance passa em 3D; no desempate o
  `lv2View` embrulhado faz a mesma troca de separador (Pista no penálti, depois volta ao separador escolhido). Sem 3D fica igual.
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


once("  if(live.et||live.so||!L?.ev||!L.st)return false;",
     "  if(!L?.ev||!L.st)return false;",
     "prolongamento e penáltis em 3D")

JS = r"""
// ===== V6.79 · prolongamento e desempate por penáltis em 3D =====
// penálti do desempate: guarda o número e arruma os outros na área do outro meio-campo (pista 2D e 3D)
p2PenLance=(prev=>function(live,s,minute){
  const L=prev(live,s,minute);
  try{
    if(L){
      const j=live?.so?.shots?.indexOf(s)??-1;if(j>=0)L.so79=j;
      const sh=L.acts?.[0]?.o;
      const others=[...L.st.A,...L.st.D].filter(q=>q.p&&q.p.role!=='GR'&&q.p!==sh).sort((a,b)=>a.y-b.y||a.x-b.x);
      others.forEach((q,k)=>{const t=M3FK_SLOT[k%8];q.x=t[0];q.y=t[1];});
    }
  }catch(e){console.error(e);}
  return L;
})(p2PenLance);
// fora do separador Pista os lances do prolongamento e dos penáltis perdiam-se: com o 3D pronto, o ecrã vai à Pista como no tempo normal
function m3dTieOn(live){return !!(live&&(live.et||live.so)&&p2Set().d3!==false&&M3D.st==='ready'&&M3D.match===live&&m3dOn());}
lvLanceSoon=(prev=>function(live){
  if(prev(live))return true;
  try{
    if(m3dTieOn(live)&&P2.match===live&&lvShowsPista()){
      if((live.et?.log?.length??0)>(P2.etN??0))return true;
      if((live.so?.shots?.length??0)>(P2.soN??0))return true;
    }
  }catch(e){console.error(e);}
  return false;
})(lvLanceSoon);
lv2View=(prev=>function(live){
  if(live?.so&&m3dTieOn(live)){let soon=false;LV.auto=true;try{soon=lvLanceSoon(live);}catch{}LV.auto=false;LV.tab=soon?'pista':(LV.userTab??'resumo');}
  return prev(live);
})(lv2View);
// marcador do 3D no prolongamento e nos penáltis
m3dRec=(prev=>function(L){
  const R=prev(L);
  try{
    const live=state.match,ev=L?.ev;
    if(R&&live&&ev){
      const a0=live.a??0,b0=live.b??0,et=live.et;
      if(live.so&&L.so79!=null){
        const sh=live.so.shots.slice(0,L.so79);
        R.sc=[a0+(et?.a??0),b0+(et?.b??0)];
        R.so=[sh.filter(x=>x.scored&&x.team===live.home).length,sh.filter(x=>x.scored&&x.team===live.away).length];
        R.noRep=1;R.gSub='Desempate por grandes penalidades';
      }else if(et&&!live.events.includes(ev)){
        const log=et.log||[];let j=-1;
        for(let k=log.length-1;k>=0;k--){const x=log[k];if(x.minute===ev.minute&&x.name===ev.name&&x.team===ev.team){j=k;break;}}
        const bf=j>=0?log.slice(0,j):log;
        R.sc=[a0+bf.filter(x=>x.scored&&x.team===live.home).length,b0+bf.filter(x=>x.scored&&x.team===live.away).length];
        R.gSub='Prolongamento · '+Math.max(1,Math.ceil(R.min))+'′';
      }
    }
  }catch(e){console.error(e);}
  return R;
})(m3dRec);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
