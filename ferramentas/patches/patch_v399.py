"""V3.99 · Mercado de treinadores (ideia do CM4):
- um clube que despede (ou perde) o treinador fica uns dias com o adjunto como interino e depois escolhe:
  treinador livre, treinador de um clube mais pequeno (paga indemnização, e esse clube fica à procura → cadeia)
  ou tu, se a tua reputação chegar;
- com clube, podes ser abordado por clubes maiores (Aceitar / Recusar); recusar agrada à direção;
- Mercado › Treinadores livres mostra os clubes à procura de treinador e deixa candidatar-te
  (se tens clube, a direção não gosta);
- Plantel › Estatuto e felicidade: sai a caixa repetida «Confiança e papel no plantel»; a moral passa para os cartões."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# Estatuto e felicidade: tirar a caixa repetida e pôr a moral nos cartões
once("</p></section>'+\n    confidenceRoles();", "</p></section>';", "conf-box")
once("'<small>'+esc(roles[p.role])+' · '+(p.gamesPlayed??0)+' jogos</small></div>'+hapDot(p,false)",
     "'<small>'+esc(roles[p.role])+' · '+(p.gamesPlayed??0)+' jogos · moral '+esc(moraleLabel(moraleOf(p)))+'</small></div>'+hapDot(p,false)", "st-moral")

JS = r"""
// ===== V3.99 · Mercado de treinadores =====
financeTypes.coachComp='Indemnização de treinador';
function cvList(){return state.coachVac??=[];}
function cvOf(team){return (state.coachVac??[]).find(v=>v.team===team)??null;}
function cvLocal(team){return clubs[team]?.country===clubs[state.team]?.country;}
function cvOpen(team,why){
  if(team==null||parentOf.has(team)||cvOf(team))return;
  cvList().push({team,since:state.today,decide:state.today+(5+Math.floor(Math.random()*8))*DAY,why,applied:false,asked:[],waitUser:0});
}
function cvTarget(team){return clubStarValue(team)*18;}
function cvUserFits(v){
  const uc=userCoach();if(!uc||v.userAsked)return false;
  const u=unemp(),rep=uc.rep??0;
  if(u&&u.old===v.team)return false;
  if(state.cvLeft===v.team)return false;
  if(!cvLocal(v.team)&&rep<40)return false;
  if(!u){
    if(owningClub(v.team)===owningClub(state.team)||clubStarValue(v.team)<=clubStarValue(state.team))return false;
    if((uc.hiredDay??state.today)>state.today-150*DAY)return false;
  }
  return rep>=cvTarget(v.team)-(v.applied?22:15);
}
function cvCandidates(v){
  const t=cvTarget(v.team),star=clubStarValue(v.team),out=[];
  for(const c of state.coaches??[]){
    if(c.user||v.asked.includes(c.id))continue;
    if(c.team==null){
      if(c.leftTeam===v.team||state.today-(c.freeSince??0)<7*DAY||Math.abs(c.rep-t)>25)continue;
      out.push({c,score:30-Math.abs(c.rep-t)+Math.random()*8});continue;
    }
    if(c.team===v.team||parentOf.has(c.team)||cvOf(c.team))continue;
    if(clubStarValue(c.team)>=star-.25)continue;
    if(clubs[c.team].country!==clubs[v.team].country&&c.rep<60)continue;
    if((c.hiredDay??-1e15)>state.today-120*DAY)continue;
    if(c.rep<t-15||c.rep>t+30)continue;
    out.push({c,score:34-Math.abs(c.rep-t)*.8+Math.random()*10});
  }
  return out.sort((a,b)=>b.score-a.score);
}
function cvNews(team,text){if(cvLocal(team)||owningClub(team)===owningClub(state.team))pushNews({kind:'board',mine:false,team,text});}
function cvRejectUser(v,winner){if(v.applied)pushNews({kind:'board',mine:true,team:v.team,text:'O '+club(v.team)+' agradeceu a tua candidatura, mas escolheu '+winner+'.'});}
function cvResolve(v){
  const day=state.today;
  if(cvUserFits(v)&&Math.random()<(v.applied?.85:.5)){
    v.userAsked=true;const u=unemp(),exp=day+(u?10:7)*DAY;
    if(u){if(!(u.refused??[]).includes(v.team)&&!u.offers.some(o=>o.team===v.team)){
      u.offers.push({team:v.team,day,expires:exp});v.waitUser=exp;
      pushNews({kind:'board',mine:true,team:v.team,text:'Convite: o '+club(v.team)+' ('+(leagues[clubs[v.team].group]??'')+') procura treinador e escolheu-te. Responde até '+shortDate(exp)+'.'});return;}}
    else{
      (state.coachJobOffers??=[]).push({team:v.team,day,expires:exp});v.waitUser=exp;
      pushNews({kind:'board',mine:true,team:v.team,text:'O '+club(v.team)+' pediu autorização à tua direção para falar contigo: querem-te como treinador. Responde até '+shortDate(exp)+' (Gabinete).'});return;}
  }
  const best=cvCandidates(v)[0];
  if(best&&best.c.team!=null){
    const c=best.c,from=c.team;
    if(Math.random()<.3){v.asked.push(c.id);v.decide=day+3*DAY;cvNews(v.team,coachName(c)+' recusou o convite do '+club(v.team)+' e fica no '+club(from)+'.');return;}
    const comp=Math.max(1000,Math.round(c.wage*6/500)*500);
    try{postFinance(state,owningClub(v.team),'coachComp',-comp,'Indemnização pelo treinador '+coachName(c));postFinance(state,owningClub(from),'coachComp',comp,'Saída do treinador '+coachName(c));}catch(e){console.error(e);}
    closeStint(c,'Saiu para o '+club(v.team));hireCoach(c,v.team,'Contratado ao '+club(from));
    cvOpen(from,'saída');
    cvNews(v.team,'O '+club(v.team)+' foi buscar '+coachName(c)+' ao '+club(from)+' (indemnização de '+cash(comp)+'). O '+club(from)+' procura agora um novo treinador.');
    cvRejectUser(v,coachName(c));return;
  }
  const team=v.team;
  if(best){hireCoach(best.c,team,'Contratado');cvNews(team,'O '+club(team)+' tem novo treinador: '+coachName(best.c)+'.');cvRejectUser(v,coachName(best.c));return;}
  const names=new Set((state.coaches??[]).map(c=>c.first+' '+c.last));
  const c=newCoachFor(team,names);c.hiredDay=day;state.coaches.push(c);
  state.coachVac=cvList().filter(x=>x.team!==team);
  cvNews(team,'O '+club(team)+' tem novo treinador: '+coachName(c)+'.');cvRejectUser(v,coachName(c));
}
function cvDay(day){
  if(!state?.coaches)return;
  const u=unemp();
  state.coachJobOffers=(state.coachJobOffers??[]).filter(o=>o.expires>=day&&!u);
  for(const v of [...cvList()]){
    if(v.waitUser){
      const still=u?u.offers.some(o=>o.team===v.team):state.coachJobOffers.some(o=>o.team===v.team);
      if(still&&day<=v.waitUser)continue;
      v.waitUser=0;v.decide=Math.max(v.decide,day+DAY);continue;
    }
    if(day>=v.decide)cvResolve(v);
  }
}
// contratar fecha a vaga e marca a data
hireCoach=(prev=>function(c,team,reason){prev(c,team,reason);c.hiredDay=state.today;state.coachVac=(state.coachVac??[]).filter(v=>v.team!==team);})(hireCoach);
// preencher clubes sem treinador (respeita as vagas abertas e o tempo sem clube)
ensureCoaches=function(){
  if(!state?.players)return;
  state.coaches??=[];
  const names=new Set(state.coaches.map(c=>c.first+' '+c.last));
  const uc=userCoach(),ue=unemp();
  if(uc&&!ue&&uc.team!==state.team){if(uc.team!=null)closeStint(uc,'Saída');hireCoach(uc,state.team,'Contratado');uc.moves.at(-1).from=null;}
  if(uc&&!ue)for(const c of state.coaches)if(!c.user&&c.team===state.team)closeStint(c,'Substituído');
  if(uc&&uc.team!=null)uc.hiredDay??=state.today;
  const has=new Set(state.coaches.filter(c=>c.team!=null).map(c=>c.team));
  const vac=new Set((state.coachVac??[]).map(v=>v.team));
  for(const cl of clubs){
    if(has.has(cl.id)||vac.has(cl.id)||(uc&&!ue&&cl.id===state.team))continue;
    const target=clubStarValue(cl.id)*18;
    const pool=state.coaches.filter(c=>!c.user&&c.team==null&&c.leftTeam!==cl.id&&(state.today-(c.freeSince??0))>=30*DAY&&Math.abs(c.rep-target)<=25).sort((a,b)=>b.rep-a.rep);
    if(pool.length){hireCoach(pool[0],cl.id,'Contratado');continue;}
    const c=newCoachFor(cl.id,names);c.hiredDay=state.today-200*DAY;names.add(c.first+' '+c.last);state.coaches.push(c);
  }
};
// despedimentos da IA: o adjunto fica como interino e abre-se a vaga
fireCheck=function(final){
  if(state.round<8&&!final)return;
  for(const c of state.coaches??[]){
    if(c.user||c.team==null||parentOf.has(c.team))continue;
    const e=expectedPlace(c.team);if(!e)continue;
    let place;try{place=table(e.g).findIndex(r=>r.id===c.team)+1;}catch{continue;}
    if(!place)continue;
    const gap=place-e.exp;
    if((final&&gap>=2&&Math.random()<.5)||(!final&&gap>=Math.max(3,Math.round(e.size*.3))&&Math.random()<.3)){
      const team=c.team;closeStint(c,'Despedido');c.rep=Math.max(0,c.rep-5);cvOpen(team,'despedimento');
      cvNews(team,club(team)+' despediu o treinador '+coachName(c)+' ('+place+'.º lugar, abaixo do objetivo). O adjunto fica como interino enquanto o clube procura treinador.');
    }
  }
};
// o teu despedimento também abre vaga no teu antigo clube
bdSack=(prev=>function(){const old=state.team;prev();cvOpen(old,'despedimento');})(bdSack);
coachLinkFor=(prev=>function(team){const v=cvOf(team);if(v&&!clubCoach(team))return '<span class="muted">Interino · à procura de treinador</span>';return prev(team);})(coachLinkFor);
moodDay=(prev=>function(day){prev(day);try{cvDay(day);}catch(e){console.error(e);}})(moodDay);

