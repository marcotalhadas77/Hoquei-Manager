"""V6.69 — capitães com lista de liderança (prévia aprovada `versoes/previa_lideranca.html`, «A para tds»).
Plantel › Capitães (e Tática › Capitães):
- «Automático» diz quem é o capitão e o vice escolhidos pelo jogo (jogador de campo com mais Liderança, o mais velho
  em caso de empate — a regra que o jogo já usava na ficha do jogo).
- Tabela «Hierarquia do balneário»: Líderes da equipa (até 3, Liderança 14+), Jogadores influentes, Outros, por
  influência (Liderança, épocas no clube, idade, estatuto, jogos pela seleção, ídolo).
- Conselho do adjunto (capitão e vice entre os titulares, pela influência) com «Seguir o conselho»/«Manter como está».
Efeitos (respostas A):
1A. Moral: todas as semanas os líderes contentes ajudam a moral do plantel (+1, capitão +2) e os descontentes puxam-na
    para baixo (−2, capitão −4); entre −6 e +4, aparece nos motivos da Moral do perfil.
2A. Titular com Liderança 15+ que não é capitão nem vice, com um capitão escolhido por ti com 12+ de influência a menos:
    «Esperava ser capitão» na felicidade (−6).
3A. Na força da equipa, quem leva a braçadeira conta 10% a mais: o capitão, ou o vice quando o capitão não está em
    pista (antes só o capitão escolhido à mão); vale também para o capitão automático e para os outros clubes.
O «C» da ficha do jogo, da ficha oficial e do balneário usa o mesmo capitão/vice; «Líder da equipa» no balneário passa
a ser os líderes da hierarquia.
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


# conferências de imprensa: o capitão é o mesmo (escolhido ou automático)
once("let cap=null;try{cap=state.players[state.leadership?.[state.team]?.captain];}catch{}",
     "let cap=null;try{cap=state.players[ld69Roles(state.team).captain];}catch{}", "cf-cap")

JS = r"""
// ===== V6.69 · Capitães e hierarquia do balneário =====
const LD69={c:new Map(),d:null,mk:null,m:null,lk:null,ls:null};
function ld69Stay(p){try{return Math.max(1,fm60Stay(p,fm60Rec(p))||1);}catch{return 1;}}
function ld69Idol(){return state.idol?.year===state.year?state.idol.pid:null;}
function ld69St(p){try{return stOf(p);}catch{return '';}}
// influência no balneário (0–100)
function ld69Inf(p){
  const L=attrOf(p,'Liderança',10),age=p.age??25,st=ld69St(p),nt=p.nt91?.c??0;
  let v=L*3.2+Math.min(10,ld69Stay(p))*1.4+(age>=33?7:age>=30?5:age>=27?3:age>=24?1:0)+({chave:8,titular:6,rotacao:2,dispensavel:-4}[st]??0)+Math.min(7,Math.sqrt(nt)*.8);
  if(p.team===state.team&&p.id===ld69Idol())v+=5;
  return Math.max(0,Math.min(100,Math.round(v)));
}
// capitão automático: jogador de campo com mais Liderança (o mais velho em caso de empate)
function ld69Auto(team){
  return squad(team).filter(p=>p&&!p.retired&&p.role!=='GR')
    .sort((a,b)=>attrOf(b,'Liderança',10)-attrOf(a,'Liderança',10)||(b.age??0)-(a.age??0)||a.id-b.id).map(p=>p.id);
}
function ld69Roles(team){
  if(!(team>=0)||!clubs[team])return {captain:null,vice:null,autoC:true,autoV:true};
  const k=state.today+'|'+(state.transfers?.length??0)+'|'+state.players.length;
  if(LD69.d!==k){LD69.d=k;LD69.c.clear();}
  let A=LD69.c.get(team);if(!A){A=ld69Auto(team);LD69.c.set(team,A);}
  const ex=state.leadership?.[team]??{};
  const ok=id=>id!=null&&state.players[id]&&state.players[id].team===team&&!state.players[id].retired;
  const autoC=!ok(ex.captain),cap=autoC?(A.find(id=>ok(id)&&id!==ex.vice)??A.find(ok)??null):ex.captain;
  const autoV=!(ok(ex.vice)&&ex.vice!==cap),vice=autoV?(A.find(id=>ok(id)&&id!==cap)??null):ex.vice;
  return {captain:cap,vice,autoC,autoV};
}
// hierarquia do balneário
function ld69Hier(team=state.team){
  const R=squad(team).filter(p=>!p.retired).map(p=>({p,inf:ld69Inf(p),L:attrOf(p,'Liderança',10)}))
    .sort((a,b)=>b.inf-a.inf||b.L-a.L||a.p.id-b.p.id);
  const lead=new Set(R.filter(x=>x.L>=14).slice(0,3).map(x=>x.p.id));
  const infl=new Set(R.filter(x=>!lead.has(x.p.id)&&x.inf>=50).slice(0,5).map(x=>x.p.id));
  return {R,lead,infl};
}
function ld69List(a){return a.length<2?(a[0]??''):a.slice(0,-1).join(', ')+' e '+a[a.length-1];}
function ld69Why(x){
  const p=x.p,a=['Liderança '+x.L],s=ld69St(p),y=ld69Stay(p),n=p.nt91?.c??0;
  if(s==='chave')a.push('peça-chave');else if(s==='titular')a.push('titular');
  if(y>=3)a.push(y+' épocas cá dentro');
  if(n>=20)a.push(n+' jogos pela seleção');
  else if((p.age??0)>=30)a.push(p.age+' anos de experiência');
  return ld69List(a.slice(0,3));
}
// conselho do adjunto: capitão e vice entre quem joga, pela influência
function ld69Advice(H){
  if(!H.R.length)return null;
  let pool=H.R.filter(x=>{const s=ld69St(x.p);return s==='chave'||s==='titular';});
  if(pool.length<2)pool=[...H.R].sort((a,b)=>b.p.rating-a.p.rating).slice(0,6).sort((a,b)=>b.inf-a.inf);
  const c=pool[0],v=pool[1]??null;
  const top=H.R[0];let warn='';
  if(top&&top!==c&&top!==v){const s=ld69St(top.p);if(s!=='chave'&&s!=='titular')warn='O '+top.p.name+' é quem mais pesa no balneário, mas joga pouco: com a braçadeira passaria muitos jogos no banco.';}
  return {c,v,warn,key:c.p.id+'|'+(v?.p.id??'')};
}
// 1A · humor dos líderes passa para o grupo (motivo da moral)
function ld69Mood(exclude){
  const R=ld69Roles(state.team),k=state.today+'|'+state.team+'|'+R.captain;
  if(LD69.mk!==k){
    LD69.mk=k;const H=ld69Hier(state.team),ids=new Set(H.lead);if(R.captain!=null)ids.add(R.captain);
    LD69.m=[...ids].map(id=>{const p=state.players[id];if(!p)return [id,0];const t=hapOf(p).tone,w=id===R.captain?2:1;return [id,t==='g'?w:t==='r'?-2*w:0];});
  }
  let s=0;for(const [id,v] of LD69.m)if(id!==exclude)s+=v;
  return Math.max(-6,Math.min(4,s));
}
function ld69Off(){return !!state.match?.nt22;}
moraleFactors=(prev=>function(p,ctx){
  const f=prev(p,ctx);
  try{
    if(p&&p.team===state.team&&!p.retired&&!ld69Off()){
      const v=ld69Mood(p.id);
      if(v>0)f.push(['Bom ambiente no balneário: os líderes estão contentes',v]);
      else if(v<0)f.push(['Líderes do balneário descontentes',v]);
    }
  }catch(e){console.error(e);}
  return f;
})(moraleFactors);
// 2A · esperava ser capitão
function ld69Expects(p){
  if(!p||p.team!==state.team||p.retired||ld69Off())return false;
  if(attrOf(p,'Liderança',10)<15)return false;
  const s=ld69St(p);if(s!=='chave'&&s!=='titular')return false;
  const R=ld69Roles(state.team);if(R.autoC||p.id===R.captain||p.id===R.vice)return false;
  const cap=state.players[R.captain];if(!cap)return false;
  return ld69Inf(p)-ld69Inf(cap)>=12;
}
hapOf=(prev=>function(p){
  const r=prev(p);
  try{
    if(ld69Expects(p)){
      r.reasons=r.reasons.filter(x=>x[1]!=='Sem queixas');r.reasons.push(['-','Esperava ser capitão']);r.s-=6;
      r.tone=r.s>=65?'g':r.s>=45?'y':'r';r.label=r.tone==='g'?'Contente':r.tone==='y'?'Normal':'Descontente';
    }
  }catch(e){console.error(e);}
  return r;
})(hapOf);
// 3A · quem leva a braçadeira (capitão, ou vice quando o capitão não está em pista)
teamSpirit=(prev=>function(five){
  const list=five.filter(Boolean);
  if(!list.length)return 1;
  let R;try{R=ld69Roles(list[0].team);}catch{return prev(five);}
  const ids=list.map(p=>p.id),arm=ids.includes(R.captain)?R.captain:ids.includes(R.vice)?R.vice:null;
  const lead=Math.max(...list.map(p=>attrOf(p,'Liderança',10)*(p.id===arm?1.1:1)));
  const team=average(list.filter(p=>p.role!=='GR').map(p=>attrOf(p,'Trabalho de equipa',10)).concat([10]));
  return 1+(Math.min(20,lead)-10)*.002+(team-10)*.0025;
})(teamSpirit);
captainInPlay=(prev=>function(live){
  try{
    const ids=activeFive(live,state.team),R=ld69Roles(state.team);
    const id=ids.includes(R.captain)?R.captain:ids.includes(R.vice)?R.vice:null;
    if(id!=null&&state.players[id])return state.players[id];
  }catch{}
  return prev(live);
})(captainInPlay);
pm22Captain=(prev=>function(team,ids){
  try{
    if(team>=0&&Array.isArray(ids)){const R=ld69Roles(team);if(ids.includes(R.captain))return R.captain;if(ids.includes(R.vice))return R.vice;}
  }catch{}
  return prev(team,ids);
})(pm22Captain);
// «Líder da equipa» no balneário = líderes da hierarquia
l51Leaders=(prev=>function(ids){
  try{
    if(!L51NT&&!ld69Off()&&ids?.length&&ids.every(id=>state.players[id]?.team===state.team)){
      const k=state.today+'|'+ids.join(',');
      if(LD69.lk!==k){const H=ld69Hier(state.team);LD69.lk=k;LD69.ls=new Set(ids.filter(id=>H.lead.has(id)));}
      return LD69.ls;
    }
  }catch{}
  return prev(ids);
})(l51Leaders);

