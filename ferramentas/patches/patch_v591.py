"""V5.91 · Seleções, 1.º passo: cada bandeira abre a página da seleção (prévia aprovada `versoes/previa_selecoes.html`,
«Sim faz como disseste» = 1A e 2A; ideias do CM4: página do país, convocatórias, internacionalizações, expectativas
da federação).

- Todas as bandeiras do jogo (e o nome do país escrito logo a seguir) abrem a página da seleção desse país, exceto no
  jogo ao vivo / resumo, nos ecrãs da carreira nova e quando a bandeira está dentro de um botão ou linha que já faz
  outra coisa (`nt91Mark` depois de cada `renderView`; `flagIcon` passa a ter `data-nat`).
- Menu Seleções: grelha com as bandeiras de todas as seleções (`nt91Grid`) por cima do Mundial/Europeu de sempre.
- Página da seleção (`nt91Page`, `NT91` {c, sub}): Visão geral · Convocados · Jogos e resultados · Competições ·
  Recordes · Histórico. Selecionador real onde se encontrou (`NT91_COACH`, 2A), senão nome inventado do país
  (`academyName`), guardado em `state.nt91c`. Convocatória = a do último torneio, senão a lista do selecionador
  (`nt91Pick`: 2 GR + 8 pelos melhores do país, «Em observação» os 6 seguintes). Expectativa da federação pela força
  entre os participantes (`nt91Expect`).
- Internacionalizações e golos (1A: começam a zero): cada jogo das seleções (`advanceNational` embrulhado, só torneios
  com convocatória) dá jogo aos 8 de campo e ao GR titular (o 2.º GR joga o 3.º jogo do grupo) e os golos a jogadores de
  campo (`nt91Credit`, avançados pesam mais); `p.nt91` {c, g, d:[ano, adversário]}, marcadores em `g.sc91`.
  Notícias: convocatória com jogadores teus e estreias deles. Perfil: «Seleção: N jogos, N golos».
As competições reais ficam para o passo seguinte (prévia própria).
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

once("""return '<svg class="flag" viewBox="0 0 18 12" aria-hidden="true">'+def+'</svg>';""",
     """return '<svg class="flag" data-nat="'+esc(country)+'" viewBox="0 0 18 12" aria-hidden="true">'+def+'</svg>';""", "bandeira")

once("""+(p.birth&&!p.simulatedAge?' ('+p.birth.split('-').reverse().join('/')+')':'')+'</p></div></div>'+""",
     """+(p.birth&&!p.simulatedAge?' ('+p.birth.split('-').reverse().join('/')+')':'')+nt91Prof(p)+'</p></div></div>'+""", "perfil")

JS = r"""
// ===== V5.91 · Seleções: cada bandeira abre a página da seleção =====
const NT91_COACH={'Portugal':'Reinaldo Ventura','Itália':'Alessandro Bertolucci','Argentina':'José Luis Páez','França':'Nuno Lopes','Angola':'João Pinto «Mustang»','Alemanha':'Sven Steup'};
const NT91_CONT={'Portugal':'Europa','Espanha':'Europa','Itália':'Europa','França':'Europa','Suíça':'Europa','Alemanha':'Europa','Inglaterra':'Europa','Áustria':'Europa','Andorra':'Europa','Países Baixos':'Europa','Bélgica':'Europa','Ucrânia':'Europa',
  'Argentina':'América','Chile':'América','Brasil':'América','Colômbia':'América','México':'América','Estados Unidos':'América','Uruguai':'América','Venezuela':'América',
  'Angola':'África','Moçambique':'África','Japão':'Ásia','Austrália':'Oceânia','Nova Zelândia':'Oceânia'};
