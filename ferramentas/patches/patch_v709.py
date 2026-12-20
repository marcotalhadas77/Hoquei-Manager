"""V7.09 · Relato do utilizador: «no jogo com o Vasco da Gama diz que eu e os meus jogadores venceram a Elite Cup quando
não aconteceu». A carreira começou sem clube; o jogo usa o clube mais forte do país (Benfica) como lugar provisório e o
registo antigo das épocas do treinador (`state.coach.seasons`, do jogo original) contou a Elite Cup de 2026 do Benfica
como título do treinador. O `clubTitles` junta esses títulos a qualquer clube onde o treinador esteve nessa época, por isso
o HC Vasco da Gama ficou com a Elite Cup no Palmarés e os jogadores do Vasco nos Troféus. Agora um título só fica num
clube pelo histórico das provas (`state.compHistory`, Taças da Europa no `state.history` e provas a decorrer): o registo
antigo do treinador deixa de contar para os clubes, em todas as provas e países (os nomes das provas nele nem sempre são
iguais aos do histórico, ex.: «Campeão Nacional da 3.ª Divisão» × «Apuramento de Campeão da 3.ª Divisão»). Vale também
para quem foi despedido a meio da época (o clube antigo continuava a contar como do treinador) e para as gravações já
começadas. Os troféus do treinador vêm do registo novo (`c.trophies`) e não mudam."""
import sys
SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)

JS = r"""
// ===== V7.09 · os títulos dos clubes deixam de vir do registo antigo das épocas do treinador =====
// (state.coach.seasons contava as provas do clube provisório ou do clube antigo como do treinador e o clubTitles
// juntava-as a todos os clubes onde ele esteve nessa época; os títulos dos clubes vêm do histórico das provas)
clubTitles=(prev=>function(id){
  const c=state?.coach,s=c?.seasons;
  if(!Array.isArray(s)||!s.length)return prev(id);
  try{c.seasons=[];return prev(id);}finally{c.seasons=s;}
})(clubTitles);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
