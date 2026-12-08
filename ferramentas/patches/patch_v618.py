"""V6.18 · Etiqueta «CD» certa depois dos play-offs (visto no teste da mudança de época da V6.17).
Nas ligas com play-off (NLB, Placard, OK Liga, Angola…) a classificação final põe o campeão e o finalista no topo
depois do desempate; a explicação «À frente do X pelo confronto direto» podia ficar por baixo do X (NLB 2027/28:
3.º RHC Dornbirn «à frente do Genève RHC», que estava em 2.º). Agora cada etiqueta guarda as equipas que deixou para
trás no seu empate e só aparece se nenhuma delas estiver acima na tabela mostrada."""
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
// ===== V6.18 · Etiqueta «CD» só quando a ordem do empate se mantém na tabela mostrada
tb617Apply=(prev=>function(rows,G,o){
  const out=prev(rows,G,o);
  try{
    rows.forEach((x,i)=>{
      delete x.cd618;
      if(x.cd617)x.cd618=rows.slice(i+1).filter(y=>y.p===x.p).map(y=>String(o.key(y)));
    });
  }catch(e){console.error(e);}
  return out;
})(tb617Apply);
fxTable=(prev=>function(rows,opts){
  if(!Array.isArray(rows)||!rows.some(r=>r&&r.cd617))return prev(rows,opts);
  const pos=new Map(rows.map((r,i)=>[String(r?.id??r?.c),i])),hid=[];
  rows.forEach((r,i)=>{
    if(r?.cd617&&(r.cd618??[]).some(k=>(pos.get(k)??1e9)<i)){hid.push([r,r.cd617]);delete r.cd617;}
  });
  try{return prev(rows,opts);}finally{for(const [r,t] of hid)r.cd617=t;}
})(fxTable);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.18 aplicado: etiqueta CD certa depois dos play-offs")
