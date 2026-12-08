"""V5.99 · Histórico real de Portugal e Espanha (prévia aprovada `versoes/previa_historico.html`; parte 2)
- O separador «Histórico» do Campeonato Placard, OK Liga, Taça de Portugal, Supertaça António Livramento, Elite Cup,
  Copa del Rey e Supertaça de Espanha passa a ter todas as edições reais de antes do jogo, na mesma tabela das épocas
  jogadas na carreira (o `h95Merge` junta-as): ligas com 1.º, 2.º e 3.º (no Placard os dois vencidos das meias-finais),
  taças com vencedor, finalista e sede.
- Dados: `base/historico/portugal_espanha.json`, feito por `python -I ferramentas/historico_dados.py` a partir do texto
  da Wikipédia guardado em `base/historico/wiki/`. Nomes ligados à mão (`NOMES` na ferramenta): o nome real passa ao
  nome do clube no jogo, com emblema e clique para a Ficha do clube; clubes que não existem no jogo (Campo de Ourique,
  CUF, Clube Futebol Benfica, Sentmenat, Cibeles…) e os de Angola e Moçambique de antes de 1975 ficam só com o nome
  (`data-nolink`, também respeitado pelo `h98Link`).
- As edições que a carreira já joga (Supertaça de Espanha e Elite Cup de 2026) não entram."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")
DATA = json.loads((ROOT / 'base' / 'historico' / 'portugal_espanha.json').read_text(encoding='utf-8'))


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V5.99 · Histórico real de Portugal e Espanha =====
const H99_DATA=""" + json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + r""";
function h99Name(n){
  if(n.startsWith('~'))return '<span data-nolink>'+esc(n.slice(1))+'</span>';
  const id=h98Id(n);
  return id==null?'<span data-nolink>'+esc(n)+'</span>':crestBadge(id,22)+' <button type="button" class="plink" data-act="club" data-id="'+id+'">'+esc(club(id))+'</button>';
}
function h99Cell(a){return '<td>'+(a&&a.length?a.map(h99Name).join(' <span class="muted">e</span> '):'<span class="muted">—</span>')+'</td>';}
function h99Section(label,kind){
  const D=H99_DATA[label];if(!D)return '';
  const lg=kind==='league',sede=!lg&&D.rows.some(r=>r.s);
  const cols=lg?['a','b','c']:['a','b'];
  const head='<th>Época</th>'+(lg?'<th>🥇 1.º</th><th>🥈 2.º</th><th>🥉 3.º</th>':'<th>🏆 Vencedor</th><th>Finalista vencido</th>'+(sede?'<th>Sede</th>':''));
  const n=1+cols.length+(sede?1:0);
  const body=D.rows.map(r=>r.nota?'<tr><td>'+esc(r.y)+'</td><td colspan="'+(n-1)+'" class="muted">'+esc(r.nota)+'</td></tr>':
    '<tr><td>'+esc(r.y)+'</td>'+cols.map(k=>h99Cell(r[k])).join('')+(sede?'<td>'+(r.s?'<span data-nolink>'+esc(r.s)+'</span>':'<span class="muted">—</span>')+'</td>':'')+'</tr>').join('');
  return '<section class="fx-month"><header><span>'+(lg?'Campeões':'Vencedores')+' antes do jogo</span><small>'+esc(D.src)+'</small></header>'+
    '<div class="scroll"><table class="fx-table ch-table"><thead><tr>'+head+'</tr></thead><tbody>'+body+'</tbody></table></div></section>';
}
compHistoryView=(prev=>function(label,kind){
  let out=prev(label,kind);
  try{out+=h99Section(label,kind);}catch(e){console.error(e);}
  return out;
})(compHistoryView);
"""
once("if(td.querySelector('.plink,button,a,[data-act]'))continue;", "if(td.querySelector('.plink,button,a,[data-act],[data-nolink]'))continue;", 'h98-nolink')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.99 aplicado: histórico real de Portugal e Espanha (7 provas)")
