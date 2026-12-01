"""V4.86 · O que se tirou dos 4 PDFs do utilizador (formação de treinadores e teses de hóquei em patins):
- «Transições no HP» (Hélder Antunes, 2018; Paulo Batista 2006): contra-ataque (superioridade numérica: 1×GR, 2×1, 3×2,
  4×3) é diferente de ataque rápido (igualdade numérica: 1×1, 2×2, 3×3); 3 momentos do contra-ataque (recuperação, 1.º passe
  ou condução — às vezes do guarda-redes —, receção/finalização); 2×2, 2×1 e 3×2 são as transições mais frequentes; no 3×2
  o 3.º atacante atrasa a corrida para dar linha de passe; aproveitamento ≥ 25–30% nas transições = equipa que ganha.
- Relatório de estágio no Sporting (David Pereira, 2024; 152 golos): 7 fases do golo — ataque organizado 38%, ataque rápido
  17%, contra-ataque 16%, bolas paradas 12,5%, esquemas táticos 5% (bola de saída, livres de canto, livre indireto no
  corredor central), power-play 3%; sub-categorias do ataque organizado (bloqueio direto/indireto, aclaramento lateral/central,
  finta sem bola, drible, recarga) e finalização em remate / assistência / penetração; sistemas 2:2, 3:1, 1:2:1, 2:1:1, 1:3;
  defesa individual com ajudas, a empurrar o portador para os corredores laterais e a pressionar mais perto da baliza.
- Tese FEUP sobre o remate (João Santos, 2012) e tese de Coimbra (Luís Ferreira, 2012): remates curtos (até 3–4 m), médios
  (até 10,4 m) e longos; rasteiro / meia altura / alto; batido (mais forte, menos preciso), enrolado, arrastado, colado
  (curto, rápido e preciso), pranchado (de revés) e toque de desvio.

O que muda no jogo:
- Cada lance do jogo ao vivo fica com a fase (`e.fase486`: AO/AR/CA/BP/ET/PP), a relação numérica (`e.rel486`) e a forma de
  finalizar (`e.fin486`). As transições dividem-se a meias entre contra-ataque e ataque rápido, conforme as táticas
  (contra-ataque rápido e pressão após a perda dão mais superioridade; recuar e fechar dá mais igualdade).
- Desenhos novos na pista: contra-ataque 2×1/3×2/4×3 (com o guarda-redes a lançar às vezes), ataque rápido 1×1/2×2/3×3,
  aclaramento (lateral/central), bloqueio indireto, finta sem bola, bola de saída (depois de sofrer golo) e livre indireto no
  corredor central. Relato novo para cada um.
- Remates na pista e no relato com o tipo (batido, enrolado, arrastado, colado, pranchado, desvio) pela distância; o batido
  sai mais depressa.
- Defesa na pista: quem marca o portador fecha o corredor central e aperta mais perto da baliza.
- Tática: novos sistemas 2-1-1 e 1-3 (usados pelo Sporting).
- Estatísticas do jogo: «Como nasceram os golos» (as 6 fases), aproveitamento nas transições e remates por distância.
Os resultados não mudam (só a forma como os lances são contados, desenhados e contados); os sistemas novos mexem na força
da equipa como os outros."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# bónus dos sistemas novos na força da equipa
once("    rotation:()=>.10*avg('movement','speed','passing')\n  }[plan.organizedAttack]();",
     "    rotation:()=>.10*avg('movement','speed','passing'),\n"
     "    dbase:()=>.045*line(bases,'passing','vision','positioning')+.05*line(finishers,'finishing','movement'),\n"
     "    trio:()=>.025*line(bases,'passing','vision')+.065*line(finishers,'finishing','movement')\n"
     "  }[plan.organizedAttack]?.()??0;", "bonus")

JS = r"""
// ===== V4.86 · Fases do golo, transições, novos lances, tipos de remate e sistemas 2-1-1 / 1-3 (PDFs de treinadores) =====
// --- sistemas novos (Sporting: 2:2, 3:1, 1:2:1, 2:1:1, 1:3) ---
Object.assign(attackSystems,{
  dbase:{label:'2-1-1',hint:'Dois jogadores na base, um médio ao meio e um pivô junto à área. Boa cobertura atrás e apoio constante ao pivô.',
    rows:[['Pivô'],['Médio'],['Base esquerda','Base direita']],bases:2,wide:0},
  trio:{label:'1-3',hint:'Uma base e três jogadores perto da área a bloquear e a finalizar. Mais perigo, mas só um a travar o contra-ataque.',
    rows:[['Ala esquerdo','Pivô','Ala direito'],['Base']],bases:1,wide:0}
});
tacticalPhases.organizedAttack.options.dbase='2-1-1';tacticalPhases.organizedAttack.options.trio='1-3';
systemMatchups.dbase={individual:1,zone:0,zoneDiamond:-1,mixed:0,mixedTwo:-1};
systemMatchups.trio={individual:-1,zone:1,zoneDiamond:-1,mixed:1,mixedTwo:0};
PL_TAC.oa.dbase={ent:.02,pas:-.01};PL_TAC.oa.trio={ent:.05,dng:.004,pas:-.02};
P2_ATT.dbase=[[-11.5,6],[-11.5,14],[-7.5,10],[-2.8,10]];P2_ATT.trio=[[-12.5,10],[-4.5,4.6],[-2.6,10],[-4.5,15.4]];
rinkAttack.dbase={spots:[[240,62],[240,138],[283,100],[322,100]],arrows:['M242 64 C262 52 276 70 281 94','M285 102 L318 100','M242 136 C266 150 296 140 318 108']};
rinkAttack.trio={spots:[[236,100],[300,52],[322,100],[300,148]],arrows:['M238 98 C262 72 282 58 296 54','M302 54 C318 66 322 82 322 94','M238 102 C262 128 282 142 296 146']};

