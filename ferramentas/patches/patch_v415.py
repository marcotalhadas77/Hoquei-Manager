"""V4.15 · Propostas recebidas (Mercado › Propostas):
- cada proposta mostra o interesse do jogador: «Quer ir» / «Admite sair» / «Não quer ir», com os motivos
  (clube maior ou mais pequeno, minutos, felicidade, estrangeiro, idade, contrato, lista, clube do coração);
- aceitar uma proposta que o jogador não quer: ele recusa e a venda cai; «Admite sair»: pode aceitar ou não;
- recusar uma proposta que o jogador queria: fica desagradado (deixa de ser ao acaso);
- «Aberta · 7 dias» passa a «Responde até DD/MM · faltam N dias» (proposta final indicada)."""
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
// ===== V4.15 · Interesse do jogador nas propostas recebidas =====
function ofInterest(o){
  const p=state.players[o.pid];if(!p)return {lvl:'maybe',label:'Admite sair',why:[]};
  const why=[];let s=0;
  const add=(v,t)=>{s+=v;if(t)why.push([v,t]);};
  const diff=trRep(o.suitor)-trRep(state.team);
  if(diff>=4)add(Math.min(30,diff*1.6),'O '+club(o.suitor)+' é um clube maior');
  else if(diff<=-4)add(Math.max(-30,diff*1.6),'O '+club(o.suitor)+' é um clube mais pequeno');
  const m=state.playerMood?.[p.id]??{};
  if(m.wantsOut)add(40,'Quer sair do clube');
  try{const h=hapOf(p);if(h.tone==='r')add(15,'Anda descontente no clube');else if(h.tone==='g')add(-12,'Está contente no clube');}catch{}
  const st=typeof stOf==='function'?stOf(p):'';
  if(st==='chave'||st==='titular')add(-10,'É titular aqui');
  else if(st==='suplente'||st==='dispensavel')add(12,'Joga pouco aqui');
  if(p.tStatus==='lista'||p.tStatus==='dispensavel')add(12,'Está na lista de transferências');
  const sc=clubs[o.suitor]?.country,mc=clubs[state.team]?.country;
  if(sc!=null&&mc!=null&&sc!==mc){if((p.age??25)>=29)add(-12,'Não quer mudar de país nesta fase da carreira');else add(-3,'Teria de ir para o estrangeiro');}
  if((p.age??25)>=33)add(-6,'Com '+p.age+' anos prefere estabilidade');
  if(p.contractEnd===state.year)add(6,'Está no último ano de contrato');
  try{const fav=trFavClub(p);if(fav!=null&&owningClub(fav)===owningClub(o.suitor))add(25,'O '+club(o.suitor)+' é o clube do coração');else if(fav!=null&&owningClub(fav)===owningClub(state.team))add(-20,'Joga no clube do coração');}catch{}
  if(p.promise)add(-5,'Está à espera de uma promessa tua');
  s+=(trHash(o.id*7+p.id,31)-50)/5; // feitio do jogador (fixo para esta proposta)
  const lvl=s>=15?'yes':s>=-8?'maybe':'no';
  const pro=why.filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).map(x=>x[1]),con=why.filter(x=>x[0]<0).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
  return {lvl,s,label:lvl==='yes'?'Quer ir':lvl==='maybe'?'Admite sair':'Não quer ir',pro,con,why:(lvl==='no'?con:pro).slice(0,3)};
}
function ofInterestHtml(o){
  const it=ofInterest(o),p=state.players[o.pid];
  const pro=it.lvl==='no'?[]:it.pro.slice(0,it.lvl==='yes'?3:2),con=it.lvl==='yes'?[]:it.con.slice(0,it.lvl==='no'?3:2);
  const part=(arr,cls,lab)=>arr.length?'<small class="'+cls+'">'+lab+arr.map(esc).join(' · ')+'</small>':'';
  return '<p class="of-int of-int-'+it.lvl+'"><i></i><b>'+esc(p?.name??'')+': '+it.label+'</b>'+part(pro,'of-pro','A favor: ')+part(con,'of-con','Contra: ')+'</p>';
}
function ofDue(o){
  const left=Math.max(0,Math.ceil((o.expires-state.today)/DAY));
  return (o.status==='final'?'Proposta final · ':'')+'Responde até '+shortDate(o.expires)+' · '+(left===0?'último dia':'falta'+(left===1?' 1 dia':'m '+left+' dias'));
}
// painel refeito (igual ao anterior + interesse + prazo com data)
marketOffers=function(){
  const open=ofOpenIn(),past=ofIn().filter(o=>!open.includes(o)).slice().reverse().slice(0,25);
  const row=(o,act)=>{const p=state.players[o.pid];if(!p)return '';
    const target=Math.max(p.askPrice??0,trRound(o.fee*1.2));
    return '<div class="of-card'+(o.status==='final'?' final':'')+'"><div class="of-top">'+crestBadge(o.suitor,30)+'<div><b>'+esc(club(o.suitor))+'</b><small>quer '+playerLink(p)+' · '+esc(roles[p.role]??'')+' · '+(p.age??'—')+' anos</small></div>'+
      '<div class="of-fee"><b>'+cash(o.fee)+'</b><small>valor '+cash(price(p))+(p.askPrice?' · pedes '+cash(p.askPrice):'')+'</small></div>'+
      '<span class="of-st'+(act?' of-due':'')+'">'+(act?esc(ofDue(o)):(OF_STATUS[o.status]??esc(o.status)))+'</span></div>'+
      (act?ofInterestHtml(o):'')+
      '<p class="of-log">'+o.log.map(esc).join(' → ')+'</p>'+
      (act?'<div class="of-act"><button class="primary" data-of="accept" data-id="'+o.id+'">Aceitar a venda</button>'+
        '<label>Pedir <input type="number" step="250" min="0" id="ofT'+o.id+'" value="'+target+'"></label><button data-of="counter" data-id="'+o.id+'">'+(o.status==='final'?'Pedir mais (arriscado)':'Pedir mais')+'</button>'+
        '<button data-of="refuse" data-id="'+o.id+'">Recusar</button></div>':'')+'</div>';};
  const outList=ofOut().slice().reverse().slice(0,25);
  const sw='<div class="fx-switch of-sw"><button data-of-view="in"'+(ofView==='in'?' class="on" aria-pressed="true"':'')+'>Recebidas ('+open.length+')</button><button data-of-view="out"'+(ofView==='out'?' class="on" aria-pressed="true"':'')+'>Enviadas</button></div>';
  let h;
  if(ofView==='out')h='<section class="fx-month of-sec"><header><span>Propostas</span><small>As tuas propostas a outros clubes</small></header>'+sw+
    (outList.length?'<div class="of-list">'+outList.map(o=>{const p=state.players[o.pid];return p?'<div class="of-card"><div class="of-top">'+crestBadge(o.seller,30)+'<div><b>'+esc(club(o.seller))+'</b><small>por '+playerLink(p)+' · '+shortDate(o.day)+'</small></div><div class="of-fee"><b>'+cash(o.fee??0)+'</b></div><span class="of-st">'+esc(o.status)+'</span></div><p class="of-log">'+o.log.map(esc).join(' → ')+'</p>'+
      (o.open?'<div class="of-act"><button data-act="buy" data-id="'+p.id+'">Continuar a negociar</button></div>':'')+'</div>':'';}).join('')+'</div>':'<p class="fx-empty">Ainda não fizeste propostas.</p>')+'</section>';
  else h='<section class="fx-month of-sec"><header><span>Propostas</span><small>Propostas de outros clubes pelos teus jogadores · tens 7 dias para responder</small></header>'+sw+
    (open.length?'<div class="of-list">'+open.map(o=>row(o,true)).join('')+'</div>':'<p class="fx-empty">Não tens propostas abertas.'+(windowOpen()?'':' O mercado está fechado.')+'</p>')+
    (past.length?'<h3 class="of-h">Histórico</h3><div class="of-list past">'+past.map(o=>row(o,false)).join('')+'</div>':'')+'</section>';
  return (typeof lnRequestsSec==='function'?lnRequestsSec():'')+h;
};
OF_STATUS.playerNo='O jogador recusou';
// aceitar: o jogador também tem de querer
ofAccept=(prev=>function(o){
  const p=state.players[o.pid];
  if(p&&p.team===state.team&&windowOpen()&&canRelease(p)&&trBal(o.suitor)>=o.fee){
    const it=ofInterest(o);
    const no=it.lvl==='no'||(it.lvl==='maybe'&&trHash(o.id*13+p.id,37)<45);
    if(no){
      o.status='playerNo';o.log.push('Aceitaste '+cash(o.fee)+' · '+p.name+' recusou ir');
      moodShift(p,{unrest:5});
      pushNews({kind:'offer',mine:true,team:o.suitor,pid:p.id,text:p.name+' recusou mudar-se para o '+club(o.suitor)+': '+(it.why[0]?it.why[0].charAt(0).toLowerCase()+it.why[0].slice(1):'quer ficar')+'. O negócio caiu.'});
      return p.name+' não quis ir para o '+club(o.suitor)+'. A venda caiu (e ele percebeu que o querias vender).';
    }
  }
  return prev(o);
})(ofAccept);
// recusar: quem queria ir fica desagradado; quem não queria fica contente
ofRefuse=function(o){
  const p=state.players[o.pid];o.status='refused';o.log.push('Recusada');
  if(p){const m=mood(p),it=ofInterest(o);
    if(m.wantsOut){moodShift(p,{unrest:12,confidence:-4,form:-1});m.rel=Math.max(-10,(m.rel??0)-2);return p.name+' ficou furioso por não o deixares sair.';}
    if(it.lvl==='yes'){moodShift(p,{unrest:12,confidence:-2});return 'Proposta recusada. '+p.name+' queria ir para o '+club(o.suitor)+' e ficou desagradado.';}
    if(it.lvl==='no'){moodShift(p,{confidence:3});m.rel=Math.min(10,(m.rel??0)+1);return 'Proposta recusada. '+p.name+' não queria sair e gostou de saber que contas com ele.';}
    moodShift(p,{confidence:2});}
  return 'Proposta recusada.';
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.15 ===== */
.of-st.of-due{background:#ffffff10;color:#e9edf5;font-weight:700}
.of-card.final .of-st.of-due{background:#ff5b5b22;color:#ff8f8f}
.of-int{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0 2px;font-size:.86rem}
.of-int i{width:10px;height:10px;border-radius:50%;flex:none}
.of-int small{color:#aab3c5}.of-int small.of-pro::before{content:'✓ ';color:#7ee2a0}.of-int small.of-con::before{content:'✗ ';color:#ff8f8f}
.of-int-yes i{background:#3ecf6e}.of-int-yes b{color:#7ee2a0}
.of-int-maybe i{background:#ffd56e}.of-int-maybe b{color:#ffd56e}
.of-int-no i{background:#ff5b5b}.of-int-no b{color:#ff8f8f}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
