"""V5.41 · Transferências ao jeito do FM (prévia aprovada em `versoes/previa_transferencias.html`).
VENDER (proposta por um jogador teu, na própria mensagem):
- Painel de resposta: à esquerda o que diz o empresário (pelo interesse do jogador, `ofInterest`), o jogador (salário,
  valor, contrato, estatuto) e a resposta do clube; à direita a proposta ponto por ponto (valor, pagamento, data, valores
  adicionais, % da próxima venda, recompra/preferência) com «Proposta anterior» depois de uma contraproposta.
  Botões: Rejeitar proposta · Sugerir termos · Aceitar proposta.
- «Sugerir termos»: valor, pagamento, extra depois de 20 jogos e % da próxima venda; conselho do diretor desportivo e
  paciência do clube. O clube responde no dia seguinte (`of41Reply`): aceita, faz proposta final ou retira-se; a
  mensagem volta a ficar por ler. Enquanto espera, a proposta não bloqueia o «Avançar dia» (`ofOpenIn` sem `o.neg`).
- «Aceitar proposta» já não vende logo: o clube negoceia com o jogador 1 a 3 dias (`o.status='talks'`), com salário
  (`o.cw`) e anos (`o.cy`); quem não quer ir pode ser tentado por um contrato muito bom (como no CM4). No fim sai uma
  notícia: «X certo no Y» (venda feita, com o salário novo) ou «X rejeitou a proposta do Y».
COMPRAR:
- Negociação do contrato num painel grande (`tn41Modal`): empresário e exigências, interesse do jogador, estatutos do
  plantel; Promessas / Termos do contrato (estatuto, salário, prémio de assinatura, 1–4 épocas, prémio por golo ou por
  jogo sem sofrer golos e prémio por jogo oficial, `p.appBonus`); impacto no orçamento, custo total e olheiro.
- «Finalizar acordo» com o empresário de acordo: o jogador pensa 1 a 3 dias (`state.buy41`), notícia «X vai pensar na
  proposta» e depois «X aceita e é reforço do …» ou «X recusa o …» (com o motivo; pode voltar a tentar numa semana)."""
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
// ===== V5.41 · Transferências ao jeito do FM =====
OF_STATUS.talks='Em conversações com o jogador';
const F41={force:null,sug:null,exec:false,bn:null};
const PAY41={now:'De uma só vez',p3:'3 prestações mensais',p6:'6 prestações mensais'};
const PAYF41={now:1,p3:.95,p6:.9};
function of41Lc(t){t=String(t??'');return t.charAt(0).toLowerCase()+t.slice(1);}
function of41Art(id){try{return r40Art(id);}catch{return 'o '+club(id);}}
function of41Ao(id){try{return (jrFem(id)?'à ':'ao ')+club(id);}catch{return 'ao '+club(id);}}
function of41Cap(t){t=String(t??'');return t.charAt(0).toUpperCase()+t.slice(1);}
function of41W(v){return Math.round(v??0).toLocaleString('pt-PT')+' €/mês';}
function of41Terms(o){return {fee:o.fee,pay:o.pay||'now',add:o.addon?.amount??0,sell:o.sellOn??0};}
function of41Cost(t,p){return t.fee*(PAYF41[t.pay]??1)+(t.add||0)*.5+(p?price(p):0)*(t.sell||0)/100*.4;}
function of41Max(o,p){if(o.cmax41==null)o.cmax41=Math.round(of41Cost({...of41Terms(o),fee:Math.max(o.maxPay??o.fee,o.fee)},p));return o.cmax41;}
function of41Sum(t){return cash(t.fee)+(t.pay&&t.pay!=='now'?' em '+PAY41[t.pay].toLowerCase():' de uma só vez')+(t.add?', mais '+cash(t.add)+' depois de 20 jogos oficiais':'')+(t.sell?', '+t.sell+'% da próxima venda':'');}
function of41Talks(pid,except){return ofIn().find(x=>x.pid===pid&&x!==except&&x.status==='talks')??null;}
function of41Face(p){let src=null;try{src=playerFoto(p);}catch{}return src?'<img class="o41-face img" src="'+src+'" alt="">':'<span class="o41-face"></span>';}
function of41Pl(p,chip,sub){
  return '<div class="o41-pl">'+of41Face(p)+'<div><b>'+playerLink(p)+'</b><small>'+(sub??(esc(roles[p.role]??'')+' · '+(p.age??'—')+' anos · '+esc(club(p.team))))+'</small></div>'+(chip??'')+'</div>';
}
function of41Row(lab,val,cls,small){return '<div class="o41-row"><span>'+lab+(small?'<small>'+small+'</small>':'')+'</span><div class="o41-val'+(cls?' '+cls:'')+'">'+val+'</div></div>';}
function of41Sec(t,extra){return '<div class="o41-sec"><b>'+t+'</b>'+(extra??'')+'</div>';}
function of41Fix(t,id){
  t=String(t??'');
  try{const c=club(id),a=of41Art(id);
    for(const pre of ['O ','o ']){const k=pre+c;let i=t.indexOf(k);
      while(i>=0){if(i===0||t[i-1]===' '){const r=i===0&&pre==='O '?of41Cap(a):a;t=t.slice(0,i)+r+t.slice(i+k.length);i=t.indexOf(k,i+r.length);}else i=t.indexOf(k,i+1);}}
  }catch{}
  return t;
}
function of41Agent(o){
  const it=ofInterest(o),T=of41Art(o.suitor),pro=it.pro.map(x=>of41Fix(of41Lc(x),o.suitor)),con=it.con.map(x=>of41Fix(of41Lc(x),o.suitor));
  let q;
  if(it.lvl==='yes')q='O meu cliente está interessado em mudar-se para '+T+(pro[0]?': '+pro[0]+(pro[1]?' e '+pro[1]:''):'')+'. Gostava que o deixasses ir.';
  else if(it.lvl==='maybe')q='O meu cliente admite sair'+(pro[0]?' ('+pro[0]+')':'')+(con[0]?', mas '+con[0]:'')+'. Vai depender do contrato que '+T+' lhe oferecer.';
  else q='O meu cliente não está interessado em mudar-se para '+T+(con[0]?': '+con[0]+(con[1]?' e '+con[1]:''):'')+'. Só pensaria nisso com um contrato muito bom.';
  return {it,q};
}
function of41Ag(title,text,cls){return '<div class="o41-ag'+(cls?' '+cls:'')+'"><small>'+title+'</small><p>'+esc(text)+'</p></div>';}
function of41Left(o,p){
  const {it,q}=of41Agent(o),T=of41Art(o.suitor);
  const n=ofIn().filter(x=>x.pid===o.pid&&(x.status==='open'||x.status==='final'||x.status==='talks')).length;
  let st='';try{st=ST_ROLES[stOf(p)]??'';}catch{}
  return '<div class="o41-card"><h4>Responder à proposta d'+esc(T)+'</h4>'+
    of41Ag('O que diz o empresário','«'+q+'»',it.lvl==='no'?'red':'')+
    (o.resp41?of41Ag('Resposta d'+T,o.resp41,o.status==='final'?'red':'ok'):'')+
    of41Pl(p,'<span class="o41-chip">'+starRow(starsFromRating(p.rating))+'</span>')+
    '<div class="o41-kv"><div><small>Salário</small><b>'+of41W(p.wage)+'</b></div><div><small>Valor de mercado</small><b class="g">'+cash(price(p))+'</b></div>'+
    '<div><small>Contrato</small><b>'+(p.contractEnd!=null?'até 30/06/'+(p.contractEnd+1):'—')+'</b></div><div><small>Estatuto</small><b>'+esc(st||'—')+'</b></div></div>'+
    '<div class="o41-chips"><span class="o41-chip">'+esc(TR_STATUS[p.tStatus]&&p.tStatus!=='none'?TR_STATUS[p.tStatus]:'Não está na lista de transferências')+'</span>'+
    '<span class="o41-chip y">'+(n===1?'1 proposta por ele':n+' propostas por ele')+'</span><span class="o41-chip '+(it.lvl==='yes'?'gr':it.lvl==='no'?'r':'y')+'">'+esc(it.label)+'</span></div>'+
    '<p class="o41-hint">'+(o.status==='final'?'É uma proposta final: se pedires mais, '+esc(T)+' retira-se.':'Podes aceitar, recusar ou sugerir outros termos. Se aceitares, '+esc(T)+' ainda tem de chegar a acordo com o jogador.')+'</p></div>';
}
function of41View(o,p,t,cur){
  const young=(p.age??30)<=23;
  let h=of41Row('Valor da transferência',cash(t.fee),'g')+of41Row('Pagamento',PAY41[t.pay]??PAY41.now)+of41Row('Data da transferência','Imediata')+
    of41Sec('Valores adicionais')+(t.add?of41Row('Depois de 20 jogos oficiais',cash(t.add)):'<div class="o41-row"><span class="o41-none">Nenhum</span></div>')+
    of41Sec('Cláusulas')+of41Row('Percentagem da próxima venda',t.sell?t.sell+'%':'—','','O teu clube recebe uma parte se '+esc(of41Art(o.suitor))+' o vender');
  if(cur){
    h+=of41Row('Cláusula de recompra',young?'<label class="o41-chk"><input type="checkbox" id="ofBB'+o.id+'"> Incluir</label>':'—','',young?cash(trRound(o.fee*1.75))+' até ao fim da próxima época · o clube paga 10% menos':'Só para jogadores até 23 anos')+
      of41Row('Direito de preferência',young?'<label class="o41-chk"><input type="checkbox" id="ofFO'+o.id+'"> Incluir</label>':'—','',young?'Podes igualar qualquer venda futura dele · o clube paga 5% menos':'Só para jogadores até 23 anos');
  }
  return h;
}
function of41Panel(o){
  const p=state.players[o.pid],T=of41Art(o.suitor),other=of41Talks(o.pid,o);
  const tabs=o.prev41?'<div class="o41-tabs"><button type="button" class="on" data-o41-tab="cur">Proposta atual</button><button type="button" data-o41-tab="prev">Proposta anterior</button></div>':'<div class="o41-tabs"><span class="on">Proposta atual</span></div>';
  const right='<div class="o41-card">'+tabs+'<div class="o41-pane on" data-pane="cur">'+of41View(o,p,of41Terms(o),true)+'</div>'+
    (o.prev41?'<div class="o41-pane" data-pane="prev">'+of41View(o,p,o.prev41,false)+'</div>':'')+
    '<div class="o41-acts"><span class="o41-sp">Valor de mercado: '+cash(price(p))+'</span><button type="button" class="o41-btn red" data-of="refuse" data-id="'+o.id+'">Rejeitar proposta</button>'+
    '<button type="button" class="o41-btn" data-of41-sug="'+o.id+'">Sugerir termos</button>'+
    (other?'<span class="o41-chip y">Em conversações com '+esc(club(other.suitor))+'</span>':'<button type="button" class="o41-btn gold" data-ib-watch="1" data-of="accept" data-id="'+o.id+'">✓ Aceitar proposta</button>')+'</div></div>';
  return '<div class="o41"><div class="o41-resp">'+of41Left(o,p)+right+'</div></div>';
}
function of41SugPanel(o){
  const p=state.players[o.pid],T=of41Art(o.suitor),cur=of41Terms(o),cmax=of41Max(o,p),r=cmax/Math.max(1,of41Cost(cur,p));
  const lim=Math.round(((o.maxPay??o.fee)*(.97+trHash(o.id,61)*.08))/1000)*1000;
  const adv=(r>=1.2?of41Cap(T)+' está mesmo interessado.':r>=1.08?of41Cap(T)+' ainda tem alguma margem.':of41Cap(T)+' não deve subir muito.')+' Acima de '+cash(Math.max(lim,o.fee))+' é provável que desista.'+(o.status==='final'?' Atenção: é uma proposta final, se pedires mais retira-se.':' Uma percentagem da próxima venda costuma ser aceite sem problemas.');
  const pat=Math.max(0,Math.min(100,o.pat41??100));
  const def=Math.max(p.askPrice??0,trRound(o.fee*1.15));
  const sel=(id,opts,curv)=>'<select id="'+id+'">'+opts.map(([k,l])=>'<option value="'+k+'"'+(String(curv)===String(k)?' selected':'')+'>'+esc(l)+'</option>').join('')+'</select>';
  const num=(id,v,step,suf)=>'<div class="o41-ctl"><button type="button" data-n41-step="'+id+'" data-d="-'+step+'">−</button><input id="'+id+'" type="number" min="0" step="'+step+'" value="'+v+'"><span>'+suf+'</span><button type="button" data-n41-step="'+id+'" data-d="'+step+'">+</button></div>';
  const left='<div class="o41-card"><h4>A tua contraproposta</h4>'+of41Ag('Conselho do diretor desportivo','«'+adv+'»')+
    '<div class="o41-kv"><div><small>Proposta deles</small><b>'+cash(o.fee)+'</b></div><div><small>'+(p.askPrice?'Preço que pedes':'Valor de mercado')+'</small><b class="g">'+cash(p.askPrice||price(p))+'</b></div></div>'+
    '<p class="o41-lab">Paciência d'+esc(T)+'</p><div class="o41-bar"><i style="width:'+pat+'%"></i></div>'+
    '<p class="o41-hint">O clube responde amanhã. Enquanto isso, a proposta fica «Em negociação».</p></div>';
  const right='<div class="o41-card"><div class="o41-tabs"><span class="on">Os teus termos</span></div>'+
    '<div class="o41-row"><span>Valor da transferência</span>'+num('of41Fee',def,1000,'€')+'</div>'+
    '<div class="o41-row"><span>Pagamento</span><div class="o41-ctl">'+sel('of41Pay',Object.entries(PAY41),cur.pay)+'</div></div>'+
    of41Row('Data da transferência','Imediata')+
    of41Sec('Valores adicionais')+'<div class="o41-row"><span>Depois de 20 jogos oficiais<small>Pago pel'+esc(T)+' quando ele fizer 20 jogos oficiais</small></span>'+num('of41Add',cur.add||0,1000,'€')+'</div>'+
    of41Sec('Cláusulas')+'<div class="o41-row"><span>Percentagem da próxima venda</span><div class="o41-ctl">'+sel('of41Sell',[[0,'Nenhuma'],[10,'10%'],[15,'15%'],[20,'20%'],[25,'25%'],[30,'30%']],cur.sell||0)+'</div></div>'+
    '<p class="o41-hint">A cláusula de recompra e o direito de preferência escolhem-se ao aceitar a proposta.</p>'+
    '<div class="o41-acts"><button type="button" class="o41-btn" data-of41-cancel="1">Cancelar</button><button type="button" class="o41-btn gold" data-of41-send="'+o.id+'">Enviar contraproposta</button></div></div>';
  return '<div class="o41"><div class="o41-resp">'+left+right+'</div></div>';
}
function of41NegPanel(o){
  const p=state.players[o.pid],T=of41Art(o.suitor),t=o.sug41;
  return '<div class="o41"><p class="o41-p">Enviaste uma contraproposta '+esc(of41Ao(o.suitor))+': <b>'+esc(of41Sum(t))+'</b>. '+esc(of41Cap(T))+' responde amanhã.</p>'+
    '<div class="o41-two"><div class="o41-card"><h4>'+esc(p.name)+'</h4>'+of41Pl(p,'<span class="o41-chip y">Em negociação</span>')+'<p class="o41-hint">Enquanto o clube pensa, a proposta não precisa de resposta tua.</p></div>'+
    '<div class="o41-card"><h4>Proposta atual d'+esc(T)+'</h4>'+of41View(o,p,of41Terms(o),false)+'</div></div></div>';
}
function of41TalksPanel(o){
  const p=state.players[o.pid],T=of41Art(o.suitor),{it}=of41Agent(o),pr=Math.round((o.prob41??.5)*100);
  const chips=[];
  if(o.cw>(o.w0??p.wage??0))chips.push('<span class="o41-chip gr">+ Salário que '+esc(T)+' oferece: '+of41W(o.cw)+'</span>');
  for(const x of it.pro.slice(0,3))chips.push('<span class="o41-chip gr">+ '+esc(of41Cap(of41Fix(x,o.suitor)))+'</span>');
  for(const x of it.con.slice(0,3))chips.push('<span class="o41-chip r">− '+esc(of41Cap(of41Fix(x,o.suitor)))+'</span>');
  if(o.cw<(o.w0??0))chips.push('<span class="o41-chip r">− Ganharia menos do que ganha agora</span>');
  const say=pr>=75?'Está tudo bem encaminhado.':pr>=50?'Deve aceitar, mas ainda está a pensar.':pr>=25?'Vai ser difícil. Só um contrato muito bom o convence.':'Não me parece que aceite.';
  const t=of41Terms(o);
  return '<div class="o41"><p class="o41-p">Aceitaste a proposta de <b>'+cash(o.fee)+'</b>. '+esc(of41Cap(T))+' está agora a negociar o contrato com '+esc(p.name)+'. A decisão do jogador chega nos próximos dias.</p>'+
    '<div class="o41-tl"><div class="ok"><b>Proposta aceite</b><small>'+shortDate(o.talkDay??state.today)+' · '+esc(of41Sum(t))+'</small></div><div class="now"><b>Conversações com o jogador</b><small>'+esc(of41Cap(T))+' oferece '+of41W(o.cw)+' por '+(o.cy===1?'1 época':o.cy+' épocas')+'</small></div><div><b>Decisão de '+esc(p.name)+'</b><small>Aceita ou recusa · sai notícia</small></div></div>'+
    '<div class="o41-two"><div class="o41-card"><h4>'+esc(p.name)+'</h4>'+of41Pl(p,'<span class="o41-chip y">Em conversações com '+esc(club(o.suitor))+'</span>')+
    '<p class="o41-hint">Enquanto decide, continua a treinar e a jogar pel'+esc(of41Art(state.team))+'. Se não quiser ir, fica no clube — mas percebe que o querias vender.</p></div>'+
    '<div class="o41-card"><h4>O que pesa na decisão</h4><div class="o41-chips">'+chips.join('')+'</div><p class="o41-lab">Probabilidade estimada pelo empresário</p><div class="o41-bar"><i style="width:'+pr+'%"></i></div><p class="o41-hint">«'+say+'»</p></div></div></div>';
}
newsButtons=(prev=>function(n){
  try{if(n?.ofLink){const o=ofFor(n),p=o&&state.players[o.pid];
    if(o&&p&&p.team===state.team){
      if(o.status==='talks')return of41TalksPanel(o);
      if((o.status==='open'||o.status==='final')&&o.neg&&o.sug41)return of41NegPanel(o);
      if(o.status==='open'||o.status==='final')return F41.sug===o.id?of41SugPanel(o):of41Panel(o);
    }}}catch(e){console.error(e);}
  return prev(n);
})(newsButtons);
// a proposta à espera da resposta do clube não bloqueia o dia
ofOpenIn=(prev=>function(){return prev().filter(o=>!o.neg);})(ofOpenIn);
r40Outcome=(prev=>function(n){try{if(n?.ofLink){const o=ofFor(n);if(o&&(o.status==='talks'||((o.status==='open'||o.status==='final')&&o.neg)))return null;}}catch{}return prev(n);})(r40Outcome);
trOfferNews=(prev=>function(p,...a){try{if(p&&ofIn().some(o=>o.pid===p.id&&o.status==='talks'))return;}catch{}return prev(p,...a);})(trOfferNews);
// ---------- contraproposta (o clube responde no dia seguinte) ----------
function of41Send(o){
  const p=state.players[o.pid];if(!p)return '';
  const t={fee:trRound(Number($('of41Fee')?.value)||0),pay:$('of41Pay')?.value||'now',add:trRound(Number($('of41Add')?.value)||0),sell:Number($('of41Sell')?.value)||0};
  if(!PAY41[t.pay])t.pay='now';
  of41Max(o,p);
  if(of41Cost(t,p)<=of41Cost(of41Terms(o),p)+1)return 'Os teus termos têm de ser melhores do que a proposta atual.';
  o.sug41={...t,day:state.today};o.neg=true;o.expires=Math.max(o.expires??0,state.today+8*DAY);
  o.log.push('Pediste '+of41Sum(t));F41.sug=null;
  return 'Contraproposta enviada. '+of41Cap(of41Art(o.suitor))+' responde amanhã.';
}
function of41Reply(o){
  const p=state.players[o.pid],t=o.sug41;o.neg=false;o.sug41=null;if(!p||!t)return;
  const T=of41Art(o.suitor),A=of41Cap(T),cur=of41Terms(o),cmax=of41Max(o,p),c=of41Cost(t,p);
  o.pat41=(o.pat41??100)-(28+Math.round(Math.random()*20));
  o.expires=state.today+7*DAY;
  try{const n=ibOfferNews(o);if(n)state.newsRead=(state.newsRead??[]).filter(x=>x!==n.id);}catch{}
  const set=x=>{o.prev41=cur;o.fee=x.fee;o.pay=x.pay;o.addon=x.add?{amount:x.add,games:20}:null;o.sellOn=x.sell||0;};
  if(o.status==='final'){o.status='withdrawn';o.log.push('Retirada: era uma proposta final e pediste mais');return;}
  if(c<=cmax){set(t);o.log.push('Aceite pelo clube: '+of41Sum(t));o.resp41=A+' aceita os teus termos: '+of41Sum(t)+'. Agora só falta aceitares a proposta.';return;}
  if(o.pat41>0&&cmax>of41Cost(cur,p)*1.01){
    const feeFor=x=>trRound((cmax-(x.add||0)*.5-price(p)*(x.sell||0)/100*.4)/(PAYF41[x.pay]??1)-125);
    let x={...t,fee:feeFor(t)};
    if(x.fee<cur.fee)x={...cur,fee:feeFor(cur)};
    if(x.fee>cur.fee){set(x);o.status='final';o.log.push('Proposta final: '+of41Sum(x));
      o.resp41=A+' não chega aos teus termos, mas faz uma proposta final: '+of41Sum(x)+'. Se pedires mais, retira-se.';return;}
  }
  o.status='withdrawn';o.log.push('Retirada: '+T+' achou os teus termos demasiado altos');
}
// ---------- aceitar: o clube negoceia com o jogador 1 a 3 dias ----------
ofAccept=(prev=>function(o){
  if(F41.force===o.id)return prev(o);
  const p=state.players[o.pid];
  if(!p||p.team!==state.team)return 'O jogador já não está no clube.';
  if(!windowOpen())return 'O mercado está fechado: a venda só pode ser feita na próxima janela.';
  if(!canRelease(p))return 'Não podes vender agora: o plantel ficaria curto nesta posição.';
  if(trBal(o.suitor)<o.fee){o.status='withdrawn';o.log.push('Retirada: o clube já não tem dinheiro');return of41Cap(of41Art(o.suitor))+' já não tem dinheiro para pagar e retirou a proposta.';}
  const ot=of41Talks(o.pid,o);if(ot)return p.name+' já está em conversações com '+club(ot.suitor)+'.';
  const it=ofInterest(o);
  let fair=0;try{fair=clubFairWage(p,o.suitor,trExpectedRole(p,o.suitor));}catch{}
  const w0=p.wage||trBaseWage(p);
  const prem=it.lvl==='no'?1.2+Math.random()*.25:it.lvl==='maybe'?1.08+Math.random()*.12:1+Math.random()*.08;
  const want=Math.max(fair||0,w0*1.05)*prem,cap=Math.max((fair||w0)*1.6,600);
  o.w0=w0;o.cw=Math.min(WAGE_MAX,Math.round(Math.min(want,cap)/50)*50);
  o.cy=(p.age??25)>=32?1:(p.age??25)>=28?2:3;
  const tempt=Math.max(-5,Math.min(20,(o.cw/Math.max(1,w0)-1)*35));
  o.prob41=Math.max(.06,Math.min(.95,.5+(it.s+tempt)/45));
  o.acc={bb:Boolean(document.getElementById('ofBB'+o.id)?.checked),fo:Boolean(document.getElementById('ofFO'+o.id)?.checked)};
  o.status='talks';o.talkDay=state.today;o.talkEnd=state.today+(1+Math.floor(Math.random()*3))*DAY;
  o.log.push('Aceitaste '+cash(o.fee)+' · conversações com o jogador');F41.sug=null;
  return 'Aceitaste a proposta d'+of41Art(o.suitor)+'. Agora '+of41Art(o.suitor)+' negoceia o contrato com '+p.name+': a decisão chega dentro de 1 a 3 dias.';
})(ofAccept);
function of41Decide(o){
  const p=state.players[o.pid],S=o.suitor;
  const out=why=>{o.status='withdrawn';o.log.push('Retirada: '+why);};
  if(!p||p.team!==state.team)return out('o jogador já não está no clube');
  if(trBal(S)<o.fee)return out(of41Art(S)+' ficou sem dinheiro para pagar');
  if(!canRelease(p))return out('o teu plantel ficaria curto nesta posição');
  if(Math.random()<(o.prob41??.5)){
    const box=document.createElement('div');box.hidden=true;
    box.innerHTML=(o.acc?.bb?'<input type="checkbox" id="ofBB'+o.id+'" checked>':'')+(o.acc?.fo?'<input type="checkbox" id="ofFO'+o.id+'" checked>':'');
    for(const id of ['ofBB'+o.id,'ofFO'+o.id])document.getElementById(id)?.remove();
    document.body.append(box);
    const wo=windowOpen,oi=ofInterest;
    F41.force=o.id;windowOpen=()=>true;ofInterest=function(x){const r=oi(x);return x===o?{...r,lvl:'yes'}:r;};
    try{ofAccept(o);}finally{F41.force=null;windowOpen=wo;ofInterest=oi;box.remove();}
    if(o.status==='accepted'){o.t41='yes';if(o.cw)p.wage=o.cw;p.contractEnd=state.year+(o.cy||2)-1;
      if(o.sellOn>0&&owningClub(p.team)!==owningClub(state.team))p.sellOn={club:owningClub(state.team),pct:o.sellOn};}
    return;
  }
  const it=ofInterest(o);
  o.status='playerNo';o.t41='no';o.no41=it.con[0]?of41Fix(it.con[0],S):(o.cw<(o.w0??0)?'ganharia menos do que ganha agora':null);o.lvl41=it.lvl;
  o.log.push(p.name+' recusou o contrato d'+of41Art(S));
  if(it.lvl!=='yes')moodShift(p,{unrest:5});
}
function of41Day(day){
  for(const o of ofIn()){
    try{
      if(o.neg&&o.sug41&&day>o.sug41.day&&(o.status==='open'||o.status==='final'))of41Reply(o);
      else if(o.status==='talks'&&day>=(o.talkEnd??0))of41Decide(o);
    }catch(e){console.error(e);}
  }
}
// notícias do desfecho
r40Build=(prev=>function(n,out){
  try{if(n?.ofLink){const o=ofFor(n);if(o&&o.t41){
    const p=state.players[o.pid],P=p?.name??'O jogador',T=of41Art(o.suitor),M=of41Art(state.team),R={kind:'transfer',team:o.suitor,pid:o.pid};
    if(o.t41==='yes'&&o.status==='accepted'){
      const r=(o.cw??0)/Math.max(1,o.w0??o.cw??1);
      const cmp=r>=1.9?' — o dobro do que ganhava n'+M:r>=1.15?' — mais '+Math.round((r-1)*100)+'% do que ganhava n'+M:r<.95?' — menos do que ganhava n'+M:'';
      const paid=o.pay&&o.pay!=='now'?' em '+PAY41[o.pay].toLowerCase()+'. A transferência está concluída e a primeira prestação entra hoje nas contas do clube.':' de uma só vez. A transferência está concluída e o dinheiro entra hoje nas contas do clube.';
      return {...R,subj:P+' certo n'+T,body:P+' chegou a acordo com '+T+' e assina até 30/06/'+((p?.contractEnd??state.year)+1)+', com um salário de '+of41W(o.cw)+cmp+'. '+of41Cap(T)+' paga '+cash(o.fee)+paid+(o.addon?' Mais '+cash(o.addon.amount)+' quando ele fizer '+o.addon.games+' jogos oficiais.':'')};
    }
    if(o.t41==='no'&&o.status==='playerNo')
      return {...R,subj:P+' rejeitou a proposta d'+T,body:P+' não quis trocar '+M+' pel'+T+(o.no41?' ('+of41Lc(o.no41)+')':'')+', apesar do contrato que lhe ofereceram: '+of41W(o.cw)+'. O negócio caiu.'+(o.lvl41!=='yes'?' Continua no plantel, mas percebeu que estavas disposto a vendê-lo.':' Continua no plantel.')};
  }}}catch(e){console.error(e);}
  return prev(n,out);
})(r40Build);
// ---------- COMPRAR: o jogador pensa 1 a 3 dias ----------
function b41List(){return state.buy41??=[];}
function b41Of(pid){return b41List().find(x=>x.pid===pid)??null;}
trStart=(prev=>function(p){if(p&&state&&b41Of(p.id))return message(p.name+' está a pensar na tua proposta: a resposta chega nos próximos dias.');return prev(p);})(trStart);
function b41Until(n){return (n.pre||n.offer?.date==='fim'?state.year+1:state.year)+(n.terms?.years??1);}
trFinalize=(prev=>function(n){
  if(F41.exec)return prev(n);
  const p=state.players[n.pid];if(!p||!n.terms)return prev(n);
  const c=JSON.parse(JSON.stringify({...n,msg:'',msgKind:''})),t=n.terms;
  b41List().push({pid:p.id,seller:p.team,day:state.today,until:state.today+(1+Math.floor(Math.random()*3))*DAY,n:c});
  try{const oo=ofOut().find(x=>x.pid===n.pid&&x.open);if(oo){oo.status='Em conversações com o jogador';oo.log.push('Acordo com o empresário · o jogador vai pensar');}}catch{}
  const subj=p.name+' vai pensar na proposta';
  pushNews({kind:'transfer',mine:true,team:clubs[p.team]&&p.team!==freeAgent?p.team:state.team,pid:p.id,subj,b40:'',
    text:subj+'. O empresário levou-lhe o contrato: '+of41W(t.wage)+' até 30/06/'+b41Until(n)+', com o estatuto de '+(TR_ROLE[t.role]??'').toLowerCase()+'. A resposta chega dentro de 1 a 3 dias.'});
  return 'Acordo com o empresário. '+p.name+' vai pensar na proposta: a resposta chega dentro de 1 a 3 dias.';
})(trFinalize);
function b41Decide(x){
  const p=state.players[x.pid],n=x.n,t=n?.terms;if(!p||!t)return;
  const me=state.team,S=x.seller,free=S===freeAgent||!clubs[S];
  const later=n.pre||n.offer?.date==='fim',fee=n.pre?0:(n.offer?.fee??0);
  const up=later?0:(n.offer?.pay==='p6'?trRound(fee/6):n.offer?.pay==='p3'?trRound(fee/3):fee);
  const oo=(()=>{try{return ofOut().find(y=>y.pid===x.pid&&y.open);}catch{return null;}})();
  let fail=null;
  if(p.retired||p.team!==S)fail=p.name+' já assinou por outro clube.';
  else if(p.preAgreed!=null&&p.preAgreed!==me)fail=p.name+' já tem acordo com outro clube.';
  else if(!later&&squad().filter(q=>!q.retired).length>=SQUAD_MAX)fail='O plantel ficou completo entretanto: já tens '+SQUAD_MAX+' jogadores na equipa A.';
  else if(up>trBal(me))fail='O clube já não tem saldo para pagar '+cash(up)+'.';
  if(fail){
    if(oo){oo.open=false;oo.status='Sem efeito';oo.log.push(fail);}
    const subj='O acordo por '+p.name+' ficou sem efeito';
    pushNews({kind:'transfer',mine:true,team:free?me:S,pid:p.id,subj,b40:'',text:subj+'. '+fail});return;
  }
  const val=t.wage+(t.sign||0)/(12*Math.max(1,t.years))+(t.gb||0)*1.2+(t.app||0)*3,ratio=val/Math.max(1,n.demand||t.wage);
  let P=.8+(ratio-1)*.8;if(n.fav)P+=.12;if(n.block)P-=.25;P=Math.max(.35,Math.min(.97,P));
  if(Math.random()<P){
    F41.exec=true;F41.bn=x;
    try{trFinalize(n);}finally{F41.exec=false;F41.bn=null;}
    p.appBonus=t.app||0;p.apSeen=p.gamesPlayed??0;
    return;
  }
  (state.trCool??={})[p.id]=state.today+7*DAY;
  if(oo){oo.open=false;oo.status='O jogador recusou';oo.log.push(p.name+' recusou o contrato');}
  const why=n.block?'O jogador '+n.block.reason+'.':ratio<1.05?'O jogador achou o salário baixo para o que pedia e preferiu esperar por outras propostas.':free?'Preferiu esperar por outras propostas.':'Decidiu continuar n'+of41Art(S)+'.';
  const subj=p.name+' recusa '+of41Art(me);
  pushNews({kind:'transfer',mine:true,team:free?me:S,pid:p.id,subj,b40:'',
    text:subj+'. '+why+(fee&&!free?' O acordo com '+of41Art(S)+' fica sem efeito.':'')+' O empresário diz que ainda há margem: podes voltar a tentar daqui a uma semana.'});
}
function b41Day(day){
  for(const x of [...b41List()]){
    if(day<x.until)continue;
    state.buy41=b41List().filter(y=>y!==x);
    try{b41Decide(x);}catch(e){console.error(e);}
  }
}
// notícias: venda feita depois das conversações (sai a notícia «certo no») e reforço que aceitou
pushNews=(prev=>function(item){
  try{
    if(F41.force!=null&&/^Oficial: /.test(item?.text??''))return null;
    if(F41.exec&&F41.bn&&item&&/^(Oficial: |Acordo fechado: |Pré-contrato assinado: )/.test(item.text??'')){
      const x=F41.bn,n=x.n,t=n.terms,p=state.players[x.pid],me=state.team,S=x.seller,free=S===freeAgent||!clubs[S];
      const later=n.pre||n.offer?.date==='fim',fee=n.pre?0:(n.offer?.fee??0);
      const until=later?b41Until(n):(p.contractEnd??state.year)+1;
      const prom=t.role==='chave'?', com a promessa de ser peça-chave':t.role==='titular'?', com a promessa de ser titular':t.role==='rotacao'?', com a promessa de jogar com regularidade':'';
      const subj=n.pre?p.name+' aceita o pré-contrato e chega no fim da época':later?p.name+' aceita e chega no fim da época':p.name+' aceita e é reforço d'+of41Art(me);
      let body=nb40Who(p)+' aceitou o contrato: '+of41W(t.wage)+' até 30/06/'+until+prom+'.';
      if(fee&&!free)body+=' '+of41Cap(of41Art(me))+' paga '+cash(fee)+' '+of41Ao(S)+'.';
      else if(n.pre)body+=' É um pré-contrato: '+of41Art(S)+' não recebe nada'+(p.age<23?' além da compensação de formação':'')+'.';
      body+=later?' Muda-se no fim da época.':' Já pode ser utilizado no próximo jogo.';
      return prev({...item,subj,text:subj+'. '+body,b40:''});
    }
  }catch(e){console.error(e);}
  return prev(item);
})(pushNews);
// prémio por jogo oficial
trTermsRespond=(prev=>function(n){const t=n.terms,w=t?.wage;if(!t)return prev(n);t.wage=w+Math.round((t.app||0)*3);try{return prev(n);}finally{t.wage=w;}})(trTermsRespond);
function app41Day(){
  if(!state?.players)return;let amount=0;const who=[];
  for(const p of squad()){
    if(p.retired||!p.appBonus)continue;const g=p.gamesPlayed??0;
    if(p.apSeen==null||g<p.apSeen){p.apSeen=g;continue;}
    const d=g-p.apSeen;if(d>0){amount+=d*p.appBonus;who.push(p.name+' ('+d+')');}p.apSeen=g;
  }
  if(amount>0)postFinance(state,owningClub(state.team),'playerDeal',-amount,'Prémios por jogo · '+who.join(', '));
}
moodDay=(prev=>function(day){prev(day);try{of41Day(day);b41Day(day);app41Day();}catch(e){console.error(e);}})(moodDay);
// ---------- painel da negociação do contrato ----------
function tn41Budget(w,s,y){
  const n=tnOpen,p=state.players[n?.pid];
  let cur=0,lim=0,left=0;try{cur=trWageTotal()-(p&&p.team===state.team?p.wage??0:0);lim=trBudgetGet().wage;left=trBudgetLeft();}catch{}
  const fee=n?.pre?0:(n?.offer?.fee??0);
  return {after:cur+w,lim,fee,left,per:w*12,tot:w*12*y+s};
}
function tn41Live(){
  const n=tnOpen;if(!n)return;
  const w=Math.max(0,Number($('tnWage')?.value)||0),s=Math.max(0,Number($('tnSign')?.value)||0),y=Number($('tnYears')?.value)||1;
  const b=tn41Budget(w,s,y),set=(id,v)=>{const e=document.getElementById(id);if(e)e.textContent=v;};
  set('tn41Wage',b.after.toLocaleString('pt-PT')+' € / '+b.lim.toLocaleString('pt-PT')+' € por mês');
  const bar=document.getElementById('tn41WageBar');if(bar){bar.style.width=Math.min(100,Math.round(b.after/Math.max(1,b.lim)*100))+'%';bar.className=b.after>b.lim?'r':'';}
  set('tn41WageNote',b.after>b.lim?'Passa o limite salarial: a direção não deixa.':'Fica dentro do limite salarial.');
  set('tn41Per',cash(b.per));set('tn41Tot',cash(b.tot));set('tn41TotL',y+(y===1?' época':' épocas')+(s?' + prémio':''));
}
function tn41Modal(n,p){
  const t=n.terms,me=state.team,S=p.team,free=S===freeAgent||!clubs[S],later=n.pre||n.offer?.date==='fim',fee=n.pre?0:(n.offer?.fee??0);
  if(!n.t041)n.t041={...t};
  const base=later?state.year+1:state.year;
  const sel=(id,opts,cur)=>'<select id="'+id+'">'+opts.map(([k,l])=>'<option value="'+k+'"'+(String(cur)===String(k)?' selected':'')+'>'+esc(l)+'</option>').join('')+'</select>';
  const num=(id,v,step,suf)=>'<div class="o41-ctl"><button type="button" data-n41-step="'+id+'" data-d="-'+step+'">−</button><input id="'+id+'" type="number" min="0" step="'+step+'" value="'+(v??0)+'"><span>'+suf+'</span><button type="button" data-n41-step="'+id+'" data-d="'+step+'">+</button></div>';
  const deal=free?'Jogador livre: não há nada a pagar a nenhum clube':n.pre?'Pré-contrato: chega no fim da época sem pagar nada '+of41Ao(S)+(p.age<23?' (só a compensação de formação)':''):'Acordo com '+of41Art(S)+': '+cash(fee)+' · '+(later?'mudança no fim da época':'mudança imediata');
  // interesse
  let iv=n.fav?90:n.block?30:66;iv+=((n.patience??4)-4)*10;iv=Math.max(8,Math.min(98,iv));
  const itx=iv>=80?'Está muito interessado em negociar.':iv>=55?'Está interessado em negociar.':iv>=35?'Tem dúvidas em vir.':'Está quase a desistir das conversas.';
  let oc=[];try{oc=interestedClubs(p,price(p)).filter(x=>x.c.id!==me).slice(0,2).map(x=>club(x.c.id));}catch{}
  const cnt={};try{for(const q of ixSquad()){const k=stOf(q);cnt[k]=(cnt[k]??0)+1;}}catch{}
  const pats=Math.max(0,Math.min(4,n.patience??4));
  const left='<div class="tn41-col"><div class="o41-card"><h4>O empresário</h4>'+of41Pl(p,'',flagIcon(p.nationality)+' '+esc(roles[p.role]??'')+' · '+(p.age??'—')+' anos · '+esc(free?'Sem clube':club(S)))+of41Ag('Exigências do jogador','«'+(n.hint??'')+'»')+'</div>'+
    '<div class="o41-card"><h4>Interesse do jogador</h4><div class="o41-bar"><i style="width:'+iv+'%"></i></div><p class="o41-strong">'+itx+'</p>'+
    '<p class="o41-lab">Paciência: <span class="tn41-dots">'+'●'.repeat(pats)+'○'.repeat(4-pats)+'</span></p>'+
    (oc.length?'<p class="o41-hint">Outros clubes interessados: '+esc(oc.join(', '))+'.</p>':'')+'</div>'+
    '<div class="o41-card"><h4>Estatutos no plantel d'+esc(of41Art(me))+'</h4><table class="tn41-st">'+['chave','titular','rotacao','suplente','promessa'].map(k=>'<tr><td>'+(cnt[k]??0)+'</td><td>'+esc(ST_ROLES[k])+'</td></tr>').join('')+'</table></div></div>';
  const PROM={chave:'Titular nos próximos 3 jogos e peça-chave da equipa',titular:'Titular nos próximos 4 jogos',rotacao:'Jogar nos próximos 4 jogos',suplente:'Sem promessa de minutos',promessa:'Sem promessa de minutos: vem para crescer'};
  const prom='<div class="o41-pane" data-pane="prom">'+
    '<div class="o41-row"><span>Estatuto no plantel<small>É uma promessa: se não a cumprires, fica descontente. Ele espera '+esc((TR_ROLE[n.expRole]??'').toLowerCase())+'.</small></span><div class="o41-ctl">'+sel('tnRole',Object.entries(TR_ROLE),t.role)+'</div></div>'+
    '<ul class="tn41-prom">'+TR_ROLE_ORDER.slice().reverse().map(k=>'<li'+(k===n.expRole?' class="on"':'')+'><b>'+esc(TR_ROLE[k])+'</b><span>'+esc(PROM[k]??'')+'</span></li>').join('')+'</ul></div>';
  const gr=p.role==='GR';
  const terms='<div class="o41-pane on" data-pane="termos">'+
    '<div class="o41-row"><span>Salário</span>'+num('tnWage',t.wage,50,'€/mês')+'</div>'+
    '<div class="o41-row"><span>Prémio de assinatura</span>'+num('tnSign',t.sign,250,'€')+'</div>'+
    '<div class="o41-row"><span>Duração do contrato</span><div class="o41-ctl">'+sel('tnYears',[1,2,3,4].map(y=>[y,y+(y===1?' época':' épocas')+' · até 30/06/'+(base+y)]),t.years)+'</div></div>'+
    of41Sec('Prémios')+
    '<div class="o41-row"><span>'+(gr?'Prémio por jogo sem sofrer golos':'Prémio por golo oficial')+'</span>'+num('tnGb',t.gb,50,'€')+'</div>'+
    '<div class="o41-row"><span>Prémio por jogo oficial<small>Pago por cada jogo oficial em que ele jogar</small></span>'+num('tnApp',t.app??0,25,'€')+'</div></div>';
  const centre='<div class="o41-card tn41-main"><div class="o41-tabs"><button type="button" data-tn41-tab="prom">Promessas</button><button type="button" class="on" data-tn41-tab="termos">Termos do contrato</button></div>'+prom+terms+
    '<div class="o41-acts"><button type="button" class="o41-btn" data-tn41="reset">↺ Repor</button><span class="o41-sp"></span><button type="button" class="o41-btn" data-tn="close">Abandonar</button><button type="button" class="o41-btn gold" data-tn="send-terms">✓ Finalizar acordo</button></div></div>';
  const b=tn41Budget(t.wage,t.sign||0,t.years);
  let rec='<p class="o41-hint">Ainda não tens relatório do olheiro sobre ele (pede-o no perfil do jogador).</p>';
  try{const r=p.scoutRep?trScoutRec(p):null;if(r)rec='<div class="tn41-rec"><b>'+esc(r[0])+'</b><span>'+esc(r[1])+'<br><small>Potencial estimado '+starRow(starsFromRating(p.scoutRep.est))+'</small></span></div>';}catch{}
  const right='<div class="tn41-col"><div class="o41-card"><h4>Impacto no orçamento</h4><p class="o41-lab">Salários: <b id="tn41Wage">'+b.after.toLocaleString('pt-PT')+' € / '+b.lim.toLocaleString('pt-PT')+' € por mês</b></p>'+
    '<div class="o41-bar"><i id="tn41WageBar" class="'+(b.after>b.lim?'r':'')+'" style="width:'+Math.min(100,Math.round(b.after/Math.max(1,b.lim)*100))+'%"></i></div><p class="o41-hint" id="tn41WageNote">'+(b.after>b.lim?'Passa o limite salarial: a direção não deixa.':'Fica dentro do limite salarial.')+'</p>'+
    (fee&&!free?'<p class="o41-lab">Verba de transferências: <b>'+cash(fee)+' de '+cash(Math.max(0,b.left))+'</b></p><div class="o41-bar"><i class="b" style="width:'+Math.min(100,Math.round(fee/Math.max(1,b.left)*100))+'%"></i></div>':'')+'</div>'+
    '<div class="o41-card"><h4>Custo total do contrato</h4><div class="o41-kv"><div><small>Por época</small><b id="tn41Per">'+cash(b.per)+'</b></div><div><small id="tn41TotL">'+t.years+(t.years===1?' época':' épocas')+(t.sign?' + prémio':'')+'</small><b class="g" id="tn41Tot">'+cash(b.tot)+'</b></div></div></div>'+
    '<div class="o41-card"><h4>Relatório do olheiro</h4>'+rec+'</div></div>';
  return '<div class="tk-overlay tn-overlay tn41" role="dialog" aria-modal="true"><div class="tn41-box"><header><h2>Negociação de contrato · '+esc(p.name)+'</h2><span class="tn41-live">● Ao vivo</span><span class="tn41-deal">'+esc(deal)+'</span><button class="tk-x" data-tn="close" aria-label="Fechar">×</button></header>'+
    (n.msg?'<p class="tn-msg '+(n.msgKind||'')+'">'+esc(n.msg)+'</p>':'')+
    '<div class="tn41-grid">'+left+centre+right+'</div></div></div>';
}
trModal=(prev=>function(){
  const n=tnOpen,p=state.players[n?.pid];
  if(!p||n.stage!=='terms'||!n.terms)return prev();
  try{return tn41Modal(n,p);}catch(e){console.error(e);return prev();}
})(trModal);
document.addEventListener('input',e=>{if(e.target.closest?.('.tn41'))tn41Live();});
document.addEventListener('change',e=>{if(e.target.closest?.('.tn41'))tn41Live();});
// cliques (window: antes dos outros ouvintes)
window.addEventListener('click',e=>{
  if(typeof state==='undefined'||!state)return;
  const t=e.target;if(!t.closest)return;
  const stop=()=>{e.preventDefault();e.stopImmediatePropagation();};
  const st=t.closest('[data-n41-step]');
  if(st){stop();const i=document.getElementById(st.dataset.n41Step);if(i){i.value=Math.max(0,(Number(i.value)||0)+Number(st.dataset.d));i.dispatchEvent(new Event('input',{bubbles:true}));}return;}
  const tb=t.closest('[data-o41-tab],[data-tn41-tab]');
  if(tb){stop();const box=tb.closest('.o41-card');const k=tb.dataset.o41Tab??tb.dataset.tn41Tab;
    box?.querySelectorAll('.o41-tabs > *').forEach(x=>x.classList.toggle('on',x===tb));
    box?.querySelectorAll('.o41-pane').forEach(x=>x.classList.toggle('on',x.dataset.pane===k));return;}
  const sg=t.closest('[data-of41-sug]');
  if(sg){stop();F41.sug=Number(sg.dataset.of41Sug);render();return;}
  if(t.closest('[data-of41-cancel]')){stop();F41.sug=null;render();return;}
  const sd=t.closest('[data-of41-send]');
  if(sd){stop();const o=ofIn().find(x=>x.id===Number(sd.dataset.of41Send));if(!o)return;const m=of41Send(o);if(o.neg)commit(m);else message(m);return;}
  if(t.closest('[data-tn41="reset"]')){stop();const n=tnOpen;if(n?.t041){Object.assign(n.terms,n.t041);n.msg='';}render();return;}
  // prémio por jogo: guardado antes de a proposta seguir para o tratamento de sempre
  if(t.closest('[data-tn="send-terms"]')&&tnOpen?.terms){tnOpen.terms.app=Math.max(0,Math.round(Number($('tnApp')?.value)||0));}
},true);
"""

CSS = r"""
/* ===== V5.41 · Transferências ao jeito do FM ===== */
.ib-body:has(> .o41) > .ib-card{display:none}
.o41{margin-top:10px}
.o41-p{margin:0 0 10px;line-height:1.55}
.o41-resp{display:grid;grid-template-columns:minmax(300px,.9fr) 1.3fr;gap:12px;align-items:start}
.o41-two{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}
.o41-card{background:#172136;border:1px solid #ffffff14;border-radius:12px;padding:13px 14px}
.o41-card h4{margin:0 0 10px;font-size:.78rem;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e}
.o41-card h4:before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#ffd56e;margin-right:8px;vertical-align:1px}
.o41-ag{border-radius:10px;padding:10px 12px;background:linear-gradient(135deg,#ffd56e29,#ffd56e0d);border:1px solid #ffd56e59;margin-bottom:10px}
.o41-ag small{display:block;font-size:.68rem;letter-spacing:.1em;text-transform:uppercase;font-weight:800;color:#ffd56e;margin-bottom:3px}
.o41-ag p{margin:0;line-height:1.5}
.o41-ag.red{background:linear-gradient(135deg,#ff5a5a29,#ff5a5a0a);border-color:#ff6e6e66}.o41-ag.red small{color:#ff8a8a}
.o41-ag.ok{background:linear-gradient(135deg,#46d38a24,#46d38a08);border-color:#46d38a59}.o41-ag.ok small{color:#7be0a0}
.o41-pl{display:flex;gap:12px;align-items:center;margin-bottom:8px}
.o41-pl b{font-size:1.05rem}.o41-pl small{display:block;color:#93a0b4}
.o41-pl .o41-chip{margin-left:auto}
.o41-face{width:48px;height:48px;border-radius:50%;background:radial-gradient(circle at 50% 35%,#5b6b85 0 30%,#2a3346 31%);flex:none}
.o41-face.img{object-fit:cover;object-position:top;background:#2a3346}
.o41-kv{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}
.o41-kv div{background:#00000040;border-radius:8px;padding:7px 10px}
.o41-kv small{display:block;color:#93a0b4;font-size:.7rem;text-transform:uppercase;letter-spacing:.06em}
.o41-kv b{font-size:1.02rem}.o41-kv b.g{color:#ffd56e}
.o41-chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
.o41-chip{padding:4px 9px;border-radius:999px;font-size:.75rem;font-weight:700;background:#ffffff0f;border:1px solid #ffffff14;white-space:nowrap}
.o41-chip.y{color:#ffd56e;border-color:#ffd56e66}.o41-chip.r{color:#ff8a8a;border-color:#ff6e6e66}.o41-chip.gr{color:#7be0a0;border-color:#46d38a66}
.o41-hint{font-size:.82rem;color:#c5ccd8;margin:8px 0 0}
.o41-lab{margin:10px 0 3px;color:#93a0b4}.o41-lab b{color:#e8ecf3}
.o41-strong{margin:6px 0 2px;font-weight:700}
.o41-tabs{display:flex;gap:4px;border-bottom:1px solid #ffffff14;margin:-4px 0 8px}
.o41-tabs>*{padding:7px 12px;font-weight:700;color:#93a0b4;border:0;border-bottom:2px solid transparent;background:none;font:inherit;font-weight:700}
.o41-tabs>button{cursor:pointer}
.o41-tabs>.on{color:#e8ecf3;border-bottom-color:#ffd56e}
.o41-pane{display:none}.o41-pane.on{display:block}
.o41-row{display:flex;align-items:center;gap:10px;padding:8px 4px;border-bottom:1px solid #ffffff14}
.o41-row>span{flex:1;font-weight:700}
.o41-row>span small{display:block;font-weight:400;color:#93a0b4;font-size:.78rem}
.o41-none{font-weight:400!important;color:#93a0b4}
.o41-val{min-width:150px;text-align:right;font-weight:800}
.o41-val.g{color:#ffd56e;font-size:1.12rem}
.o41-chk{display:inline-flex;align-items:center;gap:6px;font-weight:700;cursor:pointer}
.o41-ctl{display:flex;align-items:center;gap:4px}
.o41-ctl input,.o41-ctl select{background:#0c1322;border:1px solid #ffffff26;color:#e8ecf3;border-radius:7px;padding:6px 9px;font:inherit;font-weight:700;width:130px;text-align:right}
.o41-ctl select{text-align:left;width:auto;min-width:150px}
.o41-ctl span{color:#93a0b4;font-size:.8rem;min-width:34px}
.o41-ctl button{width:30px;height:31px;border-radius:7px;border:1px solid #ffffff26;background:#1b2740;color:#e8ecf3;font-weight:800;cursor:pointer}
.o41-sec{margin:12px 0 2px;display:flex;align-items:center;justify-content:space-between}
.o41-sec b{font-size:.75rem;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e}
.o41-acts{display:flex;gap:8px;justify-content:flex-end;margin-top:12px;align-items:center;flex-wrap:wrap}
.o41-sp{margin-right:auto;color:#93a0b4;font-size:.85rem}
.o41-btn{border:1px solid #ffffff2e;background:#1b2740;color:#e8ecf3;border-radius:9px;padding:9px 15px;font-weight:800;cursor:pointer}
.o41-btn.gold{background:#ffd56e;color:#1b1404;border-color:#ffd56e}
.o41-btn.red{background:#e3262b;border-color:#e3262b;color:#fff}
.o41-bar{height:8px;border-radius:99px;background:#ffffff14;overflow:hidden;margin:4px 0}
.o41-bar i{display:block;height:100%;background:linear-gradient(90deg,#f59e0b,#ffd56e)}
.o41-bar i.b{background:linear-gradient(90deg,#2b63d9,#5b8cff)}
.o41-bar i.r{background:linear-gradient(90deg,#e3262b,#ff6b6b)}
.o41-tl{display:flex;margin:12px 0 14px}
.o41-tl div{flex:1;padding:12px 12px 8px;border-top:3px solid #2a3550;position:relative}
.o41-tl div:before{content:"";position:absolute;top:-8px;left:12px;width:13px;height:13px;border-radius:50%;background:#2a3550}
.o41-tl div.ok{border-color:#46d38a}.o41-tl div.ok:before{background:#46d38a}
.o41-tl div.now{border-color:#ffd56e}.o41-tl div.now:before{background:#ffd56e;box-shadow:0 0 0 5px #ffd56e33}
.o41-tl b{display:block}.o41-tl small{color:#93a0b4}
.tn41-box{width:min(1560px,97vw);max-height:94vh;overflow:auto;background:#0d1322f2;border:1px solid #ffd56e55;border-radius:14px;box-shadow:0 24px 60px #000c}
.tn41-box>header{display:flex;align-items:center;gap:12px;padding:13px 18px;border-bottom:1px solid #ffffff14;background:#ffffff05}
.tn41-box>header h2{margin:0;font-size:1rem;letter-spacing:.12em;text-transform:uppercase}
.tn41-live{background:#e3262b;color:#fff;font-weight:800;font-size:.7rem;padding:4px 8px;border-radius:6px;letter-spacing:.08em}
.tn41-deal{margin-left:auto;color:#93a0b4}
.tn41-box>.tn-msg{margin:12px 16px 0}
.tn41-grid{display:grid;grid-template-columns:320px 1fr 320px;gap:12px;padding:14px 16px}
.tn41-col{display:flex;flex-direction:column;gap:12px}
.tn41-main .o41-val{min-width:0}
.tn41-dots{color:#ffd56e;letter-spacing:2px}
table.tn41-st{width:100%;border-collapse:collapse}
table.tn41-st td{padding:5px 4px;border-bottom:1px solid #ffffff14}
table.tn41-st td:first-child{width:30px;color:#ffd56e;font-weight:800}
.tn41-prom{list-style:none;margin:10px 0 0;padding:0}
.tn41-prom li{display:flex;gap:10px;padding:7px 6px;border-bottom:1px solid #ffffff0f;color:#c5ccd8}
.tn41-prom li b{width:100px;color:#e8ecf3}
.tn41-prom li.on{background:#ffd56e14;border-radius:6px}
.tn41-rec{display:flex;align-items:center;gap:12px;border-radius:10px;padding:10px 12px;background:#2b63d92e;border:1px solid #5b8cff59}
.tn41-rec b{font-size:1.6rem;color:#9cb8ff}
.tn41-rec small{color:#93a0b4}
@media(max-width:1300px){.tn41-grid{grid-template-columns:1fr}.o41-resp,.o41-two{grid-template-columns:1fr}}
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
