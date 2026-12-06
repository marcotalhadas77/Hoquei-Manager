"""V5.76 · Análise do jogo todo (pedido do utilizador: «analisa a estrutura toda do jogo procura potenciais problemas» → «faz» com as regras dele).
1. Jogadores sem clube (antes só se retiravam aos 40 anos; numa época o jogo passou de 10 592 para 12 952 jogadores e a gravação a 19 MB):
   - contagem de épocas inteiras sem clube (`p.fa76`, no fecho da época: sem clube e sem jogos nessa época = +1; com clube = 0;
     a 1.ª contagem lê o histórico `playerSeasons`, por isso as carreiras em curso não começam do zero);
   - 30 anos ou mais e 3 épocas inteiras sem clube → retira-se; jovens da formação dispensados (menos de 30) com 4 épocas sem clube
     → deixam o hóquei (`p.left76`); quem tiver nível para jogar fica (`fa76Level`: nível pelo menos igual ao do jogador do meio
     entre todos os que têm clube);
   - quem sai deixa de ter o progresso do treino guardado (`tProg`, `tMon`) e as épocas sem clube e sem jogos deixam de ficar no
     histórico dos jogadores (`archivePlayerSeason`).
2. Apoio às deslocações (`financeTypes.travelAid`, receita nas Finanças): 80% das viagens de avião dos clubes das ilhas (Açores e
   Madeira; qualquer ilha da Europa menos a Grã-Bretanha) e 50% das viagens longas (500 km ou mais; o jogo fá-las de autocarro)
   dos clubes dos Estados Unidos (`ta76Rate`, `matchFinances` embrulhado).
4. Encontrado no teste: a Supertaça de Espanha calhava nos «dias −1 e 0» da fase de abertura nos anos em que 27/10 é sábado
   (2029, 2035…); o dia 0 conta como «sem fase de abertura», a final e a Elite Cup ficavam por jogar e a gravação deixava de abrir
   («Competições de abertura inválidas»). `openingStageDays` embrulhado passa-a uma semana antes; `od76Rescue` no `validate`
   repara gravações já apanhadas (antes da 1.ª jornada: final para a semana anterior; depois: a fase de abertura acaba).
3. Grupos regionais que se esvaziam (Serie B, Nationale 3, divisões regionais de Inglaterra; `REG76`): no fecho da época, um grupo
   com menos de 4 clubes junta-se ao grupo mais próximo (centro dos pavilhões); os clubes guardam o grupo de origem (`state.reg76`)
   e o grupo volta quando houver outra vez 4 clubes dessa região (`reg76Fix` embrulha `nextPortugueseGroups`)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

# a validação só aceitava reformados com 40 anos ou mais: os que se retiram por estarem sem clube (`p.ret76`/`p.fa76`) também valem
once("p.retired&&(p.team!==freeAgent||p.age<40)", "p.retired&&(p.team!==freeAgent||p.age<(p.ret76||p.fa76?0:40))", 'valida-retirados')

JS = r"""
// ===== V5.76 · Jogadores sem clube retiram-se; apoio às deslocações; grupos regionais que se juntam e voltam =====
// --- 1) jogadores sem clube ---
function fa76Level(s){
  const r=s.players.filter(p=>!p.retired&&p.team>=0).map(p=>p.rating).sort((a,b)=>a-b);
  return r.length?r[Math.floor(r.length/2)]:0;
}
// épocas inteiras sem clube já guardadas no histórico (só para quem ainda não tem contagem)
function fa76Boot(s,p){
  const rows=(s.playerSeasons??[]).filter(r=>r.id===p.id&&r.year<s.year).sort((a,b)=>b.year-a.year);
  let n=0;for(const r of rows){if(r.clubs?.length||(r.gamesPlayed??0)>0)break;n++;}
  return n;
}
function fa76Season(s){
  const lvl=fa76Level(s),out={retired:0,left:0};
  for(const p of s.players){
    if(p.retired)continue;
    if(p.team>=0||(p.gamesPlayed??0)>0||Object.keys(p.teamStats??{}).length){if(p.fa76!==undefined)delete p.fa76;continue;}
    p.fa76=(p.fa76??fa76Boot(s,p))+1;
    if(p.rating>=lvl)continue;
    const age=p.birth?s.year+1-Number(p.birth.slice(0,4))-(p.birth.slice(5)>'06-01'?1:0):(p.age??0);
    const old=age>=30&&p.fa76>=3,young=!old&&p.academy&&age<30&&p.fa76>=4;
    if(!old&&!young)continue;
    p.retired=true;p.ret76=1;p.age=age;p.team=freeAgent;p.contractEnd=null;
    if(young)p.left76=1;
    delete p.tProg;delete p.tMon;
    out[young?'left':'retired']++;
  }
  s.fa76log=[s.year,out.retired,out.left,lvl];
  return out;
}
retirePlayers=(prev=>function(s){
  const names=prev(s);
  try{fa76Season(s);}catch(e){console.error(e);}
  return names;
})(retirePlayers);
// épocas sem clube e sem jogos não entram no histórico dos jogadores
archivePlayerSeason=function(){
  state.playerSeasons??=[];
  for(const p of state.players){
    if(!(p.real||p.academy)||p.retired)continue;
    const row=playerSeasonRow(p);
    if(!row.clubs.length&&!(row.gamesPlayed>0))continue;
    state.playerSeasons.push(row);
  }
};
// --- 2) apoio às deslocações de avião ---
financeTypes.travelAid='Apoio às deslocações';
// ilhas: viagens de avião, 80%; Estados Unidos: viagens longas (500 km ou mais, o jogo fá-las de autocarro), 50%
function ta76Rate(id,trip){
  const l=travelLocations.get(id);
  if(l?.island&&l.continent==='Europa'&&l.island!=='Grã-Bretanha')return /Avião/.test(trip?.mode??'')?.8:0;
  if(clubs[id]?.country===13)return (trip?.km??0)>=500?.5:0;
  return 0;
}
matchFinances=(prev=>function(game){
  const had=!!game?.finance;
  const r=prev.apply(this,arguments);
  try{
    if(had||!game?.finance)return r;
    const memo=matchDate(game)+' · '+club(game.home)+' × '+club(game.away);
    [game.home,game.away].forEach((id,i)=>{
      const trip=game.finance.costs?.[i];if(!trip||!(trip.travel>0))return;
      const rate=ta76Rate(id,trip);if(!rate)return;
      postFinance(state,id,'travelAid',Math.round(trip.travel*rate),'Apoio às deslocações · '+memo);
    });
  }catch(e){console.error(e);}
  return r;
})(matchFinances);
// --- 3) grupos regionais: menos de 4 clubes → junta-se ao mais próximo; volta quando houver 4 da região ---
const REG76=[[29,30,31,32,33,34],[36,37,38,39,40],[44,45,46]];
function reg76Centre(ids){
  const L=ids.map(id=>travelLocations.get(id)).filter(Boolean);
  if(!L.length)return null;
  return {lat:L.reduce((a,l)=>a+l.lat,0)/L.length,lng:L.reduce((a,l)=>a+l.lng,0)/L.length,island:'',continent:L[0].continent};
}
function reg76Fix(groups){
  const home=state.reg76??={},moved=[];
  for(const set of REG76){
    if(set.some(g=>!Array.isArray(groups[g])))continue;
    const inSet=new Set(set.flatMap(g=>groups[g]));
    for(const id of Object.keys(home).map(Number))if(set.includes(home[id])&&!inSet.has(id))delete home[id];
    // os clubes de um grupo juntado voltam quando houver outra vez 4
    for(const g of set){
      const away=set.filter(x=>x!==g).flatMap(x=>groups[x].filter(id=>home[id]===g));
      if(!away.length||groups[g].length+away.length<4)continue;
      for(const x of set)if(x!==g)groups[x]=groups[x].filter(id=>!away.includes(id));
      groups[g]=groups[g].concat(away);
      for(const id of away)delete home[id];
      moved.push([g,'volta',away.length]);
    }
    // grupo com 1 a 3 clubes junta-se ao grupo mais próximo
    for(const g of set){
      if(!groups[g].length||groups[g].length>=4)continue;
      const c=reg76Centre(groups[g]);if(!c)continue;
      const opts=set.filter(x=>x!==g&&groups[x].length>=4).map(x=>[x,distanceBetween(c,reg76Centre(groups[x]))]).sort((a,b)=>a[1]-b[1]);
      if(!opts.length)continue;
      const to=opts[0][0],ids=groups[g];
      for(const id of ids)home[id]??=g;
      groups[to]=groups[to].concat(ids);groups[g]=[];
      moved.push([g,'junta '+to,ids.length]);
    }
    for(const g of set)for(const id of groups[g])if(home[id]===g)delete home[id];
  }
  if(moved.length)state.reg76log=[state.year,moved];
  return groups;
}
nextPortugueseGroups=(prev=>function(){
  const g=prev();
  try{return reg76Fix(g);}catch(e){console.error(e);return g;}
})(nextPortugueseGroups);
// --- 4) Supertaça de Espanha nunca no «dia 0» (em 2029, 2035… calhava a 27–28/10 = dias −1 e 0: o jogo trata o dia 0 como
//        «sem fase de abertura», a final e a Elite Cup ficavam por jogar e a gravação deixava de abrir) → uma semana antes ---
openingStageDays=(prev=>function(rule,year){
  const d=prev(rule,year);
  if(rule?.country===1&&Array.isArray(d)&&d.includes(0))return d.map(x=>x-7);
  return d;
})(openingStageDays);
// gravações já apanhadas: antes da Elite Cup passa a final para a semana anterior; depois disso a fase de abertura acaba
function od76Rescue(s){
  if(!s||s.openingDay!==0)return;
  const cup=s.openingCups?.[2];
  if(s.round===0&&cup){
    for(const g of [...(cup.schedule??[]),...(cup.games??[])]){
      if(g.openingDay===-1){g.openingDay=-8;g.slot=-9;}else if(g.openingDay===0){g.openingDay=-7;g.slot=-8;}
    }
    s.openingDay=-7;
  }else s.openingDay=null;
  s.od76=1;
}
validate=(prev=>function(s,...a){
  try{od76Rescue(s);}catch(e){console.error(e);}
  return prev.call(this,s,...a);
})(validate);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.76 aplicado: jogadores sem clube, apoio às deslocações, grupos regionais")
