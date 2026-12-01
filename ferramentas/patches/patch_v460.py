"""V4.60 · Salários reais (indicações do utilizador): o melhor jogador do Benfica ganha 20 000 € por mês; só os três
grandes portugueses e o Barcelona pagam a nível de elite (orçamentos ≈ 4 milhões); Oliveirense e Barcelos são projetos
fortes; os clubes do meio da tabela e os espanhóis fora do Barcelona têm salários muito mais baixos (ficam como na base v9,
que já bate com a realidade: Liceo 616 mil € ≈ 640 mil reais).
- Benfica, FC Porto, Sporting e FC Barcelona: salários ×20000/8500 (8 500 → 20 000 €), capital inicial 4,0 / 3,8 / 3,7 /
  4,0 milhões; UD Oliveirense e OC Barcelos: salários e capital ×1,5; equipas B pagas pelo clube principal também.
- «Apoio do clube às modalidades» (nova receita mensal `clubSupport`, exceto julho): os clubes ecléticos pagam a secção
  (nos fortes, empresas e patrocinadores); cobre o aumento da folha salarial da base (`realDb.wageSupport`, ≈ 95 mil €/mês no
  Benfica) e acompanha a reputação do clube (70%…130%, `clubSupportOf`). A bilheteira e os outros prémios não mudam
  (multiplicar a bilheteira dava lucros enormes ao Barcelona, que tem um pavilhão muito grande).
- O capital maior também sobe o salário do treinador, os da formação e o custo das obras.
- Gravações antigas: salários, treinadores, acordos futuros e limite salarial convertidos uma vez (`state.wage460`)."""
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
// ===== V4.60 · Salários reais (teto 20 000 €/mês) e apoio do clube às modalidades =====
// elite: os 3 grandes portugueses e o Barcelona (salários ×20000/8500, orçamento ≈ 4 milhões);
// fortes: Oliveirense e Barcelos (×1,5); os outros ficam como na base v9 (meio da tabela e Espanha fora do Barcelona)
const WAGE_TIERS={'Benfica':[20000/8500,4000000],'FC Porto':[20000/8500,3800000],'Sporting':[20000/8500,3700000],'FC Barcelona':[20000/8500,4000000],
  'UD Oliveirense':[1.5,0],'OC Barcelos':[1.5,0]};
function wageTierOf(team){const c=clubs[owningClub(team)];return c?WAGE_TIERS[c.name]??null:null;}
function wageCurve(s,team){const t=wageTierOf(team);return s>0&&t?Math.round(s*t[0]/50)*50:s;}
(function(){
  if(realDb.wageSupport)return;
  const sup={};
  for(const [gid,r] of Object.entries(realDb.rosters)){
    const t=wageTierOf(Number(gid));if(!t)continue;
    const own=owningClub(Number(gid));
    for(const e of r){const p=realDb.players[e[2]];if(p&&p[8]>0){const w=Math.round(p[8]*t[0]/50)*50;sup[own]=(sup[own]??0)+w-p[8];p[8]=w;}}
    const info=realDb.info[gid];
    if(info&&info[5]>0&&own===Number(gid))info[5]=t[1]||Math.round(info[5]*t[0]/1000)*1000;
  }
  realDb.wageSupport=sup;
})();
// apoio do clube às modalidades (os grandes clubes ecléticos pagam a secção; nos fortes, empresas e patrocinadores):
// cobre por mês o aumento da folha salarial da base; acompanha a reputação do clube (70%…130%)
financeTypes.clubSupport='Apoio do clube';
const moneyRepF=r=>1+Math.max(0,(r??70)-70)/16;
function clubSupportOf(team){
  const t=owningClub(team),base=realDb.wageSupport?.[t];if(!base||!clubs[t])return 0;
  let k=1;try{if(state?.clubReputations)k=moneyRepF(clubReputation(state,t))/moneyRepF(clubBaseStatic(clubs[t]));}catch{}
  return Math.round(base*Math.max(.7,Math.min(1.3,k))/100)*100;
}
payMonthlyWages=(prev=>function(){
  const before=state?.wageMonth;prev();const after=state?.wageMonth;
  if(before===undefined||after===undefined||after<=before||!state.finances)return;
  const label=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
  for(let m=before+1;m<=after;m++){
    if(m%12===6)continue;
    for(const id of Object.keys(realDb.wageSupport??{}).map(Number)){
      const v=clubSupportOf(id);
      if(v>0&&state.finances[id])postFinance(state,id,'clubSupport',v,'Apoio do clube às modalidades · '+label[m%12]);
    }
  }
})(payMonthlyWages);
newCareer=(prev=>function(...a){const s=prev(...a);if(s)s.wage460=true;return s;})(newCareer);
// gravações antigas: converter uma vez
renderView=(prev=>function(){
  try{
    if(state?.players&&state.finances&&!state.wage460){
      state.wage460=true;
      for(const p of state.players)if(p&&p.wage>0&&p.team>=0)p.wage=wageCurve(p.wage,playerContractClub(p));
      for(const c of state.coaches??[])if(c&&c.team!=null&&c.wage>0)c.wage=Math.max(c.wage,coachWage(c.team));
      for(const x of state.futureTransfers??[])if(x&&x.wage>0)x.wage=wageCurve(x.wage,x.buyer);
      if(state.trBudget&&state.trBudget.year===state.year){state.trBudget.wage=Math.max(state.trBudget.wage,Math.round(trWageTotal()*1.08/100)*100);}
    }
  }catch(e){console.error(e);}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
