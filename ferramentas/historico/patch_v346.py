import pathlib, sys
SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1: raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)
once("    foldPanel('squad-tactics','Tática e instruções',tacticalControls(state.tactic)+individualPanel())+\n    foldPanel('squad-roles','Capitão e especialistas',teamRolesPanel())+squadConfidence()",
     "    squadConfidence()", "plantel")
once("'Objetivos da direção','Imprensa e adeptos'];", "'Objetivos da direção','Imprensa e adeptos','Tática'];", "tabs")
once("clubPage,boardPage,pressPage][tabs.indexOf(tab)]", "clubPage,boardPage,pressPage,tacticsPage][tabs.indexOf(tab)]", "views")
once("['Equipa',['Gabinete','Plantel','Calendário','Treino']]", "['Equipa',['Gabinete','Plantel','Calendário','Tática','Treino']]", "nav")
JS = r"""
// ===== V3.46 · Aba Tática =====
function tacticsPage(){
  return '<section class="panel open-panel tactics-page"><h2>Tática e instruções</h2>'+tacticalControls(state.tactic)+individualPanel()+'</section>'+
    '<section class="panel open-panel"><h2>Capitão e especialistas</h2>'+teamRolesPanel()+'</section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
html = html.replace("Versão 3.45", "Versão 3.46")
OUT.write_text(html, encoding="utf-8"); print("ok", len(html))
