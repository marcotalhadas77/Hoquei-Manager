"""V5.54 · Supertaça de Espanha na data real e play-off do Campeonato Placard (pedido do utilizador, proposta aprovada a 04/12/2026).
1) Supertaça de Espanha a 24 e 25/10 (meias-finais e final; épocas seguintes com o mesmo dia da semana, `ld52Shift`):
   dias de abertura negativos (`openingStageDays`; dia 1 = 29/10), a validação aceita jogos de abertura antes de 29/10.
   Gravações antigas já com o quadro na data velha continuam na data velha.
2) Play-off do Placard (formato do Excel Mestre, FPP): 8 primeiros da fase regular; quartos à melhor de 3 (1×8, 2×7, 3×6, 4×5),
   meias (VQ1×VQ4, VQ2×VQ3) e final à melhor de 5; jogos 1, 3 e 5 em casa do mais bem classificado; cada jogo tem vencedor
   (prolongamento e penáltis). Datas estimadas (o Excel não as tem): quartos 02, 05, 08/06; meias 11, 14, 17, 20, 23/06;
   final 26, 29/06, 02, 05, 08/07. Campeão = vencedor do play-off; classificação final = campeão e finalista nos 2 primeiros,
   o resto como na fase regular (Europa, Elite Cup, Supertaça e descidas pela classificação final). `state.po54`."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

# jogos de abertura antes de 29/10 (Supertaça de Espanha a 24–25/10) têm dia/slot negativo
once("Number.isInteger(g.slot)&&g.slot>=0&&g.slot<seasonLength&&",
     "Number.isInteger(g.slot)&&(g.slot>=0||Number.isInteger(g.openingDay))&&g.slot<seasonLength&&", "v554-valid")
# página do Placard: os 8 primeiros vão ao play-off
once("league===0?'Os três últimos descem à 2.ª Divisão.'",
     "league===0?'Os 8 primeiros vão ao play-off do título. Os três últimos descem à 2.ª Divisão.'", "v554-note")
once("league===0?(i,n)=>i===0?'z-top'", "league===0?(i,n)=>i<8?'z-top'", "v554-zones")

JS = r"""
// ===== V5.54 · Supertaça de Espanha a 24–25/10 =====
openingStageDays=(prev=>function(rule,year){
  if(rule.country!==1)return prev(rule,year);
  const old=state?.year===year&&(state.openingCups?.[2]?.schedule??[]).some(g=>g.openingDay>0);
  if(old)return prev(rule,year);
  const t=Date.parse('2026-10-24T00:00:00Z')+ld52Shift(year),d=Math.round((t-Date.UTC(year,9,28))/DAY52);
  return [d,d+1];
})(openingStageDays);

// ===== V5.54 · Play-off do Campeonato Placard =====
const PO54='Play-off do Placard',PO54_ST=['Quartos de final','Meias-finais','Final'],PO54_W=[2,3,3];
const PO54_D=[['2027-06-02','2027-06-05','2027-06-08'],
  ['2027-06-11','2027-06-14','2027-06-17','2027-06-20','2027-06-23'],
  ['2027-06-26','2027-06-29','2027-07-02','2027-07-05','2027-07-08']];
