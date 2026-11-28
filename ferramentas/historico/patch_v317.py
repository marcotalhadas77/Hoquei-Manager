import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ---------- 1. Oportunidades: duelo + mira em movimento ----------
m = re.search(r"function chancePanel\(chance\)\{.*?\n\}\n", html, re.S)
if not m: raise SystemExit("chancePanel")
html = html[:m.start()] + r"""function chancePanel(chance){
  const live=state.match,attackTeam=chance.side==='a'?live.home:live.away,defendTeam=attackTeam===live.home?live.away:live.home;
  const attacking=attackTeam===state.team;
  const shooter=state.players[chance.shooter],keeper=state.players[chance.keeper];
  const sk=skillValues(shooter),gk=skillValues(keeper);
  const title=attacking?'Oportunidade de golo':'Remate adversário';
  const read=attacking?esc(keeper.name)+' está a fechar '+['a esquerda','o centro','a direita'][chance.cue]+'. Procura o outro lado.':
    esc(shooter.name)+' prepara o remate para '+['a esquerda','o centro','a direita'][chance.cue]+'. Antecipa o lado.';
  return '<section class="panel chance-panel chance-duel" aria-label="'+title+'">'+
    '<div class="duel-head"><h2 tabindex="-1" id="chanceTitle">'+title+'</h2><span class="duel-read"><b>Leitura do lance</b> '+read+'</span></div>'+
    '<div class="duel-cards">'+duelCard(shooter,attackTeam,'Rematador','Finalização',Math.round(average([sk.finishing,sk.shooting])))+
    '<span class="duel-vs">VS</span>'+duelCard(keeper,defendTeam,'Guarda-redes','Reflexos e 1x1',Math.round(average([gk.reflexes,gk.oneOnOne])))+'</div>'+
    '<div class="aim-stage"><div class="chance-goal has-keeper aim-goal '+(attacking?'attack':'defend')+'">'+
    '<div class="rink-goal-frame" aria-hidden="true"></div><img class="chance-keeper '+(attacking?'lane-'+chance.cue:'lane-1 defense-keeper')+
    '" src="'+(attacking?keeperSprite:defenseKeeperSprite)+'" alt="" draggable="false">'+
    goalZones.map((zone,i)=>'<span class="chance-zone'+(i===chance.cue?' marked':'')+'" aria-hidden="true">'+zone+'</span>').join('')+
    '<span class="aim-marker" aria-hidden="true"></span></div>'+
    '<div class="aim-side"><button class="primary aim-fire" data-act="chance-aim">'+(attacking?'Rematar!':'Mergulhar!')+'</button>'+
    '<p>'+(attacking?'A mira anda de poste a poste. Carrega quando estiver no lado que o guarda-redes deixou livre.':
      'A luva anda de poste a poste. Carrega quando estiver no lado para onde o remate vai sair.')+'</p>'+
    '<div class="aim-direct"><small>Ou escolhe diretamente</small><div>'+goalZones.map((zone,i)=>'<button data-act="chance-shot" data-id="'+i+'">'+zone+'</button>').join('')+'</div>'+
    '<button data-act="chance-auto">Deixar o jogador decidir</button></div></div></div></section>';
}
function duelCard(p,team,role,skillLabel,skill){
  return '<div class="duel-card">'+crestBadge(team,40)+'<div><small>'+role+' · '+esc(club(team))+'</small><strong>'+esc(p.name)+'</strong>'+
    '<div class="duel-skill"><span>'+skillLabel+'</span><b>'+skill+'/20</b></div><div class="energy"><span style="width:'+Math.min(100,skill*5)+'%"></span></div></div></div>';
}
""" + html[m.end():]
once("    case 'chance-auto':resolveChance(-1);break;",
     "    case 'chance-auto':resolveChance(-1);break;\n"
     "    case 'chance-aim':{\n"
     "      const goal=document.querySelector('.aim-goal'),marker=goal?.querySelector('.aim-marker');\n"
     "      if(!goal||!marker)break;\n"
     "      const g=goal.getBoundingClientRect(),m=marker.getBoundingClientRect(),x=(m.left+m.width/2-g.left)/g.width;\n"
     "      resolveChance(x<1/3?0:x<2/3?1:2);break;\n"
     "    }\n"
     "    case 'direct-taker':chooseDirect(id);break;", "aim-handler")

