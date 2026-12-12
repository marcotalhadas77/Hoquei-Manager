"""V6.52 · Todas as conferências na sala animada e dia de jogo da seleção como o dos clubes (pedido do utilizador
«Sim, faz isso», depois da V6.51):
- a sala de imprensa com animação (luzes, flashes, jornalista que levanta a mão, pergunta escrita, efeitos a voar)
  passa a servir todas as conferências: antevisão do clube, depois do jogo, apresentação do treinador e seleção
  (antevisão e, nova, depois do jogo); fora do dia de jogo há «×» e, no fim, o resumo e «Sair da sala»;
- jogos da tua seleção com os mesmos passos dos clubes: Tática (sistema e mentalidade da seleção + convocados para
  o jogo) › Ficha de jogo (o adjunto sobre o adversário, folha oficial com os números da seleção, adeptos, casas de
  apostas, conferência de antevisão) › Balneário › jogo (intervalo já existia) › Balneário no fim › conferência
  depois do jogo (perguntas novas em `base/interacoes/imprensa_selecao_depois.txt`) › Folha do jogo › Continuar;
  fundo do balneário com as cores da seleção e a bandeira na moldura; o cinco que aparece na ficha é o que joga;
- frases do balneário com a condição «selecao» (e «!selecao» nas que só servem aos clubes)."""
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
// ===== V6.52 · Todas as conferências na sala animada · dia de jogo da seleção =====
// ---------- sala animada para todas as conferências ----------
function cf52Info(sess){
  const k=sess.kind,S=sess.f50??{},g=state?.matchSummary;
  if(k==='press_post'){let flow=false;try{flow=!!(g?.d51&&g.d51.s==='conf'&&d51Sess(g)?.id===sess.id);}catch{}return {kick:'CONFERÊNCIA DE IMPRENSA · DEPOIS DO JOGO',flow};}
  if(k==='press_nt'){const P=NT51.post;return {kick:'SELEÇÃO · '+(S.post?'DEPOIS DO JOGO':'ANTEVISÃO'),flow:!!(P&&P.sess===sess&&P.s==='conf')};}
  if(k==='press_ap')return {kick:'APRESENTAÇÃO DO TREINADOR',flow:false};
  return {kick:'CONFERÊNCIA DE IMPRENSA · ANTEVISÃO',flow:false};
}
function cf52Head(sess){
  const k=sess.kind,S=sess.f50??{};let h2='',fz='',res='';
  if(k==='press_nt'){
    h2=S.pv??'Seleção';fz=S.fz??'';const c=S.c,o=S.opp;
    if(c&&o)res='<p class="res">'+cf50Flag(c,34)+'<span>'+esc(c)+(S.post&&S.res?' '+S.res[0]+'–'+S.res[1]+' ':' × ')+esc(o)+'</span>'+cf50Flag(o,34)+'</p>';
    if(!S.post&&S.d!=null)try{fz=[fz,shortDate(S.d)].filter(Boolean).join(' · ');}catch{}
  }else if(k==='press_ap'){
    let nm='';try{nm=coachName(userCoach());}catch{}
    h2='Apresentação'+(nm?' de '+nm:'');fz=S.fz??'';const t=S.team??state.team;
    if(clubs[t])res='<p class="res">'+crestBadge(t,34)+'<span>'+esc(club(t))+'</span></p>';
  }else{
    let g=null;
    if(k==='press_post'){const m=state.matchSummary;try{if(m&&d51Sess(m)?.id===sess.id)g=m;}catch{}}
    if(!g)try{g=pc23Game(sess);}catch{}
    if(g&&!clubs[g.home])g=null;
    h2=S.pv??(g?cf50Prova(g.label??''):'Conferência de imprensa');
    fz=S.fz??'';if(!fz&&g)try{fz=String(fxStage(g)??g.stage??'');}catch{}
    if(g){const sc=k==='press_post'&&Number.isFinite(g.a)?' '+g.a+'–'+g.b+' ':' × ';
      res='<p class="res">'+crestBadge(g.home,34)+'<span>'+esc(club(g.home))+sc+esc(club(g.away))+'</span>'+crestBadge(g.away,34)+'</p>';}
  }
  return '<div class="pcx-head"><h2>'+esc(h2)+'</h2>'+(fz?'<p class="fase">'+esc(fz)+'</p>':'')+res+'</div>';
}
function cf52Fx(sess,fly){
  if(sess.kind!=='press_nt')return cf51Fx(sess,fly);
  let f=0,a=0;for(const x of sess.results){f+=x.fx?.nt50?.f??0;a+=x.fx?.nt50?.a??0;}
  const F=fly?.nt50,one=(n,v,d)=>'<div class="fx1"><span>'+n+'</span><b class="'+(v>0?'g':v<0?'r':'')+'">'+(v>0?'+':'')+v+'</b>'+(d?'<em class="'+(d>0?'g':'r')+'">'+(d>0?'+':'')+d+'</em>':'')+'</div>';
  return one('Federação',f,F?.f)+one('Adeptos da seleção',a,F?.a);
}
function cf52Room(sess){
  if(CF51.sid!==sess.id){cf51Clear();Object.assign(CF51,{sid:sess.id,ack:sess.results.length,inn:false,typed:{},fl:{},fly:null,flash:0});}
  const I=cf52Info(sess),S=sess.f50??{},ctx=sess.ctx??{},R=sess.results,n=R.length;
  const mode=n>CF51.ack?'ans':(!sess.done&&sess.items[sess.step])?'q':'end';
  const fill=(s,c)=>{try{return ixFill(s,c);}catch{return s;}};
  const dots=sess.items.map((q,i)=>'<b class="'+(i<n?'ok':i===sess.step&&mode==='q'?'cur':'')+'"></b>').join('')+'<span>'+(mode==='end'?'Fim':'Pergunta '+Math.min(sess.items.length,(mode==='ans'?n:sess.step+1))+' de '+sess.items.length)+'</span>';
  const L=S.L??[];
  let fly=null;if(mode==='ans'&&!CF51.fl[n]){fly=R[n-1].fx??{};CF51.fl[n]=1;CF51.flash=n;}
  const side='<div class="pcx-side"><h5>Ficha do momento</h5><dl>'+L.slice(0,7).map(([k,v])=>'<dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd>').join('')+'</dl><div class="fxs">'+cf52Fx(sess,fly)+'</div></div>';
  const jr=i=>{const J=pc23Journalist(sess,i),left=sess.items.length-i-1;return '<div class="jr"><span class="hand">✋</span><span class="ini">'+esc(J.ini)+'</span><div><b>'+esc(J.name)+'</b><small>'+esc(J.outlet)+'</small></div><span class="more">'+(left?left+' jornalista'+(left>1?'s':'')+' com a mão no ar':'Última pergunta')+'</span></div>';};
  let q='';
  if(mode==='q'){
    const i=sess.step,it=sess.items[i],row=IX_BANK[it.cat][it.i],cq={...ctx,...(it.x??{})},full=fill(row[0],cq),typed=CF51.typed[i];
    q=(sess.note&&!n?'<p class="memo">'+esc(sess.note)+'</p>':'')+jr(i)+'<p class="qq"><span class="ty" data-full="'+esc(full)+'">'+(typed?esc(full):'')+'</span>'+(typed?'':'<i class="cur">|</i>')+'</p>'+
      '<div class="ans'+(typed?' now':' wait')+'">'+it.ord.map((tone,pos)=>'<button type="button" class="an" data-ix-ans="'+sess.id+':'+pos+'" style="animation-delay:'+(pos*90)+'ms"><b>'+(D51_TONE[tone]??'')+'</b>«'+esc(fill(row[1+tone],cq))+'»</button>').join('')+'</div>';
  }else if(mode==='ans'){
    const i=n-1,it=sess.items[i],row=IX_BANK[it.cat][it.i],cq={...ctx,...(it.x??{})},x=R[i],pk=cf51Pick(sess,i),J=pc23Journalist(sess,i),last=sess.done;
    q=jr(i)+'<p class="qq">'+esc(fill(row[0],cq))+'</p><div class="ans now">'+it.ord.map((tone,pos)=>'<button type="button" class="an '+(pos===pk?'pick':'off')+'" disabled><b>'+(D51_TONE[tone]??'')+'</b>«'+esc(fill(row[1+tone],cq))+'»</button>').join('')+'</div>'+
      '<p class="reac"><b>'+esc(J.name)+':</b> '+esc(fill(x.t,ctx))+'</p><button type="button" class="nx" data-cf51="next">'+(last?'Terminar a conferência ›':'Pergunta seguinte ›')+'</button>';
  }else if(I.flow){
    q='<div class="endc"><h3>FIM DA CONFERÊNCIA</h3><p>Os jornalistas arrumam os gravadores. A seguir: a folha do jogo, com a estatística e a análise desta conferência.</p><button type="button" class="nx" data-cf51="folha">Avançar ▶</button></div>';
  }else{
    const tone=x=>{const j=R.indexOf(x);let t=x.tone;if(t==null){const p=cf51Pick(sess,j),it=sess.items[j];t=p>=0&&it?it.ord[p]:0;}return D51_TONE[t]??'';};
    const art=sess.kind==='press_ap'||sess.kind==='press_pre'||(sess.kind==='press_nt'&&!S.post);
    q='<div class="endc"><h3>FIM DA CONFERÊNCIA</h3><p>Os jornalistas arrumam os gravadores.'+(art?' A assessoria de imprensa publica o artigo na caixa de correio.':'')+'</p>'+
      '<ul class="sum">'+R.map(x=>'<li><b>'+esc(tone(x))+'</b>«'+esc(fill(x.a,ctx))+'»<span>'+esc(fill(x.t,ctx))+'</span></li>').join('')+'</ul>'+
      '<button type="button" class="nx" data-ix-close>Sair da sala</button></div>';
  }
  return '<div class="ix-overlay pc-ov pcx51'+(CF51.inn?' enter on':'')+(mode==='end'?' out':'')+'" role="dialog" aria-modal="true" aria-label="Conferência de imprensa">'+pc24Wall(sess)+'<div class="pcx-fl"></div>'+
    '<div class="pcx-top"><span class="live"><i></i>EM DIRETO</span><span class="kick">'+esc(I.kick)+'</span><span class="dots">'+dots+'</span>'+(I.flow?'':'<button type="button" class="pcx-x" data-ix-close aria-label="Fechar">×</button>')+'</div>'+
    cf52Head(sess)+side+'<div class="pcx-q">'+q+'</div></div>';
}
cf51Room=cf52Room;
pc23Room=(prev=>function(sess){
  try{if(sess&&['press_pre','press_post','press_ap','press_nt'].includes(sess.kind)&&Array.isArray(sess.items))return cf51Room(sess);}catch(e){console.error(e);}
  return prev(sess);
})(pc23Room);

