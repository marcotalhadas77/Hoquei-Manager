"""V4.66 · Projetos com investidor (pedidos do utilizador):
- sem limite de 3 contratações por janela: o clube contrata o que precisar até chegar ao objetivo do projeto
  (`prjGoal` = nível da equipa no início + 10: só procura reforços para os titulares abaixo disso) e enquanto houver
  dinheiro (metade do saldo por negócio); plantel até 18 — cheio, dispensa o jogador mais fraco da mesma posição (acima de
  21 anos) para abrir lugar a um reforço melhor;
- reforços até ao nível do início do projeto + 20 (`prjGoal`+10), para o clube não disparar numa só janela;
- investidores em todo o mundo: 40% das vezes no teu país; nas outras, primeiro sorteia-se o país (todos os que têm clubes
  com salários; países com mais clubes um pouco mais prováveis) e depois o clube — antes Portugal ficava com quase todos;
- dinheiro mínimo por época 80 mil € (clubes pequenos de outros países); a notícia diz o país."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("if(x.winN<3&&Math.random()<(last?.6:.12)&&prjDeal(x))x.winN++;",
     "if(Math.random()<(last?.6:.15)&&prjDeal(x))x.winN++;", "no-limit")
once("      if(weak)out.push({role,kind:'melhorar',bar:Math.round(weak.rating+3),",
     "      if(weak&&weak.rating<prjGoal(cid))out.push({role,kind:'melhorar',bar:Math.round(weak.rating+3),", "goal")
once("prjList().push({team:c.id,year:state.year,rep0:clubReputation(state,c.id),amount,paid:state.year,signed:0});",
     "prjList().push({team:c.id,year:state.year,rep0:clubReputation(state,c.id),amount,paid:state.year,signed:0,goal:Math.round(teamLevel(c.id)+10)});", "goal-new")
once("    let cand=pool;if(Math.random()<.5){const same=pool.filter(c=>c.country===clubs[me]?.country);if(same.length)cand=same;}",
     "    let cand=pool;const same=pool.filter(c=>c.country===clubs[me]?.country);\n"
     "    if(same.length&&Math.random()<.4)cand=same;\n"
     "    else{const by=new Map();for(const c of pool)if(c.country!==clubs[me]?.country){if(!by.has(c.country))by.set(c.country,[]);by.get(c.country).push(c);}\n"
     "      const ks=[...by.keys()];if(ks.length){const w=ks.map(k=>Math.sqrt(by.get(k).length)),tot=w.reduce((a,b)=>a+b,0);let r=Math.random()*tot,i=0;while(i<ks.length-1&&(r-=w[i])>0)i++;cand=by.get(ks[i]);}}", "world")
once("Math.max(150000,Math.min(1500000,prjPay(c.id)*14))", "Math.max(80000,Math.min(1500000,prjPay(c.id)*14))", "floor")
once("'Novo projeto: um investidor entrou no '+club(c.id)+' com '", "'Novo projeto: um investidor entrou no '+club(c.id)+' ('+countries[c.country]+') com '", "country")

once("const id=x.team;if(squad(id).filter(p=>!p.retired).length>=16)return false;", "const id=x.team;", "cap")
once("  const fee=seller===freeAgent?0:trRound(minimumFee(sel)*1.1);\n  completeTransfer(sel,id,fee,2+Math.round(Math.random()));",
     "  const fee=seller===freeAgent?0:trRound(minimumFee(sel)*1.1);\n"
     "  {const sq=squad(id).filter(p=>!p.retired);if(sq.length>=18){const out=sq.filter(p=>(p.age??25)>21&&!activeLoan(p)&&p.role===sel.role&&p.rating<sel.rating-3).sort((a,b)=>a.rating-b.rating)[0];if(!out)return false;\n"
     "    try{rememberClubDeparture(state,out,'contract',state.year);}catch{}out.team=freeAgent;out.contractEnd=null;prjNews(id,'O '+club(id)+' dispensou '+out.name+' para abrir lugar a um reforço.');}}\n"
     "  completeTransfer(sel,id,fee,2+Math.round(Math.random()));", "release")

once("p.rating>=Math.max(bar(p.role),lvl-2)&&p.rating<=lvl+20&&prjWilling(p,id)", "p.rating>=Math.max(bar(p.role),lvl-2)&&p.rating<=Math.min(lvl+20,prjGoal(id)+10)&&prjWilling(p,id)", "max-deal")
once("  if(p.rating<Math.max(need.bar,lvl-2)||p.rating>lvl+20)return null;", "  if(p.rating<Math.max(need.bar,lvl-2)||p.rating>Math.min(lvl+20,prjGoal(cid)+10))return null;", "max-wants")

JS = r"""
// ===== V4.66 · Projetos: objetivo de reforços (sem limite por janela) =====
function prjGoal(cid){const x=prjOf(cid);if(!x)return 0;if(x.goal==null)x.goal=Math.round(teamLevel(cid)+10);return x.goal;}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
