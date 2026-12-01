"""V4.80 · Lances variados na pista e relato a acompanhar o desenho (pedido do utilizador: «vi muitos lances iguais»).
- Posições de partida pela tática de cada equipa (`P2.ctx`, `p2Base`): ataque 2-2 (Quadrado), 1-2-1 (Losango), 3-1 e 4-0
  (Mobilidade total); defesa à zona 2-2, zona em losango, individual e mistas — os defesas da zona guardam a sua zona
  (`L.zoneW`), os da individual colam ao atacante (`L.defK`) e cada defesa marca o atacante mais próximo.
- Cada tipo de lance tem 2–3 variantes (`p2StyleActs` refeito): desvio da ala / do meio / passe atrasado de trás da baliza;
  bomba do meio / de primeira após passe / em condução lateral; bloqueio para o portador / bloqueio e continuação; picadinha
  frente a frente / a sair de trás da baliza; por trás da baliza com remate ao poste / com passe para o pivô; tabela /
  triangulação; meia-volta do pivô / após passe da ala; transição 3 para 2 / 2 para 1 / saída longa da tabela de fundo;
  isolado direto / a entrar pela ala / que trava e espera; recarga ao poste mais próximo / mais distante; bola ao poste de
  longe / de perto; superioridade em U / com mudança de lado e segundo poste / a acabar no pivô.
- Atributos no desenho: jogadores rápidos chegam mais depressa (`velocidade`), guarda-redes bons no 1 contra 1 saem mais
  da baliza nos lances isolados (`gkOut`).
- Lances de contra-ataque (`e.via.c`) são sempre transição/isolado/picadinha (`lvStyleFor`), com quem recuperou a bola a
  lançar a jogada — o desenho e o relato contam a mesma história.
- Relato passo a passo (`L.lines`): enquanto a pista desenha, a faixa vai escrevendo o lance («Fulano conduz…», «passa
  para…», «remata!») sem dizer o desfecho; quando o desenho acaba aparece a frase completa e o resultado."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("L.D.forEach(d=>{if(d===L.gk||!d.mark)return;const k=d.p===L.beat?.012:.06;const tx=d.mark.x+1.6,ty=d.mark.y+(10-d.mark.y)*.18;d.x+=(tx-d.x)*k;d.y+=(ty-d.y)*k;});",
     "L.D.forEach(d=>{if(d===L.gk||!d.mark)return;const k=d.p===L.beat?.012:(L.defK??.06);let tx=d.mark.x+1.6,ty=d.mark.y+(10-d.mark.y)*.18;if(L.zoneW&&d.hx!=null){tx=tx*(1-L.zoneW)+d.hx*L.zoneW;ty=ty*(1-L.zoneW)+d.hy*L.zoneW;}d.x+=(tx-d.x)*k;d.y+=(ty-d.y)*k;});", "def-move")

JS = r"""
// ===== V4.80 · Lances variados (tática, variantes, atributos) e relato passo a passo =====
P2.ctx=null;
const P2_ATT={square:[[-11,6.5],[-11,13.5],[-5.5,4.5],[-5.5,15.5]],diamond:[[-12.5,10],[-7.5,4.5],[-7.5,15.5],[-2.8,10]],
  perimeter:[[-10,4.5],[-11.5,10],[-10,15.5],[-3,10]],rotation:[[-9,4],[-11.5,8],[-11.5,12],[-9,16]]};