// --- fases do golo (estudo do Sporting) e relações numéricas (transições) ---
const F486={AO:'Ataque organizado',AR:'Ataque rápido',CA:'Contra-ataque',BP:'Bolas paradas',ET:'Esquemas táticos',PP:'Superioridade numérica',OUT:'Outros'};
const REL486={'1×GR':'um contra o guarda-redes','2×1':'dois para um','3×2':'três para dois','4×3':'quatro para três','1×1':'um contra um','2×2':'dois contra dois','3×3':'três contra três'};
const AO486=['aclaramento','aclaramento','aclaramento','bloqueioind','bloqueioind','fintasembola'];
function pick486(w){let r=Math.random()*w.reduce((s,x)=>s+x[1],0);for(const [k,v] of w){r-=v;if(r<=0)return k;}return w[0][0];}
function plans486(live,e){
  try{const own=e.team===state.team,rival=live.home===state.team?live.away:live.home,mine=live.tactic??state.tactic,theirs=opponentPlan(live,rival);
    return {att:own?mine:theirs,def:own?theirs:mine};}catch{return {att:null,def:null};}
}
lvStyleFor=(prev=>function(live,e,kind){
  let s=prev(live,e,kind);
  try{
    if(e?.type==='direct'||['recarga','powerplay','grfora','deserta'].includes(s))return s;
    if(e?.via?.c&&e.via.r){
      const P=plans486(live,e),pCA=.5+({quick:.1,wide:.05,secure:-.12}[P.att?.attackingTransition]??0)+({counterpress:.1,recover:-.1,delay:-.05}[P.def?.defensiveTransition]??0);
      if(Math.random()<pCA){
        if(s==='isolado'||s==='picadinha'){e.rel486='1×GR';return s;}
        e.rel486=pick486([['2×1',.5],['3×2',.38],['4×3',.12]]);e.gkl486=Math.random()<.22;return 'ca';
      }
      e.rel486=pick486([['1×1',.28],['2×2',.5],['3×3',.22]]);return 'rapido';
    }
    if(e?.via?.c)return s;
    // bola de saída: logo a seguir a sofrer golo
    const evs=live.events,i=evs.indexOf(e);let lastG=null;
    for(let j=i-1;j>=0;j--){const x=evs[j];if(['goal','chance','miss','direct'].includes(x.type)){if(x.type==='goal')lastG=x;break;}}
    if(lastG&&lastG.team!==e.team&&(e.minute??0)-(lastG.minute??0)<=1&&Math.random()<.45)return 'saida';
    if(s==='canto')return s;
    const r=Math.random();
    if(r<.035)return 'livreind';
    if(r<.235&&!['isolado','picadinha'].includes(s))return AO486[Math.floor(Math.random()*AO486.length)];
  }catch(err){console.error(err);}
  return s;
})(lvStyleFor);
const FIN_PEN486=['isolado','picadinha','individual'];
function dist486(e){
  const s=e.style,r=Math.random();
  if(e.type==='direct')return 'media';
  if(s==='bomba')return r<.6?'longa':'media';
  if(s==='deserta')return 'longa';
  if(['meiavolta','bloqueio','canto','livreind','saida','powerplay','grfora'].includes(s))return r<.7?'media':'curta';
  if(['rapido','aclaramento','poste'].includes(s))return r<.5?'media':'curta';
  return r<.85?'curta':'media';
}
function lvFase486(live,e){
  if(!e||e.fase486)return e?.fase486;
  const s=e.style,v=e.via??{};let f='AO';
  if(e.type==='direct'||e.type==='goal'&&e.direct)f='BP';
  else if(s==='powerplay'||s==='grfora')f='PP';
  else if(s==='deserta')f='OUT';
  else if(['canto','saida','livreind'].includes(s))f='ET';
  else if(s==='rapido'||s==='pressao'||v.c&&!v.r)f='AR';
  else if(s==='ca'||v.c&&v.r)f='CA';
  e.fase486=f;
  if(f==='BP')return f;
  if(!e.fin486)e.fin486=s==='recarga'?'recarga':typeof e.assist==='string'&&e.assist?'assist':FIN_PEN486.includes(s)?'pen':
    ['ca','rapido','aclaramento'].includes(s)?(Math.random()<.5?'pen':'rem'):['bloqueioind','fintasembola','saida'].includes(s)&&e.type!=='goal'?'assist':'rem';
  if(e.rel486==='1×1'&&e.fin486==='assist')e.fin486='pen';
  if(!e.dist486)e.dist486=dist486(e);
  if(f==='CA'&&!e.rel486)e.rel486=s==='transicao'?'2×1':'1×GR';
  if(e.via&&e.rel486)e.via.rel486=e.rel486;
  if(e.via&&f==='AR')e.via.ar486=true;
  return f;
}
lvStyleNew=(prev=>function(live,before,kind){
  prev(live,before,kind);
  try{for(const e of live.events.slice(before))if(e.style&&!e.fase486)lvFase486(live,e);}catch(err){console.error(err);}
})(lvStyleNew);
plViaText=(prev=>function(v){
  let t=prev(v);
  try{if(v?.ar486)t=t.replace('Contra-ataque!','Ataque rápido!');}catch{}
  return t;
})(plViaText);
// --- relato dos lances novos ---
Object.assign(P2_LINES,{
  ca:{goal:['Contra-ataque em {R}! A bola chega à frente num instante e a finalização é certeira!','Saída rápida em {R}: decide bem no último passe e golo!','Recupera, solta a bola na frente e o {R} acaba no fundo da baliza!'],
    save:['Contra-ataque em {R}, mas o guarda-redes adivinha a solução e defende.','Superioridade no contra-ataque, {R}, mas o guarda-redes segura o remate.'],
    miss:['{R} no contra-ataque e a finalização sai ao lado. Que desperdício!','Contra-ataque em {R}, mas o último passe sai torto e perde-se a oportunidade.']},
  rapido:{goal:['Ataque rápido em {R}: não deixa a defesa organizar-se e golo!','Sai a jogar depressa, {R}, e resolve antes de o adversário fechar a área. Golo!'],
    save:['Ataque rápido em {R}, mas o guarda-redes fecha bem o ângulo.','Sai depressa, {R}, e remata; o guarda-redes estava no sítio.'],
    miss:['Ataque rápido em {R}, mas o remate bate num defesa.','Sai depressa em {R}, mas a finalização vai para fora.']},
  aclaramento:{goal:['Os colegas abrem o espaço, fica no um contra um e não perdoa!','Aclaramento perfeito: o corredor fica livre e golo!'],
    save:['Aclaramento bem feito, ganha o um contra um, mas o guarda-redes defende.'],
    miss:['Os colegas abrem o espaço, mas o remate depois do um contra um sai ao lado.']},
  bloqueioind:{goal:['Bloqueio indireto: o colega trava o defesa, fica sozinho e finaliza de primeira!','Bloqueio sem bola a libertar o rematador, que não perdoa!'],
    save:['O bloqueio indireto liberta o rematador, mas o remate de primeira é defendido.'],
    miss:['Bloqueio indireto bem desenhado, mas o remate de primeira sai ao lado.']},
  fintasembola:{goal:['Finta sem bola, foge ao marcador e aparece sozinho à boca da baliza. Golo!','Engana o defesa sem tocar na bola, recebe nas costas e marca!'],
    save:['Foge à marcação com uma finta sem bola, mas o guarda-redes fecha a baliza.'],
    miss:['A finta sem bola deixa-o livre, mas a emenda sai ao lado.']},
  saida:{goal:['Bola de saída estudada: em três toques a bola chega à área e golo!','Jogada ensaiada na bola de saída e resposta imediata no marcador!'],
    save:['Bola de saída bem trabalhada, mas o guarda-redes trava o remate.'],
    miss:['Bola de saída ensaiada que acaba num remate ao lado.']},
  livreind:{goal:['Livre indireto no corredor central: toque curto para o lado e golo!','Livre indireto bem trabalhado e a bola só pára no fundo das redes!'],
    save:['Livre indireto no corredor central, remate e defesa do guarda-redes.'],
    miss:['O livre indireto acaba num remate por cima.']}
});
playByPlay=(prev=>function(e,index){
  let t=prev(e,index);
  try{if(typeof t==='string'&&t.includes('{R}')){const w=REL486[e?.rel486]??'superioridade';
    t=t.replace(/(^|[.!?]\s+)\{R\}/g,(m,a)=>a+w[0].toUpperCase()+w.slice(1)).replace(/\{R\}/g,w);}}catch{}
  return t;
})(playByPlay);

