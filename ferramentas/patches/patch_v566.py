"""V5.66 · Inglaterra: Premier League nas datas reais, Taça Nacional e ligas regionais como 2.ª divisão
(prévia `versoes/previa_inglaterra.html`; utilizador: «Sim, avança», emblemas autorizados, jogadores da federação e da World Skate).
Dados: England Roller Hockey (englandrollerhockey.org) → `ferramentas/inglaterra_baixar.py` → `base/inglaterra/erh_dados.json` →
`ferramentas/inglaterra_dados.py` → `base/inglaterra/inglaterra.json` → `ferramentas/build_db.py` (bloco V5.66).
- Premier League (grupo 7): os 90 jogos reais de 2026/27, cada um no seu dia (uma «jornada» por dia de jogos, 41 dias); os 6 jogos sem
  data certa passam para 17/04 e 24/04/2027. Épocas seguintes: mesmas datas um ano depois (`ld52Shift`); a equipa que sobe fica com
  os jogos da que desceu.
- Ligas regionais (grupos 44–46: Northern Counties, Eastern Counties, South Eastern Counties): 8 clubes novos e 10 equipas B, duas
  voltas em dias de torneio (sábado e domingo, datas reais da federação).
- Fim da época (`en66Season`): desce o último da Premier League se o melhor campeão regional que não seja equipa B puder subir.
- Taça Nacional (`enc`, motor IT59): 1.ª eliminatória 27/03, quartos 01/05, meias 15/05, final 29/05 («Grand Finals Day», campo neutro);
  jogo único em casa do primeiro sorteado; 4 primeiros da Premier League da época anterior isentos, 5.º–10.º e 2 clubes regionais.
- Histórico com os títulos antes do jogo; Taças › Inglaterra.
- Só em épocas começadas com esta versão (`state.en66s`); gravações antigas recebem os clubes novos (`en66Migrate`)."""
import json, pathlib, sys
from datetime import date, timedelta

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

EN = json.loads((ROOT / 'base' / 'inglaterra' / 'inglaterra.json').read_text(encoding="utf-8"))
ERH = json.loads((ROOT / 'base' / 'inglaterra' / 'erh_dados.json').read_text(encoding="utf-8"))
NAME = {'ECU': 'Ely & Chesterton', "King's Lynn RHC": 'King´s Lynn RHC', 'Herne Bay United RH&SC': 'Herne Bay United'}
gname = lambda n: NAME.get(n, n)

# --- Premier League 2026/27: jogos reais com data (o site lista-os sem datas na API; datas tiradas da página, guardadas no txt) ---
pl = []
for line in (ROOT / 'base' / 'inglaterra' / 'erh_premier_2026-27.txt').read_text(encoding='utf-8').splitlines():
    p = line.split('\t')
    if len(p) == 4 and (p[0][:2].isdigit() or p[0] == '-') and ' - ' in p[2] + ' - ' and p[1] != 'Home':
        d = None
        if p[0] != '-':
            dd, mm, yy = p[0][:10].split('/'); d = date(int(yy), int(mm), int(dd))
        pl.append([d, gname(p[1]), gname(p[3])])
assert len(pl) == 90, len(pl)
# 6 jogos sem data certa (site: 03/10/2027, 07/11/2027, 30/06/2030 e três sem data) → 17/04 e 24/04/2027 (prévia aprovada)
MOVE = {('Manchester RHC', 'RHC Invicta'): date(2027, 4, 17), ('Middlesbrough RHC', 'King´s Lynn RHC'): date(2027, 4, 17),
        ('Letchworth RHC', 'Soham RHC'): date(2027, 4, 17), ('Manchester RHC', 'Ely & Chesterton'): date(2027, 4, 24),
        ('King´s Lynn RHC', 'Letchworth RHC'): date(2027, 4, 24), ('Middlesbrough RHC', 'Soham RHC'): date(2027, 4, 24)}
