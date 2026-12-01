"""V4.63 · Os salários acompanham o nível do clube ao longo da carreira (escolha do utilizador: pelas contratações e
renovações, nunca a subir todos de uma vez).
- Nível salarial de um clube (`clubWageLevel`): média dos 6 salários mais altos da equipa A, mas nunca abaixo de 80% do que
  pagam os clubes com a mesma reputação no início (`repWageLevel`, tirado da base) — um clube que cresce passa a pagar como
  os do seu novo nível.
- Salário justo (`clubFairWage`) = nível × estatuto (peça-chave 1,1 · titular 0,85 · rotação 0,5 · suplente 0,3 · promessa
  0,25) × qualidade do jogador face aos 6 melhores do plantel (0,6…1,3), nunca acima do teto de 20 000 € (`WAGE_TOP`).
- Contratações: o empresário pede pelo menos o salário justo no clube comprador (`trSetupTerms`); a IA paga-o quando
  contrata (`completeTransfer`).
- Renovações: os teus jogadores pedem pelo menos 90% do justo (`rnStart`, no máximo +60% de uma vez); a IA ajusta na
  renovação automática (`closeContracts`: sobe até ao justo, no máximo +50%; num clube que perdeu reputação ou tem saldo negativo, quem ganha
  mais de 130% do justo desce 15%, `wgShrinking`).
- Receitas: clube que ganhou reputação recebe «Apoio de sócios e empresas» todos os meses (`growthSupportOf`: aumento da
  reputação × folha salarial do início; os 6 grandes já têm o «Apoio do clube» do patch v460)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("n.demand=Math.round(w/50)*50;n.expRole=trExpectedRole(p,buyer);n.expYears=p.age>=31?1:p.rating>=70?3:2;n.patience=4;",
     "n.demand=Math.round(w/50)*50;n.expRole=trExpectedRole(p,buyer);n.expYears=p.age>=31?1:p.rating>=70?3:2;n.patience=4;"
     "try{n.demand=Math.max(n.demand,clubFairWage(p,buyer,n.expRole));}catch{}", "tr-demand")
once("  n.demand=Math.max(n.demand,Math.round((p.wage??0)*1.03/50)*50);\n  const hint=Math.max(",
     "  n.demand=Math.max(n.demand,Math.round((p.wage??0)*1.03/50)*50);\n"
     "  try{const f=Math.round(Math.min(clubFairWage(p,p.team,n.expRole)*.9,Math.max(p.wage??0,300)*1.6)/50)*50;n.demand=Math.max(n.demand,f);}catch{}\n"
     "  const hint=Math.max(", "rn-demand")

JS = r"""
// ===== V4.63 · Salários pelo nível do clube (contratações e renovações) e receitas pela reputação =====
const WAGE_TOP=20000;
const WG_ROLE={chave:1.1,titular:.85,rotacao:.5,suplente:.3,promessa:.25,jovem:.25};
const wgTop=list=>{const w=list.filter(x=>x>0).sort((a,b)=>b-a).slice(0,6);return w.length?w.reduce((s,x)=>s+x,0)/w.length:0;};
let wgRepTable=null;
function repWageLevel(rep){
  if(!wgRepTable){
    wgRepTable=[];baseStaticDepth++;
    try{for(const c of clubs){if(parentOf.has(c.id))continue;const r=realDb.rosters[c.id];if(!r?.length)continue;
      const top=wgTop(r.map(e=>realDb.players[e[2]]?.[8]||0));if(top>0)wgRepTable.push([clubBaseStatic(c),top]);}}
    finally{baseStaticDepth--;}
  }
  for(const d of [2,4,7]){const near=wgRepTable.filter(([r])=>Math.abs(r-rep)<=d);if(near.length>=3)return near.reduce((s,[,w])=>s+w,0)/near.length;}
  return 0;
}
function clubWageLevel(team,exclude){
  const t=owningClub(team);
  const own=wgTop(squad(t).filter(q=>!q.retired&&q.id!==exclude).map(q=>q.wage||0));
  let rep=70;try{rep=clubReputation(state,t);}catch{}
  return Math.max(own,repWageLevel(Math.round(rep))*.8);
}
function clubFairWage(p,team,role){
  const t=owningClub(team);if(!clubs[t]||team===freeAgent)return 0;
  const top=squad(t).filter(q=>!q.retired&&q.id!==p.id&&(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.rating-a.rating).slice(0,p.role==='GR'?2:5);
  const avg=top.length?top.reduce((s,q)=>s+q.rating,0)/top.length:p.rating;
  const q=Math.max(.6,Math.min(1.3,1+(p.rating-avg)*.03));
  return Math.min(WAGE_TOP,Math.round(clubWageLevel(t,p.id)*(WG_ROLE[role]??.4)*q/50)*50);
}
// a IA paga o salário do seu nível quando contrata
completeTransfer=(prev=>function(p,buyer,...a){
  const r=prev(p,buyer,...a);
  try{if(p&&buyer!==freeAgent&&clubs[buyer]&&owningClub(buyer)!==owningClub(state.team)){
    const f=clubFairWage(p,buyer,trExpectedRole(p,buyer));if(f>(p.wage||0))p.wage=f;}}catch{}
  return r;
})(completeTransfer);
// renovações automáticas da IA: ajustar ao nível do clube
// (só baixam salários os clubes que perderam reputação ou estão com o saldo negativo)
function wgShrinking(team){const t=owningClub(team);try{return clubReputation(state,t)<clubBaseStatic(clubs[t])-3||trBal(t)<0;}catch{return false;}}
closeContracts=(prev=>function(s,...a){
  const due=s.players.filter(p=>p&&!p.retired&&p.contractEnd!=null&&p.contractEnd<s.year&&clubs[p.team]&&owningClub(p.team)!==owningClub(s.team));
  const r=prev(s,...a);
  try{for(const p of due){
    if(p.contractEnd!==s.year||!clubs[p.team])continue;
    const w=p.wage||0,f=clubFairWage(p,p.team,trExpectedRole(p,p.team));if(!f)continue;
    if(f>w)p.wage=Math.round(Math.min(f,Math.max(w,300)*1.5)/50)*50;
    else if(w>f*1.3&&wgShrinking(p.team))p.wage=Math.round(Math.max(f*1.3,w*.85)/50)*50;
  }}catch(e){console.error(e);}
  return r;
})(closeContracts);
// receitas: clube que cresceu em reputação recebe apoio de sócios e empresas
(function(){
  if(realDb.basePay)return;
  const pay={};
  for(const [gid,r] of Object.entries(realDb.rosters)){const own=owningClub(Number(gid));for(const e of r)pay[own]=(pay[own]??0)+(realDb.players[e[2]]?.[8]||0);}
  realDb.basePay=pay;
})();
function growthSupportOf(team){
  const t=owningClub(team),c=clubs[t];if(!c||realDb.wageSupport?.[t])return 0;
  const base=realDb.basePay?.[t]||0;if(!base||!state?.clubReputations)return 0;
  let k=1;try{k=moneyRepF(clubReputation(state,t))/moneyRepF(clubBaseStatic(c));}catch{}
  return k>1.02?Math.round(base*(k-1)/100)*100:0;
}
payMonthlyWages=(prev=>function(){
  const before=state?.wageMonth;prev();const after=state?.wageMonth;
  if(before===undefined||after===undefined||after<=before||!state.finances)return;
  const label=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
  for(let m=before+1;m<=after;m++){
    if(m%12===6)continue;
    for(const c of clubs){if(parentOf.has(c.id))continue;const v=growthSupportOf(c.id);
      if(v>0&&state.finances[c.id])postFinance(state,c.id,'clubSupport',v,'Apoio de sócios e empresas (clube em crescimento) · '+label[m%12]);}
  }
})(payMonthlyWages);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