// ---------- dia de jogo da seleção: Tática › Ficha › Balneário ----------
const NT51={on:false,key:null,step:'tatica',D:null,st:null,why:null,r:null,adv:null,posts:null,go:null,cur:null,post:null};
var L51NT=null;
function nt51Key(x){const E=x.E;return String(E.id??(E.k+E.y))+'|'+E.fx.indexOf(x.f)+'|'+nt22DayN(state.today);}
function nt51Ok(){
  if(!NT51.on||!NT51.key||state?.match||state?.matchSummary)return null;
  let x=null;try{x=nt22Fix();}catch{}
  return x&&nt51Key(x)===NT51.key?x:null;
}
function nt51Reset(key){Object.assign(NT51,{key,step:'tatica',D:null,st:null,why:null,r:null,adv:null,posts:null});}
function nt51Side(E,n,day){
  const ro=E.ro?.[n]??[],L=[],seen=new Set();let gk=0,fp=2;
  for(const r of ro){
    const p=Number.isInteger(r.id)?state.players[r.id]:null;
    if(p){if(seen.has(p.id))continue;seen.add(p.id);}
    const role=p?.role??r.role??'Avancado',num=role==='GR'?([1,12,13][gk++]??(20+gk)):fp++;
    let out=false;if(p)try{out=!!injuredOn(p,day);}catch{}
    L.push({r,p,id:p?p.id:null,name:p?.name??r.name??'—',role,rating:p?.rating??r.rating??0,num,out});
  }
  const av=L.filter(x=>!x.out),by=(a,b)=>b.rating-a.rating;
  const gr=av.filter(x=>x.role==='GR').sort(by),fs=av.filter(x=>x.role!=='GR').sort(by);
  let four=fs.slice(0,4);
  if(four.length===4&&!four.some(x=>x.role==='DefesaMedio')){const d=fs.find(x=>x.role==='DefesaMedio');if(d)four=[...four.slice(0,3),d];}
  const five=[gr[0],...four].filter(Boolean),bench=[...gr.slice(1,2),...fs.filter(x=>!four.includes(x)).slice(0,4)];
  return {n,L,five,bench,left:av.filter(x=>!five.includes(x)&&!bench.includes(x)),out:L.filter(x=>x.out)};
}
function nt51PreF(x,pf){
  let F=null;try{F=cf50NtF(x.E,x.f,x.c);}catch(e){console.error(e);}
  F=F?{t:{...F.t},v:{...F.v},j:F.j??{},S:F.S??{}}:{t:{},v:{},j:{},S:{}};
  const t=F.t;t.selecao=true;t.casa=!!t.anfitriao;t.neutro=!t.anfitriao;t.fora=false;
  if(pf){t.particular=true;for(const k of ['grupo','grupo1','jogou_grupo','grupo_ultimo','ko','final'])t[k]=false;F.v.fase='jogo de preparação';}
  return F;
}
function nt51Data(x){
  if(NT51.D&&NT51.D.key===NT51.key)return NT51.D;
  const {E,f,c}=x,opp=f.h===c?f.a:f.h,day=f.d,pf=!!E.pf;
  let pc=0,po=0;try{pc=nt92Pow(E,c);po=nt92Pow(E,opp);}catch{}
  NT51.D={key:NT51.key,E,f,c,opp,pf,day,pc,po,me:nt51Side(E,c,day),op:nt51Side(E,opp,day),F:nt51PreF(x,pf)};
  return NT51.D;
}
function nt51Prova(D){return D.pf?'Jogo de preparação'+(D.E.t?.k&&NT92_C[D.E.t.k]?' · '+NT92_C[D.E.t.k].s+' '+D.E.t.y:''):cf50NtProva(D.E);}
function nt51Fase(D){if(D.pf)return '';try{return nt22Stage(D.E,D.f)??'';}catch{return '';}}
function nt51Ven(E){try{const V=nt22Venue(E);return [V?.name,V?.city].filter(Boolean).join(', ');}catch{return E.venue??E.host??'';}}
function nt51Cap(ids){try{return pm22Captain(-1,ids);}catch{return null;}}
function nt51Tac(){try{return NT22_SYS[nt21S().sys]??'square';}catch{return 'square';}}
function nt51Nums(S){const o={};for(const x of S.L)if(x.id!=null)o[x.id]=x.num;return o;}
function nt51Ctx(D){const t=D.F.t;return {opp:null,diff:(D.pc-D.po)/6,big:!D.pf&&!!(t.ko||t.final||t.rival||t.anfitriao||t.grupo1),rival:!!t.rival,friendly:D.pf};}
function nt51Moods(D){
  if(NT51.st)return;
  const ctx=nt51Ctx(D),st={},why={};
  for(const x of [...D.me.five,...D.me.bench])if(x.p){
    const p=x.p,r=lrRnd(NT51.key+'|nt51|'+p.id);let [s,w]=lrState(p,ctx,r);s=L51N(s);
    const caps=p.nt91?.c??0;
    if(!D.pf&&caps===0&&(s==='sereno'||s==='confiante')&&r()<.5){s='ansioso';w=['Pode estrear-se pela seleção'];}
    else if(caps>=60&&s==='ansioso'){s='sereno';w=[caps+' jogos pela seleção'];}
    st[p.id]=s;why[p.id]=w;
  }
  NT51.st=st;NT51.why=why;NT51.r={init:{...st},last:{},spoke:{},said:null,main:null,aud:'sala',tone:'calmo',sel:null};
}
function nt51H2H(c,opp){
  let best=null;
  for(const E of [...Object.values(state.nt92?.e??{}),...Object.values(state.nt24?.e??{})])for(const f of E.fx??[])
    if(f.A!=null&&((f.h===c&&f.a===opp)||(f.h===opp&&f.a===c))&&(!best||f.d>best.f.d))best={E,f};
  if(!best)return '';
  const f=best.f,me=f.h===c?f.A:f.B,th=f.h===c?f.B:f.A,w=f.w??(me>th?c:me<th?opp:null);
  return 'Último jogo com '+esc(cf50CO(opp))+': <b>'+(w===c?'vitória':w==null?'empate':'derrota')+' '+me+'–'+th+'</b> ('+esc(best.E.pf?'particular':cf50NtProva(best.E))+')';
}
function nt51PreChips(D){
  const out=[],t=D.F.t,v=D.F.v,fase=nt51Fase(D),ven=nt51Ven(D.E);
  out.push(esc(nt51Prova(D))+(fase?' · <b>'+esc(fase)+'</b>':''));
  out.push((t.anfitriao?'Em casa':'Campo neutro')+(ven?' · '+esc(ven):''));
  if(t.grupo&&t.jogou_grupo&&v.g_pontos_txt)out.push(esc(D.c)+' com <b>'+esc(v.g_pontos_txt)+'</b> no '+esc(v.fase));
  const h=nt51H2H(D.c,D.opp);if(h)out.push(h);
  if(v.obj&&!D.pf)out.push('Federação: <b>'+esc(v.obj)+'</b>');
  return out.slice(0,5);
}
function nt51PreO(x){
  const D=nt51Data(x);nt51Moods(D);
  const five=D.me.five.filter(e=>e.id!=null).map(e=>e.id),bench=D.me.bench.filter(e=>e.id!=null).map(e=>e.id),ids=[...five,...bench],cap=nt51Cap(ids);
  for(const id of ids)if(NT51.r.init[id]==null&&NT51.st[id])NT51.r.init[id]=NT51.st[id];
  return {m:'antes',five,bench,st:NT51.st,why:NT51.why,R:NT51.r,F:D.F,extra:{},cap,capName:state.players[cap]?.name,seed:NT51.key,
    chips:nt51PreChips(D),title:'Palestra antes do jogo',friendly:D.pf,nt51:{num:nt51Nums(D.me),tac:nt51Tac(),l52:1}};
}
function nt51Bar(D,step){
  const S=[['tatica','Tática'],['ficha','Ficha de jogo'],['balneario','Balneário']],i=S.findIndex(s=>s[0]===step);
  const steps=S.map(([k,l],j)=>'<button type="button" data-nt51="st:'+k+'" class="'+(j===i?'on':j<i?'done':'')+'"><b>'+(j<i?'✓':j+1)+'</b>'+l+'</button>').join('<i>›</i>');
  const fase=nt51Fase(D);
  const game='<div class="pm22-game">'+cf50Flag(D.f.h,26)+'<span>'+esc(D.f.h)+' <em>×</em> '+esc(D.f.a)+'</span>'+cf50Flag(D.f.a,26)+'<small>'+esc(nt51Prova(D))+(fase?' · '+esc(fase):'')+'</small></div>';
  const go=step==='balneario'?'<button type="button" class="primary pm22-go" data-nt51="go">Começar o jogo ▶</button>':'<button type="button" class="primary pm22-go" data-nt51="nextstep">Continuar ▶</button>';
  return '<div class="pm22-bar"><button type="button" class="nt51-x" data-nt51="exit" title="Sair (o jogo fica à tua espera)">◀</button><span class="pm22-kick">Seleção · dia de jogo</span><nav class="pm22-steps">'+steps+'</nav>'+game+go+'</div>';
}
function nt51Nm(e,cap){return e.p?f51Nm(e.p,cap):esc(e.name);}
function nt51RoList(D){
  const ids=[...D.me.five,...D.me.bench].filter(e=>e.id!=null).map(e=>e.id),cap=nt51Cap(ids);
  const row=(x,w)=>'<li><span class="n">'+x.num+'</span><span class="nm">'+(x.p?playerLink(x.p):esc(x.name))+(x.id!=null&&x.id===cap?' <b class="pm22-c" title="Capitão">C</b>':'')+'</span><small>'+esc(w??PM22_POS[x.role]??'')+'</small></li>';
  const fora=[...D.me.out.map(x=>row(x,'lesionado')),...D.me.left.map(x=>row(x,'fora da ficha'))];
  return '<section class="fx-month nt51-ro"><header><span>Convocados para este jogo</span><small>o adjunto escolheu o cinco pela forma de cada um</small></header>'+
    '<h6>Cinco inicial</h6><ul>'+D.me.five.map(x=>row(x)).join('')+'</ul><h6>Suplentes</h6><ul>'+(D.me.bench.map(x=>row(x)).join('')||'<li class="muted">—</li>')+'</ul>'+
    (fora.length?'<h6>Fora da ficha</h6><ul>'+fora.join('')+'</ul>':'')+'</section>';
}
function nt51TacPage(x){
  const D=nt51Data(x);let tac='';try{tac=nt21Tac(D.c);}catch(e){console.error(e);}
  return '<div class="fx-page nt51-page">'+nt51Bar(D,'tatica')+'<div class="nt51-tac">'+nt51RoList(D)+'<div>'+tac+'</div></div></div>';
}
function nt51Adv(D){
  if(NT51.adv)return NT51.adv;
  const mineF=D.me.five.filter(e=>e.p&&e.role!=='GR').map(e=>e.p);if(!mineF.length)return null;
  const dang=[...D.op.five,...D.op.bench].filter(e=>e.role!=='GR').sort((a,b)=>((b.p?.nt91?.g??0)-(a.p?.nt91?.g??0))||b.rating-a.rating);
  const sk=p=>{try{return skillValues(p);}catch{return {};}};
  const g0=dang[0]?.p?.nt91?.g??0,g1=dang[1]?.p?.nt91?.g??0;let A;
  if(dang[0]&&g0>=15&&g0-g1>=8){const m=[...mineF].sort((a,b)=>(sk(b).marking??10)-(sk(a).marking??10))[0];
    A={instr:'mark',who:[m.id],txt:'Marcar '+dang[0].name+' de perto deve melhorar as nossas hipóteses.',how:'põe a instrução «Marcar o principal rematador» em '+m.name+', só neste jogo.'};}
  else if(D.po-D.pc>=2){const b=mineF.filter(p=>p.role==='DefesaMedio').sort((a,b)=>(sk(b).positioning??10)-(sk(a).positioning??10))[0]??mineF[0];
    A={instr:'base',who:[b.id],txt:'Contra uma seleção mais forte, ficar com um jogador na base trava os contra-ataques.',how:'põe a instrução «Ficar na base» em '+b.name+', só neste jogo.'};}
  else{const f=mineF.filter(p=>p.role==='Avancado').slice(0,2),who=f.length?f:mineF.slice(0,2);
    A={instr:'press',who:who.map(p=>p.id),txt:'Pressionar quando saem a jogar deve melhorar as nossas hipóteses.',how:'põe a instrução «Pressionar o portador» em '+who.map(p=>p.name).join(' e ')+', só neste jogo.'};}
  NT51.adv={on:null,...A};return NT51.adv;
}
function nt51Posts(D){
  if(NT51.posts)return NT51.posts;
  const C=[],t=D.F.t,mine=[...D.me.five,...D.me.bench].filter(e=>e.p);
  const young=mine.find(e=>(e.p.age??25)<=20);if(young)C.push('Contente por ver o '+young.name+' na convocatória. Merece.');
  const deb=D.me.five.find(e=>e.p&&(e.p.nt91?.c??0)===0);if(deb&&!D.pf)C.push('Estreia do '+deb.name+' pela seleção. Que corra bem.');
  const dang=[...D.op.five,...D.op.bench].filter(e=>e.p&&e.role!=='GR').sort((a,b)=>(b.p.nt91?.g??0)-(a.p.nt91?.g??0))[0];
  if(dang&&(dang.p.nt91?.g??0)>=10)C.push('Cuidado com o '+dang.name+'. Já leva '+dang.p.nt91.g+' golos pela seleção.');
  const cap=state.players[nt51Cap(mine.map(e=>e.id))];if(cap)C.push(cap.name+' de capitão. Confio neste grupo.');
  const o=cf50CO(D.opp);
  C.push(D.pf?'É um particular, mas quero ver o que vale esta convocatória.':t.final?'Dia de final! Vamos buscar o título!':t.rival?'Jogo com '+o+'! Hoje não há desculpas.':D.pc-D.po>=3?'Hoje é para ganhar com autoridade.':D.po-D.pc>=3?'Contra '+o+' é difícil, mas acredito.':'Vamos, '+D.c+'! Estamos convosco.');
  let home=null;try{home=clubs.find(k=>countries[k.country]===D.c&&!k.nt22)?.id??null;}catch{}
  const pick=C.slice(-3),r=lrRnd('nt51p|'+NT51.key),col=['#2a6fb0','#8a3a1a','#1f6f43','#6a3aa0'];
  NT51.posts=pick.map((tx,i)=>{let nm='Adepto';try{if(home!=null)nm=academyName(home,new Set());}catch{}
    return {nm,ini:nm.split(' ').map(w=>w[0]).join('').slice(0,2),t:tx,c:col[i%col.length],h:i===2?'Há 2 minutos':'Há momentos',lk:Math.round(300+r()*2200)};});
  return NT51.posts;
}
function nt51Odds(D){
  if(D.pf)return '';
  const dh=D.f.h===D.c?D.pc-D.po:D.po-D.pc,ph=1/(1+Math.pow(10,-dh/7)),pd=D.F.t.ko?.13:.15,p1=ph*(1-pd),p2=(1-ph)*(1-pd);
  const o=p=>Math.max(1.02,1/(p*1.07)).toFixed(2).replace('.',',');
  const bk=OD46_BK?.[D.E.host]??OD46_BK?.[D.c]??'bet365';
  return '<h5 class="sub">Casas de apostas · '+esc(bk)+'</h5><div class="odds"><div>'+esc(D.f.h)+' <b>'+o(p1)+'</b></div><div>Empate <b>'+o(pd)+'</b></div><div>'+esc(D.f.a)+' <b>'+o(p2)+'</b></div></div>';
}
function nt51PressBox(D){
  if(D.pf)return '';
  const s=ixState(),ek=Object.keys(state.nt92?.e??{}).find(k=>state.nt92.e[k]===D.E),key=ek+'|'+D.E.fx.indexOf(D.f);
  const sess=[...(s.pending??[]),s.ntLast,s.lastDone].find(x=>x&&x.kind==='press_nt'&&x.nt50?.key===key);
  const h='<h5 class="sub">Conferência de antevisão</h5>';
  if(!sess)return h+'<p class="muted">Sem conferência de antevisão para este jogo.</p>';
  if(sess.done){let f=0,a=0;for(const x of sess.results??[]){f+=x.fx?.nt50?.f??0;a+=x.fx?.nt50?.a??0;}
    return h+'<p>Feita · Federação <b>'+(f>0?'+':'')+f+'</b> · Adeptos <b>'+(a>0?'+':'')+a+'</b></p><button type="button" class="nt51-pc" data-ix-open="'+sess.id+'">Rever a conferência</button>';}
  return h+'<p>Os jornalistas esperam por ti na sala de imprensa da seleção.</p><button type="button" class="nt51-pc go" data-ix-open="'+sess.id+'">Ir à conferência ›</button>';
}
function nt51Ficha(x){
  const D=nt51Data(x),A1=nt51Adv(D),c=D.c,opp=D.opp;
  const H=D.f.h===c?D.me:D.op,A=D.f.h===c?D.op:D.me;
  // esquerda: o adjunto
  let coN='—';try{const co=nt20Coach(opp);if(co)coN=coachName(co);}catch{}
  const res=(D.E.fx??[]).filter(f=>f!==D.f&&f.A!=null&&(f.h===opp||f.a===opp)).sort((a,b)=>a.d-b.d).map(f=>{const me=f.h===opp?f.A:f.B,th=f.h===opp?f.B:f.A,o=f.h===opp?f.a:f.h,w=f.w??(me>th?opp:me<th?o:null);return (w===opp?'V':w==null?'E':'D')+' '+me+'–'+th+' '+o;});
  const dang=[...D.op.five,...D.op.bench].filter(e=>e.role!=='GR').sort((a,b)=>((b.p?.nt91?.g??0)-(a.p?.nt91?.g??0))||b.rating-a.rating).slice(0,2);
  const nCl=new Set(D.op.L.filter(e=>e.p&&clubs[e.p.team]).map(e=>e.p.team)).size;
  const tip=A1?'<div class="tipbox"><p>«'+esc(A1.txt)+'»</p>'+(A1.on==null?'<button type="button" data-nt51="adv:yes">Fazer isso</button><button type="button" class="o" data-nt51="adv:no">Eu resolvo</button><small>«Fazer isso» '+esc(A1.how)+'</small>':
    '<small>'+(A1.on?'Feito: '+esc(A1.how.replace(/^põe/,'pus')):'Ficou contigo.')+'</small>')+'</div>':'';
  const ab=S=>{const a=[...S.out.map(e=>nt51Nm(e)+' <small>(lesionado)</small>'),...S.left.map(e=>nt51Nm(e)+' <small>(fora da ficha)</small>')];return a.length?a.slice(0,4).join(', '):'ninguém';};
  const left='<div class="f51-pnl"><h5>O adjunto sobre '+esc(cf50CO(opp))+'</h5>'+
    '<p><b>Selecionador:</b> '+esc(coN)+'</p>'+
    (res.length?'<p><b>Nesta prova:</b> '+res.map(esc).join(' · ')+'</p>':D.pf?'':'<p class="muted">Ainda não jogou nesta prova.</p>')+
    '<p><b>Convocatória:</b> '+(D.po>D.pc+2?'mais forte do que a nossa':D.pc>D.po+2?'mais fraca do que a nossa':'parecida com a nossa')+(nCl?' · jogadores de '+nCl+' clube'+(nCl>1?'s':''):'')+'</p>'+
    (dang.length?'<p><b>A vigiar:</b> '+dang.map(e=>(e.p?playerLink(e.p):esc(e.name))+' <small>('+((e.p?.nt91?.g??0)?e.p.nt91.g+' golos pela seleção':'dos melhores da convocatória')+')</small>').join(' · ')+'</p>':'')+tip+
    '<div class="who"><i>A</i> Adjunto · Ausências</div><p>'+esc(opp)+': '+ab(D.op)+'.</p><p>'+esc(c)+': '+ab(D.me)+'.</p></div>';
  // centro: folha oficial
  const idsOf=S=>[...S.five,...S.bench].filter(e=>e.id!=null).map(e=>e.id),capH=nt51Cap(idsOf(H)),capA=nt51Cap(idsOf(A));
  const row=(a,b)=>'<tr><td class="r">'+(a?nt51Nm(a,capH):'')+'</td><td class="n">'+(a?.num??'')+'</td><td class="n">'+(b?.num??'')+'</td><td>'+(b?nt51Nm(b,capA):'')+'</td></tr>';
  const rows=(x,y)=>{const k=Math.max(x.length,y.length);let h='';for(let i=0;i<k;i++)h+=row(x[i],y[i]);return h;};
  const col=n=>NT607_COL?.[n]?.[0]??'#2b3a4f';
  let myCo='';try{myCo=coachName(userCoach());}catch{}
  let thCo='';try{const co=nt20Coach(opp);if(co)thCo=coachName(co);}catch{}
  const coOf=n=>n===c?myCo:thCo;
  const prova=nt51Prova(D),fase=nt51Fase(D),ven=nt51Ven(D.E);let date='';try{date=shortDate(D.f.d);}catch{}
  const centre='<div class="f51-sheet"><div class="hd">'+[esc(date),esc(prova)+(fase?' · '+esc(fase):''),ven?esc(ven):''].filter(Boolean).join(' · ')+'</div>'+
    '<div class="tm"><div class="cr" style="background:'+col(D.f.h)+'">'+cf50Flag(D.f.h,62)+'</div><div class="t"><b>FICHA DE JOGO OFICIAL</b><small>'+esc(prova)+(fase?' · '+esc(fase):'')+'</small></div><div class="cr" style="background:'+col(D.f.a)+'">'+cf50Flag(D.f.a,62)+'</div></div>'+
    '<div class="nm2"><div>'+esc(D.f.h.toUpperCase())+'<small>Selecionador: '+esc(coOf(D.f.h)||'—')+'</small></div><div>–</div><div>'+esc(D.f.a.toUpperCase())+'<small>Selecionador: '+esc(coOf(D.f.a)||'—')+'</small></div></div>'+
    '<table>'+rows(H.five,A.five)+'</table><div class="sb">SUPLENTES</div><table>'+rows(H.bench,A.bench)+'</table></div>';
  // direita: adeptos, apostas, imprensa
  const posts=nt51Posts(D).map(p=>'<div class="post"><div class="h"><i style="background:'+p.c+'">'+esc(p.ini)+'</i><div><b>'+esc(p.nm)+'</b><small>'+esc(p.h)+'</small></div></div><p>'+esc(p.t)+'</p><span class="lk">👍 '+p.lk.toLocaleString('pt-PT')+'</span></div>').join('');
  const right='<div class="f51-pnl"><h5>Adeptos nas redes</h5>'+posts+nt51Odds(D)+nt51PressBox(D)+'</div>';
  return '<div class="fx-page bl51-page dim nt51-page" data-bl51="nt:'+esc(c)+'">'+nt51Bar(D,'ficha')+'<div class="f51-grid">'+left+centre+right+'</div></div>';
}
function nt51RoomPage(x){
  const D=nt51Data(x);
  return '<div class="fx-page bl51-page nt51-page" data-bl51="nt:'+esc(D.c)+'">'+nt51Bar(D,'balneario')+l51Room(nt51PreO(x))+'</div>';
}
function nt51Show(){
  playerPageId=null;try{coachPageId=null;}catch{}
  render();try{document.querySelector('#app .app-content')?.scrollTo?.(0,0);}catch{}
}
// JOGO (e «Continuar ▶») passa os passos; no balneário começa o jogo
nt22Start=(prev=>function(x){
  if(!x?.E||!x.f||NT22.on)return prev(x);
  let key;try{key=nt51Key(x);}catch{return prev(x);}
  if(NT51.go===key){NT51.go=null;NT51.on=false;NT51.cur=key;return prev(x);}
  if(NT51.key!==key)nt51Reset(key);
  if(NT51.on&&NT51.step==='balneario'){NT51.go=key;return nt22Start(x);}
  if(!NT51.on){NT51.on=true;NT51.step='tatica';}
  else NT51.step=NT51.step==='tatica'?'ficha':'balneario';
  nt51Show();
})(nt22Start);
// o jogo começa com o cinco, os suplentes, os estados e o conselho da ficha
createLiveMatch=(prev=>function(fixture){
  const D=NT51.D;
  if(!fixture?.nt22||!NT51.cur||!D||D.key!==NT51.cur)return prev(fixture);
  NT51.cur=null;
  const X=NT22.x,idOf=e=>{if(e.id!=null)return e.id;for(const [id,t] of Object.entries(X?.tmp??{}))if(t.x===e.r)return Number(id);return null;};
  const ok=(ids,team)=>ids.length===5&&ids.every(id=>id!=null&&state.players[id]?.team===team);
  const myT=state.team,f5=D.me.five.map(idOf),fb=D.me.bench.map(idOf).filter(id=>id!=null&&state.players[id]?.team===myT);
  if(ok(f5,myT)){state.lineup=f5.slice();state.bench=fb;}
  const K={key:PM22.key,st:PM22.st,why:PM22.why,on:PM22.on,step:PM22.step,talk:PM22.talk};
  let live;
  try{live=prev(fixture);}finally{Object.assign(PM22,K);}
  try{
    const oT=live.home===myT?live.away:live.home,o5=D.op.five.map(idOf),ob=D.op.bench.map(idOf).filter(id=>id!=null&&state.players[id]?.team===oT);
    if(ok(o5,oT)){live.opponent=o5.slice();live.opponentCalled=[...o5,...ob];live.openingEnergy=matchEnergy([...live.called,...live.opponentCalled]);}
    live.l51F=D.F;
    const st={};for(const id of live.called)if(NT51.st?.[id])st[id]=NT51.st[id];
    live.lr22={...(live.lr22??{}),st,k:null};
    const S=NT51.r?.main??NT51.r?.said;if(S)live.lr22.pre51={q:S.q,txt:S.txt,k:S.k};
    const A=NT51.adv;if(A?.on&&A.who?.length){live.instructions={...(live.instructions??{})};for(const id of A.who)if(live.called.includes(id))live.instructions[id]=A.instr;live.adv51={txt:A.txt};}
  }catch(e){console.error(e);}
  return live;
})(createLiveMatch);

