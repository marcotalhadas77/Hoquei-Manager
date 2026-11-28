"""V3.64 · Clube em separadores (Informação do clube com camisola, Pavilhão principal, Palmarés, Recordes).
Camisolas: base/camisolas/<nome do clube>.(webp|png) ; clubes sem imagem mostram uma camisola desenhada com as cores do emblema."""
import base64, io, json, pathlib, sys
from PIL import Image

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
RAIZ = pathlib.Path(__file__).resolve().parents[2]

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

kits = {}
folder = RAIZ / "base" / "camisolas"
for f in sorted(folder.glob("*.*")) if folder.exists() else []:
    if f.suffix.lower() not in (".png", ".webp", ".jpg", ".jpeg"):
        continue
    im = Image.open(f).convert("RGBA")
    im.thumbnail((420, 420), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=86)
    kits[f.stem] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
print("camisolas:", ", ".join(kits) or "nenhuma")

JS = r"""
// ===== V3.64 · Clube em separadores =====
const clubKits=__KITS__;
let clubTab='info';
function kitCard(id){
  const name=clubs[id]?.name,img=clubKits[name];
  if(img)return '<figure class="ck-kit"><img src="'+img+'" alt="Camisola principal do '+esc(name)+'"><figcaption>Camisola principal · '+state.year+'/'+String(state.year+1).slice(-2)+'</figcaption></figure>';
  const t=crestTint(id),c1=t.club||'#c8102e',c2=t.soft||'#ffffff';
  return '<figure class="ck-kit ck-kit-svg"><svg viewBox="0 0 200 200" aria-hidden="true"><path d="M70 22 L52 30 L18 58 L36 92 L54 82 L54 182 L146 182 L146 82 L164 92 L182 58 L148 30 L130 22 Q100 48 70 22Z" fill="'+c1+'" stroke="#0006" stroke-width="2"/>'+
    '<path d="M70 22 Q100 48 130 22 L124 20 Q100 40 76 20Z" fill="'+c2+'"/><rect x="54" y="168" width="92" height="6" fill="'+c2+'" opacity=".7"/></svg>'+
    '<div class="ck-kit-crest">'+crestBadge(id,40)+'</div><figcaption>Camisola principal · cores do clube</figcaption></figure>';
}
function ourClubPage(){
  const id=state.team,c=clubs[id],info=realDb.info[id]??[],arena=clubArenas.get(id),loc=travelLocations.get(id);
  const tint=crestTint(id).club,rank=worldRanking[c.name];
  const tier=clubTier(state,id),status=c.country===0?(tier===1?'Profissional':tier===2?'Semiprofissional':'Amador'):'Profissional';
  const reserves=reserveTeams(id).slice(1),parent=owningClub(id);
  const titles=clubTitles(id).concat((state.compHistory??[]).filter(h=>h.podium[0]===id).map(h=>({year:h.year,label:h.label})));
  const seen=new Set(),palm=titles.filter(t=>{const k=t.label+t.year;if(seen.has(k))return false;seen.add(k);return true;}).sort((a,b)=>b.year-a.year);
  const att=homeAttendance(id);
  const tabsDef=[['info','Informação do clube'],['pavilhao','Pavilhão principal'],['palmares','Palmarés'],['recordes','Recordes']];
  const sw='<div class="fx-switch vs-switch">'+tabsDef.map(([k,v])=>'<button data-club-tab="'+k+'"'+(clubTab===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero ck-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(id,84)+'<div><span class="fx-kicker">Clube</span><h2>'+esc(c.name)+'</h2>'+
    '<p class="ck-sub">'+flagIcon(countries[c.country])+' '+esc(countries[c.country])+(info[0]?' · '+esc(info[0]):'')+'</p><div class="hero-stars">'+clubStars(id)+'</div>'+sw+'</div></div>'+
    '<div class="fx-tiles"><div class="fx-tile"><b>'+(info[3]??'—')+'</b><small>Fundação</small></div><div class="fx-tile"><b>'+(rank?rank[0]+'.º':'—')+'</b><small>Ranking mundial</small></div>'+
    '<div class="fx-tile"><b>'+palm.length+'</b><small>Títulos na carreira</small></div></div></section>';
  let body;
  if(clubTab==='pavilhao'){
    body='<section class="fx-month ck-one"><header><span>Pavilhão principal</span></header><p class="ck-arena"><b>'+esc(arena?.name??'Por confirmar')+'</b></p>'+clubRows([
      ['Lugares',arena?.capacity?arena.capacity.toLocaleString('pt-PT'):'Por confirmar'],['Localidade',esc(loc?.city??'—')],
      ['Pista','40 m × 20 m (regulamentar)'],['Preço dos bilhetes',cash(ticketPrice(id))],
      ['Média de espectadores',att?att.att.toLocaleString('pt-PT')+' ('+att.fill+'% de ocupação)':'Ainda sem jogos em casa'],
      ['Jogos em casa nesta época',att?att.n:0]])+'</section>';
  }else if(clubTab==='palmares'){
    body='<section class="fx-month ck-one"><header><span>Palmarés</span><small>Conquistas desde o início da tua carreira</small></header>'+(palm.length?'<div class="pp-trophies">'+palm.map(t=>
      '<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t.label)+'</b><small>'+t.year+'/'+String(t.year+1).slice(-2)+'</small></div></div>').join('')+'</div>':'<p class="fx-empty">Ainda sem títulos conquistados.</p>')+'</section>';
  }else if(clubTab==='recordes'){
    let memory='';try{memory=clubMemoryPanel(id).replace(/Memória do clube/g,'Recordes').replace(/<h2>[\s\S]*?<\/h2>/,'');}catch{}
    body='<section class="fx-month ck-one"><header><span>Recordes</span><small>Melhores marcadores e marcas do clube</small></header><div class="ck-memory">'+(memory||'<p class="fx-empty">Ainda sem recordes registados.</p>')+'</div></section>';
  }else{
    body='<div class="ck-info"><section class="fx-month"><header><span>Informação do clube</span></header>'+clubRows([
      ['Ano de fundação',info[3]??'—'],['Cidade',esc(info[0]??loc?.city??'—')],['País',flagIcon(countries[c.country])+' '+esc(countries[c.country])],
      ['Divisão',esc(leagues[teamGroup()]??leagues[c.group])],['Estatuto',status],['Orçamento inicial',info[5]?cash(info[5]):'—'],
      ['Saldo atual',cash(state.finances[id].balance)],['Pontos no ranking mundial',rank?rank[1].toLocaleString('pt-PT')+' pts':'—'],
      ['Equipa B',reserves.length?reserves.map(t=>esc(club(t))).join(', '):parent!==id?'É a equipa B de '+esc(club(parent)):'Não tem'],
      ['Treinador','Tu · desde '+(state.coach.appointments.filter(a=>a.team===id).at(-1)?.year??state.year)]])+'</section>'+
      '<section class="fx-month ck-kit-sec"><header><span>Equipamento</span></header>'+kitCard(id)+'</section></div>';
  }
  return '<div class="fx-page">'+hero+body+'</div>';
}
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-club-tab]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();clubTab=t.dataset.clubTab;render();
},true);
"""
JS = JS.replace("__KITS__", json.dumps(kits))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.64 ===== */
.ck-info{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(280px,.8fr);gap:12px;margin:12px 0}
.ck-one{margin:12px 0}
.ck-kit{margin:0;padding:14px;display:flex;flex-direction:column;align-items:center;gap:8px;position:relative}
.ck-kit img{width:100%;max-width:340px;height:auto;border-radius:14px;background:radial-gradient(circle at 50% 40%,#ffffff22,transparent 70%)}
.ck-kit figcaption{color:var(--muted);font-size:.8rem}
.ck-kit-svg svg{width:100%;max-width:260px}
.ck-kit-crest{position:absolute;top:38%;left:57%}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
