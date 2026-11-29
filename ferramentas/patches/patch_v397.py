"""V3.97 · Notícias com causa e consequência (modelo CM4). Sai: balneário/adeptos/direção ao acaso, perguntas
genéricas de jogadores, notícias de enchimento (treino, aniversários, avaliações semanais). Entra:
Direção: confiança mensal, escada voto de confiança → último aviso → despedimento (com ofertas de outros clubes),
revisão do orçamento em janeiro, novo presidente, avaliação de fim de época com nota.
Jogadores: queixa pública, faltas ao treino com multa, recurso de castigos, pedido de aumento por causa real,
conversa pelos motivos de felicidade, veteranos que ficam como treinadores da formação, jovens prontos para a A.
Equipa técnica: relatório mensal do treinador. Adeptos/imprensa: sondagens, protestos e festas (bilheteira),
ídolo dos adeptos, favoritos ao título. Clube: convites para particulares com cachê, avarias no pavilhão."""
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
// ===== V3.97 · Notícias com causa e consequência =====
financeTypes.fines='Multas e castigos';
const NWS={reprimand:'Repreender em público',promisemin:'Prometer minutos',ignorecrit:'Não ligar',awolfine:'Multar (1 semana de salário)',awollet:'Deixar passar',
  appeal:'Recorrer (1 500 €)',acceptban:'Aceitar o castigo',raise:'Aumentar 15%',refuseraise:'Recusar',hirecoach:'Contratar para a formação',declinecoach:'Agradecer',
  promote:'Subir à equipa A',keepb:'Manter na equipa B',acceptfr:'Aceitar o convite',declinefr:'Recusar',repair:'Reparar já',ignorebreak:'Deixar para depois'};
