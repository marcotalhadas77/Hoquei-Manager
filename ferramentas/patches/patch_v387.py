"""V3.87 · Recintos neutros ao acaso: competições portuguesas num pavilhão português, espanholas num espanhol,
francesas num francês, europeias num pavilhão europeu (um por edição). A expectativa mostra «Neutro» nesses jogos."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# expectativa dos adeptos: recinto neutro primeiro, sem vantagem de casa, com espectadores previstos
once("const diff=clubStarValue(state.team)-clubStarValue(opp)+(home?.4:-.3)+form;",
     "const diff=clubStarValue(state.team)-clubStarValue(opp)+(next.neutral?0:home?.4:-.3)+form;", "diff")
once("let att='';if(home){try{const e=gameEconomics(next);",
     "let att='';if(home||next.neutral){try{const e=gameEconomics(next);", "att")
once("<b>'+(home?'Casa':next.neutral?'Neutro':'Fora')+'</b><small>Local</small>",
     "<b>'+(next.neutral?'Neutro':home?'Casa':'Fora')+'</b><small>Local</small>", "local")

JS = r"""
// ===== V3.87 · Recintos neutros ao acaso =====
function nvRegion(label){
  const es=countries.indexOf('Espanha'),fr=countries.indexOf('França');
  try{if(label===openingCupRules[2].label)return {country:es};}catch{}
  try{if(openingCupRules.some(r=>r.label===label))return {country:0};}catch{}
  try{if(label===portugueseCup.label)return {country:0};}catch{}
  try{if(label===spanishCup.label)return {country:es};}catch{}
  try{if(label===frenchCup.label)return {country:fr};}catch{}
  try{if(typeof countryCups==='function')for(const i of [0,es,fr])if(countryCups(i).some(x=>x.rule.label===label))return {country:i};}catch{}
  if(cups.includes(label)||/WSE|Europe|Champions/i.test(label))return {europe:true};
  return null;
}
function nvPick(label){
  const reg=nvRegion(label);if(!reg||!state)return null;
  const map=state.neutralVenues??={},key=label+'|'+state.year;
  if(map[key]!=null&&clubArenas.has(map[key]))return map[key];
  const pool=clubs.filter(c=>!parentOf.has(c.id)&&clubArenas.get(c.id)?.name&&travelLocations.has(c.id)&&
    (reg.europe?clubContinent(c.country)==='Europa':c.country===reg.country));
  if(!pool.length)return null;
  // pavilhões maiores têm mais hipóteses
  const w=c=>Math.max(300,clubArenas.get(c.id).capacity??500);
  let r=Math.random()*pool.reduce((s,c)=>s+w(c),0),pick=pool[0];
  for(const c of pool){r-=w(c);if(r<=0){pick=c;break;}}
  map[key]=pick.id;
  const keys=Object.keys(map);if(keys.length>40)for(const k of keys.slice(0,keys.length-40))delete map[k];
  return pick.id;
}
function nvVenue(id){const arena=clubArenas.get(id),loc=travelLocations.get(id);return {...loc,name:arena?.name??null,capacity:arena?.capacity??null,hostClub:id};}
openingVenue=(prev=>function(cup){
  if(cup?.host!=null)return prev(cup);
  const id=nvPick(cup.label);
  return id!=null?nvVenue(id):prev(cup);
})(openingVenue);
gameVenue=(prev=>function(game){
  if(game?.neutral&&game.openingDay===undefined&&!game.friendly){
    const id=nvPick(game.label);
    if(id!=null)return nvVenue(id);
  }
  return prev(game);
})(gameVenue);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
