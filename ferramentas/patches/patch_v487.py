"""V4.87 · Menu Tática refeito (pedido do utilizador, com imagem do ecrã de táticas do FM24; só a ideia da disposição):
- Cabeçalho do clube com o próximo jogo e separadores: Visão geral · Instruções individuais · Bolas paradas · Capitães ·
  Adversário (abre o separador Adversário).
- Visão geral em três colunas:
  · esquerda: Estilo tático (os 4 estilos dos treinadores ou Personalizado), Mentalidade (nova, 5 níveis) e três cartões
    Com posse de bola / Em transição / Sem posse de bola com «» Mudar» para escolher ali mesmo;
  · centro: barras de Entrosamento e Intensidade, pista ao alto com o cinco inicial nas posições do sistema (camisola com
    número, função da posição e instrução individual numa lista, nome numa lista para trocar o jogador) e os suplentes ao lado;
  · direita: tabela de seleção (posição, função, nível, jogador, preparação física, moral, posição natural, últimas 5 notas,
    golos e nota média) com os 5 titulares, os 5 suplentes e os outros disponíveis.
- Mentalidade (`state.mentality`, `MENT487`): muito defensiva / defensiva / equilibrada / ofensiva / muito ofensiva —
  ataque ×0,96…×1,04 e defesa ×1,035…×0,965 na força da tua equipa (como o entrosamento), intensidade −5…+6.
- As trocas de jogadores usam a convocatória (`changeCallup`), as instruções as mesmas regras (`state.instructions`),
  as bolas paradas e capitães os mesmos campos (`state.leadership`). O ecrã do jogo ao vivo não muda."""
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
// ===== V4.87 · Menu Tática refeito (visão geral com pista, suplentes e tabela de seleção) =====
const TQ={sub:'geral',open:null};
const MENT487={mdef:{l:'Muito defensiva',a:.96,d:1.035,load:-5},def:{l:'Defensiva',a:.98,d:1.02,load:-2},eq:{l:'Equilibrada',a:1,d:1,load:0},
  of:{l:'Ofensiva',a:1.02,d:.98,load:3},mof:{l:'Muito ofensiva',a:1.04,d:.965,load:6}};
