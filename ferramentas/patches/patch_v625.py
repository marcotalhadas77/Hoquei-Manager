"""V6.25 · Perfil do treinador com 3 abas e Centro de emprego (prévia aprovada `versoes/previa_perfil_treinador.html`,
«Aprovo, 1B e 2A»; imagens do FM24 Meu Perfil / Meu Contrato / Meu Histórico / Centro de Emprego).
- Carreira › Treinador (e o perfil de qualquer treinador, ao clicar no nome) com 3 abas:
  Principal (ficha, características calculadas pela carreira, conhecido por, relações no plantel, historial,
  cronologia, dados da carreira) · Meu contrato (clube e federação) · Meu histórico (época a época, seleções,
  entradas e saídas). Nos outros treinadores: sem relações nem dinheiro.
- 1B: o contrato do treinador com o clube tem prémios e cláusulas — prémio de campeão (4,5 meses de salário),
  por taça ganha (1,6 meses; supertaças metade), indemnização de 3 meses se fores despedido e corte de 25% no
  salário se o clube descer de divisão. Pagos pelo clube (Finanças: «Prémios do treinador» / «Indemnização de
  treinador»), com notícia.
- Centro de emprego (menu lateral › Carreira, por baixo de Treinador; na seleção substitui «Vagas de treinador»):
  convites por responder (clubes e seleções) e todas as vagas de clubes e seleções, com divisão, posição,
  principal candidato e a tua hipótese (pelas regras de sempre), filtros e «Candidatar-me».
- 2A: a lista «Clubes à procura de treinador» sai do Mercado › Treinadores livres e do quadro «Sem clube».
- Golos, competição e posição de cada época do treinador passam a ficar guardados (épocas antigas com «—»).
- Correção (desde a V6.22): durante um jogo ao vivo da seleção, abrir o calendário do clube dava erro (a equipa provisória
  não tem liga); `leagueSchedule` de uma liga que não existe devolve agora uma lista vazia.
"""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.25 · Perfil do treinador (3 abas) e Centro de emprego =====
tabs.push('Centro de emprego');
financeTypes.coachBonus='Prémios do treinador';
const CT25={tab:'pri'},CE25={f:'all',c:'',ok:false};
const ct25Ep=y=>y+'/'+String(y+1).slice(-2);
const ct25R5=v=>Math.round(v/500)*500;
function ct25Date(d){const x=new Date(d);return String(x.getUTCDate()).padStart(2,'0')+'/'+String(x.getUTCMonth()+1).padStart(2,'0')+'/'+x.getUTCFullYear();}
function ct25Lc(s){s=String(s??'');return s.charAt(0).toLowerCase()+s.slice(1);}
function ct25Lvl(v){return v==null?'Sem dados':v>=80?'Muito alta':v>=60?'Alta':v>=40?'Média':v>=20?'Baixa':'Muito baixa';}
function ct25RepLvl(r){return r>=80?'Nível mundial':r>=60?'Nível continental':r>=40?'Nível nacional':r>=20?'Nível regional':'Nível local';}
function ct25G(team){return team==null?-1:state.groups.findIndex(x=>x.includes(team));}
function ct25Pos(team){
  const g=ct25G(team);if(g<0)return null;
  try{const rows=table(g),i=rows.findIndex(r=>r.id===team);if(i<0||!rows.some(r=>r.j>0))return {g,pos:null};return {g,pos:i+1};}catch{return {g,pos:null};}
}
function ct25Do(team){return team==null?'':jrDo(team);}

// ---- contrato: prémios e cláusulas (1B) ----
function ct25Terms(c){const w=c?.wage??0;return {camp:ct25R5(w*4.5),taca:ct25R5(w*1.6),sup:ct25R5(w*.8),ind:w*3,desc:25};}
function ct25PrizeOf(label,c){
  if(/Play-off|Play-out|Final Six|Final Four|Fase final|lugar d/.test(label))return null;
  const k=ct25Terms(c);
  if(leagues.includes(label))return ['camp',k.camp];
  if(/Super/.test(label))return ['sup',k.sup];
  return ['taca',k.taca];
}
function ct25Pay(uc,team,label,kind,v){
  if(!(v>0))return;
  try{postFinance(state,owningClub(team),'coachBonus',-v,'Prémio do treinador: '+label);}catch(e){console.error(e);}
  (uc.k25p??=[]).push({y:state.year,label,v,team,k:kind});
  pushNews({kind:'board',mine:true,team,text:'Prémio do teu contrato: '+jrO(team)+' pagou-te '+cash(v)+(kind==='camp'?' pelo título de campeão ('+label+').':' pela conquista: '+label+'.')});
}

// ---- golos, competição e posição de cada época ----
function ct25GoalsMap(){
  const m=new Map();
  for(const g of seasonGamesAll()){
    for(const [id,f,a] of [[g.home,g.a,g.b],[g.away,g.b,g.a]]){const x=m.get(id)??{f:0,a:0};x.f+=f;x.a+=a;m.set(id,x);}
  }
  return m;
}
function ct25GoalsOf(team){let f=0,a=0;for(const g of seasonGamesAll()){if(g.home===team){f+=g.a;a+=g.b;}else if(g.away===team){f+=g.b;a+=g.a;}}return {f,a};}
function ct25Gb(st){
  if(!st)return null;
  if(st.year!==state.year)return {f:0,a:0};
  if(st.gb)return st.gb;
  const b=st.base;return b&&b.w+b.d+b.l===0?{f:0,a:0}:null;
}
function ct25RowMeta(r,s,G,P){
  try{
    const p=P?P(s.team):ct25Pos(s.team);if(p){r.g=p.g;if(p.pos)r.pos=p.pos;}
    const gb=ct25Gb(s);if(gb){const cur=G.get(s.team)??{f:0,a:0};r.f=Math.max(0,cur.f-gb.f);r.a=Math.max(0,cur.a-gb.a);}
  }catch(e){console.error(e);}
}
hireCoach=(prev=>function(c,team,reason){
  const out=prev(c,team,reason);
  try{if(c?.stint)c.stint.gb=ct25GoalsOf(team);}catch(e){console.error(e);}
  return out;
})(hireCoach);
closeStint=(prev=>function(c,reason){
  let s=null,L=0;
  try{if(c?.team!=null&&c.stint){s={team:c.stint.team,year:c.stint.year,gb:c.stint.gb,base:c.stint.base};L=c.history?.length??0;}}catch{}
  const out=prev(c,reason);
  try{if(s&&(c.history?.length??0)>L)ct25RowMeta(c.history.at(-1),s,new Map([[s.team,ct25GoalsOf(s.team)]]));}catch(e){console.error(e);}
  return out;
})(closeStint);
coachSeasonEnd=(prev=>function(){
  const C=state?.coaches??[],uc=state?.coaches?userCoach():null;
  const n0=uc?.trophies?.length??0,uteam=uc?.team;
  const lens=new Map(),st=new Map();
  for(const c of C){lens.set(c.id,c.history?.length??0);if(c.team!=null&&c.stint)st.set(c.id,{team:c.stint.team,year:c.stint.year,gb:c.stint.gb,base:c.stint.base});}
  let G=new Map();try{G=ct25GoalsMap();}catch(e){console.error(e);}
  const cache=new Map(),P=t=>{if(!cache.has(t))cache.set(t,ct25Pos(t));return cache.get(t);};
  prev();
  try{
    for(const c of C){
      const s=st.get(c.id);
      if(s&&(c.history?.length??0)>lens.get(c.id))ct25RowMeta(c.history.at(-1),s,G,P);
      if(c.team!=null&&c.stint)c.stint.gb={f:0,a:0};
    }
    if(uc&&uteam!=null)for(const t of uc.trophies.slice(n0)){const pz=ct25PrizeOf(t.label,uc);if(pz)ct25Pay(uc,t.team??uteam,t.label,pz[0],pz[1]);}
  }catch(e){console.error(e);}
})(coachSeasonEnd);
// indemnização de 3 meses quando és despedido
bdSack=(prev=>function(...a){
  let uc=null,team=null,w=0;try{uc=userCoach();team=uc?.team??null;w=uc?.wage??0;}catch{}
  const out=prev.apply(this,a);
  try{
    if(uc&&team!=null&&uc.team!==team&&w>0){
      const v=w*3;postFinance(state,owningClub(team),'coachComp',-v,'Indemnização ao treinador despedido');
      (uc.k25p??=[]).push({y:state.year,label:'Indemnização (despedimento)',v,team,k:'ind'});
      pushNews({kind:'board',mine:true,team,text:'Indemnização: '+jrO(team)+' pagou-te '+cash(v)+' (3 meses de salário), como manda o teu contrato.'});
    }
  }catch(e){console.error(e);}
  return out;
})(bdSack);
// corte de 25% no salário se o clube descer; subidas e descidas na cronologia
advanceSeason=(prev=>function(...a){
  let b=null;try{const uc=state?.coaches?userCoach():null;if(uc?.team!=null)b={team:uc.team,div:rp68Div(uc.team)};}catch{}
  const out=prev(...a);
  try{
    const uc=userCoach();
    if(b&&uc&&uc.team===b.team&&b.div!=null){
      const d=rp68Div(uc.team);
      if(d!=null&&d>b.div){
        const old=uc.wage??0;uc.wage=Math.max(600,Math.round(old*.75/50)*50);
        (uc.k25p??=[]).push({y:state.year,label:'Descida de divisão: salário −25%',v:uc.wage-old,team:uc.team,k:'desc'});
        ct25Ev(uc,'down','Descida de divisão com '+jrO(uc.team));
        pushNews({kind:'board',mine:true,team:uc.team,text:'Descida de divisão: pela cláusula do teu contrato, o salário baixa 25%, de '+cash(old)+' para '+cash(uc.wage)+' por mês.'});
      }else if(d!=null&&d<b.div)ct25Ev(uc,'up','Subida de divisão com '+jrO(uc.team));
    }
  }catch(e){console.error(e);}
  return out;
})(advanceSeason);

