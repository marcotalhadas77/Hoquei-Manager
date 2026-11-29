"""V4.00 · Correções escondidas do despedimento / mercado de treinadores:
- os «Convites de clubes» antigos (meio e fim da época) não aparecem quando estás sem clube
  (aceitar um deixava o jogo a achar que continuavas desempregado);
- qualquer mudança de clube limpa o estado «sem clube» e fecha a vaga do clube novo;
  sair de um clube por esses convites abre a vaga no antigo (o clube procura treinador);
- sem clube no fecho da época: a época avança na mesma (não há contrato para renovar)."""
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
// ===== V4.00 · Correções do sem clube =====
// nunca abrir vaga num clube que já tem treinador da IA
cvOpen=(prev=>function(team,why){const c=clubCoach(team);if(c&&!c.user)return;return prev(team,why);})(cvOpen);
syncCoachOffers=(prev=>function(){if(unemp()){state.coach.offers=[];return;}return prev();})(syncCoachOffers);
recordAppointment=(prev=>function(team){
  const before=state.team,wasUnemp=!!unemp();
  if(!wasUnemp&&before!==team&&before!=null)cvOpen(before,'saída');
  state.unemployed=null;
  prev(team);
  state.coachVac=(state.coachVac??[]).filter(v=>v.team!==team);
  state.coachJobOffers=[];
})(recordAppointment);
boardDecision=(prev=>function(...a){const d=prev(...a);return unemp()?{...d,renew:true}:d;})(boardDecision);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