for g in pl:
    if g[0] is None or g[0] > date(2027, 6, 30):
        g[0] = MOVE[(g[1], g[2])]
for d in {g[0] for g in pl}:
    teams = [t for g in pl if g[0] == d for t in g[1:]]
    assert len(teams) == len(set(teams)), d
PL_GAMES = sorted([[g[0].isoformat(), g[1], g[2]] for g in pl])

# --- ligas regionais: dias de torneio reais (domingo) → sábado e domingo ---
def wk(*ds):
    out = []
    for s in ds:
        d = date.fromisoformat(s); sat = d - timedelta(days=1) if d.weekday() == 6 else d
        out += [sat.isoformat(), (sat + timedelta(days=1)).isoformat()]
    return out
REG_DATES = {'Northern Counties': wk('2026-10-11', '2026-10-25', '2026-11-07', '2027-01-23', '2027-02-28'),
             'Eastern Counties': wk('2026-10-11', '2026-11-15', '2026-12-13', '2027-01-17', '2027-02-14', '2027-03-14', '2027-04-18'),
             'South Eastern Counties': wk('2026-10-11', '2026-11-22', '2027-01-17', '2027-03-21', '2027-05-09')}
cal = {k: {'jornadas': {str(i + 1): d for i, d in enumerate(v)}, 'total': len(v)} for k, v in REG_DATES.items()}

# --- 2025/26: classificação final da Premier League (para a Taça de 2026/27) ---
def table(games):
    t = {}
    for a, b, ga, gb in games:
        for x, f, c in ((a, ga, gb), (b, gb, ga)):
            r = t.setdefault(x, [0, 0, 0, 0])
            r[0] += 3 if f > c else 1 if f == c else 0; r[1] += f - c; r[2] += f; r[3] += 1
    return sorted(t, key=lambda x: (-t[x][0], -t[x][1], -t[x][2]))
pl25 = next(p for p in ERH['provas'] if p['epoca'] == '2025-26' and p['curto'] == 'PL')
ord25 = [gname(x) for x in table([(j[0], j[1], j[2], j[3]) for j in pl25['jogos'] if j[2] is not None and j[3] is not None])]
ncs = next(p for p in ERH['provas'] if p['epoca'] == '2025-26' and p['curto'] == 'NCS')
final_venue = [j for j in ncs['jogos'] if j[2] is not None][-1][4:6] if ncs['jogos'] else [None, None]

REGION = {c['nome']: c['regiao'] for c in EN['clubes']}
REGION.update({'Manchester RHC': 'N', 'Middlesbrough RHC': 'N', 'King´s Lynn RHC': 'E', 'Letchworth RHC': 'E', 'Soham RHC': 'E',
               'Ely & Chesterton': 'E', 'RHC Invicta': 'SE', 'Herne Bay United': 'SE', 'Herne Bay RHC': 'SE', 'Farnham RHC': 'SE'})
loc = [[c['nome'], c['cidade'], c['lat'], c['lng']] for c in EN['clubes'] if c['lat'] is not None]
DATA = dict(pl=PL_GAMES, ord25=ord25, reg25=['Sheffield Wildcats RHC', 'Cambridge & Cottenham RHC'], region=REGION,
            titles=[['Herne Bay United', 16], ['Southsea', 12], ['King´s Lynn RHC', 10], ['Middlesbrough RHC', 5], ['Wolverhampton', 3],
                    ['Grimsby RHC', 2], ['Bury St Edmunds', 1], ['Folkestone', 1], ['Letchworth RHC', 1], ['Halifax', 1]],
            venue=final_venue)

# --- texto do jogo ---
once("'Regionalliga West','Liga Regular'];", "'Regionalliga West','Liga Regular','Northern Counties','Eastern Counties','South Eastern Counties'];", 'leagues')
once("group===0||group===1||group===3||group===4||group===6||group===8?1:second.includes(group)||group===23||group===24||group===27||group===28||group===35||group===41||group===43?2:3;",
     "group===0||group===1||group===3||group===4||group===6||group===7||group===8?1:second.includes(group)||group===23||group===24||group===27||group===28||group===35||group===41||group===43||group===44||group===45||group===46?2:3;", 'division')
