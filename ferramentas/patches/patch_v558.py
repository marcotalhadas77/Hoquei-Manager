"""V5.58 · pedido do utilizador (05/12/2026, «Limitar à principal»):
- Uma equipa B nunca fica acima da sua equipa principal: a reputação da B (`state.clubReputations`) nunca passa a da
  principal (`bt58Cap`, depois de cada jogo em `updateClubReputation` e ao abrir uma gravação em `validate`) e, no
  Ranking Clubes, a pontuação da B fica sempre um pouco abaixo da principal (`clubRanking` embrulhado, volta a ordenar).
  Num teste, o FC Barcelona B chegou a 11.º do ranking mundial em duas épocas."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.58 · equipas B nunca acima da equipa principal =====
function bt58Cap(s){
  const rep=s?.clubReputations;if(!Array.isArray(rep))return;
  for(const [b,parent] of parentOf){
    if(Number.isFinite(rep[b])&&Number.isFinite(rep[parent])&&rep[b]>rep[parent])rep[b]=rep[parent];
  }
}
updateClubReputation=(prev=>function(...a){const r=prev.apply(this,a);try{bt58Cap(state);}catch(e){console.error(e);}return r;})(updateClubReputation);
validate=(prev=>function(s,...a){const r=prev.call(this,s,...a);try{bt58Cap(s);}catch(e){console.error(e);}return r;})(validate);
clubRanking=(prev=>function(...a){
  try{bt58Cap(state);}catch(e){console.error(e);}
  const rows=prev.apply(this,a);
  const score=new Map(rows.map(r=>[r.id,r.score]));
  let changed=false;
  for(const r of rows){
    const parent=parentOf.get(r.id);
    if(parent==null||!score.has(parent))continue;
    const cap=Math.round((score.get(parent)-0.1)*10)/10;
    if(r.score>cap){r.score=cap;changed=true;}
  }
  if(!changed)return rows;
  const pos=new Map(rows.map((r,i)=>[r.id,i]));
  return rows.sort((a,b)=>b.score-a.score||pos.get(a.id)-pos.get(b.id));
})(clubRanking);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.58 aplicado")
