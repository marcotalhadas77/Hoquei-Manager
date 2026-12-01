"""V4.59 · Notas à vista, instruções individuais nos duelos e árbitros com feitio
1) Notas: média da época no Plantel (coluna «Nota»), no perfil (Estatísticas + últimas notas) e no Mercado › Procurar
   jogadores; «Equipa da jornada» da tua liga quando a jornada acaba; «Jogador do mês» no início de cada mês; prémios de
   fim de época da tua liga (Melhor jogador, Melhor guarda-redes, Revelação ≤21, Melhor marcador) — notícias e p.prizes.
2) Instruções individuais ligadas aos duelos: Ficar na base (distribui, protege contra-ataques), Jogar como pivô (recebe e
   remata mais), Marcar o principal rematador (marca-o nos duelos), novas «Pressionar o portador» (corta mais passes, mas
   se for fintado deixa espaço; cansa mais) e «Rematar de longe» (remata mais, de fora, menos perigoso). Os treinadores
   adversários também dão instruções (marcar o teu melhor rematador, pivô).
3) Árbitros com feitio: cada árbitro tem o seu rigor nas faltas e nos cartões (pelo nome); aparece junto aos árbitros
   («rigoroso», «deixa jogar», «mostra muitos cartões»)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ---- 1) registo das notas (por jogo) ----
once("if(!keep.friendly)for(const x of keep.ratings){const p=state.players[x.id];if(!p)continue;if(p.mr?.y!==state.year)p.mr={y:state.year,n:0,s:0};p.mr.n++;p.mr.s=Math.round((p.mr.s+x.r)*10)/10;}",
     "if(!keep.friendly)plRecordGame(keep.ratings,{label:live?.label,round:live?.round});", "rec-live")
once("for(const x of plRatings(g)){const p=state.players[x.id];if(!p)continue;if(p.mr?.y!==state.year)p.mr={y:state.year,n:0,s:0};p.mr.n++;p.mr.s=Math.round((p.mr.s+x.r)*10)/10;}",
     "plRecordGame(plRatings(g),{label,round});", "rec-ai")
# notas dos guarda-redes: no hóquei sofrem-se 3–4 golos por jogo; só pesa o que passa disso
once("r=5.8+Math.min(2.5,sv*.1)-R.ga*.3+(R.ga===0?.6:0)+(goals[id]??0)*.7+(assists[id]??0)*.4+R.w;",
     "r=6.3+Math.min(2.5,sv*.08)-.25*(R.ga-3)+(R.ga===0?.6:0)+(goals[id]??0)*.7+(assists[id]??0)*.4+R.w;", "gk-rating")
# Plantel
once("'+(own?'<th>Estatuto</th><th>Felicidade</th>':'')+'<th>Jogos</th><th>Golos</th><th>Contrato até</th>",
     "'+(own?'<th>Estatuto</th><th>Felicidade</th>':'')+'<th>Jogos</th><th>Golos</th><th>Nota</th><th>Contrato até</th>", "sq-head")
once("'<td>'+(p.gamesPlayed??0)+'</td><td>'+(p.goals??0)+'</td><td>'+",
     "'<td>'+(p.gamesPlayed??0)+'</td><td>'+(p.goals??0)+'</td><td>'+mrCell(p)+'</td><td>'+", "sq-row")
# Mercado
once("<th>Nível</th><th>Valor</th><th>Pedem</th><th>Estado</th>", "<th>Nível</th><th>Nota</th><th>Valor</th><th>Pedem</th><th>Estado</th>", "mk-head")
once("'<td>'+starRow(starsFromRating(p.rating))+'</td><td>'+cash(price(p))+'</td>",
     "'<td>'+starRow(starsFromRating(p.rating))+'</td><td>'+mrCell(p)+'</td><td>'+cash(price(p))+'</td>", "mk-row")
# Perfil
once("[['Jogos',p.gamesPlayed??0],['Golos',p.goals],['Assist.',p.assists],['Min.',p.minutes]]",
     "[['Jogos',p.gamesPlayed??0],['Golos',p.goals],['Assist.',p.assists],['Nota',mrText(p)]]", "pp-stat")
once("card('Treino',trainingCard(p))+", "card('Treino',trainingCard(p))+(ppNotesCard(p)?card('Notas e prémios',ppNotesCard(p)):'')+", "pp-card")
# ---- 2) instruções: texto do painel ----
once("<p class=\"phase-hint\">Base protege a transição. Pivô reforça o ataque. Marcação apertada melhora a defesa organizada e aumenta o desgaste.</p>",
     "<p class=\"phase-hint\">Base distribui o jogo e protege dos contra-ataques. Pivô recebe e remata mais. Marcar o principal rematador encosta-se a ele nos duelos. Pressionar o portador corta mais passes mas, se for fintado, deixa espaço. Rematar de longe remata mais vezes, de fora. Marcar e pressionar cansam mais.</p>", "instr-hint")
# ---- 3) árbitros: feitio junto aos nomes ----
n = html.count("refs.map(r=>esc(r[1])).join(' e ')")
if n != 3:
    raise SystemExit(f"[refs] expected 3, found {n}")
html = html.replace("refs.map(r=>esc(r[1])).join(' e ')", "refs.map(r=>esc(r[1])).join(' e ')+refTag(refs)")

JS = r"""
// ===== V4.59 · Notas, instruções nos duelos e árbitros =====
const mrAvg=p=>p?.mr?.y===state.year&&p.mr.n?p.mr.s/p.mr.n:null;
function mrCell(p){const v=mrAvg(p);if(v==null)return '<span class="muted">—</span>';return '<b class="pl-r '+(v>=7.2?'g':v>=6.2?'y':'r')+'">'+v.toFixed(2).replace('.',',')+'</b>';}
function mrText(p){const v=mrAvg(p);return v==null?'—':v.toFixed(2).replace('.',',');}
function myLeagueLabel(){try{const i=trLeague(state.team);return i>=0?leagues[i]:null;}catch{return null;}}
function plRecordGame(list,info){
  const lab=myLeagueLabel(),mk=monthKeyOf(state.today);
  for(const x of list??[]){
    const p=state.players[x.id];if(!p)continue;
    if(p.mr?.y!==state.year)p.mr={y:state.year,n:0,s:0};
    p.mr.n++;p.mr.s=Math.round((p.mr.s+x.r)*10)/10;
    p.mrL=[...(p.mrL??[]),x.r].slice(-5);
    if(p.mm?.m!==mk)p.mm={m:mk,n:0,s:0};p.mm.n++;p.mm.s=Math.round((p.mm.s+x.r)*10)/10;
  }
  // equipa da jornada da tua liga
  if(lab&&info?.label===lab&&info.round!=null){
    const R=state.plRound??={},key=lab+'|'+info.round;
    const e=R[key]??={g:0,list:[]};e.g++;
    for(const x of list??[])e.list.push({id:x.id,r:x.r,role:x.role});
    let size=0;try{size=state.groups[trLeague(state.team)].length;}catch{}
    if(size&&e.g>=Math.floor(size/2))plTeamOfRound(lab,info.round,e.list),delete R[key];
  }
}
function plTeamOfRound(lab,round,list){
  const best=[...list].sort((a,b)=>b.r-a.r);
  const gk=best.find(x=>x.role==='GR'),sk=best.filter(x=>x.role!=='GR').slice(0,4);
  if(!gk||sk.length<4)return;
  const nm=x=>{const p=state.players[x.id];return (p?.name??'?')+' ('+club(p?.team)+', '+String(x.r.toFixed(1)).replace('.',',')+')';};
  const top=best[0],tp=state.players[top.id];
  const mine=[gk,...sk].filter(x=>state.players[x.id]?.team===state.team).length;
  pushNews({kind:'club',mine:true,team:state.team,pid:tp?.id,text:'Equipa da jornada '+round+' — '+lab+': '+nm(gk)+'; '+sk.map(nm).join(', ')+'. Melhor da jornada: '+(tp?.name??'?')+'.'+(mine?' '+mine+' jogador'+(mine>1?'es':'')+' do '+club(state.team)+'.':'')});
}
monthlyDevelopment=(prev=>function(pm){
  prev(pm);
  try{
    if(pm%12===6||unempSafe())return;
    const li=trLeague(state.team);if(li<0)return;
    const teams=new Set(state.groups[li]);
    const cand=state.players.filter(p=>!p.retired&&teams.has(p.team)&&p.mm?.m===pm&&p.mm.n>=3).sort((a,b)=>b.mm.s/b.mm.n-a.mm.s/a.mm.n);
    const p=cand[0];if(!p)return;
    (p.prizes??=[]).push({y:state.year,t:'Jogador do mês ('+monthNames[pm%12]+')'});
    pushNews({kind:'club',mine:true,team:p.team,pid:p.id,text:'Jogador do mês de '+monthNames[pm%12]+' — '+leagues[li]+': '+p.name+' ('+club(p.team)+'), média de '+String((p.mm.s/p.mm.n).toFixed(2)).replace('.',',')+' em '+p.mm.n+' jogos.'});
  }catch(e){console.error(e);}
})(monthlyDevelopment);
advanceSeason=(prev=>function(...a){
  try{
    const li=trLeague(state.team);
    if(li>=0&&!unempSafe()){
      const teams=new Set(state.groups[li]),lab=leagues[li],y=state.year;
      const pool=state.players.filter(p=>!p.retired&&teams.has(p.team)&&p.mr?.y===y);
      const by=(f,min)=>pool.filter(p=>p.mr.n>=min&&f(p)).sort((x,z)=>mrAvg(z)-mrAvg(x))[0];
      const prizes=[['Melhor jogador',by(p=>p.role!=='GR',10)],['Melhor guarda-redes',by(p=>p.role==='GR',10)],['Revelação do ano',by(p=>(p.age??30)<=21,8)],
        ['Melhor marcador',[...pool].filter(p=>p.role!=='GR').sort((x,z)=>(z.goals??0)-(x.goals??0))[0]]];
      const lines=[];
      for(const [t,p] of prizes){if(!p)continue;(p.prizes??=[]).push({y,t:t+' — '+lab});lines.push(t+': '+p.name+' ('+club(p.team)+(t==='Melhor marcador'?', '+(p.goals??0)+' golos':', média '+String(mrAvg(p).toFixed(2)).replace('.',','))+')');}
      if(lines.length)pushNews({kind:'club',mine:true,team:state.team,text:'Prémios da época '+y+'/'+String(y+1).slice(-2)+' — '+lab+': '+lines.join(' · ')+'.'});
    }
  }catch(e){console.error(e);}
  return prev(...a);
})(advanceSeason);
// perfil: últimas notas e prémios
function ppNotesCard(p){
  const L=p.mrL??[],pr=(p.prizes??[]).slice(-4).reverse();
  if(!L.length&&!pr.length)return '';
  return '<p class="muted pp-avg">Média da época: <b>'+mrText(p)+'</b></p>'+
    (L.length?'<div class="pp-lastn">'+L.map(r=>'<b class="pl-r '+(r>=7.2?'g':r>=6.2?'y':'r')+'">'+String(r.toFixed(1)).replace('.',',')+'</b>').join('')+'<small>últimos jogos</small></div>':'')+
    (pr.length?'<ul class="pp-prizes">'+pr.map(x=>'<li>🏆 '+esc(x.t)+' · '+x.y+'/'+String(x.y+1).slice(-2)+'</li>').join('')+'</ul>':'');
}

