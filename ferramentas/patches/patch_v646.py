"""V6.46 · Transferências (parte 3 de 3 da prévia aprovada versoes/previa_noticias.html, «1A»):
- cada transferência com notícia própria (as do teu clube, as do teu país com valor ou com um clube da 1.ª divisão,
  as de mais de 50 mil € e as de jogadores de seleção) passa a ter título de jornal, faixa com os dois emblemas, o valor e o contrato, a ficha do jogador (época
  passada, nota, salário, seleção) e um artigo montado por partes: quem é o jogador, porque o clube compra (posição em
  falta, projeto com investidor, nível), porque o outro vende (excedentário, último ano de contrato, contas, pediu
  para sair, titular) e como reagem (rivais, regresso, chegada de um jogador de nível, jovens, veteranos);
- as outras (pequenas, de outros países) juntam-se no «Resumo do mercado» (tabela Jogador · De · Para · Valor), que
  sai quando há 3 ou mais, ao fim de uma semana ou no fecho da janela;
- o contexto do negócio é guardado no momento da transferência (`t.x46`) e apagado quando a notícia sai;
- deixa de haver o limite de 4 notícias de transferências por dia (até 6 com notícia própria; as outras vão para o
  resumo) e os negócios dos outros clubes no dia de uma venda tua já não se perdem (contador próprio `state.tf46.c`)."""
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
// ===== V6.46 · Transferências: notícias montadas por partes e resumo do mercado =====
const TF46={cap:6,big:50000,rows:40};
function tf46S(){const S=state.tf46??={q:[],c:null,lt:{}};S.q??=[];S.lt??={};return S;}
function tf46Pelo(id){return jrPl(id)?'pelos '+club(id).slice(3):jrFem(id)?'pela '+club(id):'pelo '+club(id);}
function tf46No(id,cap){const s=jrPl(id)?'nos '+club(id).slice(3):jrFem(id)?'na '+club(id):'no '+club(id);return cap?s.charAt(0).toUpperCase()+s.slice(1):s;}
const TF46_ART={'Países Baixos':'os','Ucrânia':'a','Bélgica':'a','Nova Zelândia':'a','Venezuela':'a','Grã-Bretanha':'a','França':'a'};
function tf46Art(c){return NB40_ART[c]??TF46_ART[c]??'';}
function tf46OC(c){const a=tf46Art(c);return (a?a+' ':'')+c;}
function tf46De(c){const a=tf46Art(c);return (a==='o'?'do ':a==='a'?'da ':a==='os'?'dos ':'de ')+c;}
function tf46Por(c){const a=tf46Art(c);return (a==='o'?'pelo ':a==='a'?'pela ':a==='os'?'pelos ':'por ')+c;}
function tf46Plural(p){return p.role==='GR'?'guarda-redes':p.role==='Avancado'?'avançados':'defesas e médios';}
function tf46End(y){return y+'/'+String((y+1)%100).padStart(2,'0');}
function tf46Join(L){return L.length<2?L.join(''):L.slice(0,-1).join(', ')+' e '+L.at(-1);}
function tf46Seed(...a){let h=2166136261;for(const x of a){h^=(Number(x)||0)&0xffffffff;h=Math.imul(h,16777619);}return h>>>0;}
function tf46Pick(L,seed,key){const S=tf46S();let i=seed%L.length;if(L.length>1&&S.lt[key]===i)i=(i+1)%L.length;S.lt[key]=i;return L[i];}
function tf46Place(id){
  const c=clubs[id];if(!c)return '';
  let s=leagues[c.group]??'';
  try{const T=table(c.group),i=T.findIndex(r=>r.id===id);if(i>=0&&T[i].j>0)s+=' · '+(i+1)+'.º';}catch{}
  return s;
}
// contexto do negócio, tirado antes de o jogador mudar de clube
function tf46Ctx(p,buyer){
  const seller=p.team,x={};
  try{
    if(clubs[seller]){
      const L=trAiListing(p);
      if(L)x.w=L.why==='O clube precisa de dinheiro'?'d':L.why==='Excedentário no plantel'?'e':L.why==='Último ano de contrato'?'u':L.why==='Pediu para sair'?'s':L.kind==='emprest'?'j':'';
      if(p.contractEnd===state.year)x.u=1;
      if(state.crisis?.[owningClub(seller)])x.cr=1;
      const same=squad(seller).filter(q=>!q.retired&&q.role===p.role).sort((a,b)=>b.rating-a.rating);x.rk=same.indexOf(p);
      x.k=1+(state.playerSeasons??[]).filter(r=>r.id===p.id&&r.clubs?.includes(seller)).length;
    }
    if(clubs[buyer]){
      const nd=clubNeeds(buyer).find(n=>n.role===p.role);if(nd)x.n=nd.kind==='falta'?'f':'m';
      if(prjOf(buyer))x.pj=1;
      x.lb=Math.round(teamLevel(buyer));
      if((state.playerSeasons??[]).some(r=>r.id===p.id&&r.clubs?.includes(buyer))||(state.transfers??[]).some(t=>t.player===p.id&&t.seller===buyer))x.bk=1;
    }
  }catch(e){console.error(e);}
  return x;
}
completeTransfer=(prev=>function(p,buyer,fee,years){
  let x=null;try{if(state&&p)x=tf46Ctx(p,buyer);}catch{}
  const r=prev(p,buyer,fee,years);
  try{const t=state.transfers?.at(-1);if(x&&t&&t.player===p.id&&t.buyer===buyer)t.x46=x;}catch{}
  return r;
})(completeTransfer);
// título e artigo
function tf46Text(t,p,x,A,B){
  const P=p.name,age=p.age,pos=nb40Pos(p),F=t.fee,free=A==null,cA=free?'':nb40Ctry(A),cB=nb40Ctry(B),abroad=!free&&cA&&cB&&cA!==cB;
  const rival=!free&&frRival(A,B),back=!!x.bk,young=age<=21,vet=age>=33,big=F>=100000,caps=p.nt91?.c??0,cg=p.nt91?.g??0,nat=p.nationality??'';
  const seed=tf46Seed(p.id,Math.round((t.day??state.today)/DAY)),end='até '+tf46End(p.contractEnd),Bo=jrO(B,true);
  const tags=[];if(free)tags.push('Sem clube');if(back)tags.push('Regresso');if(rival)tags.push('Rival');if(caps)tags.push('Internacional');if(young)tags.push('Jovem');else if(vet)tags.push('Veterano');
  let ctx,L;
  if(back)ctx='bk',L=[P+' regressa '+jrAo(B),P+' está de volta '+jrAo(B)];
  else if(rival)ctx='rv',L=[P+' troca '+jrO(A)+' pelo rival '+club(B),'Entre rivais: '+P+' deixa '+jrO(A)+' e assina '+tf46Pelo(B)];
  else if(free)ctx='fr',L=[club(B)+' contrata '+P+', que estava sem clube',P+' assina '+tf46Pelo(B)+' a custo zero',P+' volta a ter clube e assina '+tf46Pelo(B)];
  else if(big)ctx='bg',L=[club(B)+' paga '+cash(F)+' por '+P,'Negócio de '+cash(F)+': '+P+' troca '+jrO(A)+' '+tf46Pelo(B)];
  else if(caps&&nat)ctx='nt',L=[P+', internacional '+tf46Por(nat)+', reforça '+jrO(B),club(B)+' contrata o internacional '+P];
  else if(young)ctx='yg',L=[club(B)+' aposta em '+P+', de '+age+' anos',P+', de '+age+' anos, troca '+jrO(A)+' '+tf46Pelo(B)];
  else if(vet)ctx='vt',L=[P+' muda-se para '+jrO(B)+' aos '+age+' anos','Aos '+age+' anos, '+P+' assina '+tf46Pelo(B)];
  else if(abroad)ctx='ab',L=[P+' deixa '+tf46OC(cA)+' e assina '+tf46Pelo(B),club(B)+' vai buscar '+P+' '+jrAo(A)];
  else ctx='df',L=[club(B)+' contrata '+P+' '+jrAo(A),P+' troca '+jrO(A)+' '+tf46Pelo(B),P+' é reforço '+jrDo(B),P+' deixa '+jrO(A)+' e assina '+tf46Pelo(B)];
  const subj=tf46Pick(L,seed,'s'+ctx);
  const open=({bk:['Regresso a casa.',P+' volta a um clube que conhece bem.'],
    rv:['Transferência entre rivais.','Mudança de cores entre dois rivais.'],
    fr:[Bo+' resolve uma vaga no plantel sem pagar transferência.',''],
    bg:['É um dos negócios mais altos do mercado.',Bo+' fez um investimento forte.'],
    nt:[Bo+' contrata um jogador com experiência de seleção.',''],
    yg:[Bo+' olha para o futuro.','Uma aposta para os próximos anos.'],
    vt:['A experiência continua a ter mercado.',''],
    ab:[Bo+' vai ter um '+pos+' vindo '+tf46De(cA)+'.',''],
    df:['','Mais um reforço para '+jrO(B)+'.']})[ctx];
  const op=tf46Pick(open,seed>>>3,'o'+ctx);
  let core;const who=(op.includes(pos)?'de ':pos+' de ')+age+' anos';
  if(free)core=P+', '+who+', estava sem clube e assina '+tf46Pelo(B)+' '+end+'.';
  else if(F>0&&seed%2&&!op.startsWith(Bo))core=Bo+' pagou '+cash(F)+' '+jrAo(A)+' por '+P+', '+who+', que assina '+end+'.';
  else core=P+', '+who+', deixa '+jrO(A)+((x.k??1)>=2?' ao fim de '+x.k+' épocas':'')+' e assina '+tf46Pelo(B)+' '+end+(F?', num negócio de '+cash(F):', sem custos de transferência')+'.';
  let st='';
  try{const ps=(state.playerSeasons??[]).find(r=>r.id===p.id&&r.year===state.year-1);
    if(ps&&ps.gamesPlayed>0)st='Na última época fez '+ps.gamesPlayed+(ps.gamesPlayed===1?' jogo':' jogos')+(p.role==='GR'?(ps.saves?' e '+ps.saves+' defesas':''):ps.goals?' e '+ps.goals+(ps.goals===1?' golo':' golos'):', sem marcar')+'.';
    else if((p.gamesPlayed??0)>=3)st=nb40Stats(p);
    else{const s=Math.round(starsFromRating(p.rating));
      st=age>=34&&s>=3?'Aos '+age+' anos, continua a jogar a bom nível.':young?(s>=3?'É um dos jovens mais promissores da modalidade.':''):s>=5?'É um dos melhores jogadores do mundo na posição.':s>=4?'É um jogador de primeira linha.':'';}}catch{}
  const cp=caps&&nat?'Soma '+caps+(caps===1?' jogo':' jogos')+' '+tf46Por(nat)+(cg?', com '+cg+(cg===1?' golo':' golos'):'')+'.':'';
  let why='';
  if(x.pj)why=Bo+', que tem um projeto com investidor, continua a reforçar-se para subir de patamar.';
  else if(x.n==='f')why='Chega para preencher uma vaga: '+jrO(B)+' tinha poucos '+tf46Plural(p)+' no plantel.';
  else if(x.lb!=null&&p.rating>=x.lb+6)why='Chega para ser uma das figuras da equipa.';
  else if(x.n==='m')why='Chega para disputar a titularidade.';
  else if(x.lb!=null&&p.rating<=x.lb-8)why='Chega para dar mais opções ao plantel.';
  let sell='';
  if(!free){const Ao=jrO(A,true);
    if(x.w==='d'||x.cr)sell=tf46Pick([Ao+' precisava de dinheiro e a venda ajuda a equilibrar as contas.','Com as contas no vermelho, '+jrO(A)+' não podia recusar.'],seed,'sd');
    else if(x.w==='e')sell=tf46No(A,true)+' tinha pouco espaço'+(x.rk>=1?': era só a '+(x.rk+1)+'.ª opção para a posição.':'.');
    else if(x.w==='s')sell='Tinha pedido para sair e '+jrO(A)+' acabou por aceitar.';
    else if(x.u||x.w==='u')sell='Estava no último ano de contrato e '+jrO(A)+(F?' preferiu receber já algum dinheiro.':' deixou-o sair sem custos.');
    else if(x.w==='j')sell=Ao+' tem vários jovens na posição e abriu-lhe a porta.';
    else if(x.rk===0||x.rk===1)sell=Ao+' perde um titular'+(F?', mas encaixa '+cash(F)+'.':'.');
    else if(x.rk!=null&&x.rk>1)sell=Ao+' não fez força para o segurar.';
  }
  let re='';
  if(rival)re='Os adeptos '+jrDo(A)+' não gostaram de ver o jogador passar para o lado do rival.';
  else if(back)re=tf46No(B,true)+', o regresso foi bem recebido pelos adeptos.';
  else if(x.lb!=null&&p.rating>=x.lb+6&&why!=='Chega para ser uma das figuras da equipa.')re=tf46No(B,true)+', a chegada de um jogador deste nível foi recebida com entusiasmo.';
  else if(young&&(p.potential??0)>=(x.lb??60)+4)re=tf46No(B,true)+' acreditam que pode chegar longe.';
  else if(vet)re=tf46No(B,true)+' contam com a experiência dele para ajudar os mais novos.';
  const p1=[op,core,st,cp,why].filter(Boolean).join(' '),p2=[sell,re].filter(Boolean).join(' ');
  return {subj,p:[p1,p2].filter(Boolean),tags};
}
function tf46News(o){
  const {t,p,ours}=o,x=o.x??{},A=clubs[t.seller]?t.seller:null,B=t.buyer;
  const art=tf46Text(t,p,x,A,B);
  let sl='',sj=0,sg=0;
  try{const ps=(state.playerSeasons??[]).find(r=>r.id===p.id&&r.year===state.year-1);
    if(ps&&ps.gamesPlayed>0){sl='Época passada';sj=ps.gamesPlayed;sg=ps.goals??0;}
    else if((p.gamesPlayed??0)>0){sl='Esta época';sj=p.gamesPlayed;sg=p.goals??0;}}catch{}
  const mr=p.mr&&typeof p.mr==='object'&&p.mr.n>=3?Math.round(p.mr.s/p.mr.n*10)/10:null;
  const D={a:A??-1,b:B,fee:t.fee,end:p.contractEnd,pid:p.id,age:p.age,role:p.role,nat:p.nationality??'',st:starsFromRating(p.rating),
    sl,sj,sg,mr,w:p.wage??0,c:p.nt91?.c??0,cg:p.nt91?.g??0,la:A!=null?tf46Place(A):'',lb:tf46Place(B),tags:art.tags,p:art.p};
  pushNews({kind:'transfer',mine:!!ours,team:B,pid:p.id,subj:art.subj,b40:'',tf46:D,text:art.subj+'. '+art.p.join(' ')});
}
// notícias do dia: as importantes com notícia própria, as outras para o resumo
function tf46Imp(t,p,ours,me){
  let s=0;const cs=clubs[t.buyer]?.country,ss=clubs[t.seller]?.country;
  let top=false;try{top=[t.buyer,t.seller].some(id=>clubs[id]&&division(clubs[id].group)===1);}catch{}
  if(ours)s+=1000;if((cs===me||ss===me)&&(t.fee>0||top))s+=100;if(t.fee>TF46.big)s+=60;if((p.nt91?.c??0)>0)s+=40;
  return s?s+Math.min(30,t.fee/10000)+p.rating/10:0;
}
function tf46Told(p,day){return (state.dailyNews??[]).some(n=>n.kind==='transfer'&&n.day>=day-3*DAY&&(n.pid===p.id||String(n.text??'').includes(p.name)));}
function tf46Row(t,p,day){return [p.id,clubs[t.seller]?t.seller:-1,t.buyer,t.fee,t.day??day];}
function tf46Day(day){
  const tr=state.transfers??[],S=tf46S();
  if(!Number.isInteger(S.c))S.c=Number.isInteger(state.newsCursor)?Math.min(state.newsCursor,tr.length):tr.length;
  if(S.c>tr.length)S.c=tr.length;
  const fresh=tr.slice(S.c);S.c=tr.length;state.newsCursor=tr.length;
  const me=t42Ctry(),fam=state.unemployed||!clubs[state.team]?null:owningClub(state.team),ind=[];
  for(const t of fresh){
    const p=state.players[t.player],x=t.x46;delete t.x46;
    if(!p||t.q90||!clubs[t.buyer])continue;
    if(clubs[t.seller]&&owningClub(t.seller)===owningClub(t.buyer))continue;
    const ours=fam!=null&&[t.seller,t.buyer].some(id=>clubs[id]&&owningClub(id)===fam);
    if(ours&&tf46Told(p,day))continue;
    const imp=tf46Imp(t,p,ours,me);
    if(imp>0)ind.push({imp,t,p,x,ours});else S.q.push(tf46Row(t,p,day));
  }
  ind.sort((a,b)=>b.imp-a.imp);
  ind.forEach((o,i)=>{if(i<TF46.cap||o.ours){try{tf46News(o);}catch(e){console.error(e);}}else S.q.push(tf46Row(o.t,o.p,day));});
  tf46Digest(day);
}
function tf46Digest(day){
  const S=tf46S();if(!S.q.length)return;
  const old=Math.min(...S.q.map(r=>r[4]));
  let closing=false;try{closing=marketWindowOn(day+DAY)<=0;}catch{}
  if(S.q.length<3&&day-old<7*DAY&&!closing)return;
  const L=S.q.splice(0).sort((a,b)=>b[3]-a[3]||a[4]-b[4]);
  const me=t42Ctry(),foreign=L.every(r=>clubs[r[2]]?.country!==me&&clubs[r[1]]?.country!==me);
  const days=new Set(L.map(r=>Math.floor(r[4]/DAY)));
  const wd=['domingo','segunda-feira','terça-feira','quarta-feira','quinta-feira','sexta-feira','sábado'][new Date(L[0][4]).getUTCDay()];
  const when=days.size===1?(/^(sábado|domingo)$/.test(wd)?'no ':'na ')+wd:'nos últimos dias';
  const N=L.length,what=N===1?'um negócio fechado':N+' negócios fechados';
  const subj=tf46Pick(foreign?['Mercado lá fora: '+what+' '+when,'Lá fora: '+what+' '+when,'Mercado internacional: '+what+' '+when]:['Resumo do mercado: '+what+' '+when,'Mercado: '+what+' '+when],tf46Seed(Math.round(day/DAY),N),'dg');
  const top=L[0],tp=state.players[top[0]];
  let text=top[3]>0&&tp&&clubs[top[2]]?(N===1?'O '+(tp.role==='GR'?'guarda-redes ':nb40Pos(tp)+' ')+tp.name+' mudou-se para '+jrO(top[2])+' por '+cash(top[3])+'.':'O negócio maior foi a ida de '+tp.name+' para '+jrO(top[2])+' ('+cash(top[3])+').'):'';
  const fr=L.filter(r=>r[1]<0).length;
  if(fr)text+=(text?' ':'')+(fr===1?(N===1?'O jogador estava sem clube.':'Um jogador que estava sem clube encontrou equipa.'):fr+' jogadores que estavam sem clube encontraram equipa.');
  const C=[...new Set(L.map(r=>nb40Ctry(r[2])).filter(Boolean))];
  if(C.length&&N>1)text+=(text?' ':'')+'Houve negócios '+tf46Join(C.slice(0,4).map(nb40Em))+(C.length>4?' e noutros países':'')+'.';
  pushNews({kind:'transfer',mine:false,subj,b40:'',tf46d:L,text:subj+'. '+text});
}
dayNews=(prev=>function(day){
  try{tf46Day(day);}catch(e){console.error(e);}
  return prev(day);
})(dayNews);
// desenho na mensagem
function tf46Html(n){
  const D=n.tf46,p=state.players[D.pid];
  const side=(id,pl)=>clubs[id]?'<div class="c">'+crestBadge(id,54)+'<b><button class="plink" data-act="club" data-id="'+id+'">'+esc(club(id))+'</button></b><small>'+esc(pl||'')+'</small></div>':
    '<div class="c"><span class="tf46-none">?</span><b>Sem clube</b><small>Jogador livre</small></div>';
  const ini=String(p?.name??'?').split(/\s+/).filter(Boolean).map(w=>w[0]).slice(0,2).join('').toUpperCase();
  let foto=null;try{foto=p?playerFoto(p):null;}catch{}
  const face=foto?'<img class="tf46-face" src="'+foto+'" alt="">':'<span class="tf46-ini">'+esc(ini)+'</span>';
  const chips=(D.tags??[]).map(t=>'<span class="d44-chip'+(t==='Rival'?' b':t==='Jovem'||t==='Regresso'?' g':t==='Veterano'||t==='Sem clube'?' d':'')+'">'+esc(t)+'</span>').join('');
  const nums=[];
  if(D.sl)nums.push([D.sl,D.sj+(D.sj===1?' jogo':' jogos')+(D.role==='GR'?'':' · '+D.sg+(D.sg===1?' golo':' golos'))]);
  if(D.mr)nums.push(['Nota média',D.mr.toFixed(1).replace('.',',')]);
  if(D.w)nums.push(['Salário',D.w.toLocaleString('pt-PT')+' €/mês']);
  if(D.c)nums.push(['Seleção',D.c+(D.c===1?' jogo':' jogos')+(D.cg?' · '+D.cg+(D.cg===1?' golo':' golos'):'')]);
  return '<div class="tf46"><div class="tf46-deal">'+side(D.a,D.la)+'<div class="mid"><i>→</i><b>'+(D.fee?cash(D.fee):'Custo zero')+'</b><small>contrato até '+tf46End(D.end)+'</small></div>'+side(D.b,D.lb)+'</div>'+
    '<div class="tf46-pl">'+face+'<div class="who"><b>'+(p?playerLink(p):'—')+'</b>'+chips+'<small>'+(D.nat?flagIcon(D.nat)+' '+esc(D.nat)+' · ':'')+esc(roles[D.role]??'')+' · '+D.age+' anos · '+starRow(D.st)+'</small></div>'+
    (nums.length?'<div class="nums">'+nums.map(([a,b])=>'<div><small>'+esc(a)+'</small><b>'+esc(b)+'</b></div>').join('')+'</div>':'')+'</div>'+
    '<div class="tf46-art">'+(D.p??[]).filter(Boolean).map(t=>'<p>'+esc(t)+'</p>').join('')+'</div></div>';
}
function tf46DHtml(n){
  const L=n.tf46d??[],R=L.slice(0,TF46.rows);
  const cl=id=>clubs[id]?crestBadge(id,20)+' <button class="plink" data-act="club" data-id="'+id+'">'+esc(club(id))+'</button>':'<span class="d44-mut">Sem clube</span>';
  let h='<table class="fx-table tf46-dg"><thead><tr><th>Jogador</th><th>De</th><th></th><th>Para</th><th class="n">Valor</th></tr></thead><tbody>'+
    R.map(r=>{const p=state.players[r[0]];return '<tr><td>'+(p?playerLink(p)+' <small class="d44-mut">'+esc(nb40Pos(p))+', '+(p.age??'')+'</small>':'—')+'</td><td>'+cl(r[1])+'</td><td class="arr">→</td><td>'+cl(r[2])+'</td><td class="n">'+(r[3]?cash(r[3]):'Livre')+'</td></tr>';}).join('')+'</tbody></table>';
  if(L.length>R.length)h+='<p class="d44-mut">E mais '+(L.length-R.length)+' negócios de valor mais baixo.</p>';
  return '<div class="tf46">'+h+'</div>';
}
ibCard=(prev=>function(n){
  try{if(n?.tf46)return tf46Html(n);if(n?.tf46d)return tf46DHtml(n);}catch(e){console.error(e);}
  return prev(n);
})(ibCard);
renderView=(prev=>function(){
  prev();
  try{const el=document.querySelector('.ib-read[data-ib-open]');if(!el)return;
    const n=state.dailyNews?.find(x=>x.id===Number(el.dataset.ibOpen));if(!n?.tf46)return;
    const b=el.querySelector('.ib-body');if(!b)return;
    b.querySelector(':scope > p')?.remove();
    const t=b.querySelector(':scope > .tf46');if(t&&b.firstElementChild!==t)b.prepend(t);}catch(e){console.error(e);}
})(renderView);
"""

CSS = r"""
/* V6.46 · transferências */
.ib-body .tf46{margin:0 0 12px}
.ib-body .tf46-deal{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:14px;background:linear-gradient(120deg,#1b2540,#0e1320 60%,#2a1f0b);border:1px solid #ffd56e44;border-radius:12px;padding:14px 16px;margin-bottom:10px}
.ib-body .tf46-deal .c{display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center}
.ib-body .tf46-deal .c b{font-size:1rem}.ib-body .tf46-deal .c small{color:#8a93a6}
.ib-body .tf46-deal .mid{text-align:center;min-width:150px}
.ib-body .tf46-deal .mid i{display:block;font-style:normal;font-size:1.5rem;color:#ffd56e;line-height:1}
.ib-body .tf46-deal .mid b{display:block;font-size:1.3rem;color:#ffd56e;margin:2px 0}
.ib-body .tf46-deal .mid small{color:#c8cfdc}
.ib-body .tf46-none{width:54px;height:54px;border-radius:50%;border:2px dashed #ffffff30;display:grid;place-items:center;color:#8a93a6;font-weight:800}
.ib-body .tf46-pl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;align-items:center;background:#0e1320;border:1px solid #ffffff14;border-radius:12px;padding:10px 14px;margin-bottom:12px}
.ib-body .tf46-face{height:64px;width:auto;max-width:72px;object-fit:contain;object-position:bottom}
.ib-body .tf46-ini{width:54px;height:54px;border-radius:50%;background:#ffd56e22;color:#ffd56e;display:grid;place-items:center;font-weight:900;font-size:1.1rem}
.ib-body .tf46-pl .who b{font-size:1.05rem}
.ib-body .tf46-pl .who small{display:block;color:#aab3c5;margin-top:3px}
.ib-body .tf46-pl .who .flag{width:20px;height:13px;vertical-align:middle}
.ib-body .tf46-pl .nums{grid-column:1/-1;display:flex;gap:8px;flex-wrap:wrap}
.ib-body .tf46-pl .nums>div{flex:1;min-width:120px;background:#ffffff06;border-radius:8px;padding:6px 10px}
.ib-body .tf46-pl .nums small{display:block;color:#8a93a6;font-size:.64rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700}
.ib-body .tf46-pl .nums b{font-size:.92rem}
.ib-body .tf46-art p{font-size:1rem;line-height:1.55;margin:0 0 12px}
.ib-body .tf46-dg td{vertical-align:middle;white-space:nowrap}
.ib-body .tf46-dg .crest-fallback{display:inline-flex;vertical-align:middle}
.ib-body .tf46-dg td.arr{color:#ffd56e;text-align:center;width:24px}
.ib-body .tf46-dg td.n,.ib-body .tf46-dg th.n{text-align:right;white-space:nowrap}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.46 · transferências com notícia montada por partes e resumo do mercado")
