"""V5.90 · Mercado dos outros clubes com vida (análise ao jogo todo, «Sim, corrige»).

Encontrado na análise (carreira de teste até 2029): a partir da 2.ª época os outros clubes quase deixavam de contratar
(64 transferências em 2026, 19 em 2027, 9 em 2028, 1 no verão de 2029). O negócio entre clubes da IA (`trAiOneDeal`) só
aceitava compradores com menos de 14 jogadores, e com os 5 jovens da formação por época todos passam dos 14. Além disso,
a renovação automática da IA só segurava jogadores de nível 74 ou mais (ou com o plantel curto): ≈ 2 400 jogadores
saíam por fim de contrato em cada verão e ninguém os voltava a contratar (Rafa, Gonçalo Alves, Ezequiel Mena, nível 84,
uma época inteira sem clube).

Agora:
1. `trAiOneDeal` aceita compradores até ao limite do plantel (`SQUAD_MAX` = 19), como os clubes com projeto.
2. Renovação da IA pelo clube (`ai90Keep`): além da regra antiga, cada clube renova os seus jogadores importantes —
   os 2 melhores guarda-redes e os 6 melhores jogadores de campo do plantel, até aos 35 anos.
3. Jogadores sem clube contratados pela IA (`fa90Day` no `aiMarketDay`, só com o mercado aberto): todos os dias uma parte
   dos clubes (equipas principais, não o teu) olha para o que lhe falta (`clubNeeds`: posição curta ou titular fraco) e
   contrata o melhor jogador livre que sirva (melhor do que o titular mais fraco, no máximo 18 abaixo e 14 acima do nível do clube); os clubes maiores
   escolhem primeiro; máx. 2 por clube em cada janela; plantel até 18; é preciso saldo para 4 meses do salário justo.
   Jogadores de nível abaixo de 72 só vão para clubes do seu país ou do país do último clube.
   Notícias «Oficial: … (estava livre)» só quando o clube é do teu país ou o jogador tem nível 70+ (`t.q90` = calado).
Funciona nas carreiras que já existem (renovações na próxima mudança de época; livres na próxima janela).
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

# 1. compradores até ao limite do plantel
once("trBal(c.id)>0&&squad(c.id).filter(p=>!p.retired).length<14);",
     "trBal(c.id)>0&&squad(c.id).filter(p=>!p.retired).length<SQUAD_MAX);", "compradores")

# 2. renovação da IA pelos jogadores importantes de cada clube
once("const renewAI=owningClub(id)!==owningClub(s.team)&&(active.length<9||p.rating>=74);",
     "const renewAI=owningClub(id)!==owningClub(s.team)&&(active.length<9||p.rating>=74||ai90Keep(p,players));", "renovar")

JS = r"""
// ===== V5.90 · Mercado dos outros clubes com vida (renovações pelo clube, jogadores sem clube contratados) =====
const FA90={max:2,full:18,gap:18,prob:[0,.07,.14],last:.35,abroad:72};
function ai90Keep(p,players){
  try{
    if(!p||p.retired||(p.age??30)>35||!isTransferable(p))return false;
    const gk=p.role==='GR',same=players.filter(q=>q&&!q.retired&&(q.role==='GR')===gk).sort((a,b)=>b.rating-a.rating);
    const r=same.indexOf(p);return r>=0&&r<(gk?2:6);
  }catch{return false;}
}
function fa90Day(day){
  const w=marketWindowOn(day);if(!w||!state?.players||!clubs[state.team])return;
  const S=state.fa90??={},key=state.year+'-'+w;if(S.k!==key){S.k=key;S.n={};}
  const d=new Date(day),last=(d.getUTCMonth()===9||d.getUTCMonth()===0)&&d.getUTCDate()===15;
  const me=owningClub(state.team);
  const buyers=clubs.filter(c=>!parentOf.has(c.id)&&owningClub(c.id)!==me&&(S.n[c.id]??0)<FA90.max&&Math.random()<(last?FA90.last:FA90.prob[w]));
  if(!buyers.length)return;
  // jogadores livres por posição, do melhor para o pior
  const pool={};
  for(const p of state.players){
    if(p.team!==freeAgent||p.retired||!isTransferable(p)||(p.age??30)>37||p.rating<35||p.preAgreed!=null)continue;
    (pool[p.role]??=[]).push(p);
  }
  for(const l of Object.values(pool))l.sort((a,b)=>b.rating-a.rating);
  const lastTeam=new Map();for(const x of state.clubDepartures??[])if(x&&clubs[x.team])lastTeam.set(x.player,x.team);
  const fits=(p,c)=>p.rating>=FA90.abroad||p.nationality===countries[c.country]||clubs[lastTeam.get(p.id)]?.country===c.country;
  buyers.sort((a,b)=>clubBase(b)-clubBase(a));
  for(const c of buyers){
    try{
      const sq=squad(c.id).filter(p=>!p.retired);if(sq.length>=FA90.full||trBal(c.id)<=0)continue;
      const needs=clubNeeds(c.id);if(!needs.length)continue;
      const lvl=teamLevel(c.id);let best=null;
      for(const n of needs){
        for(const p of pool[n.role]??[]){
          if(p.team!==freeAgent)continue;
          if(p.rating<Math.max(n.bar,lvl-FA90.gap))break;
          if(p.rating>lvl+14||!fits(p,c))continue;
          const sc=p.rating+(n.kind==='falta'?3:0)-Math.max(0,(p.age??25)-32)*1.5;
          if(!best||sc>best.sc)best={p,sc};
          break;
        }
      }
      if(!best)continue;
      const p=best.p;let f=0;try{f=clubFairWage(p,c.id,trExpectedRole(p,c.id));}catch{}
      if(f&&trBal(c.id)<f*4)continue;
      const years=(p.age??25)>=33?1:p.rating>=75?2:1+Math.round(Math.random());
      const quiet=!(c.country===clubs[state.team]?.country||p.rating>=70);
      completeTransfer(p,c.id,0,years);
      const t=state.transfers?.at(-1);if(t&&t.player===p.id&&quiet)t.q90=1;
      try{routeProdigy(p,c.id);}catch{}
      S.n[c.id]=(S.n[c.id]??0)+1;
    }catch(e){console.error(e);}
  }
}
aiMarketDay=(prev=>function(day){
  prev(day);
  try{fa90Day(day);}catch(e){console.error(e);}
})(aiMarketDay);
// rapidez: durante o dia de mercado os plantéis contam-se uma só vez (antes cada candidato contava o plantel todo outra vez)
const SQ90={on:0,map:null,hd:undefined};
squad=(prev=>function(team=state.team){
  if(!SQ90.on)return prev(team);
  if(!SQ90.map){SQ90.map=new Map();for(const p of state.players){let a=SQ90.map.get(p.team);if(!a)SQ90.map.set(p.team,a=[]);a.push(p);}}
  return (SQ90.map.get(team)??[]).filter(p=>p.team===team);
})(squad);
completeTransfer=(prev=>function(...a){try{return prev(...a);}finally{SQ90.map=null;}})(completeTransfer);
routeProdigy=(prev=>function(...a){try{return prev(...a);}finally{SQ90.map=null;}})(routeProdigy);
// o dia do próximo jogo (usado para ver quem está apto) também só se calcula uma vez
healthDay=(prev=>function(){
  if(!SQ90.on)return prev();
  return SQ90.hd??=prev();
})(healthDay);
aiMarketDay=(prev=>function(day){
  SQ90.on++;SQ90.map=null;SQ90.hd=undefined;
  try{return prev(day);}finally{SQ90.on--;SQ90.map=null;SQ90.hd=undefined;}
})(aiMarketDay);
// notícias: contratações caladas (clube de outro país e jogador abaixo de 70) não aparecem
const Q90={on:false,keys:new Set()};
dayNews=(prev=>function(day){
  try{
    const tr=state.transfers??[];let c=state.newsCursor;
    if(Number.isInteger(c)){while(c<tr.length&&tr[c]?.q90)c++;state.newsCursor=c;}
    Q90.keys=new Set(tr.slice(state.newsCursor??tr.length).filter(t=>t?.q90).map(t=>t.buyer+'|'+(state.players[t.player]?.name??'')));
    Q90.on=Q90.keys.size>0;
  }catch(e){console.error(e);Q90.on=false;}
  try{return prev(day);}finally{Q90.on=false;}
})(dayNews);
pushNews=(prev=>function(item){
  if(Q90.on&&item?.kind==='transfer'&&typeof item.text==='string'&&item.text.startsWith('Oficial: ')&&item.text.endsWith('(estava livre).')){
    const i=item.text.indexOf(' assina pelo ');
    if(i>0&&Q90.keys.has(item.team+'|'+item.text.slice(9,i)))return null;
  }
  return prev(item);
})(pushNews);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.90 aplicado: mercado dos outros clubes (renovações pelo clube, livres contratados)")
