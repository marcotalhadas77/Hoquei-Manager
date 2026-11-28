import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("advanceButtons+matchPageButtons(live)+timeoutPanel(live)+decisionInsight(live)+'</div>",
     "advanceButtons+matchPageButtons(live)+benchSituation(live)+timeoutPanel(live)+decisionInsight(live)+'</div>","bench")
JS=r"""
// ===== V3.36 · Banco técnico no mesmo formato das estatísticas =====
function benchSituation(live){
  if(live.pendingChance||live.pendingDirect)return '';
  const [th,ta]=teamColours(live.home,live.away);
  const toDirect=count=>Math.max(0,nextDirectFoul(count)-count);
  const energy=team=>{const ps=activeFive(live,team).map(id=>state.players[id]).filter(Boolean);return ps.length?Math.round(ps.reduce((s,p)=>s+p.fitness,0)/ps.length):0;};
  const used=team=>timeoutMinutes(live,team).filter(m=>m!=null).length;
  const rows=[
    ['Faltas até ao livre direto',toDirect(live.fouls.a),toDirect(live.fouls.b),''],
    ['Energia média em pista',energy(live.home),energy(live.away),'%'],
    ['Descontos de tempo usados',used(live.home),used(live.away),'/2']
  ];
  return '<div class="bench-situation"><div class="live-stats-head"><span>'+esc(club(live.home))+'</span><span>Situação</span><span>'+esc(club(live.away))+'</span></div>'+
    rows.map(([label,h,a,unit])=>{const total=Math.max(1,h+a);
      return '<div class="stat-row"><b>'+h+unit+'</b><span>'+label+'</span><b>'+a+unit+'</b><div class="stat-bar"><i style="width:'+(100*h/total)+'%;background:'+th+'"></i><i style="width:'+(100*a/total)+'%;background:'+ta+'"></i></div></div>';
    }).join('')+'</div>';
}
"""
once("\n// ===== V3.1 · Menu lateral",JS+"\n// ===== V3.1 · Menu lateral","js")
CSS=r"""
/* ===== V3.36 · Banco técnico e estatísticas uniformes ===== */
.match-screen .live-scoreboard{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.match-screen .live-score-main>small{display:none}
.match-screen .live-score-main .key-hint{order:99;margin-top:auto;padding-top:8px;border-top:1px solid var(--line)}
.match-screen .live-score-main .actions{gap:8px}
.match-screen .live-score-main .actions .primary{padding:14px;font-size:1.1rem}
.match-screen .live-score-main .page-links button,.match-screen .live-score-main .actions button:not(.primary){padding:9px 12px}
.bench-situation{padding-top:12px;border-top:1px solid var(--line)}
.bench-situation .stat-row,.match-screen .match-centre .stat-row{font-size:.82rem;margin:7px 0}
.match-screen .live-score-main .interaction-box{align-items:center}
.match-screen .live-score-main .interaction-box strong{font-size:.9rem}
.match-screen .match-centre .centre-sub,.match-screen .live-stats-head{font-size:.72rem}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.35","Versão 3.36")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
