"""V6.23 · Clube e seleção, cada um no seu sítio (prévia aprovada `versoes/previa_clube_selecao.html`, «Aprovo todas»
+ «Sim às 4 opções»).
- Ecrã de escolha (carreira nova) com 4 opções no topo: Só clube · Só seleção · Clube e seleção · Começar sem clube
  (`SU23`). «Seleções nacionais» na fila dos países (as 21 seleções com estrelas pela força dos 10 melhores jogadores
  da base) e painel da seleção (selecionador atual, objetivo, próxima prova, títulos, melhores jogadores, salário,
  camisola). Em «Clube e seleção» a barra de baixo guarda as duas escolhas. As listas «Seleção (opcional)» e «Modo»
  saem do formulário do treinador (o modo passa ao `NT21NEW` da V6.21).
- No jogo: com clube e seleção, botões emblema/bandeira no topo da barra lateral (`NT23.side`); a bandeira muda o
  menu todo para a seleção (Caixa de correio, Visão geral, Convocatória, Tática, Jogos e provas, Competições, Recordes,
  Observação, Confiança, Contrato, Treinador) e as cores para as da seleção. Só seleção = sempre o menu da seleção.
  A entrada «Seleção · País» de Carreira sai quando és selecionador. Caixa de correio separada: notícias da seleção
  (`nt23IsNt`) só no lado da seleção; número de mensagens por ler em cada botão.
- Novo: Observação (todos os jogadores do país com filtros, observar e chamar/tirar da convocatória), Confiança
  (federação e adeptos: forma de jogar, resultados, escolhas; `S.cf`), demissão só da seleção (Contrato) ou só do
  clube (Treinador), crítica da imprensa com 6+ jogadores do teu clube havendo alternativas, convocatória fechada no
  dia de um jogo do clube, mensagem do clube com os jogos que os convocados falham, «Não quero convites de clubes»
  em Só seleção; «Avançar dia» sem clube corre até 150 dias e pára nas mensagens da seleção e nos convites de clubes; sem clube
  deixam de chegar propostas pelos jogadores do clube antigo."""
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


