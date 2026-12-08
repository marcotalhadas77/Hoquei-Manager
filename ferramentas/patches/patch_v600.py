"""V6.00 · Histórico real de Itália e França (prévia aprovada `versoes/previa_historico.html`; parte 3)
- O separador «Histórico» da Serie A1 (campeões desde 1922), Coppa Italia (desde 1966), Supercoppa Italiana (desde 2005),
  Nationale 1 Élite (campeões desde 1911; 2.º e 3.º desde 1989/90), Coupe de France (desde 2001/02) e Supercoupe de France
  (desde 2018) passa a ter as edições reais de antes do jogo, na mesma tabela das épocas da carreira (como a V5.99).
- Dados: `base/historico/italia_franca.json`, feito por `python -I ferramentas/historico_dados.py` (texto da Wikipédia em
  `base/historico/wiki/`; Itália pelo nome das predefinições «Hockey su pista X», tabela `NOMES_IT`). Ligados: HC Quévert =
  Dinan Quévert HC, LV La Roche-sur-Yon = La Vendéenne, SA Gazinet = SA Gazinet-Cestas, Biarritz OL = Biarritz Olympique,
  Monza = HRC Monza (como na V5.98). Só texto: Hockey Novara (não é a Azzurra Novara), Triestina, Roller Monza, HC Lodi
  (não é o Amatori Lodi), clubes franceses antigos (Stade Bordeaux UC, HC Fresnoy, ASPTT Bordeaux…).
- Anos com dois campeões: 1942 em França (Biarritz OL «e» FC Lyon) e 1952–1954 (títulos disputados, «X ou Y»; `r.j`)."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")
DATA = json.loads((ROOT / 'base' / 'historico' / 'italia_franca.json').read_text(encoding='utf-8'))


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.00 · Histórico real de Itália e França =====
Object.assign(H99_DATA,""" + json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + r""");
"""
once("function h99Cell(a){return '<td>'+(a&&a.length?a.map(h99Name).join(' <span class=\"muted\">e</span> ')",
     "function h99Cell(a,j){return '<td>'+(a&&a.length?a.map(h99Name).join(' <span class=\"muted\">'+esc(j||'e')+'</span> ')", 'h99cell')
once("cols.map(k=>h99Cell(r[k])).join('')", "cols.map(k=>h99Cell(r[k],r.j?.[k])).join('')", 'h99cols')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.00 aplicado: histórico real de Itália e França (6 provas)")
