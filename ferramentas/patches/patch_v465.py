"""V4.65 · Os outros clubes evoluem (pedido do utilizador): projetos com investidor, ambição no mercado, jogadores atraídos
por projetos, pavilhões que crescem e crises financeiras.
- Projetos (`state.projects`, `prjSeason` uma vez por época, em agosto/setembro/outubro): 65% de hipótese de um clube médio
  (reputação 64–84, fora dos 6 grandes e do teu, metade das vezes do teu país) receber um investidor por 3 épocas, +25% de
  um segundo. Dinheiro por época (`investor`, «Investidor»): 14 meses da folha salarial do início (150 mil … 1,5 milhões).
  No fim: subiu 3+ pontos de reputação → projeto consolidado; senão o investidor sai. Pode sair a meio se o clube cair.
- Ambição: clubes com projeto querem melhorar os titulares mesmo sem falta na posição (`clubNeeds`), aceitam jogadores até
  20 pontos acima do seu nível e gastam até 60% do saldo (`clubWants`); contratações próprias na janela (`prjDeal`, até 3
  por janela) com salário 20% acima do justo (máx. 30 000 €).
- Jogadores atraídos: entre os outros clubes o jogador também decide (`prjWilling`: projeto vale +8 de reputação, titular
  prefere ficar, quem joga pouco quer ir, estrangeiro pesa a partir dos 29, clube em crise empurra para sair); propostas
  pelos teus jogadores de um clube com projeto: «Projeto ambicioso com investidor» a favor (`ofInterest`).
- Pavilhões (`state.arenaCap`, `clubArenas.get`): clube que subiu 8+ pontos de reputação (ou projeto consolidado) e tem
  dinheiro (2,5× o custo) amplia o pavilhão (35% de hipótese por época; +40%, mín. +300 lugares, até 6 000; no máximo uma
  vez em 4 épocas) — também o teu, pago pelo clube, com notícia.
- Notícias: projetos sempre; contratações dos projetos, obras e crises só dos clubes do teu país.
- Crises (`state.crisisM`/`state.crisis`): 3 meses seguidos com saldo negativo → notícia de crise; até recuperar, os 5 melhores
  jogadores ficam à venda («Crise financeira: o clube tem de vender», `trAiListing`) e os salários baixam nas renovações
  (`wgShrinking` do v463)."""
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
// ===== V4.65 · Clubes que evoluem: projetos com investidor, ambição, pavilhões e crises =====
financeTypes.investor='Investidor';
function prjList(){return state.projects??=[];}
function prjOf(id){if(!state)return null;const t=owningClub(id);return prjList().find(x=>x.team===t&&x.end==null)??null;}
function prjPay(id){const t=owningClub(id);return realDb.basePay?.[t]||squad(t).reduce((s,p)=>s+(p.wage||0),0);}
// notícias: projetos sempre; contratações, obras e crises só do teu país
function prjNews(id,text,always){try{if(!always&&clubs[id]?.country!==clubs[state.team]?.country)return;pushNews({kind:'club',mine:false,team:id,text});}catch{}}
function prjSeason(){
  const me=owningClub(state.team);
  // projetos em curso
  for(const x of prjList()){
    if(x.end!=null)continue;
    const gain=clubReputation(state,x.team)-x.rep0,yrs=state.year-x.year;
    if(yrs>=3){
      x.end=state.year;x.result=gain>=3?'ok':'fail';
      prjNews(x.team,gain>=3?'O projeto do '+club(x.team)+' cumpriu: em três épocas o clube subiu de patamar e o investidor fica como sócio maioritário.':'O investidor do '+club(x.team)+' saiu: o projeto não deu os resultados esperados. O clube vai ter de apertar o cinto.',true);
      continue;
    }
    if(yrs>=1&&gain<-2&&Math.random()<.5){x.end=state.year;x.result='fail';prjNews(x.team,'O investidor do '+club(x.team)+' abandonou o projeto a meio: os resultados não aparecem. O clube fica sem o dinheiro prometido.',true);continue;}
    if(yrs>=1&&x.paid!==state.year){x.paid=state.year;postFinance(state,x.team,'investor',x.amount,'Investidor · época '+state.year+'/'+(state.year+1));}
  }
  // novos projetos
  const pool=clubs.filter(c=>{if(parentOf.has(c.id)||c.id===me||WAGE_TIERS[c.name]||prjOf(c.id)||!(realDb.basePay?.[c.id]>0)||!state.finances[c.id])return false;
    if(prjList().some(x=>x.team===c.id&&x.end!=null&&state.year-x.end<4))return false;
    const r=clubReputation(state,c.id);return r>=64&&r<=84;});
  let n=(Math.random()<.65?1:0)+(Math.random()<.25?1:0);
  while(n-->0&&pool.length){
    let cand=pool;if(Math.random()<.5){const same=pool.filter(c=>c.country===clubs[me]?.country);if(same.length)cand=same;}
    const c=cand[Math.floor(Math.random()*cand.length)];pool.splice(pool.indexOf(c),1);
    const amount=Math.round(Math.max(150000,Math.min(1500000,prjPay(c.id)*14))/10000)*10000;
    prjList().push({team:c.id,year:state.year,rep0:clubReputation(state,c.id),amount,paid:state.year,signed:0});
    postFinance(state,c.id,'investor',amount,'Investidor · época '+state.year+'/'+(state.year+1));
    prjNews(c.id,'Novo projeto: um investidor entrou no '+club(c.id)+' com '+cash(amount)+' por época, durante três épocas. O objetivo é subir de patamar: o clube vai contratar acima do seu nível e pagar bem.',true);
  }
  // pavilhões que crescem
  for(const c of clubs){
    const id=c.id;if(parentOf.has(id)||!state.finances[id])continue;
    const up=clubReputation(state,id)-clubBaseStatic(c),ok=prjList().some(x=>x.team===id&&x.result==='ok'&&x.end===state.year);
    if(up<8&&!ok)continue;
    const caps=state.arenaCap??={};if(caps[id+'y']&&state.year-caps[id+'y']<4)continue;
    const cur=prjArenaCap(id);if(cur>=6000)continue;
    const cost=Math.round(Math.max(150000,cur*150)/10000)*10000;
    if(trBal(id)<cost*2.5)continue;
    if(id!==me&&Math.random()>.35)continue;
    const nw=Math.min(6000,Math.round(Math.max(cur+300,cur*1.4)/50)*50);
    postFinance(state,id,'works',-cost,'Ampliação do pavilhão');caps[id]=nw;caps[id+'y']=state.year;
    const t='O '+club(id)+' ampliou o pavilhão ('+cash(cost)+'): passa de '+cur.toLocaleString('pt-PT')+' para '+nw.toLocaleString('pt-PT')+' lugares.';
    if(id===me)pushNews({kind:'board',mine:true,team:id,text:'A direção aprovou as obras: '+t});else prjNews(id,t);
  }
}
function prjArenaCap(id){
  const a=clubArenas.get(id);if(a?.capacity)return a.capacity;
  const rep=clubReputation(state,id);return Math.round(Math.max(340,rep*16-360)/50)*50;
}
// lotação depois das obras (toda a parte do jogo que lê o pavilhão)
{const _get=clubArenas.get.bind(clubArenas);clubArenas.get=function(id){const a=_get(id);let c=null;try{c=state?.arenaCap?.[id];}catch{}return c?{...(a??{name:null}),capacity:c}:a;};}
// ambição: melhorar os titulares mesmo sem falta na posição
clubNeeds=(prev=>function(cid){
  const out=prev(cid);if(!prjOf(cid))return out;
  try{const sq=squad(cid).filter(p=>!p.retired);
    for(const role of Object.keys(TR_NEED)){if(out.some(n=>n.role===role))continue;
      const list=sq.filter(p=>p.role===role).sort((a,b)=>b.rating-a.rating),weak=list[TR_START[role]-1];
      if(weak)out.push({role,kind:'melhorar',bar:Math.round(weak.rating+3),why:'Projeto ambicioso: o investidor quer jogadores para subir de patamar.'});}}catch{}
  return out;
})(clubNeeds);
clubWants=(prev=>function(cid,p,fee){
  if(!prjOf(cid))return prev(cid,p,fee);
  const c=clubs[cid];if(!c||!p)return null;
  const need=clubNeeds(cid).find(n=>n.role===p.role);if(!need)return null;
  const lvl=teamLevel(cid);
  if(p.rating<Math.max(need.bar,lvl-2)||p.rating>lvl+20)return null;
  if(fee>Math.max(0,trBal(cid))*.6)return null;
  return {score:clubBase(c)+10+Math.random()*10,need,why:'Projeto ambicioso: o investidor quer jogadores para subir de patamar.'};
})(clubWants);
// o jogador decide entre os outros clubes (projetos)
function prjWilling(p,buyer){
  if(p.team===freeAgent)return true;
  const age=p.age??25,seller=owningClub(p.team);
  const sq=squad(p.team).filter(q=>!q.retired&&(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.rating-a.rating);
  const rank=sq.indexOf(p),starter=rank>=0&&rank<(p.role==='GR'?1:4);
  let s=(trRep(buyer)+(prjOf(buyer)?8:0)-trRep(seller))*1.5+(starter?-8:10)+(age>=30?4:0);
  if(clubs[buyer]?.country!==clubs[seller]?.country)s+=age>=29?-12:-3;
  if(state.crisis?.[seller])s+=12;
  s+=trHash(p.id,buyer%97+5)*20-10;
  return s>=0;
}
function prjDeal(x){
  const id=x.team;if(squad(id).filter(p=>!p.retired).length>=16)return false;
  const needs=clubNeeds(id);if(!needs.length)return false;
  const lvl=teamLevel(id),budget=Math.max(0,trBal(id)*.5),roles=new Set(needs.map(n=>n.role)),bar=r=>needs.find(n=>n.role===r)?.bar??0;
  const t=state.players.filter(p=>roles.has(p.role)&&!p.retired&&isTransferable(p)&&p.team!==id&&p.team!==state.team&&owningClub(p.team)!==owningClub(state.team)&&owningClub(p.team)!==id&&
    p.lastMove!==state.year&&p.preAgreed==null&&!activeLoan(p)&&minimumFee(p)<=budget&&(p.team===freeAgent||canRelease(p))&&p.rating>=Math.max(bar(p.role),lvl-2)&&p.rating<=lvl+20&&prjWilling(p,id));
  if(!t.length)return false;
  const short=t.map(p=>({p,s:p.rating+Math.random()*8})).sort((a,b)=>b.s-a.s).slice(0,4),sel=short[Math.floor(Math.random()*short.length)].p,seller=sel.team;
  const fee=seller===freeAgent?0:trRound(minimumFee(sel)*1.1);
  completeTransfer(sel,id,fee,2+Math.round(Math.random()));
  try{const f=clubFairWage(sel,id,trExpectedRole(sel,id));sel.wage=Math.min(WAGE_MAX,Math.max(sel.wage||0,Math.round(f*1.2/50)*50));}catch{}
  try{routeProdigy(sel,id);}catch{}
  x.signed=(x.signed??0)+1;
  prjNews(id,'Projeto do '+club(id)+': contratou '+sel.name+(seller===freeAgent?' (livre)':' ao '+club(seller)+' por '+cash(fee))+'.');
  return true;
}
aiMarketDay=(prev=>function(day){
  prev(day);
  try{const w=marketWindowOn(day);if(!w||!state?.projects)return;
    const d=new Date(day),last=(d.getUTCMonth()===9||d.getUTCMonth()===0)&&d.getUTCDate()===15,key=state.year+'-'+w;
    for(const x of prjList()){if(x.end!=null)continue;if(x.win!==key){x.win=key;x.winN=0;}
      if(x.winN<3&&Math.random()<(last?.6:.12)&&prjDeal(x))x.winN++;}}catch(e){console.error(e);}
})(aiMarketDay);
ofInterest=(prev=>function(o){
  const r=prev(o);
  try{if(r&&o&&prjOf(o.suitor)){const s=r.s+12,lvl=s>=12?'yes':s>=-6?'maybe':'no';
    return {...r,s,lvl,label:lvl==='yes'?'Quer ir':lvl==='maybe'?'Admite sair':'Não quer ir',pro:['Projeto ambicioso com investidor (paga bem)',...r.pro],why:lvl==='no'?r.why:['Projeto ambicioso com investidor (paga bem)',...r.pro].slice(0,3)};}}catch{}
  return r;
})(ofInterest);
// crises financeiras
trAiListing=(prev=>function(p,sameIn){
  const r=prev(p,sameIn);
  try{if(!r&&p&&clubs[p.team]&&state.crisis?.[owningClub(p.team)]&&isTransferable(p)&&p.lastMove!==state.year&&p.preAgreed==null&&owningClub(p.team)!==owningClub(state.team)){
    const same=squad(p.team).filter(q=>!q.retired).sort((a,b)=>b.rating-a.rating);if(same.indexOf(p)<5)return {kind:'lista',why:'Crise financeira: o clube tem de vender'};}}catch{}
  return r;
})(trAiListing);
function prjCrisisMonth(){
  const me=owningClub(state.team),m=state.crisisM??={},cr=state.crisis??={};
  for(const c of clubs){
    const id=c.id;if(parentOf.has(id)||id===me||!state.finances[id])continue;
    if(trBal(id)<0){m[id]=(m[id]??0)+1;if(m[id]===3&&!cr[id]){cr[id]=state.year;prjNews(id,'Crise financeira no '+club(id)+': três meses no vermelho. O clube vai vender os melhores jogadores e baixar salários.');}}
    else{delete m[id];if(cr[id]){delete cr[id];prjNews(id,'O '+club(id)+' saiu da crise: as contas voltaram ao verde.');}}
  }
}
monthlyDevelopment=(prev=>function(pm){
  prev(pm);
  try{if(!state?.finances)return;prjCrisisMonth();
    const mo=pm%12;if((mo===7||mo===8||mo===9)&&state.prjYear!==state.year){state.prjYear=state.year;prjSeason();}}catch(e){console.error(e);}
})(monthlyDevelopment);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
