"""V5.55 · Espanha completa (proposta aprovada pelo utilizador a 04/12/2026).
- OK Liga com as 26 jornadas reais (corrigido em `base/calendario_ligas.json` pelo `ferramentas/calendario_ligas.py`:
  eram 30 e o jogo saltava datas; jornadas 16–19 estimadas 06/02, 13/02, 17/02, 20/02; datas com asterisco = alternativas, ignoradas).
- Copa del Rey: Final Eight de 4 a 7/03 numa só sede (quartos 2 jogos a 04/03 e 2 a 05/03, meias 06/03, final 07/03),
  jogada pelas datas (entrada nova em `LD53`, avanço `adv`); sorteio logo que acaba a 1.ª volta da OK Liga (`esp55Draw`).
- Play-off da OK Liga (motor genérico `PL55`, pronto para outras ligas): 8 primeiros; quartos à melhor de 3 (jogos 1 e 3 em casa
  do mais bem classificado) a 01, 15, 22/05; meias à melhor de 5 (jogos 1, 2 e 5 em casa do mais bem classificado) a 04, 06, 08/06
  + 11 e 13/06 estimadas; final à melhor de 5 a 18, 20, 22, 25, 27/06 (estimadas). Campeão e finalista sobem aos 2 primeiros lugares
  da classificação final. `state.pl55[etiqueta]`."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.55 · Copa del Rey: Final Eight de 4 a 7/03 =====
LD53.push({k:'esp',label:spanishCup.label,cup:()=>state?.spanishCup,slots:spanishCup.slots,
  d:['2027-03-04','2027-03-06','2027-03-07'],
  adv:(cup,slot,fx,games)=>{
    const step=spanishCup.slots.indexOf(slot),w=games.map(g=>g.winner);
    if(step===2)cup.champion=w[0];
    else addSpanishCupRound(cup,step===0?[[w[0],w[1]],[w[2],w[3]]]:[w],step+1);
  }});
ld53Day=(prev=>function(g,year=state.year){
  const c=ld53Comp(g);
  if(c?.k!=='esp'||!ld53IsDated(g)||g.slot!==c.slots[0]||g.home==null)return prev(g,year);
  const fx=(c.cup()?.schedule??[]).filter(x=>x.slot===g.slot),i=fx.findIndex(x=>x.home===g.home&&x.away===g.away);
  return Date.parse((i>=2?'2027-03-05':'2027-03-04')+'T00:00:00Z')+ld52Shift(year);
})(ld53Day);
function esp55Draw(){
  const cup=state?.spanishCup;if(!cup||cup.entrants.length)return;
  const g=spanishCup.league,cut=spanishCupCutoff(state);
  if(ld52Played(g)<cut||(ld52S().pp??[]).some(x=>x[0]===g&&x[1]<=cut))return;
  drawSpanishCup(state);
}
finishSpanishCupRound=function(){};
ld53DueGames=function(label,day){
  const out=[];
  for(const c of LD53){
    if(label!=null&&c.label!==label)continue;
    const cup=c.cup(),slot=ld53Next(c);if(!cup||slot===null)continue;
    out.push(...cup.schedule.filter(g=>g.slot===slot&&(day==null||ld53Day(g)===day)));
  }
  return out;
};
ld53CatchUp=function(day){
  const L=ld53S(),me=ld52Me();let n=0;
  try{esp55Draw();}catch(e){console.error(e);}
  for(const c of LD53){
    const cup=c.cup();if(!cup)continue;
    if(L.cs[c.k]===undefined)L.cs[c.k]=c.slots.filter(s=>(cup.games??[]).some(g=>g.slot===s)).length;
    for(let guard=0;guard<12;guard++){
      const i=L.cs[c.k]??0;if(i>=c.slots.length)break;
      const slot=c.slots[i],fx=cup.schedule.filter(g=>g.slot===slot);
      if(c.adv&&!fx.length)break;
      const due=fx.length?Math.max(...fx.map(g=>ld53Day(g))):ld53Day({label:c.label,slot});
      if(due>day)break;
      if(me!=null&&fx.some(g=>(g.home===me||g.away===me)&&!(state.playedMatches??[]).some(m=>compareCupGame(m,g))))break;
      const games=[];
      for(const f of fx){
        const game=play(f.home,f.away,f.label,f.round,f.knockout,f);
        cup.games.push(game);games.push(game);
        if([game.home,game.away].includes(state.team))state.latest.push(game);
      }
      if(c.adv)c.adv(cup,slot,fx,games);else if(c.k==='por')ld53PorAdvance(cup,slot,fx);else advanceClubCup(cup,clubCupRules[c.idx],slot);
      L.cs[c.k]=i+1;n++;
    }
  }
  return n;
};

// ===== V5.55 · Play-offs das ligas (motor genérico; OK Liga) =====
const PL55=[
  {g:1,label:'Play-off da OK Liga',lig:'da OK Liga',champ:'campeão de Espanha',win:'conquista a OK Liga',W:[2,3,3],
   H:[[1,0,1],[1,1,0,0,1],[1,1,0,0,1]],
   D:[['2027-05-01','2027-05-15','2027-05-22'],
      ['2027-06-04','2027-06-06','2027-06-08','2027-06-11','2027-06-13'],
      ['2027-06-18','2027-06-20','2027-06-22','2027-06-25','2027-06-27']]}
];
const PL55_ST=['Quartos de final','Meias-finais','Final'],PL55C={hide:false,days:new Map()};
function pl55Of(label){return PL55.find(c=>c.label===label)??null;}
function pl55Get(c){const o=state?.pl55?.[c.label];return o&&o.y===state.year?o:null;}
function pl55Day(g,year=state?.year){
  const c=g&&pl55Of(g.label);if(!c||!Number.isInteger(g.round))return null;
  const st=Math.floor(g.round/10)-1,k=g.round%10,d=c.D[st]?.[k-1];
  return d?Date.parse(d+'T00:00:00Z')+ld52Shift(year):null;
}
function pl55Ready(c){
  if(!state?.groups?.[c.g]||ld52Played(c.g)<ld52R(c.g))return false;
  return !(ld52S().pp??[]).some(x=>x[0]===c.g);
}
function pl55Series(st,i,a,b,seeds){return {st,i,a,b,sa:seeds.indexOf(a)+1,sb:seeds.indexOf(b)+1,wa:0,wb:0,w:null};}
function pl55Next(c,s){
  if(s.w!=null)return null;
  const k=s.wa+s.wb+1,top=c.H[s.st][k-1],home=top?s.a:s.b,away=top?s.b:s.a;
  return {home,away,label:c.label,round:(s.st+1)*10+k,knockout:true,neutral:false,stage:PL55_ST[s.st]+' · Jogo '+k,pl55:1};
}
function pl55Active(c){const o=pl55Get(c);return o?o.st[o.st.length-1]:[];}
function pl55Create(c){
  const seeds=table(c.g).slice(0,8).map(r=>r.id);
  if(seeds.length<8)return null;
  const q=[[0,7],[1,6],[2,5],[3,4]].map(([x,y],i)=>pl55Series(0,i,seeds[x],seeds[y],seeds));
  const o=(state.pl55??={})[c.label]={y:state.year,seeds,st:[q],games:[],champion:null,finalist:null};
  try{
    const mine=seeds.includes(state.team),inLeague=membership(state.groups,state.team)===c.g;
    if(mine||inLeague||clubs[state.team]?.country===clubs[seeds[0]]?.country)
      pushNews({kind:'club',mine,team:mine?state.team:seeds[0],subj:c.label+': quartos de final definidos',
        text:'Acabou a fase regular '+c.lig+'. Os quartos de final do play-off, à melhor de 3, são '+q.map(s=>club(s.a)+' – '+club(s.b)).join(', ')+
          '. O primeiro jogo é a '+calendarFormat.format(pl55Day({label:c.label,round:11})).slice(0,5)+'.'});
  }catch(e){console.error(e);}
  return o;
}
function pl55News(c,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const st=PL55_ST[s.st],need=c.W[s.st],my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa,opp=s.a===me?s.b:s.a;
  let subj,text;
  if(s.w===me){subj=s.st===2?club(me)+' é '+c.champ+'!':club(me)+' apurado no play-off ('+st.toLowerCase()+')';
    text=s.st===2?'Ganhou a final do play-off por '+my+'–'+op+' frente '+jrAo(opp)+' e '+c.win+'.':'Venceu a série frente '+jrAo(opp)+' por '+my+'–'+op+' e segue para '+(s.st===0?'as meias-finais':'a final')+' do play-off.';}
  else if(s.w!=null){subj=club(me)+' eliminado no play-off ('+st.toLowerCase()+')';
    text='Perdeu a série frente '+jrAo(opp)+' por '+my+'–'+op+'. '+(s.st===2?'Fica em 2.º lugar na classificação final.':'A época no campeonato acaba aqui.');}
  else{subj=my===op?'Play-off: série empatada '+my+'–'+op+' com '+jrO(opp):my>op?'Play-off: '+club(me)+' lidera a série por '+my+'–'+op:'Play-off: '+club(me)+' perde a série por '+my+'–'+op;
    const f=pl55Next(c,s);
    text=st+' frente '+jrAo(opp)+' (à melhor de '+(need*2-1)+'). '+(my===need-1&&op===need-1?'Tudo se decide no último jogo':'Próximo jogo')+' a '+calendarFormat.format(pl55Day(f)).slice(0,5)+', '+(f.home===me?'em casa':'fora')+'.';}
  try{pushNews({kind:'club',mine:true,team:me,subj,text});}catch(e){console.error(e);}
}
function pl55CatchUp(day){
  if(!state?.groups)return 0;
  const me=ld52Me();let n=0;
  for(const c of PL55){
    let o=pl55Get(c);
    if(!o){if(!pl55Ready(c))continue;o=pl55Create(c);if(!o)continue;}
    for(let guard=0;guard<60&&o.champion==null;guard++){
      let moved=false;
      const st=o.st.length-1,ser=o.st[st];
      for(const s of ser){
        const f=pl55Next(c,s);if(!f||pl55Day(f)>day)continue;
        if(me!=null&&(f.home===me||f.away===me)&&!(state.playedMatches??[]).some(m=>m.label===f.label&&m.round===f.round&&m.home===f.home&&m.away===f.away))continue;
        const g=play(f.home,f.away,f.label,f.round,true,f);
        o.games.push(g);
        if(f.home===state.team||f.away===state.team)state.latest.push(g);
        const w=g.winner??(g.a>g.b?g.home:g.away);
        if(w===s.a)s.wa++;else s.wb++;
        if(s.wa>=c.W[st])s.w=s.a;else if(s.wb>=c.W[st])s.w=s.b;
        pl55News(c,s);n++;moved=true;
      }
      if(ser.every(s=>s.w!=null)){
        if(st===2){
          const f=ser[0];o.champion=f.w;o.finalist=f.w===f.a?f.b:f.a;
          const near=o.seeds.includes(state.team)||membership(state.groups,state.team)===c.g||clubs[state.team]?.country===clubs[o.champion]?.country;
          if(o.champion!==state.team&&near)try{pushNews({kind:'club',mine:o.finalist===state.team,team:o.champion,subj:club(o.champion)+' é '+c.champ,
            text:jrO(o.champion,true)+' ganhou a final do play-off '+jrAo(o.finalist)+' por '+Math.max(f.wa,f.wb)+'–'+Math.min(f.wa,f.wb)+' e '+c.win+'.'});}catch(e){console.error(e);}
          break;
        }
        const W=ser.map(s=>s.w),seeds=o.seeds;
        const pairs=st===0?[[W[0],W[3]],[W[1],W[2]]]:[[W[0],W[1]]];
        o.st.push(pairs.map(([x,y],i)=>{const [a,b]=seeds.indexOf(x)<=seeds.indexOf(y)?[x,y]:[y,x];return pl55Series(st+1,i,a,b,seeds);}));
        moved=true;
      }
      if(!moved)break;
    }
  }
  return n;
}
function pl55Own(){
  if(typeof unemp==='function'&&unemp())return [];
  const out=[];
  for(const c of PL55){const s=pl55Active(c).find(x=>x.w==null&&(x.a===state.team||x.b===state.team));const f=s&&pl55Next(c,s);if(f)out.push(f);}
  return out;
}
function pl55Done(){return PL55.every(c=>!state?.groups?.[c.g]||pl55Get(c)?.champion!=null);}
function pl55TeamDays(team){
  let out=null;
  for(const c of PL55){
    const o=pl55Get(c);if(!o||!o.seeds.includes(team))continue;
    const key=c.label+'|'+state.year;
    if(!PL55C.days.has(key))PL55C.days.set(key,new Set(c.D.flat().map(d=>Date.parse(d+'T00:00:00Z')+ld52Shift(state.year))));
    out=PL55C.days.get(key);
  }
  return out??LD53E;
}
ld52CatchUp=(prev=>function(day){return prev(day)+pl55CatchUp(day);})(ld52CatchUp);
ld52OwnLeague=(prev=>function(){return prev().concat(pl55Own());})(ld52OwnLeague);
ld52AllDone=(prev=>function(){return prev()&&pl55Done();})(ld52AllDone);
ld52Key=(prev=>function(){return prev()+'|'+PL55.map(c=>{const o=pl55Get(c);return o?o.games.length+'.'+o.st.length:'-';}).join(',');})(ld52Key);
ld52Idle=(prev=>function(){
  const t=prev();
  if(state.round<seasonLength||pl55Done())return t;
  let m=Infinity;
  for(const c of PL55){
    if(!pl55Get(c)){if(state.groups?.[c.g])m=Math.min(m,pl55Day({label:c.label,round:11}));continue;}
    for(const s of pl55Active(c)){const f=pl55Next(c,s);if(f)m=Math.min(m,pl55Day(f));}
  }
  return Number.isFinite(m)?Math.min(t,Math.max(m,state.today??m)):t;
})(ld52Idle);
ld52Cup=(prev=>function(game,year,t){
  const p=pl55Day(game,year);if(p!=null)return p;
  const x=prev(game,year,t);
  if(game?.slot===undefined||game.openingDay!==undefined||game.friendly||game.home==null||year!==state?.year||ld53IsDated(game))return x;
  const h=pl55TeamDays(game.home),a=pl55TeamDays(game.away);
  if(!h.has(x)&&!a.has(x))return x;
  const S=[h,a,po54TeamDays(game.home),po54TeamDays(game.away),ld53TeamDays(game.home),ld53TeamDays(game.away),ld52Busy(game.home,year),ld52Busy(game.away,year)];
  for(const k of [1,-1,2,-2,3,-3,4,5,6]){const y=x+k*DAY52;if(!S.some(B=>B.has(y)))return y;}
  return x;
})(ld52Cup);
table=(prev=>function(group){
  const rows=prev(group);
  const c=PL55.find(x=>x.g===group);if(!c)return rows;
  const o=pl55Get(c);if(!o||o.champion==null)return rows;
  const top=[o.champion,o.finalist];
  return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
})(table);
trophyFor=(prev=>function(game){
  const lc=PL55.find(c=>leagues[c.g]===game?.label);
  if(lc)return null;
  const c=pl55Of(game?.label);
  if(c){
    const o=pl55Get(c);if(!o||o.champion==null||Math.floor(game.round/10)!==3)return null;
    const last=[...o.games].reverse().find(g=>Math.floor(g.round/10)===3);
    if(!last||last.round!==game.round||last.home!==game.home)return null;
    return {team:o.champion,loser:o.finalist,label:leagues[c.g],kind:'league'};
  }
  return prev(game);
})(trophyFor);
teamCalendar=(prev=>function(){
  const list=prev();
  if(PL55C.hide)return list;
  const own=g=>g.home===state.team||g.away===state.team;
  const add=[];
  for(const c of PL55){const o=pl55Get(c);if(o)add.push(...o.games.filter(own));}
  add.push(...pl55Own());
  const extra=add.filter(g=>!list.some(x=>x.label===g.label&&x.round===g.round&&x.home===g.home));
  return extra.length?[...list,...extra].sort((a,b)=>fixtureDay(a)-fixtureDay(b)):list;
})(teamCalendar);
competitionGoals=(prev=>function(){PL55C.hide=true;try{return prev();}finally{PL55C.hide=false;}})(competitionGoals);
othComps=(prev=>function(live){
  const out=prev(live);
  try{
    const day=fixtureDay(live);
    for(const c of PL55)for(const s of pl55Active(c)){const f=pl55Next(c,s);if(!f||pl55Day(f)!==day)continue;
      if(f.home===live.home&&f.away===live.away&&f.label===live.label)continue;
      if(!out.has(c.label))out.set(c.label,[]);out.get(c.label).push([f.home,f.away,f.label,f.round,true,f]);}
  }catch(e){console.error(e);}
  return out;
})(othComps);
play=(prev=>function(...a){
  const g=prev.apply(this,a);
  if(g&&pl55Of(g.label)&&typeof JR!=='undefined'){if(JR.col&&JR.col.at(-1)===g)JR.col.pop();if(JR.tor)delete JR.tor[g.label];}
  return g;
})(play);
function pl55Section(c){
  const o=pl55Get(c),dd=i=>calendarFormat.format(Date.parse(i+'T00:00:00Z')+ld52Shift(state.year)).slice(0,5);
  const rule=c.H[1][1]?'Quartos: jogos 1 e 3 em casa do mais bem classificado; meias e final: jogos 1, 2 e 5.':'Jogos 1, 3 e 5 em casa do mais bem classificado.';
  const head='<header><span>Play-off do título</span><small>Quartos à melhor de 3 ('+c.D[0].map(dd).join(', ')+') · meias à melhor de 5 (a partir de '+dd(c.D[1][0])+') · final à melhor de 5 (a partir de '+dd(c.D[2][0])+'). '+rule+'</small></header>';
  if(!o)return '<section class="fx-month po54">'+head+'<p class="fx-empty">Os oito primeiros da fase regular jogam o play-off. O quadro fica definido no fim da fase regular.</p></section>';
  const cols=PL55_ST.map((name,st)=>'<div class="po54-col"><h4>'+name+'</h4>'+(o.st[st]?o.st[st].map(po54Box).join(''):'<p class="fx-empty">—</p>')+'</div>').join('');
  const champ=o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Campeão · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const entries=o.st.map((ser,st)=>({label:PL55_ST[st],played:o.games.some(g=>Math.floor(g.round/10)===st+1),
    games:[...o.games.filter(g=>Math.floor(g.round/10)===st+1),...ser.map(s=>pl55Next(c,s)).filter(Boolean)].sort((a,b)=>a.round-b.round)}));
  return '<section class="fx-month po54">'+head+champ+'<div class="po54-grid">'+cols+'</div>'+resultTabs('pl55-'+c.g,entries)+'</section>';
}
standings=(prev=>function(){
  const out=prev();
  const c=PL55.find(x=>x.g===league);
  if(!c||compView==='hist')return out;
  try{return out+pl55Section(c);}catch(e){console.error(e);return out;}
})(standings);
"""

# Correção do v554: a notícia do play-off do Placard só diz «ficou fora dos oito primeiros» se a tua equipa joga o Placard.
once("(mine?'.':'. '+club(state.team)+' ficou fora dos oito primeiros.')",
     "(mine||membership(state.groups,state.team)!==0?'.':'. '+club(state.team)+' ficou fora dos oito primeiros.')", "v555-po54-news")

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v555-js")
OUT.write_text(html, encoding="utf-8")
