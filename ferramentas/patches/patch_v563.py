"""V5.63 · Chile: Liga de Honor e Liga Regular (prévia `versoes/previa_chile.html` aprovada pelo utilizador a 05/12/2026,
«não, fica como disseste. avança»; histórico com uma linha por torneio).
Dados: site da federação chilena (mashockey.cl) → `ferramentas/chile_dados.py` → `base/chile/chile.json` → `ferramentas/build_db.py`
(7 clubes novos no fim da lista, grupo 43 'Liga Regular': Palestino, Kellun, HC San Jorge, Rhinos PAC e as equipas B de León Prado,
Red Star e Thomas Bata; jogadores inventados + 4 jogadores da seleção que não estavam no jogo; emblemas em `base/emblemas/`).
- Cada época do jogo = Clausura (jornadas 1–14, setembro a dezembro, às sextas; Liga Regular ao sábado) + Apertura (jornadas 15–28,
  março a julho, datas reais de 2026 passadas para 2027). 4 voltas no total; cada torneio tem o seu campeão
  («Clausura da Liga de Honor», «Apertura da Liga de Honor»).
- A tabela do ano (os dois somados, `table`) decide subidas/descidas, provas sul-americanas e objetivos: desce o último da Honor,
  sobe o 1.º da Regular que não seja equipa B. Sem descidas da Regular.
- Classificação com 3 separadores (Clausura · Apertura · Tabela do ano); jornadas com o nome do torneio; histórico com uma linha por
  torneio («Clausura 2026», «Apertura 2027»); palmarés com o ano do torneio.
- Só ativo em épocas que começaram com a Liga Regular (`state.ch63s`); gravações antigas recebem os clubes novos (`ch63Migrate`)."""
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

CL = json.loads((ROOT / 'base' / 'chile' / 'chile.json').read_text(encoding="utf-8"))
# Liga de Honor: Clausura às sextas a partir de 18/09 (o real começa a 30/07, antes da época do jogo); Apertura = datas reais de 2026
# passadas para 2027 (mesmo dia da semana), as 2 últimas estimadas. Liga Regular: no dia a seguir (sábado).
claus = [date(2026, 9, 18) + timedelta(weeks=i) for i in range(14)]
apert = [date(2026, m, d) + timedelta(days=364) for m, d in [(3, 20), (3, 27), (4, 10), (4, 17), (4, 24), (5, 8), (5, 15), (5, 22), (5, 29),
                                                             (6, 5), (6, 12), (6, 19), (6, 26), (7, 3)]]
honor = [d.isoformat() for d in claus + apert]
regular = [(d + timedelta(days=1)).isoformat() for d in claus + apert]
assert all(date.fromisoformat(x).weekday() == 4 for x in honor), honor
cal = {'8': honor, '43': regular}
loc = [[c['nome'], c['cidade'], c['lat'], c['lng']] for c in CL['clubes']]

# --- texto do jogo ---
once("'2. Bundesliga','Regionalliga West'];", "'2. Bundesliga','Regionalliga West','Liga Regular'];", 'leagues')
once("const division=group=>group===0||group===1||group===3||group===4||group===6?1:second.includes(group)||group===23||group===24||group===27||group===28||group===35||group===41?2:3;",
     "const division=group=>group===0||group===1||group===3||group===4||group===6||group===8?1:second.includes(group)||group===23||group===24||group===27||group===28||group===35||group===41||group===43?2:3;", 'division')
for old, n, label in [
        ("clubs[id].country===4||clubs[id].country===6?division(group)", 1, 'clubTier'),
        ("clubs[state.team].country===4||clubs[state.team].country===6?Math.sign", 1, 'movement'),
        ("clubs[s.team].country===4||clubs[s.team].country===6)&&", 1, 'survival'),
        ("c.country===4||c.country===6?(tier===1?", 1, 'status'),
        ("clubs[team]?.country===4||clubs[team]?.country===6?clubTier", 1, 'trTier'),
        ("clubs[buyer].country===4||clubs[buyer].country===6)&&clubs[seller]?.country===clubs[buyer].country&&myTier>hisTier", 1, 'block-desce'),
        ("clubs[buyer].country===4||clubs[buyer].country===6)&&seller!==freeAgent", 1, 'movesDown'),
        ("clubs[state.team].country===4||clubs[state.team].country===6?' · '+leagues[teamGroup()]", 1, 'identity')]:
    pre = old.split('country===6')[0].rsplit('||', 1)[1]
    every(old, old.replace(pre + 'country===6', pre + 'country===6||' + pre + 'country===8'), n, label)
