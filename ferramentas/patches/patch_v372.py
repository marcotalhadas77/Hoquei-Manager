"""V3.72 · Adeptos/imprensa/direção em anéis coloridos, avaliações semanais, «Tempo de Jogo», estrelas mais claras,
nome dos treinadores na ficha de jogo."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# avaliação mensal da direção passa a semanal (a notícia mensal deixa de sair)
once("  if(pm%12===6||pm%12===7)return;", "  return;", "nomonthly")
once("Avaliações mensais: no início de cada mês", "Avaliações semanais: todas as segundas-feiras", "boardnote")
once("""data-conf-view="tabela"'+(confView==='tabela'?' class="on"':'')+'>Tabela</button>""", """data-conf-view="tabela"'+(confView==='tabela'?' class="on"':'')+'>Tempo de Jogo</button>""", "tempojogo")
once("usa o separador «Tabela»", "usa o separador «Tempo de Jogo»", "tempojogo2")
once("const coach=own?'Treinador · tu':'Treinador · estilo '+opponentProfile(team).label.toLowerCase();",
     "const coach=own?'Treinador · '+(userCoach()?coachName(userCoach())+' (tu)':'tu'):'Treinador · '+(clubCoach(team)?coachName(clubCoach(team))+' · ':'')+'estilo '+opponentProfile(team).label.toLowerCase();", "coachname")

JS = r"""
// ===== V3.72 =====
// --- estrelas mais claras: escala pelo nível /20, vazias bem distintas ---
function starsFromRating(r){
  const v=r/5;
  for(const [min,s] of [[16.5,5],[15.5,4.5],[14.5,4],[13.5,3.5],[12.5,3],[11,2.5],[9.5,2],[8,1.5],[6,1]])if(v>=min)return s;
  return .5;
}
function stars(r){return starRow(starsFromRating(r));}
function potentialStars(p){const v=starsFromRating(p.potential??p.rating);return '<span title="Potencial · '+String(v).replace('.',',')+' de 5">'+starRow(v)+'</span>';}
function starText(r){return String(starsFromRating(r)).replace('.',',')+'★';}

// --- adeptos, imprensa e direção em anéis (verde / amarelo / vermelho) ---
function ringTone(v){return v>=60?'g':v>=40?'y':'r';}
function moodRing(v,label,sub){
  v=Math.max(0,Math.min(100,Math.round(v)));
  return '<div class="mr-item '+ringTone(v)+'"><span class="mr-ring" style="--v:'+v+'"><b>'+v+'</b></span><div><strong>'+label+'</strong><small>'+sub+'</small></div></div>';
}
function boardSatisfaction(){
  try{const g=boardProgress(false),b=state.board;let v=60;
    if(g.place!=null)v+=g.league?18:-Math.min(40,(g.place-(b.target??1))*6);
    if(g.youth!=null)v+=g.youth>=10?8:-6;
    return Math.max(0,Math.min(100,v));}catch{return 60;}
}
function pressTone(){
  const pl=teamCalendar().filter(g=>isPlayed(g)&&!g.friendly).slice(-5);
  let v=55;for(const g of pl){const gf=g.home===state.team?g.a:g.b,ga=g.home===state.team?g.b:g.a,w=g.winner!=null?g.winner===state.team:gf>ga,l=g.winner!=null?g.winner!==state.team:gf<ga;v+=w?8:l?-9:0;}
  return Math.max(0,Math.min(100,v));
}
const toneWord=v=>v>=80?'Excelente':v>=60?'Bom':v>=40?'Morno':v>=20?'Mau':'Muito mau';
function officeMediaPanel(){
  const fans=fansState(),feed=fans.feed.slice(-1),press=pressTone(),board=boardSatisfaction();
  return '<section class="panel media-panel"><h2>Imprensa e adeptos</h2><div class="mr-grid">'+
    moodRing(fans.mood,'Adeptos',moodLabel(fans.mood))+moodRing(press,'Imprensa',toneWord(press)+' · últimos 5 jogos')+moodRing(board,'Direção',toneWord(board)+' · objetivos da época')+'</div>'+
    '<p class="tr-how">O anel fica verde a partir de 60, amarelo entre 40 e 59 e vermelho abaixo de 40. Muda com os resultados, as respostas à imprensa e o cumprimento dos objetivos.</p>'+
    seasonTrophies()+(feed.length?'<div class="press-feed">'+feed.map(f=>'<div><small>Último jogo · '+esc(f.outlet)+' · '+esc(f.label)+'</small><strong>'+esc(f.headline)+'</strong></div>').join('')+'</div>':
      '<p>As notícias e as reações dos adeptos aparecem depois do primeiro jogo.</p>')+'</section>';
}

// --- avaliações semanais (direção e adeptos), às segundas-feiras ---
updateCondition=(prev=>function(){
  prev();
  if(!state?.players||!state.coachProfileDone)return;
  const wk=weekId(state.today);
  if(state.evalWeek===wk)return;
  const first=state.evalWeek===undefined;state.evalWeek=wk;
  if(first)return;
  try{
    const b=boardSatisfaction(),f=fansState().mood,g=boardProgress(false),bd=state.board;
    const place=g.place==null?'ainda sem jogos na liga':g.place+'.º lugar ('+(g.league?'dentro':'abaixo')+' do objetivo)';
    pushNews({kind:'board',mine:true,team:state.team,text:'Avaliação semanal da direção: '+toneWord(b).toLowerCase()+' ('+b+'/100) · '+place+' · jovens '+(g.youth==null?'sem minutos':g.youth+'% dos minutos')+'.'});
    pushNews({kind:'fans',mine:true,team:state.team,text:'Avaliação semanal dos adeptos: '+moodLabel(f).toLowerCase()+' ('+f+'/100).'});
  }catch(e){console.error(e);}
})(updateCondition);
newsKinds.fans=['Adeptos','♥'];
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.72 ===== */
.pp-stars i{color:#3d4658!important}
.pp-stars i.on{color:#ffd56e!important}
.pp-stars i.half{background:linear-gradient(90deg,#ffd56e 50%,#3d4658 50%)!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}
.mr-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:8px 0}
.mr-item{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;background:#ffffff08;border:1px solid #ffffff12}
.mr-item div{display:flex;flex-direction:column}
.mr-item small{color:var(--muted)}
.mr-ring{--v:60;--c:#7be0a0;display:grid;place-items:center;width:58px;height:58px;border-radius:50%;flex:none;background:conic-gradient(var(--c) calc(var(--v)*1%),#ffffff1a 0)}
.mr-ring b{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:#141a26;font-size:.95rem}
.mr-item.y .mr-ring{--c:#ffd56e}.mr-item.r .mr-ring{--c:#ff8f8f}
.mr-item.g{box-shadow:inset 3px 0 0 #7be0a0}.mr-item.y{box-shadow:inset 3px 0 0 #ffd56e}.mr-item.r{box-shadow:inset 3px 0 0 #ff8f8f}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
