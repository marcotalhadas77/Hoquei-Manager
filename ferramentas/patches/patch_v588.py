"""V5.88 · Apuramento de subida visível nas páginas da 2.ª e da 3.ª Divisão (pergunta do utilizador:
«os segundos não deviam ir a um playoff como em Espanha? para subir»).

O jogo já tinha o apuramento (os 2.ºs elegíveis da 2.ª Divisão Norte/Sul jogam a duas voltas o «Apuramento para a
1.ª Divisão»; os 2.ºs elegíveis das 4 zonas da 3.ª jogam o «Apuramento para a 2.ª Divisão», sobem 2), mas só como
competição à parte. Agora:
- cada página da 2.ª e da 3.ª Divisão junta o apuramento como 2.ª fase (lista «Fases», desenho de «Fases e regras»
  com as datas, classificação e jogos do apuramento);
- a classificação tem as cores: 1.º elegível sobe (verde), 2.º elegível vai ao apuramento (dourado), na 2.ª Divisão
  os três últimos descem (vermelho); legenda própria; o apuramento pinta quem sobe.
Depois da pergunta «como é na realidade?» (Comunicado FPP n.º 20/2025): o apuramento de promoção do jogo já é igual
ao real (liguilha a duas voltas); acrescenta-se o «Apuramento de Campeão» que faltava — os 1.ºs elegíveis das zonas
jogam a duas voltas (2.ª: Norte × Sul, 2 jornadas; 3.ª: 4 campeões de zona, 6 jornadas), nas datas do apuramento de
promoção, no motor das provas de Itália (`p2c`/`p3c`, mini-liga `IT59_ML`); o vencedor é «Campeão Nacional da 2.ª/3.ª
Divisão» (troféu, notícia, carreira do treinador, histórico).
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.88 · Apuramento de subida como fase da 2.ª e da 3.ª Divisão =====
function pt88Pg(g){return second.includes(g)?promotion2:third.includes(g)?promotion3:null;}
es56Zones=(prev=>function(g){
  const r=prev(g);if(r)return r;
  try{
    if(second.includes(g)||third.includes(g)){
      const ids=table(g).map(x=>x.id),el=ids.filter(id=>!parentOf.has(id)),down=second.includes(g);
      return (i,n)=>ids[i]===el[0]?'z-top':ids[i]===el[1]?'z-po':down&&i>=n-3?'z-down':'';
    }
    if(g===promotion2)return i=>i<1?'z-top':'';
    if(g===promotion3)return i=>i<2?'z-top':'';
  }catch(e){console.error(e);}
  return null;
})(es56Zones);
Object.assign(FR87_LEG,{9:{top:'Sobe à 1.ª Divisão',po:'Apuramento para a 1.ª Divisão',down:'Descem à 3.ª Divisão'},
  10:{top:'Sobe à 1.ª Divisão',po:'Apuramento para a 1.ª Divisão',down:'Descem à 3.ª Divisão'},
  11:{top:'Sobe à 2.ª Divisão',po:'Apuramento para a 2.ª Divisão'},12:{top:'Sobe à 2.ª Divisão',po:'Apuramento para a 2.ª Divisão'},
  13:{top:'Sobe à 2.ª Divisão',po:'Apuramento para a 2.ª Divisão'},14:{top:'Sobe à 2.ª Divisão',po:'Apuramento para a 2.ª Divisão'},
  15:{top:'Sobe à 1.ª Divisão'},16:{top:'Sobem à 2.ª Divisão'}});
function pt88Note(pg){
  const D=ld52Dates(pg),dd=t=>calendarFormat.format(t).slice(0,5),two=pg===promotion2;
  return (two?'Os segundos elegíveis da Zona Norte e da Zona Sul jogam entre si a duas voltas, de ':'Os segundos elegíveis das quatro zonas jogam todos contra todos a duas voltas, de ')+
    dd(D[0])+' a '+dd(D.at(-1))+'. '+(two?'O primeiro sobe à 1.ª Divisão.':'Os dois primeiros sobem à 2.ª Divisão.');
}
// páginas próprias do apuramento: nota com as datas e fase com o nome certo
es56Note=(prev=>function(g){const r=prev(g);if(r!=null)return r;try{if(promotionGroups.includes(g))return pt88Note(g);}catch(e){console.error(e);}return null;})(es56Note);
fr87MainName=(prev=>function(h){return tab==='Ligas'&&promotionGroups.includes(league)&&h==='Classificação'?'Apuramento':prev(h);})(fr87MainName);
function pt88Section(g){
  const pg=pt88Pg(g),name=leagues[pg],note=pt88Note(pg);
  const teams=groupTeams(pg);
  const head='<header><span>'+esc(name)+'</span><small>'+esc(note)+'</small></header>';
  if(teams.length<2)return '<section class="fx-month">'+head+'<p class="fx-empty">Fica definido no fim da fase regular de todas as zonas.</p></section>';
  const entries=leagueSchedule(pg).map((pairs,i)=>{
    const round=regularLength+i+1;
    const games=pairs.map(([home,away])=>state.games.find(x=>x.round===round&&x.label===name&&x.home===home&&x.away===away)??{home,away,label:name,round});
    return {label:'Jornada '+(i+1),played:games.some(isPlayed),games};
  });
  return '<div class="comp-grid"><section class="fx-month">'+head+fxTable(table(pg),{zones:es56Zones(pg)})+'</section>'+
    '<section class="fx-month"><header><span>'+esc(name)+' · Jogos</span><small>Dia, hora e resultados</small></header>'+resultTabs('liga-'+pg,entries)+'</section></div>';
}

// --- apuramento de campeão (como na FPP: os 1.ºs das zonas jogam a duas voltas pelo título nacional) ---
const PT88_K=new Set(['p2c','p3c']);
Object.assign(IT59_LBL,{p2c:'Apuramento de Campeão da 2.ª Divisão',p3c:'Apuramento de Campeão da 3.ª Divisão'});
for(const k of PT88_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('p2c','p3c');
const PT88_T={p2c:{z:second,pg:promotion2,div:'2.ª Divisão',title:'Campeão Nacional da 2.ª Divisão'},p3c:{z:third,pg:promotion3,div:'3.ª Divisão',title:'Campeão Nacional da 3.ª Divisão'}};
for(const k of PT88_K)IT59_ML[k]={home:true,top:1,get D(){try{return ld52Dates(PT88_T[k].pg,LD52.epoca).map(t=>new Date(t).toISOString().slice(0,10));}catch(e){return ['2027-05-26'];}}};
function pt88Create(k){
  const T=PT88_T[k];
  if(T.z.some(g=>(state.groups[g]?.length??0)>1&&it59Pend(g)))return null;
  const c=candidates(),firsts=(k==='p2c'?c.up2:c.up3).filter(x=>x!=null);
  if(firsts.length<2)return it59Put(k,{y:state.year,k,none:true,done:true});
  const t=calendarDraw(state,'pt88-'+k,firsts);
  const o={y:state.year,k,teams:t,start:{},reg:{},rounds:fixtures(t,true),games:[],r:0,done:false,sh:0};
  o.sh=it59Shift(o,IT59_ML[k].D[0]);return it59Put(k,o);
}
it59Create=(prev=>function(k){
  if(!PT88_K.has(k))return prev(k);
  try{return pt88Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59MLEnd=(prev=>function(k,o){prev(k,o);if(PT88_K.has(k)&&o.order){o.champion=o.order[0]??null;o.finalist=o.order[1]??null;}})(it59MLEnd);
function pt88Done(){for(const k of PT88_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&pt88Done();})(it59Done);
function pt88News(o,subj,text,mine){try{if(mine||clubs[state.team]?.country===0)pushNews({kind:'club',mine:!!mine,team:mine?state.team:o.teams[0],subj,text});}catch(e){console.error(e);}}
it59CreateNews=(prev=>function(k,o){
  if(!PT88_K.has(k))return prev(k,o);
  if(o.none)return;
  const T=PT88_T[k],dd=t=>calendarFormat.format(t).slice(0,5),f0=it59MLFix(k,o,0)[0];
  pt88News(o,IT59_LBL[k]+': '+o.teams.map(id=>club(id)).join(', '),
    'Os campeões das zonas da '+T.div+' jogam entre si a duas voltas pelo título de campeão nacional'+(f0?', a começar a '+dd(it59FixDay(f0)):'')+'.',o.teams.includes(state.team));
})(it59CreateNews);
it59EndNews=(prev=>function(k,o){
  if(!PT88_K.has(k))return prev(k,o);
  if(o.none||o.champion==null)return;
  const T=PT88_T[k],me=state.team;
  pt88News(o,o.champion===me?club(me)+' é campeão nacional da '+T.div+'!':club(o.champion)+' é campeão nacional da '+T.div,
    jrO(o.champion,true)+' ganhou o apuramento de campeão da '+T.div+'. Classificação final: '+o.order.map((id,i)=>(i+1)+'.º '+club(id)).join(', ')+'.',o.teams.includes(me));
})(it59EndNews);
trophyFor=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(!k||!PT88_K.has(k))return prev(game);
  const o=it59Get(k);if(!o||!o.done||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:PT88_T[k].title,kind:'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state)return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of PT88_K){const o=it59Get(k);if(!o||!o.order)continue;
      if(!out.some(h=>h.year===y&&h.label===IT59_LBL[k]))out.push({year:y,kind:'league',label:IT59_LBL[k],podium:o.order.slice(0,3)});}
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
function pt88ChampSection(g){
  const k=second.includes(g)?'p2c':'p3c',T=PT88_T[k],D=IT59_ML[k].D,dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
  const info=(k==='p2c'?'Os primeiros elegíveis da Zona Norte e da Zona Sul jogam entre si a duas voltas':'Os primeiros elegíveis das quatro zonas jogam todos contra todos a duas voltas')+
    ', de '+dd(D[0])+' a '+dd(D.at(-1))+'. O primeiro é campeão nacional da '+T.div+'.';
  return it59MLSection(k,'Apuramento de Campeão',info,'Fica definido no fim da fase regular de todas as zonas.');
}
// histórico de cada zona com os campeões nacionais da divisão por baixo
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind),g=leagues.indexOf(label);
  if(kind!=='league'||!(second.includes(g)||third.includes(g)))return out;
  try{return out+prev(IT59_LBL[second.includes(g)?'p2c':'p3c'],'league');}catch(e){console.error(e);return out;}
})(compHistoryView);
// legenda das cores das fases de apuramento (a geral dizia «Sobe ou passa à fase seguinte»)
fr87Apply=(prev=>function(){
  prev();
  try{
    if(tab!=='Ligas'||!(second.includes(league)||third.includes(league)))return;
    const two=second.includes(league),c=document.querySelector('#app .app-content');if(!c)return;
    for(const s of c.querySelectorAll('section')){
      const h=s.querySelector(':scope>header>span')?.textContent.trim(),sp=s.querySelector('.fr87-leg>span');if(!h||!sp)continue;
      const t=h==='Apuramento de Campeão'?'Campeão nacional da '+(two?'2.ª':'3.ª')+' Divisão':h===leagues[pt88Pg(league)]?(two?'Sobe à 1.ª Divisão':'Sobem à 2.ª Divisão'):null;
      if(t)sp.lastChild.textContent=t;
    }
  }catch(e){console.error(e);}
})(fr87Apply);
standings=(prev=>function(){
  const out=prev();
  if(compView==='hist'||!(second.includes(league)||third.includes(league)))return out;
  try{return out+pt88Section(league)+pt88ChampSection(league);}catch(e){console.error(e);return out;}
})(standings);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.88 aplicado: apuramento de subida nas páginas da 2.ª e da 3.ª Divisão")
