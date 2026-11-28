import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

m = re.search(r"    \$\('app'\)\.innerHTML='<section class=\"panel hero\"><h2>Começar carreira</h2>.*?</section>';\n", html)
if not m: raise SystemExit("setup")
html = html[:m.start()] + "    for(const id of ['advanceDay','todayChip','saveGame','closeSummary'])$(id).hidden=true;\n    $('app').innerHTML=setupScreen();\n" + html[m.end():]

once("    case 'start':", "    case 'setup-country':setupCountry=id;setupClub=null;render();break;\n"
     "    case 'setup-club':setupClub=id;render();break;\n    case 'start':", "click")

JS = r"""
// ===== V3.48 · Ecrã de nova carreira =====
let setupClub=null,setupLevels=null;
function setupLevel(c){
  setupLevels??=clubs.map(x=>clubBase(x)).sort((a,b)=>a-b);
  const rank=setupLevels.findIndex(v=>v>=clubBase(c))/Math.max(1,setupLevels.length-1);
  return Math.max(1,Math.min(5,Math.ceil(rank*5)));
}
function setupScreen(){
  const list=clubs.filter(c=>c.country===setupCountry&&(setupCountry!==0||c.group===setupGroup));
  if(!list.some(c=>c.id===setupClub))setupClub=list[0]?.id??null;
  const sel=clubs[setupClub],arena=sel?clubArenas.get(sel.id):null,city=sel?travelLocations.get(sel.id)?.city:null;
  const withClubs=countries.map((name,i)=>({name,i})).filter(({i})=>clubs.some(c=>c.country===i));
  const level=sel?setupLevel(sel):0;
  return '<section class="panel setup-screen">'+
    '<header class="setup-head"><div class="eyebrow">Novo jogo · Época 2026/27</div><h2>Escolhe o teu clube</h2>'+
    '<p>Clubes reais, plantéis atualizados e três divisões em Portugal. Escolhe o país, a divisão e o clube que vais levar à glória.</p></header>'+
    '<div class="setup-countries" role="group" aria-label="País">'+withClubs.map(({name,i})=>'<button data-act="setup-country" data-id="'+i+'"'+(i===setupCountry?' class="on" aria-pressed="true"':'')+'>'+esc(name)+'</button>').join('')+'</div>'+
    (setupCountry===0?'<label class="setup-division">Divisão e zona <select id="setupGroup">'+[0,...second,...third].map(i=>option(i,leagues[i],setupGroup)).join('')+'</select></label>':'')+
    '<div class="setup-body"><div class="setup-clubs">'+list.map(c=>'<button class="setup-club'+(c.id===setupClub?' on':'')+'" data-act="setup-club" data-id="'+c.id+'"'+(c.id===setupClub?' aria-pressed="true"':'')+'>'+
      crestBadge(c.id,44)+'<span>'+esc(c.name)+'</span></button>').join('')+'</div>'+
    (sel?'<aside class="setup-preview">'+crestBadge(sel.id,120)+'<h3>'+esc(sel.name)+'</h3>'+
      '<p>'+esc(countries[sel.country])+(sel.country===0?' · '+esc(leagues[sel.group]):'')+'</p>'+
      '<dl><div><dt>Pavilhão</dt><dd>'+esc(arena?.name??city??'Por confirmar')+'</dd></div>'+
      (arena?.capacity?'<div><dt>Lotação</dt><dd>'+arena.capacity.toLocaleString('pt-PT')+' lugares</dd></div>':'')+
      '<div><dt>Nível do clube</dt><dd class="setup-stars" aria-label="'+level+' em 5">'+'★'.repeat(level)+'<span>'+'★'.repeat(5-level)+'</span></dd></div></dl>'+
      '<input type="hidden" id="setupTeam" value="'+sel.id+'"><button class="primary setup-start" data-act="start">Começar carreira</button></aside>':'')+
    '</div></section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.48 · Nova carreira e letra uniforme ===== */
button,select,input,textarea{font-family:inherit}
.today-chip[hidden],.menu-mini[hidden]{display:none!important}
.setup-screen{display:grid;gap:18px;padding:26px 28px}
.setup-head h2{margin:4px 0 6px;font-size:clamp(1.6rem,3vw,2.3rem);font-weight:800;text-transform:uppercase;letter-spacing:.01em}
.setup-head p{margin:0;color:var(--muted);max-width:70ch}
.setup-countries{display:flex;gap:8px;flex-wrap:wrap}
.setup-countries button{padding:8px 14px;border-radius:99px;font-weight:700;font-size:.9rem}
.setup-countries button.on{background:var(--club);border-color:var(--club);color:var(--club-ink)}
.setup-division{display:flex;align-items:center;gap:10px;font-weight:700;color:var(--muted)}
.setup-division select{min-width:260px;padding:8px 12px;font-weight:700}
.setup-body{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:18px;align-items:start}
.setup-clubs{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;max-height:62vh;overflow:auto;padding-right:4px}
.setup-club{display:flex;align-items:center;gap:12px;padding:10px 12px;text-align:left;border-radius:12px;font-weight:700;min-height:64px}
.setup-club span{min-width:0;overflow-wrap:anywhere}
.setup-club.on{border-color:#ffd56e;background:rgb(255 213 110 / .12);box-shadow:0 0 0 1px #ffd56e}
.setup-preview{position:sticky;top:16px;display:grid;justify-items:center;gap:8px;text-align:center;padding:22px;border-radius:16px;border:1px solid var(--line-strong);background:linear-gradient(160deg,#ffffff12,transparent 70%)}
.setup-preview h3{margin:6px 0 0;font-size:1.5rem;font-weight:800;text-transform:uppercase}
.setup-preview>p{margin:0;color:var(--muted)}
.setup-preview dl{width:100%;margin:8px 0;display:grid;gap:8px;text-align:left}
.setup-preview dl div{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid var(--line)}
.setup-preview dt{color:var(--muted);font-size:.85rem}
.setup-preview dd{margin:0;font-weight:700;text-align:right}
.setup-stars{color:#ffd56e;letter-spacing:2px}
.setup-stars span{color:#ffffff33}
.setup-start{width:100%;padding:14px;font-size:1.05rem;font-weight:800;text-transform:uppercase;letter-spacing:.04em}
@media(max-width:900px){.setup-body{grid-template-columns:1fr}.setup-preview{position:static}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.47", "Versão 3.48")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
