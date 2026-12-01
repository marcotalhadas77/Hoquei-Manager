"""V4.81 · Lances novos vistos nos vídeos do utilizador (só esses, a pedido dele), na pista 2D e no relato:
- `cruzado`: cruzamento rasteiro / remate cruzado ao segundo poste para a emenda («não aparece ninguém para a emenda»,
  «jogador liberto ao segundo poste»);
- `individual`: jogada individual em velocidade («passa no primeiro, passa no segundo…», «fura») — pelo meio ou pela ala
  junto à tabela a cortar para dentro;
- `tabelafundo`: jogo com a tabela de fundo («conta com o apoio da tabela», a bola sobra da tabela de fundo) — a bola bate
  na tabela e chega a um colega (`A.via` na pista);
- `pressao`: pressão alta e roubo de bola junto à área adversária, remate rápido (`L.ballStart`);
- `canto`: livre de canto com jogada ensaiada (a bola sai do canto);
- `grfora` (5 contra 4 com o teu guarda-redes fora, `live.extraAttacker`) e `deserta` (golo/remate para a baliza deserta
  quando o teu guarda-redes saiu).
Escolha (`lvStyleFor`): guarda-redes fora primeiro; roubos lá à frente → pressão alta (60%); ataques organizados e tabelas
→ 30% para os estilos novos."""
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
// ===== V4.81 · Lances novos dos vídeos: cruzado, individual, tabela de fundo, pressão alta, canto, guarda-redes fora =====
Object.assign(P2_LINES,{
  cruzado:{goal:['Cruzamento rasteiro a atravessar a área e, ao segundo poste, a emenda é certeira!','Remate cruzado e o colega, liberto ao segundo poste, só tem de encostar. Golo!'],
    save:['Cruzamento para o segundo poste, mas o guarda-redes estica-se e corta a emenda.'],
    miss:['Remate cruzado a atravessar toda a área e não aparece ninguém para a emenda.','O cruzamento chega ao segundo poste, mas a emenda sai por cima.']},
  individual:{goal:['Arranca em velocidade: passa no primeiro, passa no segundo e remata para o golo!','Fura pelo meio, deixa dois adversários para trás e não perdoa!','Conduz junto à tabela, corta para dentro e remata cruzado. Golo!'],
    save:['Jogada individual de encher o olho, mas o guarda-redes trava o remate final.','Passa no primeiro, passa no segundo, não passa no terceiro: o guarda-redes fica com a bola.'],
    miss:['Grande arrancada individual, mas o remate sai ao lado.']},
  tabelafundo:{goal:['Joga com a tabela de fundo, a bola volta à área e o colega remata para o golo!','Conta com o apoio da tabela de fundo e serve o companheiro, que não falha!'],
    save:['A bola bate na tabela de fundo e sobra na área, mas o guarda-redes reage a tempo.'],
    miss:['Passe com a ajuda da tabela de fundo, mas o remate sai ao lado.']},
  pressao:{goal:['Pressão alta! Rouba a bola junto à área adversária e remata de imediato. Golo!','A equipa pressiona em bloco no canto, recupera a bola e marca antes de o adversário se organizar!'],
    save:['Roubo de bola em pressão alta e remate rápido, mas o guarda-redes estava atento.'],
    miss:['Recupera a bola lá à frente, mas o remate apressado sai ao lado.']},
  canto:{goal:['Livre de canto bem trabalhado: a bola sai do canto, chega à entrada da área e o remate entra!','Jogada ensaiada no livre de canto e golo!'],
    save:['Livre de canto, remate à entrada da área e defesa segura do guarda-redes.'],
    miss:['O livre de canto acaba num remate que sai por cima.']},
  grfora:{goal:['Cinco contra quatro! O guarda-redes saiu, a bola circula e o jogador a mais faz a diferença. Golo!'],
    save:['Cinco contra quatro com o guarda-redes fora, mas o remate é defendido.'],
    miss:['Com o guarda-redes fora, a equipa carrega, mas o remate sai ao lado.']},
  deserta:{goal:['A baliza está deserta! Recupera a bola e remata de longe para o fundo das redes.','Golo na baliza deserta: o guarda-redes tinha saído para o 5 contra 4.'],
    save:['Remate para a baliza deserta, mas um defesa corta em cima da linha!'],
    miss:['Remate de longe para a baliza deserta... ao lado! Que susto.']}
});
const LV_NEW=['cruzado','individual','tabelafundo','canto'];
lvStyleFor=(prev=>function(live,e,kind){
  try{if(e?.type!=='direct'&&Number.isInteger(live?.extraAttacker)){
    if(e.team===state.team)return 'grfora';
    if(e.type!=='chance')return 'deserta';}}catch{}
  const s=prev(live,e,kind);
  if(e?.type==='direct'||s==='recarga'||s==='powerplay')return s;
  if(e?.via?.c&&!e.via.r&&Math.random()<.6)return 'pressao';
  if(!e?.via?.c&&(!kind||kind==='combinacao')&&Math.random()<.3)return LV_NEW[Math.floor(Math.random()*LV_NEW.length)];
  return s;
})(lvStyleFor);
p2StyleActs=(prev=>function(live,e,L){
  const st=e.style;if(!P2_LINES[st]||!['cruzado','individual','tabelafundo','pressao','canto','grfora','deserta'].includes(st))return prev(live,e,L);
  let fA=L.st.A.filter(q=>q.p&&q.p.role!=='GR');if(fA.length<2)return;
  const sh=fA.find(q=>q.p===L.shooter)??fA.at(-1),oth=fA.filter(q=>q!==sh),h1=oth[0],h2=oth[1]??oth[0];
  const asg=typeof e.assist==='string'?fA.find(q=>q.p.name===e.assist):null,mate=asg&&asg!==sh?asg:h1;
  const side=Math.random()<.5,yS=side?6:14,yO=side?14:6,R=p2rnd,G=P2_GX,v=Math.random()<.5;
  const defs=()=>L.st.D.filter(d=>d.p?.role!=='GR'),near=q=>defs().sort((a,b)=>Math.hypot(a.x-q.x,a.y-q.y)-Math.hypot(b.x-q.x,b.y-q.y));
  const A=[];let kind=L.kind;const mv=(o,m,d,x)=>A.push({k:'move',m,d,o,...x}),ps=(f,to,d,m,x)=>A.push({k:'pass',f,to,d,m,...x}),sht=(f,d,x)=>A.push({k:'shot',f,d,...x});
  if(st==='cruzado'){kind='Cruzamento ao segundo poste';
    if(v){mv(mate.p,[[mate.p,G-3,yS],[sh.p,G-6,yO]],.9);mv(mate.p,[[mate.p,G-1.5,side?7:13]],.4);ps(mate.p,sh.p,.4,[[sh.p,G-1.3,side?11.2:8.8]]);sht(sh.p,.15,{near:true});}
    else{mv(mate.p,[[mate.p,G-9,yS],[sh.p,G-5,yO]],.9);ps(mate.p,sh.p,.45,[[sh.p,G-1.4,side?11:9]]);sht(sh.p,.15,{near:true});}}
  else if(st==='individual'){kind='Jogada individual';const ds=near(sh).slice(0,2);
    if(v){sh.x=G-16;sh.y=10;mv(sh.p,[[sh.p,G-10,R(8.5,11.5)]],.8,{beat:ds[0]?.p});mv(sh.p,[[sh.p,G-6,R(8,12)]],.6,{beat:ds[1]?.p});mv(sh.p,[[sh.p,G-4,10]],.4);sht(sh.p,.22);}
    else{sh.x=G-14;sh.y=side?1.6:18.4;mv(sh.p,[[sh.p,G-6,side?1.8:18.2]],.9,{beat:ds[0]?.p});mv(sh.p,[[sh.p,G-4,side?7.5:12.5]],.6,{beat:ds[1]?.p});sht(sh.p,.22);}}
  else if(st==='tabelafundo'){kind='Jogo com a tabela de fundo';
    mv(mate.p,[[mate.p,G-2,yS],[sh.p,G-5,yO]],.9);ps(mate.p,sh.p,.55,[[sh.p,G-3.6,side?11:9]],{via:{x:39.7,y:side?8.5:11.5}});sht(sh.p,.2,{near:true});}
  else if(st==='pressao'){kind='Pressão alta';const d0=defs().sort((a,b)=>b.x-a.x)[0];const bx=d0?d0.x:G-5,by=d0?d0.y:yS;
    if(d0){d0.x=G-4.5;d0.y=yS;}sh.x=G-6.2;sh.y=yS+(side?.8:-.8);mate.x=G-8;mate.y=yO;L.ballStart={x:G-4.2,y:yS};
    ps(null,sh.p,.3,null,{steal:true});mv(sh.p,[[sh.p,G-3.8,side?8.6:11.4]],.45);sht(sh.p,.2,{near:true});}
  else if(st==='canto'){kind='Livre de canto';const cy=side?.9:19.1;mate.x=39.2;mate.y=cy;sh.x=G-7;sh.y=10;h2.x=G-2;h2.y=side?7.5:12.5;L.ballStart={x:39.3,y:cy};
    mv(mate.p,[[mate.p,39,side?1.2:18.8]],.4,{canto:true});ps(mate.p,sh.p,.5,[[sh.p,G-6.5,10]]);sht(sh.p,.25);}
  else if(st==='grfora'){kind='Cinco contra quatro (guarda-redes fora)';const ex=state.players[live.extraAttacker];
    L.st.A=L.st.A.filter(q=>q.p?.role!=='GR');if(ex&&!L.st.A.some(q=>q.p===ex))L.st.A.push({p:ex,x:G-10,y:10});fA=L.st.A;
    const spots=[[G-5,4.4],[G-10,7.5],[G-12,10],[G-10,12.5],[G-5,15.6]],ord=side?[...fA]:[...fA].reverse();if(!ord.includes(sh))ord[ord.length-1]=sh;
    ord.forEach((q,i)=>{const s=spots[i%5];q.x=s[0]-2;q.y=s[1];});mv(ord[0].p,ord.map((q,i)=>[q.p,spots[i%5][0],spots[i%5][1]]),.8);
    for(let i=1;i<ord.length;i++)ps(ord[i-1].p,ord[i].p,.35);sht(ord.at(-1).p,.25);}
  else if(st==='deserta'){kind='Baliza deserta';L.st.D=L.st.D.filter(d=>d.p?.role!=='GR');sh.x=G-20;sh.y=R(7,13);
    mv(sh.p,[[sh.p,G-17,R(8,12)]],.6);sht(sh.p,.6);}
  if(A.length){L.acts=A;L.kind=kind;}
})(p2StyleActs);
// pista: bola que sai de outro sítio (roubo, canto) e passe com a tabela de fundo
p2Start=(prev=>function(L){prev(L);try{if(L.ballStart){L.ball={...L.ballStart};p2Prep(L);}}catch{}})(p2Start);
p2Step=(prev=>function(L,dt){
  prev(L,dt);
  try{const A=L&&!L.done?L.acts[L.i]:null;
    if(A?.k==='pass'&&A.via&&A.b0){const t=L.A.find(q=>q.p===A.to);if(t){const p=Math.min(1,L.t/A.d);
      if(p<.5){L.ball.x=A.b0.x+(A.via.x-A.b0.x)*p*2;L.ball.y=A.b0.y+(A.via.y-A.b0.y)*p*2;}else{const q=(p-.5)*2;L.ball.x=A.via.x+(t.x-A.via.x)*q;L.ball.y=A.via.y+(t.y-A.via.y)*q;}}}}catch{}
})(p2Step);
p2Line=(prev=>function(L,A,i){
  if(A.canto)return 'Livre de canto: '+P2N(A.o)+' põe a bola em jogo…';
  if(A.steal)return 'Pressão alta! '+P2N(A.to)+' rouba a bola…';
  if(A.k==='pass'&&A.via)return P2N(A.f)+' joga com a tabela de fundo…';
  if(A.k==='pass'&&A.f&&L.kind==='Cruzamento ao segundo poste')return P2N(A.f)+' cruza para o segundo poste…';
  if(A.k==='move'&&A.o&&L.kind==='Jogada individual'&&A.beat)return P2N(A.o)+' passa por '+reportName(A.beat.name??'')+'…';
  if(L.kind==='Baliza deserta'&&A.k==='shot')return P2N(A.f)+' remata de longe para a baliza deserta…';
  if(i===0&&L.kind?.startsWith('Cinco contra quatro'))return 'Cinco contra quatro, com o guarda-redes fora…';
  return prev(L,A,i);
})(p2Line);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