// ---- 2) instruções individuais nos duelos ----
Object.assign(individualRoles,{press:'Pressionar o portador',long:'Rematar de longe'});
instructionEffect=(prev=>function(unit,score,instructions){
  const e=prev(unit,score,instructions);
  for(const player of unit){const v=instructions?.[player.p.id];if(v==='press'){e.load+=4;e.transition+=score(player,['tackling','speed'])*.02;}if(v==='long')e.attack+=score(player,['shooting'])*.02;}
  return e;
})(instructionEffect);
const PL_IW={pass:{base:1.3,pivot:.7},recv:{pivot:1.7,base:.5},shoot:{pivot:1.5,long:1.6,base:.5},cut:{press:1.6,base:1.2},mark:{press:1.3,mark:1.1}};
const plI=(S,p,k)=>PL_IW[k][S?.instr?.[p.id]]??1;
plPoss2=function(ctx,side,S,O,counter=false){
  const att=S.sk,def=O.sk,TA=S.tac,TD=O.tac;
  const T=plTeam(ctx,side),D=plTeam(ctx,side==='a'?'b':'a');
  T.poss++;
  if(!att.length)return {lost:true,by:null};
  let passer=null,receiver,m1=0,cut=null;
  if(!counter){
    passer=plPick(att,p=>{const s=plSk(p);return (s.passing+s.vision+2)*plI(S,p,'pass');});
    const others=att.filter(p=>p!==passer);
    receiver=others.length?plPick(others,p=>{const s=plSk(p);return (s.movement+s.speed+2)*plI(S,p,'recv');}):passer;
    if(receiver!==passer){
      cut=def.length?plPick(def,p=>{const s=plSk(p);return (s.positioning+s.tackling+2)*plI(O,p,'cut');}):null;
      const ps=plSk(passer),cs=cut?plSk(cut):null;
      m1=(ps.passing+ps.vision)/2-(cs?(cs.positioning+cs.tackling)/2:8);
      T.pas++;plAdd(ctx,passer.id,'pas');
      const pressBonus=cut&&O.instr?.[cut.id]==='press'?.025:0;
      if(Math.random()>plClamp(.8+PLK.m1*m1+TA.pas-TD.od.int-TD.cut-pressBonus,.5,.96)){plAdd(ctx,passer.id,'pasF');if(cut){plAdd(ctx,cut.id,'int');D.rec++;}return {lost:true,by:cut,from:passer,stage:1};}
      T.ok++;
    }
  }else receiver=plPick(att,p=>{const s=plSk(p);return (s.speed+s.movement+2)*plI(S,p,'recv');});
  const defs=counter&&S.recovFrom?def.filter(p=>p.name!==S.recovFrom):def;
  // quem tem a instrução de marcar o principal rematador encosta-se a ele
  let marker=null;
  const mk=defs.find(p=>O.instr?.[p.id]==='mark');
  if(mk&&S.best===receiver.id)marker=mk;
  if(!marker)marker=defs.length?plPick(defs,p=>{const s=plSk(p);return (s.marking+s.tackling+2)*plI(O,p,'mark');}):null;
  const rs=plSk(receiver),ms=marker?plSk(marker):null;
  const m2=(rs.movement+rs.speed+rs.finishing)/3-(ms?(ms.marking+ms.tackling+ms.speed)/3:8)-(marker&&marker===mk?1.5:0);
  const pressed=marker&&O.instr?.[marker.id]==='press';
  if(Math.random()>plClamp(.5+PLK.m2*m2+TA.ent+TD.od.ent+(counter?.12+TA.cq:0)-(pressed?.02:0),.2,.88)){
    // «rematar de longe»: em vez de perder a bola, às vezes arrisca de fora
    if(S.instr?.[receiver.id]==='long'&&Math.random()<.45){
      T.rem++;plAdd(ctx,receiver.id,'rem');
      const ch={shooter:receiver,assist:passer&&passer!==receiver?passer:null,margin:m1*.4,counter,via:{c:counter?1:0,p:passer&&passer!==receiver?passer.name:null,rc:receiver.name,m:null,s:receiver.name,r:S.recov??null,ro:S.recovFrom??null,lg:1}};
      if(Math.random()<plClamp(PL_DNG*.45,.02,.3)*S.rate){plAdd(ctx,receiver.id,'remP');return {danger:ch};}
      return {harmless:ch};
    }
    plAdd(ctx,receiver.id,'perd');if(marker){plAdd(ctx,marker.id,'des');D.rec++;}return {lost:true,by:marker,from:receiver,stage:2};
  }
  plAdd(ctx,receiver.id,'drb');
  const shooter=Math.random()<.6?receiver:plPick(att,p=>(plSk(p).finishing+1)*(p.id===S.markedId?.55:1)*plI(S,p,'shoot'));
  T.rem++;plAdd(ctx,shooter.id,'rem');
  const pD=plClamp(PL_DNG+PLK.d*m2+TA.dng+TD.od.dng+(counter?.08+TA.cq:0)+(pressed?.02:0)-(S.instr?.[shooter.id]==='long'?.03:0),.04,.65)*S.rate;
  const chain={shooter,assist:shooter!==receiver?receiver:(passer&&passer!==receiver?passer:null),margin:m1*.4+m2,counter,
    via:{c:counter?1:0,p:passer&&passer!==receiver?passer.name:null,rc:receiver.name,m:marker?.name??null,s:shooter.name,r:S.recov??null,ro:S.recovFrom??null,lg:S.instr?.[shooter.id]==='long'?1:0}};
  if(Math.random()<pD){plAdd(ctx,shooter.id,'remP');return {danger:chain};}
  return {harmless:chain};
};
// «ficar na base» protege dos contra-ataques
plRun=(prev=>function(ctx,sides,minutes){
  for(const s of [sides.a,sides.b]){if(!s||s._ib)continue;s._ib=1;
    const has=k=>s.sk.some(p=>s.instr?.[p.id]===k);
    if(has('base'))s.tac={...s.tac,safe:s.tac.safe*.85};
    s.best=[...s.sk].sort((x,y)=>skillValues(y).shooting-skillValues(x).shooting)[0]?.id??null;}
  return prev(ctx,sides,minutes);
})(plRun);
// as instruções entram nos lados: a tua equipa (ao vivo e nos jogos simulados) e o treinador adversário
plSide=(prev=>function(str,plan,rate,markedId=null){
  const s=prev(str,plan,rate,markedId);
  try{
    const team=s.sk[0]?.team??s.keeper?.team;
    if(team===state.team)s.instr=(state.match&&[state.match.home,state.match.away].includes(team)?state.match.instructions:null)??state.instructions?.[team]??{};
    else if(team!=null){
      // o treinador adversário: às vezes marca o teu melhor rematador e põe um pivô
      const live=state.match&&[state.match.home,state.match.away].includes(team)?state.match:null;
      if(live){
        if(!live.aiInstr){live.aiInstr={};const mine=activeFive(live,state.team).slice(1).map(id=>state.players[id]).filter(Boolean);
          const sk=s.sk;if(Math.random()<.35&&sk.length){const d=[...sk].sort((x,y)=>skillValues(y).marking-skillValues(x).marking)[0];live.aiInstr[d.id]='mark';}
          if(Math.random()<.4&&sk.length){const f=[...sk].sort((x,y)=>skillValues(y).finishing-skillValues(x).finishing)[0];if(!live.aiInstr[f.id])live.aiInstr[f.id]='pivot';}
          void mine;}
        s.instr=live.aiInstr;
      }
    }
  }catch(e){console.error(e);}
  return s;
})(plSide);
plViaText=(prev=>function(v){let t=prev(v);if(v?.lg)t=t.replace(/ $/,' Remate de longe! ');return t;})(plViaText);

