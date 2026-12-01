"""V4.36 · O estado de transferência (Intransferível, Na lista…) deixa de aparecer por baixo do nome no perfil:
já está no separador Transferência. Fica só o aviso de pré-contrato («Acordo com …»)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("  if(p&&p.team===state.team&&p.tStatus)html=html.replace('</h2>',' <span class=\"tr-tag\">'+esc(TR_STATUS[p.tStatus])+'</span></h2>');\n", "", "own-tag")
once("  if(l)html=html.replace('</h2>',' <span class=\"tr-tag\">'+(l.kind==='lista'?'Na lista do clube':'Para empréstimo')+' · '+esc(l.why)+'</span></h2>');", "", "ai-tag")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
