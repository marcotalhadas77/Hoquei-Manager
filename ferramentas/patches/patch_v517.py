"""V5.17 · Mensagens do clube que pedem resposta passavam despercebidas (imagens do utilizador, 2 gravações: «pus o jogo a
correr e foi diretamente para o 30/09; tudo aquilo que tinha para responder passou, foi ignorado»).
Causa: convites para jogos particulares e avarias no pavilhão (notícias do clube com botões, `clubAct`) não contavam
como «à espera de resposta» (`openNews`/`ibPending` só contavam notícias de um jogador do plantel). Por isso os dias a
correr não paravam, o «Avançar dia» não pedia resposta e a mensagem não aparecia como «Deve responder».
Agora contam (enquanto têm botões: 10 dias, e no caso do convite só até à data do jogo): os dias param quando chegam,
ficam «Deve responder» e o «Avançar dia» pede que respondas. Um convite cuja data já passou deixa de ter botões."""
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
// ===== V5.17 · Notícias do clube com resposta (convites para particulares, avarias) contam como por responder =====
function nwClubOpen(n){
  if(!n||!n.clubAct||n.answered||!n.actions?.length)return false;
  if(state.today-n.day>10*DAY)return false;
  if(n.fr&&n.fr.day<=state.today)return false;
  if(n.pid!=null&&state.players[n.pid]?.team===state.team)return false;// já contadas pelas regras antigas
  return true;
}
openNews=(prev=>function(){
  const a=prev(),ids=new Set(a.map(n=>n.id));
  for(const n of state.dailyNews??[])if(!ids.has(n.id)&&nwClubOpen(n))a.push(n);
  return a;
})(openNews);
ibPending=(prev=>function(n){return prev(n)||nwClubOpen(n);})(ibPending);
newsButtons=(prev=>function(n){
  if(n?.clubAct&&!n.answered&&n.fr&&n.fr.day<=state.today)return '';
  return prev(n);
})(newsButtons);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
