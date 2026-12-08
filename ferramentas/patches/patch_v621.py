"""V6.21 · Tu como selecionador (parte 2 da prévia aprovada `versoes/previa_selecionadores.html`, «Aprovo»).
- Carreira nova: depois dos dados do treinador, «Seleção (opcional)» (qualquer das 21) e o modo Clube e seleção /
  Só clube / Só seleção. «Só seleção» = começas sem clube (o treinador do clube fica; convites de clubes pela reputação).
- Convites das federações quando uma seleção fica sem selecionador (fim de ciclo), pela reputação: do teu país
  60/35/15/10+, estrangeiro 80/50/25/20+ por escalão (`NT21_INV`); um de cada vez, 14 dias para responder; o interino
  fica se recusares. Candidatura em Seleção › Federação às seleções com interino (30 dias).
- Menu Seleção (Carreira): Convocatória (12 com 3 GR entre os jogadores da nacionalidade; mudar até ao 1.º jogo da prova;
  sem escolha = adjunto), Tática da seleção (sistema + mentalidade, entrosamento próprio; mexe nos golos dos jogos da
  seleção), Jogos e provas, Federação (contrato, objetivo, confiança, salário pessoal, histórico, convites).
- Avaliação no fim da prova do contrato: objetivo cumprido → renova; perto → renova se a confiança ≥ 50; senão és
  dispensado (o clube não muda). Confiança < 20 no fim de outra prova grande também despede.
- Os jogos da seleção desta versão são simulados com a tua convocatória e tática (resultado e marcadores na caixa);
  ao vivo fica para a versão seguinte."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.21 · Tu como selecionador =====
const NT21_INV=[[60,80],[35,50],[15,25],[10,20]];
const NT21_SYS=[['2-2','Quadrado: dois atrás e dois à frente. Equilibrado, serve qualquer convocatória.'],
  ['1-2-1','Losango: um fixo, dois alas e um pivô. Rende com 4 ou mais defesas/médios e 3 ou mais avançados.'],
  ['3-1','Três atrás e um pivô. Mais seguro a defender se levares 5 ou mais defesas/médios.'],
  ['4-0','Quatro em linha, todos a rodar. Mais golos com 4 ou mais avançados, mas a defesa sofre.']];
const NT21_MENT=['mdef','def','eq','of','mof'];
const NT21_PH={qf:'Quartos de final',sf:'Meias-finais',sf58:'Meias-finais 5.º–8.º',p3:'Jogo do 3.º lugar',p5:'Jogo do 5.º lugar',p7:'Jogo do 7.º lugar',f:'Final'};
let NT21V={on:false,sub:'call',d:null,dc:null},NT21NEW=null;
function nt21S(){
  if(!state)return null;
  const S=state.nt21??={mode:'ambos',conf:60,call:{},sys:'2-2',ment:'eq',fam:{},ref:{},inv:null,rem:{}};
  S.call??={};S.fam??={};S.ref??={};S.rem??={};S.sys??='2-2';S.ment??='eq';S.conf??=60;return S;
}
function nt21C(){return state?.coaches?userCoach()?.nt??null:null;}
function nt21Fed(c){return NT607_FED[c]??('Federação '+nt91De(c));}
function nt21Need(c){const uc=userCoach();return NT21_INV[nt20Tier(c)][uc&&uc.nationality===c?0:1];}
function nt21Can(c){const uc=userCoach(),S=nt21S();if(!uc||uc.nt||!S||S.mode==='clube')return false;return (uc.rep??0)>=nt21Need(c);}
function nt21Word(v){return v>=80?'Muito satisfeita':v>=60?'Satisfeita':v>=40?'Expectante':v>=20?'Preocupada':'Muito desiludida';}
nt20Mine=(prev=>function(c){return prev(c)||c===nt21C();})(nt20Mine);
// provas da seleção (criadas e por criar)
function nt21Comps(c){
  const out=[],N=state.nt92?.e??{};
  for(const E of Object.values(N))if(E.teams.includes(c))out.push({k:E.k,y:E.y,d0:E.d0,E});
  if(nt92On(state))for(const S of [state.year,state.year+1])for(const [k,y] of nt92Plan(S)){
    if(N[k+y]||out.some(x=>x.k===k&&x.y===y))continue;
    let T;try{T=nt92Teams(k,y);}catch{continue;}
    if(T.G.flat().includes(c))out.push({k,y,d0:nt92Start(k,y),E:null});
  }
  return out.sort((a,b)=>a.d0-b.d0);
}
function nt21Next(c){return nt21Comps(c).find(x=>!x.E?.ch)??null;}
// convocatória escolhida por ti (o resto completa-se com a lista do adjunto)
function nt21Ok(p,c,day){return !!p&&!p.retired&&p.nationality===c&&isTransferable(p)&&!injuredOn(p,day);}
function nt21Build(c,day,ids){
  const pack=p=>({id:p.id,name:p.name,role:p.role,rating:Math.round(p.rating)}),one=x=>Number.isInteger(x.id)?pack(x):{...x};
  const ch=(ids??[]).map(i=>state.players[i]).filter(p=>nt21Ok(p,c,day));
  const gk=ch.filter(p=>p.role==='GR').slice(0,3),fp=ch.filter(p=>p.role!=='GR').slice(0,9),used=new Set([...gk,...fp].map(p=>p.id));
  const auto=nt91Pick(c).sel.filter(x=>!(Number.isInteger(x.id)&&used.has(x.id)));
  return [...gk.map(pack),...auto.filter(x=>x.role==='GR').slice(0,Math.max(0,3-gk.length)).map(one),
    ...fp.map(pack),...auto.filter(x=>x.role!=='GR').slice(0,Math.max(0,9-fp.length)).map(one)];
}
nt92Roster=(prev=>function(c,day){
  try{const S=nt21S();if(c===nt21C()&&S?.call?.[c]?.length)return nt21Build(c,day,S.call[c]);}catch(e){console.error(e);}
  return prev(c,day);
})(nt92Roster);
function nt21SetRoster(E,c,ro){
  E.ro[c]=ro;for(const x of ro)if(Number.isInteger(x.id)&&state.players[x.id])state.players[x.id].nt92y=E.y;
  NT92T.key='';NT92A.key='';NT92P.key='';
}
// tática da seleção: sistema (encaixe na convocatória), mentalidade e entrosamento
function nt21Fit(c,ro,sys){
  const fp=(ro??[]).filter(x=>x.role!=='GR'),dm=fp.filter(x=>x.role==='DefesaMedio').length,av=fp.filter(x=>x.role==='Avancado').length;
  if(sys==='1-2-1')return dm>=4&&av>=3?{a:1.02,d:1.02,ok:1}:{a:.99,d:.99,ok:0};
  if(sys==='3-1')return dm>=5?{a:.99,d:1.03,ok:1}:{a:.99,d:.98,ok:0};
  if(sys==='4-0')return av>=4?{a:1.03,d:.98,ok:1}:{a:.98,d:.98,ok:0};
  return {a:1,d:1,ok:1};
}
function nt21Mult(E,c){
  const S=nt21S(),M=MENT487[S.ment]??MENT487.eq,ff=.96+.0008*(S.fam[S.sys]??50),fit=nt21Fit(c,E.ro[c],S.sys);
  return {own:(1+(M.a-1)*2)*ff*fit.a,opp:1/((1+(M.d-1)*2)*ff*fit.d)};
}
nt92Play=(prev=>function(E,f){
  const c=nt21C();
  if(!c||f.A!=null||(f.h!==c&&f.a!==c))return prev(E,f);
  const m=nt21Mult(E,c),home=f.h===c,P=poisson;let i=0,r;
  poisson=x=>{const mine=((i++)%2===0)===home;return P(x*(mine?m.own:m.opp));};
  try{r=prev(E,f);}finally{poisson=P;}
  try{nt21After(E,f,c);}catch(e){console.error(e);}
  return r;
})(nt92Play);
function nt21After(E,f,c){
  if(f.A==null)return;
  const S=nt21S(),k=nt20Res(f,c);
  S.conf=Math.max(0,Math.min(100,S.conf+({w:3,d:0,l:-4})[k]+(f.ph==='f'&&k==='w'?12:0)));
  for(const [s] of NT21_SYS)S.fam[s]=Math.max(30,Math.min(100,(S.fam[s]??50)+(s===S.sys?6:-2)));
  const opp=f.h===c?f.a:f.h,me=f.h===c?f.A:f.B,them=f.h===c?f.B:f.A,cnt={};
  for(const x of f.sc??[])if(x[0]===c)cnt[x[2]]=(cnt[x[2]]??0)+1;
  const ph=f.ph==='g'?(E.G.length>1?'Grupo '+'AB'[f.gi]:'Jornada '+(f.r+1)):NT21_PH[f.ph]??'';
  const res=k==='w'?'Vitória':k==='l'?'Derrota':'Empate',tail=f.pen?' — '+(f.w===c?c:opp)+' ganha nos penáltis':f.et?' após prolongamento':'';
  const sc=Object.entries(cnt);
  pushNews({kind:'nt91',mine:true,team:state.team,subj:res+': '+c+' '+me+'–'+them+' '+opp,
    text:res+' '+nt91De(c)+' no '+nt92Lab(E)+' ('+ph+'): '+c+' '+me+'–'+them+' '+opp+tail+'. '+(sc.length?'Marcadores: '+sc.map(([n,v])=>n+(v>1?' ('+v+')':'')).join(', ')+'. ':'')+
      'Confiança da federação: '+nt21Word(S.conf).toLowerCase()+' ('+Math.round(S.conf)+'/100).'});
}
// entrar no cargo (início da carreira, convite ou candidatura)
function nt21Take(c,how){
  const S=nt21S(),S0=nt20Ensure(),uc=userCoach();if(!S0||!uc)return;
  const e=S0.m[c],old=e?state.coaches[e.id]:null,keep=how!=='start'&&e?.t&&e.t.y>=state.year?e.t:null;
  if(old&&!old.user){old.nt=null;(old.ntOut??=[]).push({c,y:state.year});}
  nt20Appoint(c,uc,state.year+1);if(keep)S0.m[c].t=keep;
  S.conf=60;S.inv=null;NT21V.d=null;
  const T=NT20_T[nt20Tier(c)];
  pushNews({kind:'nt91',mine:true,team:state.team,subj:'Novo selecionador '+nt91De(c),
    text:'A '+nt21Fed(c)+' apresentou-te como selecionador '+nt91De(c)+(old&&!old.user?' no lugar de '+coachName(old):'')+'. Contrato até ao '+nt20TargetLabel(S0.m[c].t)+
      '; objetivo da federação: '+T.goal.toLowerCase()+'; salário da federação: '+cash(T.wage)+' por mês, pago a ti (não entra nas contas do clube). '+
      (unemp()?'Os convites de clubes continuam a chegar pela tua reputação.':'Continuas também no '+club(state.team)+': os jogos da seleção são só nas datas das provas.')});
}
// avaliação da federação no fim das provas grandes
function nt21Judge(E,c,final){
  const S=nt21S(),uc=userCoach(),S0=state.nt20,e=S0?.m?.[c];if(!uc||!e||uc.nt!==c)return;
  const n=E.G.flat().filter(x=>x!==NT92_MHC).length,tier=nt20Tier(c),pl=(E.ord??[]).indexOf(c)+1||n,goal=[2,4,Math.ceil(n/2),n-1][tier],near=[4,6,Math.ceil(n/2)+2,n][tier];
  const lab=nt92Lab(E),fed=nt21Fed(c),gl=NT20_T[tier].goal.toLowerCase();
  if(pl<=goal)S.conf=Math.min(100,S.conf+10);else if(pl>near)S.conf=Math.max(0,S.conf-15);
  const stay=final?(pl<=goal||(pl<=near&&S.conf>=50)):S.conf>=20;
  if(stay){
    if(final){e.t=nt20Target(c,E.y+2);
      pushNews({kind:'nt91',mine:true,team:state.team,subj:'Renovação com a seleção '+nt91De(c),
        text:'A '+fed+' renovou contigo até ao '+nt20TargetLabel(e.t)+(pl===1?' depois de ganhares o '+lab:' depois do '+pl+'.º lugar no '+lab)+(pl<=goal?' (objetivo cumprido: '+gl+').':' (o objetivo era '+gl+', mas a federação confia no teu trabalho).')});}
    return;
  }
  uc.nt=null;(uc.ntOut??=[]).push({c,y:E.y});uc.rep=Math.max(0,(uc.rep??0)-2);S.ref[c]=E.y+2;
  const nw=nt20Pick(c,[uc.id]);nt20Appoint(c,nw,E.y+2);
  pushNews({kind:'nt91',mine:true,team:state.team,subj:'Deixas de ser selecionador '+nt91De(c),
    text:'A '+fed+' dispensou-te do cargo de selecionador depois do '+pl+'.º lugar no '+lab+' (objetivo: '+gl+'). O novo selecionador é '+coachName(nw)+'.'+(unemp()?'':' Continuas no '+club(state.team)+'.')});
}
function nt21Offer(c){
  const S=nt21S(),e=state.nt20?.m?.[c];
  if(!e||(S.inv&&state.today<=S.inv.exp)||!nt21Can(c)||(S.ref[c]??-1)>=state.year)return false;
  const T=NT20_T[nt20Tier(c)];
  S.inv={c,day:state.today,exp:state.today+14*DAY,nid:null};
  pushNews({kind:'nt91',mine:true,team:state.team,nt21inv:c,subj:c+' quer-te como selecionador',
    text:'A '+nt21Fed(c)+' ficou sem selecionador e vê no teu trabalho o perfil certo para o próximo ciclo. '+(unemp()?'':'Podes continuar no '+club(state.team)+': os jogos da seleção são só nas datas das provas. ')+
      'Contrato até ao '+nt20TargetLabel(e.t)+'; objetivo: '+T.goal.toLowerCase()+'; salário da federação: '+cash(T.wage)+' por mês. Responde até '+shortDate(S.inv.exp)+'.'});
  S.inv.nid=state.newsSeq;return true;
}
nt20Eval=(prev=>function(E){
  const S0=nt20Ensure();if(!S0||!NT20_MAIN.includes(E.k))return prev(E);
  const before=Object.fromEntries(Object.entries(S0.m).map(([c,e])=>[c,e.id])),c=nt21C(),e=c?S0.m[c]:null;
  let held=null;const inE=!!(c&&e&&E.teams.includes(c));
  if(inE&&E.y>=e.t.y){held=e.t;e.t={...e.t,y:9999};}
  const r=prev(E);
  try{
    if(inE){if(held)S0.m[c].t=held;nt21Judge(E,c,!!held);}
    // seleções que não entraram na prova do contrato: o contrato passa para o ciclo seguinte
    for(const [cc,e2] of Object.entries(S0.m))if(e2.t&&e2.t.k===E.k&&e2.t.y<=E.y&&!E.teams.includes(cc))e2.t=nt20Target(cc,E.y+1);
    const vac=Object.entries(S0.m).filter(([cc,e2])=>before[cc]!=null&&e2.id!==before[cc]&&!state.coaches[e2.id]?.user&&!state.coaches[before[cc]]?.user).map(([cc])=>cc);
    for(const cc of vac)S0.m[cc].int=state.today+30*DAY;
    vac.sort((a,b)=>nt20Tier(a)-nt20Tier(b));
    for(const cc of vac)if(nt21Offer(cc))break;
  }catch(err){console.error(err);}
  return r;
})(nt20Eval);
// todos os dias: convites que acabam, interinos e lembrete da convocatória
moodDay=(prev=>function(day){
  prev(day);
  try{
    const S=nt21S();if(!S||!state.nt20?.m)return;
    if(S.inv&&day>S.inv.exp){const n=(state.dailyNews??[]).find(x=>x.id===S.inv.nid);if(n)n.nt21res='O convite ficou sem resposta e a federação manteve o selecionador interino.';S.inv=null;}
    for(const e of Object.values(state.nt20.m))if(e.int&&day>e.int)delete e.int;
    const c=nt21C();if(!c||!nt92On(state))return;
    for(const Y of [state.year,state.year+1])for(const [k,y] of nt92Plan(Y)){
      const d0=nt92Start(k,y),key=k+y;
      if(S.rem[key]||state.nt92?.e?.[key]||day<d0-19*DAY||day>=d0-12*DAY)continue;
      let T;try{T=nt92Teams(k,y);}catch{continue;}
      if(!T.G.flat().includes(c))continue;
      S.rem[key]=1;
      pushNews({kind:'nt91',mine:true,team:state.team,nt21go:1,subj:'Convocatória para o '+NT92_C[k].s+' '+y,
        text:'Convocatória '+nt91De(c)+' para o '+NT92_C[k].n+' '+y+': escolhe os 12 jogadores (3 guarda-redes) até '+shortDate(d0-12*DAY)+'. Se não escolheres, o adjunto da seleção faz a lista. Podes mudar até ao primeiro jogo.'});
    }
  }catch(e){console.error(e);}
})(moodDay);
// mensagens: convite e lembrete com botões
function nt21InvCard(n){
  const S=nt21S(),live=S?.inv&&S.inv.nid===n.id&&state.today<=S.inv.exp&&!nt21C();
  if(!live)return '<p class="pb-done">'+esc(n.nt21res??'O convite já não está de pé.')+'</p>';
  return '<div class="pb-foot"><button data-nt21-ref="'+esc(n.nt21inv)+'">Recusar</button><button class="primary" data-nt21-acc="'+esc(n.nt21inv)+'">Aceitar</button></div>';
}
ibCard=(prev=>function(n){
  const h=prev(n);
  try{if(n?.nt21inv)return h+nt21InvCard(n);if(n?.nt21go&&nt21C())return h+'<div class="pb-foot"><button class="primary" data-nt21="call">Escolher convocados ›</button></div>';}catch(e){console.error(e);}
  return h;
})(ibCard);
// carreira nova: seleção e modo
coachFormPage=(prev=>function(){
  let h=prev();
  try{
    const L=nt20List().sort((a,b)=>a.localeCompare(b,'pt'));
    const box='<div class="co-fields nt21-f"><label>Seleção (opcional)<select id="nt21C"><option value="">Nenhuma</option>'+L.map(c=>'<option>'+esc(c)+'</option>').join('')+'</select></label>'+
      '<label>Modo<select id="nt21Mode"><option value="ambos">Clube e seleção</option><option value="clube">Só clube</option><option value="selecao">Só seleção</option></select></label></div>'+
      '<p class="tr-how nt21-how">Podes começar também como selecionador de qualquer seleção. «Clube e seleção»: treinas os dois e as seleções podem convidar-te. «Só clube»: as seleções não te convidam. «Só seleção»: começas sem clube e os convites de clubes chegam pela tua reputação. Depois do início, as seleções só chegam por convite ou candidatura.</p>';
    h=h.replace('<div class="num-actions">',box+'<div class="num-actions">');
  }catch(e){console.error(e);}
  return h;
})(coachFormPage);
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-coach-create]');if(!t||!state||state.coachProfileDone)return;
  const c=$('nt21C')?.value??'',m=$('nt21Mode')?.value??'ambos';NT21NEW=null;
  if(m==='selecao'&&!c){e.preventDefault();e.stopImmediatePropagation();message('Escolhe a seleção para começar só como selecionador.');return;}
  if(m==='clube'&&c){e.preventDefault();e.stopImmediatePropagation();message('Escolheste «Só clube»: deixa a seleção em «Nenhuma» ou muda o modo.');return;}
  NT21NEW={c,m};
},true);
pushNews=(prev=>function(n,...a){
  if(NT21NEW?.m==='selecao'&&n&&/^Apresentação oficial:/.test(n.text??''))return;
  return prev(n,...a);
})(pushNews);
function nt21Start(x){
  const S=nt21S(),uc=userCoach();if(!S||!uc)return;
  S.mode=x.m;
  if(x.m==='selecao'){
    const team=state.team;
    uc.team=null;uc.stint=null;uc.moves=[];uc.history=[];uc.wage=0;uc.freeSince=state.today;uc.leftTeam=null;
    const old=state.coaches.find(o=>!o.user&&o.team==null&&o.leftTeam===team&&o.freeSince===state.today);
    if(old){old.moves=old.moves.filter(mv=>!(mv.year===state.year&&mv.from===team&&mv.reason==='Substituído'));old.team=team;old.leftTeam=null;delete old.freeSince;old.stint={team,year:state.year,base:clubTally(team)};}
    else cvOpen(team,'saida');
    state.unemployed={since:state.today,old:team,offers:[],refused:[],nt21:1};
  }
  if(x.c){nt20Ensure();nt21Take(x.c,'start');}
}
commit=(prev=>function(...a){
  try{if(NT21NEW&&state?.coachProfileDone&&userCoach()){const x=NT21NEW;NT21NEW=null;nt21Start(x);}}catch(e){console.error(e);}
  return prev.apply(this,a);
})(commit);
// menu lateral › Carreira › Seleção
sideNav=(prev=>function(){
  let h=prev();
  try{
    if(!state?.coachProfileDone)return h;
    const c=nt21C(),S=nt21S(),inv=!c&&S?.inv&&state.today<=S.inv.exp;
    if(NT21V.on)h=h.replace(/ aria-current="page"/g,'');
    const b='<button data-nt21="open"'+(NT21V.on?' aria-current="page"':'')+'>'+(c?'Seleção · '+esc(c):'Seleção')+(inv?'<span class="side-badge" aria-label="1 convite">1</span>':'')+'</button>';
    h=h.replace(/(>Treinador(?:<span[^>]*>[^<]*<\/span>)?<\/button>)/,'$1'+b);
  }catch(e){console.error(e);}
  return h;
})(sideNav);
// ---- páginas ----
function nt21Hero(c){
  const uc=userCoach(),e=state.nt20?.m?.[c];
  return '<section class="fx-hero nt21-hero"><div class="fx-hero-id"><span class="nt21-flag">'+flagIcon(c)+'</span><div><span class="fx-kicker">Seleção · '+esc(nt21Fed(c))+'</span><h2>'+esc(c)+'</h2>'+
    '<p class="ck-sub">Selecionador: '+coachLink(uc)+' · contrato até ao '+esc(nt20TargetLabel(e?.t))+' · objetivo: '+esc(NT20_T[nt20Tier(c)].goal.toLowerCase())+(unemp()?'':' · também treinas o '+esc(club(state.team)))+'</p></div></div></section>';
}
function nt21CallState(c){
  const x=nt21Next(c),E=x?.E;
  if(E&&!E.ch){const started=E.fx.some(f=>f.A!=null);return {x,E,edit:!started,started,list:(E.ro[c]??[]).map(r=>r.id).filter(Number.isInteger)};}
  return {x,E:null,edit:true,started:false,list:nt21S().call[c]??null};
}
function nt21Call(c){
  const S=nt21S(),st=nt21CallState(c),day=healthDay();
  if(NT21V.dc!==c)NT21V.d=null;
  const base=st.list??nt91Pick(c).sel.map(x=>x.id).filter(Number.isInteger);
  const D=NT21V.d??=new Set(base);NT21V.dc=c;
  const pool=nt91Pool(c).real.slice(0,60);
  for(const id of D)if(!pool.some(p=>p.id===id)&&state.players[id])pool.push(state.players[id]);
  pool.sort((a,b)=>(a.role==='GR'?0:1)-(b.role==='GR'?0:1)||b.rating-a.rating);
  const chosen=[...D].map(i=>state.players[i]).filter(Boolean),ng=chosen.filter(p=>p.role==='GR').length,nf=chosen.length-ng;
  const x=st.x,lab=x?NT92_C[x.k].n+' '+x.y:null;
  const when=!x?'Não há provas marcadas para esta seleção.':st.started?'A prova já começou: a lista fica até ao fim.':st.E?'Lista entregue; podes mudá-la até ao primeiro jogo ('+shortDate(Math.min(...st.E.fx.map(f=>f.d)))+').':'Entrega até '+shortDate(x.d0-12*DAY)+'. '+(S.call[c]?.length?'Já tens uma lista guardada.':'Ainda não escolheste: se não escolheres, o adjunto faz a lista.');
  const rows=pool.map(p=>{const on=D.has(p.id);return '<tr'+(on?' class="nt21-on"':'')+'><td><button class="nt21-ck'+(on?' on':'')+'" data-nt21-p="'+p.id+'" aria-pressed="'+on+'"'+(st.edit?'':' disabled')+'>'+(on?'✓':'')+'</button></td>'+
    '<td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+(p.age??'—')+'</td><td>'+(clubs[p.team]?crestBadge(p.team,16)+' '+esc(club(p.team)):'Sem clube')+'</td><td>'+starRow(starsFromRating(p.rating))+'</td>'+
    '<td>'+(p.nt91?.c??0)+'</td><td>'+(p.nt91?.g??0)+'</td><td>'+(injuredOn(p,day)?'<span class="nt21-inj">Lesionado</span>':p.team===state.team&&!unemp()?'<span class="muted">Teu jogador</span>':'')+'</td></tr>';}).join('');
  const fict=(st.E?.ro?.[c]??[]).filter(r=>!Number.isInteger(r.id));
  return '<section class="fx-month"><header><span>Convocatória'+(lab?' · '+esc(lab):'')+'</span><small>12 jogadores: 3 guarda-redes e 9 de campo</small></header>'+
    '<div class="nt21-sum"><b class="'+(ng===3?'':'nt21-warn')+'">Guarda-redes '+ng+'/3</b><b class="'+(nf===9?'':'nt21-warn')+'">Campo '+nf+'/9</b><span class="muted">'+esc(when)+'</span>'+
    (st.edit?'<span class="nt21-act"><button data-nt21="undo">Desfazer</button><button data-nt21="auto">Escolha do adjunto</button><button class="primary" data-nt21="save">Guardar convocatória</button></span>':'')+'</div>'+
    (fict.length?'<p class="tr-how">Completam a lista (jogadores fora do jogo): '+fict.map(r=>esc(r.name)).join(', ')+'.</p>':'')+
    '<div class="scroll"><table class="fx-table nt21-t"><thead><tr><th></th><th>Jogador</th><th>Posição</th><th>Idade</th><th>Clube</th><th>Nível</th><th>Jogos</th><th>Golos</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<p class="tr-how">Podes chamar qualquer jogador da nacionalidade, com clube ou sem clube. Se faltarem jogadores na tua lista, o adjunto completa-a com os melhores disponíveis; lesionados não vão.</p></section>';
}
function nt21Tac(c){
  const S=nt21S(),x=nt21Next(c),ro=x?.E?.ro?.[c]??nt21Build(c,healthDay(),S.call[c]??[]);
  const cards=NT21_SYS.map(([k,d])=>{const f=nt21Fit(c,ro,k);return '<button class="nt21-card'+(S.sys===k?' on':'')+'" data-nt21-sys="'+k+'" aria-pressed="'+(S.sys===k)+'"><b>'+k+'</b><small>'+esc(d)+'</small>'+
    '<em>'+(f.ok?'Assenta bem na convocatória':'Não assenta bem na convocatória')+'</em><span class="nt21-bar"><span style="width:'+Math.round(S.fam[k]??50)+'%"></span></span><em>Entrosamento '+Math.round(S.fam[k]??50)+'/100</em></button>';}).join('');
  const ms=NT21_MENT.map(k=>'<button class="'+(S.ment===k?'on':'')+'" data-nt21-ment="'+k+'" aria-pressed="'+(S.ment===k)+'">'+esc(MENT487[k].l)+'</button>').join('');
  return '<section class="fx-month"><header><span>Sistema com bola</span><small>só para a seleção; a tática do clube não muda</small></header><div class="nt21-grid">'+cards+'</div></section>'+
    '<section class="fx-month"><header><span>Mentalidade</span></header><div class="nt21-ms">'+ms+'</div>'+
    '<p class="tr-how">A mentalidade mexe nos golos marcados e sofridos nos jogos da seleção (mais ofensiva = mais golos dos dois lados). O entrosamento sobe 6 por jogo com o sistema escolhido e desce 2 nos outros; um sistema que assenta na convocatória rende um pouco mais.</p></section>';
}
function nt21Games(c){
  const L=nt21Comps(c).filter(x=>x.y>=state.year-1);
  if(!L.length)return '<section class="fx-month"><p class="fx-empty">Ainda sem provas para esta seleção.</p></section>';
  const ff=f=>(f.h===c?'<b>'+esc(f.h)+'</b>':esc(f.h))+' – '+(f.a===c?'<b>'+esc(f.a)+'</b>':esc(f.a));
  return L.map(x=>{
    const lab=NT92_C[x.k].n+' '+x.y;
    if(!x.E)return '<section class="fx-month"><header><span>'+esc(lab)+'</span><small>começa a '+shortDate(x.d0)+' · sorteio 12 dias antes</small></header><p class="muted">Os jogos aparecem quando a prova for sorteada.</p></section>';
    const E=x.E,fx=E.fx.filter(f=>f.h===c||f.a===c).sort((a,b)=>a.d-b.d);
    const pl=E.ord?E.ord.indexOf(c)+1:0;
    return '<section class="fx-month"><header><span>'+esc(lab)+'</span><small>'+esc(E.venue??'')+' · '+shortDate(E.d0)+(pl?' · '+(pl===1?'Campeão':pl+'.º lugar'):'')+'</small></header>'+
      '<div class="scroll"><table class="fx-table"><thead><tr><th>Data</th><th>Fase</th><th>Jogo</th><th>Resultado</th></tr></thead><tbody>'+
      fx.map(f=>'<tr><td>'+shortDate(f.d)+'</td><td>'+esc(f.ph==='g'?(E.G.length>1?'Grupo '+'AB'[f.gi]:'Jornada '+(f.r+1)):NT21_PH[f.ph]??'')+'</td><td>'+ff(f)+'</td><td>'+(f.A==null?'—':f.A+'–'+f.B+(f.pen?' (g.p.)':f.et?' (a.p.)':''))+'</td></tr>').join('')+
      '</tbody></table></div><div class="pb-foot"><button data-nav-nt="'+x.k+'">Ver a prova ›</button></div></section>';
  }).join('');
}
function nt21Rules(){
  const uc=userCoach(),rep=Math.round(uc?.rep??0);
  return '<section class="fx-month"><header><span>Que seleções te podem convidar</span><small>a tua reputação: '+rep+'/100</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Seleções</th><th>Do teu país</th><th>Estrangeiro</th></tr></thead><tbody>'+
    NT20_T.map((T,i)=>'<tr><td>'+T.c.map(esc).join(', ')+'</td><td>'+NT21_INV[i][0]+'+</td><td>'+NT21_INV[i][1]+'+</td></tr>').join('')+
    '</tbody></table></div><p class="tr-how">Só há convite quando uma seleção fica sem selecionador (no fim de cada ciclo), um de cada vez.</p></section>';
}
function nt21ModeBox(){
  const S=nt21S();
  return '<section class="fx-month"><header><span>Convites de seleções</span></header><div class="nt21-ms">'+[['ambos','Aceito convites'],['clube','Não quero convites']].map(([k,v])=>'<button class="'+((S.mode==='clube')===(k==='clube')?'on':'')+'" data-nt21-mode="'+k+'">'+v+'</button>').join('')+'</div></section>';
}
function nt21FedPage(c){
  const S=nt21S(),uc=userCoach(),e=state.nt20.m[c],T=NT20_T[nt20Tier(c)];
  const H=(uc.ntHist??[]).filter(r=>r.c===c).slice().reverse();
  return '<div class="ck-grid"><section class="fx-month"><header><span>Contrato com a federação</span></header>'+clubRows([['Federação',esc(nt21Fed(c))],['Selecionador desde',String(e?.since??state.year)],['Contrato','até ao '+esc(nt20TargetLabel(e?.t))],
      ['Objetivo da federação',esc(T.goal)],['Salário da federação',cash(T.wage)+' / mês (é teu; não entra nas contas do clube)']])+'</section>'+
    '<section class="fx-month"><header><span>Confiança da federação</span><small>'+esc(nt21Word(S.conf))+'</small></header><div class="nt21-bar big"><span style="width:'+Math.round(S.conf)+'%"></span></div><p class="muted">'+Math.round(S.conf)+'/100</p>'+
    '<p class="tr-how">Sobe com vitórias (mais ainda com títulos) e desce com derrotas. No fim da prova do contrato: objetivo cumprido = renovação; perto do objetivo = renovação se a confiança estiver em 50 ou mais; longe = dispensa. Ser dispensado da seleção não mexe no clube, e o contrário também não.</p></section></div>'+
    '<section class="fx-month"><header><span>Provas como selecionador</span></header>'+(H.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Ano</th><th>Prova</th><th>J</th><th>V</th><th>E</th><th>D</th><th>Lugar</th></tr></thead><tbody>'+
      H.map(r=>'<tr><td>'+r.y+'</td><td>'+esc(NT92_C[r.k]?.n??r.k)+'</td><td>'+(r.w+r.d+r.l)+'</td><td>'+r.w+'</td><td>'+r.d+'</td><td>'+r.l+'</td><td>'+(r.pl?(r.pl===1?'Campeão':r.pl+'.º'):'—')+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">Ainda sem provas.</p>')+'</section>';
}
function nt21Free(){
  const S=nt21S(),uc=userCoach(),inv=S.inv&&state.today<=S.inv.exp?S.inv:null;
  const vac=Object.entries(state.nt20?.m??{}).filter(([c,e])=>e.int&&e.int>=state.today).map(([c])=>c).sort((a,b)=>nt20Tier(a)-nt20Tier(b));
  const hero='<section class="fx-hero nt21-hero"><div class="fx-hero-id"><span class="pp-num">🏳</span><div><span class="fx-kicker">Seleção</span><h2>Sem seleção</h2><p class="ck-sub">'+coachLink(uc)+' · reputação '+Math.round(uc?.rep??0)+'/100</p></div></div></section>';
  const invBox=inv?'<section class="fx-month"><header><span>Convite</span><small>responde até '+shortDate(inv.exp)+'</small></header><div class="nt21-vac"><span class="nt21-flag sm">'+flagIcon(inv.c)+'</span><b>'+esc(inv.c)+'</b><span class="muted">'+esc(NT20_T[nt20Tier(inv.c)].goal)+' · '+cash(NT20_T[nt20Tier(inv.c)].wage)+'/mês</span>'+
    '<span class="nt21-act"><button data-nt21-ref="'+esc(inv.c)+'">Recusar</button><button class="primary" data-nt21-acc="'+esc(inv.c)+'">Aceitar</button></span></div></section>':'';
  const vacBox='<section class="fx-month"><header><span>Seleções com selecionador interino</span><small>podes candidatar-te</small></header>'+(vac.length?vac.map(c=>{const ok=nt21Can(c);
      return '<div class="nt21-vac"><span class="nt21-flag sm">'+flagIcon(c)+'</span><b>'+esc(c)+'</b><span class="muted">'+esc(NT20_T[nt20Tier(c)].goal)+' · '+cash(NT20_T[nt20Tier(c)].wage)+'/mês · contrato até ao '+esc(nt20TargetLabel(state.nt20.m[c].t))+'</span>'+
        (ok?'<span class="nt21-act"><button class="primary" data-nt21="apply:'+esc(c)+'">Candidatar-me</button></span>':'<span class="muted">precisas de reputação '+nt21Need(c)+'</span>')+'</div>';}).join(''):'<p class="fx-empty">Nenhuma seleção à procura de selecionador neste momento.</p>')+'</section>';
  return '<div class="fx-page nt21-page">'+hero+invBox+vacBox+nt21ModeBox()+nt21Rules()+'</div>';
}
function nt21Page(){
  nt20Ensure();nt21S();
  const c=nt21C();if(!c)return nt21Free();
  const nav='<div class="pp-nav">'+[['call','Convocatória'],['tac','Tática da seleção'],['games','Jogos e provas'],['fed','Federação']].map(([k,v])=>'<button data-nt21-sub="'+k+'"'+(NT21V.sub===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const body=NT21V.sub==='tac'?nt21Tac(c):NT21V.sub==='games'?nt21Games(c):NT21V.sub==='fed'?nt21FedPage(c)+nt21ModeBox():nt21Call(c);
  return '<div class="fx-page nt21-page">'+nt21Hero(c)+nav+body+'</div>';
}
renderView=(prev=>function(){
  prev();
  try{
    if(!NT21V.on||!state||titleOpen||careerMenuOpen||state.match||state.matchSummary||!state.coachProfileDone)return;
    const app=document.querySelector('.app-content');if(app)app.innerHTML=nt21Page();
  }catch(e){console.error(e);}
})(renderView);
// cliques
const NT21_MINE='[data-nt21],[data-nt21-sub],[data-nt21-p],[data-nt21-acc],[data-nt21-ref],[data-nt21-sys],[data-nt21-ment],[data-nt21-mode]';
window.addEventListener('click',e=>{
  if(!state)return;
  const t=e.target.closest?.(NT21_MINE+',[data-act],[data-nav-nt],[data-nav-tab],[data-nav-euro],[data-nav-league],[data-nav-cup],[data-nav-am],[data-coach],[data-player]');
  if(!t)return;
  if(!t.matches(NT21_MINE)){if(t.closest('#advanceDay,#saveGame,#todayChip'))return;if(t.closest('.nt21-page')||t.closest('.side-nav')||t.closest('header')||t.matches('[data-nav-nt],[data-nav-tab],[data-nav-euro],[data-nav-league],[data-nav-cup],[data-nav-am]'))NT21V.on=false;return;}
  if(t.disabled)return;
  e.preventDefault();e.stopImmediatePropagation();
  const S=nt21S(),c=nt21C(),v=t.dataset.nt21;
  if(v==='open'||v==='call'){NT21V.on=true;NT21V.sub=v==='call'?'call':(NT21V.sub||'call');NT21V.d=null;coachPageId=null;playerPageId=null;prematchOpen=false;render();document.querySelector('.app-content')?.scrollTo?.(0,0);return;}
  if(t.dataset.nt21Sub){NT21V.sub=t.dataset.nt21Sub;NT21V.d=null;render();return;}
  if(t.dataset.nt21Mode){S.mode=t.dataset.nt21Mode;commit(S.mode==='clube'?'As seleções deixam de te convidar.':'As seleções podem convidar-te.');return;}
  if(t.dataset.nt21Acc){const cc=t.dataset.nt21Acc;if(!S.inv||S.inv.c!==cc||nt21C())return;const n=(state.dailyNews??[]).find(x=>x.id===S.inv.nid);if(n)n.nt21res='Aceitaste o convite.';nt21Take(cc,'inv');NT21V.on=true;NT21V.sub='call';commit('És o novo selecionador '+nt91De(cc)+'.');return;}
  if(t.dataset.nt21Ref){const cc=t.dataset.nt21Ref;if(!S.inv||S.inv.c!==cc)return;const n=(state.dailyNews??[]).find(x=>x.id===S.inv.nid);if(n)n.nt21res='Recusaste o convite.';S.ref[cc]=state.year;S.inv=null;commit('Convite '+nt91De(cc)+' recusado.');return;}
  if(v&&v.startsWith('apply:')){const cc=v.slice(6);if(!nt21Can(cc)||!state.nt20.m[cc]?.int)return;delete state.nt20.m[cc].int;nt21Take(cc,'cand');NT21V.sub='call';commit('A federação aceitou a tua candidatura: és o selecionador '+nt91De(cc)+'.');return;}
  if(!c)return;
  if(t.dataset.nt21Sys){S.sys=t.dataset.nt21Sys;commit('Sistema da seleção: '+S.sys+'.');return;}
  if(t.dataset.nt21Ment){S.ment=t.dataset.nt21Ment;commit('Mentalidade da seleção: '+MENT487[S.ment].l.toLowerCase()+'.');return;}
  const st=nt21CallState(c);
  if(t.dataset.nt21P){
    if(!st.edit)return;
    const id=Number(t.dataset.nt21P),p=state.players[id],D=NT21V.d??=new Set(st.list??[]);
    if(D.has(id))D.delete(id);
    else{const gk=[...D].filter(i=>state.players[i]?.role==='GR').length,fp=D.size-gk;
      if(p.role==='GR'&&gk>=3)return message('Já tens 3 guarda-redes: tira um primeiro.');
      if(p.role!=='GR'&&fp>=9)return message('Já tens 9 jogadores de campo: tira um primeiro.');
      D.add(id);}
    render();return;
  }
  if(v==='undo'){NT21V.d=null;render();return;}
  if(v==='auto'){if(!st.edit)return;delete S.call[c];NT21V.d=null;if(st.E)nt21SetRoster(st.E,c,nt92Roster(c,st.E.d0));commit('A convocatória fica com a escolha do adjunto.');return;}
  if(v==='save'){
    if(!st.edit)return;
    const ids=[...(NT21V.d??[])];S.call[c]=ids;NT21V.d=null;
    if(st.E)nt21SetRoster(st.E,c,nt21Build(c,st.E.d0,ids));
    const n=ids.length;commit(n>=12?'Convocatória guardada.':'Convocatória guardada: o adjunto completa os '+(12-n)+' que faltam.');return;
  }
},true);
// «Só seleção»: o quadro «Sem clube» diz que és selecionador
renderView=(prev=>function(){
  prev();
  try{const u=unemp(),c=nt21C(),el=document.querySelector('.ue-panel header small');
    if(u&&el&&(u.nt21||c))el.textContent=(c?'Selecionador '+nt91De(c)+' · ':'')+'reputação '+Math.round(userCoach()?.rep??0)+'/100'+(u.nt21?'':' · último clube: '+club(u.old));
    if(u?.nt21){const p=document.querySelector('.ue-panel .tr-how');if(p)p.textContent='Começaste sem clube: os convites chegam conforme a tua reputação.';}
  }catch(e){console.error(e);}
})(renderView);
"""