# ---------- 2. Livre direto: escolher o marcador em cartões ----------
m = re.search(r"  const directPanel=live\.pendingDirect\?.*?Marcar livre direto</button></div></section>':'';\n", html, re.S)
if not m: raise SystemExit("directPanel")
html = html[:m.start()] + r"""  const directPanel=live.pendingDirect?(()=>{
    const rival=live.home===state.team?live.away:live.home,stop=skillValues(keeper).directStops,best=bestTaker(candidates);
    return '<section class="panel direct-duel" aria-live="polite"><div class="duel-head"><h2>Livre direto para a tua equipa</h2>'+
      (['blue','red'].includes(live.pendingDirectReason)?'<span class="duel-read"><b>'+cardLabels[live.pendingDirectReason]+'</b> ao adversário</span>':'')+'</div>'+
      '<div class="direct-layout"><div class="duel-card keeper-card">'+crestBadge(rival,48)+'<div><small>Guarda-redes · '+esc(club(rival))+'</small><strong>'+esc(keeper.name)+'</strong>'+
      '<div class="duel-skill"><span>Defesa de livres diretos</span><b>'+stop+'/20</b></div><div class="energy"><span style="width:'+stop*5+'%"></span></div></div></div>'+
      '<div class="taker-grid">'+candidates.map(p=>{
        const v=scale20(p.directFreeHit),edge=v-stop;
        const tag=edge>=3?['good','Vantagem clara']:edge>=1?['good','Vantagem']:edge>-1?['even','Equilibrado']:['bad','Desvantagem'];
        return '<button class="taker-card'+(p===best?' best':'')+'" data-act="direct-taker" data-id="'+p.id+'"><span class="taker-top"><strong>'+esc(p.name)+'</strong>'+
          (p===best?'<span class="train-chip">Recomendado</span>':'')+'</span><small>'+roles[p.role]+' · '+Math.round(p.fitness)+'% de energia</small>'+
          '<span class="duel-skill"><span>Livres diretos</span><b>'+v+'/20</b></span><span class="energy"><span style="width:'+v*5+'%"></span></span>'+
          '<span class="edge '+tag[0]+'">'+tag[1]+'</span></button>';
      }).join('')+'</div></div><p><small>Carrega no jogador que vai bater o livre direto.</small></p></section>';
  })():'';
""" + html[m.end():]

# ---------- 3. A tua equipa: cartões de jogador ----------
once("""      return '<div class="fixture"><label class="match-player"><span>'+esc(p.name)+' · '+playerStatus(p)+(isExpelled(live,id)?' · Expulso':isSuspended(live,id)?' · Suspenso':i===0&&extraSkater(live)?' · Fora da pista':'')+'</span><select data-sub="'+i+'" '+(!candidates.length||live.pendingChance||isSuspended(live,id)?'disabled':'')+'>'+option('','Substituir…','')+candidates.map(q=>option(q.id,q.name+' · '+playerStatus(q))).join('')+'</select></label></div>';""",
     """      const flag=isExpelled(live,id)?'Expulso':isSuspended(live,id)?'Suspenso':i===0&&extraSkater(live)?'Fora da pista':'';
      return '<div class="court-card'+(captainInPlay(live)?.id===id?' captain':'')+(flag?' flagged':'')+'"><div class="court-top"><span class="role-pill">'+roles[p.role]+'</span>'+
        (captainInPlay(live)?.id===id?'<span class="cap-badge" title="Capitão">C</span>':'')+'</div><strong>'+esc(p.name)+'</strong>'+
        '<small>'+Math.round(p.fitness)+'% de energia'+(returningOn(p,healthDay())?' · Regresso gradual':'')+(flag?' · '+flag:'')+'</small>'+energyBar(p.fitness)+
        '<label class="match-player"><span>Substituir</span><select data-sub="'+i+'" '+(!candidates.length||live.pendingChance||isSuspended(live,id)?'disabled':'')+'>'+
        option('','Escolher suplente…','')+candidates.map(q=>option(q.id,q.name+' · '+playerStatus(q))).join('')+'</select></label></div>';""", "court-card")
