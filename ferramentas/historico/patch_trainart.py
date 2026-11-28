import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# Peças reutilizadas
# ---------------------------------------------------------------------------
def skate(x, y):
    # bota + chassis + 4 rodas
    return (f'<path d="M{x-3} {y-3.6} h6.2 q1.6 0 1.8 1.6 v1.2 h-8 z" fill="#14161a"/>'
            f'<rect x="{x-3.4}" y="{y-1}" width="8.6" height="1" fill="#6d737c"/>'
            + "".join(f'<circle cx="{x-2.4+i*2.25:.2f}" cy="{y+0.6}" r="1.05" fill="#d7dbe0"/>' for i in range(4)))

NET = ('<pattern id="{p}-mesh" width="3.2" height="3.2" patternUnits="userSpaceOnUse">'
       '<path d="M0 0L3.2 3.2M3.2 0L0 3.2" stroke="#fff" stroke-opacity=".42" stroke-width=".45"/></pattern>')

FLOOR = ('<linearGradient id="{p}-floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a6aa3"/>'
         '<stop offset="1" stop-color="#0f3354"/></linearGradient>'
         '<radialGradient id="{p}-light" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="#fff" stop-opacity=".18"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="{p}-ball" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#ffd3a3"/>'
         '<stop offset=".45" stop-color="#ff7a1a"/><stop offset="1" stop-color="#b44a06"/></radialGradient>')

def boards(p, y):
    ads = "".join(f'<rect x="{6+i*40}" y="{y-11}" width="32" height="7" rx="1" fill="#ffffff{a}"/>'
                  for i, a in enumerate(["14", "0d", "14", "0d", "14"]))
    return (f'<rect width="200" height="{y}" fill="#081420"/>{ads}'
            f'<rect y="{y-2}" width="200" height="2" fill="#d7e3ef" fill-opacity=".55"/>')

def ball(p, cls, extra=""):
    return f'<circle class="anim {cls}" r="2.7" fill="url(#{p}-ball)" {extra}/>'