JS = r"""
// ===== V6.23 · Clube e seleção, cada um no seu sítio =====
const SU23={mode:'clube',src:'club',c:null,pending:null};
const SU23_NT=['Portugal','Espanha','Argentina','Itália','França','Angola','Alemanha','Suíça','Chile','Inglaterra','Brasil','Colômbia','Andorra','México','Estados Unidos','Áustria','Moçambique','Japão','Austrália','Egito','África do Sul'];
const SU23_WM26=['Espanha','Portugal','Itália','Suíça','França','Argentina','Angola','Chile'];
const SU23_MODES=[['clube','Só clube','Treinas um clube. As seleções podem convidar-te mais tarde.'],['selecao','Só seleção','Treinas só uma seleção. Os clubes podem convidar-te pela tua reputação.'],
  ['ambos','Clube e seleção','Escolhes um clube e uma seleção e treinas os dois.'],['semclube','Começar sem clube','Começas sem equipa. Os convites chegam pela tua reputação.']];
let SU23C=null;
function su23Data(){
  if(SU23C)return SU23C;
  const by={};
  for(const ro of Object.values(realDb.rosters??{}))for(const [n,r,i] of ro){const p=realDb.players[i];if(!p||!p[3])continue;(by[p[3]]??=[]).push([p[0],n]);}
  const out={};
  for(const c of SU23_NT){const a=(by[c]??[]).sort((x,y)=>y[0]-x[0]),t=a.slice(0,10),avg=t.length?t.reduce((s,x)=>s+x[0],0)/t.length:0;
    out[c]={n:a.length,avg,stars:avg?Math.max(.5,Math.min(5,Math.round((avg-6)/2.7*2)/2)):.5,top:a.slice(0,3).map(x=>x[1])};}
  return SU23C=out;
}
function su23Next(c){
  if(SU23_WM26.includes(c))return 'Mundial 2026 · Assunção, 12–18/10';
  const k=NT91_CONT[c];
  return k==='Europa'?'Europeu 2027 · setembro':k==='América'?'Pan-Americano 2027 · novembro':k==='África'?'Africano 2027 · outubro':'Mundial 2028';
}
function su23Big(c){return '<span class="su23-big">'+flagIcon(c)+'</span>';}
function su23Nations(withGo){
  const D=su23Data(),L=SU23_NT.slice().sort((a,b)=>D[b].stars-D[a].stars||a.localeCompare(b,'pt'));
  if(!L.includes(SU23.c))SU23.c=SU23.mode==='selecao'?L[0]:SU23.c;
  const c=SU23.c,d=c?D[c]:null;
  const list='<section class="fx-month su-sec"><header><span>Seleções nacionais</span><small>'+L.length+' seleções · ordenadas pela força dos 10 melhores jogadores</small></header><div class="su-clubs">'+
    L.map(x=>'<button class="su-club'+(x===c?' on':'')+'" data-su23-nt="'+esc(x)+'"'+(x===c?' aria-pressed="true"':'')+'><span class="su23-fl">'+flagIcon(x)+'</span><span class="su-name"><b>'+esc(x)+'</b>'+starRow(D[x].stars)+'</span></button>').join('')+'</div></section>';
  let prev='';
  if(c){
    const T=NT20_T[nt20Tier(c)];const tit=String(NT92_K.reduce((n,k)=>n+(NT92_H[k]??[]).filter(r=>r.split('|')[2]===c).length,0));
    const col=(NT607_COL[c]??['#2a4a6a'])[0],img=NT607_IMG[c];
    prev='<aside class="fx-month su-preview" style="--h:'+col+'"><header><span>A tua seleção</span></header><div class="su-prev">'+su23Big(c)+'<h3>'+esc(c)+'</h3>'+
      '<p class="ck-sub">'+esc(NT91_CONT[c]??'Mundo')+' · '+esc(NT607_FED[c]??('Federação '+nt91De(c)))+'</p>'+starRow(d.stars)+
      clubRows([['Selecionador atual',NT20_REAL[c]?esc(NT20_REAL[c])+' <small class="muted">(sai se escolheres)</small>':'Escolhido no início da carreira'],['Objetivo da federação',esc(T.goal)],
        ['Próxima prova',esc(su23Next(c))],['Títulos',tit],['Melhores jogadores',d.top.length?esc(d.top.join(', ')):'Jogadores sem clube no jogo'],['Salário da federação',cash(T.wage)+' por mês']])+
      (img?'<figure class="su23-kit"><img src="'+img+'" alt="Camisola principal da seleção '+esc(nt91De(c))+'"><figcaption>Equipamento principal</figcaption></figure>':'')+
      (withGo?'<button class="primary su-start" data-su23-go="1">Continuar ›</button>':'')+'</div></aside>';
  }
  return '<div class="su-body">'+list+prev+'</div>';
}
function su23Bar(){
  const cl=clubs[setupClub],c=SU23.c;
  return '<div class="su23-bar"><button class="su23-slot'+(SU23.src==='club'?' on':'')+'" data-su23-src="club">'+(cl?crestBadge(cl.id,34):'')+'<span><small>Clube</small><b>'+(cl?esc(cl.name):'Escolhe o clube')+'</b></span></button>'+
    '<button class="su23-slot'+(SU23.src==='nt'?' on':'')+(c?'':' empty')+'" data-su23-src="nt">'+(c?'<span class="su23-fl">'+flagIcon(c)+'</span>':'')+'<span><small>Seleção</small><b>'+(c?esc(c):'Escolhe a seleção')+'</b></span></button>'+
    '<span class="su23-gap"></span><button class="primary su-start" data-su23-go="1"'+(cl&&c?'':' disabled')+'>Continuar ›</button></div>';
}
setupScreen=(prev=>function(){
  let h=prev();
  try{
    const m=SU23.mode;
    h=h.replace('<h2>Escolhe o teu clube</h2>','<h2>Escolhe o que vais treinar</h2>');
    h=h.replace(/(<h2>Escolhe o que vais treinar<\/h2>\s*<p class="ck-sub">)[^<]*/,'$1'+(m==='clube'?'Clubes reais e plantéis atualizados em 15 países. Escolhe o país, a divisão e o clube.':m==='selecao'?'As 21 seleções do jogo, com os jogadores reais. Escolhe a seleção que vais orientar no Mundial, no Europeu e nas outras provas.':m==='ambos'?'Escolhe um clube e depois a seleção (botão «Seleções nacionais» na fila dos países). Treinas os dois ao mesmo tempo.':'Começas sem equipa e com reputação 0. Os convites chegam com o tempo.'));
    const modes='<section class="su23-modes">'+SU23_MODES.map(([k,t,d])=>'<button class="su23-mode'+(k===m?' on':'')+'" data-su23-mode="'+k+'"'+(k===m?' aria-pressed="true"':'')+'><i></i><span><b>'+t+'</b><small>'+d+'</small></span></button>').join('')+'</section>';
    const hi=h.indexOf('</section>');if(hi>0)h=h.slice(0,hi+10)+modes+h.slice(hi+10);
    const cut=(s,body)=>{const i=s.indexOf('<div class="su-body">');return i<0?s:s.slice(0,i)+body+'</div>';};
    const noCountry=s=>s.replace(/<section class="fx-month su-sec"><header><span>País<\/span>[\s\S]*?<\/section>/,'');
    if(m==='selecao'){SU23.src='nt';h=cut(noCountry(h),su23Nations(true));}
    else if(m==='semclube')h=cut(noCountry(h),'<section class="fx-month su23-free"><header><span>Começar sem clube</span></header><p>Começas sem equipa, com reputação 0. Os convites de clubes chegam com o tempo, conforme a tua reputação: primeiro clubes mais modestos de Portugal, mais tarde clubes maiores e do estrangeiro. As seleções também te podem convidar.</p>'+
      '<p class="tr-how">No ecrã seguinte crias o teu treinador (nome, nascimento e nacionalidade).</p><button class="primary su-start" data-su23-go="1">Continuar ›</button></section>');
    else if(m==='ambos'){
      h=h.replace(/(<div class="su-countries">[\s\S]*?)(<\/div>)/,'$1<button class="su-flag su23-ntb'+(SU23.src==='nt'?' on':'')+'" data-su23-src="nt"><span class="su23-globe">🌍</span><span>Seleções nacionais</span></button>$2');
      if(SU23.src==='nt'){h=h.replace(/<button class="su-flag on"/,'<button class="su-flag"').replace(/<label class="su-division">[\s\S]*?<\/label>/,'');h=cut(h,su23Nations(false));}
      else h=h.replace('<button class="primary su-start" data-act="start">Começar carreira</button>','');
      const i=h.lastIndexOf('</div>');h=h.slice(0,i)+su23Bar()+h.slice(i);
    }
  }catch(e){console.error(e);}
  return h;
})(setupScreen);
function su23Place(c){
  let idx=c?countries.indexOf(c):0;
  let L=clubs.filter(x=>x.country===idx&&!parentOf.has(x.id));
  if(!L.length){idx=0;L=clubs.filter(x=>x.country===0&&!parentOf.has(x.id));}
  return L.sort((a,b)=>clubStrength(b.id)-clubStrength(a.id))[0].id;
}
function su23Go(){
  const m=SU23.mode;let team;
  if(m==='ambos'){if(!clubs[setupClub])return message('Escolhe o clube.');if(!SU23.c)return message('Escolhe também a seleção.');team=setupClub;}
  else if(m==='selecao'){if(!SU23.c)return message('Escolhe a seleção.');team=su23Place(SU23.c);}
  else if(m==='semclube')team=su23Place(null);
  else team=setupClub;
  SU23.pending={m,c:m==='ambos'||m==='selecao'?SU23.c:null};
  setCareer(newCareer(team),careerIdNew());commit();
}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-su23-mode],[data-su23-src],[data-su23-nt],[data-su23-go],[data-act="setup-country"],[data-act="setup-club"],[data-act="title-new"]');
  if(!t||state)return;
  if(t.matches('[data-act="setup-country"],[data-act="setup-club"]')){SU23.src='club';return;}
  if(t.matches('[data-act="title-new"]')){SU23.pending=null;return;}
  e.preventDefault();e.stopImmediatePropagation();
  if(t.disabled)return;
  if(t.dataset.su23Mode){SU23.mode=t.dataset.su23Mode;SU23.src=SU23.mode==='selecao'?'nt':'club';render();return;}
  if(t.dataset.su23Src){SU23.src=t.dataset.su23Src;render();return;}
  if(t.dataset.su23Nt){SU23.c=t.dataset.su23Nt;render();return;}
  if(t.dataset.su23Go)su23Go();
},true);
// formulário do treinador: sem as listas da V6.21, com o que foi escolhido no ecrã anterior
coachFormPage=(prev=>function(){
  let h=prev();
  try{
    h=h.replace(/<div class="co-fields nt21-f">[\s\S]*?<\/label><\/div>/,'').replace(/<p class="tr-how nt21-how">[\s\S]*?<\/p>/,'');
    const P=SU23.pending;if(!P)return h;
    const T=P.c?NT20_T[nt20Tier(P.c)]:null;
    if(P.m==='selecao'||P.m==='semclube'){
      h=h.replace(/<section class="fx-hero" style="--h:[^"]*">/,'<section class="fx-hero" style="--h:'+(P.c?(NT607_COL[P.c]??['#2a4a6a'])[0]:'#2b3a4f')+'">');
      h=h.replace(/<div class="fx-hero-id">[\s\S]*?<div><span class="fx-kicker">[^<]*<\/span>/,'<div class="fx-hero-id">'+(P.c?su23Big(P.c):'<span class="su23-globe big">🌍</span>')+'<div><span class="fx-kicker">Novo treinador · '+(P.c?'Seleção '+esc(nt91De(P.c)):'Sem clube')+'</span>');
      h=h.replace(/<p class="ck-sub">Contrato[^<]*<\/p>/,'<p class="ck-sub">'+(P.c?'Selecionador '+esc(nt91De(P.c))+' · objetivo: '+esc(T.goal.toLowerCase())+' · salário da federação '+cash(T.wage)+' por mês · reputação inicial 0':'Começas sem clube: os convites chegam pela tua reputação · reputação inicial 0')+'</p>');
      h=h.replace('>Assinar contrato</button>','>Começar carreira</button>');
    }else if(P.m==='ambos')h=h.replace(/(<p class="ck-sub">Contrato[^<]*)(<\/p>)/,'$1 · também selecionador '+esc(nt91De(P.c))+' (objetivo: '+esc(T.goal.toLowerCase())+')$2');
  }catch(e){console.error(e);}
  return h;
})(coachFormPage);
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-coach-create]');if(!t||!state||state.coachProfileDone||!SU23.pending)return;
  const P=SU23.pending;
  NT21NEW={c:P.c??'',m:P.m==='selecao'||P.m==='semclube'?'selecao':'ambos',su:P.m};
},true);
nt21Start=(prev=>function(x){
  prev(x);
  try{const S=nt21S();if(x?.su){SU23.pending=null;if(x.su==='semclube')S.mode='ambos';if((x.su==='semclube'||x.su==='selecao')&&unemp())unemp().start23=1;}
    NT23.side='club';NT23.on=false;NT23.pg='mail';}catch(e){console.error(e);}
})(nt21Start);

// ---- no jogo: emblema ou bandeira ----
const NT23={side:'club',on:false,pg:'mail',feed:'club',quit:0,qc:0,f:{pos:'all',age:'all',cl:'all',obs:0,sort:'r'}};
function nt23Dual(){return !!(state?.coachProfileDone&&nt21C()&&!unemp());}
function nt23Forced(){return !!(state?.coachProfileDone&&nt21C()&&unemp());}
function nt23Side(){return nt23Forced()?'nt':nt23Dual()?NT23.side:'club';}
function nt23IsNt(n){
  if(!n)return false;
  if(n.nt23!=null)return !!n.nt23;
  if(n.kind!=='nt91')return false;
  const t=n.text??'';
  if(!n.nt21go&&/^Convocatória /.test(t)&&/chamad/.test(t))return false;
  if(n.pid!=null&&/estreou-se/.test(t)){const p=state.players[n.pid];if(p&&clubs[p.team]&&owningClub(p.team)===owningClub(state.team))return false;}
  return true;
}
function nt23Unread(nt){return (state.dailyNews??[]).filter(n=>ixUnread(n)&&nt23IsNt(n)===nt).length;}
function nt23Cf(){const S=nt21S();const cf=S.cf??={fs:60,as:60,ap:null,L:[],E:{}};cf.L??=[];cf.E??={};return cf;}
function nt23Switch(c){
  const side=nt23Side(),f='<span class="nt23-fl">'+flagIcon(c)+'</span>';
  if(nt23Forced())return '<div class="nt23-sw one"><span class="on">'+f+'<b>'+esc(c)+'</b><small>Só seleção</small></span></div>';
  const uc=nt23Unread(false),un=nt23Unread(true),badge=n=>n?'<em>'+n+'</em>':'';
  return '<div class="nt23-sw"><button class="'+(side==='club'?'on':'')+'" data-nt23-side="club" aria-pressed="'+(side==='club')+'">'+crestBadge(state.team,30)+'<b>'+esc(club(state.team))+'</b>'+(side==='club'?'':badge(uc))+'</button>'+
    '<button class="'+(side==='nt'?'on':'')+'" data-nt23-side="nt" aria-pressed="'+(side==='nt')+'">'+f+'<b>'+esc(c)+'</b>'+(side==='nt'?'':badge(un))+'</button></div>';
}
const NT23_NAV=[['Seleção',[['mail','Caixa de correio'],['geral','Visão geral'],['call','Convocatória'],['tac','Tática'],['games','Jogos e provas']]],
  ['Provas',[['comp','Competições'],['rec','Recordes']]],['Jogadores',[['obs','Observação']]],['Federação',[['conf','Confiança'],['fed','Contrato']]]];
function nt23Nav(c){
  const cur=k=>NT23.on&&NT23.pg===k,un=nt23Unread(true);
  const btn=(k,v,extra)=>'<button data-nt23-pg="'+k+'"'+(cur(k)?' aria-current="page"':'')+'>'+v+(extra??'')+'</button>';
  const car=[btn('coach','Treinador')];
  if(nt23Forced())car.push(btn('vagas','Vagas de treinador'));
  return '<nav class="side-nav nt23-nav" aria-label="Gestão da seleção">'+nt23Switch(c)+
    NT23_NAV.map(([g,L])=>'<div class="side-group" role="group" aria-label="'+g+'"><span class="side-group-label" aria-hidden="true">'+g+'</span>'+
      L.map(([k,v])=>btn(k,v,k==='mail'&&un&&!nt23Forced()?'<span class="side-badge" aria-label="'+un+' por ler">'+un+'</span>':'')).join('')+'</div>').join('')+
    '<div class="side-group" role="group" aria-label="Carreira"><span class="side-group-label" aria-hidden="true">Carreira</span>'+car.join('')+'</div>'+
    '<button class="side-home" data-act="title">Menu principal</button></nav>';
}
sideNav=(prev=>function(){
  let h=prev();
  try{
    const c=nt21C();
    // começaste sem clube (ou só com a seleção): sem as páginas do clube usado para arrancar
    if(state?.coachProfileDone&&unemp()?.start23&&!c)return h.replace(/<div class="side-club">[\s\S]*?<\/div>/,'<div class="side-club nt23-free"><span class="su23-globe">🌍</span><b>Sem clube</b></div>')
      .replace(/<div class="side-group"[^>]*aria-label="(Equipa|Próximo jogo)">[\s\S]*?<\/div>/g,'').replace(/<button[^>]*>(Clube|Visão do clube|Finanças)<\/button>/g,'');
    if(!c||!state?.coachProfileDone)return h;
    h=h.replace(/<button data-nt21="open"[^>]*>[\s\S]*?<\/button>/,'');
    if(nt23Side()==='nt')return nt23Nav(c);
    return h.replace(/<div class="side-club">[\s\S]*?<\/div>/,nt23Switch(c));
  }catch(e){console.error(e);}
  return h;
})(sideNav);
// cores das páginas: as da seleção no lado da seleção
applyClubTint=(prev=>function(team){
  try{if(state?.coachProfileDone&&nt23Side()==='nt'){const c=nt21C(),col=(NT607_COL[c]??['#2a4a6a'])[0],k='nt23:'+c;
    if(tintTeam!==k){tintTeam=k;const r=document.documentElement.style;r.setProperty('--club',col);r.setProperty('--club-ink','#fff');r.setProperty('--club-text',col);r.setProperty('--club-soft','#eef1f5');}return;}}catch(e){console.error(e);}
  if(typeof tintTeam==='string')tintTeam=null;
  return prev(team);
})(applyClubTint);
// caixa de correio: cada lado com as suas mensagens
dailyFeed=(prev=>function(){
  if(!nt23Dual())return prev();
  const all=state.dailyNews??[],want=NT23.feed==='nt',tk=ibTasks,bk=ibBlockers,nf=newsFilter;
  state.dailyNews=all.filter(n=>nt23IsNt(n)===want);
  if(want){ibTasks=()=>[];ibBlockers=()=>[];newsFilter='all';}
  try{
    let h=prev();
    if(want){const c=nt21C();
      h=h.replace(/<div class="news-filters">[\s\S]*?<\/div>/,'').replace(/(<div class="ib-read" data-ib-open="\d+"><header>)[\s\S]*?(<div><small>)/,'$1<span class="nt23-fl big">'+flagIcon(c)+'</span>$2').replace(' · O meu clube</small>',' · Seleção '+esc(nt91De(c))+'</small>');}
    return h;
  }finally{state.dailyNews=all;ibTasks=tk;ibBlockers=bk;newsFilter=nf;}
})(dailyFeed);
// ---- páginas da seleção ----
function nt23NextLine(c){
  try{const x=nt21Next(c);if(!x)return 'Sem provas marcadas.';
    const lab=NT92_C[x.k].n+' '+x.y;
    if(x.E){const f=x.E.fx.filter(f=>(f.h===c||f.a===c)&&f.A==null).sort((a,b)=>a.d-b.d)[0];
      if(f)return lab+' · Próximo jogo: '+(f.h===c?f.a:f.h)+' ('+shortDate(f.d)+')';}
    return lab+' · começa a '+shortDate(x.d0);
  }catch{return '';}
}
function nt23Hero(c){
  const uc=userCoach(),e=state.nt20?.m?.[c],col=(NT607_COL[c]??['#2a4a6a'])[0];
  return '<section class="fx-hero nt21-hero" style="--h:'+col+'"><div class="fx-hero-id"><span class="nt21-flag">'+flagIcon(c)+'</span><div><span class="fx-kicker">Seleção · '+esc(nt21Fed(c))+'</span><h2>'+esc(c)+'</h2>'+
    '<p class="ck-sub">'+esc(nt23NextLine(c))+'</p><p class="ck-sub">Selecionador: '+coachLink(uc)+' · contrato até ao '+esc(nt20TargetLabel(e?.t))+' · objetivo: '+esc(NT20_T[nt20Tier(c)].goal.toLowerCase())+(unemp()?'':' · também treinas o '+esc(club(state.team)))+'</p></div></div></section>';
}
function nt23Today(){
  try{const h=nt21Page(),m=h.match(/(<section class="fx-month nt22-[\s\S]*?)<div class="pp-nav">/);return m?m[1]:'';}catch{return '';}
}
function nt23Callable(c){
  const st=nt21CallState(c),own=nt21S().call?.[c];
  // lista a meio de uma troca (tiraste um e ainda não chamaste outro): conta a tua lista, não a completada pelo adjunto
  const base=own&&(!st.E||own.length<12)?own:st.list??nt91Pick(c).sel.map(x=>x.id).filter(Number.isInteger);
  return {st,ids:base.filter(i=>state.players[i]).slice()};
}
function nt23PickScore(ids,c){
  const set=new Set(ids),day=healthDay(),fam=owningClub(state.team);
  let v=62;
  if(nt23Dual()){const own=ids.filter(i=>{const p=state.players[i];return p&&clubs[p.team]&&owningClub(p.team)===fam;}).length;v-=5*Math.max(0,own-4);}
  const top=state.players.filter(p=>!p.retired&&p.nationality===c&&p.role!=='GR'&&!injuredOn(p,day)).sort((a,b)=>b.rating-a.rating).slice(0,8);
  v-=5*top.filter(p=>!set.has(p.id)).length;
  v+=Math.min(9,3*ids.filter(i=>{const p=state.players[i];return p&&(p.age??30)<=23&&!(p.nt91?.c);}).length);
  return Math.max(10,Math.min(95,v));
}
function nt23W(v,f){return v>=75?(f?'Muito satisfeita':'Muito satisfeitos'):v>=58?(f?'Satisfeita':'Satisfeitos'):v>=42?(f?'Um pouco desiludida':'Um pouco desiludidos'):v>=25?(f?'Desiludida':'Desiludidos'):(f?'Muito desiludida':'Muito desiludidos');}
function nt23Conf(c){
  const S=nt21S(),cf=nt23Cf(),ap=cf.ap??nt23PickScore(nt23Callable(c).ids,c);
  const col=v=>v>=58?'#5fd38d':v>=42?'#ffd56e':'#f08a96';
  const bar=(l,v,f)=>'<div class="nt23-ln"><span>'+l+'</span><b style="color:'+col(v)+'">'+nt23W(v,f)+'</b></div><span class="nt21-bar big nt23-b"><span style="width:'+Math.round(v)+'%;background:'+col(v)+'"></span></span>';
  return '<div class="ck-grid"><section class="fx-month"><header><span>Federação</span><small>'+esc(nt21Fed(c))+'</small></header>'+bar('Forma de jogar',cf.fs,1)+bar('Resultados',S.conf,1)+
      '<p class="tr-how">A forma de jogar sobe com vitórias por muitos golos e com um sistema bem entrosado; os resultados são a confiança de sempre (vitórias, títulos, objetivo). No fim da prova do contrato a federação olha para as duas: três quartos para os resultados e um quarto para a forma de jogar.</p></section>'+
    '<section class="fx-month"><header><span>Adeptos</span></header>'+bar('Forma de jogar',cf.as,0)+bar('Escolhas do selecionador',ap,0)+
      '<p class="tr-how">Os adeptos gostam de golos e de uma seleção ofensiva. Nas escolhas contam os melhores jogadores do país que ficam de fora, os jovens que chamas pela primeira vez e, se também treinas um clube, quantos jogadores levas dele.</p></section></div>'+
    '<section class="fx-month"><header><span>O que se disse</span></header>'+(cf.L.length?'<ul class="nt23-l">'+cf.L.slice(-10).reverse().map(x=>'<li><small>'+shortDate(x.d)+'</small> '+esc(x.t)+'</li>').join('')+'</ul>':'<p class="fx-empty">Ainda sem jogos contigo como selecionador.</p>')+'</section>';
}
function nt23Obs(c){
  const S=nt21S(),F=NT23.f,day=healthDay(),obs=new Set(S.obs?.[c]??[]),{st,ids}=nt23Callable(c),called=new Set(ids),fam=owningClub(state.team);
  let L=state.players.filter(p=>!p.retired&&p.nationality===c);
  if(F.pos!=='all')L=L.filter(p=>p.role===F.pos);
  if(F.age!=='all'){const [a,b]=F.age.split('-').map(Number);L=L.filter(p=>(p.age??30)>=a&&(p.age??30)<=b);}
  if(F.cl==='com')L=L.filter(p=>clubs[p.team]);else if(F.cl==='sem')L=L.filter(p=>!clubs[p.team]);else if(F.cl==='meu')L=L.filter(p=>clubs[p.team]&&owningClub(p.team)===fam);
  if(F.obs)L=L.filter(p=>obs.has(p.id)||called.has(p.id));
  L.sort(F.sort==='age'?(a,b)=>(a.age??30)-(b.age??30)||b.rating-a.rating:F.sort==='caps'?(a,b)=>(b.nt91?.c??0)-(a.nt91?.c??0)||b.rating-a.rating:(a,b)=>b.rating-a.rating);
  const tot=L.length;L=L.slice(0,100);
  const sel=(k,opts)=>'<label>'+opts[0]+'<select data-nt23-f="'+k+'">'+opts[1].map(([v,t])=>'<option value="'+v+'"'+(String(F[k])===String(v)?' selected':'')+'>'+t+'</option>').join('')+'</select></label>';
  const filters='<div class="nt23-f">'+sel('pos',['Posição',[['all','Todas'],['GR','Guarda-redes'],['DefesaMedio','Defesa/Médio'],['Avancado','Avançado']]])+
    sel('age',['Idade',[['all','Todas'],['0-21','Até 21'],['0-23','Até 23'],['24-29','24 a 29'],['30-99','30 ou mais']]])+
    sel('cl',['Clube',[['all','Todos'],['com','Com clube'],['sem','Sem clube']].concat(unemp()?[]:[['meu','Do teu clube']])])+
    sel('sort',['Ordenar',[['r','Nível'],['age','Idade'],['caps','Internacionalizações']]])+
    sel('obs',['Mostrar',[[0,'Todos'],[1,'Observados e convocados']]])+'<span class="muted">'+tot+' jogadores</span></div>';
  const rows=L.map(p=>{const inj=injuredOn(p,day),on=called.has(p.id);
    return '<tr'+(on?' class="nt21-on"':'')+'><td><button class="nt23-star'+(obs.has(p.id)?' on':'')+'" data-nt23-obs="'+p.id+'" aria-pressed="'+obs.has(p.id)+'" title="Observar">★</button></td><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+(p.age??'—')+'</td>'+
      '<td>'+(clubs[p.team]?crestBadge(p.team,16)+' '+esc(club(p.team)):'Sem clube')+'</td><td>'+starRow(starsFromRating(p.rating))+'</td><td>'+(p.mr?Number(p.mr).toFixed(1).replace('.',','):'—')+'</td><td>'+(p.nt91?.c??0)+'</td><td>'+(p.nt91?.g??0)+'</td>'+
      '<td>'+(inj?'<span class="nt21-inj">Lesionado</span>':on?'<span class="nt23-tag">Convocado</span>':'')+'</td>'+
      '<td>'+(st.edit?'<button class="nt23-call'+(on?'':' add')+'" data-nt23-call="'+p.id+'">'+(on?'Tirar':'Chamar')+'</button>':'')+'</td></tr>';}).join('');
  return '<section class="fx-month"><header><span>Observação · jogadores '+esc(nt91De(c))+'</span><small>'+(st.edit?'chamar e tirar mexe na convocatória':'a convocatória está fechada até ao fim da prova')+'</small></header>'+filters+
    '<div class="scroll"><table class="fx-table nt21-t"><thead><tr><th></th><th>Jogador</th><th>Posição</th><th>Idade</th><th>Clube</th><th>Nível</th><th>Nota</th><th>Jogos</th><th>Golos</th><th></th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<p class="tr-how">★ = jogador em observação (fica na lista «Observados e convocados»). «Chamar» junta-o à tua convocatória (3 guarda-redes e 9 de campo); os lugares que faltarem são completados pelo adjunto.</p></section>';
}
function nt23ClubBox(){
  if(!nt23Forced())return '';
  const S=nt21S();
  return '<section class="fx-month"><header><span>Convites de clubes</span></header><div class="nt21-ms">'+[[0,'Aceito convites'],[1,'Não quero convites']].map(([k,v])=>'<button class="'+(!!S.noClub===!!k?'on':'')+'" data-nt23="noclub:'+k+'">'+v+'</button>').join('')+'</div>'+
    '<p class="tr-how">Com «Não quero convites» os clubes deixam de te convidar e ficas só com a seleção.</p></section>';
}
function nt23QuitBox(c){
  return '<section class="fx-month"><header><span>Demissão</span></header><p class="tr-how">Deixas a seleção '+esc(nt91De(c))+'. A federação escolhe outro selecionador e não te volta a convidar nesta época nem na seguinte. '+(unemp()?'Ficas sem equipa.':'O '+esc(club(state.team))+' não muda.')+'</p>'+
    '<div class="nt21-ms">'+(NT23.quit?'<button data-nt23="quit0">Cancelar</button><button class="nt23-red" data-nt23="quit2">Confirmar: deixo a seleção</button>':'<button class="nt23-red" data-nt23="quit1">Demitir-me da seleção</button>')+'</div></section>';
}
function nt23Page(c){
  nt20Ensure();nt21S();
  const pg=NT23.pg;
  if(pg==='geral'||pg==='comp'||pg==='rec'){const o=NT91.sub;NT91.sub=pg;let h;try{h=nt91Page(c);}finally{NT91.sub=o;}return '<div class="nt23-page">'+h.replace(/<div class="pp-nav">[\s\S]*?<\/div>/,'')+'</div>';}
  let body;
  if(pg==='mail'){NT23.feed='nt';try{body=dailyFeed();}finally{NT23.feed='club';}}
  else if(pg==='tac')body=nt21Tac(c);
  else if(pg==='games')body=nt21Games(c);
  else if(pg==='fed')body=nt21FedPage(c)+nt21ModeBox()+nt23ClubBox()+nt23QuitBox(c);
  else if(pg==='conf')body=nt23Conf(c);
  else if(pg==='obs')body=nt23Obs(c);
  else body=nt21Call(c);
  const today=pg==='mail'||pg==='call'||pg==='games'?nt23Today():'';
  return '<div class="fx-page nt21-page nt23-page">'+nt23Hero(c)+today+body+'</div>';
}
renderView=(prev=>function(){
  try{
    if(state?.coachProfileDone&&nt21C()){
      if(NT21V.on){NT23.side='nt';NT23.on=true;NT23.pg={call:'call',tac:'tac',games:'games',fed:'fed'}[NT21V.sub]??'call';NT21V.on=false;}
      // «Deve responder» e ligações para uma mensagem do outro lado: muda de lado
      if(nt23Dual()&&tab===tabs[0]&&ibSel!=null){
        const k=String(ibSel),n=k.startsWith('n')?(state.dailyNews??[]).find(x=>x.id===Number(k.slice(1))):null;
        if(NT23.side==='club'&&!NT23.on&&n&&nt23IsNt(n)){NT23.side='nt';NT23.on=true;NT23.pg='mail';}
        else if(NT23.side==='nt'&&NT23.on&&NT23.pg==='mail'&&(k.startsWith('t')||(n&&!nt23IsNt(n)))){NT23.side='club';NT23.on=false;}
      }
    }
  }catch(e){console.error(e);}
  prev();
  try{
    if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary||!state.coachProfileDone)return;
    const c=nt21C();
    if(c&&nt23Side()==='nt'&&NT23.on&&playerPageId==null&&coachPageId==null&&tab!=='Ficha do clube'&&!(NT23.pg==='mail'&&unemp())){
      const app=document.querySelector('.app-content');if(app){app.innerHTML=nt23Page(c);}
    }
    if(c&&nt23Dual()&&tab==='Treinador'&&coachPageId==null&&playerPageId==null){
      const app=document.querySelector('.app-content');
      if(app&&!app.querySelector('.nt23-cq'))app.insertAdjacentHTML('beforeend','<section class="fx-month nt23-cq"><header><span>Demitir-me do clube</span></header><p class="tr-how">Deixas o '+esc(club(state.team))+' e continuas como selecionador '+esc(nt91De(c))+'. Os convites de clubes chegam depois pela tua reputação.</p>'+
        '<div class="nt21-ms">'+(NT23.qc?'<button data-nt23="cq0">Cancelar</button><button class="nt23-red" data-nt23="cq2">Confirmar: deixo o '+esc(club(state.team))+'</button>':'<button class="nt23-red" data-nt23="cq1">Demitir-me do clube</button>')+'</div></section>');
    }
  }catch(e){console.error(e);}
})(renderView);
// ---- ações ----
function nt23Quit(c){
  const S=nt21S(),uc=userCoach();if(!uc||uc.nt!==c)return;
  uc.nt=null;(uc.ntOut??=[]).push({c,y:state.year});uc.rep=Math.max(0,(uc.rep??0)-1);S.ref[c]=state.year+1;
  const nw=nt20Pick(c,[uc.id]);nt20Appoint(c,nw,state.year+1);
  NT23.side='club';NT23.on=false;NT23.quit=0;tab=tabs[0];
  pushNews({kind:'nt91',mine:true,team:state.team,nt23:0,subj:'Deixas a seleção '+nt91De(c),text:'Apresentaste a demissão de selecionador '+nt91De(c)+'. A '+nt21Fed(c)+' escolheu '+coachName(nw)+' para o teu lugar.'+(unemp()?' Ficas sem equipa: os convites de clubes chegam pela tua reputação.':' Continuas no '+club(state.team)+'.')});
}
function nt23QuitClub(){
  const old=state.team,uc=userCoach(),c=nt21C();if(!uc||unemp())return;
  pushNews({kind:'board',mine:true,team:old,text:'Deixaste o comando técnico do '+club(old)+'. Continuas como selecionador '+nt91De(c)+'.'});
  uc.rep=Math.max(0,(uc.rep??0)-1);closeStint(uc,'Demitiu-se');
  state.unemployed={since:state.today,old,offers:[],refused:[]};state.sackOffers=null;state.bdLadder={stage:0};
  try{cvOpen(old,'saída');}catch(e){console.error(e);}
  NT23.qc=0;NT23.side='nt';NT23.on=true;NT23.pg='mail';tab=tabs[0];
}
function nt23CallToggle(c,id){
  const S=nt21S(),{st,ids}=nt23Callable(c),p=state.players[id];if(!p||!st.edit)return;
  const i=ids.indexOf(id);
  if(i>=0)ids.splice(i,1);
  else{const gk=ids.filter(x=>state.players[x]?.role==='GR').length,fp=ids.length-gk;
    if(p.role==='GR'&&gk>=3)return message('Já tens 3 guarda-redes: tira um primeiro.');
    if(p.role!=='GR'&&fp>=9)return message('Já tens 9 jogadores de campo: tira um primeiro.');
    ids.push(id);}
  S.call[c]=ids;NT21V.d=null;
  if(st.E)nt21SetRoster(st.E,c,nt21Build(c,st.E.d0,ids));
  commit(i>=0?p.name+' sai da convocatória.':p.name+' entra na convocatória.');
}
// regras: sem mexer na convocatória no dia de um jogo do clube; botões antigos abrem o lado da seleção
function nt23Hook(t,v){
  const c=nt21C();if(!c)return false;
  if(v==='open'||v==='call'){NT23.side='nt';NT23.on=true;NT23.pg='call';NT21V.on=false;NT21V.d=null;coachPageId=null;playerPageId=null;prematchOpen=false;render();document.querySelector('.app-content')?.scrollTo?.(0,0);return true;}
  if(nt23Dual()&&(t.dataset.nt21P||v==='save'||v==='auto')&&b86MatchToday()){message('Hoje o '+club(state.team)+' joga: a convocatória não muda no dia de um jogo do clube.');return true;}
  return false;
}
window.addEventListener('click',e=>{
  if(!state)return;
  const t=e.target.closest?.('[data-nt23-side],[data-nt23-pg],[data-nt23],[data-nt23-obs],[data-nt23-call],[data-nav-league],[data-nav-cup],[data-nav-euro],[data-nav-am],[data-nav-tab],[data-nav-nt],[data-act="tab"],[data-news-readall]');
  if(!t)return;
  if(t.matches('[data-news-readall]')){
    if(!(nt23Dual()&&NT23.on&&nt23Side()==='nt'))return;
    e.preventDefault();e.stopImmediatePropagation();
    for(const n of state.dailyNews??[])if(ixUnread(n)&&nt23IsNt(n))ixMarkRead(n.id);
    commit();return;
  }
  if(!t.matches('[data-nt23-side],[data-nt23-pg],[data-nt23],[data-nt23-obs],[data-nt23-call]')){NT23.on=false;return;}
  e.preventDefault();e.stopImmediatePropagation();
  const c=nt21C();if(!c)return;
  if(t.dataset.nt23Side){
    const v=t.dataset.nt23Side;NT23.side=v;ibSel=null;ibUserPick=false;playerPageId=null;coachPageId=null;
    if(v==='nt'){NT23.on=true;NT23.pg='mail';}else{NT23.on=false;tab=tabs[0];}
    render();document.querySelector('.app-content')?.scrollTo?.(0,0);return;
  }
  if(t.dataset.nt23Pg){
    const v=t.dataset.nt23Pg;playerPageId=null;coachPageId=null;
    if(v==='coach'){NT23.on=false;tab='Treinador';render();return;}
    if(v==='vagas'){NT23.on=false;tab='Mercado';try{marketView='coaches';}catch{}render();return;}
    NT23.on=true;NT23.pg=v;NT23.quit=0;if(v==='mail'&&unemp())tab=tabs[0];
    render();document.querySelector('.app-content')?.scrollTo?.(0,0);return;
  }
  if(t.dataset.nt23Obs){const S=nt21S(),id=Number(t.dataset.nt23Obs),L=(S.obs??={})[c]??=[],i=L.indexOf(id);if(i>=0)L.splice(i,1);else L.push(id);commit();return;}
  if(t.dataset.nt23Call){
    if(nt23Dual()&&b86MatchToday())return message('Hoje o '+club(state.team)+' joga: a convocatória não muda no dia de um jogo do clube.');
    nt23CallToggle(c,Number(t.dataset.nt23Call));return;
  }
  const v=t.dataset.nt23;
  if(v==='quit1'){NT23.quit=1;render();return;}
  if(v==='quit0'){NT23.quit=0;render();return;}
  if(v==='quit2'){nt23Quit(c);commit('Deixaste de ser selecionador '+nt91De(c)+'.');return;}
  if(v==='cq1'){NT23.qc=1;render();return;}
  if(v==='cq0'){NT23.qc=0;render();return;}
  if(v==='cq2'){nt23QuitClub();commit('Deixaste o clube. Continuas como selecionador.');return;}
  if(v&&v.startsWith('noclub:')){const S=nt21S();S.noClub=v.endsWith('1');commit(S.noClub?'Os clubes deixam de te convidar.':'Os clubes podem voltar a convidar-te.');return;}
},true);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.dataset?.nt23F)return;
  e.stopImmediatePropagation();
  const k=el.dataset.nt23F;NT23.f[k]=k==='obs'?Number(el.value):el.value;render();
},true);
// confiança: federação e adeptos
nt21After=(prev=>function(E,f,c){
  prev(E,f,c);
  try{
    if(f.A==null)return;
    const S=nt21S(),cf=nt23Cf(),key=E.k+E.y,cl=v=>Math.max(5,Math.min(98,v));
    if(!cf.E[key]){cf.E[key]=1;const ids=(E.ro[c]??[]).map(x=>x.id).filter(Number.isInteger);cf.ap=nt23PickScore(ids,c);nt23Crit(E,c,ids);}
    const me=f.h===c?f.A:f.B,them=f.h===c?f.B:f.A,d=me-them,k=nt20Res(f,c),mb={mof:2,of:1,eq:0,def:-1,mdef:-2}[S.ment]??0,opp=f.h===c?f.a:f.h;
    const a0=cf.as;
    cf.fs=cl(cf.fs+Math.max(-3,Math.min(3,d))*1.2+(k==='w'?1:k==='l'?-1.5:0)+((S.fam?.[S.sys]??50)>=70?.5:0));
    cf.as=cl(cf.as+Math.max(-6,Math.min(6,(me-3)*1.3+(d>0?1.5:d<0?-2:0)+mb)));
    cf.ap=cl((cf.ap??60)+(k==='w'?1:k==='l'?-1.5:0));
    const say=cf.as-a0>=3?'os adeptos gostaram do que viram':cf.as-a0<=-3?'os adeptos saíram desiludidos':k==='w'?'vitória sem encantar':k==='l'?'derrota que pesa na federação':'empate sem história';
    cf.L.push({d:state.today,t:c+' '+me+'–'+them+' '+opp+': '+say+'.'});if(cf.L.length>30)cf.L.splice(0,cf.L.length-30);
  }catch(e){console.error(e);}
})(nt21After);
function nt23Crit(E,c,ids){
  if(!nt23Dual())return;
  const fam=owningClub(state.team),day=healthDay(),set=new Set(ids);
  const own=ids.map(i=>state.players[i]).filter(p=>p&&clubs[p.team]&&owningClub(p.team)===fam);
  if(own.length<6)return;
  const low=Math.min(...own.map(p=>p.rating));
  const alt=state.players.filter(p=>!p.retired&&p.nationality===c&&!set.has(p.id)&&!injuredOn(p,day)&&p.rating>=low&&!(clubs[p.team]&&owningClub(p.team)===fam)).sort((a,b)=>b.rating-a.rating);
  if(!alt.length)return;
  const S=nt21S(),cf=nt23Cf();
  cf.ap=Math.max(5,(cf.ap??60)-10);S.conf=Math.max(0,S.conf-3);
  cf.L.push({d:state.today,t:'Críticas à convocatória: '+own.length+' jogadores do '+club(state.team)+'.'});
  pushNews({kind:'nt91',mine:true,team:state.team,nt23:1,subj:'Críticas à convocatória '+nt91De(c),
    text:'A imprensa critica a convocatória '+nt91De(c)+' para '+nt92O(E)+' '+nt92Lab(E)+': '+own.length+' dos 12 jogadores são do '+club(state.team)+', o clube que também treinas, e ficaram de fora '+nt92List(alt.slice(0,2).map(p=>p.name))+'. Os adeptos não gostaram e a federação também reparou.'});
}
nt21Judge=(prev=>function(E,c,final){
  const S=nt21S(),cf=nt23Cf(),old=S.conf,mix=Math.round(old*.75+cf.fs*.25);
  S.conf=mix;
  try{prev(E,c,final);}finally{S.conf=Math.max(0,Math.min(100,old+(S.conf-mix)));}
})(nt21Judge);
nt21Take=(prev=>function(c,how){
  prev(c,how);
  try{const S=nt21S();S.cf={fs:60,as:60,ap:null,L:[],E:{}};NT23.side='nt';NT23.on=true;NT23.pg='mail';}catch(e){console.error(e);}
})(nt21Take);
// aviso na convocatória: muitos jogadores do teu clube
nt21Call=(prev=>function(c){
  let h=prev(c);
  try{
    if(!nt23Dual())return h;
    const fam=owningClub(state.team),D=NT21V.d??new Set();
    const n=[...D].filter(i=>{const p=state.players[i];return p&&clubs[p.team]&&owningClub(p.team)===fam;}).length;
    if(n>=6)h=h.replace('<div class="scroll">','<p class="nt23-warn">Tens '+n+' jogadores do '+esc(club(state.team))+' na lista. Se houver no país jogadores do mesmo nível que ficam de fora, a imprensa e os adeptos vão criticar.</p><div class="scroll">');
    if(b86MatchToday())h=h.replace('<div class="scroll">','<p class="nt23-warn">Hoje o '+esc(club(state.team))+' joga: a convocatória não pode mudar hoje.</p><div class="scroll">');
  }catch(e){console.error(e);}
  return h;
})(nt21Call);
// clube: quantos jogos falham os convocados
nt92NewsStart=(prev=>function(E){
  const n0=state.newsSeq??0;
  prev(E);
  try{
    if(unemp()){state.dailyNews=(state.dailyNews??[]).filter(n=>!(n.id>n0&&n.kind==='nt91'&&/falha/.test(n.text??'')));return;}
    const from=E.d0-NT92_D,to=nt92Last(E);
    const games=teamCalendar().filter(g=>{const d=g.day??(()=>{try{return fixtureDay(g);}catch{return null;}})();return d!=null&&d>=from&&d<=to&&!g.played&&g.score==null;}).length;
    for(const n of state.dailyNews??[])if(n.id>n0&&n.kind==='nt91'&&/falha/.test(n.text??'')&&!/jogos marcados/.test(n.text)){
      n.text+=games?' Nesse período o '+club(state.team)+' tem '+games+(games===1?' jogo marcado.':' jogos marcados.'):' O '+club(state.team)+' não tem jogos marcados nesse período.';
    }
  }catch(e){console.error(e);}
})(nt92NewsStart);
// Só seleção: sem convites de clubes se não quiseres
ueMakeOffer=(prev=>function(day){if(nt21S()?.noClub&&nt21C())return;return prev(day);})(ueMakeOffer);
// «Avançar dia» corre mais tempo em Só seleção e pára nas mensagens da seleção
ixWatch=(prev=>function(){const w=prev();try{w.nt=(state.dailyNews??[]).filter(n=>n.mine&&n.kind==='nt91').length;w.ue=unemp()?.offers?.length??0;}catch{w.nt=0;w.ue=0;}return w;})(ixWatch);
// sem clube: nada de propostas pelos jogadores do clube que já não treinas
trOfferNews=(prev=>function(...a){if(unemp())return;return prev(...a);})(trOfferNews);
ixShouldStop=(prev=>function(before){
  try{if(unemp()&&state&&!state.match&&!state.matchSummary&&!titleOpen&&dayButtonLabel()==='Avançar dia'){const now=ixWatch();return now.nt>(before?.nt??0)||now.ue>(before?.ue??0);}}catch{}
  if(prev(before))return true;
  try{if(nt21C()&&before?.nt!=null&&ixWatch().nt>before.nt)return true;}catch{}
  return false;
})(ixShouldStop);
function nt23Cap(){return unemp()?150:45;}
dayAction=(prev=>function(...a){
  try{if(state&&nt21C()&&nt23Side()==='nt'&&!ixRun){NT23.on=true;NT23.pg='mail';}}catch{}
  return prev(...a);
})(dayAction);
"""

