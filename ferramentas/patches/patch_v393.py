"""V3.93 · Mercado › Propostas: as propostas dos outros clubes pelos teus jogadores deixam de ser notícias com botões
e passam a entrar num painel próprio (recebidas e enviadas), com prazo de 7 dias, contraproposta com valor à escolha,
proposta final da IA e histórico. No Portal fica só um aviso com botão para o painel e uma tarefa pendente."""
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
// ===== V3.93 · Mercado › Propostas =====
const OF_STATUS={open:'Aberta',final:'Proposta final',accepted:'Aceite',refused:'Recusada',withdrawn:'Retirada',expired:'Expirada'};
function ofIn(){return state.offersIn??=[];}
function ofOut(){return state.offersOut??=[];}
function ofOpenIn(){return ofIn().filter(o=>(o.status==='open'||o.status==='final')&&state.players[o.pid]?.team===state.team);}
// as propostas da IA passam a entrar no painel
trOfferNews=function(p,suitor,fee){
  const list=ofIn();
  if(list.some(o=>o.pid===p.id&&o.suitor===suitor&&(o.status==='open'||o.status==='final')))return;
  const race=list.some(o=>o.pid===p.id&&(o.status==='open'||o.status==='final'));
  state.ofSeq=(state.ofSeq??0)+1;
  list.push({id:state.ofSeq,pid:p.id,suitor,fee,maxPay:trRound(fee*(1.08+Math.random()*.35)),day:state.today,expires:state.today+7*DAY,status:'open',log:['Proposta inicial: '+cash(fee)]});
  state.offersIn=list.slice(-80);
  pushNews({kind:'offer',mine:true,team:suitor,pid:p.id,ofLink:true,text:(race?'Corrida por '+p.name+'! ':'')+'Proposta recebida: o '+club(suitor)+' oferece '+cash(fee)+' por '+p.name+'. Responde em Mercado › Propostas (prazo de 7 dias).'});
};
newsButtons=(prev=>function(n){
  if(n.ofLink)return '<div class="news-actions"><button data-open-offers="1">Ver propostas</button></div>';
  return prev(n);
})(newsButtons);
function ofAccept(o){
  const p=state.players[o.pid];
  if(!p||p.team!==state.team)return 'O jogador já não está no clube.';
  if(!windowOpen())return 'O mercado está fechado: a venda só pode ser feita na próxima janela.';
  if(!canRelease(p))return 'Não podes vender agora: o plantel ficaria curto nesta posição.';
  if(trBal(o.suitor)<o.fee){o.status='withdrawn';o.log.push('Retirada: o clube já não tem dinheiro');return 'O '+club(o.suitor)+' já não tem dinheiro para pagar e retirou a proposta.';}
  completeTransfer(p,o.suitor,o.fee,2);routeProdigy?.(p,o.suitor);
  state.lineup=state.lineup.filter(i=>i!==p.id);state.bench=state.bench.filter(i=>i!==p.id);
  o.status='accepted';o.log.push('Aceite por '+cash(o.fee));
  for(const x of ofIn())if(x!==o&&x.pid===p.id&&(x.status==='open'||x.status==='final')){x.status='withdrawn';x.log.push('Retirada: o jogador foi vendido a outro clube');}
  delete state.playerMood?.[p.id];
  pushNews({kind:'transfer',mine:true,team:o.suitor,text:'Oficial: '+p.name+' troca o '+club(state.team)+' pelo '+club(o.suitor)+' por '+cash(o.fee)+'.'});
  state.newsCursor=(state.transfers??[]).length;
  return 'Venda fechada: '+p.name+' segue para o '+club(o.suitor)+' por '+cash(o.fee)+'.';
}
function ofCounter(o,target){
  const p=state.players[o.pid];
  target=trRound(target);
  if(!(target>o.fee))return 'Pede um valor acima da proposta atual.';
  if(o.status==='final'){o.status='withdrawn';o.log.push('Pediste '+cash(target)+' · o clube retirou a proposta final');return 'Era uma proposta final: o '+club(o.suitor)+' retirou-se.';}
  if(target<=o.maxPay){o.fee=target;o.log.push('Pediste '+cash(target)+' · aceite pelo clube');o.expires=state.today+7*DAY;return 'O '+club(o.suitor)+' aceitou subir para '+cash(target)+'. Agora só falta aceitares a venda.';}
  if(o.maxPay>o.fee){o.fee=o.maxPay;o.status='final';o.log.push('Pediste '+cash(target)+' · o clube subiu para '+cash(o.maxPay)+' (proposta final)');o.expires=state.today+5*DAY;
    return 'O '+club(o.suitor)+' não chega a '+cash(target)+', mas faz uma proposta final de '+cash(o.maxPay)+'.';}
  o.status='withdrawn';o.log.push('Pediste '+cash(target)+' · o clube retirou-se');return 'O '+club(o.suitor)+' não quis pagar mais e retirou a proposta.';
}
function ofRefuse(o){
  const p=state.players[o.pid];o.status='refused';o.log.push('Recusada');
  if(p){const m=mood(p);
    if(m.wantsOut){moodShift(p,{unrest:12,confidence:-4,form:-1});m.rel=Math.max(-10,(m.rel??0)-2);return p.name+' ficou furioso por não o deixares sair.';}
    if(trRep(o.suitor)>trRep(state.team)+3&&Math.random()<.35){moodShift(p,{unrest:12,confidence:-2});return 'Proposta recusada. '+p.name+' queria ouvir o '+club(o.suitor)+' e ficou desagradado.';}
    moodShift(p,{confidence:2});}
  return 'Proposta recusada.';
}
function ofDay(day){
  for(const o of ofIn())if((o.status==='open'||o.status==='final')&&day>o.expires){o.status='expired';o.log.push('Expirou sem resposta');
    const p=state.players[o.pid];if(p?.team===state.team)pushNews({kind:'offer',mine:true,team:o.suitor,pid:o.pid,text:'A proposta do '+club(o.suitor)+' por '+p.name+' expirou sem resposta.'});}
}
moodDay=(prev=>function(day){prev(day);try{ofDay(day);}catch(e){console.error(e);}})(moodDay);
// propostas enviadas por ti (registo a partir das negociações)
trClubRespond=(prev=>function(n){
  const r=prev(n),p=state.players[n.pid];
  let o=ofOut().find(x=>x.pid===n.pid&&x.open);
  if(!o){state.ofSeq=(state.ofSeq??0)+1;o={id:state.ofSeq,pid:n.pid,seller:p.team,day:state.today,open:true,log:[]};ofOut().push(o);state.offersOut=ofOut().slice(-60);}
  o.fee=n.offer.fee;o.last=state.today;o.log.push(cash(n.offer.fee)+(n.offer.pay!=='now'?' ('+TR_PAY[n.offer.pay].toLowerCase()+')':'')+' → '+r.text);
  o.status=r.kind==='yes'?'Aceite pelo clube · falta o jogador':r.kind==='counter'?'Contraproposta: '+cash(n.counter):r.end?'Negociações terminadas':'Recusada';
  if(r.end)o.open=false;
  return r;
})(trClubRespond);
trFinalize=(prev=>function(n){
  const out=prev(n),o=ofOut().find(x=>x.pid===n.pid&&x.open);
  if(o){o.open=false;o.status='Concluída';o.log.push(out);}
  return out;
})(trFinalize);
// painel
let ofView='in';
function marketOffers(){
  const open=ofOpenIn(),past=ofIn().filter(o=>!open.includes(o)).slice().reverse().slice(0,25);
  const row=(o,act)=>{const p=state.players[o.pid];if(!p)return '';
    const left=Math.max(0,Math.ceil((o.expires-state.today)/DAY));
    const target=Math.max(p.askPrice??0,trRound(o.fee*1.2));
    return '<div class="of-card'+(o.status==='final'?' final':'')+'"><div class="of-top">'+crestBadge(o.suitor,30)+'<div><b>'+esc(club(o.suitor))+'</b><small>quer '+playerLink(p)+' · '+esc(roles[p.role]??'')+' · '+(p.age??'—')+' anos</small></div>'+
      '<div class="of-fee"><b>'+cash(o.fee)+'</b><small>valor '+cash(price(p))+(p.askPrice?' · pedes '+cash(p.askPrice):'')+'</small></div>'+
      '<span class="of-st">'+OF_STATUS[o.status]+(act?' · '+left+(left===1?' dia':' dias'):'')+'</span></div>'+
      '<p class="of-log">'+o.log.map(esc).join(' → ')+'</p>'+
      (act?'<div class="of-act"><button class="primary" data-of="accept" data-id="'+o.id+'">Aceitar a venda</button>'+
        '<label>Pedir <input type="number" step="250" min="0" id="ofT'+o.id+'" value="'+target+'"></label><button data-of="counter" data-id="'+o.id+'">'+(o.status==='final'?'Pedir mais (arriscado)':'Pedir mais')+'</button>'+
        '<button data-of="refuse" data-id="'+o.id+'">Recusar</button></div>':'')+'</div>';};
  const outList=ofOut().slice().reverse().slice(0,25);
  const sw='<div class="fx-switch of-sw"><button data-of-view="in"'+(ofView==='in'?' class="on" aria-pressed="true"':'')+'>Recebidas ('+open.length+')</button><button data-of-view="out"'+(ofView==='out'?' class="on" aria-pressed="true"':'')+'>Enviadas</button></div>';
  if(ofView==='out')return '<section class="fx-month of-sec"><header><span>Propostas</span><small>As tuas propostas a outros clubes</small></header>'+sw+
    (outList.length?'<div class="of-list">'+outList.map(o=>{const p=state.players[o.pid];return p?'<div class="of-card"><div class="of-top">'+crestBadge(o.seller,30)+'<div><b>'+esc(club(o.seller))+'</b><small>por '+playerLink(p)+' · '+shortDate(o.day)+'</small></div><div class="of-fee"><b>'+cash(o.fee??0)+'</b></div><span class="of-st">'+esc(o.status)+'</span></div><p class="of-log">'+o.log.map(esc).join(' → ')+'</p>'+
      (o.open?'<div class="of-act"><button data-act="buy" data-id="'+p.id+'">Continuar a negociar</button></div>':'')+'</div>':'';}).join('')+'</div>':'<p class="fx-empty">Ainda não fizeste propostas.</p>')+'</section>';
  return '<section class="fx-month of-sec"><header><span>Propostas</span><small>Propostas de outros clubes pelos teus jogadores · prazo de 7 dias</small></header>'+sw+
    (open.length?'<div class="of-list">'+open.map(o=>row(o,true)).join('')+'</div>':'<p class="fx-empty">Não tens propostas abertas.'+(windowOpen()?'':' O mercado está fechado.')+'</p>')+
    (past.length?'<h3 class="of-h">Histórico</h3><div class="of-list past">'+past.map(o=>row(o,false)).join('')+'</div>':'')+'</section>';
}
market=(prev=>function(){
  const mine=marketView==='offers';
  if(mine)marketView='targets';
  let html=prev();
  if(mine){marketView='offers';html=html.replace(/<p class="tr-how">Para contratar[\s\S]*$/,'')+marketOffers();html=html.replace(/aria-current="true"/g,'aria-current="false"');}
  const n=ofOpenIn().length;
  return html.replace(/(<button type="button" data-act="market-tab" data-view="targets")/,'<button type="button" data-act="market-tab" data-view="offers" aria-current="'+mine+'">Propostas'+(n?' <span class="of-n">'+n+'</span>':'')+'</button>$1');
})(market);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-of],[data-of-view],[data-open-offers]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(b.dataset.openOffers){tab='Mercado';marketView='offers';ofView='in';playerPageId=null;render();scrollTo(0,0);return;}
  if(b.dataset.ofView){ofView=b.dataset.ofView;render();return;}
  const o=ofIn().find(x=>x.id===Number(b.dataset.id));if(!o)return;
  let msg='';
  if(b.dataset.of==='accept')msg=ofAccept(o);
  if(b.dataset.of==='counter')msg=ofCounter(o,Number($('ofT'+o.id)?.value)||0);
  if(b.dataset.of==='refuse')msg=ofRefuse(o);
  commit(msg);
},true);
// tarefa pendente no Portal
portalTasks=(prev=>function(){
  const rows=prev();
  try{const n=ofOpenIn().length;if(n)rows.unshift({text:n+(n===1?' proposta por um jogador teu':' propostas por jogadores teus'),due:'Responde em Mercado › Propostas antes que expirem',urgent:ofOpenIn().some(o=>o.expires-state.today<=2*DAY),target:'offers'});}catch(e){console.error(e);}
  return rows;
})(portalTasks);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-act="open-pending"][data-view="offers"]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();tab='Mercado';marketView='offers';ofView='in';playerPageId=null;render();scrollTo(0,0);
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.93 · propostas ===== */
.of-sw{margin:12px 16px 4px}
.of-list{display:grid;gap:10px;padding:10px 16px 14px}
.of-card{padding:12px 14px;border-radius:12px;background:#ffffff08;border:1px solid #ffffff14}
.of-card.final{border-color:#ffd56e88}
.of-top{display:grid;grid-template-columns:auto 1fr auto auto;align-items:center;gap:12px}
.of-top div{display:flex;flex-direction:column}
.of-top small{color:var(--muted)}
.of-fee{text-align:right}.of-fee b{font-size:1.15rem;color:#7be0a0}
.of-st{font-size:.75rem;font-weight:800;padding:3px 10px;border-radius:999px;background:#ffd56e22;color:#ffd56e;white-space:nowrap}
.of-log{margin:8px 0 0;color:var(--muted);font-size:.82rem}
.of-act{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:10px}
.of-act label{display:flex;align-items:center;gap:6px;font-size:.82rem;color:var(--muted)}
.of-act input{width:130px;padding:6px 8px;border-radius:8px}
.of-list.past .of-card{opacity:.7}
.of-h{margin:6px 16px 0;font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:#ffd56e}
.of-n{display:inline-grid;place-items:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:#e5192a;color:#fff;font-size:.7rem;margin-left:4px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
