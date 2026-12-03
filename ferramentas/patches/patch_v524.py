"""V5.24 · Sala de imprensa com parede de patrocinadores (pedido do utilizador com foto de uma conferência
Portugal–Espanha; prévia aprovada depois de 5 acertos).
- Fundo da sala: parede de patrocinadores com quadrados desencontrados (emblema do teu clube, AZEMAD, Roll Line,
  Meneghini, Reno, a competição do jogo e Hoquei Manager), escurecida por igual (sem faixa preta nem risco de cor).
  AZEMAD é o logótipo verdadeiro (o mesmo da pista); Roll Line, Meneghini e Reno vão com o nome escrito até haver
  imagens.
- Mesa cinzento-escura em baixo com 4 microfones (um azul), sem logótipos na mesa.
- Título maior com sombra carregada para se ler por cima dos logótipos."""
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
// ===== V5.24 · Sala de imprensa com parede de patrocinadores =====
function pc24Wall(sess){
  const crest=pc23Crest(state.team);
  let comp='';try{comp=pc23Game(sess)?.label??'';}catch{}
  const aze=(typeof P2_LOGO!=='undefined'&&P2_LOGO.src)?P2_LOGO.src:'';
  const T={
    crest:crest?'<div class="pw-t w"><img src="'+crest+'" alt=""></div>':'<div class="pw-t hm"><b>HOQUEI</b><small>MANAGER</small></div>',
    aze:aze?'<div class="pw-t w"><img class="aze" src="'+aze+'" alt=""></div>':'<div class="pw-t w men"><b>AZEMAD</b></div>',
    roll:'<div class="pw-t w roll"><b>ROLL<i>LINE</i></b></div>',
    men:'<div class="pw-t w men"><b>MENEGHINI</b></div>',
    reno:'<div class="pw-t reno"><b>RENO</b></div>',
    comp:comp?'<div class="pw-t w comp"><b>'+esc(comp)+'</b></div>':'<div class="pw-t hm"><b>HOQUEI</b><small>MANAGER</small></div>',
    hm:'<div class="pw-t hm"><b>HOQUEI</b><small>MANAGER</small></div>'
  };
  const seq=['crest','aze','roll','men','reno','comp','hm','aze','crest','reno','roll','men','comp'];
  let rows='';
  for(let r=0;r<9;r++){
    let cells='';const off=(r*3)%seq.length;
    for(let i=0;i<15;i++)cells+=T[seq[(off+i)%seq.length]];
    rows+='<div class="pw-row'+(r%2?' odd':'')+'">'+cells+'</div>';
  }
  return '<div class="pc-scene pc24"><div class="pw-wall">'+rows+'</div><div class="pw-shade"></div>'+
    '<div class="pw-desk"><i class="pw-mic m1"></i><i class="pw-mic m2"></i><i class="pw-mic m3"></i><i class="pw-mic blue"></i></div></div>';
}
pc23Room=(prev=>function(sess){
  const h=prev(sess);
  try{return h.replace(/<div class="pc-scene"[\s\S]*?<\/span><\/div><\/div>/,()=>pc24Wall(sess));}catch(e){console.error(e);return h;}
})(pc23Room);
"""
CSS = r"""
/* ===== V5.24 · Sala de imprensa com parede de patrocinadores ===== */
.pc24 .pw-wall{position:absolute;inset:-30px -60px 0 -60px;background:#f3f5f8;display:flex;flex-direction:column;gap:22px;padding-top:18px;overflow:hidden}
.pc24 .pw-row{display:flex;gap:26px;flex:0 0 auto}.pc24 .pw-row.odd{margin-left:-103px}
.pc24 .pw-t{flex:0 0 180px;height:92px;border-radius:3px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;box-shadow:0 1px 2px rgba(0,0,0,.12);overflow:hidden}
.pc24 .pw-t.w{background:#fff}
.pc24 .pw-t img{max-height:74px;max-width:150px}
.pc24 .pw-t img.aze{max-width:140px;filter:brightness(0)}
.pc24 .pw-t b{font-weight:800;letter-spacing:.04em}
.pc24 .roll{color:#d71920}.pc24 .roll b{font-size:1.55rem;font-style:italic}.pc24 .roll i{font-weight:400;margin-left:4px}
.pc24 .men{color:#14171c}.pc24 .men b{font-size:1.15rem;letter-spacing:.18em;font-weight:700}
.pc24 .reno{background:#0d47a1;color:#fff}.pc24 .reno b{font-size:2.1rem;letter-spacing:.12em}
.pc24 .comp{color:#0b2a5b;padding:0 10px}.pc24 .comp b{font-size:1.05rem;line-height:1.15;text-transform:uppercase}
.pc24 .hm{background:#101624;color:#ffd56e}.pc24 .hm b{font-size:1.25rem;letter-spacing:.1em}
.pc24 .hm small{font-size:.62rem;letter-spacing:.3em;color:#fff;background:#b3121f;padding:1px 6px;margin-top:2px}
.pc24 .pw-shade{position:absolute;inset:0;background:rgba(8,12,20,.62)}
.pc24 .pw-desk{position:absolute;left:0;right:0;bottom:0;height:29%;background:linear-gradient(180deg,#3a4250 0%,#262d39 40%,#161b24 100%);border-top:4px solid #586274;box-shadow:0 -10px 30px rgba(0,0,0,.4)}
.pc24 .pw-mic{position:absolute;top:-120px;width:7px;height:118px;background:linear-gradient(#2c3340,#111);border-radius:3px}
.pc24 .pw-mic::before{content:'';position:absolute;left:-12px;top:-30px;width:31px;height:40px;border-radius:15px;background:radial-gradient(circle at 40% 35%,#59606d,#15181e 70%)}
.pc24 .pw-mic.m1{left:48.4%;transform:rotate(-12deg)}.pc24 .pw-mic.m2{left:52%;transform:rotate(-3deg)}.pc24 .pw-mic.m3{left:55.7%;transform:rotate(8deg)}
.pc24 .pw-mic.blue{left:61.5%;transform:rotate(16deg)}.pc24 .pw-mic.blue::before{background:radial-gradient(circle at 40% 35%,#5aa9ff,#0b4fb0 70%)}
.pc-ov .pc-head .pc-kick{font-size:1.15rem;letter-spacing:.2em}
.pc-ov .pc-head h2{font-size:3.8rem;line-height:1.05;margin:8px 0 12px;color:#fff;max-width:9.5em}
.pc-ov .pc-head .pc-kick,.pc-ov .pc-head h2,.pc-ov .pc-head .pc-match{text-shadow:0 0 3px #000,0 2px 6px #000,0 4px 18px rgba(0,0,0,.95),0 0 34px rgba(0,0,0,.9)}
.pc-ov .pc-head .pc-match{color:#fff;font-size:1.35rem;font-weight:700}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
