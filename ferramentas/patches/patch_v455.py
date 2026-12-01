"""V4.55 · Ideias do CM4 no motor de jogo:
- Entrosamento da tática (o CM4 guarda a familiaridade de cada equipa com a sua tática): a tua equipa conhece cada
  tática de 0 a 100; sobe ao jogar com ela (+3 por jogo) e ao treinar a área Tática nos planos (todos os dias);
  as táticas que não usas vão esquecendo devagar; mudar só uma parte da tática aproveita o que já se sabe.
  Efeito na força da equipa no jogo: de −6% (tática nova) a +3% (tática bem trabalhada); 66 = neutro.
  Os outros clubes jogam sempre a mesma tática (entrosamento normal).
- Cansaço: nos duelos das jogadas, abaixo de 60% de energia o rendimento cai mais depressa.
Tática › caixa «Entrosamento da tática» com a percentagem, o efeito e como subir."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# cansaço mais pesado nos duelos (abaixo de 60% de energia)
once("const k=skillValues(p),m=(.7+.003*(p.fitness??80))*playerMult(p);",
     "const fit=p.fitness??80,k=skillValues(p),m=(fit>=60?.7+.003*fit:.88-(60-fit)*.008)*playerMult(p);", "fatigue")

JS = r"""
// ===== V4.55 · Entrosamento da tática =====
const FAM_KEYS=['organizedAttack','attackingTransition','defensiveTransition','organizedDefense'];
const famKey=plan=>FAM_KEYS.map(k=>plan?.[k]??'').join('|');
function famStore(){
  const f=state.fam??={};
  if(f.team!==state.team){state.fam={team:state.team,v:{}};}
  const v=state.fam.v;const k=famKey(state.tactic);if(v[k]==null)v[k]=70;
  return v;
}
function famOf(plan){
  if(!state?.tactic)return 66;
  const v=famStore(),parts=famKey(plan).split('|');let best=0;
  for(const [k,val] of Object.entries(v)){const kp=k.split('|');const same=kp.filter((x,i)=>x===parts[i]).length;best=Math.max(best,val*(.2+.8*same/4));}
  return Math.round(best);
}
const famFactor=v=>v>=66?1+(v-66)*.03/34:1-(66-v)*.06/66;
strength=(prev=>function(team,five,plan,instructions){
  const r=prev(...arguments);
  try{
    if(team===state.team&&!unempSafe()&&r){
      const f=famFactor(famOf(arguments.length>=3&&plan?plan:state.tactic));
      for(const k of ['organizedAttack','attackingTransition','organizedDefense','defensiveTransition'])if(Number.isFinite(r[k]))r[k]*=f;
    }
  }catch(e){console.error(e);}
  return r;
})(strength);
tpDay=(prev=>function(day){
  prev(day);
  try{
    if(!state?.tactic||unempSafe())return;
    const v=famStore(),cur=famKey(state.tactic);
    const pl=squad().filter(p=>!p.retired);
    const tat=pl.length?pl.reduce((s,p)=>s+tpIntensities(p).tat,0)/pl.length:0;
    v[cur]=Math.min(100,v[cur]+.06+.16*tat);
    for(const k of Object.keys(v))if(k!==cur){v[k]=Math.max(0,v[k]-.15);if(v[k]<=1)delete v[k];}
  }catch(e){console.error(e);}
})(tpDay);
finishLive=(prev=>function(){
  const live=state?.match;let used=null;
  try{if(live&&[live.home,live.away].includes(state.team))used=famKey(live.tactic??state.tactic);}catch{}
  const r=prev();
  try{if(used){const v=famStore();v[used]=Math.min(100,(v[used]??famOf(live.tactic??state.tactic))+3);}}catch(e){console.error(e);}
  return r;
})(finishLive);
function famLabel(v){return v>=85?['Excelente','g']:v>=66?['Bom','g']:v>=45?['Razoável','y']:['Fraco','r'];}
tacticsPage=(prev=>function(){
  let html=prev();
  try{
    const v=famOf(state.tactic),[l,c]=famLabel(v),f=famFactor(v),pct=Math.round((f-1)*1000)/10;
    const box='<section class="fx-month fam-box"><header><span>Entrosamento da tática</span><small class="'+c+'">'+l+' · '+v+'%</small></header>'+
      '<div class="tr-bar fam-bar"><div class="pc-bar'+(v<45?' low':'')+'"><span style="width:'+v+'%"></span></div><b>'+v+'%</b></div>'+
      '<p class="tr-how">Quanto melhor a equipa conhece esta tática, mais rende nos jogos: agora '+(pct>=0?'+':'')+String(pct).replace('.',',')+'% na força da equipa. '+
      'Sobe ao jogar com esta tática e ao treinar a área Tática nos planos de treino. Mudar a tática faz baixar o entrosamento (mudar só uma parte aproveita o que a equipa já sabe).</p></section>';
    html=html.replace('<section class="panel open-panel tactics-page"><h2>Tática e instruções</h2>','<section class="panel open-panel tactics-page"><h2>Tática e instruções</h2>'+box);
  }catch(e){console.error(e);}
  return html;
})(tacticsPage);
"""
CSS = r"""
/* V4.55 · entrosamento */
.fam-box{margin:10px 0 14px}
.fam-bar{padding:10px 16px 0}
.fam-bar .pc-bar{flex:1}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
