"""V6.78 — fase 2 do 3D, passo 3: livres diretos e penáltis também em 3D («Sim, avança»).
Até aqui o `m3dWant` deixava de fora os livres diretos e as grandes penalidades durante o jogo (`e.type==='direct'`, `e.pen`).
Agora passam no ecrã grande como os outros lances (o golo de livre que vem a seguir, `e.direct`/`e.pen` noutros tipos, continua
de fora: o lance é o do livre). Antes de gravar o lance para o 3D (`m3dRec` embrulhado → `m3dFk`):
- os outros jogadores (todos menos o marcador e os guarda-redes) ficam dentro da área de baliza do outro meio-campo, como
  manda a regra que o utilizador mandou («Os jogadores que não têm intervenção direta no livre direto ou no penálti estão
  colocados dentro da área de baliza do outro meio campo»): 8 lugares em 2 colunas (4,7 e 7,1 m da tabela) e 4 filas
  (6,6 · 8,9 · 11,1 · 13,4 m), pela ordem da largura em que estavam na pista 2D (a pista 2D põe-nos à volta da linha do meio);
- o marcador começa parado ao lado da bola e espera pelo apito: ato `wait` de 0,9 s no início (`jogo3d.js`: `seg` com `a.w`;
  a corrida só começa quando ele arranca), bola no ponto do livre (7,4 m) ou do penálti (5,4 m);
- sem paragens antes do remate (regra: «sem paragens ou simulações»; `R.fk` tira a travagem `M3.HOLD`) e, se o guarda-redes
  defender, a bola fica solta junto à baliza (ninguém vem da outra área buscá-la de repente).
A pista 2D passa a seguir a mesma regra (`p2Build` embrulhado: nos livres diretos e penáltis os outros jogadores de campo vão
para os mesmos 8 lugares dentro da área do outro meio-campo; antes ficavam à volta da linha do meio).
Os penáltis do desempate e os lances do prolongamento ficam para o passo seguinte.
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


once("const e=L.ev;if(e.type==='direct'||e.pen||e.direct)return false;",
     "const e=L.ev;if(e.type!=='direct'&&(e.pen||e.direct))return false;",
     "livres e penáltis em 3D")

JS = r"""
// ===== V6.78 · livres diretos e penáltis em 3D =====
// os outros na área do outro meio-campo e o marcador parado à espera do apito (só na cópia do lance que vai para o 3D)
const M3FK_SLOT=[[4.7,6.6],[7.1,6.6],[4.7,8.9],[7.1,8.9],[4.7,11.1],[7.1,11.1],[4.7,13.4],[7.1,13.4]];
function m3dFk(R){
  const sh=R.acts.find(a=>a.k==='shot')?.f,k=6,w=k*R.dt;
  // os que não intervêm: dentro da área de baliza do outro meio-campo (regra), pela ordem da largura
  const others=R.ents.filter(e=>!e.gk&&e.pid!==sh).sort((a,b)=>a.y[0]-b.y[0]||a.x[0]-b.x[0]);
  others.forEach((e,j)=>{const q=M3FK_SLOT[j%8];e.x=e.x.map(()=>q[0]);e.y=e.y.map(()=>q[1]);});
  for(const e of R.ents){e.x.unshift(...Array(k).fill(e.x[0]));e.y.unshift(...Array(k).fill(e.y[0]));}
  for(const a of R.acts){a.t0+=w;a.t1+=w;}
  R.acts.unshift({k:'wait',t0:0,t1:w,w:.9});
  R.lines=(R.lines||[]).map(([t,x])=>[t+w,x]);
  R.n+=k;R.fk=1;
  return R;
}
// pista 2D: a mesma regra (os que não intervêm dentro da área de baliza do outro meio-campo)
p2Build=(prev=>function(live,e){
  const L=prev(live,e);
  try{
    if(L&&e?.type==='direct'&&L.st){
      const sh=L.acts?.find(a=>a.k==='shot')?.f;
      const others=[...L.st.A,...L.st.D].filter(q=>q.p&&q.p.role!=='GR'&&q.p!==sh).sort((a,b)=>a.y-b.y||a.x-b.x);
      others.forEach((q,j)=>{const s=M3FK_SLOT[j%8];q.x=s[0];q.y=s[1];});
    }
  }catch(err){console.error(err);}
  return L;
})(p2Build);
m3dRec=(prev=>function(L){
  const R=prev(L);
  try{if(R&&L?.ev?.type==='direct'&&R.acts?.length)m3dFk(R);}catch(e){console.error(e);}
  return R;
})(m3dRec);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
