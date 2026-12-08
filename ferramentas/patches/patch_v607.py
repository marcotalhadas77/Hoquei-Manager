"""V6.07 · Página da seleção arrumada (prévia aprovada `versoes/previa_selecao_pagina.html`; o utilizador: «só a
camisola principal, como nos clubes, porque depois vou mandar»).
- Visão geral: saem «Próxima prova» e «Últimos jogos» (estão em «Jogos e resultados») e o Palmarés (vai para o
  Histórico). À esquerda o Equipamento: camisola principal como nos clubes (`kitCard`): imagem de
  `base/camisolas/selecoes/<País>.webp|png` se existir (`NT607_IMG`, convertida aqui como no patch v364), senão
  desenhada com as cores habituais da seleção (`NT607_COL`, camisola/pormenores/riscas) e a bandeira no peito;
  por baixo federação (`NT607_FED`, só as conhecidas), provas que joga (`NT92_EL`), melhor resultado no Mundial e
  último título (`nt606Data`). À direita a Lista do selecionador a toda a largura que sobra.
- Histórico: numa só página — Palmarés em cima (`nt606Html`, várias colunas) e «Provas na carreira» por baixo.
  Correção: a tabela das provas mostrava sempre 0 jogos (comparava provas de duas listas diferentes; agora pelo nome)."""
import base64
import io
import json
import pathlib
import sys
from PIL import Image

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


imgs = {}
folder = ROOT / "base" / "camisolas" / "selecoes"
for f in sorted(folder.glob("*.*")) if folder.exists() else []:
    if f.suffix.lower() not in (".png", ".webp", ".jpg", ".jpeg"):
        continue
    im = Image.open(f).convert("RGBA")
    im.thumbnail((420, 420), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=86)
    imgs[f.stem] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

