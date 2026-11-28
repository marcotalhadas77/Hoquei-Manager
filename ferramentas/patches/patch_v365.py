"""V3.65 · Cores do clube tiradas das camisolas e ficha de qualquer clube igual à página Clube (com separador Plantel)."""
import collections, colorsys, json, pathlib, sys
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

colors = {}
folder = RAIZ / "base" / "camisolas"
for f in sorted(folder.glob("*.*")) if folder.exists() else []:
    if f.suffix.lower() not in (".png", ".webp", ".jpg", ".jpeg"):
        continue
    im = Image.open(f).convert("RGBA"); im.thumbnail((120, 120))
    w, h = im.size; buckets = collections.defaultdict(lambda: [0, 0, 0, 0]); white = 0; colored = 0; dark = 0
    for y in range(int(h * .22), h):           # ignora o cabide
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a < 200: continue
            _, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if l > .9: white += 1; continue
            if l < .2 and s < .5: dark += 1; continue
            if l < .08 or s < .35: continue
            colored += 1
            k = (r // 24, g // 24, b // 24); bk = buckets[k]; bk[0] += r; bk[1] += g; bk[2] += b; bk[3] += 1
    if dark > colored * 1.2:                    # camisola preta (ex.: Sanjoanense)
        colors[f.stem] = {"rgb": [46, 46, 50], "white": white > dark * .3}
        continue
    if not buckets: continue
    top = max(buckets.values(), key=lambda v: v[3])
    colors[f.stem] = {"rgb": [round(top[0] / top[3]), round(top[1] / top[3]), round(top[2] / top[3])], "white": white > colored * .4}
print("cores:", {k: v["rgb"] for k, v in colors.items()})

JS = r"""
// ===== V3.65 =====
// --- cores do clube a partir da camisola ---
const kitColors=__COLORS__;
let kitTintsDone=false;
function ensureKitTints(){if(kitTintsDone)return;kitTintsDone=true;for(const c of clubs)if(kitColors[c.name])clubTints.set(c.id,tintFromRgb(kitColors[c.name].rgb));}
crestTint=(prev=>function(team){ensureKitTints();return prev(team);})(crestTint);
applyClubTint=(prev=>function(team){ensureKitTints();return prev(team);})(applyClubTint);

// --- ficha de qualquer clube com separadores (igual à página Clube) ---
function clubInfoRows(id,own){
  const c=clubs[id],info=realDb.info[id]??[],loc=travelLocations.get(id),rank=worldRanking[c.name];
  const g=state.groups.findIndex(x=>x.includes(id)),tier=clubTier(state,id);
  const status=c.country===0?(tier===1?'Profissional':tier===2?'Semiprofissional':'Amador'):'Profissional';
  const reserves=reserveTeams(id).slice(1),parent=owningClub(id);
  let place='';try{const rows=table(g),i=rows.findIndex(r=>r.id===id);if(i>=0&&rows[i].j)place=(i+1)+'.º · '+rows[i].p+' pts';}catch{}
  return clubRows([
    ['Ano de fundação',info[3]??'—'],['Cidade',esc(info[0]??loc?.city??'—')],['País',flagIcon(countries[c.country])+' '+esc(countries[c.country])],
    ['Divisão',esc(leagues[g>=0?g:c.group]??'—')],['Posição na liga',place||'Por começar'],['Estatuto',status],['Orçamento inicial',info[5]?cash(info[5]):'—'],
    ['Saldo atual',state.finances[id]?cash(state.finances[id].balance):'—'],['Pontos no ranking mundial',rank?rank[1].toLocaleString('pt-PT')+' pts':'—'],
    ['Equipa B',reserves.length?reserves.map(t=>esc(club(t))).join(', '):parent!==id?'É a equipa B de '+esc(club(parent)):'Não tem'],
    ['Treinador',own?'Tu · desde '+(state.coach.appointments.filter(a=>a.team===id).at(-1)?.year??state.year):'—']]);
}
let oppTab='info',oppTabClub=null;
function clubTabsPage(id,own,extra={}){
  const c=clubs[id],info=realDb.info[id]??[],arena=clubArenas.get(id),loc=travelLocations.get(id);
  const tint=crestTint(id).club,rank=worldRanking[c.name];
  const titles=clubTitles(id).concat((state.compHistory??[]).filter(h=>h.podium[0]===id).map(h=>({year:h.year,label:h.label})));
  const seen=new Set(),palm=titles.filter(t=>{const k=t.label+t.year;if(seen.has(k))return false;seen.add(k);return true;}).sort((a,b)=>b.year-a.year);
  const att=homeAttendance(id);
  const cur=own?clubTab:oppTab;
  const tabsDef=own?[['info','Informação do clube'],['pavilhao','Pavilhão principal'],['palmares','Palmarés'],['recordes','Recordes']]:
    [['info','Informação do clube'],['plantel','Plantel'],['pavilhao','Pavilhão principal'],['palmares','Palmarés'],['recordes','Recordes']];
  const sw='<div class="fx-switch vs-switch">'+tabsDef.map(([k,v])=>'<button data-'+(own?'club-tab':'opp-tab')+'="'+k+'"'+(cur===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero ck-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(id,84)+'<div><span class="fx-kicker">'+(own?'Clube':'Ficha do clube')+'</span><h2>'+esc(c.name)+'</h2>'+
    '<p class="ck-sub">'+flagIcon(countries[c.country])+' '+esc(countries[c.country])+(info[0]?' · '+esc(info[0]):'')+'</p><div class="hero-stars">'+clubStars(id)+'</div>'+sw+'</div></div>'+
    '<div class="fx-tiles"><div class="fx-tile"><b>'+(info[3]??'—')+'</b><small>Fundação</small></div><div class="fx-tile"><b>'+(rank?rank[0]+'.º':'—')+'</b><small>Ranking mundial</small></div>'+
    '<div class="fx-tile"><b>'+palm.length+'</b><small>'+(own?'Títulos na carreira':'Títulos registados')+'</small></div>'+(own?'':'<button class="ck-back" data-act="club-back">Voltar</button>')+'</div></section>';
  let body;
  if(cur==='plantel'&&!own)body='<section class="fx-month ck-one"><header><span>Plantel</span><small>Clica no nome de um jogador para abrir o perfil</small></header><div class="ck-squad">'+(extra.squad??'')+'</div></section>';
  else if(cur==='pavilhao')body='<section class="fx-month ck-one"><header><span>Pavilhão principal</span></header><p class="ck-arena"><b>'+esc(arena?.name??'Por confirmar')+'</b></p>'+clubRows([
      ['Lugares',arena?.capacity?arena.capacity.toLocaleString('pt-PT'):'Por confirmar'],['Localidade',esc(loc?.city??'—')],
      ['Pista','40 m × 20 m (regulamentar)'],['Preço dos bilhetes',(()=>{try{return cash(ticketPrice(id));}catch{return '—';}})()],
      ['Média de espectadores',att?att.att.toLocaleString('pt-PT')+' ('+att.fill+'% de ocupação)':'Ainda sem jogos em casa'],
      ['Jogos em casa nesta época',att?att.n:0]])+'</section>';
  else if(cur==='palmares')body='<section class="fx-month ck-one"><header><span>Palmarés</span><small>'+(own?'Conquistas desde o início da tua carreira':'Conquistas registadas desde o início da tua carreira')+'</small></header>'+(palm.length?'<div class="pp-trophies">'+palm.map(t=>
      '<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t.label)+'</b><small>'+t.year+'/'+String(t.year+1).slice(-2)+'</small></div></div>').join('')+'</div>':'<p class="fx-empty">Ainda sem títulos conquistados.</p>')+'</section>';
  else if(cur==='recordes'){
    let memory='';try{memory=clubMemoryPanel(id).replace(/Memória do clube/g,'Recordes').replace(/<h2>[\s\S]*?<\/h2>/,'');}catch{}
    body='<section class="fx-month ck-one"><header><span>Recordes</span><small>Melhores marcadores e marcas do clube</small></header><div class="ck-memory">'+(memory||'<p class="fx-empty">Ainda sem recordes registados.</p>')+'</div></section>';
  }else body='<div class="ck-info"><section class="fx-month"><header><span>Informação do clube</span></header>'+clubInfoRows(id,own)+'</section>'+
      '<section class="fx-month ck-kit-sec"><header><span>Equipamento</span></header>'+kitCard(id)+'</section></div>'+(extra.grid??'');
  return '<div class="fx-page">'+hero+body+'</div>';
}
function ourClubPage(){return clubTabsPage(state.team,true);}
clubPage=(prev=>function(){
  const id=clubProfile;
  if(id==null||!clubs[id])return prev();
  if(oppTabClub!==id){oppTabClub=id;oppTab='info';}
  const html=prev();
  const gi=html.indexOf('<div class="club-grid">'),si=html.indexOf('<section class="panel open-panel"><h2>Plantel</h2>');
  const grid=gi>=0&&si>gi?html.slice(gi,si):'';
  const squad=si>=0?html.slice(si).replace(/^<section class="panel open-panel"><h2>Plantel<\/h2>/,'').replace(/<\/section>\s*$/,''):'';
  return clubTabsPage(id,id===state.team,{grid,squad});
})(clubPage);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-opp-tab]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();oppTab=t.dataset.oppTab;render();
},true);
"""
JS = JS.replace("__COLORS__", json.dumps(colors))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.65 ===== */
.ck-back{align-self:center;margin-left:6px}
.ck-info+.club-grid{margin-top:12px}
.ck-squad{padding:0 4px 8px}
.ck-squad .sq-switch{margin-top:12px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
