import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# Secções dobráveis passam a painéis sempre abertos, como «Imprensa e adeptos».
once("""  return '<details class="panel compact-panel" data-fold="'+key+'" '+((openSections.get(key)??initialOpen)?'open':'')+
    '><summary>'+title+(summary?' <small>· '+esc(summary)+'</small>':'')+'</summary><div class="compact-body">'+body+'</div></details>';""",
     """  return '<section class="panel open-panel" data-fold="'+key+'"><h2>'+title+(summary?' <small>· '+esc(summary)+'</small>':'')+'</h2>'+body+'</section>';""",
     "foldPanel")
once("""    '<details class="panel"><summary>Histórico da carreira</summary>'+(history||'<p>As épocas concluídas aparecem aqui.</p>')+'</details>';""",
     """    '<section class="panel open-panel"><h2>Histórico da carreira</h2>'+(history||'<p>As épocas concluídas aparecem aqui.</p>')+'</section>';""",
     "history")
once("""  return '<details class="panel"><summary>Confiança e papel no plantel</summary><div class="scroll"><table><thead>'+""",
     """  return '<section class="panel open-panel"><h2>Confiança e papel no plantel</h2><div class="scroll"><table><thead>'+""",
     "confidence-open")
once("""    }).join('')+'</tbody></table></div></details>';""",
     """    }).join('')+'</tbody></table></div></section>';""",
     "confidence-close")

CSS = """
/* ===== V3.6 · Secções sempre abertas ===== */
.open-panel>h2{font-size:1.5rem;margin:0 0 .9rem}
.open-panel>h2 small{font-size:.8rem;font-weight:500;letter-spacing:0}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
