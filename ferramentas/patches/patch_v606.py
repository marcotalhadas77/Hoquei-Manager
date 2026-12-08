"""V6.06 · Títulos reais a somar também no teu clube e nas seleções (pedidos do utilizador «Benfica não soma os
títulos no painel» e «fazer igual para as seleções»).
- Ficha do clube: o cabeçalho do teu próprio clube dizia «Títulos na carreira» e contava só os ganhos na carreira
  (a V6.05 só mudou os outros clubes). Agora todos os clubes mostram «Títulos» = títulos reais de antes do jogo +
  títulos da carreira (os mesmos do Palmarés).
- Página de cada seleção: o cabeçalho «Títulos» e o Palmarés da Visão geral contavam só a carreira. Agora juntam os
  títulos reais de antes do jogo (`NT92_H`: Mundial, Intercontinental, Europeu, Pan-Americano, Africano, Montreux;
  campeão, 2.º e 3.º) aos da carreira (`nt91Tours` + `nt92Stage`: Campeão / Finalista ou 2.º lugar / 3.º lugar),
  por prova, com Vencedor / Vice / Terceiro lugar e os anos, no mesmo desenho do Palmarés dos clubes (`pl-grid`)."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.06 · Palmarés das seleções com os títulos reais de antes do jogo =====
function nt606Data(c){
  const by=new Map();
  const add=(label,pos,y)=>{if(!label||!y)return;let m=by.get(label);if(!m)by.set(label,m={label,w:[],v:[],t:[]});const l=[m.w,m.v,m.t][pos];if(!l.includes(y))l.push(y);};
  for(const k of NT92_K)for(const x of (NT92_H[k]??[]).map(r=>r.split('|')))[x[2],x[3],x[4]].forEach((n,pos)=>{if(n===c)add(NT92_C[k].n,pos,String(x[0]));});
  try{for(const T of nt91Tours()){
    if(!T.done||!T.teams?.includes(c))continue;
    const st=nt92Stage(T,c),pos=st==='Campeão'?0:st==='Finalista'||st==='2.º lugar'?1:st==='3.º lugar'?2:-1;
    if(pos<0)continue;
    add(T.cname,pos,String(T.k?.startsWith('old')?T.y+'/'+String(T.y+1).slice(-2):T.y));
  }}catch(e){console.error(e);}
  // pela importância da prova (Mundial, Intercontinental, Europeu, Pan-Americano, Africano, Montreux; provas antigas no fim)
  const ord=l=>{const i=NT92_K.findIndex(k=>NT92_C[k].n===l);return i<0?99:i;};
  return [...by.values()].sort((a,b)=>ord(a.label)-ord(b.label)||b.w.length-a.w.length||a.label.localeCompare(b.label,'pt'));
}
function nt606Count(c){return nt606Data(c).reduce((n,m)=>n+m.w.length,0);}
function nt606Html(c){
  const data=nt606Data(c);
  if(!data.length)return '<p class="fx-empty">Ainda sem títulos nem pódios.</p>';
  const yrs=l=>[...l].sort((a,b)=>pl605Key(a)-pl605Key(b)||a.localeCompare(b)).join(', ');
  return '<div class="pl-grid nt606">'+data.map(m=>'<div class="pl-comp"><div class="pl-head"><b>'+esc(m.label)+'</b></div>'+
    (m.w.length?'<div class="pl-row win"><span>Vencedor 🏆 <em>('+m.w.length+')</em></span><span>'+yrs(m.w)+'</span></div>':'')+
    (m.v.length?'<div class="pl-row"><span>Vice <em>('+m.v.length+')</em></span><span>'+yrs(m.v)+'</span></div>':'')+
    (m.t.length?'<div class="pl-row"><span>Terceiro lugar <em>('+m.t.length+')</em></span><span>'+yrs(m.t)+'</span></div>':'')+'</div>').join('')+'</div>';
}
"""
# Ficha do clube: o teu clube também conta os títulos reais
once("'<div class=\"fx-tile\"><b>'+(own?palm.length:palmaresData(id).reduce((n,m)=>n+m.w.length,0))+'</b><small>'+(own?'Títulos na carreira':'Títulos')",
     "'<div class=\"fx-tile\"><b>'+palmaresData(id).reduce((n,m)=>n+m.w.length,0)+'</b><small>'+'Títulos'", 'tile-clube')
# Seleções: cabeçalho e palmarés
once("tile(titles.length,'Títulos')", "tile(nt606Count(c),'Títulos')", 'tile-sel')
once("'<section class=\"fx-month\"><header><span>Palmarés</span><small>na carreira</small></header>'+(pal||'<p class=\"fx-empty\">Ainda sem títulos na carreira.</p>')+'</section>'",
     "'<section class=\"fx-month\"><header><span>Palmarés</span><small>Títulos reais de antes do jogo e da carreira</small></header>'+nt606Html(c)+'</section>'", 'pal-sel')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", ".nt606.pl-grid{grid-template-columns:1fr}\n</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.06 aplicado: títulos reais no cabeçalho do teu clube e no palmarés das seleções")
