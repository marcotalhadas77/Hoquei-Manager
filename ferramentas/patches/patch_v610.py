"""V6.10 · Página da seleção: Competições, Recordes e Histórico (pedido do utilizador com 3 imagens da página de
Portugal: «1 - tudo junto, não quero antes do jogo; 2 - quero como está nos clubes; 3 - Provas na carreira
desaparecem»; e «acrescer quer a clubes quer a seleções: recorde de golos no clube ou seleção conforme for»).
- Competições: uma só tabela com os títulos reais de antes do jogo e os da carreira juntos (`nt606Data`):
  Prova · Títulos · 2.º lugar · 3.º lugar · Melhor resultado (sai a coluna «Antes do jogo» e «Edições»).
- Recordes: ao jeito do separador Recordes dos clubes (`ck-grid`, `clubRows`): Resultados (maior vitória e maior
  derrota de sempre, pelos jogos da carreira) e Jogadores (recorde de internacionalizações, de golos na seleção,
  de golos numa prova e de golos num encontro); «Ainda sem registo» quando não há.
- Histórico: só o Palmarés (sai «Provas na carreira»).
- Clubes: Recordes › Jogadores ganha «Recorde de golos no clube» (golos pelo clube em todas as épocas da carreira)."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


def between(start, end, new, label):
    """Troca o texto de `start` (incluído) até `end` (excluído)."""
    global html
    if html.count(start) != 1 or html.count(end) != 1:
        raise SystemExit(f"[{label}] âncoras: {html.count(start)} / {html.count(end)}")
    a = html.index(start); b = html.index(end)
    if b < a:
        raise SystemExit(f"[{label}] fim antes do início")
    html = html[:a] + new + html[b:]


JS = r"""
// ===== V6.10 · Seleções: Competições juntas, Recordes como nos clubes, Histórico só com o Palmarés =====
function nt610Comp(c,tours){
  const D=nt606Data(c),byL=new Map(D.map(m=>[m.label,m]));
  const keys=[...NT92_K.filter(k=>NT92_EL[k](c)||tours.some(T=>T.k===k&&T.teams.includes(c))),...new Set(tours.filter(T=>T.k.startsWith('old')&&T.teams.includes(c)).map(T=>T.k))];
  const items=keys.map(k=>{const Ts=tours.filter(T=>T.k===k&&T.teams.includes(c));return {name:NT92_C[k]?.n??Ts[0]?.cname??k,Ts};});
  for(const m of D)if(!items.some(x=>x.name===m.label))items.push({name:m.label,Ts:[]});
  const rank=s=>s==='Campeão'?1:s==='Finalista'?2:/^\d+\.º/.test(s)?parseInt(s):s==='Meias-finais'?3.5:s==='Quartos de final'?5:s==='Fase de grupos'?9:99;
  const last=l=>[...l].sort((a,b)=>pl605Key(b)-pl605Key(a))[0];
  const rows=items.map(({name,Ts})=>{
    const m=byL.get(name)??{w:[],v:[],t:[]};
    let best=m.w.length?'Campeão ('+last(m.w)+')':m.v.length?'2.º lugar ('+last(m.v)+')':m.t.length?'3.º lugar ('+last(m.t)+')':null;
    if(!best){const st=Ts.map(T=>nt92Stage(T,c)).filter(s=>s&&rank(s)<99).sort((a,b)=>rank(a)-rank(b));best=st[0]??null;}
    const n=v=>v?'<b>'+v+'</b>':'<span class="muted">0</span>';
    return '<tr><td><b>'+esc(name)+'</b></td><td class="c">'+n(m.w.length)+'</td><td class="c">'+n(m.v.length)+'</td><td class="c">'+n(m.t.length)+'</td><td>'+(best?esc(best):'<span class="muted">—</span>')+'</td></tr>';
  }).join('');
  return '<section class="fx-month"><header><span>Competições</span><small>títulos e pódios de sempre</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Prova</th><th class="c">Títulos</th><th class="c">2.º lugar</th><th class="c">3.º lugar</th><th>Melhor resultado</th></tr></thead><tbody>'+
    (rows||'<tr><td colspan="5" class="muted">Esta seleção ainda não jogou nenhuma prova.</td></tr>')+'</tbody></table></div></section>';
}
function nt610Rec(c,games){
  const none='<span class="muted">Ainda sem registo</span>';
  const vs=o=>FLAG_DEF[o]?flagIcon(o)+' '+esc(o):o===NT92_MHC?'Montreux HC':esc(o);
  const where=G=>esc(G.T.cname)+' '+esc(String(G.T.y))+(G.g.ph?' <span class="muted">('+esc(G.g.ph)+')</span>':'');
  let win=null,loss=null;
  for(const G of games){const d=G.me-G.op;
    if(d>0&&(!win||d>win.me-win.op||(d===win.me-win.op&&G.me>win.me)))win=G;
    if(d<0&&(!loss||d<loss.me-loss.op||(d===loss.me-loss.op&&G.op>loss.op)))loss=G;}
  const res=G=>G?'<b>'+G.me+'–'+G.op+'</b> frente a '+vs(G.opp)+' · '+where(G):none;
  const ps=state.players.filter(p=>p.nationality===c&&p.nt91);
  const top=k=>{let b=null;for(const p of ps){const v=p.nt91[k]??0;if(v>0&&(!b||v>b.nt91[k]||(v===b.nt91[k]&&(p.nt91.c??0)>(b.nt91.c??0))))b=p;}return b;};
  const pl=p=>p?playerLink(p):'—';
  const caps=top('c'),gls=top('g');
  // golos numa prova e num encontro (pelos marcadores dos jogos da carreira)
  const byT=new Map();let match=null;
  for(const G of games){
    const per=new Map();
    for(const x of (G.g.sc??[]).filter(x=>x[0]===c)){const key=x[1]??x[2];per.set(key,{id:x[1],name:x[2],n:(per.get(key)?.n??0)+1});}
    for(const [key,o] of per){
      if(!match||o.n>match.n)match={...o,G};
      const tk=G.T.lab+'|'+key,t=byT.get(tk)??{id:o.id,name:o.name,n:0,T:G.T};t.n+=o.n;byT.set(tk,t);
    }
  }
  let tour=null;for(const t of byT.values())if(!tour||t.n>tour.n)tour=t;
  const who=o=>Number.isInteger(o.id)&&state.players[o.id]?playerLink(state.players[o.id]):esc(o.name);
  return '<div class="ck-grid"><section class="fx-month"><header><span>Resultados</span></header>'+clubRows([['Maior vitória de sempre',res(win)],['Maior derrota de sempre',res(loss)]])+'</section>'+
    '<section class="fx-month"><header><span>Jogadores</span></header>'+clubRows([
      ['Recorde de internacionalizações',caps?'<b>'+caps.nt91.c+'</b> · '+pl(caps):none],
      ['Recorde de golos na seleção',gls?'<b>'+gls.nt91.g+'</b> · '+pl(gls):none],
      ['Recorde de golos numa prova',tour?'<b>'+tour.n+'</b> · '+who(tour)+' · '+esc(tour.T.cname)+' '+esc(String(tour.T.y)):none],
      ['Recorde de golos num encontro',match?'<b>'+match.n+'</b> · '+who(match)+' · frente a '+vs(match.G.opp)+' · '+where(match.G):none]])+'</section></div>';
}
"""

# Seleções: Competições e Recordes
between("  }else if(sub==='comp'){", "  }else{\n    const Ts=tours.filter(T=>T.teams.includes(c)&&T.games.length);",
        "  }else if(sub==='comp'){\n    body=nt610Comp(c,tours);\n  }else if(sub==='rec'){\n    body=nt610Rec(c,games);\n",
        'comp-rec')
# Histórico: só o Palmarés
between("  }else{\n    const Ts=tours.filter(T=>T.teams.includes(c)&&T.games.length);",
        "  return '<div class=\"fx-page nt91\">'+nav+hero+body+'</div>';",
        "  }else{\n    body='<section class=\"fx-month\"><header><span>Palmarés</span><small>Títulos reais de antes do jogo e da carreira</small></header>'+nt606Html(c)+'</section>';\n  }\n",
        'hist')
# Clubes: recorde de golos no clube
once("  rec.games=most;\n  return rec;",
     "  rec.games=most;\n"
     "  const gl=new Map();\n"
     "  for(const r of state.playerSeasons??[]){const n=r.teamStats?.[id]?.goals??(r.clubs?.length===1&&r.clubs[0]===id?r.goals??0:0);if(n)gl.set(r.id,(gl.get(r.id)??0)+n);}\n"
     "  for(const p of state.players){const n=p.teamStats?.[id]?.goals??(p.team===id?p.goals??0:0);if(n)gl.set(p.id,(gl.get(p.id)??0)+n);}\n"
     "  let bg=null;for(const [pid,n] of gl)if(!bg||n>bg.n)bg={n,pid,name:state.players[pid]?.name??'—'};\n"
     "  rec.goalsAll=bg;\n"
     "  return rec;", 'clube-golos')
once("      ['Recorde de golos numa época',r.season?",
     "      ['Recorde de golos no clube',r.goalsAll?'<b>'+r.goalsAll.n+'</b> · '+who(r.goalsAll):'<span class=\"muted\">Ainda sem registo</span>'],\n"
     "      ['Recorde de golos numa época',r.season?", 'clube-linha')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.10 aplicado: seleções com Competições juntas, Recordes como nos clubes e Histórico só com o Palmarés; recorde de golos no clube")
