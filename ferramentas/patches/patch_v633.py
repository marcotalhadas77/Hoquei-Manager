"""V6.33 · Sem clube ao jeito do FM (prévia aprovada `versoes/previa_sem_clube.html`, «Sim para tudo»;
só para quem está sem clube e sem seleção).
- Menu próprio (`u33Nav`): Treinador = Início · Caixa de correio · Centro de emprego · Segurança do emprego ·
  Clubes preferidos; Carreira = Treinador; Mundo = Ligas · Taças · Ranking Clubes.
- Início (`u33Home`): quem és, números (reputação, vagas, com hipótese, convites, preferidos), notícias do teu
  país, vagas com a tua hipótese, treinadores em risco, as tuas candidaturas e o conselho do empresário.
- Segurança do emprego (`u33Safety`): todos os treinadores com lugar, objetivo e situação. Os outros clubes
  passam a ter a escada da direção a meio da época (`sg33Week`, às segundas-feiras, a partir da 5.ª jornada):
  muito abaixo do objetivo (um terço da liga) → voto de confiança → último aviso (4 semanas entre degraus) →
  despedimento (40% por semana enquanto continuar abaixo de metade disso);
  volta a zero quando chega ao objetivo. Treinador contratado há menos de 60 dias fica de fora.
- Clubes preferidos (`state.u33.pf`): ★ em qualquer lista (Início, Segurança do emprego, Centro de emprego,
  Ficha do clube). Mensagem quando o treinador de um preferido sobe na escada, é despedido ou a vaga abre;
  essas mensagens param os dias a correr.
- Caixa de correio com mensagens desde o 1.º dia: boas-vindas do empresário, resumo das vagas às segundas,
  conselho do empresário de 2 em 2 semanas.
"""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


# «Os Corujas»: «Os Corujas convida-te», «dos Corujas», «aos Corujas» (antes «O Os Corujas», «do Os Corujas»)
once("(jrFem(id)?(cap?'A':'a'):(cap?'O':'o'))+' '+club(id)", "(jrPl(id)?(cap?'Os ':'os ')+club(id).slice(3):(jrFem(id)?(cap?'A':'a'):(cap?'O':'o'))+' '+club(id))", "jrO")
once("jrAo=id=>(jrFem(id)?'à ':'ao ')+club(id)", "jrAo=id=>(jrPl(id)?'aos '+club(id).slice(3):(jrFem(id)?'à ':'ao ')+club(id))", "jrAo")
once("(jrFem(id)?'da ':'do ')+club(id)", "(jrPl(id)?'dos '+club(id).slice(3):(jrFem(id)?'da ':'do ')+club(id))", "jrDo")
once("clubVisionPage,ce25View][tabs.indexOf(tab)]()",
     "clubVisionPage,ce25View,u33Home,u33Safety,u33Favs][tabs.indexOf(tab)]()", "vistas")