const PO54C={y:null,n:-1,m:new Map(),hide:false};
function po54Day(g,year=state?.year){
  if(!g||g.label!==PO54||!Number.isInteger(g.round))return null;
  const st=Math.floor(g.round/10)-1,k=g.round%10,d=PO54_D[st]?.[k-1];
  return d?Date.parse(d+'T00:00:00Z')+ld52Shift(year):null;
}
function po54Get(){const po=state?.po54;return po&&po.y===state.year?po:null;}
function po54Ready(){
  if(ld52Played(0)<ld52R(0))return false;
  return !(ld52S().pp??[]).some(x=>x[0]===0);
}
function po54Series(st,i,a,b,seeds){return {st,i,a,b,sa:seeds.indexOf(a)+1,sb:seeds.indexOf(b)+1,wa:0,wb:0,w:null};}
function po54Create(){
  const seeds=table(0).slice(0,8).map(r=>r.id);
  if(seeds.length<8)return null;
  const q=[[0,7],[1,6],[2,5],[3,4]].map(([x,y],i)=>po54Series(0,i,seeds[x],seeds[y],seeds));
  const po=state.po54={y:state.year,seeds,st:[q],games:[],champion:null,finalist:null};
  try{
    const mine=seeds.includes(state.team);
    pushNews({kind:'club',mine,team:mine?state.team:seeds[0],subj:'Play-off do Placard: quartos de final definidos',
      text:'Acabou a fase regular do Campeonato Placard. Os quartos de final do play-off, à melhor de 3, são '+
        q.map(s=>club(s.a)+' – '+club(s.b)).join(', ')+'. O primeiro jogo é a '+calendarFormat.format(po54Day({label:PO54,round:11})).slice(0,5)+
        (mine?'.':'. '+club(state.team)+' ficou fora dos oito primeiros.')});
  }catch(e){console.error(e);}
  return po;
}
function po54Next(s){
  if(s.w!=null)return null;
  const k=s.wa+s.wb+1,home=k%2?s.a:s.b,away=k%2?s.b:s.a;
  return {home,away,label:PO54,round:(s.st+1)*10+k,knockout:true,neutral:false,stage:PO54_ST[s.st]+' · Jogo '+k,po54:1};
}
function po54Active(){const po=po54Get();return po?po.st[po.st.length-1]:[];}
function po54Played(f){return (state.playedMatches??[]).some(m=>m.label===f.label&&m.round===f.round&&m.home===f.home&&m.away===f.away);}
function po54News(s,g){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const st=PO54_ST[s.st],need=PO54_W[s.st],my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa,opp=s.a===me?s.b:s.a;
  let subj,text;
  if(s.w===me){subj=s.st===2?club(me)+' é campeão nacional!':club(me)+' apurado no play-off ('+st.toLowerCase()+')';
    text=s.st===2?'Ganhou a final do play-off por '+my+'–'+op+' frente '+jrAo(opp)+' e conquista o Campeonato Placard.':'Venceu a série frente '+jrAo(opp)+' por '+my+'–'+op+' e segue para '+(s.st===0?'as meias-finais':'a final')+' do play-off.';}
  else if(s.w!=null){subj=club(me)+' eliminado no play-off ('+st.toLowerCase()+')';
    text='Perdeu a série frente '+jrAo(opp)+' por '+my+'–'+op+'. '+(s.st===2?'Fica em 2.º lugar no Campeonato Placard.':'A época no campeonato acaba aqui.');}
  else{subj=my===op?'Play-off: série empatada '+my+'–'+op+' com '+jrO(opp):my>op?'Play-off: '+club(me)+' lidera a série por '+my+'–'+op:'Play-off: '+club(me)+' perde a série por '+my+'–'+op;
    const f=po54Next(s);
    text=st+' frente '+jrAo(opp)+' (à melhor de '+(need*2-1)+'). '+(my===need-1&&op===need-1?'Tudo se decide no último jogo':'Próximo jogo')+' a '+calendarFormat.format(po54Day(f)).slice(0,5)+', '+(f.home===me?'em casa':'fora')+'.';}
  try{pushNews({kind:'club',mine:true,team:me,subj,text});}catch(e){console.error(e);}
}
function po54CatchUp(day){
  let po=po54Get();
  if(!po){if(!state?.groups||!po54Ready())return 0;po=po54Create();if(!po)return 0;}
  const me=ld52Me();let n=0;
  for(let guard=0;guard<60&&po.champion==null;guard++){
    let moved=false;
    const st=po.st.length-1,ser=po.st[st];
    for(const s of ser){
      const f=po54Next(s);if(!f||po54Day(f)>day)continue;
      if(me!=null&&(f.home===me||f.away===me)&&!po54Played(f))continue;
      const g=play(f.home,f.away,f.label,f.round,true,f);
      po.games.push(g);
      if(f.home===state.team||f.away===state.team)state.latest.push(g);
      const w=g.winner??(g.a>g.b?g.home:g.away);
      if(w===s.a)s.wa++;else s.wb++;
      if(s.wa>=PO54_W[st])s.w=s.a;else if(s.wb>=PO54_W[st])s.w=s.b;
      po54News(s,g);n++;moved=true;
    }
    if(ser.every(s=>s.w!=null)){
      if(st===2){
        const f=ser[0];po.champion=f.w;po.finalist=f.w===f.a?f.b:f.a;
        if(po.champion!==state.team)try{pushNews({kind:'club',mine:po.finalist===state.team,team:po.champion,subj:club(po.champion)+' é campeão nacional',
          text:jrO(po.champion,true)+' ganhou a final do play-off '+jrAo(po.finalist)+' por '+Math.max(f.wa,f.wb)+'–'+Math.min(f.wa,f.wb)+' e conquista o Campeonato Placard.'});}catch(e){console.error(e);}
        break;
      }
      const W=ser.map(s=>s.w),seeds=po.seeds;
      const pairs=st===0?[[W[0],W[3]],[W[1],W[2]]]:[[W[0],W[1]]];
      po.st.push(pairs.map(([x,y],i)=>{const [a,b]=seeds.indexOf(x)<=seeds.indexOf(y)?[x,y]:[y,x];return po54Series(st+1,i,a,b,seeds);}));
      moved=true;
    }
    if(!moved)break;
  }
  return n;
}
function po54Own(){
  if(typeof unemp==='function'&&unemp())return [];
  const s=po54Active().find(x=>x.w==null&&(x.a===state.team||x.b===state.team));
  const f=s&&po54Next(s);return f?[f]:[];
}
function po54Done(){const po=po54Get();return Boolean(po&&po.champion!=null);}
function po54TeamDays(team){
  const po=po54Get();
  if(!po||!po.seeds.includes(team))return LD53E;
  if(PO54C.y!==state.year){PO54C.y=state.year;PO54C.m=new Set(PO54_D.flat().map(d=>Date.parse(d+'T00:00:00Z')+ld52Shift(state.year)));}
  return PO54C.m;
}
// liga: jogos do play-off no seu dia; o teu jogo entra nos «jogos do dia»; a época só acaba com o campeão
ld52CatchUp=(prev=>function(day){return prev(day)+po54CatchUp(day);})(ld52CatchUp);
ld52OwnLeague=(prev=>function(){return prev().concat(po54Own());})(ld52OwnLeague);
ld52AllDone=(prev=>function(){return prev()&&po54Done();})(ld52AllDone);
ld52Key=(prev=>function(){const L=ld52S(),po=po54Get();return prev()+'|'+JSON.stringify(L.cs??{})+'|'+(L.pp?.length??0)+'|'+(po?po.games.length+'.'+po.st.length:'-');})(ld52Key);
ld52Idle=(prev=>function(){
  const t=prev();
  if(state.round<seasonLength||po54Done())return t;
  let m=Infinity;
  for(const s of po54Active()){const f=po54Next(s);if(f)m=Math.min(m,po54Day(f));}
  if(!po54Get())m=Math.min(m,po54Day({label:PO54,round:11}));
  return Number.isFinite(m)?Math.min(t,Math.max(m,state.today??m)):t;
})(ld52Idle);
ld52Cup=(prev=>function(game,year,t){
  const p=po54Day(game,year);if(p!=null)return p;
  const x=prev(game,year,t);
  if(game?.slot===undefined||game.openingDay!==undefined||game.friendly||game.home==null||year!==state?.year||ld53IsDated(game))return x;
  const h=po54TeamDays(game.home),a=po54TeamDays(game.away);
  if(!h.has(x)&&!a.has(x))return x;
  const S=[h,a,ld53TeamDays(game.home),ld53TeamDays(game.away),ld52Busy(game.home,year),ld52Busy(game.away,year)];
  for(const k of [1,-1,2,-2,3,-3,4,5,6]){const y=x+k*DAY52;if(!S.some(B=>B.has(y)))return y;}
  return x;
})(ld52Cup);
// classificação final do Placard: campeão e finalista do play-off nos dois primeiros lugares
table=(prev=>function(group){
  const rows=prev(group);
  if(group!==0)return rows;
  const po=po54Get();if(!po||po.champion==null)return rows;
  const top=[po.champion,po.finalist];
  return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
})(table);
// troféu: o Placard ganha-se na final do play-off
trophyFor=(prev=>function(game){
  if(game?.label===leagues[0])return null;
  if(game?.label===PO54){
    const po=po54Get();if(!po||po.champion==null||Math.floor(game.round/10)!==3)return null;
    const last=[...po.games].reverse().find(g=>Math.floor(g.round/10)===3);
    if(!last||last.round!==game.round||last.home!==game.home)return null;
    return {team:po.champion,loser:po.finalist,label:leagues[0],kind:'league'};
  }
  return prev(game);
})(trophyFor);
// calendário da equipa: jogos do play-off (jogados e o próximo)
teamCalendar=(prev=>function(){
  const list=prev(),po=po54Get();
  if(!po||PO54C.hide)return list;
  const own=g=>g.home===state.team||g.away===state.team;
  const add=[...po.games.filter(own),...po54Own()].filter(g=>!list.some(x=>x.label===g.label&&x.round===g.round&&x.home===g.home));
  return add.length?[...list,...add].sort((a,b)=>fixtureDay(a)-fixtureDay(b)):list;
})(teamCalendar);
competitionGoals=(prev=>function(){PO54C.hide=true;try{return prev();}finally{PO54C.hide=false;}})(competitionGoals);
othComps=(prev=>function(live){
  const out=prev(live);
  try{
    const day=fixtureDay(live);
    for(const s of po54Active()){const f=po54Next(s);if(!f||po54Day(f)!==day)continue;
      if(f.home===live.home&&f.away===live.away&&f.label===live.label)continue;
      if(!out.has(PO54))out.set(PO54,[]);out.get(PO54).push([f.home,f.away,f.label,f.round,true,f]);}
  }catch(e){console.error(e);}
  return out;
})(othComps);
// o resumo automático da jornada não trata os jogos do play-off como taça (as notícias da série dizem o que conta)
play=(prev=>function(...a){
  const g=prev.apply(this,a);
  if(g?.label===PO54&&typeof JR!=='undefined'){if(JR.col&&JR.col.at(-1)===g)JR.col.pop();if(JR.tor)delete JR.tor[PO54];}
  return g;
})(play);
// página do Placard: quadro do play-off
function po54Box(s){
  const row=(id,seed,w)=>'<div class="po54-r'+(s.w===id?' win':s.w!=null?' out':'')+'">'+crestBadge(id,20)+'<span>'+seed+'.º '+esc(club(id))+'</span><b>'+w+'</b></div>';
  return '<div class="po54-s">'+row(s.a,s.sa,s.wa)+row(s.b,s.sb,s.wb)+'</div>';
}
function po54Section(){
  const po=po54Get(),dd=i=>calendarFormat.format(Date.parse(i+'T00:00:00Z')+ld52Shift(state.year)).slice(0,5);
  const head='<header><span>Play-off do título</span><small>Quartos à melhor de 3 ('+PO54_D[0].map(dd).join(', ')+') · meias à melhor de 5 (a partir de '+dd(PO54_D[1][0])+') · final à melhor de 5 (a partir de '+dd(PO54_D[2][0])+'). Jogos 1, 3 e 5 em casa do mais bem classificado.</small></header>';
  if(!po)return '<section class="fx-month po54">'+head+'<p class="fx-empty">Os oito primeiros da fase regular jogam o play-off. O quadro fica definido no fim da fase regular.</p></section>';
  const cols=PO54_ST.map((name,st)=>'<div class="po54-col"><h4>'+name+'</h4>'+(po.st[st]?po.st[st].map(po54Box).join(''):'<p class="fx-empty">—</p>')+'</div>').join('');
  const champ=po.champion!=null?'<div class="comp-champ">'+crestBadge(po.champion,26)+'<span>Campeão nacional · <strong>'+esc(club(po.champion))+'</strong></span></div>':'';
  const entries=po.st.map((ser,st)=>({label:PO54_ST[st],played:po.games.some(g=>Math.floor(g.round/10)===st+1),
    games:[...po.games.filter(g=>Math.floor(g.round/10)===st+1),...ser.map(po54Next).filter(Boolean)].sort((a,b)=>a.round-b.round)}));
  return '<section class="fx-month po54">'+head+champ+'<div class="po54-grid">'+cols+'</div>'+resultTabs('po54',entries)+'</section>';
}
standings=(prev=>function(){
  const out=prev();
  if(league!==0||compView==='hist')return out;
  try{return out+po54Section();}catch(e){console.error(e);return out;}
})(standings);
"""

CSS = r"""
/* V5.54 · quadro do play-off do Placard */
.po54-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:8px 0 12px}
.po54-col h4{margin:0 0 6px;font-size:.78rem;text-transform:uppercase;letter-spacing:.06em;color:#ffd56e}
.po54-s{border:1px solid rgba(255,255,255,.12);border-radius:6px;margin-bottom:8px;overflow:hidden}
.po54-r{display:flex;align-items:center;gap:8px;padding:5px 8px}
.po54-r+.po54-r{border-top:1px solid rgba(255,255,255,.08)}
.po54-r span{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.po54-r b{min-width:18px;text-align:center}
.po54-r.win{background:rgba(255,213,110,.12)}.po54-r.win b{color:#ffd56e}
.po54-r.out{opacity:.55}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v554-js")
once("</style>\n</head>", CSS + "</style>\n</head>", "v554-css")
OUT.write_text(html, encoding="utf-8")
