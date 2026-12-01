"""V4.73 · Lances e relato com a linguagem do hóquei (pedido do utilizador; vistos dois resumos reais do Placard com
legendas: FC Porto–Sporting 3–7, Benfica–Sporting 3–2 e Portugal–Espanha 2–4 do Mundial). Só expressões e tipos de lance, sem copiar o comentário.
- Cada lance passa a ter um estilo (`e.style`, `lvStyleFor`), escolhido quando acontece, a partir do tipo de oportunidade
  do motor (`CHANCE_KINDS`: 1 contra 1, meia distância, desvio, combinação, recarga) ou da jogada (`e.via`) e do
  momento (superioridade numérica quando o adversário tem um jogador a cumprir castigo):
  desvio à boca da baliza · bomba · bloqueio · picadinha · por trás da baliza · combinação (tabela) · meia-volta ·
  transição (3 para 2 / 2 para 1) · isolado (particular com o guarda-redes) · recarga (segundo momento) · ao poste ·
  superioridade numérica (circulação de um lado para o outro). Livres diretos: remate, finta ao poste ou «cueca».
- Relato (`P2_LINES`, `playByPlay`): frases próprias para cada estilo e desfecho (golo, defesa, ao lado) + contexto do
  golo: abre o ativo, repõe a igualdade, cambalhota no marcador, bisa, hat-trick, mão cheia de golos, relança o jogo.
- Pista (`p2Build`): cada estilo tem o seu desenho — remate de longe e desvio ao poste, bomba (bola rápida), bloqueio
  (o defesa fica preso), picadinha (a bola sobe por cima do guarda-redes, com sombra), volta por trás da baliza, tabela,
  meia-volta, 3 para 2, isolado (às vezes trava e espera), recarga (defesa e segundo remate), bola ao poste,
  circulação em superioridade (adversário com menos um), livre direto com finta ao poste ou cueca."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V4.73 · Lances e relato com a linguagem do hóquei =====
const P2_GX=40-P2_GL;
const P2_LINES={
  desvio:{goal:['Remate de meia distância e, à boca da baliza, um toque subtil de stique muda a trajetória. Golo!','A bola sai tensa de longe e alguém ao segundo poste só tem de a desviar para o fundo das redes!','Meia distância, desvio à boca da baliza e o guarda-redes já no chão sem hipótese!'],
    save:['Remate de longe com desvio à boca da baliza, mas o guarda-redes reage a tempo!','O desvio sai à figura do guarda-redes, que fecha bem o poste.'],
    miss:['O toque à boca da baliza desvia a bola, mas para fora.','Tenta desviar ao segundo poste e a bola foge por cima.']},
  bomba:{goal:['Que bomba! Remate do meio da rua colocado ao ângulo, sem hipótese para o guarda-redes!','Arma o remate e dispara uma bomba que só pára no fundo da baliza. Golaço!','Tiro violento de meia distância: o guarda-redes nem vê a bola partir!','Esticada do meio da rua, colocadíssima: bola na gaveta!','Que disparo! A esticada sai cheia de força e só pára no fundo das redes.','Remate de muito longe que passa no meio das pernas do defesa e engana o guarda-redes!'],
    save:['Bomba de meia distância, mas o guarda-redes estica-se e evita o golo!','Remate fortíssimo de longe. O guarda-redes aguenta o impacto e defende.','Esticada de muito longe, mas o guarda-redes fecha a porta.'],
    miss:['Arrisca a esticada de longe e a bola bate nas pernas de um defesa.','Arrisca a bomba de longe e a bola passa a rasar a barra.','Remate fortíssimo que sai por cima, ainda a assustar o guarda-redes.']},
  bloqueio:{goal:['O bloqueio à primeira linha abre o espaço e o remate sai certeiro!','Um colega desfaz a marcação com um bloqueio e o rematador não perdoa!'],
    save:['O bloqueio liberta o rematador, mas o guarda-redes estava bem colocado.','Bloqueio bem feito, remate rápido e defesa segura do guarda-redes.'],
    miss:['Bloqueio para libertar o remate, mas a bola sai ao lado.']},
  picadinha:{goal:['Que classe! Picadinha por cima do guarda-redes e a bola cai dentro da baliza!','Cara a cara com o guarda-redes, resolve com uma picadinha deliciosa!','Golo pintado de classe: a picadinha surpreende o guarda-redes!'],
    save:['Tenta a picadinha, mas o guarda-redes levanta a luva e defende.'],
    miss:['A picadinha sai alta demais e passa por cima da barra.']},
  tras:{goal:['Leva o jogo para trás da baliza, aparece do outro lado e marca junto ao poste!','Joga nas costas da baliza e surpreende o guarda-redes ao poste mais próximo!'],
    save:['Rodeia a baliza e tenta surpreender junto ao poste, mas o guarda-redes fecha o espaço.'],
    miss:['A jogada por trás da baliza acaba num remate que bate na rede lateral.']},
  combinacao:{goal:['Tabela rápida dentro da área: dá e recebe, e finaliza de primeira!','Combinação de primeira entre os dois e golo!'],
    save:['Tabela curta na área, mas o guarda-redes antecipa o remate.'],
    miss:['A combinação é bonita, mas o remate final sai ao lado.']},
  meiavolta:{goal:['Recebe de costas, roda à meia-volta e remata para o fundo das redes!','De costas para a baliza, meia-volta rápida e golo!'],
    save:['Roda à meia-volta e remata, mas o guarda-redes estava atento.'],
    miss:['Tenta à meia-volta, sem ser feliz: a bola sai ao lado.']},
  transicao:{goal:['Transição a toda a velocidade! Três para dois, o passe cruza a pista e golo!','Recupera, sacode a pressão e sai rápido: o dois para um acaba no fundo da baliza!','O corredor central fica aberto e a transição é letal. Golo!'],
    save:['Contra-ataque em superioridade, mas o guarda-redes trava o remate final.'],
    miss:['Três para dois na transição, mas a finalização sai ao lado.']},
  isolado:{goal:['Isolado frente ao guarda-redes, ganha o particular e marca!','Um para zero! Corre sozinho para a baliza e não perdoa.','Simula, parte para cima do guarda-redes e encosta para o golo!'],
    save:['Particular com o guarda-redes e quem ganha é o guarda-redes!','Fica isolado, trava, espera demasiado e o guarda-redes fecha o ângulo.','Sai conduzindo e procura marcar, mas o guarda-redes fecha a porta entre os postes.'],
    miss:['Sozinho frente ao guarda-redes, remata ao lado. Que oportunidade desperdiçada!']},
  recarga:{goal:['Primeira defesa do guarda-redes, mas a recarga é certeira. Golo no segundo momento!','O ressalto é favorável e a recarga não perdoa!'],
    save:['Defende o remate e volta a defender a recarga! Grande guarda-redes!'],
    miss:['A bola fica solta, mas a recarga sai por cima.']},
  poste:{goal:['Remate ao ferro! A bola bate no poste e entra!','Ao poste e para dentro — golo!'],
    save:['Remate de ângulo apertado: o guarda-redes encosta-se ao poste e defende.'],
    miss:['Ao poste! O remate bate no ferro e sai.','Bola na barra! Por pouco não era golo.']},
  powerplay:{goal:['Superioridade numérica bem jogada: a bola circula de um lado para o outro até abrir o espaço. Golo!','Em power play, vira o jogo para o lado contrário e finaliza à vontade!','Jogador liberto ao segundo poste na superioridade numérica e golo!','Na vantagem numérica a bola gira rápida à procura da esticada... e entra!'],
    save:['Power play com a bola a circular, mas o guarda-redes segura o remate final.','A bola gira à procura da esticada, mas o remate sai contra as pernas dos defensores.'],
    miss:['Na superioridade numérica, o remate de ângulo apertado sai ao lado.']}
};
const P2_DIRECT={remate:{goal:'Aguarda autorização, arranca e remata colocado. Golo de livre direto!',save:'Remata o livre direto e o guarda-redes faz a defesa!'},
  finta:{goal:'Arranca no livre direto, finta ao poste e encosta. Golo!',save:'Arranca no livre direto e vai para a finta ao poste, mas o guarda-redes acompanha e defende.'},
  cueca:{goal:'Livre direto: tenta por baixo do guarda-redes e a cueca entra!',save:'Livre direto: tenta a cueca, mas o guarda-redes fecha as pernas a tempo.'}};
function lvStyleFor(live,e,kind){
  if(e.type==='direct'){const r=Math.random();return r<.5?'remate':r<.82?'finta':'cueca';}
  const def=e.team===live.home?live.away:live.home;let pp=false;try{pp=servingSuspensions(live,def).length>0;}catch{}
  if(kind==='recarga')return 'recarga';
  if(pp&&Math.random()<.65)return 'powerplay';
  let s;
  if(kind==='desvio')s='desvio';
  else if(kind==='longe')s=Math.random()<.35?'bloqueio':'bomba';
  else if(kind==='umcontraum')s=Math.random()<.3?'picadinha':'isolado';
  else if(kind==='combinacao'){const r=Math.random();s=r<.3?'tras':r<.5?'meiavolta':'combinacao';}
  else if(e.via?.c)s=e.via.r&&Math.random()<.6?'transicao':'isolado';
  else{const r=Math.random();s=r<.2?'desvio':r<.36?'bomba':r<.48?'bloqueio':r<.6?'combinacao':r<.72?'tras':r<.8?'picadinha':r<.88?'meiavolta':'poste';}
  if(s==='poste'&&e.type==='chance')s='bomba';
  return s;
}
function lvStyleNew(live,before,kind){
  try{for(const e of live.events.slice(before))if(!e.style&&(['goal','chance','miss'].includes(e.type)&&!e.direct||e.type==='direct'))e.style=lvStyleFor(live,e,kind);}catch(e){console.error(e);}
}
runMatchAction=(prev=>function(live,action){const before=live?.events?.length??0;const r=prev(live,action);if(live)lvStyleNew(live,before,null);return r;})(runMatchAction);
resolveChance=(prev=>function(zone,quiet){const live=state?.match,kind=live?.pendingChance?.kind,before=live?.events?.length??0;const r=prev(zone,quiet);if(live?.events)lvStyleNew(live,before,kind);return r;})(resolveChance);
chooseDirect=(prev=>function(id,quiet){const live=state?.match,before=live?.events?.length??0;const r=prev(id,quiet);if(live?.events)lvStyleNew(live,before,null);return r;})(chooseDirect);
takeDirect=(prev=>function(live,side,taker,keeper){const before=live?.events?.length??0;const r=prev(live,side,taker,keeper);if(live?.events)lvStyleNew(live,before,null);return r;})(takeDirect);
// contexto do golo (só no jogo que está a decorrer)
function lvGoalCtx(e){
  const live=state?.match;if(!live?.events)return '';const list=live.events,idx=list.indexOf(e);if(idx<0)return '';
  const home=e.team===live.home,tf=home?e.a:e.b,to=home?e.b:e.a,prevG=list.slice(0,idx).filter(x=>x.type==='goal');
  const out=[];
  if(!prevG.length)out.push('Abre o ativo!');
  else if(tf===to)out.push('Repõe a igualdade!');
  else if(tf===to+1&&prevG.some(x=>{const h=x.team===live.home;const a=x.a,b=x.b;return home?a<b:b<a;}))out.push('Cambalhota no marcador!');
  else if(tf===to-1&&to-tf===1&&prevG.length>=3)out.push('Relança o jogo!');
  const n=prevG.filter(x=>x.team===e.team&&x.name===e.name).length+1;
  if(n===2)out.push('Bisa no jogo.');else if(n===3)out.push('Hat-trick!');else if(n>3)out.push(n+' golos no jogo!');
  if(tf===5)out.push('Mão cheia de golos!');
  return out.length?out.join(' ')+' ':'';
}
playByPlay=(prev=>function(e,index){
  try{
    if(e?.type==='direct'&&e.style&&P2_DIRECT[e.style]){const D=P2_DIRECT[e.style];
      return e.scored?D.goal+' '+reportName(e.name)+' não falha.':D.save+' '+reportName(e.keeper??'')+' trava '+reportName(e.name)+'.';}
    if(e?.type==='goal'&&e.direct){const d=(state?.match?.events??[]).find(x=>x.type==='direct'&&x.scored&&x.name===e.name&&x.minute===e.minute);
      if(d?.style&&P2_DIRECT[d.style])return P2_DIRECT[d.style].goal+' '+lvGoalCtx(e)+e.a+'–'+e.b+'.';}
    if(e?.style&&P2_LINES[e.style]&&['goal','chance','miss'].includes(e.type)&&!e.direct){
      const P=P2_LINES[e.style],pool=e.type==='goal'?P.goal:e.type==='chance'?(P.save??P.miss):(P.miss??P.save);
      const t=pool[((Math.round(e.minute)||0)+(index|0))%pool.length];
      let pre='';try{if(e.via)pre=plViaText(e.via);}catch{}
      if(e.type==='goal'){const sc='<strong>'+reportName(e.name)+'</strong>',as=typeof e.assist==='string'&&e.assist?reportName(e.assist):'';
        return pre+t+' Golo de '+sc+(as?' com assistência de '+as:'')+'. '+lvGoalCtx(e)+e.a+'–'+e.b+'.';}
      if(e.type==='chance')return pre+t+' Remate de '+reportName(e.name)+'. Defesa de '+reportName(e.keeper??'')+'.';
      return pre+t+' Oportunidade de '+reportName(e.name)+'.';
    }
  }catch(err){console.error(err);}
  return prev(e,index);
})(playByPlay);
// ---------- pista: um desenho para cada estilo ----------
p2Prep=(prev=>function(L){
  const A=L.acts[L.i];
  if(A?.out){const o=L.outc;L.outc=A.out;try{prev(L);}finally{L.outc=o;}if(A.k==='shot'&&A.out==='defesa')A.sy=A.tg.y;return;}
  prev(L);
  if(A?.k==='shot'&&A.post){const up=Math.random()<.5;A.tg=L.outc==='golo'?{x:P2_GX+.25,y:up?9.35:10.65}:{x:P2_GX,y:up?9.15:10.85};}
  if(A?.k==='shot'&&A.low&&L.outc!=='fora')A.tg={x:P2_GX+.25,y:10};
})(p2Prep);
p2Draw=(prev=>function(){
  const L=P2.lance,A=L&&!L.done?L.acts[L.i]:null;
  if(!(A&&A.k==='shot'&&A.lob))return prev();
  const p=Math.min(1,L.t/A.d),h=Math.sin(Math.PI*p)*1.7,g={x:L.ball.x,y:L.ball.y};
  L.ball={x:g.x,y:g.y-h};try{prev();}finally{L.ball=g;}
  const cv=P2.cv,c=cv.getContext('2d'),S=cv.width/40,X=x=>(L.dir>0?x:40-x)*S;
  c.fillStyle='rgba(0,0,0,.35)';c.beginPath();c.ellipse(X(g.x),g.y*S,7,4,0,0,7);c.fill();
})(p2Draw);
function p2StyleActs(live,e,L){
  const st=e.style,fA=L.st.A.filter(q=>q.p&&q.p.role!=='GR');if(fA.length<2)return;
  const sh=fA.find(q=>q.p===L.shooter)??fA.at(-1),oth=fA.filter(q=>q!==sh),h1=oth[0],h2=oth[1]??oth[0];
  const asg=typeof e.assist==='string'?fA.find(q=>q.p.name===e.assist):null;
  const side=Math.random()<.5,yS=side?6.5:13.5,yO=side?13.5:6.5,rnd=p2rnd;
  const nearDef=q=>L.st.D.filter(d=>d.p?.role!=='GR').sort((a,b)=>Math.hypot(a.x-q.x,a.y-q.y)-Math.hypot(b.x-q.x,b.y-q.y))[0];
  const acts=[];let kind=L.kind;
  if(st==='desvio'){const lg=asg&&asg!==sh?asg:h1;kind='Desvio à boca da baliza';
    acts.push({k:'move',m:[[lg.p,P2_GX-rnd(9.5,11),yS],[sh.p,P2_GX-1.3,side?9.1:10.9],[h2.p,P2_GX-6,yO]],d:1,o:lg.p});
    acts.push({k:'pass',f:lg.p,to:sh.p,d:.3});acts.push({k:'shot',f:sh.p,d:.15,near:true});}
  else if(st==='bomba'){kind='Bomba de meia distância';
    acts.push({k:'move',m:[[sh.p,P2_GX-rnd(11,13.5),rnd(7.5,12.5)],[h1.p,P2_GX-5,yS],[h2.p,P2_GX-5,yO]],d:1,o:sh.p});acts.push({k:'shot',f:sh.p,d:.2});}
  else if(st==='bloqueio'){kind='Bloqueio e remate';const to={x:P2_GX-8.5,y:side?8:12},d=nearDef(to);
    acts.push({k:'move',m:[[sh.p,to.x-2,to.y],[h1.p,(d?.x??to.x+1)-.8,(d?.y??to.y)+.3]],d:.9,o:sh.p,beat:d?.p??null});
    acts.push({k:'move',m:[[sh.p,to.x,to.y]],d:.45,o:sh.p});acts.push({k:'shot',f:sh.p,d:.3});}
  else if(st==='picadinha'){kind='Picadinha';const d=nearDef(sh);
    acts.push({k:'move',m:[[sh.p,P2_GX-6,rnd(8.5,11.5)]],d:.9,o:sh.p,beat:d?.p??null});acts.push({k:'move',m:[[sh.p,P2_GX-2.8,rnd(9.3,10.7)]],d:.6,o:sh.p});
    acts.push({k:'shot',f:sh.p,d:.6,lob:true,near:true});}
  else if(st==='tras'){kind='Por trás da baliza';
    acts.push({k:'move',m:[[sh.p,P2_GX-.6,side?6.6:13.4],[h1.p,P2_GX-6,yO]],d:.9,o:sh.p});acts.push({k:'move',m:[[sh.p,39.1,10]],d:.55,o:sh.p});
    acts.push({k:'move',m:[[sh.p,P2_GX-.2,side?13.2:6.8]],d:.4,o:sh.p});acts.push({k:'shot',f:sh.p,d:.2,near:true});}
  else if(st==='combinacao'){kind='Tabela na área';const b=asg&&asg!==sh?asg:h1;
    acts.push({k:'move',m:[[sh.p,P2_GX-7,yS],[b.p,P2_GX-4.5,side?9:11]],d:.9,o:sh.p});acts.push({k:'pass',f:sh.p,to:b.p,d:.3,m:[[sh.p,P2_GX-3.8,side?7.8:12.2]]});
    acts.push({k:'pass',f:b.p,to:sh.p,d:.3,m:[[sh.p,P2_GX-3,side?8.6:11.4]]});acts.push({k:'shot',f:sh.p,d:.2,near:true});}
  else if(st==='meiavolta'){kind='Remate à meia-volta';const b=asg&&asg!==sh?asg:h1;
    acts.push({k:'move',m:[[b.p,P2_GX-9,yS],[sh.p,P2_GX-4.5,10]],d:.9,o:b.p});acts.push({k:'pass',f:b.p,to:sh.p,d:.35});
    acts.push({k:'move',m:[[sh.p,P2_GX-4.2,side?10.8:9.2]],d:.35,o:sh.p});acts.push({k:'shot',f:sh.p,d:.25});}
  else if(st==='transicao'){kind=fA.length>=3?'Transição: 3 para 2':'Transição: 2 para 1';
    const tri=[sh,h1,h2].filter((q,i,a)=>a.indexOf(q)===i);tri.forEach((q,i)=>{q.x=rnd(13,16);q.y=[10,4.5,15.5][i]??10;});
    L.st.D.forEach(d=>{if(d.p?.role!=='GR'){d.x=rnd(17,21);}});const c=tri[1]??tri[0];
    acts.push({k:'move',m:tri.map((q,i)=>[q.p,rnd(24,27),[10,5,15][i]??10]),d:1.1,o:c.p});
    acts.push({k:'pass',f:c.p,to:sh.p,d:.4,m:[[sh.p,P2_GX-6,9.5]]});acts.push({k:'move',m:[[sh.p,P2_GX-3.6,side?9:11]],d:.5,o:sh.p});acts.push({k:'shot',f:sh.p,d:.25});}
  else if(st==='isolado'){kind='Particular com o guarda-redes';sh.x=19;sh.y=10;L.st.D.forEach(d=>{if(d.p?.role!=='GR'){d.x=rnd(13,17);}});
    acts.push({k:'move',m:[[sh.p,P2_GX-4,rnd(9.2,10.8)]],d:1.4,o:sh.p});
    if(L.outc!=='golo'&&Math.random()<.5)acts.push({k:'move',m:[[sh.p,P2_GX-3.4,10]],d:.6,o:sh.p});
    acts.push({k:'shot',f:sh.p,d:.25,near:true});}
  else if(st==='recarga'){kind='Recarga — segundo momento';const s1=h1;
    acts.push({k:'move',m:[[s1.p,P2_GX-7,yS],[sh.p,P2_GX-4,yO]],d:.9,o:s1.p});acts.push({k:'shot',f:s1.p,d:.3,out:'defesa'});
    acts.push({k:'pass',f:null,to:sh.p,d:.35,m:[[sh.p,P2_GX-2.4,side?11:9]]});acts.push({k:'shot',f:sh.p,d:.2,near:true});}
  else if(st==='poste'){kind='Bola ao poste';acts.push({k:'move',m:[[sh.p,P2_GX-rnd(7,9),rnd(8,12)]],d:1,o:sh.p});acts.push({k:'shot',f:sh.p,d:.3,post:true});}
  else if(st==='powerplay'){kind='Superioridade numérica';
    const rm=L.st.D.filter(d=>d.p?.role!=='GR').at(-1);if(rm)L.st.D=L.st.D.filter(d=>d!==rm);
    const spots=[[P2_GX-5.5,4.6],[P2_GX-10,8.2],[P2_GX-10,11.8],[P2_GX-5.5,15.4]],four=[...fA].slice(0,4);
    const ord=side?four:[...four].reverse();ord.forEach((q,i)=>{q.x=spots[i][0]-2;q.y=spots[i][1];});
    if(!ord.includes(sh)){ord[ord.length-1]=sh;}
    acts.push({k:'move',m:ord.map((q,i)=>[q.p,spots[i][0],spots[i][1]]),d:.8,o:ord[0].p});
    for(let i=1;i<ord.length;i++)acts.push({k:'pass',f:ord[i-1].p,to:ord[i].p,d:.4});
    acts.push({k:'move',m:[[ord.at(-1).p,P2_GX-4,ord.at(-1).y<10?7:13]],d:.45,o:ord.at(-1).p});acts.push({k:'shot',f:ord.at(-1).p,d:.25});}
  if(acts.length){L.acts=acts;L.kind=kind;}
}
p2Build=(prev=>function(live,e){
  const L=prev(live,e);if(!L||!e?.style)return L;
  try{
    if(e.type==='direct'){const s=L.st.A.find(q=>q.p?.name===e.name)??L.st.A.at(-1);
      if(e.style==='remate'){L.acts=[{k:'move',m:[[s.p,P2_GX-p2rnd(3.4,4.4),p2rnd(9.3,10.7)]],d:1,o:s.p},{k:'shot',f:s.p,d:.3}];L.kind='Livre direto';}
      else if(e.style==='finta'){const sd=p2pick([8.2,11.8]);L.acts=[{k:'move',m:[[s.p,P2_GX-2.6,10]],d:1,o:s.p},{k:'move',m:[[s.p,P2_GX-1.1,sd]],d:.45,o:s.p,fake:20-sd},{k:'shot',f:s.p,d:.25,near:true}];L.kind='Livre direto · finta ao poste';}
      else if(e.style==='cueca'){L.acts=[{k:'move',m:[[s.p,P2_GX-2.2,10]],d:1.1,o:s.p},{k:'shot',f:s.p,d:.25,low:true}];L.kind='Livre direto · cueca';}
    }else p2StyleActs(live,e,L);
  }catch(err){console.error(err);}
  return L;
})(p2Build);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