JS = r"""
// ===== V6.33 · Sem clube ao jeito do FM =====
function jrPl(id){return /^Os /.test(String(club(id)??''));}
tabs.push('Início','Segurança do emprego','Clubes preferidos');
newsKinds.agent=['Empresário','💼'];newsKinds.jobs=['Centro de emprego','📋'];newsKinds.pf33=['Clubes preferidos','★'];
const SG33={c:null,d:'all',r:false};
function u33On(){try{return !!(state&&state.coachProfileDone&&unemp()&&!nt21C());}catch{return false;}}
function u33S(){const S=state.u33??={pf:[],al:{},w:null,ag:0,wk:0};S.pf??=[];S.al??={};return S;}
function u33Ctry(){const u=unemp(),uc=userCoach();if(u?.old!=null&&clubs[u.old])return clubs[u.old].country;return Math.max(0,countries.indexOf(uc?.nationality));}
function u33Days(){const u=unemp();return u?Math.max(0,Math.round((state.today-(u.since??state.today))/DAY)):0;}
function u33Fav(id){return u33S().pf.includes(Number(id));}
function u33Star(id){const on=u33Fav(id);return '<button class="u33-star'+(on?' on':'')+'" data-u33-fav="'+id+'" title="'+(on?'Tirar dos clubes preferidos':'Marcar como clube preferido')+'" aria-pressed="'+on+'">★</button>';}
// ---- situação de cada treinador (lugar face ao objetivo da direção) ----
let SG33T=null;
function sg33Tab(g){SG33T??=new Map();if(!SG33T.has(g)){let rows=[];try{rows=table(g)??[];}catch{}const ranked=[...(state.groups[g]??[])].sort((a,b)=>clubStarValue(b)-clubStarValue(a));SG33T.set(g,{rows,ranked});}return SG33T.get(g);}
function sg33Info(team){
  const g=state.groups.findIndex(x=>x.includes(team));if(g<0)return null;
  const T=sg33Tab(g),i=T.rows.findIndex(r=>r.id===team),row=T.rows[i],size=T.ranked.length,exp=T.ranked.indexOf(team)+1;
  const j=row?.j??0,pos=row&&T.rows.some(r=>(r.j??0)>0)?i+1:null,gap=pos?pos-exp:0,lim=Math.max(2,Math.round(size*.33));
  const c=clubCoach(team);let s=0;
  if(c&&!c.user)s=c.sg33?.s??0;else if(c?.user)s=state.bdLadder?.stage??0;
  let lab,cls;
  if(!c){lab=cvOf(team)?'Sem treinador':'Interino';cls='x';}
  else if(s>=2){lab='Último aviso';cls='u';}
  else if(s===1){lab='Voto de confiança';cls='v';}
  else if(pos&&gap>=1&&j>=3){lab='Abaixo do objetivo';cls='a';}
  else{lab='Seguro';cls='s';}
  return {c,g,pos,exp,size,gap,lim,s,j,lab,cls};
}
function sg33Badge(I){return '<span class="sg33 '+I.cls+'">'+esc(I.lab)+'</span>';}
// ---- escada da direção dos outros clubes, todas as segundas-feiras ----
function sg33Week(day){
  if(state.sg33w===day)return;state.sg33w=day;SG33T=null;
  const S=u33On()?u33S():null;
  for(let g=0;g<state.groups.length;g++){
    const T=sg33Tab(g),size=T.ranked.length;if(size<4)continue;
    const lim=Math.max(2,Math.round(size*.33));
    let dv=1;try{dv=division(g);}catch{}
    T.rows.forEach((row,i)=>{
      const team=row.id,c=clubCoach(team);
      if(!c||c.user||parentOf.has(team)||cvOf(team))return;
      if((c.hiredDay??-1e15)>day-60*DAY)return;
      if(!((row.j??0)>=5))return;
      const gap=i+1-(T.ranked.indexOf(team)+1),L=c.sg33??={s:0,d:0},fav=S&&S.pf.includes(team);
      if(gap<=0){if(L.s>0){L.s=0;L.d=day;if(fav)u33Alert(team,'A direção '+jrDo(team)+' voltou a confiar em '+coachName(c)+': a equipa está no objetivo ('+(i+1)+'.º lugar).',false);}return;}
      if(gap<(L.s>=2?Math.max(1,Math.ceil(lim/2)):lim))return;
      if(L.s<2&&gap>=lim&&day-(L.d??0)>=28*DAY){
        L.s++;L.d=day;
        const t=L.s===1?'A direção '+jrDo(team)+' deu um voto de confiança ao treinador '+coachName(c)+' ('+(i+1)+'.º lugar, objetivo '+(T.ranked.indexOf(team)+1)+'.º).':
          'Último aviso ao treinador '+coachName(c)+' '+jrDo(team)+': mais umas semanas assim e é despedido ('+(i+1)+'.º lugar, objetivo '+(T.ranked.indexOf(team)+1)+'.º).';
        if(fav)u33Alert(team,t,true);else if(dv===1)cvNews(team,t);
        return;
      }
      if(L.s>=2&&day-(L.d??0)>=28*DAY&&Math.random()<.4){
        closeStint(c,'Despedido');c.sg33=null;c.rep=Math.max(0,c.rep-RP68.fired);cvOpen(team,'despedimento');
        const t=club(team)+' despediu o treinador '+coachName(c)+' depois do último aviso ('+(i+1)+'.º lugar, abaixo do objetivo). O adjunto fica como interino enquanto o clube procura treinador.';
        if(fav){S.al[team+'v']=state.today;u33Alert(team,t+' A vaga está aberta no Centro de emprego.',true);}else cvNews(team,t);
      }
    });
  }
  SG33T=null;
}
advanceSeason=(prev=>function(...a){const r=prev(...a);try{for(const c of state?.coaches??[])c.sg33=null;}catch(e){console.error(e);}return r;})(advanceSeason);
// ---- mensagens ----
function u33Alert(team,text,stop){pushNews({kind:'pf33',mine:false,team,text,u33:stop?1:0});}
function u33Rows(){let R=[];try{R=ce25Rows().filter(r=>r.kind==='club');}catch{}return R;}
function u33Advice(){
  const uc=userCoach(),rep=Math.round(uc?.rep??0),R=u33Rows(),off=(()=>{try{return ce25Offers().length;}catch{return 0;}})();
  if(off)return 'Tens '+(off===1?'um convite':off+' convites')+' por responder. Aceita a entrevista e prepara bem as respostas: é aí que se decide.';
  const ab=R.find(r=>r.ch[0]==='a'||r.ch[0]==='b');
  if(ab)return jrO(ab.team,true)+' ('+(ab.comp??'')+') anda à procura de treinador e a tua reputação chega. Candidata-te no Centro de emprego antes que escolham outro.';
  const c=R.find(r=>r.ch[0]==='c');
  if(c)return 'Há '+R.filter(r=>r.ch[0]==='c').length+' vaga(s) em que só entras se te candidatares. Eu começava pel'+(jrO(c.team).startsWith('a ')?'a ':'o ')+club(c.team)+'.';
  SG33T=null;const risk=u33Risk(1)[0];
  if(rep<20)return 'Com reputação '+rep+', começa por um clube da 2.ª ou da 3.ª Divisão do teu país. Marca clubes nos Clubes preferidos para saberes logo quando o treinador fica em risco.'+(risk?' Fica de olho '+(jrO(risk.team).startsWith('a ')?'na ':'no ')+club(risk.team)+': '+risk.I.lab.toLowerCase()+'.':'');
  return 'Neste momento não há vagas ao teu alcance.'+(risk?' O treinador '+jrDo(risk.team)+' está com '+risk.I.lab.toLowerCase()+': se cair, a vaga pode ser tua.':' Os clubes costumam mexer quando as coisas correm mal; eu aviso-te.');
}
function u33Mail(day){
  if(!u33On())return;
  const S=u33S(),u=unemp(),uc=userCoach(),rep=Math.round(uc?.rep??0),R=u33Rows(),ok=R.filter(r=>r.ch[0]!=='x').length;
  if(S.w!==u.since){
    S.w=u.since;S.ag=state.today;S.wk=state.today;
    const how=u.start23?'Começas a carreira sem clube.':'Saíste '+jrDo(u.old??state.team)+' e estás sem clube.';
    pushNews({kind:'agent',mine:false,u33:0,subj:'Bem-vindo ao mercado de treinadores',text:how+' A tua reputação é '+rep+(rep<40?', por isso para já só os clubes do teu país olham para ti (os de fora a partir de 40).':'.')+' Há '+R.length+' vaga(s) aberta(s) e '+ok+' em que tens hipótese. Podes candidatar-te no Centro de emprego, marcar clubes nos Clubes preferidos para saberes quando o treinador deles fica em risco, ou esperar por convites. Os dias correm até chegar uma mensagem importante.'});
    return true;
  }
  if(day==null)return;
  if(nwMonday(day)&&S.wk!==day){
    S.wk=day;
    const top=R.filter(r=>r.ch[0]!=='x').slice(0,3).map(r=>club(r.team)+' ('+r.ch[1].toLowerCase()+')');
    pushNews({kind:'jobs',mine:false,u33:0,subj:R.length+' vaga(s) aberta(s) esta semana',text:'Resumo do Centro de emprego: '+R.length+' clube(s) à procura de treinador, '+ok+' com hipótese para ti.'+(top.length?' Ao teu alcance: '+top.join(', ')+'.':' Nenhuma ao teu alcance por agora.')});
  }
  if(day-(S.ag??0)>=14*DAY){S.ag=day;pushNews({kind:'agent',mine:false,u33:0,subj:'Conselho do teu empresário',text:u33Advice()});}
  // vagas abertas nos clubes preferidos (por exemplo quando o treinador sai sem ser despedido)
  for(const id of S.pf){const v=cvOf(id);if(v&&!clubCoach(id)&&!S.al[id+'v']){S.al[id+'v']=day;let ch=['x','—'];try{ch=ce25Chance(v);}catch{}u33Alert(id,club(id)+' está à procura de treinador. A tua hipótese: '+ch[1]+(ch[2]?' ('+ch[2]+')':'')+'. Vê a vaga no Centro de emprego.',true);}
    if(!cvOf(id)&&S.al[id+'v'])delete S.al[id+'v'];}
}
moodDay=(prev=>function(day){prev(day);try{if(nwMonday(day))sg33Week(day);}catch(e){console.error(e);}try{u33Mail(day);}catch(e){console.error(e);}})(moodDay);
ixWatch=(prev=>function(){const w=prev();try{w.u33=(state.dailyNews??[]).filter(n=>n.u33).length;}catch{w.u33=0;}return w;})(ixWatch);
ixShouldStop=(prev=>function(before){
  try{if(u33On()&&!state.match&&!state.matchSummary&&!titleOpen&&ixWatch().u33>(before?.u33??0))return true;}catch{}
  return prev(before);
})(ixShouldStop);
// ---- menu lateral de quem está sem clube ----
function u33Unread(){const u=unemp();return (state.dailyNews??[]).filter(n=>ixUnread(n)&&!(n.mine&&(n.team==null||n.team===u?.old))).length;}
function u33Nav(){
  const b=(name,label,extra)=>{const i=tabs.indexOf(name),cur=tab===name&&!playerPageOpen()&&(typeof coachPageId==="undefined"||coachPageId==null);return '<button data-act="tab" data-id="'+i+'"'+(cur?' aria-current="page"':'')+'>'+label+(extra??'')+'</button>';};
  const badge=n=>n?'<span class="side-badge" aria-label="'+n+'">'+n+'</span>':'';
  const grp=(g,items)=>'<div class="side-group" role="group" aria-label="'+g+'"><span class="side-group-label" aria-hidden="true">'+g+'</span>'+items.join('')+'</div>';
  let cb='';try{cb=ce25Badge();}catch{}
  return '<nav class="side-nav u33-nav" aria-label="Treinador sem clube"><div class="side-club nt23-free"><span class="su23-globe">🌍</span><b>Sem clube</b></div>'+
    grp('Treinador',[b('Início','Início'),b(tabs[0],'Caixa de correio',badge(u33Unread())),b('Centro de emprego','Centro de emprego',cb),b('Segurança do emprego','Segurança do emprego'),b('Clubes preferidos','Clubes preferidos',badge(u33S().pf.length))])+
    grp('Carreira',[b('Treinador','Treinador')])+
    grp('Mundo',[b('Ligas','Competições'),b('Taças','Taças'),b('Ranking Clubes','Ranking Clubes')])+
    '<button class="side-home" data-act="title">Menu principal</button></nav>';
}
sideNav=(prev=>function(){if(u33On()){try{return u33Nav();}catch(e){console.error(e);}}return prev();})(sideNav);
// ---- páginas ----
function u33Hero(kick,title,sub,ico){return '<section class="fx-hero" style="--h:#2b3a4f"><div class="fx-hero-id"><span class="pp-num">'+(ico??'💼')+'</span><div><span class="fx-kicker">'+kick+'</span><h2>'+title+'</h2><p class="ck-sub">'+sub+'</p></div></div></section>';}
function u33Risk(n){
  const ci=u33Ctry(),rep=userCoach()?.rep??0,out=[];
  for(let g=0;g<state.groups.length;g++)for(const team of state.groups[g]){
    if(parentOf.has(team))continue;if(clubs[team].country!==ci&&rep<40)continue;
    const I=sg33Info(team);if(!I||!I.c||I.c.user||!(I.cls==='u'||I.cls==='v'||I.cls==='a'))continue;
    out.push({team,I,k:(I.cls==='u'?300:I.cls==='v'?200:100)+I.gap*3+clubStarValue(team)});
  }
  return out.sort((a,b)=>b.k-a.k).slice(0,n);
}
function u33Apps(){
  const L=[];
  for(const v of cvList())if(v.applied&&!clubCoach(v.team))L.push({team:v.team,t:'Enviada · em análise'});
  for(const it of state.iv32?.L??[]){
    if(!['room','wait','offer'].includes(it.st))continue;
    const t=it.st==='room'?'Entrevista por acabar':it.st==='wait'?'Entrevista feita · decisão até '+shortDate(it.dec):'Proposta por responder';
    const i=L.findIndex(x=>it.k==='club'&&x.team===it.t);if(i>=0)L[i].t=t;else L.push(it.k==='club'?{team:it.t,t}:{nt:it.t,t});
  }
  return L;
}
function u33Home(){
  SG33T=null;try{ensureCoaches();}catch{}
  const uc=userCoach(),rep=Math.round(uc?.rep??0),ci=u33Ctry(),R=u33Rows(),ok=R.filter(r=>r.ch[0]!=='x');
  let off=0;try{off=ce25Offers().length;}catch{}
  const age=uc?.birth?Math.floor((state.today-Date.parse(uc.birth))/(365.25*DAY)):null,d=u33Days();
  const hero=u33Hero('Treinador · sem clube há '+d+(d===1?' dia':' dias'),esc((uc?.first??'')+' '+(uc?.last??'')),
    flagIcon(uc?.nationality??'')+' '+esc(uc?.nationality??'')+(age?' · '+age+' anos':'')+' · reputação '+rep+'/100 · procura clube '+(rep<40?'em '+esc(countries[ci]??'')+' (qualquer país a partir de 40 de reputação)':'em qualquer país'),'🌍');
  const tile=(v,l)=>'<div class="u33-tile"><b>'+v+'</b><small>'+l+'</small></div>';
  const tiles='<div class="u33-tiles">'+tile(rep,'Reputação')+tile(R.length,'Vagas abertas')+tile(ok.length,'Com hipótese')+tile(off,'Convites')+tile(u33S().pf.length,'Clubes preferidos')+'</div>';
  const news=[...(state.dailyNews??[])].reverse().filter(n=>n.team==null?n.kind==='agent'||n.kind==='jobs':clubs[n.team]?.country===ci&&!(n.mine&&n.team===unemp()?.old)).slice(0,8);
  const colN='<section class="fx-month"><header><span>Notícias do teu país</span><small>'+esc(countries[ci]??'')+'</small></header><div class="u33-news">'+
    (news.length?news.map(n=>'<button data-u33-news="'+n.id+'">'+(n.team!=null&&clubs[n.team]?crestBadge(n.team,18):'<i class="news-ico">'+((newsKinds[n.kind]??[])[1]??'•')+'</i>')+'<span><em>'+esc(n.subj||ibSubject(n.text))+'</em><small>'+shortDate(n.day)+'</small></span></button>').join(''):'<p class="fx-empty">Ainda sem notícias.</p>')+'</div></section>';
  const chip=ch=>'<span class="u33-ch '+ch[0]+'" title="'+esc(ch[2]??'')+'">'+esc(ch[1])+'</span>';
  const vac=R.slice(0,8);
  const colV='<section class="fx-month"><header><span>Vagas abertas</span><small>'+R.length+' · a tua hipótese</small></header>'+
    (vac.length?'<table class="fx-table u33-t"><thead><tr><th></th><th>Clube · a tua hipótese</th></tr></thead><tbody>'+vac.map(r=>'<tr><td>'+u33Star(r.team)+'</td><td><div class="u33-cl">'+crestBadge(r.team,18)+'<span><button class="plink" data-act="club" data-id="'+r.team+'">'+esc(club(r.team))+'</button><small>'+esc(r.comp)+'</small></span>'+chip(r.ch)+'</div></td></tr>').join('')+'</tbody></table>':'<p class="fx-empty">Nenhum clube anda à procura de treinador.</p>')+
    '<div class="actions"><button data-act="tab" data-id="'+tabs.indexOf('Centro de emprego')+'">Ver todas no Centro de emprego ›</button></div></section>';
  const apps=u33Apps();
  const colA='<section class="fx-month"><header><span>As tuas candidaturas</span><small>'+apps.length+'</small></header>'+
    (apps.length?'<div class="u33-list">'+apps.map(a=>'<div>'+(a.team!=null?crestBadge(a.team,18)+' <b>'+esc(club(a.team))+'</b>':flagIcon(a.nt)+' <b>'+esc(a.nt)+'</b>')+'<small>'+esc(a.t)+'</small></div>').join('')+'</div>':'<p class="fx-empty">Nenhuma. Candidata-te no Centro de emprego.</p>')+'</section>';
  const risk=u33Risk(6);
  const colR='<section class="fx-month"><header><span>Treinadores em risco</span><small>vagas que podem abrir</small></header>'+
    (risk.length?'<table class="fx-table u33-t"><thead><tr><th></th><th>Clube · treinador · situação</th></tr></thead><tbody>'+risk.map(x=>'<tr><td>'+u33Star(x.team)+'</td><td><div class="u33-cl">'+crestBadge(x.team,18)+'<span><button class="plink" data-act="club" data-id="'+x.team+'">'+esc(club(x.team))+'</button><small>'+coachLink(x.I.c)+' · '+x.I.pos+'.º (objetivo '+x.I.exp+'.º)</small></span>'+sg33Badge(x.I)+'</div></td></tr>').join('')+'</tbody></table>':'<p class="fx-empty">Nenhum treinador em risco por agora.</p>')+
    '<div class="actions"><button data-act="tab" data-id="'+tabs.indexOf('Segurança do emprego')+'">Segurança do emprego ›</button></div></section>';
  const colE='<section class="fx-month u33-agent"><header><span>💼 O teu empresário</span></header><p>«'+esc(u33Advice())+'»</p></section>';
  return '<div class="fx-page u33-home">'+hero+tiles+'<div class="u33-cols"><div>'+colN+'</div><div>'+colV+colA+'</div><div>'+colR+colE+'</div></div></div>';
}
function u33Safety(){
  SG33T=null;try{ensureCoaches();}catch{}
  if(SG33.c==null)SG33.c=String(u33Ctry());
  const rows=[];
  for(let g=0;g<state.groups.length;g++){
    if(SG33.c!=='all'&&String(clubs[state.groups[g][0]]?.country)!==SG33.c)continue;
    let dv=1;try{dv=division(g);}catch{}
    if(SG33.d!=='all'&&String(dv)!==SG33.d)continue;
    for(const team of state.groups[g]){
      if(parentOf.has(team))continue;
      const I=sg33Info(team);if(!I)continue;if(SG33.r&&!(I.cls==='u'||I.cls==='v'||I.cls==='a'||I.cls==='x'))continue;
      rows.push({team,I,k:({u:5,v:4,x:3,a:2,s:0})[I.cls]*100+I.gap*3+clubStarValue(team)});
    }
  }
  rows.sort((a,b)=>b.k-a.k);
  const cts=[...new Set(state.groups.map(gr=>clubs[gr[0]]?.country).filter(x=>x!=null))].sort((a,b)=>countries[a].localeCompare(countries[b],'pt'));
  const sel=(k,opts,v)=>'<select data-sg33="'+k+'">'+opts.map(([a,b])=>'<option value="'+a+'"'+(String(v)===String(a)?' selected':'')+'>'+esc(b)+'</option>').join('')+'</select>';
  const filters='<div class="u33-filt"><label>País '+sel('c',[['all','Todos'],...cts.map(i=>[String(i),countries[i]])],SG33.c)+'</label><label>Divisão '+sel('d',[['all','Todas'],['1','1.ª'],['2','2.ª'],['3','3.ª']],SG33.d)+'</label>'+
    '<label><input type="checkbox" data-sg33="r"'+(SG33.r?' checked':'')+'> Só em risco e vagas</label></div>';
  const body=rows.slice(0,400).map(x=>{const I=x.I;return '<tr><td>'+u33Star(x.team)+'</td><td>'+crestBadge(x.team,18)+' <button class="plink" data-act="club" data-id="'+x.team+'">'+esc(club(x.team))+'</button></td><td>'+esc(leagues[I.g]??'')+'</td><td>'+(I.c?coachLink(I.c):'<span class="muted">Interino</span>')+'</td><td>'+(I.pos?I.pos+'.º':'—')+'</td><td>'+I.exp+'.º</td><td>'+sg33Badge(I)+'</td></tr>';}).join('');
  return '<div class="fx-page">'+u33Hero('Carreira','Segurança do emprego','Todos os treinadores pelo objetivo da direção e pelos resultados · '+rows.length+' clubes','🛡')+
    '<section class="fx-month"><header><span>Treinadores</span><small>lugar na liga face ao objetivo</small></header>'+filters+
    (rows.length?'<div class="scroll"><table class="fx-table u33-t"><thead><tr><th></th><th>Clube</th><th>Divisão</th><th>Treinador</th><th>Lugar</th><th>Objetivo</th><th>Situação</th></tr></thead><tbody>'+body+'</tbody></table></div>':'<p class="fx-empty">Nenhum clube com estes filtros.</p>')+
    '<p class="tr-how">Abaixo do objetivo → voto de confiança → último aviso → despedimento. Cada degrau só chega 4 semanas depois do anterior e a partir da 5.ª jornada; quem volta ao objetivo fica seguro. Treinadores contratados há menos de 60 dias ficam de fora. Marca um clube com ★ para seres avisado.</p></section></div>';
}
function u33Favs(){
  SG33T=null;const S=u33S();
  const rows=S.pf.filter(id=>clubs[id]).map(id=>{
    const I=sg33Info(id),v=cvOf(id);let ch=null;if(v&&!clubCoach(id)){try{ch=ce25Chance(v);}catch{}}
    const act=(v&&!clubCoach(id)&&ch&&ch[0]!=='x'&&!v.applied&&ch[1]!=='Convidou-te'?'<button class="mk-mini" data-cv-apply="'+id+'">Candidatar-me</button> ':v?.applied?'<span class="mk-st mk-lista">Candidatura enviada</span> ':'')+'<button class="mk-mini" data-u33-fav="'+id+'">Tirar</button>';
    return '<tr><td>'+crestBadge(id,18)+' <button class="plink" data-act="club" data-id="'+id+'">'+esc(club(id))+'</button></td><td>'+esc(I?leagues[I.g]??'':'')+'</td><td>'+(I?.c?coachLink(I.c):'<span class="muted">'+(v?'— vaga':'—')+'</span>')+'</td><td>'+(I?sg33Badge(I):'—')+'</td><td>'+(ch?'<span class="u33-ch '+ch[0]+'" title="'+esc(ch[2]??'')+'">'+esc(ch[1])+'</span>':'<span class="muted">—</span>')+'</td><td>'+act+'</td></tr>';
  }).join('');
  return '<div class="fx-page">'+u33Hero('Carreira','Clubes preferidos','Os clubes que queres treinar · recebes uma mensagem quando o treinador fica em risco, é despedido ou a vaga abre','★')+
    '<section class="fx-month"><header><span>A tua lista</span><small>'+S.pf.length+' clube(s)</small></header>'+
    (S.pf.length?'<div class="scroll"><table class="fx-table u33-t"><thead><tr><th>Clube</th><th>Divisão</th><th>Treinador</th><th>Situação</th><th>A tua hipótese</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>':
      '<p class="fx-empty">Ainda não marcaste nenhum clube. Carrega na ★ ao lado de um clube no Início, na Segurança do emprego, no Centro de emprego ou na Ficha do clube.</p>')+
    '<p class="tr-how">As mensagens dos clubes preferidos param os dias a correr, para não perderes a vaga.</p></section></div>';
}
// ---- estrelas no Centro de emprego e na Ficha do clube; tab inicial ----
renderView=(prev=>function(){
  try{if(u33On()){if(u33Mail(null))tab='Início';}}catch(e){console.error(e);}
  prev();
  try{
    if(!u33On())return;
    const app=document.getElementById('app');
    if(tab==='Centro de emprego')app.querySelectorAll('.ce25-sec tbody tr').forEach(tr=>{const p=tr.querySelector('[data-act="club"][data-id]');if(p&&!tr.querySelector('.u33-star'))p.insertAdjacentHTML('beforebegin',u33Star(p.dataset.id)+' ');});
    if(tab==='Ficha do clube'&&clubProfile!=null&&clubs[clubProfile]){const h=app.querySelector('.fx-hero h2');if(h&&!h.querySelector('.u33-star'))h.insertAdjacentHTML('beforeend',' '+u33Star(clubProfile));}
  }catch(e){console.error(e);}
})(renderView);
window.addEventListener('click',e=>{
  if(!state)return;
  const f=e.target.closest?.('[data-u33-fav]');
  if(f){e.preventDefault();e.stopImmediatePropagation();const S=u33S(),id=Number(f.dataset.u33Fav);const i=S.pf.indexOf(id);if(i>=0)S.pf.splice(i,1);else S.pf.push(id);
    if(i<0&&cvOf(id)&&!clubCoach(id))S.al[id+'v']=state.today;render();return;}
  const n=e.target.closest?.('[data-u33-news]');
  if(n){e.preventDefault();e.stopImmediatePropagation();const id=Number(n.dataset.u33News);tab=tabs[0];playerPageId=null;try{coachPageId=null;}catch{}ibSel='n'+id;ibUserPick=true;try{ixMarkRead(id);}catch{}render();return;}
},true);
document.addEventListener('change',e=>{
  const s=e.target.closest?.('[data-sg33]');if(!s||!state)return;
  const k=s.dataset.sg33;if(k==='r')SG33.r=s.checked;else SG33[k]=s.value;render();
},true);
"""

