"""V4.20 · Caixa de correio: mensagens lidas e por ler bem distintas (como no Portal antigo):
- por ler: fundo dourado, barra dourada à esquerda, título em negrito e «Por ler»;
- lidas: mais apagadas, título normal e «✓ Lida»;
- as que esperam resposta («Deve responder») e as tarefas ficam sempre bem visíveis."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

CSS = r"""
/* ===== V4.20 · Lidas / por ler ===== */
.ib-item.unread{background:linear-gradient(90deg,#ffd56e26,#ffd56e08);border-left-color:#ffd56e}
.ib-item.unread .ib-txt b{color:#fff;font-weight:800}
.ib-item:not(.unread):not(.ib-task) .ib-txt b{color:#c3c9d6;font-weight:500}
.ib-item.ib-read-done:not(.sel){opacity:.55}
.ib-item.ib-read-done:not(.sel):hover{opacity:.9}
.ib-item.ib-read-done .ib-txt small::after{content:' · ✓ Lida';color:#8a93a6;font-weight:600}
.ib-item.sel .ib-txt b{color:#fff}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
JS = r"""
// ===== V4.20 · Marca as mensagens já lidas (sem tarefas nem respostas pendentes) =====
dailyFeed=(prev=>function(){
  return prev().replace(/<button type="button" class="ib-item ([^"]*)"([^>]*)>([\s\S]*?)<\/button>/g,(m,cls,attrs,inner)=>{
    if(/\b(unread|ib-task)\b/.test(cls)||inner.includes('<em'))return m;
    return '<button type="button" class="ib-item '+cls+' ib-read-done"'+attrs+'>'+inner+'</button>';
  });
})(dailyFeed);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
