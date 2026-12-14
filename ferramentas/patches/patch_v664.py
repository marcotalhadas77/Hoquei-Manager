"""V6.64 — reuniões com a direção refeitas (prévia aprovada versoes/previa_reunioes_direcao.html, «Aprovo, tudo A»).

Visão do clube › Direção: quadro novo «Reunião com a direção» com o humor do presidente e 7 pedidos, cada um com a sua
altura (mercado aberto, uma vez por época, último ano de contrato, até à 8.ª jornada…); o presidente recebe-te uma vez
a cada 14 dias. Cada pedido abre o gabinete do presidente (a sala da entrevista, `iv32Room`, com o emblema, a camisola
e o nome do clube) com 2 ou 3 passos (quanto, porquê, o que dás em troca). As respostas contam pela coerência com a
situação real (falta mesmo nessa posição? o pavilhão enche? estás acima do objetivo? há convites de outros clubes?).
A decisão (Aprovado · Aprovado com condição · Aprovado em parte · Recusado) vem com a lista do «Porquê»: confiança,
contas (`f613Status`), lugar face ao objetivo (V6.47), custo face ao saldo, feitio do presidente (`iv32Prof`) e as
respostas. Condições com prazo (cumprir o objetivo a 31/01 ou no fim da época, prometer mais, vender um jogador para a
outra metade) e mensagem do desfecho. Ata de cada reunião na Caixa de correio.

Pedidos: mais verba para reforços (só sobe a verba: o dinheiro já é do clube — antes punha dinheiro no saldo e na
verba), mais verba para salários, obras no pavilhão (obra a sério no pavilhão do clube, 4 a 6 meses, em prestações,
até 6 000 lugares — antes os lugares eram do treinador e ficavam prontos no próprio dia), melhorar as condições de
treino (sai do Treino › Equipa técnica e condições), melhorar a formação, renovar o meu contrato (proposta com
salário, épocas e prémios e «Pedir mais…», como na entrevista — antes +1 época e +5% sempre) e rever o objetivo da
época (subir ou baixar um degrau até à 8.ª jornada, pela promessa da V6.47).
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


# 1) o quadro antigo da reunião (V3.77) passa ao novo (o antigo fica de reserva se o novo falhar)
once("boardPage=(prev=>function(){\n  const s=ixState(),wait=s.boardNext&&state.today<s.boardNext;\n",
     "boardPage=(prev=>function(){\n  try{if(typeof bm64Panel==='function')return prev()+bm64Panel();}catch(e){console.error(e);}\n"
     "  const s=ixState(),wait=s.boardNext&&state.today<s.boardNext;\n", "boardPage")
# 2) botões antigos (Finanças › «Mais verba para salários») abrem a reunião nova
once("  if(t.dataset.ixBoard){\n    if(s.boardNext&&state.today<s.boardNext)",
     "  if(t.dataset.ixBoard){\n    if(typeof bm64Open==='function'){bm64Open(t.dataset.ixBoard);return;}\n    if(s.boardNext&&state.today<s.boardNext)",
     "ixBoard")
# 3) Treino › condições de treino: pede-se numa reunião com a direção
once("asked?'<span class=\"muted\">Já pediste obras há pouco tempo. Volta a pedir a partir de '+shortDate(state.facilAsk+120*DAY)+'.</span>':'<button data-facil-ask=\"1\">Pedir obras à direção ('+money(cost)+')</button>')",
     "bm64FacilBtn(cost))", "treino")

JS = r"""
// ===== V6.64 · Reuniões com a direção =====
const BM64_REQ={orcamento:'Mais verba para reforços',salarios:'Mais verba para salários',pavilhao:'Obras no pavilhão',treino:'Melhorar as condições de treino',formacao:'Melhorar a formação',contrato:'Renovar o meu contrato',objetivo:'Rever o objetivo da época'};
const BM64_K=Object.keys(BM64_REQ);
const BM64={m:null};
function bm64S(){const S=state.bm64??={n:{},L:[],c:[],w:[],next:0,seq:0};S.n??={};S.L??=[];S.c??=[];S.w??=[];S.seq??=0;S.next??=0;return S;}
function bm64D(ms){return new Date(ms).toLocaleDateString('pt-PT',{timeZone:'UTC',day:'2-digit',month:'2-digit',year:'numeric'});}
function bm64Ep(y){return y+'/'+String((y+1)%100).padStart(2,'0');}
function bm64R(v){v=Math.max(0,v);return v>=100000?Math.round(v/10000)*10000:v>=10000?Math.round(v/1000)*1000:Math.max(500,Math.round(v/500)*500);}
function bm64Team(){try{return !unemp()&&state?.team!=null&&clubs[state.team]?state.team:null;}catch{return null;}}
function bm64Wk(){const w=marketWindowOn(state.today);return w?state.year+'|'+w:null;}
function bm64NextWin(){const d=new Date(state.today),y=d.getUTCFullYear(),m=d.getUTCMonth(),dd=d.getUTCDate();
  if(m>=7)return Date.UTC(y+1,0,2);if(m===0&&dd<2)return Date.UTC(y,0,2);return Date.UTC(y,7,1);}
