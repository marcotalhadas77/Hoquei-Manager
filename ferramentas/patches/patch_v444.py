"""V4.44 · Logótipo novo (estilo clássico de manager, «proposta G»): linha branca, HOQUEI em letras grandes, faixa dourada
com MANAGER, bloco vermelho com a época, linha branca. Sem «By Marco Talhadas» (fica por baixo, com a versão).
O logótipo é desenhado pelo próprio jogo com a letra Archivo (sem imagem guardada): sai a antiga imagem webp."""
import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# imagem antiga → imagem vazia (o desenho novo entra quando a letra carrega)
BLANK = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
pat = re.compile(r'<h1 class="game-brand"><img src="data:image/webp;base64,[A-Za-z0-9+/=]*" width="1150" height="383" alt="Hoquei Manager 2026 — By Marco Talhadas">')
m = pat.findall(html)
if len(m) != 1:
    raise SystemExit(f"[brand] expected 1 match, found {len(m)}")
html = pat.sub('<h1 class="game-brand"><img src="' + BLANK + '" width="1120" height="460" alt="Hoquei Manager 2026/27">', html)
once("alt=\"Hoquei Manager 2026 — By Marco Talhadas\" width=\"1150\" height=\"383\"", "alt=\"Hoquei Manager 2026/27\" width=\"1120\" height=\"460\"", "title-alt")

JS = r"""
// ===== V4.44 · Logótipo (clássico de manager) =====
function drawGameLogo(W=1120,H=460){
  const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
  const GOLD='#ffd56e',WHITE='#f4f7fb',NAVY='#0b1a2e',RED='#d8333b';
  const fit=(t,x,y,size,width,fill)=>{g.font='800 '+size+'px Archivo';const ws=[...t].map(ch=>g.measureText(ch).width);const sum=ws.reduce((a,b)=>a+b,0);
    const sp=t.length>1?(width-sum)/(t.length-1):0;let cx=x;g.fillStyle=fill;[...t].forEach((ch,i)=>{g.fillText(ch,cx,y);cx+=ws[i]+sp;});};
  const L=20,R=W-20,w=R-L;
  g.fillStyle=WHITE;g.fillRect(L,40,w,6);
  fit('HOQUEI',L,250,230,w,WHITE);
  g.fillStyle=GOLD;g.fillRect(L,276,w-210,110);
  fit('MANAGER',L+34,362,96,w-210-68,NAVY);
  g.fillStyle=RED;g.fillRect(R-196,276,196,110);
  const y=state?.year??2026;
  g.fillStyle=WHITE;g.font='800 56px Archivo';g.textAlign='center';g.fillText(String(y).slice(-2)+'/'+String(y+1).slice(-2),R-98,352);g.textAlign='left';
  g.fillStyle=WHITE;g.fillRect(L,408,w,6);
  return c.toDataURL('image/png');
}
let gameLogoYear=null;
async function applyGameLogo(){
  try{await document.fonts.load('800 100px Archivo');}catch{}
  const y=state?.year??2026;if(gameLogoYear===y&&document.querySelector('.game-brand img')?.dataset.logo)return;
  gameLogoYear=y;const url=drawGameLogo();
  for(const img of document.querySelectorAll('.game-brand img,.title-logo')){img.src=url;img.dataset.logo='1';}
}
applyGameLogo();
// a época no bloco vermelho acompanha a carreira; o ecrã inicial lê o logótipo do topo
renderView=(prev=>function(){prev();try{if((state?.year??2026)!==gameLogoYear)applyGameLogo();else{const u=document.querySelector('.game-brand img')?.getAttribute('src');for(const i of document.querySelectorAll('.title-logo'))if(i.getAttribute('src')!==u)i.src=u;}}catch{}})(renderView);
"""
CSS = r"""
/* V4.44 · logótipo */
.title-logo{width:min(92vw,700px)}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
