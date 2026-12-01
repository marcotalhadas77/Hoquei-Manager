"""V4.53 · Motor de jogo jogada a jogada (caminho A, fase 1: o teu jogo ao vivo), com ideias do CM4 lido no REA
(MATCH_PLAYER::action: decisões por jogador, risco de interceção do passe, finta que «congela» o adversário):
- cada minuto, cada equipa tem várias posses de bola; cada posse é uma sequência de duelos entre jogadores concretos:
  construção (quem passa × quem tenta cortar), entrada na zona de remate (quem conduz/finta × quem marca) e remate;
- o número de oportunidades perigosas continua a vir da força das equipas (tática, atributos, energia, moral), por isso
  o equilíbrio de golos fica igual; o que muda é QUEM as cria (quem ganhou os duelos) e a QUALIDADE da oportunidade
  (duelos ganhos com folga dão oportunidades melhores);
- as posses que não chegam ao remate dão estatísticas verdadeiras: passes falhados, interceções, desarmes, remates sem perigo;
- estatísticas novas no jogo e no resumo (posse de bola, passes certos, bolas recuperadas, remates);
- nota de 1 a 10 por jogador no fim do jogo (melhor em campo) e média da época (p.mr) nos jogos oficiais."""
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
// ===== V4.53 · Motor jogada a jogada (fase 1) =====
const PL_POSS=1.5;// posses de bola por minuto e por equipa
const plClamp=(x,a,b)=>Math.max(a,Math.min(b,x));
let plCache=new Map();
function plSk(p){let s=plCache.get(p.id);if(!s){const k=skillValues(p),m=(.7+.003*(p.fitness??80))*playerMult(p);s={};for(const key in k)s[key]=(k[key]??0)*m;plCache.set(p.id,s);}return s;}
function plPick(list,f){const w=list.map(x=>Math.max(.05,f(x)));let r=Math.random()*w.reduce((a,b)=>a+b,0);for(let i=0;i<list.length;i++){r-=w[i];if(r<=0)return list[i];}return list.at(-1);}
function plAdd(live,id,k,n=1){const s=(live.pst??={})[id]??={};s[k]=(s[k]??0)+n;}
function plTeam(live,side){const t=(live.plt??={a:{poss:0,pas:0,ok:0,rec:0,rem:0},b:{poss:0,pas:0,ok:0,rec:0,rem:0}});return t[side];}
// uma posse de bola: construção → entrada na zona de remate → quem remata
function plPossession(live,side,att,def,markedId){
  const T=plTeam(live,side),D=plTeam(live,side==='a'?'b':'a');
  T.poss++;
  if(!att.length)return null;
  const passer=plPick(att,p=>{const s=plSk(p);return s.passing+s.vision+2;});
  const others=att.filter(p=>p!==passer);
  let m1=0,receiver=passer;
  if(others.length){
    receiver=plPick(others,p=>{const s=plSk(p);return s.movement+s.speed+2;});
    const cut=def.length?plPick(def,p=>{const s=plSk(p);return s.positioning+s.tackling+2;}):null;
    const ps=plSk(passer),cs=cut?plSk(cut):null;
    m1=(ps.passing+ps.vision)/2-(cs?(cs.positioning+cs.tackling)/2:8);
    T.pas++;plAdd(live,passer.id,'pas');
    if(Math.random()>plClamp(.8+.022*m1,.55,.96)){plAdd(live,passer.id,'pasF');if(cut){plAdd(live,cut.id,'int');D.rec++;}return null;}
    T.ok++;
  }
  const marker=def.length?plPick(def,p=>{const s=plSk(p);return s.marking+s.tackling+2;}):null;
  const rs=plSk(receiver),ms=marker?plSk(marker):null;
  const m2=(rs.movement+rs.speed+rs.finishing)/3-(ms?(ms.marking+ms.tackling+ms.speed)/3:8);
  if(Math.random()>plClamp(.5+.03*m2,.25,.82)){plAdd(live,receiver.id,'perd');if(marker){plAdd(live,marker.id,'des');D.rec++;}return null;}
  plAdd(live,receiver.id,'drb');
  const shooter=Math.random()<.6?receiver:plPick(att,p=>(plSk(p).finishing+1)*(p.id===markedId?.55:1));
  return {shooter,assist:shooter!==receiver?receiver:(passer!==receiver?passer:null),margin:m1*.4+m2};
}
queueMinute=(prev=>function(live){
  prev(live);
  try{
    plCache=new Map();
    const own=live.home===state.team?'a':'b';
    for(const side of ['a','b']){
      const team=side==='a'?live.home:live.away,other=side==='a'?live.away:live.home;
      const isOwn=side===own;
      const att=activeFive(live,team).slice(1).map(id=>state.players[id]).filter(Boolean);
      if(isOwn){const ex=extraSkater(live);if(ex&&!att.includes(ex))att.push(ex);}
      const def=activeFive(live,other).slice(1).map(id=>state.players[id]).filter(Boolean);
      // a tua instrução «marcar» trava o melhor rematador adversário
      let markedId=null;
      if(!isOwn&&activeFive(live,state.team).some(id=>live.instructions?.[id]==='mark'))markedId=[...att].sort((x,y)=>skillValues(y).shooting-skillValues(x).shooting)[0]?.id??null;
      const shots=live.actionQueue.filter(a=>a.side===side&&a.type==='shot'&&a.scorer==null);
      const chains=[];
      const n=poisson(PL_POSS);
      for(let i=0;i<n;i++){const c=plPossession(live,side,att,def,markedId);if(c)chains.push(c);}
      // as oportunidades perigosas vão para quem ganhou os duelos (mais folga = mais probabilidade)
      for(const a of shots){
        let tries=0;while(!chains.length&&tries++<8){const c=plPossession(live,side,att,def,markedId);if(c)chains.push(c);}
        if(!chains.length)break;
        const c=plPick(chains,x=>1.5+x.margin*.15);chains.splice(chains.indexOf(c),1);
        a.scorer=c.shooter.id;a.assist=c.assist?.id??null;a.q=plClamp(1+c.margin*.02,.82,1.18);
        plAdd(live,c.shooter.id,'rem');plAdd(live,c.shooter.id,'remP');plTeam(live,side).rem++;
      }
      // o resto são remates sem perigo (bloqueados, ao lado ou defesas fáceis)
      for(const c of chains){plAdd(live,c.shooter.id,'rem');plTeam(live,side).rem++;}
    }
  }catch(e){console.error(e);}
})(queueMinute);
runMatchAction=(prev=>function(live,action){
  if(action?.type!=='shot'||action.scorer==null)return prev(live,action);
  const {side,buildUp}=action;
  const team=side==='a'?live.home:live.away,own=team===state.team;
  const attackers=activeFive(live,team).map(id=>state.players[id]);
  const keeper=state.players[(own?live.opponent:live.five)[0]];
  const skaters=attackers.slice(1),extra=extraSkater(live);
  if(own&&extra)skaters.push(extra);
  const scorer=skaters.find(p=>p.id===action.scorer);
  if(!scorer||(!own&&extra))return prev(live,action);// o marcador saiu entretanto, ou baliza deserta: como antes
  const assist=action.assist!=null?skaters.find(p=>p.id===action.assist)??null:null;
  const q=action.q??1;
  if(Math.random()<.6||chanceOverdue(live)){live.pendingChance=makeChance(side,scorer,keeper,assist,buildUp);markChance(live);}
  else if(Math.random()<.68*q)recordOpenGoal(live,side,scorer,assist,buildUp);
  else if((live.minute+live.events.length)%4===0)live.events.push({type:'miss',minute:live.minute,team,name:scorer.name,buildUp});
  else recordSave(live,side,scorer,keeper,buildUp);
})(runMatchAction);
// notas de 1 a 10
function plRatings(g){
  const pst=g.pst??{},out=[];
  const goals={},assists={},saves={},byName={};
  for(const id of new Set([...(g.appearances??[]),...Object.keys(pst).map(Number)])){const p=state.players[id];if(p)byName[p.team+'|'+p.name]=id;}
  for(const e of g.events??[]){
    if(e.type==='goal'){const s=e.scorerId??byName[e.team+'|'+e.name];if(s!=null)goals[s]=(goals[s]??0)+1;const a=e.assistId??(e.assist?byName[e.team+'|'+e.assist]:null);if(a!=null)assists[a]=(assists[a]??0)+1;}
    const kTeam=e.team===g.home?g.away:g.home;
    if((e.type==='chance'&&e.keeper)||(e.type==='direct'&&!e.scored&&e.keeper)){const k=byName[kTeam+'|'+e.keeper];if(k!=null)saves[k]=(saves[k]??0)+1;}
  }
  const res=team=>{const gf=team===g.home?g.a:g.b,ga=team===g.home?g.b:g.a;return {w:gf>ga?.3:gf<ga?-.3:0,ga};};
  const ids=new Set([...(g.appearances??[]),...Object.keys(pst).map(Number)]);
  for(const id of ids){
    const p=state.players[id];if(!p||![g.home,g.away].includes(p.team))continue;
    const s=pst[id]??{},R=res(p.team);
    let r;
    if(p.role==='GR'){
      const sv=saves[id]??0;if(!sv&&!(g.appearances??[]).includes(id))continue;
      r=5.8+Math.min(2.5,sv*.1)-R.ga*.3+(R.ga===0?.6:0)+(goals[id]??0)*.7+(assists[id]??0)*.4+R.w;
    }else{
      const acts=(s.pas??0)+(s.drb??0)+(s.perd??0)+(s.int??0)+(s.des??0)+(goals[id]??0);
      if(acts<2&&!(goals[id]||assists[id]))continue;
      const pas=s.pas??0,pasRate=pas?(pas-(s.pasF??0))/pas:.8;
      const won=(s.int??0)+(s.des??0)+(s.drb??0),lost=(s.perd??0)+(s.pasF??0);
      r=5.8+(goals[id]??0)*.7+(assists[id]??0)*.4+3*(pasRate-.8)*Math.min(1,pas/6)+.06*(won-lost)+.06*(s.remP??0)+R.w;
    }
    out.push({id,team:p.team,name:p.name,role:p.role,r:Math.round(plClamp(r,3,10)*10)/10,g:goals[id]??0,a:assists[id]??0,sv:saves[id]??0,s});
  }
  return out.sort((x,y)=>y.r-x.r);
}
finishLive=(prev=>function(){
  const live=state?.match;
  let keep=null;
  try{if(live){keep={pst:live.pst??{},plt:live.plt??null,ratings:plRatings(live),friendly:Boolean(live.friendly),home:live.home,away:live.away};}}catch(e){console.error(e);}
  const r=prev();
  try{
    const s=state.matchSummary;
    if(keep&&s&&s.home===keep.home&&s.away===keep.away){
      s.pst=keep.pst;s.plt=keep.plt;s.ratings=keep.ratings.map(({id,team,name,role,r,g,a,sv})=>({id,team,name,role,r,g,a,sv}));
      if(!keep.friendly)for(const x of keep.ratings){const p=state.players[x.id];if(!p)continue;if(p.mr?.y!==state.year)p.mr={y:state.year,n:0,s:0};p.mr.n++;p.mr.s=Math.round((p.mr.s+x.r)*10)/10;}
    }
  }catch(e){console.error(e);}
  return r;
})(finishLive);
// estatísticas novas no quadro do jogo e no resumo
matchCentre=(prev=>function(live){
  let html=prev(live);
  try{
    const t=live.plt;if(!t)return html;
    const ha=live.home,aa=live.away;
    const pos=Math.round(100*t.a.poss/Math.max(1,t.a.poss+t.b.poss));
    const rows=[['Posse de bola',pos+'%',(100-pos)+'%',pos,100-pos],['Passes certos',t.a.ok+'/'+t.a.pas,t.b.ok+'/'+t.b.pas,t.a.ok,t.b.ok],
      ['Bolas recuperadas',t.a.rec,t.b.rec,t.a.rec,t.b.rec],['Remates',t.a.rem,t.b.rem,t.a.rem,t.b.rem]];
    html=html.replace('<span>Remates</span>','<span>Oportunidades de golo</span>');
    const [th,ta]=teamColours(ha,aa);
    const bar=(h,a)=>{const total=Math.max(1,h+a);return '<div class="stat-bar"><i style="width:'+(100*h/total)+'%;background:'+th+'"></i><i style="width:'+(100*a/total)+'%;background:'+ta+'"></i></div>';};
    const add=rows.map(([l,h,a,hv,av])=>'<div class="stat-row"><b>'+h+'</b><span>'+l+'</span><b>'+a+'</b>'+bar(hv,av)+'</div>').join('');
    html=html.replace(/(<div class="live-stats-head">[\s\S]*?<\/div>)/,'$1'+add);
  }catch(e){console.error(e);}
  return html;
})(matchCentre);
summaryOverview=(prev=>function(game){
  let html=prev(game);
  try{
    const list=game.ratings;if(!list?.length)return html;
    const best=list[0];
    const col=team=>{const rows=list.filter(x=>x.team===team).sort((a,b)=>(a.role==='GR'?-1:0)-(b.role==='GR'?-1:0)||b.r-a.r);
      return '<div class="pl-col"><h3>'+crestBadge(team,20)+' '+esc(club(team))+'</h3><table class="fx-table pl-table"><tbody>'+rows.map(x=>{const p=state.players[x.id];
        const bits=[x.g?x.g+' golo'+(x.g>1?'s':''):'',x.a?x.a+' assist.':'',x.sv?x.sv+' defesa'+(x.sv>1?'s':''):''].filter(Boolean).join(' · ');
        return '<tr><td>'+(p?playerLink(p):esc(x.name))+(bits?'<small>'+bits+'</small>':'')+'</td><td class="pl-r '+(x.r>=7.5?'g':x.r>=6?'y':'r')+'">'+String(x.r.toFixed(1)).replace('.',',')+'</td></tr>';}).join('')+'</tbody></table></div>';};
    const bp=state.players[best.id];
    const sec='<section class="fx-month pl-notes"><header><span>Notas dos jogadores</span><small>Melhor em campo: '+(bp?playerLink(bp):esc(best.name))+' · '+String(best.r.toFixed(1)).replace('.',',')+'</small></header><div class="pl-grid">'+col(game.home)+col(game.away)+'</div></section>';
    html=html.replace('<div class="summary-overview">','<div class="summary-overview">'+sec);
  }catch(e){console.error(e);}
  return html;
})(summaryOverview);
"""
CSS = r"""
/* V4.53 · notas dos jogadores */
.pl-notes{grid-column:1/-1}
.pl-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:8px 12px 12px}
.pl-col h3{display:flex;align-items:center;gap:8px;font-size:.9rem;margin:4px 0 6px}
.pl-table td{padding:5px 8px;text-align:left}
.pl-table td small{display:block;color:var(--muted);font-size:.74rem}
.pl-r{text-align:right;font-weight:800;width:3.5em}
.pl-r.g{color:#7be0a0}.pl-r.y{color:#ffd56e}.pl-r.r{color:#ff8f8f}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
