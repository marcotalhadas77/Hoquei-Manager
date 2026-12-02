"""V5.10 · Jogo ao vivo e renovações (pedidos do utilizador, com imagem do FM):
- Resumo do jogo ao vivo com cabeçalho ao jeito do FM: camisolas das duas equipas (imagem do clube ou desenhada com as
  cores do emblema) com o emblema no canto, nome com risca na cor do clube, resultado grande e, por baixo de cada equipa,
  quem marcou e a que minuto (ld = livre direto, pen. = penálti). Respeita o momento que a pista ainda vai mostrar.
- Avisos «continua sem renovação» já não chegam todas as semanas: só a partir de 20 de novembro, de 4 em 4 semanas até
  fevereiro e de 2 em 2 semanas de março a junho (a pressão dos jogadores — pequena perda de felicidade — acompanha)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("""else body='<div class="lv2-pane lv2-resumo">'+(()=>{""",
     """else body='<div class="lv2-pane lv2-resumo">'+lvKitHead(live)+(()=>{""", "resumo")
once("if(new Date(day).getUTCDay()===1&&(month>=10||month<=5)){",
     "if(new Date(day).getUTCDay()===1&&rnPressureDay(day)){", "pressure")

JS = r"""
// ===== V5.10 · Resumo com camisolas e marcadores; avisos de renovação menos frequentes =====
function rnPressureDay(day){
  const start=Date.UTC(state.year,10,20),end=Date.UTC(state.year+1,5,30);
  if(day<start||day>end)return false;
  const w=Math.floor((day-start)/(7*DAY)),m=new Date(day).getUTCMonth();
  return m>=2&&m<=5?w%2===0:w%4===0;
}
function lvKitImg(id){
  let n=clubs[id]?.name,img=clubKits[n];
  try{if(!img&&parentOf.has(id)){const o=owningClub(id);img=clubKits[clubs[o]?.name];}}catch{}
  if(img)return '<img src="'+img+'" alt="">';
  const t=crestTint(id),c1=t.club||'#c8102e',c2=t.soft||'#ffffff';
  return '<svg viewBox="0 0 200 200" aria-hidden="true"><path d="M70 22 L52 30 L18 58 L36 92 L54 82 L54 182 L146 182 L146 82 L164 92 L182 58 L148 30 L130 22 Q100 48 70 22Z" fill="'+c1+'" stroke="#0006" stroke-width="2"/>'+
    '<path d="M70 22 Q100 48 130 22 L124 20 Q100 40 76 20Z" fill="'+c2+'"/><rect x="54" y="168" width="92" height="6" fill="'+c2+'" opacity=".7"/></svg>';
}
function lvKitHead(live){
  try{
    const goals=live.events.filter(e=>e.type==='goal'&&e.minute!=null);
    const side=(id,score)=>{
      const by=new Map();
      for(const e of goals.filter(e=>e.team===id)){const k=e.name??'—';if(!by.has(k))by.set(k,[]);by.get(k).push(Math.max(1,Math.round(e.minute))+'′'+(e.pen?' pen.':e.direct?' ld':''));}
      const list=[...by].map(([n,ms])=>'<li><b>'+esc(n)+'</b> <span>'+ms.join(', ')+'</span></li>').join('');
      return '<div class="lvk-team"><div class="lvk-kit">'+lvKitImg(id)+'<i class="lvk-crest">'+crestBadge(id,44)+'</i></div>'+
        '<h3 style="--k:'+(crestTint(id).club||'#ffd56e')+'">'+esc(club(id))+'</h3><b class="lvk-score">'+score+'</b>'+
        '<ul class="lvk-goals">'+(list||'<li class="muted">—</li>')+'</ul></div>';
    };
    return '<section class="lvk">'+side(live.home,live.a)+side(live.away,live.b)+'</section>';
  }catch(e){console.error(e);return '';}
}
"""
CSS = r"""
/* ===== V5.10 · Resumo do jogo com camisolas ===== */
.lv2-resumo .lvk{display:grid;grid-template-columns:1fr 1fr;gap:18px;padding:10px 16px 12px;margin-bottom:8px;border-bottom:1px solid #ffffff14}
.lvk-team{display:flex;flex-direction:column;align-items:center;text-align:center;min-width:0}
.lvk-kit{position:relative;width:118px;height:118px}
.lvk-kit img,.lvk-kit svg{width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 4px 10px #0008)}
.lvk-crest{position:absolute;left:-14px;bottom:-4px;filter:drop-shadow(0 2px 4px #000a)}
.lvk-team h3{margin:8px 0 0;width:100%;padding-bottom:5px;border-bottom:3px solid var(--k);font-size:1.05rem;font-weight:800;text-transform:uppercase;letter-spacing:.03em;color:#ffd56e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lvk-score{font-size:2.6rem;font-weight:900;line-height:1.1;margin:4px 0 2px;color:#fff}
.lvk-goals{list-style:none;margin:0;padding:0;font-size:.85rem;line-height:1.45}
.lvk-goals b{font-weight:700;color:#fff}.lvk-goals span{color:#ffd56e}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