Object.assign(newsActions,NWS);
function nwOfficial(){try{return teamCalendar().filter(g=>isPlayed(g)&&!g.friendly);}catch{return [];}}
function nwWon(g){const gf=g.home===state.team?g.a:g.b,ga=g.home===state.team?g.b:g.a;return g.winner!=null?g.winner===state.team:gf>ga;}
function nwLost(g){const gf=g.home===state.team?g.a:g.b,ga=g.home===state.team?g.b:g.a;return g.winner!=null?g.winner!==state.team:gf<ga;}
function nwMonday(day){return new Date(day).getUTCDay()===1;}
// ---------- 1) fora: eventos ao acaso e notícias de enchimento ----------
function ixDaily(day){
  if(!state?.players||!state.coachProfileDone||state.match)return;
  const s=ixState();
  for(const p of [...s.pending]){
    if(day-p.day<=7*DAY)continue;
    s.pending=s.pending.filter(x=>x!==p);
    const n=state.dailyNews?.find(x=>x.ix===p.id);if(n)n.answered='Ficou sem resposta.';
  }
  ixClauseDay(day);
}
pushNews=(prev=>function(item){
  const t=String(item?.text??'');
  if(item&&(item.kind==='training'||item.kind==='birthday'||/^Avaliação semanal/.test(t)))return {id:-1,...item};
  if(item?.kind==='rumour'&&!item.mine&&Math.random()<.7)return {id:-1,...item};
  return prev(item);
})(pushNews);
function nwPurge(){
  const s=state?.ix;if(!s?.pending?.length)return;
  const bad=s.pending.filter(x=>['locker','player','fans','board_ask'].includes(x.kind));if(!bad.length)return;
  const ids=new Set(bad.map(x=>x.id));s.pending=s.pending.filter(x=>!ids.has(x.id));
  state.dailyNews=(state.dailyNews??[]).filter(n=>!ids.has(n.ix));if(ids.has(ixOpen))ixOpen=null;
}
renderView=(prev=>function(){try{nwPurge();}catch{}prev();})(renderView);
// notícias com botões que não são de um jogador do plantel
newsButtons=(prev=>function(n){
  if(n.clubAct){
    if(n.answered)return '<p class="news-answer">↳ '+esc(n.answered)+'</p>';
    if(state.today-n.day>10*DAY)return '';
    return '<div class="news-actions">'+n.actions.map(k=>'<button data-act="news-answer" data-news="'+n.id+'" data-choice="'+k+'">'+esc(newsActions[k]??k)+'</button>').join('')+'</div>';
  }
  return prev(n);
})(newsButtons);
// ---------- 2) conversa pelos motivos (substitui as perguntas genéricas) ----------
const HC={
  out:{q:'Quero sair do clube.',a:[['list','Ponho-te na lista de transferências','Fica na lista; deixa de querer forçar a saída'],['renew','Prometo melhorar o teu contrato no fim da época','Promessa de renovação'],['no','Não sais: tens contrato','Fica mais inquieto']]},
  minutes:{q:'Mister, quero jogar mais. Estou sempre no banco.',a:[['promise','Prometo que vais jogar nos próximos 3 jogos','Promessa de minutos'],['start','Passas a titular','Estatuto sobe para Titular + promessa'],['wait','Tens de esperar pela tua vez','Pode aceitar ou ficar inquieto']]},
  status:{q:'Acho que mereço mais do que este papel na equipa.',a:[['up','Tens razão, sobes de estatuto','Estatuto sobe um nível'],['promise','Vais ter oportunidades','Promessa de minutos'],['no','O teu papel é este','Fica inquieto']]},
  wage:{q:'Ganho muito menos do que colegas do meu nível.',a:[['raise','Aumento-te 15% já','Salário +15% (orçamento salarial)'],['renew','Revemos o contrato no fim da época','Promessa de renovação'],['no','O salário é o que assinaste','Fica inquieto; pode querer sair']]},
  renew:{q:'O meu contrato acaba e ninguém me disse nada.',a:[['now','Renovamos já por 2 épocas','Renova (+5% de salário)'],['later','Falamos no fim da época','Promessa de renovação'],['no','Não vais continuar','Sai no fim do contrato; fica desmotivado']]},
  listed:{q:'Porque é que estou na lista de transferências?',a:[['remove','Saís da lista','Deixa de estar à venda'],['keep','Não contamos contigo','Continua na lista, mais inquieto']]},
  rel:{q:'Sinto que não confia em mim.',a:[['sorry','Peço desculpa, vamos recomeçar','Relação melhora'],['firm','Mostra-me em campo','Relação piora um pouco (os profissionais aceitam)']]},
  broken:{q:'Prometeu-me uma coisa e não cumpriu.',a:[['comp','Compenso-te com um aumento de 8%','Salário +8%, relação melhora'],['sorry','Peço desculpa, não volta a acontecer','Relação melhora um pouco']]},
  rival:{q:'Contrataram alguém para o meu lugar?',a:[['reassure','O lugar continua a ser teu','Promessa de titularidade'],['compete','Vais ter de lutar por ele','Profissionais respondem bem; outros ficam inquietos']]},
  ok:{q:'Está tudo bem, mister.',a:[['ok','Continua assim','Mais confiança']]}
};
function hcKey(p){
  const h=hapOf(p),neg=h.reasons.filter(r=>r[0]==='-').map(r=>r[1]).join('|'),mid=h.reasons.filter(r=>r[0]==='~').map(r=>r[1]).join('|');
  if(/Quer sair/.test(neg))return 'out';if(/enganado/.test(neg))return 'broken';if(/Quer jogar mais/.test(neg))return 'minutes';
  if(/merece mais/.test(neg))return 'status';if(/Quer ganhar/.test(neg))return 'wage';if(/lista de transferências/.test(neg))return 'listed';
  if(/Relação tensa/.test(neg))return 'rel';if(/chegada de/.test(neg))return 'rival';if(/renovar/.test(mid))return 'renew';return 'ok';
}
let hcOpen=null;
function hcApply(p,key,ans){
  const m=mood(p),disc=attrOf(p,'Disciplina',10);let t='';
  const up=k=>{const i=ST_ORDER.indexOf(stOf(p));return ST_ORDER[Math.max(0,(i<0?3:i)-1)];};
  switch(key+':'+ans){
    case 'out:list':trSetStatus(p,'lista');t=p.name+' agradece e fica na lista. As propostas vão chegar a Mercado › Propostas.';break;
    case 'out:renew':case 'wage:renew':case 'renew:later':p.promise={type:'renew',year:state.year};moodShift(p,{unrest:-15});t='Fica registada a promessa de renovação (Plantel › Promessas).';break;
    case 'out:no':moodShift(p,{unrest:disc>=14?4:12,confidence:-3});m.rel=Math.max(-10,(m.rel??0)-2);t=disc>=14?p.name+' aceita, contrariado.':p.name+' sai do gabinete furioso.';break;
    case 'minutes:promise':case 'status:promise':p.promise={type:'play',left:3};moodShift(p,{unrest:-10,confidence:3});t='Promessa: '+p.name+' tem de jogar nos próximos 3 jogos.';break;
    case 'minutes:start':stSet(p,'titular');p.promise={type:'start',left:3};moodShift(p,{unrest:-15,confidence:5});t=p.name+' passa a titular. Tem de ser titular nos próximos 3 jogos.';break;
    case 'minutes:wait':if(disc>=12){moodShift(p,{confidence:-1});t=p.name+' aceita esperar.';}else{moodShift(p,{unrest:6,confidence:-3});t=p.name+' não aceitou bem.';}break;
    case 'status:up':{const k=up();stSet(p,k);t=p.name+' passa a '+ST_ROLES[k]+'.';break;}
    case 'status:no':case 'listed:keep':moodShift(p,{unrest:8,confidence:-2});t=p.name+' fica desagradado.';break;
    case 'wage:raise':{const b=trBudgetGet(),add=Math.round((p.wage??0)*.15/50)*50;if(trWageTotal()+add>b.wage){t='Não há margem no orçamento salarial (limite '+b.wage.toLocaleString('pt-PT')+' €/mês). '+p.name+' fica à espera.';moodShift(p,{unrest:4});}
      else{const old=p.wage;p.wage+=add;(p.dealLog??=[]).push({day:state.today,text:'Aumento pedido em conversa: '+old.toLocaleString('pt-PT')+' → '+p.wage.toLocaleString('pt-PT')+' €'});moodShift(p,{unrest:-20,confidence:4});t='Salário de '+p.name+' sobe para '+p.wage.toLocaleString('pt-PT')+' €/mês.';}break;}
    case 'wage:no':moodShift(p,{unrest:10});if((m.unrest??0)>=60)m.wantsOut=true;t=p.name+' não gostou.'+(m.wantsOut?' Já pensa em sair.':'');break;
    case 'renew:now':{const before=p.contractEnd;renewContract(p.id,2);t=p.contractEnd!==before?p.name+' renovou até '+(p.contractEnd+1)+'.':'Não foi possível renovar agora.';break;}
    case 'renew:no':p.noRenew=true;moodShift(p,{confidence:-6,unrest:10});t=p.name+' sabe que sai no fim do contrato.';break;
    case 'listed:remove':trSetStatus(p,'none');moodShift(p,{confidence:4,unrest:-8});t=p.name+' sai da lista e fica aliviado.';break;
    case 'rel:sorry':m.rel=Math.min(10,(m.rel??0)+3);moodShift(p,{confidence:2});t='A relação com '+p.name+' melhorou.';break;
    case 'rel:firm':m.rel=Math.max(-10,(m.rel??0)-1);if(disc>=14)moodShift(p,{confidence:1});t=disc>=14?p.name+' aceita o desafio.':p.name+' continua desconfiado.';break;
    case 'broken:comp':{const old=p.wage??0;p.wage=Math.round(old*1.08/50)*50;m.rel=Math.min(10,(m.rel??0)+2);moodShift(p,{unrest:-10});t='Compensaste '+p.name+': salário '+p.wage.toLocaleString('pt-PT')+' €/mês.';break;}
    case 'broken:sorry':m.rel=Math.min(10,(m.rel??0)+1);moodShift(p,{unrest:-3});t=p.name+' aceita as desculpas, mas não esquece.';break;
    case 'rival:reassure':p.promise={type:'start',left:3};moodShift(p,{unrest:-8,confidence:3});p.rivalArrived=undefined;t='Promessa: '+p.name+' é titular nos próximos 3 jogos.';break;
    case 'rival:compete':if(disc>=13){moodShift(p,{form:1});t=p.name+' vai lutar pelo lugar.';}else{moodShift(p,{unrest:6});t=p.name+' ficou inseguro.';}p.rivalArrived=undefined;break;
    default:moodShift(p,{confidence:2});m.rel=Math.min(10,(m.rel??0)+1);t=p.name+' sai mais confiante.';
  }
  p.talkCooldownUntil=state.today+28*DAY;m.talkedDay=state.today;
  return t;
}
function hcModal(){
  const p=state.players[hcOpen?.pid];if(!p)return '';
  const H=HC[hcOpen.key],[lab,c]=ixRelLabel(ixRel(p));
  return '<div class="tk-overlay hc-overlay" role="dialog" aria-modal="true"><div class="tk-box"><header>'+crestBadge(p.team,34)+'<div><small>Conversa no gabinete</small><b>'+playerLink(p)+'</b><span class="ix-rel '+c+'">Relação contigo: '+lab+'</span></div><button class="tk-x" data-hc="close" aria-label="Fechar">×</button></header>'+
    '<p class="tk-q">«'+esc(H.q)+'»</p>'+
    (hcOpen.result?'<p class="tk-res">'+esc(hcOpen.result)+'</p><div class="tk-actions"><button class="primary" data-hc="close">Fechar</button></div>':
      '<div class="tk-opts">'+H.a.map(([k,txt,fx])=>'<button data-hc-ans="'+k+'">«'+esc(txt)+'»<small>'+esc(fx)+'</small></button>').join('')+'</div>')+'</div></div>';
}
ixTalkStart=function(p){
  if(p.talkCooldownUntil&&state.today<p.talkCooldownUntil)return message('Já falaste com '+p.name+' há pouco tempo. Espera até '+shortDate(p.talkCooldownUntil)+'.');
  hcOpen={pid:p.id,key:hcKey(p)};render();
};
renderView=(prev=>function(){prev();document.body.querySelector('.hc-overlay')?.remove();if(state&&hcOpen&&!state.match){const d=document.createElement('div');d.innerHTML=hcModal();if(d.firstChild)document.body.append(d.firstChild);}})(renderView);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-hc],[data-hc-ans]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(b.dataset.hc==='close'){hcOpen=null;render();return;}
  const p=state.players[hcOpen?.pid];if(!p||hcOpen.result)return;
  hcOpen.result=hcApply(p,hcOpen.key,b.dataset.hcAns);commit();
},true);
// ---------- 3) direção: confiança mensal, escada, orçamento, avaliação ----------
function bdLadder(){return state.bdLadder??={stage:0};}
function bdMonthly(day){
  const d=new Date(day),key=d.getUTCFullYear()*12+d.getUTCMonth();
  if(state.bdMonth===key)return;state.bdMonth=key;
  const played=nwOfficial();if(!played.length)return;
  const c=boardSatisfaction(),L=bdLadder();
  const word=c>=80?'A direção está muito satisfeita com o teu trabalho.':c>=60?'A direção está satisfeita.':c>=40?'A direção espera melhores resultados.':'A direção está preocupada com o rumo da equipa.';
  pushNews({kind:'board',mine:true,team:state.team,text:'Confiança da direção: '+c+'/100. '+word});
  if(L.stage===0&&c<35){L.stage=1;L.base=played.length;L.games=4;L.wins=2;
    pushNews({kind:'board',mine:true,team:state.team,text:'Voto de confiança: a direção mantém-te no cargo, mas exige pelo menos 2 vitórias nos próximos 4 jogos oficiais.'});}
  // janeiro: revisão do orçamento
  if(d.getUTCMonth()===0){const b=trBudgetGet();if(!b.revised){b.revised=true;
    if(trBal(state.team)<0){b.transfer=Math.max(0,b.spent-b.earned);pushNews({kind:'board',mine:true,team:state.team,text:'As contas estão no vermelho: a direção cortou a verba de transferências para o resto da época.'});}
    else{let rank=99;try{const lg=trLeague(state.team);rank=table(lg).findIndex(r=>r.id===state.team)+1;}catch{}
      if(rank>0&&rank<=2&&c>=65){const add=trRound(trBal(state.team)*.1);postFinance(state,owningClub(state.team),'boardBudget',add,'Injeção de capital da direção');b.transfer+=add;pushNews({kind:'board',mine:true,team:state.team,text:'Bons resultados: a direção injetou '+cash(add)+' no clube e reforçou a verba de transferências.'});}}}}
}
function bdCheck(){
  const L=bdLadder();if(!L.stage||L.stage>=3)return;
  const since=nwOfficial().slice(L.base??0),w=since.filter(nwWon).length;
  if(w>=L.wins){L.stage=0;const s=ixState();s.boardMod=(s.boardMod??0)+8;pushNews({kind:'board',mine:true,team:state.team,text:'Objetivo cumprido: a direção volta a confiar em ti.'});return;}
  if(since.length>=L.games){
    if(L.stage===1){L.stage=2;L.base=nwOfficial().length;L.games=3;L.wins=2;pushNews({kind:'board',mine:true,team:state.team,text:'Último aviso da direção: se não venceres 2 dos próximos 3 jogos oficiais, serás despedido.'});}
    else if(L.stage===2){L.stage=3;bdSack();}
  }
}
function bdSack(){
  const mine=trRep(state.team);
  const base=clubs.filter(c=>c.country===0&&!parentOf.has(c.id)&&c.id!==state.team);
  let near=base.filter(c=>clubBase(c)<mine-2&&clubBase(c)>=mine-14);if(near.length<3)near=base.filter(c=>clubBase(c)<mine-2).sort((a,b)=>clubBase(b)-clubBase(a)).slice(0,8);
  const pool=near.sort(()=>Math.random()-.5).slice(0,3).map(c=>c.id);
  state.sackOffers=pool;
  pushNews({kind:'board',mine:true,team:state.team,text:'Foste despedido do '+club(state.team)+'. A direção não aceitou os maus resultados.'});
}
function bdSackModal(){
  if(!state?.sackOffers)return '';
  return '<div class="tk-overlay bd-overlay" role="dialog" aria-modal="true"><div class="tk-box"><header>'+crestBadge(state.team,34)+'<div><small>Fim do ciclo</small><b>Foste despedido do '+esc(club(state.team))+'</b></div></header>'+
    '<p class="tk-q">A direção cumpriu o último aviso. Recebeste propostas de outros clubes:</p><div class="tk-opts">'+
    state.sackOffers.map(id=>'<button data-sack="'+id+'">'+crestBadge(id,22)+' '+esc(club(id))+'<small>'+esc(leagues[clubs[id].group]??'')+' · '+clubStars(id)+'</small></button>').join('')+'</div></div></div>';
}
renderView=(prev=>function(){prev();document.body.querySelector('.bd-overlay')?.remove();if(state?.sackOffers&&!state.match){const d=document.createElement('div');d.innerHTML=bdSackModal();if(d.firstChild)document.body.append(d.firstChild);}})(renderView);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-sack]');if(!b||!state?.sackOffers)return;
  e.preventDefault();e.stopImmediatePropagation();
  const team=Number(b.dataset.sack),old=state.team;state.sackOffers=null;state.bdLadder={stage:0};
  try{const co=userCoach();recordAppointment(team);if(co)co.team=team;}catch(err){console.error(err);}
  pushNews({kind:'board',mine:true,team,text:'Apresentação oficial: és o novo treinador do '+club(team)+'.'});
  tab=tabs[0];playerPageId=null;commit('Novo clube: '+club(team)+'.');
},true);
// fim de época: nota da direção e novo presidente
advanceSeason=(prev=>function(...a){
  try{
    const c=boardSatisfaction(),g=c>=80?'A':c>=65?'B':c>=50?'C':c>=35?'D':'E';
    state.lastGrade=g;
    pushNews({kind:'board',mine:true,team:state.team,text:'Avaliação final da direção: nota '+g+' ('+c+'/100). '+({A:'Época excelente: mais verba para a próxima.',B:'Boa época.',C:'Época dentro do esperado.',D:'Época abaixo do esperado: menos margem para gastar.',E:'Época muito fraca: começas a próxima sob pressão.'})[g]});
    state.retiringMine=ixSquad().filter(p=>mood(p).retireAtEnd).map(p=>p.id);
  }catch(e){console.error(e);}
  const r=prev(...a);
  try{
    if(state.lastGrade==='E'){const L=bdLadder();L.stage=1;L.base=nwOfficial().length;L.games=4;L.wins=2;}
    for(const id of state.retiringMine??[]){const p=state.players[id];if(p?.retired)pushNews({kind:'retire',mine:true,team:state.team,pid:p.id,clubAct:true,actions:['hirecoach','declinecoach'],text:p.name+' terminou a carreira. Gostava de ficar no clube como treinador da formação.'});}
    state.retiringMine=[];
    if(trBal(state.team)<0&&Math.random()<.5){const debt=-trBal(state.team);postFinance(state,owningClub(state.team),'boardBudget',debt,'Novo presidente paga as dívidas');const s=ixState();s.boardMod=0;state.bdLadder={stage:0};
      pushNews({kind:'board',mine:true,team:state.team,text:'Há um novo presidente no clube: pagou as dívidas ('+cash(debt)+') e quer começar de novo.'});}
  }catch(e){console.error(e);}
  return r;
})(advanceSeason);
trBudgetGet=(prev=>function(){
  const had=state.trBudget?.year===state.year,b=prev();
  if(!had&&state.lastGrade){const adj={A:10,B:5,C:0,D:-5,E:-10}[state.lastGrade]??0;b.pct=Math.max(15,Math.min(80,b.pct+adj));}
  return b;
})(trBudgetGet);
// ---------- 4) jogadores com causa ----------
function plWeekly(day){
  if(!nwMonday(day))return;
  const sq=ixSquad().filter(p=>isTransferable(p));
  // queixa pública
  for(const p of sq){const st=stOf(p),h=hapOf(p);
    if(((st==='chave'||st==='titular')&&(p.benchStreak??0)>=3||h.tone==='r'&&(mood(p).unrest??0)>=40)&&!(p.critDay&&day-p.critDay<45*DAY)&&Math.random()<.3){
      p.critDay=day;pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,actions:['reprimand','promisemin','ignorecrit'],text:p.name+' criticou-te nos jornais: diz que não percebe as tuas escolhas e que merece jogar.'});break;}}
  // faltas ao treino
  for(const p of sq){const disc=attrOf(p,'Disciplina',10);if(disc>8)continue;
    if(Math.random()<(.06+((mood(p).unrest??0)>=40?.06:0)+(p.awolLet??0)*.03)){pushNews({kind:'form',mine:true,team:state.team,pid:p.id,actions:['awolfine','awollet'],text:p.name+' faltou ao treino sem avisar.'});break;}}
  // pedido de aumento com causa
  for(const p of sq){if(p.raiseDay&&day-p.raiseDay<60*DAY)continue;
    if(hapOf(p).reasons.some(r=>/Quer ganhar/.test(r[1]))&&Math.random()<.25){p.raiseDay=day;pushNews({kind:'contract',mine:true,team:state.team,pid:p.id,actions:['raise','refuseraise'],text:p.name+' pede um aumento: ganha bem menos do que colegas do mesmo nível ('+(p.wage??0).toLocaleString('pt-PT')+' €/mês).'});break;}}
}
function plBans(){
  for(const p of ixSquad()){
    const tot=Object.values(p.competitionBans??{}).reduce((a,b)=>a+b,0),seen=p.banSeen??0;
    if(tot>seen){const label=Object.entries(p.competitionBans).find(([,v])=>v>0)?.[0];pushNews({kind:'injury',mine:true,team:state.team,pid:p.id,banLabel:label,actions:['appeal','acceptban'],text:p.name+' foi castigado: '+tot+(tot===1?' jogo':' jogos')+' de suspensão ('+label+').'});}
    p.banSeen=tot;
  }
}
newsAnswer=(prev=>function(id,key){
  const n=(state.dailyNews??[]).find(x=>x.id===id),p=state.players[n?.pid];
  if(!n||n.answered||!n.actions?.includes(key)||!NWS[key])return prev(id,key);
  const myClub=owningClub(state.team);let out='';
  const fineOf=x=>Math.max(250,Math.round((x.wage??1000)/4/50)*50);
  switch(key){
    case 'reprimand':{const f=fineOf(p);postFinance(state,myClub,'fines',f,'Multa · '+p.name);moodShift(p,{confidence:-5,unrest:6});ixState().boardMod=(ixState().boardMod??0)+1;
      if(Math.random()<.3){moodShift(p,{unrest:-10});out=p.name+' foi multado em '+cash(f)+' e pediu desculpa publicamente.';}else out=p.name+' foi multado em '+cash(f)+'. O balneário percebeu a mensagem.';break;}
    case 'promisemin':p.promise={type:'play',left:3};moodShift(p,{unrest:-15,confidence:2});out='Prometeste minutos a '+p.name+' nos próximos 3 jogos.';break;
    case 'ignorecrit':moodShift(p,{unrest:10});changeFanMood(-1);ixTeamConf(-1);out='O assunto continuou nos jornais. O balneário reparou que deixaste passar.';break;
    case 'awolfine':{const f=fineOf(p);postFinance(state,myClub,'fines',f,'Multa por falta ao treino · '+p.name);moodShift(p,{unrest:4,confidence:-2});ixState().boardMod=(ixState().boardMod??0)+1;p.awolLet=0;out=p.name+' foi multado em '+cash(f)+'.';break;}
    case 'awollet':ixTeamConf(-1);p.awolLet=(p.awolLet??0)+1;out='Deixaste passar. O balneário nota que não há castigo.';break;
    case 'appeal':{postFinance(state,myClub,'fines',-1500,'Recurso de castigo · '+p.name);const L=n.banLabel;
      if(Math.random()<.35&&p.competitionBans?.[L]){p.competitionBans[L]=Math.max(0,p.competitionBans[L]-1);p.banSeen=Object.values(p.competitionBans).reduce((a,b)=>a+b,0);out='Recurso aceite: o castigo de '+p.name+' foi reduzido em 1 jogo.';}else out='Recurso recusado. O castigo mantém-se.';break;}
    case 'acceptban':out='Castigo aceite.';break;
    case 'raise':{const b=trBudgetGet(),add=Math.round((p.wage??0)*.15/50)*50;if(trWageTotal()+add>b.wage){moodShift(p,{unrest:5});out='Sem margem no orçamento salarial. '+p.name+' fica à espera.';}
      else{const old=p.wage;p.wage+=add;(p.dealLog??=[]).push({day:state.today,text:'Aumento: '+old.toLocaleString('pt-PT')+' → '+p.wage.toLocaleString('pt-PT')+' €'});moodShift(p,{unrest:-20,confidence:4});out='Salário de '+p.name+' sobe para '+p.wage.toLocaleString('pt-PT')+' €/mês.';}break;}
    case 'refuseraise':moodShift(p,{unrest:10});if((mood(p).unrest??0)>=60)mood(p).wantsOut=true;out=p.name+' não gostou da recusa.';break;
    case 'hirecoach':youthFacilityRaise(state.team,3);postFinance(state,myClub,'playerDeal',-5000,'Contrato de treinador da formação · '+(p?.name??''));out=(p?.name??'O antigo jogador')+' é o novo treinador da formação. As instalações de formação melhoram.';break;
    case 'declinecoach':out='Agradeceste e despediste-te de '+(p?.name??'ele')+'.';break;
    case 'promote':if(p){p.team=state.team;try{assignShirt(p);}catch{}stSet(p,'rotacao');moodShift(p,{confidence:8});out=p.name+' sobe à equipa principal como opção de rotação.';}break;
    case 'keepb':moodShift(p,{confidence:-2});out=p.name+' continua na equipa B.';break;
    case 'acceptfr':{const f=n.fr;if(f&&!(state.friendlies??[]).some(x=>x.day===f.day&&(x.home===state.team||x.away===state.team))){(state.friendlies??=[]).push({day:f.day,home:f.home,away:state.team,played:false,mine:true});postFinance(state,myClub,'matchBonus',f.fee,'Cachê do particular · '+club(f.home));out='Particular marcado para '+shortDate(f.day)+' no pavilhão do '+club(f.home)+'. Recebeste '+cash(f.fee)+'.';}else out='Já tens jogo nesse dia.';break;}
    case 'declinefr':out='Convite recusado.';break;
    case 'repair':{const c=n.cost??5000;postFinance(state,myClub,'works',-c,'Reparação no pavilhão');state.breakRisk=null;out='Reparado por '+cash(c)+'.';break;}
    case 'ignorebreak':state.breakRisk={day:state.today};out='Fica para depois. Há risco de problemas no próximo jogo em casa.';break;
  }
  n.answered=out;commit();
})(newsAnswer);
// ---------- 5) equipa técnica: relatório mensal ----------
function stMonthly(day){
  const d=new Date(day);if(d.getUTCDate()!==1)return;
  const sq=ixSquad(),snap=state.ratingSnap??{};
  const ch=sq.map(p=>[p,p.rating-(snap[p.id]??p.rating)]).sort((a,b)=>b[1]-a[1]);
  const last=new Set(state.lastReport??[]);
  const up=ch.filter(x=>x[1]>=1&&!last.has(x[0].id)).slice(0,2),down=sq.filter(p=>(mood(p).form??0)<=-2&&!last.has(p.id)).slice(0,1);
  state.lastReport=[...up.map(x=>x[0].id),...down.map(p=>p.id)];
  if(up.length||down.length)pushNews({kind:'club',mine:true,team:state.team,text:'Relatório do treinador adjunto: '+(up.length?up.map(([p])=>p.name).join(' e ')+(up.length>1?' estão':' está')+' a evoluir muito nos treinos.':'')+(down.length?' '+down[0].name+' não está a render.':'')});
  state.ratingSnap=Object.fromEntries(sq.map(p=>[p.id,p.rating]));
  // jovens prontos para a equipa A
  const res=reserveTeams(state.team).slice(1),avg=sq.reduce((a,p)=>a+p.rating,0)/Math.max(1,sq.length);
  for(const t of res){const y=squad(t).filter(p=>!p.retired&&(p.age??30)<=20&&p.rating>=avg-6&&!(p.readyDay&&day-p.readyDay<120*DAY)).sort((a,b)=>b.rating-a.rating)[0];
    if(y&&squad().length<22){y.readyDay=day;pushNews({kind:'club',mine:true,team:state.team,pid:y.id,clubAct:true,actions:['promote','keepb'],text:'O treinador da '+club(t)+' diz que '+y.name+' ('+y.age+' anos) está pronto para a equipa principal.'});break;}}
}
// ---------- 6) adeptos e imprensa ----------
function idolOf(){
  if(state.idol?.year===state.year&&state.players[state.idol.pid]?.team===state.team)return state.idol.pid;
  const sq=ixSquad().sort((a,b)=>(b.rating+((b.age??25)>=28?5:0))-(a.rating+((a.age??25)>=28?5:0)));
  state.idol={year:state.year,pid:sq[0]?.id??null};return state.idol.pid;
}
mkTagFor=(prev=>function(p,listMap){let t=prev(p,listMap);if(p&&p.team===state.team&&p.id===idolOf())t+='<span class="mk-st mk-tag mk-idol">♥ Ídolo</span>';return t;})(mkTagFor);
completeTransfer=(prev=>function(p,buyer,fee,years){
  const idol=p.team===state.team&&owningClub(buyer)!==owningClub(state.team)&&p.id===state.idol?.pid;
  prev(p,buyer,fee,years);
  if(idol){changeFanMood(-10);const s=ixState();s.boardMod=(s.boardMod??0)-3;state.idol=null;pushNews({kind:'fans',mine:true,team:state.team,text:'Os adeptos estão furiosos com a venda do ídolo '+p.name+'.'});}
})(completeTransfer);
function fnPoll(day){
  if(state.poll||!nwMonday(day))return;
  const p=ixSquad().filter(q=>(q.benchStreak??0)>=3).sort((a,b)=>b.rating-a.rating)[0];
  if(!p||(p.pollDay&&day-p.pollDay<60*DAY)||Math.random()>.5)return;
  p.pollDay=day;const pct=55+Math.floor(Math.random()*30);
  state.poll={pid:p.id,left:2};
  pushNews({kind:'fans',mine:true,team:state.team,pid:p.id,text:'Sondagem de um jornal: '+pct+'% dos adeptos querem '+p.name+' no cinco inicial.'});
}
updateSquadConfidence=(prev=>function(live,result){
  prev(live,result);
  try{
    if(live?.friendly)return;
    const P=state.poll;
    if(P){const p=state.players[P.pid],started=(live.openingFive??[]).includes(P.pid);
      if(!p||p.team!==state.team)state.poll=null;
      else if(started){changeFanMood(3);state.poll=null;pushNews({kind:'fans',mine:true,team:state.team,text:'Os adeptos aplaudiram a titularidade de '+p.name+'.'});}
      else if(--P.left<=0){changeFanMood(-5);state.poll=null;pushNews({kind:'fans',mine:true,team:state.team,text:'Os adeptos não gostaram: ignoraste a sondagem sobre '+p.name+'.'});}}
    const pl=nwOfficial().slice(-4),mark=nwOfficial().length;
    if(state.streakMark!==mark){
      if(pl.length>=3&&pl.slice(-3).every(nwLost)){state.streakMark=mark;changeFanMood(-6);const s=ixState();s.boardMod=(s.boardMod??0)-3;state.gateMod={mult:.85,games:1};
        pushNews({kind:'fans',mine:true,team:state.team,text:'Protesto dos adeptos depois de três derrotas seguidas. Espera-se menos público no próximo jogo em casa.'});}
      else if(pl.length>=4&&pl.every(nwWon)){state.streakMark=mark;changeFanMood(5);state.gateMod={mult:1.1,games:1};
        pushNews({kind:'fans',mine:true,team:state.team,text:'Festa nas bancadas: quatro vitórias seguidas. Espera-se casa cheia no próximo jogo.'});}
    }
  }catch(e){console.error(e);}
  try{bdCheck();}catch(e){console.error(e);}
})(updateSquadConfidence);
gameEconomics=(prev=>function(game,actual=false){
  const e=prev(game,actual);
  if(game.home!==state.team||game.neutral||game.friendly)return e;
  let att=e.attendance;
  if(state.gateMod?.games>0){att=Math.min(e.capacity,Math.round(att*state.gateMod.mult));if(actual)state.gateMod.games--;}
  if(actual&&state.breakRisk){state.breakRisk=null;if(Math.random()<.4){postFinance(state,owningClub(state.team),'fines',-2500,'Multa: avaria no pavilhão');changeFanMood(-2);pushNews({kind:'club',mine:true,team:state.team,text:'A avaria no pavilhão atrasou o jogo: multa de 2 500 € e adeptos descontentes.'});}}
  if(att===e.attendance)return e;
  const gate=att*e.price;return {...e,attendance:att,shares:[gate,0]};
})(gameEconomics);
function oddsNews(){
  if(state.oddsYear===state.year)return;state.oddsYear=state.year;
  try{const lg=trLeague(state.team);const teams=[...state.groups[lg]].sort((a,b)=>squadStrength(b)-squadStrength(a));
    const odd=i=>[2,3,5,8,12,20,33,50,66,100][Math.min(9,i)];
    const me=teams.indexOf(state.team);
    pushNews({kind:'club',mine:true,team:state.team,text:'Casas de apostas para o título ('+leagues[lg]+'): '+teams.slice(0,3).map((t,i)=>club(t)+' '+odd(i)+':1').join(' · ')+'. O '+club(state.team)+' paga '+odd(me)+':1.'});}catch{}
}
// ---------- 7) clube: convites para particulares e avarias ----------
function frInvite(day){
  const dl=friendlyDeadline();if(dl==null||day>dl-5*DAY||state.frInviteDay&&day-state.frInviteDay<10*DAY||Math.random()>.08)return;
  const busy=busyDays(state.team);
  const pool=clubs.filter(c=>!parentOf.has(c.id)&&c.country===clubs[state.team].country&&!friendlyBlocked(c.id,state.team));
  if(!pool.length)return;
  const c=pool[Math.floor(Math.random()*pool.length)];
  let d=day+(4+Math.floor(Math.random()*8))*DAY;while(busy.has(d)||busyDays(c.id).has(d))d+=DAY;
  if(d>=dl)return;
  state.frInviteDay=day;const fee=Math.round((1500+Math.random()*5000)/250)*250;
  pushNews({kind:'friendly',mine:true,team:c.id,clubAct:true,fr:{home:c.id,day:d,fee},actions:['acceptfr','declinefr'],text:'O '+club(c.id)+' convida-te para um jogo particular a '+shortDate(d)+' no pavilhão deles. Pagam '+cash(fee)+' de cachê.'});
}
function breakDay(day){
  if(!nwMonday(day)||state.breakRisk||Math.random()>.02)return;
  const cost=Math.round((3000+Math.random()*5000)/250)*250;
  pushNews({kind:'club',mine:true,team:state.team,clubAct:true,cost,actions:['repair','ignorebreak'],text:'Avaria no pavilhão: parte da iluminação deixou de funcionar. Reparar custa '+cash(cost)+'.'});
}
moodDay=(prev=>function(day){prev(day);try{if(!state.coachProfileDone)return;bdMonthly(day);plWeekly(day);plBans();stMonthly(day);fnPoll(day);frInvite(day);breakDay(day);if(new Date(day).getUTCMonth()===8)oddsNews();}catch(e){console.error(e);}})(moodDay);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.97 ===== */
.mk-idol{color:#ff8fb0}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
