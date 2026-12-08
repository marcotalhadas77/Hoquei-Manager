"""V6.20 · Selecionadores com perfil (parte 1 da prévia aprovada `versoes/previa_selecionadores.html`, «Aprovo»).
- Cada seleção que joga (as 21 com jogadores; saem da grelha Bélgica, Nova Zelândia, Países Baixos, Ucrânia, Uruguai e
  Venezuela, que nunca entram em provas) tem um selecionador que é um treinador do jogo (`state.coaches`, `c.nt`):
  carrega-se no nome e abre o perfil. Os 6 reais: Reinaldo Ventura (Portugal, também AD Sanjoanense), Nuno Lopes
  (França, também SC Tomar), Alessandro Bertolucci (Itália, também Hockey Bassano), João Pinto «Mustang» (Angola,
  também Hockey Trissino) — os quatro já estão nesses clubes na base —, José Luis Páez (Argentina) e Sven Steup
  (Alemanha), só seleção. Os outros: metade treinadores de clubes do país (acumulam), metade sem clube.
- Contrato até à próxima prova grande (Mundial para quem vai ao Mundial; Europeu, Pan-Americano, Africano ou
  Intercontinental para os outros); avaliação pelo objetivo da federação (`NT20_T`); falhou → sai e a federação
  escolhe outro (notícia se for a tua seleção ou a do país do teu clube).
- Jogos das seleções contam para a reputação (como os dos clubes) e os títulos também (Mundial +12, Europeu +10,
  outras +6). Perfil do treinador com a seleção, jogos pela seleção e histórico das provas."""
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
// ===== V6.20 · Selecionadores com perfil =====
const NT20_REAL={'Portugal':'Reinaldo Ventura','Itália':'Alessandro Bertolucci','Argentina':'José Luis Páez','França':'Nuno Lopes','Angola':'João Pinto','Alemanha':'Sven Steup'};
const NT20_REALNAT={'Nuno Lopes':'Portugal','José Luis Páez':'Argentina','Sven Steup':'Alemanha'};
// escalões das seleções: objetivo, teto de reputação para ir buscar um treinador de clube, salário da federação
const NT20_T=[
  {c:['Portugal','Espanha','Argentina','Itália'],goal:'Chegar à final',cap:100,wage:3000,rep:[60,75]},
  {c:['França','Chile','Alemanha','Suíça','Angola','Brasil','Colômbia'],goal:'Meias-finais (4 primeiros)',cap:88,wage:2000,rep:[40,55]},
  {c:['Moçambique','Andorra','Inglaterra','México','Estados Unidos','Áustria'],goal:'Passar a fase de grupos',cap:65,wage:1200,rep:[22,36]},
  {c:['Egito','Japão','Austrália','África do Sul'],goal:'Não ficar em último',cap:50,wage:800,rep:[12,26]}];
const NT20_EG={f:['Ahmed','Mohamed','Mahmoud','Omar','Youssef','Karim','Tarek','Hossam','Amr','Sherif','Walid','Hany'],l:['Hassan','Mostafa','Abdelaziz','El-Sayed','Ibrahim','Fathy','Mansour','Salah','Nasser','Farouk','Kamal','Soliman']};
const NT20_MAIN=['wm','ic','eu','pan','afr'];
function nt20Tier(c){const i=NT20_T.findIndex(t=>t.c.includes(c));return i<0?3:i;}
function nt20R(key){let h=2166136261^(state.calendarSeed>>>0);for(const ch of String(key)){h^=ch.charCodeAt(0);h=Math.imul(h,16777619);}
  h+=0x6D2B79F5;let t=h;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;}
