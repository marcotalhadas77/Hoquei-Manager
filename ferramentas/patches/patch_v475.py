"""V4.75 · Bolas paradas com os números reais (pedido do utilizador; listas do hoqueipatins.pt 2025/26, Placard + 2.ª + 3.ª,
218 guarda-redes: livres diretos 389 golos em 1 433 = 27%, penáltis 524 em 1 634 = 32%, bolas paradas ≈ 10% dos golos;
especialistas raramente passam dos 50%, os melhores guarda-redes defendem 82–87%).
- Livres diretos (`directScores`): antes 42% + 6,5% por ponto de diferença (55% para o melhor marcador do Placard contra o
  guarda-redes titular); agora `BP.ldBase` + 4% por ponto (6%…60%) → média real.
- Penáltis durante o jogo (novidade; antes só havia no desempate): faltas dentro da área / sobre jogador isolado.
  No teu jogo ao vivo (`bpPenalty`, `BP_LIVE_PEN` por equipa e por jogo) do ponto dos 5,4 m, sem decisão tua; marcados
  como «grande penalidade» no relato, na pista e nas estatísticas («Livres diretos e penáltis»). Nos jogos simulados
  entram como bolas paradas a mais (`BP_AI_PEN`). Eficácia `BP.penBase` + 4% por ponto.
- Cartão azul só dá livre direto quando a falta trava um jogador que seguia isolado (regra indicada pelo utilizador; nos
  vídeos: «não é só cartão azul»). No teu jogo ao vivo isto nasce do próprio lance: num contra-ataque perigoso
  (`action.via.c`), 9% das vezes (`BP_ISO_FOUL`) o defesa derruba o atacante isolado → azul + livre direto, com o nome dele
  no relato; os azuis das outras faltas (`drawFoul`) já não dão livre (`e.isolado`). Vermelho continua a dar livre. Nos jogos
  simulados (sem lances) `bpThin`: 25% dos azuis.
- Afinação (1 600 jogos do Placard simulados): `PL_GOAL` .59 → .61; 7,33 golos por jogo (real 7,33), 14% empates, 55% casa,
  3,5 bolas paradas por jogo com 28% de eficácia (≈ 13% dos golos; real ≈ 10%)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("const directCount=Math.max(0,Math.floor(against/5)-1)+discipline.blue+discipline.red;",
     "const directCount=Math.max(0,Math.floor(against/5)-1)+bpThin(discipline.blue)+discipline.red+poisson(BP_AI_PEN);", "ai-pen")
once("Livres diretos (marcados/batidos)", "Livres diretos e penáltis (marcados/batidos)", "label")

JS = r"""
// ===== V4.75 · Bolas paradas com os números reais =====
var BP={ldBase:.22,penBase:.27,k:.04,min:.06,max:.6},BP_AI_PEN=.9,BP_LIVE_PEN=.9,BP_CARD_LD=.25;
function bpThin(n){let c=0;for(let i=0;i<n;i++)if(Math.random()<BP_CARD_LD)c++;return c;}
// cartão azul só dá livre direto quando a falta trava um jogador que seguia isolado num lance do jogo (regra do utilizador):
// num contra-ataque perigoso, por vezes o defesa derruba o atacante → azul + livre direto; os outros azuis não dão livre
var BP_ISO_FOUL=.09;let bpIso=null;
awardDirect=(prev=>function(live,defending,reason){
  if(reason==='blue'){const c=live.events.findLast?.(e=>e.type==='card'&&e.color==='blue');if(c&&c.isolado==null){c.isolado=Boolean(bpIso);if(bpIso)c.isoName=bpIso;}if(!bpIso)return;}
  return prev(live,defending,reason);
})(awardDirect);
runMatchAction=(prev=>function(live,action){
  try{if(live&&action?.type==='shot'&&action.via?.c&&!live.et&&!live.so&&Math.random()<BP_ISO_FOUL){
    const def=action.side==='a'?'b':'a';bpIso=action.via.rc||action.via.s||'o atacante';
    try{addCard(live,def,'blue');}finally{bpIso=null;}
    return;}}catch(e){console.error(e);bpIso=null;}
  return prev(live,action);
})(runMatchAction);
playByPlay=(prev=>function(e,index){let t=prev(e,index);try{if(e?.type==='card'&&e.color==='blue'&&e.isolado!=null){
  t=t.replace(/\s*(Cartão azul e livre direto|Azul e livre direto|Livre direto e cartão azul)\./,' Cartão azul.').replace(/O árbitro mostra (o )?azul e assinala livre direto\./,'O árbitro mostra o azul.');
  return t+(e.isolado?' '+(e.isoName?reportName(e.isoName)+' seguia isolado':'Seguia isolado')+': livre direto!':' Não seguia isolado: só cartão azul, sem livre direto.');}}catch{}return t;})(playByPlay);
