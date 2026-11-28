"""V3.73 · Jogadas de golo mais ricas: tipos de jogada com atributos próprios, guarda-redes que aprende o teu lado
preferido, cansaço/concentração no fim das partes e ressaltos (recargas)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V3.73 · Jogadas de golo =====
const CHANCE_KINDS={
  umcontraum:{w:34,base:.70,title:'1 contra 1',text:'O atacante isola-se frente ao guarda-redes. Conta o drible e a finalização contra o 1 contra 1 e os reflexos.'},
  longe:{w:24,base:.55,title:'Remate de meia distância',text:'Remate de fora da área. Conta a força do remate contra a colocação do guarda-redes.'},
  desvio:{w:20,base:.63,title:'Desvio à boca da baliza',text:'Passe tenso para um desvio. Conta a antecipação do atacante contra os reflexos do guarda-redes.'},
  combinacao:{w:22,base:.67,title:'Jogada combinada',text:'Tabela rápida dentro da área. Conta o passe e a finalização contra a colocação do guarda-redes.'},
  recarga:{w:0,base:.72,title:'Recarga!',text:'A bola ficou solta depois da defesa. Conta a finalização contra o jogo de joelheiras do guarda-redes.'}
};
function pickKind(){let r=Math.random()*100;for(const [k,v] of Object.entries(CHANCE_KINDS)){r-=v.w;if(r<=0)return k;}return 'umcontraum';}
makeChance=(prev=>function(side,scorer,keeper,assist=null,buildUp=null){
  const c=prev(side,scorer,keeper,assist,buildUp);
  c.kind=c.kind??pickKind();
  c.title=CHANCE_KINDS[c.kind].title;
  const live=state.match;
  if(live){
    const team=side==='a'?live.home:live.away;
    if(team===state.team){
      // o guarda-redes adversário aprende o teu lado preferido
      const log=live.aimLog??[0,0,0],tot=log[0]+log[1]+log[2];
      if(tot>=3){const fav=log.indexOf(Math.max(...log)),share=log[fav]/tot;if(share>.45&&Math.random()<share*.7){c.zone=fav;c.learned=true;}}
    }
  }
  return c;
})(makeChance);
chancePanel=(prev=>function(chance){
  if(!chance.kind){chance.kind=pickKind();chance.title=CHANCE_KINDS[chance.kind].title;}
  const html=prev(chance),k=CHANCE_KINDS[chance.kind];
  const extra='<p class="chance-kind"><b>'+esc(k.title)+'</b> · '+esc(k.text)+(chance.learned===undefined&&state.match?.aimLog&&Math.max(...state.match.aimLog)>=3?' <span class="muted">O guarda-redes já reparou para onde costumas rematar.</span>':'')+'</p>';
  return html.replace('</div><div class="duel-cards">','</div>'+extra+'<div class="duel-cards">');
})(chancePanel);
function resolveChance(zone,quiet=false){
  if(state.match?.et?.pending||state.match?.so?.pending)return tieShot(zone);
  const live=state.match,chance=live?.pendingChance;
  if(!chance||live.pendingDirect||![-1,0,1,2].includes(zone))return;
  const team=chance.side==='a'?live.home:live.away;
  const shooter=state.players[chance.shooter],keeper=state.players[chance.keeper];
  const attacking=team===state.team;
  const kind=chance.kind??'umcontraum',K=CHANCE_KINDS[kind];
  const s=skillValues(shooter),g=skillValues(keeper);
  const knees=attrOf(keeper,'Jogo de joelheiras',g.reflexes),conc=attrOf(keeper,'Concentração',10);
  const atk={umcontraum:average([s.finishing,s.movement]),longe:s.shooting,desvio:average([s.movement,s.finishing]),combinacao:average([s.passing,s.finishing]),recarga:s.finishing}[kind];
  const def={umcontraum:average([g.oneOnOne,g.reflexes]),longe:g.positioning,desvio:g.reflexes,combinacao:g.positioning,recarga:average([knees,g.reflexes])}[kind];
  let quality=(atk-def)*.028+(shooter.fitness-keeper.fitness)*.0018;
  // fim de cada parte e prolongamento: cansaço e concentração do guarda-redes contam mais
  const late=live.et||(live.minute%25)>=20;
  if(late)quality+=(10-conc)*.008+(100-keeper.fitness)*.0025;
  const positioning=zone===-1?0:attacking?(zone===chance.zone?-.36:.16):(zone===chance.zone?-.43:.2);
  const goal=chance.roll<Math.max(.06,Math.min(.94,K.base+quality+positioning));
  if(attacking&&zone>=0){live.aimLog??=[0,0,0];live.aimLog[zone]++;}
  live.pendingChance=null;
  if(goal)recordOpenGoal(live,chance.side,shooter,state.players[chance.assist],chance.buildUp);
  else{
    recordSave(live,chance.side,shooter,keeper,chance.buildUp);
    // ressalto: a bola pode ficar solta para uma recarga
    if(!quiet&&kind!=='recarga'&&Math.random()<Math.max(.08,.18+(10-g.reflexes)*.012)){
      const mates=activeFive(live,team).map(id=>state.players[id]).filter(p=>p&&p.role!=='GR');
      const taker=mates[Math.floor(Math.random()*mates.length)]??shooter;
      const rb=makeChance(chance.side,taker,keeper,null,chance.buildUp);
      rb.kind='recarga';rb.title=CHANCE_KINDS.recarga.title;
      live.pendingChance=rb;
    }
  }
  if(live.disciplineDue){live.disciplineDue=false;playMinuteDiscipline(live);}
  if(!quiet)resumeMatch(goal?'Golo!':live.pendingChance?'Defesa! A bola fica solta — recarga!':'Defesa do guarda-redes.');
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.73 ===== */
.chance-kind{margin:6px 0 10px;padding:8px 12px;border-radius:10px;background:#ffd56e14;border-left:3px solid #ffd56e;font-size:.86rem}
.chance-kind b{color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
