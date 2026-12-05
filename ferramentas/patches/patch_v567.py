"""V5.67 · Brasil: Campeonato Brasileiro com fase de grupos ao longo da época e a semana final real (prévia `versoes/previa_brasil.html`;
utilizador: «B, recomendado» e «Emblemas: podes ir busca-los»).
Dados: Confederação Skate Brasil (csb.esp.br) — regulamento, quadro e súmulas do Brasileiro 2026 (Santos) → `base/brasil/brasil.json`
(`ferramentas/brasil_dados.py`); campeões 1972–2025 da Wikipédia (en: Brazilian Roller Hockey National Championship).
- Fase de grupos (proposta): 2 grupos de 4 pela classificação final do ano anterior (A = 1.º, 4.º, 5.º, 8.º; B = 2.º, 3.º, 6.º, 7.º),
  4 voltas, 12 jornadas aos sábados de 07/11/2026 a 10/04/2027 (`br67Sched`).
- Semana final (como em Santos 2026) numa cidade-sede que roda entre os clubes: quartos cruzados (1.º A × 4.º B, 1.º B × 4.º A,
  2.º A × 3.º B, 2.º B × 3.º A) a 29/04, meias-finais e meias do 5.º–8.º a 30/04, final, 3.º, 5.º e 7.º lugar a 01/05/2027.
  Empate = prolongamento e penáltis. Motor das provas de Itália (`IT59_*`): `bcf` (quadro principal), `b3l`, `b58`, `b7l`.
- A classificação final (campeão, finalista, 3.º…8.º) passa a ser a tabela da liga (objetivos, provas sul-americanas, histórico).
- Só em épocas começadas com esta versão (`state.br67s`); gravações antigas acabam a época como estava (liga de 2 voltas)."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

BR = json.loads((ROOT / 'base' / 'brasil' / 'brasil.json').read_text(encoding="utf-8"))
GROUP_DAYS = ['2026-11-07', '2026-11-21', '2026-12-05', '2026-12-12', '2027-01-09', '2027-01-23', '2027-02-06', '2027-02-20',
              '2027-03-06', '2027-03-20', '2027-04-03', '2027-04-10']
S, P, C, I, M, SP, SA, PT = 'Sertãozinho HC', 'Sport', 'Clube Português', 'Internacional de Regatas', 'Mogiana HC', 'Sport', 'Santos', 'Portuguesa'
RS, PA, SM, CO = '*Regatas Santista', '*Palmeiras', '*Smar', '*Corrêas'
CHAMPS = {1972: RS, 1974: RS, 1978: PA, 1980: C, 1981: C, 1982: PT, 1983: I, 1984: I, 1985: S, 1986: S, 1987: S, 1988: SM, 1989: S,
          1990: S, 1991: S, 1992: S, 1993: SP, 1994: PA, 1995: S, 1996: S, 1997: SP, 1998: C, 1999: S, 2000: C, 2001: S, 2002: CO,
          2003: S, 2004: S, 2005: S, 2006: S, 2007: S, 2008: S, 2009: S, 2010: SP, 2011: CO, 2012: S, 2013: SP, 2014: SP, 2015: M,
          2016: M, 2017: PT, 2018: SP, 2019: S, 2021: S, 2022: I, 2023: S, 2024: I, 2025: SP, 2026: S}
FINALISTS = {2025: M, 2026: C}
SEDES = {2025: 'Recife', 2026: 'Santos'}
DATA = dict(ord=BR['classificacao']['2026'], champs=[[y, c, FINALISTS.get(y), SEDES.get(y)] for y, c in sorted(CHAMPS.items(), reverse=True)],
            hosts=[S, 'Teresópolis HC', C, I, M, SP, SA, PT])

JS = r"""
// ===== V5.67 · Brasil: fase de grupos ao longo da época e semana final do Campeonato Brasileiro =====
JR_FEM_W.add('Portuguesa');
// Santos é preto e branco: as cores tiradas do emblema dão sempre um tom (o dourado da coroa); fica o tom neutro escuro do jogo
const BR67_SANTOS=clubs.find(c=>c.country===9&&c.name==='Santos')?.id;
function br67Tint(){if(BR67_SANTOS!=null&&clubTints.get(BR67_SANTOS)!==neutralTint)clubTints.set(BR67_SANTOS,neutralTint);}
crestTint=(prev=>function(team){br67Tint();return prev(team);})(crestTint);
applyClubTint=(prev=>function(team){br67Tint();return prev(team);})(applyClubTint);
const BR67_G=17,BR67_K=new Set(['bcf','b3l','b58','b7l']),BR67_DATA=__DATA__,BR67_DAYS=__DAYS__;
function br67On(s=state){return Array.isArray(s?.groups?.[BR67_G])&&s.groups[BR67_G].length===8;}
function br67Active(){return br67On()&&state.br67s===state.year;}
function br67By(n){return clubs.find(c=>c.country===9&&c.name===n)?.id;}
function br67Dd(t){return calendarFormat.format(t).slice(0,5);}
// grupos pela classificação final do ano anterior, em serpentina (A = 1.º, 4.º, 5.º, 8.º; B = 2.º, 3.º, 6.º, 7.º)
function br67Groups(s=state){
  if(s.br67g?.y===s.year)return s.br67g;
  const G=s.groups[BR67_G],h=s.br67h?.[s.year-1];
  let ord=(h?.length?h:s.year===2026?BR67_DATA.ord.map(br67By):[]).filter(id=>id!=null&&G.includes(id));
  for(const id of [...G].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(!ord.includes(id))ord.push(id);
  const A=[ord[0],ord[3],ord[4],ord[7]],B=[ord[1],ord[2],ord[5],ord[6]];
  return s.br67g={y:s.year,A,B};
}
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(br67On(s)){s.br67s=s.year;br67Groups(s);}}catch(e){console.error(e);}
  return r;
})(startSeason);
// 4 voltas dentro de cada grupo: 12 jornadas com 2 jogos de cada grupo
function br67Sched(){
  const {A,B}=br67Groups(),rr=([a,b,c,d])=>[[[a,b],[c,d]],[[d,a],[b,c]],[[a,c],[b,d]]];
  const ra=rr(A),rb=rr(B),rev=r=>r.map(([x,y])=>[y,x]),out=[];
  for(let cyc=0;cyc<4;cyc++)for(let i=0;i<3;i++){const x=cyc%2?rev(ra[i]):ra[i],y=cyc%2?rev(rb[i]):rb[i];out.push([...x,...y]);}
  return out;
}
function br67GOn(g){return g===BR67_G&&br67Active();}
leagueSchedule=(prev=>function(g){return br67GOn(g)?br67Sched():prev(g);})(leagueSchedule);
ld52R=(prev=>function(g){return br67GOn(g)?BR67_DAYS.length:prev(g);})(ld52R);
ld52Base=(prev=>function(g,R){
  if(!br67GOn(g)||R!==BR67_DAYS.length)return prev(g,R);
  return BR67_DAYS.map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
function br67GroupGames(){return state.games.filter(g=>g.label===leagues[BR67_G]&&isPlayed(g));}
function br67GroupRows(ids){return competitionTable(ids,br67GroupGames());}
// --- semana final (motor das provas de Itália) ---
Object.assign(IT59_LBL,{bcf:'Fase final do Campeonato Brasileiro',b3l:'3.º lugar do Campeonato Brasileiro',
  b58:'5.º a 8.º lugar do Campeonato Brasileiro',b7l:'7.º lugar do Campeonato Brasileiro'});
for(const k of BR67_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('bcf','b58','b3l','b7l');
Object.assign(IT59_S,{
  bcf:[{name:'Quartos de final',t:'one',neutral:true,D:['2027-04-29']},{name:'Meias-finais',t:'one',neutral:true,D:['2027-04-30']},
       {name:'Final',t:'one',neutral:true,D:['2027-05-01']}],
  b58:[{name:'Meias-finais do 5.º ao 8.º',t:'one',neutral:true,D:['2027-04-30']},{name:'5.º lugar',t:'one',neutral:true,D:['2027-05-01']}],
  b3l:[{name:'3.º lugar',t:'one',neutral:true,D:['2027-05-01']}],
  b7l:[{name:'7.º lugar',t:'one',neutral:true,D:['2027-05-01']}]
});
function br67Host(year=state.year){
  const G=state.groups[BR67_G],ids=BR67_DATA.hosts.map(br67By).filter(id=>id!=null&&G.includes(id));
  return ids.length?ids[(year-2026)%ids.length]:G[0];
}
function br67Create(k){
  const none=()=>it59Put(k,{y:state.year,k,none:true,done:true});
  if(k==='bcf'){
    if(it59Pend(BR67_G))return null;
    const {A,B}=br67Groups(),a=br67GroupRows(A).map(r=>r.id),b=br67GroupRows(B).map(r=>r.id);
    if(a.length<4||b.length<4)return none();
    const s=[a[0],b[0],a[1],b[1],a[2],b[2],a[3],b[3]];
    const o=it59Make(k,s,[it59Ser(0,0,a[0],b[3],1,8),it59Ser(0,1,b[0],a[3],2,7),it59Ser(0,2,a[1],b[2],3,6),it59Ser(0,3,b[1],a[2],4,5)]);
    o.lab=Object.fromEntries([...a.map((id,i)=>[id,(i+1)+'.º A']),...b.map((id,i)=>[id,(i+1)+'.º B'])]);
    o.host=br67Host();o.sh=it59Shift(o,IT59_S.bcf[0].D[0]);return it59Put(k,o);
  }
  const m=it59Get('bcf');if(!m)return null;if(m.none)return none();
  const sub=(st,list)=>{
    const o=it59Make(k,list,[]);o.seed=Object.fromEntries(list.map(id=>[id,m.seed[id]]));o.lab=Object.fromEntries(list.map(id=>[id,m.lab?.[id]??'']));
    o.st[0]=st(o);o.host=m.host;o.sh=m.sh;return it59Put(k,o);
  };
  if(k==='b58'){
    if(!m.st[0]||m.st[0].some(s=>s.w==null))return null;
    const L=m.st[0].map(s=>s.l);
    return sub(o=>[it59Pair(o,L[0],L[3],0,0),it59Pair(o,L[1],L[2],0,1)],L);
  }
  if(k==='b3l'){
    if(!m.st[1]||m.st[1].some(s=>s.w==null))return null;
    const L=m.st[1].map(s=>s.l);
    return sub(o=>[it59Pair(o,L[0],L[1],0,0)],L);
  }
  if(k==='b7l'){
    const q=it59Get('b58');if(!q)return null;if(q.none)return none();
    if(!q.st[0]||q.st[0].some(s=>s.w==null))return null;
    const L=q.st[0].map(s=>s.l);
    return sub(o=>[it59Pair(o,L[0],L[1],0,0)],L);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!BR67_K.has(k))return prev(k);
  if(!br67Active())return null;
  try{return br67Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
function br67Done(){if(!br67Active())return true;for(const k of BR67_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&br67Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&BR67_K.has(o.k))return clubs[state.team]?.country===9||(o.seeds??[]).includes(state.team);
  return prev(o);
})(it59Near);
// todos os jogos da semana final no pavilhão do clube-sede
gameVenue=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(game?.neutral&&BR67_K.has(k)){
    const host=it59Get(k)?.host??br67Host(),loc=travelLocations.get(host),arena=clubArenas.get(host);
    if(loc)return {...loc,name:arena?.name??('Pavilhão '+club(host)),capacity:arena?.capacity??null};
  }
  return prev(game);
})(gameVenue);
// --- classificação: durante a fase de grupos 1.º A, 1.º B, 2.º A…; depois da semana final, a classificação final ---
function br67Final(){
  const m=it59Get('bcf');if(!m||m.champion==null)return null;
  const out=[m.champion,m.finalist];
  for(const k of ['b3l','b58','b7l']){const o=it59Get(k);if(o&&o.champion!=null)out.push(o.champion,o.finalist);}
  return out;
}
table=(prev=>function(group){
  const rows=prev(group);
  if(group!==BR67_G||!br67Active())return rows;
  try{
    let top=br67Final();
    if(!top){
      const {A,B}=br67Groups(),a=br67GroupRows(A).map(r=>r.id),b=br67GroupRows(B).map(r=>r.id);
      top=a.flatMap((id,i)=>[id,b[i]]).filter(x=>x!=null);
    }
    return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
  }catch(e){console.error(e);return rows;}
})(table);
// --- notícias ---
function br67News(subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===9)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function br67SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me||s.w==null)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,won=s.w===me,last=s.st===IT59_S[k].length-1;
  let subj,text;
  if(k==='bcf'&&won&&last){subj=club(me)+' é campeão do Brasil!';text='Venceu '+jrO(opp)+' na final da semana do Campeonato Brasileiro, em '+(travelLocations.get(o.host)?.city??club(o.host))+'.';}
  else if(k==='bcf'&&last){subj=club(me)+' perde a final do Campeonato Brasileiro';text='Perdeu frente '+jrAo(opp)+'. Fica em 2.º lugar.';}
  else if(k==='bcf'&&won){subj=club(me)+' passa '+(s.st===0?'os quartos de final':'as meias-finais')+' do Campeonato Brasileiro';text='Afastou '+jrO(opp)+'. '+(s.st===0?'Amanhã joga as meias-finais.':'Amanhã joga a final.');}
  else if(k==='bcf'){subj=club(me)+' eliminado '+(s.st===0?'nos quartos de final':'nas meias-finais')+' do Campeonato Brasileiro';text='Perdeu frente '+jrAo(opp)+'. Amanhã joga '+(s.st===0?'as meias-finais do 5.º ao 8.º lugar.':'o jogo do 3.º lugar.');}
  else if(k==='b58'&&!last){subj=club(me)+(won?' vai jogar o 5.º lugar':' vai jogar o 7.º lugar');text=(won?'Venceu ':'Perdeu frente ')+(won?jrO(opp):jrAo(opp))+' nas meias-finais do 5.º ao 8.º lugar.';}
  else{const pos=k==='b3l'?3:k==='b58'?5:7;subj=club(me)+' acaba o Campeonato Brasileiro em '+(won?pos:pos+1)+'.º lugar';text=(won?'Venceu ':'Perdeu frente ')+(won?jrO(opp):jrAo(opp))+' no jogo do '+pos+'.º lugar.';}
  br67News(subj,text,true);
}
function br67CreateNews(k,o){
  if(k!=='bcf'||!o||o.none)return;
  const me=state.team,mine=(o.seeds??[]).includes(me),city=travelLocations.get(o.host)?.city??club(o.host);
  const f=it59Next('bcf',o.st[0][0]),d=f?br67Dd(it59FixDay(f)):'';
  br67News('Campeonato Brasileiro: semana final em '+city,
    'Acabou a fase de grupos. A partir de '+d+', no pavilhão '+(o.host===me?'do teu clube':jrDo(o.host))+', em '+city+': quartos de final '+o.st[0].map(s=>club(s.a)+' – '+club(s.b)).join(', ')+'. Meias-finais e final nos dois dias seguintes; os vencidos jogam os lugares do 3.º ao 8.º.',mine,o.seeds[0]);
}
function br67EndNews(k,o){
  if(k!=='bcf'||!o||o.none||o.champion==null||o.champion===state.team)return;
  br67News(club(o.champion)+' é campeão do Brasil',jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+' e ganha o Campeonato Brasileiro.',o.finalist===state.team,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(BR67_K.has(k))return br67SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(BR67_K.has(k))return br67CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(BR67_K.has(k))return br67EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- troféu: o Campeonato Brasileiro ganha-se na final da semana final ---
trophyFor=(prev=>function(game){
  if(br67Active()&&game?.label===leagues[BR67_G])return null;
  const k=IT59_K[game?.label];
  if(!k||!BR67_K.has(k))return prev(game);
  if(k!=='bcf')return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:leagues[BR67_G],kind:'league'};
})(trophyFor);
// castigos: a semana final faz parte do Campeonato Brasileiro (uma expulsão no jogo do 3.º lugar cumpre-se no campeonato)
function br67BanLabel(label){return BR67_K.has(IT59_K[label])?leagues[BR67_G]:label;}
banPlayer=(prev=>function(p,label){return prev(p,br67BanLabel(label));})(banPlayer);
bannedFor=(prev=>function(p,label){return prev(p,br67BanLabel(label));})(bannedFor);
kickoffBans=(prev=>function(home,away,label,day){return prev(home,away,br67BanLabel(label),day);})(kickoffBans);
advanceSeason=(prev=>function(...a){
  try{
    if(br67On()){
      const H=state.br67h??={};H[state.year]=table(BR67_G).map(r=>r.id);
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// --- página da liga: grupos A e B, semana final e classificação final ---
es56Note=(prev=>function(g){
  if(g!==BR67_G||!br67On())return prev(g);
  return br67Active()?'Dois grupos de 4 pela classificação do ano anterior, 4 voltas. Todos vão à semana final: quartos cruzados (1.º A × 4.º B…), meias-finais e final; os vencidos jogam os lugares do 3.º ao 8.º.':
    'Esta época mantém o formato antigo (2 voltas). A fase de grupos e a semana final começam na próxima época.';
})(es56Note);
standings=(prev=>function(){
  const out=prev();
  if(league!==BR67_G||compView==='hist'||!br67Active())return out;
  try{
    const {A,B}=br67Groups(),fin=br67Final();
    const grp=(n,ids,t)=>'<section class="fx-month"><header><span>Grupo '+n+'</span><small>'+t+' do ano anterior · 4 voltas · todos vão à semana final</small></header>'+fxTable(br67GroupRows(ids),{})+'</section>';
    let html=out.replace(/<section class="fx-month"><header><span>Classificação<\/span>[\s\S]*?<\/section>/,grp('A',A,'1.º, 4.º, 5.º e 8.º')+grp('B',B,'2.º, 3.º, 6.º e 7.º'));
    const host=it59Get('bcf')?.host??br67Host(),city=travelLocations.get(host)?.city??club(host),dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
    html+=it59BracketSection('bcf','Semana final · '+city,'No pavilhão '+jrDo(host)+'. Quartos '+dd('2027-04-29')+', meias-finais '+dd('2027-04-30')+', final '+dd('2027-05-01')+'. Empate: prolongamento e penáltis.','Fica definida no fim da fase de grupos.')+
      it59BracketSection('b3l','3.º lugar','Vencidos das meias-finais, '+dd('2027-05-01')+'.','Fica definido depois das meias-finais.')+
      it59BracketSection('b58','5.º a 8.º lugar','Vencidos dos quartos de final: meias '+dd('2027-04-30')+', 5.º lugar '+dd('2027-05-01')+'.','Fica definido depois dos quartos de final.')+
      it59BracketSection('b7l','7.º lugar','Vencidos das meias do 5.º ao 8.º, '+dd('2027-05-01')+'.','Fica definido depois das meias do 5.º ao 8.º.');
    if(fin)html+='<section class="fx-month"><header><span>Classificação final</span><small>Ordem da semana final</small></header>'+fxTable(table(BR67_G),{zones:(i)=>i<2?'z-top':''})+'</section>';
    return html;
  }catch(e){console.error(e);return out;}
})(standings);
// histórico real dos campeões brasileiros antes do jogo
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  if(label!==leagues[BR67_G])return out;
  try{
    const cell=n=>{if(!n)return '<td>—</td>';if(n[0]==='*')return '<td>'+esc(n.slice(1))+'</td>';const id=br67By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
    return out+'<section class="fx-month"><header><span>Campeões do Brasil antes do jogo</span><small>1972–2026 · 1973, 1975–77, 1979 e 2020 não se jogaram</small></header>'+
      '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Ano</th><th>🏆 Campeão</th><th>Finalista vencido</th><th>Sede</th></tr></thead><tbody>'+
      BR67_DATA.champs.map(([y,c,f,s])=>'<tr><td>'+y+'</td>'+cell(c)+cell(f)+'<td>'+(s?esc(s):'—')+'</td></tr>').join('')+'</tbody></table></div></section>';
  }catch(e){console.error(e);return out;}
})(compHistoryView);
"""
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False)).replace('__DAYS__', json.dumps(GROUP_DAYS))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.67 aplicado: Brasileiro", GROUP_DAYS[0], "a", GROUP_DAYS[-1], "+ semana final 29/04–01/05")
