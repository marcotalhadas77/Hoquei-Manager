"""V6.55 · Mercado como na realidade (prévia aprovada `versoes/previa_mercado.html`, «A, A, A» + «a vontade dos
jogadores devia ser sempre, por causa das contratações» + memória das propostas recusadas).
Medido antes (Benfica, 01/09/2026 → 07/11/2027): 271 transferências no verão de 2027 em todo o mundo, 5 entradas no
Placard (10 clubes sem nenhuma), agosto saltado, pré-contratos a clubes ao acaso com salários de 18 mil €/mês.
Realidade (DRIV, England Roller Hockey, notícias do verão de 2026): ≈ 2 em cada 3 jogadores ficam no clube por época;
os grandes fazem 1 a 3 mudanças, os pequenos e os que sobem 3 a 5.
- Vontade de ficar (0–100) de todos os jogadores, sempre: minutos e estatuto, nível face ao plantel, idade, salário
  face ao que pagam clubes onde seria titular, casa e clube do coração, época do clube (desceu, subiu, crise,
  investidor, luta para não descer), grande época, propostas que recusaste (memória de 150 dias); no teu clube a
  felicidade substitui minutos/estatuto. Revista uma vez por mês (o teu plantel todos os dias).
- Vontade de mudar para um clube (Quer vir · Admite · Não quer): negócios entre os outros clubes só com o «sim» do
  jogador; perfil › Transferência e Mercado › Procurar jogadores mostram a do teu clube; a negociação usa-a.
- Fim de contrato entre 15/01 e 31/05 em todos os clubes da IA: renova (os dois querem) / o clube não o quer manter /
  quer sair, com motivo e notícia (jogadores do teu país na 1.ª divisão, grandes e de seleção); pré-contratos entre
  todos os clubes até 30/06; no teu clube quem tem pouca vontade avisa que não quer renovar (só com proposta muito
  acima do normal); pré-contratos aos teus só de clubes que precisam, podem pagar e que o jogador aceitaria.
- Cada clube prepara a época no verão: repõe quem saiu posição a posição até ao tamanho do plantel da época anterior
  e melhora 0–2 posições (grandes) se houver verba; procura livres, jogadores na lista, quem quer sair e (os maiores)
  jogadores de clubes mais pequenos; mais negócios nas primeiras semanas e no último dia.
- Agosto passa a existir: a época fecha em julho e começa a 01/08 (mercado, notícias, propostas; sem treino nem
  particulares); a pré-época continua a 01/09."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


# fim de contrato: os clubes da IA respeitam a decisão tomada entre janeiro e maio
once("const renewAI=owningClub(id)!==owningClub(s.team)&&(active.length<9||p.rating>=74||ai90Keep(p,players));",
     "const renewAI=owningClub(id)!==owningClub(s.team)&&!vt55Leaves(p,s)&&(active.length<9||p.rating>=74||ai90Keep(p,players));",
     "close-contracts")
# «pediu para sair» deixa de ser ao acaso: vem da vontade do jogador
once("if(r<.035&&rank>=1)return {kind:'lista',why:'Pediu para sair'};",
     "{const W=vt55WillQ(p);if(W!=null&&W<VT55P.out&&!(rank===0&&same.length<=(gr?2:5)))return {kind:'lista',why:'Pediu para sair: '+vt55Why(p)};}",
     "listing-out")
# negócios da IA (janela de inverno): o jogador tem de aceitar
once("const sel=short[Math.floor(Math.random()*short.length)].p,seller=sel.team;",
     "const okS=short.filter(x=>vt55Accepts(x.p,buyer.id));if(!okS.length)return;const sel=okS[Math.floor(Math.random()*okS.length)].p,seller=sel.team;",
     "ai-deal-accept")
once("if(p.rating>lvl+14||!fits(p,c))continue;",
     "if(p.rating>lvl+14||!fits(p,c)||!vt55Accepts(p,c.id))continue;",
     "fa90-accept")
# negociação: interesse do jogador pela vontade de vir
once("let iv=n.fav?90:n.block?30:66;",
     "let iv=n.fav?90:n.block?30:(n.vt55?Math.max(15,Math.min(95,Math.round(62+n.vt55.s*1.1))):66);",
     "tn41-interest")

JS = r"""
// ===== V6.55 · Mercado como na realidade: vontade dos jogadores, fim de contrato, pré-contratos, plano de cada clube, agosto =====
const VT55={c:new Map(),fav:new Map(),favTop:new Map(),idx:null,ik:null,v:0,mkK:null,mkT:null,mkC:new Map(),tk:null,tab:null,bk:null,big:null,
  pool:null,pk:null,nn:null,nk:null,jc:new Map(),jk:null,lt:null,ltk:null,homes:null,adv:null};
const VT55P={base:53,stay:38,mineNo:28,out:26,pool:40};
const VT55_NEW=new Set(['pay','home','crise','prj','desceu','subiu','luta','big','epoca','mem','grande']);
const VT55_WHYP={min:'quer jogar mais',quase:'quase não joga',big:'quer dar o salto para um clube maior',pay:'quer ganhar mais noutro clube',
  home:'quer voltar ao seu país',crise:'não quer ficar num clube em crise',desceu:'não quer jogar na divisão abaixo',
  luta:'não quer voltar a lutar para não descer',epoca:'fez uma grande época e tem clubes atrás dele',mem:'não esqueceu a proposta que lhe recusaram',
  hap:'anda descontente no clube'};
