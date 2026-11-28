"""V3.70 · Treinadores (perfil do utilizador, treinadores reais/fictícios em todos os clubes, reputação, histórico,
despedimentos), ecrã de escolha com o clube por baixo, numeração «Limpar tudo», capitães sem livres, tática sem capitães,
menu Países em cascata, transferências limitadas pelo nível do clube comprador."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
RAIZ = pathlib.Path(__file__).resolve().parents[2]

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

real = {}
f = RAIZ / "base" / "treinadores.json"
if f.exists():
    try:
        real = {k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if v}
    except Exception as e:
        print("aviso: treinadores.json inválido:", e)
print("treinadores reais:", len(real))

once("p.rating>=clubBase(buyer)*.83-12);", "p.rating>=clubBase(buyer)*.83-12&&p.rating<=clubStrength(buyer.id)*5+12);", "transferlimit")
once("['Treinador',own?'Tu · desde '+(state.coach.appointments.filter(a=>a.team===id).at(-1)?.year??state.year):'—']]);",
     "['Treinador',coachLinkFor(id)]]);", "clubcoach")
once("  if(t.dataset.num==='auto'){", "  if(t.dataset.num==='clear'){for(const p of squad(team))if(!p.retired)p.shirt=null;commit('Numeração limpa. Escolhe os números de novo.');return;}\n  if(t.dataset.num==='auto'){", "numclear")
once("const navLoc=()=>({tab,pp:playerPageId,ppt:playerPageTab,cp:clubProfile});", "const navLoc=()=>({tab,pp:playerPageId,ppt:playerPageTab,cp:clubProfile,co:coachPageId});", "navloc")
once("const navKey=l=>[l.tab,l.pp,l.ppt,l.cp].join('|');", "const navKey=l=>[l.tab,l.pp,l.ppt,l.cp,l.co].join('|');", "navkey")
once("tab=l.tab;playerPageId=l.pp;playerPageTab=l.ppt??'overview';clubProfile=l.cp;prematchOpen=false;", "tab=l.tab;playerPageId=l.pp;playerPageTab=l.ppt??'overview';clubProfile=l.cp;coachPageId=l.co??null;prematchOpen=false;", "navrestore")

JS = r"""
// ===== V3.70 · Treinadores =====
const realCoaches=__REAL__;
const WORLD=['Afeganistão','África do Sul','Albânia','Alemanha','Andorra','Angola','Antígua e Barbuda','Arábia Saudita','Argélia','Argentina','Arménia','Austrália','Áustria','Azerbaijão','Bahamas','Bangladesh','Barbados','Barém','Bélgica','Belize','Benim','Bielorrússia','Bolívia','Bósnia e Herzegovina','Botsuana','Brasil','Brunei','Bulgária','Burquina Faso','Burúndi','Butão','Cabo Verde','Camarões','Camboja','Canadá','Catar','Cazaquistão','Chade','Chile','China','Chipre','Colômbia','Comores','Congo','Coreia do Norte','Coreia do Sul','Costa do Marfim','Costa Rica','Croácia','Cuba','Dinamarca','Djibuti','Dominica','Egito','El Salvador','Emirados Árabes Unidos','Equador','Eritreia','Eslováquia','Eslovénia','Espanha','Estados Unidos','Estónia','Essuatíni','Etiópia','Fiji','Filipinas','Finlândia','França','Gabão','Gâmbia','Gana','Geórgia','Granada','Grécia','Guatemala','Guiana','Guiné','Guiné Equatorial','Guiné-Bissau','Haiti','Honduras','Hungria','Iémen','Índia','Indonésia','Inglaterra','Irão','Iraque','Irlanda','Islândia','Israel','Itália','Jamaica','Japão','Jordânia','Kosovo','Kuwait','Laos','Lesoto','Letónia','Líbano','Libéria','Líbia','Listenstaine','Lituânia','Luxemburgo','Macau','Macedónia do Norte','Madagáscar','Malásia','Maláui','Maldivas','Mali','Malta','Marrocos','Maurícia','Mauritânia','México','Mianmar','Moçambique','Moldávia','Mónaco','Mongólia','Montenegro','Namíbia','Nepal','Nicarágua','Níger','Nigéria','Noruega','Nova Zelândia','Omã','Países Baixos','País de Gales','Panamá','Papua-Nova Guiné','Paquistão','Paraguai','Peru','Polónia','Porto Rico','Portugal','Quénia','Quirguistão','Reino Unido','República Centro-Africana','República Checa','República Democrática do Congo','República Dominicana','Roménia','Ruanda','Rússia','Salomão','Samoa','San Marino','Santa Lúcia','São Cristóvão e Neves','São Tomé e Príncipe','São Vicente e Granadinas','Senegal','Serra Leoa','Sérvia','Singapura','Síria','Somália','Sri Lanka','Sudão','Sudão do Sul','Suécia','Suíça','Suriname','Tailândia','Taiwan','Tajiquistão','Tanzânia','Timor-Leste','Togo','Tonga','Trindade e Tobago','Tunísia','Turquemenistão','Turquia','Ucrânia','Uganda','Uruguai','Usbequistão','Vanuatu','Venezuela','Vietname','Zâmbia','Zimbabué','Escócia','Irlanda do Norte'].sort((a,b)=>a.localeCompare(b,'pt'));
const repStars=r=>Math.max(.5,Math.min(5,Math.round(r/20*2)/2));
function coachWage(team){const b=realDb.info[owningClub(team)]?.[5]??150000;return Math.max(600,Math.min(9000,Math.round(b*.03/12/50)*50));}
function clubTally(id){
  let w=0,d=0,l=0;
  for(const g of seasonGamesAll()){if(g.home!==id&&g.away!==id)continue;const gf=g.home===id?g.a:g.b,ga=g.home===id?g.b:g.a;
    const win=g.winner!=null?g.winner===id:gf>ga,lose=g.winner!=null?g.winner!==id&&g.winner!==undefined&&(g.winner===g.home||g.winner===g.away):gf<ga;
    if(win)w++;else if(lose)l++;else d++;}
  return {w,d,l};
}
function newCoachFor(team,names){
  const c=clubs[team],r=realCoaches[c.name];
  const age=30+Math.floor(Math.random()*30);
  const rep=Math.round(Math.max(5,Math.min(95,(r?clubStarValue(team)*15+(r.titles?.length??0)*6:clubStarValue(team)*18)+(Math.random()*10-5))));
  let first,last;
  if(r){first=r.first;last=r.last;}else{const n=academyName(team,names).split(' ');first=n[0];last=n.slice(1).join(' ');}
  return {id:state.coaches.length,first,last,birth:(r?.birthYear??(state.year-age))+'-'+String(1+Math.floor(Math.random()*12)).padStart(2,'0')+'-'+String(1+Math.floor(Math.random()*28)).padStart(2,'0'),
    nationality:r?.nationality??countries[c.country],team,rep,real:Boolean(r),contractEnd:state.year,wage:coachWage(team),history:[],trophies:[],moves:[],
    stint:{team,year:state.year,base:clubTally(team)},realTitles:r?.titles??[]};
}
const coachName=c=>c?c.first+' '+c.last:'—';
function userCoach(){return state.coaches?.find(c=>c.user)??null;}
function clubCoach(team){return state.coaches?.find(c=>c.team===team)??null;}
function closeStint(c,reason){
  if(c.stint&&c.team!=null){const t=clubTally(c.stint.team),b=c.stint.year===state.year?c.stint.base:{w:0,d:0,l:0};
    const row={year:state.year,team:c.stint.team,w:Math.max(0,t.w-b.w),d:Math.max(0,t.d-b.d),l:Math.max(0,t.l-b.l)};
    if(row.w+row.d+row.l)c.history.push(row);}
  c.moves.push({year:state.year,from:c.team,to:null,reason});
  c.freeSince=state.today;c.leftTeam=c.team;c.team=null;c.stint=null;
}
function hireCoach(c,team,reason){
  c.moves.push({year:state.year,from:c.moves.at(-1)?.from===undefined?null:null,to:team,reason});
  c.team=team;c.stint={team,year:state.year,base:clubTally(team)};c.contractEnd=state.year;c.wage=coachWage(team);
}
function ensureCoaches(){
  if(!state?.players)return;
  state.coaches??=[];
  const names=new Set(state.coaches.map(c=>c.first+' '+c.last));
  const uc=userCoach();
  if(uc&&uc.team!==state.team){if(uc.team!=null)closeStint(uc,'Saída');hireCoach(uc,state.team,'Contratado');uc.moves.at(-1).from=null;}
  for(const c of state.coaches)if(!c.user&&c.team===state.team&&uc){closeStint(c,'Substituído');}
  const has=new Set(state.coaches.filter(c=>c.team!=null).map(c=>c.team));
  for(const cl of clubs){
    if(has.has(cl.id)||(uc&&cl.id===state.team))continue;
    const target=clubStarValue(cl.id)*18;
    const pool=state.coaches.filter(c=>!c.user&&c.team==null&&c.leftTeam!==cl.id&&(state.today-(c.freeSince??0))>=30*DAY&&Math.abs(c.rep-target)<=25).sort((a,b)=>b.rep-a.rep);
    if(pool.length){hireCoach(pool[0],cl.id,'Contratado');continue;}
    const c=newCoachFor(cl.id,names);names.add(c.first+' '+c.last);state.coaches.push(c);
  }
}
function creditCoaches(){
  for(const c of state.coaches??[]){
    if(c.team==null)continue;
    const t=clubTally(c.team),b=c.stint?.year===state.year?c.stint.base:{w:0,d:0,l:0};
    const cur={w:t.w-b.w,d:t.d-b.d,l:t.l-b.l},seen=c.repSeen?.year===state.year&&c.repSeen.team===c.team?c.repSeen:{w:0,d:0,l:0};
    const dw=Math.max(0,cur.w-seen.w),dd=Math.max(0,cur.d-seen.d),dl=Math.max(0,cur.l-seen.l);
    c.rep=Math.max(0,Math.min(100,Math.round((c.rep+dw*.12+dd*.03-dl*.05)*10)/10));
    c.repSeen={year:state.year,team:c.team,...cur};
  }
}
function coachSeasonEnd(){
  for(const c of state.coaches??[]){
    if(c.team==null)continue;
    const titles=titlesFor(c.team,state.year);
    for(const t of titles){c.trophies.push({year:state.year,label:t,team:c.team});c.rep=Math.min(100,c.rep+(leagues.includes(t)?6:4));}
    const t=clubTally(c.team),b=c.stint?.year===state.year?c.stint.base:{w:0,d:0,l:0};
    const row={year:state.year,team:c.team,w:Math.max(0,t.w-b.w),d:Math.max(0,t.d-b.d),l:Math.max(0,t.l-b.l)};
    if(row.w+row.d+row.l)c.history.push(row);
    c.stint={team:c.team,year:state.year+1,base:{w:0,d:0,l:0}};c.contractEnd=state.year+1;c.repSeen=null;
  }
}
function expectedPlace(id){
  const g=state.groups.findIndex(x=>x.includes(id));if(g<0)return null;
  const ranked=[...state.groups[g]].sort((a,b)=>clubStarValue(b)-clubStarValue(a));return {exp:ranked.indexOf(id)+1,size:ranked.length,g};
}
function fireCheck(final){
  if(state.round<8&&!final)return;
  for(const c of state.coaches??[]){
    if(c.user||c.team==null||parentOf.has(c.team))continue;
    const e=expectedPlace(c.team);if(!e)continue;
    let place;try{place=table(e.g).findIndex(r=>r.id===c.team)+1;}catch{continue;}
    if(!place)continue;
    const gap=place-e.exp;
    if((final&&gap>=2&&Math.random()<.5)||(!final&&gap>=Math.max(3,Math.round(e.size*.3))&&Math.random()<.3)){
      const team=c.team;closeStint(c,'Despedido');c.rep=Math.max(0,c.rep-5);
      ensureCoaches();
      const nc=clubCoach(team);
      if(clubs[team].country===clubs[state.team].country)pushNews({kind:'board',mine:false,team,text:club(team)+' despediu o treinador '+coachName(c)+' ('+place+'.º lugar, abaixo do objetivo). '+(nc?coachName(nc)+' é o novo treinador.':'')});
    }
  }
}
monthlyDevelopment=(prev=>function(pm){prev(pm);try{ensureCoaches();creditCoaches();if([11,0,1,2,3].includes(pm%12))fireCheck(false);}catch(e){console.error(e);}})(monthlyDevelopment);
advanceSeason=(prev=>function(...a){if(state&&state.coachYear!==state.year){state.coachYear=state.year;try{ensureCoaches();creditCoaches();coachSeasonEnd();fireCheck(true);}catch(e){console.error(e);}}return prev(...a);})(advanceSeason);
payMonthlyWages=(prev=>function(){
  const before=state?.wageMonth;prev();const after=state?.wageMonth;
  if(before===undefined||after===undefined||after<=before||!state.coaches)return;
  for(let m=before+1;m<=after;m++){if(m%12===6)continue;for(const c of state.coaches)if(c.team!=null&&state.finances[owningClub(c.team)])postFinance(state,owningClub(c.team),'payroll',-c.wage,'Salário do treinador');}
})(payMonthlyWages);