// ---- cronologia do teu treinador (datas a partir desta versão) ----
function ct25Ev(c,k,t){if(!c?.user)return;(c.ev25??=[]).push({d:state.today,k,t});if(c.ev25.length>80)c.ev25.shift();}
function ct25Watch(){
  const uc=state?.coaches?userCoach():null;if(!uc)return;
  const tm=uc.team??-1,nt=uc.nt??'';
  if(!uc.ev25w){uc.ev25w={tm,nt,mv0:uc.moves?.length??0,tr0:uc.trophies?.length??0,nt0:uc.ntTro?.length??0,ntIn:nt};return;}
  const w=uc.ev25w;
  w.mvS??=w.mv0;for(const m of (uc.moves??[]).slice(w.mvS)){if(m.to!=null&&clubs[m.to])ct25Ev(uc,'in','Treinador '+ct25Do(m.to));else if(m.from!=null&&clubs[m.from])ct25Ev(uc,'out','Saiu '+ct25Do(m.from)+(m.reason?' ('+ct25Lc(m.reason)+')':''));}w.mvS=uc.moves?.length??0;w.tm=tm;
  if(nt!==w.nt){if(w.nt)ct25Ev(uc,'out','Deixou a seleção '+nt91De(w.nt));if(nt)ct25Ev(uc,'nt','Selecionador '+nt91De(nt));w.nt=nt;}
  w.trS??=w.tr0;for(const t of (uc.trophies??[]).slice(w.trS))ct25Ev(uc,'t','Ganhou: '+t.label+' com '+jrO(t.team));w.trS=uc.trophies?.length??0;
  w.ntS??=w.nt0;for(const t of (uc.ntTro??[]).slice(w.ntS))ct25Ev(uc,'t','Ganhou: '+(NT92_C[t.k]?.n??t.k)+' '+t.y+' com '+t.c);w.ntS=uc.ntTro?.length??0;
}
moodDay=(prev=>function(day){prev(day);try{ct25Watch();}catch(e){console.error(e);}})(moodDay);

// ---- números da carreira ----
function ct25Tot(c){
  const {rows,tot}=coachTotals(c);let N={w:0,d:0,l:0};try{N=nt20Tot(c);}catch{}
  return {rows,club:tot,nt:N,w:tot.w+N.w,d:tot.d+N.d,l:tot.l+N.l,j:tot.w+tot.d+tot.l+N.w+N.d+N.l};
}
function ct25Goals(c,rows){
  let f=0,a=0,miss=false;
  for(const r of rows){
    if(r.now){const gb=ct25Gb(c.stint);if(gb&&c.team!=null){const g=ct25GoalsOf(c.team);f+=g.f-gb.f;a+=g.a-gb.a;}else if(r.w+r.d+r.l)miss=true;continue;}
    if(r.f!=null){f+=r.f;a+=r.a;}else if(r.w+r.d+r.l)miss=true;
  }
  return {f,a,miss};
}
function ct25Titles(c){return (c.trophies?.length??0)+(c.ntTro?.length??0);}

// ---- características ----
function ct25Disc(team){
  const W={y:1,b:2,r:4};let my=0,mg=0,all=0,ag=0;
  for(const g of seasonGamesAll()){
    let cs=null;
    if(Array.isArray(g.events)){cs=[0,0];for(const e of g.events)if(e.type==='card'){const s=e.team===g.home||e.team==='home'?0:e.team===g.away||e.team==='away'?1:-1;if(s>=0)cs[s]+=W[String(e.color??'y')[0]]??1;}}
    else if(g.sh?.c){cs=[0,0];for(const x of g.sh.c)if(x[1]===0||x[1]===1)cs[x[1]]+=W[x[3]]??1;}
    if(!cs)continue;
    all+=cs[0]+cs[1];ag+=2;
    if(g.home===team){my+=cs[0];mg++;}else if(g.away===team){my+=cs[1];mg++;}
  }
  if(mg<3||!ag)return null;
  const avg=all/ag,mine=my/mg;
  return {v:Math.max(0,Math.min(100,Math.round(50+(avg-mine)/Math.max(.3,avg)*50))),mine,avg};
}
function ct25Squad(team){return state.players.filter(p=>p.team===team&&!p.retired);}
function ct25Chars(c){
  const team=c.team,out=[],own=!!c.user;
  out.push(['Reputação',c.rep,Math.round(c.rep)+'','Sobe com os jogos, as vitórias, os títulos e as subidas; desce com as derrotas, as descidas e os despedimentos. '+ct25RepLvl(c.rep)+'.']);
  if(own){let v=null;try{v=team!=null?pressTone():null;}catch{}out.push(['Relação com a imprensa',v,v==null?'Sem dados':toneWord(v),'Tom da imprensa: resultados recentes e o que dizes nas conferências.']);}
  {let v=null;try{if(team!=null)v=own?famOf(state.tactic):(state.famAI?.[team]?.v??null);}catch{}
   out.push(['Consistência tática',v,ct25Lvl(v),'Entrosamento da equipa com a tática: sobe ao jogar e treinar sempre a mesma forma de jogar.']);}
  {let v=null,t='Sem dados';
   try{if(team!=null){
     if(own){const s=f613Status(team);t=s[0];v={Segura:90,'Estável':70,'Em risco':40,'Crítica':15}[s[0]]??50;}
     else{const fam=owningClub(team);let pay=0;for(const p of state.players)if(!p.retired&&clubs[p.team]&&owningClub(p.team)===fam)pay+=p.wage??0;
       const k=(state.finances[fam]?.balance??0)/Math.max(1,pay);[v,t]=k>=12?[90,'Segura']:k>=6?[70,'Estável']:k>=2?[40,'Em risco']:[15,'Crítica'];}
   }}catch{}
   out.push(['Gestão de finanças',v,t,'Saldo do clube comparado com os salários de um mês: 12 meses ou mais = Segura, 6 = Estável, 2 = Em risco.']);}
  {let d=null;try{if(team!=null)d=ct25Disc(team);}catch{}
   out.push(['Disciplina da equipa',d?.v??null,ct25Lvl(d?.v??null),d?'Cartões por jogo nesta época: '+d.mine.toFixed(1).replace('.',',')+' (média de todas as equipas '+d.avg.toFixed(1).replace('.',',')+'; azul conta 2, vermelho 4).':'Ainda há poucos jogos nesta época.']);}
  if(own){const L=(state.promiseLog??[]).filter(x=>x.status==='kept'||x.status==='broken'),k=L.filter(x=>x.status==='kept').length;
    const v=L.length?Math.round(k/L.length*100):null;
    out.push(['Lealdade para com os jogadores',v,ct25Lvl(v),L.length?'Promessas cumpridas: '+k+' de '+L.length+'.':'Ainda não cumpriste nem quebraste nenhuma promessa.']);}
  {let v=null,sh=0;try{if(team!=null){let y=0,t=0;for(const p of ct25Squad(team)){const n=p.gamesPlayed??0;t+=n;if((p.age??30)<=21)y+=n;}if(t>=20){sh=y/t;v=Math.round(Math.min(100,sh*250));}}}catch{}
   out.push(['Aposta na formação',v,ct25Lvl(v),v==null?'Ainda há poucos jogos nesta época.':'Jogos dados a jogadores até 21 anos: '+Math.round(sh*100)+'% (40% ou mais = muito alta).']);}
  {let v=null,n=0,t=0;try{if(team!=null){const ctry=countries[clubs[owningClub(team)].country];for(const p of ct25Squad(team)){t++;if(p.nationality===ctry)n++;}if(t)v=Math.round(n/t*100);}}catch{}
   out.push(['Preferência por jogadores nacionais',v,ct25Lvl(v),t?n+' de '+t+' jogadores do plantel são do país do clube.':'Sem clube.']);}
  return out;
}
function ct25Bars(L){
  return '<div class="ct25-bars">'+L.map(([l,v,t,why])=>'<div class="ct25-bar" title="'+esc(why)+'"><span>'+esc(l)+'</span><i><b style="width:'+Math.max(0,Math.min(100,v??0))+'%"></b></i><em>'+esc(t)+'</em></div>').join('')+
    '<p class="tr-how">Passa o rato por cima de cada linha para ver de onde vem.</p></div>';
}

