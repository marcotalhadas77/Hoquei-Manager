"""V5.15 · Limpeza (pedido do utilizador: «limpa todos os códigos que estão a mais e que não funcionam»; não muda nada no que se vê):
ferramentas/limpeza.js (funções substituídas por completo, declarações repetidas, funções nunca chamadas e, com --embrulhos, funções que só eram embrulhadas por versões novas mas que nenhum ecrã chama) e
ferramentas/limpeza_css.js (estilos cujas classes já não aparecem). Relatórios em ferramentas/historico/limpeza_v515.txt e
limpeza_css_v515.txt. Patches depois do v515 só podem usar âncoras de código e estilos que ainda existem.
Antes da limpeza automática tira à mão restos de coisas desligadas (não mudam nada no jogo):
- treino de preparação do jogo (saiu no v447; `activeTraining` devolvia sempre zeros);
- caixa «Últimos minutos» (`closingControls` vazio desde o v498) e o aviso antigo «Vai à Tática para gerir o fim do jogo»;
- emblema vazio dos patrocinadores (`sponsorBadge`) e «ações pendentes» antigas do Portal (`pendingActions`);
- 7 ações de botões que já nenhum botão usa (cal-view, cup-country, squad-filter, closing-pick, live-quick, chance-shot, take-direct)."""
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
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)
# treino de preparação do jogo: sempre zeros desde o v447
once("const neutralTraining={energy:0,tactics:0,finishing:0,direct:0};\nfunction activeTraining(){return neutralTraining;}\n", "", "neutral")
once("  const training=activeTraining(team);\n", "", "training")
once("offensiveTransition-5-missing*9+training.finishing;", "offensiveTransition-5-missing*9;", "tr1")
once("defensiveBonus-5-missing*8+training.tactics+individual.defense", "defensiveBonus-5-missing*8+individual.defense", "tr2")
once("coverage-5-missing*8+training.tactics+individual.transition", "coverage-5-missing*8+individual.transition", "tr3")
once("organizedAttack:organizedAttack+training.finishing,", "organizedAttack,", "tr4")
once("p.fitness+rest+activeTraining(p.team).energy)", "p.fitness+rest)", "tr5")
once("scale20(player.directFreeHit)+activeTraining(player.team).direct)", "scale20(player.directFreeHit))", "tr6")
# «Últimos minutos» desligado desde o v498
once("individualPanel(live)+'</section>'+closingControls(live):", "individualPanel(live)+'</section>':", "close1")
once("table+(live.minute>=40?'<div class=\"tq-closing\">'+closingControls(live)+'</div>':'')+'</div>'", "table+'</div>'", "close2")
once("""  const closing=live.minute>=40&&live.minute<matchLength&&!live.closingVisited;
  return '<div class="page-links"><button data-act="match-panel" data-view="tactics"'+(closing?' class="blink-gold"':'')+'>'+(closing?'Tática · Últimos minutos':'Tática')+'</button>'+
    '<button data-act="match-panel" data-view="feed">Jogada a jogada</button></div>'+
    (closing?'<p class="closing-alert">Últimos minutos! Vai à Tática para gerir o fim do jogo: segurar a vantagem, pressionar ou jogar com o guarda-redes fora.</p>':'');""",
"""  return '<div class="page-links"><button data-act="match-panel" data-view="tactics">Tática</button>'+
    '<button data-act="match-panel" data-view="feed">Jogada a jogada</button></div>';""", "close3")
# patrocinadores sem emblema e ações pendentes antigas (sempre vazios)
once("'<div class=\"sponsor-identity\">'+sponsorBadge(brand)+'<div>", "'<div class=\"sponsor-identity\"><div>", "sp1")
once("'<tr><td class=\"sp-cell\">'+sponsorBadge(b)+' '+esc(b.name)", "'<tr><td class=\"sp-cell\">'+esc(b.name)", "sp2")
once("    pendingActions(finished)+'</div>'+dailyFeed()+", "    '</div>'+dailyFeed()+", "pend")
# ações de botões que já nenhum botão usa
once("    case 'cal-view':calView=button.dataset.view;render();break;\n", "", "a1")
once("    case 'cup-country':if([0,1,3].includes(id)){nationalCupCountry=id;render();}break;\n", "", "a2")
once("    case 'squad-filter':squadFilter=button.dataset.kind||'all';render();break;\n", "", "a3")
once("""    case 'closing-pick':{
      const value=button.dataset.value;
      if(!state.match||state.match.minute<40||!Object.hasOwn(closingPlans,value)||state.match.closingPlan===value)break;
      state.match.closingPlan=value;
      state.match.events.push({type:'closing-plan',minute:state.match.minute,team:state.team,mode:value});
      commit();break;
    }
""", "", "a4")
once("    case 'live-quick':advanceQuick();break;\n", "", "a5")
once("    case 'chance-shot':resolveChance(id);break;\n", "", "a6")
once("    case 'take-direct':chooseDirect(Number($('directTaker').value));break;\n", "", "a7")
man = OUT.with_suffix(".man515.html"); man.write_text(html, encoding="utf-8")
mid = OUT.with_suffix(".pre515.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(man), str(mid), str(hist / "limpeza_v515.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid), str(OUT), str(hist / "limpeza_css_v515.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    mid.unlink(missing_ok=True); man.unlink(missing_ok=True)