// --- desenhos novos na pista ---
const P2_NEW486=['ca','rapido','aclaramento','bloqueioind','fintasembola','saida','livreind'];
p2StyleActs=(prev=>function(live,e,L){
  const st=e?.style;if(!P2_NEW486.includes(st))return prev(live,e,L);
  const fA=L.st.A.filter(q=>q.p&&q.p.role!=='GR');if(fA.length<2)return;
  const gkA=L.st.A.find(q=>q.p?.role==='GR'),fD=L.st.D.filter(q=>q.p&&q.p.role!=='GR'),R=p2rnd,G=P2_GX;
  const sh=fA.find(q=>q.p===L.shooter)??fA.at(-1),oth=fA.filter(q=>q!==sh);
  const asg=typeof e.assist==='string'?fA.find(q=>q.p.name===e.assist&&q!==sh):null;
  const mate=asg??oth[0],o2=oth.filter(q=>q!==mate),h2=o2[0]??mate,h3=o2[1]??h2;
  const side=Math.random()<.5,yS=side?6:14,yO=side?14:6;
  const dpos=(list,pts)=>list.forEach((d,i)=>{const s=pts[Math.min(i,pts.length-1)];d.x=s[0]+R(-.5,.5);d.y=s[1]+R(-.5,.5);d.hx=null;});
  const nearD=q=>[...fD].sort((a,b)=>Math.hypot(a.x-q.x,a.y-q.y)-Math.hypot(b.x-q.x,b.y-q.y))[0];
  const A=[];let kind=L.kind,lead='';const mv=(o,m,d,x)=>A.push({k:'move',m,d,o,...x}),ps=(f,to,d,m,x)=>A.push({k:'pass',f,to,d,m,...x}),sht=(f,d,x)=>A.push({k:'shot',f,d,...x});
  const fin=e.fin486??(asg?'assist':'rem'),rel=e.rel486??'2×1',n=Math.min(fA.length,parseInt(rel,10)||2);
  if(st==='ca'){
    kind='Contra-ataque '+rel;lead='Contra-ataque '+rel+'!';
    const team=[sh,mate,h2,h3].filter((q,i,a)=>q&&a.indexOf(q)===i).slice(0,Math.max(2,n));
    const ys=team.length===2?[yS,yO]:team.length===3?[yS,10,yO]:[4.5,8.5,11.5,15.5];
    team.forEach((q,i)=>{q.x=R(13,16.5);q.y=ys[i];});
    const back=fD.slice(0,team.length-1),chase=fD.slice(team.length-1);
    dpos(back,team.length===2?[[G-8,10]]:team.length===3?[[G-8.5,8.5],[G-6,12]]:[[G-9.5,7],[G-7.5,13],[G-5,10]]);
    dpos(chase,[[R(7,10),R(7,13)],[R(5,8),R(6,14)],[R(4,7),10]]);
    const car=fin==='assist'?mate:sh;
    if(e.gkl486&&gkA){car.x=R(17,20);L.ballStart={x:gkA.x+.6,y:gkA.y};ps(gkA.p,car.p,.7,[[car.p,car.x+3,car.y]],{gkl:true});}
    else mv(car.p,[[car.p,car.x+2.5,car.y]],.5);
    const last=team.at(-1);
    mv(car.p,team.map((q,i)=>[q.p,G-(q===last&&team.length===3&&q!==car&&q!==sh?R(13,14.5):R(8.5,10.5)),ys[i]]),1.1,{c3:team.length===3});
    if(fin==='assist'){
      const mid=team.find(q=>q!==car&&q!==sh);
      if(mid&&team.length>=3&&Math.random()<.5){ps(car.p,mid.p,.35);ps(mid.p,sh.p,.35,[[sh.p,G-4.5,sh.y<10?8.3:11.7]]);}
      else ps(car.p,sh.p,.4,[[sh.p,G-4.5,sh.y<10?8.3:11.7]]);
      sht(sh.p,.2,{near:true});
    }else if(fin==='pen'){mv(sh.p,[[sh.p,G-5.5,R(8.5,11.5)]],.6,{beat:back[0]?.p??null});mv(sh.p,[[sh.p,G-3,10]],.45,{gkOut:1});sht(sh.p,.2,{near:true});}
    else sht(sh.p,.25);
  }else if(st==='rapido'){
    kind='Ataque rápido '+rel;lead='Ataque rápido em '+rel+'!';
    const team=(n>=2?[sh,mate,h2]:[sh]).filter((q,i,a)=>q&&a.indexOf(q)===i).slice(0,Math.max(1,n));
    const ys=team.length===1?[R(8,12)]:team.length===2?[yS,yO]:[yS,10,yO];
    team.forEach((q,i)=>{q.x=R(17,20);q.y=ys[i];});
    fA.filter(q=>!team.includes(q)).forEach(q=>{q.x=R(8,12);q.y=R(5,15);});
    const pairs=team.map((q,i)=>fD[i]).filter(Boolean);
    pairs.forEach((d,i)=>{const q=team[i];d.x=q.x+R(3.5,5);d.y=q.y+(10-q.y)*.25;d.hx=null;});
    fD.slice(team.length).forEach(d=>{d.x=R(11,14);d.y=R(6,14);d.hx=null;});
    const f=team.length===1&&fin==='assist'?'pen':fin,car=f==='assist'?(team.find(q=>q!==sh)??sh):sh;
    mv(car.p,team.map(q=>[q.p,q.x+R(5,7),q.y+(10-q.y)*.15]),.9);
    if(f==='assist'&&car!==sh){ps(car.p,sh.p,.35,[[sh.p,G-5.5,sh.y<10?8:12]]);sht(sh.p,.2);}
    else if(f==='pen'){mv(sh.p,[[sh.p,G-5.5,R(8.5,11.5)]],.6,{beat:pairs[team.indexOf(sh)]?.p??null});mv(sh.p,[[sh.p,G-3.2,10]],.4,{gkOut:.8});sht(sh.p,.2,{near:true});}
    else{mv(sh.p,[[sh.p,G-9,R(8,12)]],.4);sht(sh.p,.25);}
  }else if(st==='aclaramento'){
    const lat=Math.random()<.6;kind='Aclaramento no corredor '+(lat?'lateral':'central');lead='Aclaramento!';
    const car=fin==='assist'&&mate!==sh?mate:sh,others=fA.filter(q=>q!==car),yC=lat?(side?3.2:16.8):10;
    car.x=G-10.5;car.y=yC;const d=nearD(car);if(d){d.x=G-7.5;d.y=lat?(side?5:15):10;d.hx=null;}
    const away=lat?[[G-12.5,yO],[G-3.5,side?13:7],[G-14,10]]:[[G-8,3.4],[G-8,16.6],[G-14,yS]];
    mv(car.p,others.map((q,i)=>[q.p,...away[i%3]]),.8,{acl:true});
    if(car!==sh){mv(car.p,[[car.p,G-5.5,lat?(side?7:13):(side?8.5:11.5)]],.7,{beat:d?.p??null});ps(car.p,sh.p,.35,[[sh.p,G-2.6,sh.y<10?8.8:11.2]]);sht(sh.p,.15,{near:true});}
    else if(fin==='pen'){mv(sh.p,[[sh.p,G-5,lat?(side?7.5:12.5):R(9,11)]],.7,{beat:d?.p??null});mv(sh.p,[[sh.p,G-2.8,10]],.35,{gkOut:.8});sht(sh.p,.2,{near:true});}
    else{mv(sh.p,[[sh.p,G-7.5,lat?(side?7.5:12.5):R(9,11)]],.6,{beat:d?.p??null});sht(sh.p,.25);}
  }else if(st==='bloqueioind'){
    kind='Bloqueio indireto';lead='Bloqueio indireto!';
    const car=mate!==sh?mate:h2,scr=[h2,h3,...fA].find(q=>q!==car&&q!==sh)??car;
    car.x=G-11;car.y=side?5:15;sh.x=G-6.5;sh.y=yO;scr.x=G-9;scr.y=10;
    const d=nearD(sh);if(d){d.x=sh.x+1;d.y=sh.y+(10-sh.y)*.15;d.hx=null;}
    mv(car.p,[[scr.p,(d?.x??sh.x)-.4,(d?.y??sh.y)+(sh.y<10?.7:-.7)]],.7,{blk:scr.p,blkFor:sh.p});
    mv(car.p,[[sh.p,G-4,sh.y<10?8.6:11.4]],.5,{beat:d?.p??null,cutSh:sh.p});
    ps(car.p,sh.p,.35,null,{toCut:true});
    if(fin==='pen'){mv(sh.p,[[sh.p,G-2.8,10]],.35,{gkOut:.7});sht(sh.p,.15,{near:true});}else sht(sh.p,.15,{near:true});
  }else if(st==='fintasembola'){
    kind='Finta sem bola';lead='';
    const car=mate!==sh?mate:h2;car.x=G-11;car.y=yS;sh.x=G-7;sh.y=yO;
    const d=nearD(sh);if(d){d.x=sh.x+1;d.y=sh.y;d.hx=null;}
    mv(car.p,[[sh.p,sh.x-1.8,sh.y+(sh.y<10?-1.2:1.2)]],.5,{fsb:sh.p});
    mv(car.p,[[sh.p,G-3.2,sh.y<10?8.6:11.4]],.4,{beat:d?.p??null,cutSh:sh.p});
    ps(car.p,sh.p,.3,null,{toCut:true});sht(sh.p,.15,{near:true});
  }else if(st==='saida'){
    kind='Bola de saída';lead='';
    const c=mate!==sh?mate:h2,w=[h2,h3,...fA].find(q=>q!==c&&q!==sh)??c;
    c.x=19.6;c.y=10;w.x=17.5;w.y=yS;sh.x=21;sh.y=yO;fA.filter(q=>![c,w,sh].includes(q)).forEach(q=>{q.x=15;q.y=10;});
    dpos(fD,[[25,7],[25,13],[30.5,8],[30.5,12]]);L.ballStart={x:20,y:10};
    mv(c.p,[[c.p,19.8,10]],.35,{saida:true});
    ps(c.p,w.p,.4,[[sh.p,G-12,yO]]);
    mv(w.p,[[w.p,26,yS],[sh.p,G-7,yO]],.7);
    ps(w.p,sh.p,.45,[[sh.p,G-5,yO<10?8.5:11.5]]);sht(sh.p,.25);
  }else if(st==='livreind'){
    kind='Livre indireto no corredor central';lead='';
    const t=mate!==sh?mate:h2,x2=[h2,h3,...fA].find(q=>q!==t&&q!==sh)??t;
    t.x=G-11.8;t.y=10;sh.x=G-9.5;sh.y=yS;x2.x=G-6;x2.y=yO;
    dpos(fD,[[G-8.6,9],[G-8.6,11],[G-4.5,yS],[G-4.5,yO]]);L.ballStart={x:G-11.3,y:10};
    mv(t.p,[[t.p,G-11.6,10]],.4,{li:true});
    if(fin==='rem'&&Math.random()<.5){ps(t.p,sh.p,.35,[[sh.p,G-10.5,sh.y<10?7.5:12.5]]);sht(sh.p,.25);}
    else{ps(t.p,x2.p,.35);ps(x2.p,sh.p,.35,[[sh.p,G-4,sh.y<10?8.5:11.5]]);sht(sh.p,.2,{near:true});}
  }
  if(A.length){L.acts=A;L.kind=kind;L.lead486=lead;}
})(p2StyleActs);

