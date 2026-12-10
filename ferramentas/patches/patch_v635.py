"""V6.35 · Competições Sub-19 de cada país (parte 2 da prévia aprovada versoes/previa_sub19.html, formato perto do real).
Tudo simulado, ao domingo, de outubro a junho (sem jogos de 20/12 a 03/01); as fases finais acabam até 30/06.
- Portugal: 1.ª fase com os 48 primeiros (divisão e reputação) em 4 zonas por proximidade; os 2 primeiros de cada zona
  vão ao Apuramento de Campeão (8, duas voltas, abril–junho); os outros clubes jogam os campeonatos distritais.
- Espanha, Itália, França: zonas de até 12 por proximidade + fase final a 8 em 3 dias (sexta a domingo) em casa de um apurado
  (Espanha no último fim de semana de junho, Itália no 2.º, França no 3.º).
- Argentina: San Juan (Primera e Ascenso), Mendoza e Buenos Aires + Final Four nacional.
- Outros: uma liga a duas voltas (zonas se houver mais de 12) + Final Four no 1.º fim de semana de junho (6 clubes ou menos: só a liga).
Marcadores, jogos e golos dos juniores (p.u35), evolução um pouco mais rápida de quem joga, campeão, melhor marcador e revelação
(prémios no perfil), notícias, histórico. Páginas em Países › país › Formação, iguais às outras provas; caixa em Plantel › Sub-19.
Estado: state.u35 {y, c:{país: prova}, h:{país: [edições]}}. Gravações antigas: as provas começam quando os Sub-19 existirem."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


once("u33Favs][tabs.indexOf(tab)]()", "u33Favs,u35View][tabs.indexOf(tab)]()", "vistas")

JS = r"""
// ===== V6.35 · Competições Sub-19 =====
tabs.push('Sub-19');
const U35={c:null,sel:{},r:{}};
const U35_DAY=86400000;
const U35_NM={0:'Campeonato Nacional Sub-19',1:'Campeonato de Espanha Júnior',2:'Campeonato Argentino Sub-19',3:'Championnat de France U19',4:'Campionato Under 19'};
function u35Name(c){return U35_NM[c]??'Campeonato Sub-19';}
function u35Fd(t){if(t==null)return '';const d=new Date(t);return fxDay.format(d).replace('.','')+' '+calendarFormat.format(d).slice(0,5);}
function u35Sun(t){while(new Date(t).getUTCDay()!==0)t+=U35_DAY;return t;}
function u35Sundays(a,b){
  const o=[];
  for(let t=u35Sun(a);t<=b;t+=7*U35_DAY){const d=new Date(t),m=d.getUTCMonth(),x=d.getUTCDate();if(m===11&&x>=20||m===0&&x<=3)continue;o.push(t);}
  return o;
}
function u35LastSun(y,m,maxDay){let t=Date.UTC(y,m,maxDay);while(new Date(t).getUTCDay()!==0)t-=U35_DAY;return t;}
function u35NthSun(y,m,n){return u35Sun(Date.UTC(y,m,1))+7*U35_DAY*(n-1);}
function u35Spread(days,R){
  if(R<=0)return [];
  const d=days.slice();while(d.length<R)d.push((d.at(-1)??Date.UTC(state.year,9,4))+7*U35_DAY);
  if(R===1)return [d[0]];
  const S=d.length;return Array.from({length:R},(_,i)=>d[Math.round(i*(S-1)/(R-1))]);
}
function u35RR(ids){
  const t=ids.slice();if(t.length%2)t.push(-1);
  const n=t.length,R=[];
  for(let r=0;r<n-1;r++){
    const pr=[];
    for(let i=0;i<n/2;i++){const a=t[i],b=t[n-1-i];if(a<0||b<0)continue;pr.push((r+i)%2?[b,a]:[a,b]);}
    R.push(pr);t.splice(1,0,t.pop());
  }
  return R.concat(R.map(pr=>pr.map(([a,b])=>[b,a])));
}
// ---- zonas por proximidade ----
function u35Loc(id){try{return travelLocations.get(id)??null;}catch{return null;}}
function u35Km(a,b){
  if(!a||!b)return 9999;
  const r=Math.PI/180,dl=(b.lat-a.lat)*r,dn=(b.lng-a.lng)*r,x=Math.sin(dl/2)**2+Math.cos(a.lat*r)*Math.cos(b.lat*r)*Math.sin(dn/2)**2;
  return 12742*Math.asin(Math.sqrt(x));
}
function u35Zones(ids,Z){
  if(Z<=1)return [ids.slice()];
  const P=ids.map(id=>({id,l:u35Loc(id)??{lat:0,lng:0}}));
  const byLat=P.slice().sort((a,b)=>b.l.lat-a.l.lat||a.id-b.id);
  let C=Array.from({length:Z},(_,k)=>({lat:byLat[Math.floor((k+.5)*byLat.length/Z)].l.lat,lng:byLat[Math.floor((k+.5)*byLat.length/Z)].l.lng}));
  const cap=Math.ceil(ids.length/Z);let G=[];
  for(let it=0;it<12;it++){
    const pairs=[];for(const p of P)C.forEach((c,k)=>pairs.push([u35Km(p.l,c),p,k]));
    pairs.sort((a,b)=>a[0]-b[0]||a[1].id-b[1].id||a[2]-b[2]);
    G=C.map(()=>[]);const done=new Set();
    for(const [,p,k] of pairs){if(done.has(p.id)||G[k].length>=cap)continue;G[k].push(p);done.add(p.id);}
    C=G.map((g,k)=>g.length?{lat:g.reduce((s,p)=>s+p.l.lat,0)/g.length,lng:g.reduce((s,p)=>s+p.l.lng,0)/g.length}:C[k]);
  }
  return G.map(g=>g.map(p=>p.id));
}
function u35ZoneNames(zones,pre,byLat){
  const L=zones.map(z=>{const ls=z.map(u35Loc).filter(Boolean);return ls.length?{lat:ls.reduce((s,l)=>s+l.lat,0)/ls.length,lng:ls.reduce((s,l)=>s+l.lng,0)/ls.length}:{lat:0,lng:0};});
  const lat=()=>{
    const nm={2:['Norte','Sul'],3:['Norte','Centro','Sul'],4:['Norte','Centro-Norte','Centro-Sul','Sul']}[zones.length];if(!nm)return null;
    const ord=L.map((l,i)=>[l.lat,i]).sort((a,b)=>b[0]-a[0]).map(x=>x[1]),out=[];ord.forEach((i,j)=>out[i]=nm[j]);return out;
  };
  let N=byLat?lat():null;
  if(!N){
    const c={lat:L.reduce((s,l)=>s+l.lat,0)/L.length,lng:L.reduce((s,l)=>s+l.lng,0)/L.length};
    N=L.map(l=>{const dy=l.lat-c.lat,dx=(l.lng-c.lng)*Math.cos(c.lat*Math.PI/180);
      if(Math.hypot(dx,dy)<.45)return 'Centro';
      const a=(Math.atan2(dy,dx)*180/Math.PI+360)%360;
      return ['Leste','Nordeste','Norte','Noroeste','Oeste','Sudoeste','Sul','Sudeste'][Math.round(a/45)%8];});
    if(new Set(N).size<N.length)N=lat();
  }
  if(!N||new Set(N).size<N.length)N=zones.map((_,i)=>String.fromCharCode(65+i));
  return N.map(x=>pre+x);
}
// ---- plano de cada país ----
function u35Grp(){const m=new Map();(state.groups??[]).forEach((g,i)=>{for(const id of g??[])if(!m.has(id))m.set(id,i);});return m;}
function u35Plan(c){
  const gm=u35Grp(),ids=u19Mains().filter(id=>clubs[id]?.country===c&&gm.has(id)&&u19List(id).length>=7);
  if(ids.length<4)return null;
  const rep=id=>clubReputation(state,id),div=id=>{try{return division(gm.get(id))||9;}catch{return 9;}};
  const zone=(list,Z,pre,q,byLat)=>{
    if(Z<=1)return [{nm:'Classificação',ids:list.slice(),q}];
    const zs=u35Zones(list,Z),nm=u35ZoneNames(zs,pre,byLat);return zs.map((z,i)=>({nm:nm[i],ids:z,q}));
  };
  const P={ph:[],fin:null},apr=u35LastSun(state.year+1,3,30);
  if(c===0){
    const s=ids.slice().sort((a,b)=>div(a)-div(b)||rep(b)-rep(a)||a-b),nat=s.slice(0,48),rest=s.slice(48),end=u35LastSun(state.year+1,2,14);
    P.ph.push({k:'z',nm:'1.ª fase',gs:zone(nat,Math.max(1,Math.round(nat.length/12)),'Zona ',true,true),end});
    if(rest.length>=4)P.ph.push({k:'d',nm:'Campeonatos distritais',gs:zone(rest,Math.ceil(rest.length/12),'Distrital · ',false,true).map(g=>g.nm==='Classificação'?{...g,nm:'Distrital'}:g),end});
    P.fin='ap';
  }else if(c===2){
    const by=g=>ids.filter(id=>gm.get(id)===g);
    const gs=[['San Juan · Primera',by(2),true],['San Juan · Ascenso',by(47),false],['Mendoza',by(48),true],['Buenos Aires',by(49),true]]
      .filter(x=>x[1].length>=3).map(([nm,L,q])=>({nm,ids:L,q}));
    const left=ids.filter(id=>!gs.some(g=>g.ids.includes(id)));if(left.length>=3)gs.push({nm:'Outras províncias',ids:left,q:true});
    if(!gs.length)return null;
    P.ph.push({k:'z',nm:'Ligas provinciais',gs,end:apr});P.fin=gs.filter(g=>g.q).length?'f4':null;
  }else{
    const Z=Math.ceil(ids.length/12);
    P.ph.push({k:'z',nm:Z>1?'1.ª fase':'Liga',gs:zone(ids,Z,'Zona ',true,[4,8].includes(c)),end:apr});
    P.fin=[1,3,4].includes(c)?'f8':ids.length>6?'f4':null;
  }
  return P;
}
function u35FinDays(C){
  const y=C.y+1;
  if(C.fin==='ap'){const a=Math.max(...C.ph[0].gs.flatMap(g=>g.fx.map(f=>f.d)))+7*U35_DAY;return u35Sundays(a,u35LastSun(y,5,30));}
  if(C.fin==='f8'){const s=C.c===1?u35LastSun(y,5,30):u35NthSun(y,5,C.c===4?2:3);return [s-2*U35_DAY,s-U35_DAY,s];}
  if(C.fin==='f4'){const s=u35NthSun(y,5,1);return [s-U35_DAY,s];}
  return [];
}
function u35Make(c){
  const P=u35Plan(c);if(!P)return null;
  const y=state.year,start=Date.UTC(y,9,1);
  const C={c,y,nm:u35Name(c),ph:[],fin:P.fin,fd:[],ch:null,f:null,top:null,rev:null};
  for(const ph of P.ph){
    const days=u35Sundays(start,ph.end);
    const gs=ph.gs.map(g=>{
      const R=u35RR(calendarDraw(state,'u35|'+c+'|'+g.nm,g.ids.slice())),D=u35Spread(days,R.length);
      return {nm:g.nm,ids:g.ids,q:g.q,fx:R.flatMap((pr,r)=>pr.map(([h,a])=>({d:D[r],h,a,r:r+1})))};
    });
    C.ph.push({k:ph.k,nm:ph.nm,gs});
  }
  C.fd=u35FinDays(C);
  return C;
}
// ---- jogos simulados ----
function u35Str(id,day){
  const L=u19List(id).filter(p=>!p.b86&&!injuredOn(p,day));
  const gks=L.filter(p=>p.role==='GR').sort((a,b)=>b.rating-a.rating),fl=L.filter(p=>p.role!=='GR').sort((a,b)=>b.rating-a.rating).slice(0,8);
  const gk=gks[0]??null,fs=fl.map(p=>p.rating);while(fs.length<8)fs.push(25);
  const s=.3*(gk?gk.rating:(fl[0]?.rating??30)*.6)+.7*fs.reduce((a,b)=>a+b,0)/8;
  return {s,gk,fl};
}
function u35Scorers(T,n){
  const out=[];if(!T.fl.length||!n)return out;
  const w=T.fl.map(p=>(p.role==='Avancado'?1.8:1)*Math.pow(Math.max(10,p.rating)/40,2)),tot=w.reduce((a,b)=>a+b,0);
  for(let i=0;i<n;i++){let r=Math.random()*tot,k=0;while(k<w.length-1&&(r-=w[k])>0)k++;out.push(T.fl[k].id);}
  return out;
}
function u35Grow(p){
  const room=(p.potential??100)-p.rating;if(room<=0)return;
  const f=Math.min(1,room/8)*.05,prog=p.tProg??={};
  for(const k of p.role==='GR'?['gr','men']:['tec','tat','men']){
    prog[k]=(prog[k]??0)+f;
    if(prog[k]>=1){prog[k]-=1;try{tpApply(p,TP_AREAS.find(a=>a.k===k),1);}catch(e){console.error(e);}}
  }
}
function u35Pens(H,A){
  const q=d=>Math.min(.86,Math.max(.56,.72+d/250));let a=0,b=0,i=0;
  for(;i<5;i++){if(Math.random()<q(H.s-A.s))a++;if(Math.random()<q(A.s-H.s))b++;}
  while(a===b&&i<30){i++;if(Math.random()<q(H.s-A.s))a++;if(Math.random()<q(A.s-H.s))b++;}
  if(a===b)a++;
  return [a,b];
}
function u35Play(f,ko){
  const H=u35Str(f.h,f.d),A=u35Str(f.a,f.d),r=H.s/Math.max(1,A.s),home=ko?1:1.07,away=ko?1:.95;
  f.A=poisson(Math.min(10,Math.max(.6,3.6*Math.pow(r,2.2)*home)));
  f.B=poisson(Math.min(10,Math.max(.6,3.6*Math.pow(1/r,2.2)*away)));
  if(ko&&f.A===f.B){
    const x=poisson(.6),z=poisson(.6);f.et=1;f.A+=x;f.B+=z;
    if(f.A===f.B)f.P=u35Pens(H,A);
  }
  f.sh=u35Scorers(H,f.A);f.sa=u35Scorers(A,f.B);
  const y=state.year;
  for(const [T,list] of [[H,f.sh],[A,f.sa]])for(const p of [T.gk,...T.fl].filter(Boolean)){
    if(p.u35?.y!==y)p.u35={y,j:0,g:0};
    p.u35.j++;p.u35.g+=list.filter(x=>x===p.id).length;
    u35Grow(p);
  }
  if(f.P)f.w=f.P[0]>f.P[1]?f.h:f.a;else if(f.A!==f.B)f.w=f.A>f.B?f.h:f.a;
}
function u35TabG(g){
  const G=g.fx.filter(f=>f.A!=null).map(f=>({home:f.h,away:f.a,a:f.A,b:f.B}));
  const old=TB617.ctx;TB617.ctx={sched:g.fx.map(f=>[f.h,f.a])};
  try{return competitionTable(g.ids,G);}finally{TB617.ctx=old;}
}
function u35Ppg(r){return (r.p/Math.max(1,r.j))*1000+(r.f-r.a)/Math.max(1,r.j)*10+r.f/Math.max(1,r.j)/10;}
function u35Qual(C,Q){
  const zs=C.ph[0].gs.filter(g=>g.q),T=zs.map(u35TabG),out=[];
  for(let pos=0;out.length<Q&&pos<16;pos++){
    const cand=T.map((rows,z)=>rows[pos]?{id:rows[pos].id,z,v:u35Ppg(rows[pos])}:null).filter(Boolean).sort((a,b)=>b.v-a.v);
    for(const x of cand)if(out.length<Q)out.push(x);
  }
  return out;
}
function u35Pairs(S){
  const n=S.length,P=[];for(let i=0;i<n/2;i++)P.push([S[i],S[n-1-i]]);
  for(let i=0;i<P.length;i++){
    if(P[i][0].z!==P[i][1].z)continue;
    for(let j=0;j<P.length;j++){if(j===i)continue;
      if(P[i][0].z!==P[j][1].z&&P[j][0].z!==P[i][1].z){const t=P[i][1];P[i][1]=P[j][1];P[j][1]=t;break;}}
  }
  return n===8?[P[0],P[3],P[1],P[2]]:P;
}
function u35Me(){try{if(unempSafe()||state.team==null||!clubs[state.team])return null;return owningClub(state.team);}catch{return null;}}
function u35News(C,subj,text,mine,team){
  const me=u35Me();if(me==null)return;
  if(!mine&&clubs[me]?.country!==C.c)return;
  try{pushNews({kind:'club',mine:!!mine,team:mine?me:team,b40:'',subj,text});}catch(e){console.error(e);}
}
function u35Final(C,day){
  C.made=1;
  if(!C.fin){const t=u35TabG(C.ph[0].gs[0]);C.ch=t[0]?.id??null;C.f=t[1]?.id??null;return;}
  const me=u35Me();
  if(C.fin==='ap'){
    const Q=u35Qual(C,8).map(x=>x.id),R=u35RR(calendarDraw(state,'u35ap|'+C.c,Q.slice()));
    const D=u35Spread(C.fd.filter(d=>d>day),R.length);
    C.ph.push({k:'ap',nm:'Apuramento de Campeão',gs:[{nm:'Apuramento de Campeão',ids:Q,q:true,fx:R.flatMap((pr,r)=>pr.map(([h,a])=>({d:D[r],h,a,r:r+1})))}]});
    if(me!=null&&Q.includes(me))u35News(C,'Sub-19 '+jrDo(me)+' no Apuramento de Campeão','Os juniores ficaram nos dois primeiros da zona e jogam o Apuramento de Campeão com mais 7 equipas, a duas voltas, a partir de '+calendarFormat.format(D[0]).slice(0,5)+'. Quem acabar em 1.º é campeão nacional de Sub-19.',true);
    return;
  }
  const n=C.fin==='f8'?8:4,S=u35Qual(C,n);if(S.length<n){C.fin=null;const t=u35TabG(C.ph[0].gs[0]);C.ch=t[0]?.id??null;C.f=t[1]?.id??null;return;}
  C.host=calendarDraw(state,'u35h|'+C.c,S.map(x=>x.id))[0];C.q=S.map(x=>x.id);
  const t=C.fin==='f8'?'qf':'sf',d=Math.max(C.fd[0],day+U35_DAY);
  C.kf=u35Pairs(S).map(([a,b])=>({d,h:a.id,a:b.id,t}));
  if(me!=null&&C.q.includes(me)){
    const f=C.kf.find(x=>x.h===me||x.a===me),op=f.h===me?f.a:f.h;
    u35News(C,'Sub-19 '+jrDo(me)+' na fase final','Os juniores estão entre os '+n+' apurados para a fase final '+(C.c in U35_NM?'do '+C.nm:'do campeonato Sub-19')+', em casa '+jrDo(C.host)+' a partir de '+calendarFormat.format(d).slice(0,5)+'. Primeiro jogo: '+(t==='qf'?'quartos de final':'meias-finais')+' frente '+jrAo(op)+'.',true);
  }
}
function u35KoStep(C,day){
  const kf=C.kf,st=C.fin==='f8'?['qf','sf','f']:['sf','f'];
  const last=st.filter(t=>kf.some(f=>f.t===t)).at(-1);if(!last)return;
  const L=kf.filter(f=>f.t===last);if(L.some(f=>f.A==null))return;
  if(last==='f'){const f=L[0];C.ch=f.w;C.f=f.w===f.h?f.a:f.h;return;}
  const nx=st[st.indexOf(last)+1],W=L.map(f=>f.w),d=Math.max(C.fd[st.indexOf(nx)]??0,day+U35_DAY);
  for(let i=0;i+1<W.length;i+=2)kf.push({d,h:W[i],a:W[i+1],t:nx});
}
function u35End(C){
  C.done=1;
  const ids=new Set(C.ph.flatMap(p=>p.gs.flatMap(g=>g.ids)));
  const P=state.players.filter(p=>p.u35?.y===C.y&&p.u35.j>0&&!p.retired&&p.team>=0&&clubs[p.team]&&ids.has(owningClub(p.team)));
  const top=P.slice().sort((a,b)=>b.u35.g-a.u35.g||a.u35.j-b.u35.j||b.rating-a.rating)[0];
  const rev=P.filter(p=>p!==top&&u19AgeIn(p,C.y)<=17&&p.u35.j>=8).sort((a,b)=>(b.rating+b.u35.g*.6)-(a.rating+a.u35.g*.6))[0];
  C.top=top?[top.id,top.name,owningClub(top.team),top.u35.g,top.u35.j]:null;
  C.rev=rev?[rev.id,rev.name,owningClub(rev.team),rev.u35.g,rev.u35.j]:null;
  const lab=C.nm+(C.c in U35_NM?'':' · '+countries[C.c]);
  for(const [p,t] of [[top,'Melhor marcador'],[rev,'Revelação']])if(p)(p.prizes??=[]).push({y:C.y,t:t+' — '+lab});
  const S=state.u35,H=S.h[C.c]??=[];
  if(!H.some(x=>x.y===C.y))H.unshift({y:C.y,ch:C.ch,f:C.f,top:C.top,rev:C.rev});
  const me=u35Me(),fin=C.kf?.find(f=>f.t==='f');
  const how=fin?'ganharam a final '+(fin.w===fin.h?fin.A+'–'+fin.B:fin.B+'–'+fin.A)+(fin.P?' (penáltis '+(fin.w===fin.h?fin.P.join('–'):fin.P[1]+'–'+fin.P[0])+')':fin.et?' no prolongamento':'')+' frente '+jrAo(C.f):
    C.fin==='ap'?'acabaram o Apuramento de Campeão em 1.º, à frente '+jrDo(C.f):'acabaram a liga em 1.º, à frente '+jrDo(C.f);
  const mine=me!=null&&(C.ch===me||C.f===me);
  if(C.ch!=null)u35News(C,club(C.ch)+(C.c===0?' campeão nacional de Sub-19':' vence o '+lab),'Os Sub-19 '+jrDo(C.ch)+' '+how+'.'+(mine&&C.f===me?' Os teus juniores ficam em 2.º lugar.':''),mine,C.ch);
  if(top)u35News(C,top.name+' melhor marcador dos Sub-19','Com '+top.u35.g+' golos em '+top.u35.j+' jogos, '+top.name+' ('+club(owningClub(top.team))+') foi o melhor marcador '+(C.c in U35_NM?'do '+C.nm:'do campeonato Sub-19')+'.'+(rev?' A revelação foi '+rev.name+' ('+club(owningClub(rev.team))+', '+u19AgeIn(rev,C.y)+' anos).':''),me!=null&&owningClub(top.team)===me,owningClub(top.team));
}
function u35Run(C,day){
  if(C.done)return;
  for(const ph of C.ph)for(const g of ph.gs)for(const f of g.fx)if(f.A==null&&f.d<=day){try{u35Play(f,false);}catch(e){console.error(e);}}
  if(C.kf)for(const f of C.kf)if(f.A==null&&f.d<=day){try{u35Play(f,true);}catch(e){console.error(e);}}
  if(!C.made&&C.ph[0].gs.every(g=>g.fx.every(f=>f.A!=null)))u35Final(C,day);
  if(C.kf)u35KoStep(C,day);
  if(C.fin==='ap'&&C.ch==null){const ap=C.ph.find(p=>p.k==='ap');if(ap&&ap.gs[0].fx.every(f=>f.A!=null)){const t=u35TabG(ap.gs[0]);C.ch=t[0].id;C.f=t[1].id;}}
  if(C.ch!=null&&C.ph.every(p=>p.gs.every(g=>g.fx.every(f=>f.A!=null))))u35End(C);
}
function u35Day(day){
  if(!state?.u19?.on)return;
  const S=state.u35??={y:null,c:{},h:{}};S.h??={};
  if(S.y!==state.year){S.y=state.year;S.c={};for(let c=0;c<countries.length;c++){try{const C=u35Make(c);if(C)S.c[c]=C;}catch(e){console.error(e);}}}
  for(const C of Object.values(S.c))try{u35Run(C,day);}catch(e){console.error(e);}
}
moodDay=(prev=>function(day){prev(day);try{u35Day(day);}catch(e){console.error(e);}})(moodDay);
// ---- páginas ----
function u35Cl(id){return crestBadge(id,20)+' '+esc(club(id));}
function u35Games(list,noDate){
  const me=u35Me();
  if(!list.length)return '<p class="fx-empty">Sem jogos.</p>';
  return '<div class="scroll"><table class="fx-table u35-gm"><tbody>'+list.map(f=>'<tr'+(me!=null&&(f.h===me||f.a===me)?' class="mine"':'')+'>'+(noDate?'':'<td class="muted">'+u35Fd(f.d)+'</td>')+
    '<td class="r'+(f.w===f.h&&f.w!=null?' u35-w':'')+'">'+u35Cl(f.h)+'</td><td class="u35-sc">'+(f.A==null?'–':f.A+'–'+f.B)+(f.P?'<small>pen. '+f.P.join('–')+'</small>':f.et?'<small>prol.</small>':'')+'</td>'+
    '<td'+(f.w===f.a&&f.w!=null?' class="u35-w"':'')+'>'+u35Cl(f.a)+'</td></tr>').join('')+'</tbody></table></div>';
}
function u35Zone(C,g,pi){
  if(!g.q)return ()=>'';
  if(C.ph[pi].k==='ap')return i=>i===0?'z-top':'';
  const zs=C.ph[0].gs.filter(x=>x.q).length,Q=C.fin==='f8'||C.fin==='ap'?8:C.fin==='f4'?4:1;
  if(!C.fin)return i=>i===0?'z-top':'';
  const sure=Math.floor(Q/zs),maybe=Q%zs?1:0;
  return i=>i<sure?'z-top':i<sure+maybe?'z-po':'';
}
function u35Leg(C,pi){
  const ph=C.ph[pi];if(!ph.gs.some(g=>g.q))return '';
  const L=ph.k==='ap'?[['#2f9a5d','Campeão nacional']]:!C.fin?[['#2f9a5d','Campeão']]:
    [['#2f9a5d',C.fin==='ap'?'Passa ao Apuramento de Campeão':'Passa à fase final'],...(Math.floor((C.fin==='f4'?4:8)/C.ph[0].gs.filter(g=>g.q).length)<(C.fin==='f4'?4:8)/C.ph[0].gs.filter(g=>g.q).length?[['#b8892c','Pode passar como um dos melhores (pontos por jogo)']]:[])];
  return '<div class="fr87-leg">'+L.map(([c,t])=>'<span><i style="background:'+c+'"></i>'+esc(t)+'</span>').join('')+'</div>';
}
function u35Rounds(g,key){
  const R=Math.max(1,...g.fx.map(f=>f.r));let i=U35.r[key];
  if(!(i>=1&&i<=R)){const pl=g.fx.filter(f=>f.A!=null).map(f=>f.r);i=pl.length?Math.max(...pl):1;}
  const games=g.fx.filter(f=>f.r===i),b=(j,s)=>j>=1&&j<=R?'<button data-u35-r="'+key+'|'+j+'">'+s+'</button>':'<button disabled>'+s+'</button>';
  return '<div class="fx-round-bar inner"><div class="fx-round-nav">'+b(i-1,'‹')+'<strong>Jornada '+i+'<small>'+u35Fd(games[0]?.d)+'</small></strong>'+b(i+1,'›')+'</div></div>'+u35Games(games,true);
}
function u35GroupSec(C,pi,gi,small){
  const g=C.ph[pi].gs[gi],rows=u35TabG(g),R=Math.max(0,...g.fx.map(f=>f.r));
  const head='<header><span>'+esc(g.nm==='Classificação'?C.ph[pi].nm:g.nm)+'</span><small>'+g.ids.length+' equipas · '+R+' jornadas</small></header>';
  return '<section class="fx-month">'+head+fxTable(rows,{full:!small,zones:u35Zone(C,g,pi)})+(small?'':u35Leg(C,pi))+'</section>';
}
function u35Opts(C){
  const o=[];
  C.ph.forEach((ph,pi)=>{
    if(ph.k==='ap'){o.push({v:'fin',t:ph.nm});return;}
    if(ph.gs.length>1){o.push({v:'a:'+pi,t:'Todas as zonas',g:ph.nm});ph.gs.forEach((g,gi)=>o.push({v:'g:'+pi+':'+gi,t:g.nm,g:ph.nm}));}
    else o.push({v:'g:'+pi+':0',t:ph.nm});
  });
  if(C.fin&&!o.some(x=>x.v==='fin'))o.splice(C.ph[0].gs.length>1?C.ph[0].gs.length+1:1,0,{v:'fin',t:C.fin==='ap'?'Apuramento de Campeão':C.fin==='f8'?'Fase final (8 equipas)':'Final Four'});
  return o;
}
function u35Def(C){
  if(C.kf||C.ph.some(p=>p.k==='ap'))return 'fin';
  const me=u35Me();
  for(let pi=0;pi<C.ph.length;pi++){const gi=C.ph[pi].gs.findIndex(g=>g.ids.includes(me));if(gi>=0)return 'g:'+pi+':'+gi;}
  return C.ph[0].gs.length>1?'a:0':'g:0:0';
}
function u35Body(C,sel){
  const key=C.c+'|'+C.y+'|'+sel;
  if(sel.startsWith('a:')){
    const pi=Number(sel.slice(2));
    return '<div class="u35-g">'+C.ph[pi].gs.map((_,gi)=>u35GroupSec(C,pi,gi,true)).join('')+'</div>'+u35Leg(C,pi);
  }
  if(sel.startsWith('g:')){
    const [pi,gi]=sel.slice(2).split(':').map(Number),g=C.ph[pi]?.gs[gi];if(!g)return '';
    return '<div class="comp-grid">'+u35GroupSec(C,pi,gi,false)+'<section class="fx-month"><header><span>Jornadas</span><small>Jogos simulados ao domingo</small></header>'+u35Rounds(g,key)+'</section></div>';
  }
  // fase final
  const ap=C.ph.findIndex(p=>p.k==='ap');
  if(ap>=0)return u35Body(C,'g:'+ap+':0');
  const fd=d=>calendarFormat.format(d).slice(0,5);
  if(!C.kf){
    const what=C.fin==='ap'?'Apuramento de Campeão: os 2 primeiros de cada zona, a duas voltas, de '+fd(C.fd[0])+' a '+fd(C.fd.at(-1))+'.':
      (C.fin==='f8'?'Fase final a 8: quartos ('+fd(C.fd[0])+'), meias-finais ('+fd(C.fd[1])+') e final ('+fd(C.fd[2])+')':'Final Four: meias-finais ('+fd(C.fd[0])+') e final ('+fd(C.fd[1])+')')+', em casa de um dos apurados.';
    return '<section class="fx-month"><header><span>'+esc(C.fin==='ap'?'Apuramento de Campeão':C.fin==='f8'?'Fase final':'Final Four')+'</span></header><div class="fr89-wait"><b>Por jogar</b><p>'+esc(what)+' Fica definida quando acabar a 1.ª fase.</p></div></section>';
  }
  const st=C.fin==='f8'?[['qf','Quartos de final'],['sf','Meias-finais'],['f','Final']]:[['sf','Meias-finais'],['f','Final']];
  return '<section class="fx-month"><header><span>Fase final</span><small>Sede: '+esc(club(C.host))+' · campo neutro · jogo único com prolongamento e penáltis</small></header></section>'+
    '<div class="u35-g">'+st.map(([t,nm],i)=>{const L=C.kf.filter(f=>f.t===t);
      return '<section class="fx-month"><header><span>'+nm+'</span><small>'+fd(L[0]?.d??C.fd[i])+'</small></header>'+(L.length?u35Games(L):'<div class="fr89-wait"><b>Por jogar</b><p>'+fd(C.fd[i])+'</p></div>')+'</section>';}).join('')+'</div>';
}
function u35Fr(C){
  const T=state.today,fd=d=>calendarFormat.format(d).slice(0,5),FD=d=>FR87_DF.format(d);
  const span=fx=>{const d=fx.map(f=>f.d);return [Math.min(...d),Math.max(...d)];};
  const box=(v,name,sp,sub,wide)=>{
    const st=sp[1]<T?'done':sp[0]<=T&&T<=sp[1]?'cur':'';
    return {v,name,sp,sub,wide,st};
  };
  const main=[],other=[];
  C.ph.forEach((ph,pi)=>{
    if(ph.k==='ap')return;
    const all=ph.gs.flatMap(g=>g.fx),R=Math.max(...ph.gs.map(g=>Math.max(0,...g.fx.map(f=>f.r))));
    const b=box(ph.gs.length>1?'a:'+pi:'g:'+pi+':0',ph.nm,span(all),[fd(span(all)[0])+' – '+fd(span(all)[1])+' · '+R+' jornadas',ph.gs.length>1?ph.gs.length+' zonas':ph.gs[0].ids.length+' equipas'],true);
    (pi===0?main:other).push(b);
  });
  if(C.fin==='ap'){const ap=C.ph.find(p=>p.k==='ap'),sp=ap?span(ap.gs[0].fx):[C.fd[0],C.fd.at(-1)];main.push(box('fin','Apuramento de Campeão',sp,[fd(sp[0])+' – '+fd(sp[1]),'8 equipas · 14 jornadas'],true));}
  else if(C.fin){
    const st=C.fin==='f8'?['Quartos de final','Meias-finais','Final']:['Meias-finais','Final'];
    st.forEach((nm,i)=>{const t=C.kf?.find(f=>f.t===['qf','sf','f'][C.fin==='f8'?i:i+1])?.d??C.fd[i];main.push(box('fin',nm,[t,t],[fd(t),'jogo único']));});
  }
  if(!main.some(b=>b.st==='cur')){const nx=main.find(b=>b.sp[0]>T);if(nx)nx.st='cur';}
  const btn=b=>'<button type="button" class="fr87-ph'+(b.wide?' wide':'')+(b.st?' '+b.st:'')+'" data-u35-ph="'+b.v+'">'+esc(b.name)+b.sub.filter(Boolean).map(t=>'<small>'+esc(t)+'</small>').join('')+'</button>';
  const row=(lab,bs)=>bs.length?'<div class="fr87-row"><span class="fr87-lab">'+lab+'</span><div class="fr87-chain">'+bs.map(btn).join('<span class="fr87-arr"></span>')+'</div></div>':'';
  const all=[...C.ph.flatMap(p=>p.gs.flatMap(g=>g.fx)),...(C.kf??[])].map(f=>f.d).concat(C.fd),a=Math.min(...all),z=Math.max(...all);
  const blk=(t,lines,w)=>{lines=lines.filter(Boolean);return lines.length?'<div class="fr87-b'+(w?' w2':'')+'"><h4>'+t+'</h4>'+lines.map(l=>'<p>'+l+'</p>').join('')+'</div>':'';};
  const P0=C.ph[0],qz=P0.gs.filter(g=>g.q).length,n=new Set(C.ph.flatMap(p=>p.gs.flatMap(g=>g.ids))).size,nq=P0.gs.reduce((s,g)=>s+g.ids.length,0);
  const est=[];
  if(C.c===0)est.push(nq+' equipas na 1.ª fase, em '+P0.gs.length+' zonas por proximidade, a duas voltas. Os 2 primeiros de cada zona passam ao Apuramento de Campeão (8 equipas, a duas voltas); o 1.º é campeão nacional.','Os outros clubes jogam os campeonatos distritais, sem apuramento.');
  else if(C.c===2)est.push('Uma liga por província, a duas voltas: San Juan (Primera e Ascenso), Mendoza e Buenos Aires. Passam à Final Four os vencedores'+(qz<4?' e o melhor 2.º (pontos por jogo)':'')+'; o Ascenso de San Juan não dá apuramento.');
  else if(C.fin==='f8')est.push(nq+' equipas em '+P0.gs.length+' zonas por proximidade, a duas voltas. Passam à fase final '+(8%qz?(Math.floor(8/qz)>1?'os '+Math.floor(8/qz)+' primeiros de cada zona':'os vencedores das '+qz+' zonas')+' e os '+(8%qz)+' melhores '+['segundos','terceiros','quartos'][Math.floor(8/qz)-1]+' (pontos por jogo)':'os '+(8/qz)+' primeiros de cada zona')+'.','Fase final a 8 em 3 dias, de sexta a domingo, em casa de um dos apurados: quartos de final, meias-finais e final.');
  else if(C.fin==='f4')est.push(nq+' equipas '+(P0.gs.length>1?'em '+P0.gs.length+' zonas por proximidade':'num só grupo')+', a duas voltas. Passam à Final Four '+(P0.gs.length>1?'os '+Math.floor(4/qz)+' primeiros de cada zona':'os 4 primeiros')+'.','Final Four num fim de semana, em casa de um dos apurados: meias-finais ao sábado (1.º contra 4.º, 2.º contra 3.º) e final ao domingo.');
  else est.push(nq+' equipas num só grupo, a duas voltas. O 1.º é campeão.');
  const games=C.ph.reduce((s,p)=>s+p.gs.reduce((x,g)=>x+g.fx.length,0),0)+(C.fin==='ap'&&!C.ph.some(p=>p.k==='ap')?56:0)+(C.fin==='f8'?7:C.fin==='f4'?3:0);
  const rules='<div class="fr87-rules">'+
    blk('Estrutura',est.map(esc),true)+
    blk('Datas',['Jogos ao domingo, de outubro a junho, sem jogos entre 20/12 e 03/01.',Number.isFinite(a)?'Época '+C.y+'/'+String(C.y+1).slice(-2)+': '+FD(a)+' a '+FD(z)+'.':''])+
    blk('Pontos',['Vitória – 3','Empate – 1','Derrota – 0'])+
    blk('Número de equipas',[String(n)])+
    blk('Jogos',[games+' jogos'])+
    blk('Critérios de desempate',tb617Lines(tb617Set(C.c)))+
    (C.fin&&C.fin!=='ap'?blk('Eliminatórias',['Jogo único em campo neutro. Empatado: prolongamento e, se continuar empatado, penáltis.']):'')+
    blk('Jogadores',['Só os juniores do clube (até 18 anos no ano em que a época começa). Quem é chamado à equipa A nesse fim de semana não joga.','Os jogos não se jogam ao vivo: resultado, marcadores e jogos de cada júnior. Quem joga evolui um pouco mais depressa.'],true)+
    blk('Prémios',['Melhor marcador e Revelação (até 17 anos), no fim da competição. Ficam no perfil do jogador.'])+
    '</div>';
  const dates=Number.isFinite(a)?'<div class="fr87-dates"><div><small>Data de início</small><b>'+FD(a)+'</b></div><div><small>Data de fim</small><b>'+FD(z)+'</b></div></div>':'';
  return '<section class="fx-month fr87"><header><span>Fases da competição</span></header><div class="fr87-flow">'+row('Competição',main)+row(C.c===0?'Distritais':'Outras',other)+'</div>'+dates+'</section>'+
    '<section class="fx-month fr87"><header><span>Regras · '+esc(C.nm)+'</span></header>'+rules+'</section>';
}
function u35Hist(c,C){
  const H=(state.u35?.h?.[c]??[]).slice().sort((a,b)=>b.y-a.y);
  const pl=x=>x?esc(x[1])+' <span class="muted">('+esc(club(x[2]))+(x[3]!=null?', '+x[3]+' golos':'')+')</span>':'—';
  return '<section class="fx-month"><header><span>Histórico · '+esc(C?.nm??u35Name(c))+'</span><small>'+H.length+(H.length===1?' edição':' edições')+' no jogo</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>🏆 Campeão</th><th>🥈 2.º</th><th>Melhor marcador</th><th>Revelação</th></tr></thead><tbody>'+
    (H.length?H.map(x=>'<tr><td><b>'+x.y+'/'+String(x.y+1).slice(-2)+'</b></td><td>'+(x.ch!=null?u35Cl(x.ch):'—')+'</td><td>'+(x.f!=null?u35Cl(x.f):'—')+'</td><td>'+pl(x.top)+'</td><td>'+(x.rev?esc(x.rev[1])+' <span class="muted">('+esc(club(x.rev[2]))+')</span>':'—')+'</td></tr>').join(''):
      '<tr><td colspan="5" class="muted">Ainda sem edições acabadas.</td></tr>')+'</tbody></table></div></section>';
}
function u35View(){
  const S=state.u35,cs=Object.keys(S?.c??{}).map(Number).sort((a,b)=>a-b);
  if(U35.c==null||!S?.c?.[U35.c]){const mc=clubs[u35Me()]?.country;U35.c=cs.includes(mc)?mc:cs[0]??null;}
  if(U35.c==null)return '<div class="fx-page">'+compHero('Sub-19','Formação · Competições Sub-19')+'<p class="fx-empty">As competições Sub-19 começam quando os clubes tiverem plantéis de juniores (na próxima época, numa carreira já começada).</p></div>';
  const c=U35.c,C=S.c[c];
  if(!['comp','fr','hist'].includes(compView))compView='comp';
  const v=compView;
  const sw='<div class="fx-switch comp-switch" data-fr87="1">'+[['comp','Jogos e resultados'],['fr','Fases e regras'],['hist','Histórico']].map(([x,t])=>'<button data-comp-view="'+x+'"'+(x===v?' class="on"':'')+'>'+t+'</button>').join('')+'</div>';
  const champ=C.ch!=null&&C.done?'<div class="comp-champ">'+crestBadge(C.ch,26)+'<span>Campeão · <strong>'+esc(club(C.ch))+'</strong></span></div>':'';
  const hero=compHero(C.nm,'Sub-19 · '+countries[c]+' · Época '+C.y+'/'+String(C.y+1).slice(-2),'',champ);
  const cSel='<b>País</b><select id="u35Country" aria-label="País">'+cs.map(x=>'<option value="'+x+'"'+(x===c?' selected':'')+'>'+esc(countries[x])+'</option>').join('')+'</select>';
  if(v==='hist')return '<div class="fx-page">'+sw+hero+'<div class="fr87-bar">'+cSel+'</div>'+u35Hist(c,C)+'</div>';
  if(v==='fr')return '<div class="fx-page">'+sw+hero+'<div class="fr87-bar">'+cSel+'</div>'+u35Fr(C)+'</div>';
  const opts=u35Opts(C);let sel=U35.sel[c];if(!opts.some(o=>o.v===sel))sel=u35Def(C);if(!opts.some(o=>o.v===sel))sel=opts[0].v;
  let og='',sh='';
  for(const o of opts){
    if((o.g??'')!==og){if(og)sh+='</optgroup>';if(o.g)sh+='<optgroup label="'+esc(o.g)+'">';og=o.g??'';}
    sh+='<option value="'+o.v+'"'+(o.v===sel?' selected':'')+'>'+esc(o.t)+'</option>';
  }
  if(og)sh+='</optgroup>';
  const bar='<div class="fr87-bar">'+cSel+'<b>Fases</b><select id="u35Phase" aria-label="Fases">'+sh+'</select></div>';
  return '<div class="fx-page">'+sw+hero+bar+u35Body(C,sel)+'</div>';
}
// caixa no Plantel › Sub-19
function u35Of(main){const c=clubs[main]?.country,C=state.u35?.c?.[c];return C&&C.ph.some(p=>p.gs.some(g=>g.ids.includes(main)))?C:null;}
function u35Box(main){
  const C=u35Of(main);
  if(!C)return '<section class="fx-month u35-box"><header><span>Competição Sub-19</span></header><p class="u35-ln muted">'+(state.u35?.c?'O clube não joga nenhuma competição Sub-19 esta época.':'As competições Sub-19 começam na próxima época.')+'</p></section>';
  let pi=-1,gi=-1;for(let i=C.ph.length-1;i>=0&&pi<0;i--){const j=C.ph[i].gs.findIndex(g=>g.ids.includes(main));if(j>=0){pi=i;gi=j;}}
  const g=C.ph[pi].gs[gi],rows=u35TabG(g),pos=rows.findIndex(r=>r.id===main),R=Math.max(...g.fx.map(f=>f.r)),J=Math.max(0,...g.fx.filter(f=>f.A!=null).map(f=>f.r));
  const all=[...C.ph.flatMap(p=>p.gs.flatMap(x=>x.fx)),...(C.kf??[])].filter(f=>f.h===main||f.a===main);
  const nx=all.filter(f=>f.A==null).sort((a,b)=>a.d-b.d)[0],ls=all.filter(f=>f.A!=null).sort((a,b)=>b.d-a.d)[0];
  const res=f=>{const my=f.h===main?f.A:f.B,op=f.h===main?f.B:f.A,w=f.w!=null?f.w===main:my>op;return (f.w!=null||my!==op?(w?'Vitória ':'Derrota '):'Empate ')+f.A+'–'+f.B+(f.P?' (pen.)':'')+' · '+esc(club(f.h))+' – '+esc(club(f.a));};
  const st=C.done?(C.ch===main?'Campeão':C.f===main?'2.º lugar':''):'';
  return '<section class="fx-month u35-box"><header><span>'+esc(C.nm)+'</span><small>'+esc((g.nm==='Classificação'?C.ph[pi].nm:g.nm)+' · J'+J+' de '+R)+'</small></header><div class="u35-in"><div>'+
    fxTable(rows.slice(0,4),{full:false,zones:u35Zone(C,g,pi)})+'</div><div>'+
    (pos>=4?'<p class="u35-ln">'+esc(club(main))+': '+(pos+1)+'.º com '+rows[pos].p+' pontos.</p>':'')+
    (st?'<p class="u35-ln"><b>'+st+'</b></p>':'')+
    (ls?'<p class="u35-ln"><span class="muted">Último jogo:</span> '+res(ls)+'</p>':'')+
    (nx?'<p class="u35-ln"><span class="muted">Próximo jogo:</span> '+u35Fd(nx.d)+' · '+esc(club(nx.h))+' – '+esc(club(nx.a))+' (simulado)</p>':'')+
    '<div class="actions"><button data-u35="'+C.c+'">Ver competição ›</button></div></div></div></section>';
}
u19Page=(prev=>function(){
  let h=prev();
  try{
    if(!h.includes('u19-table')&&!h.includes('u19-side'))return h;
    const byId=new Map(state.players.filter(p=>p.u19&&p.team===state.team).map(p=>[String(p.id),p]));
    h=h.replace('<th>Jogos</th><th>Golos</th>','<th>Jogos Sub-19</th><th>Golos</th><th>Jogos A</th>');
    h=h.replace(/(data-player="(\d+)"[\s\S]*?)<\/td><td>(\d+)<\/td><td>(\d+)<\/td><td><span class="u19-st/g,(m,a,id,gp)=>{
      const p=byId.get(id),u=p?.u35?.y===state.year?p.u35:{j:0,g:0};
      return a+'</td><td>'+u.j+'</td><td>'+u.g+'</td><td>'+gp+'</td><td><span class="u19-st';
    });
    h=h.replace(/<div class="u19-grid">([\s\S]*?<\/section>)<div class="u19-side">/,(m,a)=>'<div class="u19-grid"><div class="u35-main">'+a+u35Box(state.team)+'</div><div class="u19-side">');
  }catch(e){console.error(e);}
  return h;
})(u19Page);
// menu Países › país › Formação
headerNavHtml=(prev=>function(){
  let h=prev();
  try{
    const S=state?.u35;if(!S?.c)return h;
    for(const c of Object.keys(S.c).map(Number)){
      const i=h.indexOf('<span>'+esc(countries[c])+'</span><div class="cc-sub">');if(i<0)continue;
      const j=h.indexOf('</div></div>',i);if(j<0)continue;
      h=h.slice(0,j)+'<span class="cn-sub">Formação</span><button data-u35="'+c+'">'+esc(S.c[c].nm)+'</button>'+h.slice(j);
    }
  }catch(e){console.error(e);}
  return h;
})(headerNavHtml);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-u35],[data-u35-ph],[data-u35-r]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  try{
    if(b.dataset.u35!==undefined){
      U35.c=Number(b.dataset.u35);for(const o of document.querySelectorAll('.cn-item[open]'))o.open=false;
      try{if(typeof NT23!=='undefined')NT23.on=false;}catch{}
      tab='Sub-19';playerPageId=null;try{coachPageId=null;}catch{}prematchOpen=false;compView='comp';render();document.querySelector('.app-content')?.scrollTo?.(0,0);return;
    }
    if(b.dataset.u35Ph!==undefined){U35.sel[U35.c]=b.dataset.u35Ph;compView='comp';render();return;}
    if(b.dataset.u35R){const k=b.dataset.u35R,i=k.lastIndexOf('|');U35.r[k.slice(0,i)]=Number(k.slice(i+1));render();}
  }catch(err){console.error(err);}
},true);
document.addEventListener('change',e=>{
  const t=e.target;if(t?.id!=='u35Country'&&t?.id!=='u35Phase')return;
  e.stopPropagation();
  try{if(t.id==='u35Country')U35.c=Number(t.value);else U35.sel[U35.c]=t.value;render();}catch(err){console.error(err);}
},true);
"""

CSS = r"""
#app .u35-gm td{padding:4px 8px}
#app .u35-gm td.r{text-align:right}
#app .u35-gm td.u35-w{font-weight:700}
#app .u35-sc{text-align:center;font-weight:800;white-space:nowrap;width:74px}
#app .u35-sc small{display:block;font-weight:400;color:#8a93a6;font-size:.72rem}
#app .u35-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px;align-items:start}
#app .u35-main{display:flex;flex-direction:column;gap:12px;min-width:0}
#app .u35-box .u35-in{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px;align-items:start}
#app .u35-box .u35-ln{margin:6px 14px;font-size:.92rem}
#app .u35-box .actions{padding:4px 14px 12px}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.35 · competições Sub-19")
