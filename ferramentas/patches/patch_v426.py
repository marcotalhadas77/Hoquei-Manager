"""V4.26 · Interesse em jogadores e transferências da IA com o modelo do CM4 (lido com o REA):
- cada clube calcula as suas necessidades por posição a partir do plantel (falta gente na posição, ou o titular
  mais fraco da posição está abaixo do nível do clube);
- um clube só se interessa por um jogador se ele preencher uma necessidade (ser útil ou melhorar a posição),
  se o valor couber na verba (no máximo 40% do saldo) e se o nível do jogador combinar com o do clube;
- entre os clubes interessados avança o mais importante (com um pouco de acaso entre os melhores);
- no máximo 3 propostas abertas por jogador; jogadores na lista podem receber propostas abaixo do valor
  quando o clube não chega ao preço;
- a mensagem e a proposta dizem porquê («Procuram um avançado: só têm 3»);
- os rumores e os negócios entre clubes da IA seguem as mesmas necessidades."""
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
// ===== V4.26 · Necessidades dos clubes e interesse (modelo CM4) =====
const TR_NEED={GR:2,DefesaMedio:4,Avancado:4},TR_START={GR:1,DefesaMedio:2,Avancado:2};
const TR_ROLE_TXT={GR:['guarda-redes','guarda-redes'],DefesaMedio:['defesa/médio','defesas/médios'],Avancado:['avançado','avançados']};
function teamLevel(cid){const r=squad(cid).filter(p=>!p.retired).map(p=>p.rating).sort((a,b)=>b-a).slice(0,5);return r.length?r.reduce((s,x)=>s+x,0)/r.length:50;}
function clubNeeds(cid){
  const sq=squad(cid).filter(p=>!p.retired&&!(typeof activeLoan==='function'&&activeLoan(p)&&p.team!==cid)),lvl=teamLevel(cid),out=[];
  for(const role of Object.keys(TR_NEED)){
    const list=sq.filter(p=>p.role===role).sort((a,b)=>b.rating-a.rating),[one,many]=TR_ROLE_TXT[role];
    if(list.length<TR_NEED[role]){
      out.push({role,kind:'falta',bar:Math.round(Math.min(lvl-8,(list.at(-1)?.rating??lvl-8))),why:'Procuram um '+one+': só têm '+list.length+' '+(list.length===1?one:many)+' no plantel.'});
    }else{
      const weak=list[TR_START[role]-1];
      if(weak&&weak.rating<lvl-5)out.push({role,kind:'melhorar',bar:Math.round(weak.rating+2),why:'Querem melhorar a posição de '+one+': o titular mais fraco está abaixo do nível da equipa.'});
    }
  }
  return out;
}
function clubWants(cid,p,fee){
  const c=clubs[cid];if(!c||!p)return null;
  const need=clubNeeds(cid).find(n=>n.role===p.role);if(!need)return null;
  const lvl=teamLevel(cid),prodigy=(p.age??25)<=21&&(p.potential??0)>=Math.max(70,lvl+4);
  if(p.rating<need.bar&&!prodigy)return null;
  if(p.rating<lvl-10&&!prodigy)return null;
  if(p.rating>lvl+14)return null;
  if(fee>trBal(cid)*.4)return null;
  const score=clubBase(c)+(need.kind==='falta'?6:3)+(c.country===clubs[state.team]?.country?5:0)+(prodigy?4:0)+Math.random()*10;
  return {score,need,why:prodigy&&p.rating<need.bar?'Veem nele uma grande promessa para o futuro.':need.why};
}
function interestedClubs(p,fee,extra){
  const own=owningClub(p.team);
  return clubs.filter(c=>c.id!==p.team&&!parentOf.has(c.id)&&owningClub(c.id)!==own&&owningClub(c.id)!==owningClub(state.team)&&!refusesComparableClub(p.team,c.id)&&!(p.team===state.team&&ofIn().some(o=>o.suitor===c.id&&(o.status==='open'||o.status==='final')))&&(!extra||extra(c)))
    .map(c=>({c,w:clubWants(c.id,p,fee)})).filter(x=>x.w).sort((a,b)=>b.w.score-a.w.score);
}
function pickBest(list){const top=list.slice(0,3);if(!top.length)return null;const r=Math.random();return top[r<.6||top.length===1?0:r<.85||top.length===2?1:2];}
let ofWhyNext=null;
pushNews=(prev=>function(item){if(ofWhyNext&&item?.ofLink){item={...item,text:item.text.replace(/\.\s*Responde em/,'. '+ofWhyNext+' Responde em')};}return prev(item);})(pushNews);
// propostas pelos teus jogadores: só de quem precisa
trAiOfferForUser=function(){
  const pool=ixSquad().filter(p=>isTransferable(p)&&p.lastMove!==state.year&&p.preAgreed==null&&canRelease(p)&&!activeLoan(p)&&ofIn().filter(o=>o.pid===p.id&&(o.status==='open'||o.status==='final')).length<3);
  const w=p=>({lista:4,dispensavel:4,disp:1.5,none:1,emprest:.4,intrans:.15}[trStatus(p)]??1)*(.5+p.rating/100);
  for(let tries=0;tries<4&&pool.length;tries++){
    const tot=pool.reduce((s,p)=>s+w(p),0);if(!tot)return;
    let r=Math.random()*tot,p=pool[0];for(const q of pool){r-=w(q);if(r<=0){p=q;break;}}
    pool.splice(pool.indexOf(p),1);
    const st=trStatus(p),mult={lista:.85,dispensavel:.7,intrans:1.8,disp:1,none:1.05,emprest:1}[st]??1;
    let fee=trRound(price(p)*mult*(.95+Math.random()*.25));
    let list=interestedClubs(p,fee);
    if(!list.length&&(st==='lista'||st==='dispensavel')){
      // na lista: quem precisa e não chega ao preço oferece o que pode (até 40% abaixo)
      const cheap=interestedClubs(p,0).map(x=>({...x,cap:trRound(trBal(x.c.id)*.4)})).filter(x=>x.cap>=fee*.6);
      if(cheap.length){const b=pickBest(cheap);fee=Math.min(fee,b.cap);list=[b];}
    }
    const best=pickBest(list);if(!best)continue;
    const s=best.c;
    if(p.offerRule==='rejeitar'){pushNews({kind:'offer',mine:true,team:s.id,pid:p.id,text:'O '+club(s.id)+' ofereceu '+cash(fee)+' por '+p.name+'. Proposta recusada automaticamente (regra: rejeitar todas).'});return;}
    if(p.offerRule==='acima'&&p.askPrice&&fee>=p.askPrice){trSellAuto(p,s.id,fee);return;}
    const n0=ofIn().length;ofWhyNext=best.w.why;
    try{trOfferNews(p,s.id,fee);}finally{ofWhyNext=null;}
    const o=ofIn()[ofIn().length-1];if(ofIn().length>n0&&o&&o.pid===p.id){o.why=best.w.why;if(o.log?.[0])o.log[0]+=' · '+best.w.why.replace(/\.$/,'');}
    return;
  }
};
// rumores: só clubes com necessidade real
rmSuitors=(prev=>function(p,fee){const ok=new Set(interestedClubs(p,fee).map(x=>x.c.id));return prev(p,fee).filter(c=>ok.has(c.id));})(rmSuitors);
// negócios entre clubes da IA: compram para a posição que lhes falta
trAiOneDeal=function(deadline){
  const buyers=clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&trBal(c.id)>0&&squad(c.id).filter(p=>!p.retired).length<14);
  if(!buyers.length)return;
  const withNeeds=[];for(let i=0;i<12&&buyers.length;i++){const b=buyers[Math.floor(Math.random()*buyers.length)];const n=clubNeeds(b.id);if(n.length){withNeeds.push({b,n});if(withNeeds.length>=3)break;}}
  if(!withNeeds.length)return;
  const {b:buyer,n:needs}=withNeeds[0];
  const budget=Math.max(0,Math.floor(trBal(buyer.id)*.3)),lvl=teamLevel(buyer.id);
  const roles=new Set(needs.map(n=>n.role)),bar=r=>needs.find(n=>n.role===r)?.bar??0;
  const targets=state.players.filter(p=>roles.has(p.role)&&isTransferable(p)&&p.team!==buyer.id&&p.team!==state.team&&owningClub(p.team)!==owningClub(state.team)&&owningClub(p.team)!==owningClub(buyer.id)&&p.lastMove!==state.year&&p.preAgreed==null&&!activeLoan(p)&&
    !refusesComparableClub(p.team,buyer.id)&&minimumFee(p)<=budget&&(p.team===freeAgent||canRelease(p))&&p.rating>=bar(p.role)&&p.rating>=lvl-10&&p.rating<=lvl+14);
  if(!targets.length)return;
  const short=targets.map(p=>({p,s:p.rating+(clubs[p.team]?.country===buyer.country?4:0)+(needs.find(n=>n.role===p.role)?.kind==='falta'?3:0)+Math.random()*8})).sort((a,b)=>b.s-a.s).slice(0,5);
  const sel=short[Math.floor(Math.random()*short.length)].p,seller=sel.team;
  let fee=sel.team===freeAgent?0:minimumFee(sel);
  if(seller!==freeAgent&&sel.rating>=70&&Math.random()<.3){
    const rival=buyers.find(c=>c.id!==buyer.id&&clubBase(c)>=clubBase(buyer)-4&&trBal(c.id)>fee*1.2&&clubNeeds(c.id).some(n=>n.role===sel.role));
    if(rival){fee=trRound(fee*1.15);if(clubs[seller]?.country===0||buyer.country===0)pushNews({kind:'transfer',mine:false,team:buyer.id,text:'Corrida por '+sel.name+': '+club(buyer.id)+' e '+club(rival.id)+' disputaram o jogador. Ganhou o '+club(buyer.id)+' ('+cash(fee)+').'});}
  }
  const years=sel.rating>=75?2:1+Math.round(Math.random());
  completeTransfer(sel,buyer.id,fee,years);try{routeProdigy(sel,buyer.id);}catch{}
};
"""
# só os clubes com necessidade avançam, por isso procuram mais vezes
once("if(Math.random()<(last?.35:.07)){try{trAiOfferForUser();}", "if(Math.random()<(last?.5:.2)){try{trAiOfferForUser();}", "freq")
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