// ---- estilo ----
function ct25Style(c){
  if(c.team==null)return null;
  try{
    if(c.user){const t=state.tactic??standardPlan;
      return {sys:(attackSystems[t.organizedAttack]?.label??'').split(' ')[0]||'—',st:[tacticalPhases.attackingTransition.options[t.attackingTransition],tacticalPhases.defensiveTransition.options[t.defensiveTransition]].filter(Boolean).join(' · ')};}
    const p=coachStyle(c.team);return {sys:(attackSystems[p.plan.organizedAttack]?.label??'').split(' ')[0]||'—',st:p.label,hint:p.hint};
  }catch{return null;}
}
function ct25Known(c,T){
  const L=[];
  for(const t of (c.trophies??[]).slice(-3).reverse())L.push('🏆 '+esc(t.label)+' com '+esc(jrO(t.team))+' ('+ct25Ep(t.year)+')');
  for(const t of (c.ntTro??[]).slice(-2).reverse())L.push('🏆 '+esc((NT92_C[t.k]?.n??t.k)+' '+t.y)+' com '+esc(t.c));
  for(const e of (c.ev25??[]).filter(e=>e.k==='up').slice(-2).reverse())L.push('⬆ '+esc(e.t)+' ('+ct25Ep(new Date(e.d).getUTCFullYear()-1)+')');
  const s=ct25Style(c);if(s&&T.j>=10)L.push(c.user?'Jogar em '+esc(s.sys)+': '+esc(String(s.st).toLowerCase()):'Equipas de '+esc(String(s.st).toLowerCase())+' ('+esc(s.sys)+')');
  if(c.user){const P=state.promiseLog??[],k=P.filter(x=>x.status==='kept').length,b=P.filter(x=>x.status==='broken').length;
    if(k>=3&&!b)L.push('Cumprir as promessas que faz aos jogadores');else if(b>=2)L.push('Promessas quebradas aos jogadores ('+b+')');}
  if(T.j>=20&&T.w/T.j>=.7)L.push('Ganhar muito: '+Math.round(100*T.w/T.j)+'% de vitórias');
  const fired=(c.moves??[]).filter(m=>m.reason==='Despedido').slice(-1)[0];if(fired&&clubs[fired.from])L.push('Ter sido despedido '+esc(jrDo(fired.from))+' ('+ct25Ep(fired.year)+')');
  return L.slice(0,6);
}
function ct25Rel(){
  const L=ct25Squad(state.team).map(p=>{let h={s:60,reasons:[]};try{h=hapOf(p);}catch{}return {p,s:h.s,r:h.reasons??[]};}).sort((a,b)=>b.s-a.s);
  const op=s=>s>=80?['Muito boa','pos']:s>=65?['Boa','pos']:s>=45?['Normal','']:s>=30?['Fraca','neg']:['Má','neg'];
  const row=(x,sign)=>{const o=op(x.s),why=(x.r.find(r=>r[0]===sign)??x.r[0])?.[1]??'';return '<tr><td>'+playerLink(x.p)+'</td><td class="'+o[1]+'">'+o[0]+'</td><td class="muted">'+esc(why)+'</td></tr>';};
  const top=L.slice(0,3),bot=L.slice(-3).reverse().filter(x=>!top.includes(x));
  return '<div class="ct25-in"><div class="ct25-lab">Melhor opinião</div><table class="fx-table ct25-rt"><tbody>'+top.map(x=>row(x,'+')).join('')+'</tbody></table>'+
    '<div class="ct25-lab">Pior opinião</div><table class="fx-table ct25-rt"><tbody>'+bot.map(x=>row(x,'-')).join('')+'</tbody></table></div>';
}