function nt20List(){return nt91All().filter(c=>c!==NT92_MHC&&nt91Pick(c).ok);}
function nt20InWm(c){
  const ys=Object.values(state.nt92?.e??{}).filter(E=>E.k==='wm').map(E=>E.y);
  const y=ys.length?Math.max(...ys):2026;
  try{return nt92Teams('wm',y).G.flat().includes(c);}catch{return NT92_WM24.includes(c);}
}
function nt20Target(c,from){
  const even=from+(from%2),odd=from+(1-from%2);
  if(nt20InWm(c))return {k:'wm',y:even};
  const cont=NT91_CONT[c],k=cont==='Europa'?'eu':cont==='América'?'pan':cont==='África'?'afr':'ic';
  return {k,y:k==='ic'?even:odd};
}
function nt20TargetLabel(t){return t?(NT92_C[t.k]?.s??t.k)+' '+t.y:'—';}
function nt20Name(c){
  if(c==='Egito'){const f=NT20_EG.f[Math.floor(Math.random()*NT20_EG.f.length)],l=NT20_EG.l[Math.floor(Math.random()*NT20_EG.l.length)];return [f,l];}
  const from=NT91_NAMEFROM[c]??c,team=clubs.find(x=>countries[x.country]===from)?.id??clubs.find(x=>countries[x.country]==='Portugal')?.id;
  const n=academyName(team,new Set(state.coaches.map(coachName))).split(' ');return [n[0],n.slice(1).join(' ')];
}
function nt20New(c,name){
  const T=NT20_T[nt20Tier(c)],[a,b]=T.rep,age=42+Math.floor(Math.random()*20);
  const [first,last]=name?[name.split(' ')[0],name.split(' ').slice(1).join(' ')]:nt20Name(c);
  const co={id:state.coaches.length,first,last,birth:(state.year-age)+'-'+String(1+Math.floor(Math.random()*12)).padStart(2,'0')+'-'+String(1+Math.floor(Math.random()*28)).padStart(2,'0'),
    nationality:(name&&NT20_REALNAT[name])||c,team:null,rep:Math.round(a+Math.random()*(b-a)),real:!!name,contractEnd:state.year,wage:0,history:[],trophies:[],moves:[],stint:null,realTitles:[]};
  state.coaches.push(co);return co;
}
// escolhe um selecionador para o país (nunca o teu treinador nesta versão)
function nt20Pick(c,exclude){
  const T=NT20_T[nt20Tier(c)],free=x=>!x.user&&!x.nt&&!(exclude??[]).includes(x.id)&&x.nationality===c&&(x.rep??0)<=T.cap;
  const here=x=>countries[clubs[x.team]?.country]===c;
  let club=state.coaches.filter(x=>free(x)&&x.team!=null&&here(x));
  if(!club.length)club=state.coaches.filter(x=>free(x)&&x.team!=null);
  club=club.sort((a,b)=>b.rep-a.rep).slice(0,3);
  const loose=state.coaches.filter(x=>free(x)&&x.team==null&&(x.rep??0)>=T.rep[0]-10).sort((a,b)=>b.rep-a.rep).slice(0,3);
  const wantClub=nt20R(c+'|acc|'+state.year+'|'+(exclude??[]).join(','))<.5;
  const L=(wantClub&&club.length?club:loose.length?loose:club);
  if(!L.length)return nt20New(c);
  return L[Math.floor(nt20R(c+'|pick|'+state.year)*L.length)];
}
function nt20Appoint(c,co,from){
  const S=state.nt20;co.nt=c;co.ntWage=NT20_T[nt20Tier(c)].wage;co.ntHist??=[];co.ntTro??=[];
  S.m[c]={id:co.id,since:state.year,t:nt20Target(c,from)};
}
function nt20Ensure(){
  if(!state?.coaches?.length)return null;
  if(state.nt20?.m)return state.nt20;
  state.nt20={v:1,m:{}};
  for(const c of nt20List()){
    let co=null;const real=NT20_REAL[c];
    if(real){co=state.coaches.find(x=>!x.user&&!x.nt&&coachName(x)===real)??nt20New(c,real);}
    else co=nt20Pick(c);
    nt20Appoint(c,co,state.year+1+(nt20R(c+'|ini')<.5?0:1));
  }
  return state.nt20;
}
function nt20Coach(c){const S=nt20Ensure(),e=S?.m?.[c];return e?state.coaches[e.id]??null:null;}
nt91Coach=(prev=>function(c){try{const co=nt20Coach(c);if(co)return coachName(co);}catch(e){console.error(e);}return prev(c);})(nt91Coach);
function nt20Link(c){const co=nt20Coach(c);return co?coachLink(co):esc(nt91Coach(c));}
// avaliação no fim de cada prova grande
function nt20Mine(c){const u=userCoach();return c===u?.nationality||c===countries[clubs[state.team]?.country];}
function nt20Eval(E){
  const S=nt20Ensure();if(!S||!NT20_MAIN.includes(E.k))return;
  const teams=E.G.flat().filter(c=>c!==NT92_MHC),n=teams.length;
  for(const c of teams){
    const e=S.m[c];if(!e||E.y<e.t.y)continue;
    const co=state.coaches[e.id];if(!co)continue;
    const tier=nt20Tier(c),pl=(E.ord??[]).indexOf(c)+1||n,goal=[2,4,Math.ceil(n/2),n-1][tier],near=[4,6,Math.ceil(n/2)+2,n][tier];
    const lab=NT92_C[E.k].s+' '+E.y;
    if(pl<=goal||(pl<=near&&nt20R(c+'|ren|'+E.y)<.5)){
      e.t=nt20Target(c,E.y+2);
      if(nt20Mine(c))pushNews({kind:'nt91',team:state.team,text:'A federação '+nt91De(c)+' renovou com '+coachName(co)+' até ao '+nt20TargetLabel(e.t)+(pl===1?' depois de ganhar o '+lab+'.':' depois do '+pl+'.º lugar no '+lab+'.')});
      continue;
    }
    co.nt=null;co.ntOut=[...(co.ntOut??[]),{c,y:E.y}];
    const nw=nt20Pick(c,[co.id]);nt20Appoint(c,nw,E.y+2);
    if(nt20Mine(c))pushNews({kind:'nt91',team:state.team,text:coachName(co)+' deixa de ser selecionador '+nt91De(c)+' depois do '+pl+'.º lugar no '+lab+' (a federação queria: '+NT20_T[tier].goal.toLowerCase()+'). O novo selecionador é '+coachName(nw)+(nw.team!=null?', que continua também no '+club(nw.team):'')+'.'});
  }
}
// reputação: jogos e títulos das seleções
function nt20Res(f,c){const me=f.h===c?f.A:f.B,op=f.h===c?f.B:f.A;if(f.w!=null)return f.w===c?'w':'l';return me>op?'w':me<op?'l':'d';}
nt92Play=(prev=>function(E,f){
  const r=prev(E,f);
  try{
    if(f.A!=null)for(const c of [f.h,f.a]){const co=nt20Coach(c);if(!co)continue;const k=nt20Res(f,c);co.rep=rp68Clamp((co.rep??0)+rp68Gain(co.rep,RP68[k]));}
  }catch(e){console.error(e);}
  return r;
})(nt92Play);
nt92End=(prev=>function(E){
  const r=prev(E);
  try{
    const S=nt20Ensure();
    if(S){
      const teams=E.G.flat().filter(c=>c!==NT92_MHC),n=teams.length;
      for(const c of teams){
        const co=nt20Coach(c);if(!co)continue;
        const t={w:0,d:0,l:0};for(const f of E.fx)if(f.A!=null&&(f.h===c||f.a===c))t[nt20Res(f,c)]++;
        (co.ntHist??=[]).push({y:E.y,k:E.k,c,pl:(E.ord??[]).indexOf(c)+1||0,n,...t});
        if(E.ch===c){(co.ntTro??=[]).push({y:E.y,k:E.k,c});co.rep=rp68Clamp((co.rep??0)+rp68Gain(co.rep,E.k==='wm'?12:E.k==='eu'?10:6));}
      }
      nt20Eval(E);
    }
  }catch(e){console.error(e);}
  return r;
})(nt92End);
// grelha das seleções: só as que jogam
nt91Grid=function(){
  const list=nt91All().map(c=>{const pk=nt91Pick(c);return {c,ok:pk.ok,str:pk.ok?nt91Str(c):0,n:pk.n};}).filter(x=>x.ok).sort((a,b)=>b.str-a.str||a.c.localeCompare(b.c));
  return '<section class="fx-month nt91-gsec"><header><span>Seleções nacionais</span><small>Carrega numa bandeira para abrir a seleção</small></header><div class="nt91-grid">'+
    list.map(x=>'<button type="button" class="nt91-card" data-nat91="'+esc(x.c)+'">'+flagIcon(x.c)+'<span><b>'+esc(x.c)+'</b><small>'+starText(x.str)+' · '+x.n+(x.n===1?' jogador':' jogadores')+'</small></span></button>').join('')+
    '</div></section>';
};
// página da seleção: nome do selecionador abre o perfil
nt91Page=(prev=>function(c){
  let h=prev(c);
  try{const co=nt20Coach(c);if(co){const nm=esc(coachName(co));
    h=h.replace('Selecionador: <b>'+nm+'</b>','Selecionador: '+coachLink(co)).replace('Escolhida pelo selecionador '+nm,'Escolhida pelo selecionador '+coachLink(co));}}catch(e){console.error(e);}
  return h;
})(nt91Page);
nt609Profile=(prev=>function(c){
  let h=prev(c);
  try{const co=nt20Coach(c),e=state.nt20?.m?.[c];
    if(co&&e){const rows='<div><span>Selecionador</span><b>'+coachLink(co)+'</b></div>'+(co.team!=null?'<div><span>Também treina</span><b>'+crestBadge(co.team,16)+' '+esc(club(co.team))+'</b></div>':'')+
      '<div><span>Contrato</span><b>até ao '+esc(nt20TargetLabel(e.t))+'</b></div><div><span>Objetivo da federação</span><b>'+esc(NT20_T[nt20Tier(c)].goal)+'</b></div>';
      const i=h.search(/<div><span>(Provas que joga|Melhor resultado)/);h=i>=0?h.slice(0,i)+rows+h.slice(i):h.replace(/<\/div>$/,rows+'</div>');}}catch(e){console.error(e);}
  return h;
})(nt609Profile);
// perfil do treinador
function nt20Tot(co){const t={w:0,d:0,l:0};for(const r of co.ntHist??[]){t.w+=r.w;t.d+=r.d;t.l+=r.l;}return t;}
coachPage=(prev=>function(co){
  let h=prev(co);
  try{
    nt20Ensure();
    const c=co.nt,ep=y=>y+'/'+String(y+1).slice(-2),T=nt20Tot(co),nj=T.w+T.d+T.l;
    if(c){
      const e=state.nt20.m[c];
      h=h.replace('<span class="fx-kicker">Treinador',co.team==null?'<span class="fx-kicker">Selecionador':'<span class="fx-kicker">Treinador · Selecionador');
      if(co.team==null)h=h.replace('<div><b>Sem clube</b><small>Livre</small></div>','<div><b>Sem clube</b><small>Só seleção</small></div>');
      const col='<div class="pp-col"><span class="nt20-flag">'+flagIcon(c)+'</span><div><small>Seleção</small><b>'+esc(c)+'</b><small>Contrato até ao '+esc(nt20TargetLabel(e?.t))+'</small></div></div>';
      h=h.replace('<div class="pp-col"><div><small>Salário</small>',col+'<div class="pp-col"><div><small>Salário</small>');
      h=h.replace(/(<small>Salário<\/small><b class="pp-gold">)([^<]*)(<\/b><small>)[^<]*(<\/small>)/,(m,x,b,y,z)=>x+(co.team==null?cash(co.ntWage??0)+' / mês':b)+y+(co.team!=null?'+ federação '+cash(co.ntWage??0)+' / mês':'Pago pela federação')+z);
    }
    if(c||nj){
      h=h.replace('<div class="fx-tiles co-tiles">','<div class="fx-tiles co-tiles"><div class="fx-tile"><b>'+nj+'</b><small>Jogos seleção</small></div>');
      const rows=[['Seleção',c?flagIcon(c)+' '+esc(c):'—']];
      if(c){rows.push(['Contrato','até ao '+esc(nt20TargetLabel(state.nt20.m[c]?.t))],['Objetivo da federação',esc(NT20_T[nt20Tier(c)].goal)],['Salário da federação',cash(co.ntWage??0)+' / mês']);}
      if(nj)rows.push(['Jogos pela seleção',nj+' ('+T.w+'V · '+T.d+'E · '+T.l+'D)']);
      if(co.ntTro?.length)rows.push(['Títulos com seleções',co.ntTro.map(t=>esc((NT92_C[t.k]?.s??t.k)+' '+t.y)).join(', ')]);
      h=h.replace('<section class="fx-month"><header><span>Resumo da carreira</span>','<section class="fx-month"><header><span>Seleção</span></header>'+clubRows(rows)+'</section><section class="fx-month"><header><span>Resumo da carreira</span>');
    }
    if(coachPageTab==='history'&&(co.ntHist?.length||c)){
      const L=(co.ntHist??[]).slice().reverse();
      const sec='<section class="fx-month"><header><span>Seleções</span><small>provas como selecionador</small></header>'+(L.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Ano</th><th>Seleção</th><th>Prova</th><th>J</th><th>V</th><th>E</th><th>D</th><th>Lugar</th></tr></thead><tbody>'+
        L.map(r=>'<tr><td>'+r.y+'</td><td>'+flagIcon(r.c)+' '+esc(r.c)+'</td><td>'+esc(NT92_C[r.k]?.s??r.k)+'</td><td>'+(r.w+r.d+r.l)+'</td><td>'+r.w+'</td><td>'+r.d+'</td><td>'+r.l+'</td><td>'+(r.pl?(r.pl===1?'Campeão':r.pl+'.º'):'—')+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">Ainda sem provas como selecionador'+(c?' '+esc(nt91De(c)):'')+'.</p>')+'</section>';
      h=h.replace('<div class="pp-hist">','<div class="pp-hist">'+sec);
    }
  }catch(e){console.error(e);}
  return h;
})(coachPage);
"""
CSS = """
#app .nt20-flag{display:inline-flex;align-items:center}
#app .nt20-flag svg,#app .nt20-flag img{width:30px;height:auto}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.20 aplicado: selecionadores com perfil")