for pre, n in [('clubs[id].', 1), ('clubs[state.team].', 2), ('clubs[s.team].', 1), ('c.', 1), ('clubs[team]?.', 1), ('clubs[buyer].', 2)]:
    old = pre + 'country===6||' + pre + 'country===8'
    every(old, old + '||' + pre + 'country===7', n, 'pais-' + pre)
once("várias divisões em Portugal, Espanha, França, Itália, Alemanha e Chile.", "várias divisões em Portugal, Espanha, França, Itália, Alemanha, Chile e Inglaterra.", 'setup-texto')
once("s.ch63mig!==undefined||(i>=playerCount?", "s.ch63mig!==undefined||s.en66mig!==undefined||(i>=playerCount?", 'academy-check')
# migração do Chile: só o grupo do Chile (Inglaterra tem a sua)
once("const newIds=initialGroups.slice(43).flat().filter(id=>!s.groups.some(g=>g.includes(id)));",
     "const newIds=initialGroups.slice(43,44).flat().filter(id=>!s.groups.some(g=>g.includes(id)));", 'ch63-ids')
once("s.groups.push(...initialGroups.slice(43).map(g=>g.filter(id=>newIds.includes(id))));",
     "s.groups.push(...initialGroups.slice(43,44).map(g=>g.filter(id=>newIds.includes(id))));", 'ch63-push')
once("  try{ch63Migrate(s);}catch(e){console.error(e);}\n", "  try{ch63Migrate(s);}catch(e){console.error(e);}\n  try{en66Migrate(s);}catch(e){console.error(e);}\n", 'validate')
# Inglaterra entra nas listas de países com taças
every("[0,1,3,4,6,10]", "[0,1,3,4,6,7,10]", 10, 'cup-countries')
every("[own,0,1,3,4,6,10]", "[own,0,1,3,4,6,7,10]", 1, 'ixCompIndex')