once("""  const available=bench.length?'<div class="scroll"><table><thead><tr><th>Atleta</th><th>Posição</th><th>Energia</th></tr></thead><tbody>'+
    bench.map(p=>'<tr><td>'+esc(p.name)+'</td><td>'+roles[p.role]+'</td><td>'+Math.round(p.fitness)+'%</td></tr>').join('')+
    '</tbody></table></div>':'<p>Sem atletas disponíveis para substituir.</p>';""",
     """  const available=bench.length?'<div class="bench-list">'+bench.map(p=>'<div class="bench-card"><div><strong>'+esc(p.name)+'</strong><small>'+roles[p.role]+'</small></div>'+
    '<b>'+Math.round(p.fitness)+'%</b>'+energyBar(p.fitness)+'</div>').join('')+'</div>':'<p>Sem atletas disponíveis para substituir.</p>';""", "bench")

# ---------- 4. Adversário e jogada a jogada ----------
once("activeMatchPanel==='opponent'?'<section class=\"panel\">'+opponentLineup(live)+'</section>':",
     "activeMatchPanel==='opponent'?'<section class=\"panel opp-panel\">'+opponentHeader(live)+opponentLineup(live)+'</section>':", "opponent")
once("'<section class=\"panel match-feed\"><h2>Jogada a jogada</h2>'+matchEvents(live)+'</section>'",
     "'<section class=\"panel match-feed\"><h2>Jogada a jogada <small>· o lance mais recente aparece primeiro</small></h2><div class=\"feed-list\">'+matchEvents(live)+'</div></section>'", "feed")

