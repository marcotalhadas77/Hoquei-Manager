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

# ---------- Fim do jogo sem «Fim do jogo» nem «Última ação» ----------
once("'<section class=\"panel hero match-scoreboard\">'+latestAction(game)+",
     "'<section class=\"panel hero match-scoreboard summary-bar\">'+", "no-latest")
once("'<div class=\"summary-head\"><span class=\"summary-tag\">Fim do jogo</span><p>'+esc(matchOutcomeLine(game))+'</p></div>",
     "'<div class=\"summary-head\"><p>'+esc(matchOutcomeLine(game))+'</p><small>'+esc(game.label)+(game.stage?' · '+esc(game.stage):'')+' · '+matchDate(game)+'</small></div>", "head")

# ---------- Taça vetorizada no painel de troféu ----------
once("""    '<svg class="trophy-cup" viewBox="0 0 64 64" aria-hidden="true"><path d="M18 8h28v10c0 10-6 17-14 17S18 28 18 18z" fill="#ffd56e"/>'+
    '<path d="M18 12H9c0 9 5 14 11 14M46 12h9c0 9-5 14-11 14" fill="none" stroke="#ffd56e" stroke-width="3.5"/>'+
    '<rect x="29" y="34" width="6" height="10" fill="#e8b93e"/><rect x="21" y="44" width="22" height="6" rx="2" fill="#ffd56e"/><rect x="17" y="50" width="30" height="6" rx="2" fill="#e8b93e"/></svg></section>';""",
     """    trophyArt(t.label)+'</section>';""", "cup")

JS = r"""
// ===== V3.40 · Troféus desenhados =====
function eliteCupSvg(){
  // Espiral dourada em cone à volta de dois stiques vermelhos, coroa dourada e base prateada com placa.
  const levels=8,top=32,bottom=150;
  let back='',front='';
  for(let i=0;i<levels;i++){
    const t=i/(levels-1),y=top+(bottom-top)*t,rx=44-32*t,ry=rx*.26,w=9.5-4.5*t,dy=(bottom-top)/(levels-1)/2;
    back+='<path d="M'+(60-rx).toFixed(1)+' '+y.toFixed(1)+' A'+rx.toFixed(1)+' '+ry.toFixed(1)+' 0 0 1 '+(60+rx).toFixed(1)+' '+(y+dy*.15).toFixed(1)+'" stroke="url(#ec-back)" stroke-width="'+w.toFixed(1)+'" fill="none"/>';
    front+='<path d="M'+(60-rx).toFixed(1)+' '+y.toFixed(1)+' A'+rx.toFixed(1)+' '+ry.toFixed(1)+' 0 0 0 '+(60+rx).toFixed(1)+' '+(y+dy).toFixed(1)+'" stroke="url(#ec-gold)" stroke-width="'+w.toFixed(1)+'" fill="none"/>';
  }
  const petals=Array.from({length:11},(_,i)=>{const a=-75+i*15;return '<path d="M60 170 Q56 158 60 150 Q64 158 60 170Z" fill="url(#ec-gold)" stroke="#8a6a2a" stroke-width=".5" transform="rotate('+a+' 60 172)"/>';}).join('');
  return '<svg class="trophy-art elite" viewBox="0 0 120 210" role="img" aria-label="Taça da Elite Cup">'+
    '<defs><linearGradient id="ec-gold" x1="0" x2="1"><stop offset="0" stop-color="#8f6d2c"/><stop offset=".28" stop-color="#e9d39a"/><stop offset=".55" stop-color="#b8924a"/><stop offset=".78" stop-color="#f4e4b8"/><stop offset="1" stop-color="#94733a"/></linearGradient>'+
    '<linearGradient id="ec-back" x1="0" x2="1"><stop offset="0" stop-color="#6e5424"/><stop offset=".5" stop-color="#a5834a"/><stop offset="1" stop-color="#6e5424"/></linearGradient>'+
    '<linearGradient id="ec-silver" x1="0" x2="1"><stop offset="0" stop-color="#8d949c"/><stop offset=".3" stop-color="#f5f7f9"/><stop offset=".55" stop-color="#b3bac2"/><stop offset=".8" stop-color="#eef1f4"/><stop offset="1" stop-color="#7f868e"/></linearGradient>'+
    '<linearGradient id="ec-red" x1="0" x2="1"><stop offset="0" stop-color="#9e0d22"/><stop offset=".5" stop-color="#e2233a"/><stop offset="1" stop-color="#a50f25"/></linearGradient></defs>'+
    back+
    '<rect x="52.5" y="26" width="5" height="130" rx="1" fill="url(#ec-red)"/><rect x="62.5" y="12" width="5" height="144" rx="1" fill="url(#ec-red)"/>'+
    '<path d="M52.5 26 L57.5 20 L57.5 26Z" fill="#c8102e"/><path d="M62.5 12 L67.5 6 L67.5 12Z" fill="#c8102e"/>'+
    front+
    '<circle cx="55" cy="40" r="3.4" fill="url(#ec-red)" stroke="#6e0a18" stroke-width=".6"/><circle cx="65" cy="39" r="3.4" fill="url(#ec-red)" stroke="#6e0a18" stroke-width=".6"/>'+
    '<rect x="52" y="150" width="16" height="10" rx="2" fill="url(#ec-gold)"/>'+petals+'<ellipse cx="60" cy="168" rx="15" ry="3.5" fill="#b8924a"/>'+
    '<path d="M24 202 Q24 170 60 165 Q96 170 96 202 Z" fill="url(#ec-silver)"/>'+
    '<rect x="20" y="200" width="80" height="6" rx="2" fill="url(#ec-silver)"/>'+
    '<rect x="46" y="182" width="28" height="11" rx="1.5" fill="#d7dbe0" stroke="#7f868e" stroke-width=".6"/>'+
    '<text x="60" y="190" text-anchor="middle" font-family="Archivo,system-ui,sans-serif" font-size="6.2" font-weight="800" fill="#2b3a4f">Vencedor</text></svg>';
}
function genericCupSvg(){
  return '<svg class="trophy-art" viewBox="0 0 64 64" aria-hidden="true"><path d="M18 8h28v10c0 10-6 17-14 17S18 28 18 18z" fill="#ffd56e"/>'+
    '<path d="M18 12H9c0 9 5 14 11 14M46 12h9c0 9-5 14-11 14" fill="none" stroke="#ffd56e" stroke-width="3.5"/>'+
    '<rect x="29" y="34" width="6" height="10" fill="#e8b93e"/><rect x="21" y="44" width="22" height="6" rx="2" fill="#ffd56e"/><rect x="17" y="50" width="30" height="6" rx="2" fill="#e8b93e"/></svg>';
}
function trophyArt(label){return label==='Elite Cup'?eliteCupSvg():genericCupSvg();}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.40 · Fim do jogo e troféus ===== */
.summary-bar{display:flex!important;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:16px 20px}
.summary-bar .summary-head{margin:0;display:grid;gap:4px}
.summary-bar .summary-head p{font-size:clamp(1.2rem,2.2vw,1.7rem)}
.summary-bar .summary-head small{color:var(--muted)}
.summary-bar [data-act=close-summary]{padding:12px 22px;font-size:1rem}
.trophy-art{width:64px;height:64px;flex:none;filter:drop-shadow(0 8px 14px #000a)}
.trophy-art.elite{width:auto;height:150px}
.trophy-banner:not(.mine) .trophy-art{opacity:.4}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.39", "Versão 3.40")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
