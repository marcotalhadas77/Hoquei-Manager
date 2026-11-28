import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("teamSheets(live)+'</div>'+commentatorBox(live)","teamSheets(live)+'</div>'","remove-old")
once("lastGoal.a+'–'+lastGoal.b+'</small></div>':'')+\n","lastGoal.a+'–'+lastGoal.b+'</small></div>':'')+\n    (!final&&state.match===game?commentatorStrip(game):'')+\n","bug")
JS=r"""
// ===== V3.33 · Comentador dentro do placard =====
function commentatorStrip(live){
  const text=aiTimeoutLine(live)??commentatorLine(live);
  return text?'<div class="bug-commentator" aria-live="polite"><span class="bug-commentator-label">Comentador</span><p>'+text+'</p></div>':'';
}
"""
once("\n// ===== V3.1 · Menu lateral",JS+"\n// ===== V3.1 · Menu lateral","js")
CSS=r"""
/* ===== V3.33 · Comentador no placard ===== */
.bug-commentator{grid-column:1/-1;display:flex;align-items:center;gap:14px;padding:10px 16px;border-radius:12px;background:rgb(0 0 0 / .32);border:1px solid #ffffff1a}
.bug-commentator-label{display:flex;align-items:center;gap:8px;flex:none;font-size:.72rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--club-glow)}
.bug-commentator-label::before{content:"";width:9px;height:9px;border-radius:50%;background:#ff3b30;box-shadow:0 0 0 3px #ff3b3033;animation:on-air 1.6s ease-in-out infinite}
.bug-commentator p{margin:0;font-size:1.05rem;line-height:1.45}
@media(max-width:700px){.bug-commentator{flex-direction:column;align-items:flex-start;gap:4px}}
@media(prefers-reduced-motion:reduce){.bug-commentator-label::before{animation:none}}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.32","Versão 3.33")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
