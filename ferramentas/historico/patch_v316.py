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

# Comentador passa para dentro do centro do jogo, junto do ringue e da última ação
once("matchControlPanel(live)+latestAction(live)+'</aside></section>'+",
     "matchControlPanel(live)+latestAction(live)+commentatorBox(live)+'</aside></section>'+", "commentator-in")
once("commentatorBox(live)+halfTimeReport(live)", "halfTimeReport(live)", "commentator-out")

# Resumo final: cabeçalho próprio em vez do resultado repetido
once("'<button class=\"primary\" data-act=\"close-summary\">'",
     "'<div class=\"summary-head\"><span class=\"summary-tag\">Fim do jogo</span><p>'+esc(matchOutcomeLine(game))+'</p></div><button class=\"primary\" data-act=\"close-summary\">'",
     "summary-head")

JS = r"""
// ===== V3.16 · Dia de jogo reorganizado =====
function matchOutcomeLine(game){
  if(![game.home,game.away].includes(state.team))return result(game).replace(/<[^>]+>/g,'');
  const t=teamResult(game),rival=club(game.home===state.team?game.away:game.home);
  return (t.r==='v'?'Vitória':t.r==='d'?'Derrota':'Empate')+' contra '+rival+' · '+t.gf+'–'+t.ga;
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.16 · Dia de jogo reorganizado ===== */
.match-screen .live-scoreboard{grid-template-columns:minmax(260px,.9fr) minmax(0,2fr);gap:18px}
.match-screen .live-score-side{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:14px}
.match-screen .live-score-side .commentator{grid-column:1/-1;margin:0}
.match-screen .live-score-side .commentator p{font-size:1.12rem}
.match-screen .live-score-main{display:flex;flex-direction:column;gap:10px}
.match-screen .live-score-main .actions{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.match-screen .live-score-main .actions .primary{grid-column:1/-1}
.match-screen .live-score-main .live-stats{margin-top:auto}
/* Momentos decisivos: livre direto e remate adversário */
.match-screen>.panel[aria-live],.match-screen>.chance-panel{border:1px solid #ffd56e;box-shadow:0 0 0 1px #ffd56e55,0 18px 40px -22px #000;
  background:linear-gradient(180deg,rgb(255 213 110 / .1),var(--card) 40%)}
.match-screen>.panel[aria-live] h2,.match-screen>.chance-panel h2{color:#ffd56e}
/* Separadores do jogo como seletor único */
.match-screen nav.match-panels{display:inline-flex;gap:4px;padding:4px;margin:4px 0 14px;border-radius:12px;background:rgb(16 23 33 / .85);border:1px solid var(--line)}
.match-screen nav.match-panels button{border:0;background:transparent;padding:9px 16px;border-radius:9px}
.match-screen nav.match-panels button[aria-current=true]{background:var(--club);color:var(--club-ink)}
/* Resumo final */
.match-bug+.match-scoreboard>.eyebrow,.match-bug+.match-scoreboard>h2,.match-bug+.match-scoreboard>.score{display:none}
.match-bug+.match-scoreboard:not(.live-scoreboard){display:flow-root}
.summary-head{display:grid;gap:4px;margin:0 0 14px}
.summary-tag{font-size:.78rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--club-glow)}
.summary-head p{margin:0;font-size:clamp(1.3rem,2.4vw,1.9rem);font-weight:800;line-height:1.15}
@media(max-width:1100px){.match-screen .live-scoreboard{grid-template-columns:minmax(0,1fr)}}
@media(max-width:700px){.match-screen .live-score-side{grid-template-columns:minmax(0,1fr)}.match-screen nav.match-panels{display:flex;flex-wrap:wrap}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.15", "Versão 3.16")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