const P2_DEF={zone:[[-3.5,7],[-3.5,13],[-8,7.5],[-8,12.5]],zoneDiamond:[[-2.5,10],[-6,6],[-6,14],[-10,10]]};
const P2_DEFK={zone:[.06,.45],zoneDiamond:[.06,.45],individual:[.095,0],mixed:[.075,.2],mixedTwo:[.085,.1]};
p2Base=(prev=>function(att,def,shape){
  const r=prev(att,def,shape);if(shape!=='attack'||!P2.ctx)return r;
  try{
    const ap=P2_ATT[P2.ctx.att?.organizedAttack]??P2_ATT.square,dk=P2.ctx.def?.organizedDefense,dp=P2_DEF[dk]??P2_DEF.zone;
    const fa=r.A.filter(q=>q.p?.role!=='GR'),fd=r.D.filter(q=>q.p?.role!=='GR');
    fa.forEach((q,i)=>{const s=ap[i%ap.length];q.x=P2_GX+s[0]+p2rnd(-.6,.6);q.y=s[1]+p2rnd(-.6,.6);});
    fd.forEach((q,i)=>{const s=dp[i%dp.length];q.x=P2_GX+s[0]+p2rnd(-.4,.4);q.y=s[1]+p2rnd(-.4,.4);q.hx=q.x;q.hy=q.y;});
  }catch(e){console.error(e);}
  return r;
})(p2Base);
p2Build=(prev=>function(live,e){
  try{const attTeam=e?.team,own=attTeam===state.team,rival=live.home===state.team?live.away:live.home;
    const mine=live.tactic??state.tactic,theirs=opponentPlan(live,rival);
    P2.ctx={att:own?mine:theirs,def:own?theirs:mine};}catch{P2.ctx=null;}
  try{const L=prev(live,e);if(L&&P2.ctx){const dk=P2.ctx.def?.organizedDefense,k=P2_DEFK[dk]??P2_DEFK.zone;L.defK=k[0];L.zoneW=k[1];}return L;}
  finally{P2.ctx=null;}
})(p2Build);
const p2Spd=p=>{try{return skillValues(p).speed??10;}catch{return 10;}};
function p2Var(n){return Math.floor(Math.random()*n);}
p2StyleActs=function(live,e,L){
  const st=e.style,fA=L.st.A.filter(q=>q.p&&q.p.role!=='GR');if(fA.length<2)return;
  const sh=fA.find(q=>q.p===L.shooter)??fA.at(-1),oth=fA.filter(q=>q!==sh),h1=oth[0],h2=oth[1]??oth[0],h3=oth[2]??h2;
  const asg=typeof e.assist==='string'?fA.find(q=>q.p.name===e.assist):null;let mate=asg&&asg!==sh?asg:h1;
  const side=Math.random()<.5,yS=side?6:14,yO=side?14:6,R=p2rnd,G=P2_GX;
  const nearDef=q=>L.st.D.filter(d=>d.p?.role!=='GR').sort((a,b)=>Math.hypot(a.x-q.x,a.y-q.y)-Math.hypot(b.x-q.x,b.y-q.y))[0];
  const A=[];let kind=L.kind;const mv=(o,m,d,x)=>A.push({k:'move',m,d,o,...x}),ps=(f,to,d,m,x)=>A.push({k:'pass',f,to,d,m,...x}),sht=(f,d,x)=>A.push({k:'shot',f,d,...x});
  if(st==='desvio'){kind='Desvio à boca da baliza';const v=p2Var(3);
    if(v===0){mv(mate.p,[[mate.p,G-R(9,11),yS],[sh.p,G-1.3,side?9.1:10.9]],1);ps(mate.p,sh.p,.3);sht(sh.p,.15,{near:true});}
    else if(v===1){mv(mate.p,[[mate.p,G-R(11,13),R(9,11)],[sh.p,G-1.2,side?10.9:9.1]],1);ps(mate.p,sh.p,.32);sht(sh.p,.15,{near:true});}
    else{mv(mate.p,[[mate.p,G-.6,yS],[sh.p,G-3.2,10]],1);mv(mate.p,[[mate.p,39.1,side?8.5:11.5]],.5);ps(mate.p,sh.p,.3,[[sh.p,G-2.2,side?9.6:10.4]]);sht(sh.p,.15,{near:true});}}
  else if(st==='bomba'){kind='Bomba de meia distância';const v=p2Var(3);
    if(v===0){mv(sh.p,[[sh.p,G-R(11.5,13.5),R(8.5,11.5)],[h1.p,G-5,yS],[h2.p,G-5,yO]],1);sht(sh.p,.2);}
    else if(v===1){mv(mate.p,[[mate.p,G-9,yS],[sh.p,G-12,yO]],.9);ps(mate.p,sh.p,.4);sht(sh.p,.2);}
    else{mv(sh.p,[[sh.p,G-12,yS]],.6);mv(sh.p,[[sh.p,G-11.5,yO]],1);sht(sh.p,.2);}}
  else if(st==='bloqueio'){kind='Bloqueio e remate';const to={x:G-8.5,y:side?8:12},d=nearDef(to);const v=p2Var(2);
    if(v===0){mv(sh.p,[[sh.p,to.x-2,to.y],[h1.p,(d?.x??to.x+1)-.8,(d?.y??to.y)+.3]],.9,{beat:d?.p??null});mv(sh.p,[[sh.p,to.x,to.y]],.45);sht(sh.p,.3);}
    else{mv(h1.p,[[h1.p,to.x-2,to.y],[sh.p,(d?.x??to.x+1)-.8,(d?.y??to.y)+.3]],.9,{beat:d?.p??null});mv(h1.p,[[h1.p,to.x+.8,to.y],[sh.p,G-3.5,side?11:9]],.55);ps(h1.p,sh.p,.3);sht(sh.p,.2,{near:true});}}
  else if(st==='picadinha'){kind='Picadinha';const d=nearDef(sh);const v=p2Var(2);
    if(v===0){mv(sh.p,[[sh.p,G-6,R(8.5,11.5)]],.9,{beat:d?.p??null});mv(sh.p,[[sh.p,G-2.8,R(9.3,10.7)]],.6,{gkOut:1});sht(sh.p,.6,{lob:true,near:true});}
    else{mv(sh.p,[[sh.p,G-.6,yS]],.8);mv(sh.p,[[sh.p,39,10]],.5);mv(sh.p,[[sh.p,G-.3,yO]],.4);sht(sh.p,.55,{lob:true,near:true});}}
  else if(st==='tras'){kind='Por trás da baliza';const v=p2Var(2);
    if(v===0){mv(sh.p,[[sh.p,G-.6,yS],[h1.p,G-6,yO]],.9);mv(sh.p,[[sh.p,39.1,10]],.55);mv(sh.p,[[sh.p,G-.2,yO]],.4);sht(sh.p,.2,{near:true});}
    else{mv(mate.p,[[mate.p,G-.6,yS],[sh.p,G-4,10]],.9);mv(mate.p,[[mate.p,39.1,10]],.5);ps(mate.p,sh.p,.3,[[sh.p,G-3,side?10.6:9.4]]);sht(sh.p,.2,{near:true});}}
  else if(st==='combinacao'){kind='Tabela na área';const v=p2Var(2);
    if(v===0){mv(sh.p,[[sh.p,G-7,yS],[mate.p,G-4.5,side?9:11]],.9);ps(sh.p,mate.p,.3,[[sh.p,G-3.8,side?7.8:12.2]]);ps(mate.p,sh.p,.3,[[sh.p,G-3,side?8.6:11.4]]);sht(sh.p,.2,{near:true});}
    else{const t3=h2!==mate?h2:h3;mv(sh.p,[[sh.p,G-8,yS],[mate.p,G-6,10],[t3.p,G-5,yO]],.9);ps(sh.p,mate.p,.28);ps(mate.p,t3.p,.28,[[sh.p,G-3.5,side?8.5:11.5]]);ps(t3.p,sh.p,.3);sht(sh.p,.2,{near:true});}}
  else if(st==='meiavolta'){kind='Remate à meia-volta';const v=p2Var(2);
    if(v===0){mv(mate.p,[[mate.p,G-9,yS],[sh.p,G-4.5,10]],.9);ps(mate.p,sh.p,.35);mv(sh.p,[[sh.p,G-4.2,side?10.8:9.2]],.35);sht(sh.p,.25);}
    else{mv(mate.p,[[mate.p,G-3,yS],[sh.p,G-5.5,10]],.9);ps(mate.p,sh.p,.3);mv(sh.p,[[sh.p,G-5,side?10.6:9.4]],.35);sht(sh.p,.25);}}
  else if(st==='transicao'){const v=fA.length>=3?p2Var(3):1;L.st.D.forEach(d=>{if(d.p?.role!=='GR'){d.x=R(17,21);d.hx=null;}});
    if(v===0){kind='Transição: 3 para 2';const rec=e.via?.r?fA.find(q=>q.p.name===e.via.r&&q!==sh):null;const tri=[sh,rec??h1,h2].filter((q,i,a)=>q&&a.indexOf(q)===i);tri.forEach((q,i)=>{q.x=R(13,16);q.y=[10,4.5,15.5][i]??10;});const c=tri[1]??tri[0];
      mv(c.p,tri.map((q,i)=>[q.p,R(24,27),[10,5,15][i]??10]),1.1);ps(c.p,sh.p,.4,[[sh.p,G-6,9.5]]);mv(sh.p,[[sh.p,G-3.6,side?9:11]],.5);sht(sh.p,.25);}
    else if(v===1){kind='Transição: 2 para 1';{const rec=e.via?.r?fA.find(q=>q.p.name===e.via.r&&q!==sh):null;if(rec)mate=rec;}sh.x=R(14,17);sh.y=yS;mate.x=R(14,17);mate.y=yO;L.st.D.forEach((d,i)=>{if(d.p?.role!=='GR'&&i>1)d.x=R(10,13);});
      mv(mate.p,[[mate.p,G-7,yO],[sh.p,G-7,yS]],1.2);ps(mate.p,sh.p,.35,[[sh.p,G-4,side?8:12]]);sht(sh.p,.22,{near:true});}
    else{kind='Saída longa da tabela de fundo';const lb=L.st.A.find(q=>q.p?.role==='GR')??mate;sh.x=R(18,21);sh.y=yS;
      mv(lb.p,[[lb.p,lb.x+.4,lb.y]],.3);ps(lb.p,sh.p,.7,[[sh.p,G-9,yS]]);mv(sh.p,[[sh.p,G-4,side?8.5:11.5]],.8);sht(sh.p,.22);}}
  else if(st==='isolado'){kind='Particular com o guarda-redes';L.st.D.forEach(d=>{if(d.p?.role!=='GR'){d.x=R(13,17);d.hx=null;}});const v=p2Var(3);
    if(v===0){sh.x=19;sh.y=10;mv(sh.p,[[sh.p,G-4,R(9.2,10.8)]],1.4,{gkOut:1.2});sht(sh.p,.25,{near:true});}
    else if(v===1){sh.x=19;sh.y=yS;mv(sh.p,[[sh.p,G-6,side?7:13]],1.1);mv(sh.p,[[sh.p,G-3.6,10]],.6,{gkOut:1.2});sht(sh.p,.25,{near:true});}
    else{sh.x=19;sh.y=10;mv(sh.p,[[sh.p,G-4,10]],1.3,{gkOut:1});mv(sh.p,[[sh.p,G-3.4,10]],.7,{gkOut:1.4,trava:true});sht(sh.p,.25,{near:true});}}
  else if(st==='recarga'){kind='Recarga — segundo momento';const v=p2Var(2),s1=mate;
    mv(s1.p,[[s1.p,G-7,yS],[sh.p,G-4,v?yS:yO]],.9);sht(s1.p,.3,{out:'defesa'});
    ps(null,sh.p,.35,[[sh.p,G-2.4,v?(side?9:11):(side?11:9)]]);sht(sh.p,.2,{near:true});}
  else if(st==='poste'){kind='Bola ao poste';const v=p2Var(2);
    if(v===0){mv(sh.p,[[sh.p,G-R(7,9),R(8,12)]],1);sht(sh.p,.3,{post:true});}
    else{mv(mate.p,[[mate.p,G-6,yS],[sh.p,G-3,yO]],.9);ps(mate.p,sh.p,.3);sht(sh.p,.2,{post:true});}}
  else if(st==='powerplay'){kind='Superioridade numérica';const rm=L.st.D.filter(d=>d.p?.role!=='GR').at(-1);if(rm)L.st.D=L.st.D.filter(d=>d!==rm);
    const spots=[[G-5.5,4.6],[G-10,8.2],[G-10,11.8],[G-5.5,15.4]],four=[...fA].slice(0,4),ord=side?four:[...four].reverse();
    if(!ord.includes(sh))ord[ord.length-1]=sh;const v=p2Var(3);
    ord.forEach((q,i)=>{q.x=spots[i][0]-2;q.y=spots[i][1];});mv(ord[0].p,ord.map((q,i)=>[q.p,spots[i][0],spots[i][1]]),.8);
    if(v===0){for(let i=1;i<ord.length;i++)ps(ord[i-1].p,ord[i].p,.4);mv(ord.at(-1).p,[[ord.at(-1).p,G-4,ord.at(-1).y<10?7:13]],.45);sht(ord.at(-1).p,.25);}
    else if(v===1){ps(ord[0].p,ord[1].p,.35);ps(ord[1].p,ord.at(-1).p,.55,[[ord.at(-1).p,G-2,ord.at(-1).y<10?8.6:11.4]]);sht(ord.at(-1).p,.2,{near:true});}
    else{const piv=ord.at(-1);ps(ord[0].p,ord[1].p,.35);ps(ord[1].p,ord[2]?.p??piv.p,.35);ps(ord[2]?.p??ord[1].p,piv.p,.35,[[piv.p,G-2.8,10]]);sht(piv.p,.2,{near:true});}}
  if(A.length){L.acts=A;L.kind=kind;}
};
// lances nascidos de um contra-ataque são desenhados e contados como transição ou isolado
lvStyleFor=(prev=>function(live,e,kind){
  if(e?.type!=='direct'&&e?.via?.c&&kind!=='recarga'){let pp=false;try{pp=servingSuspensions(live,e.team===live.home?live.away:live.home).length>0;}catch{}
    if(!pp)return e.via.r&&Math.random()<.65?'transicao':(Math.random()<.25?'picadinha':'isolado');}
  return prev(live,e,kind);
})(lvStyleFor);
// atributos: os mais rápidos chegam primeiro; relato passo a passo
const P2N=p=>'<strong>'+reportName(p?.name??'')+'</strong>';
function p2Line(L,A,i){
  const o=A.o,first=i===0;
  if(A.k==='move'){
    if(A.trava)return P2N(o)+' trava e espera pelo guarda-redes…';
    if(A.fake!=null)return P2N(o)+' finta…';
    if(A.beat)return P2N(o)+' passa por '+reportName(A.beat.name??'')+'…';
    const tgt=(A.m??[]).find(x=>x[0]===o);if(tgt&&tgt[1]>P2_GX)return P2N(o)+' leva o jogo para trás da baliza…';
    if(A.gkOut)return P2N(o)+' isola-se frente ao guarda-redes…';
    if(o?.role==='GR')return P2N(o)+' lança o ataque da tabela de fundo…';
    return first?P2N(o)+' conduz a bola…':(i>0&&L.acts[i-1].k==='pass'?'':P2N(o)+' avança…');
  }
  if(A.k==='pass')return A.f?P2N(A.f)+' passa para '+P2N(A.to)+'…':'A bola sobra para '+P2N(A.to)+'…';
  if(A.k==='shot'){const f=A.f;
    if(A.out==='defesa')return P2N(f)+' remata… o guarda-redes defende!';
    if(A.lob)return P2N(f)+' tenta a picadinha…';if(A.low)return P2N(f)+' tenta por baixo do guarda-redes…';
    if(A.near)return P2N(f)+' remata à boca da baliza…';return P2N(f)+' remata!';}
  return '';
}
p2Start=(prev=>function(L){
  try{for(const A of L.acts??[])if(A.k==='move'&&A.o&&!A.__s){A.__s=1;A.d*=Math.max(.8,Math.min(1.3,1.18-(p2Spd(A.o)-10)*.035));}}catch{}
  prev(L);
  try{
    const fa=L.A.filter(q=>q.p?.role!=='GR'),used=new Set();
    for(const d of L.D.filter(q=>q!==L.gk)){const t=fa.filter(q=>!used.has(q)).sort((a,b)=>Math.hypot(a.x-d.x,a.y-d.y)-Math.hypot(b.x-d.x,b.y-d.y))[0]??fa[0];if(t){d.mark=t;used.add(t);}}
    let last=null;L.lines=L.acts.map((A,i)=>{let t=p2Line(L,A,i);const who=A.k==='pass'?A.f:A.k==='shot'?A.f:A.o;
      if(t&&who&&who===last){const nm=P2N(who)+' ';if(t.startsWith(nm))t=(A.k==='shot'?'e ':'')+t.slice(nm.length);}
      if(t)last=A.k==='pass'?A.to:who;return t;});L.li=-1;L.gkAg=(()=>{try{const k=skillValues(L.gk?.p);return 1+((k.oneOnOne??10)-10)*.08;}catch{return 1;}})();
    p2Say(L);
  }catch(e){console.error(e);}
})(p2Start);
function p2Say(L){
  if(!L||L.li===L.i||L.done)return;L.li=L.i;
  const el=document.querySelector('.lv2 .lv2-ticker');if(!el||!P2.box||!document.body.contains(P2.box))return;
  const txt=L.lines.slice(0,L.i+1).filter(Boolean).join(' ');
  el.classList.remove('goal');el.innerHTML='<b>'+formatClock(Math.round((L.minute??0)*60))+'</b><span>'+(txt||'…')+'</span>';
}
p2Step=(prev=>function(L,dt){
  prev(L,dt);
  try{if(L&&!L.done){p2Say(L);const A=L.acts[L.i];if(A?.gkOut&&L.gk){const tx=P2_GX-.9-A.gkOut*(L.gkAg??1);L.gk.x+=(tx-L.gk.x)*.08;}}}catch{}
})(p2Step);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