CSS = r"""
/* ===== V6.23 · Clube e seleção ===== */
.su23-modes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:10px 0}
.su23-mode{display:flex;gap:10px;align-items:flex-start;text-align:left;padding:10px 14px;border:1px solid rgba(255,255,255,.16);border-radius:10px;background:rgba(18,24,38,.85);color:inherit;cursor:pointer}
.su23-mode.on{border-color:#ffd56e;background:rgba(255,213,110,.1)}
.su23-mode i{width:16px;height:16px;border-radius:50%;border:2px solid #8a93a6;flex:none;margin-top:3px}
.su23-mode.on i{border-color:#ffd56e;background:radial-gradient(#ffd56e 45%,transparent 50%)}
.su23-mode b{display:block;font-size:1rem}
.su23-mode small{display:block;opacity:.8;font-size:.82rem;line-height:1.3;margin-top:2px}
.su23-fl svg,.su23-fl img{width:34px;height:auto;display:block;border-radius:2px}
.su23-big{display:block;margin:0 auto}
.su23-big svg,.su23-big img{width:130px;height:auto;display:block;margin:0 auto;border-radius:4px;box-shadow:0 4px 14px rgba(0,0,0,.5)}
.su23-globe{font-size:1.6rem;line-height:1}
.su23-globe.big{font-size:4rem}
.su23-kit{margin:10px 0 0;text-align:center}
.su23-kit img{width:140px;height:140px;object-fit:contain}
.su23-kit figcaption{font-size:.8rem;opacity:.75}
.su23-bar{display:flex;align-items:center;gap:12px;padding:10px 14px;margin-top:12px;border:1px solid rgba(255,213,110,.4);border-radius:12px;background:rgba(18,24,38,.9)}
.su23-slot{display:flex;align-items:center;gap:10px;padding:6px 12px;border:1px solid rgba(255,255,255,.18);border-radius:10px;background:rgba(255,255,255,.03);color:inherit;min-width:240px;text-align:left;cursor:pointer}
.su23-slot.on{border-color:#ffd56e}
.su23-slot.empty{border-style:dashed;opacity:.8}
.su23-slot small{display:block;font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;opacity:.75}
.su23-gap{flex:1}
.su23-free p{margin:8px 0;max-width:760px}
.su23-ntb .su23-globe{font-size:1.3rem}
.nt23-free{display:flex;align-items:center;gap:10px;padding:8px 10px}
.nt23-free b{font-size:1rem}
.nt23-sw{display:grid;grid-template-columns:1fr 1fr;gap:4px;margin:0 0 10px;padding:4px;border-radius:10px;background:rgba(0,0,0,.35)}
.nt23-sw.one{grid-template-columns:1fr}
.nt23-sw>button,.nt23-sw>span{position:relative;display:flex;flex-direction:column;align-items:center;gap:3px;padding:7px 4px;border-radius:8px;border:0;background:transparent;color:#d4dae5;font-size:.8rem;cursor:pointer;min-width:0}
.nt23-sw>button b,.nt23-sw>span b{font-weight:700;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nt23-sw>span small{opacity:.75;font-size:.72rem}
.nt23-sw .on{background:rgba(255,213,110,.16);color:#ffd56e;box-shadow:inset 0 0 0 1px rgba(255,213,110,.6)}
.nt23-sw em{position:absolute;top:3px;right:6px;font-style:normal;background:#b8283b;color:#fff;border-radius:999px;padding:0 6px;font-size:.72rem;font-weight:700}
.nt23-fl svg,.nt23-fl img{width:34px;height:auto;display:block;border-radius:2px}
.nt23-fl.big svg,.nt23-fl.big img{width:54px}
#app .nt23-f{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end;margin:4px 0 10px}
#app .nt23-f label{display:flex;flex-direction:column;gap:2px;font-size:.8rem}
#app .nt23-star{width:24px;height:24px;border:1px solid rgba(255,255,255,.25);border-radius:5px;background:transparent;color:#8a93a6;padding:0;cursor:pointer}
#app .nt23-star.on{color:#111;background:#ffd56e;border-color:#ffd56e}
#app .nt23-call{padding:3px 10px;font-size:.8rem}
#app .nt23-call.add{border-color:rgba(255,213,110,.6)}
#app .nt23-tag{font-size:.75rem;font-weight:700;color:#ffd56e}
#app .nt23-ln{display:flex;justify-content:space-between;gap:10px;margin-top:8px}
#app .nt23-b{margin:4px 0 6px}
#app .nt23-l{margin:4px 0;padding-left:18px}
#app .nt23-l li{margin:3px 0}
#app .nt23-l small{opacity:.7;margin-right:6px}
#app .nt23-warn{margin:6px 0;padding:6px 10px;border-left:3px solid #ffb36e;background:rgba(255,179,110,.08)}
#app .nt23-red{border-color:rgba(224,90,106,.6);color:#ffb3bd}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
# botões antigos da V6.21 (Seleção › abrir/convocatória) e regra do dia de jogo do clube
once("const S=nt21S(),c=nt21C(),v=t.dataset.nt21;",
     "const S=nt21S(),c=nt21C(),v=t.dataset.nt21;\n  if(typeof nt23Hook==='function'&&nt23Hook(t,v))return;", 'hook')
once("if(run.n>=45||ixShouldStop(run.before))",
     "if(run.n>=(typeof nt23Cap==='function'?nt23Cap():45)||ixShouldStop(run.before))", 'cap')
OUT.write_text(html, encoding="utf-8")
print("V6.23 aplicado: clube e seleção, cada um no seu sítio")