strength=(prev=>function(team,five,plan,instructions){
  const r=prev(...arguments);
  try{
    if(team===state.team&&!unempSafe()&&r){const m=MENT487[state.mentality];
      if(m&&m.a!==1){for(const k of ['organizedAttack','attackingTransition'])if(Number.isFinite(r[k]))r[k]*=m.a;
        for(const k of ['organizedDefense','defensiveTransition'])if(Number.isFinite(r[k]))r[k]*=m.d;
        if(Number.isFinite(r.atk))r.atk*=m.a;if(Number.isFinite(r.def))r.def*=m.d;if(Number.isFinite(r.load))r.load+=m.load;}}
  }catch(e){console.error(e);}
  return r;
})(strength);
// posições de cada sistema na pista ao alto (x,y em % da pista; a baliza atacada fica em cima)
const TQ_POS={
  square:[['AE','Avançado esquerdo',29,22,'f'],['AD','Avançado direito',71,22,'f'],['BE','Base esquerda',29,41,'b'],['BD','Base direita',71,41,'b']],
  diamond:[['PIV','Pivô',50,15,'p'],['ALE','Ala esquerdo',17,29,'f'],['ALD','Ala direito',83,29,'f'],['B','Base',50,42,'b']],
  perimeter:[['PIV','Pivô',50,15,'p'],['EXE','Exterior esquerdo',16,33,'f'],['EXD','Exterior direito',84,33,'f'],['BX','Base exterior',50,43,'b']],
  rotation:[['M','Mobilidade',29,22,'f'],['M','Mobilidade',71,22,'f'],['M','Mobilidade',29,41,'b'],['M','Mobilidade',71,41,'b']],
  dbase:[['PIV','Pivô',50,15,'p'],['MED','Médio',50,29,'f'],['BE','Base esquerda',27,42,'b'],['BD','Base direita',73,42,'b']],
  trio:[['ALE','Ala esquerdo',18,21,'f'],['PIV','Pivô',50,14,'p'],['ALD','Ala direito',82,21,'f'],['B','Base',50,41,'b']]
};
function tqAssign(plan,five){
  const pos=TQ_POS[plan.organizedAttack]??TQ_POS.square,sk=p=>{try{return skillValues(p);}catch{return {};}};
  const base=p=>{const s=sk(p);return (s.positioning??10)+(s.passing??10)+(s.vision??10);},fin=p=>{const s=sk(p);return (s.finishing??10)+(s.shooting??10)+(s.movement??10);};
  let left=five.slice(1).filter(Boolean);const out=new Array(pos.length).fill(null);
  pos.forEach((q,i)=>{if(q[4]==='b'){const p=[...left].sort((a,b)=>base(b)-base(a))[0];if(p){out[i]=p;left=left.filter(x=>x!==p);}}});
  pos.forEach((q,i)=>{if(q[4]==='p'){const p=[...left].sort((a,b)=>fin(b)-fin(a))[0];if(p){out[i]=p;left=left.filter(x=>x!==p);}}});
  pos.forEach((q,i)=>{if(!out[i]&&left.length)out[i]=left.shift();});
  return pos.map((q,i)=>({short:q[0],label:q[1],x:q[2],y:q[3],p:out[i]}));
}
function tqProfile(plan){const i=coachProfiles.findIndex(c=>Object.keys(tacticalPhases).every(k=>c.plan[k]===plan[k]));return i;}
function tqBar(label,v,txt,cls){return '<div class="tq-meter"><span>'+label+'</span><div class="tq-meter-bar'+(cls?' '+cls:'')+'"><i style="width:'+Math.max(2,Math.min(100,v))+'%"></i></div><b>'+txt+'</b></div>';}
function tqRink(plan,slots,five){
  const tint=crestTint(state.team),rules=state.instructions?.[state.team]??{},slotsAll=callupSlots(),avail=sortPlayers(squad().filter(p=>!playerUnavailable(p,healthDay())));
  const svg='<svg class="tq-lines" viewBox="0 0 200 400" preserveAspectRatio="none" aria-hidden="true"><rect x="1.5" y="1.5" width="197" height="397" rx="14" fill="#18466d" stroke="#e6eef7" stroke-width="2"/>'+
    '<line x1="0" y1="200" x2="200" y2="200" stroke="#e6eef7" stroke-width="1.4"/><circle cx="100" cy="200" r="15" fill="none" stroke="#e6eef7" stroke-width="1.4"/><circle cx="100" cy="200" r="1.8" fill="#e6eef7"/>'+
    '<rect x="55" y="27" width="90" height="54" fill="none" stroke="#e6eef7" stroke-width="1.4"/><rect x="55" y="319" width="90" height="54" fill="none" stroke="#e6eef7" stroke-width="1.4"/>'+
    '<rect x="91.5" y="19" width="17" height="8" fill="none" stroke="#ff8f7a" stroke-width="1.8"/><rect x="91.5" y="373" width="17" height="8" fill="none" stroke="#ff8f7a" stroke-width="1.8"/>'+
    '<circle cx="100" cy="81" r="1.8" fill="#e6eef7"/><circle cx="100" cy="101" r="1.8" fill="#e6eef7"/><circle cx="100" cy="319" r="1.8" fill="#e6eef7"/><circle cx="100" cy="299" r="1.8" fill="#e6eef7"/></svg>';
  const shirt=(p,gk)=>'<i class="tq-shirt'+(gk?' gk':'')+'" style="'+(gk?'':'background:'+tint.club+';color:'+tint.ink)+'">'+(p?.shirt??'')+'</i>';
  const pSel=(p,gk)=>{const idx=p?slotsAll.indexOf(p.id):-1;if(idx<0)return '<b class="tq-name">'+(p?esc(surname(p.name)):'—')+'</b>';
    return '<select class="tq-name-sel" data-callup="'+idx+'" aria-label="Trocar jogador">'+avail.filter(x=>(x.role==='GR')===gk).map(x=>option(x.id,surname(x.name)+' · '+starText(x.rating),p.id)).join('')+'</select>';};
  const iSel=p=>'<select class="tq-instr" data-tq-instr="'+p.id+'" aria-label="Instrução individual">'+option('','Sem instrução',rules[p.id]??'')+Object.entries(individualRoles).map(([k,v])=>option(k,v,rules[p.id]??'')).join('')+'</select>';
  const slot=s=>'<div class="tq-slot" style="left:'+s.x+'%;top:'+s.y+'%">'+shirt(s.p,false)+'<span class="tq-role">'+esc(s.short==='M'?'Mobilidade':s.label)+'</span>'+(s.p?iSel(s.p):'')+pSel(s.p,false)+'</div>';
  const gk=five[0];
  return '<div class="tq-rink">'+svg+slots.map(slot).join('')+'<div class="tq-slot" style="left:50%;top:86%">'+shirt(gk,true)+'<span class="tq-role">Guarda-redes</span>'+pSel(gk,true)+'</div></div>';
}
function tqBench(){
  const slots=callupSlots(),avail=sortPlayers(squad().filter(p=>!playerUnavailable(p,healthDay()))),n=slots.slice(5).filter(id=>id!=null).length;
  return '<div class="tq-bench"><h4>Suplentes <small>'+n+'/5</small></h4>'+slots.slice(5).map((id,i)=>{const p=state.players[id],gk=i===0;
    return '<div class="tq-sub"><i class="tq-shirt sm'+(gk?' gk':'')+'">'+(p?.shirt??'')+'</i><div><select data-callup="'+(5+i)+'" aria-label="Suplente '+(i+1)+'">'+(id==null?option('','Sem jogador',''):'')+
      avail.filter(x=>(x.role==='GR')===gk).map(x=>option(x.id,surname(x.name)+' · '+starText(x.rating),id)).join('')+'</select><small>'+(gk?'GR':roles[p?.role]??'')+'</small></div></div>';}).join('')+
    '<button data-act="callup-auto" class="tq-auto">Escolher automaticamente</button></div>';
}
function tqCard(k,title,lines,phases,plan){
  const open=TQ.open===k;
  const opts=open?phases.map(ph=>{const P=tacticalPhases[ph];return '<div class="tq-opts"><small>'+esc(P.label)+'</small>'+Object.entries(P.options).map(([v,l])=>
    '<button data-act="tactic-pick" data-phase="'+ph+'" data-value="'+v+'" data-live="false" aria-pressed="'+(plan[ph]===v)+'">'+esc(l)+'</button>').join('')+'</div>';}).join(''):'';
  return '<section class="tq-card'+(open?' open':'')+'"><h4>'+title+'</h4>'+lines.map(([b,t])=>'<p><b>'+esc(b)+'</b>'+(t?'<span>'+esc(t)+'</span>':'')+'</p>').join('')+opts+
    '<button class="tq-change" data-tq="open:'+k+'">'+(open?'✓ Fechar':'» Mudar')+'</button></section>';
}
function tqTable(slots,five){
  const callup=callupSlots(),bench=callup.slice(5).map(id=>state.players[id]).filter(Boolean),inside=new Set(callup.filter(id=>id!=null));
  const others=sortPlayers(squad().filter(p=>!p.retired&&!inside.has(p.id)));
  const rules=state.instructions?.[state.team]??{};
  const last5=p=>{const L=(p.mrL??[]).slice(-5);return L.length?'<span class="tq-l5">'+L.map(v=>'<i class="'+(v>=7.2?'g':v>=6.2?'y':'r')+'">'+String(v.toFixed(1)).replace('.',',')+'</i>').join('')+'</span>':'<span class="muted">—</span>';};
  const mor=p=>{const v=moraleOf(p);return '<span class="tq-mor '+(v>=65?'g':v>=50?'y':'r')+'" title="'+esc(moraleLabel(v))+'"><i></i>'+v+'</span>';};
  const row=(pos,fun,p,cls)=>p?'<tr class="'+(cls??'')+'"><td class="tq-pos">'+pos+'</td><td class="tq-fun">'+fun+'</td><td>'+stars(p.rating)+'</td><td class="tq-pl">'+playerLink(p)+'</td>'+
    '<td><span class="tq-cond">'+energyBar(prepOf(p))+'<b>'+prepOf(p)+'%</b></span></td><td>'+mor(p)+'</td><td title="'+esc(roles[p.role])+'">'+({GR:'GR',DefesaMedio:'D/M',Avancado:'AV'}[p.role]??roles[p.role])+'</td><td>'+last5(p)+'</td><td>'+(p.goals??0)+'</td><td>'+mrCell(p)+'</td></tr>':
    '<tr class="'+(cls??'')+'"><td class="tq-pos">'+pos+'</td><td class="tq-fun">'+fun+'</td><td colspan="8" class="muted">Sem jogador</td></tr>';
  const fun=(s,p)=>esc(s)+(p&&rules[p.id]?'<small>'+esc(individualRoles[rules[p.id]]??'')+'</small>':'');
  return '<section class="fx-month tq-table"><header><span>Seleção</span><small>'+[...inside].length+'/10 convocados</small></header><div class="tq-scroll"><table class="fx-table"><thead><tr><th>Pos.</th><th>Função</th><th>Nível</th><th>Jogador</th><th>Prep.</th><th>Moral</th><th title="Posição natural">Pos. nat.</th><th>Últimos 5</th><th title="Golos na época">G</th><th>Nota</th></tr></thead><tbody>'+
    row('GR','Guarda-redes',five[0],'tq-start')+slots.map(s=>row(s.short,fun(s.label,s.p),s.p,'tq-start')).join('')+
    bench.map((p,i)=>row('S'+(i+1),'Suplente',p,'tq-bench-row')).join('')+
    (others.length?'<tr class="tq-sep"><td colspan="10">Fora da convocatória</td></tr>'+others.map(p=>row('—',playerUnavailable(p,healthDay())?'Indisponível':'—',p,'tq-out')).join(''):'')+
    '</tbody></table></div></section>';
}
function tqSetPieces(){
  const a=state.leadership?.[state.team]??{},players=[...squad()].filter(p=>!p.retired&&p.role!=='GR').sort((x,y)=>{try{return (skillValues(y).direct??0)-(skillValues(x).direct??0);}catch{return 0;}});
  const sk=p=>{try{return skillValues(p).direct??'—';}catch{return '—';}};
  const sel=k=>'<select data-team-role="'+k+'">'+option('','Automático (o melhor em pista)',a[k]??'')+players.map(p=>option(p.id,(p.shirt?p.shirt+' · ':'')+p.name+' · livres '+sk(p),a[k])).join('')+'</select>';
  const card=(k,l,badge)=>{const p=state.players[a[k]];return '<div class="cap-card"><span class="cap-badge">'+badge+'</span><div><small>'+l+'</small><b>'+(p?playerLink(p):'Automático')+'</b>'+sel(k)+'</div></div>';};
  const top=players.slice(0,6);
  return '<section class="fx-month cap-sec"><header><span>Livres diretos</span><small>Quem bate os livres diretos (falta da 10.ª em diante, cartão azul a um jogador isolado, cartão vermelho)</small></header><div class="cap-grid">'+card('directFirst','1.ª escolha','1')+card('directSecond','2.ª escolha','2')+'</div></section>'+
    '<section class="fx-month cap-sec"><header><span>Penáltis</span><small>Quem bate os penáltis durante o jogo</small></header><div class="cap-grid">'+card('penaltyFirst','1.ª escolha','1')+card('penaltySecond','2.ª escolha','2')+'</div></section>'+
    '<section class="fx-month"><header><span>Os melhores nas bolas paradas</span><small>Atributo Livres diretos (1–20)</small></header><table class="fx-table"><tbody>'+
      top.map(p=>'<tr><td class="tq-pl">'+playerLink(p)+'</td><td>'+roles[p.role]+'</td><td><b>'+sk(p)+'</b></td></tr>').join('')+'</tbody></table></section>';
}
tacticsPage=function(){
  const plan=state.tactic,five=selection(state.team),slots=tqAssign(plan,five),next=managedFixtures()[0];
  const tint=crestTint(state.team).club;
  const subs=[['geral','Visão geral'],['jog','Instruções individuais'],['bp','Bolas paradas'],['cap','Capitães']];
  const sw='<div class="fx-switch vs-switch">'+subs.map(([k,v])=>'<button data-tq="sub:'+k+'"'+(TQ.sub===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+
    '<button data-act="tab" data-id="'+tabs.indexOf('Adversário')+'">Adversário ›</button></div>';
  const nx=next?'Próximo jogo · '+esc(club(next.home))+' × '+esc(club(next.away))+(next.label?' · '+esc(next.label):''):'Sem jogos marcados';
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Tática · '+nx+'</span><h2>'+esc(club(state.team))+'</h2>'+sw+'</div></div></section>';
  let body='';
  if(TQ.sub==='jog')body='<section class="fx-month tq-instr-page"><header><span>Instruções individuais</span><small>Valem para os próximos jogos; durante o jogo mudam-se na Tática do jogo</small></header><div class="tq-pad">'+individualPanel()+'</div></section>';
  else if(TQ.sub==='bp')body=tqSetPieces();
  else if(TQ.sub==='cap')body=captainsPage();
  else{
    const pi=tqProfile(plan),ment=state.mentality??'eq';
    const v=famOf(plan),[fl,fc]=famLabel(v);
    let load=70;try{load=Math.round(strength(state.team).load);}catch{}
    const il=load>=92?'Muito alta':load>=82?'Alta':load>=70?'Média':'Baixa';
    const sys=attackSystems[plan.organizedAttack],def=defenseSystems[plan.organizedDefense];
    const bul=h=>(h??'').split(/\.\s+/).map(s=>s.replace(/\.$/,'')).filter(Boolean).map(s=>[s,'']);
    const left='<div class="tq-left">'+
      '<section class="tq-card tq-style"><h4>Estilo tático</h4><select data-tq-style aria-label="Estilo tático">'+coachProfiles.map((c,i)=>option(String(i),c.label,String(pi))).join('')+(pi<0?option('-1','Personalizado','-1'):'')+'</select>'+
        '<p class="tq-hint">'+esc(pi>=0?coachProfiles[pi].hint:'Combinação feita por ti nas quatro fases do jogo.')+'</p>'+
        '<h4>Mentalidade</h4><select data-tq-ment aria-label="Mentalidade">'+Object.entries(MENT487).map(([k,m])=>option(k,m.l,ment)).join('')+'</select>'+
        '<p class="tq-hint">'+(ment==='eq'?'Equilíbrio entre atacar e defender.':ment.includes('of')?'Mais gente na frente: mais força no ataque, menos na defesa e mais cansaço.':'Mais cuidado atrás: defesa mais forte, ataque mais fraco e menos cansaço.')+'</p></section>'+
      tqCard('oa','Com posse de bola',[['Organização ofensiva · '+sys.label,''],...bul(sys.hint)],['organizedAttack'],plan)+
      tqCard('tr','Em transição',[['Ao recuperar · '+tacticalPhases.attackingTransition.options[plan.attackingTransition],''],['Ao perder · '+tacticalPhases.defensiveTransition.options[plan.defensiveTransition],'']],['attackingTransition','defensiveTransition'],plan)+
      tqCard('od','Sem posse de bola',[['Organização defensiva · '+def.label,''],...bul(def.hint)],['organizedDefense'],plan)+'</div>';
    const mid='<div class="tq-mid"><div class="tq-meters">'+tqBar('Entrosamento',v,v+'% · '+fl,fc)+tqBar('Intensidade',(load-45)*1.6,il,load>=92?'r':load>=82?'y':'g')+'</div>'+
      '<div class="tq-field"><div class="tq-form"><small>Sistema</small><b>'+esc(sys.label)+'</b></div>'+tqRink(plan,slots,five)+tqBench()+'</div></div>';
    body='<div class="tq-grid">'+left+mid+tqTable(slots,five)+'</div>';
  }
  return '<div class="fx-page tq-page">'+hero+body+'</div>';
};
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-tq]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const [k,v]=t.dataset.tq.split(':');
  if(k==='sub'){TQ.sub=v;TQ.open=null;}else if(k==='open')TQ.open=TQ.open===v?null:v;
  render();
},true);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.closest?.('.tq-page'))return;
  try{
    if(el.hasAttribute('data-tq-style')){const c=coachProfiles[Number(el.value)];if(c){state.tactic={...state.tactic,...c.plan};commit('Estilo tático: '+c.label+'.');}}
    else if(el.hasAttribute('data-tq-ment')){if(MENT487[el.value]){state.mentality=el.value;commit('Mentalidade: '+MENT487[el.value].l+'.');}}
    else if(el.dataset.tqInstr!==undefined){const id=Number(el.dataset.tqInstr),value=el.value;
      if(state.players[id]?.team!==state.team||state.players[id].role==='GR'||value!==''&&!Object.hasOwn(individualRoles,value))return;
      state.instructions??={};const rules=state.instructions[state.team]??={};if(value)rules[id]=value;else delete rules[id];save();render();}
  }catch(err){console.error(err);}
});
"""
CSS = r"""
/* ===== V4.87 · Menu Tática refeito ===== */
.tq-grid{display:grid;grid-template-columns:258px 486px minmax(0,1fr);gap:12px;align-items:start}
@media (max-width:1600px){.tq-grid{grid-template-columns:270px minmax(500px,1fr)}.tq-grid>.tq-table{grid-column:1/-1}}
.tq-left{display:flex;flex-direction:column;gap:12px}
.tq-card{border-radius:14px;border:1px solid #ffffff1a;background:#0c121bcc;padding:12px 14px}
.tq-card h4{display:flex;align-items:center;gap:8px;margin:0 0 8px;font-size:.78rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase}
.tq-card h4::before{content:"";width:8px;height:8px;border-radius:50%;background:#ffd56e;box-shadow:0 0 0 3px #ffd56e33}
.tq-card select{width:100%;margin:0 0 6px}
.tq-card p{margin:0 0 4px;font-size:.8rem;color:var(--muted);text-align:center}
.tq-card p b{display:block;color:#fff;font-weight:700}
.tq-card p span{display:block}
.tq-hint{font-size:.74rem!important;margin-bottom:10px!important}
.tq-change{display:block;margin:8px auto 0;background:transparent;border:0;color:#ffd56e;font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-size:.78rem}
.tq-card.open{border-color:#ffd56e66}
.tq-opts{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}
.tq-opts small{width:100%;font-size:.7rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.tq-opts button{font-size:.74rem;padding:5px 10px;border-radius:99px}
.tq-opts button[aria-pressed="true"]{background:#ffd56e;color:#1a1200;border-color:#ffd56e}
.tq-mid{display:flex;flex-direction:column;gap:10px}
.tq-meters{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.tq-meter{border-radius:12px;border:1px solid #ffffff1a;background:#0c121bcc;padding:8px 12px;display:grid;grid-template-columns:auto 1fr;gap:4px 10px;align-items:center}
.tq-meter span{font-size:.7rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e}
.tq-meter b{grid-column:1/-1;font-size:.78rem}
.tq-meter-bar{height:8px;border-radius:99px;background:#ffffff14;overflow:hidden}
.tq-meter-bar i{display:block;height:100%;background:#3ccf7a;border-radius:99px}
.tq-meter-bar.y i{background:#ffd56e}.tq-meter-bar.r i{background:#ff6b5e}
.tq-field{position:relative;display:grid;grid-template-columns:1fr 160px;gap:12px;border-radius:16px;border:1px solid #ffffff1a;background:#0c121bcc;padding:14px}
.tq-form{grid-column:1/-1;text-align:center;line-height:1.1}
.tq-form small{display:block;font-size:.68rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.tq-form b{font-size:1rem;color:#ffd56e}
.tq-rink{position:relative;width:100%;max-width:290px;aspect-ratio:1/1.9;margin:0 auto}
.tq-lines{position:absolute;inset:0;width:100%;height:100%}
.tq-slot{position:absolute;transform:translate(-50%,-20px);display:flex;flex-direction:column;align-items:center;gap:2px;width:112px;z-index:1}
.tq-shirt{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;border:2px solid #fff;font-style:normal;font-weight:900;font-size:.85rem;box-shadow:0 3px 8px #0008}
.tq-shirt.gk{background:#ffd56e;color:#1a1200}
.tq-shirt.sm{width:26px;height:26px;font-size:.72rem;background:#1d2a3a;color:#fff}
.tq-shirt.sm.gk{background:#ffd56e;color:#1a1200}
.tq-role{background:#0c121b;border:1px solid #ffd56e66;color:#ffd56e;border-radius:6px;padding:1px 8px;font-size:.66rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
.tq-slot select{width:100%;font-size:.72rem;padding:2px 4px;border-radius:6px;background:#0c121bee;border:1px solid #ffffff2a;color:#fff}
.tq-slot .tq-instr{color:#9fc3ff;font-size:.66rem}
.tq-name{font-size:.78rem}
.tq-bench{display:flex;flex-direction:column;gap:8px}
.tq-bench h4{margin:0;font-size:.74rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e}
.tq-bench h4 small{color:var(--muted);margin-left:6px}
.tq-sub{display:flex;gap:8px;align-items:center;border-radius:10px;background:#ffffff08;border:1px solid #ffffff12;padding:6px 8px}
.tq-sub>div{flex:1;min-width:0}
.tq-sub select{width:100%;font-size:.74rem;padding:2px 4px}
.tq-sub small{display:block;font-size:.66rem;color:var(--muted)}
.tq-auto{margin-top:4px;font-size:.74rem}
.tq-table{margin:0}
.tq-scroll{overflow-x:auto}
.tq-table td{font-size:.78rem;white-space:nowrap;padding:6px 5px}.tq-table th{padding:8px 5px}.tq-table .mk-tag{display:none}
.tq-table td.tq-pl{text-align:left}
.tq-table td.tq-fun{text-align:left;color:var(--muted)}
.tq-table td.tq-fun small{display:block;color:#9fc3ff;font-size:.68rem}
.tq-pos{font-weight:900;color:#ffd56e}
.tq-start td{background:#ffffff06}
.tq-bench-row .tq-pos{color:var(--muted)}
.tq-sep td{text-align:left;font-size:.68rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);padding-top:14px}
.tq-out td{opacity:.65}
.tq-cond{display:flex;align-items:center;gap:5px;min-width:70px}.tq-cond .energy{flex:1}.tq-cond b{font-size:.72rem}
.tq-mor{display:inline-flex;align-items:center;gap:5px;font-weight:700}.tq-mor i{width:9px;height:9px;border-radius:50%;background:#3ccf7a}
.tq-mor.y i{background:#ffd56e}.tq-mor.r i{background:#ff6b5e}
.tq-l5{display:inline-flex;gap:2px}.tq-l5 i{font-style:normal;font-size:.6rem;font-weight:800;border-radius:4px;padding:1px 2px;background:#3ccf7a33;color:#7ef0a8}
.tq-l5 i.y{background:#ffd56e33;color:#ffd56e}.tq-l5 i.r{background:#ff6b5e33;color:#ff9a90}
.tq-pad{padding:12px 16px}.tq-instr-page .instr-panel>h3{display:none}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