JS = r"""
// ===== V5.66 · Inglaterra: Premier League nas datas reais, Taça Nacional e ligas regionais =====
SU56[7]=[7,44,45,46];
const EN66_G=[44,45,46],EN66_PL=7,EN66_DATA=__DATA__,EN66_RG={N:44,E:45,SE:46};
for(const [name,data] of Object.entries(__CAL__))LD52.ligas[name]=data;
LD52C.clear();LD52E.clear();
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===7&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:clubContinent(7)});
}
// equipas B e clubes sem cidade: a localização do clube principal
for(const c of clubs)if(c.country===7&&!travelLocations.has(c.id)&&parentOf.has(c.id)){const l=travelLocations.get(parentOf.get(c.id));if(l)travelLocations.set(c.id,{...l});}
function en66On(){return Array.isArray(state?.groups?.[46]);}
function en66Active(){return en66On()&&state.en66s===state.year;}
function en66By(n){return clubs.find(c=>c.country===7&&c.name===n)?.id;}
function en66H(){return state.en66h??={};}
function en66Dd(t){return calendarFormat.format(t).slice(0,5);}
function en66Region(id){
  const top=parentOf.get(id)??id,r=EN66_DATA.region[clubs[top]?.name]??EN66_DATA.region[clubs[id]?.name];
  if(r)return EN66_RG[r];
  const l=travelLocations.get(id);if(!l)return 45;
  return l.lat>=53?44:l.lng>-.3&&l.lat>51.7?45:46;
}
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(Array.isArray(s?.groups?.[46]))s.en66s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
it59Flex=(prev=>function(i){return prev(i)||(i>=44&&i<=46);})(it59Flex);
// --- Premier League: cada jogo no seu dia (uma «jornada» por dia de jogos) ---
const EN66S={key:'',v:null};
function en66Sched(){
  const T=groupTeams(EN66_PL);
  const key=state.year+'|'+T.join(',');
  if(EN66S.key===key)return EN66S.v;
  EN66S.key=key;EN66S.v=null;
  const names=[...new Set(EN66_DATA.pl.flatMap(g=>[g[1],g[2]]))];
  if(T.length!==names.length)return null;
  const map=new Map(),free=[...T].sort((a,b)=>a-b);
  for(const n of names){const id=en66By(n);if(id!=null&&T.includes(id)){map.set(n,id);free.splice(free.indexOf(id),1);}}
  for(const n of names)if(!map.has(n))map.set(n,free.shift());
  const days=[...new Set(EN66_DATA.pl.map(g=>g[0]))].sort();
  const rounds=days.map(d=>EN66_DATA.pl.filter(g=>g[0]===d).map(g=>[map.get(g[1]),map.get(g[2])]));
  EN66S.v={days,rounds};return EN66S.v;
}
function en66PlOn(g){return g===EN66_PL&&en66Active()&&!!en66Sched();}
leagueSchedule=(prev=>function(g){return en66PlOn(g)?en66Sched().rounds:prev(g);})(leagueSchedule);
ld52R=(prev=>function(g){return en66PlOn(g)?en66Sched().rounds.length:prev(g);})(ld52R);
ld52Base=(prev=>function(g,R){
  if(!en66PlOn(g))return prev(g,R);
  const d=en66Sched().days;
  if(R!==d.length)return prev(g,R);
  return d.map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
// --- fim da época: desce o último da Premier League, sobe o melhor campeão regional que não seja equipa B ---
function en66Champs(){
  return EN66_G.map(g=>{const r=table(g)[0];return r&&r.j>0?{id:r.id,g,ppg:r.p/r.j,gd:r.f-r.a}:null;}).filter(Boolean);
}
function en66Up(){
  const c=en66Champs().filter(x=>!parentOf.has(x.id)).sort((a,b)=>b.ppg-a.ppg||b.gd-a.gd||a.id-b.id);
  return c[0]??null;
}
function en66Season(groups){
  if(!en66On())return groups;
  try{
    const G=state.groups,up=en66Up(),down=table(EN66_PL).map(r=>r.id).at(-1);
    if(!up||down==null||!G[EN66_PL].includes(down)||!G[up.g].includes(up.id))return groups;
    const to=en66Region(down);
    groups[EN66_PL]=G[EN66_PL].filter(id=>id!==down).concat(up.id);
    groups[up.g]=(groups[up.g]??G[up.g]).filter(id=>id!==up.id);
    groups[to]=(groups[to]??G[to]).filter(id=>id!==down).concat(down);
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return en66Season(prev());})(nextPortugueseGroups);
// --- Taça Nacional (motor das provas de Itália) ---
Object.assign(IT59_LBL,{enc:'Taça Nacional de Inglaterra'});
IT59_K[IT59_LBL.enc]='enc';
IT59_ORDER.push('enc');
IT59_S.enc=[{name:'1.ª eliminatória',t:'one',D:['2027-03-27']},{name:'Quartos de final',t:'one',D:['2027-05-01']},
  {name:'Meias-finais',t:'one',D:['2027-05-15']},{name:'Final',t:'one',neutral:true,D:['2027-05-29']}];
function en66Prev(){
  const G=state.groups[EN66_PL],h=en66H()[state.year-1];
  let ord=[],reg=[];
  if(h?.ord?.length){ord=h.ord;reg=h.reg??[];}
  else if(state.year===2026){ord=EN66_DATA.ord25.map(en66By);reg=EN66_DATA.reg25.map(en66By);}
  ord=ord.filter(id=>id!=null&&G.includes(id));
  for(const id of [...G].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(!ord.includes(id))ord.push(id);
  reg=reg.filter(id=>id!=null&&!G.includes(id)&&!parentOf.has(id)&&EN66_G.some(g=>state.groups[g].includes(id))).slice(0,2);
  return {ord,reg};
}
function en66Draw(list,tag){
  const d=calendarDraw(state,'enc-'+state.year+'-'+tag,list);
  const out=[];for(let i=0;i+1<d.length;i+=2)out.push([d[i],d[i+1]]);return out;
}
function en66Create(){
  const {ord,reg}=en66Prev();
  if(ord.length<8)return it59Put('enc',{y:state.year,k:'enc',none:true,done:true});
  const b=6-reg.length,byes=ord.slice(0,b),r1=ord.slice(b).concat(reg);
  const o=it59Make('enc',ord.concat(reg),en66Draw(r1,'r1').map(([x,y],i)=>it59Ser(0,i,x,y,null,null)));
  o.seed={};o.byes=byes;
  o.lab=Object.fromEntries(ord.map((id,i)=>[id,(i+1)+'.º']).concat(reg.map(id=>[id,'Regional'])));
  o.sh=it59Shift(o,IT59_S.enc[0].D[0]);
  return it59Put('enc',o);
}
it59Create=(prev=>function(k){
  if(k!=='enc')return prev(k);
  if(!en66Active())return null;
  try{return en66Create();}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59Advance=(prev=>function(k,o){
  if(k!=='enc'||o?.k!=='enc')return prev(k,o);
  const st=o.st.length-1,ser=o.st[st],W=ser.map(s=>s.w);
  if(st===IT59_S.enc.length-1){const f=ser[0];o.champion=f.w;o.finalist=f.l;o.done=true;return;}
  const list=st===0?(o.byes??[]).concat(W):W;
  o.st.push(en66Draw(list,'r'+(st+2)).map(([x,y],i)=>it59Ser(st+1,i,x,y,null,null)));
})(it59Advance);
function en66Done(){if(!en66Active())return true;const o=it59Get('enc');return !!o&&(o.none||o.done);}
it59Done=(prev=>function(){return prev()&&en66Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o?.k==='enc')return clubs[state.team]?.country===7||(o.seeds??[]).includes(state.team);
  return prev(o);
})(it59Near);
// final no pavilhão do «Grand Finals Day» de 2026
gameVenue=(prev=>function(game){
  if(game?.neutral&&IT59_K[game?.label]==='enc'&&EN66_DATA.venue?.[0]){
    const base=[...travelLocations.values()].find(l=>l.city===EN66_DATA.venue[1])??travelLocations.get(state.groups[EN66_PL][0]);
    if(base)return {...base,city:EN66_DATA.venue[1]??base.city,name:EN66_DATA.venue[0],capacity:null};
  }
  return prev(game);
})(gameVenue);
// --- notícias da Taça ---
function en66News(subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===7)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function en66SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me||s.w==null)return;
  const sp=IT59_S.enc[s.st],opp=s.a===me?s.b:s.a,won=s.w===me,last=s.st===IT59_S.enc.length-1,L=IT59_LBL.enc;
  const g=o.games.at(-1),sc=g?' ('+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+(g.penalties?', nos penáltis':g.extraTime?', após prolongamento':'')+')':'';
  if(won&&last)return en66News(club(me)+' ganha a Taça Nacional!','Venceu '+jrO(opp)+' na final do «Grand Finals Day»'+sc+'.',true);
  if(won)return en66News(club(me)+' passa '+(sp.name==='Meias-finais'?'as meias-finais':sp.name==='Quartos de final'?'os quartos de final':'a 1.ª eliminatória')+' ('+L+')','Afastou '+jrO(opp)+sc+'.',true);
  if(last)return en66News(club(me)+' perde a final ('+L+')','Perdeu frente '+jrAo(opp)+sc+'.',true);
  en66News(club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')','Perdeu frente '+jrAo(opp)+sc+'.',true);
}
function en66CreateNews(k,o){
  if(!o||o.none)return;
  const s0=o.st[0],f=s0[0]&&it59Next('enc',s0[0]),d=f?en66Dd(it59FixDay(f)):'';
  const mine=(o.seeds??[]).includes(state.team);
  en66News('Taça Nacional '+state.year+'/'+String(state.year+1).slice(-2)+': sorteio da 1.ª eliminatória',
    'Os '+o.byes.length+' primeiros da Premier League da época passada entram nos quartos de final ('+o.byes.map(id=>club(id)).join(', ')+'). 1.ª eliminatória a '+d+', num só jogo: '+
    s0.map(s=>club(s.a)+' – '+club(s.b)).join(', ')+'. A final é a 29 de maio, no «Grand Finals Day».',mine,o.seeds[0]);
}
function en66EndNews(k,o){
  if(!o||o.none||o.champion==null||o.champion===state.team)return;
  en66News(club(o.champion)+' ganha a Taça Nacional',jrO(o.champion,true)+' venceu a final frente '+jrAo(o.finalist)+' no «Grand Finals Day».',o.finalist===state.team,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(k==='enc')return en66SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(k==='enc')return en66CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(k==='enc')return en66EndNews(k,o);return prev(k,o);})(it59EndNews);
// sorteio das rondas seguintes: notícia para a tua equipa
it59Advance=(prev=>function(k,o){
  const r=prev(k,o);
  try{
    if(k==='enc'&&o&&!o.done){
      const s=o.st.at(-1).find(x=>x.a===state.team||x.b===state.team),f=s&&it59Next('enc',s);
      if(f)en66News('Taça Nacional: '+club(f.home)+' – '+club(f.away),IT59_S.enc[s.st].name+' a '+en66Dd(it59FixDay(f))+', '+(f.neutral?'em campo neutro':f.home===state.team?'em casa':'fora')+'.',true);
    }
  }catch(e){console.error(e);}
  return r;
})(it59Advance);
// --- dias da Taça: o jogo do campeonato passa para o dia livre seguinte ---
const EN66T={st:null,key:'',m:new Map()};
function en66TeamDays(team){
  if(!en66Active())return null;
  const o=it59Get('enc'),key=state.year+'|'+(o?(o.games?.length??0)+'.'+(o.st?.length??0):'-');
  if(EN66T.st!==state||EN66T.key!==key){
    EN66T.st=state;EN66T.key=key;EN66T.m=new Map();
    const add=(id,d)=>{if(d==null||id==null)return;if(!EN66T.m.has(id))EN66T.m.set(id,new Set());EN66T.m.get(id).add(d);};
    if(o&&!o.none){for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}}
    for(const f of it59Pending())if(IT59_K[f.label]==='enc'){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
  }
  return EN66T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  const x=team==null||!state?null:en66TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  if(IT59_K[game?.label]!=='enc')return prev(game);
  const o=it59Get('enc');if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:game.label,kind:'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!en66Active())return;
    const out=state.compHistory??=[],y=state.year,o=it59Get('enc');
    if(o&&o.champion!=null&&!out.some(h=>h.year===y&&h.label===IT59_LBL.enc))out.push({year:y,kind:'cup',label:IT59_LBL.enc,podium:[o.champion,o.finalist].filter(x=>x!=null)});
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{
    if(en66On()){
      const H=en66H(),G=state.groups[EN66_PL];
      const reg=EN66_G.flatMap(g=>table(g).filter(r=>r.j>0).map(r=>({id:r.id,ppg:r.p/r.j,pos:table(g).indexOf(r)})))
        .filter(x=>!parentOf.has(x.id)).sort((a,b)=>a.pos-b.pos||b.ppg-a.ppg).map(x=>x.id);
      H[state.year]={ord:table(EN66_PL).map(r=>r.id),reg};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// --- classificação: notas e cores ---
es56Note=(prev=>function(g){
  if(g===EN66_PL&&en66On())return 'Duas voltas, cada jogo no dia marcado pela federação (há fins de semana com dois jogos). O 1.º é campeão. O último desce às ligas regionais se o melhor campeão regional que não seja equipa B subir.';
  if(EN66_G.includes(g)&&en66On())return 'Duas voltas em fins de semana de torneio. O melhor dos três campeões regionais que não seja equipa B sobe à Premier League.';
  return prev(g);
})(es56Note);
es56Zones=(prev=>function(g){
  if(g===EN66_PL&&en66On())return (i,n)=>i===0?'z-top':i===n-1&&en66Up()?'z-down':'';
  if(EN66_G.includes(g)&&en66On()){const rows=table(g),top=rows[0];return (i,n)=>i===0&&top&&!parentOf.has(top.id)?'z-top':'';}
  return prev(g);
})(es56Zones);
// --- histórico: títulos antes do jogo ---
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  if(label!==leagues[EN66_PL])return out;
  try{
    const cell=n=>{const id=en66By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
    return out+'<section class="fx-month"><header><span>Títulos antes do jogo</span><small>England Roller Hockey · liga desde 1930</small></header>'+
      '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Clube</th><th>🏆 Títulos</th></tr></thead><tbody>'+
      EN66_DATA.titles.map(([n,t])=>'<tr>'+cell(n)+'<td>'+t+(n==='King´s Lynn RHC'?' (dez seguidos, o último em 2025/26)':'')+'</td></tr>').join('')+'</tbody></table></div></section>';
  }catch(e){console.error(e);return out;}
})(compHistoryView);
// --- Taças › Inglaterra ---
const EN66_TXT='Os 10 clubes da Premier League e os 2 melhores clubes das ligas regionais (sem equipas B). Os 4 primeiros da Premier League da época anterior entram nos quartos de final; os outros jogam a 1.ª eliminatória. Sorteio em cada ronda, jogo único em casa do primeiro sorteado (empate: prolongamento e penáltis). Final no «Grand Finals Day», em campo neutro.';
countryCups=(prev=>function(country){
  if(country!==7)return prev(country);
  return [{rule:{label:IT59_LBL.enc,title:EN66_TXT,country:7},cup:null,intro:''}];
})(countryCups);
function en66Page(){
  cupPick=IT59_LBL.enc;
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,3,4,6,7,10].map(id=>option(id,countries[id],7)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+option(cupPick,cupPick,cupPick)+'</select>';
  const season='Taças · Inglaterra · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const o=it59Get('enc');
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Campeão · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const dd=iso=>calendarFormat.format(it59D(iso,o)).slice(0,5);
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(EN66_TXT)+'</p>'+
    it59BracketSection('enc','Taça Nacional','1.ª eliminatória '+dd('2027-03-27')+', quartos '+dd('2027-05-01')+', meias-finais '+dd('2027-05-15')+', final '+dd('2027-05-29')+(EN66_DATA.venue?.[0]?' ('+EN66_DATA.venue[0]+')':'')+'.','O quadro fica definido no início da época.');
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==7||compView==='hist')return prev();
  if(!en66Active())return compSwitch()+compHero(IT59_LBL.enc,'Taças · Inglaterra','')+'<section class="fx-month"><header><span>Taça Nacional</span></header><p class="fx-empty">A Taça Nacional entra no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+en66Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
// --- gravações antigas: entram os clubes novos de Inglaterra ---
function en66Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==44)return;
  const newIds=initialGroups.slice(44).flat().filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(...initialGroups.slice(44).map(g=>g.filter(id=>newIds.includes(id))));
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.en66mig=year;
}
"""
JS = JS.replace('__CAL__', json.dumps(cal, ensure_ascii=False)).replace('__LOC__', json.dumps(loc, ensure_ascii=False)) \
       .replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.66 aplicado: Premier League", PL_GAMES[0][0], "a", PL_GAMES[-1][0], "em", len({g[0] for g in PL_GAMES}), "dias; ordem 2025/26:", ord25[:4], "…; final em", final_venue)
