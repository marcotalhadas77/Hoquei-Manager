"""V4.17 · Marcar jogos particulares (modelo FM, «Marcar amigável»):
- no Calendário, «Marcar jogo particular» abre uma janela com o calendário do mês (dias livres assinalados,
  os teus jogos em cada dia) e, ao lado, Data, Local e Adversário por grupos (sugeridas, reputação menor/maior,
  estrangeiras, próximas, as tuas equipas B, escolher outro);
- pode ser qualquer equipa (também as da tua liga);
- ao confirmar volta às mensagens; no dia seguinte o clube responde: aceita ou recusa
  (rivalidade, distância, já tem jogo, adversário do campeonato, nível diferente)."""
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
// ===== V4.17 · Marcar jogos particulares (janela com calendário) =====
let frm=null; // {month, day, venue, opp, other, country}
function frReqs(){return state.frRequests??=[];}
function frOwnDay(d){
  const me=state.team,out=[];
  try{for(const g of teamCalendar())if((g.home===me||g.away===me)&&fixtureDay(g)===d)out.push({opp:g.home===me?g.away:g.home,label:g.friendly?'Jogo particular':g.label,home:g.home===me,kind:g.friendly?'fr':'of'});}catch{}
  for(const f of state.friendlies??[])if((f.home===me||f.away===me)&&f.day===d&&!out.some(x=>x.kind==='fr'&&x.opp===(f.home===me?f.away:f.home)))out.push({opp:f.home===me?f.away:f.home,label:'Jogo particular',home:f.home===me,kind:'fr'});
  for(const r of frReqs())if(r.status==='pending'&&r.day===d)out.push({opp:r.opp,label:'Pedido enviado',home:r.venue==='casa',kind:'req'});
  return out;
}
function frWindow(){const dl=friendlyDeadline();return {from:state.today+2*DAY,to:dl};}
function frFree(d){const w=frWindow();return w.to!=null&&d>=w.from&&d<=w.to&&!frOwnDay(d).length;}
function frKm(a,b){try{return Math.round(distanceBetween(travelLocations.get(a),travelLocations.get(b)));}catch{return 0;}}
function frRival(a,b){
  const A=clubs[owningClub(a)],B=clubs[owningClub(b)];if(!A||!B||A===B)return false;
  if(A.country===B.country&&A.city&&A.city===B.city)return true;
  try{return sameLeague(owningClub(a),owningClub(b))&&clubStarValue(A.id)>=4&&clubStarValue(B.id)>=4&&Math.abs(clubStarValue(A.id)-clubStarValue(B.id))<=.5;}catch{return false;}
}
function frGroups(){
  const me=state.team,own=owningClub(me),rep=trRep(me),ctry=clubs[me].country;
  const first=clubs.filter(c=>!parentOf.has(c.id)&&owningClub(c.id)!==own);
  const home=first.filter(c=>c.country===ctry),abroad=first.filter(c=>c.country!==ctry);
  const by=(arr,f)=>arr.slice().sort(f);
  const near=(a,b)=>Math.abs(trRep(a.id)-rep)-Math.abs(trRep(b.id)-rep);
  const g=[
    ['Equipas sugeridas',by(home.filter(c=>Math.abs(trRep(c.id)-rep)<=6&&!frRival(me,c.id)),near).slice(0,6)],
    ['Equipas com maior reputação',by(home.filter(c=>trRep(c.id)>rep+6),(a,b)=>trRep(a.id)-trRep(b.id)).slice(0,8)],
    ['Equipas com menor reputação',by(home.filter(c=>trRep(c.id)<rep-6),(a,b)=>trRep(b.id)-trRep(a.id)).slice(0,8)],
    ['Equipas com maior reputação (estrangeiras)',by(abroad.filter(c=>trRep(c.id)>rep+4),(a,b)=>trRep(a.id)-trRep(b.id)).slice(0,8)],
    ['Equipas com reputação semelhante (estrangeiras)',by(abroad.filter(c=>Math.abs(trRep(c.id)-rep)<=4),near).slice(0,8)],
    ['Equipas com menor reputação (estrangeiras)',by(abroad.filter(c=>trRep(c.id)<rep-4),(a,b)=>trRep(b.id)-trRep(a.id)).slice(0,8)],
    ['Equipas próximas',by(first,(a,b)=>frKm(me,a.id)-frKm(me,b.id)).slice(0,8)],
    ['As tuas equipas',reserveTeams(me).filter(id=>id!==me).map(id=>clubs[id]).filter(Boolean)]
  ];
  return g.filter(([,l])=>l.length);
}
function frOpen(){
  const w=frWindow();if(w.to==null||w.from>w.to)return message('Já não há dias livres para jogos particulares antes do primeiro jogo oficial.');
  let d=w.from;while(d<=w.to&&!frFree(d))d+=DAY;
  const m=new Date(Math.min(d,w.to));
  frm={month:Date.UTC(m.getUTCFullYear(),m.getUTCMonth(),1),day:d<=w.to?d:null,venue:'casa',opp:null,other:false,country:clubs[state.team].country};
  render();
}
function frMonthLabel(ts){const s=new Date(ts).toLocaleDateString('pt-PT',{timeZone:'UTC',month:'long',year:'numeric'});return s.charAt(0).toUpperCase()+s.slice(1);}
function frModal(){
  if(!frm||!state)return '';
  const me=state.team,w=frWindow(),mStart=frm.month,mDate=new Date(mStart);
  const y=mDate.getUTCFullYear(),mo=mDate.getUTCMonth(),dim=new Date(Date.UTC(y,mo+1,0)).getUTCDate();
  const lead=(new Date(mStart).getUTCDay()+6)%7;
  const firstMonth=Date.UTC(new Date(state.today).getUTCFullYear(),new Date(state.today).getUTCMonth(),1);
  const lastMonth=w.to!=null?Date.UTC(new Date(w.to).getUTCFullYear(),new Date(w.to).getUTCMonth(),1):firstMonth;
  let cells='';
  for(let i=0;i<lead;i++)cells+='<div class="frm-day blank"></div>';
  for(let k=1;k<=dim;k++){
    const d=Date.UTC(y,mo,k),games=frOwnDay(d),free=frFree(d),sel=frm.day===d,past=d<state.today;
    cells+='<button type="button" class="frm-day'+(free?' free':'')+(sel?' sel':'')+(past?' past':'')+(d===state.today?' today':'')+'" data-frm-day="'+d+'"'+(free?'':' disabled')+'>'+
      '<span class="frm-n">'+k+'</span>'+(free?'<i class="frm-ring"></i>':'')+
      games.map(g=>'<span class="frm-g '+g.kind+'">'+crestBadge(g.opp,16)+'<b>'+esc(club(g.opp))+'</b><small>'+esc(g.label)+' · '+(g.home?'Casa':'Fora')+'</small></span>').join('')+'</button>';
  }
  const nav='<div class="frm-mnav"><button type="button" data-frm="prev"'+(mStart<=firstMonth?' disabled':'')+'>‹</button><b>'+esc(frMonthLabel(mStart))+'</b><button type="button" data-frm="next"'+(mStart>=lastMonth?' disabled':'')+'>›</button></div>';
  const cal='<div class="frm-cal">'+nav+'<div class="frm-week">'+['Segunda','Terça','Quarta','Quinta','Sexta','Sábado','Domingo'].map(x=>'<span>'+x+'</span>').join('')+'</div><div class="frm-days">'+cells+'</div>'+
    '<p class="frm-leg"><i class="frm-ring"></i> dia livre para marcar · prazo até '+(w.to!=null?shortDate(w.to):'—')+' (uma semana antes do primeiro jogo oficial)</p></div>';
  // painel lateral
  const groups=frGroups();
  const optList=groups.map(([t,l])=>'<optgroup label="'+esc(t)+'">'+l.map(c=>'<option value="'+c.id+'"'+(!frm.other&&frm.opp===c.id?' selected':'')+'>'+esc(c.name)+'</option>').join('')+'</optgroup>').join('');
  const oppSel='<select id="frmOpp"><option value="">Escolhe…</option>'+optList+'<option value="other"'+(frm.other?' selected':'')+'>Escolher outro…</option></select>';
  let other='';
  if(frm.other){
    const withClubs=countries.map((n,i)=>[n,i]).filter(([,i])=>clubs.some(c=>c.country===i&&!parentOf.has(c.id)));
    const list=clubs.filter(c=>c.country===frm.country&&owningClub(c.id)!==owningClub(me)&&!parentOf.has(c.id)).sort((a,b)=>trRep(b.id)-trRep(a.id));
    other='<label>País<select id="frmCountry">'+withClubs.map(([n,i])=>'<option value="'+i+'"'+(i===frm.country?' selected':'')+'>'+esc(n)+'</option>').join('')+'</select></label>'+
      '<label>Clube<select id="frmClub"><option value="">Escolhe…</option>'+list.map(c=>'<option value="'+c.id+'"'+(frm.opp===c.id?' selected':'')+'>'+esc(c.name)+'</option>').join('')+'</select></label>';
  }
  const o=clubs[frm.opp];
  const card=o?'<div class="frm-opp">'+crestBadge(o.id,42)+'<div><b>'+esc(o.name)+'</b><small>'+flagIcon(countries[o.country])+' '+esc(countries[o.country])+(leagues[o.group]?' · '+esc(leagues[o.group]):'')+'</small>'+
    '<small>'+starRow(clubStarValue(o.id))+' · '+frKm(me,o.id).toLocaleString('pt-PT')+' km'+(frRival(me,o.id)?' · <em class="frm-rival">Rival</em>':'')+(owningClub(o.id)!==owningClub(me)&&sameLeague(owningClub(me),owningClub(o.id))?' · <em>Da tua liga</em>':'')+'</small></div></div>':'';
  const ok=frm.day!=null&&frFree(frm.day)&&o;
  const side='<aside class="frm-side"><h4>Marcar jogo particular</h4>'+
    '<div class="frm-row"><span>Data</span><b>'+(frm.day!=null?esc(new Date(frm.day).toLocaleDateString('pt-PT',{timeZone:'UTC',weekday:'long',day:'numeric',month:'long'})):'Escolhe um dia no calendário')+'</b></div>'+
    '<label>Local<select id="frmVenue"><option value="casa"'+(frm.venue==='casa'?' selected':'')+'>Casa</option><option value="fora"'+(frm.venue==='fora'?' selected':'')+'>Fora</option></select></label>'+
    (frm.day!=null?'<h5>'+esc(new Date(frm.day).toLocaleDateString('pt-PT',{timeZone:'UTC',weekday:'long',day:'numeric',month:'long',year:'numeric'}).toUpperCase())+'</h5>':'')+
    '<label>Adversário'+oppSel+'</label>'+other+card+
    '<p class="frm-note">O clube responde no dia seguinte. Pode recusar por rivalidade, distância, por já ter jogo, por seres adversário do campeonato ou por diferença de nível. Em casa recebes a bilheteira; fora pagas a deslocação.</p>'+
    '<div class="frm-act"><button type="button" data-frm="close">Cancelar</button><button type="button" class="primary" data-frm="ok"'+(ok?'':' disabled')+'>Confirmar</button></div></aside>';
  return '<div class="tk-overlay frm-overlay" role="dialog" aria-modal="true"><div class="tk-box frm-box"><header class="frm-head"><div><small>Calendário · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</small><b>Marcar jogo particular</b></div><button class="tk-x" data-frm="close" aria-label="Fechar">×</button></header><div class="frm-grid">'+cal+side+'</div></div></div>';
}
renderView=(prev=>function(){prev();document.body.querySelector('.frm-overlay')?.remove();if(state&&frm&&!state.match&&!state.matchSummary){const d=document.createElement('div');d.innerHTML=frModal();if(d.firstChild)document.body.append(d.firstChild);}})(renderView);
function frSend(){
  const me=state.team;if(!frm||frm.day==null||!frFree(frm.day)||!clubs[frm.opp])return;
  state.frSeq=(state.frSeq??0)+1;
  frReqs().push({id:state.frSeq,opp:frm.opp,day:frm.day,venue:frm.venue,sent:state.today,answer:state.today+DAY,status:'pending'});
  const name=club(frm.opp);frm=null;
  tab=tabs[0];playerPageId=null;
  commit('Pedido de jogo particular enviado ao '+name+'. A resposta chega amanhã.');
}
window.addEventListener('click',e=>{
  if(!state)return;
  const t=e.target.closest?.('[data-frm],[data-frm-day]');if(!t)return;
  e.preventDefault();e.stopImmediatePropagation();if(t.disabled)return;
  if(t.dataset.frmDay){frm.day=Number(t.dataset.frmDay);render();return;}
  const a=t.dataset.frm;
  if(a==='open'){frOpen();return;}
  if(!frm)return;
  if(a==='close'){frm=null;render();return;}
  if(a==='prev'||a==='next'){const d=new Date(frm.month);frm.month=Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+(a==='next'?1:-1),1);render();return;}
  if(a==='ok'){frSend();return;}
},true);
window.addEventListener('change',e=>{
  if(!state||!frm)return;const el=e.target;if(!el?.id?.startsWith('frm'))return;
  e.stopImmediatePropagation();
  if(el.id==='frmVenue')frm.venue=el.value;
  else if(el.id==='frmOpp'){if(el.value==='other'){frm.other=true;frm.opp=null;}else{frm.other=false;frm.opp=el.value===''?null:Number(el.value);}}
  else if(el.id==='frmCountry'){frm.country=Number(el.value);frm.opp=null;}
  else if(el.id==='frmClub')frm.opp=el.value===''?null:Number(el.value);
  render();
},true);
// resposta do clube no dia seguinte
function frDecide(r){
  const me=state.team,o=r.opp;
  if(owningClub(o)===owningClub(me))return null;
  const busy=busyDays(o);if(busy.has(r.day)||busy.has(r.day-DAY)||busy.has(r.day+DAY))return 'já tem um jogo marcado nessa altura';
  if(frRival(me,o)&&Math.random()<.85)return 'não aceita jogar contra um rival';
  if(sameLeague(owningClub(me),owningClub(o))&&Math.random()<.35)return 'não quer mostrar o jogo a um adversário do campeonato';
  const km=frKm(me,o),theyTravel=r.venue==='casa';
  let pd=km>3000?.85:km>1200?.55:km>500?.25:km>200?.08:0;if(!theyTravel)pd*=.4;
  if(Math.random()<pd)return theyTravel?'a viagem é demasiado longa e cara':'fica demasiado longe para receber o jogo nesta altura';
  const gap=trRep(o)-trRep(me);
  if(gap>8){let pr=Math.min(.8,(gap-8)*.05);if(!theyTravel)pr*=.6;if(Math.random()<pr)return 'não tem interesse em defrontar uma equipa de nível inferior';}
  if(gap<-15&&theyTravel&&km>150&&Math.random()<.15)return 'não tem orçamento para a deslocação';
  return null;
}
function frDay(day){
  if(!state||(typeof unemp==='function'&&unemp()))return;
  for(const r of frReqs()){
    if(r.status!=='pending'||day<r.answer)continue;
    const me=state.team;
    let why=null;
    if(frOwnDay(r.day).some(x=>x.kind!=='req'))why='o teu clube já tem jogo nesse dia';
    else if(r.day<=day)why='já não havia tempo para organizar o jogo';
    else why=frDecide(r);
    const when=new Date(r.day).toLocaleDateString('pt-PT',{timeZone:'UTC',weekday:'long',day:'numeric',month:'long'});
    if(why){r.status='refused';r.why=why;
      pushNews({kind:'friendly',mine:true,team:r.opp,text:'O '+club(r.opp)+' recusou o jogo particular de '+when+': '+why+'.'});}
    else{r.status='accepted';
      const home=r.venue==='casa'?me:r.opp,away=home===me?r.opp:me;
      (state.friendlies??=[]).push({day:r.day,home,away,played:false,mine:true});
      pushNews({kind:'friendly',mine:true,team:r.opp,text:'O '+club(r.opp)+' aceitou o jogo particular: '+club(home)+' × '+club(away)+', '+when+'.'});}
  }
  state.frRequests=frReqs().filter(r=>r.status==='pending'||day-r.sent<60*DAY).slice(-30);
}
moodDay=(prev=>function(day){prev(day);try{frDay(day);}catch(e){console.error(e);}})(moodDay);
busyDays=(prev=>function(team){const s=prev(team);try{if(team===state.team)for(const r of frReqs())if(r.status==='pending')s.add(r.day);}catch{}return s;})(busyDays);
// painel no Calendário: botão + lista
friendlyPanel=function(){
  state.friendlies??=[];
  const me=state.team,w=frWindow(),open=w.to!=null&&w.from<=w.to&&state.round===0;
  const mine=state.friendlies.filter(f=>f.home===me||f.away===me).map(f=>({...f,kind:'fr'}));
  const pend=frReqs().filter(r=>r.status==='pending').map(r=>({day:r.day,home:r.venue==='casa'?me:r.opp,away:r.venue==='casa'?r.opp:me,kind:'req'}));
  const rows=[...mine,...pend].sort((a,b)=>a.day-b.day);
  const list=rows.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Dia</th><th>Jogo</th><th>Resultado</th><th>Finanças</th></tr></thead><tbody>'+rows.map(f=>
    '<tr><td>'+shortDate(f.day)+'</td><td>'+crestBadge(f.home,18)+' '+esc(club(f.home))+' × '+esc(club(f.away))+' '+crestBadge(f.away,18)+'</td><td>'+(f.kind==='req'?'<span class="frm-wait">À espera de resposta</span>':f.played?'<b>'+f.a+'–'+f.b+'</b>':'<span class="muted">Agendado</span>')+'</td><td>'+
    (f.kind==='req'?'—':f.played?(f.home===me?'<span class="g">+'+cash(f.gate)+'</span>':f.cost?'<span class="r">−'+cash(f.cost)+'</span>':'—'):(f.home===me?'Bilheteira em casa':'Deslocação'))+'</td></tr>').join('')+'</tbody></table></div>':'';
  const top=open?'<div class="frm-open"><p>Escolhe um dia livre no calendário e o adversário. O clube responde no dia seguinte.</p><button class="primary" data-frm="open">Marcar jogo particular</button></div>':
    '<p class="fx-empty">'+(w.to==null?'Sem competições marcadas.':'O prazo para marcar jogos particulares terminou a '+shortDate(w.to)+' (uma semana antes do primeiro jogo oficial).')+'</p>';
  return '<section class="fx-month fr-sec"><header><span>Jogos particulares</span><small>'+(w.to!=null?'Marcações até '+shortDate(w.to)+' · uma semana antes do primeiro jogo oficial':'')+'</small></header>'+top+list+'</section>';
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.17 · Marcar jogo particular ===== */
.frm-box{width:min(1280px,96vw);max-height:94vh;overflow:auto;padding:0}
.frm-head{display:flex;align-items:center;justify-content:space-between;padding:14px 20px;border-bottom:1px solid #ffffff14}
.frm-head small{display:block;color:#ffd56e;font-size:.72rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase}
.frm-head b{font-size:1.25rem;text-transform:uppercase}
.frm-grid{display:grid;grid-template-columns:1fr 330px;gap:0}
.frm-cal{padding:14px 16px}
.frm-mnav{display:flex;align-items:center;justify-content:center;gap:16px;margin-bottom:10px}
.frm-mnav b{min-width:200px;text-align:center;font-size:1.05rem}
.frm-mnav button{width:34px;height:34px;border-radius:50%;border:1px solid #ffffff22;background:#ffffff0a;color:#fff;font-size:1.2rem;cursor:pointer}
.frm-mnav button:disabled{opacity:.3;cursor:default}
.frm-week,.frm-days{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.frm-week span{text-align:center;font-size:.7rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#aab3c5;padding:4px 0}
.frm-day{position:relative;min-height:92px;display:flex;flex-direction:column;align-items:stretch;gap:3px;padding:5px;border-radius:8px;border:1px solid #ffffff10;background:#ffffff06;color:#e9edf5;text-align:left;font:inherit;cursor:default}
.frm-day.blank{background:none;border:none}
.frm-day.past{opacity:.35}
.frm-day.free{background:#1f6b3a33;border-color:#3ecf6e44;cursor:pointer}
.frm-day.free:hover{background:#1f6b3a66}
.frm-day.sel{background:#3ecf6e;border-color:#3ecf6e;color:#0b1a10}
.frm-day.today .frm-n{background:#ffd56e;color:#1a1a1a;border-radius:6px;padding:0 5px}
.frm-n{align-self:flex-end;font-size:.78rem;font-weight:800}
.frm-ring{position:absolute;left:8px;top:8px;width:13px;height:13px;border-radius:50%;border:2px solid #ffffffaa}
.frm-day.sel .frm-ring{background:#ffd56e;border-color:#ffd56e}
.frm-leg .frm-ring{position:static;display:inline-block;vertical-align:middle;border-color:#3ecf6e}
.frm-g{display:grid;grid-template-columns:auto 1fr;column-gap:5px;align-items:center;padding:3px 5px;border-radius:5px;background:#1d4ed8;font-size:.7rem;line-height:1.15}
.frm-g img,.frm-g .crest{grid-row:span 2}
.frm-g b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.frm-g small{opacity:.8;font-size:.64rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.frm-g.fr{background:#7c3aed}
.frm-g.req{background:#ffffff18;border:1px dashed #ffd56e88}
.frm-leg{margin:10px 2px 0;font-size:.8rem;color:#aab3c5;display:flex;align-items:center;gap:6px}
.frm-side{padding:16px 18px;border-left:1px solid #ffffff14;background:#0d1320;display:flex;flex-direction:column;gap:10px}
.frm-side h4{margin:0;color:#ffd56e;text-transform:uppercase;letter-spacing:.06em;font-size:.95rem}
.frm-side h5{margin:4px 0 0;color:#ffd56e;font-size:.82rem;letter-spacing:.05em}
.frm-side label{display:flex;flex-direction:column;align-items:stretch;text-align:left;gap:4px;font-size:.78rem;color:#aab3c5}
.frm-side select{width:100%}
.frm-side select{padding:8px 10px;border-radius:8px;background:#ffffff0d;border:1px solid #ffffff22;color:#fff;font:inherit}
.frm-side select optgroup{background:#121826;color:#ffd56e}
.frm-side select option{background:#121826;color:#fff}
.frm-row{display:flex;flex-direction:column;gap:2px;font-size:.78rem;color:#aab3c5}
.frm-row b{color:#fff;font-size:.95rem;text-transform:capitalize}
.frm-opp{display:flex;gap:10px;align-items:center;padding:10px;border-radius:10px;background:#ffffff08;border:1px solid #ffffff14}
.frm-opp div{display:flex;flex-direction:column;gap:2px}
.frm-opp small{color:#aab3c5;font-size:.75rem}
.frm-opp em{font-style:normal;color:#ffd56e}
.frm-opp em.frm-rival{color:#ff8f8f;font-weight:800}
.frm-note{font-size:.76rem;color:#aab3c5;margin:0}
.frm-act{display:flex;gap:8px;justify-content:flex-end;margin-top:auto}
.frm-act .primary{background:#ffd56e;color:#1a1a1a;border-color:#ffd56e}
.frm-act .primary:disabled{opacity:.4}
.frm-open{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:6px 0 10px}
.frm-open p{margin:0;color:#aab3c5}
.frm-wait{color:#ffd56e;font-weight:700}
@media (max-width:1000px){.frm-grid{grid-template-columns:1fr}.frm-side{border-left:none;border-top:1px solid #ffffff14}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
