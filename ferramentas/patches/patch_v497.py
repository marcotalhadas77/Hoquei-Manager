"""V4.97 · Pista 2D com chão de madeira (tacos) e o logótipo AZEMAD (pedido do utilizador, com foto de um pavilhão e o
logótipo):
- O piso azul passa a madeira clara em tacos compridos (tons a variar e juntas desencontradas, como na foto); as linhas
  passam a vermelho, como no pavilhão da foto, para se verem bem na madeira.
- O logótipo AZEMAD (base/azemad.png, convertido a branco) aparece dos dois lados do círculo central, ao alto, um virado
  para cada lado, como o «SAN JUAN» da foto.
- Sai a caixa «Últimos minutos» da Tática do jogo (pedido do utilizador: «não faz sentido haver»); a mentalidade já serve
  para segurar a vantagem ou atacar."""
import pathlib, sys, base64, io

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# logótipo a branco (o preto vira branco; o fundo fica transparente)
from PIL import Image
logo = pathlib.Path(__file__).resolve().parents[2] / "base" / "azemad.png"
im = Image.open(logo).convert("RGBA")
px = im.load()
w, h = im.size
out = Image.new("RGBA", (w, h), (255, 255, 255, 0))
po = out.load()
for y in range(h):
    for x in range(w):
        r, g, b, a = px[x, y]
        lum = (r * 299 + g * 587 + b * 114) / 1000
        al = int((255 - lum) * a / 255)
        po[x, y] = (255, 255, 255, al)
bb = out.getbbox()
out = out.crop(bb)
tw = 640
out = out.resize((tw, round(out.size[1] * tw / out.size[0])), Image.LANCZOS)
buf = io.BytesIO(); out.save(buf, "PNG", optimize=True)
B64 = base64.b64encode(buf.getvalue()).decode()

once("WL='rgba(255,255,255,.88)';", "WL='rgba(196,32,36,.92)';", "lines")
once("c.fillStyle='#2160b4';p2RR(c,6,6,W-12,H-12,S*1);c.fill();\n  c.fillStyle='rgba(255,255,255,.05)';for(let i=0;i<20;i+=2)c.fillRect(6,6+i*S,W-12,S);",
     "c.save();p2RR(c,6,6,W-12,H-12,S*1);c.clip();c.drawImage(p2Floor(W,H,S),0,0);c.restore();", "floor")

JS = r"""
// ===== V4.97 · Pista 2D em madeira (tacos) com o logótipo AZEMAD =====
const P2_LOGO=new Image();P2_LOGO.src='data:image/png;base64,__B64__';
P2_LOGO.onload=()=>{P2.floorKey=null;try{if(P2.cv&&(!P2.lance||P2.lance.done))p2Draw();}catch{}};
function p2Floor(W,H,S){
  const key=W+'x'+H+(P2_LOGO.complete&&P2_LOGO.naturalWidth?'L':'');
  if(P2.floorKey===key&&P2.floorCv)return P2.floorCv;
  const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d');
  // tacos: tiras ao comprido, peças de comprimentos diferentes, juntas desencontradas
  let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
  c.fillStyle='#c99a62';c.fillRect(0,0,W,H);
  const pw=Math.max(7,Math.round(S*.34));
  for(let y=0,row=0;y<H;y+=pw,row++){
    let x=-rnd()*S*2.5;
    while(x<W){const len=S*(1.6+rnd()*1.8),l=56+rnd()*12,s=40+rnd()*12,hh=28+rnd()*6;
      c.fillStyle='hsl('+hh.toFixed(1)+','+s.toFixed(1)+'%,'+l.toFixed(1)+'%)';c.fillRect(x,y,len,pw);
      // veios da madeira
      c.strokeStyle='rgba(120,70,30,.10)';c.lineWidth=1;for(let k=0;k<2;k++){const yy=y+pw*(.3+rnd()*.4);c.beginPath();c.moveTo(x+2,yy);c.bezierCurveTo(x+len*.3,yy+rnd()*2-1,x+len*.7,yy+rnd()*2-1,x+len-2,yy);c.stroke();}
      c.fillStyle='rgba(70,40,15,.28)';c.fillRect(x+len-1,y,1,pw);x+=len;}
    c.fillStyle='rgba(70,40,15,.22)';c.fillRect(0,y+pw-1,W,1);
  }
  // brilho do verniz e luz do pavilhão
  const g=c.createRadialGradient(W/2,H/2,H*.1,W/2,H/2,W*.62);g.addColorStop(0,'rgba(255,240,210,.16)');g.addColorStop(1,'rgba(60,30,10,.18)');c.fillStyle=g;c.fillRect(0,0,W,H);
  // logótipo dos dois lados do círculo central, ao alto
  if(P2_LOGO.complete&&P2_LOGO.naturalWidth){
    const lw=S*5.2,lh=lw*P2_LOGO.naturalHeight/P2_LOGO.naturalWidth,off=3*S+S*.7+lh/2;
    for(const side of [-1,1]){c.save();c.translate(W/2+side*off,H/2);c.rotate(side*Math.PI/2);c.globalAlpha=.92;
      c.shadowColor='rgba(60,30,10,.35)';c.shadowBlur=2;c.drawImage(P2_LOGO,-lw/2,-lh/2,lw,lh);c.restore();}
  }
  P2.floorCv=cv;P2.floorKey=key;return cv;
}
// sai a caixa «Últimos minutos» (abordagem e guarda-redes fora) da Tática do jogo: a mentalidade já faz esse papel
closingControls=function(){return '';};
"""
JS = JS.replace("__B64__", B64)
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html), "logo", len(B64))
