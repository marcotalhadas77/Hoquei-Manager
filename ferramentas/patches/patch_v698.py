"""V6.98 — personalidade dos jogadores ao jeito do FM (pergunta do utilizador «o que vale a personalidade dos jogadores
no jogo?»; prévia aprovada versoes/previa_personalidade.html, «Sim, tudo A»).

Cada jogador (teus e da IA) tem 6 traços escondidos 1–20 em `p.ps` = [Ambição, Lealdade, Profissionalismo, Jogos grandes,
Temperamento, Regularidade], dados uma vez (`psOf`) a partir do que já existe (3A: Disciplina, Liderança, Concentração,
nível, idade, épocas seguidas no clube `fm60Stay`, clubes preferidos `fav61Of`, jogos pela seleção) com um sorteio fixo
por jogador (`trHash`). Mudam devagar com a idade (4A, `ps98Age` uma vez por época: temperamento acalma depois dos 28,
ambição desce depois dos 32, lealdade sobe com 3+ épocas no clube).

Efeitos:
- Ambição/Lealdade na vontade de ficar (`vt55Parts`) e de mudar (`vt55Join`: clube maior/mais pequeno, lealdade 15+ não
  vai para o rival `frRival`), por isso também nas renovações e saídas da IA; salário pedido nas compras (`trSetupTerms`)
  e renovações (`rnStart`): ambição ±1,5% por ponto, lealdade −1% por ponto na renovação (0,85–1,2).
- Profissionalismo: evolução no treino (`tpApply`: até ±15%), perdas (idade, lesão) até ±25%, preparação física no
  arranque da época (`seasonPrep`).
- Jogos grandes: rendimento ±0,4% por ponto em dérbis, finais/meias, play-offs, supertaças e fases finais
  (`playerMult` com o contexto do jogo `PS98.ctx`/`ps98LiveCtx`), «Focado»/«Ansioso» no balneário (`lrState`),
  penáltis (`penaltySkill`).
- Temperamento: cartões da equipa ao vivo (`sideDiscipline`), quem leva o cartão (`disciplinePick`), felicidade de quem
  fica de fora (`hapOf`).
- Regularidade: rendimento de cada jogo (`playerMult`, fixo por jogo) e a nota acompanha (`plRatings`).
Etiqueta «Personalidade» sai dos traços (`ps98Label`); 2A: traços escondidos — no perfil › Informação aparecem como
frases só os conhecidos (`ps98Known`: no teu clube 2 logo, 4 aos 60 dias, todos aos 150; relatório do olheiro 2;
40+ jogos pela seleção 1; `state.ps98.k` = 1.º dia no teu clube).
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


JS = r"""
// ===== V6.98 · personalidade dos jogadores: 6 traços escondidos =====
const PS98={cur:null,ctx:null,lk:null,lc:null};
const PS98_K=['a','l','p','g','t','r'];
const PS98_N={a:'Ambição',l:'Lealdade',p:'Profissionalismo',g:'Jogos grandes',t:'Temperamento',r:'Regularidade'};
const PS98_HI={a:'Muito ambicioso',l:'Muito leal ao clube',p:'Muito profissional',g:'Cresce nos jogos grandes',t:'Cabeça quente: leva muitos cartões',r:'Muito regular'};
const PS98_LO={a:'Pouco ambicioso',l:'Vai onde pagam mais',p:'Pouco profissional',g:'Treme nos jogos grandes',t:'Muito calmo',r:'Irregular'};
const PS98_GOOD={a:0,l:1,p:1,g:1,t:-1,r:1};
function ps98Cl(v){return Math.max(1,Math.min(20,Math.round(v)));}
function psOf(p){
  if(!p)return null;
  if(Array.isArray(p.ps)&&p.ps.length===6)return p.ps;
  const h=k=>trHash(p.id,9800+k)-.5;
  const d=attrOf(p,'Disciplina',10),L=attrOf(p,'Liderança',10),c=attrOf(p,'Concentração',10),age=p.age??25,rt=p.rating??50;
  let stay=1;try{stay=fm60Stay(p,fm60Rec(p))||1;}catch{}
  let fav=0;try{if(p.team>=0&&clubs[p.team]){const f=fav61Of(p,owningClub(p.team));fav=f?Math.min(1,f.w):0;}}catch{}
  const caps=p.nt91?.c??0;
  // centrados nas médias de todos os jogadores (nível 33, Disciplina 7,8, Liderança 7,4, Concentração 8,2)
  const zr=Math.max(-2,Math.min(2.5,(rt-33)/12)),zd=(d-7.8)/2.8,zL=(L-7.4)/3.4,zc=(c-8.2)/2.7;
  const a=10.5+zr*1.2+(age<=23?.8:0)-(age>30?(age-30)*.5:0)+h(1)*9;
  const l=9+Math.min(3.5,(stay-1)*.6)+fav*2.5+(age>=30?.8:0)+h(2)*9;
  const pr=10.5+zd*1.8+h(3)*8;
  const g=10.5+zc+zL*.8+Math.min(2.5,caps/40)+h(4)*8;
  const t=10.5-zd*1.8+h(5)*8;
  const r=10.5+zr*.8+(age>=24&&age<=32?.8:age<20?-1:0)+h(6)*8;
  return p.ps=[a,l,pr,g,t,r].map(ps98Cl);
}
// etiqueta a partir dos traços
function ps98Label(p,a){
  const s=psOf(p);if(!s)return null;
  const [am,lo,pr,g,t,r]=s,d=a?.['Disciplina']??attrOf(p,'Disciplina',10),L=a?.['Liderança']??attrOf(p,'Liderança',10);
  if(pr>=17&&am>=15&&t<=8)return 'Exemplar';
  if(L>=15&&d>=13)return 'Líder nato';
  if(am>=15&&lo<=6)return 'Mercenário';
  if(pr>=15&&g>=15)return 'Determinado';
  if(lo>=17)return 'Leal ao clube';
  if(am>=17)return 'Ambicioso';
  if(g>=17)return 'Cresce nos jogos grandes';
  if(t>=16)return 'Temperamental';
  if(r<=5)return 'Irregular';
  if(pr>=15)return 'Profissional';
  if(am<=5)return 'Pouco ambicioso';
  if(pr<=5)return 'Descontraído';
  return 'Equilibrado';
}
personality=(prev=>function(a){
  const p=PS98.cur;
  if(p){try{const x=ps98Label(p,a);if(x)return x;}catch(e){console.error(e);}}
  return prev(a);
})(personality);
playerPage=(prev=>function(p,...x){const o=PS98.cur;PS98.cur=p;try{return prev(p,...x);}finally{PS98.cur=o;}})(playerPage);
// o que se sabe da personalidade (2A: escondidos)
function ps98S(){return state.ps98??={k:{},y:null};}
function ps98Known(p){
  let n=0;const K=ps98S().k[p.id];
  let mine=false;try{mine=!!clubs[state.team]&&!unemp()&&p.team>=0&&!!clubs[p.team]&&owningClub(p.team)===owningClub(state.team);}catch{}
  if(mine||K!=null){const d=K!=null?(state.today-K)/DAY:0;n=d>=150?6:d>=60?4:2;}
  if(p.scoutRep)n=Math.max(n,2);
  if((p.nt91?.c??0)>=40)n=Math.max(n,1);
  return n;
}
function ps98Order(p){const s=psOf(p);return PS98_K.map((k,i)=>[k,s[i]]).sort((x,y)=>Math.abs(y[1]-10.5)-Math.abs(x[1]-10.5));}
function ps98Chips(p){
  const n=ps98Known(p),O=ps98Order(p);
  const ch=O.slice(0,n).map(([k,v])=>{
    if(v>=15||v<=5){const hi=v>=15,sg=PS98_GOOD[k]*(hi?1:-1);return '<span class="ps98-c'+(sg>0?' g':sg<0?' r':'')+'" title="'+PS98_N[k]+'">'+esc(hi?PS98_HI[k]:PS98_LO[k])+'</span>';}
    return '<span class="ps98-c" title="'+PS98_N[k]+'">'+PS98_N[k]+': normal</span>';
  });
  const left=6-n;
  if(left>0)ch.push('<span class="ps98-c u" title="Conhece-se melhor com o tempo no teu clube ou com um relatório do olheiro">'+(n===0?'Personalidade por conhecer':left+(left===1?' traço por conhecer':' traços por conhecer'))+'</span>');
  return '<span class="ps98-ch">'+ch.join('')+'</span>';
}
ppInfoPage=(prev=>function(p){
  const o=PS98.cur;PS98.cur=p;let h;
  try{h=prev(p);}finally{PS98.cur=o;}
  try{h=h.replace(/(<dt>Personalidade<\/dt><dd>)([^<]*)(<\/dd>)/,(m,a,b,c)=>a+'<b>'+b+'</b>'+ps98Chips(p)+c);}catch(e){console.error(e);}
  return h;
})(ppInfoPage);
// relatório do olheiro: os 2 traços mais marcados
function ps98ScoutTxt(p){
  const O=ps98Order(p).slice(0,2).filter(([k,v])=>v>=15||v<=5).map(([k,v])=>(v>=15?PS98_HI[k]:PS98_LO[k]).toLowerCase());
  return O.length?O.join('; '):'feitio equilibrado, sem nada que salte à vista';
}
trScoutPanel=(prev=>function(p){
  const h=prev(p);
  try{if(p?.scoutRep)return h.replace(/\. Jogador [^<]*\.<\/span>/,'. Personalidade: '+esc(ps98ScoutTxt(p))+'.</span>');}catch(e){console.error(e);}
  return h;
})(trScoutPanel);
// todos os dias: quem está no teu clube (para se ir conhecendo); uma vez por época: mudanças com a idade (4A)
function ps98Age(){
  for(const p of state.players){
    if(p.retired||!Array.isArray(p.ps))continue;
    const s=p.ps,age=p.age??25,h=k=>trHash(p.id,(state.year%500)*7+k);
    if(age>=28&&s[4]>3&&h(1)<.3)s[4]--;
    if(age>=32&&s[0]>2&&h(2)<.4)s[0]--;
    let st=1;try{st=fm60Stay(p,fm60Rec(p));}catch{}
    if(st>=3&&s[1]<19&&h(3)<.35)s[1]++;
  }
}
function ps98Day(){
  if(!state?.players)return;
  const S=ps98S();
  if(clubs[state.team]&&!unemp()){
    const fam=owningClub(state.team);
    for(const p of state.players){if(p.retired||!(p.team>=0)||!clubs[p.team]||S.k[p.id]!=null)continue;if(owningClub(p.team)===fam)S.k[p.id]=state.today;}
  }
  if(S.y!==state.year){const first=S.y==null;S.y=state.year;if(!first)ps98Age();}
}
moodDay=(prev=>function(...a){const r=prev(...a);try{ps98Day();}catch(e){console.error(e);}return r;})(moodDay);
// mercado: vontade de ficar e de mudar
vt55Parts=(prev=>function(p){
  const P=prev(p);
  try{
    const t=p.team;if(t==null||t<0||!clubs[t])return P;
    const s=psOf(p),am=s[0],lo=s[1],own=owningClub(t),age=p.age??25;
    const add=(v,txt,c)=>{v=Math.round(v);if(v)P.push([v,txt,c]);};
    if(am>10&&age<=31&&!vt55Big(own)){const R=vt55Rank(p);if(p.rating>=(R.lvl??0)-3)add(-(am-10)*.8,'É ambicioso: o clube fica-lhe pequeno','amb');}
    else if(am<=6)add((10-am)*.6,'Pouco ambicioso: está bem onde está','amb');
    if(lo>=13)add((lo-10)*.8,'É leal ao clube','leal');else if(lo<=7)add((lo-10)*.8,'Pouco leal: ouve quem paga mais','leal');
  }catch(e){console.error(e);}
  return P;
})(vt55Parts);
vt55Join=(prev=>function(p,buyer){
  const r=prev(p,buyer);
  try{
    if(!r||r.ps98)return r;r.ps98=1;
    const s=psOf(p),am=s[0],lo=s[1],B=owningClub(buyer),free=p.team===freeAgent||p.team==null||!clubs[p.team],cur=free?null:owningClub(p.team);
    let d=0;const add=(v,t)=>{v=Math.round(v);if(!v)return;d+=v;if(t)(v>0?r.pro:r.con).push(t);};
    if(!free){
      const dr=trRep(B)-trRep(cur);
      if(dr>=2&&am>10)add((am-10)*.8,am>=14?'É ambicioso: quer um clube maior':'');
      else if(dr<=-4&&am>10)add(-(am-10)*.8,am>=14?'É ambicioso: não quer um clube mais pequeno':'');
      if(lo>=15){let riv=false;try{riv=frRival(cur,B);}catch{}if(riv)add(-40,'É muito leal: não troca o clube pelo rival');else add(-(lo-10)*.5,'É muito leal ao clube onde está');}
      else if(lo<=6)add((10-lo)*.4,'Pouco leal: vai onde pagam mais');
    }
    if(d){r.s+=d;r.lvl=r.s>=12?'yes':r.s>=-6?'maybe':'no';r.label=r.lvl==='yes'?'Quer vir':r.lvl==='maybe'?'Admite':'Não quer';}
  }catch(e){console.error(e);}
  return r;
})(vt55Join);
// salário pedido: ambição (e lealdade nas renovações)
function ps98WageF(p,renew){const s=psOf(p);let f=1+(s[0]-10)*.015;if(renew)f-=(s[1]-10)*.01;return Math.max(.85,Math.min(1.2,f));}
function ps98Wage(n,p,renew){
  const f=ps98WageF(p,renew);
  const s=psOf(p);
  if(Math.abs(f-1)>=.02){
    const sc=v=>Math.min(WAGE_MAX,Math.round(v*f/50)*50);
    n.demand=Math.max(renew?(p.wage??0):0,sc(n.demand??0));
    if(n.ask!=null)n.ask=sc(n.ask);
    const old=n.terms?.wage;
    if(old>0){
      let nw=sc(old);if(renew)nw=Math.max(nw,p.wage??0);n.terms.wage=nw;
      if(n.hint){const a=old.toLocaleString('pt-PT')+' €/mês',b=nw.toLocaleString('pt-PT')+' €/mês';n.hint=n.hint.replace(a,b);}
    }
  }
  const why=f>=1.04?(s[1]<=6?' É ambicioso e pouco leal: vai pelo dinheiro.':' É ambicioso: pede mais.'):f<=.96?(renew&&s[1]>=15?' É leal ao clube: não vai fazer finca-pé no salário.':' Não é ambicioso: não puxa pelo salário.'):'';
  if(why&&n.hint)n.hint+=why;
}
trSetupTerms=(prev=>function(n){
  const r=prev(n);
  try{const p=state.players[n.pid];if(p&&!n.ps98){n.ps98=1;ps98Wage(n,p,false);}}catch(e){console.error(e);}
  return r;
})(trSetupTerms);
rnStart=(prev=>function(p,...a){
  const o=rnOpen;const r=prev(p,...a);
  try{const n=rnOpen;if(n&&n!==o&&n.pid===p?.id&&!n.ps98){n.ps98=1;ps98Wage(n,p,true);render();}}catch(e){console.error(e);}
  return r;
})(rnStart);
// profissionalismo: treino e preparação física
tpApply=(prev=>function(p,area,v){
  let pr=10;try{pr=psOf(p)?.[2]??10;}catch{}
  const x=Math.random();
  if(v>0){if(pr<10&&x<(10-pr)*.015)return;prev(p,area,v);if(pr>10&&x<(pr-10)*.015)prev(p,area,v);return;}
  if(v<0){if(pr>10&&x<(pr-10)*.025)return;prev(p,area,v);if(pr<10&&x<(10-pr)*.025)prev(p,area,v);return;}
  return prev(p,area,v);
})(tpApply);
seasonPrep=(prev=>function(p){const v=prev(p);try{return Math.max(15,Math.min(50,Math.round(v+((psOf(p)?.[2]??10)-10)*.8)));}catch{return v;}})(seasonPrep);
// jogos grandes e regularidade: rendimento em cada jogo
function ps98Hash(s){let h=7;for(const ch of String(s))h=(Math.imul(h,31)+ch.charCodeAt(0))|0;return (h>>>0)%99991;}
function ps98Big(o){
  if(o.friendly)return false;
  try{if(frRival(o.home,o.away))return true;}catch{}
  if(/final|meia/i.test(o.stage??''))return true;
  if(/Play-off|Playoff|Final Four|Final Eight|Final Six|Supertaça|Supercopa|Supercoppa|Supercoupe|Supercup|Elite Cup|Fase final/i.test(o.label??''))return true;
  return !!(o.nt22&&o.knockout);
}
function ps98LiveCtx(L){
  const k=L.home+'|'+L.away+'|'+state.today;
  if(PS98.lk===k)return PS98.lc;
  let big=false;try{big=ps98Big({home:L.home,away:L.away,label:L.label,stage:L.stage,knockout:L.knockout,friendly:L.friendly,nt22:L.nt22});}catch{}
  PS98.lk=k;PS98.lc={k,big,seed:ps98Hash(k)};return PS98.lc;
}
function ps98Mult(p,c){
  const s=psOf(p);if(!s)return 1;
  let m=1;
  if(c.big)m*=1+(s[3]-10)*.004;
  const sg=(21-s[5])*.0024;
  if(sg>0){const z=(trHash(p.id,c.seed)+trHash(p.id,c.seed+1)-1)*1.2;m*=1+z*sg;}
  return m;
}
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  const o=PS98.ctx;
  try{const k=home+'|'+away+'|'+state.today;PS98.ctx={k,seed:ps98Hash(k),big:ps98Big({home,away,label,knockout,stage:fixture?.stage,friendly:fixture?.friendly})};}catch{PS98.ctx=null;}
  try{return prev(home,away,label,round,knockout,fixture);}finally{PS98.ctx=o;}
})(play);
playerMult=(prev=>function(p){
  const m=prev(p);
  try{const c=PS98.ctx??(state?.match?ps98LiveCtx(state.match):null);if(c&&p)return m*ps98Mult(p,c);}catch{}
  return m;
})(playerMult);
plRatings=(prev=>function(g){
  const out=prev(g);
  try{
    if(!g||!Array.isArray(out))return out;
    const k=g.home+'|'+g.away+'|'+state.today,big=PS98.ctx?.k===k?PS98.ctx.big:(state.match&&state.match.home===g.home&&state.match.away===g.away?ps98LiveCtx(state.match).big:false);
    const c={k,big,seed:ps98Hash(k)};
    for(const x of out){const p=state.players[x.id];if(!p)continue;x.r=Math.round(Math.max(3,Math.min(10,x.r+(ps98Mult(p,c)-1)*15))*10)/10;}
    out.sort((a,b)=>b.r-a.r);
  }catch(e){console.error(e);}
  return out;
})(plRatings);
penaltySkill=(prev=>function(p){const v=prev(p);try{return v+((psOf(p)?.[3]??10)-10)*.25;}catch{return v;}})(penaltySkill);
lrState=(prev=>function(p,ctx,r){
  let [s,w]=prev(p,ctx,r);
  try{
    if(ctx?.big&&!ctx.friendly){
      const g=psOf(p)?.[3]??10,v=LR_ST[s]?.[2]??0;
      if(g>=15&&v<=0){s='focado';w=['Cresce nos jogos grandes'];}
      else if(g<=6&&v>=0){s='ansioso';w=['Treme nos jogos grandes'];}
    }
  }catch(e){console.error(e);}
  return [s,w];
})(lrState);
// temperamento: cartões e zangas
sideDiscipline=(prev=>function(live,side){
  const v=prev(live,side);
  try{const team=side==='a'?live.home:live.away,ids=activeFive(live,team);if(!ids.length)return v;
    const f=average(ids.map(id=>{const t=psOf(state.players[id])?.[4]??10;return Math.max(.8,Math.min(1.4,1+(t-10)*.04));}));return v/f;}catch{return v;}
})(sideDiscipline);
disciplinePick=function(ids){
  const weights=ids.map(id=>{const p=state.players[id];let t=10;try{t=psOf(p)?.[4]??10;}catch{}return Math.pow(22-attrOf(p,'Disciplina',10),1.3)*Math.max(.7,Math.min(1.6,1+(t-10)*.06));});
  let r=Math.random()*weights.reduce((s,x)=>s+x,0);
  for(let i=0;i<ids.length;i++){r-=weights[i];if(r<=0)return ids[i];}
  return ids.at(-1);
};
hapOf=(prev=>function(p){
  const r=prev(p);
  try{
    const t=psOf(p)?.[4]??10;
    if(t>=15&&r.reasons.some(x=>x[0]==='-'&&/Quer jogar mais|merece mais/.test(x[1]))){
      r.reasons.push(['-','Tem a cabeça quente: não aceita bem ficar de fora']);r.s-=4;
      r.tone=r.s>=65?'g':r.s>=45?'y':'r';r.label=r.tone==='g'?'Contente':r.tone==='y'?'Normal':'Descontente';
    }
  }catch(e){console.error(e);}
  return r;
})(hapOf);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

CSS = r"""
/* V6.98 · personalidade */
.ps98-ch{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}
#app .fm60-dl .ps98-ch{justify-content:flex-end}
.ps98-c{background:#1a2132;border:1px solid #ffffff1c;border-radius:999px;padding:1px 8px;font-size:.74rem;font-weight:600;white-space:nowrap}
.ps98-c.g{border-color:#3fa36b88;color:#9ff0c2}.ps98-c.r{border-color:#e0525288;color:#ffb0b0}.ps98-c.u{color:#8a93a6;border-style:dashed}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", 'CSS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
