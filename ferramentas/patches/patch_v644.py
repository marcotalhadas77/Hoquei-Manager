"""V6.44 · Sorteios e calendários (prévia aprovada versoes/previa_sorteios.html, «1A, 2A, 3A»):
- notícias de sorteio/quadro definido com faixa (prova, cidade, datas, dias que faltam), fases com datas, grupos ou
  jogos com emblemas/bandeiras, o teu jogo em destaque, jogos de abertura, detentor e favoritos;
- seleções (Mundial, Europeu…): grupos com títulos, abertura, favoritos, jogadores do teu clube, o teu caminho e os
  jogos do clube que falhas; também para o selecionador de uma seleção que não é a do país do clube;
- notícia nova do sorteio de cada ronda das taças do teu país em que jogas (Taça de Portugal e taças do motor IT59),
  com todos os jogos da ronda e os destaques (3A);
- notícia nova «Calendário da época» no 1.º dia (1A);
- sorteios de provas de outros países vão para o resumo de segunda-feira, que passa a «Pelo mundo» (2A)."""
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
// ===== V6.44 · Sorteios e calendários =====
const D44_RX=/quadro definido|grupos sorteados|sorteio|definid[oa]s?\b|datas marcadas|joga-se em/i;
const D44EV=[];   // provas criadas ou rondas novas neste dia (só em memória)
const D44NT=new Set();
function d44S(){const S=state.d44??={an:[],cal:null};S.an??=[];return S;}
function d44Mark(k){const S=d44S();if(S.an.includes(k))return false;S.an.push(k);if(S.an.length>300)S.an.splice(0,S.an.length-300);return true;}
function d44Dd(t){return t==null?'':calendarFormat.format(t).slice(0,5);}
function d44Rg(a,b){return a==null?'':(b==null||d44Dd(a)===d44Dd(b))?d44Dd(a):d44Dd(a)+'–'+d44Dd(b);}
function d44Wd(t){try{return new Date(t).toLocaleDateString('pt-PT',{weekday:'long',day:'numeric',month:'long',timeZone:'UTC'}).replace(/^./,c=>c.toUpperCase());}catch{return d44Dd(t);}}
function d44Base(L){return String(L??'').split(' · ')[0].replace(/\s+\d{4}(\/\d{2})?$/,'').trim();}
function d44Grp(id){try{return membership(state.groups,id);}catch{return -1;}}
function d44Div(id){try{const g=d44Grp(id);return g>=0?division(g):0;}catch{return 0;}}
function d44Na(s){s=String(s??'');const l=s.replace(/^./,c=>c.toLowerCase());if(/^(quartos|oitavos|\d+ avos)/i.test(s))return 'nos '+l;if(/^meias/i.test(s))return 'nas '+l;if(/^(final|pré|\d\.ª|ronda|eliminatória|fase)/i.test(s))return 'na '+l;return 'em '+l;}
function d44Pl(n,a,b){return n===1?'1 '+a:n+' '+b;}
// ---- registo das provas criadas e das rondas novas ----
it59Put=(prev=>function(k,o){const old=state?.it59?.[k];const r=prev(k,o);
  try{if(o&&!o.none&&o!==old&&o.y===state.year)D44EV.push({k,st:o.st?0:-1,d:state.today});}catch{}return r;})(it59Put);
it59Advance=(prev=>function(k,o){const n=o?.st?.length??0;const r=prev(k,o);
  try{if(o?.st&&o.st.length>n){D44EV.push({k,st:o.st.length-1,d:state.today,adv:1});d44AdvNews(k,o);}}catch(e){console.error(e);}return r;})(it59Advance);
