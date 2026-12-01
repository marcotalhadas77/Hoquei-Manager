"""V4.82 · As nacionalidades desapareciam depois de carregar uma gravação (relato do utilizador, com imagens do Plantel e da
ficha da UD Oliveirense). Causa: `validate()` (corre ao carregar) refazia a nacionalidade dos jogadores reais só a partir da
lista antiga dos jogadores das seleções (`playerNationality` → `nationalityByName`), ignorando a base de dados; numa
carreira nova 2 346 jogadores tinham nacionalidade, depois de carregar ficavam 81.
Agora, depois de validar, a nacionalidade vem primeiro da base de dados (`realDb.players[p.db][3]`); só sem ela fica a da
lista das seleções. As gravações antigas ficam certas ao serem abertas."""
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
// ===== V4.82 · Nacionalidade da base de dados também nas gravações carregadas =====
validate=(prev=>function(s,...a){
  const r=prev(s,...a);
  try{for(const p of (r&&r.players?r:s)?.players??[]){if(p&&p.db!==undefined&&p.db!==null){const n=realDb.players[p.db]?.[3];if(n)p.nationality=n;}}}catch(e){console.error(e);}
  return r;
})(validate);
// a gravação aberta agora também fica corrigida
renderView=(prev=>function(){
  try{if(state?.players&&!state.natFix482){state.natFix482=true;for(const p of state.players){if(p&&p.db!==undefined&&p.db!==null){const n=realDb.players[p.db]?.[3];if(n)p.nationality=n;}}}}catch{}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