# ---------------------------------------------------------------------------
# Finalização: vista lateral, avançado entra em velocidade e remata ao ângulo
# ---------------------------------------------------------------------------
p = "tf"
FIN = (
    f'<svg viewBox="0 0 200 90" aria-hidden="true"><defs>{FLOOR.format(p=p)}{NET.format(p=p)}</defs>'
    f'<rect width="200" height="90" fill="url(#{p}-floor)"/><rect width="200" height="90" fill="url(#{p}-light)"/>'
    + boards(p, 18) +
    # marcações: linha da área em perspetiva e marca de penálti
    '<path d="M124 90 L146 34 H200" fill="none" stroke="#e6eef7" stroke-opacity=".5" stroke-width=".9"/>'
    '<ellipse cx="146" cy="66" rx="1.6" ry=".8" fill="#e6eef7" fill-opacity=".7"/>'
    # baliza: rede (com bojo animado) + estrutura vermelha
    '<g transform="translate(170,30)"><g class="anim tf-net">'
    f'<path d="M0 2 L14 -2 L26 -4 L26 28 L14 28 L0 34 Z" fill="url(#{p}-mesh)"/>'
    '<path d="M14 -2 L14 28 M0 2 L26 -4" stroke="#fff" stroke-opacity=".25" stroke-width=".5"/></g></g>'
    '<path d="M170 64 V32 L184 28 V58" fill="none" stroke="#e33a2c" stroke-width="2.6" stroke-linejoin="round"/>'
    '<path d="M184 28 L196 26 V58 L184 58 M170 64 L184 58" fill="none" stroke="#b72a20" stroke-width="1.6"/>'
    # guarda-redes agachado (mergulha tarde)
    '<ellipse cx="176" cy="63" rx="10" ry="1.8" fill="#000" fill-opacity=".35"/>'
    '<g transform="translate(176,62)"><g class="anim tf-keeper">'
    '<rect x="-9.5" y="-11" width="7.5" height="11" rx="2.2" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<rect x="2" y="-11" width="7.5" height="11" rx="2.2" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<path d="M-8 -27 Q0 -33 8 -27 L9 -11 L-9 -11 Z" fill="#2f3742"/>'
    '<path d="M-8 -22 H8" stroke="#ffd56e" stroke-width="1.4"/>'
    '<circle cy="-31" r="4.8" fill="#dfe5ec" stroke="#3a424d" stroke-width=".7"/>'
    '<path d="M-2.6 -33 V-28.5 M0 -33.5 V-28 M2.6 -33 V-28.5 M-3.6 -30.6 H3.6" stroke="#3a424d" stroke-width=".55"/>'
    '<circle cx="-11.5" cy="-17" r="3.4" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<circle cx="11.5" cy="-17" r="3.4" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<path d="M12 -15 L14 -1 Q14.5 .5 17 .5" fill="none" stroke="#c9a76c" stroke-width="1.6" stroke-linecap="round"/>'
    '</g></g>'
    # avançado (inclinado para a frente) com patins e stique
    '<g transform="translate(36,68)"><g class="anim tf-player">'
    '<ellipse cx="2" cy="1" rx="14" ry="1.7" fill="#000" fill-opacity=".35"/>'
    + skate(-8, 0) + skate(6, 0) +
    '<path d="M-2 -16 L-7 -9 L-8 -3.6 M2 -16 L7 -9 L6.5 -3.6" fill="none" stroke="#1b2029" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M-2 -10.5 L-6.5 -9.4 M2.5 -10.5 L7 -9.4" stroke="#f4f6f9" stroke-width="1.6"/>'
    '<path d="M-5.5 -20 L5.5 -20 L6 -14.5 L-6 -14.5 Z" fill="#16191e"/>'
    '<path d="M-4.5 -20 L6 -20.5 L11.5 -32 Q7.5 -37 2 -35 L-3 -28 Z" style="fill:var(--club)"/>'
    '<path d="M-1 -25 L8 -29" stroke="#fff" stroke-opacity=".55" stroke-width="1.1"/>'
    '<circle cx="12.6" cy="-36.6" r="3.5" fill="#d8a47a"/><path d="M9.4 -37.6 Q11.5 -41.6 15.6 -38.4 Q13 -39.2 10.6 -36.4 Z" fill="#2a1d14"/>'
    '<path d="M9.5 -31.5 L14.5 -25.5 L18 -21" fill="none" stroke="#d8a47a" stroke-width="2" stroke-linecap="round"/>'
    '<path d="M6 -29 L11 -23.5 L16.5 -20" fill="none" style="stroke:var(--club)" stroke-width="2.2" stroke-linecap="round"/>'
    '<g transform="translate(17.5,-20.5)"><g class="anim tf-stick">'
    '<path d="M0 0 L6.2 19.4 Q6.8 21 9.6 21 L12.6 21" fill="none" stroke="#c9a76c" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle r="1.9" fill="#1a1c20"/><circle cx="2.2" cy="6.6" r="1.6" fill="#1a1c20"/></g></g>'
    '</g></g>'
    # bola com sombra e rasto
    '<g transform="translate(66,67)">'
    '<ellipse class="anim tf-shadow" cx="0" cy="1.6" rx="2.8" ry=".8" fill="#000" fill-opacity=".45"/>'
    + ball(p, "tf-ball tf-trail2", 'opacity="0"') + ball(p, "tf-ball tf-trail1", 'opacity="0"') + ball(p, "tf-ball") +
    '</g></svg>'
)

