"""V4.57 · Motor de jogo: as jogadas decidem o jogo (pontos 1, 2 e 3)
1) Os golos nascem só das posses de bola: construção (passe × corte), entrada (finta/condução × marcação), remate
   (perigoso ou sem perigo) e, nos jogos simulados, remate × guarda-redes. A força geral da equipa (tática, entrosamento,
   moral, vantagem de casa, plano de fecho, instruções) entra só como um ajuste suave (raiz da antiga taxa).
2) A tática muda as jogadas: organização ofensiva (quadrado equilibrado, losango entra melhor, perímetro guarda a bola
   mas remata de longe, 4-0 entra mais e arrisca passes), transição ofensiva (sair seguro/rápido/alas = mais ou menos
   contra-ataques), transição defensiva (recuar evita contra-ataques, pressão imediata recupera bolas lá à frente mas
   deixa contra-ataques, atrasar fica no meio), organização defensiva (zona fecha a entrada, losango corta mais passes,
   individual ganha mais duelos mas quem passa fica isolado, mistas no meio).
3) Relato das jogadas no jogo ao vivo: as oportunidades dizem quem recuperou, passou, fintou e rematou."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# desliga a distribuição antiga (v453) no jogo ao vivo: agora as jogadas geram as oportunidades
once("  try{\n    plCache=new Map();\n    const own=live.home===state.team?'a':'b';",
     "  try{\n    if(PL_V2)return;\n    plCache=new Map();\n    const own=live.home===state.team?'a':'b';", "v453-off")

JS = r"""
// ===== V4.57 · As jogadas decidem o jogo =====
const PL_V2=true;
let PL_DNG=.1,PL_GOAL=.66;const PLK={m1:.009,m2:.012,d:.006,rateExp:.4};// calibração: remate perigoso por remate; golo por remate perigoso (jogos simulados)
const PL_TAC={
  oa:{square:{},diamond:{pas:-.01,ent:.04},perimeter:{pas:.06,ent:-.02,dng:-.005,poss:.2},rotation:{pas:-.03,ent:.04}},
  at:{secure:{ctr:.2,cq:0,pas:.04,safe:.65},quick:{ctr:.4,cq:.06,safe:1},wide:{ctr:.3,cq:.03,ent:.02,safe:.9}},
  dt:{recover:{ctrMul:.65},counterpress:{ctrMul:1.15,regain:.17,cut:.03},delay:{ctrMul:.7,regain:.05,cut:.015}},
  od:{zone:{int:0,ent:-.03,dng:-.02},zoneDiamond:{int:.04,ent:-.02,dng:-.015},individual:{int:-.01,ent:-.06,dng:.01},mixed:{int:.02,ent:-.035,dng:-.01},mixedTwo:{int:.015,ent:-.04,dng:-.005}}
};
function plTac(plan){
  const p=plan??standardPlan,t={pas:0,ent:0,dng:0,poss:0,ctr:.4,cq:0,safe:1,ctrMul:.65,regain:0,cut:0};
  for(const part of [PL_TAC.oa[p.organizedAttack]??{},PL_TAC.at[p.attackingTransition]??PL_TAC.at.quick,PL_TAC.dt[p.defensiveTransition]??PL_TAC.dt.recover])
    for(const [k,v] of Object.entries(part)){if(['ctr','cq','safe','ctrMul','regain'].includes(k))t[k]=v;else t[k]+=v;}
  t.od={int:0,ent:0,dng:0,...(PL_TAC.od[p.organizedDefense]??PL_TAC.od.zone)};
  return t;
}
// uma posse: devolve o desfecho e, se perder a bola, quem a ganhou
function plPoss2(ctx,side,S,O,counter=false){
  const att=S.sk,def=O.sk,TA=S.tac,TD=O.tac;
  const T=plTeam(ctx,side),D=plTeam(ctx,side==='a'?'b':'a');
  T.poss++;
  if(!att.length)return {lost:true,by:null};
  let passer=null,receiver,m1=0,cut=null;
  if(!counter){
    passer=plPick(att,p=>{const s=plSk(p);return s.passing+s.vision+2;});
    const others=att.filter(p=>p!==passer);
    receiver=others.length?plPick(others,p=>{const s=plSk(p);return s.movement+s.speed+2;}):passer;
    if(receiver!==passer){
      cut=def.length?plPick(def,p=>{const s=plSk(p);return s.positioning+s.tackling+2;}):null;
      const ps=plSk(passer),cs=cut?plSk(cut):null;
      m1=(ps.passing+ps.vision)/2-(cs?(cs.positioning+cs.tackling)/2:8);
      T.pas++;plAdd(ctx,passer.id,'pas');
      if(Math.random()>plClamp(.8+PLK.m1*m1+TA.pas-TD.od.int-TD.cut,.5,.96)){plAdd(ctx,passer.id,'pasF');if(cut){plAdd(ctx,cut.id,'int');D.rec++;}return {lost:true,by:cut,from:passer,stage:1};}
      T.ok++;
    }
  }else receiver=plPick(att,p=>{const s=plSk(p);return s.speed+s.movement+2;});
  const defs=counter&&S.recovFrom?def.filter(p=>p.name!==S.recovFrom):def;// quem perdeu a bola ficou para trás
  const marker=defs.length?plPick(defs,p=>{const s=plSk(p);return s.marking+s.tackling+2;}):null;
  const rs=plSk(receiver),ms=marker?plSk(marker):null;
  const m2=(rs.movement+rs.speed+rs.finishing)/3-(ms?(ms.marking+ms.tackling+ms.speed)/3:8);
  if(Math.random()>plClamp(.5+PLK.m2*m2+TA.ent+TD.od.ent+(counter?.12+TA.cq:0),.2,.88)){plAdd(ctx,receiver.id,'perd');if(marker){plAdd(ctx,marker.id,'des');D.rec++;}return {lost:true,by:marker,from:receiver,stage:2};}
  plAdd(ctx,receiver.id,'drb');
  const shooter=Math.random()<.6?receiver:plPick(att,p=>(plSk(p).finishing+1)*(p.id===S.markedId?.55:1));
  T.rem++;plAdd(ctx,shooter.id,'rem');
  const pD=plClamp(PL_DNG+PLK.d*m2+TA.dng+TD.od.dng+(counter?.08+TA.cq:0),.04,.65)*S.rate;
  const chain={shooter,assist:shooter!==receiver?receiver:(passer&&passer!==receiver?passer:null),margin:m1*.4+m2,counter,
    via:{c:counter?1:0,p:passer&&passer!==receiver?passer.name:null,rc:receiver.name,m:marker?.name??null,s:shooter.name,r:S.recov??null,ro:S.recovFrom??null}};
  if(Math.random()<pD){plAdd(ctx,shooter.id,'remP');return {danger:chain};}
  return {harmless:chain};
}
// um minuto (ou um jogo inteiro) de posses para as duas equipas, com contra-ataques e recuperações altas
function plRun(ctx,sides,minutes){
  const out={a:[],b:[]};
  for(let m=0;m<minutes;m++){
    const n={a:poisson(PL_POSS*(1+sides.a.tac.poss)),b:poisson(PL_POSS*(1+sides.b.tac.poss))};
    const order=[];for(let i=0;i<Math.max(n.a,n.b);i++){if(i<n.a)order.push('a');if(i<n.b)order.push('b');}
    for(const s0 of order){
      let side=s0,counter=false,guard=0;sides[side].recov=null;sides[side].recovFrom=null;
      while(guard++<4){
        const o=side==='a'?'b':'a',S=sides[side],O=sides[o];
        const r=plPoss2(ctx,side,S,O,counter);
        S.recov=null;S.recovFrom=null;
        if(r.danger){out[side].push(r.danger);break;}
        if(r.harmless||!r.lost)break;
        // perdeu a bola: pressão imediata recupera lá à frente, ou o adversário sai em contra-ataque
        if(Math.random()<S.tac.regain){counter=true;S.recov=null;continue;}
        if(r.by&&Math.random()<O.tac.ctr*S.tac.ctrMul*S.tac.safe){side=o;counter=true;sides[o].recov=r.by.name;sides[o].recovFrom=r.from?.name??null;continue;}
        break;
      }
    }
  }
  return out;
}
const plRate=(r)=>plClamp(Math.pow(Math.max(.2,r)/3.5,PLK.rateExp),.5,1.6);
function plSide(str,plan,rate,markedId=null){return {sk:(str?.skaters??[]).filter(Boolean),keeper:str?.keeper??null,tac:plTac(plan),rate:plRate(rate),markedId};}
// remate perigoso nos jogos simulados: rematador × guarda-redes
function plGoalProb(shooter,keeper){
  const s=plSk(shooter),k=keeper?plSk(keeper):null;
  const sh=(s.finishing+s.shooting)/2,kp=k?((k.reflexes??10)+(k.positioning??10)+(k.oneOnOne??10))/3:10;
  return plClamp(PL_GOAL+.02*(sh-kp),.3,.9);
}
// captura das forças das equipas calculadas pelo jogo (para o ajuste suave e os planos)
let plCap=null;
const plOldAttackRate=attackRate;
attackRate=(prev=>function(a,d,b){
  if(plAi&&!plAi.busy&&a?.skaters&&d?.skaters){
    try{
      plAi.xg??=new Map();
      if(!plAi.xg.has(a)){
        plAi.busy=true;
        const ta=a.skaters[0]?.team??a.keeper?.team,td=d.skaters[0]?.team??d.keeper?.team;
        const planOf=t=>t===state.team?state.tactic:(plAi.plans?.[t]??opponentProfile(t).plan);
        const homeBonus=b??0;
        const sides={a:plSide(a,planOf(ta),prev(a,d,homeBonus)),b:plSide(d,planOf(td),prev(d,a,0))};
        plCache=new Map();
        const res=plRun(plAi,sides,matchLength);
        const xa=res.a.reduce((s,c)=>s+plGoalProb(c.shooter,d.keeper),0),xb=res.b.reduce((s,c)=>s+plGoalProb(c.shooter,a.keeper),0);
        plAi.xg.set(a,plClamp(xa,.3,10));plAi.xg.set(d,plClamp(xb,.3,10));
        plAi.chains[ta]=res.a;plAi.chains[td]=res.b;
        plAi.busy=false;
      }
      return plAi.xg.get(a);
    }catch(e){console.error(e);plAi.busy=false;}
  }
  const r=prev(a,d,b);
  if(plCap)plCap.push({a,d,b,r});
  return r;
})(attackRate);
queueMinute=(prev=>function(live){
  plCap=[];
  try{prev(live);}finally{var cap=plCap;plCap=null;}
  try{
    // as oportunidades antigas (conta da equipa) dão lugar às das jogadas
    live.actionQueue=live.actionQueue.filter(x=>x.type!=='shot'||x.scorer!=null);
    plCache=new Map();
    const own=live.home===state.team?'a':'b';
    const rival=own==='a'?live.away:live.home;
    const byTeam=t=>cap.find(x=>(x.a.skaters[0]?.team??x.a.keeper?.team)===t);
    const cOwn=byTeam(state.team),cRiv=byTeam(rival);
    if(!cOwn&&!cRiv)return;
    let markedId=null;
    if(activeFive(live,state.team).some(id=>live.instructions?.[id]==='mark')&&cRiv)markedId=[...cRiv.a.skaters].sort((x,y)=>skillValues(y).shooting-skillValues(x).shooting)[0]?.id??null;
    const sOwn=plSide(cOwn?.a??cRiv?.d,live.tactic??state.tactic,cOwn?.r??3.5);
    const sRiv=plSide(cRiv?.a??cOwn?.d,opponentPlan(live,rival),cRiv?.r??3.5,markedId);
    if(!cOwn)sOwn.sk=[];if(!cRiv)sRiv.sk=[];
    const sides=own==='a'?{a:sOwn,b:sRiv}:{a:sRiv,b:sOwn};
    const res=plRun(live,sides,1);
    for(const side of ['a','b'])for(const c of res[side]){
      live.actionQueue.push({side,type:'shot',buildUp:c.counter?'transition':'organized',scorer:c.shooter.id,assist:c.assist?.id??null,q:plClamp(1+c.margin*.02,.82,1.18),via:c.via});
    }
  }catch(e){console.error(e);}
})(queueMinute);
// relato: a oportunidade conta como nasceu
runMatchAction=(prev=>function(live,action){
  const before=live.events.length;
  const r=prev(live,action);
  try{
    if(action?.via){
      if(live.pendingChance&&!live.pendingChance.via)live.pendingChance.via=action.via;
      for(const e of live.events.slice(before))if(['goal','chance','miss'].includes(e.type)&&!e.via)e.via=action.via;
    }
  }catch{}
  return r;
})(runMatchAction);
resolveChance=(prev=>function(zone,quiet){
  const live=state?.match,via=live?.pendingChance?.via,before=live?.events?.length??0;
  const r=prev(zone,quiet);
  try{if(via&&live)for(const e of live.events.slice(before))if(['goal','chance','miss'].includes(e.type)&&!e.via)e.via=via;}catch{}
  return r;
})(resolveChance);
function plViaText(v){
  if(!v)return '';
  const N=n=>'<strong>'+reportName(n)+'</strong>';
  let t='';
  if(v.c&&v.r)t='Contra-ataque! '+N(v.r)+' recupera a bola'+(v.ro?' a '+reportName(v.ro):'')+' e lança '+N(v.rc)+(v.m?', que deixa '+reportName(v.m)+' para trás':'')+'.';
  else if(v.c)t='Recuperação lá à frente! '+N(v.rc)+(v.m?' ganha o duelo a '+reportName(v.m):' avança')+'.';
  else t=(v.p?N(v.p)+' passa para '+N(v.rc):N(v.rc)+' conduz a bola')+(v.m?', que finta '+reportName(v.m):'')+'.';
  if(v.s&&v.s!==v.rc)t+=' A bola chega a '+N(v.s)+'.';
  return t+' ';
}
playByPlay=(prev=>function(e,index){
  const t=prev(e,index);
  try{if(e?.via&&['goal','chance','miss'].includes(e.type)&&!e.direct)return plViaText(e.via)+t;}catch{}
  return t;
})(playByPlay);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
