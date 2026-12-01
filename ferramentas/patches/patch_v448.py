"""V4.48 · Clube › Pavilhão principal › Instalações: só duas linhas com estrelas
- «Condições das Camadas Jovens» (o antigo «Instalações de treino e formação»: potencial dos jovens da formação);
- «Condições de Treino» (as instalações de treino do patch v441, 1–5 estrelas).
Saem «Jovens que saem da formação», «Obras pedidas à direção» e «Como melhorar».
No Treino › Equipa técnica a caixa passa a chamar-se «Condições de treino»."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

def block(start, end, label, keep=""):
    global html
    n = html.count(start)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    i = html.index(start); j = html.index(end, i) + len(end)
    html = html[:i] + keep + html[j:]

block("  const v=youthFacility(id),w=facilityWord(v),me=owningClub(id)===owningClub(state.team);",
      "  if(me)rows.push(['Como melhorar','Pede à direção para apostar na formação (Visão do clube › Direção)']);\n", "rows",
      "  const v=youthFacility(id),ys=Math.max(.5,Math.min(5,Math.round(v/10)/2));\n"
      "  const rows=[['Condições das Camadas Jovens',starRow(ys)],['Condições de Treino',starRow(facilOf(id))]];\n")
once("'<section class=\"fx-month\"><header><span>Instalações de treino</span><small>'+starRow(f)+'</small></header>'+",
     "'<section class=\"fx-month\"><header><span>Condições de treino</span><small>'+starRow(f)+'</small></header>'+", "treino-title")
once("'<p class=\"tr-how\">Melhores instalações fazem render mais o treino e deixam os jogadores mais satisfeitos.'",
     "'<p class=\"tr-how\">Melhores condições de treino fazem render mais o treino e deixam os jogadores mais satisfeitos.'", "treino-how")
once("<span class=\"g\">Instalações ao nível máximo.</span>", "<span class=\"g\">Condições de treino ao nível máximo.</span>", "treino-max")
once("As instalações passam a '+(f+1)+' estrelas.", "As condições de treino passam a '+(f+1)+' estrelas.", "news")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