# ---------------------------------------------------------------------------
# Livre direto: vista de trás do marcador, guarda-redes finta e mergulha para o lado errado
# ---------------------------------------------------------------------------
p = "td"
DIR = (
    f'<svg viewBox="0 0 200 90" aria-hidden="true"><defs>{FLOOR.format(p=p)}{NET.format(p=p)}</defs>'
    f'<rect width="200" height="90" fill="url(#{p}-floor)"/><rect width="200" height="90" fill="url(#{p}-light)"/>'
    + boards(p, 20) +
    # baliza frontal
    '<g transform="translate(100,42)"><g class="anim td-net">'
    f'<path d="M-22 -12 H22 V12 H-22 Z" fill="url(#{p}-mesh)"/>'
    f'<path d="M-26 -16 L-22 -12 V12 L-26 16 Z M26 -16 L22 -12 V12 L26 16 Z" fill="url(#{p}-mesh)" opacity=".8"/></g></g>'
    '<path d="M74 58 V26 H126 V58" fill="none" stroke="#e33a2c" stroke-width="3" stroke-linejoin="round"/>'
    '<path d="M74 58 H126" stroke="#e6eef7" stroke-opacity=".6" stroke-width=".8"/>'
    # luz de golo
    '<circle class="anim td-lamp" cx="100" cy="22.5" r="2.2" fill="#ff3b30" opacity=".15"/>'
    # área e marca do livre direto
    '<path d="M22 72 Q100 62 178 72" fill="none" stroke="#e6eef7" stroke-opacity=".45" stroke-width=".9"/>'
    '<ellipse cx="100" cy="79.5" rx="2" ry=".9" fill="#e6eef7" fill-opacity=".8"/>'
    # guarda-redes frontal
    '<ellipse cx="100" cy="58.5" rx="15" ry="2" fill="#000" fill-opacity=".35"/>'
    '<g transform="translate(100,58)"><g class="anim td-keeper">'
    '<rect x="-13" y="-13" width="11" height="13" rx="3" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<rect x="2" y="-13" width="11" height="13" rx="3" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<path d="M-11 -9 H-4 M4 -9 H11 M-11 -5 H-4 M4 -5 H11" stroke="#b9c1ca" stroke-width=".6"/>'
    '<path d="M-10 -29 Q0 -35 10 -29 L10 -13 L-10 -13 Z" fill="#2f3742"/>'
    '<path d="M-10 -22 H10" stroke="#ffd56e" stroke-width="1.6"/>'
    '<circle cy="-33" r="5.2" fill="#dfe5ec" stroke="#3a424d" stroke-width=".7"/>'
    '<path d="M-2.8 -35.4 V-30.4 M0 -35.8 V-30 M2.8 -35.4 V-30.4 M-3.9 -32.8 H3.9" stroke="#3a424d" stroke-width=".55"/>'
    '<circle cx="-15" cy="-19" r="4.4" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<circle cx="15" cy="-19" r="4.4" fill="#eef1f4" stroke="#9aa3ad" stroke-width=".5"/>'
    '<path d="M15 -16 L17 -1 Q17.5 .5 21 .5" fill="none" stroke="#c9a76c" stroke-width="1.8" stroke-linecap="round"/>'
    '</g></g>'
    # bola no ponto do livre direto
    '<g transform="translate(100,78)">'
    '<ellipse class="anim td-shadow" cx="0" cy="1.8" rx="3.2" ry=".9" fill="#000" fill-opacity=".45"/>'
    + ball(p, "td-ball td-trail2", 'r="3" opacity="0"').replace('r="2.7" ', '')
    + ball(p, "td-ball td-trail1", 'r="3" opacity="0"').replace('r="2.7" ', '')
    + ball(p, "td-ball", 'r="3"').replace('r="2.7" ', '') +
    '</g>'
    # marcador visto de trás, em primeiro plano
    '<g transform="translate(78,92)"><g class="anim td-shooter">'
    '<ellipse cx="0" cy="-1" rx="16" ry="2.2" fill="#000" fill-opacity=".35"/>'
    + skate(-6, -2) + skate(7, -2) +
    '<path d="M-3 -20 L-6 -11 L-6 -5.6 M3 -20 L6 -11 L7 -5.6" fill="none" stroke="#1b2029" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M-7 -12 H-4.5 M4.5 -12 H7" stroke="#f4f6f9" stroke-width="1.8"/>'
    '<path d="M-7.5 -26 H7.5 L8 -18.5 H-8 Z" fill="#16191e"/>'
    '<path d="M-8 -26 L-9 -40 Q0 -45 9 -40 L8 -26 Z" style="fill:var(--club)"/>'
    '<text x="0" y="-30" text-anchor="middle" font-family="Archivo,system-ui,sans-serif" font-size="8" font-weight="800" fill="#fff">10</text>'
    '<circle cy="-46" r="4.6" fill="#2a1d14"/><path d="M-4.4 -44.6 Q0 -41.6 4.4 -44.6 V-43 Q0 -40.4 -4.4 -43 Z" fill="#c8946b"/>'
    '<path d="M-8.5 -38 L-12 -30 L-6 -24" fill="none" style="stroke:var(--club)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M8.5 -38 L12 -31 L9 -25" fill="none" style="stroke:var(--club)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    '<g transform="translate(9,-25)"><g class="anim td-stick">'
    '<path d="M0 0 L9 11 Q10.5 12.6 13 12 L15.5 11" fill="none" stroke="#c9a76c" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle r="2" fill="#1a1c20"/></g></g>'
    '</g></g></svg>'
)

