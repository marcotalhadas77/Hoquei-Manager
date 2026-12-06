"""V5.75 · Correções da análise da Suíça (pedido do utilizador: «analisa a estrutura toda e procura potenciais problemas» → «Sim, corrige os 3»).
1. Play-offs, play-outs e taças do motor das provas de Itália (IT59: Itália, França, Alemanha, Angola, Inglaterra, Argentina,
   Suíça…) nunca no mesmo dia de um jogo europeu da mesma equipa (WSE Champions League e WSE Cup, datas do v553): o jogo passa
   para o dia seguinte (`eu75Days`, `it59FixDay` embrulhado; só eliminatórias — os torneios de grupos `IT59_ML` ficam como estão).
   Antes: 08/05 (WSE Cup Final Four) e 29/05 (Final Eight) calhavam em jogos dos play-offs, 12/12 nos quartos da Taça da Suíça.
2. Final Four da Taça da Suíça só em pavilhões de clubes suíços (`sw74Host` sem RHC Wolfurt/RHC Dornbirn, que são da Áustria).
3. Taça da Suíça: joga em casa o clube da divisão mais baixa (como a federação faz); entre clubes da mesma divisão, o primeiro
   sorteado (`sw74Draw` refeito)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

once("1.ª eliminatória e quartos de final em casa do primeiro sorteado;",
     "1.ª eliminatória e quartos de final em casa do clube da divisão mais baixa (entre clubes da mesma divisão, do primeiro sorteado);",
     'texto-taca')

JS = r"""
// ===== V5.75 · Eliminatórias fora dos dias europeus; Taça da Suíça: casa da divisão mais baixa e Final Four só na Suíça =====
const EU75={st:null,sig:'',m:new Map()},EU75_E=new Set(),EU75_K=new Set(['cl','wc']);
function eu75Days(team){
  if(team==null||!state)return EU75_E;
  const L=LD53.filter(c=>EU75_K.has(c.k));
  const sig=state.year+'|'+L.map(c=>c.cup()?.schedule?.length??0).join(',');
  if(EU75.st!==state||EU75.sig!==sig){
    EU75.st=state;EU75.sig=sig;EU75.m=new Map();
    for(const c of L)for(const g of c.cup()?.schedule??[]){
      const d=ld53Day(g);if(d==null)continue;
      for(const id of [g.home,g.away]){if(id==null)continue;if(!EU75.m.has(id))EU75.m.set(id,new Set());EU75.m.get(id).add(d);}
    }
  }
  return EU75.m.get(team)??EU75_E;
}
it59FixDay=(prev=>function(f,year){
  const d=prev.apply(this,arguments);
  try{
    if(d==null||!f||(year!==undefined&&year!==state?.year))return d;
    const k=IT59_K[f.label];if(!k||IT59_ML[k])return d;
    const A=eu75Days(f.home),B=eu75Days(f.away);
    if(!A.size&&!B.size)return d;
    let x=d;
    for(let i=0;i<7&&(A.has(x)||B.has(x));i++)x+=DAY52;
    return x;
  }catch(e){console.error(e);return d;}
})(it59FixDay);
// Final Four da Taça da Suíça: só pavilhões de clubes suíços (o RHC Wolfurt e o RHC Dornbirn são da Áustria)
const SW75_AUT=new Set(['RHC Wolfurt','RHC Wolfurt B','RHC Dornbirn']);
sw74Host=function(){
  if(state.year<=2026)return null;
  const L=[...state.groups[SW74_HNL]].filter(id=>travelLocations.has(id)&&!SW75_AUT.has(clubs[id]?.name)).sort((a,b)=>a-b);
  return L.length?L[(state.year-2027)%L.length]:null;
};
// Taça da Suíça: em casa o clube da divisão mais baixa; mesma divisão → o primeiro sorteado
function sw75Div(id){return state.groups[SW74_NLB]?.includes(id)?2:1;}
sw74Draw=function(list,tag){
  const d=calendarDraw(state,'stc-'+state.year+'-'+tag,list);
  const out=[];
  for(let i=0;i+1<d.length;i+=2){const a=d[i],b=d[i+1];out.push(sw75Div(b)>sw75Div(a)?[b,a]:[a,b]);}
  return out;
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.75 aplicado: eliminatórias fora dos dias europeus; Taça da Suíça com casa da divisão mais baixa e Final Four só na Suíça")
