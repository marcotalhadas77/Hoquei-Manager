"""V4.41 · Treino refeito com base no CM4 (lido com o REA: TRAINING_MANAGER::update_player / get_staff_improvement /
get_general_training_improvement):
- planos de treino por grupo (Guarda-redes, Defesas e médios, Avançados, Recuperação + planos criados pelo utilizador);
  cada jogador fica num plano; cada plano tem 7 áreas com intensidade Nenhuma/Leve/Média/Intensa;
- evolução dia a dia: em cada área o esforço do plano × qualidade da equipa técnica × instalações acumula progresso;
  quando enche, sobe 1 ponto num atributo dessa área; áreas não treinadas e a idade fazem perder; a Disciplina, a moral
  e a satisfação com o treino aceleram ou travam (limites como no CM4);
- carga: treino pesado gasta energia, aumenta o risco de lesão e deixa os jogadores infelizes; treino leve faz perder
  preparação física; satisfação com o treino (1–20) entra na Felicidade e dá queixas;
- preparação do jogo (o antigo foco semanal) mantém o bónus para o jogo seguinte, mas deixa de ser preciso validar às
  segundas-feiras (a tarefa saiu e já não bloqueia o «Avançar dia»);
- equipa técnica (adjunto, preparador físico, treinador de guarda-redes) com qualidade 1–20 pela reputação do clube;
  instalações de treino (1–5) com pedido de obras à direção;
- relatório mensal do adjunto; comentários de condição física como no CM4."""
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
// ===== V4.41 · Treino com base no CM4 =====
const TP_INT=[0,.5,1,1.4],TP_INT_L=['Nenhuma','Leve','Média','Intensa'];
const TP_AREAS=[
  {k:'fis',n:'Físico',cat:'fis',F:['Velocidade','Aceleração','Agilidade','Resistência','Força'],G:['Velocidade','Agilidade','Resistência','Força']},
  {k:'tec',n:'Patinagem e técnica',cat:'tec',F:['Patinagem','Condução','Drible','Passe'],G:['Patinagem','Reposição']},
  {k:'rem',n:'Remate e finalização',cat:'tec',F:['Remate'],G:[]},
  {k:'bp',n:'Livres diretos e bolas paradas',cat:'tec',F:['Livres diretos'],G:['Defesa de livres/penáltis']},
  {k:'tat',n:'Tática e posicionamento',cat:'tat',F:['Posicionamento','Antecipação','Marcação','Desarme','Visão de jogo'],G:['Comunicação']},
  {k:'men',n:'Mental e trabalho de equipa',cat:'men',F:['Decisão','Concentração','Trabalho de equipa','Liderança'],G:['Decisão','Concentração','Liderança']},
  {k:'gr',n:'Guarda-redes',cat:'gr',F:[],G:['Reflexos','Colocação','Jogo de joelheiras','1 contra 1']}
];
const TP_CATS={fis:'Físico',tec:'Técnica',tat:'Tática',men:'Mental',gr:'Guarda-redes'};
const TP_DEFAULT=[
  {id:'gr',name:'Guarda-redes',fixed:true,a:{fis:2,tec:1,rem:0,bp:1,tat:1,men:1,gr:3}},
  {id:'dm',name:'Defesas e médios',fixed:true,a:{fis:2,tec:2,rem:1,bp:1,tat:3,men:2,gr:0}},
  {id:'av',name:'Avançados',fixed:true,a:{fis:2,tec:2,rem:3,bp:2,tat:1,men:1,gr:0}},
  {id:'rec',name:'Recuperação',fixed:true,a:{fis:1,tec:1,rem:0,bp:0,tat:0,men:1,gr:0}}
];
const TP_AI={F:{fis:2,tec:2,rem:2,bp:1,tat:2,men:1,gr:0},G:{fis:2,tec:1,rem:0,bp:1,tat:1,men:1,gr:3}};
function tpPlans(){
  if(!Array.isArray(state.tPlans)||!state.tPlans.length)state.tPlans=TP_DEFAULT.map(p=>({...p,a:{...p.a}}));
  return state.tPlans;
}
function tpDefaultFor(p){return p.role==='GR'?'gr':p.role==='Avancado'?'av':'dm';}
function tpPlanOf(p){
  const plans=tpPlans();
  if(!plans.some(x=>x.id===p.tPlan))p.tPlan=tpDefaultFor(p);
  return plans.find(x=>x.id===p.tPlan);
}
const tpGK=p=>p.role==='GR';
function tpAttrsOf(area,p){return tpGK(p)?area.G:area.F;}
// intensidades efetivas (0..1,4) de um jogador: o teu plano (equipa A) ou o plano normal dos outros clubes
function tpIntensities(p){
  const mine=p.team===state.team&&!unempSafe();
  const a=mine?tpPlanOf(p).a:TP_AI[tpGK(p)?'G':'F'];
  return Object.fromEntries(TP_AREAS.map(x=>[x.k,TP_INT[a[x.k]??0]]));
}
function unempSafe(){try{return typeof unemp==='function'&&unemp();}catch{return false;}}
function tpLoad(a){return TP_AREAS.reduce((s,x)=>s+TP_INT[a[x.k]??0],0);}
function tpLoadLabel(L){return L<2.5?['Leve','g']:L<=5.5?['Normal','g']:L<=6.6?['Pesada','y']:['Excessiva','r'];}

