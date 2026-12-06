# -*- coding: utf-8 -*-
"""V5.81 · correções da análise ao jogo todo (pedido do utilizador: «Sim, corrige os 3»)

1) Página da Harvest National League (Suíça): depois do play-out a página cortava-se a meio
   (o play-out guarda quem desce como um só clube e o quadro esperava uma lista) e dizia
   «Descem à Serie B». Agora aceita um clube ou uma lista e diz «Desce à NLB» na Suíça.
2) Eliminatórias a um só jogo (Pan-Americano, Coppa Italia, Coupe de France, Continental Cup,
   Final Eight da Liga dos Campeões, Final Four da WSE Cup, jogos dos play-offs…): um empate ia
   direto a penáltis. Agora, como nas regras, há prolongamento (2×5 min) e só depois penáltis —
   ao vivo e nos jogos simulados. As eliminatórias a duas mãos e as provas que já tinham
   prolongamento (Taça de Portugal, Alemanha, Suíça) ficam como estavam.
3) Fases de grupos das provas num só sítio (Pan-Americano, Sul-Americano, Copa do Brasil,
   Colômbia, México, Tom Osborne): o grupo aparecia repetido («Grupo B · Grupo B · J1»);
   passa a «… · Grupo B · Jornada 1». Gravações antigas acertadas ao abrir.
"""
import sys, pathlib

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] esperava 1 ocorrência, encontrei {n}")
    html = html.replace(old, new)


# --- 1) quadro do play-out: um clube ou uma lista; texto pelo país ---
once("""    o.down?'<div class="comp-champ"><span>Descem à Serie B · <strong>'+esc(o.down.map(id=>club(id)).join(' e '))+'</strong></span></div>':'';""",
     """    o.down!=null?(()=>{const L=[].concat(o.down);return '<div class="comp-champ"><span>'+(L.length>1?'Descem':'Desce')+' à '+(k==='hpt'?'NLB':'Serie B')+' · <strong>'+esc(L.map(id=>club(id)).join(' e '))+'</strong></span></div>';})():'';""",
     "down")

JS = r"""
// ===== V5.81 · prolongamento nas eliminatórias a um jogo; play-out da Suíça; nomes das fases de grupos =====
// --- 2) eliminatória a um só jogo empatada: prolongamento antes dos penáltis ---
tieRules=(prev=>function(live){
  const r=prev(live);
  if(r&&r.pens&&!r.extra&&!r.first)return {...r,extra:true};
  return r;
})(tieRules);
applyShootout=(prev=>function(game,live){
  try{
    if(game&&!game.aggregate&&!game.extraTime&&!game.penaltyScore&&game.a===game.b&&(!live||live.et)){
      const e=live?[live.et.a??0,live.et.b??0]:[poisson(.6),poisson(.6)];
      game.extraTime=e;
      if(e[0]!==e[1]){game.penalties=false;game.winner=e[0]>e[1]?game.home:game.away;return;}
    }
  }catch(e){console.error(e);}
  return prev(game,live);
})(applyShootout);
// --- 3) fases de grupos: sem o grupo repetido no nome da fase ---
function x81Stage(label,stage,r){
  if(typeof label!=='string'||typeof stage!=='string')return stage;
  const last=label.split(' · ').pop(),m=stage.match(/^(.+?) · J(\d+)$/);
  if(m&&m[1]===last)return 'Jornada '+(r??Number(m[2]));
  return stage;
}
it59MLFix=(prev=>function(k,o,r){
  const out=prev(k,o,r);
  for(const f of out)f.stage=x81Stage(f.label??IT59_LBL[k],f.stage,r+1);
  return out;
})(it59MLFix);
function x81Fix(s){
  for(const o of Object.values(s?.it59??{}))for(const g of o?.games??[])if(g&&g.stage)g.stage=x81Stage(g.label,g.stage);
  for(const g of s?.playedMatches??[])if(g&&g.stage)g.stage=x81Stage(g.label,g.stage);
}
validate=(prev=>function(s,...a){
  try{x81Fix(s);}catch(e){console.error(e);}
  return prev.call(this,s,...a);
})(validate);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.81 aplicado: prolongamento nas eliminatórias a um jogo, play-out da Suíça, nomes das fases de grupos")
