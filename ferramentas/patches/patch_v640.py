"""V6.40 · Carreiras sem clube (Só seleção / Começar sem clube / despedido) deixam de aparecer com o nome do clube
usado para arrancar (pedido do utilizador: «começo desempregado e o meu jogo associa sempre o Porto, até quando
vou gravar»). Nome da carreira x640Label: com clube = clube; sem clube e selecionador = «Seleção de X»; sem clube
nem seleção = «Sem clube · <treinador>». Usado em Carreiras guardadas (metadata.lab), botão Continuar do ecrã
inicial (sem o saldo do clube) e nome sugerido no «Gravar como…»."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


once("const metadata={id,kind,careerId,team:state.team,year:state.year,round:state.round,time:Date.now()};",
     "const metadata={id,kind,careerId,team:state.team,lab:x640Label(),year:state.year,round:state.round,time:Date.now()};",
     "metadata com nome")
once("'<div class=\"fixture bar\"><span>'+esc(club(e.team))+' · '+e.year",
     "'<div class=\"fixture bar\"><span>'+esc(e.lab??club(e.team))+' · '+e.year", "lista com nome")
once("Continuar<small>'+esc(club(state.team))+' · Época '+season+' · '+cash(state.budget)+'</small>",
     "Continuar<small>'+esc(x640Label())+' · Época '+season+(state.unemployed?'':' · '+cash(state.budget))+'</small>",
     "continuar")
once("try{const y=state.year;return (club(state.team)+' '+y",
     "try{const y=state.year;return (x640Label().replace(/ · /g,' - ')+' '+y", "gravar como")

JS = r"""
// ===== V6.40 · Nome da carreira sem clube =====
function x640Label(){
  try{
    if(!state)return '';
    if(!state.unemployed)return club(state.team);
    let nt=null;try{nt=nt21C();}catch{}
    if(nt!=null&&countries[nt])return 'Seleção de '+countries[nt];
    const uc=userCoach();
    return 'Sem clube'+(uc?.first?' · '+coachName(uc):'');
  }catch{try{return club(state.team);}catch{return 'Hoquei Manager';}}
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.40 · nome da carreira sem clube")
