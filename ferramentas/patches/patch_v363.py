"""V3.63 · Emblemas novos (base/emblemas/<nome do clube>.png) e jogos particulares do utilizador jogados ao vivo."""
import base64, io, json, pathlib, sys
from PIL import Image

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
RAIZ = pathlib.Path(__file__).resolve().parents[2]

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# emblemas: cada imagem em base/emblemas chama-se como o clube no jogo
crests = {}
for f in sorted((RAIZ / "base" / "emblemas").glob("*.*")):
    if f.suffix.lower() not in (".png", ".webp", ".jpg", ".jpeg"):
        continue
    im = Image.open(f).convert("RGBA")
    im.thumbnail((160, 160), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=88)
    crests[f.stem] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
print("emblemas:", ", ".join(crests))

JS = r"""
// ===== V3.63 =====
// --- emblemas novos ---
const extraCrests=__CRESTS__;
for(const c of clubs)if(extraCrests[c.name])clubCrests[c.id]=extraCrests[c.name];

// --- jogos particulares do utilizador jogados ao vivo ---
function friendlyToday(){
  if(!state?.friendlies||state.match||state.matchSummary)return null;
  return state.friendlies.find(f=>f.mine&&!f.played&&f.day===state.today)??null;
}
function friendlyFixture(f){
  const sep1=Date.UTC(state.year,8,1);
  return {home:f.home,away:f.away,label:'Jogo particular',round:state.round,friendly:true,day:f.day,neutral:false,openingDay:Math.round((f.day-sep1)/calendarDay)+1};
}
gameVenue=(prev=>function(game){
  if(game?.friendly){
    const location=travelLocations.get(game.home),arena=clubArenas.get(game.home);
    return {...location,name:arena?.name??null,capacity:arena?.capacity??null};
  }
  return prev(game);
})(gameVenue);
dayButtonLabel=(prev=>function(){return friendlyToday()?'JOGO':prev();})(dayButtonLabel);
function friendlyFinance(f){
  let price=6;try{price=Math.max(3,Math.round(ticketPrice(f.home)*.6));}catch{}
  const cap=clubArenas.get(f.home)?.capacity??600,fill=.3+Math.random()*.3;
  f.attendance=Math.round(cap*fill);f.gate=f.attendance*price;
  if(state.finances[f.home])postFinance(state,f.home,'friendly',f.gate,'Jogo particular · '+club(f.away));
  f.cost=0;try{f.cost=journeyCost(travelBudget(f.away,gameVenue({home:f.home,away:f.away,friendly:true})));}catch{}
  if(f.cost&&state.finances[f.away])postFinance(state,f.away,'travel',-f.cost,'Deslocação · jogo particular em '+club(f.home));
}
// os jogos das outras equipas continuam simulados; os teus só se simulam se o dia passar sem os jogares
playFriendly=(prev=>function(f){
  if(f.mine&&f.day>=state.today)return;
  prev(f);
})(playFriendly);
function startFriendly(f){
  const fixture=friendlyFixture(f);
  const live=createLiveMatch(fixture);
  live.snap=Object.fromEntries([...squad(f.home),...squad(f.away)].map(p=>[p.id,{g:p.goals,a:p.assists,s:p.saves,m:p.minutes,gp:p.gamesPlayed??0,da:p.directAttempts,dg:p.directGoals,
    ts:JSON.stringify(p.teamStats??{}),cb:JSON.stringify(p.competitionBans??{})}]));
  state.match=live;
  commit();
}
finishLive=(prev=>function(){
  const live=state.match;
  if(!live?.friendly)return prev();
  const {home,away,a,b,events,fouls}=live;
  const played=new Set(live.appearances??[]);
  for(const [id,s] of Object.entries(live.snap??{})){
    const p=state.players[id];if(!p)continue;
    p.goals=s.g;p.assists=s.a;p.saves=s.s;p.minutes=s.m;p.gamesPlayed=s.gp;p.directAttempts=s.da;p.directGoals=s.dg;
    p.teamStats=JSON.parse(s.ts);p.competitionBans=JSON.parse(s.cb);p.prepMin=p.minutes;
    if(played.has(Number(id)))p.prep=Math.min(100,(p.prep??60)+5);
  }
  const f=(state.friendlies??[]).find(x=>x.mine&&!x.played&&x.day===live.day&&x.home===home&&x.away===away);
  if(f){
    f.a=a;f.b=b;f.played=true;friendlyFinance(f);
    pushNews({kind:'friendly',mine:true,team:state.team,text:'Jogo particular: '+club(home)+' '+a+'–'+b+' '+club(away)+' · '+f.attendance.toLocaleString('pt-PT')+' espectadores.'+
      (home===state.team?' Receita de bilheteira: '+cash(f.gate)+'.':f.cost?' Deslocação: '+cash(f.cost)+'.':'')});
  }
  const completed={home,away,a,b,label:'Jogo particular',round:state.round,events,winner:a>b?home:b>a?away:null,penalties:false,fouls,friendly:true,
    shortHanded:live.shortHanded,managedMinutes:live.managedMinutes,
    sheet:{called:[...live.called],opponentCalled:[...live.opponentCalled],openingFive:[...(live.openingFive??[])],five:[...live.five],opponent:[...live.opponent],minute:matchLength,timeoutAt:live.timeoutAt??null,aiTimeouts:live.aiTimeouts??null}};
  state.matchSummary=completed;
  state.match=null;
  commit();
})(finishLive);
recordMatchReaction=(prev=>function(game){if(game?.friendly)return;return prev(game);})(recordMatchReaction);
prematchPage=(prev=>function(){
  const f=friendlyToday();
  if(!f)return prev();
  const next=friendlyFixture(f);
  const venue=gameVenue(next),refs=typeof gameReferees==='function'?gameReferees(next):null;
  const opp=next.home===state.team?next.away:next.home;
  const oppStar=state.players.filter(p=>p.team===opp&&!p.retired).sort((a,b)=>b.rating-a.rating)[0];
  const side=id=>'<div class="pm-team">'+crestBadge(id,96)+'<h3>'+esc(club(id))+'</h3><div>'+clubStars(id)+'</div></div>';
  return '<div class="fx-page pm-page"><section class="fx-hero pm-hero" style="--h:'+crestTint(state.team).club+'">'+
    '<div class="pm-kicker"><span class="fx-kicker">Dia de jogo · Jogo particular</span></div>'+
    '<div class="pm-vs">'+side(next.home)+'<div class="pm-mid"><b>VS</b><span>'+esc(shortDate(f.day))+' · 18:00</span></div>'+side(next.away)+'</div>'+
    '<div class="pm-facts"><span>'+esc(venue?.name??('Pavilhão de '+(venue?.city??'—')))+'</span>'+(refs?'<span>Árbitros · '+refs.map(r=>esc(r[1])).join(' e ')+'</span>':'')+
      (oppStar?'<span>A vigiar · '+playerLink(oppStar)+'</span>':'')+'<span>Não conta para as estatísticas oficiais</span></div></section>'+
    callupTv().replace(/(<span>Convocatória)[^<]*(<\/span>)/,'$1 · '+esc(club(next.home))+' × '+esc(club(next.away))+'$2')+
    '<div class="pm-actions"><button data-act="tab" data-id="'+tabs.indexOf('Tática')+'">Ajustar a tática</button><button id="pmStart" class="primary pm-start">Começar o jogo ▶</button></div></div>';
})(prematchPage);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('#advanceDay');
  if(!t||!state)return;
  const f=friendlyToday();
  if(!f)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(prematchGo){startFriendly(f);return;}
  prematchOpen=true;playerPageId=null;render();window.scrollTo(0,0);
},true);
"""
JS = JS.replace("__CRESTS__", json.dumps(crests))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