JS = r"""
// ===== V3.17 · Painel do adversário no jogo ao vivo =====
function opponentHeader(live){
  const rival=live.home===state.team?live.away:live.home,profile=opponentProfile(rival);
  const mode=opponentAdjustments?.[live.opponentMode]?.label;
  return '<div class="opp-head">'+crestBadge(rival,56)+'<div><small>Adversário</small><h2>'+esc(club(rival))+'</h2>'+
    '<p><strong>'+esc(profile.label)+'</strong> · '+esc(profile.hint)+'</p>'+(mode?'<span class="train-chip">Neste momento: '+esc(mode)+'</span>':'')+'</div></div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.17 · Oportunidades, livres diretos e separadores do jogo ===== */
.duel-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.duel-head h2{margin:0}
.duel-read{font-size:.95rem;color:var(--ink)}
.duel-read b{color:#ffd56e;margin-right:6px}
.duel-cards{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:12px;align-items:center;margin-bottom:14px}
.duel-vs{font-weight:800;font-size:1.3rem;color:#ffd56e;letter-spacing:.1em}
.duel-card{display:flex;gap:12px;align-items:center;padding:12px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong);min-width:0}
.duel-card>div{display:grid;gap:3px;min-width:0;flex:1}
.duel-card strong{font-size:1.1rem;overflow-wrap:anywhere}
.duel-skill{display:flex;justify-content:space-between;gap:8px;font-size:.85rem;color:var(--muted)}
.duel-skill b{color:var(--ink)}
.aim-stage{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:20px;align-items:center}
.aim-goal{position:relative;margin:0;width:100%}
.aim-goal .chance-zone{cursor:default}
.aim-marker{position:absolute;z-index:3;top:34%;left:8%;width:30px;height:30px;margin-left:-15px;border-radius:50%;pointer-events:none;
  box-shadow:0 0 0 3px #fff,0 0 0 6px #0008,0 0 18px #ffd56e;background:radial-gradient(circle,#ffd56e 0 4px,transparent 5px);
  animation:aim-sweep 1.5s ease-in-out infinite alternate}
.aim-goal.defend .aim-marker{border-radius:10px 10px 14px 14px;background:#eef1f4;box-shadow:0 0 0 2px #9aa3ad,0 0 18px #8bd8ef}
@keyframes aim-sweep{from{left:8%}to{left:92%}}
.aim-side{display:grid;gap:10px;align-content:center}
.aim-fire{font-size:1.4rem!important;padding:16px 22px!important;letter-spacing:.06em;text-transform:uppercase}
.aim-side p{margin:0;color:var(--muted)}
.aim-direct{display:grid;gap:6px;padding-top:10px;border-top:1px solid var(--line)}
.aim-direct>div{display:flex;gap:6px;flex-wrap:wrap}
.direct-duel{border:1px solid #ffd56e;box-shadow:0 0 0 1px #ffd56e55,0 18px 40px -22px #000;background:linear-gradient(180deg,rgb(255 213 110 / .1),var(--card) 40%)}
.direct-duel h2{color:#ffd56e}
.direct-layout{display:grid;grid-template-columns:minmax(220px,.8fr) minmax(0,2fr);gap:16px;align-items:start}
.taker-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px}
.taker-card{display:grid;gap:5px;text-align:left;padding:12px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong);color:var(--ink)}
.taker-card.best{border-color:#ffd56e;box-shadow:0 0 0 1px #ffd56e66}
.taker-card:hover:not(:disabled){background:var(--club-wash);border-color:var(--club-glow)}
.taker-top{display:flex;justify-content:space-between;gap:6px;align-items:flex-start}
.taker-card .energy{display:block}
.edge{justify-self:start;font-size:.75rem;font-weight:800;padding:2px 8px;border-radius:99px}
.edge.good{background:rgb(47 154 93 / .22);color:#82dcb0}.edge.even{background:#ffffff14;color:var(--muted)}.edge.bad{background:rgb(210 68 59 / .22);color:#ff9caa}
.live-team-panel .grid{grid-template-columns:minmax(0,2.2fr) minmax(0,1fr)!important}
.live-team-panel .grid>div:first-child{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px;align-content:start}
.court-card{display:grid;gap:6px;padding:12px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong)}
.court-card.captain{border-color:color-mix(in srgb,var(--club) 60%,var(--line))}
.court-card.flagged{opacity:.6}
.court-top{display:flex;justify-content:space-between;align-items:center}
.role-pill{font-size:.72rem;font-weight:800;padding:2px 8px;border-radius:99px;background:#ffffff14;text-transform:uppercase;letter-spacing:.04em}
.cap-badge{display:grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--club);color:var(--club-ink);font-weight:800;font-size:.75rem}
.court-card strong{font-size:1.02rem;line-height:1.2}
.court-card .match-player{display:grid;gap:4px;font-size:.78rem;color:var(--muted)}
.court-card select{width:100%}
.bench-list{display:grid;gap:8px}
.bench-card{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;align-items:center;padding:10px 12px;border-radius:10px;background:var(--bg);border:1px solid var(--line)}
.bench-card strong{display:block}
.bench-card small{color:var(--muted)}
.bench-card .energy{grid-column:1/-1}
.match-tactics .tactical-grid>.fixture{padding:12px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong)}
.match-tactics .tactical-grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))!important;gap:10px}
.opp-head{display:flex;gap:16px;align-items:center;padding-bottom:14px;margin-bottom:12px;border-bottom:1px solid var(--line)}
.opp-head h2{margin:0;font-size:1.5rem}
.opp-head p{margin:.2rem 0 .4rem}
.feed-list{display:flex;flex-direction:column-reverse}
.match-feed h2 small{font-size:.8rem;font-weight:500}
@media(max-width:900px){.aim-stage,.direct-layout,.live-team-panel .grid{grid-template-columns:minmax(0,1fr)!important}.duel-cards{grid-template-columns:minmax(0,1fr)}.duel-vs{justify-self:center}}
@media(prefers-reduced-motion:reduce){.aim-marker{animation:none;left:50%}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.16", "Versão 3.17")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
