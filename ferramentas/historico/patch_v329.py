import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# IA verifica o desconto de tempo depois de cada lance
once("    runMatchAction(live,live.actionQueue.shift());\n    if(live.pendingChance||live.pendingDirect||oneAction&&live.events.length>previous)return resumeMatch();",
     "    runMatchAction(live,live.actionQueue.shift());\n    if(aiTimeoutCheck(live)&&oneAction)return resumeMatch();\n"
     "    if(live.pendingChance||live.pendingDirect||oneAction&&live.events.length>previous)return resumeMatch();", "engine")
# O teu desconto passa a guardar o minuto
once("  live.timeouts[half]=true;", "  live.timeouts[half]=true;\n  (live.timeoutAt??=[null,null])[half]=live.minute;", "mine")
# Placard: T1/T2 por baixo das faltas
once("+foulPips(count)+'</small></div></div>';", "+foulPips(count)+'</small>'+timeoutPills(game,team,final)+'</div></div>';", "pills")
# Comentador
once("  const text=commentatorLine(live);", "  const text=aiTimeoutLine(live)??commentatorLine(live);", "commentator")
# Resumo final guarda os descontos de tempo
once("minute:matchLength};", "minute:matchLength,timeoutAt:live.timeoutAt??null,aiTimeouts:live.aiTimeouts??null};", "snapshot")
# Jogada a jogada inclui os descontos de tempo das duas equipas
once("  for(const e of g.events){", "  for(const e of withTimeouts(g)){", "feed")
once("    case 'empty-net':return {icon:'<i class=\"pf-ico sub\">S</i>',text:'Jogador extra · sai '+n(e.out)+' · entra '+n(e.in)};",
     "    case 'empty-net':return {icon:'<i class=\"pf-ico sub\">S</i>',text:'Jogador extra · sai '+n(e.out)+' · entra '+n(e.in)};\n"
     "    case 'timeout':return {icon:'<i class=\"pf-ico timeout\">T</i>',text:'Desconto de tempo · '+esc(club(e.team))};", "feedline")

JS = r"""
// ===== V3.29 · Desconto de tempo da IA e indicadores T1/T2 =====
function aiTimeoutCheck(live){
  if(!live||live.pendingChance||live.pendingDirect)return false;
  const team=live.home===state.team?live.away:live.home,half=matchHalf(live);
  live.aiTimeouts??=[null,null];
  if(live.aiTimeouts[half]||live.minute-half*matchLength/2<3)return false;
  const goals=live.events.filter(e=>e.type==='goal');
  const lastTwo=goals.slice(-2);
  const momentum=lastTwo.length===2&&lastTwo.every(e=>e.team===state.team)&&lastTwo[0].minute>=live.minute-4;
  const theirs=team===live.home?live.a:live.b,ours=team===live.home?live.b:live.a;
  const late=half===1&&live.minute>=40&&theirs<ours;
  const tired=activeFive(live,team).map(id=>state.players[id]).filter(p=>p&&p.fitness<50).length>=2;
  if(!momentum&&!late&&!tired)return false;
  live.aiTimeouts[half]={minute:live.minute,reason:momentum?'momentum':late?'late':'tired'};
  for(const id of activeFive(live,team))state.players[id].fitness=Math.min(100,state.players[id].fitness+6);
  return true;
}
function aiTimeoutLine(live){
  const t=live.aiTimeouts?.find(x=>x&&x.minute===live.minute);
  if(!t)return null;
  const them=esc(club(live.home===state.team?live.away:live.home)),us=esc(club(state.team));
  return {momentum:'Desconto de tempo para '+them+'. O treinador quer travar o bom momento de '+us+'.',
    late:them+' pede tempo. Está a perder e precisa de reagir já.',
    tired:them+' para o jogo para dar fôlego aos jogadores, que estão a acusar o cansaço.'}[t.reason];
}
function timeoutMinutes(g,team){
  const src=g.sheet??g;
  if(team===state.team){
    const at=src.timeoutAt??g.timeoutAt,used=g.timeouts??src.timeouts??[];
    return [0,1].map(h=>at?.[h]??(used[h]?'?':null));
  }
  return [0,1].map(h=>(src.aiTimeouts??g.aiTimeouts)?.[h]?.minute??null);
}
function timeoutPills(g,team,final){
  const used=timeoutMinutes(g,team),half=final?2:matchHalf(g);
  return '<span class="to-pills" aria-label="Descontos de tempo">'+[0,1].map(h=>{
    const m=used[h],state_=m!=null?'used':h<half?'past':'open';
    const title='Desconto de tempo da '+(h+1)+'.ª parte · '+(m!=null?'pedido'+(m==='?'?'':' aos '+m+'′'):h<half?'não usado':'disponível');
    return '<i class="to-pill '+state_+'" title="'+title+'">T'+(h+1)+(m!=null&&m!=='?'?' · '+m+'′':'')+'</i>';
  }).join('')+'</span>';
}
function withTimeouts(g){
  const list=[...g.events],extra=[];
  for(const team of [g.home,g.away])timeoutMinutes(g,team).forEach(m=>{if(Number.isFinite(m))extra.push({type:'timeout',team,minute:m});});
  for(const t of extra){
    const at=list.findIndex(e=>e.minute>t.minute);
    list.splice(at<0?list.length:at,0,t);
  }
  return list;
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.29 · Indicadores de desconto de tempo ===== */
.to-pills{display:flex;gap:4px;margin-top:4px}
.bug-team.away .to-pills{justify-content:flex-end}
.to-pill{font-style:normal;font-size:.66rem;font-weight:800;padding:1px 7px;border-radius:99px;border:1px solid #ffffff40;color:var(--muted);font-variant-numeric:tabular-nums}
.to-pill.open{color:var(--ink);border-color:#ffffff73}
.to-pill.used{background:#ffd56e;border-color:#ffd56e;color:#1a1200}
.to-pill.past{opacity:.4;text-decoration:line-through}
.pf-ico.timeout{background:#ffd56e;color:#1a1200}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.28", "Versão 3.29")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