// ---- equipa técnica e instalações ----
const ST_ROLES2={adj:'Adjunto',pf:'Preparador físico',tgr:'Treinador de guarda-redes'};
const ST_PROFILE={adj:{fis:-4,tec:1,tat:2,men:1,gr:-7},pf:{fis:3,tec:-6,tat:-6,men:-1,gr:-7},tgr:{fis:-4,tec:-5,tat:-5,men:-2,gr:3}};
const realStaff=window.__REAL_STAFF__??{};
function stClamp(v){return Math.max(1,Math.min(20,Math.round(v)));}
function stNew(team,role){
  const c=clubs[team],stars=clubStarValue(team),base=6+stars*2+(Math.random()*4-2);
  const r=(realStaff[c?.name]??{})[role];
  let first,last;
  if(r){first=r.first;last=r.last;}else{const n=academyName(team,new Set(state.players.map(p=>p.name))).split(' ');first=n[0];last=n.slice(1).join(' ');}
  const age=r?.birthYear?state.year-r.birthYear:30+Math.floor(Math.random()*28);
  const q=Object.fromEntries(Object.entries(ST_PROFILE[role]).map(([k,v])=>[k,stClamp(base+v+(Math.random()*4-2))]));
  return {first,last,nat:r?.nationality??countries[c?.country]??'Portugal',birth:state.year-age,q,real:Boolean(r),since:state.year};
}
function staffOf(team){
  const t=owningClub(team);if(!clubs[t])return null;
  const all=state.staff??={};
  const s=all[t]??={};
  for(const role of Object.keys(ST_ROLES2)){
    const r=(realStaff[clubs[t].name]??{})[role];
    // base nova com nomes reais: troca o fictício pelo real (mantém a qualidade)
    if(s[role]&&r&&!s[role].real){const q=s[role].q;s[role]=stNew(t,role);s[role].q=q;}
    s[role]??=stNew(t,role);
  }
  return s;
}
function stAreaQ(team,cat){
  const s=staffOf(team);if(!s)return 8;
  const v=Object.values(s).map(x=>x.q[cat]??1).sort((a,b)=>b-a);
  return Math.min(20,v[0]+Math.max(0,(v[1]??0)-8)*.15);
}
function facilOf(team){
  const t=owningClub(team);const f=state.facil??={};
  f[t]??=Math.max(1,Math.min(5,Math.round(1+clubStarValue(t)*.8)));
  return f[t];
}
function facilCost(team){const t=owningClub(team),b=realDb.info[t]?.[5]??150000;return Math.max(5000,Math.round(b*.07*facilOf(t)/1000)*1000);}

