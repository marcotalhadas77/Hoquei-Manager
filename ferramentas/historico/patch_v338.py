import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# Imprensa: manchete de troféu
once("function pressStory(game,o){",
     "function pressStory(game,o){\n"
     "  const trophy=trophyFor(game);\n"
     "  if(trophy){\n"
     "    const W=club(trophy.team),L=club(trophy.loser),seed=[game.label,game.round,trophy.team];\n"
     "    const mine=trophy.team===o.us;\n"
     "    return {outlet:pickLine(outletsFor(o.us),...seed),\n"
     "      headline:mine?pickLine([W+' conquista a '+trophy.label+'!','Campeões! '+W+' vence a '+trophy.label,'Troféu no museu: '+W+' ganha a '+trophy.label],...seed,'t'):\n"
     "        pickLine(['Final perdida: '+W+' leva a '+trophy.label,trophy.label+' foge para '+W],...seed,'t'),\n"
     "      lead:mine?'Noite de festa. '+W+' junta mais um troféu ao palmarés e os adeptos celebram até tarde.':\n"
     "        L+' esteve perto, mas foi '+W+' quem levantou o troféu.'};\n"
     "  }", "press")
# Adeptos: festa ou desilusão numa final
once("function fanComments(game,o){",
     "function fanComments(game,o){\n"
     "  const trophy=trophyFor(game);\n"
     "  if(trophy){\n"
     "    const seed=[game.label,game.round,trophy.team,'f'];\n"
     "    const lines=trophy.team===o.us?['CAMPEÕES!!! Que orgulho neste grupo!','Mais um troféu para o museu. Obrigado, rapazes!','Valeu cada quilómetro de viagem. Somos campeões!','Este treinador sabe o que faz. Venham mais títulos!','Vou guardar o bilhete desta final para sempre.']:\n"
     "      ['Perder uma final dói sempre...','Estivemos tão perto. Para o ano é nossa.','Parabéns ao adversário, mas hoje custa.','Faltou um bocadinho de tudo na final.','Ninguém nos tira o orgulho de chegar aqui.'];\n"
     "    const handles=[...fanHandles].sort((a,b)=>textSeed(a,...seed)-textSeed(b,...seed)).slice(0,3);\n"
     "    const picked=[...lines].sort((a,b)=>textSeed(a,...seed,'x')-textSeed(b,...seed,'x')).slice(0,3);\n"
     "    return handles.map((handle,i)=>({handle,text:picked[i]}));\n"
     "  }", "fans")
# Comentador: análise abre com a conquista
once("  return opening+star+keeper+(o.lost?",
     "  const trophy=trophyFor(game);\n"
     "  const trophyText=trophy?(trophy.team===o.us?'Está feito! '+esc(club(trophy.team))+' conquista a '+esc(trophy.label)+'! ':'Final perdida. '+esc(club(trophy.team))+' fica com a '+esc(trophy.label)+'. '):'';\n"
     "  return trophyText+opening+star+keeper+(o.lost?", "verdict")
# Fim do jogo: painel de troféu antes da análise
once("  return '<section class=\"panel\"><h2>Análise do comentador</h2>",
     "  return trophyBanner(game)+'<section class=\"panel\"><h2>Análise do comentador</h2>", "banner")
# Humor dos adeptos
once("  changeFanMood({thrashing:8,upset:10,comeback:7,win:5,drawFavourite:-3,drawUnderdog:4,draw:0,defeat:-5,shock:-9,collapse:-10}[o.kind]);",
     "  const trophy=trophyFor(game);\n"
     "  changeFanMood({thrashing:8,upset:10,comeback:7,win:5,drawFavourite:-3,drawUnderdog:4,draw:0,defeat:-5,shock:-9,collapse:-10}[o.kind]+(trophy?(trophy.team===o.us?15:-6):0));", "mood")
# Gabinete: troféus da época
once("    (feed.length?'<div class=\"press-feed\">'",
     "    seasonTrophies()+(feed.length?'<div class=\"press-feed\">'", "office")

