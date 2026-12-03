"""V5.29 · Logótipos verdadeiros dos patrocinadores (autorização do utilizador para os ir buscar).
Os logótipos estão em base/marcas/<nome da empresa>.png (tirados da Wikimedia Commons, propriedade «logótipo» da
Wikidata de cada empresa; o nome do ficheiro é o nome da empresa no jogo sem apóstrofos, ex.: «Sainsburys.png»).
Para trocar ou acrescentar um logótipo basta pôr o ficheiro nessa pasta (png, webp ou jpg) e construir outra vez.
Em cada construção os ficheiros são aparados, reduzidos (máx. 260×80) e metidos no jogo em WebP (`SP7_LOGO`).
- Etiquetas das empresas (mensagens, negociação, Finanças › Patrocínio): fundo branco com o logótipo (`sp7Chip`).
- Placas da pista 2D: placa branca com o logótipo (`sp7Band`); quando a imagem acaba de carregar a pista é redesenhada.
- Empresas sem ficheiro continuam escritas com as cores da marca."""
import base64, io, pathlib, sys
from PIL import Image

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
raiz = pathlib.Path(__file__).resolve().parents[2]

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

def trim(im):
    im = im.convert("RGBA")
    px = im.load(); w, h = im.size
    # fundo branco opaco passa a transparente (só nas margens a partir dos cantos não: basta para aparar)
    box = None
    alpha = im.getchannel("A")
    if alpha.getextrema()[0] < 250:
        box = alpha.point(lambda a: 255 if a > 12 else 0).getbbox()
    else:
        g = im.convert("L").point(lambda v: 255 if v < 245 else 0)
        box = g.getbbox()
    return im.crop(box) if box else im

logos = {}
pasta = raiz / "base" / "marcas"
files = sorted(p for p in pasta.glob("*") if p.suffix.lower() in (".png", ".webp", ".jpg", ".jpeg")) if pasta.exists() else []
if not any(f.stem == "AZEMAD" for f in files) and (raiz / "base" / "azemad.png").exists():
    files.append(raiz / "base" / "azemad.png")
for f in files:
    try:
        im = trim(Image.open(f))
        im.thumbnail((260, 80), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "WEBP", quality=88, method=6)
        logos["AZEMAD" if f.stem.lower() == "azemad" else f.stem] ="data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
    except Exception as e:
        print("logótipo ignorado:", f.name, e)
print(f"logótipos dos patrocinadores: {len(logos)}")
import json
LOGOS = json.dumps(logos, ensure_ascii=False, separators=(",", ":"))