function bm64WinEnd(){const d=new Date(state.today),y=d.getUTCFullYear(),w=marketWindowOn(state.today);return w===1?Date.UTC(y,9,15):w===2?Date.UTC(y,0,15):null;}
function bm64Run(k,team){return (state.bm64?.w??[]).find(w=>!w.fin&&w.k===k&&w.team===team)??null;}
function bm64Hash(s){try{return iv32Hash(String(s))>>>0;}catch{let h=0;for(const c of String(s))h=(h*31+c.charCodeAt(0))|0;return h>>>0;}}
function bm64Shuf(a,seed){const r=[...a];let h=bm64Hash(seed);for(let i=r.length-1;i>0;i--){h=(h*1103515245+12345)>>>0;const j=h%(i+1);[r[i],r[j]]=[r[j],r[i]];}return r;}
// ---- quando se pode pedir cada coisa ----
function bm64Avail(k){
  const t=bm64Team();if(t==null)return {ok:false,st:'x',why:'Sem clube'};
  const S=bm64S(),n=S.n[k]??{},today=state.today,y=state.year,m=new Date(today).getUTCMonth();
  const again=n.again&&n.again>today?n.again:0;let r=null;
  if(k==='orcamento'||k==='salarios'){
    const wk=bm64Wk();
    if(!wk)r={why:'Só com o mercado aberto · abre a '+bm64D(bm64NextWin()),at:bm64NextWin()};
    else if(n.wk===wk)r={why:'Já pedido nesta janela · volta a '+bm64D(bm64NextWin()),at:bm64NextWin()};
    else r={ok:true,why:'Mercado aberto até '+bm64D(bm64WinEnd())+' · uma vez por janela'};
  }else if(k==='pavilhao'){
    const w=bm64Run('pav',t);let cap=0;try{cap=prjArenaCap(t);}catch{}
    if(w)r={why:'Obras em curso · prontas a '+bm64D(w.end)};
    else if(cap>=6000)r={why:'O pavilhão já tem o máximo (6 000 lugares)'};
    else if(n.y===y)r={why:(n.res==='no'?'Recusado':'Já pedido')+' esta época · volta na época '+bm64Ep(y+1)};
    else if(m>=3&&m<=6)r={why:'Só de agosto a março · abre a '+bm64D(Date.UTC(new Date(today).getUTCFullYear(),7,1)),at:Date.UTC(new Date(today).getUTCFullYear(),7,1)};
    else r={ok:true,why:'Uma vez por época · obra de 4 a 6 meses'};
  }else if(k==='treino'){
    const w=bm64Run('treino',t);
    if(facilOf(t)>=5)r={why:'Condições de treino no máximo (5 estrelas)'};
    else if(w)r={why:'Obras em curso · prontas a '+bm64D(w.end)};
    else if(n.y===y&&n.res&&n.res!=='no')r={why:'Já aprovado esta época · volta na época '+bm64Ep(y+1)};
    else if(again)r={why:'Recusado · volta a abrir a '+bm64D(again),at:again};
    else r={ok:true,why:'Uma vez por época · obra de 1 a 4 meses'};
  }else if(k==='formacao'){
    if(youthFacility(t)>=100)r={why:'Condições das camadas jovens no máximo'};
    else if(n.y===y&&n.res&&n.res!=='no')r={why:'Já aprovado esta época · volta na época '+bm64Ep(y+1)};
    else if(again)r={why:'Recusado · volta a abrir a '+bm64D(again),at:again};
    else r={ok:true,why:'Uma vez por época'};
  }else if(k==='contrato'){
    const uc=userCoach(),end=uc?.contractEnd??y;
    if(end>y)r={why:'Contrato até 30/06/'+(end+1)+' · abre no último ano'};
    else if(today<Date.UTC(y+1,0,1))r={why:'Último ano de contrato · abre a 01/01/'+(y+1),at:Date.UTC(y+1,0,1)};
    else if(again)r={why:'Volta a abrir a '+bm64D(again),at:again};
    else r={ok:true,why:'Último ano de contrato · até 30/06/'+(y+1)};
  }else if(k==='objetivo'){
    let O=null,P=null;try{O=ob47Of(t);P=ob47Pos(t);}catch{}
    if(!O||O.k==='formar')r={why:'Sem objetivo de campeonato'};
    else if(n.y===y)r={why:'Já pedido esta época · volta na época '+bm64Ep(y+1)};
    else if((P?.j??0)>=8)r={why:'Só até à 8.ª jornada do campeonato'};
    else r={ok:true,why:'Até à 8.ª jornada · uma vez por época'};
  }
  r??={why:''};
  if(r.ok&&S.next>today)r={why:r.why,soon:true,at:S.next};
  r.st=r.ok?'ok':r.at?'w':'x';
  return r;
}
// ---- quadro na Visão do clube › Direção ----
function bm64Mood(s){return s>=75?['O presidente está muito recetivo','pos']:s>=60?['O presidente está recetivo','pos']:s>=45?['O presidente está atento: vai pesar bem cada pedido','warn']:s>=30?['O presidente está desconfiado','neg']:['O presidente está fechado a pedidos','neg'];}
function bm64Panel(){
  const t=bm64Team();if(t==null)return '';
  bm64Mig();
  const S=bm64S();let sat=50;try{sat=boardSatisfaction();}catch{}
  const [mt,mc]=bm64Mood(sat);
  const rows=BM64_K.map(k=>{const a=bm64Avail(k);
    const chip=a.ok?'<span class="bm64-st ok">Disponível</span>':a.soon?'<span class="bm64-st w">Em breve</span>':a.at?'<span class="bm64-st w">Abre a '+shortDate(a.at)+'</span>':'<span class="bm64-st x">Fechado</span>';
    return '<div><b>'+BM64_REQ[k]+' '+chip+'</b><small>'+esc(a.why)+'</small><button'+(a.ok?' class="primary"':'')+' data-bm64="req:'+k+'"'+(a.ok?'':' disabled')+'>Pedir ›</button></div>';}).join('');
  const cur=[];
  for(const w of S.w)if(w.fin&&w.inst>0&&w.team===t)cur.push('Obras no pavilhão: falta'+(w.inst>1?'m '+w.inst+' prestações':' 1 prestação')+' de '+cash(Math.round(w.cost/w.n0))+(w.nx?' · próxima a '+bm64D(w.nx):''));
  for(const w of S.w)if(!w.fin&&w.team===t)cur.push(w.k==='pav'?'Obras no pavilhão: +'+w.seats+' lugares · prontas a '+bm64D(w.end):'Obras nas instalações de treino · prontas a '+bm64D(w.end));
  for(const c of S.c)if(!c.done&&c.team===t)cur.push(c.k==='sale'?'Venda de um jogador até '+bm64D(c.end)+' · a outra metade da verba ('+cash(c.rest)+')':'Condição: '+ob47Lc(c.txt)+(c.due?' a '+bm64D(c.due):' no fim da época')+' · se falhares, confiança −'+c.fail);
  const hist=S.L.filter(A=>A.team===t&&A.y===state.year).slice(-4).reverse();
  return '<section class="panel ix-meet"><h2>Reunião com a direção</h2><div class="bm64-p">'+
    '<div class="bm64-pres"><div class="bm64-dial" style="--v:'+sat+'"><span>'+sat+'</span></div><div><b class="'+mc+'">'+mt+'</b><small>'+(S.next>state.today?'Próxima reunião possível a '+bm64D(S.next)+'.':'Recebe-te uma vez a cada 14 dias. Cada pedido tem a sua altura.')+'</small></div></div>'+
    '<div class="bm64-req">'+rows+'</div>'+
    (cur.length?'<div class="bm64-cur"><h4>Em curso</h4>'+cur.map(x=>'<p>'+esc(x)+'</p>').join('')+'</div>':'')+
    (hist.length?'<div class="bm64-hist"><h4>Reuniões desta época</h4>'+hist.map(A=>'<div><span>'+shortDate(A.d)+' · '+esc(BM64_REQ[A.k])+'</span><span class="'+A.cls+'">'+esc(A.stamp)+' · <button class="plink" data-bm64="ata:'+A.id+'">Ver ata ›</button></span></div>').join('')+'</div>':'')+
    '</div></section>';
}
function bm64FacilBtn(cost){
  try{const a=bm64Avail('treino');if(a.ok)return '<button data-bm64="req:treino">Pedir à direção numa reunião ›</button>';return '<span class="muted">'+esc(a.why)+'.</span>';}catch(e){console.error(e);return '';}
}
tpFacilAsk=function(){bm64Open('treino');};
// gravações antigas: os lugares das obras antigas eram do treinador; passam ao pavilhão do clube atual
function bm64Mig(){
  if(!state||state.bm64mig)return;state.bm64mig=1;
  try{const w=state.ix?.works;if(w?.seats>0&&bm64Team()!=null){state.arenaCap??={};state.arenaCap[state.team]=Math.min(6000,prjArenaCap(state.team)+w.seats);}if(w)w.seats=0;}catch(e){console.error(e);}
}
// ---- contexto da reunião ----
function bm64Rank(team){
  const g=ob47Gof(team);if(g<0)return null;const ids=state.groups[g].filter(id=>clubs[id]);
  const sc=new Map();for(const id of ids){const r=squad(id).filter(p=>!p.retired&&!(p.u19&&!p.b86)).map(p=>p.rating).sort((a,b)=>b-a).slice(0,8);sc.set(id,(r.length?r.reduce((s,x)=>s+x,0)/r.length:0)+clubStarValue(id)*1.2);}
  return {r:[...ids].sort((a,b)=>sc.get(b)-sc.get(a)||a-b).indexOf(team)+1,n:ids.length};
}
function bm64Ctx(k){
  const t=state.team,own=owningClub(t),bal=state.finances?.[own]?.balance??0;
  let pay=0;try{pay=f613Pay().total||0;}catch{}if(!pay)pay=trWageTotal();
  let sat=50;try{sat=boardSatisfaction();}catch{}
  let fs=['—',''];try{fs=f613Status(own);}catch{}
  let O=null,P=null,prof={};try{O=ob47Of(t);P=ob47Pos(t);}catch{}try{prof=iv32Prof({k:'club',t});}catch{}
  const sq=squad(t).filter(p=>!p.retired),gr=sq.filter(p=>p.role==='GR').length;
  let needs=[];try{needs=clubNeeds(t);}catch{}
  let rk=null;try{rk=bm64Rank(t);}catch{}
  return {k,t,own,bal,pay,sat,months:bal/Math.max(1,pay),fs,O,P,prof,sq,gr,fc:sq.length-gr,needs,rank:rk?.r??null,rn:rk?.n??null};
}
function bm64Base(X,money,cost,per){
  const W=[],add=(s,t)=>W.push([s,t]),s=X.sat;
  add(s>=75?2:s>=60?1:s>=45?0:s>=30?-1:-3,'Confiança da direção '+s+'/100'+(s>=60?' (satisfeita)':s<45?' (desconfiada)':''));
  if(money){const m=X.months,mm=Math.max(0,Math.round(m));
    add(m>=12?2:m>=6?1:m>=2?-1:-3,m>=12?'Contas seguras: '+mm+' meses de folha em caixa':m>=6?'Contas estáveis: '+mm+' meses de folha em caixa':m>=2?'Contas em risco: só '+mm+' meses de folha em caixa':'Contas em situação crítica');}
  else if(X.months<2)add(-2,'Contas em situação crítica');
  const O=X.O,P=X.P;
  if(O&&O.k!=='formar'){if(!P?.pos)add(0,'Campeonato ainda sem jogos: nada a apontar');
    else{const v=ob47V(O,P.pos)[0];add(v==='up'?2:v==='ok'?1:v==='warn'?0:-2,P.pos+'.º lugar no campeonato · objetivo: '+ob47Lc(ob47Txt(O)));}}
  if(cost>0){const pc=X.bal>0?cost/X.bal:9,p=Math.max(1,Math.round(pc*100));add(pc<=.05?1:pc<=.10?0:pc<=.20?-1:-3,'Custo de '+cash(cost)+(per?' por época':'')+(X.bal>0?' = '+p+'% do saldo':' com o saldo negativo'));}
  if(money&&X.prof.din==='rico')add(1,'O presidente tem dinheiro para investir');
  if(money&&X.prof.din==='pobre')add(-1,'O presidente é poupado');
  return W;
}
// ---- opções que dependem da situação real ----
const BM64_POS={GR:['Baliza','«Na baliza: preciso de mais um guarda-redes.»'],DefesaMedio:['Defesa','«Atrás: faltam defesas e médios.»'],Avancado:['Ataque','«Lá à frente: falta um avançado.»']};
function bm64PosOpts(X){
  const R=['GR','DefesaMedio','Avancado'],need=X.needs.find(n=>n.kind==='falta')??X.needs[0],h=bm64Hash(state.today+'|'+X.t);
  let roles;
  if(need){const free=R.filter(r=>r!==need.role&&!X.needs.some(n=>n.role===r)),rest=R.filter(r=>r!==need.role);roles=[need.role,(free.length?free:rest)[h%(free.length||rest.length)]];}
  else{const a=R[h%3];roles=[a,R.filter(r=>r!==a)[(h>>>3)%2]];}
  return roles.map(r=>{
    const n=X.needs.find(x=>x.role===r),cnt=X.sq.filter(p=>p.role===r).length,[one,many]=TR_ROLE_TXT[r],nm=cnt+' '+(cnt===1?one:many),few=cnt?'só há '+nm+' no plantel':'não há nenhum '+one+' no plantel';
    return n?{lab:BM64_POS[r][0],txt:BM64_POS[r][1],sc:n.kind==='falta'?2:1,why:n.kind==='falta'?'Argumento certo: '+few:'Argumento certo: o titular mais fraco está abaixo do nível da equipa',re:'O diretor desportivo confirma: '+(n.kind==='falta'?few+'.':'o titular mais fraco está abaixo do nível da equipa.')+' Bom argumento.'}
      :{lab:BM64_POS[r][0],txt:BM64_POS[r][1],sc:-2,why:'Argumento errado: há '+nm+' no plantel',re:'O diretor desportivo discorda: há '+nm+' no plantel.'};
  });
}
function bm64AmbOpt(X){
  const k=X.O?.k,top=k==='campeao'||k==='titulo'||X.prof.amb==='titulo',low=k==='manter'||k==='descida'||k==='digna';
  return {lab:'Títulos',txt:'«Para lutar por títulos.»',sc:top?1:low?-1:0,why:top?'O presidente gosta de ouvir falar de títulos':low?'Fora da realidade: o objetivo é a manutenção':'Títulos não são a prioridade do clube',re:top?'O presidente sorri: gosta de ouvir falar de títulos.':low?'«Títulos? O nosso objetivo é a manutenção.»':'«Os títulos ficam para depois.»'};
}
function bm64Guar(X,sale){
  const O=X.O,out=[];
  if(O&&O.k!=='formar'){
    out.push({lab:'Objetivo',txt:'«Cumprimos o objetivo: '+ob47Lc(ob47Txt(O))+'.»',sc:1,g:'obj',why:'Aceitaste uma condição: cumprir o objetivo',re:'«Fica escrito na ata.»'});
    let up=null;try{up=ob47Shift(X.t,O,1);}catch{}
    if(up&&up.t<O.t){const real=X.rank!=null&&X.rank<=up.t+1,U={...O,k:up.k,t:up.t};
      out.push({lab:'Mais',txt:'«Prometo mais: '+ob47Lc(ob47Txt(U))+'.»',sc:real?2:0,g:'mais',up:U,why:real?'Prometeste mais e o plantel chega lá ('+X.rank+'.º mais forte)':'Prometeste mais, mas o presidente não acredita (plantel '+X.rank+'.º mais forte)',re:real?'«É isso que quero ouvir.»':'«Com este plantel? Veremos.»'});}
  }
  if(sale)out.push({lab:'Vender',txt:'«Vendo um jogador que joga pouco para compensar.»',sc:1,g:'sale',why:'Propuseste vender um jogador para pagar metade',re:'«Isso agrada ao diretor financeiro.»'});
  out.push({lab:'Honesto',txt:'«Garantias ninguém dá. Dou trabalho.»',sc:X.sat>=70?1:0,g:'none',why:X.sat>=70?'A direção confia em ti sem garantias':'Sem garantias',re:X.sat>=70?'«Gosto da franqueza.»':'«Esperava mais do que isso.»'});
  return out;
}
function bm64Fill(t){
  try{const g=ob47Gof(t),opp=state.groups[g].find(id=>id!==t&&clubs[id]);const e=gameEconomics({home:t,away:opp,label:leagues[g]});return e.attendance/Math.max(1,e.capacity);}catch{return .6;}
}
function bm64GroupMax(t,f){try{const g=ob47Gof(t);return Math.max(...state.groups[g].filter(id=>id!==t&&clubs[id]).map(f));}catch{return 0;}}
function bm64Inj8(X){const top=[...X.sq].sort((a,b)=>b.rating-a.rating).slice(0,8);return top.filter(p=>p.injury&&p.injury.until>state.today).length;}
function bm64Moves(t,side){return (state.transfers??[]).filter(x=>x.year===state.year&&(side==='out'?owningClub(x.seller)===owningClub(t)&&owningClub(x.buyer)!==owningClub(t):owningClub(x.buyer)===owningClub(t)&&owningClub(x.seller)!==owningClub(t))).length;}
// ---- passos de cada pedido ----
function bm64Steps(k,X){
  const seed=state.today+'|'+k;
  if(k==='orcamento'){
    const u=Math.max(1000,bm64R(Math.max(0,X.bal)*.035)),A=[u,bm64R(u*2.5),bm64R(u*5)],pc=v=>X.bal>0?Math.max(1,Math.round(v/X.bal*100))+'% do saldo':'saldo negativo';
    return [
      {t:'Valor',q:'«Mister, sente-se. Quanto precisa para reforçar a equipa?»',
        tip:'Diretor desportivo: «'+(X.months>=12?'Com as contas assim, até '+cash(bm64R(X.bal*.1))+' o presidente ouve.':X.months>=6?'Há alguma margem, mas pouca.':'Com as contas assim, vai ser difícil.')+'»',
        o:[['Pouco','para um reforço pontual'],['Médio','para um jogador de primeira linha'],['Muito','para dois reforços de topo']].map(([l,x],i)=>({lab:l,txt:'«'+cash(A[i])+', '+x+'.»',note:pc(A[i]),val:A[i],re:X.bal>0&&A[i]/X.bal<=.1?'«Muito bem, é um valor que o clube pode pensar.»':'«É muito dinheiro. Vamos ver porquê.»'}))},
      {t:'Motivo',q:'«O plantel tem '+X.gr+' guarda-redes e '+X.fc+' jogadores de campo. Onde é que falta?»',o:bm64Shuf([...bm64PosOpts(X),bm64AmbOpt(X),{lab:'Opções',txt:'«Não falta nada, mas quero mais opções.»',sc:-1,why:'Sem falta real no plantel',re:'«Então porque é que precisa do dinheiro?»'}],seed)},
      {t:'Garantias',q:'«Se eu der o dinheiro, o que dou eu aos sócios em troca?»',o:bm64Guar(X,true)}
    ];
  }
  if(k==='salarios'){
    const b=trBudgetGet(),A=[.05,.10,.15].map(p=>Math.max(100,Math.round(b.wage*p/100)*100));
    const lvl=teamLevel(X.t),ending=X.sq.filter(p=>(p.contractEnd??99999)<=state.year&&p.rating>=lvl-6).length;
    let low=false;try{low=clubWageLevel(X.t)<repWageLevel(clubReputation(state,X.t));}catch{}
    const need=X.needs[0];
    return [
      {t:'Valor',q:'«Quanto quer a mais por mês na folha salarial?»',tip:'Diretor desportivo: «O limite atual é '+cash(b.wage)+' por mês.»',
        o:A.map((v,i)=>({lab:['Pouco','Médio','Muito'][i],txt:'«Mais '+cash(v)+' por mês.»',note:'+'+[5,10,15][i]+'% do limite',val:v,re:i<2?'«Vamos ver se se justifica.»':'«É um aumento grande.»'}))},
      {t:'Motivo',q:'«Para que é que precisa de mais salários?»',o:bm64Shuf([
        {lab:'Renovar',txt:'«Para renovar com titulares que acabam contrato.»',sc:ending>=2?2:-2,why:ending>=2?'Argumento certo: '+ending+' jogadores importantes acabam contrato':'Argumento errado: poucos titulares acabam contrato',re:ending>=2?'O diretor desportivo confirma: '+ending+' jogadores importantes acabam contrato.':'«Quem? Os titulares têm contrato.»'},
        {lab:'Reforço',txt:'«Para trazer um jogador melhor do que os que temos.»',sc:need?1:-2,why:need?'Há uma posição a melhorar no plantel':'O plantel não tem falta nenhuma',re:need?'O diretor desportivo concorda.':'O diretor desportivo discorda: o plantel está completo.'},
        {lab:'Rivais',txt:'«Pagamos menos do que os clubes do nosso nível.»',sc:low?1:-1,why:low?'Os salários estão abaixo dos clubes do mesmo nível':'Os salários já estão ao nível dos rivais',re:low?'«É verdade, ficámos para trás.»':'«Pagamos o mesmo que os outros.»'},
        {lab:'Todos',txt:'«Para aumentar todo o plantel.»',sc:-2,why:'Aumentar todos não tem motivo',re:'«Isso não faz sentido para as contas.»'}],seed)},
      {t:'Garantias',q:'«Se eu aumentar o limite, o que dou eu aos sócios em troca?»',o:bm64Guar(X,false)}
    ];
  }
  if(k==='pavilhao'){
    const S=[150,300,500],M=[4,5,6],C=S.map(v=>Math.round(v*320/1000)*1000),fill=bm64Fill(X.t),fp=Math.round(fill*100);
    let cap=0;try{cap=prjArenaCap(X.t);}catch{}
    const big=bm64GroupMax(X.t,id=>{try{return prjArenaCap(id);}catch{return 0;}})>cap;
    return [
      {t:'Valor',q:'«Quantos lugares quer a mais no pavilhão?»',tip:'Diretor desportivo: «Hoje temos '+cap.toLocaleString('pt-PT')+' lugares. Os jogos em casa enchem perto de '+fp+'%.»',
        o:S.map((v,i)=>({lab:['Pequena','Média','Grande'][i],txt:'«Mais '+v+' lugares.»',note:cash(C[i])+' · '+M[i]+' meses',val:C[i],seats:Math.min(v,6000-cap),mo:M[i],re:'«Uma obra dessas mexe com as contas.»'}))},
      {t:'Motivo',q:'«Porque é que o clube precisa de um pavilhão maior?»',o:bm64Shuf([
        {lab:'Esgota',txt:'«Os jogos em casa enchem o pavilhão.»',sc:fill>=.85?2:-2,why:fill>=.85?'O pavilhão enche ('+fp+'%)':'O pavilhão não enche ('+fp+'%)',re:fill>=.85?'«É verdade, temos gente à porta.»':'«Enchem? Vejo bancadas vazias.»'},
        {lab:'Bilheteira',txt:'«Mais bilheteira ajuda a pagar o plantel.»',sc:X.prof.din!=='rico'?1:0,why:X.prof.din!=='rico'?'Mais bilheteira ajuda as contas':'O clube não precisa da bilheteira',re:'«As contas agradecem.»'},
        {lab:'Rivais',txt:'«Os rivais têm pavilhões maiores.»',sc:big?1:-1,why:big?'Há rivais com pavilhões maiores':'O pavilhão já é dos maiores da liga',re:big?'«Isso é verdade.»':'«O nosso já é dos maiores.»'},
        {lab:'Adeptos',txt:'«Os adeptos merecem.»',sc:0,why:'Argumento sentimental',re:'«Os adeptos merecem resultados.»'}],seed)},
      {t:'Pagamento',q:'«E como é que pagamos a obra?»',o:[
        {lab:'Prestações',txt:'«Em 5 prestações mensais.»',sc:1,pay:'prest',why:'Pagar em prestações alivia as contas',re:'«Assim é mais fácil.»'},
        {lab:'De uma vez',txt:'«De uma vez, para acabar mais depressa.»',sc:X.prof.din==='rico'?1:X.prof.din==='pobre'?-1:0,pay:'uma',why:X.prof.din==='rico'?'O clube pode pagar de uma vez':'Pagar de uma vez pesa nas contas',re:'«Vamos ver se há dinheiro para isso.»'},
        {lab:'Depois',txt:'«Com a bilheteira a mais, depois da obra.»',sc:0,pay:'depois',why:'Pagar só depois da obra',re:'«É arriscado, mas pode ser.»'}]}
    ];
  }
  if(k==='treino'){
    const f=facilOf(X.t),c=facilCost(X.t),C=[.85,1,1.3].map(x=>Math.round(c*x/500)*500),M=[4,2,1];
    const inj=X.sq.filter(p=>p.injury&&p.injury.until>state.today&&p.injury.src?.w==='treino').length;
    const sats=X.sq.map(p=>p.tSat??12),av=Math.round(sats.reduce((s,x)=>s+x,0)/Math.max(1,sats.length));
    const better=bm64GroupMax(X.t,id=>facilOf(id))>f;
    return [
      {t:'Rapidez',q:'«Condições de treino de '+f+' para '+(f+1)+' estrelas. Para quando quer as obras?»',tip:'Diretor desportivo: «Uma obra normal custa '+cash(c)+'.»',
        o:[['Sem pressa','4 meses',1,'Sem pressa: fica mais barato'],['Normal','2 meses',0,''],['Já','1 mês',-1,'Com pressa: fica mais caro']].map(([l,d,s,w],i)=>({lab:l,txt:'«'+(i===0?'Sem pressa, em 4 meses.':i===1?'Em 2 meses.':'Já, num mês.')+'»',note:cash(C[i])+' · '+d,val:C[i],mo:M[i],sc:s,why:w,re:'«Vamos ver.»'}))},
      {t:'Motivo',q:'«Porque é que as condições de treino não chegam?»',o:bm64Shuf([
        {lab:'Lesões',txt:'«Temos jogadores lesionados no treino.»',sc:inj>=1?2:-2,why:inj>=1?inj+' lesionado'+(inj>1?'s':'')+' no treino':'Ninguém está lesionado do treino',re:inj>=1?'O preparador físico confirma.':'«Não tenho ninguém lesionado do treino.»'},
        {lab:'Queixas',txt:'«Os jogadores queixam-se das condições.»',sc:av<11?2:-1,why:'Satisfação com o treino: '+av+'/20',re:av<11?'«Já ouvi essas queixas.»':'«Não me chegaram queixas.»'},
        {lab:'Jovens',txt:'«Os jovens evoluem mais com melhores condições.»',sc:X.prof.jov?2:1,why:X.prof.jov?'O presidente aposta nos jovens':'Melhores condições ajudam os jovens',re:'«Isso interessa-me.»'},
        {lab:'Rivais',txt:'«Os rivais treinam melhor.»',sc:better?1:-1,why:better?'Há rivais com melhores condições':'As condições já são das melhores da liga',re:better?'«É verdade.»':'«Não me parece.»'}],seed)}
    ];
  }
  if(k==='formacao'){
    const yf=youthFacility(X.t),room=Math.max(1,100-yf),C0=[[.015,8000,40000],[.03,15000,60000],[.05,25000,100000]].map(a=>ixCost(...a)),G0=[3,6,9];
    const G=[...new Set(G0.map(g=>Math.min(g,room)))],C=G.map((g,i)=>g===G0[i]?C0[i]:Math.max(2000,Math.round(C0[i]*g/G0[i]/500)*500));
    let form=false;try{form=!!formadorOf(X.t);}catch{}
    return [
      {t:'Valor',q:'«Quanto quer investir na formação?»',tip:'Diretor desportivo: «As camadas jovens estão '+facilityWord(youthFacility(X.t)).toLowerCase()+'.»',
        o:G.map((g,i)=>({lab:G.length===1?'Acabar':['Pouco','Médio','Muito'][i],txt:'«'+cash(C[i])+' em instalações e treinadores.»',note:'Camadas jovens '+yf+' → '+(yf+g)+' (de 100)',val:C[i],gain:g,re:'«A formação é importante.»'}))},
      {t:'Motivo',q:'«Porquê a formação, agora?»',o:bm64Shuf([
        {lab:'Equipa A',txt:'«Para formar jogadores para a equipa A.»',sc:X.prof.jov?2:1,why:X.prof.jov?'O presidente aposta na formação':'Formar para a equipa A',re:'«É o caminho certo.»'},
        {lab:'Tradição',txt:'«O clube tem tradição de formar.»',sc:form?2:-2,why:form?'Clube formador':'O clube não é conhecido pela formação',re:form?'«É verdade, é a nossa história.»':'«Tradição? Não é bem assim.»'},
        {lab:'Vender',txt:'«Para vender jovens no futuro.»',sc:X.prof.din!=='rico'?1:0,why:X.prof.din!=='rico'?'Vender jovens ajuda as contas':'O clube não precisa de vender',re:'«O diretor financeiro gosta.»'},
        {lab:'Rivais',txt:'«Os jovens da região vão para os rivais.»',sc:0,why:'Argumento sem provas',re:'«Será?»'}],seed)}
    ];
  }
  if(k==='contrato'){
    const O=X.O,P=X.P,ok=O&&P?.pos?P.pos<=O.t:null,offers=(state.coachJobOffers??[]).filter(o=>o.expires>state.today).length;
    let mood=60;try{mood=fansState().mood;}catch{}
    return [
      {t:'Motivo',q:'«Quer renovar já? Porquê?»',o:bm64Shuf([
        {lab:'Objetivo',txt:'«Estamos a cumprir o objetivo.»',sc:ok==null?0:ok?2:-2,why:ok==null?'O campeonato ainda não começou':ok?'Estás dentro do objetivo ('+P.pos+'.º)':'Estás abaixo do objetivo ('+P.pos+'.º)',re:ok?'«É verdade.»':ok==null?'«Ainda é cedo para dizer.»':'«Não é o que diz a tabela.»'},
        {lab:'Adeptos',txt:'«Os adeptos estão comigo.»',sc:mood>=60?1:-1,why:'Humor dos adeptos: '+mood+'/100',re:mood>=60?'«Os adeptos gostam de si.»':'«Os adeptos andam desconfiados.»'},
        {lab:'Propostas',txt:'«Tenho convites de outros clubes.»',sc:offers?2:-2,why:offers?'Tens convites de outros clubes':'Não há convites: o presidente sabe',re:offers?'«Não queremos perdê-lo.»':'«Que eu saiba, não há convite nenhum.»'},
        {lab:'Projeto',txt:'«Quero continuar o projeto.»',sc:1,why:'Vontade de continuar',re:'«É bom ouvir isso.»'}],seed)},
      {t:'Pedido',q:'«E o que é que pede?»',o:[
        {lab:'Épocas',txt:'«Mais épocas de contrato.»',ask:'y',sc:0,re:'«Estabilidade. Percebo.»'},
        {lab:'Salário',txt:'«Um salário melhor.»',ask:'w',sc:X.sat<60?-1:0,why:X.sat<60?'Pediste mais dinheiro sem a direção estar satisfeita':'',re:'«Toda a gente quer ganhar mais.»'},
        {lab:'Prémios',txt:'«Prémios maiores pelos títulos.»',ask:'b',sc:0,re:'«Se ganhar, paga-se.»'},
        {lab:'Justo',txt:'«O que a direção achar justo.»',ask:'',sc:1,why:'Deixaste a proposta à direção',re:'«Gosto dessa atitude.»'}]}
    ];
  }
  if(k==='objetivo'){
    const base=ob47Of(X.t,true),u=ob47S().u,s0=u&&u.team===X.t&&u.y===state.year?u.s||0:0,O=X.O;
    const sh=d=>{try{const r=ob47Shift(X.t,base,s0+d);return r&&r.t!==O.t?{...O,k:r.k,t:r.t,n:O.n}:null;}catch{return null;}};
    const dn=sh(-1),up=sh(1),o=[];
    if(dn)o.push({lab:'Baixar',txt:'«Quero baixar para: '+ob47Lc(ob47Txt(dn))+'.»',dir:-1,to:dn,re:'«Ainda nem a época vai a meio e já está a pedir menos?»'});
    if(up)o.push({lab:'Subir',txt:'«Quero subir para: '+ob47Lc(ob47Txt(up))+'.»',dir:1,to:up,re:'«Gosto de ouvir isso.»'});
    const inj=bm64Inj8(X),outs=bm64Moves(X.t,'out'),ins=bm64Moves(X.t,'in'),P=X.P;
    return [
      {t:'Objetivo',q:'«O objetivo é '+ob47Lc(ob47Txt(O))+'. O que quer mudar?»',o},
      m=>m.dir<0?{t:'Motivo',q:'«Diga-me porquê.»',o:bm64Shuf([
        {lab:'Lesões',txt:'«Tenho titulares lesionados.»',sc:inj>=2?2:-2,coh:inj>=2,why:inj>=2?inj+' dos 8 melhores estão lesionados':'Os titulares estão disponíveis',re:inj>=2?'O médico confirma.':'«Estão todos disponíveis.»'},
        {lab:'Plantel',txt:'«O plantel é mais fraco do que o dos rivais.»',sc:X.rank!=null&&X.rank>O.t?2:-2,coh:X.rank!=null&&X.rank>O.t,why:'Plantel '+(X.rank??'?')+'.º mais forte da liga',re:X.rank!=null&&X.rank>O.t?'«É verdade, há plantéis melhores.»':'«O plantel chega para o objetivo.»'},
        {lab:'Saídas',txt:'«Saíram jogadores e não vieram substitutos.»',sc:outs>=2&&outs>ins?2:-2,coh:outs>=2&&outs>ins,why:outs+' saídas e '+ins+' entradas esta época',re:outs>=2&&outs>ins?'«As saídas pesaram, é verdade.»':'«Entraram tantos como saíram.»'},
        {lab:'Honesto',txt:'«Prefiro prometer o que sei que consigo cumprir.»',sc:X.prof.amb==='titulo'?-1:0,why:X.prof.amb==='titulo'?'O presidente é ambicioso e não gosta de ouvir isso':'Franqueza',re:'«Hum.»'}],state.today+'|od')}
        :{t:'Motivo',q:'«Diga-me porque é que acredita.»',o:bm64Shuf([
        {lab:'Plantel',txt:'«O plantel é melhor do que pensam.»',sc:X.rank!=null&&X.rank<O.t?2:-1,why:'Plantel '+(X.rank??'?')+'.º mais forte da liga',re:X.rank!=null&&X.rank<O.t?'«Talvez tenha razão.»':'«Não me parece.»'},
        {lab:'Arranque',txt:'«Começámos bem.»',sc:P?.pos&&P.j>=2&&P.pos<O.t?2:-2,why:P?.pos?P.pos+'.º lugar ao fim de '+P.j+' jogos':'O campeonato ainda não começou',re:P?.pos&&P.j>=2&&P.pos<O.t?'«Os números dão-lhe razão.»':'«Ainda não se viu isso.»'},
        {lab:'Reforços',txt:'«Contratámos bem.»',sc:ins>=2?1:-1,why:ins+' reforços esta época',re:ins>=2?'«Contratámos, é verdade.»':'«Que reforços?»'},
        {lab:'Ambição',txt:'«Quero mais.»',sc:X.prof.amb==='titulo'?1:0,why:X.prof.amb==='titulo'?'O presidente é ambicioso':'Vontade de ir mais longe',re:'«É isso que quero ouvir.»'}],state.today+'|ou')}
    ];
  }
  return [];
}
// ---- janela ----
function bm64Open(k){
  if(!BM64_REQ[k]){message('Pedido desconhecido.');return;}
  const a=bm64Avail(k);if(!a.ok){message(a.why||'Agora não é possível.');return;}
  const S=bm64S(),X=bm64Ctx(k);
  const m={k,X,i:0,W:[],log:[],picks:[],prevN:S.n[k]?{...S.n[k]}:null,prevNext:S.next};
  m.steps=bm64Steps(k,X);
  if(!m.steps.length||!(typeof m.steps[0]==='function'?1:m.steps[0].o?.length)){message('Agora não há nada a pedir.');return;}
  S.next=state.today+14*DAY;S.n[k]={...(S.n[k]??{}),y:state.year,at:state.today,wk:bm64Wk(),res:null};
  BM64.m=m;
  document.querySelectorAll('#bm64Ov').forEach(x=>x.remove());
  const ov=document.createElement('div');ov.id='bm64Ov';ov.className='iv32-ov bm64-ov';
  ov.innerHTML='<div class="iv32-box" role="dialog" aria-label="Reunião com a direção">'+bm64Room(m)+'<div class="iv32-panel bm64-panel"><div class="bm64-qa"></div><aside class="bm64-fic"></aside></div><button class="iv32-x" data-bm64="close" aria-label="Fechar">×</button></div>';
  document.body.appendChild(ov);bm64Draw();
}
function bm64Room(m){
  let h='';try{h=iv32Room({k:'club',t:state.team});}catch(e){console.error(e);return '<div class="iv32-room"></div>';}
  const X=m.X,line=m.k==='orcamento'?'Verba disponível: '+cash(trBudgetLeft()):m.k==='salarios'?'Limite salarial: '+cash(trBudgetGet().wage)+'/mês':m.k==='pavilhao'?'Lotação: '+(()=>{try{return prjArenaCap(X.t).toLocaleString('pt-PT');}catch{return '—';}})():m.k==='contrato'?'Contrato até 30/06/'+((userCoach()?.contractEnd??state.year)+1):m.k==='objetivo'?ob47Txt(X.O):'Saldo: '+cash(X.bal);
  const paper='<div class="o bm64-paper"><b>Ordem de trabalhos</b>Pedido do treinador:<br><i>'+esc(BM64_REQ[m.k])+'</i><br>'+esc(line)+'</div>';
  h=h.replace(/<div class="bar"><div><b>[^<]*<\/b><small>[^<]*<\/small>/,paper+'<div class="bar"><div><b>Reunião com a direção · '+esc(BM64_REQ[m.k])+'</b><small>Gabinete do presidente · '+bm64D(state.today)+'</small>');
  return h;
}
function bm64Step(m){const s=m.steps[m.i];return typeof s==='function'?s(m):s;}
function bm64Dots(m){
  const n=m.steps.length;return '<div class="bm64-dots">'+Array.from({length:n+1},(_,i)=>'<i class="'+(i<m.i?'done':i===m.i?'on':'')+'"></i>').join('')+'<em>'+(m.i<n?'Passo '+(m.i+1)+' de '+n+' · '+esc(bm64Step(m).t):'Decisão')+'</em></div>';
}
function bm64Draw(){
  const m=BM64.m,ov=document.getElementById('bm64Ov');if(!m||!ov)return;
  const qa=ov.querySelector('.bm64-qa'),fic=ov.querySelector('.bm64-fic');
  try{qa.innerHTML=m.R?bm64DecHtml(m):bm64QHtml(m);fic.innerHTML=bm64FicHtml(m);}catch(e){console.error(e);qa.innerHTML='<p class="neg">A reunião encontrou um erro: '+esc(String(e?.message??e))+'</p><div class="bm64-foot"><button class="primary" data-bm64="close">Fechar</button></div>';}
}
function bm64QHtml(m){
  const st=bm64Step(m),last=m.log.at(-1);
  return bm64Dots(m)+(last?.[2]?'<p class="bm64-prev">'+esc(last[2])+'</p>':'')+'<div class="bm64-who">Presidente</div><div class="bm64-q">'+esc(st.q)+'</div>'+
    '<div class="bm64-ans" style="--n:'+st.o.length+'">'+st.o.map((o,i)=>'<button data-bm64="ans:'+i+'"><b>'+esc(o.lab)+'</b><span>'+esc(o.txt)+'</span>'+(o.note?'<small>'+esc(o.note)+'</small>':'')+'</button>').join('')+'</div>'+
    (st.tip?'<p class="bm64-tip">'+esc(st.tip)+'</p>':'');
}
function bm64FicHtml(m){
  const X=m.X,row=(a,b,c)=>'<div><span>'+a+'</span><b'+(c?' class="'+c+'"':'')+'>'+b+'</b></div>',sc=X.sat>=60?'pos':X.sat<45?'neg':'';
  let h='<h4>Ficha da reunião</h4>'+row('Confiança da direção',X.sat+'/100',sc);
  const fin=np=>row('Situação financeira',esc(X.fs[0]),X.fs[1]==='pos'?'pos':X.fs[1]==='neg'?'neg':'')+row('Saldo do clube',cash(X.bal))+(np?'':row('Folha salarial',cash(X.pay)+'/mês'));
  const camp=()=>X.O&&X.O.k!=='formar'?row('Campeonato',X.P?.pos?X.P.pos+'.º lugar':'Ainda sem jogos')+row('Objetivo',esc(ob47Txt(X.O))):'';
  if(m.k==='orcamento')h+=fin()+row('Verba disponível',cash(trBudgetLeft()))+row('Plantel',X.gr+' GR · '+X.fc+' de campo')+camp();
  else if(m.k==='salarios')h+=fin(1)+row('Limite salarial',cash(trBudgetGet().wage)+'/mês')+row('Salários do plantel',cash(trWageTotal())+'/mês')+camp();
  else if(m.k==='pavilhao'){let a=null;try{a=clubArenas.get(X.t);}catch{}h+=fin()+row('Pavilhão',esc(a?.name??'—'))+row('Lotação',(()=>{try{return prjArenaCap(X.t).toLocaleString('pt-PT');}catch{return '—';}})());}
  else if(m.k==='treino'){const f=facilOf(X.t);h+=fin()+row('Condições de treino','★'.repeat(f)+'☆'.repeat(5-f));}
  else if(m.k==='formacao')h+=fin()+row('Camadas jovens',esc(facilityWord(youthFacility(X.t))));
  else if(m.k==='contrato'){const uc=userCoach();h+=row('O teu salário',cash(uc?.wage??0)+'/mês')+row('Contrato até','30/06/'+((uc?.contractEnd??state.year)+1))+camp()+row('Reputação',Math.round(uc?.rep??0)+'/100');}
  else if(m.k==='objetivo')h+=camp()+row('Jornadas jogadas',String(X.P?.j??0))+row('Força do plantel',X.rank?X.rank+'.º de '+X.rn:'—')+row('Lesionados (8 melhores)',String(bm64Inj8(X)));
  const tip={orcamento:'O presidente quer saber onde vai ser gasto o dinheiro.',salarios:'O presidente quer ver o motivo nos contratos do plantel.',pavilhao:'O presidente olha para as bancadas e para as contas.',treino:'O presidente ouve o preparador físico.',formacao:'O presidente pensa no futuro do clube.',contrato:'O presidente olha para a tabela e para os adeptos.',objetivo:'Pede só o que conseguires justificar.'}[m.k];
  return h+'<p>Diretor desportivo: <i>«'+esc(tip)+'»</i></p>';
}
// ---- respostas ----
function bm64Ans(i){
  const m=BM64.m;if(!m||m.R)return;const st=bm64Step(m),o=st?.o?.[i];if(!o)return;
  m.picks.push(o);if(o.why)m.W.push([o.sc??0,o.why]);m.log.push([st.q,o.txt,o.re??'']);
  if(o.dir)m.dir=o.dir;
  m.i++;
  if(m.i>=m.steps.length){try{bm64Decide(m);}catch(e){console.error(e);m.R={res:'no',stamp:'Reunião interrompida',cls:'neg',say:'«Fica para outro dia.»',eff:[]};}}
  bm64Draw();
}
function bm64Sum(W){return W.reduce((s,w)=>s+w[0],0);}
const BM64_OK={orcamento:'«Está aprovado. Use-o bem.»',salarios:'«Está aprovado. Use-o bem.»',pavilhao:'«Está aprovado. Avance com a obra.»',treino:'«Está aprovado. Avance com a obra.»',formacao:'«Está aprovado. Quero ver os jovens a subir.»'};
const BM64_SAY={ok:'«Está aprovado. Use-o bem.»',cond:'«Está aprovado. Mas fica escrito na ata.»',half:'«Não posso dar tudo. Dou metade e voltamos a falar.»',part:'«Dou metade agora. A outra metade vem da venda.»'};
function bm64No(m,W){
  const X=m.X;if(m.k!=='contrato'&&m.k!=='objetivo'&&X.months<2)return '«Com as contas assim não há dinheiro. Volte quando estiverem melhores.»';
  if(X.P?.pos&&X.O&&ob47V(X.O,X.P.pos)[0]==='bad')return '«Primeiro resultados. Depois falamos.»';
  if(X.sat<45)return '«Neste momento não tenho confiança para lhe dar mais.»';
  return '«Não me convenceu.»';
}
function bm64Decide(m){
  const X=m.X,S=bm64S(),k=m.k,p0=m.picks[0]??{},today=state.today,y=state.year;
  const money=k==='orcamento'||k==='salarios'||k==='pavilhao'||k==='treino'||k==='formacao';
  const cost=k==='orcamento'?p0.val:k==='salarios'?p0.val*10:money?p0.val:0;
  const B=bm64Base(X,money,cost,k==='salarios');
  if(k==='formacao'){try{if(X.prof.jov)B.push([2,'O presidente aposta na formação']);}catch{}}
  const W=[...B,...m.W],sc=bm64Sum(W);
  const R={res:'no',eff:[],ask:'',cond:'',fail:'',nxt:''};
  const broke=money&&cost>Math.max(0,X.bal);
  if(broke)W.push([-9,'O clube não tem esse dinheiro em caixa']);
  if(k==='orcamento'||k==='salarios'){
    const g=m.picks[2]?.g??'none',b=trBudgetGet();
    R.ask=k==='orcamento'?cash(p0.val):'Mais '+cash(p0.val)+' por mês';
    let give=0;
    if(!broke&&sc>=6){if(g==='sale'){R.res='part';give=bm64R(p0.val/2);}else{R.res=g==='none'?'ok':'cond';give=p0.val;}}
    else if(!broke&&sc>=4){R.res='half';give=k==='orcamento'?bm64R(p0.val/2):Math.max(100,Math.round(p0.val/200)*100);}
    if(give){
      if(k==='orcamento'){const before=trBudgetLeft();b.transfer+=give;R.eff.push(['Verba de transferências',cash(before)+' → '+cash(before+give)+' (o dinheiro já era do clube: o saldo não muda)']);}
      else{const before=b.wage;b.wage+=give;R.eff.push(['Limite salarial',cash(before)+' → '+cash(b.wage)+' por mês']);}
      if(R.res==='cond'){const O=X.O,w=marketWindowOn(today);
        if(g==='obj'){const due=w===1?Date.UTC(y+1,0,31):null;S.c.push({id:++S.seq,k:'obj',team:X.t,y,d:today,due,t:O.t,txt:ob47Txt(O),fail:8,ok:3});R.cond='Cumprir o objetivo: '+ob47Lc(ob47Txt(O))+(due?', a '+bm64D(due):', no fim da época');R.fail='Confiança da direção −8 (se cumprires, +3)';}
        if(g==='mais'){const U=m.picks[2].up;S.c.push({id:++S.seq,k:'mais',team:X.t,y,d:today,due:null,t:U.t,txt:ob47Txt(U),fail:12,ok:4,rep:1});R.cond=ob47Txt(U)+', no fim da época';R.fail='Confiança da direção −12 (se cumprires, +4 e reputação +1)';}
      }
      if(R.res==='part'){const end=bm64WinEnd()??today;S.c.push({id:++S.seq,k:'sale',team:X.t,y,d:today,end,rest:p0.val-give,req:k});R.cond='A outra metade ('+cash(p0.val-give)+') entra se venderes um jogador até '+bm64D(end);R.fail='Sem venda, fica só a metade';}
    }
    R.nxt='Na próxima janela de mercado ('+bm64D(bm64NextWin())+')';
  }
  else if(k==='pavilhao'){
    const pay=m.picks[2]?.pay??'prest';
    let seats=0;if(!broke&&sc>=6){R.res='ok';seats=p0.seats;}else if(!broke&&sc>=4){R.res='half';seats=Math.max(100,Math.round(p0.seats/2/50)*50);}
    R.ask='Mais '+p0.seats+' lugares ('+cash(p0.val)+')';
    if(seats>0){
      const c=Math.round(seats*320/1000)*1000,end=today+p0.mo*30*DAY,w={id:++S.seq,k:'pav',team:X.t,start:today,end,seats,cost:c,n0:pay==='uma'?0:5,inst:pay==='uma'?0:5,nx:pay==='prest'?today+30*DAY:pay==='depois'?end:0};
      if(pay==='uma')postFinance(state,owningClub(X.t),'works',-c,'Obras no pavilhão (+'+seats+' lugares)');
      S.w.push(w);let cap=0;try{cap=prjArenaCap(X.t);}catch{}
      R.eff.push(['Obra','+'+seats+' lugares ('+cap.toLocaleString('pt-PT')+' → '+Math.min(6000,cap+seats).toLocaleString('pt-PT')+'), pronta a '+bm64D(end)],['Custo',cash(c)+(pay==='uma'?' pago já':pay==='prest'?' em 5 prestações mensais':' em 5 prestações depois da obra')]);
    }
    R.nxt='Na época '+bm64Ep(y+1);
  }
  else if(k==='treino'){
    let mo=p0.mo;if(!broke&&sc>=5)R.res='ok';else if(!broke&&sc>=3){R.res='half';mo+=2;}
    R.ask='Condições de treino +1 estrela ('+cash(p0.val)+')';
    if(R.res!=='no'){const end=today+mo*30*DAY;postFinance(state,owningClub(X.t),'works',-p0.val,'Obras nas instalações de treino');
      S.w.push({id:++S.seq,k:'treino',team:X.t,start:today,end,star:facilOf(X.t)+1,cost:p0.val,n0:0,inst:0,nx:0});
      R.eff.push(['Obra','Condições de treino '+facilOf(X.t)+' → '+(facilOf(X.t)+1)+' estrelas, pronta a '+bm64D(end)+(R.res==='half'?' (mais devagar)':'')],['Custo',cash(p0.val)+' pago já']);}
    else S.n[k].again=today+90*DAY;
    R.nxt=R.res==='no'?'A partir de '+bm64D(today+90*DAY):'Na época '+bm64Ep(y+1);
  }
  else if(k==='formacao'){
    let gain=0;if(!broke&&sc>=5){R.res='ok';gain=p0.gain;}else if(!broke&&sc>=3){R.res='half';gain=Math.max(2,Math.round(p0.gain/2));}
    R.ask='Investimento de '+cash(p0.val);
    if(gain){const c=R.res==='half'?bm64R(p0.val/2):p0.val,before=youthFacility(X.t);postFinance(state,owningClub(X.t),'youth',-c,'Investimento na formação aprovado pela direção');const after=youthFacilityRaise(X.t,gain);
      R.eff.push(['Camadas jovens',before+' → '+after+' de 100 ('+facilityWord(after).toLowerCase()+')'],['Custo',cash(c)]);}
    else S.n[k].again=today+90*DAY;
    R.nxt=R.res==='no'?'A partir de '+bm64D(today+90*DAY):'Na época '+bm64Ep(y+1);
  }
  else if(k==='contrato'){
    const uc=userCoach(),ask=m.picks[1]?.ask??'',w0=Math.max(uc?.wage??0,coachWage(X.t));
    if(sc>=4)m.off={w:Math.round(w0*1.10/50)*50,y:2,b:'1.25'};else if(sc>=2)m.off={w:Math.round(w0*1.05/50)*50,y:1,b:'1'};
    if(m.off){const o=m.off;if(ask==='y')o.y=Math.min(3,o.y+1);if(ask==='w')o.w=Math.round(o.w*1.06/50)*50;if(ask==='b')o.b=o.b==='1'?'1.25':'1.5';
      o.w0=o.w;o.y0=o.y;o.b0=o.b;o.max=bm64Cost(o.w,o.y,o.b)*Math.min(1.18,1.05+.02*Math.max(0,sc-4));o.fin=false;R.res='offer';}
    else{S.n[k].again=today+60*DAY;R.nxt='A partir de '+bm64D(today+60*DAY);}
    R.ask='Renovação do contrato';
  }
  else if(k==='objetivo'){
    const d=m.dir,to=p0.to,coh=!!m.picks[1]?.coh;
    if(d<0&&sc>=3||d>0&&sc>=1){R.res='ok';const S47=ob47S();let u=S47.u;if(!(u&&u.team===X.t&&u.y===y))u=S47.u={team:X.t,y,s:0,yo:null};u.s=(u.s||0)+d;u.bm64=1;try{ob47SyncBoard();}catch{}
      const fx=d<0?(coh?-3:-6):3;ixApply({board:fx});
      R.eff.push(['Objetivo do campeonato',ob47Txt(X.O)+' → '+ob47Txt(to)],['Confiança da direção',(fx>0?'+':'−')+Math.abs(fx)]);
      if(d>0)R.eff.push(['No fim da época','Se cumprires, reputação +2 (como uma promessa)']);}
    else if(d<0)ixApply({board:-2});
    R.ask=(d<0?'Baixar':'Subir')+' o objetivo: '+ob47Lc(ob47Txt(to));
    R.nxt='Na época '+bm64Ep(y+1);
  }
  const ST={ok:['Aprovado','pos'],cond:['Aprovado com condição','gold'],half:['Aprovado em parte','warn'],part:['Aprovado em parte','warn'],no:['Recusado','neg'],offer:['Proposta da direção','gold']};
  [R.stamp,R.cls]=ST[R.res];
  R.say=R.res==='no'?(k==='contrato'?'«Vamos ver como acaba a época. Falamos no fim.»':k==='objetivo'?'«O objetivo mantém-se. Conto consigo para o cumprir.»':bm64No(m,W)):
    k==='objetivo'?(m.dir<0?'«Está bem. Mas é por este objetivo que vai ser julgado.»':'«Gosto de ouvir isso. Fica escrito na ata.»'):
    k==='contrato'?'«'+(sc>=4?'Queremos que continue. Esta é a nossa proposta.':'Podemos renovar, mas sem loucuras. Esta é a proposta.')+'»':
    k==='pavilhao'&&R.res==='half'?'«Uma obra mais pequena. É o que o clube aguenta.»':k==='treino'&&R.res==='half'?'«Aprovado, mas sem pressa: a obra demora mais.»':R.res==='ok'?BM64_OK[k]??BM64_SAY.ok:BM64_SAY[R.res]??BM64_SAY.ok;
  if(R.res==='no'&&!S.n[k].again&&(k==='orcamento'||k==='salarios'||k==='pavilhao'||k==='objetivo'))R.nxt=R.nxt||'';
  S.n[k].res=R.res;
  m.R=R;m.WF=W;
  if(R.res!=='offer')bm64Ata(m);
  try{commit();}catch{try{save();}catch{}}
}
function bm64Cost(w,y,b){return w*(1+.06*(y-1))*(b==='1.5'?1.08:b==='1.25'?1.04:1);}
function bm64BL(b){return b==='1.5'?'+50%':b==='1.25'?'+25%':'Normais';}
function bm64DecHtml(m){
  const R=m.R,W=m.WF??[];
  let h=bm64Dots(m)+'<div class="bm64-dec"><div class="bm64-stamp '+R.cls+'">'+esc(R.stamp)+'</div><div><div class="bm64-who">Presidente</div><div class="bm64-q">'+esc(R.say)+'</div></div></div>';
  if(R.res==='offer'){const o=m.off,uc=userCoach(),end=Math.max(uc?.contractEnd??state.year,state.year)+o.y;
    if(m.neg){
      h+='<div class="bm64-neg"><label>Salário (€/mês)<input type="number" step="50" min="0" data-bm64f="w" value="'+o.w+'"></label><label>Épocas a mais<select data-bm64f="y">'+[1,2,3].map(v=>'<option value="'+v+'"'+(v===o.y?' selected':'')+'>'+v+'</option>').join('')+'</select></label><label>Prémios por títulos<select data-bm64f="b">'+['1','1.25','1.5'].map(v=>'<option value="'+v+'"'+(v===o.b?' selected':'')+'>'+bm64BL(v)+'</option>').join('')+'</select></label></div>'+
        '<div class="bm64-foot"><button data-bm64="negx">Cancelar</button><button class="primary" data-bm64="negok">Enviar o pedido</button></div>';
      return h;
    }
    h+='<div class="bm64-offs"><div><small>Salário</small><b>'+cash(o.w)+'/mês</b><span>agora '+cash(uc?.wage??0)+'</span></div><div><small>Contrato</small><b>até 30/06/'+(end+1)+'</b><span>mais '+o.y+' época'+(o.y>1?'s':'')+'</span></div><div><small>Prémios por títulos</small><b>'+bm64BL(o.b)+'</b><span>campeonato, taças e supertaças</span></div></div>'+
      (m.msg?'<p class="bm64-msg">'+esc(m.msg)+'</p>':'')+
      '<div class="bm64-foot"><button data-bm64="refuse">Recusar</button>'+(o.fin?'':'<button data-bm64="neg">Pedir mais…</button>')+'<button class="primary" data-bm64="sign">Aceitar e assinar</button></div>';
  }else{
    if(R.eff.length||R.cond)h+='<div class="bm64-offs">'+R.eff.slice(0,3).map(e=>'<div><small>'+esc(e[0])+'</small><b>'+esc(e[1])+'</b></div>').join('')+(R.cond?'<div><small>Condição</small><b>'+esc(R.cond)+'</b><span>'+esc(R.fail)+'</span></div>':'')+'</div>';
    h+='<div class="bm64-foot"><button data-bm64="ata:'+(m.ata??'')+'">Ver a ata</button><button class="primary" data-bm64="close">Sair da reunião ›</button></div>';
  }
  return h+'<div class="bm64-whyt">Porquê</div><ul class="bm64-why">'+W.map(w=>'<li class="'+(w[0]>0?'pos':w[0]<0?'neg':'muted')+'"><i>'+(w[0]>0?'+':w[0]<0?'−':'=')+'</i><span>'+esc(w[1])+'</span></li>').join('')+'</ul>';
}
// ---- ata na caixa de correio ----
function bm64Ata(m,extra){
  const S=bm64S(),R=m.R,A={id:++S.seq,team:m.X.t,y:state.year,d:state.today,k:m.k,res:R.res,stamp:extra?.stamp??R.stamp,cls:extra?.cls??R.cls,ask:R.ask,eff:extra?.eff??R.eff,cond:R.cond,fail:R.fail,nxt:extra?.nxt??R.nxt,say:R.say,qa:m.log,W:(m.WF??[]).map(w=>[w[0],w[1]])};
  S.L.push(A);if(S.L.length>40)S.L.splice(0,S.L.length-40);
  m.ata=A.id;
  try{pushNews({kind:'board',mine:true,team:m.X.t,b40:'',subj:'Ata da reunião com a direção · '+BM64_REQ[m.k],text:'Reunião de '+bm64D(state.today)+' no gabinete do presidente.',bm64:A.id});A.nid=[...(state.dailyNews??[])].reverse().find(x=>x.bm64===A.id)?.id??null;}catch(e){console.error(e);}
  return A;
}
function bm64AtaHtml(A){
  const row=(k,v,c)=>'<tr'+(c?' class="'+c+'"':'')+'><td>'+k+'</td><td>'+v+'</td></tr>';
  return '<div class="bm64-ata"><table>'+row('Pedido','<b>'+esc(BM64_REQ[A.k])+'</b>')+(A.ask?row('Pediste',esc(A.ask)):'')+row('Decisão','<b class="'+A.cls+'">'+esc(A.stamp)+'</b>','hl')+
    (A.eff??[]).map(e=>row(esc(e[0]),esc(e[1]))).join('')+(A.cond?row('Condição',esc(A.cond),'hl'):'')+(A.fail?row('Se falhares',esc(A.fail)):'')+(A.nxt?row('Próximo pedido deste tipo',esc(A.nxt)):'')+'</table>'+
    (A.qa?.length?'<div class="bm64-log">'+A.qa.map(q=>'<p><b>Presidente:</b> '+esc(q[0])+' <span class="muted">— Tu: '+esc(q[1])+'</span>'+(q[2]?' <i>'+esc(q[2])+'</i>':'')+'</p>').join('')+(A.say?'<p><b>Presidente:</b> '+esc(A.say)+'</p>':'')+'</div>':'')+
    (A.W?.length?'<div class="bm64-whyt">Porquê</div><ul class="bm64-why">'+A.W.map(w=>'<li class="'+(w[0]>0?'pos':w[0]<0?'neg':'muted')+'"><i>'+(w[0]>0?'+':w[0]<0?'−':'=')+'</i><span>'+esc(w[1])+'</span></li>').join('')+'</ul>':'')+'</div>';
}
ibCard=(prev=>function(n){
  if(n?.bm64){try{const A=state.bm64?.L?.find(x=>x.id===n.bm64);if(A)return bm64AtaHtml(A);}catch(e){console.error(e);}}
  return prev(n);
})(ibCard);
function bm64OpenAta(id){
  const A=state.bm64?.L?.find(x=>x.id===id);const n=A?.nid!=null?(state.dailyNews??[]).find(x=>x.id===A.nid):null;
  if(!n){message('A ata já não está na caixa de correio.');return;}
  bm64Close(true);
  try{if(typeof NT23!=='undefined'&&NT23)NT23.side='club';}catch{}
  tab=tabs[0];playerPageId=null;try{coachPageId=null;}catch{}ibSel='n'+n.id;ibUserPick=true;try{ixMarkRead(n.id);}catch{}render();scrollTo(0,0);
}
// ---- renovação: assinar, pedir mais, recusar ----
function bm64Sign(m){
  const o=m.off,uc=userCoach();if(!uc)return;
  uc.wage=o.w;uc.contractEnd=Math.max(uc.contractEnd??state.year,state.year)+o.y;uc.k32end=uc.contractEnd;uc.k32=Number(o.b);uc.k32t=state.team;
  m.R.res='sign';bm64S().n.contrato.res='sign';
  bm64Ata(m,{stamp:'Renovado',cls:'pos',eff:[['Salário',cash(o.w)+'/mês'],['Contrato até','30/06/'+(uc.contractEnd+1)],['Prémios por títulos',bm64BL(o.b)]],nxt:'No último ano do contrato novo'});
  m.R.stamp='Renovado';m.R.cls='pos';m.R.res='done';m.R.say='«Bem-vindo a mais '+(o.y>1?o.y+' épocas':'uma época')+'.»';m.R.eff=[['Salário',cash(o.w)+'/mês'],['Contrato até','30/06/'+(uc.contractEnd+1)],['Prémios por títulos',bm64BL(o.b)]];
  try{commit('Renovaste até 30/06/'+(uc.contractEnd+1)+': '+cash(o.w)+' por mês.');}catch{}
}
function bm64Refuse(m,why){
  const S=bm64S();S.n.contrato.res='no';S.n.contrato.again=state.today+60*DAY;
  const st=why==='gone'?'Proposta retirada':'Recusaste a proposta';
  bm64Ata(m,{stamp:st,cls:'neg',eff:[],nxt:'A partir de '+bm64D(state.today+60*DAY)});
  m.R.stamp=st;m.R.cls='neg';m.R.res='done';m.R.eff=[];m.R.say=why==='gone'?'«Achamos o pedido exagerado. Retiramos a proposta.»':'«É pena. Falamos mais tarde.»';
  if(why==='gone')ixApply({board:-3});
  try{commit();}catch{}
}
function bm64NegOk(m){
  const ov=document.getElementById('bm64Ov'),g=k=>ov?.querySelector('[data-bm64f="'+k+'"]')?.value;
  const o=m.off,w=Math.max(0,Math.round(Number(g('w'))/50)*50||o.w),y=Number(g('y'))||o.y,b=String(g('b')??o.b),c=bm64Cost(w,y,b);
  m.neg=false;
  if(c<=o.max){Object.assign(o,{w,y,b,fin:true});m.msg='A direção aceitou o teu pedido.';}
  else if(c<=o.max*1.3&&!o.fin){let nw=w,ny=y,nb=b;
    while(bm64Cost(nw,ny,nb)>o.max&&nb!=='1')nb=nb==='1.5'?'1.25':'1';
    while(bm64Cost(nw,ny,nb)>o.max&&ny>o.y0)ny--;
    if(bm64Cost(nw,ny,nb)>o.max)nw=Math.floor(o.max/bm64Cost(1,ny,nb)/50)*50;
    Object.assign(o,{w:Math.max(o.w0,nw),y:ny,b:nb,fin:true});m.msg='Última proposta da direção: não sobe mais.';}
  else bm64Refuse(m,'gone');
}
function bm64Close(quiet){
  const m=BM64.m;
  if(m&&!m.R){const S=bm64S();if(m.prevN)S.n[m.k]=m.prevN;else delete S.n[m.k];if(!m.log.length)S.next=m.prevNext??0;}
  if(m&&m.R?.res==='offer')bm64Refuse(m,'ref');
  BM64.m=null;document.querySelectorAll('#bm64Ov').forEach(x=>x.remove());
  if(!quiet){try{render();}catch(e){console.error(e);}}
}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-bm64]');if(!t||!state)return;
  if(t.disabled)return;
  e.preventDefault();e.stopImmediatePropagation();
  const v=t.dataset.bm64;
  try{
    if(v.startsWith('req:'))return bm64Open(v.slice(4));
    if(v.startsWith('ata:'))return bm64OpenAta(Number(v.slice(4)));
    if(v==='close')return bm64Close();
    const m=BM64.m;if(!m)return bm64Close();
    if(v.startsWith('ans:'))return bm64Ans(Number(v.slice(4)));
    if(v==='sign'){bm64Sign(m);return bm64Draw();}
    if(v==='refuse'){bm64Refuse(m,'ref');return bm64Draw();}
    if(v==='neg'){m.neg=true;m.msg='';return bm64Draw();}
    if(v==='negx'){m.neg=false;return bm64Draw();}
    if(v==='negok'){bm64NegOk(m);try{save();}catch{}return bm64Draw();}
  }catch(err){console.error(err);}
},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.getElementById('bm64Ov')){e.preventDefault();e.stopImmediatePropagation();bm64Close();}},true);
// ---- todos os dias: obras e condições ----
function bm64Note(team,subj,text){if(team!==state.team||unemp())return;try{pushNews({kind:'board',mine:true,team,b40:'',subj,text});}catch(e){console.error(e);}}
function bm64Day(day){
  const S=state.bm64;if(!S)return;
  for(const w of S.w){
    if(w.done)continue;
    if(w.inst>0&&w.nx&&day>=w.nx){const v=Math.round(w.cost/w.n0);postFinance(state,owningClub(w.team),'works',-v,'Obras no pavilhão · prestação '+(w.n0-w.inst+1)+' de '+w.n0);w.inst--;w.nx+=30*DAY;}
    if(!w.fin&&day>=w.end){w.fin=1;
      if(w.k==='pav'){state.arenaCap??={};let cap=0;try{cap=prjArenaCap(w.team);}catch{}const nw=Math.min(6000,cap+w.seats);state.arenaCap[w.team]=nw;
        bm64Note(w.team,'Obras do pavilhão concluídas','A bancada nova está pronta: o pavilhão '+jrDo(w.team)+' passa de '+cap.toLocaleString('pt-PT')+' para '+nw.toLocaleString('pt-PT')+' lugares a partir do próximo jogo em casa.');}
      if(w.k==='treino'){const own=owningClub(w.team);state.facil??={};const f=facilOf(w.team);state.facil[own]=Math.max(f,Math.min(5,w.star));
        bm64Note(w.team,'Obras nas instalações de treino concluídas','As condições de treino '+jrDo(w.team)+' passam a '+state.facil[own]+' estrelas.');}}
    if(w.fin&&!(w.inst>0))w.done=1;
  }
  for(const c of S.c){
    if(c.done)continue;
    if(c.team!==state.team||unemp()){c.done=1;continue;}
    if(c.k==='obj'&&c.due&&day>=c.due){const P=ob47Pos(c.team);if(P?.pos)bm64Eval(c);else c.due=null;}
    if(c.k==='sale'&&day>c.end){c.done=1;bm64Note(c.team,'Verba: a outra metade não entrou','Não houve venda até '+bm64D(c.end)+', por isso a outra metade da verba ('+cash(c.rest)+') não entrou, como ficou na ata.');}
  }
  if(S.w.length>30)S.w=S.w.filter(w=>!w.done).concat(S.w.filter(w=>w.done).slice(-10));
  if(S.c.length>30)S.c=S.c.filter(c=>!c.done).concat(S.c.filter(c=>c.done).slice(-10));
}
function bm64Eval(c,end){
  c.done=1;const P=ob47Pos(c.team),pos=P?.pos,ok=pos!=null&&pos<=c.t;
  ixApply({board:ok?c.ok:-c.fail});
  if(ok&&c.rep){const uc=userCoach();if(uc)uc.rep=Math.min(100,(uc.rep??0)+c.rep);}
  bm64Note(c.team,ok?'Condição cumprida':'Condição falhada','Na reunião de '+bm64D(c.d)+' ficou escrito na ata: '+ob47Lc(c.txt)+'. '+(pos?jrO(c.team,true)+(end?' acabou em ':' está em ')+pos+'.º lugar. ':'')+(ok?'A direção está satisfeita (confiança +'+c.ok+(c.rep?', reputação +'+c.rep:'')+').':'A direção não esquece (confiança −'+c.fail+').'));
}
function bm64Sale(from,to,fee){
  const S=state?.bm64;if(!S||!(fee>0)||from==null||state.team==null)return;
  if(owningClub(from)!==owningClub(state.team)||owningClub(to)===owningClub(state.team))return;
  const c=S.c.find(x=>!x.done&&x.k==='sale'&&x.team===state.team&&state.today<=x.end);if(!c)return;
  c.done=1;const b=trBudgetGet();if(c.req==='salarios')b.wage+=c.rest;else b.transfer+=c.rest;
  bm64Note(c.team,'Venda feita: entrou a outra metade da verba','Como ficou na ata, a venda trouxe a outra metade da verba: mais '+cash(c.rest)+'.');
}
completeTransfer=(prev=>function(p,buyer,fee,...a){const from=p?.team;const r=prev(p,buyer,fee,...a);try{bm64Sale(from,buyer,fee);}catch(e){console.error(e);}return r;})(completeTransfer);
moodDay=(prev=>function(day){prev(day);try{bm64Day(day);}catch(e){console.error(e);}})(moodDay);
advanceSeason=(prev=>function(...a){
  try{const S=state.bm64;if(S)for(const c of S.c){if(c.done)continue;if(c.team!==state.team||unemp()){c.done=1;continue;}if(c.y===state.year&&(c.k==='mais'||c.k==='obj'))bm64Eval(c,1);}}catch(e){console.error(e);}
  return prev(...a);
})(advanceSeason);
// promessa feita na reunião (e não na entrevista): o balanço diz «na reunião com a direção»
ob47EndNews=(prev=>function(O,P){
  const u=ob47S().u;if(!(u?.bm64&&u.team===state.team))return prev(O,P);
  const pn=pushNews;
  pushNews=function(n){try{if(n?.text)n.text=n.text.replace(/Na entrevista /g,'Na reunião com a direção ').replace(/na entrevista/g,'com a direção');}catch{}return pn(n);};
  try{return prev(O,P);}finally{pushNews=pn;}
})(ob47EndNews);
renderView=(prev=>function(){try{bm64Mig();}catch{}return prev();})(renderView);
// Treinador › Meu contrato: contrato assinado com a direção (reunião ou entrevista) mostra a data certa
ct25Contract=(prev=>function(c){
  let h=prev(c);
  try{if(c?.user&&c.k32t===c.team&&c.k32end>state.year)h=h.replace('Contrato de 1 época · renova-se no fim de cada época se a direção quiser','Contrato assinado com a direção até 30/06/'+(c.k32end+1));}catch{}
  return h;
})(ct25Contract);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* ===== V6.64 · Reuniões com a direção ===== */
.bm64-pres{display:flex;gap:10px;align-items:center;padding:2px 0 8px;border-bottom:1px solid #ffffff12}
.bm64-pres small{display:block;color:#aab3c5;font-size:.78rem}
.bm64-pres b.pos{color:#5fd38d}.bm64-pres b.warn{color:#f5a524}.bm64-pres b.neg{color:#ef6b6b}
.bm64-dial{flex:none;width:42px;height:42px;border-radius:50%;background:conic-gradient(#5fd38d calc(var(--v)*1%),#ffffff18 0);display:flex;align-items:center;justify-content:center}
.bm64-dial span{width:32px;height:32px;border-radius:50%;background:#151b28;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:.78rem}
.bm64-req>div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 10px;align-items:center;padding:5px 0;border-bottom:1px solid #ffffff0d}
.bm64-req>div>b{font-size:.88rem}
.bm64-req>div>small{grid-column:1;color:#8a93a6;font-size:.74rem;line-height:1.25}
.bm64-req>div>button{grid-row:1/3;grid-column:2;padding:5px 12px}
.bm64-req>div>button[disabled]{opacity:.35;cursor:default}
.bm64-st{display:inline-block;font-size:.6rem;font-weight:800;letter-spacing:.04em;border-radius:5px;padding:1px 6px;margin-left:4px;vertical-align:1px;text-transform:uppercase}
.bm64-st.ok{background:#5fd38d22;color:#5fd38d}.bm64-st.w{background:#f5a52426;color:#f5a524}.bm64-st.x{background:#ffffff14;color:#8a93a6}
.bm64-cur,.bm64-hist{margin-top:8px}
.bm64-cur h4,.bm64-hist h4{margin:4px 0;font-size:.64rem;letter-spacing:.07em;color:#8a93a6;text-transform:uppercase}
.bm64-cur p{margin:2px 0;font-size:.8rem;color:#ffd56e}
.bm64-hist>div{display:flex;justify-content:space-between;gap:8px;padding:3px 0;font-size:.8rem;border-bottom:1px solid #ffffff0a}
.bm64-hist .pos{color:#5fd38d}.bm64-hist .neg{color:#ef6b6b}.bm64-hist .warn{color:#f5a524}.bm64-hist .gold{color:#ffd56e}
.bm64-ov .iv32-box{display:flex;flex-direction:column;max-height:calc(100vh - 28px);width:min(1180px,96vw,calc((100vh - 370px) * 1.777))}
.bm64-ov .iv32-room{flex:none}
.bm64-ov .bm64-paper{left:4%;bottom:15%;width:21%;background:#f4efe2;color:#2a2418;border-radius:.4cqw;padding:1cqw 1.2cqw;transform:rotate(-3deg);box-shadow:0 .6cqw 1.4cqw #0007;font-size:.95cqw;line-height:1.35;z-index:2}
.bm64-ov .bm64-paper b{display:block;font-size:1.05cqw;text-transform:uppercase;border-bottom:1px solid #2a241833;margin-bottom:.4cqw;padding-bottom:.2cqw}
.bm64-ov .bm64-paper i{font-style:normal;color:#7a1010;font-weight:800}
.bm64-panel{display:grid;grid-template-columns:minmax(0,1fr) 250px;padding:0!important;flex:1 1 auto;min-height:0}
.bm64-qa{padding:12px 16px 14px;min-width:0;min-height:0;overflow:auto}
.bm64-dots{display:flex;gap:6px;align-items:center}.bm64-dots i{width:22px;height:6px;border-radius:3px;background:#ffffff26}.bm64-dots i.done{background:#ffd56e88}.bm64-dots i.on{background:#ffd56e}
.bm64-dots em{font-style:normal;color:#8a93a6;font-size:.75rem;margin-left:6px}
.bm64-prev{margin:6px 0 0;color:#c3cad8;font-style:italic}
.bm64-who{color:#ffd56e;font-weight:800;font-size:.7rem;letter-spacing:.06em;text-transform:uppercase;margin-top:6px}
.bm64-q{margin:2px 0 8px;font-size:1.15rem;color:#fff}
.bm64-ans{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(175px,100%),1fr));gap:8px}
@media (max-height:820px){.bm64-panel{grid-template-columns:minmax(0,1fr) 210px}.bm64-q{font-size:1rem;margin-bottom:6px}.bm64-ans button{padding:7px 9px}}
.bm64-ans button{display:flex;flex-direction:column;gap:3px;text-align:left;padding:9px 11px;border-radius:10px;background:#18202f;border:1px solid #ffffff22;color:#e8ecf3;font:inherit;cursor:pointer}
.bm64-ans button:hover,.bm64-ans button:focus-visible{border-color:#ffd56e;background:#1f2a3d}
.bm64-ans b{color:#ffd56e;text-transform:uppercase;font-size:.76rem;letter-spacing:.05em}.bm64-ans span{font-size:.92rem;line-height:1.3}.bm64-ans small{color:#8a93a6}
.bm64-tip{margin:8px 0 0;padding:6px 10px;border-left:3px solid #5fa8ff;background:#5fa8ff12;border-radius:0 8px 8px 0;color:#cfe0ff;font-size:.86rem}
.bm64-fic{border-left:1px solid #ffffff14;padding:10px 12px;min-height:0;overflow:auto;background:#0c111b;font-size:.84rem}
.bm64-fic h4{margin:0 0 4px;font-size:.68rem;letter-spacing:.07em;color:#ffd56e;text-transform:uppercase}
.bm64-fic>div{display:flex;justify-content:space-between;gap:8px;padding:3px 0;border-bottom:1px solid #ffffff0c}
.bm64-fic>div span{color:#aab3c5}.bm64-fic>div b{text-align:right}.bm64-fic .pos{color:#5fd38d}.bm64-fic .neg{color:#ef6b6b}
.bm64-fic p{margin:6px 0 0;color:#aab3c5;font-size:.76rem}
.bm64-dec{display:flex;gap:14px;align-items:center;margin-top:4px}
.bm64-stamp{flex:none;border:3px solid currentColor;border-radius:10px;padding:6px 12px;font-weight:900;letter-spacing:.07em;text-transform:uppercase;transform:rotate(-4deg);font-size:.92rem}
.bm64-stamp.pos{color:#5fd38d}.bm64-stamp.gold{color:#ffd56e}.bm64-stamp.warn{color:#f5a524}.bm64-stamp.neg{color:#ef6b6b}
.bm64-offs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:8px 0 4px}
.bm64-offs>div{background:#18202f;border:1px solid #ffffff1c;border-radius:10px;padding:6px 10px;display:flex;flex-direction:column;gap:1px}
.bm64-offs small{color:#aab3c5;text-transform:uppercase;font-size:.66rem;letter-spacing:.05em}.bm64-offs b{color:#fff;font-size:.86rem}.bm64-offs span{color:#8a93a6;font-size:.76rem}
.bm64-foot{display:flex;justify-content:flex-end;gap:8px;margin-top:8px}
.bm64-msg{margin:6px 0 0;color:#ffd56e;font-weight:700}
.bm64-neg{display:flex;gap:12px;margin:10px 0 0;flex-wrap:wrap}
.bm64-neg label{display:flex;flex-direction:column;gap:3px;color:#aab3c5;font-size:.78rem}
.bm64-neg input,.bm64-neg select{min-width:150px}
.bm64-whyt{margin:8px 0 2px;color:#ffd56e;font-weight:800;font-size:.68rem;letter-spacing:.06em;text-transform:uppercase}
.bm64-why{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 16px;font-size:.82rem}
.bm64-why li{display:flex;gap:6px;padding:2px 0;border-bottom:1px solid #ffffff0a}
.bm64-why li i{font-style:normal;font-weight:900;width:14px;text-align:center}
.bm64-why .pos{color:#5fd38d}.bm64-why .neg{color:#ef6b6b}.bm64-why .muted{color:#8a93a6}
.bm64-ata table{width:100%;border-collapse:collapse;margin:6px 0}
.bm64-ata td{padding:5px 8px;border-bottom:1px solid #ffffff0c;vertical-align:top}
.bm64-ata td:first-child{color:#aab3c5;width:210px}
.bm64-ata tr.hl td{background:#ffd56e0c}
.bm64-ata .pos{color:#5fd38d}.bm64-ata .neg{color:#ef6b6b}.bm64-ata .warn{color:#f5a524}.bm64-ata .gold{color:#ffd56e}
.bm64-log p{margin:4px 0;font-size:.86rem}.bm64-log b{color:#ffd56e}.bm64-log i{color:#c3cad8}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
