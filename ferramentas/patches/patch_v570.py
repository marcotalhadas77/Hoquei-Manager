"""V5.70 · Japão como na realidade (prévia `versoes/previa_japao.html`; utilizador: «A», emblemas «Sim», Liga do Oeste «Sim»).
Dados: `ferramentas/japao_dados.py` → `base/japao/japao.json` → `ferramentas/build_db.py` (St. Paul na Japan League; Nishikaze,
Hanna, KFC e JACKS no grupo novo 50 'Liga do Oeste'; jogadores reais dos prémios da federação).
- Grupo 22 passa de 'Campeonato do Japão' a 'Japan League' (7 equipas): uma volta, 7 jornadas em 4 dias no Tsukuba Roller Stadium
  (Koga): 13/02 (2), 14/02 (2), 20/02 (2) e 21/02/2027 (1) — há dias com 2 jogos da mesma equipa, como na realidade. O 1.º é
  campeão do Japão.
- Grupo 50 'Liga do Oeste' (4 equipas, proposta aprovada, não existe na realidade): 2 voltas aos sábados de 08/05 a 12/06/2027 em
  Itami (no lugar do Campeonato do Oeste de maio/junho).
- Provas no motor de Itália (`IT59_*`), eliminatórias num só jogo em campo neutro:
  `jle` Campeonato do Leste do Japão (equipas da Japan League; quartos 05/09, meias 12/09, final 13/09, Koga; cabeças de série pela
  Japan League anterior, o 1.º isento), `jlw` Torneio do Oeste do Japão (equipas da Liga do Oeste; meias 31/10, final 01/11, Itami),
  `jac` Campeonato do Japão (todas; 1.ª eliminatória 22/04, quartos 23/04, meias 24/04, final 25/04 *; os 4 primeiros da Japan
  League e o vencedor do Oeste isentos; anos ímpares em Koga, pares em Itami).
- Só em épocas começadas com esta versão (`state.jp70s`); gravações antigas recebem os clubes novos (o St. Paul joga a Liga do Oeste
  até ao fim da época e passa depois à Japan League). Histórico real antes do jogo (Japan League 2023–2026, Leste, Oeste e
  Campeonato do Japão desde 1960)."""
import json, pathlib, sys
from datetime import date

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

def every(old, new, n, label):
    global html
    if html.count(old) != n:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes (esperadas " + str(n) + ")")
    html = html.replace(old, new)

JPD = json.loads((ROOT / 'base' / 'japao' / 'japao.json').read_text(encoding="utf-8"))
JL_DAYS = ['2027-02-13', '2027-02-14', '2027-02-20', '2027-02-21']
OESTE = ['2027-05-08', '2027-05-15', '2027-05-22', '2027-05-29', '2027-06-05', '2027-06-12']
assert all(date.fromisoformat(x).weekday() == 5 for x in OESTE)
cal = {'Liga do Oeste': {'jornadas': {str(i + 1): d for i, d in enumerate(OESTE)}, 'total': len(OESTE)}}
LOC = [[c['nome'], c['cidade'], c['lat'], c['lng']] for c in JPD['clubes']]
DATA = dict(hist=JPD['historico'], aj=JPD['campeonato_japao'], ord=JPD['ordem_2025_26'], jl=JL_DAYS)

once("'Colorado Cup · Gold','Campeonato do Japão','OK Liga Plata · Norte'", "'Colorado Cup · Gold','Japan League','OK Liga Plata · Norte'", 'leagues-22')
once("'Serie A2 de San Juan','Liga de Mendoza','Liga de Buenos Aires'];", "'Serie A2 de San Juan','Liga de Mendoza','Liga de Buenos Aires','Liga do Oeste'];", 'leagues')
once("s.ar69mig!==undefined||", "s.ar69mig!==undefined||s.jp70mig!==undefined||", 'academy-check')
once("  try{ar69Migrate(s);}catch(e){console.error(e);}\n", "  try{ar69Migrate(s);}catch(e){console.error(e);}\n  try{jp70Migrate(s);}catch(e){console.error(e);}\n", 'validate')
every("[0,1,2,3,4,6,7,10]", "[0,1,2,3,4,6,7,10,14]", 12, 'paises-tacas')

