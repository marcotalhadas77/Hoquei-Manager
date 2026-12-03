"""V5.35 · Caras dos jogadores no perfil (pedido do utilizador, fotos do Benfica).
- Fotos em base/fotos/<Clube>/<Nome do jogador>.webp|png (sem fundo; `ferramentas/fotos_sem_fundo.py` tira o fundo
  liso das fotos que o utilizador manda). Em cada construção são reduzidas (máx. 180 px) e metidas no jogo (`FOTOS`).
- Ligação ao jogador pela base: nome do jogador no plantel inicial desse clube (`realDb.rosters`) → `p.db`, por isso a
  foto acompanha o jogador quando muda de clube; se o nome não estiver nesse clube, procura em toda a base (só se for
  único). Jogadores sem `p.db` (formação) só pelo nome + clube atual.
- Perfil: a cara aparece antes do número, encostada ao fundo do cabeçalho, sem o fazer crescer (`playerPage`)."""
import base64, io, json, pathlib, sys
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

fotos = []
pasta = RAIZ / "base" / "fotos"
for d in sorted(p for p in pasta.iterdir() if p.is_dir()) if pasta.exists() else []:
    for f in sorted(d.iterdir()):
        if f.suffix.lower() not in (".png", ".webp", ".jpg", ".jpeg"):
            continue
        im = Image.open(f).convert("RGBA"); im.thumbnail((180, 180), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "WEBP", quality=85, method=6)
        fotos.append([d.name, f.stem, "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()])
print(f"fotos de jogadores: {len(fotos)}")

JS = r"""
// ===== V5.35 · Caras dos jogadores =====
const FOTOS=@@FOTOS@@;
let FOTO_DB=null,FOTO_CN=null;
function fotoNorm(s){return String(s??'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();}
function fotoMaps(){
  if(FOTO_DB)return;
  FOTO_DB=new Map();FOTO_CN=new Map();
  const all=Object.values(realDb.rosters??{}).flat();
  for(const [cn,pn,src] of FOTOS){
    const n=fotoNorm(pn),fw=fotoNorm(cn).split(' ');
    // pasta com o nome do clube no jogo; aceita também nomes maiores (ex.: «SL Benfica» → Benfica)
    let c=clubs.findIndex(c=>fotoNorm(c.name)===fotoNorm(cn));
    if(c<0){let best=-1;clubs.forEach((k,i)=>{const w=fotoNorm(k.name).split(' ');if(w.every(x=>fw.includes(x))&&(best<0||w.length>fotoNorm(clubs[best].name).split(' ').length))best=i;});c=best;}
    FOTO_CN.set(fotoNorm(cn)+'|'+n,src);
    let hit=c>=0?(realDb.rosters?.[c]??[]).find(x=>fotoNorm(x[0])===n):null;
    if(!hit){const m=all.filter(x=>fotoNorm(x[0])===n);if(m.length===1)hit=m[0];}
    if(hit&&hit[2]!=null)FOTO_DB.set(hit[2],src);
  }
}
function playerFoto(p){
  try{fotoMaps();if(!p)return null;
    return (p.db!=null?FOTO_DB.get(p.db):null)??FOTO_CN.get(fotoNorm(club(p.team))+'|'+fotoNorm(p.name))??null;}catch{return null;}
}
playerPage=(prev=>function(p){
  const h=prev(p);
  try{const src=playerFoto(p);
    if(src)return h.replace('<div class="pp-id"><span class="pp-num">','<div class="pp-id"><img class="pp-face" src="'+src+'" alt=""><span class="pp-num">');}
  catch(e){console.error(e);}
  return h;
})(playerPage);
"""
JS = JS.replace("@@FOTOS@@", json.dumps(fotos, ensure_ascii=False, separators=(",", ":")))

CSS = r"""
/* V5.35 · cara do jogador no perfil: encostada ao fundo do cabeçalho, sem o fazer crescer */
.pp-face{height:6.8rem;width:auto;max-width:7rem;object-fit:contain;object-position:bottom;align-self:flex-end;margin:-14px -4px -13px -6px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))}
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
