"""V4.33 · Correções da revisão:
- a tarefa «Validar o treino semanal» (e o «DEVE RESPONDER») abre sempre a página do treino semanal
  (antes, se tivesses ficado em Evolução ou Condição, não aparecia o botão de validar);
- propostas da IA pelos teus jogadores: dá prioridade a clubes para onde o jogador admite ir; só de vez em
  quando chega uma proposta de um clube para onde ele não quer ir (antes, num clube médio, quase todas eram
  de clubes mais pequenos e o jogador recusava sempre);
- direito de preferência: se o mercado fechar antes de decidires, o negócio da IA cai (já não há vendas
  com o mercado fechado)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("const best=pickBest(list);if(!best){if(aiFallbackOffer(p,fee))return;continue;}",
     "const raw=list;list=aiWillingFirst(p,list);const best=pickBest(list);if(!best){if(!raw.length&&aiFallbackOffer(p,fee))return;continue;}", "willing")
once("const cand=interestedClubs(p,0);", "const cand=aiWillingFirst(p,interestedClubs(p,0));", "willing-fb")

JS = r"""
// ===== V4.33 · Correções da revisão =====
window.addEventListener('click',e=>{if(e.target.closest?.('[data-act="open-pending"][data-view="Treino"]')){try{trainView='semanal';}catch{}}},true);
function aiWillingFirst(p,list){
  if(!list?.length||p?.team!==state.team)return list??[];
  const nid=(state.ofSeq??0)+1;
  const ok=list.filter(x=>{try{return ofInterest({id:nid,pid:p.id,suitor:x.c.id}).lvl!=='no';}catch{return true;}});
  if(ok.length)return ok;
  return Math.random()<.05?list:[];
}
prefResolve=(prev=>function(x,match,expired){
  if(!match&&!windowOpen()){
    const p=state.players[x.pid];state.prefPending=(state.prefPending??[]).filter(y=>y!==x);
    const n=[...(state.dailyNews??[])].reverse().find(m=>m.pref&&m.pid===x.pid&&m.day===x.day);
    if(n)n.answered='O mercado fechou: o negócio do '+club(x.buyer)+' caiu e '+(p?.name??'o jogador')+' fica no '+club(x.seller)+'.';
    return n?.answered??'';
  }
  return prev(x,match,expired);
})(prefResolve);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