// ---------- sala do balneário com os dados da seleção ----------
l51Room=(prev=>function(o){
  const N=o?.nt51;if(!N)return prev(o);
  const keep={},tac=state.tactic;
  try{
    if(N.num)for(const id in N.num){const p=state.players[id];if(p){keep[id]=p.shirt;p.shirt=N.num[id];}}
    if(N.tac)state.tactic={...(state.tactic??{}),organizedAttack:N.tac};
    L51NT=N;
    let h=prev(o);
    if(o.m==='fim'&&N.cf!=null){
      const all=[...o.five,...o.bench],v=all.map(id=>l51Conf(o.st[id])*N.cf),a=v.length?v.reduce((s,y)=>s+y,0)/v.length:0;
      h=h.replace(/<span>Confiança para os próximos jogos · <b class="[gr]">[^<]*<\/b> em média<\/span>/,'<span>Confiança para os próximos jogos · <b class="'+(a>=0?'g':'r')+'">'+(a>=0?'+':'−')+String(Math.abs(Math.round(a*10)/10)).replace('.',',')+'</b> em média</span>');
    }
    if(N.l52)h=h.replace(/data-l51=/g,'data-l52=');
    return h;
  }finally{for(const id in keep)state.players[id].shirt=keep[id];if(N.tac)state.tactic=tac;L51NT=null;}
})(l51Room);
l51Role=(prev=>function(p,cap,ids){
  if(!L51NT)return prev(p,cap,ids);
  const L=[];if(p.id===cap)L.push('Capitão da seleção');
  if(ids&&l51Leaders(ids).has(p.id))L.push('Líder da equipa');
  if(L.length)return L.join(' · ');
  const c=p.nt91?.c??0;
  return c===0?'Ainda sem jogos pela seleção':c>=60?c+' jogos pela seleção · referência':c+' jogo'+(c===1?'':'s')+' pela seleção';
})(l51Role);
// no intervalo de um jogo da seleção: papéis pela seleção
l51HtO=(prev=>function(live){const o=prev(live);if(o&&live?.nt22)o.nt51={};return o;})(l51HtO);
// frases com «pel{o_adv}» não servem a seleções sem artigo (Portugal); «dérbi» é só de clubes
l51Lines=(prev=>function(m,F,extra,seed,ind,words){const r=prev(m,F,extra,seed,ind,words);return F?.t?.selecao?r.filter(x=>!/\b(pel|d|n)[A-ZÀ-Ý]/.test(x.q)&&!/d[ée]rbi/i.test(x.q)):r;})(l51Lines);

