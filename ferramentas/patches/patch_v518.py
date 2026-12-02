"""V5.18 · Antevisão e resumo da jornada; ficha do jogo (pedido do utilizador com imagens do FM24 e leitura do CM4:
ficha do próximo jogo com notícias das equipas, odds e relatório do olheiro; resumo depois de cada jogo com o resultado
em contexto — séries, liderança, descida, surpresas; só ideias, textos escritos de raiz).
1. Saem os avisos «Faltam N dias para…» e «Dia de jogo!» (o botão JOGO já avisa).
2. Antevisão da jornada (`jrPreviewDay` no `dayNews`, 2 dias antes do teu jogo, uma por competição em que jogas):
   todos os jogos da jornada com dia, hora e posição (taças: fase e 1.ª mão), jogo principal escolhido pela classificação,
   dérbi, detentor do título e estrelas; texto com a liderança, séries e o teu jogo; caixa «Jogo principal»; botões
   Jogos/Classificação. Notícia `kind:'jrprev'` com os dados em `n.jr` (desenhada por `ibCard`).
3. Ficha do jogo na página do dia de jogo (`jrFicha` dentro do cabeçalho): lesionados, castigados e em dúvida das duas
   equipas, odds 1-X-2 pela força dos clubes e relatório do olheiro (sistema e estilo do treinador adversário).
4. Resumo da jornada (`finishRound`/`finishOpeningDay` embrulhados, jogos apanhados pelo `play` em `JR.col`): resultados,
   marcadores do teu jogo, classificação (5 primeiros + a tua equipa), frases (liderança, a tua posição, séries, fim de
   série, surpresa, descida, golos; nas taças quem passa e o campeão), Equipa da jornada dentro do resumo
   (`plTeamOfRound` guarda em `JR.tor`) e recordes do teu clube (público em casa, jogos oficiais seguidos sem perder;
   `state.jr.rec`). Notícia `kind:'jrsum'`."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("""    if(left<=0)pushNews({kind:'match',mine:true,team:state.team,text:'Dia de jogo! '+who+'. Carrega em JOGO quando estiveres pronto.'});
    else if([1,3,7].includes(left))pushNews({kind:'match',mine:true,team:state.team,text:'Faltam '+left+(left===1?' dia':' dias')+' para '+who+'.'});""",
     """    jrPreviewDay(day);""", "countdown")

JS = r"""
// ===== V5.18 · Antevisão e resumo da jornada; ficha do jogo =====
newsKinds.jrprev=['Antevisão da jornada','»'];newsKinds.jrsum=['Resumo da jornada','✓'];
const JR={col:null,tor:null};
function jrS(){const s=state.jr??={};s.pv??=[];s.rec??={};return s;}
function jrLeagueIdx(label){const i=leagues.indexOf(label);return i>=0&&!cups.includes(label)?i:-1;}
function jrJornada(li,round){return round-(promotionGroups.includes(li)?regularLength:0);}
function jrRoundGames(label){
  const out=[];
  try{
    if(state.openingDay){for(const g of openingFixtures())if(g.label===label)out.push({...g});return out;}
    const li=jrLeagueIdx(label);
    if(li>=0)for(const [h,a] of roundFixtures(li))out.push({home:h,away:a,label,round:state.round+1,knockout:false});
    const ci=cups.indexOf(label),er=europeanRounds.indexOf(state.round);
    if(ci>=0&&er>=0)for(const [h,a] of state.cups[ci]?.pairs??[])out.push({home:h,away:a,label,round:er,knockout:true});
    for(const g of clubCupGamesAt(state.round))if(g.label===label)out.push({...g});
  }catch(e){console.error(e);}
  return out;
}
function jrStage(games){
  const g=games.find(x=>x.stage);if(g)return g.stage;
  const n=games.length;return n<=1?'Final':n===2?'Meias-finais':n<=4?'Quartos de final':n<=8?'Oitavos de final':'Eliminatória';
}
function jrHolder(label){const h=(state.compHistory??[]).find(x=>x.year===state.year-1&&x.label===label);return h?.podium?.[0]??null;}
function jrFirstLeg(g){
  if(g.firstLeg===undefined)return null;
  const ed=[...(state.clubCups??[]),...domesticCupEditions()].find(c=>c.label===g.label);
  return ed?.games?.find(x=>x.round===g.firstLeg&&x.home===g.away&&x.away===g.home)??null;
}
function jrForm(label,t){
  return state.games.filter(g=>g.label===label&&(g.home===t||g.away===t)&&isPlayed(g)).sort((x,y)=>x.round-y.round)
    .map(g=>{const f=g.home===t?g.a:g.b,a=g.home===t?g.b:g.a;return f>a?'V':f<a?'D':'E';});
}
const JR_FEM_T=new Set(['AD','UD','ADC','ACD','AA','AR','ARC','AJ','UDR','ADR','AE','ARCD','ADCR','AREC']);
const JR_FEM_W=new Set(['Juventude','Académica','Associação','União','Sociedade','Casa','Escola','Academia','Física','Sanjoanense','Oliveirense','Fundação','Juve']);
function jrFem(id){const w=String(club(id)??'').split(/\s+/);return JR_FEM_T.has(w[0])||JR_FEM_W.has(w[0])||(w[0]==='UD'||w[0]==='AD');}
const jrO=(id,cap)=>(jrFem(id)?(cap?'A':'a'):(cap?'O':'o'))+' '+club(id);
const jrAo=id=>(jrFem(id)?'à ':'ao ')+club(id);
const jrDo=id=>(jrFem(id)?'da ':'do ')+club(id);
function jrRun(form,ok){let n=0;for(let i=form.length-1;i>=0&&ok(form[i]);i--)n++;return n;}
const jrTxt=J=>J.txt?.length?'<div class="jr-txt">'+J.txt.map(t=>'<p>'+esc(t)+'</p>').join('')+'</div>':'';
const jrC=id=>'<button class="plink" data-act="club" data-id="'+id+'">'+esc(club(id))+'</button>';
function jrHour(g){try{return kickoff(g)??'';}catch{return '';}}
// ---------- antevisão ----------
function jrPreviewDay(day){
  try{
    const s=jrS();
    for(const f of managedFixtures()){
      const left=Math.round((fixtureDay(f)-day)/DAY);if(left<0||left>2)continue;
      const key=state.year+'|'+(state.openingDay!=null?'o'+state.openingDay:'r'+state.round)+'|'+f.label;
      if(s.pv.includes(key))continue;
      s.pv.push(key);if(s.pv.length>60)s.pv.splice(0,s.pv.length-60);
      jrPreview(f);
    }
  }catch(e){console.error(e);}
}
function jrPreview(f){
  const label=f.label,games=jrRoundGames(label);if(!games.length)return;
  const li=jrLeagueIdx(label),rows=li>=0?table(li):[],started=rows.some(r=>r.j>0);
  const rk=new Map(rows.map((r,i)=>[r.id,i+1])),pts=new Map(rows.map(r=>[r.id,r.p]));
  const holder=jrHolder(label),cup=li<0,stage=cup?jrStage(games):null;
  const score=g=>{let s=(clubStarValue(g.home)+clubStarValue(g.away))*2;
    if(started)s+=Math.max(0,12-((rk.get(g.home)??9)+(rk.get(g.away)??9)))*1.3;
    try{if(frRival(g.home,g.away))s+=4;}catch{}
    if(holder!=null&&(g.home===holder||g.away===holder))s+=1.5;
    if(g.stage==='Final')s+=30;
    if(g.home===state.team||g.away===state.team)s+=.8;
    return s;};
  let mi=0;games.forEach((g,i)=>{if(score(g)>score(games[mi]))mi=i;});
  const M=games[mi],P=id=>started&&rk.has(id)?rk.get(id)+'.º':'';
  const jor=li>=0?jrJornada(li,f.round):null;
  const title=cup?'Antevisão da '+label+' · '+stage:'Antevisão da '+jor+'.ª jornada do '+label;
  const lead=title+' — '+club(M.home)+' × '+club(M.away)+' é o cabeça de cartaz.';
  const txt=[];
  let rival=false;try{rival=frRival(M.home,M.away);}catch{}
  if(cup){
    const fl=jrFirstLeg(M);
    txt.push(jrO(M.home,1)+' defronta '+jrO(M.away)+(fl?', depois de '+fl.a+'–'+fl.b+' na 1.ª mão em casa '+jrDo(fl.home):'')+(rival?', num jogo entre rivais':'')+'.');
  }else if(started){
    txt.push(jrO(M.home,1)+' ('+P(M.home)+', '+pts.get(M.home)+' pontos) recebe '+jrO(M.away)+' ('+P(M.away)+', '+pts.get(M.away)+' pontos)'+(M.neutral?' em campo neutro':'')+(rival?', num jogo entre rivais':'')+'.');
    const top=new Set([rows[0]?.id,rows[1]?.id]);
    if(top.has(M.home)&&top.has(M.away))txt.push('Está em jogo a liderança do campeonato.');
    else if(rows[0])txt.push(jrO(rows[0].id,1)+' chega à jornada na frente, com '+rows[0].p+' pontos.');
  }else txt.push('O campeonato arranca com '+jrO(M.home)+' a receber '+jrO(M.away)+(rival?', num jogo entre rivais logo na primeira jornada':'')+'.');
  if(holder!=null&&games.some(g=>g.home===holder||g.away===holder))
    txt.push(jrO(holder,1)+(cup?' venceu a última edição e quer repetir.':' defende o título de campeão.'));
  if(!cup&&started){
    let n=0;
    for(const g of games)for(const t of [g.home,g.away]){
      if(n>=2)break;const fm=jrForm(label,t),w=jrRun(fm,x=>x==='V'),nw=jrRun(fm,x=>x!=='V');
      if(w>=3){txt.push(jrO(t,1)+' soma '+w+' vitórias seguidas.');n++;}
      else if(nw>=4&&fm.length>=4){txt.push(jrO(t,1)+' não vence há '+nw+' jogos.');n++;}
    }
  }
  const mine=games.find(g=>g.home===state.team||g.away===state.team);
  if(mine&&mine!==M){
    const home=mine.home===state.team,opp=home?mine.away:mine.home;
    txt.push(jrO(state.team,1)+(P(state.team)?' ('+P(state.team)+')':'')+(mine.neutral?' joga em campo neutro com ':home?' recebe ':' visita ')+jrO(opp)+(P(opp)?' ('+P(opp)+')':'')+', '+shortDate(fixtureDay(mine))+(jrHour(mine)?' às '+jrHour(mine):'')+'.');
  }
  const list=games.map(g=>{const fl=jrFirstLeg(g);return {h:g.home,a:g.away,d:fixtureDay(g),k:jrHour(g),ph:P(g.home),pa:P(g.away),fl:fl?fl.b+'–'+fl.a:''};});
  let venue='';try{const v=gameVenue(M);venue=v?.name??(v?.city?'Pavilhão de '+v.city:'');}catch{}
  pushNews({kind:'jrprev',mine:false,text:lead,
    jr:{t:'pv',txt,label,li,cup,stage,games:list,main:mi,holder:games.some(g=>g.home===holder||g.away===holder)?holder:null,venue,d:fixtureDay(M),k:jrHour(M)}});
}
function jrNavBtns(label){
  let d=null;try{ixCompIndex();d=ixCompMap.get(label);}catch{}
  if(!d)return '';
  const a=d.league!=null?'data-nav-league="'+d.league+'"':d.euro!=null?'data-nav-euro="'+d.euro+'"':'data-nav-cup="'+esc(d.cup)+'" data-country="'+d.country+'"';
  return '<div class="jr-btns"><button '+a+'>Jogos ›</button><button '+a+'>Classificação ›</button></div>';
}
function jrPvHtml(J){
  const days=[];for(const [i,g] of J.games.entries()){let d=days.find(x=>x.d===g.d);if(!d)days.push(d={d:g.d,g:[]});d.g.push([i,g]);}
  const rows=days.sort((a,b)=>a.d-b.d).map(d=>'<h5>'+esc(longToday(d.d))+'</h5>'+d.g.map(([i,g])=>
    '<div class="jr-row'+(i===J.main?' main':'')+([g.h,g.a].includes(state.team)?' mine':'')+'"><span class="p">'+esc(g.ph||'')+'</span><span class="h">'+jrC(g.h)+'</span><em>'+(g.fl?'<small>1.ª mão '+esc(g.fl)+'</small>':'–')+'</em><span class="a">'+jrC(g.a)+'</span><span class="p">'+esc(g.pa||'')+'</span><span class="k">'+esc(g.k||'')+'</span></div>').join('')).join('');
  const M=J.games[J.main];
  const box='<aside class="jr-box">'+(J.holder!=null?'<div class="jr-hold">'+crestBadge(J.holder,30)+'<div><b>'+jrC(J.holder)+'</b><small>'+(J.cup?'Venceu a última edição':'Campeão em título')+'</small></div></div>':'')+
    '<div class="jr-vs">'+crestBadge(M.h,52)+'<em>×</em>'+crestBadge(M.a,52)+'</div><div class="jr-vsn">'+jrC(M.h)+'<span>–</span>'+jrC(M.a)+'</div>'+
    '<h6>Jogo principal</h6><dl><dt>Data</dt><dd>'+esc(longToday(J.d))+'</dd>'+(J.k?'<dt>Hora</dt><dd>'+esc(J.k)+'</dd>':'')+(J.venue?'<dt>Local</dt><dd>'+esc(J.venue)+'</dd>':'')+'</dl></aside>';
  return '<div class="jr">'+jrTxt(J)+'<div class="jr-grid"><div class="jr-list">'+(J.cup?'<h4>'+esc(J.stage||'')+'</h4>':'')+rows+'</div>'+box+'</div>'+jrNavBtns(J.label)+'</div>';
}
// ---------- resumo ----------
function jrBefore(){
  const fx=managedFixtures();if(!fx.length)return null;
  return [...new Set(fx.map(f=>f.label))].map(label=>{
    const li=jrLeagueIdx(label),games=jrRoundGames(label);
    return {label,li,games,round:fx.find(f=>f.label===label).round,rows:li>=0?table(li).map(r=>({id:r.id,p:r.p,j:r.j})):null};
  });
}
function jrEdition(label){
  const ci=cups.indexOf(label);if(ci>=0)return state.cups?.[ci];
  return [...(state.clubCups??[]),...domesticCupEditions()].find(c=>c?.label===label)??null;
}
function jrAfter(pre,col,tor){
  const s=jrS(),used=new Set();
  for(const P0 of pre){
    const seen=new Set(),games=col.filter(g=>g.label===P0.label&&isPlayed(g)&&!seen.has(g.home+'|'+g.away)&&seen.add(g.home+'|'+g.away));
    if(!games.length)continue;
    const g0=games.find(g=>g.home===state.team||g.away===state.team);
    const li=P0.li,cup=li<0,lines=[];
    const res=games.map(g=>({h:g.home,a:g.away,sa:g.a,sb:g.b,x:g.penalties?'g.p.':g.extraTime?'a.p.':'',ag:g.aggregate?g.aggregate.join('–'):'',w:g.winner??null}));
    let scorers=null;
    if(g0?.events){scorers={};for(const e of g0.events)if(e.type==='goal'&&e.name){(scorers[e.team]??=[]).push(e.name+' '+Math.max(1,Math.round(e.minute??0))+'′'+(e.pen?' (pen.)':e.direct?' (ld)':''));}}
    const head=cup?P0.label+' · '+jrStage(P0.games.length?P0.games:games):(jrJornada(li,P0.round)+'.ª jornada do '+P0.label);
    const lead='Resumo '+(cup?'da ':'da ')+head+(g0?' — '+club(g0.home)+' '+g0.a+'–'+g0.b+' '+club(g0.away)+(g0.penalties?' (g.p.)':g0.extraTime?' (a.p.)':'')+'.':'.');
    let table6=null;
    if(!cup){
      const rows=table(li),rk=new Map(rows.map((r,i)=>[r.id,i+1])),bk=new Map((P0.rows??[]).map((r,i)=>[r.id,i+1]));
      const startedBefore=(P0.rows??[]).some(r=>r.j>0);
      const L=rows[0]?.id,LB=P0.rows?.[0]?.id;
      if(L!=null){
        if(!startedBefore)lines.push(jrO(L,1)+' fica na frente depois da primeira jornada.');
        else if(L!==LB)lines.push(jrO(L,1)+' passa para a liderança, com '+rows[0].p+' pontos.');
        else lines.push(jrO(L,1)+' continua na frente, com '+rows[0].p+' pontos'+(rows[1]?(rows[0].p===rows[1].p?', com os mesmos pontos '+jrDo(rows[1].id):' ('+(rows[0].p-rows[1].p)+' de vantagem)'):'')+'.');
      }
      if(rk.has(state.team)&&state.team!==L){
        const a=rk.get(state.team),b=bk.get(state.team);
        lines.push(jrO(state.team,1)+(startedBefore&&b&&a<b?' sobe ao '+a+'.º lugar.':startedBefore&&b&&a>b?' desce ao '+a+'.º lugar.':' está em '+a+'.º lugar.'));
      }
      let ended=0,runs=0,winless=0;
      for(const g of games)for(const t of [g.home,g.away]){
        const fm=jrForm(P0.label,t),last=fm.at(-1),before=jrRun(fm.slice(0,-1),x=>x!=='D'),w=jrRun(fm,x=>x==='V'),nw=jrRun(fm,x=>x!=='V');
        if(last==='D'&&before>=5&&ended<2){lines.push('Acabou a série de '+before+' jogos sem perder '+jrDo(t)+'.');ended++;}
        else if(w>=4&&runs<2){lines.push(jrO(t,1)+' vai em '+w+' vitórias seguidas.');runs++;}
        else if(nw>=5&&winless<1){lines.push(jrO(t,1)+' continua sem vencer: '+nw+' jogos.');winless++;}
      }
      if(startedBefore){
        const up=games.filter(g=>g.winner!=null).map(g=>{const w=g.winner,l=w===g.home?g.away:g.home;return {w,l,d:(bk.get(w)??0)-(bk.get(l)??0)};}).sort((a,b)=>b.d-a.d)[0];
        if(up&&up.d>=5)lines.push('Surpresa da jornada: '+jrO(up.w)+' ('+bk.get(up.w)+'.º) ganhou '+jrAo(up.l)+' ('+bk.get(up.l)+'.º).');
      }
      if(li===0&&startedBefore){const n=rows.length;for(const g of games)for(const t of [g.home,g.away])if(rk.get(t)>n-3&&(bk.get(t)??0)<=n-3)lines.push(jrO(t,1)+' cai para os lugares de descida.');}
      const gl=games.reduce((x,g)=>x+g.a+g.b,0);lines.push('Marcaram-se '+gl+' golos ('+(gl/games.length).toFixed(1).replace('.',',')+' por jogo).');
      const top=rows.slice(0,5).map((r,i)=>({id:r.id,pos:i+1,j:r.j,dg:r.f-r.a,p:r.p}));
      const me=rows.findIndex(r=>r.id===state.team);
      if(me>=5)top.push({id:state.team,pos:me+1,j:rows[me].j,dg:rows[me].f-rows[me].a,p:rows[me].p,gap:1});
      table6={rows:top,n:rows.length,down:li===0?3:0};
    }else{
      const ed=jrEdition(P0.label),champ=ed?.champion;
      const winners=games.filter(g=>g.knockout!==false&&g.winner!=null).map(g=>g.winner);
      if(champ!=null&&games.some(g=>g.winner===champ&&(g.stage==='Final'||games.length===1)))lines.push(jrO(champ,1)+' conquista a '+P0.label+'!');
      else if(winners.length)lines.push('Seguem em prova: '+winners.map(club).join(', ')+'.');
      try{
        const grp=(ed?.groups??[]).find(gr=>gr.includes(state.team));
        if(grp&&games.some(g=>grp.includes(g.home)&&grp.includes(g.away))){
          const rows=competitionTable(grp,ed.games);
          table6={rows:rows.map((r,i)=>({id:r.id,pos:i+1,j:r.j,dg:r.f-r.a,p:r.p})),n:rows.length,down:0,title:'Classificação do grupo'};
        }
      }catch(e){console.error(e);}
    }
    // recordes do teu clube
    if(g0){
      const R=s.rec;if(R.team!==state.team){s.rec={team:state.team,att:0,attN:0,cur:0,best:0,n:0};}
      const r=s.rec;
      if(g0.home===state.team&&!g0.neutral){const at=g0.finance?.attendance??0;if(at){r.attN++;if(at>r.att){if(r.attN>3)lines.push('Recorde de público no teu pavilhão: '+at.toLocaleString('pt-PT')+' espectadores.');r.att=at;}}}
      const mine=g0.home===state.team?g0.a:g0.b,theirs=g0.home===state.team?g0.b:g0.a,lost=g0.winner!=null?g0.winner!==state.team:mine<theirs;
      r.n++;r.cur=lost?0:r.cur+1;
      if(r.cur>r.best){if(r.cur>=5&&r.n>r.cur)lines.push('Recorde: '+r.cur+' jogos oficiais seguidos sem perder, a melhor série '+jrDo(state.team)+' contigo.');r.best=r.cur;}
    }
    let team=null;const T=tor?.[P0.label];if(T){team=T;used.add(P0.label);}
    pushNews({kind:'jrsum',mine:false,text:lead,
      jr:{t:'rs',txt:lines,label:P0.label,cup,res,scorers,g0:g0?{h:g0.home,a:g0.away}:null,table:table6,team}});
  }
  for(const [lab,T] of Object.entries(tor??{}))if(!used.has(lab))try{jrTorNews(lab,T);}catch(e){console.error(e);}
}
function jrTorNews(lab,T){
  const nm=x=>{const p=state.players[x.id];return (p?.name??'?')+' ('+club(p?.team)+', '+String(x.r.toFixed(1)).replace('.',',')+')';};
  const tp=state.players[T.top];
  pushNews({kind:'club',mine:true,team:state.team,pid:tp?.id,text:'Equipa da jornada — '+lab+': '+nm(T.gk)+'; '+T.sk.map(nm).join(', ')+'. Melhor da jornada: '+(tp?.name??'?')+'.'});
}
function jrRsHtml(J){
  const res='<div class="jr-res">'+J.res.map(r=>'<div class="jr-row'+([r.h,r.a].includes(state.team)?' mine':'')+'"><span class="h'+(r.w===r.h?' w':'')+'">'+jrC(r.h)+'</span><b>'+r.sa+'–'+r.sb+'</b><span class="a'+(r.w===r.a?' w':'')+'">'+jrC(r.a)+'</span><span class="k">'+esc([r.x,r.ag?'agr. '+r.ag:''].filter(Boolean).join(' · '))+'</span></div>').join('')+'</div>';
  let sc='';
  if(J.scorers&&J.g0){const side=id=>'<div><h6>'+esc(club(id))+'</h6><p>'+((J.scorers[id]??[]).map(esc).join(', ')||'—')+'</p></div>';sc='<div class="jr-sc"><h5>Marcadores do teu jogo</h5><div>'+side(J.g0.h)+side(J.g0.a)+'</div></div>';}
  let tb='';
  if(J.table){tb='<div class="jr-tb"><h5>'+esc(J.table.title??'Classificação')+'</h5><table><thead><tr><th>#</th><th>Equipa</th><th>J</th><th>DG</th><th>Pts</th></tr></thead><tbody>'+
    J.table.rows.map(r=>(r.gap?'<tr class="gap"><td colspan="5">⋯</td></tr>':'')+'<tr class="'+(r.id===state.team?'mine':'')+(J.table.down&&r.pos>J.table.n-J.table.down?' down':'')+(r.pos===1?' top':'')+'"><td>'+r.pos+'</td><td>'+crestBadge(r.id,16)+' '+jrC(r.id)+'</td><td>'+r.j+'</td><td>'+(r.dg>0?'+':'')+r.dg+'</td><td><b>'+r.p+'</b></td></tr>').join('')+'</tbody></table></div>';}
  let tm='';
  if(J.team){const T=J.team,row=x=>{const p=state.players[x.id];return p?'<li><span>'+esc(x===T.gk?'GR':'')+'</span>'+playerLink(p)+' <small>'+esc(club(p.team))+'</small><b>'+String(x.r.toFixed(1)).replace('.',',')+'</b></li>':'';};
    const tp=state.players[T.top];
    tm='<div class="jr-tm"><h5>Equipa da jornada</h5><ul>'+[T.gk,...T.sk].map(row).join('')+'</ul>'+(tp?'<p>Melhor da jornada: '+playerLink(tp)+'</p>':'')+'</div>';}
  return '<div class="jr">'+jrTxt(J)+'<div class="jr-grid rs"><div>'+res+sc+'</div><aside>'+tb+tm+'</aside></div>'+jrNavBtns(J.label)+'</div>';
}
ibCard=(prev=>function(n){
  if(n?.jr){try{return n.jr.t==='pv'?jrPvHtml(n.jr):jrRsHtml(n.jr);}catch(e){console.error(e);return '';}}
  return prev(n);
})(ibCard);
play=(prev=>function(...a){const g=prev(...a);if(JR.col&&g)JR.col.push(g);return g;})(play);
plTeamOfRound=(prev=>function(lab,round,list){
  const best=[...list].sort((a,b)=>b.r-a.r),gk=best.find(x=>x.role==='GR'),sk=best.filter(x=>x.role!=='GR').slice(0,4);
  const T=gk&&sk.length>=4?{gk:{id:gk.id,r:gk.r},sk:sk.map(x=>({id:x.id,r:x.r})),top:best[0].id}:null;
  if(!JR.tor){
    // o resumo desta jornada pode já ter saído (o teu jogo acabou depois): junta a equipa da jornada a esse resumo
    const n=T&&(state.dailyNews??[]).find(n=>n.kind==='jrsum'&&n.jr?.label===lab&&!n.jr.team&&!n.jr.cup&&state.today-n.day<=3*DAY);
    if(n){n.jr.team=T;return;}
    return prev(lab,round,list);
  }
  if(T)JR.tor[lab]=T;
})(plTeamOfRound);
function jrWrapFinish(prev){
  return function(...a){
    if(JR.col)return prev.apply(this,a);
    let pre=null;try{pre=jrBefore();}catch(e){console.error(e);}
    JR.col=[];JR.tor={};
    try{return prev.apply(this,a);}
    finally{
      const col=JR.col,tor=JR.tor;JR.col=null;JR.tor=null;
      try{if(pre){jrAfter(pre,col,tor);save();render();}else for(const [lab,T] of Object.entries(tor??{}))jrTorNews(lab,T);}catch(e){console.error(e);}
    }
  };
}
finishRound=jrWrapFinish(finishRound);
finishOpeningDay=jrWrapFinish(finishOpeningDay);
// ---------- ficha do jogo ----------
function jrOdds(g){
  const d=clubStarValue(g.home)-clubStarValue(g.away)+(g.neutral?0:.35);
  const pd=Math.max(.08,.16-.03*Math.abs(d)),ph=(1-pd)/(1+Math.exp(-.8*d)),pa=1-pd-ph;
  const o=p=>Math.min(15,Math.max(1.04,Math.round(100/(p*1.07))/100)).toFixed(2).replace('.',',');
  return [o(ph),o(pd),o(pa)];
}
function jrFicha(next){
  const day=fixtureDay(next);
  const team=t=>{
    const sq=squad(t).filter(p=>!p.retired),li=[];
    for(const p of sq){
      if(injuredOn(p,day))li.push([0,p,'lesionado'+(p.injury?.until?' até '+shortDate(p.injury.until):'')]);
      else if(bannedFor(p,next.label))li.push([1,p,'castigado']);
      else if(returningOn(p,day))li.push([2,p,'em dúvida · regressa de lesão']);
    }
    li.sort((a,b)=>a[0]-b[0]||b[1].rating-a[1].rating);
    return '<div class="pmf-team"><h5>Notícias · '+esc(club(t))+'</h5>'+(li.length?'<ul>'+li.slice(0,4).map(([k,p,w])=>'<li><i class="k'+k+'">'+(k===0?'+':k===1?'■':'?')+'</i>'+playerLink(p)+' <small>'+esc(w)+'</small></li>').join('')+(li.length>4?'<li class="muted">+ '+(li.length-4)+'</li>':'')+'</ul>':'<p class="muted">Todos disponíveis.</p>')+'</div>';
  };
  const [o1,ox,o2]=jrOdds(next),opp=next.home===state.team?next.away:next.home;
  let scout='';
  try{
    const st=coachStyle(opp),co=clubCoach(opp),sys=attackSystems[st.plan?.organizedAttack]?.label;
    scout='<p class="pmf-scout"><b>Olheiro</b> O '+esc(club(opp))+(co?' de '+esc((co.first??'')+' '+(co.last??'')).trim():'')+' costuma jogar'+(sys?' em '+esc(sys):'')+' · '+esc(st.label)+'. '+esc(st.hint??'')+'</p>';
  }catch{}
  return '<div class="pm-ficha">'+team(next.home)+'<div class="pmf-mid"><h5>Odds</h5><div class="pmf-odds"><span><small>'+esc(club(next.home))+'</small><b>'+o1+'</b></span><span><small>Empate</small><b>'+ox+'</b></span><span><small>'+esc(club(next.away))+'</small><b>'+o2+'</b></span></div>'+scout+'</div>'+team(next.away)+'</div>';
}
prematchPage=(prev=>function(){
  let html=prev();
  try{
    if(!/pm-hero/.test(html))return html;
    let next=null;const f=typeof friendlyToday==='function'?friendlyToday():null;
    next=f?friendlyFixture(f):managedFixtures()[0];
    if(next)html=html.replace(/(<section class="fx-hero pm-hero"[\s\S]*?)(<\/section>)/,(m,a,b)=>a+jrFicha(next)+b);
  }catch(e){console.error(e);}
  return html;
})(prematchPage);
"""

CSS = r"""
/* ===== V5.18 · Antevisão e resumo da jornada; ficha do jogo ===== */
.jr{margin-top:10px}
.jr-txt{margin:-4px 0 10px}.jr-txt p{margin:0 0 4px;line-height:1.45}
.jr-grid{display:grid;grid-template-columns:minmax(0,1fr) 230px;gap:14px;align-items:start}
.jr-grid.rs{grid-template-columns:minmax(0,1fr) minmax(0,300px)}
.jr h4{margin:0 0 6px;font-size:.78rem;text-transform:uppercase;letter-spacing:.06em;color:#ffd56e}
.jr h5{margin:10px 0 4px;font-size:.75rem;font-weight:800;color:#fff}
.jr h6{margin:0 0 4px;font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:#9aa4b2}
.jr-row{display:grid;grid-template-columns:34px minmax(0,1fr) 70px minmax(0,1fr) 34px 46px;gap:6px;align-items:center;padding:5px 8px;border-radius:6px;font-size:.88rem}
.jr-row:nth-child(even){background:#ffffff08}
.jr-row .h{text-align:right;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.jr-row .a{min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.jr-row .p{color:#9aa4b2;font-size:.78rem;text-align:center}
.jr-row .k{color:#9aa4b2;font-size:.78rem;text-align:right}
.jr-row em{font-style:normal;text-align:center;color:#9aa4b2}
.jr-row em small{font-size:.68rem}
.jr-row.main{background:#ffd56e2e;box-shadow:inset 3px 0 0 #ffd56e}
.jr-row.mine .plink{color:#ffd56e}
.jr-res .jr-row{grid-template-columns:minmax(0,1fr) 54px minmax(0,1fr) 110px}
.jr-res .jr-row b{text-align:center;font-weight:900;color:#fff;background:#0006;border-radius:4px;padding:1px 0}
.jr-res .jr-row .w .plink{font-weight:800}
.jr-box,.jr-tb,.jr-tm,.jr-sc{background:#ffffff0a;border:1px solid #ffffff14;border-radius:8px;padding:10px 12px}
.jr-tm,.jr-sc{margin-top:10px}
.jr-hold{display:flex;gap:8px;align-items:center;padding-bottom:8px;margin-bottom:8px;border-bottom:1px solid #ffffff14}
.jr-hold small{display:block;color:#9aa4b2;font-size:.72rem}
.jr-vs{display:flex;justify-content:center;align-items:center;gap:10px}.jr-vs em{font-style:normal;color:#9aa4b2}
.jr-vsn{display:flex;justify-content:center;gap:6px;font-size:.8rem;margin:4px 0 8px;text-align:center}
.jr-box h6{text-align:center;color:#ffd56e;font-size:.8rem;margin:4px 0}
.jr-box dl{margin:0;text-align:center;font-size:.8rem}.jr-box dt{color:#9aa4b2;font-size:.68rem;text-transform:uppercase;margin-top:5px}.jr-box dd{margin:0}
.jr-tb table{width:100%;border-collapse:collapse;font-size:.82rem}
.jr-tb th{font-size:.68rem;color:#9aa4b2;text-align:left;padding:2px 4px}
.jr-tb td{padding:3px 4px;border-top:1px solid #ffffff0d;white-space:nowrap}
.jr-tb td:nth-child(2){max-width:150px;overflow:hidden;text-overflow:ellipsis}
.jr-tb tr.top td{background:#3fae6a22}.jr-tb tr.down td{background:#c8102e22}.jr-tb tr.mine td{background:#ffd56e26}
.jr-tb tr.gap td{text-align:center;color:#9aa4b2;border:0;padding:0}
.jr-tm ul{list-style:none;margin:0;padding:0;font-size:.82rem}
.jr-tm li{display:grid;grid-template-columns:24px auto 1fr auto;gap:6px;align-items:baseline;padding:2px 0}
.jr-tm li span{color:#ffd56e;font-size:.7rem}.jr-tm li small{color:#9aa4b2;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.jr-tm li b{color:#ffd56e}
.jr-tm p{margin:6px 0 0;font-size:.8rem}
.jr-sc>div{display:grid;grid-template-columns:1fr 1fr;gap:10px}.jr-sc p{margin:0;font-size:.82rem}
.jr-btns{display:flex;justify-content:flex-end;gap:8px;margin-top:12px}
.jr-btns button{border:1px solid #ffd56e;color:#ffd56e;background:transparent;border-radius:6px;padding:4px 10px;font-weight:700}
.pm-ficha{display:grid;grid-template-columns:1fr minmax(0,1.15fr) 1fr;gap:12px;margin-top:10px;padding-top:10px;border-top:1px solid #ffffff1a;text-align:left}
.pm-ficha h5{margin:0 0 4px;font-size:.7rem;text-transform:uppercase;letter-spacing:.06em;color:#ffd56e}
.pmf-team ul{list-style:none;margin:0;padding:0;font-size:.8rem}
.pmf-team li{display:flex;gap:6px;align-items:baseline;padding:1px 0}
.pmf-team li small{color:#c9d1dc}
.pmf-team i{font-style:normal;font-weight:900;width:12px;text-align:center}
.pmf-team i.k0{color:#ff6b6b}.pmf-team i.k1{color:#ff9f43}.pmf-team i.k2{color:#ffd56e}
.pmf-team p{margin:0;font-size:.8rem}
.pmf-mid{text-align:center}
.pmf-odds{display:flex;justify-content:center;gap:8px}
.pmf-odds span{display:flex;flex-direction:column;min-width:76px;background:#0005;border-radius:6px;padding:3px 6px}
.pmf-odds small{font-size:.64rem;color:#9aa4b2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:110px}
.pmf-odds b{font-size:1rem;color:#fff}
.pmf-scout{margin:6px 0 0;font-size:.76rem;color:#c9d1dc;line-height:1.35}
.pmf-scout b{color:#ffd56e;margin-right:4px}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
