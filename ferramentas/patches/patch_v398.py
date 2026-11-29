"""V3.98 · Despedimento a sério: ficas sem clube (o mundo continua, o antigo clube joga sozinho) e os convites chegam
(ou não) conforme a tua reputação de treinador. Com reputação alta podem vir de clubes maiores, também do estrangeiro.
Aceitar um convite faz o clube dispensar o treinador que lá estava."""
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
// ===== V3.98 · Sem clube depois do despedimento =====
function unemp(){return state?.unemployed??null;}
function ueMakeOffer(day){
  const u=unemp();if(!u)return;
  u.offers=(u.offers??[]).filter(o=>o.expires>=day);
  if(u.offers.length>=3)return;
  const rep=userCoach()?.rep??0;
  // posição de cada clube na escala (0 = mais modesto, 1 = maior); a reputação abre a porta a clubes maiores
  const cand=clubs.filter(c=>!parentOf.has(c.id)&&(c.country===0||rep>=40)).sort((a,b)=>clubBase(a)-clubBase(b));
  const top=Math.min(1,.3+rep*.007),low=Math.max(0,top-.3);
  const pool=cand.filter((c,i)=>{const q=i/Math.max(1,cand.length-1);return q>=low&&q<=top;}).filter(c=>c.id!==u.old&&!u.offers.some(o=>o.team===c.id)&&!(u.refused??[]).includes(c.id));
  if(!pool.length)return;
  const w=c=>c.country===0?1:.4;let t=Math.random()*pool.reduce((s,c)=>s+w(c),0),pick=pool[0];
  for(const c of pool){t-=w(c);if(t<=0){pick=c;break;}}
  u.offers.push({team:pick.id,day,expires:day+14*DAY});
  pushNews({kind:'board',mine:true,team:pick.id,text:'Convite: o '+club(pick.id)+' ('+(leagues[pick.group]??'')+') quer contratar-te como treinador. Responde até '+shortDate(day+14*DAY)+'.'});
}
function ueDay(day){
  const u=unemp();if(!u)return;
  const rep=userCoach()?.rep??0;
  if(Math.random()<.03+rep*.0015)ueMakeOffer(day);
  u.offers=(u.offers??[]).filter(o=>o.expires>=day);
}
// despedimento: ficas sem clube (substitui as 3 ofertas imediatas)
bdSack=function(){
  const old=state.team,uc=userCoach();
  pushNews({kind:'board',mine:true,team:old,text:'Foste despedido do '+club(old)+'. A direção não aceitou os maus resultados.'});
  if(uc){uc.rep=Math.max(0,(uc.rep??0)-5);closeStint(uc,'Despedido');}
  state.unemployed={since:state.today,old,offers:[],refused:[]};
  state.sackOffers=null;state.bdLadder={stage:0};
  if(Math.random()<.3+(uc?.rep??0)*.004)ueMakeOffer(state.today);
};
// gravações com as ofertas antigas
renderView=(prev=>function(){
  if(state?.sackOffers&&!state.unemployed){const uc=userCoach();state.unemployed={since:state.today,old:state.team,offers:state.sackOffers.map(t=>({team:t,day:state.today,expires:state.today+14*DAY})),refused:[]};state.sackOffers=null;if(uc&&uc.team!=null)closeStint(uc,'Despedido');}
  prev();
  try{
    const u=unemp();if(!u||state.match)return;
    const box=document.querySelector('.app-content');if(!box||box.querySelector('.ue-panel'))return;
    const rep=Math.round(userCoach()?.rep??0);
    const el=document.createElement('section');el.className='fx-month ue-panel';
    el.innerHTML='<header><span>Sem clube</span><small>Desde '+shortDate(u.since)+' · último clube: '+esc(club(u.old))+' · reputação '+rep+'/100</small></header><div class="ue-body">'+
      (u.offers.length?u.offers.map(o=>'<div class="ue-offer">'+crestBadge(o.team,30)+'<div><b>'+esc(club(o.team))+'</b><small>'+esc(leagues[clubs[o.team].group]??'')+' · '+esc(countries[clubs[o.team].country])+' · responde até '+shortDate(o.expires)+'</small></div><span>'+clubStars(o.team)+'</span>'+
        '<button class="primary" data-ue-accept="'+o.team+'">Aceitar</button><button data-ue-refuse="'+o.team+'">Recusar</button></div>').join(''):
        '<p class="muted">Ainda não há convites. Carrega em «Avançar dia» para o tempo passar: os convites chegam conforme a tua reputação (com reputação alta podem vir de clubes maiores e do estrangeiro).</p>')+
      '<p class="tr-how">Enquanto estás sem clube, o '+esc(club(u.old))+' joga sem ti e o resto do mundo continua.</p></div>';
    box.prepend(el);
  }catch(e){console.error(e);}
})(renderView);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ue-accept],[data-ue-refuse]');if(!b||!unemp())return;
  e.preventDefault();e.stopImmediatePropagation();
  const u=unemp();
  if(b.dataset.ueRefuse){const t=Number(b.dataset.ueRefuse);u.offers=u.offers.filter(o=>o.team!==t);(u.refused??=[]).push(t);commit('Convite do '+club(t)+' recusado.');return;}
  const team=Number(b.dataset.ueAccept);
  const prevCoach=clubCoach(team);
  if(prevCoach&&!prevCoach.user){closeStint(prevCoach,'Saída');pushNews({kind:'board',mine:false,team,text:'O '+club(team)+' dispensou '+coachName(prevCoach)+' para te contratar.'});}
  state.unemployed=null;
  try{recordAppointment(team);ensureCoaches();}catch(err){console.error(err);}
  pushNews({kind:'board',mine:true,team,text:'Apresentação oficial: és o novo treinador do '+club(team)+'.'});
  tab=tabs[0];playerPageId=null;commit('Novo clube: '+club(team)+'.');
},true);
// enquanto estás sem clube: o antigo clube joga sozinho e nada de decisões
managedFixtures=(prev=>function(){return unemp()?[]:prev();})(managedFixtures);
friendlyToday=(prev=>function(){return unemp()?null:prev();})(friendlyToday);
ensureCoaches=(prev=>function(){if(unemp())return;return prev();})(ensureCoaches);
trStart=(prev=>function(p){if(unemp())return message('Estás sem clube.');return prev(p);})(trStart);
for(const fn of ['bdMonthly','bdCheck','plWeekly','plBans','stMonthly','fnPoll','frInvite','breakDay','trAiOfferForUser','trAiPreContracts','trListRequestDay','ofDay','trStatusEffects','oddsNews']){
  const f=window[fn];if(typeof f==='function')window[fn]=function(...a){if(unemp())return;return f.apply(this,a);};
}
moodDay=(prev=>function(day){prev(day);try{ueDay(day);}catch(e){console.error(e);}})(moodDay);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.98 ===== */
.ue-panel{margin-bottom:14px;border-color:#ff8f8f66}
.ue-panel header span{color:#ff8f8f}
.ue-body{padding:12px 16px;display:grid;gap:10px}
.ue-offer{display:grid;grid-template-columns:auto 1fr auto auto auto;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;background:#ffffff08;border:1px solid #ffffff14}
.ue-offer div{display:flex;flex-direction:column}.ue-offer small{color:var(--muted)}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