// ---- historial e cronologia ----
function ct25Stints(c){
  const out=[];let cur=null;
  for(const m of c.moves??[]){
    if(m.to!=null){if(cur&&cur.y1==null)cur.y1=m.year;cur={team:m.to,y0:m.year,y1:null};out.push(cur);}
    else if(m.from!=null&&cur&&cur.team===m.from&&cur.y1==null)cur.y1=m.year;
    else if(m.from!=null&&clubs[m.from]&&!out.some(s=>s.team===m.from))out.push({team:m.from,y0:m.year,y1:m.year});
  }
  for(const s of out)if(s.y1==null&&s.team!==c.team)s.y1=s.y0;
  if(c.team!=null&&!out.some(s=>s.team===c.team&&s.y1==null))out.push({team:c.team,y0:c.stint?.year??state.year,y1:null});
  const nts=new Map();for(const r of c.ntHist??[]){const x=nts.get(r.c)??{nt:r.c,y0:r.y,y1:r.y};x.y0=Math.min(x.y0,r.y);x.y1=Math.max(x.y1,r.y);nts.set(r.c,x);}
  if(c.nt){const since=state.nt20?.m?.[c.nt]?.since??state.year;const x=nts.get(c.nt)??{nt:c.nt,y0:since};x.y0=Math.min(x.y0??since,since);x.y1=null;nts.set(c.nt,x);}
  return [...out,...nts.values()].sort((a,b)=>(b.y1??9999)-(a.y1??9999)||b.y0-a.y0);
}
function ct25Chrono(c){
  const E=[];
  for(const e of c.ev25??[])E.push({d:e.d,k:e.k,t:e.t,lab:ct25Date(e.d)});
  const w=c.user?c.ev25w:null,mv=w?(c.moves??[]).slice(0,w.mv0):(c.moves??[]),tr=w?(c.trophies??[]).slice(0,w.tr0):(c.trophies??[]),nt=w?(c.ntTro??[]).slice(0,w.nt0):(c.ntTro??[]);
  for(const m of mv){if(m.to!=null&&clubs[m.to])E.push({d:Date.UTC(m.year,8,1),k:'in',t:'Treinador '+jrDo(m.to)+(m.reason&&m.reason!=='Contratado'?' ('+ct25Lc(m.reason)+')':''),lab:ct25Ep(m.year)});
    else if(m.from!=null&&clubs[m.from])E.push({d:Date.UTC(m.year,8,2),k:'out',t:'Saiu '+jrDo(m.from)+(m.reason?' ('+ct25Lc(m.reason)+')':''),lab:ct25Ep(m.year)});}
  if(c.team!=null&&!mv.some(m=>m.to===c.team)&&!(c.ev25??[]).some(e=>e.k==='in'&&e.t.endsWith(club(c.team))))E.push({d:c.hiredDay??Date.UTC(c.stint?.year??state.year,8,1),k:'in',t:'Treinador '+jrDo(c.team),lab:c.hiredDay!=null?ct25Date(c.hiredDay):ct25Ep(c.stint?.year??state.year)});
  for(const t of tr)E.push({d:Date.UTC(t.year+1,5,30),k:'t',t:'Ganhou: '+t.label+' com '+jrO(t.team),lab:ct25Ep(t.year)});
  for(const t of nt)E.push({d:Date.UTC(t.y,9,20),k:'t',t:'Ganhou: '+(NT92_C[t.k]?.n??t.k)+' '+t.y+' com '+t.c,lab:String(t.y)});
  if(w&&w.ntIn&&c.nt===w.ntIn&&!(c.ev25??[]).some(e=>e.k==='nt'))E.push({d:Date.UTC(state.nt20?.m?.[c.nt]?.since??state.year,0,1),k:'nt',t:'Selecionador '+nt91De(c.nt),lab:String(state.nt20?.m?.[c.nt]?.since??'')});
  if(!c.user&&c.nt)E.push({d:Date.UTC(state.nt20?.m?.[c.nt]?.since??state.year,0,1),k:'nt',t:'Selecionador '+nt91De(c.nt),lab:String(state.nt20?.m?.[c.nt]?.since??'')});
  return E.sort((a,b)=>b.d-a.d);
}

