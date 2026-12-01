"""V4.50 · Os outros clubes também melhoram as condições ao longo do tempo (todos os meses, exceto julho):
- Condições de Treino (1–5): obras quando o clube tem dinheiro (saldo ≥ 5× o custo), até ao teto da sua dimensão
  (estrelas do clube); ~3% por mês → cerca de uma vez a cada 3 épocas;
- Condições das Camadas Jovens (0–100): investimento na formação (+4 a +8) com saldo ≥ 6× o custo, até 20 pontos acima
  do nível de partida; ~4% por mês;
- pagam como o teu clube (tipos «works» e «youth» nas finanças); os clubes da tua liga dão notícia."""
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
// ===== V4.50 · Os outros clubes melhoram as condições =====
function aiFacilMonth(pm){
  if(pm%12===6||!state?.finances)return;
  const me=owningClub(state.team),myLeague=(()=>{try{return trLeague(state.team);}catch{return -1;}})();
  for(const c of clubs){
    const id=c.id;if(owningClub(id)!==id||id===me||!state.finances[id])continue;
    const bal=trBal(id),stars=clubStarValue(id);
    const news=t=>{try{if(myLeague>=0&&trLeague(id)===myLeague)pushNews({kind:'club',mine:false,team:id,text:t});}catch{}};
    // Condições de Treino
    const f=facilOf(id),cap=Math.min(5,Math.round(1+stars*.8)+1),cost=facilCost(id);
    if(f<cap&&bal>=cost*5&&Math.random()<.03){
      postFinance(state,id,'works',-cost,'Obras nas condições de treino');state.facil[id]=f+1;
      news('O '+club(id)+' fez obras nas condições de treino ('+money(cost)+'): passam a '+(f+1)+' estrelas.');
    }
    // Condições das Camadas Jovens
    const v=youthFacility(id),ycap=Math.min(95,facilityBase(id)+20);
    const ycost=Math.round(Math.max(8000,Math.min(60000,Math.max(0,bal)*.03))/1000)*1000;
    if(v<ycap&&bal>=ycost*6&&Math.random()<.04){
      postFinance(state,id,'youth',-ycost,'Investimento na formação');
      const after=youthFacilityRaise(id,4+Math.floor(Math.random()*5));
      if(Math.floor(after/20)>Math.floor(v/20))news('O '+club(id)+' investiu na formação ('+money(ycost)+'): as condições das camadas jovens melhoraram.');
    }
  }
}
monthlyDevelopment=(prev=>function(pm){prev(pm);try{aiFacilMonth(pm);}catch(e){console.error(e);}})(monthlyDevelopment);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