// --- links e página do treinador ---
let coachPageId=null,coachPageTab='overview';
function coachLink(c){return c?'<button class="plink" data-coach="'+c.id+'">'+esc(coachName(c))+'</button>':'—';}
function coachLinkFor(team){try{ensureCoaches();}catch{}const c=clubCoach(team);return c?coachLink(c)+(c.user?' <span class="muted">(tu)</span>':''):'—';}
function coachTotals(c){
  const rows=[...c.history];
  if(c.team!=null&&c.stint){const t=clubTally(c.team),b=c.stint.year===state.year?c.stint.base:{w:0,d:0,l:0};rows.push({year:state.year,team:c.team,w:Math.max(0,t.w-b.w),d:Math.max(0,t.d-b.d),l:Math.max(0,t.l-b.l),now:true});}
  const tot=rows.reduce((s,r)=>({w:s.w+r.w,d:s.d+r.d,l:s.l+r.l}),{w:0,d:0,l:0});
  return {rows,tot};
}
function coachPage(c){
  const tint=c.team!=null?crestTint(c.team).club:'#555';
  const {rows,tot}=coachTotals(c),games=tot.w+tot.d+tot.l;
  const age=c.birth?state.year-Number(c.birth.slice(0,4)):null;
  const nav='<div class="pp-nav"><button data-coach-back="1">← Voltar</button>'+[['overview','Visão geral'],['history','Histórico']].map(([k,v])=>'<button data-coach-tab="'+k+'"'+(coachPageTab===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero pp-hero" style="--h:'+tint+'"><div class="pp-id"><span class="pp-num">🎽</span><div><span class="fx-kicker">Treinador'+(c.user?' · tu':'')+'</span><h2>'+esc(coachName(c))+'</h2>'+
    '<p>'+natCell(c.nationality)+(age?' · '+age+' anos ('+c.birth.split('-').reverse().join('/')+')':'')+'</p></div></div>'+
    '<div class="pp-col">'+(c.team!=null?crestBadge(c.team,40)+'<div><small>Clube</small><b>'+esc(club(c.team))+'</b><small>Contrato até 30/06/'+(c.contractEnd+1)+'</small></div>':'<div><b>Sem clube</b><small>Livre</small></div>')+'</div>'+
    '<div class="pp-col"><div><small>Salário</small><b class="pp-gold">'+cash(c.wage)+' / mês</b><small>Contrato de 1 época</small></div></div>'+
    '<div class="pp-col pp-stars-col"><div><small>Reputação</small>'+starRow(repStars(c.rep))+'<div class="pc-bar"><span style="width:'+c.rep+'%"></span></div><small>'+Math.round(c.rep)+' / 100</small></div></div></section>';
  const tile=(v,l)=>'<div class="fx-tile"><b>'+v+'</b><small>'+l+'</small></div>';
  const tiles='<div class="fx-tiles co-tiles">'+tile(games,'Jogos')+tile(tot.w,'Vitórias')+tile(tot.d,'Empates')+tile(tot.l,'Derrotas')+tile(games?Math.round(100*tot.w/games)+'%':'—','Vitórias (%)')+tile(c.trophies.length+(c.realTitles?.length?'+':''),'Troféus')+'</div>';
  if(coachPageTab==='history'){
    const ep=y=>y+'/'+String(y+1).slice(-2);
    const hist='<section class="fx-month"><header><span>Época a época</span></header>'+(rows.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>% vitórias</th></tr></thead><tbody>'+
      rows.slice().reverse().map(r=>{const j=r.w+r.d+r.l;return '<tr><td>'+ep(r.year)+(r.now?' <span class="muted">(em curso)</span>':'')+'</td><td>'+crestBadge(r.team,18)+' '+esc(club(r.team))+'</td><td>'+j+'</td><td>'+r.w+'</td><td>'+r.d+'</td><td>'+r.l+'</td><td>'+(j?Math.round(100*r.w/j)+'%':'—')+'</td></tr>';}).join('')+'</tbody></table></div>':'<p class="fx-empty">Ainda sem jogos registados.</p>')+'</section>';
    const tro='<section class="fx-month"><header><span>Troféus</span></header>'+((c.trophies.length||c.realTitles?.length)?'<div class="pp-trophies">'+c.trophies.map(t=>'<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t.label)+'</b><small>'+ep(t.year)+' · '+esc(club(t.team))+'</small></div></div>').join('')+
      (c.realTitles??[]).map(t=>'<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t)+'</b><small>Antes de 2026</small></div></div>').join('')+'</div>':'<p class="fx-empty">Ainda sem troféus.</p>')+'</section>';
    const mv='<section class="fx-month"><header><span>Transferências</span></header>'+(c.moves.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>Movimento</th><th>Motivo</th></tr></thead><tbody>'+c.moves.slice().reverse().map(m=>'<tr><td>'+ep(m.year)+'</td><td>'+(m.to!=null?'Entra no '+esc(club(m.to)):'Sai do '+esc(club(m.from)))+'</td><td>'+esc(m.reason)+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">Sem mudanças de clube desde o início da carreira.</p>')+'</section>';
    return '<div class="fx-page pp-page">'+nav+hero+'<div class="pp-hist">'+hist+tro+mv+'</div></div>';
  }
  const info='<div class="ck-grid"><section class="fx-month"><header><span>Ficha</span></header>'+clubRows([['Nome',esc(coachName(c))],['Data de nascimento',c.birth?c.birth.split('-').reverse().join('/'):'—'],['Nacionalidade',natCell(c.nationality)],
    ['Clube',c.team!=null?esc(club(c.team)):'Sem clube'],['Contrato','1 época · até 30/06/'+(c.contractEnd+1)],['Salário',cash(c.wage)+' / mês'],['Reputação',Math.round(c.rep)+' / 100']])+'</section>'+
    '<section class="fx-month"><header><span>Resumo da carreira</span></header>'+tiles+'<p class="tr-how">A reputação sobe devagar com os jogos, as vitórias e as conquistas, e desce com as derrotas e os despedimentos.</p></section></div>';
  return '<div class="fx-page pp-page">'+nav+hero+info+'</div>';
}
coachView=(prev=>function(){
  try{ensureCoaches();}catch{}
  const c=userCoach();
  if(!c)return prev();
  const {tot}=coachTotals(c),games=tot.w+tot.d+tot.l;
  const card='<section class="fx-hero co-hero" style="--h:'+crestTint(state.team).club+'"><div class="fx-hero-id"><span class="pp-num">🎽</span><div><span class="fx-kicker">O teu perfil de treinador</span><h2>'+coachLink(c)+'</h2>'+
    '<p class="ck-sub">'+natCell(c.nationality)+' · '+(state.year-Number(c.birth.slice(0,4)))+' anos · '+esc(club(state.team))+' · contrato até 30/06/'+(c.contractEnd+1)+' · '+cash(c.wage)+'/mês</p>'+
    '<div class="hero-stars">'+starRow(repStars(c.rep))+' <small class="muted">Reputação '+Math.round(c.rep)+'/100</small></div></div></div>'+
    '<div class="fx-tiles"><div class="fx-tile"><b>'+games+'</b><small>Jogos</small></div><div class="fx-tile"><b>'+tot.w+'</b><small>Vitórias</small></div><div class="fx-tile"><b>'+tot.d+'</b><small>Empates</small></div><div class="fx-tile d"><b>'+tot.l+'</b><small>Derrotas</small></div></div></section>';
  return card+prev();
})(coachView);

// --- criação do treinador no início da carreira ---
function coachFormPage(){
  const w=coachWage(state.team);
  return '<div class="fx-page co-form"><section class="fx-hero" style="--h:'+crestTint(state.team).club+'"><div class="fx-hero-id">'+crestBadge(state.team,72)+'<div><span class="fx-kicker">Novo treinador · '+esc(club(state.team))+'</span><h2>Cria o teu perfil</h2><p class="ck-sub">Contrato de 1 época · salário '+cash(w)+' por mês (de acordo com a reputação do clube) · reputação inicial 0</p></div></div></section>'+
    '<section class="fx-month"><header><span>Dados do treinador</span></header><div class="co-fields">'+
    '<label>Primeiro nome<input id="cFirst" maxlength="30" autocomplete="off"></label><label>Último nome<input id="cLast" maxlength="30" autocomplete="off"></label>'+
    '<label>Data de nascimento<input id="cBirth" type="date" value="1985-01-01" min="1940-01-01" max="'+(state.year-18)+'-12-31"></label>'+
    '<label>Nacionalidade<select id="cNat">'+WORLD.map(n=>'<option'+(n==='Portugal'?' selected':'')+'>'+esc(n)+'</option>').join('')+'</select></label></div>'+
    '<div class="num-actions"><button class="primary su-start" data-coach-create="1">Assinar contrato</button></div></section></div>';
}
renderView=(prev=>function(){
  prev();
  if(!state||titleOpen||careerMenuOpen)return;
  const app=document.querySelector('.app-content');
  if(!state.coachProfileDone&&!state.match&&!state.matchSummary){$('app').innerHTML=coachFormPage();for(const id of ['advanceDay','compNav','navBack'])if($(id))$(id).hidden=true;return;}
  if(coachPageId!=null&&app&&!state.match&&!state.matchSummary){try{ensureCoaches();}catch{}const c=state.coaches?.[coachPageId];if(c){app.innerHTML=coachPage(c);}}
})(renderView);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-coach],[data-coach-tab],[data-coach-back],[data-coach-create],[data-act="tab"],[data-act="title"],[data-player]');
  if(!t||!state)return;
  if(t.dataset.act==='tab'||t.dataset.act==='title'||t.dataset.player!==undefined){coachPageId=null;return;}
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.coach!==undefined){coachPageId=Number(t.dataset.coach);coachPageTab='overview';render();window.scrollTo(0,0);return;}
  if(t.dataset.coachTab){coachPageTab=t.dataset.coachTab;render();return;}
  if(t.dataset.coachBack){coachPageId=null;navBack();return;}
  if(t.dataset.coachCreate){
    const first=$('cFirst').value.trim(),last=$('cLast').value.trim(),birth=$('cBirth').value,nat=$('cNat').value;
    if(!first||!last)return message('Escreve o primeiro e o último nome.');
    if(!/^\d{4}-\d{2}-\d{2}$/.test(birth))return message('Indica a data de nascimento.');
    ensureCoaches();
    const old=clubCoach(state.team);if(old)closeStint(old,'Substituído');
    const c={id:state.coaches.length,first,last,birth,nationality:nat,team:state.team,rep:0,real:false,user:true,contractEnd:state.year,wage:coachWage(state.team),
      history:[],trophies:[],moves:[{year:state.year,from:null,to:state.team,reason:'Contratado'}],stint:{team:state.team,year:state.year,base:clubTally(state.team)}};
    state.coaches.push(c);state.coachProfileDone=true;ensureCoaches();
    pushNews({kind:'club',mine:true,team:state.team,text:'Apresentação oficial: '+first+' '+last+' é o novo treinador do '+club(state.team)+'. Contrato de uma época.'});
    commit('Bem-vindo, '+first+' '+last+'!');
  }
},true);

// --- numeração: «Limpar tudo» ---
numbersPage=(prev=>function(){return prev().replace('<button data-num="auto">','<button data-num="clear">Limpar tudo</button><button data-num="auto">');})(numbersPage);


// --- capitães: só capitão e vice; tática sem capitães ---
function captainsPage(){
  const a=state.leadership?.[state.team]??{},players=[...squad()].filter(p=>!p.retired).sort((x,y)=>y.rating-x.rating);
  const sel=k=>'<select data-team-role="'+k+'">'+option('','Automático',a[k]??'')+players.map(p=>option(p.id,(p.shirt?p.shirt+' · ':'')+p.name+' · '+roles[p.role],a[k])).join('')+'</select>';
  const cap=state.players[a.captain],vice=state.players[a.vice];
  return '<section class="fx-month cap-sec"><header><span>Capitães</span><small>O capitão lidera a equipa em pista; se não estiver em pista, a braçadeira passa para o vice-capitão</small></header>'+
    '<div class="cap-grid"><div class="cap-card"><span class="cap-badge">C</span><div><small>Capitão</small><b>'+(cap?playerLink(cap):'Automático')+'</b>'+sel('captain')+'</div></div>'+
    '<div class="cap-card"><span class="cap-badge v">V</span><div><small>Vice-capitão</small><b>'+(vice?playerLink(vice):'Automático')+'</b>'+sel('vice')+'</div></div></div></section>';
}
function tacticsPage(){return '<section class="panel open-panel tactics-page"><h2>Tática e instruções</h2>'+tacticalControls(state.tactic)+individualPanel()+'</section>';}

// --- menu Países em cascata (abre para a esquerda) ---
headerNavHtml=(prev=>function(){
  const html=prev();
  const rows=countries.map((name,i)=>{
    const ls=leagues.map((l,j)=>[l,j]).filter(([,j])=>standingCountry(j)===i);
    const cs=[0,1,3].includes(i)?countryCups(i).map(x=>x.rule.label):[];
    if(!ls.length&&!cs.length)return '';
    return '<div class="cc-row" tabindex="0"><span class="cc-arrow">‹</span>'+flagIcon(name)+'<span>'+esc(name)+'</span><div class="cc-sub">'+
      (ls.length?'<span class="cn-sub">Ligas</span>'+ls.map(([l,j])=>'<button data-nav-league="'+j+'">'+esc(l)+'</button>').join(''):'')+
      (cs.length?'<span class="cn-sub">Taças</span>'+cs.map(l=>'<button class="cn-cup" data-nav-cup="'+esc(l)+'" data-country="'+i+'">'+esc(l)+'</button>').join(''):'')+'</div></div>';
  }).join('');
  return html.replace(/<details class="cn-item cn-text"><summary>🌍 Países<\/summary>[\s\S]*?<\/div><\/details>(?=<details)/,'<details class="cn-item cn-text"><summary>🌍 Países</summary><div class="cn-menu cn-casc">'+rows+'</div></details>');
})(headerNavHtml);
"""
JS = JS.replace("__REAL__", json.dumps(real, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.70 ===== */
.su-body{grid-template-columns:1fr!important}
.su-preview{position:static!important}
.su-prev{flex-direction:row!important;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:18px!important}
.su-prev>.crest-badge,.su-prev>img{flex:none}
.su-prev h3{margin:0!important}
.su-prev .ck-rows{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;width:auto!important;flex:1 1 640px}
.su-prev .ck-rows>div{grid-template-columns:1fr;background:#ffffff08}
.su-start{width:auto!important;min-width:260px}
.co-form .co-fields{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;padding:14px}
.co-form label{display:flex;flex-direction:column;gap:6px;font-size:.78rem;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.co-form input,.co-form select{padding:10px 12px;border-radius:10px;background:#0b111c;border:1px solid #ffffff26;color:var(--ink);font-size:1rem;text-transform:none;letter-spacing:0}
.co-tiles{padding:12px 14px 0}
.co-hero{margin-bottom:12px}
.cap-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;padding:14px}
.cap-card{display:flex;gap:14px;align-items:center;padding:14px;border-radius:14px;background:#ffffff08;border:1px solid #ffffff14}
.cap-card>div{display:flex;flex-direction:column;gap:6px;flex:1}
.cap-card small{color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-size:.7rem}
.cap-badge{display:grid;place-items:center;width:54px;height:54px;border-radius:50%;background:#ffd56e;color:#1a1300;font-weight:900;font-size:1.5rem;flex:none}
.cap-badge.v{background:#c9d4e3}
.cn-casc{min-width:220px;right:0;left:auto!important;padding:6px!important}
.cc-row{position:relative;display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:8px;cursor:pointer;font-weight:600}
.cc-row:hover,.cc-row:focus-within{background:#7c3aed;color:#fff}
.cc-arrow{opacity:.8}
.cc-sub{display:none;position:absolute;right:100%;top:0;min-width:240px;margin-right:4px;padding:8px;border-radius:12px;background:#121826;border:1px solid #ffffff22;box-shadow:0 18px 40px #000a;flex-direction:column;gap:2px;color:var(--ink);font-weight:500}
.cc-row:hover>.cc-sub,.cc-row:focus-within>.cc-sub{display:flex}
.cc-sub button{all:unset;cursor:pointer;padding:6px 8px;border-radius:7px;font-size:.86rem}
.cc-sub button:hover{background:#ffd56e22;color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