// --- tipos de remate pela distância (curto até 4 m, médio até 10,4 m, longo) ---
const SK486={batido:'arma o remate batido',enrolado:'remata enrolado',arrastado:'remata arrastado',colado:'remata colado, à boca da baliza',pranchado:'remata de pranchada, ao revés',desvio:'desvia à boca da baliza'};
const SKV486={batido:.72,pranchado:.78,enrolado:.92,arrastado:1.02,colado:1.08,desvio:1};
function sk486(L,A,dist){
  if(/Desvio/.test(L.kind??''))return 'desvio';
  let sh=10;try{sh=skillValues(A.f).shooting??10;}catch{}
  const b=(sh-10)*.02;
  if(dist<4)return pick486([['colado',.45],['arrastado',.35],['batido',.2+b]]);
  if(dist<=10.4)return pick486([['batido',.45+b],['enrolado',.35],['arrastado',.2]]);
  return pick486([['batido',.55+b],['enrolado',.3],['pranchado',.15]]);
}
p2Start=(prev=>function(L){
  try{
    const pos=new Map(L.st.A.map(q=>[q.p,{x:q.x,y:q.y}]));
    for(const A of L.acts??[]){
      for(const [p,x,y] of A.m??[])pos.set(p,{x,y});
      if(A.k==='shot'&&A.f&&!A.lob&&!A.low&&!A.sk){const sp=pos.get(A.f);if(sp){const d=Math.hypot(P2_GX-sp.x,10-sp.y);A.sk=sk486(L,A,d);A.dist=d;
        if(!A.__sk){A.__sk=1;A.d*=SKV486[A.sk]??1;}
        if(['batido','enrolado','pranchado'].includes(A.sk))A.alt=pick486([[', rasteiro',.45],[', a meia altura',.35],[', alto',.2]]);}}
    }
  }catch(err){console.error(err);}
  prev(L);
  try{if(L.lead486&&L.lines){const k=L.lines.findIndex(Boolean);if(k>=0){L.lines[k]=L.lead486+' '+L.lines[k];L.li=-1;p2Say(L);}}}catch{}
})(p2Start);
p2Line=(prev=>function(L,A,i){
  try{
    if(A.gkl)return 'O guarda-redes '+P2N(A.f)+' lança o contra-ataque com um passe longo para '+P2N(A.to)+'…';
    if(A.acl)return P2N(A.o)+' fica com a bola e os colegas afastam-se para lhe abrir o corredor…';
    if(A.blk)return P2N(A.o)+' tem a bola e '+P2N(A.blk)+' faz o bloqueio ao defesa de '+P2N(A.blkFor)+'…';
    if(A.fsb)return P2N(A.o)+' tem a bola e '+P2N(A.fsb)+' faz a finta sem bola: vem ao encontro e muda de direção…';
    if(A.cutSh)return '';
    if(A.toCut)return P2N(A.f)+' serve '+P2N(A.to)+', que fugiu nas costas do defesa…';
    if(A.saida)return 'Bola de saída: '+P2N(A.o)+' põe a bola em jogo…';
    if(A.li)return 'Livre indireto no corredor central: '+P2N(A.o)+' prepara o lance…';
    if(A.c3)return P2N(A.o)+' acelera pelo meio; o terceiro atacante atrasa a corrida para dar linha de passe…';
    if(A.k==='shot'&&A.sk&&!A.out&&!A.post&&L.kind!=='Baliza deserta')return P2N(A.f)+' '+SK486[A.sk]+(A.alt??'')+'!';
  }catch{}
  return prev(L,A,i);
})(p2Line);