PL_GOAL=.61; // menos golos de livre direto → bola corrida um pouco mais certeira (7,3 golos por jogo)
let bpPen=false;
directScores=function(player,keeper){
  const difference=Math.min(20,scale20(player.directFreeHit)+activeTraining(player.team).direct)-skillValues(keeper).directStops;
  return Math.random()<Math.max(BP.min,Math.min(BP.max,(bpPen?BP.penBase:BP.ldBase)+BP.k*difference));
};
function bpPenalty(live,side){
  const team=side==='a'?live.home:live.away,def=side==='a'?live.away:live.home;
  const five=activeFive(live,team).map(id=>state.players[id]).filter(Boolean),kid=activeFive(live,def)[0],keeper=state.players[kid];
  if(five.length<2||!keeper)return;
  const taker=bestTaker(five),before=live.events.length;
  bpPen=true;try{takeDirect(live,side,taker,keeper);}finally{bpPen=false;}
  const why=Math.random()<.55?'area':'isolado';
  for(const e of live.events.slice(before))if(e.type==='direct'||(e.type==='goal'&&e.direct)){e.pen=true;e.penWhy=why;if(e.type==='direct'){const r=Math.random();e.style=r<.7?'remate':r<.85?'cueca':'finta';}}
}
queueMinute=(prev=>function(live){
  prev(live);
  try{if(live&&!live.et&&!live.so&&live.minute<matchLength)for(const side of ['a','b'])if(Math.random()<BP_LIVE_PEN/matchLength)bpPenalty(live,side);}catch(e){console.error(e);}
})(queueMinute);
const BP_PEN_TXT={remate:{goal:'remata do ponto dos 5,4 metros, seco e colocado. Golo!',save:'remata do ponto e o guarda-redes faz a defesa!'},
  cueca:{goal:'a bola passa por baixo do guarda-redes — cueca! Golo!',save:'tenta a cueca, mas o guarda-redes fecha as pernas a tempo.'},
  finta:{goal:'arranca do ponto, finta o guarda-redes e encosta. Golo!',save:'tenta a finta, mas o guarda-redes não se deixa enganar.'}};
playByPlay=(prev=>function(e,index){
  try{
    if(e?.pen&&e.type==='direct'){const T=BP_PEN_TXT[e.style]??BP_PEN_TXT.remate;
      const why=e.penWhy==='isolado'?'Derrubado quando seguia isolado: grande penalidade! ':'Falta dentro da área: grande penalidade! ';
      return why+reportName(e.name)+' '+(e.scored?T.goal:T.save+' '+reportName(e.keeper??'')+' trava o penálti.');}
    if(e?.pen&&e.type==='goal'&&e.direct){let c='';try{c=lvGoalCtx(e);}catch{}return 'Golo de grande penalidade de <strong>'+reportName(e.name)+'</strong>! '+c+e.a+'–'+e.b+'.';}
  }catch(err){console.error(err);}
  return prev(e,index);
})(playByPlay);
// pista: o penálti sai do ponto dos 5,4 m
p2Build=(prev=>function(live,e){
  if(!e?.pen||e.type!=='direct')return prev(live,e);
  const L=p2PenLance(live,{team:e.team,name:e.name,keeper:e.keeper,scored:e.scored},e.minute);if(!L)return prev(live,e);
  const sh=L.acts[0].o;
  if(e.style==='cueca')L.acts=[{k:'move',m:[[sh,P2_GX-P2_PEN+.6,10]],d:.5,o:sh},{k:'shot',f:sh,d:.25,low:true}];
  else if(e.style==='finta'){const sd=p2pick([8.4,11.6]);L.acts=[{k:'move',m:[[sh,P2_GX-2.4,10]],d:.6,o:sh},{k:'move',m:[[sh,P2_GX-1.1,sd]],d:.4,o:sh,fake:20-sd},{k:'shot',f:sh,d:.25,near:true}];}
  L.kind='Grande penalidade';L.text=reportName(e.name)+' bate a grande penalidade';
  return L;
})(p2Build);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
