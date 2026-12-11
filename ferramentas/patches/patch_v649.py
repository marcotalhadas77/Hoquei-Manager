"""V6.49 · Sorteios ao vivo (prévia aprovada `versoes/previa_sorteio_ao_vivo.html`, «1A, 2A»; imagens do FM24):
- no dia de cada sorteio em que entra o teu clube (ou a seleção que orientas) chega a notícia
  «Sorteio … realiza-se hoje» com a prova, a fase, a sede, o detentor, os favoritos e uma sondagem aos adeptos,
  e os botões «Ver sorteio» / «Passar sorteio»; fica «Deve responder» e bloqueia o «Avançar dia» (1A);
- «Ver sorteio» abre o sorteio em ecrã inteiro com a imagem do utilizador (`base/sorteio/palco.webp`):
  apresentadora com o nome do país do sorteio, potes que acendem, bola, cartão com o emblema, grupos/jogos à direita,
  velocidade, «Até à minha equipa», «Avançar até ao fim», «Visão geral» e reações dos adeptos;
- a notícia com o quadro do sorteio (a que já existia) fica guardada e só chega depois de veres ou passares o sorteio;
- só os sorteios em que está o teu clube ou a tua seleção (2A);
- o ecrã mostra o sorteio que o jogo fez nesse dia (ver ou passar dá o mesmo resultado);
- seleções: os grupos do Mundial, do Intercontinental e do Torneio de Montreux deixam de ser em serpentina e passam a
  sorteio com potes (dois de cada pote, um para cada grupo), com a semente da carreira."""
import sys
import base64
import pathlib

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
ROOT = pathlib.Path(__file__).resolve().parents[2]


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


palco = "data:image/webp;base64," + base64.b64encode((ROOT / "base" / "sorteio" / "palco.webp").read_bytes()).decode()