// ronda nova de uma taça (motor IT59) em que o teu clube joga
function d44AdvNews(k,o){
  const me=state.team;if(IT59_ML[k]||!clubs[me]||state.unemployed)return;
  const st=o.st.length-1,sp=IT59_S[k]?.[st],ser=o.st[st]??[],L=IT59_LBL[k]??'';
  if(!sp||sp.neutral||!/Taça|Copa|Coppa|Coupe|Pokal|Trophy|Cup/i.test(L))return;
  const s=ser.find(x=>x.a===me||x.b===me);if(!s)return;
  if(!d44Mark('it|'+k+'|'+o.y+'|'+st))return;
  const f=it59Next(k,s),opp=s.a===me?s.b:s.a,home=f?f.home===me:s.a===me,day=f?it59FixDay(f):null;
  const verb=sp.t==='one'?(home?'recebe':'visita'):'defronta';
  pushNews({kind:'club',mine:true,team:me,d44:{t:'it',ev:[[k,st]],y:o.y},
    subj:d44Base(L)+': '+club(me)+' '+verb+' '+jrO(opp)+' '+d44Na(sp.name),
    text:sp.name+' '+(sp.t==='agg'?'a duas mãos':sp.t==='bo'?'à melhor de '+(sp.H?.length??3):'num só jogo')+'. '+jrO(me,true)+' joga '+(home?'em casa':'fora')+(day?' a '+d44Dd(day):'')+'.'});
}
// ronda nova da Taça de Portugal em que o teu clube joga
function d44PcCheck(){
  const me=state.team,pc=state.portugueseCup;if(!pc?.schedule||!clubs[me]||state.unemployed)return;
  const done=new Set((pc.games??[]).map(g=>g.stage));
  const st=[...new Set(pc.schedule.filter(f=>(f.home===me||f.away===me)&&!done.has(f.stage)).map(f=>f.stage))];
  for(const s of st){
    const f=pc.schedule.find(x=>x.stage===s&&(x.home===me||x.away===me));
    const day=ld53Day(f);if(day!=null&&day<state.today)continue;
    if(!d44Mark('pc|'+state.year+'|'+s))continue;
    const opp=f.home===me?f.away:f.home,home=f.home===me;
    const n=pc.schedule.filter(x=>x.stage===s).length;
    pushNews({kind:'club',mine:true,team:me,d44:{t:'pc',stage:s,y:state.year},
      subj:'Taça de Portugal: '+club(me)+' '+(f.neutral?'defronta':home?'recebe':'visita')+' '+jrO(opp)+' '+d44Na(s.split(' · ').at(-1)),
      text:'Sorteio da Taça de Portugal: '+d44Pl(n,'jogo','jogos')+' '+d44Na(s.split(' · ').at(-1))+(day?', a '+d44Dd(day):'')+'. '+jrO(me,true)+' joga '+(f.neutral?'em campo neutro':home?'em casa':'fora')+'.'});
  }
}
// ---- reconhecer as notícias de sorteio ----
function d44Nt(E){return E&&NT92_C[E.k]?NT92_C[E.k].n+' '+E.y:'';}
function d44MySel(){try{const c=nt21C();return c!=null?countries[c]:null;}catch{return null;}}
function d44Attach(n){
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
  if(!D44_RX.test(subj))return;
  const evs=D44EV.filter(e=>!e.used&&e.d===state.today);if(!evs.length)return;
  const base=d44Base(subj.split(':')[0]);
  let m=evs.filter(e=>{const L=IT59_LBL[e.k]??'',B=d44Base(L);return B&&(B===base||base.startsWith(B)||B.startsWith(base));});
  if(!m.length&&evs.length===1)m=evs;if(!m.length)return;
  const k0=m[0].k;m=m.filter(e=>d44Base(IT59_LBL[e.k])===d44Base(IT59_LBL[k0]));
  for(const e of m)e.used=1;
  n.d44={t:'it',ev:m.map(e=>[e.k,e.st]),y:state.year};
  try{const me=state.team,nm=club(me);
    if(!state.unemployed&&clubs[me])for(const g of text.matchAll(/(Grupo|Zona|Poule) ([A-Z0-9]+): (.+?)\.(?=\s+(?:Grupo|Zona|Poule|Os|As|O|A)\s|\s*$)/g)){const L=g[3].split(/, | e /).map(x=>x.trim());
      if(L.includes(nm)){n.mine=true;n.subj=d44Base(subj.split(':')[0])+': '+nm+' no '+g[1]+' '+g[2]+' com '+nt92List(L.filter(x=>x!==nm));break;}}}catch{}
}
function d44Evs(D){
  const evs=D.ev.map(([k,st])=>({k,st,o:state.it59?.[k]})).filter(e=>e.o&&e.o.y===D.y);
  if(evs.some(e=>e.st<0)){const B=d44Base(IT59_LBL[evs[0].k]);for(const x of Object.keys(IT59_ML)){const o=state.it59?.[x];if(o&&o.y===D.y&&o.teams?.length&&d44Base(IT59_LBL[x])===B&&!evs.some(e=>e.k===x))evs.push({k:x,st:-1,o});}
    evs.sort((a,b)=>(a.st<0&&b.st<0)?String(IT59_LBL[a.k]).localeCompare(String(IT59_LBL[b.k])):0);}
  return evs;
}
function d44Teams(D){
  if(D.t==='it'){const S=new Set();for(const {k,st,o} of d44Evs(D)){if(!o)continue;if(st<0)(o.teams??[]).forEach(t=>S.add(t));else (o.st?.[st]??[]).forEach(s=>{S.add(s.a);S.add(s.b);});}return [...S].filter(t=>clubs[t]);}
  if(D.t==='po'){const o=D.lab===PO54?state.po54:state.pl55?.[D.lab];return o?.seeds??[];}
  return [];
}
// sorteios de outros países: resumo de segunda-feira (2A)
function d44Small(n){
  if(n.mine||!n.d44||n.d44.t==='nt'||n.d44.t==='cal'||n.d44.t==='pc')return false;
  const T=d44Teams(n.d44),C=new Set(T.map(t=>clubs[t]?.country));
  if(!T.length||C.size!==1||T.includes(state.team))return false;
  if(T42_INT.test(n.subj??''))return false;
  return [...C][0]!==t42Ctry();
}
pushNews=(prev=>function(item,...a){
  try{if(/^Taça Nacional: .+ – /.test(item?.subj??''))return null;}catch{}   // passa a ser a notícia do sorteio da ronda
  const n=prev(item,...a);
  try{
    if(n&&n.id>0&&!n.d44&&state?.dailyNews?.includes(n))d44Attach(n);
    if(n?.d44&&d44Small(n)){const i=state.dailyNews.indexOf(n);if(i>=0)state.dailyNews.splice(i,1);
      const T=d44Teams(n.d44);t42S().wk.push({type:'draw',d:state.today,comp:d44Base((n.subj??'').split(':')[0]),what:String(n.subj??'').split(': ').slice(1).join(': ').replace(/^./,c=>c.toUpperCase()),ctry:clubs[T[0]]?.country,n:T.length});}
  }catch(e){console.error(e);}
  return n;
})(pushNews);
// selecionador de uma seleção que não é a do país do clube: também recebe a notícia do sorteio
nt92NewsStart=(prev=>function(E){prev(E);try{const c=d44MySel();if(c&&E?.teams?.includes(c)&&!D44NT.has(E.id)){const to=nt92Fd(nt92Last(E)),grp=E.G.length>1?E.G.map((g,i)=>'Grupo '+'AB'[i]+': '+g.join(', ')).join('. '):'Jogam '+E.teams.join(', ');
  pushNews({kind:'nt91',mine:true,team:state.team,text:nt92O(E).toUpperCase()+' '+NT92_C[E.k].n+' '+E.y+' joga-se em '+E.venue+' de '+nt92Fd(E.d0)+' a '+to+'. '+grp+'.'});}}catch(e){console.error(e);}})(nt92NewsStart);
