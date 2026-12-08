"""V6.02 · Histórico real das divisões abaixo (prévia aprovada `versoes/previa_historico.html`; parte 5, a última)
- Portugal: cada página das zonas da 2.ª e da 3.ª Divisão já mostra o Histórico do «Apuramento de Campeão» (V5.88); essa
  tabela passa a ter os campeões nacionais reais de antes do jogo — 2.ª Divisão desde 1954 (vencedor e finalista da final
  entre zonas; 1999/00 título partilhado Riba d'Ave e SC Tomar) e 3.ª Divisão desde 1981/82 (1.º, 2.º e 3.º).
- Espanha: OK Liga Plata (desde 1969/70, 1.º/2.º/3.º; a mesma lista nas páginas Norte e Sul) e OK Liga Bronce (desde
  2018/19; 1.º e 2.º do grupo norte na página Norte, do grupo sul na Sul).
- Itália: Serie A2 (2.º escalão desde 1934, antes chamado Serie B; com dois gironi, os dois vencedores) nas páginas dos dois
  gironi e Serie B (3.º escalão desde 2000/01) nas páginas dos seis gironi.
- Dados `base/historico/divisoes_abaixo.json` pela `ferramentas/historico_dados.py` (nomes ligados à mão; clubes que não
  existem no jogo ficam só com o nome).
- `h99Section` põe o nome da prova no título «… antes do jogo · X», para a tabela juntar-se ao «Histórico · X» certo quando
  a página tem duas (zona + Apuramento de Campeão)."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")
DATA = json.loads((ROOT / 'base' / 'historico' / 'divisoes_abaixo.json').read_text(encoding='utf-8'))


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.02 · Histórico real das divisões abaixo =====
const H602=""" + json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + r""";
H99_DATA[IT59_LBL.p2c]=H602['2.ª Divisão'];
H99_DATA[IT59_LBL.p3c]=H602['3.ª Divisão'];
leagues.forEach(l=>{
  if(/^OK Liga Plata · /.test(l))H99_DATA[l]=H602['OK Liga Plata'];
  else if(H602[l])H99_DATA[l]=H602[l];
  else if(/^Serie A2 · Girone /.test(l))H99_DATA[l]=H602['Serie A2'];
  else if(/^Serie B · Girone /.test(l))H99_DATA[l]=H602['Serie B'];
});
compHistoryView=(prev=>function(label,kind){
  let out=prev(label,kind);
  try{
    const g=leagues.indexOf(label);
    if(kind==='league'&&g>=0&&(second.includes(g)||third.includes(g)))out+=h99Section(IT59_LBL[second.includes(g)?'p2c':'p3c'],'league');
  }catch(e){console.error(e);}
  return out;
})(compHistoryView);
"""
once("<section class=\"fx-month\"><header><span>'+(lg?'Campeões':'Vencedores')+' antes do jogo</span>",
     "<section class=\"fx-month\"><header><span>'+(lg?'Campeões':'Vencedores')+' antes do jogo · '+esc(label)+'</span>", 'h99title')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.02 aplicado: histórico real das divisões abaixo (2.ª/3.ª de Portugal, Plata, Bronce, Serie A2, Serie B)")