once("três divisões em Portugal, Espanha, França, Itália e Alemanha.", "várias divisões em Portugal, Espanha, França, Itália, Alemanha e Chile.", 'setup-texto')
once("s.fr61mig!==undefined||s.de62mig!==undefined||(i>=playerCount?", "s.fr61mig!==undefined||s.de62mig!==undefined||s.ch63mig!==undefined||(i>=playerCount?", 'academy-check')
# migração da Alemanha: só os grupos da Alemanha (o Chile tem a sua)
once("const newIds=initialGroups.slice(41).flat().filter(id=>!s.groups.some(g=>g.includes(id)));",
     "const newIds=initialGroups.slice(41,43).flat().filter(id=>!s.groups.some(g=>g.includes(id)));", 'de62-ids')
once("s.groups.push(...initialGroups.slice(41).map(g=>g.filter(id=>newIds.includes(id))));",
     "s.groups.push(...initialGroups.slice(41,43).map(g=>g.filter(id=>newIds.includes(id))));", 'de62-push')
once("  try{de62Migrate(s);}catch(e){console.error(e);}\n", "  try{de62Migrate(s);}catch(e){console.error(e);}\n  try{ch63Migrate(s);}catch(e){console.error(e);}\n", 'validate')

JS = r"""
// ===== V5.63 · Chile: Liga de Honor e Liga Regular, Clausura e Apertura =====
SU56[8]=[8,43];
const CH63_G=[8,43],CH63_D=__CAL__,CH63_T=['Clausura','Apertura'];
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===8&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:clubContinent(8)});
}
function ch63On(){return Array.isArray(state?.groups?.[43]);}
function ch63Active(){return ch63On()&&state.ch63s===state.year;}
function ch63Is(g){return CH63_G.includes(g)&&ch63Active();}
function ch63N(g){return ld52R(g)/2;}
function ch63Half(g,round){return round>ch63N(g)?1:0;}
function ch63Lbl(g,half){return CH63_T[half]+' da '+leagues[g];}
function ch63Year(half,y=state.year){return y+half;}
function ch63Games(g,half){const n=ch63N(g);return state.games.filter(x=>x.label===leagues[g]&&Number.isInteger(x.round)&&(half?x.round>n:x.round<=n));}
function ch63Table(g,half){return competitionTable(groupTeams(g),ch63Games(g,half));}
function ch63Done(g,half){
  const n=ch63N(g),sch=leagueSchedule(g).slice(half?n:0,half?2*n:n);
  const need=sch.reduce((s,r)=>s+r.length,0);
  return need>0&&ch63Games(g,half).filter(isPlayed).length>=need;
}
function ch63Cur(g){return ld52Played(g)>ch63N(g)?1:0;}
for(const g of CH63_G)for(const h of [0,1])if(competitionLogos[leagues[g]]&&!competitionLogos[ch63Lbl(g,h)])competitionLogos[ch63Lbl(g,h)]=competitionLogos[leagues[g]];
// a época começa com a Liga Regular: só então valem os dois torneios e as datas novas
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(Array.isArray(s?.groups?.[43]))s.ch63s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// --- 4 voltas: Clausura (2) + Apertura (2) ---
ld52R=(prev=>function(g){const r=prev(g);return CH63_G.includes(g)&&ch63Active()&&r%2===0?r*2:r;})(ld52R);
leagueSchedule=(prev=>function(g){
  const s=prev(g);
  if(!CH63_G.includes(g)||!ch63Active()||!s.length)return s;
  return s.concat(s.map(r=>r.map(([h,a])=>[h,a])));
})(leagueSchedule);
ld52Base=(prev=>function(g,R){
  const L=CH63_D[g];
  if(!L||!ch63Active()||R!==L.length)return prev(g,R);
  return L.map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
// --- campeão de cada torneio ---
trophyFor=(prev=>function(game){
  const g=leagues.indexOf(game?.label);
  if(!ch63Is(g))return prev(game);
  if(!Number.isInteger(game.round)||![game.home,game.away].includes(state.team))return null;
  const half=ch63Half(g,game.round);
  if(teamCalendar().some(x=>x.label===game.label&&!isPlayed(x)&&Number.isInteger(x.round)&&ch63Half(g,x.round)===half))return null;
  const leader=ch63Table(g,half)[0];
  if(leader&&leader.j>0&&[game.home,game.away].includes(leader.id))
    return {team:leader.id,loser:leader.id===game.home?game.away:game.home,label:ch63Lbl(g,half),kind:'league'};
  return null;
})(trophyFor);
function ch63Check(){
  if(!state||!ch63Active())return;
  const out=state.compHistory??=[],y=state.year;
  for(const g of CH63_G)for(const half of [0,1]){
    const L=ch63Lbl(g,half);
    if(out.some(h=>h.year===y&&h.label===L)||!ch63Done(g,half))continue;
    const rows=ch63Table(g,half);if(!rows.length)continue;
    out.push({year:y,kind:'league',label:L,podium:rows.slice(0,3).map(r=>r.id)});
    try{
      const me=state.team,ch=rows[0].id,mine=ch===me;
      if(clubs[me]?.country===8||rows.some(r=>r.id===me)){
        const yy=ch63Year(half,y),pos=rows.findIndex(r=>r.id===me);
        pushNews({kind:'club',mine:mine||pos>=0,team:mine?me:ch,
          subj:club(ch)+(mine?' é campeão do ':' ganha o ')+CH63_T[half]+' '+yy+' da '+leagues[g]+(mine?'!':''),
          text:jrO(ch,true)+' acabou o '+CH63_T[half]+' em 1.º lugar, com '+rows[0].p+' pontos ('+rows[0].v+' vitórias em '+rows[0].j+' jogos)'+
            (rows[1]?'; '+jrO(rows[1].id)+' foi 2.º com '+rows[1].p+'.':'.')+
            (pos>0&&!mine?' '+jrO(me,true)+' acabou em '+(pos+1)+'.º.':'')+
            (half===0?' O Apertura começa em março; a tabela do ano soma os dois torneios.':'')});
      }
    }catch(e){console.error(e);}
  }
}
ld52CatchUp=(prev=>function(day){const r=prev(day);try{ch63Check();}catch(e){console.error(e);}return r;})(ld52CatchUp);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!ch63Active())return;
    const y=state.year,names=CH63_G.map(g=>leagues[g]);
    state.compHistory=(state.compHistory??[]).filter(h=>!(h.year===y&&names.includes(h.label)));
    ch63Check();
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
// histórico da liga: uma linha por torneio («Clausura 2026», «Apertura 2027»)
compHistoryView=(prev=>function(label,kind){
  const g=leagues.indexOf(label);
  if(!CH63_G.includes(g)||!ch63On())return prev(label,kind);
  const L=[ch63Lbl(g,0),ch63Lbl(g,1)];
  const rows=(state.compHistory??[]).filter(h=>h.label===label||L.includes(h.label))
    .map(h=>({h,half:L.indexOf(h.label)}))
    .sort((a,b)=>b.h.year-a.h.year||b.half-a.half);
  const name=x=>x.half<0?x.h.year+'/'+String(x.h.year+1).slice(-2):CH63_T[x.half]+' '+ch63Year(x.half,x.h.year);
  const cell=id=>id==null?'<td>—</td>':'<td>'+crestBadge(id,22)+' '+esc(club(id))+'</td>';
  return '<section class="fx-month"><header><span>Histórico · '+esc(label)+'</span><small>'+rows.length+(rows.length===1?' torneio registado':' torneios registados')+'</small></header>'+
    (rows.length?'<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Torneio</th><th>🥇 1.º</th><th>🥈 2.º</th><th>🥉 3.º</th></tr></thead><tbody>'+
      rows.map(x=>'<tr><td>'+name(x)+'</td>'+[0,1,2].map(i=>cell(x.h.podium[i])).join('')+'</tr>').join('')+'</tbody></table></div>':
      '<p class="fx-empty">Ainda sem histórico. O primeiro registo entra quando acabar o Clausura.</p>')+'</section>';
})(compHistoryView);
// palmarés: o ano do torneio em vez da época
palmaresHtml=(prev=>function(id){
  const out=prev(id);
  try{
    return out.split('<div class="pl-comp">').map(b=>{
      const m=b.match(/<b>(Clausura|Apertura) da /);if(!m)return b;
      const k=m[1]==='Apertura'?1:0;
      return b.replace(/(<span>)([\d\/, ]+)(<\/span><\/div>)/g,(all,a,ys,c)=>a+ys.split(', ').map(s=>String(Number(s.slice(0,4))+k)).join(', ')+c);
    }).join('<div class="pl-comp">');
  }catch(e){console.error(e);return out;}
})(palmaresHtml);
// --- classificação: Clausura · Apertura · Tabela do ano ---
const CH63V={g:null,t:null};
es56Note=(prev=>function(g){
  if(!ch63Is(g))return prev(g);
  if(g===8)return 'Tabela do ano (Clausura + Apertura). O último desce à Liga Regular.';
  return 'Tabela do ano (Clausura + Apertura). Sobe à Liga de Honor o 1.º que não seja equipa B. Não há descidas.';
})(es56Note);
es56Zones=(prev=>function(g){
  if(!ch63Is(g))return prev(g);
  if(g===8)return (i,n)=>i===n-1?'z-down':'';
  const rows=table(43).map(r=>r.id),ok=rows.find(id=>!parentOf.has(id));
  return (i,n)=>rows[i]===ok?'z-top':'';
})(es56Zones);
function ch63Note(g,half){
  const y=state.year,d=ch63N(g);
  return half===0?'Clausura '+y+': jornadas 1 a '+d+', de setembro a dezembro. O 1.º é campeão do Clausura.':
    'Apertura '+(y+1)+': jornadas '+(d+1)+' a '+(2*d)+', de março a julho. O 1.º é campeão do Apertura.';
}
standings=(prev=>function(){
  const out=prev();
  if(!ch63Is(league)||compView==='hist')return out;
  try{
    const g=league,cur=ch63Cur(g),tab=CH63V.g===g&&CH63V.t!=null?CH63V.t:cur;
    const names=['Clausura '+state.year,'Apertura '+(state.year+1),'Tabela do ano'];
    const rows=tab===2?table(g):ch63Table(g,tab);
    const sw='<div class="fx-switch" data-nolink>'+names.map((n,i)=>'<button data-ch63="'+i+'"'+(i===tab?' class="on" aria-pressed="true"':'')+'>'+n+'</button>').join('')+'</div>';
    const sec='<section class="fx-month"><header><span>Classificação</span><small>'+esc(tab===2?es56Note(g):ch63Note(g,tab))+'</small></header>'+sw+
      fxTable(rows,{zones:tab===2?es56Zones(g):(i)=>i===0&&rows[0]?.j>0?'z-top':''})+'</section>';
    const a=out.indexOf('<section class="fx-month"><header><span>Classificação</span>'),b=out.indexOf('<section class="fx-month"><header><span>Jornadas</span>');
    if(a<0||b<a)return out;
    return out.slice(0,a)+sec+out.slice(b);
  }catch(e){console.error(e);return out;}
})(standings);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ch63]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  CH63V.g=league;CH63V.t=Number(b.dataset.ch63);render();
},true);
// jornadas com o nome do torneio
resultTabs=(prev=>function(scope,entries,...a){
  const m=/^liga-(\d+)$/.exec(scope),g=m?Number(m[1]):-1;
  if(!ch63Is(g)||!Array.isArray(entries))return prev(scope,entries,...a);
  const n=ch63N(g);
  return prev(scope,entries.map((e,i)=>({...e,label:(i<n?'Clausura · J':'Apertura · J')+(i<n?i+1:i-n+1)})),...a);
})(resultTabs);
// títulos do treinador: em vez da «Liga de Honor» (1.º da tabela do ano), os torneios que ganhou
coachSeasonSummary=(prev=>function(...a){
  const r=prev.apply(this,a);
  try{
    if(!ch63Active()||!r||!Array.isArray(r.titles))return r;
    const names=CH63_G.map(g=>leagues[g]);
    r.titles=r.titles.filter(t=>!names.includes(t));
    for(const g of CH63_G)for(const half of [0,1]){
      if(!ch63Done(g,half))continue;
      const n=ch63N(g),lead=ch63Table(g,half)[0];
      if(lead&&lead.id===coachAt(state.year,(half+1)*n-1))r.titles.push(ch63Lbl(g,half));
    }
  }catch(e){console.error(e);}
  return r;
})(coachSeasonSummary);
fxStage=(prev=>function(g){
  const grp=leagues.indexOf(g?.label);
  if(g?.stage||!ch63Is(grp)||!Number.isInteger(g.round))return prev(g);
  const n=ch63N(grp);return g.round>n?'Apertura · J'+(g.round-n):'Clausura · J'+g.round;
})(fxStage);
// --- fim da época: desce o último da Honor, sobe o 1.º da Regular que não seja equipa B ---
function ch63Season(groups){
  if(!ch63On())return groups;
  try{
    const G=state.groups,r1=table(8).map(r=>r.id),r2=table(43).map(r=>r.id);
    const up=r2.find(id=>!parentOf.has(id)),down=r1.at(-1);
    if(up==null||down==null||!G[8].includes(down)||!G[43].includes(up))return groups;
    groups[8]=G[8].filter(id=>id!==down).concat(up);
    groups[43]=G[43].filter(id=>id!==up).concat(down);
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return ch63Season(prev());})(nextPortugueseGroups);
// --- gravações antigas: entram os clubes novos do Chile ---
function ch63Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==43)return;
  const newIds=initialGroups.slice(43).flat().filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(...initialGroups.slice(43).map(g=>g.filter(id=>newIds.includes(id))));
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.ch63mig=year;
}
"""
JS = JS.replace('__CAL__', json.dumps(cal, ensure_ascii=False)).replace('__LOC__', json.dumps(loc, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.63 aplicado:", len(loc), "localizações; Honor", honor[0], '…', honor[-1], '; Regular', regular[0], '…', regular[-1])