// ---- abas ----
function ct25Hero(c){
  const T=ct25Tot(c),team=c.team,age=c.birth?state.year-Number(c.birth.slice(0,4)):null;
  const tint=team!=null?crestTint(team).club:c.nt?(NT607_COL[c.nt]??['#2b3a4f'])[0]:'#2b3a4f';
  const fun=[team!=null?'<button class="plink" data-act="club" data-id="'+team+'">'+esc(club(team))+'</button>':'Sem clube'];
  if(c.nt)fun.push('Selecionador '+esc(nt91De(c.nt)));
  const tile=(v,l,x)=>'<div class="fx-tile'+(x?' '+x:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const ico=team!=null?crestBadge(team,64):c.nt?'<span class="ct25-flag">'+flagIcon(c.nt)+'</span>':'<span class="pp-num">🎽</span>';
  return '<section class="fx-hero co-hero ct25-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+ico+'<div><span class="fx-kicker">'+(c.user?'O teu perfil de treinador':'Treinador')+'</span><h2>'+esc(coachName(c))+'</h2>'+
    '<p class="ck-sub">'+natCell(c.nationality)+(age?' · '+age+' anos':'')+' · '+fun.join(' · ')+'</p>'+
    '<div class="hero-stars">'+starRow(repStars(c.rep))+' <small class="muted">Reputação '+Math.round(c.rep)+'/100 · '+ct25RepLvl(c.rep)+'</small></div></div></div>'+
    '<div class="fx-tiles">'+tile(T.j,'Jogos')+tile(T.w,'Vitórias')+tile(T.d,'Empates')+tile(T.l,'Derrotas','d')+tile(ct25Titles(c),'Títulos')+'</div></section>';
}
function ct25Main(c){
  const T=ct25Tot(c),s=ct25Style(c),team=c.team;
  const fn=[];if(team!=null)fn.push('Treinador '+esc(jrDo(team)));if(c.nt)fn.push('Selecionador '+esc(nt91De(c.nt)));
  const fact=(l,v)=>'<div><span>'+l+'</span><b>'+v+'</b></div>';
  const facts='<section class="fx-month ct25-facts"><div class="ct25-fl">'+fact('Nascimento',c.birth?c.birth.split('-').reverse().join('/'):'—')+fact('Funções',fn.join(' · ')||'Sem clube')+
    fact('Sistema',s?esc(s.sys):'—')+fact('Estilo',s?esc(s.st):'—')+'</div></section>';
  const chars='<section class="fx-month"><header><span>Características</span><small>tiradas da carreira</small></header>'+ct25Bars(ct25Chars(c))+'</section>';
  const K=ct25Known(c,T);
  let known='<section class="fx-month"><header><span>Conhecido por</span></header><div class="ct25-in">'+(K.length?'<ul class="ct25-known">'+K.map(x=>'<li>'+x+'</li>').join('')+'</ul>':'<p class="muted">Ainda não se sabe muito sobre este treinador.</p>');
  if(c.user&&team!=null){
    let pend=false;try{pend=(state.ix?.pending??[]).some(x=>/press/.test(String(x?.kind??x?.type??x?.k??'')));}catch{}
    let tone=null;try{tone=pressTone();}catch{}
    known+='<div class="ct25-lab">Conferências de imprensa</div><div>'+(pend?'Conferência de imprensa por fazer':'Sem conferências por fazer')+(tone!=null?' · tom da imprensa: '+toneWord(tone).toLowerCase():'')+'</div>';
  }
  known+='</div></section>';
  let third;
  if(c.user&&team!=null)third='<section class="fx-month"><header><span>Relações</span><small>no plantel</small></header>'+ct25Rel()+'</section>';
  else if(c.user)third='<section class="fx-month"><header><span>Relações</span></header><div class="ct25-in"><p class="muted">Sem clube neste momento.</p><button data-act="tab" data-id="'+tabs.indexOf('Centro de emprego')+'">Ver o Centro de emprego ›</button></div></section>';
  else third='<section class="fx-month"><header><span>Estilo de jogo</span></header><div class="ct25-in">'+(s?'<p><b>'+esc(s.st)+'</b> · '+esc(s.sys)+'</p><p class="muted">'+esc(s.hint??'')+'</p>':'<p class="muted">Sem clube neste momento.</p>')+'</div></section>';
  const St=ct25Stints(c).slice(0,6);
  const yr=x=>x.y1==null?x.y0+' –':x.y1===x.y0?String(x.y0):x.y0+' – '+x.y1;
  const hist='<section class="fx-month"><header><span><button class="plink" data-ct25="his">Historial ›</button></span></header><div class="ct25-in"><table class="fx-table ct25-rt"><tbody>'+
    (St.length?St.map(x=>'<tr><td>'+yr(x)+'</td><td>'+(x.nt?flagIcon(x.nt)+' '+esc(x.nt):crestBadge(x.team,18)+' <button class="plink" data-act="club" data-id="'+x.team+'">'+esc(club(x.team))+'</button>')+'</td><td class="muted">'+(x.nt?'Selecionador':'Treinador')+'</td></tr>').join(''):'<tr><td class="muted">Ainda sem clubes.</td></tr>')+'</tbody></table></div></section>';
  const E=ct25Chrono(c).slice(0,7);
  const chrono='<section class="fx-month"><header><span>Cronologia</span></header><div class="ct25-tl">'+(E.length?E.map(e=>'<div class="'+(e.k==='t'?'t':e.k==='out'||e.k==='down'?'r':'')+'"><span>'+esc(e.t)+'</span><small>'+esc(e.lab)+'</small></div>').join(''):'<p class="muted">Ainda sem acontecimentos.</p>')+'</div></section>';
  const Gs=ct25Goals(c,T.rows),pct=T.j?Math.round(100*T.w/T.j)+'%':'—',star=Gs.miss?'<sup title="Os golos só contam a partir da V6.25">*</sup>':'';
  const kv=(l,v)=>'<div><span>'+l+'</span><b>'+v+'</b></div>';
  const data='<section class="fx-month"><header><span>Dados da carreira</span><small>clubes e seleções</small></header><div class="ct25-kv">'+kv('Jogos',T.j)+kv('Golos marcados (clubes)',Gs.f+star)+kv('Vitórias',T.w)+kv('Golos sofridos (clubes)',Gs.a+star)+
    kv('Empates',T.d)+kv('Diferença',(Gs.f-Gs.a>0?'+':'')+(Gs.f-Gs.a))+kv('Derrotas',T.l)+kv('% de vitórias',pct)+'</div></section>';
  return facts+'<div class="ct25-g3">'+chars+known+third+'</div><div class="ct25-g3">'+hist+chrono+data+'</div>';
}
function ct25Security(){
  const v=boardSatisfaction(),st=state.bdLadder?.stage??0;
  const lab=st>=2?['Último aviso','neg']:st>=1?['Voto de confiança','warn']:v>=70?['Segura','pos']:v>=50?['Estável','pos']:v>=30?['Em risco','warn']:['Muito em risco','neg'];
  return {v,lab};
}
function ct25Goal(c){
  try{
    const g=ct25G(c.team);if(g<0)return null;
    let t=null;if(c.user&&state.board?.team===c.team&&Number.isFinite(state.board.target))t=state.board.target;else t=expectedPlace(c.team)?.exp??null;
    const p=ct25Pos(c.team);
    return {comp:leagues[g],goal:t==null?'—':t===1?'Ser campeão':'Acabar nos '+t+' primeiros',pos:p?.pos?p.pos+'.º lugar':'Por começar'};
  }catch{return null;}
}
function ct25Contract(c){
  const own=!!c.user,team=c.team,row=(l,v,x)=>'<div class="ct25-row"><span>'+l+'</span><b'+(x?' class="'+x+'"':'')+'>'+v+'</b></div>';
  let h='';
  if(team!=null){
    const G=ct25Goal(c),k=ct25Terms(c);
    let c1='<div><h4>'+crestBadge(team,20)+' '+esc(club(team))+'</h4><div class="ct25-big">Treinador</div><div class="muted">Contrato de 1 época · renova-se no fim de cada época se a direção quiser</div>';
    if(own)c1+='<div class="ct25-big gold">'+cash(c.wage)+' / mês</div><div class="muted">'+cash(c.wage*12)+' por ano</div>';
    c1+=row('Treinador desde',c.hiredDay!=null?ct25Date(c.hiredDay):'—')+row('Contrato até','30/06/'+((c.contractEnd??state.year)+1))+'</div>';
    let c2='<div><h4>Objetivo da direção</h4>'+(G?row(esc(G.comp),esc(G.goal))+row('Situação',esc(G.pos)):'<p class="muted">—</p>');
    if(own){const S=ct25Security();c2+='<h4>Segurança no emprego</h4><div class="ct25-meter"><i style="width:'+S.v+'%"></i></div><div><b class="'+S.lab[1]+'">'+S.lab[0]+'</b> <span class="muted">· confiança da direção '+S.v+'/100</span></div>';}
    c2+='</div>';
    let c3='';
    if(own){
      const P=(c.k25p??[]).slice(-4).reverse();
      c3='<div><h4>Prémios</h4>'+row('Ser campeão (liga)',cash(k.camp))+row('Ganhar uma taça',cash(k.taca))+row('Ganhar uma supertaça',cash(k.sup))+
        '<h4>Cláusulas</h4>'+row('Indemnização se fores despedido','3 meses ('+cash(k.ind)+')')+row('Redução do salário se o clube descer',k.desc+'%')+
        (P.length?'<h4>Recebido</h4>'+P.map(x=>row(esc(x.label)+' <small class="muted">'+ct25Ep(x.y)+'</small>',(x.v>0?'':'')+cash(x.v),x.v<0?'neg':'pos')).join(''):'')+'</div>';
    }
    h+='<section class="fx-month"><header><span>Contrato com o clube</span></header><div class="ct25-ct'+(own?'':' two')+'">'+c1+c2+c3+'</div></section>';
  }else if(own){
    h+='<section class="fx-month"><header><span>Contrato com o clube</span></header><div class="ct25-in"><p>Estás sem clube.</p><button data-act="tab" data-id="'+tabs.indexOf('Centro de emprego')+'">Ver o Centro de emprego ›</button></div></section>';
  }
  if(c.nt){
    const cc=c.nt,e=state.nt20?.m?.[cc],T=NT20_T[nt20Tier(cc)],S=own?state.nt21:null;
    let d1='<div><h4>'+flagIcon(cc)+' '+esc(cc)+'</h4><div class="ct25-big">Selecionador</div><div class="muted">Contrato até ao '+esc(nt20TargetLabel(e?.t))+'</div>';
    if(own)d1+='<div class="ct25-big gold">'+cash(c.ntWage??0)+' / mês</div><div class="muted">pago pela federação</div>';
    d1+=row('Selecionador desde',e?.since??'—')+'</div>';
    let d2='<div><h4>Objetivo da federação</h4>'+row(esc(nt20TargetLabel(e?.t)),esc(T?.goal??'—'));
    if(S){const v=Math.round(S.conf??60);d2+='<h4>Confiança da federação</h4><div class="ct25-meter"><i style="width:'+v+'%"></i></div><div><b>'+v+'</b> <span class="muted">/ 100 · a renovação depende do objetivo</span></div>';}
    d2+='</div>';
    let d3='';
    if(own)d3='<div><h4>Total por mês</h4>'+(team!=null?row(esc(club(team)),cash(c.wage)):'')+row('Federação',cash(c.ntWage??0))+row('Total',cash((team!=null?c.wage:0)+(c.ntWage??0)),'gold')+'</div>';
    h+='<section class="fx-month"><header><span>Contrato com a federação</span><small>'+esc(cc)+'</small></header><div class="ct25-ct'+(own?'':' two')+'">'+d1+d2+d3+'</div></section>';
  }
  if(!h)h='<section class="fx-month"><div class="ct25-in"><p class="muted">Sem contrato neste momento.</p></div></section>';
  return h;
}
function ct25History(c){
  const {rows}=coachTotals(c);
  const old=new Map((state.history??[]).map(r=>[r.year+'|'+r.team,r]));
  const R=rows.slice().reverse().map(r=>{
    const j=r.w+r.d+r.l;let comp='—',pos='—';
    if(r.now){const p=ct25Pos(r.team);if(p&&p.g>=0){comp=leagues[p.g];pos=p.pos?p.pos+'.º <small class="muted">agora</small>':'—';}}
    else if(r.g!=null&&r.g>=0){comp=leagues[r.g]??'—';pos=r.pos?r.pos+'.º':'—';}
    else if(c.user){const h=old.get(r.year+'|'+r.team);if(h){comp=h.competition??'—';pos=h.place?h.place+'.º':'—';}}
    const tt=(c.trophies??[]).filter(t=>t.year===r.year&&t.team===r.team).map(t=>'🏆 '+esc(t.label)).join('<br>')||'—';
    return '<tr><td>'+ct25Ep(r.year)+(r.now?' <small class="muted">(em curso)</small>':'')+'</td><td>'+crestBadge(r.team,18)+' <button class="plink" data-act="club" data-id="'+r.team+'">'+esc(club(r.team))+'</button></td><td>'+esc(comp)+'</td><td>'+pos+'</td><td>'+j+'</td><td>'+r.w+'</td><td>'+r.d+'</td><td>'+r.l+'</td><td>'+(j?Math.round(100*r.w/j)+'%':'—')+'</td><td class="ct25-tt">'+tt+'</td></tr>';
  }).join('');
  const sec1='<section class="fx-month"><header><span>Histórico de trabalho</span><small>clubes, época a época</small></header>'+(R?'<div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>Equipa</th><th>Competição</th><th>Posição</th><th>J</th><th>V</th><th>E</th><th>D</th><th>%</th><th>Títulos</th></tr></thead><tbody>'+R+'</tbody></table></div>':'<p class="fx-empty">Ainda sem jogos por clubes.</p>')+'</section>';
  const N=(c.ntHist??[]).slice().reverse();
  const sec2='<section class="fx-month"><header><span>Seleções</span><small>provas como selecionador</small></header>'+(N.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Prova</th><th>Seleção</th><th>Resultado</th><th>J</th><th>V</th><th>E</th><th>D</th></tr></thead><tbody>'+
    N.map(r=>'<tr><td>'+esc((NT92_C[r.k]?.s??r.k)+' '+r.y)+'</td><td>'+flagIcon(r.c)+' '+esc(r.c)+'</td><td>'+(r.pl===1?'🏆 Campeão':r.pl?r.pl+'.º lugar':'—')+'</td><td>'+(r.w+r.d+r.l)+'</td><td>'+r.w+'</td><td>'+r.d+'</td><td>'+r.l+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">'+(c.nt?'Ainda sem provas acabadas como selecionador '+esc(nt91De(c.nt))+'.':'Nunca foi selecionador.')+'</p>')+'</section>';
  const M=(c.moves??[]).slice().reverse();
  const sec3='<section class="fx-month"><header><span>Entradas e saídas</span><small>clubes</small></header>'+(M.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Época</th><th>Movimento</th><th>Motivo</th></tr></thead><tbody>'+
    M.map(m=>'<tr><td>'+ct25Ep(m.year)+'</td><td>'+(m.to!=null&&clubs[m.to]?'Entra n'+(jrFem(m.to)?'a ':'o ')+esc(club(m.to)):m.from!=null&&clubs[m.from]?'Sai '+esc(jrDo(m.from)):'—')+'</td><td>'+esc(m.reason??'')+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">Sem movimentos.</p>')+'</section>';
  return sec1+'<div class="ct25-g2">'+sec2+sec3+'</div>';
}
function ct25Page(c,back){
  try{ct25Watch();}catch(e){console.error(e);}
  const own=!!c.user,cur=CT25.tab;
  const T3=[['pri','Principal'],['con',own?'Meu contrato':'Contrato'],['his',own?'Meu histórico':'Histórico']];
  const nav='<div class="pp-nav ct25-nav">'+(back?'<button data-coach-back="1">← Voltar</button>':'')+T3.map(([k,v])=>'<button data-ct25="'+k+'"'+(cur===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  let body='';
  try{body=cur==='con'?ct25Contract(c):cur==='his'?ct25History(c):ct25Main(c);}catch(e){console.error(e);body='<p class="fx-empty">Erro a mostrar esta página.</p>';}
  return '<div class="fx-page ct25-page">'+ct25Hero(c)+nav+body+'</div>';
}
coachView=function(){
  try{ensureCoaches();}catch{}
  const c=userCoach();
  return c?ct25Page(c,false):'<p class="fx-empty">Sem treinador.</p>';
};
coachPage=function(c){return ct25Page(c,true);};

// ---- Centro de emprego ----
function ce25Offers(){
  const out=[];if(!state?.coaches)return out;
  const u=unemp();
  if(u)for(const o of u.offers??[])out.push({kind:'ue',team:o.team,exp:o.expires});
  else for(const o of state.coachJobOffers??[])out.push({kind:'cv',team:o.team,exp:o.expires});
  const S=state.nt21;if(S?.inv&&state.today<=S.inv.exp)out.push({kind:'nt',c:S.inv.c,exp:S.inv.exp});
  return out;
}
function ce25Fav(v){
  const t=cvTarget(v.team),star=clubStarValue(v.team);let best=null,bs=-1e9;
  for(const c of state.coaches??[]){
    if(c.user||(v.asked??[]).includes(c.id))continue;let sc;
    if(c.team==null){if(c.leftTeam===v.team||state.today-(c.freeSince??0)<7*DAY||Math.abs(c.rep-t)>25)continue;sc=34-Math.abs(c.rep-t);}
    else{
      if(c.team===v.team||parentOf.has(c.team)||cvOf(c.team))continue;
      if(clubStarValue(c.team)>=star-.25)continue;
      if(clubs[c.team].country!==clubs[v.team].country&&c.rep<60)continue;
      if((c.hiredDay??-1e15)>state.today-120*DAY)continue;
      if(c.rep<t-15||c.rep>t+30)continue;
      sc=39-Math.abs(c.rep-t)*.8;
    }
    if(sc>bs){bs=sc;best=c;}
  }
  return best;
}
function ce25Chance(v){
  const uc=userCoach();if(!uc)return ['x','Não',''];
  const u=unemp(),rep=uc.rep??0,t=cvTarget(v.team),need=Math.round(t-15);
  if((u?u.offers??[]:state.coachJobOffers??[]).some(o=>o.team===v.team))return ['a','Convidou-te','responde em cima'];
  if(state.nt21?.noClub)return ['x','Não','não queres convites de clubes'];
  if(v.userAsked)return ['x','Não','já te convidou antes'];
  if(u&&u.old===v.team)return ['x','Não','foi o teu clube'];
  if(state.cvLeft===v.team)return ['x','Não','saíste deste clube'];
  if(!u&&owningClub(v.team)===owningClub(state.team))return ['x','Não','é o teu clube'];
  if(!cvLocal(v.team)&&rep<40)return ['x','Não','clube estrangeiro: precisas de 40'];
  if(!u&&clubStarValue(v.team)<=clubStarValue(state.team))return ['x','Não','não é maior do que o teu clube'];
  if(!u&&(uc.hiredDay??state.today)>state.today-150*DAY)return ['x','Não','só a partir de '+ct25Date((uc.hiredDay??state.today)+150*DAY)];
  if(rep>=t)return ['a','Boa','pedem '+need];
  if(rep>=t-15)return ['b','Possível','pedem '+need];
  if(rep>=t-22)return v.applied?['c','Fraca','a candidatura ajuda']:['c','Fraca','só se te candidatares'];
  return ['x','Não','pedem '+need];
}
function ce25NtChance(c){
  const uc=userCoach(),S=state.nt21;if(!uc)return ['x','Não',''];
  if(uc.nt)return ['x','Não','já és selecionador '+nt91De(uc.nt)];
  if(S?.mode==='clube')return ['x','Não','escolheste «Só clube»'];
  let ok=false,need=0;try{ok=nt21Can(c);need=nt21Need(c);}catch{}
  return ok?['a','Boa','a federação aceita logo']:['x','Não','pedem '+need];
}
function ce25Rows(){
  const R=[];
  for(const v of cvList()){
    if(clubCoach(v.team)||!clubs[v.team])continue;
    const p=ct25Pos(v.team),ch=ce25Chance(v);
    R.push({kind:'club',v,team:v.team,ctry:clubs[v.team].country,comp:p&&p.g>=0?leagues[p.g]:'—',pos:p?.pos??null,since:v.since,ch,star:clubStarValue(v.team)});
  }
  for(const [c,e] of Object.entries(state.nt20?.m??{})){
    if(!(e?.int&&e.int>=state.today))continue;
    R.push({kind:'nt',c,ctry:countries.indexOf(c),comp:'Seleções',pos:null,until:e.int,ch:ce25NtChance(c),star:5-nt20Tier(c)});
  }
  const O={a:0,b:1,c:2,x:3};
  return R.sort((a,b)=>O[a.ch[0]]-O[b.ch[0]]||b.star-a.star);
}
function ce25View(){
  try{ensureCoaches();}catch{}
  const uc=userCoach(),rep=Math.round(uc?.rep??0),Off=ce25Offers();
  const hero='<section class="fx-hero" style="--h:'+(state.team!=null&&!unemp()?crestTint(state.team).club:'#2b3a4f')+'"><div class="fx-hero-id"><span class="pp-num">💼</span><div><span class="fx-kicker">Carreira</span><h2>Centro de emprego</h2>'+
    '<p class="ck-sub">Convites e vagas de treinador em clubes e seleções · a tua reputação '+rep+'/100</p></div></div></section>';
  let offers='';
  if(Off.length){
    offers='<section class="fx-month"><header><span>Convites para ti</span><small>'+Off.length+' por responder</small></header><div class="ce25-offers">'+Off.map(o=>{
      if(o.kind==='nt'){const T=NT20_T[nt20Tier(o.c)];return '<div class="ce25-offer"><span class="ce25-fl">'+flagIcon(o.c)+'</span><div><b>'+esc(o.c)+'</b><small>Seleção · objetivo «'+esc(T?.goal??'')+'» · responde até '+ct25Date(o.exp)+'</small></div>'+
        '<span class="muted">'+(uc?.nt?'Aceitar = deixas a seleção '+esc(nt91De(uc.nt)):'Querem-te como selecionador')+'</span><button class="primary" data-nt21-acc="'+esc(o.c)+'">Aceitar</button><button data-nt21-ref="'+esc(o.c)+'">Recusar</button></div>';}
      const g=ct25G(o.team),a=o.kind==='ue'?'ue':'cv';
      return '<div class="ce25-offer">'+crestBadge(o.team,30)+'<div><b>'+esc(club(o.team))+'</b><small>'+esc(leagues[g]??'')+' · '+esc(countries[clubs[o.team].country])+' · '+clubStars(o.team)+' · responde até '+ct25Date(o.exp)+'</small></div>'+
        '<span class="muted">'+(o.kind==='cv'?'Querem-te como treinador · '+esc(jrO(state.team))+' recebe indemnização':'Querem-te como treinador')+'</span><button class="primary" data-'+a+'-accept="'+o.team+'">Aceitar</button><button data-'+a+'-refuse="'+o.team+'">Recusar</button></div>';
    }).join('')+'</div></section>';
  }
  const all=ce25Rows();
  let L=all;
  if(CE25.f==='club')L=L.filter(r=>r.kind==='club');else if(CE25.f==='nt')L=L.filter(r=>r.kind==='nt');
  if(CE25.c!=='')L=L.filter(r=>String(r.ctry)===CE25.c);
  if(CE25.ok)L=L.filter(r=>r.ch[0]!=='x');
  const cts=[...new Set(all.map(r=>r.ctry))].filter(i=>i>=0).sort((a,b)=>countries[a].localeCompare(countries[b],'pt'));
  const fb=(k,v)=>'<button data-ce25-f="'+k+'"'+(CE25.f===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>';
  const filters='<div class="ce25-filters">'+fb('all','Tudo')+fb('club','Clubes')+fb('nt','Seleções')+
    '<select data-ce25-c aria-label="País"><option value="">Todos os países</option>'+cts.map(i=>'<option value="'+i+'"'+(CE25.c===String(i)?' selected':'')+'>'+esc(countries[i])+'</option>').join('')+'</select>'+
    '<label><input type="checkbox" data-ce25-ok'+(CE25.ok?' checked':'')+'> Só onde tenho hipótese</label></div>';
  const rows=L.map(r=>{
    const ch='<span class="ce25-ch '+r.ch[0]+'">'+r.ch[1]+'</span>'+(r.ch[2]?' <small class="muted">'+esc(r.ch[2])+'</small>':'');
    if(r.kind==='nt'){
      const act=r.ch[0]==='a'?'<button class="mk-mini" data-nt21="apply:'+esc(r.c)+'">Candidatar-me</button>':'<span class="muted">—</span>';
      return '<tr><td>'+flagIcon(r.c)+' <button class="plink" data-nat91="'+esc(r.c)+'">'+esc(r.c)+'</button></td><td>'+flagIcon(r.c)+'</td><td>Seleções</td><td>—</td><td>Selecionador <small class="muted">(interino)</small></td><td>interino até '+ct25Date(r.until)+'</td><td><span class="muted">—</span></td><td>'+ch+'</td><td>'+act+'</td></tr>';
    }
    const v=r.v,fav=ce25Fav(v),off=r.ch[1]==='Convidou-te';
    const act=off?'<span class="muted">responde em cima</span>':v.applied?'<span class="mk-st mk-lista">Candidatura enviada</span>':r.ch[0]==='x'?'<span class="muted">—</span>':'<button class="mk-mini" data-cv-apply="'+v.team+'">Candidatar-me</button>';
    return '<tr><td>'+crestBadge(v.team,18)+' <button class="plink" data-act="club" data-id="'+v.team+'">'+esc(club(v.team))+'</button></td><td>'+flagIcon(countries[r.ctry])+'</td><td>'+esc(r.comp)+'</td><td>'+(r.pos?r.pos+'.º':'—')+'</td><td>Treinador <small class="muted">'+(/^sa/.test(v.why??'')?'(o treinador saiu)':'(despediu o treinador)')+'</small></td><td>'+ct25Date(v.since)+'</td>'+
      '<td>'+(fav?coachLink(fav)+' <small class="muted">('+Math.round(fav.rep)+(fav.team!=null?' · '+esc(club(fav.team)):' · livre')+')</small>':'<span class="muted">treinador novo</span>')+'</td><td>'+ch+'</td><td>'+act+'</td></tr>';
  }).join('');
  const vac='<section class="fx-month ce25-sec"><header><span>Vagas abertas</span><small>'+all.length+' no total · '+L.length+' na lista</small></header>'+filters+
    (L.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Equipa</th><th>País</th><th>Divisão</th><th>Pos.</th><th>Vaga</th><th>Aberta</th><th>Principal candidato</th><th>A tua hipótese</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>':
      '<p class="fx-empty">'+(all.length?'Nenhuma vaga com estes filtros.':'Neste momento nenhum clube nem seleção anda à procura de treinador.')+'</p>')+
    '<p class="tr-how">Cada clube decide em 5 a 12 dias: um treinador livre, um treinador de um clube mais pequeno (que paga indemnização) ou tu, se a tua reputação chegar (as estrelas do clube × 18, menos 15; candidatar-te baixa mais 7). Clubes de outro país só a partir de reputação 40. '+
    (unemp()?'Sem clube, candidatar-te aumenta a hipótese de te escolherem.':'Com clube, só clubes maiores e depois de 150 dias no clube; se te candidatares, a tua direção vai saber e não vai gostar.')+' As seleções com selecionador interino aceitam logo quem tiver a reputação pedida.</p></section>';
  return '<div class="fx-page ce25-page">'+hero+offers+vac+'</div>';
}
// Mercado › Treinadores livres e quadro «Sem clube» já não mostram as vagas (estão no Centro de emprego)
cvSection=function(){return '';};
// menu lateral: «Centro de emprego» por baixo de «Treinador», com os convites por responder
function ce25Badge(){const n=ce25Offers().length;return n?'<span class="side-badge" aria-label="'+n+(n===1?' convite':' convites')+'">'+n+'</span>':'';}
sideNav=(prev=>function(){
  try{fixNav();const g=navGroups.find(x=>x[0]==='Carreira');if(g&&!g[1].includes('Centro de emprego')){const i=g[1].indexOf('Treinador');g[1].splice(i<0?g[1].length:i+1,0,'Centro de emprego');}}catch(e){console.error(e);}
  let h=prev();
  try{const i=tabs.indexOf('Centro de emprego');h=h.replace(new RegExp('(<button data-act="tab" data-id="'+i+'"[^>]*>Centro de emprego)(?!<span class="side-badge)'),'$1'+ce25Badge());}catch(e){console.error(e);}
  return h;
})(sideNav);
nt23Nav=(prev=>function(c){
  let h=prev(c);
  try{
    const i=tabs.indexOf('Centro de emprego'),cur=tab==='Centro de emprego'&&!NT23.on;
    const b='<button data-act="tab" data-id="'+i+'"'+(cur?' aria-current="page"':'')+'>Centro de emprego'+ce25Badge()+'</button>';
    h=h.replace(/<button data-nt23-pg="vagas"[^>]*>[^<]*<\/button>/,'');
    h=h.replace(/(<button data-nt23-pg="coach"[^>]*>[^<]*<\/button>)/,'$1'+b);
  }catch(e){console.error(e);}
  return h;
})(nt23Nav);
renderView=(prev=>function(){
  prev();
  try{
    if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary)return;
    if(tab==='Treinador'&&coachPageId==null&&playerPageId==null){
      const s=document.querySelector('.app-content .nt23-cq');
      if(s){if(CT25.tab!=='con')s.remove();else document.querySelector('.ct25-page')?.appendChild(s);}
    }
    if(tab==='Centro de emprego'&&!NT23.on)document.querySelector('.app-content .ue-panel')?.remove();
    const ue=document.querySelector('.ue-panel .ue-body');
    if(ue&&!ue.querySelector('.ce25-go'))ue.insertAdjacentHTML('beforeend','<div class="actions ce25-go"><button data-act="tab" data-id="'+tabs.indexOf('Centro de emprego')+'">Ver as vagas no Centro de emprego ›</button></div>');
  }catch(e){console.error(e);}
})(renderView);
window.addEventListener('click',e=>{
  if(!state)return;
  const t=e.target.closest?.('[data-ct25],[data-ce25-f],[data-coach],[data-mk="coaches"]');if(!t)return;
  if(t.matches('[data-coach]')){CT25.tab='pri';return;}
  if(t.matches('[data-mk="coaches"]')){
    if(!/procura/.test(t.textContent))return;
    e.preventDefault();e.stopImmediatePropagation();
    tab='Centro de emprego';playerPageId=null;coachPageId=null;try{NT23.on=false;}catch{}
    render();return;
  }
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.ct25){CT25.tab=t.dataset.ct25;render();document.querySelector('.app-content')?.scrollTo?.(0,0);return;}
  if(t.dataset.ce25F){CE25.f=t.dataset.ce25F;render();return;}
},true);
// correção (desde a V6.22): durante um jogo ao vivo da seleção a tua equipa é provisória e não está em nenhuma liga;
// o calendário (teamCalendar, nextFixtureInfo) pedia a liga «−1» e a ação parava a meio
leagueSchedule=(prev=>function(g){if(!Array.isArray(state?.groups?.[g]))return [];return prev(g);})(leagueSchedule);
window.addEventListener('change',e=>{
  const t=e.target;if(!state||!t?.matches)return;
  if(t.matches('[data-ce25-c]')){CE25.c=t.value;render();}
  else if(t.matches('[data-ce25-ok]')){CE25.ok=t.checked;render();}
},true);
"""

CSS = r"""
/* ===== V6.25 · Perfil do treinador e Centro de emprego ===== */
#app .ct25-nav{margin:10px 0 12px}
#app .ct25-fl{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:10px 14px}
#app .ct25-fl span,#app .ct25-lab{display:block;font-size:.7rem;color:#9aa3b5;font-weight:800;letter-spacing:.06em;text-transform:uppercase}
#app .ct25-lab{margin:10px 0 3px}
#app .ct25-g3{display:grid;grid-template-columns:1.15fr 1fr 1fr;gap:12px;margin-top:12px;align-items:stretch}
#app .ct25-g2{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px;align-items:start}
#app .ct25-g3>section,#app .ct25-g2>section{margin:0}
#app .ct25-in{padding:8px 14px 12px}
#app .ct25-bars{padding:8px 14px 10px}
#app .ct25-bar{display:grid;grid-template-columns:1fr 120px 82px;gap:10px;align-items:center;padding:3px 0;cursor:help}
#app .ct25-bar i{display:block;height:8px;border-radius:6px;background:rgba(255,255,255,.1);overflow:hidden}
#app .ct25-bar i b{display:block;height:100%;background:#f5a524;border-radius:6px}
#app .ct25-bar em{font-style:normal;text-align:right;color:#c3cad8;font-size:.85rem}
#app .ct25-known{margin:2px 0;padding-left:18px}
#app .ct25-known li{margin:3px 0}
#app .ct25-rt td{padding:4px 6px;text-align:left}
#app .ct25-hero .crest-badge,#app .ct25-hero .crest-fallback{flex:0 0 auto}
#app .ct25-flag{font-size:2.6rem;line-height:1}
#app .ct25-tl{position:relative;padding:6px 14px 10px 30px}
#app .ct25-tl:before{content:"";position:absolute;left:17px;top:10px;bottom:12px;width:2px;background:rgba(255,255,255,.14)}
#app .ct25-tl>div{position:relative;display:flex;justify-content:space-between;gap:10px;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.06)}
#app .ct25-tl>div:before{content:"";position:absolute;left:-17px;top:9px;width:8px;height:8px;border-radius:50%;background:#5fd38d}
#app .ct25-tl>div.t:before{background:#ffd56e}
#app .ct25-tl>div.r:before{background:#ef6b6b}
#app .ct25-tl small{color:#9aa3b5;white-space:nowrap}
#app .ct25-kv{display:grid;grid-template-columns:1fr 1fr;gap:0 18px;padding:8px 14px 12px}
#app .ct25-kv>div,#app .ct25-row{display:flex;justify-content:space-between;gap:10px;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.06)}
#app .ct25-kv span,#app .ct25-row span{color:#c3cad8}
#app .ct25-ct{display:grid;grid-template-columns:1.1fr 1fr 1fr}
#app .ct25-ct.two{grid-template-columns:1fr 1fr}
#app .ct25-ct>div{padding:12px 16px;border-right:1px solid rgba(255,255,255,.08)}
#app .ct25-ct>div:last-child{border-right:0}
#app .ct25-ct h4{margin:10px 0 6px;font-size:.74rem;letter-spacing:.07em;color:#ffd56e;text-transform:uppercase;display:flex;align-items:center;gap:6px}
#app .ct25-ct h4:first-child{margin-top:0}
#app .ct25-big{font-size:1.2rem;font-weight:800;margin-top:6px}
#app .ct25-big.gold,#app .ct25-row .gold{color:#ffd56e}
#app .ct25-meter{height:10px;border-radius:6px;background:rgba(255,255,255,.1);overflow:hidden;margin:6px 0 4px}
#app .ct25-meter i{display:block;height:100%;background:linear-gradient(90deg,#ef6b6b,#ffd56e,#5fd38d)}
#app .ct25-page .pos{color:#5fd38d}
#app .ct25-page .neg{color:#ef6b6b}
#app .ct25-page .warn{color:#f5a524}
#app .ct25-tt{font-size:.85rem}
#app .ce25-offers{padding:4px 0}
#app .ce25-offer{display:flex;align-items:center;gap:12px;padding:8px 14px;border-bottom:1px solid rgba(255,255,255,.06)}
#app .ce25-offer>div{flex:1}
#app .ce25-offer small{display:block;color:#9aa3b5}
#app .ce25-fl{font-size:1.5rem}
#app .ce25-filters{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:8px 14px}
#app .ce25-filters button.on{background:#ffd56e;color:#1a1200;border-color:#ffd56e}
#app .ce25-filters label{display:flex;gap:6px;align-items:center;cursor:pointer}
#app .ce25-ch{display:inline-block;border-radius:6px;padding:2px 8px;font-weight:800;font-size:.8rem}
#app .ce25-ch.a{background:rgba(95,211,141,.16);color:#5fd38d}
#app .ce25-ch.b{background:rgba(255,213,110,.16);color:#ffd56e}
#app .ce25-ch.c{background:rgba(245,165,36,.16);color:#f5a524}
#app .ce25-ch.x{background:rgba(239,107,107,.14);color:#ef6b6b}
"""

# Centro de emprego como página do menu (a lista das páginas é indexada pela posição em `tabs`)
once("ourClubPage,clubVisionPage][tabs.indexOf(tab)]()", "ourClubPage,clubVisionPage,ce25View][tabs.indexOf(tab)]()", 'vistas')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.25 aplicado: perfil do treinador com 3 abas e Centro de emprego")