// ---- o dia de treino (como TRAINING_MANAGER::update_player, corre por cada dia que passou) ----
const TP_K=.0105;
function tpGrowth(age){return age<=18?1:age<=20?.85:age<=23?.6:age<=26?.35:age<=29?.15:age<=31?0:age<=33?-.15:-.35;}
function tpDay(day){
  const d=new Date(day),mo=d.getUTCMonth();
  if(mo===6)return; // julho: férias
  const preseason=state.round===0;
  const own=state.team;
  const qCache=new Map(),fCache=new Map();
  const Q=(team,cat)=>{const k=owningClub(team)+':'+cat;if(!qCache.has(k))qCache.set(k,stAreaQ(team,cat));return qCache.get(k);};
  const FAC=team=>{const t=owningClub(team);if(!fCache.has(t))fCache.set(t,facilOf(t));return fCache.get(t);};
  for(const p of state.players){
    if(p.retired||p.team<0||!clubs[p.team])continue;
    const mine=p.team===own&&!unempSafe();
    const injured=injuredOn(p,day);
    const I=tpIntensities(p);
    const L=Object.values(I).reduce((s,x)=>s+x,0);
    const age=p.age??25,g=tpGrowth(age);
    const disc=attrOf(p,'Disciplina',10);
    const sat=p.tSat??12;
    const room=(p.potential??100)-p.rating;
    const roomF=room<=0?0:Math.min(1,room/8);
    const gainMul=(.75+disc/40)*(.8+(p.morale??65)/325)*(.8+sat/60)*roomF;
    const lossMul=1.25-disc/40;
    const spread=Math.min(1,5.2/Math.max(.1,L));
    const fac=(FAC(p.team)-3)*.05;
    const prog=p.tProg??={};
    for(const area of TP_AREAS){
      const keys=tpAttrsOf(area,p);if(!keys.length)continue;
      const w=Math.max(.35,Math.min(1.45,keys.length/3.5));
      const e=injured?0:I[area.k]*spread;
      const qf=.7+Q(p.team,area.cat)/33+fac;
      let dp=0;
      if(e>0){
        const gg=area.k==='fis'?g:Math.max(g,age<=33?.1:.05);
        if(gg>0)dp+=TP_K*e*w*qf*gg*gainMul;
      }else if(age>=23)dp-=TP_K*.12*w*lossMul;
      if(area.k==='fis'){
        if(injured)dp-=TP_K*.8*w*lossMul;
        else if(age>=30)dp-=TP_K*(age>=34?.9:age>=32?.55:.3)*w*lossMul*Math.max(.3,1.15-.3*I.fis*(qf));
      }
      if(!dp)continue;
      prog[area.k]=(prog[area.k]??0)+dp;
      if(prog[area.k]>=1){prog[area.k]-=1;tpApply(p,area,1);}
      else if(prog[area.k]<=-1){prog[area.k]+=1;tpApply(p,area,-1);}
    }
    if(!mine)continue;
    // carga, energia, preparação física e risco de lesão (só os teus: a IA usa planos normais)
    if(!injured){
      if(L>5.5){p.fitness=Math.max(40,p.fitness-(L-5.5)*1.2);
        if(Math.random()<(L-5.5)*.0006*injuryProneness(p)){const r=registerInjury(p,day);if(r)pushNews({kind:'injury',mine:true,team:p.team,pid:p.id,text:p.name+' lesionou-se no treino ('+r.days+' dias). O treino está muito pesado.'});}}
      else if(L<2.5)p.fitness=Math.min(100,p.fitness+.8);
      const pf=Q(p.team,'fis');
      p.prep=Math.max(15,Math.min(100,(p.prep??60)+((I.fis-1)*.08+(pf-10)*.004+(state.training==='physical'?.04:0))*(preseason?2:1)));
    }
    tpSatDay(p,L,I);
  }
}
function tpApply(p,area,v){
  const keys=tpAttrsOf(area,p);
  const a=realAttrs(p);
  (p.tMon??=[]);
  if(a){
    if(p.baseRating==null)p.baseRating=p.rating;
    const d=ensureDelta(p);
    const list=keys.filter(k=>a[k]!==undefined&&(v>0?a[k]<20&&(a[k]<18||Math.random()<.3):a[k]>1));
    if(!list.length)return;
    const k=list[Math.floor(Math.random()*list.length)];
    d[k]=(d[k]??0)+v;
    const vals=Object.values(d),mean=vals.reduce((s,x)=>s+x,0)/vals.length;
    p.rating=Math.max(5,Math.min(100,p.baseRating+Math.round(mean*5)));
    if(p.role!=='GR'&&k==='Livres diretos'){
      const base=realDb.players[p.db][9][realDb.fp.indexOf('Livres diretos')];
      p.directFreeHit=Math.max(15,Math.min(100,(base+d['Livres diretos'])*5));
    }
    p.tMon.push([k,v]);
  }else{
    p.rFrac=(p.rFrac??0)+v*.25;
    if(Math.abs(p.rFrac)>=1){const s=Math.sign(p.rFrac);p.rFrac-=s;p.rating=Math.max(5,Math.min(s>0?(p.potential??100):100,p.rating+s));p.tMon.push(['Evolução geral',s]);}
  }
}
// satisfação com o treino (1–20): anda devagar para um alvo, como no CM4
function tpSatWhy(p,L,I){
  const why=[];let t=12;
  if(L>6.6){t-=6;why.push('acha o treino demasiado pesado');}else if(L>5.8){t-=3;why.push('acha o treino pesado');}
  if((p.age??25)<=23&&L<2.5&&!injuredOn(p,state.today)){t-=4;why.push('quer treinar mais para evoluir');}
  if(tpGK(p)&&I.gr<=.5){t-=5;why.push('quase não tem treino específico de guarda-redes');}
  if(!tpGK(p)&&I.gr>0&&I.tat+I.rem+I.tec<1.5){t-=5;why.push('está num plano que não serve a sua posição');}
  if(p.role==='Avancado'&&I.rem===0){t-=2;why.push('não treina remate');}
  const avgQ=(stAreaQ(p.team,'tec')+stAreaQ(p.team,'tat')+stAreaQ(p.team,'fis'))/3;
  if(avgQ>=14){t+=3;why.push('gosta da equipa técnica');}else if(avgQ<=7){t-=2;why.push('não confia na equipa técnica');}
  const f=facilOf(p.team);if(f>=4)t+=2;else if(f<=1){t-=2;why.push('queixa-se das instalações de treino');}
  return {t:Math.max(1,Math.min(20,t)),why};
}
function tpSatDay(p,L,I){
  const {t,why}=tpSatWhy(p,L,I);
  p.tSat??=12;
  if(Math.random()<.12&&p.tSat!==t)p.tSat+=p.tSat<t?1:-1;
  if(p.tSat<=6&&why.length&&(!p.tSatNews||state.today-p.tSatNews>45*DAY)&&Math.random()<.2){
    p.tSatNews=state.today;
    pushNews({kind:'club',mine:true,team:p.team,pid:p.id,text:p.name+' está infeliz com o treino: '+why[0]+'. Vê o plano dele em Treino › Planos de treino.'});
  }
}
updateCondition=(prev=>function(){
  prev();
  if(!state?.players||!state.today)return;
  if(state.tDay==null||state.tDay>state.today){state.tDay=state.today;return;}
  const steps=Math.min(400,Math.floor((state.today-state.tDay)/calendarDay));
  for(let s=1;s<=steps;s++)tpDay(state.tDay+s*calendarDay);
  if(steps>0)state.tDay+=steps*calendarDay;
})(updateCondition);