// --- defesa: quem marca o portador fecha o corredor central e aperta mais perto da baliza ---
p2Step=(prev=>function(L,dt){
  prev(L,dt);
  try{
    if(!L||L.done||!L.D)return;const c=L.A?.find(q=>q.p===L.owner);if(!c||c.p?.role==='GR')return;
    const deep=Math.hypot(P2_GX-c.x,10-c.y)<9;
    for(const d of L.D){if(d===L.gk||d.mark!==c||d.p===L.beat)continue;
      const tx=c.x+(deep?.9:1.5),ty=c.y+(10-c.y)*.38,k=(deep?.05:.03)*Math.min(2,dt*60);
      d.x+=(tx-d.x)*k;d.y+=(ty-d.y)*k;}
  }catch{}
})(p2Step);

// --- estatísticas do jogo: como nasceram os golos, transições e remates por distância ---
matchCentre=(prev=>function(live){
  let html=prev(live);
  try{
    const evs=live.events??[];for(const e of evs)if(!e.fase486&&(e.style||e.type==='direct'||e.type==='goal'&&e.direct))lvFase486(live,e);
    const [th,ta]=teamColours(live.home,live.away);
    const bar=(h,a)=>{const total=Math.max(1,h+a);return '<div class="stat-bar"><i style="width:'+(100*h/total)+'%;background:'+th+'"></i><i style="width:'+(100*a/total)+'%;background:'+ta+'"></i></div>';};
    const row=(l,h,a,hv=h,av=a)=>'<div class="stat-row"><b>'+h+'</b><span>'+l+'</span><b>'+a+'</b>'+bar(hv,av)+'</div>';
    const goals=t=>evs.filter(e=>e.type==='goal'&&e.team===t),fOf=e=>e.direct?'BP':e.fase486??'AO';
    const out=['AO','AR','CA','BP','ET','PP','OUT'].map(f=>{const h=goals(live.home).filter(e=>fOf(e)===f).length,a=goals(live.away).filter(e=>fOf(e)===f).length;
      return h||a||['AO','AR','CA','BP'].includes(f)?row(F486[f],h,a):'';}).join('');
    const tr=t=>{const l=evs.filter(e=>e.team===t&&['goal','chance','miss'].includes(e.type)&&!e.direct&&['AR','CA'].includes(e.fase486));const g=l.filter(e=>e.type==='goal').length;
      return [g+'/'+l.length,g];};
    const [h1,hv]=tr(live.home),[a1,av]=tr(live.away);
    const dist=(t,k)=>evs.filter(e=>e.team===t&&['goal','chance','miss'].includes(e.type)&&!e.direct&&e.dist486===k).length;
    const sec='<h3 class="centre-sub">Como nasceram os golos</h3>'+out+
      '<h3 class="centre-sub">Transições e remates</h3>'+row('Transições: golos / oportunidades',h1,a1,hv,av)+
      [['curta','Remates de perto (até 4 m)'],['media','Remates de meia distância (4 a 10 m)'],['longa','Remates de longe (mais de 10 m)']].map(([k,l])=>row(l,dist(live.home,k),dist(live.away,k))).join('');
    const anchor='<h3 class="centre-sub">Probabilidade de vitória</h3>';
    html=html.includes(anchor)?html.replace(anchor,sec+anchor):html.replace('</section>',sec+'</section>');
  }catch(err){console.error(err);}
  return html;
})(matchCentre);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
