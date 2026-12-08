"""V6.03 · Jogos do Mundial de Clubes (e de outras provas do motor IT59) antes da fase de abertura
- Erro visto no teste da V6.02: com o FC Porto, o jogo FC Porto–UVT do Mundial de Clubes (30/09) repetia-se 7 vezes e,
  ao mesmo tempo, a Elite Cup, a Supertaça António Livramento e a Supertaça de Espanha ficavam todas jogadas nesse dia
  (os jogos do teu clube na Elite Cup simulados, sem ti).
- Causa: antes da fase de abertura (`state.openingDay` ainda com o 1.º dia, ex.: −4) o `finishRound` trata o fim do dia
  como um dia de abertura (`finishOpeningDay`: joga a ronda seguinte das taças de abertura e apaga os jogos do dia) a não
  ser que `ld52LeagueOnly()` diga que o jogo foi do campeonato ou de uma taça com data (V5.53). Os jogos das provas do
  motor IT59 (Mundial de Clubes, zonas da Superliga Argentina, Campeonato do Leste do Japão…) não entravam nessa conta:
  o jogo perdia-se, voltava a ser oferecido e cada repetição gastava um dia da fase de abertura.
- Correção: `ld52LeagueOnly` também é verdadeiro quando o jogo do dia é de uma prova IT59 (`IT59_K[label]`), sem
  `openingDay`. Carreiras em que isto já aconteceu ficam com as taças de abertura jogadas mais cedo (não dá para desfazer)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.03 · jogos IT59 antes da fase de abertura não contam como dia de abertura =====
ld52LeagueOnly=(prev=>function(){
  if(prev())return true;
  return (state.playedMatches??[]).some(m=>m.openingDay===undefined&&!m.friendly&&IT59_K[m.label]!=null);
})(ld52LeagueOnly);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.03 aplicado: jogos do Mundial de Clubes e de outras provas IT59 antes da fase de abertura")