// ---- avaliação mensal (nota 1–10, relatório do adjunto) ----
monthlyDevelopment=function(pm){
  if(pm%12===6)return;
  const mo=pm%12,report=[],sad=[],tired=[];
  for(const p of state.players){
    if(p.retired||p.team<0)continue;
    const ch=p.tMon??[];p.tMon=[];
    const own=p.team===state.team;
    const injured=p.injury&&injuredOn(p,state.today);
    const net=ch.reduce((s,c)=>s+c[1],0),ups=ch.filter(c=>c[1]>0).length;
    const grade=injured&&!ups?null:Math.round(Math.max(1,Math.min(10,5+ups*1.3-(ch.length-ups)*1.1+((p.tSat??12)-12)/4+(Math.random()-.5)))*10)/10;
    p.trainGrade=grade;
    // junta mudanças iguais: [atributo, total]
    const sum={};for(const [k,v] of ch)sum[k]=(sum[k]??0)+v;
    const changes=Object.entries(sum).filter(([,v])=>v);
    if(own){
      p.trainHist=(p.trainHist??[]).concat([{m:pm,g:grade,c:changes}]).slice(-6);
      if(changes.length)report.push([p,net]);
      if((p.tSat??12)<=7)sad.push(p);
      if(!injured&&(p.fitness<60||prepOf(p)<45))tired.push(p);
    }
  }
  if(unempSafe()||!report.length&&!sad.length)return;
  const s=staffOf(state.team),adj=s?.adj;
  const best=report.filter(r=>r[1]>0).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([p,n])=>p.name+' (+'+n+')');
  const worst=report.filter(r=>r[1]<0).sort((a,b)=>a[1]-b[1]).slice(0,2).map(([p,n])=>p.name+' ('+n+')');
  const up=report.filter(r=>r[1]>0).length,down=report.filter(r=>r[1]<0).length;
  pushNews({kind:'club',mine:true,team:state.team,text:'Relatório do treino de '+monthNames[mo]+(adj?' (adjunto '+adj.first+' '+adj.last+')':'')+': '+(up===1?'1 jogador evoluiu':up+' jogadores evoluíram')+' e '+(down===1?'1 perdeu':down+' perderam')+' qualidade.'+
    (best.length?' Em destaque: '+best.join(', ')+'.':'')+(worst.length?' A perder: '+worst.join(', ')+'.':'')+
    (sad.length?' Infelizes com o treino: '+sad.slice(0,3).map(p=>p.name).join(', ')+'.':'')+(tired.length?' A precisar de descanso: '+tired.slice(0,3).map(p=>p.name).join(', ')+'.':'')+' Vê os detalhes em Treino › Evolução.'});
};

// o relatório antigo do adjunto (só nomes) dá lugar ao relatório do treino
pushNews=(prev=>function(item){if(/^Relatório do treinador adjunto:/.test(String(item?.text??'')))return {id:-1,...item};return prev(item);})(pushNews);
// ---- sem validação às segundas: o plano e a preparação do jogo ficam ativos até os mudares ----
trainingLocked=function(){return true;};
trainingValidated=function(){return true;};
trainingDeadlineText=function(){return 'Os planos e a preparação do jogo ficam ativos até os mudares.';};
trainingPanel=function(){
  const plan=trainingPlans[state.training??'recovery'];
  return '<section class="panel"><h2>Treino</h2><div class="bar"><span>Preparação do jogo: <strong>'+esc(plan.label)+'</strong> · '+tpPlans().length+' planos de treino ativos</span></div>'+
    '<p><button data-act="tab" data-id="'+tabs.indexOf('Treino')+'">Abrir o treino</button></p></section>';
};