// Mercado › Treinadores livres: clubes à procura de treinador
function cvSection(){
  const list=cvList().filter(v=>!clubCoach(v.team)).sort((a,b)=>clubStarValue(b.team)-clubStarValue(a.team));
  const u=unemp(),uc=userCoach();
  const rows=list.map(v=>{
    const mine=owningClub(v.team)===owningClub(state.team)&&!u;
    const btn=mine||(u&&u.old===v.team)||state.cvLeft===v.team?'<span class="muted">—</span>':v.applied?'<span class="mk-st mk-lista">Candidatura enviada</span>':'<button class="mk-mini" data-cv-apply="'+v.team+'">Candidatar-me</button>';
    return '<tr><td>'+crestBadge(v.team,18)+' '+esc(club(v.team))+'</td><td>'+esc(leagues[clubs[v.team].group]??'')+'</td><td>'+clubStars(v.team)+'</td><td>'+(v.why==='saída'?'O treinador saiu':'Despediu o treinador')+'</td><td>'+shortDate(v.since)+'</td><td>'+btn+'</td></tr>';
  }).join('');
  return '<section class="fx-month cv-sec"><header><span>Clubes à procura de treinador</span><small>'+list.length+' com o adjunto como interino · reputação '+Math.round(uc?.rep??0)+'/100</small></header>'+
    (list.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Clube</th><th>Competição</th><th>Nível</th><th>Motivo</th><th>Desde</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>':'<p class="fx-empty">Neste momento nenhum clube anda à procura de treinador.</p>')+
    '<p class="tr-how">Cada clube decide em poucos dias: um treinador livre, um treinador de um clube mais pequeno (paga indemnização e esse clube fica à procura) ou tu, se a tua reputação chegar. '+(u?'Candidatar-te aumenta a hipótese de te escolherem.':'Se te candidatares estando empregado, a tua direção vai saber e não vai gostar.')+'</p></section>';
}
marketCoaches=(prev=>function(){return cvSection()+prev();})(marketCoaches);

// convites quando tens clube (Gabinete)
renderView=(prev=>function(){
  prev();
  try{
    if(!state||state.match||unemp()||tab!==tabs[0])return;
    const offers=state.coachJobOffers??[];if(!offers.length)return;
    const box=document.querySelector('.app-content');if(!box||box.querySelector('.cv-panel'))return;
    const el=document.createElement('section');el.className='fx-month ue-panel cv-panel';
    el.innerHTML='<header><span>Interesse noutro clube</span><small>A tua reputação: '+Math.round(userCoach()?.rep??0)+'/100 · se aceitares, o '+esc(club(state.team))+' recebe uma indemnização</small></header><div class="ue-body">'+
      offers.map(o=>'<div class="ue-offer">'+crestBadge(o.team,30)+'<div><b>'+esc(club(o.team))+'</b><small>'+esc(leagues[clubs[o.team].group]??'')+' · '+esc(countries[clubs[o.team].country])+' · responde até '+shortDate(o.expires)+'</small></div><span>'+clubStars(o.team)+'</span>'+
        '<button class="primary" data-cv-accept="'+o.team+'">Aceitar</button><button data-cv-refuse="'+o.team+'">Recusar</button></div>').join('')+
      '<p class="tr-how">Aceitar: deixas o '+esc(club(state.team))+' já hoje e a carreira continua no clube novo. Recusar: a direção do '+esc(club(state.team))+' gosta da tua lealdade.</p></div>';
    box.prepend(el);
  }catch(e){console.error(e);}
})(renderView);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-cv-accept],[data-cv-refuse],[data-cv-apply]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(b.dataset.cvApply){
    const v=cvOf(Number(b.dataset.cvApply));if(!v||v.applied)return;
    v.applied=true;v.decide=Math.max(v.decide,state.today+2*DAY);
    if(!unemp()){const s=ixState();s.boardMod=Math.max(-30,(s.boardMod??0)-8);
      pushNews({kind:'board',mine:true,team:state.team,text:'A direção do '+club(state.team)+' soube que te candidataste ao '+club(v.team)+' e não gostou.'});}
    return commit('Candidatura enviada ao '+club(v.team)+'.');
  }
  const team=Number(b.dataset.cvAccept??b.dataset.cvRefuse);
  const o=(state.coachJobOffers??[]).find(x=>x.team===team);if(!o)return;
  if(b.dataset.cvRefuse){
    state.coachJobOffers=state.coachJobOffers.filter(x=>x.team!==team);
    const s=ixState();s.boardMod=Math.min(30,(s.boardMod??0)+4);
    pushNews({kind:'board',mine:true,team:state.team,text:'Recusaste o '+club(team)+'. A direção do '+club(state.team)+' agradece a tua lealdade.'});
    return commit('Convite do '+club(team)+' recusado.');
  }
  const old=state.team,uc=userCoach();
  state.coachJobOffers=[];
  const prevCoach=clubCoach(team);if(prevCoach&&!prevCoach.user)closeStint(prevCoach,'Saída');
  const comp=Math.max(1000,Math.round((uc?.wage??1000)*6/500)*500);
  try{postFinance(state,owningClub(team),'coachComp',-comp,'Indemnização pelo treinador');postFinance(state,owningClub(old),'coachComp',comp,'Saída do treinador');}catch(err){console.error(err);}
  if(uc&&uc.team!=null)closeStint(uc,'Saiu para o '+club(team));
  cvOpen(old,'saída');state.cvLeft=old;
  try{recordAppointment(team);ensureCoaches();}catch(err){console.error(err);}
  state.bdLadder={stage:0};
  pushNews({kind:'board',mine:false,team:old,text:'O '+club(old)+' recebe '+cash(comp)+' de indemnização e procura um novo treinador.'});
  pushNews({kind:'board',mine:true,team,text:'Apresentação oficial: és o novo treinador do '+club(team)+'.'});
  tab=tabs[0];playerPageId=null;commit('Novo clube: '+club(team)+'.');
},true);
// quando estás sem clube, o quadro «Sem clube» mostra também as vagas
renderView=(prev=>function(){
  prev();
  try{
    const u=unemp();if(!u||state.match)return;
    const p=document.querySelector('.ue-panel .ue-body');if(!p||p.querySelector('.cv-sec'))return;
    if(cvList().some(v=>!clubCoach(v.team)))p.insertAdjacentHTML('beforeend',cvSection());
  }catch(e){console.error(e);}
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.99 ===== */
.cv-panel{border-color:#ffd56e66}.cv-panel header span{color:#ffd56e}
.ue-body .cv-sec{margin:0}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