CSS = r"""
.u33-home{display:flex;flex-direction:column;gap:10px}
.u33-tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
.u33-tile{background:#ffffff0a;border:1px solid #ffffff17;border-radius:10px;padding:8px 14px;display:flex;flex-direction:column}
.u33-tile b{font-size:1.7rem;color:#ffd56e;line-height:1.1}.u33-tile small{color:#aab3c5;text-transform:uppercase;font-size:.72rem;letter-spacing:.05em}
.u33-cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr);gap:10px;align-items:start}
.u33-cols>div{display:flex;flex-direction:column;gap:10px;min-width:0}
.u33-news{display:flex;flex-direction:column}
.u33-news button{display:flex;gap:8px;align-items:center;text-align:left;background:none;border:0;border-bottom:1px solid #ffffff10;padding:6px 10px;color:inherit;font:inherit;cursor:pointer}
.u33-news button:hover{background:#ffffff0d}
.u33-news button span{display:flex;flex-direction:column;min-width:0;flex:1}.u33-news em{font-style:normal;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.u33-cl{display:flex;gap:6px;align-items:center;min-width:0}.u33-cl span{display:flex;flex-direction:column;min-width:0;flex:1}.u33-t td:first-child{width:22px}.u33-cl .sg33,.u33-cl .u33-ch{flex:none}.u33-cl small{color:#8d97aa;font-size:.75rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.u33-t{width:100%}.u33-news small{color:#8d97aa;font-size:.75rem}
.u33-list{display:flex;flex-direction:column}.u33-list>div{display:flex;align-items:center;gap:6px;padding:6px 10px;border-bottom:1px solid #ffffff10}.u33-list small{margin-left:auto;color:#aab3c5}
.u33-agent p{margin:0;padding:8px 12px;font-style:italic;line-height:1.45}
.u33-star{background:none;border:0;color:#5d6678;cursor:pointer;font-size:1.05rem;padding:0 2px;line-height:1}
.u33-star.on{color:#ffd56e}.u33-star:hover{color:#ffe7a6}
.sg33{display:inline-block;padding:1px 7px;border-radius:4px;font-size:.78rem;font-weight:700;white-space:nowrap}
.sg33.u{background:#8a1f1f;color:#fff}.sg33.v{background:#9a6412;color:#fff}.sg33.a{background:#5c5320;color:#f3e7b0}.sg33.s{background:#1f4d33;color:#cdeed8}.sg33.x{background:#2b3a4f;color:#dfe6f2}
.u33-ch{display:inline-block;padding:1px 7px;border-radius:4px;font-size:.78rem;font-weight:700}
.u33-ch.a{background:#1f6b3a;color:#fff}.u33-ch.b{background:#4d6b1f;color:#fff}.u33-ch.c{background:#7a5a12;color:#fff}.u33-ch.x{background:#3a4254;color:#c3cad8}
.u33-filt{display:flex;gap:14px;align-items:center;flex-wrap:wrap;padding:6px 10px}
.u33-filt label{display:flex;gap:6px;align-items:center;color:#c3cad8;font-size:.85rem}
.u33-t td{vertical-align:middle}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