JS = r"""
// ===== V5.29 · Logótipos verdadeiros dos patrocinadores =====
const SP7_LOGO=@@LOGOS@@;
const SP7_IMG={};
function sp7LogoSrc(co){return SP7_LOGO[String(co??'').replace(/'/g,'')]??null;}
function sp7LogoImg(co){
  const src=sp7LogoSrc(co);if(!src)return null;
  if(SP7_IMG[co])return SP7_IMG[co];
  const im=new Image();im.onload=()=>{P2.sp7key=null;try{if(P2.cv&&state?.match&&(!P2.lance||P2.lance.done))p2Draw();}catch{}};im.src=src;
  return SP7_IMG[co]=im;
}
sp7Chip=function(co,cls=''){
  const src=sp7LogoSrc(co);
  if(src)return '<span class="sp7-chip logo '+cls+'" title="'+esc(co)+'"><img src="'+src+'" alt="'+esc(co)+'"></span>';
  const [bg,fg]=sp7Col(co);return '<span class="sp7-chip '+cls+'" style="background:'+bg+';color:'+fg+'">'+esc(co)+'</span>';
};
sp7RinkBoards=(prev=>function(){
  const list=prev();if(!list)return list;
  const live=state?.match,c=live&&!live.neutral?state.sp7?.c?.[owningClub(live.home)]:null;
  const names=live?.neutral?['HOQUEI MANAGER','AZEMAD','Reno','Roll Line','HOQUEI MANAGER','Meneghini','TVT','AZEMAD']:Array.from({length:8},(_,i)=>c?.b?.[i]?.co??null);
  return list.map((b,i)=>{const co=names[i];const im=co?sp7LogoImg(co):null;return im?{...b,img:im,co}:b;});
})(sp7RinkBoards);
sp7Band=function(W,H,list){
  const key=W+'x'+H+'|'+list.map(b=>b.t+b.bg+b.fg+(b.img?(b.img.complete&&b.img.naturalWidth?'L':'l'):'')).join(',');
  if(P2.sp7key===key&&P2.sp7band)return P2.sp7band;
  const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d'),g=sp7Geo(W,H);
  c.fillStyle='#0d1320';p2RR(c,0,0,W,H,W/40*1.2);c.fill();
  const x0=g.ix+g.iw*.06,x1=g.ix+g.iw*.94,gap=Math.round(W*.008),bw=(x1-x0-gap*3)/4;
  list.forEach((b,i)=>{const top=i<4,j=i%4,x=x0+j*(bw+gap),y=top?g.m:H-g.m-g.bh,h=g.bh;
    const im=b.img&&b.img.complete&&b.img.naturalWidth?b.img:null;
    c.fillStyle=im?'#fff':b.bg;c.fillRect(x,y,bw,h);c.strokeStyle='rgba(0,0,0,.45)';c.lineWidth=1;c.strokeRect(x+.5,y+.5,bw-1,h-1);
    if(im){const mw=bw-16,mh=h-8,r=Math.min(mw/im.naturalWidth,mh/im.naturalHeight),w=im.naturalWidth*r,hh=im.naturalHeight*r;
      c.drawImage(im,x+(bw-w)/2,y+(h-hh)/2,w,hh);return;}
    c.fillStyle=b.fg;c.textAlign='center';c.textBaseline='middle';let fs=Math.round(h*.5);c.font='900 '+fs+'px Archivo, Arial';
    while(c.measureText(b.t).width>bw-14&&fs>9){fs--;c.font='900 '+fs+'px Archivo, Arial';}
    c.fillText(b.t,x+bw/2,y+h/2+1);});
  P2.sp7band=cv;P2.sp7key=key;return cv;
};
// sala de imprensa: parede do clube que recebe (antes do jogo = a tua sala; depois = sala do clube da casa;
// campo neutro = marcas da competição)
// cada imagem vira um endereço curto (blob) uma só vez: a parede repete os mesmos logótipos ~130 vezes
const SP7_BLOB=new Map();
function sp7Blob(src){
  if(!src||!src.startsWith('data:'))return src;
  let u=SP7_BLOB.get(src);if(u)return u;
  try{const [h,b]=src.split(',');const mime=/data:([^;]+)/.exec(h)[1],bin=atob(b),a=new Uint8Array(bin.length);
    for(let i=0;i<bin.length;i++)a[i]=bin.charCodeAt(i);u=URL.createObjectURL(new Blob([a],{type:mime}));}catch{u=src;}
  SP7_BLOB.set(src,u);return u;
}
function sp7WallTile(co){
  const src=sp7Blob(sp7LogoSrc(co));
  if(src)return '<div class="pw-t w"><img src="'+src+'" alt="'+esc(co)+'"></div>';
  const [bg,fg]=sp7Col(co);return '<div class="pw-t" style="background:'+bg+';color:'+fg+'"><b>'+esc(String(co).toUpperCase())+'</b></div>';
}
pc24Wall=(prev=>function(sess){
  const h=prev(sess);
  try{
    const g=pc23Game(sess),post=sess.kind!=='press_pre';
    const neutral=Boolean(post&&g&&g.neutral);
    const host=post&&g&&clubs[g.home]?g.home:state.team;
    let comp='';try{comp=g?.label??'';}catch{}
    const hm='<div class="pw-t hm"><b>HOQUEI</b><small>MANAGER</small></div>';
    const aze=(typeof P2_LOGO!=='undefined'&&P2_LOGO.src)?'<div class="pw-t w"><img class="aze" src="'+sp7Blob(P2_LOGO.src)+'" alt=""></div>':sp7WallTile('AZEMAD');
    let seq;
    if(neutral){
      seq=[comp?'<div class="pw-t w comp"><b>'+esc(comp)+'</b></div>':hm,aze,sp7WallTile('Roll Line'),sp7WallTile('Meneghini'),sp7WallTile('Reno'),sp7WallTile('TVT'),hm];
    }else{
      const crest=sp7Blob(pc23Crest(host)),ct=crest?'<div class="pw-t w"><img src="'+crest+'" alt=""></div>':hm;
      const c=state.sp7?.c?.[owningClub(host)],names=[];
      if(c)for(const d of [c.shirt,c.shorts,...(c.b??[])])if(d?.co&&!names.includes(d.co))names.push(d.co);
      const tiles=names.map(sp7WallTile);if(tiles.length<3)tiles.push(hm);
      seq=[];tiles.forEach((t,i)=>{if(i%2===0)seq.push(ct);seq.push(t);});
      if(seq.length<4)seq.push(ct,hm);
    }
    let rows='';
    for(let r=0;r<9;r++){let cells='';const off=(r*3)%seq.length;for(let i=0;i<15;i++)cells+=seq[(off+i)%seq.length];rows+='<div class="pw-row'+(r%2?' odd':'')+'">'+cells+'</div>';}
    return h.replace(/<div class="pw-wall">[\s\S]*?<\/div><div class="pw-shade">/,()=>'<div class="pw-wall">'+rows+'</div><div class="pw-shade">');
  }catch(e){console.error(e);return h;}
})(pc24Wall);
""".replace("@@LOGOS@@", LOGOS)

CSS = r"""
/* V5.29 · logótipos dos patrocinadores */
.sp7-chip.logo{background:#fff;padding:3px 10px}.sp7-chip.logo img{display:block;max-height:22px;max-width:120px;object-fit:contain}
.sp7-chip.big.logo img{max-height:34px;max-width:150px}
.sp7-bd .sp7-chip{height:46px}.sp7-bd .sp7-chip.logo img{max-height:36px;max-width:92%}
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
