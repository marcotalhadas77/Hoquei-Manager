"""V6.30 · Plantel e Observação da seleção ao jeito do FM (imagens do utilizador: Plantel e Lista Nacional do FM24).
1. «Convocatória» passa a «Plantel»: só os 12 convocados (3 guarda-redes e 9 de campo) com clube, nível, nota,
   estado, jogos e golos pela seleção; por baixo as regras da convocatória com ✓ e a data de entrega. Aqui não se
   chama nem se tira ninguém.
2. A convocatória faz-se na Observação: cada jogador tem «Convocar»/«Dispensar» (vale logo, sem «Guardar»), coluna
   «Conselho do adjunto» («Deveria ser convocado/dispensado da seleção»), botões «Escolha do adjunto» e «Desfazer»
   (desfaz a última mudança) e as regras por baixo. Os botões «Escolher convocados ›» abrem a Observação.
"""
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
// ===== V6.30 · Plantel e Observação da seleção (como no FM) =====
NT23_NAV[0][1].forEach(x=>{if(x[0]==='call')x[1]='Plantel';});
const NT30={h:{}};
// lista que vai mesmo à prova: a da prova (se já foi sorteada) ou a tua completada pelo adjunto
function nt30Roster(c){
  const st=nt21CallState(c),x=st.x;
  if(st.E?.ro?.[c]?.length)return {st,ro:st.E.ro[c]};
  return {st,ro:nt92Roster(c,x?.d0??healthDay())};
}
function nt30When(c,st){
  const x=st.x,S=nt21S();
  if(!x)return 'Não há provas marcadas para esta seleção.';
  if(st.started)return 'A prova já começou: a lista fica até ao fim.';
  if(st.E)return 'Lista entregue; podes mudá-la na Observação até ao primeiro jogo ('+shortDate(Math.min(...st.E.fx.map(f=>f.d)))+').';
  return 'Entrega até '+shortDate(x.d0-12*DAY)+'. '+(S.call[c]?.length?'Já escolheste '+S.call[c].length+' na Observação.':'Ainda não escolheste: se não escolheres, o adjunto faz a lista.');
}
function nt30Rules(ro){
  const ng=ro.filter(r=>r.role==='GR').length,nf=ro.length-ng;
  const ln=(ok,t,n)=>'<li class="'+(ok?'ok':'no')+'"><b>'+(ok?'✓':'✕')+'</b><span class="nt30-bar"><span style="width:'+Math.min(100,Math.round(n*100))+'%"></span></span>'+esc(t)+'</li>';
  return '<ul class="nt30-rules">'+ln(ng===3,'3 guarda-redes na convocatória ('+ng+'/3)',ng/3)+ln(nf===9,'9 jogadores de campo ('+nf+'/9)',nf/9)+ln(ro.length===12,'12 jogadores no total ('+ro.length+'/12)',ro.length/12)+'</ul>';
}
// «Plantel»: só os convocados
nt21Call=function(c){
  const {st,ro}=nt30Roster(c),S=nt21S(),own=new Set(S.call?.[c]??[]),day=healthDay(),x=st.x,lab=x?NT92_C[x.k].n+' '+x.y:null;
  const L=ro.map(r=>({r,p:Number.isInteger(r.id)?state.players[r.id]:null})).sort((a,b)=>(a.r.role==='GR'?0:1)-(b.r.role==='GR'?0:1)||(b.p?.rating??b.r.rating??0)-(a.p?.rating??a.r.rating??0));
  const rows=L.map(({r,p})=>{
    if(!p)return '<tr><td>'+esc(r.name)+'</td><td>'+esc(roles[r.role]??r.role)+'</td><td>—</td><td class="muted">Fora do jogo</td><td>'+starRow(starsFromRating(r.rating??40))+'</td><td>—</td><td>—</td><td>—</td><td><span class="muted">Escolha do adjunto</span></td></tr>';
    const inj=injuredOn(p,day);
    return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+(p.age??'—')+'</td><td>'+(clubs[p.team]?crestBadge(p.team,16)+' '+esc(club(p.team)):'Sem clube')+'</td><td>'+starRow(starsFromRating(p.rating))+'</td>'+
      '<td>'+mrCell(p)+'</td><td>'+(p.nt91?.c??0)+'</td><td>'+(p.nt91?.g??0)+'</td><td>'+(inj?'<span class="nt21-inj">Lesionado</span>':own.size&&!own.has(p.id)?'<span class="muted">Escolha do adjunto</span>':'<span class="nt23-tag">Convocado</span>')+'</td></tr>';}).join('');
  let warn='';
  try{if(nt23Dual()){const fam=owningClub(state.team),n=L.filter(({p})=>p&&clubs[p.team]&&owningClub(p.team)===fam).length;
    if(n>=6)warn='<p class="nt23-warn">Tens '+n+' jogadores do '+esc(club(state.team))+' na lista. Se houver no país jogadores do mesmo nível que ficam de fora, a imprensa e os adeptos vão criticar.</p>';}}catch(e){console.error(e);}
  return '<section class="fx-month nt30"><header><span>Plantel'+(lab?' · '+esc(lab):'')+'</span><small>'+ro.length+' convocados</small></header>'+warn+
    '<div class="scroll"><table class="fx-table nt21-t"><thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th>Clube</th><th>Nível</th><th>Nota</th><th>Jogos</th><th>Golos</th><th>Estado</th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<div class="nt30-foot"><div><h4>Regras da convocatória'+(lab?' · '+esc(lab):'')+'</h4>'+nt30Rules(ro)+'<p class="muted">'+esc(nt30When(c,st))+'</p></div>'+
    (st.edit?'<button class="primary" data-nt23-pg="obs">Escolher convocados na Observação ›</button>':'')+'</div></section>';
};
// «Observação»: aqui faz-se a convocatória
nt23Obs=function(c){
  const S=nt21S(),F=NT23.f,day=healthDay(),obs=new Set(S.obs?.[c]??[]),{st,ids}=nt23Callable(c),called=new Set(ids),fam=owningClub(state.team);
  const adv=new Set(nt91Pick(c).sel.map(x=>x.id).filter(Number.isInteger));
  let L=state.players.filter(p=>!p.retired&&p.nationality===c);
  if(F.pos!=='all')L=L.filter(p=>p.role===F.pos);
  if(F.age!=='all'){const [a,b]=F.age.split('-').map(Number);L=L.filter(p=>(p.age??30)>=a&&(p.age??30)<=b);}
  if(F.cl==='com')L=L.filter(p=>clubs[p.team]);else if(F.cl==='sem')L=L.filter(p=>!clubs[p.team]);else if(F.cl==='meu')L=L.filter(p=>clubs[p.team]&&owningClub(p.team)===fam);
  if(F.obs===1)L=L.filter(p=>obs.has(p.id)||called.has(p.id));else if(F.obs===2)L=L.filter(p=>called.has(p.id));
  L.sort(F.sort==='age'?(a,b)=>(a.age??30)-(b.age??30)||b.rating-a.rating:F.sort==='caps'?(a,b)=>(b.nt91?.c??0)-(a.nt91?.c??0)||b.rating-a.rating:(a,b)=>{const ca=called.has(a.id),cb=called.has(b.id);return (cb?1:0)-(ca?1:0)||(ca?(a.role==='GR'?0:1)-(b.role==='GR'?0:1):0)||b.rating-a.rating;});
  const tot=L.length;L=L.slice(0,100);
  const sel=(k,opts)=>'<label>'+opts[0]+'<select data-nt23-f="'+k+'">'+opts[1].map(([v,t])=>'<option value="'+v+'"'+(String(F[k])===String(v)?' selected':'')+'>'+t+'</option>').join('')+'</select></label>';
  const gk=ids.filter(i=>state.players[i]?.role==='GR').length,fp=ids.length-gk;
  const filters='<div class="nt23-f">'+sel('pos',['Posição',[['all','Todas'],['GR','Guarda-redes'],['DefesaMedio','Defesa/Médio'],['Avancado','Avançado']]])+
    sel('age',['Idade',[['all','Todas'],['0-21','Até 21'],['0-23','Até 23'],['24-29','24 a 29'],['30-99','30 ou mais']]])+
    sel('cl',['Clube',[['all','Todos'],['com','Com clube'],['sem','Sem clube']].concat(unemp()?[]:[['meu','Do teu clube']])])+
    sel('sort',['Ordenar',[['r','Convocados primeiro'],['age','Idade'],['caps','Internacionalizações']]])+
    sel('obs',['Mostrar',[[0,'Todos'],[1,'Observados e convocados'],[2,'Só convocados']]])+'<span class="muted">'+tot+' jogadores</span>'+
    '<span class="nt30-cnt"><b class="'+(gk===3?'':'nt21-warn')+'">Guarda-redes '+gk+'/3</b><b class="'+(fp===9?'':'nt21-warn')+'">Campo '+fp+'/9</b></span>'+
    (st.edit?'<span class="nt21-act"><button data-nt30="undo"'+((NT30.h[c]??[]).length?'':' disabled')+'>Desfazer</button><button data-nt30="auto">Escolha do adjunto</button></span>':'')+'</div>';
  const tip=(on,p,inj)=>{
    if(on&&inj)return '<span class="nt30-no">Está lesionado: deveria ser dispensado</span>';
    if(on&&!adv.has(p.id))return '<span class="nt30-no">Deveria ser dispensado da seleção</span>';
    if(!on&&adv.has(p.id)&&!inj)return '<span class="nt30-yes">Deveria ser convocado para a seleção</span>';
    return '';};
  const rows=L.map(p=>{const inj=injuredOn(p,day),on=called.has(p.id);
    return '<tr'+(on?' class="nt21-on"':'')+'><td><button class="nt23-star'+(obs.has(p.id)?' on':'')+'" data-nt23-obs="'+p.id+'" aria-pressed="'+obs.has(p.id)+'" title="Observar">★</button></td><td>'+(on?'<span class="nt30-in">C</span> ':'')+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+(p.age??'—')+'</td>'+
      '<td>'+(clubs[p.team]?crestBadge(p.team,16)+' '+esc(club(p.team)):'Sem clube')+'</td><td>'+starRow(starsFromRating(p.rating))+'</td><td>'+mrCell(p)+'</td><td>'+(p.nt91?.c??0)+'</td><td>'+(p.nt91?.g??0)+'</td>'+
      '<td>'+(inj?'<span class="nt21-inj">Lesionado</span> ':'')+tip(on,p,inj)+'</td>'+
      '<td>'+(st.edit?'<button class="nt23-call'+(on?'':' add')+'" data-nt23-call="'+p.id+'">'+(on?'✕ Dispensar':'✓ Convocar')+'</button>':'')+'</td></tr>';}).join('');
  const {ro}=nt30Roster(c);
  let warn='';
  try{if(nt23Dual()&&b86MatchToday())warn='<p class="nt23-warn">Hoje o '+esc(club(state.team))+' joga: a convocatória não pode mudar hoje.</p>';}catch(e){}
  return '<section class="fx-month nt30"><header><span>Observação · jogadores '+esc(nt91De(c))+'</span><small>'+(st.edit?'«Convocar» e «Dispensar» mudam logo a convocatória':'a convocatória está fechada até ao fim da prova')+'</small></header>'+filters+warn+
    '<div class="scroll"><table class="fx-table nt21-t"><thead><tr><th></th><th>Jogador</th><th>Posição</th><th>Idade</th><th>Clube</th><th>Nível</th><th>Nota</th><th>Jogos</th><th>Golos</th><th>Conselho do adjunto</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<div class="nt30-foot"><div><h4>Regras da convocatória</h4>'+nt30Rules(ro)+'<p class="muted">'+esc(nt30When(c,st))+' ★ = em observação. Os lugares que faltarem são completados pelo adjunto; lesionados não vão.</p></div></div></section>';
};
// cada mudança guarda a lista anterior (para «Desfazer»)
function nt30Push(c){const S=nt21S();(NT30.h[c]??=[]).push(S.call?.[c]?S.call[c].slice():null);if(NT30.h[c].length>30)NT30.h[c].shift();}
nt23CallToggle=(prev=>function(c,id){
  const before=JSON.stringify(nt21S().call?.[c]??null);nt30Push(c);
  prev(c,id);
  if(JSON.stringify(nt21S().call?.[c]??null)===before)NT30.h[c].pop();
})(nt23CallToggle);
function nt30Apply(c,ids,msg){
  const S=nt21S(),st=nt21CallState(c);
  if(ids)S.call[c]=ids;else delete S.call[c];
  NT21V.d=null;
  if(st.E)nt21SetRoster(st.E,c,ids?nt21Build(c,st.E.d0,ids):nt92Roster(c,st.E.d0));
  commit(msg);
}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-nt30]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const c=nt21C();if(!c)return;
  const st=nt21CallState(c);if(!st.edit)return;
  if(nt23Dual()&&b86MatchToday())return message('Hoje o '+club(state.team)+' joga: a convocatória não muda no dia de um jogo do clube.');
  const v=t.dataset.nt30;
  if(v==='undo'){const H=NT30.h[c];if(!H?.length)return;nt30Apply(c,H.pop(),'Última mudança desfeita.');return;}
  if(v==='auto'){nt30Push(c);nt30Apply(c,null,'A convocatória fica com a escolha do adjunto.');return;}
},true);
// «Escolher convocados ›» abre a Observação
nt23Hook=(prev=>function(t,v){
  const r=prev(t,v);
  try{if(r&&v==='call'&&NT23.pg==='call'){NT23.pg='obs';render();}}catch(e){console.error(e);}
  return r;
})(nt23Hook);
"""

CSS = r"""
#app .nt30 .nt30-foot{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;padding:10px 14px 4px}
#app .nt30 .nt30-foot h4{margin:0 0 6px;font-size:.78rem;text-transform:uppercase;letter-spacing:.06em}
#app .nt30-rules{list-style:none;margin:0 0 6px;padding:0;display:flex;flex-direction:column;gap:4px}
#app .nt30-rules li{display:flex;align-items:center;gap:10px;font-size:.9rem}
#app .nt30-rules li>b{width:14px;text-align:center}
#app .nt30-rules li.ok>b{color:#5fd38d}
#app .nt30-rules li.no>b{color:#f08a96}
#app .nt30-bar{display:inline-block;width:52px;height:6px;border-radius:3px;background:rgba(255,255,255,.12);overflow:hidden}
#app .nt30-bar>span{display:block;height:100%;background:#ffb347}
#app .nt30-rules li.ok .nt30-bar>span{background:#ffd56e}
#app .nt30-yes{color:#5fd38d;font-size:.85rem}
#app .nt30-no{color:#f08a96;font-size:.85rem}
#app .nt30-cnt{display:flex;gap:12px;margin-left:auto}
#app .nt30 .nt23-f .nt21-act{display:flex;gap:8px}
#app .nt30-in{display:inline-block;min-width:16px;padding:0 3px;border-radius:3px;background:#ffd56e;color:#1a1a1a;font-size:.7rem;font-weight:700;text-align:center}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