JS = r"""
// ===== V6.07 · Página da seleção: equipamento + lista; palmarés no Histórico =====
const NT607_IMG=""" + json.dumps(imgs, ensure_ascii=False) + r""";
// cores habituais das seleções: [camisola, pormenores, riscas]
const NT607_COL={'Portugal':['#c8102e','#046a38'],'Espanha':['#c60b1e','#ffc400'],'Itália':['#1f57a8','#ffffff'],'França':['#14275e','#ed2939'],
  'Inglaterra':['#f4f4f4','#ce1124'],'Argentina':['#ffffff','#1b2a5a','#74acdf'],'Colômbia':['#fcd116','#003893'],'Brasil':['#ffdf00','#009c3b'],
  'Suíça':['#d52b1e','#ffffff'],'Angola':['#cc092f','#111111'],'Alemanha':['#f4f4f4','#111111'],'Chile':['#d52b1e','#0039a6'],'México':['#006847','#ce1126'],
  'Japão':['#1b3f8f','#ffffff'],'Estados Unidos':['#f4f4f4','#1b2a5a'],'Áustria':['#ed2939','#ffffff'],'Países Baixos':['#f36c21','#21468b'],
  'Ucrânia':['#ffd500','#005bbb'],'Moçambique':['#d21034','#007168'],'Andorra':['#10069f','#fedf00'],'Bélgica':['#c8102e','#111111'],
  'Uruguai':['#5cbfeb','#111111'],'Venezuela':['#7b1e28','#ffcc00'],'Austrália':['#ffcd00','#00843d'],'Nova Zelândia':['#111111','#ffffff'],
  'Egito':['#ce1126','#111111'],'África do Sul':['#007749','#ffb81c']};
const NT607_FED={'Portugal':'Federação de Patinagem de Portugal','Espanha':'Real Federación Española de Patinaje','Itália':'Federazione Italiana Sport Rotellistici',
  'França':'Fédération Française de Roller et Skateboard','Alemanha':'Deutscher Rollsport und Inline-Verband','Argentina':'Confederación Argentina de Patín',
  'Angola':'Federação Angolana de Patinagem','Inglaterra':'England Roller Hockey','Colômbia':'Federación Colombiana de Patinaje',
  'Estados Unidos':'USA Roller Sports','Brasil':'Confederação Brasileira de Hóquei e Patinação'};
function nt607Kit(c){
  const img=NT607_IMG[c],ep=state.year+'/'+String(state.year+1).slice(-2);
  if(img)return '<figure class="ck-kit"><img src="'+img+'" alt="Camisola principal da seleção '+esc(nt91De(c))+'"><figcaption>Camisola principal · '+ep+'</figcaption></figure>';
  const [s,d,st]=NT607_COL[c]??['#2a4a6a','#ffd56e'];
  const body='M70 22 L52 30 L18 58 L36 92 L54 82 L54 182 L146 182 L146 82 L164 92 L182 58 L148 30 L130 22 Q100 48 70 22Z';
  let stripes='';if(st)for(let x=66;x<140;x+=22)stripes+='<rect x="'+x+'" y="20" width="11" height="162" fill="'+st+'" clip-path="url(#nt607cp)"/>';
  return '<figure class="ck-kit ck-kit-svg nt607-kit"><svg viewBox="0 0 200 200" aria-hidden="true"><defs><clipPath id="nt607cp"><path d="'+body+'"/></clipPath></defs>'+
    '<path d="'+body+'" fill="'+s+'" stroke="#0006" stroke-width="2"/>'+stripes+
    '<path d="M18 58 L36 92 L41 89 L24 55Z" fill="'+d+'"/><path d="M182 58 L164 92 L159 89 L176 55Z" fill="'+d+'"/>'+
    '<path d="M70 22 Q100 48 130 22 L124 20 Q100 40 76 20Z" fill="'+d+'"/><rect x="54" y="168" width="92" height="6" fill="'+d+'" opacity=".8"/></svg>'+
    '<div class="ck-kit-crest nt607-flag">'+flagIcon(c)+'</div><figcaption>Camisola principal · cores da seleção</figcaption></figure>';
}
function nt607Facts(c){
  const L=[];
  if(NT607_FED[c])L.push(['Federação',esc(NT607_FED[c])]);
  try{const ks=NT92_K.filter(k=>NT92_EL[k](c)).map(k=>NT92_C[k].s);if(ks.length)L.push(['Provas que joga',ks.map(esc).join(' · ')]);}catch{}
  const D=nt606Data(c),wm=D.find(m=>m.label===NT92_C.wm.n);
  L.push(['Melhor resultado no Mundial',!wm?'—':wm.w.length?'Campeão ('+wm.w.length+(wm.w.length===1?' vez)':' vezes)'):wm.v.length?'Finalista ('+wm.v.length+(wm.v.length===1?' vez)':' vezes)'):'3.º lugar ('+wm.t.length+(wm.t.length===1?' vez)':' vezes)')]);
  let last=null;for(const m of D)for(const y of m.w)if(!last||pl605Key(y)>pl605Key(last[1]))last=[m.label,y];
  L.push(['Último título',last?esc(last[0])+' '+esc(last[1]):'—']);
  return '<div class="nt607-facts">'+L.map(([a,b])=>'<div><span>'+a+'</span><b>'+b+'</b></div>').join('')+'</div>';
}
"""
once("""    body='<div class="nt91-cols"><div>'+
      '<section class="fx-month"><header><span>Próxima prova</span></header>'+next+'</section>'+
      '<section class="fx-month"><header><span>Últimos jogos</span></header>'+nt91GamesTable(games.slice(-5).reverse(),c,true)+'</section>'+
      '<section class="fx-month"><header><span>Palmarés</span><small>Títulos reais de antes do jogo e da carreira</small></header>'+nt606Html(c)+'</section>'+
      '</div><div><section class="fx-month">""",
     """    body='<div class="nt91-cols nt607"><div>'+
      '<section class="fx-month"><header><span>Equipamento</span><small>época '+state.year+'/'+String(state.year+1).slice(-2)+'</small></header>'+nt607Kit(c)+nt607Facts(c)+'</section>'+
      '</div><div><section class="fx-month">""", 'geral')
once("""body='<section class="fx-month"><header><span>Histórico</span></header>'+(Ts.length?""",
     """body='<section class="fx-month"><header><span>Palmarés</span><small>Títulos reais de antes do jogo e da carreira</small></header>'+nt606Html(c)+'</section>'+
      '<section class="fx-month"><header><span>Provas na carreira</span><small>'+Ts.length+(Ts.length===1?' prova':' provas')+'</small></header>'+(Ts.length?""", 'hist')
once(".nt606.pl-grid{grid-template-columns:1fr}\n",
     ".nt91-cols.nt607{grid-template-columns:minmax(340px,420px) 1fr}\n"
     ".nt607-kit .nt607-flag{top:30%;left:58%}.nt607-flag svg{width:40px;height:auto;border-radius:3px;box-shadow:0 1px 4px #0008}\n"
     ".nt607-facts{padding:4px 16px 14px}.nt607-facts div{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-bottom:1px solid #ffffff0d}"
     ".nt607-facts div span{color:var(--muted)}.nt607-facts div b{text-align:right}\n", 'css')
# Provas na carreira: os jogos eram procurados noutra lista de provas (objetos diferentes) e davam sempre 0 jogos
once("const G=games.filter(G=>G.T===T)", "const G=games.filter(G=>G.T.lab===T.lab)", 'jogos-prova')
once("\n// ===== V3.1 · Menu lateral", JS +"\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print(f"V6.07 aplicado: página da seleção com equipamento ({len(imgs)} camisolas em imagem) e palmarés no Histórico")