// ---- 3) árbitros com feitio ----
function refProfile(name){
  let h=0;for(const c of String(name??''))h=(h*31+c.charCodeAt(0))%100003;
  const f=.78+(h%45)/100,c=.8+((h>>3)%41)/100;
  return {f,c,label:f>=1.15?'rigoroso':f<=.9?'deixa jogar':c>=1.15?'mostra muitos cartões':'equilibrado'};
}
function refTag(refs){try{const r=refProfile(refs?.[0]?.[1]);return ' · <b class="ref-tag ref-'+(r.label==='equilibrado'?'n':r.label==='deixa jogar'?'g':'r')+'">'+r.label+'</b>';}catch{return '';}}
let plRefF=1,plRefC=1;
foulRate=(prev=>function(plan){return prev(plan)*plRefF;})(foulRate);
drawFoul=function(live,side,tactic){
  if(live.refF==null){let r=null;try{r=gameReferees(live);}catch{}const pr=refProfile(r?.[0]?.[1]);live.refF=pr.f;live.refC=pr.c;}
  plRefF=live.refF;
  try{
    if(Math.random()*matchLength>=foulRate(tactic))return;
    const draw=Math.random()*sideDiscipline(live,side)/live.refC;
    if(draw<.075)addCard(live,side,'blue');
    else if(draw<.21)addCard(live,side,'yellow');
    else addTeamFoul(live,side);
  }finally{plRefF=1;}
};
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  let r=null;try{r=gameReferees({...fixture,home,away,label,round});}catch{}
  const pr=refProfile(r?.[0]?.[1]);plRefF=pr.f;
  try{return prev(home,away,label,round,knockout,fixture);}finally{plRefF=1;}
})(play);
"""
CSS = r"""
/* V4.59 · notas e árbitros */
.pp-notes{margin-top:12px}
.pp-lastn{display:flex;gap:8px;align-items:center;padding:10px 16px}
.pp-lastn b{padding:3px 8px;border-radius:8px;background:#ffffff0d}
.pp-lastn small{color:var(--muted)}
.pp-prizes{margin:0;padding:4px 16px 12px 32px}
.ref-tag{font-weight:800}.ref-tag.ref-r{color:#ff8f8f}.ref-tag.ref-g{color:#7be0a0}.ref-tag.ref-n{color:#ffd56e}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
