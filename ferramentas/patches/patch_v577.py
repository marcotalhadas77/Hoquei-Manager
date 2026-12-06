"""V5.77 · Correções do teste aos ecrãs de cada país e a um jogo ao vivo de cada formato (pedido do utilizador: «Sim, corrige»).
1. Copa del Rey: os quartos de final jogam-se em dois dias (Final Eight). O jogo só gravava a ronda quando passavam os dois dias,
   mas no fim do 1.º dia apagava a lista dos teus jogos desse dia: se a tua equipa jogava no 1.º dia, o resultado perdia-se e o
   mesmo jogo repetia-se sem fim (o dia nunca avançava). Agora cada jogo destas provas (Taça de Portugal, WSE Champions League,
   WSE Cup, Copa del Rey) é gravado no seu dia e a ronda avança quando todos estão jogados (`ld53CatchUp` refeito); um jogo já
   gravado deixa de te ser oferecido (`ld53Own`, `ld53DueGames`). Gravações apanhadas: o jogo volta a ser jogado uma vez e fica.
2. Fichas dos jogos: os resultados das provas feitas a partir da V5.59 (Coupe de France, Supercoupe, DRIV-Supercup/Pokal, Taça da
   Suíça, Superliga e Clausura/Apertura da Argentina, provas do Japão, Colômbia, play-offs de Itália/Suíça/Alemanha…) pareciam
   clicáveis mas a ficha não abria: `gsAll` passa a incluir os jogos de `state.it59` (e, por segurança, play-offs do Placard,
   da OK Liga e eliminatórias de subida de Espanha).
3. Jogos no Natal: as datas reais de 2026 passam para os anos seguintes no mesmo dia da semana e com o tempo calhavam a 24/25/12
   (em 2030: OK Liga a 24/12, Serie A1 a 25/12). Nas épocas seguintes, um jogo que caia a 24, 25 ou 26/12 passa para 27/12 e a
   31/12 ou 01/01 passa para 02/01 (`x77Move`; se isso o puser depois da jornada seguinte, vai para a véspera, 23/12 ou 30/12).
   Vale para as ligas (`ld52Dates`), Taça de Portugal/Europa/Copa del Rey (`ld53Day`) e provas do motor IT59 (`it59FixDay`).
4. Textos: notícia da conferência de antevisão com o artigo certo («com a ACD Vila Boa do Bispo», `r40Art`); palestra no fim de
   um jogo que não é do campeonato (taças, play-offs, particulares) sem frases sobre pontos («Três pontos…»)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

once("text:'Conferência de imprensa de antevisão do jogo '+when+' com o '+club(opp)+'. Os jornalistas",
     "text:'Conferência de imprensa de antevisão do jogo '+when+' com '+r40Art(opp)+'. Os jornalistas",
     'artigo-conferencia')

JS = r"""
// ===== V5.77 · Copa del Rey em dois dias; fichas das provas novas; jogos fora do Natal; textos =====
// --- 1) cada jogo das provas com data (Taça de Portugal, Europa, Copa del Rey) gravado no seu dia ---
function ld77Done(cup,f){return (cup?.games??[]).some(g=>compareCupGame(g,f));}
ld53CatchUp=function(day){
  const L=ld53S(),me=ld52Me();let n=0;
  try{esp55Draw();}catch(e){console.error(e);}
  for(const c of LD53){
    const cup=c.cup();if(!cup)continue;
    if(L.cs[c.k]===undefined)L.cs[c.k]=c.slots.filter(s=>{const fx=cup.schedule.filter(g=>g.slot===s);return fx.length&&fx.every(f=>ld77Done(cup,f));}).length;
    for(let guard=0;guard<12;guard++){
      const i=L.cs[c.k]??0;if(i>=c.slots.length)break;
      const slot=c.slots[i],fx=cup.schedule.filter(g=>g.slot===slot);
      if(c.adv&&!fx.length)break;
      if(!fx.length&&ld53Day({label:c.label,slot})>day)break;
      for(const f of fx){
        if(ld77Done(cup,f)||ld53Day(f)>day)continue;
        if(me!=null&&(f.home===me||f.away===me)&&!(state.playedMatches??[]).some(m=>compareCupGame(m,f)))continue;
        const game=play(f.home,f.away,f.label,f.round,f.knockout,f);
        cup.games.push(game);
        if([game.home,game.away].includes(state.team))state.latest.push(game);
      }
      if(!fx.every(f=>ld77Done(cup,f)))break;
      const games=fx.map(f=>cup.games.find(g=>compareCupGame(g,f)));
      if(c.adv)c.adv(cup,slot,fx,games);else if(c.k==='por')ld53PorAdvance(cup,slot,fx);else advanceClubCup(cup,clubCupRules[c.idx],slot);
      L.cs[c.k]=i+1;n++;
    }
  }
  return n;
};
function ld77Open(f){try{const cup=ld53Comp(f)?.cup();return !cup||!ld77Done(cup,f);}catch(e){return true;}}
ld53Own=(prev=>function(){return prev().filter(ld77Open);})(ld53Own);
ld53DueGames=(prev=>function(...a){return prev(...a).filter(ld77Open);})(ld53DueGames);
// --- 2) fichas dos jogos das provas do motor IT59 e dos play-offs ---
gsAll=(prev=>function(){
  const out=prev();
  try{
    for(const o of Object.values(state.it59??{}))out.push(...(o?.games??[]));
    out.push(...(state.po54?.games??[]));
    for(const o of Object.values(state.pl55??{}))out.push(...(o?.games??[]));
    for(const k of ['P','B'])out.push(...(state.es56?.[k]?.games??[]));
  }catch(e){console.error(e);}
  return out;
})(gsAll);
// --- 3) nas épocas seguintes nenhum jogo a 24, 25, 26 ou 31/12 nem a 01/01 ---
function x77Hol(t){const d=new Date(t),m=d.getUTCMonth(),dd=d.getUTCDate();return (m===11&&(dd===24||dd===25||dd===26||dd===31))||(m===0&&dd===1);}
function x77Move(t,back){if(t==null||!x77Hol(t))return t;let x=t;while(x77Hol(x))x+=(back?-1:1)*DAY52;return x;}
ld52Dates=(prev=>function(g,year=state.year){
  const v=prev(g,year);
  if(year===LD52.epoca||!Array.isArray(v)||v.x77)return v;
  for(let i=0;i<v.length;i++){
    if(!x77Hol(v[i]))continue;
    let t=x77Move(v[i]);
    if(i+1<v.length&&t>=v[i+1]){const b=x77Move(v[i],true);if(i===0||b>v[i-1])t=b;}
    v[i]=t;
  }
  v.x77=true;return v;
})(ld52Dates);
ld53Day=(prev=>function(g,year=state.year){
  const d=prev(g,year);
  return year===LD52.epoca?d:x77Move(d);
})(ld53Day);
it59FixDay=(prev=>function(f,year=state?.year){
  const d=prev.apply(this,arguments);
  return year===LD52.epoca?d:x77Move(d);
})(it59FixDay);
// --- 4) palestra no fim de um jogo que não é do campeonato: sem frases sobre pontos ---
ixTalkMake=function(kind,res,opp){
  const s=ixState(),cat='palestra_fim';
  const lab=state.matchSummary?.label??state.match?.label;
  const noPts=lab!=null&&!leagues.includes(lab);
  const bank=IX_BANK[cat].map((r,i)=>({res:r[0],tone:r[1],text:r[2],i})).filter(l=>l.res===res&&!(noPts&&/ponto/i.test(l.text)));
  const used=s.used[cat]??=[];
  let pool=bank.filter(l=>!used.includes(l.i));
  if(ixTalkOptions(pool).length<4){s.used[cat]=used.filter(i=>!bank.some(l=>l.i===i));pool=bank;}
  const opts=ixTalkOptions(pool).map(([l])=>l);
  for(const l of opts)s.used[cat].push(l.i);
  return {kind,res,opp,day:state.today,opts:opts.map(l=>({tone:l.tone,text:l.text})),done:null};
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.77 aplicado: Copa del Rey em dois dias, fichas das provas novas, jogos fora do Natal, textos")