// textos da preparação do jogo: os atributos agora treinam-se nos planos
Object.assign(trainingPlans.recovery,{description:'Recupera até 12 pontos de energia para o próximo jogo.'});
Object.assign(trainingPlans.tactics,{description:'+4 a defender no próximo jogo (organização e transição defensiva).'});
Object.assign(trainingPlans.finishing,{description:'+4 a atacar no próximo jogo (ataque organizado e transição ofensiva).'});
Object.assign(trainingPlans.direct,{description:'+1 nos livres diretos do próximo jogo.'});
Object.assign(trainingPlans.physical,{description:'Sobe um pouco a preparação física da equipa durante a semana.'});
// ---- felicidade: satisfação com o treino ----
hapOf=(prev=>function(p){
  const r=prev(p);
  try{
    if(p.team!==state.team||p.tSat==null)return r;
    const I=tpIntensities(p),L=Object.values(I).reduce((s,x)=>s+x,0);
    if(p.tSat<=7){const {why}=tpSatWhy(p,L,I);r.reasons=r.reasons.filter(x=>x[1]!=='Sem queixas');r.reasons.push(['-','Infeliz com o treino'+(why[0]?': '+why[0]:'')]);r.s-=8;}
    else if(p.tSat>=16){r.reasons=r.reasons.filter(x=>x[1]!=='Sem queixas');r.reasons.push(['+','Gosta do treino']);r.s+=3;}
    r.tone=r.s>=65?'g':r.s>=45?'y':'r';r.label=r.tone==='g'?'Contente':r.tone==='y'?'Normal':'Descontente';
  }catch(e){console.error(e);}
  return r;
})(hapOf);

