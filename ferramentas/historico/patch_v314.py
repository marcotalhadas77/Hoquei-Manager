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

# Ficha do clube: posição do separador «Ranking Clubes» (clubRanking), não a tabela fixa de 2025
once("const arena=clubArenas.get(id),city=travelLocations.get(id)?.city,rank=worldRanking[c.name];",
     "const arena=clubArenas.get(id),city=travelLocations.get(id)?.city,rankRows=clubRanking(),rankPos=rankRows.findIndex(r=>r.id===id)+1,rankScore=rankRows[rankPos-1]?.score;",
     "rank-data")
once("'<div><dt>Ranking mundial de clubes</dt><dd>'+(rank?rank[0]+'.º':'—')+'</dd></div>'",
     "'<div><dt>Ranking Clubes</dt><dd>'+(rankPos?rankPos+'.º · '+String(rankScore).replace('.',',')+' pts':'—')+'</dd></div>'",
     "rank-view")

# Treino: o adjunto não diz «já escolheste» quando o treino validado é outro
once("'<small>Já escolheste o treino sugerido.</small>'",
     "(adviceKey===draft?'<small>Já escolheste o treino sugerido.</small>':'<small>O treino desta semana já está validado. Podes seguir a sugestão na próxima semana.</small>')",
     "advice")

html = html.replace("Versão 3.13", "Versão 3.14")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