const VT55_WHYC={excede:'está a mais no plantel',vet:'já é veterano',caro:'é caro para o que joga',crise:'o clube tem de cortar salários',b:'não entra nas contas da equipa B'};
function vt55S(){return state.vt55??={};}
function vt55Mk(){const d=new Date(state.today);return d.getUTCFullYear()*12+d.getUTCMonth();}
function vt55Mine(id){try{return !state.unemployed&&!!clubs[state.team]&&!!clubs[id]&&owningClub(id)===owningClub(state.team);}catch{return false;}}
function vt55Div(id){try{const g=trLeague(id);return g>=0?(division(g)??9):9;}catch{return 9;}}
function vt55Cap(s){return s.charAt(0).toUpperCase()+s.slice(1);}
function vt55O(id){return vt55Cap(jrO(id));}
function vt55No(id){return jrO(id).replace(/^(os|as|o|a) /,m=>({'o ':'no ','a ':'na ','os ':'nos ','as ':'nas '})[m]);}
function vt55Pel(id){return jrO(id).replace(/^(os|as|o|a) /,m=>({'o ':'pelo ','a ':'pela ','os ':'pelos ','as ':'pelas '})[m]);}
function vt55Pos(p){return p.role==='GR'?'guarda-redes':p.role==='Avancado'?'avançado':'defesa';}
// plantéis do dia (por clube, ordenados por nível; sem juniores Sub-19)
function vt55Idx(){
  const key=state.today+'|'+(state.transfers?.length??0)+'|'+VT55.v;
  if(VT55.ik===key&&VT55.idx)return VT55.idx;
  const T=new Map();
  for(const p of state.players){
    if(p.retired||p.u19||p.team==null||p.team<0||!clubs[p.team])continue;
    let t=T.get(p.team);if(!t)T.set(p.team,t={g:[],f:[],all:[],mg:0,lvl:50});
    (p.role==='GR'?t.g:t.f).push(p);t.all.push(p);if((p.gamesPlayed??0)>t.mg)t.mg=p.gamesPlayed??0;
  }
  const by=(a,b)=>b.rating-a.rating;
  for(const t of T.values()){t.g.sort(by);t.f.sort(by);const r=t.all.map(p=>p.rating).sort((a,b)=>b-a).slice(0,5);t.lvl=r.length?r.reduce((s,x)=>s+x,0)/r.length:50;}
  VT55.idx=T;VT55.ik=key;return T;
}
function vt55Rank(p){const t=vt55Idx().get(p.team);if(!t)return {r:0,n:1,lvl:p.rating,mg:0};const a=p.role==='GR'?t.g:t.f,r=a.indexOf(p);return {r:r<0?a.length:r,n:a.length,lvl:t.lvl,mg:t.mg};}
// salário que lhe pagariam como titular noutro clube do mesmo país (tabela do mês)
function vt55Market(p){
  const cc=clubs[p.team]?.country;if(cc==null)return 0;
  const mk=vt55Mk();
  if(VT55.mkK!==mk){
    VT55.mkK=mk;VT55.mkC=new Map();const T={},idx=vt55Idx();
    for(const c of clubs){if(parentOf.has(c.id))continue;const t=idx.get(c.id);if(!t)continue;
      let w=0;try{w=Math.max(wgTop(t.all.map(q=>q.wage||0)),repWageLevel(Math.round(clubReputation(state,c.id)))*.8);}catch{}
      if(w>0)(T[c.country]??=[]).push([t.lvl,w*WG_ROLE.titular]);}
    VT55.mkT=T;
  }
  const k=cc*1000+Math.round(p.rating);let v=VT55.mkC.get(k);if(v!=null)return v;
  const L=(VT55.mkT[cc]??[]).filter(([l])=>l>=p.rating-8&&l<=p.rating+2).map(x=>x[1]).sort((a,b)=>a-b);
  v=L.length>=2?L[Math.floor(L.length*.6)]:0;VT55.mkC.set(k,v);return v;
}
// classificação do mês (lugar, equipas, jogos)
function vt55Tab(cid){
  const mk=vt55Mk();
  if(VT55.tk!==mk){VT55.tk=mk;VT55.tab=new Map();
    for(let g=0;g<state.groups.length;g++){try{if(!state.groups[g]?.length||promotionGroups.includes(g))continue;const t=table(g);const pl=t.reduce((m,r)=>Math.max(m,r.j??0),0);t.forEach((r,i)=>VT55.tab.set(r.id,[i+1,t.length,pl,g]));}catch{}}}
  return VT55.tab.get(cid);
}
// os maiores clubes (4 de cada 1.ª divisão e quem tem 90+ de reputação)
function vt55Big(cid){
  const mk=vt55Mk();
  if(VT55.bk!==mk){VT55.bk=mk;VT55.big=new Set();
    for(let g=0;g<state.groups.length;g++){try{if(division(g)!==1||!state.groups[g]?.length)continue;state.groups[g].filter(id=>!parentOf.has(id)).sort((a,b)=>trRep(b)-trRep(a)).slice(0,4).forEach(id=>VT55.big.add(id));}catch{}}
    for(const c of clubs)if(!parentOf.has(c.id)&&trRep(c.id)>=90)VT55.big.add(c.id);}
  return VT55.big.has(owningClub(cid));
}
function vt55Home(nat){if(!VT55.homes)VT55.homes=new Set(clubs.filter(c=>!parentOf.has(c.id)).map(c=>c.country));return VT55.homes.has(nat);}
function vt55Fav(p){
  if(p.favClub!==undefined)return p.favClub;
  if(VT55.fav.has(p.id))return VT55.fav.get(p.id);
  const nat=countries.indexOf(p.nationality),cc=nat>=0?nat:(clubs[p.team]?.country??0);
  let top=VT55.favTop.get(cc);
  if(!top){top=clubs.filter(c=>!parentOf.has(c.id)&&c.country===cc).sort((a,b)=>clubBase(b)-clubBase(a)).slice(0,6);VT55.favTop.set(cc,top);}
  const v=top.length?top[Math.floor(trHash(p.id,9)*top.length)].id:null;VT55.fav.set(p.id,v);return v;
}
function vt55LastTeam(p){
  const k=state.today+'|'+(state.clubDepartures?.length??0);
  if(VT55.ltk!==k){VT55.ltk=k;VT55.lt=new Map();for(const x of state.clubDepartures??[])if(x&&clubs[x.team])VT55.lt.set(x.player,x.team);}
  return VT55.lt.get(p.id)??null;
}
// o que pesa na vontade de ficar: [valor, texto, código]
function vt55Parts(p){
  const P=[],add=(v,t,c)=>{v=Math.round(v);if(v)P.push([v,t,c]);};
  const t=p.team;if(t==null||t<0||!clubs[t])return P;
  const own=owningClub(t),age=p.age??25,mine=vt55Mine(t),R=vt55Rank(p),gk=p.role==='GR';
  if(mine){
    let h=null;try{h=hapOf(p);}catch{}
    if(h){const v=(h.s-60)*.6;add(v,v>=0?'Está contente no clube':'Anda descontente no clube','hap');}
  }else{
    const r=R.r,st=gk?(r===0?'k':r===1?'r':'s'):(r<=3?'k':r<=6?'r':'s');
    if(st==='k')add(8,'É titular','tit');
    else if(st==='s')add(age<=23?-14:age>=31?-5:-10,age<=23?'Quer jogar mais':'Joga pouco','min');
    if(R.mg>=6&&(p.gamesPlayed??0)<R.mg*.3&&!(gk&&r===1))add(-6,'Quase não joga','quase');
  }
  if(age<=30&&!vt55Big(own)){const d=p.rating-R.lvl;if(d>=2)add(-Math.min(16,d*2),'É melhor do que a equipa: quer um clube maior','big');}
  if(p.contractEnd===state.year&&p.rating>=55&&age<=31)add(-6,'Está no último ano de contrato e ouve propostas','ult');
  if(age>=31)add(6,'Com '+age+' anos prefere estabilidade','vet');
  const m=vt55Market(p),w=p.wage||0;
  if(m>0&&w>0){if(w<m*.75)add(-Math.min(14,(1-w/m)*28),'Ganha menos do que outros clubes lhe pagariam','pay');else if(w>=m*1.15)add(3,'Ganha bem aqui','paybem');}
  const nat=countries.indexOf(p.nationality),cc=clubs[own]?.country;
  if(nat>=0&&cc!=null&&nat!==cc&&vt55Home(nat))add(age>=31?-9:age>=27?-5:-2,'Pensa em voltar ao seu país','home');
  const fav=vt55Fav(p);if(fav!=null&&owningClub(fav)===own)add(12,'Joga no clube do coração','fav');
  if(state.crisis?.[own])add(-10,'O clube está em crise financeira','crise');
  try{if(prjOf(own))add(8,'O clube tem um projeto com investidor','prj');}catch{}
  const S=state.vt55;if(S?.mvY===state.year){const mv=S.mv?.[own];if(mv===-1)add(-8,'O clube desceu de divisão','desceu');else if(mv===1)add(4,'O clube subiu de divisão','subiu');}
  const tb=vt55Tab(t);if(tb&&tb[2]>=8&&tb[1]>=6&&tb[0]>tb[1]-2)add(-5,'O clube está a lutar para não descer','luta');
  if(vt55Big(own))add(4,'Está num dos maiores clubes','grande');
  const mr=p.mr&&typeof p.mr==='object'&&p.mr.n>=6&&(p.mr.y==null||p.mr.y===state.year)?p.mr.s/p.mr.n:null;
  if(mr!=null&&mr>=7.3&&!vt55Big(own)&&age<=31)add(-5,'Está a fazer uma grande época: há clubes atrás dele','epoca');
  for(const x of p.vt55m??[]){if(state.today-x[1]>150*DAY||!clubs[x[0]])continue;add(x[2]==='yes'?-12:-6,'Não o deixaste ir para '+jrO(x[0]),'mem');break;}
  add((trHash(p.id,state.year%97+55)-.5)*12,'','nz');
  return P;
}
function vt55Will(p){
  if(!p||p.retired||p.team==null||p.team<0||!clubs[p.team])return null;
  const mine=vt55Mine(p.team),mk=mine?state.today:vt55Mk();
  let c=VT55.c.get(p.id);if(c&&c.m===mk&&c.t===p.team)return c;
  const parts=vt55Parts(p),w=Math.max(0,Math.min(100,Math.round(VT55P.base+parts.reduce((s,x)=>s+x[0],0))));
  const tone=w>=65?'g':w>=45?'y':w>=28?'o':'r';
  c={m:mk,t:p.team,w,tone,label:{g:'Quer ficar',y:'Está bem',o:'Pensa em sair',r:'Quer sair'}[tone],parts};
  VT55.c.set(p.id,c);return c;
}
function vt55WillQ(p){const W=vt55Will(p);return W?W.w:null;}
function vt55Why(p){
  const W=vt55Will(p);if(!W)return 'quer mudar de ares';
  const n=W.parts.filter(x=>x[0]<0&&x[2]!=='nz').sort((a,b)=>a[0]-b[0])[0];
  return n?(VT55_WHYP[n[2]]??(n[1].charAt(0).toLowerCase()+n[1].slice(1))):'quer mudar de ares';
}
// vontade de mudar para um clube (Quer vir · Admite · Não quer)
function vt55Join(p,buyer){
  const B=owningClub(buyer);
  if(VT55.jk!==state.today){VT55.jk=state.today;VT55.jc=new Map();}
  const ck=p.id*1000+B,hit=VT55.jc.get(ck);if(hit&&hit.t===p.team)return hit;
  const why=[];let s=0;const add=(v,t)=>{v=Math.round(v);if(!v)return;s+=v;if(t)why.push([v,t]);};
  const free=p.team===freeAgent||p.team==null||!clubs[p.team],age=p.age??25,cur=free?null:owningClub(p.team);
  if(free)add(18,'Está sem clube');
  else{
    const W=vt55Will(p);
    if(W){const top=W.parts.filter(x=>x[2]!=='nz'&&x[1]).sort((a,b)=>Math.abs(b[0])-Math.abs(a[0]));const v=(52-W.w)*.55,lo=t=>t.charAt(0).toLowerCase()+t.slice(1);
      const pos=top.find(x=>x[0]>0);
      add(v,v>0?(top.find(x=>x[0]<0)?.[1]??'Quer mudar de ares'):'Está bem '+vt55No(cur)+(pos?' ('+lo(pos[1])+')':''));}
    const d=trRep(B)-trRep(cur),vet=age>=31&&vt55Rank(p).r>=(p.role==='GR'?1:4);
    if(d>=2){add(Math.min(30,d*2),vt55O(B)+' é um clube maior');if(age<=23)add(5,'Quer dar o salto na carreira');}
    else if(d<=-4)add(vet?Math.max(-12,d*.6):Math.max(-28,d*1.5),vt55O(B)+' é um clube mais pequeno');
    if(p.contractEnd===state.year)add(4,'Está no último ano de contrato');
    if(age<31&&vt55Div(B)>vt55Div(cur))add(-6,'Teria de descer de divisão');
  }
  if(free&&trRep(B)<p.rating-15)add(-8,vt55O(B)+' está abaixo do nível dele');
  let er='rotacao';try{er=trExpectedRole(p,B);}catch{}
  if(er==='chave'||er==='titular')add(8,'Vai ser titular');else if(er==='suplente')add(-8,'Ia jogar pouco');
  let f=0;try{f=vt55Mine(B)?clubFairWage(p,B,er):vt55Wage(p,B,er);}catch{}const w=Math.max(300,p.wage||0);
  if(f>=w*1.25)add(Math.min(12,(f/w-1)*14),'Vai ganhar mais');else if(!free&&f>0&&f<w*.8)add(-Math.min(12,(1-f/w)*20),'Ia ganhar menos');
  const bc=clubs[B]?.country,nat=countries.indexOf(p.nationality);
  let cc=free?null:clubs[cur]?.country;
  if(free){const lt=vt55LastTeam(p);cc=lt!=null?clubs[lt]?.country:(nat>=0?nat:bc);}
  if(bc===nat&&cc!==nat)add(age>=27?14:8,'Volta ao seu país');
  else if(bc!==cc)add(age>=29?-12:age>=24?-4:-1,'Teria de mudar de país');
  const fav=vt55Fav(p);
  if(fav!=null&&owningClub(fav)===B)add(25,vt55O(B)+' é o clube do coração');else if(!free&&fav!=null&&owningClub(fav)===cur)add(-20,'Joga no clube do coração');
  try{if(prjOf(B))add(10,'Projeto ambicioso com investidor');}catch{}
  if(state.crisis?.[B])add(-15,vt55O(B)+' está em crise financeira');
  s+=(trHash(p.id*31+B,state.year%89+7)-.5)*12;
  const lvl=s>=12?'yes':s>=-6?'maybe':'no';
  const pro=why.filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).map(x=>x[1]),con=why.filter(x=>x[0]<0).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
  const r={t:p.team,s:Math.round(s),lvl,pro,con,label:lvl==='yes'?'Quer vir':lvl==='maybe'?'Admite':'Não quer'};
  VT55.jc.set(ck,r);return r;
}
function vt55Accepts(p,B){try{const j=vt55Join(p,B);return j.lvl==='yes'||(j.lvl==='maybe'&&Math.random()<.5);}catch{return true;}}
function vt55Fits(p,cid){
  if(p.rating>=72)return true;
  const cc=clubs[cid]?.country,nat=countries.indexOf(p.nationality);
  if(nat===cc)return true;
  if(p.team!==freeAgent&&clubs[p.team]?.country===cc)return true;
  const lt=vt55LastTeam(p);return lt!=null&&clubs[lt]?.country===cc;
}
// salário dos reforços da IA: o justo do clube, mas nunca muito acima do que o clube já paga (a reputação é de cada país)
// (o salário justo do jogo usa a reputação, que é de cada país: um clube espanhol com 90 «pagaria» como o Benfica)
function vt55Own(p,cid,er){
  const t=owningClub(cid),L=squad(t).filter(q=>q&&!q.retired&&q.id!==p.id);
  const own=wgTop(L.map(q=>q.wage||0));if(!own)return 0;
  const top=L.filter(q=>(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.rating-a.rating).slice(0,p.role==='GR'?2:5);
  const avg=top.length?top.reduce((s,q)=>s+q.rating,0)/top.length:p.rating;
  const q=Math.max(.6,Math.min(1.3,1+(p.rating-avg)*.03));
  return own*(WG_ROLE[er]??.4)*q;
}
function vt55Wage(p,cid,er,w0){
  er??=trExpectedRole(p,cid);w0??=p.wage||0;
  let f=0;try{f=clubFairWage(p,cid,er);}catch{}
  if(!f)return 0;let pj=false;try{pj=!!prjOf(owningClub(cid));}catch{}
  if(pj)return Math.min(WAGE_MAX,f);
  const fo=vt55Own(p,cid,er);if(!fo)return Math.min(WAGE_MAX,f);
  return Math.max(300,Math.round(Math.min(WAGE_MAX,f,Math.max(fo,Math.min(w0,fo*1.4)))/50)*50);
}
function vt55Notable(p,ids){
  if(p.rating>=86)return true;
  if((p.nt91?.c??0)>=20&&p.rating>=78)return true;
  const me=t42Ctry(),R=vt55Rank(p),core=p.team>=0&&clubs[p.team]&&R.r<(p.role==='GR'?1:5)&&p.rating>=45;
  return ids.some(id=>clubs[id]&&clubs[id].country===me&&vt55Div(id)===1&&(p.rating>=74||core||(vt55Big(id)&&p.rating>=62)));
}
// ---------- fim de contrato (15/01 a 31/05) ----------
function vt55Leaves(p,s){return !!p&&p.vt55e?.y===s.year-1&&p.preAgreed==null;}
function vt55DecDay(p){return Date.UTC(state.year+1,0,15)+Math.floor(trHash(p.id,state.year%83+3)*137)*DAY;}
function vt55ClubKeep(p){
  const own=owningClub(p.team),age=p.age??25,isB=p.team!==own,why=[];let s=10;
  const add=(v,c)=>{s+=v;if(v<0&&c)why.push([v,c]);};
  if(isB){
    if(age<=22)add(15);
    else{const t=vt55Idx().get(p.team),a=t?(p.role==='GR'?t.g:t.f):[],r=a.indexOf(p);add(r>=0&&r<(p.role==='GR'?1:4)&&age<=30?5:-25,'b');}
  }else{
    const R=vt55Rank(p),gk=p.role==='GR',r=R.r;
    add(gk?(r===0?25:r===1?12:-8):(r<=3?25:r<=6?8:r<=8?-2:-12),'excede');
    if(p.rating<R.lvl-12)add(-12,'excede');
    if(age>=36)add(-22,'vet');else if(age>=34)add(r<=(gk?0:3)?-4:-12,'vet');
    if(age<=21&&(p.potential??0)>=R.lvl)add(10);
    let f=0;try{f=clubFairWage(p,own,trExpectedRole(p,own));}catch{}
    if(f&&(p.wage||0)>f*1.5)add(-10,'caro');
    if(state.crisis?.[own]&&f&&(p.wage||0)>f)add(-8,'crise');
  }
  s+=(trHash(p.id*3+own,state.year%79+5)-.5)*16;
  why.sort((a,b)=>a[0]-b[0]);
  return {keep:s>=0,s,why:why[0]?.[1]??'excede'};
}
function vt55St(){const S=vt55S();if(S.st?.y!==state.year)S.st={y:state.year,ren:0,c:0,p:0,pc:0,sum:0};return S.st;}
function vt55Decide(p,silent){
  const K=vt55ClubKeep(p),W=vt55Will(p),st=vt55St();
  const stay=(W?W.w:60)+(trHash(p.id,state.year%71+9)-.5)*16>=VT55P.stay;
  if(K.keep&&stay){
    const age=p.age??25,R=vt55Rank(p);
    const yrs=age>=33?1:age>=29?1+(Math.random()<.4?1:0):p.rating>=R.lvl-2?2+(Math.random()<.4?1:0):1+(Math.random()<.5?1:0);
    p.contractEnd=state.year+yrs;
    try{const f=vt55Wage(p,p.team),w=p.wage||0;
      if(f>w)p.wage=Math.round(Math.min(f,Math.max(w,300)*1.5)/50)*50;
      else if(w>f*1.3&&wgShrinking(p.team))p.wage=Math.round(Math.max(f*1.3,w*.85)/50)*50;}catch{}
    st.ren++;VT55.c.delete(p.id);return;
  }
  const k=K.keep?'p':'c',why=k==='p'?vt55Why(p):(VT55_WHYC[K.why]??VT55_WHYC.excede);
  p.vt55e={y:state.year,k,why,d:state.today};st[k]++;
  if(!silent&&vt55Notable(p,[p.team]))try{vt55EndNews(p);}catch(e){console.error(e);}
}
function vt55MineDecide(p,silent){
  p.vt55d=state.year;
  const W=vt55Will(p);if(!W||W.w>=VT55P.mineNo)return;
  p.vt55no=state.year;if(silent)return;
  const subj=p.name+' não quer renovar';
  pushNews({kind:'transfer',mine:true,team:state.team,pid:p.id,subj,text:subj+'. '+p.name+' avisou que não quer renovar com '+jrO(state.team)+': '+vt55Why(p)+
    '. O empresário diz que só uma proposta muito acima do normal o fará mudar de ideias; se não renovar, sai no fim da época a custo zero.'});
}
function vt55ContractDay(day){
  const y1=state.year+1;if(day<Date.UTC(y1,0,15)||day>Date.UTC(y1,5,10))return;
  for(const p of state.players){
    if(p.retired||p.contractEnd!==state.year||p.team==null||p.team<0||!clubs[p.team]||p.u19||p.preAgreed!=null)continue;
    if(p.vt55e?.y===state.year||p.vt55d===state.year||!isTransferable(p))continue;
    const dd=vt55DecDay(p);if(dd>day)continue;
    if(activeLoan(p))continue;
    const silent=day-dd>10*DAY;
    try{if(vt55Mine(p.team))vt55MineDecide(p,silent);else vt55Decide(p,silent);}catch(e){console.error(e);}
  }
}
function vt55Interested(p){
  const out=[];
  try{for(const n of vt55NextNeeds()){if(out.length>=6)break;if(n.role!==p.role||owningClub(n.cid)===owningClub(p.team)||p.rating<n.lvl-10||p.rating>n.lvl+12||!vt55Fits(p,n.cid))continue;
    if(vt55Join(p,n.cid).lvl==='no')continue;out.push(n);}}catch{}
  return out.sort((a,b)=>b.rep-a.rep).slice(0,2).map(n=>n.cid);
}
function vt55EndNews(p){
  const A=p.team,e=p.vt55e,age=p.age??25,pos=vt55Pos(p),k=(p.id+state.year)%2;
  const subj=p.name+' não continua '+vt55No(A);
  let body=e.k==='c'?
    [vt55O(A)+' decidiu não renovar com '+p.name+'. O '+pos+', de '+age+' anos, '+e.why+' e sai no fim da época a custo zero.',
     p.name+' vai deixar '+jrO(A)+' no fim da época: o clube não lhe ofereceu um contrato novo porque '+e.why+'.'][k]:
    [vt55O(A)+' e '+p.name+' não chegaram a acordo para renovar. O '+pos+', de '+age+' anos, '+e.why+' e sai no fim da época a custo zero.',
     p.name+' recusou renovar com '+jrO(A)+': '+e.why+'. Sai no fim da época a custo zero.'][k];
  const I=vt55Interested(p);
  if(I.length)body+=' '+(I.length===1?vt55O(I[0])+' já perguntou por ele.':vt55O(I[0])+' e '+jrO(I[1])+' já perguntaram por ele.');
  pushNews({kind:'transfer',mine:false,team:A,pid:p.id,subj,text:subj+'. '+body});
}
// ---------- necessidades da próxima época (quem fica + pré-contratos + empréstimos que voltam) ----------
function vt55NextNeeds(){
  const key=state.today+'|'+(state.futureTransfers?.length??0)+'|'+(state.transfers?.length??0);
  if(VT55.nk===key&&VT55.nn)return VT55.nn;
  const idx=vt55Idx(),inc=new Map(),ret=new Map(),put=(m,k,p)=>{let a=m.get(k);if(!a)m.set(k,a=[]);a.push(p);};
  for(const x of state.futureTransfers??[])if(x&&x.year===state.year){const p=state.players[x.pid];if(p)put(inc,owningClub(x.buyer),p);}
  for(const l of state.loans??[])if(l&&l.minutes===null){const p=state.players[l.player];if(p&&clubs[l.parent])put(ret,owningClub(l.parent),p);}
  const out=[];
  for(const c of clubs){
    if(parentOf.has(c.id)||vt55Mine(c.id))continue;
    const t=idx.get(c.id);if(!t)continue;
    const cnt={GR:0,DefesaMedio:0,Avancado:0},cur={GR:0,DefesaMedio:0,Avancado:0};
    for(const p of t.all){
      cur[p.role]=(cur[p.role]??0)+1;
      if(p.contractEnd===state.year&&(p.vt55e?.y===state.year||(p.preAgreed!=null&&owningClub(p.preAgreed)!==c.id)))continue;
      const l=activeLoan(p);if(l&&owningClub(l.parent)!==c.id)continue;
      if((p.age??25)>=39)continue;
      cnt[p.role]=(cnt[p.role]??0)+1;
    }
    for(const p of [...(inc.get(c.id)??[]),...(ret.get(c.id)??[])])cnt[p.role]=(cnt[p.role]??0)+1;
    for(const role of ['GR','DefesaMedio','Avancado']){
      const want=Math.max(TR_NEED[role],role==='GR'?Math.min(3,cur.GR):cur[role]),d=want-cnt[role];
      if(d>0)out.push({cid:c.id,role,d,lvl:t.lvl,rep:trRep(c.id),cc:c.country});
    }
  }
  VT55.nn=out;VT55.nk=key;return out;
}
// ---------- pré-contratos entre os clubes da IA (15/01 a 30/06) ----------
function vt55PreNews(p,B,years,wage){
  const A=p.team,pos=vt55Pos(p),y=state.year+1;
  let er='rotacao';try{er=trExpectedRole(p,B);}catch{}
  const subj=p.name+' assina '+vt55Pel(B)+' e muda no verão';
  const body='O '+pos+' '+jrDo(A)+', em fim de contrato, já tem clube para '+y+'/'+String(y+1).slice(-2)+': assinou por '+(years===1?'uma época':years+' épocas')+' com '+jrO(B)+
    ', que procurava '+(p.role==='GR'?'um guarda-redes':'um '+pos)+(er==='chave'||er==='titular'?' e lhe garante a titularidade':'')+'.'+(wage?' Vai ganhar cerca de '+wage.toLocaleString('pt-PT')+' €/mês.':'');
  pushNews({kind:'transfer',mine:false,team:B,pid:p.id,subj,text:subj+'. '+body});
}
function vt55PreDay(day){
  const y1=state.year+1;if(day<Date.UTC(y1,0,15)||day>Date.UTC(y1,5,30))return;
  let NN=null;
  for(const p of state.players){
    if(p.vt55e?.y!==state.year||p.preAgreed!=null||p.retired||p.contractEnd!==state.year||p.team==null||p.team<0||!clubs[p.team]||vt55Mine(p.team))continue;
    if(p.rating<42||(p.age??25)>35)continue;
    if(Math.random()>.012+Math.max(0,p.rating-55)*.0011)continue;
    NN??=vt55NextNeeds();
    const cc=clubs[p.team].country;
    const C=NN.filter(n=>n.d>0&&n.role===p.role&&owningClub(n.cid)!==owningClub(p.team)&&p.rating>=n.lvl-10&&p.rating<=n.lvl+12&&vt55Fits(p,n.cid))
      .map(n=>({n,s:n.rep+(n.cc===cc?6:0)+Math.random()*10})).sort((a,b)=>b.s-a.s).slice(0,4);
    for(const {n} of C){
      let er='rotacao';try{er=trExpectedRole(p,n.cid);}catch{}
      const w=vt55Wage(p,n.cid,er);
      if(!w||trBal(n.cid)<w*6)continue;
      if(!vt55Accepts(p,n.cid))continue;
      const years=(p.age??25)>=31?1:p.rating>=n.lvl?2+(Math.random()<.3?1:0):1+(Math.random()<.5?1:0);
      const comp=(p.age??25)<23?trRound(price(p)*.25):0,wage=w;
      (state.futureTransfers??=[]).push({pid:p.id,buyer:n.cid,seller:p.team,fee:0,pay:'now',years,comp,year:state.year,wage,pc55:1});
      p.preAgreed=n.cid;n.d--;vt55St().pc++;
      if(vt55Notable(p,[p.team,n.cid]))try{vt55PreNews(p,n.cid,years,wage);}catch(e){console.error(e);}
      break;
    }
  }
}
// pré-contratos aos teus jogadores: só clubes que precisam da posição, podem pagar e que o jogador aceitaria
trAiPreContracts=function(day){
  if(unemp()||!trPreSeason()||!clubs[state.team])return;
  const d=new Date(day);if(d.getUTCMonth()===0&&d.getUTCDate()<15)return;
  for(const p of ixSquad()){
    if(p.contractEnd!==state.year||p.preAgreed!=null||!isTransferable(p)||p.rating<58||p.u19)continue;
    const W=vt55Will(p),w0=W?W.w:60;
    const mem=(p.vt55m??[]).filter(x=>state.today-x[1]<=150*DAY&&clubs[x[0]]);
    const pr=.0035*(w0<35?3:w0<50?1.5:w0<65?.7:.3)*(mem.length?2:1)*(p.vt55no===state.year?2:1);
    if(Math.random()>pr)continue;
    const cand=[],seen=new Set();
    for(const x of mem){const id=owningClub(x[0]);if(!seen.has(id)&&!vt55Mine(id)){seen.add(id);cand.push({cid:id,s:999});}}
    for(const n of vt55NextNeeds())if(n.role===p.role&&!seen.has(n.cid)&&p.rating>=n.lvl-8&&p.rating<=n.lvl+14&&vt55Fits(p,n.cid)){seen.add(n.cid);cand.push({cid:n.cid,s:n.rep+Math.random()*10});}
    cand.sort((a,b)=>b.s-a.s);
    for(const c of cand.slice(0,6)){
      let er='rotacao';try{er=trExpectedRole(p,c.cid);}catch{}
      const wage=vt55Wage(p,c.cid,er);
      if(!wage||trBal(c.cid)<wage*6)continue;
      const j=vt55Join(p,c.cid);if(j.lvl==='no'||(j.lvl==='maybe'&&Math.random()<.5))continue;
      const comp=p.age<23?trRound(price(p)*.25):0;
      (state.futureTransfers??=[]).push({pid:p.id,buyer:c.cid,seller:state.team,fee:0,pay:'now',years:p.age>=31?1:2,comp,year:state.year,wage,pc55:1});
      p.preAgreed=c.cid;
      pushNews({kind:'transfer',mine:true,team:c.cid,pid:p.id,text:p.name+' assinou pré-contrato com '+jrO(c.cid)+' e sai no fim da época'+(comp?' (o clube recebe '+cash(comp)+' de compensação de formação)':'')+'. '+
        'Lá vai ganhar '+wage.toLocaleString('pt-PT')+' €/mês'+(j.pro[0]?'; pesou: '+j.pro[0].charAt(0).toLowerCase()+j.pro[0].slice(1):'')+'. Devias ter renovado a tempo!'});
      return;
    }
  }
};
// ---------- o verão de cada clube: repor quem saiu e melhorar ----------
function vt55PlanOf(cid){
  const S=vt55S();if(S.plY!==state.year){S.pl={};S.plY=state.year;}
  let P=S.pl[cid];if(P)return P;
  const t=vt55Idx().get(cid)??{g:[],f:[],all:[],lvl:50};
  const z=S.szY===state.year&&S.sz?.[cid]?S.sz[cid]:[t.g.length,t.f.length];
  const g=Math.max(2,Math.min(3,z[0])),f=Math.max(8,Math.min(12,z[1]));
  const rep=trRep(cid),bal=trBal(cid),mv=S.mvY===state.year?S.mv?.[cid]:0,big=vt55Big(cid),r=Math.random();
  let imp=big?(r<.25?1:r<.75?2:3):mv===1?(r<.4?2:3):(r<.35?0:r<.8?1:2);
  if(state.crisis?.[cid]||bal<=0||rep<40)imp=0;
  P=S.pl[cid]={g,f,imp,n:0,fail:0};
  return P;
}
function vt55Pool(){
  if(VT55.pk===state.today&&VT55.pool)return VT55.pool;
  const pool={GR:[],DefesaMedio:[],Avancado:[]},listed=new Set();
  try{for(const x of trAiListedAll())if(x.kind==='lista')listed.add(x.p.id);}catch{}
  for(const p of state.players){
    if(p.retired||p.u19||!isTransferable(p)||p.preAgreed!=null||p.lastMove===state.year||(p.age??25)>36||p.rating<30)continue;
    const free=p.team===freeAgent;
    if(!free&&(p.team==null||p.team<0||!clubs[p.team]||vt55Mine(p.team)))continue;
    let src='fa';
    if(!free){if(activeLoan(p))continue;src=listed.has(p.id)?'ls':((vt55WillQ(p)??60)<VT55P.pool?'out':'any');}
    pool[p.role]?.push({p,src});
  }
  for(const k in pool)pool[k].sort((a,b)=>b.p.rating-a.p.rating);
  VT55.pool=pool;VT55.pk=state.today;return pool;
}
function vt55Find(cid,role,kind,bar,max,bal,urgent){
  const L=vt55Pool()[role]??[],cc=clubs[cid].country,rep=trRep(cid),fam=owningClub(cid),cand=[];
  for(const x of L){
    const p=x.p;if(p.rating>max)continue;if(p.rating<bar)break;
    if(p.preAgreed!=null||p.lastMove===state.year||p.retired)continue;
    const free=p.team===freeAgent;
    if(!free&&(!clubs[p.team]||owningClub(p.team)===fam||vt55Mine(p.team)))continue;
    if(x.src==='any'&&trRep(p.team)>rep-3)continue;
    if(!vt55Fits(p,cid))continue;
    const home=(free?countries.indexOf(p.nationality):clubs[p.team]?.country)===cc;
    cand.push({x,sc:p.rating+(home?6:0)+(free&&rep<75?3:0)+(x.src==='ls'?2:0)-Math.max(0,(p.age??25)-30)*1.5+Math.random()*5});
    if(cand.length>=60)break;
  }
  cand.sort((a,b)=>b.sc-a.sc);
  let tries=0;
  for(const {x} of cand){
    if(++tries>14)break;
    const p=x.p,free=p.team===freeAgent;let fee=0;
    if(!free){
      if(refusesComparableClub(p.team,cid)||!canRelease(p))continue;
      const starter=vt55Rank(p).r<(p.role==='GR'?1:4);
      if(x.src==='ls')fee=trRound(minimumFee(p)*.8);
      else if(x.src==='out')fee=minimumFee(p);
      else{if(starter&&trRep(p.team)>rep-6)continue;fee=trRound(minimumFee(p)*(starter?1.8:1.3));}
    }
    let er='rotacao';try{er=trExpectedRole(p,cid);}catch{}
    const w=vt55Wage(p,cid,er)||300;
    if(!(urgent&&fee===0)){const cap=kind==='imp'?bal*.35:bal*.25;if(fee>cap||bal-fee<w*6)continue;}
    if(!vt55Accepts(p,cid))continue;
    return {p,fee,src:x.src};
  }
  return null;
}
function vt55Act(cid){
  const P=vt55PlanOf(cid),t=vt55Idx().get(cid)??{g:[],f:[],all:[],lvl:45};
  const lvl=t.lvl,size=t.all.length,urgent=t.g.length<2||t.f.length<8;
  let role=null,kind='rep',bar=0;
  if(t.g.length<P.g)role='GR';
  else if(t.f.length<P.f){const dm=t.f.filter(p=>p.role==='DefesaMedio').length;role=dm<=t.f.length-dm?'DefesaMedio':'Avancado';}
  if(role)bar=Math.round(Math.max(30,lvl-9-P.fail*2));
  else if(P.imp>0){
    let best=null;
    for(const r of ['GR','DefesaMedio','Avancado']){const L=r==='GR'?t.g:t.f.filter(p=>p.role===r),k=Math.min(L.length,TR_NEED[r])-1,w=L[k];if(!w||k<0)continue;
      const gap=w.rating-lvl+(r==='GR'?k*4:0)+(k<TR_START[r]?-3:0);if(gap<-4&&(!best||gap<best.gap))best={r,gap,w};}
    if(!best){P.imp=0;return false;}
    role=best.r;kind='imp';bar=best.w.rating+2;
  }else return false;
  if(size>=SQUAD_MAX&&kind==='rep'){P.f=Math.min(P.f,t.f.length);P.g=Math.min(P.g,t.g.length);return false;}
  const bal=trBal(cid);
  if(kind==='imp'&&bal<=0){P.imp=0;return false;}
  if(kind==='rep'&&bal<=0&&!urgent){P.fail++;return false;}
  const pick=vt55Find(cid,role,kind,bar,Math.round(lvl+14),bal,urgent);
  if(!pick){P.fail++;if(kind==='imp'&&P.fail>=5)P.imp=0;return false;}
  const p=pick.p;
  if(size>=SQUAD_MAX){
    const out=t.all.filter(q=>q.role===p.role&&(q.age??25)>21&&!activeLoan(q)&&q.rating<p.rating-3&&q.preAgreed==null).sort((a,b)=>a.rating-b.rating)[0];
    if(!out)return false;
    try{rememberClubDeparture(state,out,'contract',state.year);}catch{}out.team=freeAgent;out.contractEnd=null;VT55.v++;
  }
  const years=(p.age??25)>=33?1:p.rating>=lvl?2+(Math.random()<.35?1:0):1+(Math.random()<.5?1:0);
  const quiet=!(clubs[cid].country===t42Ctry()||p.rating>=70);
  completeTransfer(p,cid,pick.fee,years);
  const tr=state.transfers?.at(-1);if(tr&&tr.player===p.id&&quiet)tr.q90=1;
  try{routeProdigy(p,cid);}catch{}
  P.n++;P.fail=0;if(kind==='imp')P.imp--;vt55St().sum++;
  // melhorou uma posição com o plantel já completo: o mais fraco dessa posição sai (rescisão)
  if(kind==='imp'){
    const T2=vt55Idx().get(cid),gk=p.role==='GR',n=gk?T2?.g.length:T2?.f.length,lim=gk?P.g:P.f;
    if(T2&&n>lim){const out=(gk?T2.g:T2.f).filter(q=>q.role===p.role&&q.id!==p.id&&(q.age??25)>21&&!activeLoan(q)&&q.preAgreed==null&&q.lastMove!==state.year).sort((a,b)=>a.rating-b.rating)[0];
      if(out&&out.rating<p.rating-3){try{rememberClubDeparture(state,out,'contract',state.year);}catch{}out.team=freeAgent;out.contractEnd=null;VT55.v++;}}
  }
  return true;
}
function vt55Summer(day){
  if(marketWindowOn(day)!==1||!state?.players)return;
  const d=new Date(day),m=d.getUTCMonth(),dd=d.getUTCDate(),last=m===9&&dd===15;
  const pr=last?.6:m===7?(dd<=21?.14:.08):m===8?.06:.04;
  const order=clubs.filter(c=>!parentOf.has(c.id)&&!vt55Mine(c.id)&&state.finances?.[c.id]&&trLeague(c.id)>=0).map(c=>[c.id,trRep(c.id)+Math.random()*25]).sort((a,b)=>b[1]-a[1]);
  for(const [id] of order){
    if(Math.random()>pr)continue;
    try{if(vt55Act(id)&&last&&Math.random()<.5)vt55Act(id);}catch(e){console.error(e);}
  }
}
// no verão o plano de cada clube substitui os negócios ao acaso; no inverno fica tudo como estava
trAiOneDeal=(prev=>function(...a){try{if(marketWindowOn(state.today)===1)return;}catch{}return prev(...a);})(trAiOneDeal);
fa90Day=(prev=>function(day){if(marketWindowOn(day)===1)return;return prev(day);})(fa90Day);
aiMarketDay=(prev=>function(day){
  SQ90.on++;SQ90.map=null;SQ90.hd=undefined;
  try{prev(day);try{vt55Summer(day);}catch(e){console.error(e);}}
  finally{SQ90.on--;SQ90.map=null;SQ90.hd=undefined;}
})(aiMarketDay);
completeTransfer=(prev=>function(p,buyer,...a){
  const w0=p?.wage||0,r=prev(p,buyer,...a);
  try{if(p){
    if(buyer!==freeAgent&&clubs[buyer]&&!vt55Mine(buyer)){const cap=vt55Wage(p,buyer,undefined,w0);if(cap&&(p.wage||0)>cap)p.wage=cap;}
    VT55.c.delete(p.id);VT55.v++;}}catch{}
  return r;
})(completeTransfer);
// ---------- o dia: decisões de fim de contrato, pré-contratos, aviso da pré-época ----------
function vt55MineMonth(){
  if(unemp()||!clubs[state.team])return;
  for(const p of ixSquad()){
    const W=vt55Will(p);if(!W)continue;
    const nw=W.parts.filter(x=>VT55_NEW.has(x[2])).reduce((s,x)=>s+x[0],0);
    if(nw<=-14)moodShift(p,{unrest:5});
  }
}
moodDay=(prev=>function(day){
  prev(day);
  if(!state?.players)return;
  SQ90.on++;SQ90.map=null;SQ90.hd=undefined;
  try{
    try{vt55ContractDay(day);}catch(e){console.error(e);}
    try{vt55PreDay(day);}catch(e){console.error(e);}
  }finally{SQ90.on--;SQ90.map=null;SQ90.hd=undefined;}
  try{const S=state.vt55;if(S?.pre&&day>=S.pre.d){const t=S.pre.t;S.pre=null;if(t)pushNews({kind:'club',mine:true,team:state.team,text:t});}}catch(e){console.error(e);}
  try{if(new Date(day).getUTCDate()===1)vt55MineMonth();}catch(e){console.error(e);}
})(moodDay);
// ---------- agosto: a época fecha em julho e a nova começa a 01/08 ----------
function vt55Aug(day){try{return day>=Date.UTC(state.year,6,1)&&day<Date.UTC(state.year,8,1);}catch{return false;}}
advanceSeason=(prev=>function(...a){
  const y0=state.year;let sz=null,div0=null,pcs=null,tl=0;
  try{
    sz={};div0={};const idx=vt55Idx();
    for(const c of clubs){if(parentOf.has(c.id))continue;const t=idx.get(c.id);if(t)sz[c.id]=[t.g.length,t.f.length];div0[c.id]=vt55Div(c.id);}
    pcs=new Set((state.futureTransfers??[]).filter(x=>x&&x.year===y0&&x.pc55).map(x=>x.pid));
    tl=(state.transfers??[]).length;
  }catch(e){console.error(e);}
  VT55.adv=state.today;
  let r;try{r=prev(...a);}finally{VT55.adv=null;}
  try{if(state.year!==y0){
    const S=vt55S();S.sz=sz;S.szY=state.year;S.mv={};S.mvY=state.year;S.pl={};S.plY=state.year;
    for(const c of clubs){if(div0?.[c.id]==null||div0[c.id]===9)continue;const d1=vt55Div(c.id);if(d1!==9&&d1!==div0[c.id])S.mv[c.id]=d1<div0[c.id]?1:-1;}
    for(const t of (state.transfers??[]).slice(tl))if(pcs?.has(t.player))t.q90=1;
    for(const p of state.players){
      if(p.vt55e&&p.vt55e.y<state.year)delete p.vt55e;
      if(p.vt55no!=null&&p.vt55no<state.year)delete p.vt55no;
      if(p.vt55d!=null&&p.vt55d<state.year)delete p.vt55d;
      if(p.vt55m){p.vt55m=p.vt55m.filter(x=>state.today-x[1]<=150*DAY);if(!p.vt55m.length)delete p.vt55m;}
    }
    VT55.c.clear();VT55.ik=null;VT55.mkK=null;VT55.tk=null;VT55.bk=null;VT55.pk=null;VT55.nk=null;VT55.homes=null;VT55.favTop.clear();
  }}catch(e){console.error(e);}
  return r;
})(advanceSeason);
startSeason=(prev=>function(s,...a){
  const r=prev(s,...a);
  try{if(s===state&&VT55.adv!=null){
    const sep=s.today,d=Math.max(Date.UTC(s.year,7,1),VT55.adv+DAY);
    if(d<sep){
      const pre=(s.dailyNews??[]).filter(n=>n.day===sep&&typeof n.text==='string'&&n.text.startsWith('Arranca a pré-época'));
      s.dailyNews=(s.dailyNews??[]).filter(n=>!pre.includes(n));
      vt55S().pre={d:sep,t:pre[0]?.text??null};
      for(const n of s.dailyNews)if(n.day>d&&n.day<=sep)n.day=d;
      s.today=d;s.newsDay=d;
    }
  }}catch(e){console.error(e);}
  return r;
})(startSeason);
// em agosto há férias: sem treino nem particulares (a pré-época continua a 01/09)
tpDay=(prev=>function(day){if(vt55Aug(day))return;return prev(day);})(tpDay);
scheduleAiFriendlies=(prev=>function(...a){if(state&&vt55Aug(state.today))return;return prev(...a);})(scheduleAiFriendlies);
frInvite=(prev=>function(day){if(vt55Aug(day)&&day<Date.UTC(state.year,7,28))return;return prev(day);})(frInvite);
frWindow=(prev=>function(){const w=prev();try{const s=Date.UTC(state.year,8,3);if(w&&w.from<s)w.from=s;}catch{}return w;})(frWindow);
// ---------- o teu plantel: propostas, renovação, memória ----------
ofInterest=(prev=>function(o){
  const r=prev(o);
  try{const p=state.players[o.pid];if(!r||!p||!vt55Mine(p.team))return r;
    let s=r.s;const pro=[...r.pro],con=[...r.con];
    const W=vt55Will(p);
    if(W)for(const [v,t,c] of W.parts){if(!VT55_NEW.has(c)||!t)continue;const x=-v*.8;s+=x;if(x>0)pro.unshift(t);else con.unshift(t);}
    const sc=clubs[o.suitor]?.country,nat=countries.indexOf(p.nationality),mc=clubs[p.team]?.country;
    if(sc===nat&&mc!==nat){s+=10;pro.unshift('Voltava ao seu país');}
    let f=0;try{f=clubFairWage(p,o.suitor,trExpectedRole(p,o.suitor));}catch{}const w=Math.max(300,p.wage||0);
    if(f>=w*1.25){s+=Math.min(10,(f/w-1)*12);pro.push('Ia ganhar mais');}
    const lvl=s>=12?'yes':s>=-6?'maybe':'no';
    return {...r,s,lvl,label:lvl==='yes'?'Quer ir':lvl==='maybe'?'Admite sair':'Não quer ir',pro,con,why:(lvl==='no'?con:pro).slice(0,3)};
  }catch(e){console.error(e);}
  return r;
})(ofInterest);
ofRefuse=(prev=>function(o){
  let it=null;try{it=ofInterest(o);}catch{}
  let r=prev(o);
  try{const p=state.players[o.pid];
    if(p&&vt55Mine(p.team)&&it&&(it.lvl==='yes'||(it.lvl==='maybe'&&trRep(o.suitor)>=trRep(p.team)-5))){
      p.vt55m=[...(p.vt55m??[]).filter(x=>x[0]!==owningClub(o.suitor)),[owningClub(o.suitor),state.today,it.lvl]].slice(-3);VT55.c.delete(p.id);
      if(typeof r==='string')r=r.replace(/\s*$/,'')+' '+p.name+(it.lvl==='yes'?' queria muito ir e':' admitia ir e')+' vai lembrar-se disto.';
    }}catch(e){console.error(e);}
  return r;
})(ofRefuse);
rnStart=(prev=>function(p,...a){
  prev(p,...a);
  try{const n=rnOpen;if(n&&n.pid===p?.id&&p.vt55no===state.year&&!n.block){const why=vt55Why(p);
    n.block={reason:'não quer renovar: '+why,breakAt:1.3};
    n.hint=(n.hint??'')+' Atenção: '+p.name+' não quer renovar ('+why+'). Só uma proposta muito acima do normal o faz ficar.';render();}}catch(e){console.error(e);}
})(rnStart);
trSetupTerms=(prev=>function(n){
  prev(n);
  try{const p=state.players[n.pid];if(!p||n.renew||unemp())return;
    const j=vt55Join(p,state.team);n.vt55=j;const lo=t=>t.charAt(0).toLowerCase()+t.slice(1);
    if(j.lvl==='no'&&!n.block){const c=lo(j.con[0]??'não está interessado');n.block={reason:'não quer vir: '+c,breakAt:1.35};
      n.hint=(n.hint??'')+' Atenção: '+p.name+' não quer vir ('+c+'). Só uma proposta muito acima do normal o faria mudar de ideias.';}
    else if(j.lvl==='yes'){n.demand=Math.round(n.demand*.96/50)*50;if(j.pro[0])n.hint=(n.hint??'')+' '+p.name+' quer vir: '+lo(j.pro[0])+'.';}
  }catch(e){console.error(e);}
})(trSetupTerms);
// notícias próprias de transferências: o teu clube, os grandes do teu país, negócios pagos e jogadores de seleção
tf46Imp=(prev=>function(t,p,ours,me){
  const s=prev(t,p,ours,me);
  try{if(!s||ours||t.fee>0||(p.nt91?.c??0)>0)return s;
    return [t.buyer,t.seller].some(id=>clubs[id]&&clubs[id].country===me&&vt55Big(id))?s:0;}catch{return s;}
})(tf46Imp);
// ---------- ecrãs ----------
function vt55Card(p){
  if(!state||!p||p.retired)return '';
  const free=p.team===freeAgent||p.team==null||!clubs[p.team],me=!unemp()&&clubs[state.team]?state.team:null;
  const li=arr=>arr.map(([v,t])=>'<li class="'+(v>0?'p':'n')+'">'+esc(t)+'</li>').join('');
  let h='';
  if(!free){
    const W=vt55Will(p);
    if(W){const top=W.parts.filter(x=>x[2]!=='nz'&&x[1]).sort((a,b)=>Math.abs(b[0])-Math.abs(a[0])).slice(0,3);
      h+='<div class="vt55-h"><span>Vontade de ficar '+esc(vt55No(p.team))+'</span><b class="vt55-'+W.tone+'t">'+W.w+'</b></div>'+
        '<div class="vt55-bar"><i class="vt55-'+W.tone+'" style="width:'+Math.max(4,W.w)+'%"></i></div><p class="vt55-l">'+esc(W.label)+'</p>'+(top.length?'<ul>'+li(top)+'</ul>':'');}
    const e=p.vt55e?.y===state.year?p.vt55e:null;
    if(e)h+='<p class="vt55-e">Não renova: '+esc(e.k==='p'?e.why:'o clube não o quer manter ('+e.why+')')+'.</p>';
    else if(p.vt55no===state.year)h+='<p class="vt55-e">Não quer renovar: '+esc(vt55Why(p))+'.</p>';
  }
  if(me!=null&&(free||owningClub(p.team)!==owningClub(me))){
    const j=vt55Join(p,me),items=[...j.pro.slice(0,j.con.length?1:2).map(t=>[1,t]),...j.con.slice(0,j.pro.length?1:2).map(t=>[-1,t])];
    h+='<div class="vt55-j"><span>Vir para '+esc(jrO(me))+'</span><span class="mk-vt '+j.lvl+'">'+esc(j.label)+'</span></div>'+(items.length?'<ul>'+li(items)+'</ul>':'');
  }
  if(!h)return '';
  return '<section class="fx-month vt55-box" title="A vontade é revista todos os meses e sempre que chega uma proposta"><header><span>Vontade do jogador</span></header>'+h+'</section>';
}
ppTransferPage=(prev=>function(p){
  let h=prev(p);
  try{const c=vt55Card(p);if(c){const i=h.lastIndexOf('</aside>');if(i>=0)h=h.slice(0,i)+c+h.slice(i);}}catch(e){console.error(e);}
  return h;
})(ppTransferPage);
// perfil › Transferência sem descer em ecrãs baixos: a coluna da direita (e, se preciso, a da esquerda) desce na sua caixa
renderView=(prev=>function(...a){
  const r=prev.apply(this,a);
  try{const c=document.querySelector('#app .app-content');
    if(c&&c.scrollHeight>c.clientHeight&&c.querySelector('.ppx-wrap .vt55-box')&&typeof u626Box==='function'){
      u626Box(c,c.querySelector('.ppx-wrap .ppx-side'),200);
      if(c.scrollHeight>c.clientHeight)u626Box(c,c.querySelector('.ppx-wrap .ppx-main'),200);
    }}catch(e){console.error(e);}
  return r;
})(renderView);
mkStatusOf=(prev=>function(p,listMap){
  const sub=mkF.st==='fim'?(mkF.fe??'all'):'all';
  const e=p.vt55e?.y===state.year&&p.contractEnd===state.year&&p.team!==freeAgent?p.vt55e:null;
  if(e)return {k:sub==='all'||sub===e.k?'fim':'fimx',l:e.k==='p'?'Quer sair':'Clube não quer',why:'Não renova: '+e.why};
  const r=prev(p,listMap);
  if(r.k==='fim'&&sub!=='all'&&sub!=='pend')return {...r,k:'fimx'};
  if(r.k==='fim')return {...r,l:'Por decidir',why:'Último ano de contrato: ainda não decidiu se renova'};
  return r;
})(mkStatusOf);
mkPlayerRow=(prev=>function(p,st){
  const h=prev(p,st);
  try{if(unemp()||!clubs[state.team])return h;const j=vt55Join(p,state.team);
    const tip=[...j.pro.slice(0,2),...j.con.slice(0,2).map(x=>'− '+x)].join(' · ');
    const cell='<td><span class="mk-vt '+j.lvl+'" title="'+esc(tip)+'">'+esc(j.label)+'</span></td>',k='<td>'+contractLabel(p)+'</td>',i=h.indexOf(k);
    if(i>=0)return h.slice(0,i)+cell+h.slice(i);}catch(e){console.error(e);}
  return h;
})(mkPlayerRow);
function vt55Head(h){return unemp()||!clubs[state.team]?h:h.replace('<th>Estado</th>','<th>Estado</th><th title="Vontade de vir para o teu clube">Vir?</th>');}
mkTargets=(prev=>function(){return vt55Head(prev());})(mkTargets);
mkSearch=(prev=>function(){
  let h=vt55Head(prev());
  try{
    h=h.replace(/(data-v="fim"[^>]*>)Fim de contrato</,'$1Em fim de contrato<');
    if(mkF.st==='fim'){
      const me=trLeague(state.team),scope=p=>mkF.scope==='pt'?(p.team===freeAgent?countries.indexOf(p.nationality)===0:clubs[p.team]?.country===0):mkF.scope==='liga'?trLeague(p.team)===me:true;
      const n={all:0,p:0,c:0,pend:0};
      for(const p of state.players){if(p.retired||p.u19||p.contractEnd!==state.year||p.team===freeAgent||!clubs[p.team]||!isTransferable(p)||owningClub(p.team)===owningClub(state.team)||!scope(p))continue;
        n.all++;const e=p.vt55e?.y===state.year?p.vt55e:null;if(e)n[e.k]++;else n.pend++;}
      const cur=mkF.fe??'all',chip=(v,l)=>'<button type="button" data-mkf="fe" data-v="'+v+'"'+(cur===v?' class="on" aria-pressed="true"':'')+'>'+l+' · '+n[v]+'</button>';
      const row='<div class="mk-frow"><span>Fim de contrato</span><div class="fx-switch">'+chip('all','Todos')+chip('p','Não renova: quer sair')+chip('c','Não renova: clube não quer')+chip('pend','Por decidir')+'</div></div>';
      const i=h.indexOf('<div class="mk-frow">',h.indexOf('<div class="mk-frow">')+5);
      if(i>0)h=h.slice(0,i)+row+h.slice(i);
    }
  }catch(e){console.error(e);}
  return h;
})(mkSearch);
"""

CSS = r"""
/* ===== V6.55 · vontade dos jogadores ===== */
#app .mk-vt{font-size:.74rem;font-weight:700;padding:2px 9px;border-radius:999px;background:#ffffff10;white-space:nowrap}
#app .mk-vt.yes{color:#7be0a0}#app .mk-vt.maybe{color:#ffd56e}#app .mk-vt.no{color:#ff8f8f}
#app .vt55-box .vt55-h,#app .vt55-box .vt55-j{display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-size:.86rem;color:#d6dbe6}
#app .vt55-box .vt55-j{margin-top:8px;padding-top:7px;border-top:1px solid #ffffff14;align-items:center}
#app .vt55-box .vt55-h b{font-size:1.2rem;font-weight:800;line-height:1}
#app .vt55-box{padding-bottom:10px}
#app .vt55-gt{color:#7be0a0}#app .vt55-yt{color:#ffd56e}#app .vt55-ot{color:#ffb070}#app .vt55-rt{color:#ff8f8f}
#app .vt55-bar{height:8px;border-radius:99px;background:#ffffff14;overflow:hidden;margin:6px 0 4px}
#app .vt55-bar i{display:block;height:100%}
#app .vt55-bar .vt55-g{background:linear-gradient(90deg,#2f9e62,#7be0a0)}
#app .vt55-bar .vt55-y{background:linear-gradient(90deg,#c99a2e,#ffd56e)}
#app .vt55-bar .vt55-o{background:linear-gradient(90deg,#c7652a,#ffb070)}
#app .vt55-bar .vt55-r{background:linear-gradient(90deg,#e3262b,#ff6b6b)}
#app .vt55-box .vt55-l{margin:0;font-size:.8rem;font-weight:700;color:#aab3c5}
#app .vt55-box ul{margin:4px 0 0;padding:0;list-style:none}
#app .vt55-box li{font-size:.78rem;padding:1px 0;color:#d6dbe6}
#app .vt55-box li.p::before{content:'+ ';color:#7be0a0;font-weight:800}
#app .vt55-box li.n::before{content:'− ';color:#ff8f8f;font-weight:800}
#app .vt55-box .vt55-e{margin:8px 0 0;font-size:.8rem;color:#ff8f8f;font-weight:700}
#app .ppx-wrap .ppx-side[data-fr]>*,#app .ppx-wrap .ppx-main[data-fr]>*{flex-shrink:0}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
