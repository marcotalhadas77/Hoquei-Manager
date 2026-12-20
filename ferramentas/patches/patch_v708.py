"""V7.08 · Academia (prévias aprovadas `versoes/previa_academia.html` e `versoes/previa_academia_visao_geral.png`;
«Concordo com tudo», «Sim faz», «da prévia retira a classificação» e «organiza o formados no clube, de modo a que no
futuro não encha muito de informação»).

Botão novo «Academia» no menu (por baixo do Departamento médico), só para o clube que treinas, com 5 separadores:
Visão geral · Plantel · Competição · Formação · Formados no clube. Os Sub-19 saem do Plantel (o separador «Clube Sub-19»
da V6.67 deixa de aparecer no teu Plantel; a Ficha dos outros clubes fica igual).

Melhorias aprovadas:
1A) por baixo do Departamento médico;
2A) responsável pela formação em todos os clubes principais (`state.acm.r[clube]`, qualidade 2–19 pela reputação, pelas
    condições da formação e por ser formador); faz os juniores evoluírem até +20% (treino e jogos Sub-19) e dá até +6 de
    potencial aos jovens que entram; só o teu manda o relatório mensal (1.º dia de setembro a maio);
3A) próxima geração: a 1 de junho o teu responsável diz como são os 5 jovens que entram a 01/08 (fraca/normal/boa e se há
    um talento); o que diz é o que vem (`state.acm.gen`, aplicado no `promoteAcademy`); os outros clubes têm as mesmas
    regras, sorteadas na entrada;
4A) foco do treino dos Sub-19 (Equilibrado · Patinagem e técnica · Remate · Tática · Físico), só para o teu clube.
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)


once("u35View,md706View][tabs.indexOf(tab)]()", "u35View,md706View,acm708View][tabs.indexOf(tab)]()", "vista")
once("case 'hirecoach':youthFacilityRaise(state.team,3);",
     "case 'hirecoach':youthFacilityRaise(state.team,3);try{acm708Hire(p);}catch(e){console.error(e);}", "hirecoach")
once(" é o novo treinador da formação. As instalações de formação melhoram.",
     " é o novo responsável pela formação. As instalações de formação melhoram.", "hirecoach-texto")

JS = r"""
// ===== V7.08 · Academia =====
tabs.push('Academia');
const ACM={t:'geral',fm:null,noU67:false,fc:null,fk:''};
const ACM_T=[['geral','Visão geral'],['plantel','Plantel'],['comp','Competição'],['form','Formação'],['formados','Formados no clube']];
const ACM_FOC={eq:'Equilibrado',tec:'Patinagem e técnica',rem:'Remate',tat:'Tática',fis:'Físico'};
const ACM_GEN={f:'fraca',n:'normal',b:'boa'};
const ACM_MES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
function acmS(){const S=state.acm??={};S.r??={};S.foc??='eq';return S;}
function acmOn(){try{return !!state&&!unempSafe()&&state.team!=null&&!!clubs[state.team]&&u67Has(state.team);}catch{return false;}}
// ---- responsável pela formação (todos os clubes principais) ----
function acmResp(id){
  const S=acmS();let r=S.r[id];
  if(r)return r;
  const h=k=>trHash(id,7080+k);
  let rep=60,fac=50,frm=0;try{rep=clubBase(clubs[id])??60;}catch{}try{fac=youthFacility(id);}catch{}try{frm=formadorOf(id)?2:0;}catch{}
  const q=Math.max(2,Math.min(19,Math.round(2+rep/9+(fac-50)/15+(h(1)*5-2.5)+frm)));
  let n='';try{n=academyName(id,new Set());}catch{}
  r={n:n||'Responsável da formação',q,b:(state.year??2026)-(36+Math.floor(h(2)*24)),nat:countries[clubs[id]?.country]??''};
  S.r[id]=r;return r;
}
function acmStars(q){return Math.max(.5,Math.min(5,Math.round(q/2)/2));}
function acmEvo(q){return 1+Math.max(0,q-6)/70;}
function acmPot(q){return Math.round(Math.max(0,q-8)/2);}
function acm708Hire(p){
  if(!p||!state)return;
  const id=owningClub(state.team),cur=acmResp(id);
  let lead=10;try{lead=attrOf(p,'Liderança',10);}catch{}
  const q=Math.max(6,Math.min(18,Math.round(6+lead/2+(p.rating>=70?2:0))));
  acmS().r[id]={n:p.name,q:Math.max(q,cur.q),b:Number(String(p.birth??'').slice(0,4))||cur.b,nat:p.nationality||cur.nat,pid:p.id};
}
// ---- evolução: responsável (treino diário e jogos Sub-19) e foco do treino ----
tpIntensities=(prev=>function(p){
  const I=prev(p);
  try{
    if(!p?.u19||p.role==='GR'||!state?.acm)return I;
    const f=state.acm.foc;if(!f||f==='eq'||!(f in I))return I;
    if(owningClub(p.team)!==state.team||unempSafe())return I;
    const o={...I};o[f]=Math.max(o[f]??0,TP_INT[3]);
    const add=o[f]-(I[f]??0);
    if(add>0){let k=null,v=-1;for(const [a,x] of Object.entries(o))if(a!==f&&a!=='gr'&&x>v){v=x;k=a;}if(k)o[k]=Math.max(0,o[k]-add);}
    return o;
  }catch(e){console.error(e);return I;}
})(tpIntensities);
tpDay=(prev=>function(day){
  let snap=null;
  try{if(state?.u19){snap=[];for(const p of state.players)if(p.u19&&!p.retired&&p.team>=0&&clubs[p.team])snap.push([p,{...(p.tProg??{})}]);}}catch(e){snap=null;}
  const r=prev.apply(this,arguments);
  try{
    if(snap?.length){
      const RC=new Map();
      for(const [p,b] of snap){
        const id=owningClub(p.team);let f=RC.get(id);if(f==null){f=acmEvo(acmResp(id).q);RC.set(id,f);}
        if(f<=1||!p.tProg)continue;
        for(const k of Object.keys(p.tProg)){
          const d=(p.tProg[k]??0)-(b[k]??0);if(!(d>0))continue;
          p.tProg[k]+=d*(f-1);
          if(p.tProg[k]>=1){const A=TP_AREAS.find(a=>a.k===k);if(A){p.tProg[k]-=1;tpApply(p,A,1);}}
        }
      }
    }
  }catch(e){console.error(e);}
  return r;
})(tpDay);
u35Grow=(prev=>function(p){
  prev(p);
  try{const f=acmEvo(acmResp(owningClub(p.team)).q);if(f>1&&Math.random()<f-1)prev(p);}catch(e){console.error(e);}
})(u35Grow);
// ---- próxima geração (entrada dos 5 jovens) ----
function acmRoll(id,y){
  const R=acmResp(id);let fac=50;try{fac=youthFacility(id);}catch{}
  const h=k=>trHash(id*31+y,7090+k);
  const pb=Math.max(.1,Math.min(.5,.22+(R.q-8)/60+(fac-50)/300)),pf=Math.max(.08,Math.min(.4,.25-(R.q-8)/80-(fac-50)/400));
  const x=h(1),q=x<pf?'f':x>1-pb?'b':'n';
  const pt=Math.max(.1,Math.min(.55,.18+R.q/80+(fac-50)/300+(q==='b'?.1:q==='f'?-.08:0)));
  return {q,t:h(2)<pt?1:0};
}
promoteAcademy=(prev=>function(s,count){
  const n0=s?.players?.length??0;
  const r=prev.apply(this,arguments);
  try{if(s?.u19&&s===state)acmIntake(s,n0);}catch(e){console.error(e);}
  return r;
})(promoteAcademy);
function acmIntake(s,n0){
  const S=acmS(),by=new Map();
  for(let i=n0;i<s.players.length;i++){const p=s.players[i];if(!p?.u19||p.u19r||p.team<0)continue;const id=owningClub(p.team);let a=by.get(id);if(!a)by.set(id,a=[]);a.push(p);}
  for(const [id,L] of by){
    const R=acmResp(id),own=id===s.team&&!unempSafe();
    const g=(own&&S.gen?.club===id&&S.gen.y===s.year)?S.gen:acmRoll(id,s.year);
    const sh=g.q==='b'?5:g.q==='f'?-5:0,bon=acmPot(R.q);
    for(const p of L){p.potential=Math.max(25,Math.min(97,Math.round((p.potential??55)+sh+bon)));p.acm0=p.rating;}
    let tid=null;
    if(g.t){const b=L.reduce((m,p)=>(p.potential??0)>(m.potential??0)?p:m,L[0]);b.potential=Math.min(97,Math.max(b.potential,74+Math.round(trHash(b.id,7095)*6)));tid=b.id;}
    if(own)S.last={y:s.year,club:id,q:g.q,t:tid,ids:L.map(p=>p.id)};
  }
}
// ---- números da academia ----
function acmEvoOf(p){return p.rating-(p.seasonStartRating??p.acm0??p.rating);}
function acmG35(p){return p.u35?.y===state.year?p.u35:{j:0,g:0};}
function acmRefs(main){return {gk:u19Ref(main,true),fp:u19Ref(main,false)};}
function acmReady(p,R){const ref=p.role==='GR'?R.gk.ref:R.fp.ref;return ref>0&&p.rating>=ref-3;}
function acmComp(main){
  const C=u35Of(main);if(!C)return null;
  let pi=-1,gi=-1;for(let i=C.ph.length-1;i>=0&&pi<0;i--){const j=C.ph[i].gs.findIndex(g=>g.ids.includes(main));if(j>=0){pi=i;gi=j;}}
  if(pi<0)return null;
  const G=C.ph[pi].gs[gi],rows=u35TabG(G),pos=rows.findIndex(r=>r.id===main);
  const fx=[...C.ph.flatMap(p=>p.gs.flatMap(x=>x.fx)),...(C.kf??[])].filter(f=>f.h===main||f.a===main).sort((a,b)=>a.d-b.d);
  let zf=()=>'';try{zf=u35Zone(C,G,pi);}catch{}
  const gn=G.nm==='Classificação'?C.ph[pi].nm:G.nm;
  return {C,G,pi,rows,pos,fx,zf,gn};
}
function acmRes(f,main){
  const my=f.h===main?f.A:f.B,op=f.h===main?f.B:f.A,w=f.w!=null?f.w===main:my>op,dr=f.w==null&&my===op;
  return '<b class="'+(dr?'y':w?'g':'r')+'">'+(dr?'E':w?'V':'D')+'</b> '+esc(club(f.h))+' '+f.A+'–'+f.B+(f.P?' (pen.)':'')+' '+esc(club(f.a));
}
function acmLines(main){
  const L=u19List(main),R=acmRefs(main),out=[];
  const top=L.filter(p=>starsFromRating(p.potential??0)>=3),ready=L.filter(p=>acmReady(p,R));
  out.push(top.length?['g',top.length+(top.length===1?' júnior com potencial':' juniores com potencial')+' para chegar à equipa A']:['y','Nenhum júnior com potencial claro para a equipa A, por agora']);
  out.push(ready.length?['g',(ready.length===1?ready[0].name+' está pronto':ready.length+' estão prontos')+' para a equipa A']:['y','Nenhum está pronto para a equipa A esta época']);
  const K=acmComp(main);
  if(!K)out.push(['n','O clube não joga nenhuma competição Sub-19 esta época']);
  else{
    let ql=-1;for(let i=0;i<K.rows.length;i++)if(K.zf(i))ql=i;
    const pos=K.pos;
    const nx=K.fx.find(f=>f.A==null);
    if(!K.fx.some(f=>f.A!=null))out.push(['n',nx?K.C.nm+' começa '+u35Fd(nx.d):K.C.nm+' ainda não começou']);
    else if(K.C.done&&K.C.ch===main)out.push(['g','Campeões: '+K.C.nm]);
    else if(ql>=0&&pos<=ql)out.push(['g',(pos+1)+'.º lugar · '+K.gn+': em lugar de apuramento']);
    else if(ql>=0)out.push(['y',(pos+1)+'.º lugar · '+K.gn+', a '+Math.max(0,K.rows[ql].p-K.rows[pos].p)+' pontos do apuramento']);
    else out.push(['n',(pos+1)+'.º lugar · '+K.gn]);
  }
  let fac=50;try{fac=youthFacility(main);}catch{}
  out.push(fac<32?['r','Condições da formação '+facilityWord(fac).toLowerCase()+': menos potencial em quem entra']:fac>=70?['g','Condições da formação '+facilityWord(fac).toLowerCase()+': mais potencial em quem entra']:['y','Condições da formação '+facilityWord(fac).toLowerCase()]);
  const n19=u19Leaving(main).length;
  out.push(['n',n19?(n19===1?'1 júnior faz':n19+' juniores fazem')+' 19 anos: decides em junho':'Ninguém faz 19 anos esta época']);
  return out;
}
function acmFormed(main){
  const k=state.today+'|'+main+'|'+state.players.length;
  if(ACM.fk===k&&ACM.fc)return ACM.fc;
  const fam=new Set(reserveTeams(main)),L=[];
  for(const p of state.players){
    if(!p||p.u19||p.retired)continue;
    if(p.form60!==main){
      if(p.db==null)continue;
      let r=null;try{r=fm60Rec(p);}catch{}
      if(!r||!(r[3]>=0)||fm60Own(r[3])!==main||(r[4]||'f')!=='f')continue;
    }
    L.push({p,w:p.team<0||!clubs[p.team]?'livre':fam.has(p.team)?'clube':'outro'});
  }
  ACM.fk=k;ACM.fc=L;return L;
}
// ---- página ----
function acmSec(t,s,b,c=''){return '<section class="fx-month'+(c?' '+c:'')+'"><header><span>'+t+'</span><small>'+s+'</small></header>'+b+'</section>';}
function acmEvoH(p){const v=acmEvoOf(p);return '<span class="ac8-ev '+(v>0?'up':v<0?'dn':'eq')+'">'+(v>0?'▲ +'+v:v<0?'▼ '+v:'=')+'</span>';}
function acmTile(v,l){return '<div class="fx-tile"><b>'+v+'</b><small>'+l+'</small></div>';}
function acmGenTxt(g){
  if(!g)return '';
  const q={f:['É uma geração mais fraca do que o costume no clube. Vai ser preciso paciência com estes miúdos.','Os miúdos que vêm aí estão abaixo do que é habitual cá. Vai haver muito trabalho.'],
    n:['Geração normal para o clube, sem surpresas. Há trabalho para fazer.','São miúdos dentro do que é habitual no clube.'],
    b:['Vem aí uma geração melhor do que o costume no clube. Há vários miúdos com qualidade.','Esta geração é melhor do que as últimas que vi no clube.']}[g.q]??[''];
  const t=g.t?' Há um jovem com muito talento, que pode chegar longe.':g.q==='f'?'':' Não vejo nenhum talento fora do normal.';
  return '«'+q[(g.y??0)%q.length]+t+'»';
}
function acm708View(){
  if(!acmOn())return '<div class="fx-page"><p class="fx-empty">A Academia só existe no clube que treinas.</p></div>';
  const main=state.team,L=u67Sort(u19List(main)),R=acmRefs(main),RS=acmResp(main);
  let fac=50;try{fac=youthFacility(main);}catch{}
  const facS=Math.max(.5,Math.min(5,Math.round(fac/10)/2)),out=u19Leaving(main);
  const avg=L.length?(L.reduce((s,p)=>s+u19AgeIn(p),0)/L.length).toFixed(1).replace('.',','):'—';
  const hero='<section class="fx-hero" style="--h:'+crestTint(main).club+'"><div class="fx-hero-id">'+crestBadge(main,64)+'<div><span class="fx-kicker">Academia · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span><h2>'+esc(club(main))+' Sub-19</h2></div></div>'+
    '<div class="fx-tiles">'+acmTile(L.length,'Juniores')+acmTile(avg,'Idade média')+acmTile(L.filter(p=>acmReady(p,R)).length,'Prontos para a A')+acmTile(out.length,'Fazem 19 anos')+acmTile(starRow(facS),'Condições')+'</div></section>';
  if(!ACM_T.some(x=>x[0]===ACM.t))ACM.t='geral';
  let body='';
  try{body=ACM.t==='plantel'?acmPlantel(main,L,R):ACM.t==='comp'?acmCompPage(main,L):ACM.t==='form'?acmForm(main,RS,fac,facS):ACM.t==='formados'?acmFormados(main):acmGeral(main,L,R,RS,fac,facS,out);}
  catch(e){console.error(e);body='<p class="fx-empty">Não foi possível mostrar esta parte.</p>';}
  return '<div class="fx-page ac8">'+hero+x628Switch('acm',ACM.t,ACM_T)+body+'</div>';
}
function acmGeral(main,L,R,RS,fac,facS,out){
  const b=(t,s,x)=>acmSec(t,s,'<div class="ac8-b">'+x+'</div>');
  const empty='<p class="ac8-e">Sem juniores neste momento.</p>';
  const rep='<div class="ac8-who"><div class="av">'+esc(RS.n.split(' ').map(w=>w[0]).slice(0,2).join(''))+'</div><div><b>'+esc(RS.n)+'</b><small>Responsável pela formação · '+starRow(acmStars(RS.q))+'</small></div></div>'+
    '<ul class="ac8-rep grow">'+acmLines(main).map(([c,t])=>'<li><i class="'+c+'"></i>'+esc(t)+'</li>').join('')+'</ul>';
  let hl=empty;
  if(L.length){
    const g=acmG35,sc=[...L].sort((a,b)=>g(b).g-g(a).g)[0],mx=[...L].sort((a,b)=>acmEvoOf(b)-acmEvoOf(a)||(b.potential??0)-(a.potential??0))[0],pt=[...L].sort((a,b)=>(b.potential??0)-(a.potential??0))[0],bl=[...L].sort((a,b)=>b.rating-a.rating)[0];
    hl='<div class="ac8-t grow"><div><small>Melhor marcador</small><b>'+(g(sc).g?u19Name(sc):'—')+'</b><em>'+(g(sc).g?g(sc).g+' golos em '+g(sc).j+' jogos':'ainda sem golos')+'</em></div>'+
      '<div><small>Maior potencial</small><b>'+u19Name(pt)+'</b><em>'+potentialStars(pt)+'</em></div>'+
      '<div><small>Mais evoluiu esta época</small><b>'+(acmEvoOf(mx)>0?u19Name(mx):'—')+'</b><em>'+(acmEvoOf(mx)>0?'<span class="ac8-ev up">▲ +'+acmEvoOf(mx)+'</span> de nível':'ainda sem evolução')+'</em></div>'+
      '<div><small>Melhor nível</small><b>'+u19Name(bl)+'</b><em>'+stars(bl.rating)+'</em></div></div>';
  }
  const K=acmComp(main);let gm='<p class="ac8-e">O clube não joga nenhuma competição Sub-19 esta época.</p>',gs='Sub-19';
  if(K){
    const pl=K.fx.filter(f=>f.A!=null),nx=K.fx.filter(f=>f.A==null),sel=[...pl.slice(-3),...nx.slice(0,5-Math.min(3,pl.length))].slice(0,5);
    gs=K.gn;
    gm='<div class="grow"><table><thead><tr><th>Data</th><th>Jogo</th></tr></thead><tbody>'+
      (sel.length?sel.map(f=>'<tr'+(f.A==null&&f===nx[0]?' class="me"':'')+'><td class="ac8-d">'+u35Fd(f.d)+'</td><td>'+(f.A!=null?acmRes(f,main):esc(club(f.h))+' – '+esc(club(f.a)))+'</td></tr>').join(''):'<tr><td colspan="2" class="muted">Sem jogos marcados.</td></tr>')+
      '</tbody></table></div><div class="ac8-f"><span class="muted">'+esc(K.C.nm)+'</span><span>'+pl.length+' jogos feitos · '+nx.length+' por jogar</span></div>';
  }
  const fut=[...L].sort((a,b)=>(b.potential??0)-(a.potential??0)).slice(0,5);
  const futH=L.length?'<div class="grow"><table><thead><tr><th>Jogador</th><th>Posição</th><th class="n">Idade</th><th>Nível</th><th>Potencial</th></tr></thead><tbody>'+
    fut.map(p=>'<tr><td>'+u19Name(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td class="n">'+u19AgeIn(p)+'</td><td>'+stars(p.rating)+'</td><td>'+potentialStars(p)+'</td></tr>').join('')+'</tbody></table></div>'+
    '<div class="ac8-f"><span class="muted">Para entrar na equipa A</span><span>GR '+(R.gk.ref?starText(R.gk.ref):'—')+' · campo '+(R.fp.ref?starText(R.fp.ref):'—')+'</span></div>':empty;
  const june=new Date(state.today).getUTCMonth()===5||state.u19?.msg===state.year;
  const o19=out.length?'<div class="grow"><table><thead><tr><th>Jogador</th><th>Nível</th><th>Potencial</th><th>'+(june?'Decisão':'Conselho')+'</th></tr></thead><tbody>'+
    [...out].sort((a,b)=>b.rating-a.rating).slice(0,6).map(p=>{
      const a=u19Advice(p,false),d=state.u19?.dec?.[p.id];
      const cell=june?'<select class="ac8-sel" data-acm-dec="'+p.id+'">'+['a',...(u19Kid(main)?['b']:[]),'l','x'].map(k=>'<option value="'+k+'"'+((d??a)===k?' selected':'')+'>'+U19_DEC[k]+(d==null&&k===a?' (conselho)':'')+'</option>').join('')+'</select>':
        '<span class="ac8-adv '+(d??a)+'">'+U19_DEC[d??a]+'</span>';
      return '<tr><td>'+u19Name(p)+'</td><td>'+stars(p.rating)+'</td><td>'+potentialStars(p)+'</td><td>'+cell+'</td></tr>';}).join('')+'</tbody></table></div>'+
    (out.length>6?'<div class="ac8-f"><span class="muted">e mais '+(out.length-6)+' no separador Plantel</span></div>':''):'<p class="ac8-e">Ninguém faz 19 anos esta época.</p>';
  const S=acmS(),gen=S.gen?.club===main&&S.gen.y===state.year+1?S.gen:null;
  const form='<div class="ac8-t grow"><div><small>Condições da formação</small><b>'+starRow(facS)+'</b><em>'+esc(facilityWord(fac))+' · '+fac+'/100</em></div>'+
    '<div><small>Responsável pela formação</small><b>'+starRow(acmStars(RS.q))+'</b><em>'+esc(RS.n)+'</em></div>'+
    '<div><small>Próximos jovens</small><b>5 a 01/08/'+(state.year+1)+'</b><em>16 anos (1 em 4 com 17)</em></div>'+
    '<div><small>Previsão da geração</small><b>'+(gen?'Geração '+ACM_GEN[gen.q]:'Em junho')+'</b><em>'+(gen?(gen.t?'com um talento':'sem talento à vista'):'relatório do responsável')+'</em></div></div>';
  return '<div class="ac8-v">'+b('Relatório do responsável',ACM_MES[new Date(state.today).getUTCMonth()],rep)+b('Destaques','esta época',hl)+b('Jogos Sub-19',esc(gs),gm)+
    b('Com mais futuro','maior potencial',futH)+b('Fazem 19 anos','no fim da época · '+(june?'escolhe até à mudança de época':'decides em junho'),o19)+b('Formação','condições e próxima geração',form)+'</div>';
}
function acmPlantel(main,L,R){
  const day=healthDay(),B=u19Kid(main);
  const st=p=>{
    if(p.b86)return '<span class="u19-st b">Chamado à A</span>';
    if(B&&p.x56b===B)return '<span class="u19-st b">Joga pela B</span>';
    if(playerUnavailable(p,day))return '<span class="u19-st x">Indisponível</span>';
    if(u19AgeIn(p,state.year+1)>U19.max){const d=state.u19?.dec?.[p.id];return '<span class="u19-st x">Faz 19 · '+(d?U19_DEC[d]:'decide em junho')+'</span>';}
    if(acmReady(p,R))return '<span class="u19-st a">Pronto para a A</span>';
    return '<span class="u19-st c">Sub-19</span>';
  };
  const act=p=>(p.b86?'<button class="mk-mini" data-b86="back:'+p.id+'">Devolver</button>':'<button class="mk-mini" data-b86="call:'+p.id+'">Chamar à A</button><button class="mk-mini" data-u19="up:'+p.id+'">Subir à A</button>')+
    (B&&!p.b86?(p.x56b===B?'<button class="mk-mini" data-x656="nob:'+p.id+'">Tirar da B</button>':'<button class="mk-mini" data-x656="b:'+p.id+'">Chamar à B</button>'):'');
  const tr=L.map(p=>'<tr><td>'+u19Name(p)+(p.u19r?' <span class="u19-real" title="Júnior real">●</span>':'')+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+flagIcon(p.nationality)+'</td><td class="n">'+u19AgeIn(p)+'</td><td>'+stars(p.rating)+'</td><td>'+potentialStars(p)+'</td><td class="n">'+acmEvoH(p)+'</td><td class="n">'+acmG35(p).j+'</td><td class="n">'+acmG35(p).g+'</td><td class="n">'+(p.gamesPlayed??0)+'</td><td>'+st(p)+'</td><td class="u19-acts">'+act(p)+'</td></tr>').join('');
  const S=acmS();
  const foc='<div class="ac8-foc"><b>Foco do treino dos Sub-19</b><div class="fx-switch comp-switch x628-sw">'+Object.entries(ACM_FOC).map(([k,v])=>'<button data-acm-foc="'+k+'"'+(S.foc===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div><span class="muted">os guarda-redes treinam sempre a baliza</span></div>';
  return acmSec('Plantel Sub-19 · '+L.length+(L.length===1?' jogador':' jogadores'),'não contam para os '+u19SqMax()+' da equipa A · contam para o mínimo e podem ser chamados aos jogos',
    (L.length?'<div class="scroll"><table class="fx-table u19-table ac8-tb"><thead><tr><th>Jogador</th><th>Posição</th><th>Nac.</th><th class="n">Idade</th><th>Nível</th><th>Potencial</th><th class="n">Evolução</th><th class="n">Jogos Sub-19</th><th class="n">Golos Sub-19</th><th class="n">Jogos A</th><th>Estado</th><th></th></tr></thead><tbody>'+tr+'</tbody></table></div>':'<p class="fx-empty">Sem juniores neste momento.</p>')+foc);
}
function acmCompPage(main,L){
  const K=acmComp(main);
  if(!K)return acmSec('Competição Sub-19','',(state.u35?.c?'<p class="fx-empty">O clube não joga nenhuma competição Sub-19 esta época.</p>':'<p class="fx-empty">As competições Sub-19 começam na próxima época.</p>'));
  const full=fxTable(K.rows,{full:true,zones:K.zf});
  const jr=K.fx.map(f=>'<p class="ac8-ln"><span class="muted">'+(f.r?'J'+f.r+' · ':'')+u35Fd(f.d)+'</span> · '+(f.A!=null?acmRes(f,main):esc(club(f.h))+' – '+esc(club(f.a)))+'</p>').join('')||'<p class="ac8-ln muted">Sem jogos.</p>';
  const sc=L.filter(p=>acmG35(p).g>0).sort((a,b)=>acmG35(b).g-acmG35(a).g).slice(0,6).map((p,i)=>'<p class="ac8-ln">'+(i+1)+'. '+u19Name(p)+' <span class="muted">· '+acmG35(p).g+' golos · '+acmG35(p).j+' jogos</span></p>').join('')||'<p class="ac8-ln muted">Ainda sem golos.</p>';
  const H=(state.u35?.h?.[clubs[main].country]??[]).slice(0,3).map(e=>'<p class="ac8-ln"><b>'+e.y+'/'+String(e.y+1).slice(-2)+'</b> · Campeão: '+esc(club(e.ch))+(e.f!=null?' <span class="muted">· 2.º '+esc(club(e.f))+'</span>':'')+'</p>').join('')||'<p class="ac8-ln muted">Ainda sem campeões na carreira.</p>';
  return '<div class="ac8-g2">'+acmSec(esc(K.C.nm)+' · '+esc(K.gn),K.rows.length+' equipas',full)+
    '<div>'+acmSec('Jogos do '+esc(club(main)),K.fx.length+' jogos','<div class="scroll ac8-sc">'+jr+'</div>')+acmSec('Marcadores do clube','esta época',sc)+acmSec('Campeões Sub-19','últimas épocas',H)+'</div></div>';
}
function acmForm(main,RS,fac,facS){
  const S=acmS();
  let btn='';try{const a=bm64Avail('formacao');btn=a.ok?'<button class="mk-mini ac8-btn" data-bm64="req:formacao">Pedir à direção numa reunião ›</button>':'<p class="ac8-note">'+esc(a.why)+'.</p>';}catch{}
  const d=Math.round((fac-50)*.36),age=state.year-RS.b;
  const facts='<div class="ac8-facts"><div><b>'+starRow(facS)+'</b><small>'+esc(facilityWord(fac))+'</small></div><div><b>'+fac+'/100</b><small>Nível</small></div><div><b class="'+(d<0?'r':d>0?'g':'')+'">'+(d>0?'+':'')+d+'</b><small>Potencial de quem entra</small></div></div>';
  const ev=Math.round((acmEvo(RS.q)-1)*100),pb=acmPot(RS.q);
  const resp='<div class="ac8-who ac8-pad"><div class="av">'+esc(RS.n.split(' ').map(w=>w[0]).slice(0,2).join(''))+'</div><div><b>'+esc(RS.n)+'</b><small>'+(RS.nat?flagIcon(RS.nat)+' '+esc(RS.nat)+' · ':'')+age+' anos · Formação '+starRow(acmStars(RS.q))+'</small></div></div>'+
    '<div class="ac8-facts"><div><b class="'+(ev>0?'g':'')+'">'+(ev>0?'+'+ev+'%':'0%')+'</b><small>Evolução dos juniores</small></div><div><b class="'+(pb>0?'g':'')+'">'+(pb>0?'+'+pb:'0')+'</b><small>Potencial de quem entra</small></div><div><b>'+RS.q+'/20</b><small>Qualidade</small></div></div>'+
    '<p class="ac8-note">Manda um relatório no dia 1 de cada mês (setembro a maio) e a previsão da próxima geração a 1 de junho. Um bom responsável faz os juniores evoluírem mais depressa (até +20%) e encontra jovens com mais potencial (até +6).</p>';
  const gen=S.gen?.club===main&&S.gen.y===state.year+1?S.gen:null,last=S.last?.club===main&&S.last.y===state.year?S.last:null;
  let g='<p class="ac8-note">Entram 5 jovens de 16 anos (1 em 4 com 17) no início de cada época. A 1 de junho o responsável manda a previsão.</p>';
  if(gen)g+='<div class="ac8-gen"><b>Previsão para '+gen.y+'/'+String(gen.y+1).slice(-2)+' · geração '+ACM_GEN[gen.q]+':</b> '+esc(acmGenTxt(gen))+'</div>';
  if(last){const tp=last.t!=null?state.players[last.t]:null;g+='<div class="ac8-gen ac8-last"><b>Geração '+last.y+'/'+String(last.y+1).slice(-2)+' · '+ACM_GEN[last.q]+'</b>'+(tp?' · talento: '+u19Name(tp)+' '+potentialStars(tp):'')+'<br><span class="muted">'+last.ids.map(id=>state.players[id]).filter(Boolean).map(p=>esc(p.name)).join(', ')+'</span></div>';}
  return '<div class="ac8-g2b"><div>'+acmSec('Condições da formação','Pavilhão principal › Instalações',facts+'<p class="ac8-note">Com melhores condições, os jovens que entram todos os anos têm mais potencial (um clube médio tem 50/100).</p>'+btn)+
    acmSec('Responsável pela formação','quem trata dos juniores',resp)+'</div><div>'+
    acmSec('Próxima geração','entram a 01/08/'+(state.year+1),g)+
    acmSec('Como funciona','',('<ul class="u19-notes"><li>«Chamar à A»: joga o próximo jogo da equipa A e volta aos Sub-19. Se faltar gente no dia do jogo, o jogo chama-os sozinho.</li><li>«Subir à A»: passa de vez para a equipa A (até '+u19SqMax()+' jogadores).</li><li>Quem joga nos Sub-19 evolui um pouco mais; o foco do treino escolhe-se no separador Plantel.</li><li>Em junho decides o futuro dos que fazem 19 anos: equipa A, equipa B, emprestar ou dispensar.</li><li>Clube formador (lista do jogo): '+((()=>{try{return formadorOf(main)?'sim':'não';}catch{return 'não';}})())+'.</li></ul>'))+'</div></div>';
}
function acmFormados(main){
  const A=acmFormed(main),n=k=>A.filter(x=>x.w===k).length;
  const T=[['clube','No clube'],['outro','Noutros clubes'],['livre','Sem clube']];
  if(!T.some(x=>x[0]===ACM.fm)||!n(ACM.fm))ACM.fm=(T.find(x=>n(x[0]))??T[0])[0];
  const nt=A.filter(x=>(x.p.nt91?.c??0)>0).length;
  const facts='<div class="ac8-facts ac8-f4"><div><b>'+A.length+'</b><small>Formados</small></div><div><b>'+n('clube')+'</b><small>No clube</small></div><div><b>'+n('outro')+'</b><small>Noutros clubes</small></div><div><b>'+nt+'</b><small>Internacionais</small></div></div>';
  const sw='<div class="fx-switch comp-switch x628-sw ac8-fm">'+T.map(([k,v])=>'<button data-acm-fm="'+k+'"'+(ACM.fm===k?' class="on" aria-pressed="true"':'')+'>'+v+' ('+n(k)+')</button>').join('')+'</div>';
  const MAX=40,L=A.filter(x=>x.w===ACM.fm).sort((a,b)=>b.p.rating-a.p.rating||a.p.name.localeCompare(b.p.name,'pt'));
  const tr=L.slice(0,MAX).map(({p})=>'<tr><td>'+u19Name(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td class="n">'+u19AgeIn(p)+'</td><td>'+stars(p.rating)+'</td><td>'+(p.team>=0&&clubs[p.team]?crestBadge(p.team,18)+' '+esc(club(p.team)):'<span class="muted">Sem clube</span>')+'</td><td class="n">'+((p.nt91?.c??0)>0?p.nt91.c:'—')+'</td><td class="n">'+u19By(p)+'</td></tr>').join('');
  const tb=L.length?'<div class="scroll"><table class="fx-table ac8-tb"><thead><tr><th>Jogador</th><th>Posição</th><th class="n">Idade</th><th>Nível</th><th>Clube atual</th><th class="n">Jogos na seleção</th><th class="n">Geração</th></tr></thead><tbody>'+tr+'</tbody></table></div>'+(L.length>MAX?'<p class="ac8-note">Mostra os '+MAX+' de melhor nível; há mais '+(L.length-MAX)+'.</p>':''):'<p class="fx-empty">Ninguém nesta lista.</p>';
  return '<div class="ac8-g2">'+acmSec('Formados no clube',A.length+(A.length===1?' jogador formado':' jogadores formados')+' no '+esc(club(main)),sw+tb)+
    acmSec('Resumo','',facts+'<p class="ac8-note">Conta quem se formou nos Sub-19 do clube durante a carreira e os jogadores reais formados aqui (zerozero). Quem deixa o hóquei sai da lista, por isso os «Sem clube» não se acumulam. Cada lista mostra no máximo os '+MAX+' de melhor nível.</p>')+'</div>';
}
// ---- menu: Academia por baixo do Departamento médico ----
sideNav=(prev=>function(){
  try{const g=navGroups.find(x=>x[0]==='Equipa');if(g){const i0=g[1].indexOf('Academia'),on=acmOn();
    if(on&&i0<0){const i=g[1].indexOf('Departamento médico');g[1].splice(i<0?g[1].length:i+1,0,'Academia');}
    if(!on&&i0>=0)g[1].splice(i0,1);}}catch(e){console.error(e);}
  return prev();
})(sideNav);
// ---- os Sub-19 saem do Plantel ----
u67Has=(prev=>function(m){if(ACM.noU67)return false;return prev(m);})(u67Has);
squadTableBlock=(prev=>function(...a){
  const was=ACM.noU67;ACM.noU67=acmOn();
  try{return prev.apply(this,a);}finally{ACM.noU67=was;}
})(squadTableBlock);
renderView=(prev=>function(...a){
  try{
    if(state&&typeof U67!=='undefined'&&U67.on&&acmOn()){U67.on=false;tab='Academia';ACM.t='plantel';playerPageId=null;}
    if(state&&squadSub==='sub19'&&acmOn()){squadSub=null;tab='Academia';ACM.t='plantel';playerPageId=null;}
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(renderView);
// ---- mensagens do responsável ----
moodDay=(prev=>function(day){
  const r=prev.apply(this,arguments);
  try{acmDay(day??state?.today);}catch(e){console.error(e);}
  return r;
})(moodDay);
function acmDay(day){
  if(!acmOn()||(typeof VT55!=='undefined'&&VT55.adv))return;
  const d=new Date(day),m=d.getUTCMonth(),S=acmS(),id=state.team,RS=acmResp(id);
  for(const p of u19List(id))if(p.seasonStartRating==null&&p.acm0==null)p.acm0=p.rating;
  if(m===5&&!(S.gen?.club===id&&S.gen.y===state.year+1)){
    const g={...acmRoll(id,state.year+1),y:state.year+1,club:id,d:day};S.gen=g;
    pushNews({kind:'club',mine:true,team:id,subj:'Próxima geração da formação: '+ACM_GEN[g.q],text:RS.n+', responsável pela formação, já conhece os jovens que entram nos Sub-19 a 01/08/'+g.y+'.',acm708g:{y:g.y,q:g.q,t:g.t}});
  }
  const key=state.year*12+m;
  if(d.getUTCDate()===1&&m!==5&&m!==6&&m!==7&&S.rm!==key){
    S.rm=key;
    pushNews({kind:'club',mine:true,team:id,subj:'Relatório da formação · '+ACM_MES[m],text:RS.n+', responsável pela formação, enviou o relatório de '+ACM_MES[m]+' sobre os Sub-19.',acm708:{m,L:acmLines(id)}});
  }
}
ibCard=(prev=>function(n){
  try{
    if(n?.acm708)return '<div class="ac8-msg"><ul class="ac8-rep">'+(n.acm708.L??[]).map(([c,t])=>'<li><i class="'+c+'"></i>'+esc(t)+'</li>').join('')+'</ul><button class="mk-mini" data-acm-open="geral">Abrir a Academia ›</button></div>';
    if(n?.acm708g)return '<div class="ac8-msg"><div class="ac8-gen"><b>Geração '+ACM_GEN[n.acm708g.q]+':</b> '+esc(acmGenTxt(n.acm708g))+'</div><button class="mk-mini" data-acm-open="form">Abrir a Academia ›</button></div>';
  }catch(e){console.error(e);}
  return prev(n);
})(ibCard);
// ---- cliques ----
window.addEventListener('click',e=>{
  if(typeof state==='undefined'||!state)return;
  const b=e.target.closest?.('[data-acm],[data-acm-foc],[data-acm-fm],[data-acm-open]');if(!b)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(b.dataset.acm){ACM.t=b.dataset.acm;render();return;}
  if(b.dataset.acmFm){ACM.fm=b.dataset.acmFm;render();return;}
  if(b.dataset.acmFoc){if(state.match||state.matchSummary)return;const k=b.dataset.acmFoc;if(!ACM_FOC[k])return;acmS().foc=k;commit('Foco do treino dos Sub-19: '+ACM_FOC[k].toLowerCase()+'.');return;}
  if(b.dataset.acmOpen!==undefined){if(!acmOn())return;tab='Academia';playerPageId=null;ACM.t=b.dataset.acmOpen||'geral';render();try{scrollTo(0,0);}catch{}return;}
},true);
window.addEventListener('change',e=>{
  if(typeof state==='undefined'||!state)return;
  const s=e.target.closest?.('[data-acm-dec]');if(!s)return;
  if(state.match||state.matchSummary)return;
  const p=state.players[Number(s.dataset.acmDec)],k=s.value;
  if(!p?.u19||owningClub(p.team)!==state.team||!U19_DEC[k])return;
  (state.u19.dec??={})[p.id]=k;commit(p.name+': '+U19_DEC[k].toLowerCase()+' na mudança de época.');
},true);
"""

CSS = r"""
#app .ac8-v{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(2,minmax(0,1fr));gap:14px;height:calc(100vh - 290px);min-height:560px}
#app .ac8-v>section{display:flex;flex-direction:column;margin:0;min-height:0;overflow:hidden}
#app .ac8-v>section>header span{white-space:nowrap}
#app .ac8-b{flex:1;min-height:0;display:flex;flex-direction:column;padding:10px 14px 12px}
#app .ac8-b>.grow{flex:1;min-height:0}
#app .ac8-v table{width:100%;border-collapse:collapse}
#app .ac8-v th{height:28px;padding:0 8px;font-size:.66rem;letter-spacing:.08em;text-transform:uppercase;color:#8a93a6;text-align:left;border-bottom:1px solid #ffffff14;white-space:nowrap}
#app .ac8-v td{height:31px;padding:0 8px;border-bottom:1px solid #ffffff0a;white-space:nowrap;text-align:left}
#app .ac8-v td.n,#app .ac8-v th.n,#app .ac8-tb td.n,#app .ac8-tb th.n{text-align:center}
#app .ac8-v tr.me td{color:#ffd56e;background:#ffd56e0f}
#app .ac8-v td.ac8-d{color:#9aa3b5;width:1%}
#app .ac8 b.g{color:#6fe39a}#app .ac8 b.r{color:#ff7a7a}#app .ac8 b.y{color:#ffd56e}
#app .ac8-rep{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;justify-content:space-between}
#app .ac8-rep li{display:flex;gap:10px;align-items:center;min-height:31px;border-bottom:1px solid #ffffff0a}
#app .ac8-rep li:last-child{border-bottom:0}
#app .ac8-rep i,#app .ac8-msg i{width:10px;height:10px;border-radius:50%;flex:none;background:#8a93a6}
#app .ac8-rep i.g{background:#3ecf6e}#app .ac8-rep i.y{background:#ffd56e}#app .ac8-rep i.r{background:#ff5a5a}
#app .ac8-who{display:flex;gap:10px;align-items:center;padding:0 0 8px;margin:0 0 4px;border-bottom:1px solid #ffffff14}
#app .ac8-who.ac8-pad{padding:10px 14px 8px;margin:0}
#app .ac8-who .av{width:34px;height:34px;border-radius:50%;background:#ffffff12;display:flex;align-items:center;justify-content:center;font-weight:900;color:#ffd56e;font-size:.8rem;flex:none}
#app .ac8-who small{display:block;color:#9aa3b5}
#app .ac8-t{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:10px}
#app .ac8-t>div{background:#ffffff08;border:1px solid #ffffff12;border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;justify-content:center;gap:3px;min-width:0}
#app .ac8-t small{color:#9aa3b5;font-size:.66rem;text-transform:uppercase;letter-spacing:.07em}
#app .ac8-t b{font-size:1rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#app .ac8-t em{font-style:normal;color:#c9d1df;font-size:.82rem}
#app .ac8-f{border-top:1px solid #ffffff14;padding-top:8px;margin-top:8px;display:flex;justify-content:space-between;gap:10px;color:#c9d1df;font-size:.84rem}
#app .ac8-e{color:#9aa3b5;margin:auto 0;text-align:center}
#app .ac8-ev{font-weight:800}#app .ac8-ev.up{color:#6fe39a}#app .ac8-ev.dn{color:#ff7a7a}#app .ac8-ev.eq{color:#8a93a6}
#app .ac8-adv{font-size:.72rem;font-weight:800;padding:2px 8px;border-radius:99px;background:#ffffff12}
#app .ac8-adv.a{background:#3ecf6e22;color:#7ee2a0}#app .ac8-adv.l{background:#7fb0ff22;color:#9cc2ff}#app .ac8-adv.x{background:#ff5a5a22;color:#ff9a9a}#app .ac8-adv.b{background:#ffd56e22;color:#ffd56e}
#app .ac8-sel{background:#0e1320;color:#e8ecf3;border:1px solid #ffd56e55;border-radius:7px;padding:2px 6px;font:inherit;font-size:.8rem}
#app .ac8-g2{display:grid;grid-template-columns:1.65fr 1fr;gap:14px;align-items:start}
#app .ac8-g2b{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start}
#app .ac8-sc{max-height:262px}
#app .ac8-ln{padding:6px 14px;margin:0;border-bottom:1px solid #ffffff0a}
#app .ac8-ln:last-child{border-bottom:0}
#app .ac8-foc{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:8px 14px;border-top:1px solid #ffffff10}
#app .ac8-foc .fx-switch{margin:0}
#app .ac8-tb td,#app .ac8-tb th{white-space:nowrap}
#app .ac8-facts{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:10px 14px}
#app .ac8-facts.ac8-f4{grid-template-columns:repeat(4,1fr)}
#app .ac8-facts div{background:#ffffff08;border:1px solid #ffffff12;border-radius:10px;padding:8px;text-align:center}
#app .ac8-facts b{display:block;font-size:1.15rem}#app .ac8-facts b.g{color:#6fe39a}#app .ac8-facts b.r{color:#ff7a7a}
#app .ac8-facts small{color:#9aa3b5;font-size:.66rem;text-transform:uppercase;letter-spacing:.06em}
#app .ac8-note{color:#9aa3b5;font-size:.8rem;padding:4px 14px 10px;margin:0}
#app .ac8-btn{margin:0 14px 12px}
#app .ac8-gen{margin:6px 14px 10px;padding:10px 12px;border-radius:10px;background:#ffd56e12;border:1px solid #ffd56e33}
#app .ac8-gen b{color:#ffd56e}
#app .ac8-gen.ac8-last{background:#ffffff08;border-color:#ffffff18}
#app .ac8-fm{margin:8px 14px}
#app .ac8-msg{margin:10px 0}
#app .ac8-msg .ac8-rep{margin:0 0 10px}
#app .ac8-msg .ac8-gen{margin:0 0 10px}
@media (max-width:1500px),(max-height:860px){#app .ac8-v{grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(3,minmax(300px,1fr));height:auto}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