// ---- ecrãs ----
const TP_VIEWS=[['planos','Planos de treino'],['jogo','Preparação do jogo'],['evolucao','Evolução'],['condicao','Condição física'],['equipa','Equipa técnica']];
function tpSatTag(p){const v=p.tSat??12;return v>=15?'<span class="tg g">Gosta · '+v+'</span>':v>=8?'<span class="tg y">Normal · '+v+'</span>':'<span class="tg r">Infeliz · '+v+'</span>';}
function tpPlansPage(){
  const plans=tpPlans(),players=squad().filter(p=>!p.retired);
  const cards=plans.map(pl=>{
    const n=players.filter(p=>tpPlanOf(p)===pl).length,L=tpLoad(pl.a),[ll,lc]=tpLoadLabel(L);
    const rows=TP_AREAS.map(x=>{
      const v=pl.a[x.k]??0,q=stAreaQ(state.team,x.cat);
      const at=pl.id==='gr'?x.G:pl.fixed?x.F:[...new Set([...x.F,...x.G])];
      if(!at.length&&!v)return '';
      return '<tr><td><b>'+esc(x.n)+'</b><small class="muted">'+esc(at.join(', ')||'—')+'</small></td><td><div class="tp-int">'+
        TP_INT_L.map((t,i)=>'<button data-tp-int="'+pl.id+':'+x.k+':'+i+'"'+(i===v?' class="on"':'')+'>'+t+'</button>').join('')+'</div></td><td class="tp-q">'+stQTag(q)+'</td></tr>';
    }).join('');
    return '<section class="fx-month tp-plan"><header><span>'+(pl.fixed?esc(pl.name):'<input class="tp-name" data-tp-name="'+pl.id+'" value="'+esc(pl.name)+'" maxlength="24">')+'</span>'+
      '<small>'+n+' jogador'+(n===1?'':'es')+' · carga <b class="'+lc+'">'+ll+'</b>'+(pl.fixed?'':' · <button class="tp-del" data-tp-del="'+pl.id+'">Apagar</button>')+'</small></header>'+
      '<table class="fx-table tp-areas"><thead><tr><th>Área</th><th>Intensidade</th><th>Equipa técnica</th></tr></thead><tbody>'+rows+'</tbody></table></section>';
  }).join('');
  const opts=pl=>plans.map(x=>'<option value="'+x.id+'"'+(x===pl?' selected':'')+'>'+esc(x.name)+'</option>').join('');
  const order={GR:0,DefesaMedio:1,Avancado:2};
  const rows=[...players].sort((a,b)=>order[a.role]-order[b.role]||b.rating-a.rating).map(p=>{
    const pl=tpPlanOf(p),inj=injuredOn(p,healthDay());
    const mon=(p.tMon??[]).reduce((s,c)=>s+c[1],0);
    return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+p.age+'</td><td><select class="tp-sel" data-tp-player="'+p.id+'">'+opts(pl)+'</select>'+(inj?' <small class="r">lesionado: não treina</small>':'')+'</td><td>'+tpSatTag(p)+'</td><td>'+
      (mon>0?'<span class="g">▲ '+mon+'</span>':mon<0?'<span class="r">▼ '+(-mon)+'</span>':'<span class="muted">=</span>')+'</td></tr>';
  }).join('');
  return '<p class="tr-how">Como no CM4: cada jogador treina no seu plano, todos os dias. Nas áreas com intensidade, o jogador vai juntando progresso e sobe atributos dessa área. Nas áreas sem treino, a partir dos 23 anos, vai perdendo aos poucos. Os jovens evoluem mais depressa e, a partir dos 30, o físico cai (treinar o físico trava a queda). A equipa técnica, as instalações, a Disciplina, a moral e a satisfação com o treino aceleram ou travam a evolução. Com carga pesada, os jogadores cansam-se, lesionam-se mais e ficam infelizes. Com carga leve, perdem preparação física.</p>'+
    '<div class="tp-plans">'+cards+'</div>'+(plans.length<8?'<p class="tp-new"><button data-tp-new="1">+ Criar plano de treino</button></p>':'')+
    '<section class="fx-month"><header><span>Jogadores e planos</span><small>Os lesionados não treinam até recuperarem</small></header><div class="scroll"><table class="fx-table tr-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th>Plano</th><th>Satisfação com o treino</th><th>Este mês</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
}
function stQTag(q){q=Math.round(q);return '<span class="tg '+(q>=14?'g':q>=9?'y':'r')+'">'+q+'</span>';}
function tpMatchPage(){
  const cur=state.training??'recovery';
  return '<section class="fx-month"><header><span>Preparação do próximo jogo</span><small>Fica ativa até a mudares</small></header>'+
    '<p class="tr-how">Além dos planos de cada jogador, escolhe o que a equipa prepara para o próximo jogo. Dá um bónus nesse jogo e não precisa de ser validada.</p>'+
    '<div class="train-grid">'+Object.entries(trainingPlans).map(([id,p])=>'<button class="train-card" data-tg-focus="'+id+'" aria-pressed="'+(id===cur)+'">'+(trainingArt[id]??'')+
      '<strong>'+esc(p.label)+'</strong>'+(trainingChips?.[id]?'<span class="train-chip">'+trainingChips[id]+'</span>':'')+'<span>'+esc(p.description)+'</span></button>').join('')+'</div></section>';
}
trainingDevelopmentPanel=function(){
  const now=new Date(state.today),next=Date.UTC(now.getUTCFullYear(),now.getUTCMonth()+1,1);
  const left=Math.max(0,Math.round((next-state.today)/calendarDay));
  const players=[...squad()].filter(p=>!p.retired).sort((a,b)=>(b.trainGrade??-1)-(a.trainGrade??-1));
  const gcls=g=>g==null?'n':g>=7?'g':g>=5?'y':'r';
  const chips=list=>{const sum={};for(const [k,v] of list)sum[k]=(sum[k]??0)+v;const e=Object.entries(sum).filter(([,v])=>v);return e.map(([k,v])=>'<span class="'+(v>0?'g':'r')+'">'+(v>0?'+':'')+v+' '+esc(k)+'</span>').join(' ')||'<span class="muted">—</span>';};
  const rows=players.map(p=>{
    const h=p.trainHist??[],last=h.at(-1),trend=h.slice(-3).flatMap(x=>x.c).reduce((s,c)=>s+c[1],0);
    return '<tr><td>'+playerLink(p)+'</td><td>'+p.age+'</td><td>'+esc(tpPlanOf(p).name)+'</td><td class="tr-ch">'+chips(p.tMon??[])+'</td><td><span class="tg '+gcls(p.trainGrade)+'">'+(p.trainGrade==null?'—':String(p.trainGrade).replace('.',','))+'</span></td><td class="tr-ch">'+chips(last?.c??[])+'</td><td>'+
      (trend>0?'<span class="g">▲ '+trend+'</span>':trend<0?'<span class="r">▼ '+(-trend)+'</span>':'<span class="muted">=</span>')+'</td></tr>';
  }).join('');
  return '<section class="fx-month tr-dev"><header><span>Evolução dos atributos</span><small>Avaliação do mês a 1 de '+monthNames[new Date(next).getUTCMonth()]+' · '+(left<=1?'amanhã':'daqui a '+left+' dias')+'</small></header>'+
    '<p class="tr-how">Os atributos mudam ao longo do mês, conforme o plano de cada jogador. No início de cada mês, o adjunto dá uma nota (1 a 10) a cada jogador e manda o relatório para as mensagens.</p>'+
    '<div class="scroll"><table class="fx-table tr-table"><thead><tr><th>Jogador</th><th>Idade</th><th>Plano</th><th>Este mês</th><th>Nota</th><th>Último mês</th><th>3 meses</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
};
function tpCondComment(p){
  const day=healthDay();
  if(injuredOn(p,day))return ['r','Lesionado'];
  try{if(returningOn(p,day))return ['y','Regressou de lesão: treino leve'];}catch{}
  const prep=prepOf(p),f=p.fitness;
  if(f<50)return ['r','Exausto'];
  if(f<65)return ['y','Cansado: precisa de descanso'];
  if(prep<40)return ['r','Muito fora de forma'];
  if(prep<55)return ['y','Ainda fora de forma'];
  const last=(state.games??[]).filter(g=>g.home===p.team||g.away===p.team).at(-1);
  if(last&&state.today-(last.day??0)<=2*DAY&&(p.minutes??0)>0&&f<85)return ['y','A recuperar do último jogo'];
  if(state.round>3&&(p.gamesPlayed??0)<=1&&!tpGK(p))return ['y','Falta-lhe ritmo de jogo'];
  if(state.round>3&&(p.gamesPlayed??0)<=1)return ['y','Precisa de jogar para ganhar ritmo'];
  return ['g','Em boa forma'];
}
conditionPanel=function(){
  const players=[...squad()].filter(p=>!p.retired).sort((a,b)=>prepOf(a)-prepOf(b));
  const bar=(v,low)=>'<div class="pc-bar'+(v<low?' low':'')+'"><span style="width:'+Math.max(0,Math.min(100,v))+'%"></span></div>';
  return '<section class="fx-month tr-cond"><header><span>Condição física e recuperação</span><small>Preparação física, energia e comentário do preparador físico</small></header>'+
    '<div class="scroll"><table class="fx-table tr-table"><thead><tr><th>Jogador</th><th>Plano</th><th>Preparação física</th><th>Energia</th><th>Comentário</th></tr></thead><tbody>'+
    players.map(p=>{const [c,t]=tpCondComment(p);return '<tr><td>'+playerLink(p)+'</td><td>'+esc(tpPlanOf(p).name)+'</td><td><div class="tr-bar">'+bar(prepOf(p),55)+'<b>'+prepOf(p)+'%</b></div></td><td><div class="tr-bar">'+bar(p.fitness,65)+'<b>'+Math.round(p.fitness)+'%</b></div></td><td><span class="'+c+'">'+esc(t)+'</span></td></tr>';}).join('')+
    '</tbody></table></div></section>';
};
function tpStaffPage(){
  const s=staffOf(state.team),f=facilOf(state.team),cost=facilCost(state.team);
  const card=role=>{const m=s[role];return '<section class="fx-month st-card"><header><span>'+ST_ROLES2[role]+'</span><small>'+(m.real?'Real':'Fictício')+'</small></header>'+
    '<div class="st-id"><b>'+esc(m.first+' '+m.last)+'</b><small>'+(typeof flagIcon==='function'?flagIcon(m.nat):'')+' '+esc(m.nat)+' · '+(state.year-m.birth)+' anos</small></div>'+
    '<table class="fx-table st-q">'+Object.entries(TP_CATS).map(([k,n])=>'<tr><td>'+n+'</td><td><div class="tr-bar"><div class="pc-bar"><span style="width:'+m.q[k]*5+'%"></span></div><b>'+m.q[k]+'</b></div></td></tr>').join('')+'</table></section>';};
  const asked=state.facilAsk&&state.today-state.facilAsk<120*DAY;
  return '<p class="tr-how">A equipa técnica treina os jogadores. Em cada área conta o melhor treinador nessa área, e um segundo bom treinador ainda ajuda um pouco. A qualidade vai de 1 a 20.</p>'+
    '<div class="st-grid">'+card('adj')+card('pf')+card('tgr')+'</div>'+
    '<section class="fx-month"><header><span>Instalações de treino</span><small>'+starRow(f)+'</small></header>'+
    '<p class="tr-how">Melhores instalações fazem render mais o treino e deixam os jogadores mais satisfeitos.'+(f>=5?'':' As obras para subir de nível custam '+money(cost)+' e precisam do acordo da direção.')+'</p>'+
    '<p class="tp-new">'+(f>=5?'<span class="g">Instalações ao nível máximo.</span>':asked?'<span class="muted">Já pediste obras há pouco tempo. Volta a pedir a partir de '+shortDate(state.facilAsk+120*DAY)+'.</span>':'<button data-facil-ask="1">Pedir obras à direção ('+money(cost)+')</button>')+'</p></section>';
}
function money(v){try{return typeof cash==='function'?cash(v):Math.round(v).toLocaleString('pt-PT')+' €';}catch{return v+' €';}}
trainingPage=function(){
  if(!TP_VIEWS.some(([k])=>k===trainView))trainView='planos';
  const tint=crestTint(state.team).club;
  const sw='<div class="fx-switch vs-switch">'+TP_VIEWS.map(([k,v])=>'<button data-train-view="'+k+'"'+(trainView===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Treino · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span><h2>'+esc(club(state.team))+'</h2>'+
    '<p class="ck-sub">'+trainingDeadlineText()+'</p>'+sw+'</div></div></section>';
  let body='';
  try{
    if(trainView==='evolucao')body=trainingDevelopmentPanel();
    else if(trainView==='condicao'){let med='';try{med=squad().some(p=>injuredOn(p,healthDay())||returningOn(p,healthDay()))?medicalPanel():'';}catch{}body=conditionPanel()+med;}
    else if(trainView==='jogo')body=tpMatchPage();
    else if(trainView==='equipa')body=tpStaffPage();
    else body=tpPlansPage();
  }catch(e){console.error(e);body='<p class="fx-empty">Não foi possível mostrar o treino.</p>';}
  return '<div class="fx-page tr-page">'+hero+body+'</div>';
};
function tpFacilAsk(){
  const t=state.team,cost=facilCost(t),bal=trBal(t),f=facilOf(t);
  if(f>=5)return;
  state.facilAsk=state.today;
  let ok=true,why='';
  if(bal<cost*2){ok=false;why='o clube não tem dinheiro para obras agora';}
  else if(bal<cost*4&&Math.random()<.4){ok=false;why='a direção prefere esperar pelo fim da época';}
  if(ok){postFinance(state,t,'works',-cost,'Obras nas instalações de treino');state.facil[owningClub(t)]=f+1;}
  pushNews({kind:'board',mine:true,team:t,text:ok?'A direção aprovou as obras nas instalações de treino ('+money(cost)+'). As instalações passam a '+(f+1)+' estrelas.':'A direção recusou as obras nas instalações de treino: '+why+'.'});
  commit(ok?'Obras aprovadas.':'A direção recusou as obras.');
}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-tp-int],[data-tp-new],[data-tp-del],[data-tg-focus],[data-facil-ask]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.tpInt){const [id,k,v]=t.dataset.tpInt.split(':');const pl=tpPlans().find(x=>x.id===id);if(pl){pl.a[k]=Number(v);save();render();}return;}
  if(t.dataset.tpNew){const plans=tpPlans();if(plans.length>=8)return;let i=1;while(plans.some(x=>x.id==='u'+i))i++;plans.push({id:'u'+i,name:'Plano '+(plans.length+1),fixed:false,a:{fis:2,tec:2,rem:1,bp:1,tat:2,men:1,gr:0}});save();render();return;}
  if(t.dataset.tpDel){const id=t.dataset.tpDel;state.tPlans=tpPlans().filter(x=>x.id!==id||x.fixed);for(const p of squad())if(p.tPlan===id)p.tPlan=tpDefaultFor(p);commit('Plano apagado: os jogadores voltaram ao plano da sua posição.');return;}
  if(t.dataset.tgFocus){if(state.match)return;state.training=t.dataset.tgFocus;commit('Preparação do jogo: '+trainingPlans[state.training].label+'.');return;}
  if(t.dataset.facilAsk){tpFacilAsk();}
},true);
window.addEventListener('change',e=>{
  const t=e.target;if(!state||!t?.dataset)return;
  if(t.dataset.tpPlayer!=null){const p=state.players[Number(t.dataset.tpPlayer)];if(p){p.tPlan=t.value;save();render();}}
  else if(t.dataset.tpName){const pl=tpPlans().find(x=>x.id===t.dataset.tpName);if(pl){pl.name=(t.value.trim()||pl.name).slice(0,24);save();render();}}
},true);
"""

CSS = r"""
/* V4.41 · treino */
.tp-plans{display:grid;grid-template-columns:repeat(auto-fit,minmax(640px,1fr));gap:14px}
.tp-areas th,.tp-areas td{text-align:left}
.tp-areas td:first-child{white-space:normal}
.tp-areas td:first-child small{white-space:normal}
.tp-areas td:nth-child(2){width:1%;white-space:nowrap}
.tp-areas td:nth-child(3),.tp-areas th:nth-child(3){text-align:center;width:1%;white-space:nowrap}
.tp-areas td{vertical-align:middle}
.tp-areas td small{display:block;font-size:.72rem;margin-top:2px}
.tp-int{display:inline-flex;padding:2px;border-radius:99px;background:#00000066;border:1px solid #ffffff1a;flex-wrap:nowrap}
.tp-int button{border:0;background:transparent;padding:4px 9px;border-radius:99px;font-weight:700;font-size:.74rem;color:var(--muted);white-space:nowrap}
.tp-int button.on{background:#ffd56e;color:#1a1200}
.tp-q{text-align:center}
.tp-name{background:#00000055;border:1px solid #ffffff22;border-radius:8px;color:inherit;font:inherit;font-weight:800;letter-spacing:.08em;text-transform:uppercase;padding:3px 8px;width:14em}
.tp-del{border:1px solid #ff8f8f55;background:transparent;color:#ff8f8f;border-radius:99px;padding:2px 10px;font-size:.75rem}
.tp-new{margin:10px 14px}
.tp-sel{background:#0b1622;color:inherit;border:1px solid #ffffff26;border-radius:8px;padding:4px 8px;font:inherit}
.st-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.st-id{padding:10px 16px 4px;display:flex;flex-direction:column;gap:2px}
.st-id b{font-size:1.05rem}
.st-id small{color:var(--muted)}
.st-q td:first-child{width:38%}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
