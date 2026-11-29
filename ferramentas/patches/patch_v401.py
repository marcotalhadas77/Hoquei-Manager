"""V4.01 · Rumores com interesse verdadeiro (modelo CM4):
- os rumores sobre os teus jogadores deixam de ser inventados: nascem de um clube que quer mesmo o jogador
  e tem dinheiro para isso (mesmo país ou clube maior); são mais raros;
- as respostas têm consequências visíveis:
  «Não está à venda» → o clube retira-se, ninguém faz propostas durante 30 dias; o jogador agradece
    ou fica desagradado (se o clube era maior e ele queria ir);
  «Ouvir propostas» → o jogador fica Disponível e o clube faz mesmo uma proposta em poucos dias
    (Mercado › Propostas; com o mercado fechado, logo que abrir);
  «Não comentar» → o clube pode avançar na mesma ou o interesse arrefece (aparece nas notícias);
- rumores de outros clubes só com clubes plausíveis (mesmo país ou maiores, com dinheiro)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# os rumores ao acaso deixam de escolher jogadores teus
once("const ownTarget=Math.random()<.3;", "const ownTarget=false;", "own")
once("const suitors=p?clubs.filter(c=>c.id!==p.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(p.team)&&clubBase(c)>=p.rating-10):[];",
     "const suitors=p?clubs.filter(c=>c.id!==p.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(p.team)&&clubBase(c)>=p.rating-10&&(c.country===clubs[p.team].country||clubBase(c)>=p.rating)&&(state.finances?.[c.id]?.balance??0)>=price(p)*.8):[];",
     "suitors")

JS = r"""
// ===== V4.01 · Rumores com interesse verdadeiro =====
function rmList(){return state.interest??=[];}
function rmFee(p){const mult={lista:.85,dispensavel:.7,intrans:1.8,disp:1,none:1.05,emprest:1}[trStatus(p)]??1;return trRound(price(p)*mult*(.95+Math.random()*.2));}
function rmSuitors(p,fee){
  const home=clubs[state.team].country,mine=clubBase(clubs[state.team]);
  return clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&trBal(c.id)>=fee&&clubBase(c)>=p.rating-10&&
    (c.country===home||clubBase(c)>=mine)&&!refusesComparableClub(state.team,c.id));
}
function rmOpen(pid){return rmList().find(i=>i.pid===pid&&!['closed','offer'].includes(i.stage));}
function rmDay(day){
  if(!state?.players||unemp?.())return;
  const open=windowOpen();
  // interesse em curso
  for(const it of rmList()){
    const p=state.players[it.pid];
    if(['closed','offer'].includes(it.stage))continue;
    if(!p||p.team!==state.team){it.stage='closed';continue;}
    if(it.stage==='rumour'&&day>it.day+7*DAY){const nn=(state.dailyNews??[]).find(x=>x.intId===it.id&&!x.answered);if(nn)nn.answered='Sem resposta: o rumor continuou a circular.';it.stage='ignore';it.offerDay=Math.random()<.5?day+(2+Math.floor(Math.random()*6))*DAY:null;it.fade=day+14*DAY;}
    if((it.stage==='listen'||it.stage==='ignore')&&it.offerDay&&day>=it.offerDay&&open){
      if(p.preAgreed==null&&!(p.handsOff&&day<p.handsOff)&&canRelease(p)&&!activeLoan(p)&&trBal(it.suitor)>=it.fee*.9){trOfferNews(p,it.suitor,it.fee);it.stage='offer';}
      else{it.stage='closed';pushNews({kind:'rumour',mine:true,team:it.suitor,pid:p.id,text:'O '+club(it.suitor)+' desistiu de '+p.name+'.'});}
      continue;
    }
    if(it.stage==='ignore'&&!it.offerDay&&day>=it.fade){it.stage='closed';pushNews({kind:'rumour',mine:true,team:it.suitor,pid:p.id,text:'O interesse do '+club(it.suitor)+' por '+p.name+' arrefeceu. Não houve proposta.'});}
  }
  state.interest=rmList().filter(i=>i.stage!=='closed'||day-i.day<120*DAY).slice(-40);
  // novo interesse
  if(Math.random()>(open?.1:.03))return;
  const pool=ixSquad().filter(p=>isTransferable(p)&&p.lastMove!==state.year&&p.preAgreed==null&&!(p.handsOff&&day<p.handsOff)&&canRelease(p)&&!activeLoan(p)&&!rmOpen(p.id)&&
    !rmList().some(i=>i.pid===p.id&&day-i.day<45*DAY));
  const w=p=>({lista:4,dispensavel:4,disp:1.5,none:1,emprest:.4,intrans:.15}[trStatus(p)]??1)*(.3+Math.max(0,p.rating-55)/20);
  const tot=pool.reduce((s,p)=>s+w(p),0);if(!tot)return;
  let r=Math.random()*tot,p=pool[0];for(const q of pool){r-=w(q);if(r<=0){p=q;break;}}
  const fee=rmFee(p),sl=rmSuitors(p,fee);if(!sl.length)return;
  const ws=c=>c.country===clubs[state.team].country?3:1;let t=Math.random()*sl.reduce((s,c)=>s+ws(c),0),s=sl[0];
  for(const c of sl){t-=ws(c);if(t<=0){s=c;break;}}
  state.intSeq=(state.intSeq??0)+1;
  const it={id:state.intSeq,pid:p.id,suitor:s.id,fee,day,stage:'rumour',offerDay:null};
  rmList().push(it);
  const outlet=newsRandom(outletsFor(state.team));
  const text=newsRandom([outlet+' avança: o '+s.name+' está de olho em '+p.name+'.','O '+s.name+' pediu informações sobre '+p.name+'.','Empresário de '+p.name+' visto em reunião com o '+s.name+'.']);
  pushNews({kind:'rumour',mine:true,team:s.id,pid:p.id,suitor:s.id,intId:it.id,actions:['keep','listen','ignore'],text:text+' Valor de mercado: cerca de '+cash(fee)+'.'+(open?'':' Com o mercado fechado, só pode haver negócio na próxima janela.')});
  rumourHit(p,s.id);
}
moodDay=(prev=>function(day){prev(day);try{rmDay(day);}catch(e){console.error(e);}})(moodDay);
newsAnswer=(prev=>function(id,key){
  const n=(state.dailyNews??[]).find(x=>x.id===id);
  const it=n?.intId!=null?rmList().find(i=>i.id===n.intId):null;
  if(!n||!it||n.answered||!n.actions?.includes(key))return prev(id,key);
  const p=state.players[it.pid];
  if(!p||p.team!==state.team){n.answered='Já não está no clube.';it.stage='closed';return commit();}
  const m=mood(p),bigger=clubBase(clubs[it.suitor])>clubBase(clubs[state.team])+3,open=windowOpen();
  let out='';
  if(key==='keep'){
    it.stage='closed';p.handsOff=Math.max(p.handsOff??0,state.today+30*DAY);
    if(bigger&&(m.wantsOut||Math.random()<.45)){moodShift(p,{unrest:15,confidence:-2});out='O '+club(it.suitor)+' retira-se. '+p.name+' queria ouvir a proposta e ficou desagradado (vê a Felicidade dele).';}
    else{moodShift(p,{unrest:-20,confidence:4,form:1});m.rumourClub=null;out='O '+club(it.suitor)+' retira-se. '+p.name+' agradece a confiança e diz estar focado no clube.';}
    out+=' Ninguém pode fazer propostas por ele até '+shortDate(p.handsOff)+'.';
  }else if(key==='listen'){
    it.stage='listen';if(!p.tStatus||p.tStatus==='none')p.tStatus='disp';
    it.offerDay=state.today+(1+Math.floor(Math.random()*4))*DAY;
    moodShift(p,bigger?{unrest:-10,confidence:-1}:{unrest:-4,confidence:-4});
    out='Disseste que ouves propostas: '+p.name+' fica «Disponível». O '+club(it.suitor)+' vai apresentar proposta '+(open?'nos próximos dias':'logo que o mercado abrir')+' — aparece em Mercado › Propostas.';
  }else{
    it.stage='ignore';it.fade=state.today+14*DAY;
    it.offerDay=Math.random()<.5?state.today+(3+Math.floor(Math.random()*8))*DAY:null;
    moodShift(p,{unrest:4});
    out='Sem comentários. O '+club(it.suitor)+' pode avançar na mesma ou desistir — vais saber pelas notícias.';
  }
  n.answered=out;commit();
})(newsAnswer);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