def js_str(svg):
    return "'" + svg.replace("\\", "\\\\").replace("'", "\\'") + "'"

m = re.search(r"  finishing:'<svg viewBox=\"0 0 200 90\".*?</svg>',\n  direct:'<svg viewBox=\"0 0 200 90\".*?</svg>'\n\};", html, re.S)
if not m:
    raise SystemExit("trainingArt finishing/direct not found")
html = html[:m.start()] + "  finishing:" + js_str(FIN) + ",\n  direct:" + js_str(DIR) + "\n};" + html[m.end():]

CSS = r"""
/* ===== V3.11 · Cenas realistas de finalização e livre direto ===== */
.train-card .tf-player,.train-card .tf-stick,.train-card .tf-ball,.train-card .tf-shadow,.train-card .tf-keeper,.train-card .tf-net,
.train-card .td-keeper,.train-card .td-ball,.train-card .td-shadow,.train-card .td-net,.train-card .td-shooter,.train-card .td-stick,.train-card .td-lamp{transform-box:view-box;transform-origin:0 0}
.tf-player{animation:tf-player 3s cubic-bezier(.45,.05,.3,1) infinite}
@keyframes tf-player{0%{transform:translateX(0);opacity:0}6%{opacity:1}40%{transform:translateX(40px)}62%{transform:translateX(50px)}90%{transform:translateX(52px);opacity:1}97%,100%{transform:translateX(52px);opacity:0}}
.tf-stick{animation:tf-stick 3s ease-in-out infinite}
@keyframes tf-stick{0%,30%{transform:rotate(0)}40%{transform:rotate(-62deg)}45%{transform:rotate(24deg)}55%{transform:rotate(14deg)}80%,100%{transform:rotate(0)}}
.tf-ball{animation:tf-ball 3s linear infinite}
.tf-trail1{animation:tf-ball 3s linear -.04s infinite,tf-trail 3s linear infinite}.tf-trail2{animation:tf-ball 3s linear -.08s infinite,tf-trail2 3s linear infinite}
@keyframes tf-trail{0%,45%{opacity:0}47%,57%{opacity:.4}59%,100%{opacity:0}}@keyframes tf-trail2{0%,45%{opacity:0}48%,57%{opacity:.2}59%,100%{opacity:0}}
@keyframes tf-ball{0%{transform:translate(0,0);opacity:0}6%{opacity:1}40%{transform:translate(40px,0);animation-timing-function:cubic-bezier(.2,.7,.3,1)}
  45%{transform:translate(46px,-1px)}58%{transform:translate(118px,-33px)}64%{transform:translate(121px,-28px)}80%{transform:translate(120px,-6px)}90%{opacity:1}96%,100%{transform:translate(120px,-6px);opacity:0}}
.tf-shadow{animation:tf-shadow 3s linear infinite}
@keyframes tf-shadow{0%{transform:translate(0,0);opacity:0}6%{opacity:1}40%{transform:translate(40px,0)}45%{transform:translate(46px,0)}58%{transform:translate(112px,-4px) scale(.5);opacity:.35}80%{transform:translate(120px,-5px)}96%,100%{opacity:0}}
.tf-keeper{animation:tf-keeper 3s ease-in-out infinite}
@keyframes tf-keeper{0%,20%{transform:translateY(0)}30%{transform:translateY(-1px)}40%{transform:translateY(0)}52%{transform:rotate(0)}62%{transform:translate(-4px,1px) rotate(-38deg)}84%{transform:translate(-4px,1px) rotate(-38deg)}96%,100%{transform:none}}
.tf-net{animation:tf-net 3s ease-out infinite}
@keyframes tf-net{0%,57%{transform:none}63%{transform:scaleX(1.16)}72%{transform:scaleX(.97)}80%,100%{transform:none}}

.td-keeper{animation:td-keeper 3.4s ease-in-out infinite}
@keyframes td-keeper{0%{transform:translateX(0)}12%{transform:translateX(-5px)}24%{transform:translateX(4px)}36%{transform:translateX(-3px)}48%{transform:translateX(2px)}
  56%{transform:translateX(0)}66%{transform:translate(-9px,-2px) rotate(-42deg)}86%{transform:translate(-11px,1px) rotate(-62deg)}96%,100%{transform:none}}
.td-shooter{animation:td-shooter 3.4s cubic-bezier(.45,.05,.3,1) infinite}
@keyframes td-shooter{0%,30%{transform:translate(-6px,2px)}50%{transform:translate(6px,-3px) scale(.97)}58%{transform:translate(9px,-4px) scale(.96)}88%{transform:translate(9px,-4px) scale(.96);opacity:1}96%{opacity:0}100%{transform:translate(-6px,2px);opacity:0}}
.td-stick{animation:td-stick 3.4s ease-in-out infinite}
@keyframes td-stick{0%,42%{transform:rotate(0)}52%{transform:rotate(58deg)}57%{transform:rotate(-30deg)}66%{transform:rotate(-18deg)}88%,100%{transform:rotate(0)}}
.td-ball{animation:td-ball 3.4s linear infinite}
.td-trail1{animation:td-ball 3.4s linear -.04s infinite,td-trail 3.4s linear infinite}.td-trail2{animation:td-ball 3.4s linear -.08s infinite,td-trail2 3.4s linear infinite}
@keyframes td-trail{0%,56%{opacity:0}58%,65%{opacity:.4}67%,100%{opacity:0}}@keyframes td-trail2{0%,56%{opacity:0}59%,65%{opacity:.2}67%,100%{opacity:0}}
@keyframes td-ball{0%{transform:translate(0,0);opacity:0}5%{opacity:1}56%{transform:translate(0,0) scale(1)}
  66%{transform:translate(19px,-24px) scale(.62)}72%{transform:translate(20px,-22px) scale(.6)}88%{transform:translate(19px,-20px) scale(.6);opacity:1}95%,100%{transform:translate(19px,-20px) scale(.6);opacity:0}}
.td-shadow{animation:td-shadow 3.4s linear infinite}
@keyframes td-shadow{0%{opacity:0}5%,56%{transform:none;opacity:1}66%{transform:translate(19px,-21px) scale(.55);opacity:.4}95%,100%{opacity:0}}
.td-net{animation:td-net 3.4s ease-out infinite}
@keyframes td-net{0%,65%{transform:scale(1)}70%{transform:scale(1.08)}78%,100%{transform:scale(1)}}
.td-lamp{animation:td-lamp 3.4s steps(1) infinite}
@keyframes td-lamp{0%,67%{opacity:.15}68%,72%{opacity:1}73%,75%{opacity:.3}76%,88%{opacity:1}89%,100%{opacity:.15}}
"""
old = "</style>\n</head>"
if html.count(old) != 1:
    raise SystemExit("style anchor")
html = html.replace(old, CSS + old)
html = html.replace("Versão 3.10", "Versão 3.11")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
