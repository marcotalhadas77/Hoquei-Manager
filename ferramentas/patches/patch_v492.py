"""V4.92 · Tática arrumada como no FM (pedido do utilizador, com imagem: «fica muito cá para baixo… de outra maneira»):
- As escolhas fazem-se na tabela «Seleção» da direita, como no FM: em cada linha (GR, posições do sistema, S1…S5) a coluna
  Jogador é uma lista para escolher o jogador, e a coluna Função tem a lista da instrução individual dos titulares.
- A pista e a coluna dos suplentes ao lado só mostram a equipa (nome que abre o perfil, posição, instrução em texto);
  sai a coluna «Cinco inicial» com listas, por isso a página já não desce.
- Cartões da esquerda só com a escolha (as explicações estão na janela «Mudar»), com «» Mudar» ao lado do título;
  pista um pouco mais pequena."""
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
// ===== V4.92 · Tática como no FM: escolhas na tabela da direita, pista e suplentes só a mostrar =====
const tqLink=p=>p?'<button class="plink tq-name" data-player="'+p.id+'">'+esc(surname(p.name))+'</button>':'<b class="tq-name">—</b>';
tqRink=(prev=>function(plan,slots,five){
  let h=prev(plan,slots,five),k=0;const order=[...slots.map(s=>s.p),five[0]];
  return h.replace(/<b class="tq-name">[^<]*<\/b>/g,()=>tqLink(order[k++]));
})(tqRink);
tqBench=function(){
  try{
    const all=callupSlots(),n=all.slice(5).filter(x=>x!=null).length,rules=state.instructions?.[state.team]??{};
    return '<div class="tq-bench"><h4>Suplentes <small>'+n+'/5</small></h4>'+all.slice(5).map((id,i)=>{const p=state.players[id];
      return '<div class="tq-sub"><i class="tq-shirt sm'+(i===0?' gk':'')+'">'+(p?.shirt??'')+'</i><div>'+(p?tqLink(p):'<b>Sem jogador</b>')+'<small>'+(i===0?'GR':esc(roles[p?.role]??''))+'</small></div></div>';}).join('')+
      '<button data-act="callup-auto" class="tq-auto">Escolher automaticamente</button></div>';
  }catch(e){console.error(e);return '';}
};
tqTable=function(slots,five){
  const callup=callupSlots(),inside=new Set(callup.filter(id=>id!=null));
  const avail=sortPlayers(squad().filter(p=>!playerUnavailable(p,healthDay())));
  const others=sortPlayers(squad().filter(p=>!p.retired&&!inside.has(p.id)));
  const rules=state.instructions?.[state.team]??{};
  const last5=p=>{const L=(p.mrL??[]).slice(-5);return L.length?'<span class="tq-l5">'+L.map(v=>'<i class="'+(v>=7.2?'g':v>=6.2?'y':'r')+'">'+String(v.toFixed(1)).replace('.',',')+'</i>').join('')+'</span>':'<span class="muted">—</span>';};
  const mor=p=>{const v=moraleOf(p);return '<span class="tq-mor '+(v>=65?'g':v>=50?'y':'r')+'" title="'+esc(moraleLabel(v))+'"><i></i>'+v+'</span>';};
  const nat=p=>'<td title="'+esc(roles[p.role])+'">'+({GR:'GR',DefesaMedio:'D/M',Avancado:'AV'}[p.role]??roles[p.role])+'</td>';
  const pSel=(idx,id,gk)=>'<select class="tq-tsel" data-callup="'+idx+'" aria-label="Escolher jogador">'+(id==null?option('','Escolher jogador',''):'')+
    avail.filter(x=>(x.role==='GR')===gk).map(x=>option(x.id,x.name,id)).join('')+'</select>';
  const iSel=p=>'<select class="tq-tins" data-tq-instr="'+p.id+'" aria-label="Instrução individual">'+option('','Sem instrução',rules[p.id]??'')+Object.entries(individualRoles).map(([k,v])=>option(k,v,rules[p.id]??'')).join('')+'</select>';
  const stats=p=>p?'<td>'+stars(p.rating)+'</td>':'<td></td>';
  const tail=p=>p?'<td><span class="tq-cond">'+energyBar(prepOf(p))+'<b>'+prepOf(p)+'%</b></span></td><td>'+mor(p)+'</td>'+nat(p)+'<td>'+last5(p)+'</td><td>'+(p.goals??0)+'</td><td>'+mrCell(p)+'</td>':'<td colspan="6"></td>';
  const row=(pos,fun,idx,p,gk,cls)=>'<tr class="'+cls+'"><td class="tq-pos">'+pos+'</td><td class="tq-fun">'+fun+'</td>'+stats(p)+'<td class="tq-pl">'+pSel(idx,p?.id??null,gk)+'</td>'+tail(p)+'</tr>';
  const st=slots.map(s=>row(s.short,'<span>'+esc(s.label)+'</span>'+(s.p?iSel(s.p):''),s.p?callup.indexOf(s.p.id):-1,s.p,false,'tq-start'));
  const out=p=>'<tr class="tq-out"><td class="tq-pos">—</td><td class="tq-fun">'+(playerUnavailable(p,healthDay())?'Indisponível':'—')+'</td>'+stats(p)+'<td class="tq-pl">'+playerLink(p)+'</td>'+tail(p)+'</tr>';
  return '<section class="fx-month tq-table"><header><span>Seleção</span><small>'+inside.size+'/10 convocados · escolhe aqui os jogadores e as instruções</small></header><div class="tq-scroll"><table class="fx-table"><thead><tr><th>Pos.</th><th>Função</th><th>Nível</th><th>Jogador</th><th>Prep.</th><th>Moral</th><th title="Posição natural">Nat.</th><th>Últimos 5</th><th title="Golos na época">G</th><th>Nota</th></tr></thead><tbody>'+
    row('GR','Guarda-redes',0,five[0],true,'tq-start')+st.join('')+
    callup.slice(5).map((id,i)=>row('S'+(i+1),'Suplente',5+i,state.players[id],i===0,'tq-bench-row')).join('')+
    (others.length?'<tr class="tq-sep"><td colspan="10">Fora da convocatória</td></tr>'+others.map(out).join(''):'')+
    '</tbody></table></div></section>';
};
tqCard490=function(k,lines){
  const keep=k==='tr'?lines:lines.slice(0,1);
  return '<section class="tq-card tq-c2"><header><h4>'+esc(TQ_TITLES[k])+'</h4><button class="tq-change" data-tqm="open:'+k+'">» Mudar</button></header>'+
    keep.map(([b,t])=>'<p><b>'+esc(b)+'</b>'+(t?'<span>'+esc(t)+'</span>':'')+'</p>').join('')+'</section>';
};
"""
CSS = r"""
/* ===== V4.92 · Tática como no FM ===== */
@media (min-width:1601px){.tq-grid{grid-template-columns:258px 450px minmax(0,1fr)}}
.tq-field{grid-template-columns:1fr 160px;gap:10px;padding:10px 12px}
.tq-rink{max-width:250px}
.tq-slot .tq-name{border:0;cursor:pointer;color:#fff}
.tq-slot .tq-name:hover{color:#ffd56e}
.tq-sub .tq-name{display:block;background:none;border:0;padding:0;font-weight:700;font-size:.8rem;text-align:left;color:#fff;cursor:pointer}
.tq-sub .tq-name:hover{color:#ffd56e}
.tq-bench{gap:6px}
.tq-sub{padding:5px 8px}
.tq-auto{font-size:.7rem;padding:4px 8px}
.tq-table td.tq-pl{max-width:none;overflow:visible}
.tq-tsel{width:160px;font-size:.76rem;padding:2px 4px;height:26px;background:#0c121b;border:1px solid #ffffff2a;border-radius:6px;color:#fff;font-weight:700}
.tq-table td.tq-fun{max-width:none;overflow:visible}
.tq-table td.tq-fun span{display:block;font-size:.72rem}
.tq-tins{width:128px;font-size:.66rem;padding:0 4px;height:20px;color:#9fc3ff;background:#0c121b;border:1px solid #ffffff1f;border-radius:5px}
.tq-left{gap:10px}
.tq-c2{padding:10px 12px}
.tq-c2>header{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px}
.tq-c2>header h4{margin:0}
.tq-c2 .tq-change{margin:0;font-size:.7rem}
.tq-c2 p{text-align:left;font-size:.78rem;margin:0 0 3px}
.tq-c2 p b{display:inline;color:#fff}
.tq-c2 p span{display:inline;margin-left:6px;color:#ffd56e}
.tq-style .tq-hint{margin-bottom:0!important}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
