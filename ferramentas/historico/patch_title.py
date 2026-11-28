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

# ---------- Ecrã de entrada ----------
once("  if(state)applyClubTint(state.team);else resetClubTint();\n",
     "  if(state)applyClubTint(state.team);else resetClubTint();\n"
     "  document.body.classList.toggle('title-screen',titleOpen);\n"
     "  if(titleOpen){$('app').innerHTML=titleScreen();return;}\n", "render-title")
once("    setCareer(imported,careerIdNew());", "    setCareer(imported,careerIdNew());\n    titleOpen=false;", "import")
once("'</div>').join('')+'</nav>';",
     "'</div>').join('')+'<button class=\"side-home\" data-act=\"title\">Menu principal</button></nav>';", "nav-home")
once("    case 'scout-view':",
     "    case 'title':titleOpen=true;render();scrollTo(0,0);break;\n"
     "    case 'title-continue':if(state){titleOpen=false;tab=tabs[0];render();scrollTo(0,0);}break;\n"
     "    case 'title-new':titleOpen=false;if(state)void selectSavedCareer(null,'new');else{render();$('setupTeam')?.focus();}break;\n"
     "    case 'title-load':titleOpen=false;void openCareerMenu();break;\n"
     "    case 'title-import':$('import').click();break;\n"
     "    case 'scout-view':", "handlers")

# ---------- Objetivos da direção com barras ----------
once("""  return '<section class="panel"><h2>Objetivos da direção</h2><ul><li><strong>'+target+'</strong> · '+status+
    '</li><li><strong>Dar 10% dos minutos de pista a jogadores até 21 anos</strong> · '+
    (progress.youth===null?'Aguardam-se minutos de competição':progress.youth+'% dos minutos registados')+
    '</li></ul>""",
     """  const leagueFill=progress.place===null?0:progress.place<=board.target?100:Math.round(100*board.target/progress.place);
  const youthFill=progress.youth===null?0:Math.min(100,progress.youth*10);
  const goalBar=(label,value,fill,ok)=>'<div class="goal-bar"><div class="fan-mood-row"><span>'+label+'</span><strong>'+value+'</strong></div>'+
    '<div class="fan-mood-bar goal-track'+(ok?' ok':'')+'" role="img" aria-label="'+label+': '+fill+'%"><span style="width:'+fill+'%"></span></div></div>';
  return '<section class="panel"><h2>Objetivos da direção</h2>'+
    goalBar(target,status,leagueFill,progress.league)+
    goalBar('Dar 10% dos minutos de pista a jogadores até 21 anos',progress.youth===null?'Sem minutos registados':progress.youth+'% · objetivo 10%',youthFill,progress.youth>=10)+
    goalBar('Progresso da época',state.round+' de '+seasonLength+' rondas',Math.round(100*state.round/seasonLength),false)+
    '""", "board")

# ---------- Comunicação social real por país ----------
once("outlet:pickLine(pressOutlets,...seed)", "outlet:pickLine(outletsFor(o.us),...seed)", "outlets")
once('<section class="panel media-panel"><h3>Imprensa</h3>', '<section class="panel media-panel"><h3>Comunicação social</h3>', "media-title")