JS = r"""
// ===== V3.38 · Conquistas assinaladas =====
function trophyFor(game){
  if(!game||!Number.isInteger(game.a)||!Number.isInteger(game.b))return null;
  const winner=game.winner!=null&&clubs[game.winner]?game.winner:game.a>game.b?game.home:game.b>game.a?game.away:null;
  if(winner==null)return null;
  const loser=winner===game.home?game.away:game.home;
  if(game.stage&&stageDepth(game.stage)===5&&!/1\.ª mão/.test(game.stage)){
    const cup=allCupEditions().find(c=>c.label===game.label);
    if(!cup||cup.champion==null||cup.champion===winner)return {team:winner,loser,label:game.label,kind:'cup'};
    return null;
  }
  const group=leagues.indexOf(game.label);
  if(group>=0&&[game.home,game.away].includes(state.team)){
    const pending=teamCalendar().some(g=>g.label===game.label&&!isPlayed(g));
    if(pending)return null;
    const leader=table(group)[0];
    if(leader&&leader.j>0&&[game.home,game.away].includes(leader.id))
      return {team:leader.id,loser:leader.id===game.home?game.away:game.home,label:game.label,kind:'league'};
  }
  return null;
}
function trophyBanner(game){
  const t=trophyFor(game);
  if(!t)return '';
  const mine=t.team===state.team;
  return '<section class="panel trophy-banner'+(mine?' mine':'')+'">'+crestBadge(t.team,64)+
    '<div><span class="trophy-tag">'+(mine?'Campeões!':'Final perdida')+'</span>'+
    '<h2>'+esc(club(t.team))+' conquista '+(t.kind==='league'?'o ':'a ')+esc(t.label)+'</h2>'+
    '<p>'+(mine?'O troféu é teu. A conquista fica registada no histórico da carreira e os adeptos estão em festa.':'Desta vez não deu. '+esc(club(t.team))+' levantou o troféu.')+'</p></div>'+
    '<svg class="trophy-cup" viewBox="0 0 64 64" aria-hidden="true"><path d="M18 8h28v10c0 10-6 17-14 17S18 28 18 18z" fill="#ffd56e"/>'+
    '<path d="M18 12H9c0 9 5 14 11 14M46 12h9c0 9-5 14-11 14" fill="none" stroke="#ffd56e" stroke-width="3.5"/>'+
    '<rect x="29" y="34" width="6" height="10" fill="#e8b93e"/><rect x="21" y="44" width="22" height="6" rx="2" fill="#ffd56e"/><rect x="17" y="50" width="30" height="6" rx="2" fill="#e8b93e"/></svg></section>';
}
function seasonTrophies(){
  const won=allCupEditions().filter(c=>c.champion!=null&&clubs[c.champion]);
  if(!won.length)return '';
  return '<div class="season-trophies"><small>Troféus da época</small>'+won.map(c=>'<div class="trophy-line'+(c.champion===state.team?' mine':'')+'"><span>'+esc(c.label)+'</span>'+
    '<strong>'+crestBadge(c.champion,20)+esc(club(c.champion))+'</strong></div>').join('')+'</div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.38 · Troféus ===== */
.trophy-banner{display:flex;align-items:center;gap:20px;border:1px solid #ffd56e;background:linear-gradient(120deg,rgb(255 213 110 / .18),var(--card) 60%);box-shadow:0 0 0 1px #ffd56e55,0 18px 40px -22px #000}
.trophy-banner h2{margin:.2rem 0 .3rem;font-size:clamp(1.3rem,2.4vw,1.9rem)}
.trophy-banner p{margin:0;color:var(--muted)}
.trophy-banner>div{flex:1;min-width:0}
.trophy-tag{font-size:.8rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#ffd56e}
.trophy-banner:not(.mine){border-color:var(--line-strong);background:var(--card);box-shadow:none}
.trophy-banner:not(.mine) .trophy-tag{color:var(--muted)}
.trophy-cup{width:64px;height:64px;flex:none;filter:drop-shadow(0 6px 12px #0009)}
.trophy-banner:not(.mine) .trophy-cup{opacity:.35}
.season-trophies{display:grid;gap:6px;margin:0 0 12px;padding:10px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.season-trophies>small{font-size:.72rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.trophy-line{display:flex;justify-content:space-between;gap:10px;align-items:center;font-size:.88rem}
.trophy-line strong{display:flex;align-items:center;gap:6px}
.trophy-line.mine strong{color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.37", "Versão 3.38")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