// ---- página Capitães ----
captainsPage=function(){
  const team=state.team,a=state.leadership?.[team]??{},players=[...squad()].filter(p=>!p.retired).sort((x,y)=>y.rating-x.rating);
  const R=ld69Roles(team),H=ld69Hier(team);
  const sel=k=>'<select data-team-role="'+k+'">'+option('','Automático',a[k]??'')+players.map(p=>option(p.id,(p.shirt?p.shirt+' · ':'')+p.name+' · '+roles[p.role],a[k])).join('')+'</select>';
  const who=(id,auto)=>{const p=state.players[id];return p?(auto?'Automático <i class="ld69-auto">('+playerLink(p)+')</i>':playerLink(p)):'Automático';};
  const caps='<section class="fx-month cap-sec"><header><span>Capitães</span><small>O capitão lidera a equipa em pista; se não estiver em pista, a braçadeira passa para o vice-capitão</small></header>'+
    '<div class="cap-grid"><div class="cap-card"><span class="cap-badge">C</span><div><small>Capitão</small><b>'+who(R.captain,R.autoC)+'</b>'+sel('captain')+'</div></div>'+
    '<div class="cap-card"><span class="cap-badge v">V</span><div><small>Vice-capitão</small><b>'+who(R.vice,R.autoV)+'</b>'+sel('vice')+'</div></div></div></section>';
  const pos={GR:'GR',DefesaMedio:'D/M',Avancado:'AV'};
  const row=x=>{
    const p=x.p,s=ld69St(p),y=ld69Stay(p),n=p.nt91?.c??0;
    const arm=p.id===R.captain?'<span class="ld69-arm" title="Capitão'+(R.autoC?' (automático)':'')+'">C</span>':p.id===R.vice?'<span class="ld69-arm v" title="Vice-capitão'+(R.autoV?' (automático)':'')+'">V</span>':'';
    let hap='';try{hap=hapDot(p);}catch{}
    return '<tr><td>'+(p.shirt?'<span class="ld69-num">'+p.shirt+'</span>':'')+playerLink(p)+'</td>'+
      '<td>'+(pos[p.role]??'')+'</td><td><span class="ld69-at '+(x.L>=14?'hi':x.L>=10?'md':'lo')+'">'+x.L+'</span></td><td>'+(p.age??'—')+'</td>'+
      '<td>'+y+' época'+(y>1?'s':'')+'</td><td>'+(ST_ROLES[s]??'—')+'</td><td>'+(n?n+' jogo'+(n>1?'s':''):'—')+'</td><td>'+hap+'</td>'+
      '<td><span class="ld69-inf"><span><i style="width:'+x.inf+'%"></i></span>'+x.inf+'</span></td><td>'+arm+'</td></tr>';
  };
  const grp=(t,sm,L)=>'<tr class="ld69-grp"><td colspan="10">'+t+'<small>'+sm+'</small></td></tr>'+(L.length?L.map(row).join(''):'<tr><td colspan="10" class="muted">'+(t==='Líderes da equipa'?'Ninguém no plantel tem Liderança 14 ou mais.':'—')+'</td></tr>');
  const lead=H.R.filter(x=>H.lead.has(x.p.id)),infl=H.R.filter(x=>H.infl.has(x.p.id)),rest=H.R.filter(x=>!H.lead.has(x.p.id)&&!H.infl.has(x.p.id));
  const table='<section class="fx-month ld69-hier"><header><span>Hierarquia do balneário</span><small>quem pesa mais no grupo · conta a Liderança, as épocas no clube, a idade, o estatuto e a seleção</small></header>'+
    '<div class="scroll"><table class="ld69-t"><thead><tr><th>Jogador</th><th>Posição</th><th>Liderança</th><th>Idade</th><th>No clube</th><th>Estatuto</th><th>Seleção</th><th>Felicidade</th><th>Influência</th><th></th></tr></thead><tbody>'+
    grp('Líderes da equipa','falam pelo grupo; o humor deles passa para os outros',lead)+
    (infl.length?grp('Jogadores influentes','são ouvidos no balneário',infl):'')+
    grp('Outros','seguem o grupo',rest)+'</tbody></table></div></section>';
  // conselho do adjunto
  const A=ld69Advice(H);let adv='';
  if(A){
    let nm='Adjunto';try{const s=staffOf(team)?.adj;if(s)nm='Adjunto · '+[s.first,s.last].filter(Boolean).join(' ');}catch{}
    const following=!R.autoC&&R.captain===A.c.p.id&&(!A.v||(!R.autoV&&R.vice===A.v.p.id));
    const kept=state.ld69?.dis===A.key;
    const txt='«Para capitão, o <b>'+esc(A.c.p.name)+'</b>: '+esc(ld69Why(A.c))+'.'+(A.v?' Para vice, o <b>'+esc(A.v.p.name)+'</b>: '+esc(ld69Why(A.v))+'.':'')+'»';
    adv='<section class="fx-month ld69-adv"><header><span>Conselho do adjunto</span></header><div class="ld69-advb"><span class="ld69-ini">AD</span><div><small>'+esc(nm)+'</small><p>'+txt+'</p>'+
      (A.warn?'<p class="muted">«'+esc(A.warn)+'»</p>':'')+'</div></div>'+
      (following?'<p class="ld69-ok">✓ Estás a seguir o conselho do adjunto.</p>':
        '<div class="ld69-btns"><button class="primary" data-ld69="follow">Seguir o conselho</button>'+(kept?'<span class="muted">Decidiste manter as tuas escolhas.</span>':'<button data-ld69="keep">Manter como está</button>')+'</div>')+'</section>';
  }
  // como conta (com o estado atual)
  let mood=0;try{mood=ld69Mood(-1);}catch{}
  const exp=players.filter(p=>{try{return ld69Expects(p);}catch{return false;}});
  const now=mood>0?'<span class="pos">agora +'+mood+' (líderes contentes)</span>':mood<0?'<span class="neg">agora '+mood+' (líderes descontentes)</span>':'<span class="muted">agora sem efeito</span>';
  const how='<section class="fx-month ld69-how"><header><span>Como conta</span></header><div class="ld69-hs"><ul>'+
    '<li><b>Em pista:</b> quem leva a braçadeira (o capitão, ou o vice se o capitão sair) conta 10% a mais: até cerca de +2% na força.</li>'+
    '<li><b>Balneário:</b> os líderes resistem mais às tuas palavras.</li>'+
    '<li><b>Moral:</b> todas as semanas os líderes passam o humor ao grupo; o capitão conta a dobrar · '+now+'.</li>'+
    '<li><b>Braçadeira:</b> titulares com Liderança 15+ que fiquem sem ela para alguém com bem menos influência ficam desagradados'+(exp.length?' · <span class="neg">'+ld69List(exp.map(p=>esc(p.name)))+' esperava'+(exp.length>1?'m':'')+' ser capitão</span>':'')+'.</li>'+
    '<li><b>Automático:</b> vai para o jogador de campo com mais Liderança.</li></ul></div></section>';
  return '<div class="ld69-top'+(adv?'':' one')+'">'+caps+adv+'</div><div class="ld69-g">'+table+'<div class="ld69-side">'+how+'</div></div>';
};
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ld69]');if(!b)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(state.match)return message('Durante o jogo não podes mudar os capitães.');
  const A=ld69Advice(ld69Hier(state.team));if(!A)return;
  state.ld69??={};
  if(b.dataset.ld69==='follow'){
    state.leadership??={};const r=state.leadership[state.team]??={};
    r.captain=A.c.p.id;if(A.v)r.vice=A.v.p.id;else delete r.vice;
    state.ld69.dis=null;LD69.mk=null;
    commit('Capitão e vice-capitão escolhidos pelo conselho do adjunto.');
  }else{state.ld69.dis=A.key;render();}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* V6.69 · Capitães e hierarquia do balneário */
