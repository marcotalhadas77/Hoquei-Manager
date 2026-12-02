"""V5.20 · «Outros jogos» no jogo ao vivo com todas as competições (pedido do utilizador com imagem do FM: «mostras
todos mas com a competição lá em cima para escolher como esta imagem»).
- Por cima da lista há um botão com a competição escolhida (👁 Campeonato Placard ▾) que abre a lista de todas as
  competições com jogos nesta ronda: campeonatos de todos os países, Europa, taças (a tua primeiro, depois as do teu país, depois as que estão
  a jogar no mesmo dia, marcadas «ao vivo»).
- Os jogos da competição escolhida são calculados quando a escolhes (como os da tua jornada desde a V5.13) e o fim do
  dia usa esses mesmos resultados; os do mesmo dia mudam ao minuto certo (minutos da ficha, V5.19), os de um dia antes
  aparecem como «Final», os de um dia depois só com a data. Só o resultado, sem nomes (indicação do utilizador).
- O botão e a lista respondem ao carregar (também no modo Rápido, em que o ecrã é redesenhado muitas vezes)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V5.20 · Outros jogos de todas as competições, com escolha da competição =====
const OTHC={sel:null,open:false,round:null};
// jogos desta ronda, por competição, com os mesmos argumentos que o fim do dia usa no play
function othComps(live){
  const out=new Map(),add=(label,args)=>{if(args[0]===live.home&&args[1]===live.away&&label===live.label)return;if(!out.has(label))out.set(label,[]);out.get(label).push(args);};
  for(let i=0;i<leagues.length;i++)for(const [h,a] of roundFixtures(i))add(leagues[i],[h,a,leagues[i],state.round+1,false]);
  const er=europeanRounds.indexOf(state.round);
  if(er!==-1)(state.cups??[]).forEach((c,i)=>{for(const [h,a] of c.pairs??[])add(cups[i],[h,a,cups[i],er,true]);});
  for(const f of clubCupGamesAt(state.round))add(f.label,[f.home,f.away,f.label,f.round,f.knockout,f]);
  return out;
}
function othArgsDay(args){return fixtureDay({...(args[5]??{}),home:args[0],away:args[1],label:args[2],round:args[3]});}
function othPlayList(list){
  const key=state.year+'|'+state.round;
  if(OTH.key!==key){OTH.key=key;OTH.games=new Map();OTH.shown=new Map();}
  OTH.shown??=new Map();
  return list.map(args=>{
    const k=othKey(args[0],args[1],args[2],args[3]);
    let g=OTH.shown.get(k);
    if(!g){g=play(...args);OTH.games.set(k,g);OTH.shown.set(k,g);}
    return g;
  });
}
lvOutros=(prev=>function(live){
  if(state.openingDay)return prev(live);
  let comps;try{comps=othComps(live);}catch(e){console.error(e);return prev(live);}
  if(!comps.size)return '<p class="lv2-empty">Não há outros jogos nesta ronda.</p>';
  const key=state.year+'|'+state.round;
  if(OTHC.round!==key){OTHC.round=key;OTHC.sel=null;OTHC.open=false;}
  const day=fixtureDay(live);
  const liveNow=l=>comps.get(l).some(a=>{try{return othArgsDay(a)===day;}catch{return false;}});
  // a tua competição, depois as do teu país, depois as que jogam no mesmo dia, por ordem alfabética
  const myC=clubs[state.team]?.country,isEuro=l=>cups.includes(l)||(state.clubCups??[]).some(c=>c.label===l);
  const mine=l=>!isEuro(l)&&comps.get(l).every(a=>clubs[a[0]]?.country===myC);
  const order=[...comps.keys()].sort((x,y)=>(y===live.label)-(x===live.label)||mine(y)-mine(x)||liveNow(y)-liveNow(x)||x.localeCompare(y,'pt'));
  const sel=comps.has(OTHC.sel)?OTHC.sel:comps.has(live.label)?live.label:order[0];
  let games=[];try{games=othPlayList(comps.get(sel));}catch(e){console.error(e);}
  const min=Math.min(live.minute??0,matchLength),done=(live.minute??0)>=matchLength;
  const row=g=>{
    const d=fixtureDay(g);let score='–',tag='';
    const note=g.penalties?' g.p.':g.extraTime?' a.p.':'';
    if(d<day){score=g.a+' – '+g.b;tag='Final'+note;}
    else if(d>day){tag=shortDate(d)+(g.slot===undefined?'':'');}
    else{
      const ga=othMinutes(g,g.a,1).filter(m=>m<=min).length,gb=othMinutes(g,g.b,2).filter(m=>m<=min).length;
      score=ga+' – '+gb;tag=done?'Final'+note:'Ao vivo · '+Math.max(0,Math.round(min))+'′';
    }
    return '<div class="lv2-ogr"><span class="h">'+esc(club(g.home))+' '+crestBadge(g.home,18)+'</span><b>'+score+'</b><span>'+crestBadge(g.away,18)+' '+esc(club(g.away))+'</span><small class="oth-tag'+(tag.startsWith('Ao vivo')?' live':'')+'">'+esc(tag)+'</small></div>';
  };
  let stage='';try{const g0=games[0];stage=g0?(g0.stage||fxStage(g0)):'';}catch{}
  const menu=OTHC.open?'<div class="oth-menu">'+order.map(l=>'<button type="button" class="oth-opt'+(l===sel?' on':'')+'" data-oth-pick="'+esc(l)+'">'+esc(l)+
    (liveNow(l)?'<i>ao vivo</i>':'')+'<small>'+comps.get(l).length+' jogo'+(comps.get(l).length>1?'s':'')+'</small></button>').join('')+'</div>':'';
  return '<div class="oth-head"><button type="button" class="oth-pickbtn" data-oth-open aria-expanded="'+OTHC.open+'"><span>👁</span>'+esc(sel)+' <b>▾</b></button>'+
    (stage?'<span class="oth-stage">'+esc(stage)+'</span>':'')+menu+'</div>'+
    '<div class="lv2-og">'+(games.length?games.map(row).join(''):'<p class="lv2-empty">Sem jogos.</p>')+'</div>';
})(lvOutros);
// botão e lista respondem ao carregar (o ecrã do jogo é redesenhado muitas vezes)
window.addEventListener('pointerdown',e=>{
  if(e.button!==0||!state?.match)return;
  const o=e.target.closest?.('[data-oth-open],[data-oth-pick]');
  if(!o){if(OTHC.open&&!e.target.closest?.('.oth-menu')){OTHC.open=false;render();}return;}
  e.preventDefault();lvPd=performance.now();
  if(o.dataset.othPick!==undefined){OTHC.sel=o.dataset.othPick;OTHC.open=false;}
  else OTHC.open=!OTHC.open;
  render();
},true);
"""
CSS = r"""
/* ===== V5.20 · Outros jogos com escolha da competição ===== */
.oth-head{position:relative;display:flex;align-items:center;gap:12px;margin:2px 0 10px}
.oth-pickbtn{display:inline-flex;align-items:center;gap:8px;padding:6px 12px;border-radius:8px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.07);color:#e8ecf3;font-weight:700;cursor:pointer}
.oth-pickbtn:hover,.oth-pickbtn[aria-expanded="true"]{border-color:#ffd56e;color:#ffd56e}
.oth-pickbtn b{font-size:.75rem;color:#9aa4b2}
.oth-stage{color:#ffd56e;text-transform:uppercase;font-size:.75rem;letter-spacing:.06em;font-weight:700}
.oth-menu{position:absolute;top:calc(100% + 4px);left:0;z-index:30;min-width:320px;max-height:360px;overflow:auto;background:#111725;border:1px solid rgba(255,213,110,.35);border-radius:8px;box-shadow:0 14px 40px rgba(0,0,0,.55);padding:4px}
.oth-opt{display:flex;align-items:center;gap:8px;width:100%;text-align:left;padding:7px 10px;border:0;border-radius:6px;background:transparent;color:#e8ecf3;cursor:pointer}
.oth-opt:hover{background:rgba(255,255,255,.07)}
.oth-opt.on{color:#ffd56e;font-weight:700}
.oth-opt i{font-style:normal;font-size:.7rem;color:#7ee2a0;font-weight:700}
.oth-opt small{margin-left:auto;color:#9aa4b2;font-size:.72rem}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
