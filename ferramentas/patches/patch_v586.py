"""V5.86 · Jogadores sem clube contratados a qualquer altura (pergunta do utilizador sobre a equipa B do HC Turquel; «entao sim»).

Com o mercado fechado o jogo não deixava contratar ninguém, nem jogadores sem clube. Como a equipa A tem de ficar com
2 GR e 8 jogadores de campo, o utilizador não conseguia reforçar a A para mandar mais jogadores para a equipa B.
Agora os jogadores sem clube (`freeAgent`) podem ser contratados fora das janelas (perfil, Mercado › Procurar
jogadores e `trStart`); compras a clubes e empréstimos continuam só nas janelas (1/8–15/10 e 2/1–15/1).
O cabeçalho do Mercado fechado diz que os jogadores sem clube podem ser contratados. Só o teu clube; a IA não muda.
Não precisa de carreira nova.
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

# perfil do jogador: botão «Contratar»
once("const canBuy=windowOpen()&&squad().length<22",
     "const canBuy=(windowOpen()||p.team===freeAgent)&&squad().length<22", "perfil")
# Mercado › Procurar jogadores: botão «Contratar»
once("const can=(windowOpen()||(st.k==='fim'&&trPreSeason()))&&squad().length<22",
     "const can=(windowOpen()||p.team===freeAgent||(st.k==='fim'&&trPreSeason()))&&squad().length<22", "mercado")
# abrir a negociação
once("if(!windowOpen()&&!pre)return message('O mercado está fechado.');",
     "if(!windowOpen()&&!pre&&p.team!==freeAgent)return message('O mercado está fechado: só podes contratar jogadores sem clube.');", "trStart")
# cabeçalho do Mercado
once("+(trPreSeason()?' · pré-contratos possíveis':''))+'</p></div></div>'+",
     "+(trPreSeason()?' · pré-contratos possíveis':'')+' · jogadores sem clube podem ser contratados')+'</p></div></div>'+", "cabecalho")

JS = r"""
// ===== V5.86 · Jovens da equipa B (até 22 anos) contam para a equipa A e podem ser chamados aos jogos dela =====
// regra real (FPP, Comunicado 13/2020): só o jogador da B com mais de 22 anos a 31/12 não pode jogar na equipa principal
const B86={max:22,k:'',GR:2,SK:8};
function b86Age(p){const y=Number(String(p?.birth??'').slice(0,4));return y>1900?state.year-y:(p?.age??99);}
function b86Young(p){return !!p&&!p.retired&&b86Age(p)<=B86.max;}
function b86Kids(main){return reserveTeams(main).filter(t=>t!==main);}
// jovens das equipas B de um clube principal que podem ser chamados (sem empréstimo)
function b86Pool(main){
  const kids=new Set(b86Kids(main));if(!kids.size)return [];
  return state.players.filter(p=>kids.has(p.team)&&b86Young(p)&&!activeLoan(p)&&isTransferable(p));
}
// mínimo da equipa A ao mandar alguém para a B: conta a A sem ele + os jovens das equipas B (ele também, se for jovem)
function b86CanSend(p,dest){
  const main=owningClub(p.team);if(p.team!==main||dest===main||owningClub(dest)!==main)return false;
  const gk=p.role==='GR',day=healthDay();
  const pool=[...squad(main).filter(q=>q.id!==p.id&&!q.retired),...b86Pool(main).filter(q=>q.id!==p.id),...(b86Young(p)?[p]:[])];
  const same=pool.filter(q=>(q.role==='GR')===gk);
  const fit=same.filter(q=>q.id!==p.id&&!playerUnavailable(q,day)).length+(b86Young(p)&&!playerUnavailable(p,day)?1:0);
  return same.length>=(gk?B86.GR:B86.SK)&&fit>=(gk?1:4);
}
internalSquadMoveAllowed=(prev=>function(p,destination){
  if(prev(p,destination))return true;
  try{
    if(!p||!clubs[p.team]||!clubs[destination]||p.team===destination||state.match||state.matchSummary||!isTransferable(p)||activeLoan(p))return false;
    const owner=owningClub(state.team);
    if(owningClub(p.team)!==owner||owningClub(destination)!==owner||p.team!==owner)return false;
    return b86CanSend(p,destination);
  }catch(e){console.error(e);return false;}
})(internalSquadMoveAllowed);
internalSquadMove=(prev=>function(id,destination){
  const p=state.players[id],was=p?.team;
  const r=prev(id,destination);
  if(p&&p.team!==was&&p.b86)delete p.b86;
  return r;
})(internalSquadMove);
// chamar / devolver (temporário: volta à B depois do jogo da A)
function b86NextDay(){try{const f=nextFixtureInfo().next;const d=f?fixtureDay(f):null;return Number.isFinite(d)?d:state.today;}catch{return state.today;}}
function b86Call(p,auto){
  if(!p||p.b86)return false;
  const from=p.team;p.b86={from,d:Math.max(state.today,b86NextDay()),auto:auto?1:0};p.team=owningClub(from);
  return true;
}
function b86Back(p){
  if(!p?.b86)return;
  const from=p.b86.from,main=p.team;delete p.b86;
  if(!clubs[from])return;
  const roles=state.leadership?.[main];if(roles)for(const k of Object.keys(roles))if(roles[k]===p.id)delete roles[k];
  if(state.instructions?.[main])delete state.instructions[main][p.id];
  if(main===state.team){state.lineup=state.lineup.filter(x=>x!==p.id);state.bench=state.bench.filter(x=>x!==p.id);}
  p.team=from;
}
function b86Called(main){return state.players.filter(p=>p.b86&&p.team===main);}
// depois do dia do jogo da A, os chamados voltam à B
// (o mesmo botão começa o teu jogo e avança o dia: só voltam quando já não há jogo teu hoje)
function b86MatchToday(){try{const f=managedFixtures()[0];return !!f&&fixtureDay(f)===state.today;}catch{return false;}}
dayAction=(prev=>function(...a){
  try{if(state&&!state.match&&!state.matchSummary&&state.players.some(p=>p.b86)){
    const today=b86MatchToday();
    for(const p of state.players)if(p.b86&&(p.b86.d<state.today||p.b86.d===state.today&&!today))b86Back(p);
  }}catch(e){console.error(e);}
  return prev.apply(this,a);
})(dayAction);
// no dia do teu jogo: se faltar gente na A, o jogo chama os melhores jovens da B
function b86Short(main,day,label){
  const ok=squad(main).filter(p=>!p.retired&&!playerUnavailable(p,day)&&!(label&&bannedFor(p,label)));
  return {gk:Math.max(0,B86.GR-ok.filter(p=>p.role==='GR').length),sk:Math.max(0,B86.SK-ok.filter(p=>p.role!=='GR').length)};
}
function b86Fill(main,day,label){
  const need=b86Short(main,day,label);if(!need.gk&&!need.sk)return [];
  const pool=b86Pool(main).filter(p=>!p.b86&&!playerUnavailable(p,day)&&!(label&&bannedFor(p,label))).sort((a,b)=>b.rating-a.rating);
  const got=[...pool.filter(p=>p.role==='GR').slice(0,need.gk),...pool.filter(p=>p.role!=='GR').slice(0,need.sk)];
  return got;
}
function b86AutoUser(){
  if(!state||state.match||state.matchSummary||typeof unemp==='function'&&unemp())return;
  const main=state.team,key=state.today+'|'+main;if(B86.k===key)return;
  if(owningClub(main)!==main||!b86Kids(main).length){B86.k=key;return;}
  const f=managedFixtures()[0];if(!f){B86.k=key;return;}
  const day=fixtureDay(f);B86.k=key;if(day!==state.today)return;
  const got=b86Fill(main,day,f.label);if(!got.length)return;
  for(const p of got)b86Call(p,true);
  const names=got.map(p=>p.name),list=names.length===1?names[0]:names.slice(0,-1).join(', ')+' e '+names[names.length-1],one=names.length===1;
  try{pushNews({kind:'club',mine:true,team:main,subj:(one?names[0]+' chamado':'Jovens chamados')+' da equipa B para o jogo de hoje',
    text:'A equipa A não tinha jogadores suficientes para a convocatória de hoje. '+list+(one?' sobe':' sobem')+' da equipa B para este jogo e '+(one?'volta':'voltam')+' à B depois.'});}catch(e){console.error(e);}
}
render=(prev=>function(...a){try{b86AutoUser();}catch(e){console.error(e);}return prev.apply(this,a);})(render);
// outros clubes: se a A ficar curta num jogo, chamam jovens da sua B só para esse jogo
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  const moved=[];
  try{
    let day=null;
    for(const t of [home,away]){
      if(t===state.team||owningClub(t)!==t||!b86Kids(t).length)continue;
      day??=fixtureDay({...fixture,label,round});
      for(const p of b86Fill(t,day,label)){moved.push([p,p.team]);p.team=t;}
    }
  }catch(e){console.error(e);}
  try{return prev(home,away,label,round,knockout,fixture);}
  finally{for(const [p,t] of moved)if(!p.retired)p.team=t;}
})(play);
// Tática antes do jogo: jovens da B com «Chamar à A» e chamados com «Devolver à B»
tqTable=(prev=>function(...a){
  const html=prev(...a);
  try{
    if(state.match||!html.includes('</tbody>'))return html;
    const main=state.team;if(owningClub(main)!==main||!b86Kids(main).length)return html;
    const day=healthDay(),called=b86Called(main),pool=b86Pool(main).sort((x,y)=>(x.role==='GR')===(y.role==='GR')?y.rating-x.rating:x.role==='GR'?-1:1);
    if(!called.length&&!pool.length)return html;
    const pos=p=>({GR:'GR',DefesaMedio:'D/M',Avancado:'AV'}[p.role]??roles[p.role]);
    const row=(p,act)=>'<tr class="tq-out b86-row"><td class="tq-pos">'+pos(p)+'</td><td class="tq-fun"><button class="mk-mini" data-b86="'+act+':'+p.id+'">'+(act==='call'?'Chamar à A':'Devolver à B')+'</button></td><td>'+stars(p.rating)+'</td>'+
      '<td class="tq-pl">'+playerLink(p)+' <span class="b86-tag">B</span></td><td colspan="6" class="muted">'+b86Age(p)+' anos · '+(playerUnavailable(p,day)?'indisponível':prepOf(p)+'% prep.')+' · '+esc(club(act==='call'?p.team:p.b86.from))+'</td></tr>';
    const rows='<tr class="tq-sep"><td colspan="10">Jovens da equipa B (até 22 anos) · podem jogar pela equipa A</td></tr>'+called.map(p=>row(p,'back')).join('')+pool.map(p=>row(p,'call')).join('');
    let out=html.replace(/<\/tbody>(?![\s\S]*<\/tbody>)/,rows+'</tbody>');
    for(const p of called)out=out.split('data-player="'+p.id+'">'+esc(p.name)+'</button>').join('data-player="'+p.id+'">'+esc(p.name)+'</button> <span class="b86-tag" title="Chamado da equipa B: volta depois do jogo">B</span>');
    return out;
  }catch(e){console.error(e);return html;}
})(tqTable);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-b86]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  if(!state||state.match||state.matchSummary)return;
  const [act,id]=b.dataset.b86.split(':'),p=state.players[Number(id)];if(!p)return;
  if(act==='call'){
    if(!b86Pool(state.team).includes(p))return message('Este jogador não pode ser chamado à equipa A.');
    b86Call(p,false);commit(p.name+' foi chamado da equipa B. Volta à B depois do próximo jogo da equipa A.');
  }else if(act==='back'&&p.b86){b86Back(p);commit(p.name+' voltou à equipa B.');}
},true);
document.head.insertAdjacentHTML('beforeend','<style>.b86-tag{display:inline-block;background:#2a3440;color:#ffd56e;border-radius:4px;padding:0 5px;font-size:.72rem;font-weight:700;margin-left:4px;vertical-align:middle}.b86-row .tq-fun .mk-mini{white-space:nowrap}</style>');
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

OUT.write_text(html, encoding="utf-8")
print("V5.86 aplicado: jogadores sem clube contratados com o mercado fechado; jovens da equipa B chamados à equipa A")
