"""V6.83 — fintas no 3D (fase 3 do 3D, passo 2; «Sim, avança»).
O jogo já decide as fintas ao guarda-redes (livres diretos e penáltis «com finta», contra-ataques 1×1, lances reais com
finta: o passo de condução tem `fake` = o lado para onde quem leva a bola engana o guarda-redes), mas esse pormenor não
chegava ao 3D. Agora o `m3dRec` embrulhado copia o `fake` de cada passo para o lance do 3D; o motor 3D
(`ferramentas/motor3d/jogo3d.js`, entra pelo patch v673) faz a finta: a bola vai de um lado para o outro no stick, o corpo
inclina, o guarda-redes atira-se para o lado da finta (golo) ou não se deixa enganar (defesa). Os dribles em jogo corrido
(quem leva a bola passa perto de um adversário que está à frente) são achados pelo próprio motor 3D.
Também (relato do utilizador com o particular SC Marinhense × Benfica, «não vi o 5-2, o jogo terminou antes»): um
golo (ou qualquer lance) no último minuto não aparecia — o `resumeMatch` acabava o jogo logo a seguir a criar o lance, antes
de a pista ou o 3D o mostrarem. No ecrã do jogo com relógio (`lvOn`) o fim do tempo regulamentar passa a ficar para o passo
seguinte do relógio (`lvStep`), que já espera que o lance acabe de ser mostrado.
Gravações e carreiras não mudam.
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


JS = r"""
// ===== V6.83 · fintas no 3D: o lado da finta ao guarda-redes (fake) passa para o lance do 3D =====
m3dRec=(prev=>function(L){
  const R=prev(L);
  try{
    if(R&&L?.acts?.some(A=>A.fake!=null)){
      // os passos do 3D seguem a ordem dos do jogo (pode haver uma espera do apito à frente): liga-os pelo tipo e por quem
      let j=0;
      for(const A of L.acts){const id=(A.o||A.f)?.id;let k=j;
        while(k<R.acts.length&&!(R.acts[k].k===A.k&&(R.acts[k].o??R.acts[k].f)===id))k++;
        if(k>=R.acts.length)continue;if(A.fake!=null)R.acts[k].fake=A.fake;j=k+1;}
    }
  }catch(e){console.error(e);}
  return R;
})(m3dRec);
// ===== V6.83 · um lance no último minuto é mostrado antes de o jogo acabar =====
// o resumeMatch acabava o jogo logo depois de criar o lance do minuto 50 (a pista e o 3D já não o mostravam); no ecrã do
// jogo com relógio o fim fica para o passo seguinte (lvStep → endOfRegulation), que espera pelo lance
resumeMatch=(prev=>function(text){
  const live=state?.match;
  try{
    if(live&&!live.pendingDirect&&!live.pendingChance&&!live.et&&!live.so&&live.minute===matchLength&&!live.actionQueue?.length&&lvOn()&&lvLanceSoon(live))
      return commit(text);
  }catch(e){console.error(e);}
  return prev(text);
})(resumeMatch);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "JS")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
