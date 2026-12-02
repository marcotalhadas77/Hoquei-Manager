"""V5.13 · Jogo ao vivo (pedidos do utilizador):
- «Outros jogos»: dá para acompanhar os resultados das outras equipas da tua liga. Os jogos da mesma jornada são
  calculados quando abres o separador (são os mesmos resultados que ficam no fim do dia) e o resultado vai mudando
  minuto a minuto nos jogos do mesmo dia («Ao vivo · 23′»); os de um dia antes aparecem com o resultado final e os de
  um dia depois só com a data. Os outros jogos do dia (outras competições) continuam por baixo.
- Resumo: só o cabeçalho com as camisolas, o resultado e os marcadores (o relato fica no separador Relato); sem os
  emblemas por cima das camisolas, que ficam maiores."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("""else body='<div class="lv2-pane lv2-resumo">'+lvKitHead(live)+(()=>{try{return centeredFeed(live,false);}catch{return lvRelato(live);}})()+'</div>';""",
     """else body='<div class="lv2-pane lv2-resumo">'+lvKitHead(live)+'</div>';""", "resumo")

JS = r"""
// ===== V5.13 · Outros jogos ao vivo e Resumo só com camisolas e marcadores =====
lvKitHead=function(live){
  try{
    const goals=live.events.filter(e=>e.type==='goal'&&e.minute!=null);
    const side=(id,score)=>{
      const by=new Map();
      for(const e of goals.filter(e=>e.team===id)){const k=e.name??'—';if(!by.has(k))by.set(k,[]);by.get(k).push(Math.max(1,Math.round(e.minute))+'′'+(e.pen?' pen.':e.direct?' ld':''));}
      const list=[...by].map(([n,ms])=>'<li><b>'+esc(n)+'</b> <span>'+ms.join(', ')+'</span></li>').join('');
      return '<div class="lvk-team"><div class="lvk-kit">'+lvKitImg(id)+'</div>'+
        '<h3 style="--k:'+(crestTint(id).club||'#ffd56e')+'">'+esc(club(id))+'</h3><b class="lvk-score">'+score+'</b>'+
        '<ul class="lvk-goals">'+(list||'<li class="muted">—</li>')+'</ul></div>';
    };
    return '<section class="lvk">'+side(live.home,live.a)+side(live.away,live.b)+'</section>';
  }catch(e){console.error(e);return '';}
};
// jogos da mesma jornada calculados uma vez (o fim do dia usa os mesmos resultados)
const OTH={key:null,games:new Map()};
const othKey=(h,a,l,r)=>h+'|'+a+'|'+l+'|'+r;
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  const k=othKey(home,away,label,round);
  if(OTH.key===state.year+'|'+state.round&&OTH.games.has(k)){const g=OTH.games.get(k);OTH.games.delete(k);return g;}
  return prev(home,away,label,round,knockout,fixture);
})(play);
function othRound(live){
  try{
    if(state.openingDay)return null;
    const gi=leagues.indexOf(live.label);if(gi<0)return null;
    const pairs=roundFixtures(gi);
    if(!pairs.some(([h,a])=>h===live.home&&a===live.away))return null;
    const key=state.year+'|'+state.round;
    if(OTH.key!==key){OTH.key=key;OTH.games=new Map();OTH.shown=new Map();}
    OTH.shown??=new Map();
    const out=[];
    for(const [h,a] of pairs){
      if(h===live.home&&a===live.away)continue;
      const k=othKey(h,a,live.label,live.round);
      let g=OTH.shown.get(k);
      if(!g){g=play(h,a,live.label,live.round,false);OTH.games.set(k,g);OTH.shown.set(k,g);}
      out.push(g);
    }
    return out;
  }catch(e){console.error(e);return null;}
}
function othMinutes(g,n,salt){
  let s=((g.home*73856093)^(g.away*19349663)^((g.round??0)*83492791)^salt)>>>0;
  const r=()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296;};
  return Array.from({length:n},()=>1+Math.floor(r()*matchLength)).sort((x,y)=>x-y);
}
lvOutros=(prev=>function(live){
  const games=othRound(live);
  if(!games)return prev(live);
  const day=fixtureDay(live),min=Math.min(live.minute??0,matchLength),done=(live.minute??0)>=matchLength;
  const row=g=>{
    const d=fixtureDay({home:g.home,away:g.away,label:g.label,round:g.round});
    let score='–',tag='';
    if(d<day){score=g.a+' – '+g.b;tag='Final';}
    else if(d>day){tag=shortDate(d);}
    else{const ga=othMinutes(g,g.a,1).filter(m=>m<=min).length,gb=othMinutes(g,g.b,2).filter(m=>m<=min).length;
      score=ga+' – '+gb;tag=done?'Final':'Ao vivo · '+Math.max(0,Math.round(min))+'′';}
    return '<div class="lv2-ogr"><span class="h">'+esc(club(g.home))+' '+crestBadge(g.home,18)+'</span><b>'+score+'</b><span>'+crestBadge(g.away,18)+' '+esc(club(g.away))+'</span><small class="oth-tag'+(tag.startsWith('Ao vivo')?' live':'')+'">'+tag+'</small></div>';
  };
  let rest='';try{const r=prev(live);if(!/Não há outros jogos/.test(r))rest=r;}catch{}
  return '<h3 class="lv2-h3">'+esc(live.label)+' · '+esc(String(live.round))+'.ª jornada</h3><div class="lv2-og">'+games.map(row).join('')+'</div>'+rest;
})(lvOutros);
"""
CSS = r"""
/* ===== V5.13 · Resumo e outros jogos ===== */
.lv2-resumo .lvk{border-bottom:0;margin:0;padding:24px 16px}
.lvk-kit{width:170px;height:170px}
.lv2-og .lv2-ogr{grid-template-columns:1fr 64px 1fr 96px}
.oth-tag{text-align:right;font-size:.72rem;color:#9aa4b2;white-space:nowrap}
.oth-tag.live{color:#7ee2a0;font-weight:700}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
