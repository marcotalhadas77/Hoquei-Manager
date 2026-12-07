"""V5.93 · 3.ª análise ao jogo todo (pedido do utilizador «Corrige e limpa»)
1. Superliga Argentina: a fase final (asfa/asfb) era criada no próprio dia do 1.º jogo (as zonas acabam na véspera e só são
   jogadas no dia seguinte), o `it59Shift` empurrava-a uma semana e a final (à melhor de 3) caía em novembro, em cima do
   Pan-Americano de Clubes (2029: Valenciano e Hispano com 2 jogos a 14/11). `ar69ML` embrulhado: criada até ao dia do 1.º
   jogo mantém as datas. Além disso, qualquer jogo do motor IT59 (fora das provas americanas) de uma equipa que joga o
   Pan-Americano, o Sul-Americano ou a Copa do Brasil passa para o dia a seguir ao fim do torneio (`am93Guard` no
   `it59FixDay`, como o Mundial de Clubes na V5.82).
2. Grupos regionais mais baixos (Serie B, Nationale 3, regionais de Inglaterra; `REG76`): quando a equipa principal desce
   para o grupo da sua equipa B/C, a reserva passa para o grupo mais perto da mesma divisão onde não esteja a principal
   (`b93Split` no `nextPortugueseGroups`, depois do `reg76Fix`). Equipas B e C do mesmo clube podem ficar juntas (há casos
   reais: La Vendéenne B e C).
3. Sem clube: a caixa «Sem clube» já não conta como fase na lista «Fases» das páginas das ligas (`fr87Apply` embrulhado).
4. Perfil do jogador › Histórico: a tabela das transferências partia a página dos jogadores contratados sem clube
   (registo com vendedor −1, cada vez mais desde a V5.90); passa a dizer «Sem clube».
5. Limpeza: corre ferramentas/limpeza.js --embrulhos (duas passagens) e ferramentas/limpeza_css.js (relatórios
   ferramentas/historico/limpeza_v593.txt, limpeza_v593b.txt e limpeza_css_v593.txt). Patches depois do v593 só podem usar
   âncoras de código e estilos que ainda existem."""
import pathlib, shutil, subprocess, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
raiz = pathlib.Path(__file__).resolve().parent.parent.parent
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
hist = raiz / "ferramentas" / "historico"; hist.mkdir(parents=True, exist_ok=True)
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.93 · 3.ª análise: Superliga × Pan-Americano, equipas B nos grupos regionais, «Sem clube» nas fases =====
// 1) fase final da Superliga criada no dia do 1.º jogo (zonas jogadas na véspera) mantém as datas reais
ar69ML=(prev=>function(k,teams,home,first){
  const o=prev.apply(this,arguments);
  try{if(o&&first&&(state.today??0)<=it59D(first,{y:o.y??state.year,sh:0}))o.sh=0;}catch(e){console.error(e);}
  return o;
})(ar69ML);
// nenhum jogo do motor IT59 no meio de um torneio americano de uma das equipas → dia a seguir ao fim do torneio
function am93Span(key,D,g){const o={y:state.year,sh:it59Get(g)?.sh??0};return [it59D(D[0],o),it59D(D.at(-1),o)];}
it59FixDay=(prev=>function(f,year){
  const d=prev.apply(this,arguments);
  try{
    if(d==null||!f||(year!==undefined&&year!==state?.year)||!am80On())return d;
    const k=IT59_K[f.label];if(!k||AM80_K.has(k))return d;
    const A=state.am80;if(!A||A.y!==state.year)return d;
    let teams=[f.home,f.away];
    if(IT59_ML[k]){const o=state.it59?.[k];teams=o?.teams??teams;}   // uma jornada inteira anda junta
    for(const [key,D,g] of [['pan',AM80_D.pan,'pa1'],['sa',AM80_D.sa,'sa1'],['cb',AM80_D.cb,'cb1']]){
      const ids=A[key]?.ids;if(!ids?.length||!teams.some(t=>ids.includes(t)))continue;
      const [a,b]=am93Span(key,D,g);
      if(d>=a&&d<=b)return b+DAY52;
    }
  }catch(e){console.error(e);}
  return d;
})(it59FixDay);
// 2) principal e a sua reserva nunca no mesmo grupo regional: a reserva vai para o grupo mais perto da mesma divisão
function b93Split(groups){
  const log=[];
  for(const set of REG76){
    if(set.some(g=>!Array.isArray(groups[g])))continue;
    for(const g of set){
      for(const id of [...groups[g]]){
        const main=parentOf.get(id);if(main==null||!groups[g].includes(main))continue;
        const c=reg76Centre([id]);if(!c)continue;
        const opts=set.filter(x=>x!==g&&groups[x].length>=2&&!groups[x].includes(main))
          .map(x=>[x,distanceBetween(c,reg76Centre(groups[x]))]).sort((a,b)=>a[1]-b[1]);
        if(!opts.length)continue;
        const to=opts[0][0];
        groups[g]=groups[g].filter(x=>x!==id);groups[to]=groups[to].concat(id);
        if(state.reg76)delete state.reg76[id];
        log.push([id,g,to]);
      }
    }
  }
  if(log.length)state.b93log=[state.year,log];
  return groups;
}
nextPortugueseGroups=(prev=>function(){
  const g=prev();
  try{return b93Split(g);}catch(e){console.error(e);return g;}
})(nextPortugueseGroups);
// 3) a caixa «Sem clube» não é uma fase da competição
fr87Apply=(prev=>function(){
  const u=[...document.querySelectorAll('#app .ue-panel.fx-month')];
  u.forEach(e=>e.classList.remove('fx-month'));
  try{return prev.apply(this,arguments);}finally{u.forEach(e=>e.classList.add('fx-month'));}
})(fr87Apply);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
# 5) perfil › Histórico: jogadores contratados sem clube (vendedor −1) partiam a página
once("esc(club(t.seller))+'</td><td>'+esc(club(t.buyer))",
     "esc(clubs[t.seller]?club(t.seller):'Sem clube')+'</td><td>'+esc(clubs[t.buyer]?club(t.buyer):'Sem clube')", 'hist')

# --- limpeza automática (duas passagens) ---
man = OUT.with_suffix(".man593.html"); man.write_text(html, encoding="utf-8")
mid = OUT.with_suffix(".pre593.html"); mid2 = OUT.with_suffix(".pre593b.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(man), str(mid), str(hist / "limpeza_v593.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza.js"), str(mid), str(mid2), str(hist / "limpeza_v593b.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid2), str(OUT), str(hist / "limpeza_css_v593.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    for f in (man, mid, mid2):
        f.unlink(missing_ok=True)
print("V5.93 aplicado: Superliga fora do Pan-Americano, reservas fora do grupo da principal, «Sem clube» fora das fases, limpeza")
