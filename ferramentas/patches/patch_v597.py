"""V5.97 · Provas das seleções antes de começar como os campeonatos (pedido do utilizador «para todos. Para ficar tudo uniforme»)
- Antes de a prova ser criada (12 dias antes, com as convocatórias), a fase de grupos já mostra cada grupo como tabela de
  classificação a zeros (J, V, E, D, Golos, Pts) e os jogos de cada grupo marcados com data e «–» no resultado, em vez
  da lista de nomes centrados e da frase «Ainda sem jogos». Os jogos mostrados são os mesmos que vão ser jogados: o sorteio
  dos jogos usa a mesma semente e o mesmo ano da época em que a prova é criada (`nt97Preview`, `calendarDraw` com
  {calendarSeed, year = época}); se os participantes ainda dependem de provas por jogar, a lista é a provisória.
- Vale para todas as provas das seleções (Mundial, Intercontinental, Europeu, Pan-Americano, Africano, Torneio de Montreux)."""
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
// ===== V5.97 · Provas das seleções antes de começar: grupos a zeros e jogos marcados =====
function nt97Preview(P){
  const S=P.k==='mon'?P.y-1:P.y,id=P.k+P.y,seed={calendarSeed:state.calendarSeed,year:S},fx=[];
  P.G.forEach((g,gi)=>fixtures(calendarDraw(seed,'nt92-'+id+'-'+gi,g),false).forEach((pairs,r)=>pairs.forEach(([a,b])=>{
    if(a!=null&&b!=null)fx.push({ph:'g',gi,r,st:r,d:P.d0+P.sd[r]*NT92_D,h:a,a:b});})));
  return {k:P.k,y:P.y,id,d0:P.d0,f:P.f,sd:P.sd,G:P.G,teams:P.G.flat(),fx,ro:{},ch:null,ord:null};
}
nt95Comp=(prev=>function(P,sel){
  try{
    if(!P.E&&(sel==='g'||/^g\d$/.test(sel))){
      const E=nt97Preview(P),gis=sel==='g'?P.G.map((_,i)=>i):[Number(sel.slice(1))].filter(i=>P.G[i]);
      return '<div class="nt92-grid">'+gis.map(gi=>{
        const L=E.fx.filter(f=>f.gi===gi),d=L.map(f=>f.d);
        return nt92GroupTable(E,gi)+'<section class="fx-month"><header><span>Jogos · '+nt95GName(P,gi)+'</span>'+(d.length?'<small>'+nt95D([Math.min(...d),Math.max(...d)])+'</small>':'')+'</header>'+nt92Games(L)+'</section>';
      }).join('')+'</div>';
    }
  }catch(e){console.error(e);}
  return prev.apply(this,arguments);
})(nt95Comp);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.97 aplicado: provas das seleções com grupos a zeros e jogos marcados antes de começar")