JS = r"""
// ===== V6.49 · Sorteios ao vivo: notícia no dia do sorteio e sorteio em ecrã inteiro =====
const SV49_IMG='__PALCO__';
const SV49_HOSTS={'Portugal':'Sofia Almeida','Espanha':'Marta Cabrera','Itália':'Giulia Ferraro','França':'Camille Lefèvre','Alemanha':'Lena Hoffmann',
  'Suíça':'Nina Keller','Inglaterra':'Charlotte Hughes','Argentina':'Florencia Ibarra','Chile':'Javiera Rojas','Colômbia':'Daniela Restrepo',
  'México':'Mariana Villalobos','Brasil':'Juliana Moreira','Estados Unidos':'Emily Carter','Japão':'Yui Nakamura','Angola':'Edna Cardoso',
  'Moçambique':'Neide Sitoe','Andorra':'Laia Puig','Áustria':'Anna Gruber','Egito':'Nour Hassan','África do Sul':'Lerato Mokoena',
  'Austrália':'Chloe Mitchell','Paraguai':'Lucía Benítez','Uruguai':'Valentina Pereyra','Países Baixos':'Sanne de Vries','Bélgica':'Lotte Peeters'};
const SV49_ITK={enc:'Inglaterra',stc:'Suíça',cdf:'França',dpk:'Alemanha',wtr:null};
const SV49_LOW=new Set(['cdf','dpk','stc']);
const SV49_NTK=new Set(['wm','ic','mon']);
const SV49_POT=[{x:15.1,y:60.6,c:82.5},{x:35.9,y:63.8,c:85.5},{x:59.8,y:66.4,c:88.5},{x:83.4,y:68,c:91}];
const SV49_HANDS={x:51.3,y:31.9};
let SV49=null;
function sv49S(){const S=state.sv49??={s:[],a:{},h:{}};S.s??=[];S.a??={};S.h??={};return S;}
function sv49Nat(t){return typeof t==='string';}
function sv49Nm(t){return sv49Nat(t)?t:club(t);}
function sv49Crest(t,sz){
  if(sv49Nat(t)){if(typeof NT92_MHC!=='undefined'&&t===NT92_MHC&&clubs[NT92_MHCID])return crestBadge(NT92_MHCID,sz);
    return '<span class="sv49-fl" style="width:'+sz+'px;height:'+Math.round(sz*.67)+'px">'+flagIcon(t)+'</span>';}
  return crestBadge(t,sz);
}
function sv49Str(t){try{return sv49Nat(t)?nt92Str(t):squadStrength(t);}catch{return 50;}}
function sv49Ctry(t){return sv49Nat(t)?t:(countries[clubs[t]?.country]??'');}
function sv49O(t,cap){if(sv49Nat(t))return t;try{return jrO(t,cap);}catch{return club(t);}}
function sv49Do(t){if(sv49Nat(t))return 'de '+t;try{return jrDo(t);}catch{return 'do '+club(t);}}
function sv49Hash(s){let h=2166136261;for(const c of String(s))h=Math.imul(h^c.charCodeAt(0),16777619);return h>>>0;}
function sv49Dd(t){return t==null?'':calendarFormat.format(t).slice(0,5);}
function sv49Day(f){if(!f)return null;try{const d=ld53Day(f);if(d!=null)return d;}catch{}try{const d=fixtureDay(f);return Number.isFinite(d)?d:null;}catch{return null;}}
function sv49Da(lab){return /^(Taça|Copa|Coppa|Coupe|Supertaça|Supercopa|Elite Cup|WSE Champions|WSE Cup|DRIV|Liga)/.test(lab)?'da '+lab:'do '+lab;}
function sv49De(ph){const s=String(ph??'');const l=/^\d/.test(s)?s:s.replace(/^./,c=>c.toLowerCase());if(/^(quartos|oitavos|\d+ avos)/i.test(s))return 'dos '+l;if(/^meias/i.test(s))return 'das '+l;return 'da '+l;}
function sv49Rot(T,key){const C=[...new Set(T.map(sv49Ctry).filter(Boolean))].sort();return C.length?C[sv49Hash(key)%C.length]:'';}
// ---- todos os sorteios da época (com ou sem o teu clube) ----
function sv49All(){
  const y=state.year,L=[];
  try{const pc=state.portugueseCup;if(pc?.schedule){const by=new Map();for(const f of pc.schedule){if(!f?.stage)continue;if(!by.has(f.stage))by.set(f.stage,[]);by.get(f.stage).push(f);}
    for(const [st,F] of by)if(F.length>=2)L.push({key:'pc|'+y+'|'+st,src:'pc',st,F});}}catch(e){console.error(e);}
  try{for(const cup of state.openingCups??[]){const F=cup?.schedule??[];if(F.length<2)continue;const d0=Math.min(...F.map(f=>f.openingDay??99));const F0=F.filter(f=>(f.openingDay??99)===d0);
    if(F0.length>=2)L.push({key:'op|'+y+'|'+cup.label,src:'op',cup,F:F0});}}catch(e){console.error(e);}
  try{const c=state.spanishCup;if(c?.entrants?.length>=8){const F=(c.schedule??[]).filter(f=>f.stage===spanishCup.stages[0]);if(F.length>=2)L.push({key:'esp|'+y,src:'esp',cup:c,F});}}catch(e){console.error(e);}
  try{for(const k of Object.keys(SV49_ITK)){const o=state.it59?.[k];if(!o||o.y!==y||o.none||!Array.isArray(o.st))continue;
    o.st.forEach((ser,st)=>{if(Array.isArray(ser)&&ser.length>=2)L.push({key:'it|'+k+'|'+y+'|'+st,src:'it',k,st,o});});}}catch(e){console.error(e);}
  try{const A=state.it59?.mwa,B=state.it59?.mwb;if(A?.y===y&&B?.y===y&&A.teams?.length&&B.teams?.length)L.push({key:'mw|'+y,src:'ml',ks:['mwa','mwb']});}catch(e){console.error(e);}
  try{const ks=['pa1','pa2','pa3','pa4','pa5','pa6'].filter(k=>state.it59?.[k]?.y===y&&state.it59[k].teams?.length);if(ks.length>=2)L.push({key:'pan|'+y,src:'ml',ks});}catch(e){console.error(e);}
  try{const C=state.clubCups?.[0];if(C?.v79&&C.entrants?.length>=4&&C.schedule?.some(f=>/^Fase de liga/.test(f.stage??'')))L.push({key:'cl|'+y,src:'cl',cup:C});}catch(e){console.error(e);}
  try{const C=state.clubCups?.[1];if(C?.v79&&C.schedule)for(const b of ['Oitavos de final','Quartos de final','Meias-finais']){const F=C.schedule.filter(f=>f.stage===b+' · 1.ª mão'||f.stage===b);
    if(F.length>=2)L.push({key:'wc|'+y+'|'+b,src:'wc',cup:C,b,F});}}catch(e){console.error(e);}
  try{for(const E of Object.values(state.nt92?.e??{}))if(E&&SV49_NTK.has(E.k)&&Array.isArray(E.G)&&E.G.length>1)L.push({key:'nt|'+E.k+'|'+E.y,src:'nt',E});}catch(e){console.error(e);}
  return L;
}
function sv49Teams(x){
  if(x.F)return x.F.flatMap(f=>[f.home,f.away]);
  if(x.src==='it')return x.o.st[x.st].flatMap(s=>[s.a,s.b]);
  if(x.src==='ml')return x.ks.flatMap(k=>state.it59[k].teams);
  if(x.src==='cl')return x.cup.entrants.slice();
  if(x.src==='nt')return x.E.G.flat();
  return [];
}
function sv49Me(x){
  if(x.src==='nt'){let c=null;try{c=nt21C();}catch{}return c&&x.E.G.flat().includes(c)?c:null;}
  if(!state||state.unemployed||!clubs[state.team])return null;
  return sv49Teams(x).includes(state.team)?state.team:null;
}
// ---- descrição do sorteio (guardada com a notícia) ----
function sv49Pair(h,a,o){return {h,a,f1:h,f2:a,p1:0,p2:0,legs:1,bo:0,neutral:false,rev:false,...o};}
function sv49Desc(x){
  const me=sv49Me(x);
  const D={key:x.key,src:x.src,me,nat:x.src==='nt',kind:'p',pots:[],G:null,GN:null,P:null,LG:null,lab:'',ph:'',ctry:'',where:'',fed:'',venue:'',day:null,rule:'',hl:null};
  const fin=()=>{
    if(D.P)for(const m of D.P){if(m.rev){m.f1=m.a;m.f2=m.h;}}
    return D;
  };
  if(x.src==='pc'){
    let F=x.F;const reg=/^Fase regional/.test(x.st);
    if(reg){const mf=F.find(f=>f.home===me||f.away===me);if(mf)F=F.filter(f=>f.region===mf.region);}
    const neutral=!!F[0].neutral,nat=!reg&&!neutral;
    D.P=F.map(f=>sv49Pair(f.home,f.away,{neutral,rev:nat&&d44Div(f.home)>d44Div(f.away)}));
    D.pots=[F.flatMap(f=>[f.home,f.away])];
    D.lab='Taça de Portugal';D.hl='Taça de Portugal';
    const p=x.st.split(' · ');D.ph=reg?(p.slice(2).join(' · ')+' da fase regional ('+p[1]+')'):x.st;
    D.ctry='Portugal';D.fed=NT607_FED?.Portugal??'';
    D.rule=neutral?'Final Four em campo neutro.':reg?'Num só jogo, em casa da primeira equipa sorteada.':'Num só jogo, em casa da primeira equipa sorteada, a não ser que a outra seja de uma divisão mais baixa: nesse caso é ela que recebe.';
    const mf=F.find(f=>f.home===me||f.away===me);D.day=sv49Day(mf);
    return fin();
  }
  if(x.src==='op'||x.src==='esp'){
    const cup=x.cup,two=x.src==='esp'||cup.label==='Supertaça de Espanha';
    D.P=x.F.map(f=>sv49Pair(f.home,f.away,{neutral:true,p2:two?1:0}));
    D.pots=two?[D.P.map(m=>m.h),D.P.map(m=>m.a)]:[x.F.flatMap(f=>[f.home,f.away])];
    D.lab=cup.label;D.hl=cup.label;D.ph=x.F[0].stage;
    D.ctry=cup.label==='Elite Cup'||cup.label==='Supertaça António Livramento'?'Portugal':'Espanha';D.fed=NT607_FED?.[D.ctry]??'';
    let v=null;try{v=x.src==='esp'?(cup.host!=null?clubArenas.get(cup.host)?.name:null):openingVenue(cup)?.name;}catch{}
    D.venue=v??'';
    D.rule=(x.src==='esp'?'Os quatro primeiros da primeira volta da OK Liga são cabeças de série e não se defrontam nos quartos de final. ':two?'Os dois cabeças de série ficam em meias-finais diferentes. ':'')+'Jogos em campo neutro'+(v?', no '+v:'')+'.';
    const mf=x.F.find(f=>f.home===me||f.away===me);D.day=sv49Day(mf);
    return fin();
  }
  if(x.src==='it'){
    const k=x.k,o=x.o,st=x.st,sp=IT59_S[k]?.[st]??{},ser=o.st[st];
    const legs=sp.t==='agg'?2:1,neutral=!!sp.neutral,low=SV49_LOW.has(k);
    D.P=ser.map(s=>{const top=(sp.t==='one'&&!neutral)?1:(sp.H?.[0]??1);const h=top?s.a:s.b,a=top?s.b:s.a;
      return sv49Pair(h,a,{legs,bo:sp.t==='bo'?(sp.H?.length??3):0,neutral,rev:low&&!neutral&&d44Div(h)>d44Div(a)});});
    D.pots=[ser.flatMap(s=>[s.a,s.b])];
    D.lab=d44Base(IT59_LBL[k]);D.hl=IT59_LBL[k];D.ph=sp.name??'';
    D.ctry=SV49_ITK[k]??sv49Rot(sv49Teams(x),x.key);D.fed=NT607_FED?.[D.ctry]??'';
    if(neutral){let h=null;try{h=o.host;}catch{}if(h!=null&&clubs[h])D.venue=clubArenas.get(h)?.name??'';}
    D.rule=neutral?'Em campo neutro'+(D.venue?', no '+D.venue:'')+'.':
      sp.t==='bo'?'À melhor de '+(sp.H?.length??3)+' jogos.':
      legs===2?'A duas mãos'+(low?'; a 1.ª mão joga-se em casa da equipa da divisão mais baixa.':'.'):
      'Num só jogo, em casa da '+(low?'equipa da divisão mais baixa (se forem da mesma divisão, da primeira sorteada).':'primeira equipa sorteada.');
    const ms=ser.find(s=>s.a===me||s.b===me);if(ms){try{const f=it59Next(k,ms);D.day=f?it59FixDay(f):null;}catch{}}
    return fin();
  }
  if(x.src==='ml'||x.src==='nt'){
    D.kind='g';
    if(x.src==='ml'){D.G=x.ks.map(k=>state.it59[k].teams.slice());D.GN=x.ks.map((k,i)=>String(IT59_LBL[k]??'').split(' · ')[1]||'Grupo '+String.fromCharCode(65+i));
      D.lab=d44Base(IT59_LBL[x.ks[0]]);D.hl=D.lab;D.ph='Fase de grupos';
      let host=null;try{host=x.key.startsWith('mw')?state.mw82?.host:state.am80?.pan?.host;}catch{}
      if(host!=null&&clubs[host]){D.ctry=countries[clubs[host].country]??'';D.where=travelLocations.get(host)?.city??'';D.venue=clubArenas.get(host)?.name??'';}
      else D.ctry=sv49Rot(sv49Teams(x),x.key);
      D.rule='Os clubes do mesmo pote ficam em grupos diferentes.';
      try{D.day=d44ItDates(x.ks[0],state.it59[x.ks[0]])[0]?.a??null;}catch{}}
    else{const E=x.E;D.G=E.G.map(g=>g.slice());D.GN=D.G.map((g,i)=>'Grupo '+String.fromCharCode(65+i));
      D.lab=NT92_C[E.k].n+' '+E.y;D.hl=E.k;D.ph='Fase de grupos';D.ctry=E.host??'';D.where=E.venue??'';D.day=E.d0??null;
      D.rule='As seleções do mesmo pote ficam em grupos diferentes. Os dois primeiros de cada grupo seguem para a fase seguinte.';}
    const n=Math.max(...D.G.map(g=>g.length));D.pots=[...Array(n)].map((_,p)=>D.G.map(g=>g[p]).filter(t=>t!=null));
    return D;
  }
  if(x.src==='cl'){
    D.kind='l';const C=x.cup,E=C.entrants.slice();
    D.pots=Array.isArray(C.pots)&&C.pots.length?C.pots.map(p=>p.slice()):[E.slice(0,4),E.slice(4,8),E.slice(8,12)].filter(p=>p.length);
    const potOf=t=>D.pots.findIndex(p=>p.includes(t));
    D.LG={};for(const t of E)D.LG[t]=[];
    for(const f of C.schedule)if(/^Fase de liga/.test(f.stage??'')){D.LG[f.home]?.push([f.away,1]);D.LG[f.away]?.push([f.home,0]);}
    for(const t of E)D.LG[t].sort((a,b)=>potOf(a[0])-potOf(b[0])||b[1]-a[1]);
    D.lab='WSE Champions League';D.hl=C.label;D.ph='Fase de liga';D.ctry=sv49Rot(E,x.key);
    D.rule='Cada clube defronta seis adversários, dois de cada pote: um em casa e outro fora.';
    const mf=C.schedule.filter(f=>/^Fase de liga/.test(f.stage??'')&&(f.home===me||f.away===me)).map(sv49Day).filter(d=>d!=null);D.day=mf.length?Math.min(...mf):null;
    return D;
  }
  if(x.src==='wc'){
    const C=x.cup,b=x.b,sf=b==='Meias-finais',r16=b==='Oitavos de final';
    D.P=x.F.map(f=>sv49Pair(f.home,f.away,{legs:sf?1:2,neutral:sf,...(r16?{f1:f.away,f2:f.home,p1:0,p2:1}:{})}));
    D.pots=r16?[x.F.map(f=>f.away),x.F.map(f=>f.home)]:[x.F.flatMap(f=>[f.home,f.away])];
    D.lab='WSE Cup';D.hl=C.label;D.ph=b;D.ctry=sv49Rot(sv49Teams(x),x.key);
    if(sf&&C.host!=null&&clubs[C.host])D.venue=clubArenas.get(C.host)?.name??'';
    D.rule=sf?'Final Four em campo neutro'+(D.venue?', no '+D.venue:'')+'.':r16?'Cada clube do Pote 1 defronta um do Pote 2, que joga a 1.ª mão em casa. Clubes do mesmo país não se defrontam, sempre que possível.':'A duas mãos; a 1.ª mão joga-se em casa da primeira equipa sorteada.';
    const mf=x.F.find(f=>f.home===me||f.away===me);D.day=sv49Day(mf);
    return D;
  }
  return null;
}
// ---- detentor, favoritos e sondagem ----
function sv49Holder(D){
  try{
    if(D.nat){const k=D.hl;const P=Object.values(state.nt92?.e??{}).filter(e=>e?.k===k&&e.y<+String(D.lab).slice(-4)&&e.ord?.length).sort((a,b)=>b.y-a.y)[0];
      if(P)return P.ord[0];const r=(NT92_H?.[k]??[]).at(-1);return r?r.split('|')[2]:null;}
    let h=null;try{h=jrHolder(D.hl);}catch{}
    if(h!=null&&clubs[h])return h;
    if(D.src==='ml'&&D.key.startsWith('mw')){const w=state.mw82h?.[state.year-1]?.w;if(w!=null&&clubs[w])return w;return mw82By('Sporting');}
    if(D.src==='cl'||D.src==='wc'){const s=String(W79_HIST?.[D.src==='cl'?'cl':'cup']??'').split(';').at(-1)?.split('|')?.[1];const id=s?w79By(s):null;return id!=null&&clubs[id]?id:null;}
    const r=H99_DATA?.[D.hl]?.rows?.[0]?.a?.[0];if(r){const id=h98Id(r);if(id!=null&&clubs[id])return id;}
  }catch(e){console.error(e);}
  return null;
}
function sv49Favs(D){
  try{const T=[...new Set(D.pots.flat())];if(T.length<4)return [];
    const p=od46Probs(T.map(sv49Str),.9);
    return T.map((t,i)=>[t,p[i]]).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([t,q])=>[t,od46Fmt(1/(q*1.12))]);
  }catch(e){console.error(e);return [];}
}
function sv49Poll(D){
  const me=D.me;if(me==null)return null;
  let C=[];
  if(D.kind==='g'||D.kind==='l'){const mp=D.pots.findIndex(p=>p.includes(me));
    D.pots.forEach((p,i)=>{if(D.kind==='g'&&i===mp)return;const L=p.filter(t=>t!==me);if(L.length)C.push(L.sort((a,b)=>sv49Str(a)-sv49Str(b))[0]);});}
  else{const two=D.pots.length>1,mp=D.pots.findIndex(p=>p.includes(me));const pool=two?(D.pots[mp===0?1:0]??[]):D.pots[0];
    C=pool.filter(t=>t!==me).sort((a,b)=>sv49Str(a)-sv49Str(b)).slice(0,3);}
  C=C.slice(0,3);if(C.length<2)return null;
  const S=C.map(sv49Str),mx=Math.max(...S);let h=sv49Hash(D.key);
  const w=C.map((t,i)=>{h=Math.imul(h^(i+7),16777619)>>>0;return Math.pow(mx-S[i]+6,1.4)*(.8+(h%400)/1000);});
  const sum=w.reduce((a,b)=>a+b,0);const pc=w.map(v=>Math.round(v/sum*100));pc[0]+=100-pc.reduce((a,b)=>a+b,0);
  const q=D.kind==='g'?'que adversário preferiam ter no grupo?':D.kind==='l'?'que adversário preferiam na fase de liga?':'que adversário preferiam defrontar?';
  return {q:'Adeptos '+sv49Do(me)+': '+q,o:C.map((t,i)=>[t,pc[i]]).sort((a,b)=>b[1]-a[1])};
}
function sv49Store(D){
  const P=D.P?.map(m=>({h:m.h,a:m.a,f1:m.f1,f2:m.f2,p1:m.p1,p2:m.p2,legs:m.legs,bo:m.bo,neutral:m.neutral,rev:m.rev}))??null;
  const o={...D,P};o.holder=sv49Holder(D);o.favs=sv49Favs(D);o.poll=sv49Poll(D);
  o.book=D.nat?(OD46_BK?.[D.ctry]??'Betclic'):(()=>{try{return od46Book([...new Set(D.pots.flat())]);}catch{return 'Betclic';}})();
  return o;
}
// ---- notícia do dia do sorteio ----
function sv49Texts(D){
  const T=[...new Set(D.pots.flat())],N=T.length,C=new Set(T.map(sv49Ctry)).size,me=D.me;
  const what=D.nat?(N===1?'seleção':'seleções'):(D.kind==='p'?'equipas':'clubes');
  const loc=D.where?', em '+D.where+',':D.fed?', na sede da '+D.fed+',':'';
  const p1='Realiza-se hoje'+loc+' o sorteio '+sv49De(D.ph)+' '+sv49Da(D.lab)+'.';
  let p2='Entram '+N+' '+what+(C>1&&!D.nat?' de '+C+' países':'');
  if(D.kind==='g')p2+=', em '+D.pots.length+' potes de '+Math.max(...D.pots.map(p=>p.length))+'. Formam-se '+D.G.length+' grupos de '+Math.max(...D.G.map(g=>g.length))+'. '+D.rule;
  else if(D.kind==='l')p2+=', em '+D.pots.length+' potes. '+D.rule;
  else p2+=(D.pots.length>1?', em dois potes. ':'. ')+D.rule;
  let p3='';
  if(me!=null){const mp=D.pots.findIndex(p=>p.includes(me));
    p3=(D.nat?me:sv49O(me,true))+(D.pots.length>1?' está no Pote '+(mp+1)+(mp===0?', como cabeça de série':'')+'.':' entra no sorteio.');
    if(D.day!=null)p3+=' '+(D.kind==='g'?'A fase de grupos começa a ':D.kind==='l'?'A fase de liga começa a ':'Os jogos são a partir de ')+sv49Dd(D.day)+'.';}
  return [p1,p2,p3];
}
function sv49Announce(x){
  const D0=sv49Desc(x);if(!D0||D0.me==null)return;
  const D=sv49Store(D0),S=sv49S();
  const [p1]=sv49Texts(D);
  const subj='Sorteio '+sv49De(D.ph)+' '+sv49Da(D.lab)+' realiza-se hoje';
  const n=pushNews({kind:D.nat?'nt91':'club',mine:true,team:state.team,nt23:D.nat?1:0,sv49:x.key,b40:'',subj,text:p1});
  if(!n)return;
  S.a[x.key]={nid:n.id,r:0,d:state.today,y:state.year,D};
  for(const m of [...(state.dailyNews??[])])if(m!==n&&sv49Hit(m)===x.key)sv49HoldOne(m,x.key);
}
function sv49Hit(n){
  const D=n?.d44;if(!D)return null;
  try{
    if(D.t==='pc')return 'pc|'+D.y+'|'+D.stage;
    if(D.t==='it'){for(const [k,st] of D.ev??[]){if(k in SV49_ITK)return 'it|'+k+'|'+D.y+'|'+(st<0?0:st);if(k==='mwa'||k==='mwb')return 'mw|'+D.y;if(/^pa\d$/.test(k))return 'pan|'+D.y;}return null;}
    if(D.t==='eu'){const st=String(D.stage??'');if(D.c===0)return /^Fase de liga/.test(st)?'cl|'+D.y:null;if(D.c===1)return 'wc|'+D.y+'|'+st.split(' · ')[0];return null;}
    if(D.t==='nt'){const E=Object.values(state.nt92?.e??{}).find(e=>e?.id===D.id);return E?'nt|'+E.k+'|'+E.y:null;}
  }catch{}
  return null;
}
function sv49HoldOne(n,key){const i=state.dailyNews.indexOf(n);if(i<0)return;state.dailyNews.splice(i,1);const S=sv49S();(S.h[key]??=[]).push(n);}
function sv49Resolve(key,r){
  const S=sv49S(),A=S.a[key];if(!A||A.r)return null;
  A.r=r;let first=null;
  for(const n of S.h[key]??[]){n.day=state.today;state.dailyNews.push(n);if(first==null)first=n.id;}
  delete S.h[key];
  return first;
}
function sv49Pend(){let c=0;for(const A of Object.values(state?.sv49?.a??{}))if(A&&!A.r)c++;return c;}
// ---- verificação diária: sorteios novos ----
function sv49Sweep(){
  if(!state||titleOpen||!state.coachProfileDone||state.match||state.matchSummary)return;
  const L=sv49All();
  if(!state.sv49){const S=sv49S();if(state.games?.length){S.s=L.map(x=>x.key);return;}}
  const S=sv49S(),seen=new Set(S.s);
  for(const x of L){if(seen.has(x.key))continue;seen.add(x.key);S.s.push(x.key);
    try{if(sv49Me(x)!=null)sv49Announce(x);}catch(e){console.error(e);}}
  if(S.s.length>500)S.s.splice(0,S.s.length-500);
  for(const [k,A] of Object.entries(S.a)){
    if(!A||A.r)continue;
    const stale=state.today-A.d>10*DAY||A.y!==state.year||(!A.D?.nat&&(state.unemployed||A.D?.me!==state.team));
    if(stale)sv49Resolve(k,2);
  }
  const ks=Object.keys(S.a);if(ks.length>60)for(const k of ks.slice(0,ks.length-60))if(S.a[k]?.r)delete S.a[k];
}
dayAction=(prev=>function(...a){const r=prev.apply(this,a);try{sv49Sweep();}catch(e){console.error(e);}return r;})(dayAction);
render=(prev=>function(...a){try{sv49Sweep();}catch(e){console.error(e);}return prev.apply(this,a);})(render);
pushNews=(prev=>function(item,...a){
  const n=prev(item,...a);
  try{if(n&&!n.sv49&&state?.sv49){const k=sv49Hit(n),A=k?state.sv49.a?.[k]:null;if(A&&!A.r)sv49HoldOne(n,k);}}catch(e){console.error(e);}
  return n;
})(pushNews);
openNews=(prev=>function(){
  const a=prev();
  try{for(const A of Object.values(state.sv49?.a??{})){if(!A||A.r)continue;const n=(state.dailyNews??[]).find(x=>x.id===A.nid);if(n&&!a.includes(n))a.push(n);}}catch(e){console.error(e);}
  return a;
})(openNews);
ibPending=(prev=>function(n){if(n?.sv49){const A=state.sv49?.a?.[n.sv49];return !!(A&&!A.r);}return prev(n);})(ibPending);
ixWatch=(prev=>function(){const w=prev();try{w.sv49=sv49Pend();}catch{w.sv49=0;}return w;})(ixWatch);
ixShouldStop=(prev=>function(before){
  try{if(state&&!state.match&&!state.matchSummary&&!titleOpen){sv49Sweep();if(sv49Pend()>(before?.sv49??0))return true;}}catch{}
  return prev(before);
})(ixShouldStop);
// ---- cartão da notícia ----
function sv49Me1(D){
  const me=D.me;if(me==null)return '';
  if(D.kind==='g'){const gi=D.G.findIndex(g=>g.includes(me));if(gi<0)return '';const m=D.G[gi].filter(t=>t!==me);
    return (D.nat?me:sv49O(me,true))+' fica no '+D.GN[gi]+', com '+nt92List(m.map(sv49Nm))+'.';}
  if(D.kind==='l'){const L=D.LG?.[me]??[];return (sv49O(me,true))+' defronta '+nt92List(L.map(([t,h])=>sv49Nm(t)+(h?' (casa)':' (fora)')))+'.';}
  const m=D.P.find(p=>p.h===me||p.a===me);if(!m)return '';const o=m.h===me?m.a:m.h;
  const v=m.neutral?'defronta':m.legs===2?'defronta':m.h===me?'recebe':'visita';
  return sv49O(me,true)+' '+v+' '+sv49O(o)+(m.legs===2?' (1.ª mão '+(m.h===me?'em casa':'fora')+')':'')+(D.day!=null?', a '+sv49Dd(D.day):'')+'.';
}
function sv49ResultHtml(D){
  const me=D.me,row=t=>'<span class="sv49-tm'+(t===me?' me':'')+'">'+sv49Crest(t,18)+'<b>'+esc(sv49Nm(t))+'</b></span>';
  if(D.kind==='g')return '<div class="sv49-res-g">'+D.G.map((g,i)=>'<div><h6>'+esc(D.GN[i])+'</h6>'+g.map(row).join('')+'</div>').join('')+'</div>';
  if(D.kind==='l'){const L=D.LG?.[me]??[];return '<div class="sv49-res-l">'+L.map(([t,h])=>'<div>'+row(t)+'<small>'+(h?'Em casa':'Fora')+'</small></div>').join('')+'</div>';}
  const M=[...D.P].sort((a,b)=>((b.h===me||b.a===me)?1:0)-((a.h===me||a.a===me)?1:0)).slice(0,12);
  return '<div class="sv49-res-p">'+M.map(m=>'<div class="'+((m.h===me||m.a===me)?'me':'')+'">'+row(m.h)+'<i>'+(m.neutral?'×':'×')+'</i>'+row(m.a)+'</div>').join('')+(D.P.length>12?'<p class="muted">… e mais '+(D.P.length-12)+' jogos na notícia do sorteio.</p>':'')+'</div>';
}
function sv49Card(n){
  const A=sv49S().a[n.sv49],D=A?.D;if(!D)return '';
  const [,p2,p3]=sv49Texts(D);
  const side='<div class="sv49-side-box">'+
    '<div class="k">Competição</div><div class="v">🏆 '+esc(D.lab)+'</div>'+
    '<div class="k">Fase</div><div class="v">'+esc(D.ph)+'</div>'+
    (D.where||D.venue?'<div class="k">Local</div><div class="v">'+(D.ctry?flagIcon(D.ctry)+' ':'')+esc([D.where,D.venue].filter(Boolean).join(' · '))+'</div>':'')+
    (D.holder!=null?'<div class="k">Detentor</div><div class="v">'+sv49Crest(D.holder,20)+' '+esc(sv49Nm(D.holder))+'</div>':'')+
    (D.favs?.length?'<div class="k">Favoritos ('+esc(D.book??'Betclic')+')</div>'+D.favs.map(([t,o])=>'<div class="v">'+sv49Crest(t,20)+' '+esc(sv49Nm(t))+'<b>'+esc(o)+'</b></div>').join(''):'')+
    '</div>'+
    (D.poll?'<div class="sv49-side-box sv49-poll"><div class="k">Sondagem aos adeptos</div><div class="q">'+esc(D.poll.q)+'</div>'+
      D.poll.o.map(([t,p])=>'<div class="o"><b>'+esc(sv49Nm(t))+'</b><span>'+p+'%</span><div class="bar"><i style="width:'+p+'%"></i></div></div>').join('')+'</div>':'');
  const host=SV49_HOSTS[D.ctry]??'Sofia Almeida';
  const left='<p>'+esc(p2)+'</p>'+(p3?'<p>'+esc(p3)+'</p>':'')+
    '<p class="sv49-hostl">A cerimónia é conduzida por '+esc(host)+'.</p>'+
    (A.r?'<div class="sv49-done"><b>'+(A.r===1?'Viste o sorteio.':'Passaste o sorteio.')+'</b> '+esc(sv49Me1(D))+sv49ResultHtml(D)+'</div>'+
      '<div class="sv49-btns"><button class="sv49-btn" data-sv49="v:'+esc(n.sv49)+'">↻ Rever o sorteio</button></div>':
      '<div class="sv49-btns"><button class="sv49-btn pri" data-sv49="v:'+esc(n.sv49)+'">Ver sorteio</button><button class="sv49-btn" data-sv49="s:'+esc(n.sv49)+'">Passar sorteio</button></div>');
  return '<div class="sv49-card"><div>'+left+'</div><div>'+side+'</div></div>';
}
ibCard=(prev=>function(n){if(n?.sv49){try{return sv49Card(n);}catch(e){console.error(e);return '';}}return prev(n);})(ibCard);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-sv49]');if(!b||!state)return;
  e.preventDefault();e.stopPropagation();e.stopImmediatePropagation?.();
  const v=b.dataset.sv49,i=v.indexOf(':'),op=v.slice(0,i),key=v.slice(i+1);
  if(op==='v')sv49Open(key);
  else if(op==='s'){sv49Resolve(key,2);render();}
},true);
// ---- sorteio em ecrã inteiro ----
function sv49Seq(D){
  const q=[];
  if(D.kind==='g')D.pots.forEach((pot,p)=>D.G.forEach((g,gi)=>{if(g[p]!=null)q.push({t:g[p],pot:p,gi});}));
  else if(D.kind==='l')D.pots.forEach((pot,p)=>pot.forEach(t=>q.push({t,pot:p})));
  else D.P.forEach((m,i)=>{q.push({t:m.f1,pot:m.p1,i,n:1});q.push({t:m.f2,pot:m.p2,i,n:2});});
  return q;
}
function sv49$(s){return document.querySelector('#sv49Ov '+s);}
function sv49Wait(ms){return new Promise(r=>setTimeout(r,ms));}
function sv49Say(h){const el=sv49$('.sv49-say');if(el)el.innerHTML=h;}
function sv49B(t){return '<b>'+esc(sv49Nm(t))+'</b>';}
function sv49Open(key){
  const A=state?.sv49?.a?.[key];if(!A?.D)return;
  sv49Close(true);
  const D=A.D,meNat=D.nat;
  const ov=document.createElement('div');ov.id='sv49Ov';
  ov.innerHTML='<header class="sv49-top"><div class="sv49-t"><b>'+esc(D.lab)+' · '+esc(D.ph)+'</b><span>· Sorteio em direto</span></div>'+
    '<div class="sv49-tabs"><button data-o="tab:live" class="on">Em direto</button><button data-o="tab:all">Visão geral</button></div>'+
    '<div class="sv49-ctl"><label>Velocidade <select data-o="spd"><option value="1">Normal</option><option value="2">Rápida</option><option value="4">Muito rápida</option></select></label>'+
    '<button class="sv49-ob pri" data-o="play">Iniciar sorteio ▶</button>'+(D.me!=null?'<button class="sv49-ob" data-o="mine">Até '+(meNat?'à minha seleção':'à minha equipa')+' »</button>':'')+
    '<button class="sv49-ob" data-o="skip">Avançar até ao fim »</button><button class="sv49-ob" data-o="close">Fechar ✕</button></div></header>'+
    '<div class="sv49-body"><div class="sv49-stw"><div class="sv49-frame"><img class="sv49-bg" src="'+SV49_IMG+'" alt="">'+
    '<div class="sv49-host"><span class="av">'+esc((SV49_HOSTS[D.ctry]??'Sofia Almeida').split(' ').map(x=>x[0]).join('').slice(0,2))+'</span><div class="nm"><b>'+esc(SV49_HOSTS[D.ctry]??'Sofia Almeida')+'</b><small>Apresentadora do sorteio</small></div><p class="sv49-say"></p></div>'+
    '<div class="sv49-pots"></div><div class="sv49-glow"></div><div class="sv49-ball"></div><div class="sv49-cardx"><span class="sv49-cc"></span><div><b></b><small></small></div></div>'+
    '<div class="sv49-cover"><div class="k">'+esc(D.lab)+' · '+esc(D.ph)+'</div><h3>'+esc(D.where||D.venue||D.lab)+'</h3><p>'+esc(sv49CoverLine(D))+'</p><button class="sv49-ob pri" data-o="play">Iniciar sorteio ▶</button></div>'+
    '</div></div><aside class="sv49-side"></aside></div><div class="sv49-all" hidden></div>'+
    '<footer class="sv49-rx"><span class="lab">Reações em direto</span><div class="sv49-rxl"></div></footer>';
  document.body.appendChild(ov);
  SV49={key,D,seq:sv49Seq(D),i:0,run:0,spd:1,done:false,playing:false,left:D.pots.map(p=>p.slice()),
    Gx:D.kind==='g'?D.G.map(g=>g.map(()=>null)):null,Px:D.kind==='p'?D.P.map(()=>({})):null,Lx:D.kind==='l'?{}:null,last:null};
  ov.addEventListener('click',sv49OvClick);
  ov.addEventListener('change',e=>{if(e.target.matches('[data-o="spd"]'))SV49.spd=+e.target.value||1;e.stopPropagation();});
  sv49Layout();sv49DrawPots();sv49DrawSide();
  sv49Say(sv49Intro(D));
  sv49React0();
}
function sv49CoverLine(D){
  const T=[...new Set(D.pots.flat())];
  return [D.venue&&D.where?D.venue:'',T.length+(D.nat?' seleções':D.kind==='p'?' equipas':' clubes'),D.pots.length>1?D.pots.length+' potes':'',D.day!=null?'jogos a partir de '+sv49Dd(D.day):''].filter(Boolean).join(' · ');
}
function sv49Intro(D){
  const nm=SV49_HOSTS[D.ctry]??'Sofia Almeida';
  const at=D.where?'a '+D.where:D.fed?'à sede da '+D.fed:'';
  return 'Boa tarde e bem-vindos'+(at?' '+at:'')+' para o sorteio '+sv49De(D.ph)+' '+sv49Da(D.lab)+'. Sou '+nm+' e vou conduzir o sorteio.';
}
function sv49RulesLine(D){
  const T=[...new Set(D.pots.flat())],w=D.nat?'seleções':D.kind==='p'?'equipas':'clubes';
  if(D.kind==='g')return T.length+' '+w+' em '+D.pots.length+' potes. '+D.rule;
  if(D.kind==='l')return T.length+' clubes em '+D.pots.length+' potes. '+D.rule;
  return T.length+' '+w+(D.pots.length>1?' em dois potes. ':' num só pote. ')+D.rule;
}
function sv49Close(silent){
  if(SV49){SV49.run++;}
  document.querySelectorAll('#sv49Ov,.sv49-fly').forEach(el=>el.remove());
  const was=SV49;SV49=null;
  if(silent||!was)return;
  const id=sv49Resolve(was.key,1);
  if(id!=null)ibSel='n'+id;
  render();
}
function sv49OvClick(e){
  e.stopPropagation();
  const b=e.target.closest('[data-o]');if(!b||!SV49)return;
  const o=b.dataset.o;
  if(o==='close')return sv49Close();
  if(o==='tab:live'||o==='tab:all')return sv49Tab(o.slice(4));
  if(o==='play'){if(SV49.done)return;if(SV49.playing){SV49.playing=false;SV49.run++;sv49Idle();sv49Btn();return;}sv49Run();return;}
  if(o==='skip'){sv49FastTo(SV49.seq.length);return;}
  if(o==='mine'){const me=SV49.D.me;let j=SV49.seq.findIndex((s,i)=>i>=SV49.i&&(SV49.D.kind==='p'?(SV49.D.P[s.i].h===me||SV49.D.P[s.i].a===me)&&s.n===1:s.t===me));
    if(j<0)return;sv49FastTo(j);sv49Run();return;}
}
function sv49Btn(){
  const b=sv49$('.sv49-ctl [data-o="play"]');if(!b||!SV49)return;
  b.textContent=SV49.done?'Sorteio concluído':SV49.playing?'Pausa ❚❚':SV49.i?'Continuar ▶':'Iniciar sorteio ▶';b.disabled=SV49.done;
  const s=sv49$('[data-o="skip"]');if(s)s.disabled=SV49.done;
  const m=sv49$('[data-o="mine"]');if(m){const me=SV49.D.me;m.disabled=SV49.done||!SV49.seq.some((q,i)=>i>=SV49.i&&(SV49.D.kind==='p'?(SV49.D.P[q.i].h===me||SV49.D.P[q.i].a===me):q.t===me));}
}
function sv49Idle(){const g=sv49$('.sv49-glow'),b=sv49$('.sv49-ball');g?.classList.remove('on');if(b)b.style.opacity=0;document.querySelectorAll('.sv49-fly').forEach(f=>f.remove());}
function sv49Tab(t){
  const ov=document.getElementById('sv49Ov');if(!ov)return;
  ov.querySelectorAll('.sv49-tabs button').forEach(b=>b.classList.toggle('on',b.dataset.o==='tab:'+t));
  ov.querySelector('.sv49-body').hidden=t!=='live';ov.querySelector('.sv49-all').hidden=t!=='all';
  if(t==='all')sv49DrawAll();else sv49Layout();
}
function sv49Layout(){
  const w0=sv49$('.sv49-stw'),fr=sv49$('.sv49-frame');if(!w0||!fr)return;
  const w=w0.clientWidth-24,h=w0.clientHeight-24;let W=w,H=w*941/1672;if(H>h){H=h;W=h*1672/941;}
  fr.style.width=Math.max(200,W)+'px';fr.style.height=Math.max(112,H)+'px';fr.style.fontSize=Math.max(10,W/92)+'px';
}
window.addEventListener('resize',()=>{if(SV49)sv49Layout();});
window.addEventListener('keydown',e=>{if(!SV49)return;if(e.key==='Escape'){e.preventDefault();sv49Close();}e.stopPropagation();},true);
function sv49Bowl(p){return Math.min(p,3);}
function sv49DrawPots(){
  if(!SV49)return;const D=SV49.D,np=D.pots.length;let h='';
  for(let b=np;b<4;b++){const P=SV49_POT[b];h+='<div class="sv49-dim" style="left:'+P.x+'%;top:'+(P.y+6)+'%"></div>';}
  D.pots.forEach((pot,p)=>{
    if(p>3)return;const P=SV49_POT[p],L=SV49.left[p];
    if(pot.length<=4&&np>1)h+='<div class="sv49-chips" style="left:'+P.x+'%;top:'+P.c+'%">'+pot.map(t=>'<span class="ch'+(L.includes(t)?'':' gone')+(t===D.me?' me':'')+'">'+sv49Crest(t,16)+'<em>'+esc(sv49Nm(t))+'</em></span>').join('')+'</div>';
    else{const n=L.length+(p===3?SV49.left.slice(4).reduce((a,x)=>a+x.length,0):0);h+='<div class="sv49-cnt" style="left:'+P.x+'%;top:'+P.c+'%">'+n+' '+(n===1?(D.nat?'seleção':'equipa'):(D.nat?'seleções':'equipas'))+'</div>';}
  });
  const el=sv49$('.sv49-pots');if(el)el.innerHTML=h;
}
function sv49Slot(t){return t==null?'<span></span><b class="emp">por sortear</b><span></span>':sv49Crest(t,24)+'<b>'+esc(sv49Nm(t))+'</b><small>'+(SV49.D.nat?'':flagIcon(sv49Ctry(t)))+'</small>';}
function sv49DrawSide(){
  if(!SV49)return;const D=SV49.D,me=D.me,last=SV49.last;let h='';
  if(D.kind==='g'){
    h+='<div class="sv49-gg'+(D.G.length>4?' two':'')+'">'+D.G.map((g,gi)=>'<div class="sv49-grp"><div class="gh"><span>'+esc(D.GN[gi])+'</span></div>'+
      g.map((_,p)=>{const t=SV49.Gx[gi][p];return '<div class="sv49-slot'+(t!=null&&t===me?' me':'')+(last&&last.gi===gi&&last.pot===p?' new':'')+'" data-sl="'+gi+'-'+p+'"><span class="pn">Pote '+(p+1)+'</span>'+sv49Slot(t)+'</div>';}).join('')+'</div>').join('')+'</div>';
  }else if(D.kind==='l'){
    h+='<div class="sv49-grp"><div class="gh"><span>Fase de liga</span><span>'+Object.keys(SV49.Lx).length+'/'+SV49.seq.length+'</span></div>'+
      D.pots.flat().map(t=>{const on=SV49.Lx[t];return '<div class="sv49-lrow'+(t===me?' me':'')+(last&&last.t===t?' new':'')+'" data-lr="'+esc(String(t))+'">'+sv49Crest(t,22)+'<b>'+esc(sv49Nm(t))+'</b><span class="op">'+
        (on?(D.LG[t]??[]).map(([o,hm])=>'<i title="'+esc(sv49Nm(o)+(hm?' (casa)':' (fora)'))+'" class="'+(hm?'h':'f')+'">'+sv49Crest(o,18)+'</i>').join(''):'<em>por sortear</em>')+'</span></div>';}).join('')+'</div>';
  }else{
    const n=SV49.Px.filter(x=>x.a!=null&&x.b!=null).length;
    h+='<div class="sv49-grp"><div class="gh"><span>'+esc(D.ph)+'</span><span>'+n+'/'+D.P.length+'</span></div>'+
      D.P.map((m,i)=>{const x=SV49.Px[i],mine=(m.h===me||m.a===me)&&x.b!=null,nw=last&&last.i===i;const done=x.a!=null&&x.b!=null;
        const H=done?m.h:x.a,A2=done?m.a:x.b;
        return '<div class="sv49-mt'+(mine?' me':'')+(nw?' new':'')+'" data-mt="'+i+'"><span class="k">'+(m.neutral||m.legs===2?'Jogo '+(i+1):'Jogo '+(i+1))+'</span><span class="tm">'+(H!=null?sv49Crest(H,22)+'<b>'+esc(sv49Nm(H))+'</b>':'<b class="emp">—</b>')+'</span><i>×</i><span class="tm">'+(A2!=null?sv49Crest(A2,22)+'<b>'+esc(sv49Nm(A2))+'</b>':'<b class="emp">—</b>')+'</span>'+
          (done&&m.rev?'<em>Casa: divisão mais baixa</em>':done&&m.legs===2?'<em>1.ª mão em casa '+esc(sv49Do(m.h))+'</em>':'')+'</div>';}).join('')+'</div>';
    if(D.pots.length===1){const L=SV49.left[0];h+='<div class="sv49-grp"><div class="gh"><span>Por sortear</span><span>'+L.length+'</span></div><div class="sv49-wait">'+D.pots[0].map(t=>'<span class="'+(L.includes(t)?'':'gone')+'" title="'+esc(sv49Nm(t))+'">'+sv49Crest(t,22)+'</span>').join('')+'</div></div>';}
  }
  if(SV49.done&&me!=null)h+='<div class="sv49-path"><b>'+esc(sv49Me1(D))+'</b></div>';
  const el=sv49$('.sv49-side');if(el)el.innerHTML=h;
  if(last){const t=el?.querySelector('.new');t?.scrollIntoView?.({block:'nearest'});}
}
function sv49DrawAll(){
  if(!SV49)return;const D=SV49.D,me=D.me;let h='';
  const box=(t,b,w)=>'<div class="sv49-pb'+(w?' w2':'')+'"><div class="gh">'+esc(t)+'</div>'+b+'</div>';
  const line=(t,s)=>'<div class="sv49-slot'+(t===me?' me':'')+'"><span class="pn">'+esc(s)+'</span>'+sv49Slot(t)+'</div>';
  if(D.kind==='g')D.G.forEach((g,gi)=>{h+=box(D.GN[gi],g.map((_,p)=>line(SV49.Gx[gi][p],'Pote '+(p+1))).join(''),D.G.length<=2);});
  if(D.kind==='p')h+=box(D.ph,D.P.map((m,i)=>{const x=SV49.Px[i];return '<div class="sv49-mt'+((m.h===me||m.a===me)&&x.b!=null?' me':'')+'"><span class="k">Jogo '+(i+1)+'</span><span class="tm">'+(x.a!=null?sv49Crest(x.b!=null?m.h:x.a,22)+'<b>'+esc(sv49Nm(x.b!=null?m.h:x.a))+'</b>':'—')+'</span><i>×</i><span class="tm">'+(x.b!=null?sv49Crest(m.a,22)+'<b>'+esc(sv49Nm(m.a))+'</b>':'—')+'</span></div>';}).join(''),true);
  if(D.kind==='l')h+=box('Fase de liga',D.pots.flat().filter(t=>SV49.Lx[t]).map(t=>'<div class="sv49-lrow'+(t===me?' me':'')+'">'+sv49Crest(t,22)+'<b>'+esc(sv49Nm(t))+'</b><span class="op">'+(D.LG[t]??[]).map(([o,hm])=>'<i class="'+(hm?'h':'f')+'">'+sv49Crest(o,18)+'</i>').join('')+'</span></div>').join('')||'<p class="muted" style="padding:10px">Ainda não saiu nenhum clube.</p>',true);
  D.pots.forEach((pot,p)=>{h+=box((D.pots.length>1?'Pote '+(p+1):'Pote único')+' · '+SV49.left[p].length+' por sortear',pot.map(t=>line(t,SV49.left[p].includes(t)?'no pote':'sorteado')).join(''),D.pots.length===1);});
  const el=sv49$('.sv49-all');if(el)el.innerHTML=h;
}
// ---- reações dos adeptos ----
const SV49_RX={
  hard:['Grupo complicado, mas é para lutar até ao fim.','Com estes adversários não há margem para erros.','Vai ser difícil, mas acredito nesta equipa.'],
  easy:['Bom sorteio. Agora é confirmar em pista.','Ao nosso alcance, mas sem facilitar.','Podia ter sido bem pior. Vamos com tudo!'],
  even:['Equilibrado. Vai decidir-se nos pormenores.','Vai ser renhido. Temos de estar no nosso melhor.','Ninguém é favorito à partida.'],
  wait:['Já sabemos onde ficamos. Agora é esperar pelos adversários.','Que venham os adversários!','Estou nervoso com este sorteio.'],
  khard:['Logo um dos favoritos… vamos acreditar.','Adversário difícil, mas numa eliminatória tudo pode acontecer.','Vai ser preciso um grande jogo.'],
  keasy:['Boa bola. Agora é passar à próxima fase.','Sorteio favorável, mas sem facilitar.','É para ganhar e seguir em frente.'],
  home:['Jogo em casa: é para aproveitar.','Pavilhão cheio para este jogo, de certeza.']
};
function sv49Fan(t){
  try{const c=sv49Nat(t)?clubs.find(x=>countries[x.country]===t)?.id:t;if(c!=null)return academyName(c,new Set());}catch{}
  return 'Adepto';
}
function sv49React(t,kind){
  const el=sv49$('.sv49-rxl');if(!el||t==null)return;
  const L=SV49_RX[kind]??SV49_RX.even,tx=L[Math.floor(Math.random()*L.length)],nm=sv49Fan(t);
  let col='#2b3a4f';try{col=sv49Nat(t)?(NT607_COL?.[t]?.[0]??'#2b3a4f'):(crestTint(t)?.club??'#2b3a4f');}catch{}
  const tag='#'+sv49Nm(t).normalize('NFD').replace(/[^A-Za-z0-9]/g,'');
  const d=document.createElement('div');d.className='sv49-rc';
  d.innerHTML='<span class="ini" style="background:'+esc(col)+'">'+esc(nm.split(' ').map(x=>x[0]).join('').slice(0,2))+'</span><div><b>'+esc(nm)+'</b><small>Há momentos</small><p>'+esc(tx)+' <i>'+esc(tag)+'</i></p><div class="lk">👍 '+(150+Math.floor(Math.random()*3800)).toLocaleString('pt-PT')+'</div></div>';
  el.prepend(d);while(el.children.length>10)el.lastChild.remove();
}
function sv49React0(){const D=SV49.D,T=[...new Set(D.pots.flat())];const L=[D.me,...T.filter(t=>t!==D.me).sort(()=>Math.random()-.5)].filter(t=>t!=null).slice(0,3);L.forEach(t=>sv49React(t,'wait'));}
function sv49Rel(t,others){const s=sv49Str(t),o=Math.max(...others.map(sv49Str));return o>s+4?'hard':o<s-4?'easy':'even';}
// ---- animação ----
function sv49Pos(el,x,y){el.style.left=x+'%';el.style.top=y+'%';}
function sv49Apply(q){
  const D=SV49.D;SV49.left[q.pot]=SV49.left[q.pot].filter(t=>t!==q.t);
  if(D.kind==='g')SV49.Gx[q.gi][q.pot]=q.t;
  else if(D.kind==='l')SV49.Lx[q.t]=1;
  else{const x=SV49.Px[q.i];if(q.n===1)x.a=q.t;else x.b=q.t;}
  SV49.last=q;
}
function sv49Line(q){
  const D=SV49.D,me=D.me;
  if(D.kind==='g'){const mates=SV49.Gx[q.gi].filter((t,p)=>t!=null&&p!==q.pot);
    let s='Do Pote '+(q.pot+1)+' sai… '+sv49B(q.t)+'! Vai para o '+esc(D.GN[q.gi])+'.';
    if(q.t===me&&mates.length)s+=' '+esc(sv49O(me,true))+' vai encontrar '+esc(nt92List(mates.map(sv49Nm)))+'.';
    else if(mates.includes(me))s+=' '+esc(sv49O(me,true))+' já sabe: vai defrontar '+esc(sv49O(q.t))+'.';
    return s;}
  if(D.kind==='l'){const L=(D.LG[q.t]??[]).map(([o])=>sv49Nm(o));return 'Do Pote '+(q.pot+1)+' sai… '+sv49B(q.t)+'! Na fase de liga defronta '+esc(nt92List(L))+'.';}
  const m=D.P[q.i];
  if(q.n===1)return (D.pots.length>1?'Do Pote 1 sai… ':'Jogo '+(q.i+1)+': sai… ')+sv49B(q.t)+'!';
  if(m.neutral)return '…e o adversário é '+sv49B(q.t)+': '+esc(sv49Nm(m.h))+' × '+esc(sv49Nm(m.a))+'.';
  if(m.rev)return '…sai '+sv49B(q.t)+'! É de uma divisão mais baixa, por isso '+esc(sv49O(m.h))+' joga em casa: recebe '+esc(sv49O(m.a))+'.';
  if(m.legs===2)return '…'+sv49B(q.t)+'! A 1.ª mão joga-se em casa '+esc(sv49Do(m.h))+' e a 2.ª em casa '+esc(sv49Do(m.a))+'.';
  if(m.bo)return '…'+sv49B(q.t)+'! '+esc(sv49Nm(m.h))+' × '+esc(sv49Nm(m.a))+', à melhor de '+m.bo+' jogos.';
  return '…'+esc(sv49O(m.h,true))+' recebe '+sv49B(m.a)+'!';
}
function sv49PotLine(q){
  const D=SV49.D;if(D.kind==='p')return null;
  const first=SV49.seq.findIndex(s=>s.pot===q.pot);if(first!==SV49.i)return null;
  return q.pot===0?'Começamos pelo Pote 1.':q.pot===D.pots.length-1?'Por fim, o Pote '+(q.pot+1)+'.':'Passamos ao Pote '+(q.pot+1)+'.';
}
function sv49CardCap(q){
  const D=SV49.D;
  if(D.kind==='g')return 'Pote '+(q.pot+1)+' · '+D.GN[q.gi];
  if(D.kind==='l')return 'Pote '+(q.pot+1)+' · fase de liga';
  const m=D.P[q.i];if(q.n===1)return 'Jogo '+(q.i+1)+(D.pots.length>1?' · Pote 1':' · 1.ª bola');
  return m.neutral?'Jogo '+(q.i+1):m.h===q.t?'Joga em casa':'Jogo '+(q.i+1)+' · fora';
}
function sv49Target(q){
  const D=SV49.D,el=sv49$('.sv49-side');if(!el)return null;
  if(D.kind==='g')return el.querySelector('[data-sl="'+q.gi+'-'+q.pot+'"]');
  if(D.kind==='l')return el.querySelector('[data-lr="'+String(q.t)+'"]');
  return el.querySelector('[data-mt="'+q.i+'"]');
}
async function sv49Step(fast){
  const q=SV49.seq[SV49.i];if(!q)return;
  const my=SV49.run,t=fast?0:1/SV49.spd,D=SV49.D;
  const P=SV49_POT[sv49Bowl(q.pot)],glow=sv49$('.sv49-glow'),ball=sv49$('.sv49-ball'),card=sv49$('.sv49-cardx');
  if(t){
    card.classList.remove('on');
    const pl=sv49PotLine(q);if(pl){sv49Say(esc(pl));await sv49Wait(1100*t);if(!SV49||my!==SV49.run)return;}
    if(D.kind==='p')sv49Say(q.n===1?(D.pots.length>1?'Uma bola do Pote 1…':'Jogo '+(q.i+1)+': a primeira bola…'):'…e o adversário é…');
    card.classList.remove('on');
    glow.style.left=P.x+'%';glow.style.top=(P.y+4)+'%';glow.classList.add('on');
    await sv49Wait(650*t);if(!SV49||my!==SV49.run)return;
    ball.style.transition='none';sv49Pos(ball,P.x,P.y);ball.style.opacity=1;ball.style.transform='translate(-50%,-50%) scale(.6)';
    await sv49Wait(30);
    ball.style.transition='left '+(.75*t)+'s cubic-bezier(.3,.1,.3,1),top '+(.75*t)+'s cubic-bezier(.3,.1,.3,1),transform '+(.75*t)+'s';
    sv49Pos(ball,SV49_HANDS.x,SV49_HANDS.y);ball.style.transform='translate(-50%,-50%) scale(1.3)';
    await sv49Wait(800*t);if(!SV49||my!==SV49.run)return;
    ball.style.opacity=0;glow.classList.remove('on');
    card.querySelector('.sv49-cc').innerHTML=sv49Crest(q.t,52);card.querySelector('b').textContent=sv49Nm(q.t);card.querySelector('small').textContent=sv49CardCap(q);
    card.classList.add('on');
  }
  // aplica já o resultado (se for interrompido, fica certo)
  const before=SV49.i;sv49Apply(q);SV49.i++;sv49DrawPots();
  if(t){
    sv49Say(sv49Line(q));
    await sv49Wait(950*t);if(!SV49||my!==SV49.run){if(SV49){sv49DrawSide();}return;}
    const src=card.querySelector('.sv49-cc')?.firstElementChild,tgt0=sv49Target(q);
    if(tgt0)tgt0.scrollIntoView?.({block:'nearest'});
    const tgt=sv49Target(q);
    if(src&&tgt){
      const r0=src.getBoundingClientRect(),r1=tgt.getBoundingClientRect();
      const fly=src.cloneNode(true);fly.classList.add('sv49-fly');Object.assign(fly.style,{position:'fixed',left:r0.left+'px',top:r0.top+'px',width:r0.width+'px',height:r0.height+'px',transition:'all '+(.5*t)+'s cubic-bezier(.4,.1,.2,1)',zIndex:10060});
      document.body.appendChild(fly);await sv49Wait(20);
      const tx=D.kind==='p'&&q.n===2?r1.left+r1.width*.56:r1.left+(D.kind==='p'?r1.width*.14:52);
      Object.assign(fly.style,{left:tx+'px',top:(r1.top+4)+'px',width:'24px',height:'24px'});
      await sv49Wait(520*t);fly.remove();if(!SV49||my!==SV49.run){if(SV49)sv49DrawSide();return;}
    }
  }
  sv49DrawSide();
  if(t){
    if(D.kind==='g'){const mates=SV49.Gx[q.gi].filter((x,p)=>x!=null&&p!==q.pot);if(q.t===D.me||Math.random()<.55)sv49React(q.t,mates.length?sv49Rel(q.t,mates):'wait');}
    else if(D.kind==='l'){if(q.t===D.me||Math.random()<.5)sv49React(q.t,sv49Rel(q.t,(D.LG[q.t]??[]).map(x=>x[0])));}
    else if(q.n===2){const m=D.P[q.i],w=(m.h===D.me||m.a===D.me)?D.me:Math.random()<.5?m.h:m.a,o=w===m.h?m.a:m.h;
      if(w===D.me||Math.random()<.6){const r=sv49Rel(w,[o]);sv49React(w,!m.neutral&&w===m.h&&Math.random()<.35?'home':r==='hard'?'khard':r==='easy'?'keasy':'even');}}
  }
  if(SV49.i>=SV49.seq.length)sv49Finish(!t);
}
function sv49Finish(quiet){
  if(!SV49)return;SV49.done=true;SV49.playing=false;SV49.last=null;
  sv49$('.sv49-cardx')?.classList.remove('on');sv49Idle();
  const D=SV49.D;
  const end=D.kind==='g'?'Está concluído o sorteio.':D.kind==='l'?'Está concluído o sorteio da fase de liga.':'Estão definidos os jogos '+sv49De(D.ph)+'.';
  sv49Say(esc(end+(D.me!=null?' '+sv49Me1(D):'')));
  if(!quiet&&D.me!=null)sv49React(D.me,'wait');
  sv49DrawPots();sv49DrawSide();sv49Btn();
  if(!sv49$('.sv49-all')?.hidden)sv49DrawAll();
}
async function sv49Run(){
  if(!SV49||SV49.done)return;
  const c=sv49$('.sv49-cover');if(c)c.hidden=true;
  SV49.run++;const my=SV49.run;SV49.playing=true;sv49Btn();
  if(SV49.i===0){sv49Say(esc(sv49RulesLine(SV49.D)));await sv49Wait(2600/SV49.spd);}
  while(SV49&&my===SV49.run&&!SV49.done&&SV49.playing){await sv49Step(false);if(!SV49||my!==SV49.run)return;sv49Btn();await sv49Wait(250/SV49.spd);}
}
function sv49FastTo(j){
  if(!SV49)return;SV49.run++;SV49.playing=false;sv49Idle();
  const c=sv49$('.sv49-cover');if(c)c.hidden=true;
  sv49$('.sv49-cardx')?.classList.remove('on');
  while(SV49&&SV49.i<j&&SV49.i<SV49.seq.length){const q=SV49.seq[SV49.i];sv49Apply(q);SV49.i++;}
  if(SV49.i>=SV49.seq.length)sv49Finish(true);
  else{sv49DrawPots();sv49DrawSide();sv49Btn();sv49Say(esc('Avançamos no sorteio. '+(SV49.D.kind==='p'?'Vamos ao jogo '+(SV49.seq[SV49.i].i+1)+'.':'Segue-se o Pote '+(SV49.seq[SV49.i].pot+1)+'.')));}
  if(!sv49$('.sv49-all')?.hidden)sv49DrawAll();
}
// ---- seleções: grupos sorteados com potes (Mundial, Intercontinental, Torneio de Montreux) ----
nt92Teams=(prev=>function(k,y){
  const r=prev(k,y);
  try{
    if(!r||r.d49||!Array.isArray(r.G)||r.G.length!==2||!SV49_NTK.has(k)||y<=2026||state?.nt92?.e?.[k+y])return r;
    const G=r.G,n=Math.max(G[0].length,G[1].length),out=[[],[]],seed={calendarSeed:state.calendarSeed,year:k==='mon'?y-1:y};
    for(let p=0;p<n;p++){const pot=[G[0][p],G[1][p]].filter(x=>x!=null);
      if(pot.length===2){const d=calendarDraw(seed,'nt49-pote-'+k+y+'-'+p,pot);out[0].push(d[0]);out[1].push(d[1]);}
      else (G[0][p]!=null?out[0]:out[1]).push(pot[0]);}
    r.G=out;r.d49=1;
  }catch(e){console.error(e);}
  return r;
})(nt92Teams);
"""

