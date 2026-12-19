"""V6.91 — cor do clube (ou da seleção) escolhida no Editor de equipamentos.
No separador «Principal» do editor há «Cor do clube no jogo» (`m.cor`, nula = automática). Quando existe no
base/equipamentos.json (`EQ90`), manda como as cores escolhidas à mão do base/camisolas/cores.json (patch v534):
`kitColors[clube].rgb` → faixa de cima das páginas (`clubTints`/`crestTint`/`applyClubTint`) e 3D (`m3dClub`);
os clubes com tom neutro (camisola preta `BK71`, Santos/Mogiana `BR68_NEUTRAL`) passam à cor escolhida.
Seleções: `NT607_COL[país][0]`.
As outras novidades da V6.91 (contorno do número e nome, riscas de lado, degradê, número à frente, 2 riscas
verticais, lado do número dos calções, grossura das riscas das mangas) estão no motor (ferramentas/motor3d/equip.js)
e no editor (ferramentas/editor).
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


JS = r"""
// ===== V6.91 · cor do clube / seleção escolhida no editor (m.cor) =====
{const h2r=h=>{const v=parseInt(String(h).slice(1),16);return [v>>16&255,v>>8&255,v&255];},ids=new Set();
 for(const [k,e] of Object.entries(EQ90.kits||{})){const cor=e&&e.m&&e.m.cor;if(!cor||!/^#[0-9a-f]{6}$/i.test(cor))continue;const n=k.slice(3);
  if(k.startsWith('cl:')){kitColors[n]={...(kitColors[n]??{white:false}),rgb:h2r(cor)};const c=clubs.find(x=>x.name===n);if(c)ids.add(c.id);}
  else if(k.startsWith('nt:')&&NT607_COL[n])NT607_COL[n]=[cor,...NT607_COL[n].slice(1)];}
 for(const arr of [BK71,BR68_NEUTRAL])for(let i=arr.length-1;i>=0;i--)if(ids.has(arr[i]))arr.splice(i,1);}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