CSS = r"""
/* ===== V3.9 · Ecrã de entrada, objetivos com barras ===== */
body.title-screen header.game-header,body.title-screen main>footer,body.title-screen #notice{display:none}
body.title-screen main{padding-block:0}
.title-wrap{min-height:100vh;display:grid;align-content:center;justify-items:center;gap:20px;padding:32px 16px;text-align:center;position:relative;isolation:isolate}
.title-lights{position:fixed;inset:0;z-index:-1;pointer-events:none;overflow:hidden}
.title-lights i{position:absolute;top:-30vh;width:46vw;height:130vh;background:radial-gradient(ellipse at top,rgb(255 244 214 / .2),transparent 62%);transform-origin:top center;animation:sweep 9s ease-in-out infinite alternate}
.title-lights i:nth-child(1){left:2vw;--a:-16deg;--b:10deg}
.title-lights i:nth-child(2){right:2vw;--a:14deg;--b:-12deg;animation-delay:-4s}
@keyframes sweep{from{transform:rotate(var(--a))}to{transform:rotate(var(--b))}}
.title-logo{width:min(92vw,660px);height:auto;filter:drop-shadow(0 18px 40px #000c);animation:logo-in 1.1s cubic-bezier(.16,1,.3,1) both}
@keyframes logo-in{from{opacity:0;transform:translateY(24px) scale(.96)}}
.title-tagline{margin:-8px 0 0;font-size:clamp(1rem,1.6vw,1.2rem);color:#d7e0ea;letter-spacing:.02em;animation:fade-up .9s .25s cubic-bezier(.16,1,.3,1) both}
.title-menu{display:grid;gap:12px;width:min(100%,380px);animation:fade-up .9s .4s cubic-bezier(.16,1,.3,1) both}
@keyframes fade-up{from{opacity:0;transform:translateY(16px)}}
.title-menu button{display:grid;gap:2px;padding:13px 20px;font-size:1.15rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase;border-radius:12px;
  background:rgb(16 23 33 / .82);border:1px solid #ffffff2e;color:#fff;backdrop-filter:blur(6px)}
.title-menu button small{font-size:.8rem;font-weight:500;letter-spacing:0;text-transform:none;color:#c3cfdc}
.title-menu button.primary{background:var(--club);border-color:var(--club);color:var(--club-ink)}
.title-menu button.primary small{color:inherit;opacity:.85}
.title-menu button:hover:not(:disabled){transform:translateY(-1px);border-color:#fff}
.title-facts{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;animation:fade-up .9s .55s cubic-bezier(.16,1,.3,1) both}
.title-facts span{font-size:.85rem;padding:6px 12px;border-radius:99px;background:rgb(255 255 255 / .08);border:1px solid #ffffff1f;color:#dbe3ec}
.title-rink{width:min(92vw,560px);height:auto;opacity:.9}
.title-rink .puck{animation:puck 4.5s cubic-bezier(.45,0,.2,1) infinite}
@keyframes puck{0%{transform:translateX(0)}45%{transform:translateX(420px)}55%{transform:translateX(420px)}100%{transform:translateX(0)}}
.title-credit{font-size:.8rem;color:#a7b4c5}
.side-home{margin-top:6px;border:1px dashed #ffffff33!important;color:var(--frame-dim)!important;justify-content:center!important}
.goal-bar{margin:0 0 14px}
.goal-track span{animation:fill-in 1.6s cubic-bezier(.16,1,.3,1) both;transform-origin:left}
.goal-track.ok span{background:#2f9a5d}
@media(prefers-reduced-motion:reduce){.title-lights i,.title-logo,.title-tagline,.title-menu,.title-facts,.title-rink .puck,.goal-track span{animation:none}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

JS = r"""
// ===== V3.9 · Ecrã de entrada e comunicação social =====
let titleOpen=true;
const pressByCountry={0:['Record','A Bola','O Jogo','Canal 11'],1:['Diario AS','La Voz de Galicia','Mundo Deportivo'],3:['Ouest-France'],4:['Tuttohockey.com','Mondohockey.it'],7:['RINKit Rink Hockey']};
function outletsFor(team){return pressByCountry[clubs[team]?.country]??pressOutlets;}
function titleScreen(){
  const logo=document.querySelector('.game-brand img')?.getAttribute('src');
  const season=state?state.year+'/'+String(state.year+1).slice(-2):'';
  const cont=state?'<button class="primary" data-act="title-continue">Continuar<small>'+esc(club(state.team))+' · Época '+season+' · '+cash(state.budget)+'</small></button>':
    booting?'<button disabled>A carregar a carreira…</button>':'';
  return '<section class="title-wrap"><div class="title-lights" aria-hidden="true"><i></i><i></i></div>'+
    (logo?'<img class="title-logo" src="'+logo+'" alt="Hoquei Manager 2026 — By Marco Talhadas" width="1150" height="383">':'<h1>Hoquei Manager 2026</h1>')+
    '<p class="title-tagline">Simulador de gestão de hóquei em patins · Época 2026/27</p>'+
    '<nav class="title-menu" aria-label="Menu principal">'+cont+
    '<button'+(state?'':' class="primary"')+' data-act="title-new">Novo jogo<small>Escolhe um clube e começa uma carreira</small></button>'+
    '<button data-act="title-load">Carregar jogo<small>Carreiras guardadas e cópias de fim de época</small></button>'+
    '<button data-act="title-import">Importar carreira<small>Abrir um ficheiro exportado</small></button></nav>'+
    '<svg class="title-rink" viewBox="0 0 560 70" aria-hidden="true">'+
      '<rect x="2" y="2" width="556" height="66" rx="20" fill="rgb(24 70 109 / .55)" stroke="#e6eef7" stroke-width="2"/>'+
      '<line x1="280" y1="2" x2="280" y2="68" stroke="#e6eef7" stroke-width="1.5"/><circle cx="280" cy="35" r="14" fill="none" stroke="#e6eef7" stroke-width="1.5"/>'+
      '<rect x="40" y="25" width="7" height="20" fill="none" stroke="#ff8f7a" stroke-width="2"/><rect x="513" y="25" width="7" height="20" fill="none" stroke="#ff8f7a" stroke-width="2"/>'+
      '<g class="puck"><circle cx="70" cy="35" r="6" fill="#ffd56e"/></g></svg>'+
    '<div class="title-facts"><span>15 países</span><span>Clubes e plantéis reais</span><span>Taças europeias e seleções</span><span>Comentador, imprensa e adeptos</span></div>'+
    '<p class="title-credit">By Marco Talhadas · Versão 3.9</p></section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