CSS = r"""
/* ===== V6.21 · Tu como selecionador ===== */
#app .nt21-hero .nt21-flag svg,#app .nt21-hero .nt21-flag img{width:72px;height:auto;display:block}
#app .nt21-flag.sm svg,#app .nt21-flag.sm img{width:28px;height:auto;display:block}
#app .nt21-sum{display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin:6px 0 10px}
#app .nt21-sum .nt21-warn{color:#ffb36e}
#app .nt21-act{display:flex;gap:6px;margin-left:auto}
#app .nt21-ck{width:22px;height:22px;border:1px solid rgba(255,213,110,.5);border-radius:4px;background:transparent;color:#111;font-weight:700;padding:0;line-height:20px;cursor:pointer}
#app .nt21-ck.on{background:#ffd56e}
#app .nt21-ck:disabled{opacity:.45;cursor:default}
#app tr.nt21-on td{background:rgba(255,213,110,.07)}
#app .nt21-inj{color:#ff8a8a;font-size:.85rem}
#app .nt21-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
#app .nt21-card{display:flex;flex-direction:column;gap:6px;text-align:left;padding:12px;border:1px solid rgba(255,255,255,.14);border-radius:8px;background:rgba(255,255,255,.03);color:inherit;cursor:pointer}
#app .nt21-card.on{border-color:#ffd56e;box-shadow:inset 0 0 0 1px #ffd56e}
#app .nt21-card b{font-size:1.5rem;color:#ffd56e}
#app .nt21-card em{font-style:normal;font-size:.85rem;opacity:.8}
#app .nt21-ms{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0}
#app .nt21-ms button.on{background:#ffd56e;color:#111;border-color:#ffd56e}
#app .nt21-bar{display:block;height:6px;border-radius:3px;background:rgba(255,255,255,.12);overflow:hidden}
#app .nt21-bar.big{height:10px;margin-top:6px}
#app .nt21-bar span{display:block;height:100%;background:#ffd56e}
#app .nt21-vac{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,.08)}
#app .nt21-f{margin-top:14px}
#app .nt21-how{margin:6px 0 0}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.21 aplicado: tu como selecionador")