#app .ld69-top{display:grid;grid-template-columns:minmax(0,1fr) 520px;gap:14px;align-items:stretch}
#app .ld69-top.one{grid-template-columns:1fr}
#app .ld69-top>.fx-month{margin:0}
#app .ld69-g{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:14px;align-items:stretch;margin-top:14px}
#app .ld69-g>.fx-month,#app .ld69-side .fx-month{margin:0}
#app .ld69-side{position:relative;min-width:0;min-height:260px}
#app .ld69-side>.ld69-how{position:absolute;inset:0;display:flex;flex-direction:column}
#app .ld69-hs{flex:1;min-height:0;overflow:auto}
#app .ld69-auto{font-style:normal;color:var(--muted);font-weight:400}
#app .ld69-t td{white-space:nowrap}
#app .ld69-t tr.ld69-grp td{background:#ffffff08;color:#ffd56e;font-weight:800;text-transform:uppercase;letter-spacing:.1em;font-size:.8rem}
#app .ld69-t tr.ld69-grp td small{color:var(--muted);text-transform:none;letter-spacing:0;font-weight:400;margin-left:8px;font-size:.85rem}
#app .ld69-num{display:inline-block;min-width:22px;text-align:center;background:#ffd56e;color:#1a1200;border-radius:4px;font-weight:800;font-size:.8rem;margin-right:6px;padding:0 3px}
#app .ld69-at{display:inline-block;min-width:26px;text-align:center;border-radius:5px;font-weight:800;padding:1px 4px}
#app .ld69-at.hi{background:#5fd38d22;color:#5fd38d}
#app .ld69-at.md{background:#ffd56e1f;color:#ffd56e}
#app .ld69-at.lo{background:#ffffff10;color:#aab3c5}
#app .ld69-inf{display:flex;align-items:center;gap:8px}
#app .ld69-inf>span{width:100px;height:7px;border-radius:4px;background:#ffffff14;overflow:hidden;display:block}
#app .ld69-inf i{display:block;height:100%;background:linear-gradient(90deg,#8a93a6,#ffd56e)}
#app .ld69-arm{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;font-size:.8rem;font-weight:900;background:#ffd56e;color:#1a1200}
#app .ld69-arm.v{background:#d7dce6}
#app .ld69-advb{display:grid;grid-template-columns:40px 1fr;gap:10px;align-items:start;margin:10px 12px 0;background:#ffffff08;border:1px solid #ffffff14;border-radius:10px;padding:10px 12px}
#app .ld69-advb p{margin:3px 0 0}
#app .ld69-advb small{display:block;font-size:.8rem;letter-spacing:.08em;color:var(--muted);font-weight:800;text-transform:uppercase}
#app .ld69-ini{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:#1c2434;font-weight:800;color:#ffd56e}
#app .ld69-btns{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:8px 12px 10px}
#app .ld69-ok{margin:10px 14px 14px;color:#5fd38d;font-weight:700}
#app .ld69-how ul{margin:0;padding:10px 14px 14px 30px;display:flex;flex-direction:column;gap:6px}
#app .ld69-how .pos{color:#5fd38d}
#app .ld69-how .neg{color:#ef6b6b}
@media (max-width:1500px){#app .ld69-g{grid-template-columns:minmax(0,1fr) 250px}#app .ld69-top{grid-template-columns:minmax(0,1fr) 500px}#app .ld69-inf>span{width:48px}#app .ld69-t th,#app .ld69-t td{padding-left:5px;padding-right:5px}#app .ld69-t tr.ld69-grp td small{display:none}#app .ld69-t{font-size:.92rem}#app .ld69-num{min-width:18px;margin-right:4px}}
@media (max-width:1250px){#app .ld69-g,#app .ld69-top{grid-template-columns:1fr}}
@media (max-height:860px){#app .ld69-top .cap-grid{padding:8px 12px;gap:10px}#app .ld69-top .cap-card{padding:8px 12px}#app .ld69-advb p.muted{display:none}#app .ld69-advb{margin-top:6px;padding:6px 10px}#app .ld69-advb p{font-size:.92rem}#app .ld69-btns{padding:6px 12px 8px}#app .ld69-g{margin-top:10px}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