JS = r"""
// ===== V5.70 · Japão: Japan League em 4 dias, Liga do Oeste, Campeonato do Leste, Torneio do Oeste e Campeonato do Japão =====
for(const [name,data] of Object.entries(__CAL__))LD52.ligas[name]=data;
LD52C.clear();LD52E.clear();
SU56[14]=[22,50];
const JP70_JL=22,JP70_OE=50,JP70_K=new Set(['jle','jlw','jac']),JP70_D=__DATA__;
const JP70_TSU={city:'Koga',lat:36.18,lng:139.71,island:'Honshu',continent:'Ásia',name:'Tsukuba Roller Stadium',capacity:null};
const JP70_ITA={city:'Itami',lat:34.784,lng:135.400,island:'Honshu',continent:'Ásia',name:'Pavilhão de Patinagem de Itami',capacity:null};
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===14&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'Honshu',continent:'Ásia'});
}
it59Flex=(prev=>function(i){return prev(i)||i===JP70_JL||i===JP70_OE;})(it59Flex);
function jp70On(s=state){return Array.isArray(s?.groups?.[JP70_OE]);}
function jp70Active(){return jp70On()&&state.jp70s===state.year;}
function jp70By(n){return clubs.find(c=>c.country===14&&c.name===n)?.id;}
function jp70H(){return state.jp70h??={};}
function jp70Dd(t){return calendarFormat.format(t).slice(0,5);}
function jp70DdIso(iso,o){return jp70Dd(it59D(iso,o));}
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(jp70On(s))s.jp70s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// --- Japan League: uma volta em 4 dias (2 jornadas por dia nos 3 primeiros) ---
ld52R=(prev=>function(g){
  if(g!==JP70_JL||!jp70Active())return prev(g);
  const n=state?.groups?.[g]?.length??0;return n<2?0:(n%2?n:n-1);
})(ld52R);
leagueSchedule=(prev=>function(g){
  if(g!==JP70_JL||!jp70Active())return prev(g);
  const teams=groupTeams(g);
  return teams.length>1?fixtures(calendarDraw(state,'liga-'+g,teams),false,state.year>=(state.alternatingFrom??Infinity)):[];
})(leagueSchedule);
function jp70JLDays(R){
  const D=JP70_D.jl,out=[];
  D.forEach((d,i)=>{const n=Math.floor(R/D.length)+(i<R%D.length?1:0);for(let k=0;k<n;k++)out.push(d);});
  return out;
}
ld52Base=(prev=>function(g,R){
  if(g!==JP70_JL||!jp70Active()||R<1)return prev(g,R);
  return jp70JLDays(R).map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
// todos os jogos da Japan League no Tsukuba Roller Stadium
gameVenue=(prev=>function(game){
  try{
    const k=IT59_K[game?.label];
    if(game?.neutral&&JP70_K.has(k)){
      const o=state?.it59?.[k];
      return {...(k==='jle'?JP70_TSU:k==='jlw'?JP70_ITA:jp70AcVenue(o?.y??state.year))};
    }
    if(game&&!game.neutral&&!game.friendly&&game.label===leagues[JP70_JL]&&jp70Active())return {...JP70_TSU};
  }catch(e){console.error(e);}
  return prev(game);
})(gameVenue);
function jp70AcVenue(y){return (y+1)%2?JP70_TSU:JP70_ITA;}
// --- provas no motor de Itália ---
Object.assign(IT59_LBL,{jle:'Campeonato do Leste do Japão',jlw:'Torneio do Oeste do Japão',jac:'Campeonato do Japão'});
for(const k of JP70_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('jle','jlw','jac');
Object.assign(IT59_S,{
  jle:[{name:'Quartos de final',t:'one',neutral:true,D:['2026-09-05']},{name:'Meias-finais',t:'one',neutral:true,D:['2026-09-12']},
       {name:'Final',t:'one',neutral:true,D:['2026-09-13']}],
  jlw:[{name:'Meias-finais',t:'one',neutral:true,D:['2026-10-31']},{name:'Final',t:'one',neutral:true,D:['2026-11-01']}],
  jac:[{name:'1.ª eliminatória',t:'one',neutral:true,D:['2027-04-22']},{name:'Quartos de final',t:'one',neutral:true,D:['2027-04-23']},
       {name:'Meias-finais',t:'one',neutral:true,D:['2027-04-24']},{name:'Final',t:'one',neutral:true,D:['2027-04-25']}]
});
const JP70_ORD={4:[1,4,2,3],8:[1,8,4,5,3,6,2,7],16:[1,16,8,9,5,12,4,13,3,14,6,11,7,10,2,15]};
// ordem da época anterior num grupo (1.ª época: ordem real 2025/26; clubes que faltam pela força)
function jp70Prev(g,key){
  const G=state.groups[g]??[],h=jp70H()[state.year-1]?.[key];
  const src=h??(state.year===2026?(JP70_D.ord[key]??[]).map(jp70By):[]);
  const ord=src.filter(id=>id!=null&&G.includes(id));
  for(const id of [...G].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(!ord.includes(id))ord.push(id);
  return ord;
}
function jp70Make(k,seeds,lab){
  const B=k==='jac'?16:k==='jle'?8:4,ord=JP70_ORD[B];
  const o=it59Make(k,seeds,[]),ser=[],slots=[];
  for(let i=0;i<ord.length;i+=2){
    const a=seeds[ord[i]-1],b=seeds[ord[i+1]-1];
    if(a!=null&&b!=null){slots.push({s:ser.length});ser.push(it59Ser(0,ser.length,a,b,ord[i],ord[i+1]));}
    else slots.push({id:a??b??null});
  }
  o.st=[ser];o.slots=slots;o.lab=lab;
  o.byes=slots.filter(x=>x.id!=null).map(x=>x.id);
  o.sh=it59Shift(o,IT59_S[k][0].D[0]);
  return it59Put(k,o);
}
function jp70Create(k){
  if(k==='jle'){
    const s=jp70Prev(JP70_JL,'jl');if(s.length<2)return it59Put(k,{y:state.year,k,none:true,done:true});
    return jp70Make(k,s.slice(0,8),Object.fromEntries(s.slice(0,8).map((id,i)=>[id,(i+1)+'.º'])));
  }
  if(k==='jlw'){
    const s=jp70Prev(JP70_OE,'oe');if(s.length<2)return it59Put(k,{y:state.year,k,none:true,done:true});
    return jp70Make(k,s.slice(0,4),Object.fromEntries(s.slice(0,4).map((id,i)=>[id,(i+1)+'.º'])));
  }
  if(k==='jac'){
    if(it59Pend(JP70_JL))return null;
    const w=it59Get('jlw');if(!w||!(w.none||w.done))return null;
    const jl=table(JP70_JL).map(r=>r.id),oe=[];
    if(w.champion!=null)oe.push(w.champion);if(w.finalist!=null)oe.push(w.finalist);
    for(const id of jp70Prev(JP70_OE,'oe'))if(!oe.includes(id))oe.push(id);
    const seeds=[...jl.slice(0,4),...oe.slice(0,1),...jl.slice(4),...oe.slice(1)].slice(0,16);
    if(seeds.length<2)return it59Put(k,{y:state.year,k,none:true,done:true});
    const lab={};jl.forEach((id,i)=>lab[id]=(i+1)+'.º JL');oe.forEach((id,i)=>lab[id]=i?'Oeste':'Venc. Oeste');
    return jp70Make(k,seeds,lab);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!JP70_K.has(k))return prev(k);
  if(!jp70Active())return null;
  try{return jp70Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
// avançar: quadro fixo (1 contra o último, …), os isentos entram na eliminatória seguinte
it59Advance=(prev=>function(k,o){
  if(!JP70_K.has(k)||!o?.slots)return prev(k,o);
  const st=o.st.length-1,ser=o.st[st],ids=o.slots.map(x=>x.s!=null?ser[x.s]?.w??null:x.id);
  if(st>=IT59_S[k].length-1){const f=ser[0];o.champion=f?.w??ids.find(x=>x!=null)??null;o.finalist=f?.l??null;o.done=true;return;}
  const nser=[],slots=[];
  for(let i=0;i<ids.length;i+=2){
    const a=ids[i],b=ids[i+1];
    if(a!=null&&b!=null){slots.push({s:nser.length});nser.push(it59Pair(o,a,b,st+1,nser.length));}
    else slots.push({id:a??b??null});
  }
  o.st.push(nser);o.slots=slots;
})(it59Advance);
function jp70Done(){if(!jp70Active())return true;for(const k of JP70_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&jp70Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&JP70_K.has(o.k))return clubs[state.team]?.country===14||(o.seeds??[]).includes(state.team);
  return prev(o);
})(it59Near);
// --- notícias ---
function jp70News(subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===14)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function jp70Where(k,o){return k==='jle'?'no Tsukuba Roller Stadium, em Koga':k==='jlw'?'no Pavilhão de Patinagem de Itami':(jp70AcVenue(o.y)===JP70_TSU?'no Tsukuba Roller Stadium, em Koga':'no Pavilhão de Patinagem de Itami');}
function jp70SerNews(k,o,s){
  const me=state.team;if((s.a!==me&&s.b!==me)||s.w==null)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,L=IT59_LBL[k],won=s.w===me,last=s.st===IT59_S[k].length-1;
  let subj,text;
  if(won&&last){subj=club(me)+(k==='jac'?' é campeão do Campeonato do Japão!':k==='jle'?' ganha o Campeonato do Leste do Japão!':' ganha o Torneio do Oeste do Japão!');text='Venceu '+jrO(opp)+' na final, '+jp70Where(k,o)+'.';}
  else if(won){
    const nx=o.st[s.st+1]?.find(x=>x.a===me||x.b===me),f=nx&&it59Next(k,nx);
    subj=club(me)+' passa '+(sp.name==='Meias-finais'?'à final':sp.name==='Quartos de final'?'às meias-finais':'aos quartos de final')+' ('+L+')';
    text='Afastou '+jrO(opp)+'.'+(f?' Joga '+(sp.name==='Meias-finais'?'a final':'a eliminatória seguinte')+' a '+jp70Dd(it59FixDay(f))+' frente '+jrAo(f.home===me?f.away:f.home)+'.':'');
  }
  else if(last){subj=club(me)+' perde a final ('+L+')';text='Perdeu frente '+jrAo(opp)+'.';}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+'.';}
  jp70News(subj,text,true);
}
function jp70CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team,mine=(o.seeds??[]).includes(me),S=IT59_S[k];
  const dd=i=>jp70DdIso(S[i].D[0],o);
  const byes=(o.byes??[]).length?' Isentos da 1.ª ronda: '+o.byes.map(id=>club(id)).join(', ')+'.':'';
  const games=o.st[0].map(s=>club(s.a)+' – '+club(s.b)).join(', ');
  if(k==='jle')return jp70News('Campeonato do Leste do Japão: quadro definido','Eliminatórias num só jogo '+jp70Where(k,o)+': quartos de final a '+dd(0)+', meias-finais a '+dd(1)+' e final a '+dd(2)+'. Quartos: '+games+'.'+byes,mine,o.seeds[0]);
  if(k==='jlw')return jp70News('Torneio do Oeste do Japão: '+games,'Os clubes da Liga do Oeste jogam '+jp70Where(k,o)+': meias-finais a '+dd(0)+' e final a '+dd(1)+'.',mine,o.seeds[0]);
  if(k==='jac')return jp70News('Campeonato do Japão: quadro definido','Os '+o.seeds.length+' clubes jogam '+jp70Where(k,o)+', de '+dd(0)+' a '+dd(3)+', sempre num só jogo. 1.ª eliminatória: '+games+'.'+byes,mine,o.seeds[0]);
}
function jp70EndNews(k,o){
  if(!o||o.none||o.champion==null||o.champion===state.team)return;
  const what=k==='jac'?' ganha o Campeonato do Japão':k==='jle'?' ganha o Campeonato do Leste do Japão':' ganha o Torneio do Oeste do Japão';
  jp70News(club(o.champion)+what,jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+', '+jp70Where(k,o)+'.',o.finalist===state.team,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(JP70_K.has(k))return jp70SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(JP70_K.has(k))return jp70CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(JP70_K.has(k))return jp70EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(!k||!JP70_K.has(k))return prev(game);
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:game.label,kind:'cup'};
})(trophyFor);
rp68TitleValue=(prev=>function(t){
  if(t===IT59_LBL.jle||t===IT59_LBL.jlw)return RP68.sup;
  return prev(t);
})(rp68TitleValue);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!jp70Active())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of JP70_K){
      const o=it59Get(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===IT59_LBL[k]))out.push({year:y,kind:'cup',label:IT59_LBL[k],podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{
    if(jp70On()){
      const w=it59Get('jlw'),H=jp70H();
      H[state.year]={jl:table(JP70_JL).map(r=>r.id),oe:table(JP70_OE).map(r=>r.id),w:w&&w.champion!=null?[w.champion,w.finalist]:[]};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// --- fim da época: o St. Paul das gravações antigas passa da Liga do Oeste à Japan League ---
function jp70Season(groups){
  try{
    if(!jp70On()||!Array.isArray(groups?.[JP70_OE]))return groups;
    const east=groups[JP70_OE].filter(id=>initialGroups[JP70_JL].includes(id));
    if(east.length){groups[JP70_OE]=groups[JP70_OE].filter(id=>!east.includes(id));groups[JP70_JL]=groups[JP70_JL].concat(east);}
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return jp70Season(prev());})(nextPortugueseGroups);
// --- classificação: notas ---
es56Note=(prev=>function(g){
  if(g===JP70_JL&&jp70On())return 'Uma volta, toda jogada em 4 dias de fevereiro no Tsukuba Roller Stadium (Koga): nos 3 primeiros dias cada equipa pode jogar 2 vezes. O 1.º é campeão do Japão. Não há descidas.';
  if(g===JP70_OE&&jp70On())return 'Duas voltas aos sábados de maio e junho, no Pavilhão de Patinagem de Itami. Não é o campeonato nacional (esse é a Japan League): os clubes do Oeste jogam também o Torneio do Oeste e o Campeonato do Japão. Não há subidas nem descidas.';
  return prev(g);
})(es56Note);
// --- histórico real antes do jogo ---
function jp70HistTable(title,src,rows,cols){
  const cell=n=>{if(!n)return '<td>—</td>';const id=jp70By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
  return '<section class="fx-month"><header><span>'+esc(title)+'</span><small>'+esc(src)+'</small></header>'+
    '<div class="scroll"><table class="fx-table ch-table"><thead><tr>'+cols.map(c=>'<th>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>'+
    rows.map(r=>'<tr><td>'+esc(String(r[0]))+'</td>'+r.slice(1).map(cell).join('')+'</tr>').join('')+'</tbody></table></div></section>';
}
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  try{
    const S='World Skate Japan',C=['Época','🏆 Vencedor','2.º','3.º'];
    if(label===leagues[JP70_JL])return out+jp70HistTable('Japan League antes do jogo',S+' · 1.ª a 4.ª edição',JP70_D.hist['Japan League'],C);
    if(label===leagues[JP70_OE])return out+jp70HistTable('Campeonato do Oeste do Japão antes do jogo',S+' · em Itami, maio/junho (no jogo, a Liga do Oeste)',JP70_D.hist['Liga do Oeste'],['Ano','🏆 Vencedor','2.º','3.º']);
    if(label===IT59_LBL.jle)return out+jp70HistTable('Campeonato do Leste do Japão antes do jogo',S,JP70_D.hist['Campeonato do Leste do Japão'],['Ano','🏆 Vencedor','2.º','3.º']);
    if(label===IT59_LBL.jlw)return out+jp70HistTable('Torneio do Oeste do Japão antes do jogo',S,JP70_D.hist['Torneio do Oeste do Japão'],['Ano','🏆 Vencedor','2.º','3.º']);
    if(label===IT59_LBL.jac)return out+jp70HistTable('Campeonato do Japão antes do jogo',S+' · desde 1960',JP70_D.aj.map(([n,y,a,b,c])=>[n+'.ª · '+y,a,b,c]),['Edição','🏆 Vencedor','2.º','3.º']);
  }catch(e){console.error(e);}
  return out;
})(compHistoryView);
// --- Taças › Japão ---
const JP70_TXT={
  jle:'Os clubes da Japan League, por eliminatórias num só jogo no Tsukuba Roller Stadium (Koga), em setembro. Cabeças de série pela Japan League anterior; o 1.º passa diretamente às meias-finais.',
  jlw:'Os clubes da Liga do Oeste, meias-finais e final num só fim de semana no Pavilhão de Patinagem de Itami (fim de outubro).',
  jac:'A taça do Japão, jogada desde 1960: todos os clubes, em 4 dias de abril, sempre num só jogo. Os 4 primeiros da Japan League e o vencedor do Torneio do Oeste entram nos quartos de final. Anos ímpares em Koga, pares em Itami.'};
countryCups=(prev=>function(country){
  if(country!==14)return prev(country);
  return ['jac','jle','jlw'].map(k=>({rule:{label:IT59_LBL[k],title:JP70_TXT[k],country:14},cup:null,intro:''}));
})(countryCups);
function jp70Page(){
  const list=countryCups(14);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0].rule.label;
  const k=IT59_K[cupPick],o=it59Get(k);
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,2,3,4,6,7,10,14].map(id=>option(id,countries[id],14)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · Japão · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Vencedor · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const S=IT59_S[k],dd=i=>jp70DdIso(S[i].D[0],o);
  const info=S.map((s,i)=>s.name+' '+dd(i)).join(' · ')+' · '+jp70Where(k,o??{y:state.year});
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(JP70_TXT[k])+'</p>'+it59BracketSection(k,cupPick,info,'O quadro fica definido antes da 1.ª eliminatória.');
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==14||compView==='hist')return prev();
  if(!jp70Active())return compSwitch()+compHero('Campeonato do Japão','Taças · Japão','')+'<section class="fx-month"><header><span>Campeonato do Japão, Leste e Oeste</span></header><p class="fx-empty">Estas competições entram no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+jp70Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
// --- gravações antigas: entram os 5 clubes novos (o St. Paul joga a Liga do Oeste até ao fim da época) ---
function jp70Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==50)return;
  const newIds=[...initialGroups[JP70_JL],...initialGroups[JP70_OE]].filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(newIds);
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  // o antigo «Campeonato do Japão» (a liga) passa a chamar-se Japan League; «Campeonato do Japão» é agora a taça
  const OLD='Campeonato do Japão',NEW=leagues[JP70_JL],fix=g=>{if(g&&g.label===OLD)g.label=NEW;};
  for(const list of [s.games,s.playedMatches,s.latest])if(Array.isArray(list))list.forEach(fix);
  fix(s.match);fix(s.live);
  for(const h of s.compHistory??[])if(h&&h.kind==='league')fix(h);
  for(const p of s.players)if(p?.competitionBans&&Object.hasOwn(p.competitionBans,OLD)){p.competitionBans[NEW]=p.competitionBans[OLD];delete p.competitionBans[OLD];}
  s.jp70mig=year;
}
"""
JS = (JS.replace('__CAL__', json.dumps(cal, ensure_ascii=False)).replace('__LOC__', json.dumps(LOC, ensure_ascii=False))
      .replace('__DATA__', json.dumps(DATA, ensure_ascii=False)))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.70 aplicado: Japão —", len(JPD['clubes']), "clubes novos; Japan League", JL_DAYS[0], "…", JL_DAYS[-1], "; Liga do Oeste", OESTE[0], "…", OESTE[-1])