CSS = r"""
/* ===== V6.49 · Sorteios ao vivo ===== */
.sv49-card{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:16px;align-items:start;margin-top:6px}
.sv49-card p{margin:0 0 10px}
.sv49-hostl{color:var(--muted,#9aa3b5);font-size:.9rem}
.sv49-side-box{background:#0e1320;border:1px solid #ffffff14;border-radius:10px;padding:10px 12px;margin-bottom:10px}
.sv49-side-box .k{font-size:.66rem;letter-spacing:.08em;text-transform:uppercase;color:#ffd56e;font-weight:800;margin:8px 0 3px}
.sv49-side-box .k:first-child{margin-top:0}
.sv49-side-box .v{display:flex;align-items:center;gap:7px;font-size:.9rem;margin:2px 0}
.sv49-side-box .v b{margin-left:auto;color:#ffd56e}
.sv49-side-box .v .flag{width:18px;height:12px}
.sv49-poll .q{color:#aab3c5;font-size:.82rem;margin-bottom:6px}
.sv49-poll .o{display:grid;grid-template-columns:1fr auto;gap:2px 8px;margin:6px 0}.sv49-poll .o b{font-size:.88rem}.sv49-poll .o span{color:#ffd56e;font-weight:800}
.sv49-poll .bar{grid-column:1/-1;height:6px;background:#ffffff12;border-radius:3px;overflow:hidden}.sv49-poll .bar i{display:block;height:100%;background:#3ecf8e}
.sv49-btns{display:flex;gap:8px;margin-top:12px}
.sv49-btn{background:#1b2438;color:#e8ecf3;border:1px solid #ffffff22;border-radius:8px;padding:8px 16px;font-weight:700;cursor:pointer;font:inherit;font-weight:700}
.sv49-btn.pri{background:#ffd56e;color:#141821;border-color:#ffd56e}
.sv49-done{border-left:3px solid #ffd56e;background:#ffd56e10;padding:10px 12px;border-radius:6px}
.sv49-res-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:8px;margin-top:8px}
.sv49-res-g h6{margin:0 0 4px;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase;color:#ffd56e}
.sv49-res-p{display:flex;flex-direction:column;gap:3px;margin-top:8px}.sv49-res-p>div{display:grid;grid-template-columns:minmax(0,1fr) 16px minmax(0,1fr);align-items:center;gap:6px}
.sv49-res-p>div.me{background:#ffd56e14;border-radius:6px}.sv49-res-p i{font-style:normal;color:#8a93a6;text-align:center}
.sv49-res-l{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 12px;margin-top:8px}.sv49-res-l>div{display:flex;align-items:center;justify-content:space-between;gap:6px}
.sv49-res-l small{color:#8a93a6}
.sv49-tm{display:inline-flex;align-items:center;gap:6px;min-width:0}.sv49-tm b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:600}.sv49-tm.me b{color:#ffd56e}
.sv49-fl{display:inline-flex;align-items:center;justify-content:center;flex:none}.sv49-fl svg{width:100%;height:100%;border-radius:2px;box-shadow:0 0 0 1px #0006}
@media (max-width:1250px){.sv49-card{grid-template-columns:1fr}}
#sv49Ov{position:fixed;inset:0;z-index:10050;background:radial-gradient(120% 90% at 50% 20%,#14234a 0%,#0a1024 55%,#05070f 100%);display:grid;grid-template-rows:56px minmax(0,1fr) 140px;grid-template-columns:minmax(0,1fr);color:#e8ecf3;font-size:13px}
#sv49Ov button{font:inherit;cursor:pointer}
#sv49Ov .sv49-top{display:flex;align-items:center;gap:14px;padding:0 16px;border-bottom:1px solid #ffffff14;background:#060a16cc}
#sv49Ov .sv49-t{display:flex;align-items:center;gap:8px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-size:.86rem;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#sv49Ov .sv49-t:before{content:"";width:8px;height:8px;border-radius:50%;background:#ffd56e;flex:none}#sv49Ov .sv49-t span{color:#8fb4ff}
#sv49Ov .sv49-tabs{display:flex;gap:4px}#sv49Ov .sv49-tabs button{background:transparent;border:0;color:#aab3c5;padding:6px 14px;border-radius:999px;font-weight:700}
#sv49Ov .sv49-tabs button.on{background:#2148d8;color:#fff}
#sv49Ov .sv49-ctl{display:flex;align-items:center;gap:8px}
#sv49Ov .sv49-ctl select{background:#0e1320;color:#e8ecf3;border:1px solid #ffffff2a;border-radius:8px;padding:6px 8px;font:inherit}
#sv49Ov .sv49-ctl label{color:#aab3c5;font-size:.8rem;display:flex;gap:6px;align-items:center}
#sv49Ov .sv49-ob{background:#1b2438;color:#e8ecf3;border:1px solid #ffffff22;border-radius:8px;padding:8px 13px;font-weight:800;letter-spacing:.03em;white-space:nowrap}
#sv49Ov .sv49-ob.pri{background:#2148d8;border-color:#3c66ff;color:#fff}#sv49Ov .sv49-ob:disabled{opacity:.45;cursor:default}
#sv49Ov .sv49-body{display:grid;grid-template-columns:minmax(0,1fr) clamp(300px,27vw,470px);min-height:0}
#sv49Ov .sv49-body[hidden],#sv49Ov .sv49-all[hidden],#sv49Ov .sv49-cover[hidden]{display:none}
#sv49Ov .sv49-stw{position:relative;display:flex;align-items:center;justify-content:center;min-width:0;min-height:0;padding:12px}
#sv49Ov .sv49-frame{position:relative;border-radius:14px;overflow:hidden;box-shadow:0 20px 60px #0008,0 0 0 1px #ffffff14}
#sv49Ov .sv49-bg{position:absolute;inset:0;width:100%;height:100%;display:block}
#sv49Ov .sv49-host{position:absolute;left:1.5%;width:35%;top:3%;min-height:4.6em;display:flex;gap:.8em;align-items:center;background:#05081acc;border:1px solid #ffffff1c;border-radius:12px;padding:.7em 1em;backdrop-filter:blur(3px);z-index:5}
#sv49Ov .sv49-host .av{width:2.9em;height:2.9em;border-radius:50%;background:linear-gradient(135deg,#ffd56e,#b98a1c);color:#141821;display:grid;place-items:center;font-weight:900;flex:none}
#sv49Ov .sv49-host .nm{flex:none;width:8.8em}#sv49Ov .sv49-host .nm b{display:block;font-size:.95em}#sv49Ov .sv49-host .nm small{color:#aab3c5;font-size:.78em;line-height:1.2;display:block}
#sv49Ov .sv49-say{margin:0;font-size:1.02em;line-height:1.35;flex:1;min-width:0}#sv49Ov .sv49-say b{color:#ffd56e}
#sv49Ov .sv49-chips{position:absolute;transform:translateX(-50%);display:flex;gap:.35em;justify-content:center;z-index:4;flex-wrap:wrap;width:19%}
#sv49Ov .sv49-chips .ch{display:flex;align-items:center;gap:.35em;background:#05081ae6;border:1px solid #ffffff26;border-radius:999px;padding:.2em .65em .2em .3em;font-size:.82em;font-weight:700;white-space:nowrap;transition:opacity .4s,transform .4s}
#sv49Ov .sv49-chips .ch em{font-style:normal}#sv49Ov .sv49-chips .ch img,#sv49Ov .sv49-chips .ch .crest-fallback{width:1.6em!important;height:1.6em!important}
#sv49Ov .sv49-chips .ch.gone{opacity:0;transform:scale(.6)}#sv49Ov .sv49-chips .ch.me{border-color:#ffd56e;color:#ffd56e}
#sv49Ov .sv49-cnt{position:absolute;transform:translateX(-50%);z-index:4;background:#05081ae6;border:1px solid #ffd56e66;color:#ffd56e;border-radius:999px;padding:.3em .9em;font-weight:800;font-size:.9em;white-space:nowrap}
#sv49Ov .sv49-dim{position:absolute;transform:translate(-50%,-50%);width:19%;height:42%;border-radius:50%;background:radial-gradient(closest-side,#000000e0,#000a 70%,#0000);z-index:3;pointer-events:none}
#sv49Ov .sv49-glow{position:absolute;transform:translate(-50%,-50%);width:22%;height:40%;border-radius:50%;background:radial-gradient(closest-side,#7fb0ffaa,#3c66ff44 60%,#0000);z-index:2;opacity:0;transition:opacity .3s;pointer-events:none;mix-blend-mode:screen}
#sv49Ov .sv49-glow.on{opacity:1}
#sv49Ov .sv49-ball{position:absolute;width:2.2%;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff,#d9dde6 60%,#9aa3b5);box-shadow:0 4px 14px #0009;transform:translate(-50%,-50%);z-index:6;opacity:0}
#sv49Ov .sv49-cardx{position:absolute;left:51%;top:38%;min-width:19%;max-width:32%;transform:translate(-50%,-50%) rotateX(90deg);background:linear-gradient(160deg,#fff,#e6ebf4);border-radius:12px;box-shadow:0 12px 34px #000b,0 0 0 2px #ffd56e;z-index:7;display:flex;align-items:center;gap:.8em;padding:.6em 1.1em .6em .7em;box-sizing:border-box;color:#141821;opacity:0;transition:transform .45s,opacity .3s}
#sv49Ov .sv49-cardx.on{transform:translate(-50%,-50%) rotateX(0);opacity:1}
#sv49Ov .sv49-cc{flex:none;display:flex;align-items:center;justify-content:center;width:3.8em;height:3.8em}
#sv49Ov .sv49-cc>*{width:100%!important;height:100%!important;object-fit:contain}
#sv49Ov .sv49-cc .sv49-fl{height:66%!important}
#sv49Ov .sv49-cardx>div{display:flex;flex-direction:column;min-width:0}#sv49Ov .sv49-cardx b{font-size:1.35em;line-height:1.15;white-space:nowrap}
#sv49Ov .sv49-cardx small{font-size:.75em;color:#5b6478;text-transform:uppercase;letter-spacing:.06em;font-weight:800;margin-top:.2em}
#sv49Ov .sv49-cover{position:absolute;inset:0;z-index:9;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:linear-gradient(180deg,#05081ad9,#05081a99 50%,#05081ad9);text-align:center;padding:0 6%}
#sv49Ov .sv49-cover .k{color:#8fb4ff;letter-spacing:.14em;text-transform:uppercase;font-weight:800;font-size:.85rem}
#sv49Ov .sv49-cover h3{margin:0;font-size:2.2rem;letter-spacing:.04em;text-transform:uppercase}
#sv49Ov .sv49-cover p{margin:0;color:#c8cfdc;font-size:1rem}#sv49Ov .sv49-cover .sv49-ob{font-size:1rem;padding:12px 26px}
#sv49Ov .sv49-side{border-left:1px solid #ffffff14;background:#060a16aa;padding:12px 14px;overflow:auto;display:flex;flex-direction:column;gap:10px}
#sv49Ov .sv49-gg{display:flex;flex-direction:column;gap:10px}#sv49Ov .sv49-gg.two{display:grid;grid-template-columns:1fr 1fr}
#sv49Ov .sv49-grp,#sv49Ov .sv49-pb{background:#0e1428;border:1px solid #2a3a66;border-radius:10px;overflow:hidden}
#sv49Ov .gh{background:linear-gradient(90deg,#2148d8,#162c80);padding:6px 12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-size:.76rem;display:flex;justify-content:space-between;gap:8px}
#sv49Ov .sv49-pb .gh{background:#1b2438}
#sv49Ov .sv49-slot{display:grid;grid-template-columns:44px 26px minmax(0,1fr) auto;align-items:center;gap:8px;padding:6px 12px;border-top:1px solid #ffffff0c;min-height:32px;transition:background .5s}
#sv49Ov .sv49-slot .pn{color:#6f7a93;font-size:.68rem;font-weight:800;letter-spacing:.04em;white-space:nowrap}
#sv49Ov .sv49-slot b{font-size:.9rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#sv49Ov .sv49-slot .emp{color:#4b5570;font-style:italic;font-weight:500}
#sv49Ov .sv49-slot small .flag{width:16px;height:11px}
#sv49Ov .new{background:#3c66ff44!important}#sv49Ov .me{background:#ffd56e1c;box-shadow:inset 3px 0 #ffd56e}#sv49Ov .me b{color:#ffd56e}
#sv49Ov .sv49-mt{display:grid;grid-template-columns:52px minmax(0,1fr) 14px minmax(0,1fr);align-items:center;gap:6px;padding:6px 10px;border-top:1px solid #ffffff0c;min-height:30px}
#sv49Ov .sv49-mt .k{color:#6f7a93;font-size:.68rem;font-weight:800}#sv49Ov .sv49-mt .tm{display:flex;align-items:center;gap:6px;min-width:0}
#sv49Ov .sv49-mt .tm b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:.86rem}#sv49Ov .sv49-mt i{font-style:normal;color:#6f7a93;text-align:center;font-weight:800}
#sv49Ov .sv49-mt .emp{color:#4b5570}
#sv49Ov .sv49-mt em{grid-column:2/-1;font-style:normal;font-size:.66rem;font-weight:800;color:#141821;background:#ffd56e;border-radius:999px;padding:0 7px;justify-self:start}
#sv49Ov .sv49-wait{display:flex;flex-wrap:wrap;gap:5px;padding:8px 10px}#sv49Ov .sv49-wait span{transition:opacity .4s}#sv49Ov .sv49-wait span.gone{opacity:.12}
#sv49Ov .sv49-lrow{display:grid;grid-template-columns:24px minmax(0,1fr) auto;align-items:center;gap:8px;padding:5px 10px;border-top:1px solid #ffffff0c}
#sv49Ov .sv49-lrow b{font-size:.86rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#sv49Ov .sv49-lrow .op{display:flex;gap:3px}#sv49Ov .sv49-lrow .op i{display:inline-flex;padding:1px;border-radius:4px;border-bottom:2px solid #3ecf8e}#sv49Ov .sv49-lrow .op i.f{border-bottom-color:#8a93a6}
#sv49Ov .sv49-lrow .op em{color:#4b5570;font-style:italic;font-size:.8rem}
#sv49Ov .sv49-path{background:#0e1428;border:1px solid #ffd56e55;border-radius:10px;padding:8px 12px;font-size:.88rem}
#sv49Ov .sv49-all{overflow:auto;padding:16px 22px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;align-content:start}
#sv49Ov .sv49-pb.w2{grid-column:span 2}
#sv49Ov .sv49-rx{border-top:1px solid #2a3a66;background:#060a16e6;padding:8px 14px;display:flex;flex-direction:column;gap:6px;min-height:0;overflow:hidden}
#sv49Ov .sv49-rx .lab{font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;font-weight:800;color:#ffd56e}
#sv49Ov .sv49-rxl{display:flex;gap:10px;overflow:hidden}
#sv49Ov .sv49-rc{flex:0 0 250px;display:grid;grid-template-columns:32px minmax(0,1fr);gap:8px;background:#0e1428;border:1px solid #ffffff12;border-radius:10px;padding:8px;animation:sv49in .5s}
#sv49Ov .sv49-rc .ini{width:32px;height:32px;border-radius:8px;display:grid;place-items:center;font-weight:900;color:#fff;font-size:.78rem}
#sv49Ov .sv49-rc b{display:block;font-size:.8rem}#sv49Ov .sv49-rc small{color:#8a93a6;font-size:.66rem}#sv49Ov .sv49-rc p{margin:3px 0 0;font-size:.78rem;line-height:1.3;color:#d8deea}#sv49Ov .sv49-rc p i{font-style:normal;color:#8fb4ff}
#sv49Ov .sv49-rc .lk{color:#8a93a6;font-size:.68rem;margin-top:3px}
@keyframes sv49in{from{opacity:0;transform:translateX(-20px)}to{opacity:1;transform:none}}
.sv49-fly{pointer-events:none;filter:drop-shadow(0 4px 10px #000a);object-fit:contain}
"""

once("\n// ===== V3.1 · Menu lateral", JS.replace("__PALCO__", palco) + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
