"""V4.91 · Na pista da Tática só aparece a equipa (pedido do utilizador, com imagem: «na pista só aparece a equipa, sem mexer
em nada; de lado escolhe-se»):
- A pista mostra só a camisola com o número, a posição, o nome e, se houver, a instrução individual (texto, sem listas).
- Na coluna ao lado da pista: «Cinco inicial» (guarda-redes e as 4 posições do sistema, cada uma com a lista do jogador e a
  lista da instrução) por cima dos «Suplentes»."""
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
// ===== V4.91 · Pista da Tática só com a equipa; escolhas na coluna do lado =====
tqRink=(prev=>function(...a){
  let h=prev(...a);
  const sel=s=>{const m=s.match(/<option value="[^"]*" selected>([^<]*)<\/option>/);return m?m[1]:'';};
  h=h.replace(/<select class="tq-name-sel"[^>]*>[\s\S]*?<\/select>/g,s=>'<b class="tq-name">'+(sel(s).split(' · ')[0]||'—')+'</b>');
  h=h.replace(/<select class="tq-instr"[^>]*>[\s\S]*?<\/select>/g,s=>{const t=sel(s);return t&&t!=='Sem instrução'?'<small class="tq-ins">'+t+'</small>':'';});
  return h;
})(tqRink);
tqBench=(prev=>function(){
  let start='';
  try{
    const five=selection(state.team),slots=tqAssign(state.tactic,five),all=callupSlots(),rules=state.instructions?.[state.team]??{};
    const avail=sortPlayers(squad().filter(p=>!playerUnavailable(p,healthDay())));
    const pSel=(p,gk)=>{const idx=p?all.indexOf(p.id):-1;if(idx<0)return '<b>—</b>';
      return '<select data-callup="'+idx+'" aria-label="Jogador">'+avail.filter(x=>(x.role==='GR')===gk).map(x=>option(x.id,surname(x.name)+' · '+starText(x.rating),p.id)).join('')+'</select>';};
    const iSel=p=>'<select class="tq-side-instr" data-tq-instr="'+p.id+'" aria-label="Instrução individual">'+option('','Sem instrução',rules[p.id]??'')+Object.entries(individualRoles).map(([k,v])=>option(k,v,rules[p.id]??'')).join('')+'</select>';
    const row=(lab,p,gk)=>'<div class="tq-sub tq-st"><i class="tq-shirt sm'+(gk?' gk':' st')+'">'+(p?.shirt??'')+'</i><div><small class="tq-st-pos">'+esc(lab)+'</small>'+pSel(p,gk)+(p&&!gk?iSel(p):'')+'</div></div>';
    start='<div class="tq-bench tq-five"><h4>Cinco inicial</h4>'+row('Guarda-redes',five[0],true)+slots.map(s=>row(s.short==='M'?'Mobilidade':s.label,s.p,false)).join('')+'</div>';
  }catch(e){console.error(e);}
  return '<div class="tq-side">'+start+prev()+'</div>';
})(tqBench);
"""
CSS = r"""
/* ===== V4.91 · Pista só com a equipa ===== */
.tq-field{grid-template-columns:1fr 200px}
.tq-side{display:flex;flex-direction:column;gap:14px}
.tq-st small.tq-st-pos{font-size:.64rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#ffd56e;margin-bottom:2px}
.tq-st select{margin-top:2px}
.tq-st .tq-side-instr{color:#9fc3ff;font-size:.68rem}
.tq-shirt.sm.st{background:#ffffff26}
.tq-slot .tq-name{display:block;margin-top:2px;padding:1px 8px;border-radius:6px;background:#0c121bdd;font-size:.8rem;white-space:nowrap}
.tq-slot .tq-ins{font-size:.64rem;color:#9fc3ff;background:#0c121bdd;border-radius:6px;padding:0 6px;white-space:nowrap}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