// ---------- fundo do balneário com as cores da seleção e a bandeira na moldura ----------
pc23Crest=(prev=>function(id){
  if(typeof id==='string'&&id.startsWith('nt:')){const d=FLAG_DEF?.[id.slice(3)];return d?'data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="270" height="180" viewBox="0 0 18 12">'+d+'</svg>'):null;}
  return prev(id);
})(pc23Crest);
bl51Rgb=(prev=>function(team){
  if(typeof team==='string'&&team.startsWith('nt:')){
    const h=NT607_COL?.[team.slice(3)]?.[0]??'';let rgb=[43,58,79];
    if(/^#[0-9a-f]{6}$/i.test(h))rgb=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
    const mx=Math.max(...rgb,1),k=Math.min(1.6,Math.max(1,200/mx));return rgb.map(v=>Math.min(255,Math.round(v*k)));
  }
  return prev(team);
})(bl51Rgb);
bl51Apply=(prev=>function(){
  try{BL51.busy['NaN|'+bl51Rgb(NaN).join(',')]=1;}catch{}
  prev();
  for(const el of document.querySelectorAll('[data-bl51^="nt:"]')){
    const k=el.dataset.bl51,rgb=bl51Rgb(k),key=k+'|'+rgb.join(',');
    if(BL51.c[key]){el.style.backgroundImage='url('+BL51.c[key]+')';continue;}
    el.style.backgroundImage='url('+BL51.img+')';
    if(BL51.busy[key])continue;BL51.busy[key]=1;
    bl51Make(k,rgb).then(u=>{if(!u)return;BL51.c[key]=u;for(const e of document.querySelectorAll('[data-bl51^="nt:"]'))if(e.dataset.bl51===k)e.style.backgroundImage='url('+u+')';}).catch(e=>console.error(e));
  }
})(bl51Apply);

// ---------- depois do jogo da seleção: balneário › conferência › folha ----------
function nt51Snap(live){
  const N=live.nt22,X=NT22.x;if(!N||!X)return null;
  const pf=N.k==='pf',E=pf?(NT24.cur??state.nt24?.e?.[N.pf]):state.nt92?.e?.[N.k+N.y];if(!E)return null;
  const f=E.fx?.[N.i],c=N.c;if(!f)return null;
  const me=state.team,H=live.home,A=live.away,mineH=f.h===c,real=id=>Number.isInteger(id)&&id<X.np;
  const num={};for(const id of live.called??[])if(real(id))num[id]=state.players[id]?.shirt;
  let col=['#e01a22','#5b6b8a'];try{col=teamColours(H,A);}catch{}
  let stats=[];try{stats=d51Stats(live);}catch{}
  let rat=[];try{rat=(plRatings(live)??[]).map(x=>({id:real(x.id)?x.id:null,side:x.team===H?'h':x.team===A?'a':null,name:x.name,r:x.r,g:x.g??0,a:x.a??0,sv:x.sv??0})).filter(x=>x.side);}catch{}
  const so=live.so?.shots?.length?[H,A].map(t=>live.so.shots.filter(s=>s.team===t&&s.scored).length):null;
  const cs=mineH?H:A;let a=0,b=0,behind=false;
  for(const e of [...(live.events??[])].filter(e=>e.type==='goal').sort((x,y)=>(x.minute??0)-(y.minute??0))){if(e.team===cs)a++;else b++;if(a<b)behind=true;}
  let refs='';try{const r=gameReferees(live);if(r)refs=r.map(x=>esc(x[1])).join(' e ');}catch{}
  let pre=null,ht=null;try{pre=live.lr22?.pre51??null;const Hh=live.lr22?.h51;ht=Hh?(Hh.main??Hh.said):null;if(ht)ht={q:ht.q,txt:ht.txt,k:ht.k};}catch{}
  return {day:state.today,c,opp:mineH?f.a:f.h,E,f,pf,h:f.h,a:f.a,mineH,num,col,stats,rat,so,behind,refs,ven:nt51Ven(E),
    scH:d51Scorers(live,H),scA:d51Scorers(live,A),cards:l51Cards(live.events,me),five:(live.openingFive??[]).filter(real),called:(live.called??[]).filter(real),
    apps:(live.appearances??[]).filter(real),log:{pre,ht,ft:null},tac:nt51Tac(),s:'ft'};
}
function nt51PostF(P){
  const E=P.E,f=P.f,c=P.c,opp=P.opp;
  let F=null;try{const b=cf50NtF(E,f,c);F={t:{...b.t},v:{...b.v},j:{...(b.j??{})},S:{...(b.S??{})}};}catch(e){F={t:{},v:{},j:{},S:{}};}
  const t=F.t,v=F.v;
  for(const k of ['hoje','ult_v','ult_d','obj_final','obj_grupos','grupo1'])t[k]=false;
  t.selecao=true;t.v=P.won;t.d=P.lost;t.e=!P.won&&!P.lost;t.pen=P.pen;t.prol=P.et&&!P.pen;
  const ph=f.ph;
  if(P.pf){t.particular=true;for(const k of ['grupo','jogou_grupo','grupo_ultimo','ko','final','sf','qf','p3','lugares'])t[k]=false;v.fase='jogo de preparação';}
  else{
    t.grupo=ph==='g';t.ko=!t.grupo;t.final=ph==='f';t.sf=ph==='sf';t.qf=ph==='qf';t.p3=ph==='p3';t.lugares=['sf58','p5','p7'].includes(ph);
    t.titulo=t.final&&P.won;t.final_perdida=t.final&&P.lost;t.eliminado=(t.qf||t.sf)&&P.lost;t.passou=(t.qf||t.sf)&&P.won;
    if(t.grupo)t.grupo_ultimo=!E.fx.some(x=>x.ph==='g'&&(x.h===c||x.a===c)&&x.A==null);
  }
  const dd=P.gf-P.ga;t.goleada=P.won&&dd>=4;t.goleada_d=P.lost&&dd<=-4;t.reviravolta=P.behind&&!P.lost;
  const sc={};for(const [n,,name] of f.sc??[])if(n===c&&name)sc[name]=(sc[name]??0)+1;
  const top=Object.entries(sc).sort((x,y)=>y[1]-x[1])[0];
  t.marcou_varios=!!(top&&top[1]>=2);if(t.marcou_varios){v.marcador=top[0];v.golos_m=l51Golos(top[1]);}
  const yg=P.apps.filter(id=>P.called.includes(id)).map(id=>state.players[id]).filter(p=>p&&(p.age??99)<=21).sort((x,y)=>(x.age??99)-(y.age??99))[0];
  t.jog_jovem=!!yg;if(yg){v.jog=yg.name;F.j.jog_jovem={jog:yg.name,pid:yg.id};}else delete F.j.jog_jovem;
  v.res=P.gf+'–'+P.ga;
  const stg=P.pf?'':(()=>{try{return nt22Stage(E,f);}catch{return '';}})(),pv=P.pf?'Jogo de preparação':cf50NtProva(E);
  let sit='';
  if(t.titulo)sit='Campeões';else if(t.final_perdida)sit='Final perdida';else if(t.passou)sit='Apurados';else if(t.eliminado)sit='Fora da luta pelo título';
  else if(t.grupo)try{const rows=nt92Tab(E,f.gi??0),i=rows.findIndex(r=>r.c===c);if(i>=0)sit=(i+1)+'.º '+(E.G?.length>1?'do Grupo '+'AB'[f.gi??0]:'do grupo')+' com '+rows[i].p+' ponto'+(rows[i].p===1?'':'s');}catch{}
  F.S={...F.S,k:'nt',post:1,ctry:c,c,opp,pv,fz:stg,d:f.d,ven:P.ven,ek:E.k+E.y,res:[P.gf,P.ga],r:t.v?'v':t.d?'d':'e',
    hd:c+' '+P.gf+'–'+P.ga+' '+opp+' · '+pv+(stg?' · '+stg:''),
    L:[['Resultado',c+' '+P.gf+'–'+P.ga+' '+opp+(P.pen?' (g.p.)':P.et?' (a.p.)':'')],['Prova',pv+(stg?' · '+stg:'')],...(sit?[['Situação',sit]]:[]),['Objetivo',v.obj??'—']],
    amb:t.titulo?'festa':t.final||t.rival?'tensa':'calma',tg:{nt:1,post:1,titulo:t.titulo,final:t.final,rival:t.rival}};
  return F;
}
function nt51Res(P){const t=P.F2.t;return t.titulo?'Campeões!':t.eliminado?'Fora da luta pelo título':t.final_perdida?'Final perdida':t.passou?'Apurados':P.won?(P.pen?'Vitória nos penáltis':'Vitória'):P.lost?(P.pen?'Derrota nos penáltis':'Derrota'):'Empate';}
function nt51FtMoods(P){
  const t=P.F2.t,side=P.mineH?'h':'a',rt={};for(const x of P.rat)if(x.id!=null&&x.side===side)rt[x.id]=x;
  const best=Object.values(rt).sort((a,b)=>b.r-a.r)[0]?.id,r=lrRnd('nt51ft|'+P.c+'|'+P.opp+'|'+P.day),st={},why={};
  const res=t.titulo?'tit':P.won?'v':P.lost?'d':'e';
  for(const id of P.called){
    const p=state.players[id];if(!p)continue;const R=rt[id],n=R?.r,gl=R?.g??0,c=P.cards[id]??[],x=r();let s,w;
    if(res==='tit'){s=R?'motivado':'confiante';w=R?'Campeão'+(gl?' · '+gl+' golo'+(gl>1?'s':''):''):'Campeão · não jogou';if(!R&&x<.4){s='frustrado';w='Não jogou na final';}}
    else if(c.includes('red')){s=res==='d'?'furioso':'frustrado';w='Expulso';}
    else if(!R){s=res==='d'||x<.55?'sereno':'frustrado';w='Não jogou';}
    else if(gl>=3){s='motivado';w='Hat-trick';}
    else if(id===best&&n>=7.2){s=res==='d'?'confiante':'motivado';w='Melhor em pista · nota '+l51Nota(n);}
    else if(gl>=2){s=res==='d'?'confiante':'motivado';w='Bisou';}
    else if(p.role==='GR'&&P.ga>=6&&res!=='v'){s='desmotivado';w=P.ga+' golos sofridos';}
    else if(n!=null&&n<=5.9){s=res==='d'?'desmotivado':'frustrado';w='Nota baixa ('+l51Nota(n)+')';}
    else if(res==='v'){s=t.goleada||x<.35?'motivado':'confiante';w=t.goleada?'Goleada':t.passou?'Apurados':'Vitória';}
    else if(res==='e'){s=t.reviravolta?'confiante':x<.4?'frustrado':'sereno';w=t.reviravolta?'Lutou até ao fim':'Empate';}
    else{s=t.eliminado||t.final_perdida||t.goleada_d?(x<.6?'desmotivado':'frustrado'):(x<.55?'frustrado':'sereno');w=t.eliminado?'Fora da luta pelo título':t.final_perdida?'Final perdida':t.goleada_d?'Goleada sofrida':'Derrota';}
    st[id]=s;why[id]=[w];
  }
  P.rt=rt;P.best=best;P.st=st;P.why=why;P.R={init:{...st},last:{},spoke:{},said:null,main:null,aud:'sala',tone:'calmo',sel:null};
}
function nt51After(P){
  if(state.match)return;
  const f=P.f;if(f.A==null)return;
  P.A=f.A;P.B=f.B;P.gf=P.mineH?f.A:f.B;P.ga=P.mineH?f.B:f.A;P.pen=!!f.pen;P.et=!!f.et;
  P.won=f.w!=null?f.w===P.c:P.gf>P.ga;P.lost=f.w!=null?f.w!==P.c:P.gf<P.ga;
  P.F2=nt51PostF(P);nt51FtMoods(P);
  if(!P.pf){
    const s=ixState();let sess=null;
    CF50.ntp={F:P.F2};CF50.nt={E:P.E,f:P.f,c:P.c};
    try{sess=ixNew('press_nt','Conferência de imprensa · Seleção',[],{clube:P.c,adv:P.opp,opp:null,jog:'',jog2:'',pid:null,pid2:null});}catch(e){console.error(e);}
    finally{CF50.nt=null;CF50.ntp=null;}
    if(sess?.items?.length){sess.nt52=1;s.ntLast=sess;P.sid=sess.id;P.sess=sess;}
  }
  NT51.post=P;NT51.on=false;NT51.key=null;NT51.D=null;
}
finishLive=(prev=>function(){
  const live=state?.match;
  if(!live?.nt22)return prev();
  let P=null;try{P=nt51Snap(live);}catch(e){console.error(e);}
  const r=prev();
  try{if(P&&!state.match){nt51After(P);render();}}catch(e){console.error(e);}
  return r;
})(finishLive);
cf50NtF=(prev=>function(E,f,c){if(CF50.ntp)return CF50.ntp.F;return prev(E,f,c);})(cf50NtF);
const CF52_W={titulo:60,final:15,eliminado:8,passou:8,balanco:5,grupo:4,resultado:2,jogador:1.5,rival:2,adeptos:1.5,particular:3};
cf50Items=(prev=>function(sess,F){
  if(sess?.kind!=='press_nt'||!F?.S?.post)return prev(sess,F);
  const ctx=sess.ctx,avoid=new Set(),items=[],cat='imprensa_selecao_depois';
  const has=c=>items.some(it=>it.i===c.i);
  const add=it=>{if(!it)return false;items.push(it);if(it.tp)avoid.add(it.tp);return true;};
  const main=min=>cf50Take(cat,cf50Cands(cat,F,ctx,avoid,min).filter(c=>!has(c)),c=>Math.pow(c.sc,1.5)*Math.pow(CF52_W[c.tp]??1,2));
  const gen=()=>cf50Take(cat,cf50Cands(cat,F,ctx,avoid,0).filter(c=>!has(c)),c=>1+c.sc);
  for(let i=0;i<3;i++)add(main(1))||add(gen());
  return items.slice(0,3);
})(cf50Items);
cf50Title=(prev=>function(sess){
  const S=sess?.f50;if(sess?.kind!=='press_nt'||!S?.post)return prev(sess);
  const T=cf50Coach(),t0=sess.results?.[0]?.tone??0,seed='cf52t|'+sess.id,o=cf50CO(S.opp);
  if(S.tg?.titulo){const da=cf50Arts(S.pv).da;return cf50Pick([[T+' orgulhoso depois da conquista '+da],[T+' quer mais depois da conquista '+da],[T+' exige mais mesmo depois da conquista '+da],[T+' dedica o título aos jogadores e ao país']][t0],seed);}
  const ev=S.r==='v'?'da vitória sobre '+o:S.r==='d'?'da derrota com '+o:'do empate com '+o;
  return cf50Pick([[T+' sereno depois '+ev,T+' tranquilo depois '+ev],[T+' confiante depois '+ev,T+' promete mais depois '+ev],[T+' exigente depois '+ev,T+' cobra mais à seleção depois '+ev],[T+' discreto depois '+ev,T+' evita polémicas depois '+ev]][t0],seed);
})(cf50Title);
cf50Article=(prev=>function(n,s){
  const A=prev(n,s);
  try{if(A&&s?.kind==='press_nt'&&s.f50?.post){
    const S=s.f50,T=cf50Coach(),o=cf50CO(S.opp),[gf,ga]=S.res??[0,0],org=A.orgs??[];
    const lst=org.length>1?org.slice(0,-1).join(', ')+' e '+org.at(-1):org[0]??'';
    const what=S.tg?.titulo?'Depois da conquista '+cf50Arts(S.pv).da+', com '+(S.r==='d'?'derrota por '+ga+'–'+gf:S.r==='e'?'empate a '+gf+'–'+ga:'vitória por '+gf+'–'+ga)+' frente '+cf50CAo(S.opp):
      S.r==='v'?'Depois da vitória '+cf50CDo(S.c)+' por '+gf+'–'+ga+' sobre '+o:S.r==='d'?'Depois da derrota '+cf50CDo(S.c)+' por '+ga+'–'+gf+' com '+o:'Depois do empate '+cf50CDo(S.c)+' a '+gf+'–'+ga+' com '+o;
    A.p[0]=what+(S.tg?.titulo?'':', a contar para '+cf50Arts(S.pv).a+(S.fz?' ('+cf50Fz(S.fz)+')':''))+', '+T+' respondeu às perguntas de '+A.nO+' órgãos de comunicação social ('+lst+').';
    A.h=cf50Title(s);A.post=1;}}catch(e){console.error(e);}
  return A;
})(cf50Article);
// a conferência depois do jogo da seleção não tem mensagem própria: o artigo sai logo
ixAnswer=(prev=>function(sess,pos){
  const r=prev(sess,pos);
  try{if(sess?.kind==='press_nt'&&sess.f50?.post&&sess.done&&!sess.a50){sess.a50=1;const A=cf50Article(null,sess);
    if(A){pushNews({kind:'press23',mine:true,nt23:1,team:state.team,subj:A.h,text:A.p.join(' '),cf50:A,b40:''});commit();}}}catch(e){console.error(e);}
  return r;
})(ixAnswer);
ixFind=(prev=>function(id){const r=prev(id);if(r)return r;const P=NT51.post;return P?.sess?.id===id?P.sess:null;})(ixFind);
function nt51FtChips(P){
  const t=P.F2.t,out=[],pv=P.pf?'Jogo de preparação':cf50NtProva(P.E);
  out.push('Final · <b>'+P.gf+'–'+P.ga+'</b>'+(P.pen?' (penáltis)':P.et?' (após prolongamento)':''));
  if(t.titulo)out.push('<b>Campeões · '+esc(pv)+'</b>');else if(t.eliminado)out.push('<b>Fora da luta pelo título</b> · '+esc(pv));else if(t.passou)out.push('<b>Apurados</b> · '+esc(pv));else out.push(esc(pv));
  const sc={};for(const [n,,name] of P.f.sc??[])if(n===P.c&&name)sc[name]=(sc[name]??0)+1;
  const S=Object.entries(sc).map(([k,n])=>k+(n>1?' ('+n+')':''));if(S.length)out.push('Golos: '+esc(S.join(', ')));
  const sit=P.F2.S.L.find(x=>x[0]==='Situação');if(sit)out.push(esc(sit[1]));
  return out.slice(0,5);
}
function nt51FtO(P){
  const five=P.five.filter(id=>P.called.includes(id)),bench=P.called.filter(id=>!five.includes(id)),cap=nt51Cap(P.called);
  const rt={};for(const id in P.rt){const x=P.rt[id];rt[id]={r:x.r,g:x.g,a:x.a,sv:x.sv};}
  return {m:'fim',five,bench,st:P.st,why:P.why,R:P.R,F:P.F2,extra:{},cap,capName:state.players[cap]?.name,seed:'nt51|'+P.c+'|'+P.opp+'|'+P.day,
    chips:nt51FtChips(P),title:'Palestra no fim do jogo · '+P.gf+'–'+P.ga+' · '+nt51Res(P),rt,cards:P.cards,best:P.best,ga:P.ga,friendly:P.pf,
    nt51:{num:P.num,tac:P.tac,l52:1,cf:P.pf?.25:.5}};
}
function nt51ApplyConf(P){
  if(P.cf)return;P.cf=1;const k=P.pf?.25:.5;
  for(const id of P.called){const p=state.players[id];if(!p||!P.st[id])continue;const d=Math.round(l51Conf(P.st[id])*k);if(d)p.confidence=Math.max(5,Math.min(100,Math.round((p.confidence??70)+d)));}
  const S=P.R?.main??P.R?.said;P.log.ft=S?{q:S.q,txt:S.txt,k:S.k}:null;
}
function nt51PostBar(P,k,go,attr){
  const fz=P.pf?'':(()=>{try{return nt22Stage(P.E,P.f);}catch{return '';}})();
  return '<div class="d51-bar"><span class="k">'+k+'</span><div class="mt">'+cf50Flag(P.h,26)+'<span>'+esc(P.h)+'</span><b>'+P.A+'–'+P.B+'</b><span>'+esc(P.a)+'</span>'+cf50Flag(P.a,26)+
    '<small>'+esc(P.pf?'Jogo de preparação':cf50NtProva(P.E))+(fz?' · '+esc(fz):'')+'</small></div>'+(go?'<button type="button" class="d51-go" '+attr+'>'+go+'</button>':'')+'</div>';
}
function nt51FtPage(P){
  const go=P.sess&&!P.skip&&!P.sess.done?'Continuar ▶ Conferência de imprensa':'Continuar ▶ Folha do jogo';
  return '<div class="fx-page d51-page bl51-page" data-bl51="nt:'+esc(P.c)+'">'+nt51PostBar(P,'FIM DO JOGO',go,'data-nt51="next"')+l51Room(nt51FtO(P))+'</div>';
}
function nt51Lobby(P){
  const done=P.sess?.done;
  return '<div class="fx-page d51-page bl51-page dim" data-bl51="nt:'+esc(P.c)+'">'+nt51PostBar(P,'CONFERÊNCIA DE IMPRENSA',done?'Continuar ▶ Folha do jogo':'','data-nt51="folha"')+
    '<div class="d51-lobby"><h3>'+(done?'Conferência terminada':'A sala de imprensa da seleção está à tua espera')+'</h3><p>'+(done?'Os jornalistas já arrumaram os gravadores.':'Os jornalistas esperam pelo selecionador depois do jogo.')+'</p>'+
    (done?'':'<button type="button" class="d51-go" data-nt51="enter">Entrar na sala ▶</button><button type="button" class="d51-skip" data-nt51="skip">Não falar à imprensa (Federação −1)</button>')+'</div></div>';
}
function nt51ConfHtml(P){
  if(P.pf)return '<p class="muted">Jogo de preparação: não há conferência de imprensa.</p>';
  const sess=P.sess;
  if(!sess||!sess.results?.length)return '<p class="muted">'+(P.skip?'Não falaste à imprensa depois do jogo. Federação −1.':'Sem conferência de imprensa neste jogo.')+'</p>';
  const ctx=sess.ctx??{},R=sess.results,o=sess.j50?.[0]?.o??'';
  let head='';try{head=cf50Title(sess);}catch{}
  let f=0,a=0;for(const x of R){f+=x.fx?.nt50?.f??0;a+=x.fx?.nt50?.a??0;}
  const fill=s=>{try{return ixFill(s,ctx);}catch{return s;}},b=v=>'<b class="'+(v>0?'g':v<0?'r':'')+'">'+(v>0?'+':'')+v+'</b>';
  return (head?'<p class="hl">Manchete de amanhã'+(o?' ('+esc(o)+')':'')+': <b>'+esc(head)+'</b></p>':'')+
    '<ol class="cfa">'+R.map(x=>'<li><p class="q">'+esc(fill(x.q))+'</p><p><span class="tn t'+(x.tone??0)+'">'+(D51_TONE[x.tone??0]??'')+'</span> «'+esc(fill(x.a))+'»</p><p class="rr">'+esc(fill(x.t))+'</p></li>').join('')+'</ol>'+
    '<div class="cft"><span>Federação '+b(f)+'</span><span>Adeptos da seleção '+b(a)+'</span></div>';
}
function nt51Folha(P){
  const [ch,ca]=P.col,H=P.h,A=P.a,pv=P.pf?'Jogo de preparação':cf50NtProva(P.E);
  const fz=P.pf?'':(()=>{try{return nt22Stage(P.E,P.f);}catch{return '';}})();
  const head='<div class="fh"><div class="tm">'+cf50Flag(H,56)+'<b>'+esc(H)+'</b><ul>'+P.scH+'</ul></div>'+
    '<div class="sc"><small>'+esc(pv)+(fz?' · '+esc(fz):'')+'</small><b>'+P.A+'–'+P.B+'</b><small>'+(P.so?'Penáltis '+P.so[0]+'–'+P.so[1]+' · ':P.et?'Após prolongamento · ':'')+esc(nt51Res(P))+'</small></div>'+
    '<div class="tm r">'+cf50Flag(A,56)+'<b>'+esc(A)+'</b><ul>'+P.scA+'</ul></div></div>';
  const rat=P.rat.slice().sort((x,y)=>y.r-x.r),mvp=rat[0];
  const meta='<p class="fm">'+[P.ven?esc(P.ven):'',P.refs?'Árbitros: '+P.refs:'',mvp?'Melhor em pista: <b>'+esc(mvp.name)+' ('+l51Nota(mvp.r)+')</b>':''].filter(Boolean).join(' · ')+'</p>';
  const stats='<table class="stt">'+P.stats.map(([n,a,b])=>{const x=parseFloat(a)||0,y=parseFloat(b)||0,s=x+y||1;return '<tr><td class="a">'+a+'</td><td><span class="lb">'+n+'</span><div class="br"><i style="width:'+(x/s*100)+'%;background:'+ch+'"></i><i style="width:'+(y/s*100)+'%;background:'+ca+'"></i></div></td><td class="b">'+b+'</td></tr>';}).join('')+'</table>';
  const nl=sd=>rat.filter(x=>x.side===sd).map(x=>{const p=x.id!=null?state.players[x.id]:null;return '<li><span>'+(p?playerLink(p):esc(x.name))+'</span><b class="'+(x.r>=7.5?'hi':x.r<6.2?'lo':'')+'">'+l51Nota(x.r)+'</b></li>';}).join('')||'<li class="muted">—</li>';
  const talk=[['Antes do jogo',P.log?.pre],['Intervalo',P.log?.ht],['Fim do jogo',P.log?.ft]].map(([n,s])=>'<li><b>'+n+'</b> '+(s?'«'+esc(s.q)+'» <span class="na">— '+esc(s.txt)+'</span>':'<span class="na">Sem palestra (o adjunto falou por ti)</span>')+'</li>').join('');
  return '<div class="fx-page d51-page d51-folha bl51-page dim" data-bl51="nt:'+esc(P.c)+'">'+nt51PostBar(P,'FOLHA DO JOGO','Continuar ›','data-nt51="close"')+
    '<div class="folha">'+head+meta+'<div class="fg"><div class="pnl"><h5>Estatísticas do jogo</h5>'+stats+'</div>'+
    '<div class="pnl"><h5>Notas dos jogadores</h5><div class="nts"><div><h6>'+esc(H)+'</h6><ul>'+nl('h')+'</ul></div><div><h6>'+esc(A)+'</h6><ul>'+nl('a')+'</ul></div></div>'+
    '<h5 class="sub">Balneário</h5><ul class="tk">'+talk+'</ul></div>'+
    '<div class="pnl"><h5>Análise da conferência de imprensa</h5>'+nt51ConfHtml(P)+'</div></div></div></div>';
}
function nt51Go(to){
  const P=NT51.post;if(!P)return;
  if(to==='next'){nt51ApplyConf(P);if(P.sess&&!P.skip&&!P.sess.done){P.s='conf';CF51.sid=null;ixOpen=P.sess.id;}else P.s='folha';}
  else if(to==='enter'){if(P.sess){CF51.sid=null;ixOpen=P.sess.id;}}
  else if(to==='skip'){if(!P.skip){P.skip=1;try{const S=nt21S();S.conf=Math.max(0,(S.conf??60)-1);nt23Cf().L.push({d:state.today,t:'Não falaste à imprensa depois do jogo: Federação −1'});}catch{}}P.s='folha';ixOpen=null;}
  else if(to==='folha'){P.s='folha';ixOpen=null;}
  else if(to==='close'){ixOpen=null;NT51.post=null;document.body.classList.remove('nt51-post');}
  else return;
  commit();try{document.getElementById('app')?.scrollTo?.(0,0);}catch{}
}
// «Avançar ▶» no fim da conferência da seleção
d51Go=(prev=>function(to){if(NT51.post&&!state?.matchSummary?.d51)return nt51Go(to);return prev(to);})(d51Go);

// ---------- desenho ----------
function nt51Render(){
  if(typeof state==='undefined'||!state)return;
  try{if(careerMenuOpen||titleOpen)return;}catch{}
  const app=document.getElementById('app');if(!app)return;
  const P=NT51.post;
  if(P&&(P.day!==state.today||state.matchSummary))NT51.post=null;
  if(NT51.post&&!state.match){
    document.body.classList.add('nt51-post');
    app.innerHTML=P.s==='ft'?nt51FtPage(P):P.s==='conf'?nt51Lobby(P):nt51Folha(P);
    return;
  }
  document.body.classList.remove('nt51-post');
  if(!NT51.on)return;
  const x=nt51Ok();if(!x){if(!state.match)NT51.on=false;return;}
  if(playerPageId!=null)return;try{if(coachPageId!=null)return;}catch{}
  const box=app.querySelector('.app-shell>.app-content')??app;
  box.innerHTML=NT51.step==='ficha'?nt51Ficha(x):NT51.step==='balneario'?nt51RoomPage(x):nt51TacPage(x);
}
d51Render=(prev=>function(){prev();try{nt51Render();}catch(e){console.error(e);}})(d51Render);
// ---------- cliques ----------
window.addEventListener('click',e=>{
  if(typeof state==='undefined'||!state)return;
  const t=e.target.closest?.('[data-l52],[data-nt51]');if(!t)return;
  if(t.closest('.plink')&&!t.matches('[data-l52^="pl:"]'))return;
  e.preventDefault();e.stopImmediatePropagation();
  try{
    const v=t.dataset.nt51;
    if(v!=null){
      if(v==='exit'){NT51.on=false;render();return;}
      if(v==='nextstep'){NT51.step=NT51.step==='tatica'?'ficha':'balneario';return nt51Show();}
      if(v.startsWith('st:')){NT51.step=v.slice(3);return nt51Show();}
      if(v==='go'){const x=nt51Ok();if(x){NT51.step='balneario';nt22Start(x);}return;}
      if(v==='adv:yes'||v==='adv:no'){const A=NT51.adv;if(A&&A.on==null)A.on=v==='adv:yes';render();return;}
      return nt51Go(v);
    }
    const P=NT51.post;let o=null;
    if(P&&P.s==='ft'&&!state.match)o=nt51FtO(P);
    else{const x=nt51Ok();if(x&&NT51.step==='balneario')o=nt51PreO(x);}
    if(o&&l51Do(o,t.dataset.l52))render();
  }catch(err){console.error(err);}
},true);
// ir a outro menu fecha os passos do dia de jogo da seleção (o jogo fica à espera)
window.addEventListener('pointerdown',e=>{
  if(!NT51.on||typeof state==='undefined'||!state)return;
  const t=e.target.closest?.('.side-nav button,.side-nav a,header button,header a,[data-nav-nt],[data-nav-tab],[data-nav-league],[data-nav-cup],[data-nav-euro],[data-nav-am]');
  if(!t||t.closest('#advanceDay,#saveGame,#hmSaveAs,#todayChip,[data-nt51]'))return;
  NT51.on=false;
},true);
"""

CSS = r"""
/* ===== V6.52 · sala animada para todas as conferências · dia de jogo da seleção ===== */
body.nt51-post #advanceDay,body.nt51-post #todayChip{display:none!important}
.pcx51 .pcx-x{margin-left:12px;width:34px;height:34px;border-radius:8px;border:1px solid #ffffff33;background:#0d1119cc;color:#fff;font-size:1.25rem;line-height:1;cursor:pointer}
.pcx51 .pcx-x:hover{border-color:#ffd56e;color:#ffd56e}
.pcx51 .pcx-q .memo{margin:0 0 8px;background:#0d1119ee;border-left:3px solid #ffd56e;border-radius:0 8px 8px 0;padding:8px 12px;color:#dfe4ee;font-size:.92rem;width:max-content;max-width:100%}
.pcx51 .endc .sum{list-style:none;margin:10px 0 4px;padding:0;text-align:left;max-height:30vh;overflow:auto}
.pcx51 .endc .sum li{padding:6px 2px;border-bottom:1px solid #ffffff12;font-size:.88rem;color:#e8ecf3}
.pcx51 .endc .sum li b{color:#ffd56e;font-size:.68rem;letter-spacing:.08em;text-transform:uppercase;margin-right:8px}
.pcx51 .endc .sum li span{display:block;color:#8fb4ff;font-size:.82rem;margin-top:2px}
.pcx51 .pcx-head .res img.pc50-fl,#app .pm22-game img.pc50-fl,#app .d51-bar img.pc50-fl,#app .folha img.pc50-fl{border-radius:4px;object-fit:cover}
#app .f51-sheet .cr img.pc50-fl{border-radius:6px}
#app .nt51-page .pm22-bar .nt51-x{width:30px;height:30px;border-radius:8px;border:1px solid #ffffff2a;background:#ffffff0a;color:#e8ecf3;cursor:pointer;font-size:.9rem}
#app .nt51-page .pm22-bar .nt51-x:hover{border-color:#ffd56e;color:#ffd56e}
#app .nt51-tac{display:grid;grid-template-columns:minmax(300px,380px) minmax(0,1fr);gap:14px;align-items:start;margin-top:12px}
#app .nt51-tac>div>.fx-month:first-child{margin-top:0}
#app .nt51-ro{margin:0}
#app .nt51-ro h6{margin:10px 0 4px;color:#aab3c5;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase}
#app .nt51-ro ul{list-style:none;margin:0;padding:0}
#app .nt51-ro li{display:flex;align-items:center;gap:8px;padding:4px 2px;border-bottom:1px solid #ffffff0d}
#app .nt51-ro li .n{width:26px;text-align:center;font-weight:900;color:#ffd56e}
#app .nt51-ro li .nm{flex:1;min-width:0}
#app .nt51-ro li small{color:#8a93a6}
#app .nt51-pc{margin-top:4px;padding:6px 12px;border-radius:8px;border:1px solid #ffffff2a;background:#ffffff0a;color:#e8ecf3;font:inherit;font-weight:700;cursor:pointer}
#app .nt51-pc.go{background:#e01a22;border-color:#e01a22;color:#fff}
@media (max-width:1500px){#app .nt51-page .pm22-kick{display:none}#app .nt51-page .pm22-game small{display:none}}
/* ecrãs baixos (1366×768): balneário ao intervalo sem a linha dos minutos nem a faixa do relato */
@media (max-height:860px){#app .lv2:has(.l51-ht) .match-timeline,#app .lv2:has(.l51-ht) .lv2-top{display:none}#app .lv2 .l51-ht{margin-top:2px;padding:0}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
