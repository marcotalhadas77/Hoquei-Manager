"""V6.48 · Pedidos do utilizador com 7 imagens (carreira do Benfica):
1) todas as notícias de sorteios e fases com o quadro, como a do Mundial de Clubes (Final Four/Final Eight/Final Six,
   fase final, apuramentos, notícias europeias da WSE Champions League e da WSE Cup, Sub-19);
2) sem o cartão do clube no fim das notícias de sorteios e calendários (as notícias de campeão ficam com ele);
3) convocatórias de várias seleções para a mesma prova numa só notícia (e o mesmo nos estágios de preparação);
4) jogos e títulos das provas do motor IT59 (Mundial de Clubes, taças, play-offs…) contam logo na época em curso:
   histórico do treinador, troféus dos jogadores e palmarés do clube;
5) treinador › Histórico com o separador «Troféus» ao lado de «Seleções»; sai a coluna «Títulos» do histórico de trabalho;
6) quadro trocado: uma notícia sem relação com o sorteio (ex.: «Prémios coletivos definidos») já não recebe o quadro;
7) Ficha do clube › Direção sem a caixa «Porquê este objetivo» e com a coluna «Situação» sempre inteira."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.48 · Quadros em todas as notícias de sorteios, convocatórias juntas, títulos da época em curso =====
// ---- 1) e 6) reconhecer as notícias de sorteio pela prova (sem «adivinhar» quando só há um sorteio no dia) ----
const D48_RX=/quadro definido|grupos sorteados|sorteio|definid[oa]s?\b|datas marcadas|joga-se em|Final (Four|Eight|Six)|[Ff]ase final|[Aa]puramento|zonas|poules|em casa d/;
function x48EuAttach(n){
  const s=n.subj??'';
  const c=/^WSE Champions League: /.test(s)&&/fase de liga|Final Eight/.test(s)?0:/^WSE Cup: /.test(s)&&/sorteio|Final Four/.test(s)?1:-1;
  if(c<0)return false;
  const cup=state.clubCups?.[c];if(!cup?.schedule)return false;
  const open=cup.schedule.filter(f=>!(cup.games??[]).some(g=>compareCupGame(g,f)));if(!open.length)return false;
  const s0=Math.min(...open.map(f=>f.slot));
  n.d44={t:'eu',c,y:state.year,stage:open.find(f=>f.slot===s0).stage};
  return true;
}
d44Attach=function(n){
  const subj=n.subj??'',text=n.text??'';
  if(n.kind==='nt91'&&/joga-se em/.test(text)){
    const E=Object.values(state.nt92?.e??{}).find(e=>e&&NT92_C[e.k]&&text.includes(NT92_C[e.k].n+' '+e.y));
    if(E){D44NT.add(E.id);n.d44={t:'nt',id:E.id};
      const me=d44MySel()&&E.teams.includes(d44MySel())?d44MySel():E.teams.includes(countries[clubs[state.team]?.country])?countries[clubs[state.team]?.country]:null;
      const gi=me?E.G.findIndex(g=>g.includes(me)):-1;
      n.subj=d44Nt(E)+': '+(gi>=0&&E.G.length>1?me+' no Grupo '+'AB'[gi]+' com '+nt92List(E.G[gi].filter(c=>c!==me)):'grupos sorteados em '+E.venue);}
    return;
  }
  const poSubj=(lab,o)=>{try{const me=state.team,s=o?.st?.[0]?.find(x=>x.a===me||x.b===me);if(s&&!state.unemployed)n.subj=lab+': '+club(me)+' defronta '+jrO(s.a===me?s.b:s.a)+' nos quartos de final';}catch{}};
  if(/^Play-off do Placard: quartos de final definidos/.test(subj)&&state.po54){n.d44={t:'po',lab:PO54,y:state.year};poSubj(PO54,state.po54);return;}
  for(const c of (typeof PL55!=='undefined'?PL55:[]))if(subj.startsWith(c.label+': quartos de final definidos')&&state.pl55?.[c.label]){n.d44={t:'po',lab:c.label,y:state.year};poSubj(c.label,state.pl55[c.label]);return;}
  if(x48EuAttach(n))return;
  if(!D48_RX.test(subj))return;
  const evs=D44EV.filter(e=>!e.used&&e.d===state.today);if(!evs.length)return;
  const pre=subj.split(':')[0],base=d44Base(pre);
  let m=evs.filter(e=>{const B=d44Base(IT59_LBL[e.k]??'');return B&&(B===base||base.startsWith(B)||B.startsWith(base)||pre.includes(B));});
  if(!m.length)return;
  const k0=m[0].k;m=m.filter(e=>d44Base(IT59_LBL[e.k])===d44Base(IT59_LBL[k0]));
  for(const e of m)e.used=1;
  n.d44={t:'it',ev:m.map(e=>[e.k,e.st]),y:state.year};
  try{const me=state.team,nm=club(me);
    if(!state.unemployed&&clubs[me])for(const g of text.matchAll(/(Grupo|Zona|Poule) ([A-Z0-9]+): (.+?)\.(?=\s+(?:Grupo|Zona|Poule|Os|As|O|A)\s|\s*$)/g)){const L=g[3].split(/, | e /).map(x=>x.trim());
      if(L.includes(nm)){n.mine=true;n.subj=d44Base(subj.split(':')[0])+': '+nm+' no '+g[1]+' '+g[2]+' com '+nt92List(L.filter(x=>x!==nm));break;}}}catch{}
};
// notícias que nascem dentro da ronda (ex.: «WSE Trophy: Final Four em casa do …»): o sorteio só fica registado depois
function x48Post(n){
  if(!n?.d44||!d44Small(n))return;
  const i=state.dailyNews.indexOf(n);if(i>=0)state.dailyNews.splice(i,1);
  const T=d44Teams(n.d44);
  t42S().wk.push({type:'draw',d:state.today,comp:d44Base((n.subj??'').split(':')[0]),what:String(n.subj??'').split(': ').slice(1).join(': ').replace(/^./,c=>c.toUpperCase()),ctry:clubs[T[0]]?.country,n:T.length});
}
function x48Late(n0){
  for(const n of [...(state?.dailyNews??[])])if(n.id>n0&&!n.d44){try{d44Attach(n);x48Post(n);}catch(e){console.error(e);}}
}
it59Put=(prev=>function(k,o){const n0=state?.newsSeq??0;const r=prev(k,o);try{x48Late(n0);}catch(e){console.error(e);}return r;})(it59Put);
it59Advance=(prev=>function(k,o){const n0=state?.newsSeq??0;const r=prev(k,o);try{x48Late(n0);}catch(e){console.error(e);}return r;})(it59Advance);
// Sub-19: apuramento de campeão e fase final com o quadro
u35News=(prev=>function(C,subj,...a){
  const n0=state?.newsSeq??0;prev(C,subj,...a);
  try{const k=/Apuramento de Campeão/.test(subj)?'ap':/fase final/.test(subj)?'fin':null;if(!k)return;
    for(const n of state.dailyNews??[])if(n.id>n0&&n.subj===subj)n.d44={t:'u19',c:C.c,y:C.y??state.year,k};}catch(e){console.error(e);}
})(u35News);
// ---- desenho: provas europeias (WSE Champions League e WSE Cup) ----
function x48Eu(n,D){
  const cup=state.clubCups?.[D.c];if(!cup?.schedule||D.y!==state.year)return '';
  const F=cup.schedule.filter(f=>f.stage===D.stage);if(!F.length)return '';
  const me=state.team,two=/1\.ª mão/.test(D.stage),nm=D.stage.replace(' · 1.ª mão','');
  const dy=f=>{try{return ld53Day(f);}catch{return null;}};
  const F2=two?cup.schedule.filter(f=>f.stage===D.stage.replace('1.ª','2.ª')):[];
  const ds=[...F,...F2].map(dy).filter(x=>x!=null),d0=ds.length?Math.min(...ds):null,d1=ds.length?Math.max(...ds):null;
  const T=[...new Set(F.flatMap(f=>[f.home,f.away]))].filter(t=>clubs[t]),C=new Set(T.map(t=>clubs[t].country));
  const neutral=F.every(f=>f.neutral);let v=null;if(neutral){try{v=gameVenue(F[0]);}catch{}}
  const host=neutral&&cup.host!=null&&clubs[cup.host]?cup.host:null,yy=D.y+'/'+String(D.y+1).slice(-2);
  const items=[];
  for(const f of cup.schedule){const d=dy(f);if(d==null)continue;const k=String(f.stage).replace(/ · [12]\.ª mão$/,'').replace(/^Fase de liga.*/,'Fase de liga');const it=items.find(x=>x.n===k);if(it){it.a=Math.min(it.a,d);it.b=Math.max(it.b,d);}else items.push({n:k,a:d,b:d});}
  items.sort((a,b)=>a.a-b.a);
  let h=d44Ban(cup.label+' '+yy,v?.city?v.city+' · '+(v.name??''):nm+(two?' · a duas mãos':''),d44Rg(d0,d1)+(host!=null?' · organiza '+jrO(host):'')+' · '+T.length+' clubes de '+C.size+(C.size===1?' país':' países'),d0,host!=null?'<span class="d44-bg">'+crestBadge(host,120)+'</span>':'');
  h+=d44Tl(items);
  const mf=F.find(f=>f.home===me||f.away===me);if(mf)h+=d44Mine(mf,dy(mf));
  const flag=id=>clubs[id]?' '+flagIcon(countries[clubs[id].country]):'';
  if(/^Play-in/.test(D.stage)&&Array.isArray(cup.lg)&&cup.lg.length>=4)
    h+=d44Box('Diretos à Final Eight','4 primeiros da fase de liga','<table>'+cup.lg.slice(0,4).map((id,i)=>'<tr'+(id===me?' class="me"':'')+'><td><i class="d44-pos">'+(i+1)+'.º</i>'+d44C(id)+flag(id)+'</td></tr>').join('')+'</table>');
  const res=f=>{const g=(cup.games??[]).find(g=>compareCupGame(g,f));return g&&Number.isInteger(g.a)?'<i class="x48-sc">'+g.a+'–'+g.b+'</i>':'<i>×</i>';};
  h+=d44Box(nm,d44Rg(d0,d1)+(two?' · 1.ª mão em casa do 1.º nomeado':''),'<div class="d44-pairs x48-p">'+F.map(f=>'<div'+(f===mf?' class="me"':'')+'><span>'+d44C(f.home)+flag(f.home)+'</span>'+res(f)+'<span>'+d44C(f.away)+flag(f.away)+'</span></div>').join('')+'</div>');
  if(neutral&&T.length>=4)h+=d44Odds(T,false);
  return '<div class="d44">'+h+'</div>';
}
// ---- desenho: Sub-19 ----
function x48U19(n,D){
  const C=state.u35?.c?.[D.c];if(!C||C.y!==D.y)return '';
  let me=null;try{me=u35Me();}catch{}
  const yy=D.y+'/'+String(D.y+1).slice(-2),k='Sub-19 · '+(C.nm??'Campeonato Sub-19')+' '+yy;
  if(D.k==='ap'){
    const g=C.ph.find(p=>p.k==='ap')?.gs?.[0];if(!g?.fx?.length)return '';
    const ds=g.fx.map(f=>f.d),d0=Math.min(...ds),d1=Math.max(...ds);
    let h=d44Ban(k,'Apuramento de Campeão',g.ids.length+' equipas · duas voltas · '+d44Rg(d0,d1),d0,'');
    const mine=g.fx.filter(f=>f.h===me||f.a===me).sort((a,b)=>a.d-b.d);
    h+='<div class="d44-grp">'+d44Box('Equipas','os dois primeiros de cada zona','<table>'+g.ids.map(id=>'<tr'+(id===me?' class="me"':'')+'><td>'+d44C(id)+'</td></tr>').join('')+'</table>')+
      (mine.length?d44Box('O teu caminho','','<table>'+mine.map(f=>'<tr><td class="d44-dt">'+d44Dd(f.d)+'</td><td>Jornada '+f.r+'</td><td>'+d44C(f.h)+' × '+d44C(f.a)+'</td></tr>').join('')+'</table>'):'')+'</div>';
    return '<div class="d44">'+h+'</div>';
  }
  const kf=(C.kf??[]).filter(f=>f.t===(C.fin==='f8'?'qf':'sf'));if(!kf.length)return '';
  const d0=Math.min(...kf.map(f=>f.d));let v=null;try{v=clubArenas.get(C.host)?.name??null;}catch{}
  let h=d44Ban(k,'Fase final'+(clubs[C.host]?' · em casa '+jrDo(C.host):''),(C.q?.length??kf.length*2)+' equipas'+(v?' · '+v:'')+' · começa a '+d44Dd(d0),d0,clubs[C.host]?'<span class="d44-bg">'+crestBadge(C.host,120)+'</span>':'');
  h+=d44Box(C.fin==='f8'?'Quartos de final':'Meias-finais',d44Dd(d0),'<div class="d44-pairs x48-p">'+kf.map(f=>'<div'+(f.h===me||f.a===me?' class="me"':'')+'><span>'+d44C(f.h)+'</span><i>×</i><span>'+d44C(f.a)+'</span></div>').join('')+'</div>');
  return '<div class="d44">'+h+'</div>';
}
d44Html=(prev=>function(n){
  const D=n?.d44;
  try{if(D?.t==='eu')return x48Eu(n,D);if(D?.t==='u19')return x48U19(n,D);}catch(e){console.error(e);return '';}
  return prev(n);
})(d44Html);
// quadro só na notícia da sua prova (gravações com o quadro trocado)
function x48Ok(n){
  const D=n?.d44;if(D?.t!=='it')return true;
  const B=d44Base(IT59_LBL[D.ev?.[0]?.[0]]??'');if(!B)return false;
  return ((n.subj??'')+' '+(n.text??'')).includes(B);
}
// ---- 3) convocatórias de várias seleções numa só notícia ----
function x48CvHtml(n){
  const D=n.cv48;if(!D?.rows?.length)return '';
  const N=D.rows.reduce((s,r)=>s+r[1].length,0),tm=clubs[n.team]?n.team:state.team;
  const pl=id=>{const p=state.players?.[id];return p?playerLink(p):'';};
  const per=r=>D.pf?esc(r[5]??'')+'<br><small>'+(r[6]===1?'1 particular':r[6]+' particulares')+' · '+d44Dd(r[3])+(r[7]?' até ao fim do '+esc(r[5]??''):' a '+d44Dd(r[4]))+'</small>':'';
  let h=d44Ban(D.pf?'Estágios de preparação':(NT92_C[D.k]?.n??'Seleções')+' '+D.y,N+' jogadores '+jrDo(tm)+' convocados',D.rows.length+' seleções · indisponíveis para o clube '+(D.pf?'entre '+d44Dd(D.from)+' e '+d44Dd(D.to):'de '+d44Dd(D.from)+' a '+d44Dd(D.to)),D.from,'');
  h+=d44Box('Convocados','por seleção','<table class="x48-cv">'+D.rows.map(r=>'<tr><td>'+d44F(r[0])+(r[2]?'<small>Selecionador: '+esc(r[2])+'</small>':'')+'</td><td>'+r[1].map(pl).filter(Boolean).join(', ')+'</td>'+(D.pf?'<td>'+per(r)+'</td>':'')+'</tr>').join('')+'</table>');
  return '<div class="d44">'+h+'</div>';
}
nt92NewsStart=(prev=>function(E){
  const n0=state?.newsSeq??0;prev(E);
  try{
    const L=(state.dailyNews??[]).filter(n=>n.id>n0&&n.kind==='nt91'&&/^Convocatória /.test(n.text??'')&&!/estágio/.test(n.text));
    if(L.length<2)return;
    const fam=owningClub(state.team),rows=[];
    for(const c of E.teams){
      if(c===NT92_MHC)continue;
      const ids=(E.ro[c]??[]).filter(x=>Number.isInteger(x.id)&&clubs[state.players[x.id]?.team]&&owningClub(state.players[x.id].team)===fam).map(x=>x.id);
      if(ids.length)rows.push([c,ids,nt91Coach(c)]);
    }
    if(rows.length<2)return;
    const tail=(String(L[0].text).match(/(?:Nesse período[^.]*|O [^.]*não tem jogos marcados nesse período)\.$/)??[''])[0];
    const N=rows.reduce((s,r)=>s+r[1].length,0),from=E.d0-NT92_D,to=nt92Last(E),me=state.team;
    state.dailyNews=state.dailyNews.filter(n=>!L.includes(n));
    pushNews({kind:'nt91',mine:true,team:me,cv48:{k:E.k,y:E.y,rows,from,to},
      subj:nt92Lab(E)+': '+N+' jogadores '+jrDo(me)+' convocados',
      text:rows.length+' seleções chamam '+N+' jogadores '+jrDo(me)+' para '+nt92O(E)+' '+NT92_C[E.k].n+' '+E.y+'. Falham os jogos do clube de '+nt92Fd(from)+' a '+nt92Fd(to)+'.'+(tail?' '+tail:'')});
  }catch(e){console.error(e);}
})(nt92NewsStart);
// estágios de preparação: quem do teu clube vai (uma notícia quando são várias seleções no mesmo dia)
nt24StageNews=function(){
  const N=nt24S(),fam=owningClub(state.team);
  if(!clubs[state.team]||unemp())return;
  const R=[];
  for(const [sid,st] of Object.entries(N.st)){
    const G=st.ids.map(i=>N.e[i]).filter(Boolean);
    for(const c of new Set(G.flatMap(E=>E.teams))){
      if(st.nw[c])continue;
      const mine=G.filter(E=>E.teams.includes(c)).sort((a,b)=>a.fx[0].d-b.fx[0].d);if(!mine.length)continue;
      const a=mine[0].fx[0].d;if(state.today<a-NT92_D)continue;
      st.nw[c]=1;if(state.today>mine.at(-1).fx[0].d)continue;
      const ids=new Set();for(const E of mine)for(const x of E.ro[c]??[])if(Number.isInteger(x.id))ids.add(x.id);
      const L=[...ids].map(i=>state.players[i]).filter(p=>p&&clubs[p.team]&&owningClub(p.team)===fam);
      if(!L.length)continue;
      const end=st.eu||!st.p.includes(c),to=end?mine.at(-1).fx[0].d:st.d0-2*NT92_D;
      R.push({c,st,L,n:mine.length,a,to,fim:!end,txt:'Convocatória '+nt91De(c)+' para o estágio de preparação ('+nt24Lab(st)+'): '+nt92List(L.map(p=>p.name))+(L.length>1?' são chamados':' é chamado')+
        ' para '+(mine.length===1?'um particular':mine.length+' particulares')+' e '+(L.length>1?'ficam':'fica')+' indisponíve'+(L.length>1?'is':'l')+' para o clube de '+nt92Fd(a-NT92_D)+(end?' a '+nt92Fd(to):' até ao fim do '+nt24Lab(st))+'.'});
    }
  }
  if(!R.length)return;
  if(R.length===1){pushNews({kind:'nt91',mine:true,team:state.team,text:R[0].txt});return;}
  const me=state.team,n=R.reduce((s,r)=>s+r.L.length,0),labs=[...new Set(R.map(r=>nt24Lab(r.st)))];
  const from=Math.min(...R.map(r=>r.a-NT92_D)),to=Math.max(...R.map(r=>r.to));
  pushNews({kind:'nt91',mine:true,team:me,cv48:{pf:1,rows:R.map(r=>[r.c,r.L.map(p=>p.id),nt91Coach(r.c),r.a-NT92_D,r.to,nt24Lab(r.st),r.n,r.fim?1:0]),from,to},
    subj:'Estágios de preparação: '+n+' jogadores '+jrDo(me)+' convocados',
    text:R.length+' seleções chamam '+n+' jogadores '+jrDo(me)+' para os particulares de preparação ('+labs.join(' e ')+'). Ficam indisponíveis para o clube entre '+nt92Fd(from)+' e '+nt92Fd(to)+'.'});
};
// ---- 2) sem o cartão do clube no fim das notícias de sorteios, calendários e convocatórias ----
ibCard=(prev=>function(n){
  try{if(n?.cv48){const h=x48CvHtml(n);if(h)return h;}}catch(e){console.error(e);}
  if(n?.d44&&!x48Ok(n)){const D=n.d44;delete n.d44;try{return prev(n);}finally{n.d44=D;}}
  try{if(n?.d44){const h=d44Html(n);if(h)return h;}}catch(e){console.error(e);}
  return prev(n);
})(ibCard);
// ---- 4) jogos e títulos das provas do motor IT59 na época em curso ----
seasonGamesAll=(prev=>function(){
  const out=prev();
  try{
    const y=state.year,add=L=>{for(const g of L??[])if(g&&Number.isInteger(g.a)&&Number.isInteger(g.b))out.push(g);};
    for(const o of Object.values(state.it59??{}))if(o&&o.y===y)add(o.games);
    if(state.po54?.y===y)add(state.po54.games);
    for(const o of Object.values(state.pl55??{}))if(o?.y===y)add(o.games);
    if(state.es56?.y===y)for(const k of ['P','B'])add(state.es56[k]?.games);
  }catch(e){console.error(e);}
  return out;
})(seasonGamesAll);
// títulos já decididos nesta época (o histórico das provas só é gravado no fim da época)
let X48C={k:null,v:[]};
function x48Cur(){
  if(!state)return [];
  const y=state.year,H=state.compHistory??[];
  if(H.some(h=>h.year===y&&h.kind==='league'&&leagues.includes(h.label)))return [];
  const key=y+'|'+state.today+'|'+(state.newsSeq??0)+'|'+(state.games?.length??0)+'|'+state.team;
  if(X48C.k===key)return X48C.v;
  const save=state.compHistory,pn=pushNews;let v=[];
  try{state.compHistory=[];pushNews=()=>null;recordCompetitionHistory();
    v=(state.compHistory??[]).filter(h=>h.year===y&&!leagues.includes(h.label)&&h.podium?.length&&h.podium[0]!=null);}
  catch(e){console.error(e);}
  finally{state.compHistory=save;pushNews=pn;}
  X48C={k:key,v};return v;
}
// o antigo «World Club Championship» (lugar vazio desde a V5.82) é o Mundial de Clubes: um só título
function x48Lab(l){return l==='World Club Championship'?MW82:l;}
function x48Key(y){return typeof y==='number'?y+'/'+String(y+1).slice(-2):String(y);}
titlesFor=(prev=>function(team,year){
  let out=prev(team,year);
  try{if(year===state?.year)for(const h of x48Cur())if(h.podium[0]===team&&!out.includes(h.label))out.push(h.label);
    out=[...new Set(out.map(x48Lab))];}catch(e){console.error(e);}
  return out;
})(titlesFor);
palmaresData=(prev=>function(id){
  const L=prev(id);
  try{
    const by=new Map(L.map(m=>[m.label,m]));
    for(const h of x48Cur()){const i=h.podium.indexOf(id);if(i<0||i>2)continue;
      let m=by.get(h.label);if(!m){m={label:h.label,w:[],v:[],t:[]};by.set(h.label,m);L.push(m);}
      const a=i===0?m.w:i===1?m.v:m.t;if(!a.includes(h.year))a.push(h.year);}
    const a=L.find(m=>m.label==='World Club Championship');
    if(a){const b=L.find(m=>m.label===MW82);if(!b)a.label=MW82;else{for(const k of ['w','v','t'])b[k].push(...a[k]);L.splice(L.indexOf(a),1);}}
    for(const m of L)for(const k of ['w','v','t']){const seen=new Set();m[k]=m[k].filter(y=>{const q=x48Key(y);if(seen.has(q))return false;seen.add(q);return true;});}
    L.sort((a,b)=>b.w.length-a.w.length||b.v.length-a.v.length||a.label.localeCompare(b.label,'pt'));
  }catch(e){console.error(e);}
  return L;
})(palmaresData);
// ---- 5) troféus do treinador ----
function x48CoachTro(c){
  const L=(c?.trophies??[]).map(t=>({y:t.year,label:t.label,team:t.team}));
  try{if(c?.team!=null&&clubs[c.team]){const have=new Set(L.filter(t=>t.y===state.year&&t.team===c.team).map(t=>t.label));
    for(const lab of titlesFor(c.team,state.year))if(!have.has(lab))L.push({y:state.year,label:lab,team:c.team,now:1});}}catch(e){console.error(e);}
  for(const t of L)t.label=x48Lab(t.label);
  const seen=new Set(),U=L.filter(t=>{const q=t.y+'|'+t.team+'|'+t.label;if(seen.has(q))return false;seen.add(q);return true;});
  for(const t of c?.ntTro??[])U.push({y:t.y,label:(NT92_C[t.k]?.n??t.k)+' '+t.y,c:t.c,nt:1});
  return U.sort((a,b)=>b.y-a.y);
}
ct25Titles=function(c){try{return x48CoachTro(c).length;}catch{return (c?.trophies?.length??0)+(c?.ntTro?.length??0);}};
function x48TroSec(c){
  const L=x48CoachTro(c);
  return '<section class="fx-month x48-tro"><header><span>Troféus</span><small>'+L.length+(L.length===1?' conquista':' conquistas')+'</small></header>'+
    (L.length?'<div class="pp-trophies">'+L.map(t=>'<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t.label)+'</b><small>'+
      (t.nt?flagIcon(t.c)+' '+esc(t.c):ct25Ep(t.y)+(t.now?' (em curso)':'')+' · '+crestBadge(t.team,16)+' '+esc(club(t.team)))+'</small></div></div>').join('')+'</div>':
      '<p class="fx-empty">Ainda sem troféus.</p>')+'</section>';
}
ct25History=(prev=>function(c){
  const tro=CT628.t==='tro';
  if(tro)CT628.t='job';
  let h;try{h=prev(c);}finally{if(tro)CT628.t='tro';}
  try{
    const t=document.createElement('template');t.innerHTML=h;
    for(const tb of t.content.querySelectorAll('table')){
      const ths=[...tb.querySelectorAll('thead th')],i=ths.findIndex(x=>x.textContent.trim()==='Títulos');if(i<0)continue;
      ths[i].remove();for(const tr of tb.querySelectorAll('tbody tr'))if(tr.children.length>i&&!tr.querySelector('td[colspan]'))tr.children[i].remove();
    }
    t.content.querySelector('.x628-sw')?.remove();
    const sw=x628Switch('ct628',CT628.t,[['job','Histórico de trabalho'],['nt','Seleções'],['tro','Troféus']]);
    if(tro)return sw+x48TroSec(c);
    const d=document.createElement('div');d.appendChild(t.content);return sw+d.innerHTML;
  }catch(e){console.error(e);return h;}
})(ct25History);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ct628="tro"]');if(!b)return;
  e.preventDefault();CT628.t='tro';render();
},true);
// ---- 7) Direção: sem «Porquê este objetivo» ----
ob47ClubBody=(prev=>function(id){
  return prev(id).replace(/<section class="fx-month"><header><span>Porquê este objetivo<\/span>[\s\S]*?<\/ul><\/section>/,'');
})(ob47ClubBody);
"""

CSS = r"""
/* V6.48 */
.ib-body .d44-pairs.x48-p>div{grid-template-columns:1fr minmax(18px,auto) 1fr}
.ib-body .d44-pairs i.x48-sc{color:#ffd56e;padding:0 4px;white-space:nowrap}
.ib-body .x48-cv{width:100%}
.ib-body .x48-cv td{padding:6px 8px;vertical-align:middle}
.ib-body .x48-cv td:first-child{white-space:nowrap;font-weight:700}
.ib-body .x48-cv td:first-child small{display:block;font-weight:400;color:#8a93a6;font-size:.72rem}
.ib-body .x48-cv td:last-child small{color:#8a93a6}
.x48-tro .pp-trophy small img{vertical-align:middle}
#app .ob47-grid{grid-template-columns:minmax(0,2.2fr) minmax(240px,1fr)}
#app .ob47-grid>section{overflow-x:auto}
#app .ob47-t th:last-child,#app .ob47-t td:last-child{width:1%;white-space:nowrap}
@media (max-width:1250px){#app .ob47-grid{grid-template-columns:minmax(0,1fr)}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
