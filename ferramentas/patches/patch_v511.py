"""V5.11 · Tática: «Intensidade» passa a «Esforço físico» (pedido do utilizador: «mentalidade ofensiva é baixa quando
jogas ao ataque?»). A barra mede quanto os jogadores correm e pressionam com a tática (e por isso quanto se cansam),
não se a equipa ataca. Texto: Baixo · cansam-se pouco / Médio / Alto · cansam-se mais / Muito alto · cansam-se muito;
ao passar o rato explica o que o faz subir."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V5.11 · «Intensidade» → «Esforço físico» =====
tqBar=(prev=>function(label,v,txt,cls){
  if(label!=='Intensidade')return prev(label,v,txt,cls);
  const T={'Baixa':'Baixo · cansam-se pouco','Média':'Médio','Alta':'Alto · cansam-se mais','Muito alta':'Muito alto · cansam-se muito'};
  const why='Quanto os jogadores correm e pressionam com esta tática (e por isso quanto se cansam). Sobe com: Pressionar ao perder a bola, Contra-ataque rápido, sistema com rotação, defesa individual, instrução «Pressionar o portador» e mentalidade ofensiva.';
  return prev('Esforço físico',v,T[txt]??txt,cls).replace('<div class="tq-meter">','<div class="tq-meter" title="'+esc(why)+'">');
})(tqBar);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
