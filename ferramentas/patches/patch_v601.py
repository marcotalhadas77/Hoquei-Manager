"""V6.01 · Histórico real da Alemanha, da Taça da Suíça e da Argentina (prévia aprovada `versoes/previa_historico.html`; parte 4)
- O separador «Histórico» da 1. Bundesliga (campeões alemães desde 1910), DRIV-Pokal (desde 1986), Taça da Suíça (desde 1958,
  com a sede da final) e Superliga Argentina (liga nacional argentina desde 1994) passa a ter as edições reais de antes do jogo,
  na mesma tabela das épocas da carreira (como a V5.99).
- A tabela «Serie A1» da Wikipédia argentina é a liga nacional (tem clubes de Mendoza e Buenos Aires) e o jogo já punha os
  títulos de 2024 e 2025 na Superliga Argentina: os campeões vão para a Superliga, não para a liga provincial de San Juan.
  A pequena tabela antiga «Antes do jogo · Títulos reais recentes» da Superliga e a «Antes do jogo · Federação suíça» da Taça
  da Suíça (só 2025 e 2026) saem: ficam dentro da lista completa.
- Dados: `base/historico/alemanha_suica_argentina.json` pela `ferramentas/historico_dados.py`. Ligados: SK Germania Herringen =
  Germania Herringen, IG Remscheid = IGR Remscheid, TuS Düsseldorf-Nord = Dusseldorf-Nord, RHC Dornbirn (A) = RHC Dornbirn,
  Centro Valenciano = Valenciano, Concepción Patín Club = CPC, Olímpia Patín Club Trinidad = Olimpia, Petroleros-YPF = Petroleros…
  Só texto: RSV Weil, clubes alemães antigos (RSC Berlin, SpVgg Herten, TSG Darmstadt…), RS Zürich, Lausanne HC, RS Basel, Vevey HC.
- `h99Section` aceita outro nome para a coluna do ano (`D.yh`, «Torneio» na Superliga)."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")
DATA = json.loads((ROOT / 'base' / 'historico' / 'alemanha_suica_argentina.json').read_text(encoding='utf-8'))


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.01 · Histórico real da Alemanha, da Taça da Suíça e da Argentina =====
Object.assign(H99_DATA,""" + json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + r""");
compHistoryView=(prev=>function(label,kind){
  let out=prev(label,kind);
  try{
    if(label==='Taça da Suíça')out=out.replace(/<section class="fx-month"><header><span>Antes do jogo<\/span><small>Federação suíça<\/small><\/header>[\s\S]*?<\/section>/,'');
    if(label==='Superliga Argentina')out=out.replace(/<section class="fx-month"><header><span>Antes do jogo<\/span><small>Títulos reais recentes<\/small><\/header>[\s\S]*?<\/section>/,'');
  }catch(e){console.error(e);}
  return out;
})(compHistoryView);
"""
once("const head='<th>Época</th>'+(lg?", "const head='<th>'+esc(D.yh||'Época')+'</th>'+(lg?", 'h99yh')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.01 aplicado: histórico real da Alemanha, da Taça da Suíça e da Argentina")