const NT91_NAMEFROM={'Áustria':'Alemanha','Andorra':'Espanha','Bélgica':'França','Países Baixos':'Alemanha','Uruguai':'Argentina','Venezuela':'Colômbia','Moçambique':'Angola','Austrália':'Inglaterra','Nova Zelândia':'Inglaterra','Ucrânia':'Alemanha'};
const NT91_SUBS=[['geral','Visão geral'],['conv','Convocados'],['jogos','Jogos e resultados'],['comp','Competições'],['rec','Recordes'],['hist','Histórico']];
const NT91_SKIP='button,a,select,option,label,[data-act],[data-player],[data-id],[data-gs],.cc-row,[tabindex],.match-screen,.tk-overlay,.ix-overlay,#gsOv';
const NT91={c:null,sub:'geral'};
const NT91_DA=new Set(['Argentina','França','Itália','Suíça','Alemanha','Inglaterra','Colômbia','Áustria','Bélgica','Ucrânia','Austrália','Nova Zelândia','Venezuela']);
const NT91_DO=new Set(['Chile','Brasil','México','Japão','Uruguai']);
function nt91De(c){return (NT91_DA.has(c)?'da ':NT91_DO.has(c)?'do ':c==='Estados Unidos'||c==='Países Baixos'?'dos ':'de ')+c;}
function nt91All(){return Object.keys(FLAG_DEF);}
function nt91Pool(c){
  const seen=new Set(),day=healthDay();
  const real=state.players.filter(p=>isTransferable(p)&&p.nationality===c).sort((a,b)=>b.rating-a.rating||a.id-b.id).filter(p=>{const k=nationalityKey(p.name);if(seen.has(k))return false;seen.add(k);return true;});
  const ref=(nationalTeams[c]??[]).filter(([n])=>!seen.has(nationalityKey(n))&&!state.players.some(p=>p.retired&&nationalityKey(p.name)===nationalityKey(n)))
    .map(([name,role])=>({id:null,name,role,rating:(nationalRatings[c]??60)-10}));
  return {real,ref,day};
}
function nt91Pick(c){
  const {real,ref,day}=nt91Pool(c);
  const fit=real.filter(p=>!injuredOn(p,day));
  const all=[...fit,...ref];
  let gk=all.filter(p=>p.role==='GR'),fp=all.filter(p=>p.role!=='GR');
  // seleções que jogam as provas mas não têm jogadores que cheguem (Andorra): completa-se com nomes do país, sempre os mesmos
  if((gk.length<2||fp.length<8)&&nationalFormats.some(f=>f.flat().includes(c))){
    const F=(state.nt91f??={})[c]??=(()=>{const from=NT91_NAMEFROM[c]??c,team=clubs.find(x=>countries[x.country]===from)?.id??0,used=new Set(state.players.map(p=>p.name)),l=[];
      for(let i=0;i<10;i++){const n=academyName(team,used);used.add(n);l.push([n,i<3?'GR':i%2?'Avancado':'DefesaMedio']);}return l;})();
    const rt=(nationalRatings[c]??60)-12;
    gk=[...gk,...F.filter(x=>x[1]==='GR').map(([name,role])=>({id:null,name,role,rating:rt}))];
    fp=[...fp,...F.filter(x=>x[1]!=='GR').map(([name,role])=>({id:null,name,role,rating:rt}))];
  }
  const sel=[...gk.slice(0,2),...fp.slice(0,8)];
  const obs=[...gk.slice(2,4),...fp.slice(8,12)].sort((a,b)=>b.rating-a.rating).slice(0,6);
  return {sel,obs,ok:gk.length>=2&&fp.length>=8,n:real.length};
}
function nt91Str(c){const s=nt91Pick(c).sel;return s.length?s.reduce((a,p)=>a+p.rating,0)/s.length:0;}
function nt91Coach(c){
  const m=state.nt91c??={};
  if(m[c])return m[c];
  if(NT91_COACH[c])return m[c]=NT91_COACH[c];
  const from=NT91_NAMEFROM[c]??c,team=clubs.find(x=>countries[x.country]===from)?.id??clubs.find(x=>countries[x.country]==='Portugal')?.id;
  try{return m[c]=academyName(team,new Set(state.players.map(p=>p.name)));}catch{return m[c]='—';}
}
// torneios já criados (novos com convocatória e antigos sem ela)
function nt91Tours(){
  const out=[];
  for(const [y,t] of Object.entries(state.nationalBreaks??{}))if(t)out.push({y:Number(y),idx:activeNationalIndex(Number(y)),t,date:r=>nationalRoundDate(Number(y),r)});
  for(const [y,ed] of Object.entries(state.internationalCalendar??{}))(ed??[]).forEach((t,idx)=>{if(t&&t.games?.length)out.push({y:Number(y),idx,t,date:r=>{try{return roundDate(internationalDates[r],Number(y));}catch{return '';}}});});
  return out.sort((a,b)=>a.y-b.y||a.idx-b.idx);
}
function nt91In(idx,c){return nationalFormats[idx].flat().includes(c);}
function nt91Stage(T,c){
  const t=T.t;if(!nt91In(T.idx,c))return null;
  if(t.champion===c)return 'Campeão';
  const r=Math.max(-1,...t.games.filter(g=>g.home===c||g.away===c).map(g=>g.round));
  if(t.round<nationalRounds&&t.games.some(g=>g.round===t.round-1&&(g.home===c||g.away===c)&&(g.round<3||g.winner===c)))return 'Em curso';
  if(r>=5)return 'Finalista';if(r===4)return 'Meias-finais';if(r===3)return 'Quartos de final';if(r>=0)return 'Fase de grupos';
  return t.round?'—':'Por jogar';
}
function nt91Games(c){
  const out=[];
  for(const T of nt91Tours())for(const g of T.t.games)if(g.home===c||g.away===c){
    const me=g.home===c?g.a:g.b,op=g.home===c?g.b:g.a,r=g.winner===c?'v':g.winner&&g.winner!==c?'d':me>op?'v':me<op?'d':'e';
    out.push({T,g,date:T.date(g.round),r,me,op,opp:g.home===c?g.away:g.home});
  }
  return out;
}
function nt91Next(c){
  const cur=state.nationalBreaks?.[state.year];
  let y=state.year>=state.nationalWindowsFrom&&!(cur&&cur.round>=nationalRounds)?state.year:Math.max(state.year+1,state.nationalWindowsFrom);
  for(let k=0;k<2;k++,y++){const idx=activeNationalIndex(y);if(nt91In(idx,c))return {y,idx,t:state.nationalBreaks?.[y]??null};}
  return null;
}
function nt91Expect(N,c){
  const teams=nationalFormats[N.idx].flat(),ranked=teams.map(x=>[x,nt91Str(x)]).sort((a,b)=>b[1]-a[1]),pos=ranked.findIndex(x=>x[0]===c)+1;
  const lab=internationalLabels[N.idx];
  return pos===1?'ganhar o '+lab:pos===2?'chegar à final do '+lab:pos<=4?'chegar às meias-finais':'fazer um bom torneio e defender a honra do país';
}
function nt91Credit(s,t,games,idx){
  for(const g of games){
    g.sc91=[];
    for(const [c,goals,opp] of [[g.home,g.a,g.away],[g.away,g.b,g.home]]){
      const ro=t.rosters?.[c];if(!ro)continue;
      const gks=ro.filter(p=>p.role==='GR'),fp=ro.filter(p=>p.role!=='GR');
      const gk=gks[g.round===2&&gks[1]?1:0];
      for(const x of [gk,...fp]){
        const p=x&&Number.isInteger(x.id)?s.players[x.id]:null;if(!p)continue;
        const r=p.nt91??={c:0,g:0};r.c++;
        // estreia: só conta como estreia verdadeira até aos 23 anos (os números começam a zero na carreira)
        if(r.c===1){r.d=[s.year,opp,p.age??30];
          if((p.age??30)<=23&&clubs[p.team]&&owningClub(p.team)===owningClub(s.team))pushNews({kind:'nt91',mine:true,team:s.team,pid:p.id,text:p.name+' estreou-se pela seleção '+nt91De(c)+', frente a '+opp+' ('+internationalLabels[idx]+'), com '+p.age+' anos.'});}
      }
      const w=fp.map(x=>Math.max(1,x.rating-30)*(x.role==='Avancado'?1.7:1));
      for(let k=0;k<goals;k++){
        let r=Math.random()*w.reduce((a,b)=>a+b,0),i=0;while(i<w.length-1&&(r-=w[i])>=0)i++;
        const x=fp[i];if(!x)continue;
        g.sc91.push([c,x.id,x.name]);
        const p=Number.isInteger(x.id)?s.players[x.id]:null;if(p)(p.nt91??={c:0,g:0}).g++;
      }
    }
  }
}
advanceNational=(prev=>function(s,t,index){
  const n0=t.games.length;
  const r=prev(s,t,index);
  try{if(t.rosters&&s.players)nt91Credit(s,t,t.games.slice(n0),index);}catch(e){console.error(e);}
  return r;
})(advanceNational);
playNationalDate=(prev=>function(){
  const had=!!state.nationalBreaks?.[state.year];
  const r=prev();
  try{
    const t=state.nationalBreaks?.[state.year];
    if(!had&&t?.rosters){
      const lab=internationalLabels[activeNationalIndex(state.year)];
      for(const [c,ro] of Object.entries(t.rosters)){
        const mine=ro.filter(x=>Number.isInteger(x.id)&&clubs[state.players[x.id]?.team]&&owningClub(state.players[x.id].team)===owningClub(state.team));
        if(mine.length)pushNews({kind:'nt91',mine:true,team:state.team,text:'Convocatória '+nt91De(c)+' para o '+lab+': '+mine.map(x=>x.name).join(', ')+(mine.length>1?' são chamados':' é chamado')+' pelo selecionador '+nt91Coach(c)+'.'});
      }
    }
  }catch(e){console.error(e);}
  return r;
})(playNationalDate);
// convocatórias com jogadores em falta: nomes do país em vez de «Guarda-redes convocado 1 · Andorra»
buildNationalRosters=(prev=>function(st,index){
  const r=prev(st,index);
  try{
    for(const [c,list] of Object.entries(r)){
      if(!list.some(x=>x.id===null&&/ convocado \d+ · /.test(x.name)))continue;
      nt91Pick(c);const F=st.nt91f?.[c]??[],used=new Set(list.map(x=>x.name));
      for(const x of list)if(x.id===null&&/ convocado \d+ · /.test(x.name)){
        const f=F.find(([n,role])=>!used.has(n)&&(role==='GR')===(x.role==='GR'));
        if(f){x.name=f[0];used.add(f[0]);}
      }
    }
  }catch(e){console.error(e);}
  return r;
})(buildNationalRosters);
function nt91Prof(p){const r=p?.nt91;return r?.c?' · Seleção: '+r.c+(r.c===1?' jogo':' jogos')+', '+r.g+(r.g===1?' golo':' golos'):'';}
// ---- ecrãs ----
function nt91Pl(x){
  const p=Number.isInteger(x?.id)?state.players[x.id]:null;
  return p?playerLink(p):'<span>'+esc(x?.name??'—')+'</span>';
}
function nt91Club(p){return p&&clubs[p.team]?crestBadge(p.team,16)+' <button class="plink" data-act="club" data-id="'+p.team+'">'+esc(club(p.team))+'</button>':'<span class="muted">Sem clube</span>';}
function nt91Rows(list,{short=false}={}){
  if(!list.length)return '<p class="fx-empty">Sem jogadores.</p>';
  return '<div class="scroll"><table class="fx-table nt91-t"><thead><tr><th>Jogador</th><th>Clube</th><th>Pos.</th>'+(short?'':'<th class="c">Idade</th><th class="c">Nível</th>')+'<th class="c">Jogos</th><th class="c">Golos</th></tr></thead><tbody>'+
    list.map(x=>{const p=Number.isInteger(x.id)?state.players[x.id]:null;const r=p?.nt91;
      return '<tr><td>'+nt91Pl(x)+'</td><td>'+(p?nt91Club(p):'<span class="muted">—</span>')+'</td><td>'+(roles[x.role]??'')+'</td>'+
        (short?'':'<td class="c">'+(p?.age??'—')+'</td><td class="c">'+(p?starText(p.rating):'—')+'</td>')+'<td class="c">'+(r?.c??0)+'</td><td class="c">'+(r?.g??0)+'</td></tr>';}).join('')+'</tbody></table></div>';
}
function nt91Squad(c){
  const tours=nt91Tours().filter(T=>T.t.rosters?.[c]);
  const T=tours.at(-1);
  if(T)return {ro:T.t.rosters[c],title:'Convocatória · '+internationalLabels[T.idx]+' '+T.y+'/'+String(T.y+1).slice(-2)};
  return {ro:nt91Pick(c).sel,title:'Lista do selecionador'};
}
function nt91GameRow(G,c,compact){
  const sc=(G.g.sc91??[]).filter(x=>x[0]===c),cnt=new Map();
  for(const x of sc)cnt.set(x[2],(cnt.get(x[2])??0)+1);
  const scorers=[...cnt].map(([n,k])=>esc(n)+(k>1?' ('+k+')':'')).join(', ');
  return '<tr><td>'+esc(G.date)+'</td>'+(compact?'':'<td>'+esc(internationalLabels[G.T.idx])+'</td>')+'<td>'+esc(internationalStages[G.g.round]??'')+'</td>'+
    '<td>'+esc(G.g.home)+' <b>'+G.g.a+'–'+G.g.b+'</b> '+esc(G.g.away)+(G.g.penalties?' <small>(pen.)</small>':'')+'</td>'+
    '<td class="c"><i class="nt91-r '+G.r+'">'+G.r.toUpperCase()+'</i></td>'+(compact?'':'<td>'+(scorers||'<span class="muted">—</span>')+'</td>')+'</tr>';
}
function nt91GamesTable(list,c,compact=false){
  if(!list.length)return '<p class="fx-empty">Ainda sem jogos.</p>';
  return '<div class="scroll"><table class="fx-table"><thead><tr><th>Data</th>'+(compact?'':'<th>Prova</th>')+'<th>Fase</th><th>Jogo</th><th class="c">Res.</th>'+(compact?'':'<th>Marcadores</th>')+'</tr></thead><tbody>'+list.map(G=>nt91GameRow(G,c,compact)).join('')+'</tbody></table></div>';
}
function nt91Titles(c){return nt91Tours().filter(T=>T.t.champion===c);}
function nt91Page(c){
  const pick=nt91Pick(c),games=nt91Games(c),titles=nt91Titles(c),tally={v:0,e:0,d:0};
  for(const G of games)tally[G.r]++;
  const tile=(v,l,k='')=>'<div class="fx-tile'+(k?' '+k:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const nav='<div class="pp-nav"><button data-nt91="back">← Seleções</button>'+NT91_SUBS.map(([k,v])=>'<button data-nt91-sub="'+k+'"'+(NT91.sub===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero nt91-hero" style="--h:#2a4a6a"><div class="fx-hero-id"><span class="nt91-flag">'+flagIcon(c)+'</span><div><span class="fx-kicker">Seleções · '+esc(NT91_CONT[c]??'Mundo')+'</span>'+
    '<h2>Seleção '+esc(nt91De(c))+'</h2><p class="nt91-coach">Selecionador: <b>'+esc(nt91Coach(c))+'</b></p></div></div>'+
    '<div class="fx-tiles">'+tile(games.length,'Jogos')+tile(tally.v,'Vitórias','v')+tile(tally.e,'Empates')+tile(tally.d,'Derrotas','d')+tile(titles.length,'Títulos')+'</div></section>';
  let body='';
  if(!pick.ok&&!nt91Tours().some(T=>T.t.rosters?.[c])){
    const {real}=nt91Pool(c);
    body='<section class="fx-month"><header><span>Seleção por formar</span></header><p class="fx-empty">Ainda não há jogadores suficientes '+esc(nt91De(c))+' no jogo para formar uma seleção (são precisos 2 guarda-redes e 8 jogadores de campo).</p></section>'+
      '<section class="fx-month"><header><span>Jogadores '+esc(nt91De(c))+'</span><small>'+real.length+'</small></header>'+nt91Rows(real)+'</section>';
    return '<div class="fx-page nt91">'+nav+hero+body+'</div>';
  }
  const sub=NT91.sub;
  if(sub==='geral'){
    const N=nt91Next(c),sq=nt91Squad(c);
    let next='<p class="fx-empty">Esta seleção ainda não tem provas no jogo.</p>';
    if(N){
      const lab=internationalLabels[N.idx],grp=nationalFormats[N.idx].findIndex(gr=>gr.includes(c)),mates=nationalFormats[N.idx][grp].filter(x=>x!==c);
      const st=N.t?(N.t.round>=nationalRounds?'Terminou':'Em curso · '+esc(internationalStages[N.t.round]??'')):'Começa a '+esc(nationalRoundDate(N.y,0));
      next='<p><b>'+esc(lab)+' '+N.y+'/'+String(N.y+1).slice(-2)+'</b> · '+st+'</p><p>Grupo '+(grp===0?'A':'B')+' com '+mates.map(esc).join(', ')+'.</p>'+
        '<p class="muted">A federação espera: <b>'+esc(nt91Expect(N,c))+'</b>.</p>';
    }
    const last=games.slice(-5).reverse();
    const pal=internationalLabels.map((lab,i)=>{const w=titles.filter(T=>T.idx===i);return w.length?'<p><b>'+esc(lab)+'</b> · '+w.length+' ('+w.map(T=>T.y+'/'+String(T.y+1).slice(-2)).join(', ')+')</p>':'';}).join('');
    body='<div class="nt91-cols"><div>'+
      '<section class="fx-month"><header><span>Próxima prova</span></header>'+next+'</section>'+
      '<section class="fx-month"><header><span>Últimos jogos</span></header>'+nt91GamesTable(last,c,true)+'</section>'+
      '<section class="fx-month"><header><span>Palmarés</span></header>'+(pal||'<p class="fx-empty">Ainda sem títulos na carreira.</p>')+'</section>'+
      '</div><div><section class="fx-month"><header><span>'+esc(sq.title)+'</span><small>'+sq.ro.length+' jogadores</small></header>'+nt91Rows(sq.ro,{short:true})+'</section></div></div>';
  }else if(sub==='conv'){
    const sq=nt91Squad(c);
    body='<section class="fx-month"><header><span>'+esc(sq.title)+'</span><small>Escolhida pelo selecionador '+esc(nt91Coach(c))+'</small></header>'+nt91Rows(sq.ro)+'</section>'+
      (sq.title!=='Lista do selecionador'?'<section class="fx-month"><header><span>Lista do selecionador hoje</span><small>quem seria chamado agora</small></header>'+nt91Rows(pick.sel)+'</section>':'')+
      '<section class="fx-month"><header><span>Em observação</span><small>os seguintes da lista</small></header>'+nt91Rows(pick.obs)+'</section>';
  }else if(sub==='jogos'){
    body='<section class="fx-month"><header><span>Jogos e resultados</span><small>'+tally.v+'V · '+tally.e+'E · '+tally.d+'D</small></header>'+nt91GamesTable([...games].reverse(),c)+'</section>';
  }else if(sub==='comp'){
    const rows=internationalLabels.map((lab,i)=>{
      const Ts=nt91Tours().filter(T=>T.idx===i&&nt91In(i,c)),st=Ts.map(T=>nt91Stage(T,c)).filter(Boolean);
      const order=['Campeão','Finalista','Meias-finais','Quartos de final','Fase de grupos'],best=order.find(o=>st.includes(o));
      return '<tr><td><b>'+esc(lab)+'</b></td><td class="c">'+(nt91In(i,c)?'Sim':'Não')+'</td><td class="c">'+Ts.length+'</td><td class="c">'+st.filter(x=>x==='Campeão').length+'</td><td class="c">'+st.filter(x=>x==='Campeão'||x==='Finalista').length+'</td><td>'+(best??'—')+'</td></tr>';
    }).join('');
    body='<section class="fx-month"><header><span>Competições</span></header><div class="scroll"><table class="fx-table"><thead><tr><th>Prova</th><th class="c">Participa</th><th class="c">Edições</th><th class="c">Títulos</th><th class="c">Finais</th><th>Melhor resultado</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
  }else if(sub==='rec'){
    const ps=state.players.filter(p=>p.nationality===c&&p.nt91?.c);
    const top=(k,lab)=>{const l=[...ps].filter(p=>p.nt91[k]>0).sort((a,b)=>b.nt91[k]-a.nt91[k]||b.nt91.c-a.nt91.c).slice(0,10);
      return '<section class="fx-month"><header><span>'+lab+'</span></header>'+(l.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>#</th><th>Jogador</th><th>Clube</th><th class="c">Jogos</th><th class="c">Golos</th><th>Estreia</th></tr></thead><tbody>'+
        l.map((p,i)=>'<tr><td>'+(i+1)+'</td><td>'+playerLink(p)+(p.retired?' <small class="muted">(retirado)</small>':'')+'</td><td>'+nt91Club(p)+'</td><td class="c">'+p.nt91.c+'</td><td class="c">'+p.nt91.g+'</td><td>'+(p.nt91.d&&(p.nt91.d[2]??99)<=23?p.nt91.d[0]+' · '+esc(p.nt91.d[1]):'—')+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">Ainda sem jogos na carreira.</p>')+'</section>';};
    body='<div class="nt91-cols">'+top('c','Mais internacionalizações')+top('g','Melhores marcadores')+'</div>';
  }else{
    const Ts=nt91Tours().filter(T=>nt91In(T.idx,c)&&T.t.games.length);
    body='<section class="fx-month"><header><span>Histórico</span></header>'+(Ts.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>Prova</th><th>Fase alcançada</th><th class="c">J</th><th class="c">V</th><th class="c">E</th><th class="c">D</th><th class="c">Golos</th></tr></thead><tbody>'+
      [...Ts].reverse().map(T=>{const G=games.filter(G=>G.T===T),k={v:0,e:0,d:0};let gf=0,ga=0;for(const x of G){k[x.r]++;gf+=x.me;ga+=x.op;}
        return '<tr><td>'+T.y+'/'+String(T.y+1).slice(-2)+'</td><td>'+esc(internationalLabels[T.idx])+'</td><td>'+(nt91Stage(T,c)??'—')+'</td><td class="c">'+G.length+'</td><td class="c">'+k.v+'</td><td class="c">'+k.e+'</td><td class="c">'+k.d+'</td><td class="c">'+gf+'–'+ga+'</td></tr>';}).join('')+'</tbody></table></div>':'<p class="fx-empty">Ainda sem provas jogadas na carreira.</p>')+'</section>';
  }
  return '<div class="fx-page nt91">'+nav+hero+body+'</div>';
}
function nt91Grid(){
  const list=nt91All().map(c=>{const pk=nt91Pick(c);return {c,ok:pk.ok,str:pk.ok?nt91Str(c):0,n:pk.n};}).sort((a,b)=>b.ok-a.ok||b.str-a.str||a.c.localeCompare(b.c));
  return '<section class="fx-month nt91-gsec"><header><span>Seleções nacionais</span><small>Carrega numa bandeira para abrir a seleção</small></header><div class="nt91-grid">'+
    list.map(x=>'<button type="button" class="nt91-card'+(x.ok?'':' off')+'" data-nat91="'+esc(x.c)+'">'+flagIcon(x.c)+'<span><b>'+esc(x.c)+'</b><small>'+(x.ok?starText(x.str)+' · ':'')+x.n+(x.n===1?' jogador':' jogadores')+'</small></span></button>').join('')+
    '</div></section>';
}
international=(prev=>function(){
  if(NT91.c&&FLAG_DEF[NT91.c])return nt91Page(NT91.c);
  return nt91Grid()+prev();
})(international);
function nt91Open(c){
  if(!FLAG_DEF[c])return;
  NT91.c=c;NT91.sub='geral';playerPageId=null;prematchOpen=false;tab='Seleções';render();window.scrollTo(0,0);
}
function nt91Mark(){
  if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary)return;
  const app=document.getElementById('app');if(!app)return;
  for(const f of app.querySelectorAll('svg.flag[data-nat]')){
    if(f.classList.contains('nat91')||f.closest(NT91_SKIP))continue;
    const c=f.dataset.nat;if(!FLAG_DEF[c])continue;
    f.classList.add('nat91');f.removeAttribute('aria-hidden');f.setAttribute('role','link');f.setAttribute('aria-label','Seleção '+nt91De(c));
    const n=f.nextSibling;
    if(n?.nodeType===3){const v=n.nodeValue,i=v.indexOf(c);
      if(i>=0&&!v.slice(0,i).trim()){const sp=document.createElement('span');sp.className='nat91t';sp.dataset.nat=c;sp.textContent=c;const fr=document.createDocumentFragment();fr.append(v.slice(0,i),sp,v.slice(i+c.length));n.replaceWith(fr);}}
  }
}
renderView=(prev=>function(...a){
  const r=prev.apply(this,a);
  try{nt91Mark();}catch(e){console.error(e);}
  return r;
})(renderView);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-nat91],svg.flag.nat91,.nat91t,[data-nt91],[data-nt91-sub],[data-act="tab"],[data-nav-tab]');
  if(!t||!state)return;
  if(t.matches('[data-act="tab"],[data-nav-tab]')){NT91.c=null;return;}
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.nt91==='back'){NT91.c=null;render();window.scrollTo(0,0);return;}
  if(t.dataset.nt91Sub){NT91.sub=t.dataset.nt91Sub;render();return;}
  nt91Open(t.dataset.nat91??t.dataset.nat);
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* V5.91 · Seleções */
svg.flag.nat91,.nat91t{cursor:pointer}
svg.flag.nat91:hover{outline:1px solid #ffd56e;outline-offset:1px}
.nat91t:hover{color:#ffd56e;text-decoration:underline}
.nt91-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px}
.nt91-card{display:flex;align-items:center;gap:10px;background:#ffffff08;border:1px solid #ffffff1f;border-radius:10px;padding:8px 12px;color:inherit;text-align:left;cursor:pointer;font:inherit}
.nt91-card:hover{border-color:#ffd56e}
.nt91-card .flag{width:36px;height:24px;flex:none;border-radius:2px}
.nt91-card b{display:block}
.nt91-card small{display:block;color:#9aa7b5}
.nt91-card.off{opacity:.55}
.nt91-hero .nt91-flag .flag{width:84px;height:56px;border-radius:4px;box-shadow:0 6px 14px #000a}
.nt91-coach{margin:0;color:#c8d1dc}
.nt91-cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:12px;align-items:start}
.nt91 .fx-month p{margin:0 0 6px}
.nt91-r{font-style:normal;font-weight:800;display:inline-block;min-width:20px;text-align:center;border-radius:4px;padding:0 4px;background:#ffffff14}
.nt91-r.v{color:#6fd08c}.nt91-r.d{color:#e07a6a}.nt91-r.e{color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("V5.91 aplicado: bandeiras abrem a página da seleção")
