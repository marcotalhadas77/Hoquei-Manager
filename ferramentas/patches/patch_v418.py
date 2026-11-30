"""V4.18 · Correções do teste de erros:
- interesse do jogador nas propostas recalibrado: quase todos apareciam «Não quer ir», mesmo com clubes maiores
  e jogadores com poucos minutos; agora um clube maior e o salto na carreira pesam mais, estar contente pesa menos;
- pedidos de empréstimo iguais às propostas de transferência: mostram se o jogador quer ir («Quer ir» / «Admite ir» /
  «Não quer ir», com «A favor»/«Contra»); aceitar quem não quer → recusa e o empréstimo cai; recusar quem queria → desagradado."""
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
// ===== V4.18 · Interesse do jogador recalibrado =====
ofInterest=function(o){
  const p=state.players[o.pid];if(!p)return {lvl:'maybe',s:0,label:'Admite sair',pro:[],con:[],why:[]};
  const why=[];let s=5;
  const add=(v,t)=>{s+=v;if(t)why.push([v,t]);};
  const age=p.age??25,diff=trRep(o.suitor)-trRep(state.team);
  if(diff>=2)add(Math.min(35,diff*2.5),'O '+club(o.suitor)+' é um clube maior');
  else if(diff<=-4)add(Math.max(-30,diff*1.6),'O '+club(o.suitor)+' é um clube mais pequeno');
  if(diff>=2&&age<=23)add(6,'Quer dar o salto na carreira');
  const m=state.playerMood?.[p.id]??{};
  if(m.wantsOut)add(40,'Quer sair do clube');
  try{const h=hapOf(p);if(h.tone==='r')add(15,'Anda descontente no clube');else if(h.tone==='g')add(-8,'Está contente no clube');}catch{}
  const st=typeof stOf==='function'?stOf(p):'';
  if(st==='chave'||st==='titular')add(-8,'É titular aqui');
  else if(st==='suplente'||st==='dispensavel')add(12,'Joga pouco aqui');
  if(p.tStatus==='lista'||p.tStatus==='dispensavel')add(12,'Está na lista de transferências');
  const sc=clubs[o.suitor]?.country,mc=clubs[state.team]?.country;
  if(sc!=null&&mc!=null&&sc!==mc){if(age>=29)add(-12,'Não quer mudar de país nesta fase da carreira');else if(age>=24)add(-3,'Teria de ir para o estrangeiro');}
  if(age>=33)add(-6,'Com '+age+' anos prefere estabilidade');
  if(p.contractEnd===state.year)add(6,'Está no último ano de contrato');
  try{const fav=trFavClub(p);if(fav!=null&&owningClub(fav)===owningClub(o.suitor))add(25,'O '+club(o.suitor)+' é o clube do coração');else if(fav!=null&&owningClub(fav)===owningClub(state.team))add(-20,'Joga no clube do coração');}catch{}
  if(p.promise)add(-5,'Está à espera de uma promessa tua');
  s+=(trHash(o.id*7+p.id,31)-50)/5;
  const lvl=s>=12?'yes':s>=-6?'maybe':'no';
  const pro=why.filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).map(x=>x[1]),con=why.filter(x=>x[0]<0).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
  return {lvl,s,label:lvl==='yes'?'Quer ir':lvl==='maybe'?'Admite sair':'Não quer ir',pro,con,why:(lvl==='no'?con:pro).slice(0,3)};
};
"""
JS2 = r"""
// ===== V4.18 · Interesse do jogador nos pedidos de empréstimo =====
function lnInterest(o){
  const p=state.players[o.pid];if(!p)return {lvl:'maybe',s:0,label:'Admite ir',pro:[],con:[]};
  const why=[];let s=0;const add=(v,t)=>{s+=v;if(t)why.push([v,t]);};
  const age=p.age??25,st=typeof stOf==='function'?stOf(p):'',diff=trRep(o.borrower)-trRep(state.team);
  if(o.starter)add(14,'Prometem-lhe minutos de titular');else add(-4,'Lá também seria para rodar');
  if(st==='chave'||st==='titular')add(-16,'É titular aqui');
  else if(st==='suplente'||st==='dispensavel')add(14,'Joga pouco aqui');
  if(age<=21)add(8,'Quer rodar e ganhar minutos');else if(age>=30)add(-10,'Com '+age+' anos não quer ir emprestado');
  if(diff<=-12)add(-10,'O '+club(o.borrower)+' é de um nível muito abaixo');else if(diff>=2)add(8,'O '+club(o.borrower)+' é um clube maior');
  const sc=clubs[o.borrower]?.country,mc=clubs[state.team]?.country;
  if(sc!=null&&mc!=null&&sc!==mc)add(age>=26?-12:-4,'Teria de ir para o estrangeiro');
  const m=state.playerMood?.[p.id]??{};
  if(m.wantsOut)add(15,'Quer sair do clube');
  try{const h=hapOf(p);if(h.tone==='r')add(8,'Anda descontente no clube');else if(h.tone==='g')add(-5,'Está contente no clube');}catch{}
  if(p.tStatus==='emprest')add(12,'Pediu para procurar clube (lista de empréstimo)');
  s+=(trHash(o.id*11+p.id,41)-50)/5;
  const lvl=s>=10?'yes':s>=-6?'maybe':'no';
  const pro=why.filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).map(x=>x[1]),con=why.filter(x=>x[0]<0).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
  return {lvl,s,label:lvl==='yes'?'Quer ir':lvl==='maybe'?'Admite ir':'Não quer ir',pro,con};
}
function lnInterestHtml(o){
  const it=lnInterest(o);
  const pro=it.lvl==='no'?[]:it.pro.slice(0,2),con=it.lvl==='yes'?[]:it.con.slice(0,2);
  const part=(arr,cls,lab)=>arr.length?'<small class="'+cls+'">'+lab+arr.map(esc).join(' · ')+'</small>':'';
  return '<div class="of-int of-int-'+it.lvl+' ln-int"><i></i><b>'+it.label+'</b>'+part(pro,'of-pro','A favor: ')+part(con,'of-con','Contra: ')+'</div>';
}
lnRequestsSec=function(){
  const offers=lnOpen();if(!offers.length)return '';
  return lnSec('Pedidos de empréstimo',offers.length+' à espera de resposta · o jogador volta no fim da época',lnTbl(['Jogador','Clube','Salário pago por eles','Papel prometido','Interesse do jogador','Responde até',''],
    offers.map(o=>{const p=state.players[o.pid];return '<tr><td>'+playerLink(p)+'</td><td>'+lnCell(o.borrower)+'</td><td>'+o.share+'%</td><td>'+(o.starter?'<span class="mk-st mk-livre">Titular</span>':'<span class="mk-st mk-emprest">Rodar</span>')+'</td><td class="ln-int-td">'+lnInterestHtml(o)+'</td><td>'+shortDate(o.expires)+'</td>'+
      '<td><button class="mk-mini primary" data-ln-accept="'+o.id+'">Aceitar</button> <button class="mk-mini" data-ln-refuse="'+o.id+'">Recusar</button></td></tr>';}).join('')));
};
window.addEventListener('click',e=>{
  if(!state)return;
  const b=e.target.closest?.('[data-ln-accept],[data-ln-refuse]');if(!b)return;
  const o=lnOffers().find(x=>x.id===Number(b.dataset.lnAccept??b.dataset.lnRefuse));if(!o||o.status!=='open')return;
  const p=state.players[o.pid];if(!p||p.team!==state.team)return;
  const it=lnInterest(o);
  if(b.dataset.lnRefuse){
    if(it.lvl==='yes'){moodShift(p,{unrest:8,confidence:-2});o.status='refused';e.preventDefault();e.stopImmediatePropagation();return commit('Recusaste o pedido. '+p.name+' queria ir para o '+club(o.borrower)+' e ficou desagradado.');}
    if(it.lvl==='no')moodShift(p,{confidence:2});
    return;
  }
  if(!canLoan(p))return;
  const no=it.lvl==='no'||(it.lvl==='maybe'&&trHash(o.id*17+p.id,43)<45);
  if(!no)return;
  e.preventDefault();e.stopImmediatePropagation();
  o.status='playerNo';moodShift(p,{unrest:4});
  const r=it.con[0]??'quer ficar';
  pushNews({kind:'offer',mine:true,team:o.borrower,pid:p.id,text:p.name+' recusou ir emprestado para o '+club(o.borrower)+': '+r.charAt(0).toLowerCase()+r.slice(1)+'.'});
  commit(p.name+' não quis ir emprestado para o '+club(o.borrower)+'. O empréstimo caiu.');
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("\n// ===== V3.1 · Menu lateral", JS2 + "\n// ===== V3.1 · Menu lateral", "js2")
CSS = r"""
/* ===== V4.18 ===== */
.ln-int-td{min-width:240px}
.ln-int{margin:0;font-size:.8rem;flex-direction:column;align-items:flex-start;gap:2px;display:flex}
.ln-int b{display:flex;align-items:center;gap:6px}
.ln-int>i{display:none}
.ln-int b::before{content:'';width:9px;height:9px;border-radius:50%;background:currentColor}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