// ---- calendário da época (1A) ----
function d44CalCheck(){
  if(!state||titleOpen||state.match||!state.coachProfileDone||state.unemployed||!clubs[state.team])return;
  const S=d44S();if(S.cal===state.year)return;
  if(state.today<Date.UTC(state.year,8,3))return;   // provas da época já marcadas (Mundial, Continental Cup…)
  S.cal=state.year;
  try{if(ixSeasonStarted())return;}catch{}
  const me=state.team,L=[];
  for(const f of teamCalendar(me)){if(!f||f.friendly||Number.isInteger(f.a))continue;let d=null;try{d=fixtureDay(f);}catch{}if(d==null||d<state.today)continue;L.push({f,d});}
  if(!L.length)return;
  L.sort((x,y)=>x.d-y.d);
  const first=[],seen=new Set();
  for(const {f,d} of L){const b=d44Base(f.label);if(seen.has(b))continue;seen.add(b);first.push([b,d,f.home,f.away,f.stage??(Number.isInteger(f.round)?'Jornada '+f.round:'')]);}
  const has=b=>first.some(x=>x[0]===b);
  try{const M=state.mw82;if(M?.y===state.year&&M.ids?.includes(me)&&!has('Mundial de Clubes')){const d=it59D(IT59_ML.mwa.D[0],{y:state.year});if(d>=state.today)first.push(['Mundial de Clubes',d,null,null,'Fase de grupos · sorteio a '+d44Dd(d-12*DAY)]);}}catch{}
  try{const pc=state.portugueseCup;if(pc?.national?.includes(me)&&!has('Taça de Portugal')){const por=LD53.find(c=>c.k==='por'),d=Date.parse(por.d[2]+'T00:00:00Z')+ld52Shift(state.year);if(d>=state.today)first.push(['Taça de Portugal',d,null,null,'32 avos de final · adversário por sortear']);}}catch{}
  first.sort((a,b)=>a[1]-b[1]);
  const lg=d44Grp(me),lab=leagues[lg];
  let top=[];try{top=(state.groups[lg]??[]).filter(t=>t!==me).sort((x,y)=>(clubBase(y)??0)-(clubBase(x)??0)).slice(0,3);}catch{}
  const big=L.filter(({f})=>f.label===lab&&(top.includes(f.home===me?f.away:f.home)||frRival(me,f.home===me?f.away:f.home))).slice(0,8).map(({f,d})=>[d,f.home,f.away]);
  const pause=[];
  try{for(const [k,y] of nt92Plan(state.year)){if(k!=='wm'&&k!=='eu')continue;const P=nt95Plan(k,y);if(!P?.d0)continue;pause.push([P.d0,P.d0+Math.max(...P.sd)*NT92_D,NT92_C[k].n+' de seleções'+(P.venue?' em '+P.venue:'')]);}}catch{}
  try{const ds=L.map(x=>x.d);for(let i=1;i<ds.length;i++){const a=new Date(ds[i-1]),gap=(ds[i]-ds[i-1])/DAY;if(gap>=10&&(a.getUTCMonth()===11||a.getUTCMonth()===0)){pause.push([ds[i-1]+DAY,ds[i]-DAY,'Natal e Ano Novo']);break;}}}catch{}
  const f0=first[0],opp=f0[2]==null?null:f0[2]===me?f0[3]:f0[2];
  pushNews({kind:'club',mine:true,team:me,d44:{t:'cal',y:state.year,first,big,pause},
    subj:'Calendário '+state.year+'/'+String(state.year+1).slice(-2)+' '+jrDo(me)+': '+d44Pl(first.length,'prova','provas')+', a primeira começa a '+d44Dd(f0[1]),
    text:'O primeiro jogo oficial é a '+d44Dd(f0[1])+(opp!=null?', com '+jrO(opp):'')+', '+(/^(Taça|Supertaça|Copa|Coppa|Coupe|Elite)/.test(f0[0])?'na ':'no ')+f0[0]+'.'});
}
moodDay=(prev=>function(day){prev(day);try{d44PcCheck();}catch(e){console.error(e);}try{d44CalCheck();}catch(e){console.error(e);}})(moodDay);
finishRound=(prev=>function(...a){const r=prev(...a);try{d44PcCheck();}catch(e){console.error(e);}return r;})(finishRound);
// ---- desenho ----
function d44C(id,sz=22){return clubs[id]?crestBadge(id,sz)+' <span>'+esc(club(id))+'</span>':'<span>—</span>';}
function d44F(c){return flagIcon(c)+' <span>'+esc(c)+'</span>';}
function d44Ban(k,h,p,d0,img){
  let cd='';if(d0!=null){const n=Math.round((d0-state.today)/DAY);if(n>=0)cd='<div class="d44-cd"><b>'+(n===0?'Hoje':n)+'</b>'+(n===0?'':'<small>'+(n===1?'dia':'dias')+'</small>')+'</div>';}
  return '<div class="d44-ban">'+(img??'')+'<div class="d44-k">'+esc(k)+'</div><h4>'+esc(h)+'</h4>'+(p?'<p>'+esc(p)+'</p>':'')+cd+'</div>';
}
function d44Tl(items){
  if(!items.length)return '';const now=items.findIndex(x=>(x.b??x.a)>=state.today);
  return '<div class="d44-tl">'+items.slice(0,6).map((x,i)=>'<div'+(i===now?' class="now"':'')+'><small>'+esc(x.n)+'</small><b>'+d44Rg(x.a,x.b)+'</b></div>').join('')+'</div>';
}
function d44Odds(ids,nat){
  try{if(ids.length<4)return '';
    const str=ids.map(t=>nat?nt92Str(t):squadStrength(t)),p=od46Probs(str,.9);
    const T=ids.map((t,i)=>({t,p:p[i]})).sort((a,b)=>b.p-a.p).slice(0,4);
    const bk=nat?(OD46_BK[countries[clubs[state.team]?.country]]??'Betclic'):od46Book(ids);
    return '<p class="d44-lab">Favoritos ('+esc(bk)+')</p><div class="d44-odds">'+T.map(x=>'<div><span>'+(nat?d44F(x.t):d44C(x.t))+'</span><b>'+od46Fmt(1/(x.p*1.12))+'</b></div>').join('')+'</div>';
  }catch(e){console.error(e);return '';}
}
function d44Last(a,b){
  try{const g=[...gsAll()].reverse().find(x=>Number.isInteger(x.a)&&Number.isInteger(x.b)&&((x.home===a&&x.away===b)||(x.home===b&&x.away===a)));
    if(!g)return '';const et=g.extraTime??[0,0];
    return '<p class="d44-last">Último encontro: '+esc(club(g.home))+' '+(g.a+(et[0]??0))+'–'+(g.b+(et[1]??0))+' '+esc(club(g.away))+(g.label?' · '+esc(d44Base(g.label)):'')+(g.extraTime?' (prolongamento)':'')+(g.penalties?' (penáltis)':'')+'.</p>';}catch{return '';}
}
function d44Sub(id){const g=d44Grp(id);return g>=0?(leagues[g]??''):'';}
function d44Mine(f,day){
  if(!f)return '';const me=state.team,home=f.home,away=f.away;
  let v=null;try{v=gameVenue(f);}catch{}
  const n=day!=null?Math.round((day-state.today)/DAY):null;
  return '<div class="d44-mine"><div class="c">'+crestBadge(home,64)+'<b>'+esc(club(home))+'</b><small>'+esc(d44Sub(home))+'</small></div>'+
    '<div class="mid"><div class="x">×</div>'+(day!=null?'<small>'+esc(d44Wd(day))+'</small>':'')+(v?.name?'<small>'+esc(v.name)+(f.neutral?' · campo neutro':home===me?' · em casa':' · fora')+'</small>':'')+
    (n!=null&&n>0?'<em>'+(n===1?'falta 1 dia':'faltam '+n+' dias')+'</em>':'')+'</div>'+
    '<div class="c">'+crestBadge(away,64)+'<b>'+esc(club(away))+'</b><small>'+esc(d44Sub(away))+'</small></div></div>'+d44Last(home,away);
}
function d44Box(title,side,body){return '<div class="d44-box"><h5><b>'+esc(title)+'</b>'+(side?' <span>'+esc(side)+'</span>':'')+'</h5>'+body+'</div>';}
// provas do motor IT59
function d44ItDates(k,o){
  if(IT59_ML[k]){const D=IT59_ML[k].D??[];return D.length?[{n:'Fase de grupos',a:it59D(D[0],o),b:it59D(D.at(-1),o),g:1}]:[];}
  return (IT59_S[k]??[]).map(s=>{const D=s.DS??s.D??[];return D.length?{n:s.name,a:it59D(D[0],o),b:it59D(D.at(-1),o)}:null;}).filter(Boolean);
}
function d44Chips(k,id,o){
  const c=[];if(id===state.team)c.push(['O teu clube','']);
  try{if(/^mw/.test(k)&&state.mw82?.ids){const i=state.mw82.ids.indexOf(id),N=['Campeão europeu','Finalista europeu','Pan-Americano','Pan-Americano','Campeão do Japão','Detentor','Convidado','Convidado'],C=['b','b','g','g','g','','d','d'];
    if(i>=0&&N[i])c.push([N[i],C[i]]);if(state.mw82.host===id)c.push(['Anfitrião','d']);}}catch{}
  if(o?.holder44===id)c.push(['Detentor','']);
  return c.map(([t,cl])=>'<span class="d44-chip'+(cl?' '+cl:'')+'">'+t+'</span>').join('');
}
function d44It(n,D){
  const evs=d44Evs(D);
  if(!evs.length)return '';
  const k0=evs[0].k,o0=evs[0].o,base=d44Base(IT59_LBL[k0]),me=state.team;
  let holder=null;try{holder=jrHolder(base);}catch{}
  for(const e of evs)e.o.holder44=holder;
  // datas das fases (prova inteira)
  const fam=Object.keys(IT59_LBL).filter(x=>d44Base(IT59_LBL[x])===base&&(IT59_S[x]||IT59_ML[x]));
  const items=[];let grp=null;
  for(const x of fam){const ox=state.it59?.[x]?.y===D.y?state.it59[x]:o0;for(const it of d44ItDates(x,ox)){if(it.g){if(!grp){grp={...it};items.push(grp);}else{grp.a=Math.min(grp.a,it.a);grp.b=Math.max(grp.b,it.b);}}else if(!items.some(y=>y.n===it.n))items.push(it);}}
  for(let i=items.length-1;i>=0;i--)if(/lugar|5\.º|7\.º/.test(items[i].n))items.splice(i,1);
  items.sort((a,b)=>a.a-b.a);
  // primeiro jogo destes sorteios
  const firstF=[];
  for(const e of evs){if(e.st<0)firstF.push(...it59MLFix(e.k,e.o,0));else for(const s of e.o.st[e.st]??[]){const f=it59Next(e.k,s);if(f)firstF.push(f);}}
  const days=firstF.map(f=>it59FixDay(f)).filter(x=>x!=null),d0=days.length?Math.min(...days):null;
  const neutral=firstF.length&&firstF.every(f=>f.neutral);
  let v=null;if(neutral){try{v=gameVenue(firstF[0]);}catch{}}
  const T=d44Teams(D),C=new Set(T.map(t=>clubs[t]?.country)),intl=C.size>1;
  const last=items.length?Math.max(...items.map(x=>x.b??x.a)):null;
  const sp=evs[0].st>=0?IT59_S[k0]?.[evs[0].st]:null;
  const fmt=sp?(sp.t==='agg'?'a duas mãos':sp.t==='bo'?'à melhor de '+(sp.H?.length??3):'num só jogo'):'';
  let host='';try{if(/^mw/.test(k0)&&state.mw82?.host!=null)host=' · organiza '+jrO(state.mw82.host);}catch{}
  const ban=neutral&&v?.city?d44Ban(base+' '+D.y,v.city+' · '+(v.name??''),d44Rg(d0,last)+host+' · '+T.length+(intl?' clubes de '+C.size+' países':' clubes'),d0,clubs[state.mw82?.host]&&/^mw/.test(k0)?'<span class="d44-bg">'+crestBadge(state.mw82.host,120)+'</span>':'')
    :d44Ban(base+' '+D.y+'/'+String(D.y+1).slice(-2),sp?sp.name+' · '+fmt:'Fase de grupos','Primeiro jogo a '+d44Dd(d0)+' · '+T.length+' clubes',d0,'');
  let h=ban+d44Tl(items);
  const flag=id=>intl&&clubs[id]?' '+flagIcon(countries[clubs[id].country]):'';
  const ml=evs.filter(e=>e.st<0),ko=evs.filter(e=>e.st>=0);
  // o teu jogo (eliminatórias)
  for(const e of ko){const s=(e.o.st[e.st]??[]).find(x=>x.a===me||x.b===me);if(s){const f=it59Next(e.k,s);h+=d44Mine(f,f?it59FixDay(f):null);}}
  if(ml.length){
    h+='<div class="d44-grp">'+ml.map(e=>{const g=(IT59_LBL[e.k]??'').split(' · ')[1]??'Grupo';
      return d44Box(g,'','<table>'+(e.o.order??e.o.teams).map(id=>'<tr'+(id===me?' class="me"':'')+'><td>'+d44C(id)+flag(id)+d44Chips(e.k,id,e.o)+'</td></tr>').join('')+'</table>');}).join('')+'</div>';
    const mine=ml.find(e=>e.o.teams.includes(me));
    if(mine){const rows=[];for(let r=0;r<(mine.o.rounds?.length??0);r++){const f=it59MLFix(mine.k,mine.o,r).find(x=>x.home===me||x.away===me);if(f)rows.push('<tr><td class="d44-dt">'+d44Dd(it59FixDay(f))+'</td><td>Jornada '+(r+1)+'</td><td>'+d44C(f.home)+' × '+d44C(f.away)+'</td></tr>');}
      const top=IT59_ML[mine.k]?.top;
      if(rows.length)h+=d44Box('O teu caminho','','<table>'+rows.join('')+(top?'<tr><td colspan="3" class="d44-mut">A seguir, se ficares nos '+top+' primeiros: '+esc(items.find(x=>!x.g&&x.a>Math.max(...days))?.n??'fase seguinte')+'.</td></tr>':'')+'</table>');}
    else{const op=ml.flatMap(e=>it59MLFix(e.k,e.o,0)).slice(0,4);
      if(op.length)h+='<p class="d44-lab">Jogos de abertura · '+d44Dd(d0)+'</p><div class="d44-ops">'+op.map(f=>'<div>'+d44C(f.home)+'<i>×</i>'+d44C(f.away)+'</div>').join('')+'</div>';}
  }
  if(ko.length){
    const po=/play-?o/i.test(base);
    for(const e of ko){const sp2=IT59_S[e.k][e.st],D2=sp2.DS??sp2.D??[];
      const pos=id=>{const i=(e.o.seeds??[]).indexOf(id);return po&&i>=0?'<i class="d44-pos">'+(i+1)+'.º</i>':'';};
      h+=d44Box(sp2.name,D2.length?d44Rg(it59D(D2[0],e.o),it59D(D2.at(-1),e.o))+(po?'':' · o 1.º nomeado joga em casa'):'','<div class="d44-pairs">'+(e.o.st[e.st]??[]).map(s=>{const f=it59Next(e.k,s)??{home:s.a,away:s.b};
        return '<div'+(s.a===me||s.b===me?' class="me"':'')+'><span>'+pos(f.home)+d44C(f.home)+flag(f.home)+d44Div44(f.home,intl)+'</span><i>×</i><span>'+pos(f.away)+d44C(f.away)+flag(f.away)+d44Div44(f.away,intl)+'</span></div>';}).join('')+'</div>');}
  }
  if(ml.length||evs[0].st===0)h+=d44Odds(T,false);
  return '<div class="d44">'+h+'</div>';
}
function d44Div44(id,intl){if(intl)return '';const d=d44Div(id);return d>1?'<span class="d44-chip d">'+d+'.ª</span>':'';}
// play-offs do Placard e da OK Liga
function d44Po(n,D){
  const o=D.lab===PO54?state.po54:state.pl55?.[D.lab];if(!o||o.y!==D.y)return '';
  const pc=(typeof PL55!=='undefined'?PL55:[]).find(c=>c.label===D.lab),W=D.lab===PO54?PO54_W:pc?.W??[2,3,3];
  const day=(st,g)=>{try{const f={label:D.lab,round:(st+1)*10+g};return D.lab===PO54?po54Day(f):pl55Day(f);}catch{return null;}};
  const items=PO54_ST.map((nm,st)=>({n:nm+' · melhor de '+(W[st]*2-1),a:day(st,1),b:day(st,W[st]*2-1)})).filter(x=>x.a!=null);
  const me=state.team,d0=day(0,1);
  let h=d44Ban(D.lab+' '+D.y+'/'+String(D.y+1).slice(-2),PO54_ST[0]+' · à melhor de '+(W[0]*2-1),'Jogos 1 e 3 em casa do mais bem classificado · começa a '+d44Dd(d0),d0,'')+d44Tl(items);
  const ds=[1,2,3].map(g=>d44Dd(day(0,g))).filter(Boolean).join(' · ');
  h+='<div class="d44-br">'+o.st[0].map(s=>'<div class="s'+(s.a===me||s.b===me?' me':'')+'"><div><i>'+s.sa+'.º</i>'+d44C(s.a)+'</div><div><i>'+s.sb+'.º</i>'+d44C(s.b)+'</div><small>'+ds+(s.a===me?' · 1.º jogo em casa':s.b===me?' · 1.º jogo fora':'')+'</small></div>').join('')+'</div>';
  return '<div class="d44">'+h+'</div>';
}
// Taça de Portugal
const D44_POR=['1.ª eliminatória regional','2.ª eliminatória regional','32 avos de final','16 avos de final','Oitavos de final','Quartos de final','Final Four','Final Four'];
function d44Pc(n,D){
  const pc=state.portugueseCup;if(!pc?.schedule||D.y!==state.year)return '';
  const fx=pc.schedule.filter(f=>f.stage===D.stage);if(!fx.length)return '';
  const me=state.team,mf=fx.find(f=>f.home===me||f.away===me),d0=ld53Day(fx[0]);
  const por=LD53.find(c=>c.k==='por'),items=[];
  try{por.d.forEach((d,i)=>{const t=Date.parse(d+'T00:00:00Z')+ld52Shift(state.year),nm=D44_POR[i]??'';const it=items.find(x=>x.n===nm);if(it)it.b=t;else items.push({n:nm,a:t,b:t});});}catch{}
  const now=items.findIndex(x=>(x.b??x.a)>=(d0??state.today));
  const stName=D.stage.split(' · ').at(-1);
  let h=d44Ban('Taça de Portugal '+state.year+'/'+String(state.year+1).slice(-2),stName,d44Pl(fx.length,'jogo','jogos')+' · '+d44Wd(d0)+' · o 1.º nomeado joga em casa',d0,'');
  if(mf)h+=d44Mine(mf,ld53Day(mf));
  h+=d44Tl(items.slice(Math.max(0,now)));
  // destaques
  const hl=[];
  const both=fx.filter(f=>d44Div(f.home)===1&&d44Div(f.away)===1).sort((a,b)=>(clubBase(b.home)+clubBase(b.away))-(clubBase(a.home)+clubBase(a.away)))[0];
  if(both)hl.push(['Jogo grande',esc(club(both.home))+' × '+esc(club(both.away))+', dois da 1.ª divisão']);
  const up=fx.filter(f=>f!==mf&&d44Div(f.home)>d44Div(f.away)&&d44Div(f.away)>0).sort((a,b)=>(d44Div(b.home)-d44Div(b.away))-(d44Div(a.home)-d44Div(a.away))||clubBase(b.away)-clubBase(a.away))[0];
  if(up)hl.push(['Pode haver surpresa',esc(club(up.home))+' ('+d44Div(up.home)+'.ª) recebe '+esc(jrO(up.away))]);
  const der=fx.find(f=>{try{return frRival(f.home,f.away);}catch{return false;}});
  if(der)hl.push(['Dérbi',esc(club(der.home))+' × '+esc(club(der.away))]);
  if(hl.length)h+='<div class="d44-hl">'+hl.map(([a,b])=>'<div><small>'+a+'</small>'+b+'</div>').join('')+'</div>';
  h+=d44Box(stName+(d0?' · '+d44Dd(d0):''),'o 1.º nomeado joga em casa','<div class="d44-pairs">'+fx.map(f=>'<div'+(f===mf?' class="me"':'')+'><span>'+d44C(f.home)+d44Div44(f.home)+'</span><i>×</i><span>'+d44C(f.away)+d44Div44(f.away)+'</span></div>').join('')+'</div>');
  return '<div class="d44">'+h+'</div>';
}
// seleções
function d44NtHtml(n,D){
  const E=state.nt92?.e?.[D.id];if(!E)return '';
  const name=NT92_C[E.k].n;
  const tit=c=>{try{return nt606Data(c).find(m=>m.label===name)?.w.length||0;}catch{return 0;}};
  let holder=null,hy=0;for(const c of E.teams){try{const m=nt606Data(c).find(x=>x.label===name);for(const y of m?.w??[]){const v=parseInt(y);if(v>hy){hy=v;holder=c;}}}catch{}}
  const sel=d44MySel(),myc=sel&&E.teams.includes(sel)?sel:countries[clubs[state.team]?.country];
  const last=nt92Last(E);
  let h=d44Ban(name+' '+E.y,E.venue+(E.host&&E.host!==E.venue?' · '+E.host:''),d44Rg(E.d0,last)+' · '+E.teams.length+' seleções'+(E.G.length>1?' em '+E.G.length+' grupos':''),E.d0,'');
  const steps=nt92Steps(E),items=[];
  const PHN={g:'Fase de grupos',qf:'Quartos de final',sf:'Meias-finais',fin:'Final',f:'Final'};
  steps.forEach((ph,i)=>{if(!PHN[ph])return;const t=E.d0+E.sd[i]*NT92_D,nm=PHN[ph],it=items.find(x=>x.n===nm);if(it)it.b=t;else items.push({n:nm,a:t,b:t});});
  h+=d44Tl(items);
  h+='<div class="d44-grp">'+E.G.map((g,gi)=>d44Box(E.G.length>1?'Grupo '+'AB'[gi]:'Fase de grupos','Títulos','<table>'+g.map(c=>'<tr'+(c===myc?' class="me"':'')+'><td>'+d44F(c)+(c===holder?'<span class="d44-chip">Detentor</span>':'')+(c===sel?'<span class="d44-chip">A tua seleção</span>':'')+'</td><td class="n">'+(tit(c)||'—')+'</td></tr>').join('')+'</table>')).join('')+'</div>';
  const op=(E.fx??[]).filter(f=>f.ph==='g'&&f.d===E.d0);
  if(op.length)h+='<p class="d44-lab">Jogos de abertura · '+d44Dd(E.d0)+'</p><div class="d44-ops">'+op.map(f=>'<div>'+d44F(f.h)+'<i>×</i>'+d44F(f.a)+'</div>').join('')+'</div>';
  h+=d44Odds(E.teams,true);
  // o teu caminho (selecionador)
  if(sel&&E.teams.includes(sel)){
    const mf=(E.fx??[]).filter(f=>f.h===sel||f.a===sel).sort((a,b)=>a.d-b.d);
    if(mf.length)h+=d44Box('O teu caminho','','<table>'+mf.map(f=>'<tr><td class="d44-dt">'+d44Dd(f.d)+'</td><td>'+esc(f.ph==='g'?'Fase de grupos':(NT92_PH[f.ph]??''))+'</td><td>'+d44F(f.h)+' × '+d44F(f.a)+'</td></tr>').join('')+'</table>');
    if(clubs[state.team]&&!state.unemployed){try{
      const cl=teamCalendar(state.team).filter(f=>!f.friendly&&!Number.isInteger(f.a)).map(f=>({f,d:fixtureDay(f)})).filter(x=>x.d!=null&&x.d>=E.d0-NT92_D&&x.d<=last);
      if(cl.length)h+=d44Box('Jogos '+jrDo(state.team)+' que falhas','orientados pelo adjunto','<table>'+cl.map(({f,d})=>'<tr><td class="d44-dt">'+d44Dd(d)+'</td><td>'+esc(d44Base(f.label))+'</td><td>'+d44C(f.home)+' × '+d44C(f.away)+'</td></tr>').join('')+'</table>');}catch{}}
  }
  // jogadores do teu clube
  if(clubs[state.team]&&!state.unemployed){try{const fam=owningClub(state.team),rows=[];
    for(const c of E.teams){const l=(E.ro?.[c]??[]).filter(x=>Number.isInteger(x.id)&&clubs[state.players[x.id]?.team]&&owningClub(state.players[x.id].team)===fam);if(l.length)rows.push([c,l]);}
    const tot=rows.reduce((s,r)=>s+r[1].length,0);
    if(tot)h+=d44Box('Jogadores convocados '+jrDo(state.team),String(tot),'<table>'+rows.map(([c,l])=>'<tr><td>'+d44F(c)+'</td><td>'+l.map(x=>{const p=state.players[x.id];return p?playerLink(p):esc(x.name);}).join(', ')+'</td></tr>').join('')+'</table>');}catch{}}
  return '<div class="d44">'+h+'</div>';
}
function d44Vs(ho,aw){const me=state.team,op=ho===me?aw:ho;return d44C(op)+' <small class="d44-mut">'+(ho===me?'em casa':'fora')+'</small>';}
// calendário da época
function d44CalHtml(n,D){
  const me=state.team;const f0=D.first[0];
  let h=d44Ban('Época '+D.y+'/'+String(D.y+1).slice(-2),club(me)+' · '+d44Pl(D.first.length,'prova','provas'),'Primeiro jogo oficial a '+d44Dd(f0[1])+', '+(/^(Taça|Supertaça|Copa|Coppa|Coupe|Elite)/.test(f0[0])?'na ':'no ')+f0[0],f0[1],'<span class="d44-bg">'+crestBadge(me,120)+'</span>');
  h+='<div class="d44-grp">'+d44Box('Primeiro jogo de cada prova','','<table>'+D.first.map(([b,d,ho,aw,st])=>'<tr><td class="d44-dt">'+d44Dd(d)+'</td><td>'+esc(b)+(st?'<br><small class="d44-mut">'+esc(st)+'</small>':'')+'</td><td>'+(ho==null?'<span class="d44-mut">Por sortear</span>':d44Vs(ho,aw))+'</td></tr>').join('')+'</table>')+
    (D.big.length?d44Box('Jogos grandes do campeonato','','<table>'+D.big.map(([d,ho,aw])=>'<tr><td class="d44-dt">'+d44Dd(d)+'</td><td>'+d44Vs(ho,aw)+'</td></tr>').join('')+'</table>'):'')+'</div>';
  if(D.pause.length)h+=d44Box('Pausas','','<table>'+D.pause.map(([a,b,t])=>'<tr><td class="d44-dt">'+d44Rg(a,b)+'</td><td>'+esc(t)+'</td></tr>').join('')+'</table>');
  return '<div class="d44">'+h+'</div>';
}
function d44Html(n){
  const D=n.d44;if(!D)return '';
  try{if(D.t==='it')return d44It(n,D);if(D.t==='nt')return d44NtHtml(n,D);if(D.t==='po')return d44Po(n,D);if(D.t==='pc')return d44Pc(n,D);if(D.t==='cal')return d44CalHtml(n,D);}catch(e){console.error(e);}
  return '';
}
ibCard=(prev=>function(n){
  try{if(n?.d44){const h=d44Html(n);if(h)return h+prev(n);}}catch(e){console.error(e);}
  return prev(n);
})(ibCard);
renderView=(prev=>function(){
  prev();
  try{for(const el of document.querySelectorAll('#app .ib-body .d44')){const body=el.closest('.ib-body');if(body&&body.firstElementChild!==el)body.prepend(el);}}catch(e){console.error(e);}
})(renderView);
// resumo de segunda-feira: títulos e sorteios (2A)
function t42Week(day){
  const S=t42S();if(!S.wk.length)return;
  const L=S.wk.splice(0),nt=L.filter(r=>r.type!=='draw'),nd=L.length-nt.length;
  const top=nt.slice(0,3).map(r=>(r.cid!=null?club(r.cid):countries[r.nat])+' ('+r.comp+')');
  const dr=L.filter(r=>r.type==='draw').slice(0,3).map(r=>r.comp+(countries[r.ctry]?' ('+countries[r.ctry]+')':''));
  const subj=nd&&nt.length?'Pelo mundo: '+d44Pl(nt.length,'título','títulos')+' e '+d44Pl(nd,'sorteio','sorteios')+' esta semana':nd?'Pelo mundo: '+d44Pl(nd,'sorteio','sorteios')+' esta semana':'Campeões pelo mundo: '+(nt.length===1?'um título':nt.length+' títulos')+' esta semana';
  const text=(nt.length?'Os títulos decididos nos últimos dias noutros países e divisões: '+top.join(', ')+(nt.length>3?' e mais '+(nt.length-3)+'.':'.'):'')+
    (nd?(nt.length?' ':'')+'Sorteios e quadros definidos: '+dr.join(', ')+(nd>3?' e mais '+(nd-3)+'.':'.'):'');
  pushNews({kind:'cup',mine:false,t42w:L,subj,text});
}
function t42WeekHtml(n){
  const L=n.t42w??[],T=L.filter(r=>r.type!=='draw'),D=L.filter(r=>r.type==='draw');
  const dt=d=>d?new Date(d).toLocaleDateString('pt-PT',{day:'2-digit',month:'2-digit',timeZone:'UTC'}):'';
  let h='';
  if(T.length)h+=(D.length?'<p class="d44-lab">Campeões</p>':'')+'<table class="fx-table"><thead><tr><th>Prova</th><th>Campeão</th><th>País</th><th>Final</th><th>Data</th></tr></thead><tbody>'+
    T.map(r=>{const c=r.cid!=null&&clubs[r.cid];return '<tr><td>'+esc(r.comp)+'</td><td>'+(c?crestBadge(r.cid,22)+' <button class="plink" data-act="club" data-id="'+r.cid+'">'+esc(club(r.cid))+'</button>':esc(countries[r.nat]??''))+'</td><td>'+(c?flagIcon(countries[clubs[r.cid].country])+' '+esc(countries[clubs[r.cid].country]??''):'')+'</td><td>'+(r.score?esc(r.score)+(r.opp!=null&&clubs[r.opp]?' · '+esc(club(r.opp)):''):'—')+'</td><td>'+dt(r.d)+'</td></tr>';}).join('')+'</tbody></table>';
  if(D.length)h+=(T.length?'<p class="d44-lab" style="margin-top:12px">Sorteios</p>':'')+'<table class="fx-table"><thead><tr><th>Prova</th><th>País</th><th>O que ficou definido</th><th>Data</th></tr></thead><tbody>'+
    D.map(r=>'<tr><td>'+esc(r.comp)+'</td><td>'+(countries[r.ctry]?flagIcon(countries[r.ctry])+' '+esc(countries[r.ctry]):'')+'</td><td>'+esc(r.what||'Sorteio')+(r.n?' · '+r.n+' clubes':'')+'</td><td>'+dt(r.d)+'</td></tr>').join('')+'</tbody></table>';
  return '<div class="t42-wk">'+h+'</div>';
}
"""

CSS = r"""
/* V6.44 · sorteios e calendários */
#app .ib-wrap .ib-read{overflow-y:auto}
.ib-body .d44{margin:0 0 12px}
.ib-body .d44-ban{position:relative;border-radius:12px;overflow:hidden;padding:16px 120px 16px 18px;margin-bottom:12px;background:linear-gradient(120deg,#1b2540,#0e1320 55%,#2a1f0b);border:1px solid #ffd56e44}
.ib-body .d44-k{font-size:.7rem;letter-spacing:.1em;color:#ffd56e;font-weight:800;text-transform:uppercase}
.ib-body .d44-ban h4{margin:4px 0 2px;font-size:1.4rem;text-transform:uppercase;letter-spacing:.02em}
.ib-body .d44-ban p{margin:0;color:#c8cfdc}
.ib-body .d44-cd{position:absolute;right:18px;top:50%;transform:translateY(-50%);text-align:center;background:#0b0f17cc;border:1px solid #ffd56e55;border-radius:10px;padding:8px 14px;min-width:58px}
.ib-body .d44-cd b{display:block;font-size:1.6rem;color:#ffd56e;line-height:1}.ib-body .d44-cd small{color:#aab3c5;font-size:.66rem;text-transform:uppercase;letter-spacing:.06em}
.ib-body .d44-bg{position:absolute;right:110px;top:50%;transform:translateY(-50%);opacity:.14;pointer-events:none}
.ib-body .d44-tl{display:flex;margin:0 0 12px;border:1px solid #ffffff14;border-radius:10px;overflow:hidden}
.ib-body .d44-tl>div{flex:1;padding:6px 10px;background:#0e1320;border-right:1px solid #ffffff10}.ib-body .d44-tl>div:last-child{border-right:0}
.ib-body .d44-tl small{display:block;color:#8a93a6;font-size:.64rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700}
.ib-body .d44-tl b{font-size:.88rem}.ib-body .d44-tl .now{background:#ffd56e1a}.ib-body .d44-tl .now small{color:#ffd56e}
.ib-body .d44-grp{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:10px;margin-bottom:10px}
.ib-body .d44-grp>.d44-box{margin:0}
.ib-body .d44-box{background:#0e1320;border:1px solid #ffffff14;border-radius:10px;overflow:hidden;margin-bottom:10px}
.ib-body .d44-box h5{margin:0;padding:7px 12px;background:#ffffff08;font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;display:flex;justify-content:space-between;gap:10px}
.ib-body .d44-box h5 b{font-weight:inherit}
.ib-body .d44-box h5>span{color:#8a93a6;font-weight:600;text-transform:none;letter-spacing:0}
.ib-body .d44-box table{width:100%;border-collapse:collapse}
.ib-body .d44-box td{padding:6px 12px;border-bottom:1px solid #ffffff0c;vertical-align:middle}
.ib-body .d44-box td.n{text-align:right;font-variant-numeric:tabular-nums}
.ib-body .d44-box tr.me td{background:#ffd56e12;font-weight:700}
.ib-body .d44-dt{color:#ffd56e;font-weight:700;white-space:nowrap;width:1%}
.ib-body .d44-mut{color:#8a93a6}
.ib-body .d44-chip{display:inline-block;font-size:.6rem;font-weight:800;letter-spacing:.05em;text-transform:uppercase;padding:2px 7px;border-radius:20px;background:#ffd56e22;color:#ffd56e;margin-left:6px;vertical-align:middle}
.ib-body .d44-chip.g{background:#5fd38d22;color:#5fd38d}.ib-body .d44-chip.b{background:#6aa7ff22;color:#8fbaff}.ib-body .d44-chip.d{background:#ffffff12;color:#aab3c5}
.ib-body .d44-lab{font-size:.68rem;letter-spacing:.08em;text-transform:uppercase;color:#8a93a6;font-weight:800;margin:0 0 6px}
.ib-body .d44-ops{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:8px;margin-bottom:10px}
.ib-body .d44-ops>div{display:flex;align-items:center;justify-content:center;gap:8px;background:#0e1320;border:1px solid #ffffff14;border-radius:10px;padding:8px}
.ib-body .d44-ops i,.ib-body .d44-pairs i{font-style:normal;color:#8a93a6;font-weight:800}
.ib-body .d44-odds{display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap}
.ib-body .d44-odds>div{flex:1;min-width:150px;background:#0e1320;border:1px solid #ffffff12;border-radius:8px;padding:6px 10px;display:flex;justify-content:space-between;align-items:center;gap:6px}
.ib-body .d44-odds b{color:#ffd56e}
.ib-body .d44-mine{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:12px;background:linear-gradient(120deg,#1b2540,#0e1320 60%);border:1px solid #ffd56e55;border-radius:12px;padding:14px;margin-bottom:6px}
.ib-body .d44-mine .c{display:flex;flex-direction:column;align-items:center;gap:5px;text-align:center}
.ib-body .d44-mine .c b{font-size:1.02rem}.ib-body .d44-mine .c small{color:#8a93a6}
.ib-body .d44-mine .mid{text-align:center}.ib-body .d44-mine .x{font-size:1.4rem;color:#ffd56e;font-weight:900}
.ib-body .d44-mine .mid small{display:block;color:#c8cfdc}.ib-body .d44-mine .mid em{display:block;font-style:normal;color:#ffd56e;font-weight:800;margin-top:4px}
.ib-body .d44-last{color:#aab3c5;margin:0 0 10px}
.ib-body .d44-pairs{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:0 14px;padding:4px 10px}
.ib-body .d44-pairs>div{display:grid;grid-template-columns:1fr 18px 1fr;align-items:center;gap:6px;padding:5px 4px;border-bottom:1px solid #ffffff0c}
.ib-body .d44-pairs>div>span:first-child{text-align:right}.ib-body .d44-pairs i{text-align:center}
.ib-body .d44-pairs .me{background:#ffd56e14;border-radius:6px;font-weight:700}
.ib-body .d44-pos{font-style:normal;color:#8a93a6;font-size:.72rem;margin-right:4px}
.ib-body .d44-hl{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px;margin-bottom:10px}
.ib-body .d44-hl>div{background:#0e1320;border:1px solid #ffffff12;border-radius:8px;padding:7px 10px}
.ib-body .d44-hl small{display:block;color:#ffd56e;font-size:.64rem;text-transform:uppercase;letter-spacing:.06em;font-weight:800}
.ib-body .d44-br{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}
.ib-body .d44-br .s{background:#0e1320;border:1px solid #ffffff14;border-radius:10px;padding:8px 12px}
.ib-body .d44-br .s.me{border-color:#ffd56e66;background:#ffd56e10}
.ib-body .d44-br .s>div{display:flex;align-items:center;gap:8px;padding:3px 0}
.ib-body .d44-br .s i{font-style:normal;color:#8a93a6;width:24px;font-size:.74rem}
.ib-body .d44-br .s small{color:#8a93a6;display:block;margin-top:4px;font-size:.72rem}
.ib-body .d44 .flag{width:20px;height:13px;vertical-align:middle}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.44 · sorteios e calendários")
