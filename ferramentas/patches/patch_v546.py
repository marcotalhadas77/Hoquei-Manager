"""V5.46 · Casas de apostas antes de cada prova e numeração ao jeito do FM (pedidos do utilizador com imagens do FM24).

Casas de apostas: a notícia antiga («Casas de apostas para o título…», no início da pré-época) sai. Agora, 2 dias antes do
primeiro jogo do teu clube em cada prova (campeonato, Elite Cup, Taça, Europa…; nunca nas supertaças, que são um jogo só),
chega uma notícia de uma casa de apostas real do país da prova (provas internacionais: a do país do teu clube), com duas
tabelas como no FM: odds para vencer a prova (emblema, clube, odd) e odds para melhor marcador (jogador, clube, bandeira,
odd). Ao lado: detentor do título e melhor marcador da época anterior (campeonatos). As odds são calculadas pela força
das equipas (8 melhores jogadores) e pelo nível e posição dos jogadores, com a margem da casa.

Numeração: a mensagem passa a «Numeração do plantel do X a decidir» («Foi pedido ao X que envie os números…») com o
botão «Responder», que abre Plantel › Numeração; lá o botão chama-se «Enviar numeração» e, ao enviar, sai a notícia
«O X anunciou os números dos jogadores». Depois de fechada a numeração, quem chega ao plantel recebe uma mensagem
«Número para Y» com «Responder»: pode escolher um número livre uma vez; os números dos outros nunca mudam."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# --- numeração: botões e textos ---
once("return h+'<div class=\"news-actions\"><button data-act=\"open-pending\" data-view=\"numbers\">Escolher os números ›</button></div>';",
     "return h+'<div class=\"news-actions\"><button data-act=\"open-pending\" data-view=\"numbers\">Responder</button></div>';",
     "num-botao")
once("<button class=\"primary\" data-num=\"confirm\">Confirmar numeração</button>",
     "<button class=\"primary\" data-num=\"confirm\">Enviar numeração</button>", "num-enviar")
once("state.numbersConfirmed=state.year;commit('Numeração confirmada. Ainda podes mudar até '+shortDate(numbersDeadline())+'.');",
     "state.numbersConfirmed=state.year;try{nb46Announce();}catch(e){console.error(e);}commit('Numeração enviada. Ainda podes mudar até '+shortDate(numbersDeadline())+'.');",
     "num-anunciou")
once("  pushNews({kind:'club',mine:true,team:state.team,text:'Está na altura de escolher a numeração da época: o primeiro jogo oficial é a '+shortDate(d+DAY)+' e os números fecham na véspera ('+shortDate(d)+'). Plantel › Numeração e capitães.'});",
     "  pushNews({kind:'club',mine:true,team:state.team,nb46:'ask',text:'Numeração do plantel '+nb46De(state.team)+' a decidir. Foi pedido '+of41Ao(state.team)+' que envie os números do seu plantel para as provas oficiais da época '+state.year+'/'+String(state.year+1).slice(-2)+'. O primeiro jogo oficial é a '+shortDate(d+DAY)+' e os números fecham na véspera ('+shortDate(d)+').'});",
     "num-pedido")
# quem chega depois escolhe uma vez: depois de escolher, o número fica fechado
once("  p.shirt=n;if(holder&&holder.shirt==null)holder.shirt=freeShirt(holder);",
     "  p.shirt=n;if(holder&&holder.shirt==null)holder.shirt=freeShirt(holder);\n  if(!numbersOpen()&&state.numbersYear===state.year)p.numberLock=state.year;",
     "num-uma-vez")
# a notícia antiga das casas de apostas (pré-época) sai
once("function oddsNews(){\n  if(state.oddsYear===state.year)return;", "function oddsNews(){\n  return;\n  if(state.oddsYear===state.year)return;", "odds-antiga")

JS = r"""
// ===== V5.46 · Numeração ao jeito do FM =====
function nb46De(id){try{return 'd'+of41Art(id);}catch{return 'do '+club(id);}}
function nb46Announce(){
  if(state.nb46ann===state.year)return;state.nb46ann=state.year;
  const list=squad(state.team).filter(p=>!p.retired&&p.shirt).sort((a,b)=>a.shirt-b.shirt);
  const T=of41Cap(of41Art(state.team));
  pushNews({kind:'club',mine:true,team:state.team,b40:'',text:T+' anunciou os números dos jogadores para a época '+state.year+'/'+String(state.year+1).slice(-2)+'. '+
    list.map(p=>p.shirt+' '+p.name).join(' · ')+'.'});
}
// quem chega depois de fechada a numeração: mensagem para escolher o número
// quem estava no plantel quando a numeração fechou (os outros chegaram depois e podem escolher uma vez)
function nb46Snap(){
  const ids=[];for(const t of reserveTeams(state.team))for(const p of squad(t))ids.push(p.id);
  state.nb46r={y:state.year,team:state.team,ids};
}
lockNumbers=(prev=>function(){prev();try{nb46Snap();}catch(e){console.error(e);}})(lockNumbers);
function nb46Arrivals(){
  if(!state?.coachProfileDone||state.match||state.numbersYear!==state.year)return;
  if(state.nb46r?.y!==state.year||state.nb46r.team!==state.team){nb46Snap();return;}
  const was=new Set(state.nb46r.ids);
  for(const t of reserveTeams(state.team))for(const p of squad(t)){
    if(p.retired||was.has(p.id)||p.nb46===state.year)continue;
    p.nb46=state.year;p.numberLock=null;
    pushNews({kind:'club',mine:true,team:state.team,pid:p.id,nb46:'new',b40:'',text:'Número para '+p.name+'. Chegou ao plantel depois de fechada a numeração e ficou com o n.º '+(p.shirt??'—')+
      '. Podes escolher outro número livre; os números dos outros jogadores não mudam.'});
  }
}
moodDay=(prev=>function(day){prev(day);try{nb46Arrivals();}catch(e){console.error(e);}})(moodDay);
newsButtons=(prev=>function(n){
  const h=prev(n);
  try{
    if(n?.nb46==='ask'&&numbersOpen()&&state.numbersConfirmed!==state.year&&!h.includes('data-view="numbers"'))
      return h+'<div class="news-actions"><button data-act="open-pending" data-view="numbers">Responder</button></div>';
    if(n?.nb46==='new'){const p=state.players[n.pid];
      if(p&&!p.retired&&reserveTeams(state.team).includes(p.team)&&p.numberLock!==state.year)
        return h+'<div class="news-actions"><button data-act="open-pending" data-view="numbers">Responder</button></div>';}
  }catch(e){console.error(e);}
  return h;
})(newsButtons);
// a mensagem do pedido fica «Deve responder» enquanto a numeração não for enviada
ibPending=(prev=>function(n){
  if(n?.nb46==='ask')return numbersOpen()&&state.numbersConfirmed!==state.year;
  return prev(n);
})(ibPending);

// ===== V5.46 · Casas de apostas antes de cada prova =====
const OD46_BK={'Portugal':'Betclic','Espanha':'Codere','Itália':'Snai','França':'Parions Sport','Suíça':'Swisslos','Alemanha':'Tipico',
  'Argentina':'Bplay','Brasil':'Betano','Chile':'Jugabet','Angola':'Elephant Bet','Moçambique':'Elephant Bet','Inglaterra':'William Hill',
  'Estados Unidos':'DraftKings','Colômbia':'Wplay','México':'Caliente','Áustria':'Admiral','Países Baixos':'TOTO','Bélgica':'Napoleon Games'};
const OD46_SUPER=/super\s*(ta[çc]a|copa|coppa|coupe|cup)/i;
function od46Country(id){try{return countries[clubs[id].country]??'';}catch{return '';}}
function od46Book(teams){
  const cs=new Set(teams.map(od46Country));
  const c=cs.size===1?[...cs][0]:od46Country(state.team);
  return OD46_BK[c]??'bet365';
}
function od46Fmt(o){
  o=Math.max(1.15,Math.min(1001,o));
  const st=o<2?.05:o<5?.1:o<10?.25:o<20?.5:o<50?1:o<100?5:o<250?10:50;
  o=Math.round(o/st)*st;return o.toFixed(2).replace('.',',');
}
function od46Probs(vals,spread){
  const mx=Math.max(...vals),m=vals.reduce((a,b)=>a+b,0)/vals.length;
  const sd=Math.sqrt(vals.reduce((a,b)=>a+(b-m)**2,0)/vals.length)||1;
  const w=vals.map(v=>Math.exp((v-mx)/(sd*spread)));const s=w.reduce((a,b)=>a+b,0);
  return w.map(x=>x/s);
}
function od46Teams(label){
  const set=new Set();
  try{const li=jrLeagueIdx(label);if(li>=0)for(const t of state.groups[li]??[])set.add(t);}catch{}
  try{for(const g of jrRoundGames(label)){set.add(g.home);set.add(g.away);}}catch{}
  try{for(const g of state.games??[])if(g.label===label&&!isPlayed(g)){set.add(g.home);set.add(g.away);}}catch{}
  // taças nacionais e outras taças de clubes: quem ainda joga desta ronda em diante
  try{for(const c of [...(state.clubCups??[]),...domesticCupEditions()])if(c.label===label)for(const g of c.schedule??[])if(g.slot>=state.round){set.add(g.home);set.add(g.away);}}catch{}
  set.add(state.team);
  return [...set].filter(t=>clubs[t]);
}
function od46Make(label){
  const teams=od46Teams(label);if(teams.length<2)return null;
  const str=teams.map(t=>squadStrength(t));
  let lgI=-1;try{lgI=jrLeagueIdx(label);}catch{}
  const pt=od46Probs(str,lgI>=0?.6:.9);
  const T=teams.map((t,i)=>({t,p:pt[i]})).sort((a,b)=>b.p-a.p);
  const tStr=new Map(teams.map((t,i)=>[t,str[i]]));
  const RW={Avancado:1,DefesaMedio:.55};
  const pool=[];for(const t of teams)for(const p of squad(t))if(!p.retired&&p.role!=='GR'&&RW[p.role])pool.push(p);
  if(!pool.length)return null;
  const val=pool.map(p=>p.rating+Math.log(RW[p.role])*6+(tStr.get(p.team)??0)*.6);
  const pp=od46Probs(val,.5);
  const S=pool.map((p,i)=>({p,q:pp[i]})).sort((a,b)=>b.q-a.q);
  const top=T.slice(0,5),sc=S.slice(0,5);// só os 5 primeiros de cada (pedido do utilizador)
  let last=null;try{const li=jrLeagueIdx(label);if(li>=0){const lab=leagues[li];
    const w=state.players.find(p=>(p.prizes??[]).some(z=>z.y===state.year-1&&z.t==='Melhor marcador — '+lab));if(w)last=w.id;}}catch{}
  let holder=null;try{holder=jrHolder(label);}catch{}
  return {label,bk:od46Book(teams),n:teams.length,
    teams:top.map(x=>[x.t,od46Fmt(1/(x.p*1.12))]),
    sc:sc.map(x=>[x.p.id,x.p.team,od46Fmt(1/(x.q*1.15))]),last,holder,
    mine:(()=>{const m=T.find(x=>x.t===state.team);return m?od46Fmt(1/(m.p*1.12)):null;})()};
}
function od46Day(day){
  if(!state?.coachProfileDone||state.match||unempSafe())return;
  const s=state.od46??={};
  for(const f of managedFixtures()){
    if(!f?.label||f.friendly||OD46_SUPER.test(f.label))continue;
    const left=Math.round((fixtureDay(f)-day)/DAY);if(left<0||left>2)continue;
    const key=state.year+'|'+f.label;if(s[key])continue;s[key]=1;
    const o=od46Make(f.label);if(!o)continue;
    const fav=o.teams[0],me=o.mine?[state.team,o.mine]:null;
    const intro=of41Cap(of41Art(fav[0]))+' é '+(jrFem(fav[0])?'a favorita':'o favorito')+' para vencer '+od46Of(f.label)+', com uma odd de '+fav[1]+'.'+
      (me&&me[0]!==fav[0]?' '+of41Cap(of41Art(state.team))+' paga '+me[1]+'.':'');
    pushNews({kind:'club',mine:true,team:state.team,od46:o,b40:'',subj:'Probabilidades da '+o.bk+' para '+od46Of(f.label),
      text:'Probabilidades da '+o.bk+' para '+od46Of(f.label)+'. '+intro});
  }
}
function od46Of(label){
  const w=String(label).split(/\s+/)[0];
  const fem=/^(Taça|Copa|Coppa|Coupe|Liga|Elite|Serie|WSE|Champions|Supertaça|Primeira|Segunda|Divisão|Taca|OK|Euroliga|Continental)$/i.test(w);
  const masc=/^(Campeonato|Torneio|Mundial|Sul-americano|Nacional|Troféu)$/i.test(w);
  return masc?'o '+label:fem?'a '+label:'a '+label;
}
moodDay=(prev=>function(day){prev(day);try{od46Day(day);}catch(e){console.error(e);}})(moodDay);
function od46Html(o,n){
  const crest=t=>clubs[t]?crestBadge(t,22):'';
  const face=p=>{let f='';try{f=playerFoto(p)||'';}catch{}return f?'<img class="od-face" src="'+f+'" alt="">':'<span class="od-face od-none"></span>';};
  const tr=o.teams.map(([t,od])=>'<tr'+(t===state.team?' class="me"':'')+'><td><div class="od-club">'+crest(t)+'<span>'+jrC(t)+'</span></div></td><td class="od-odd">'+od+'</td></tr>').join('');
  const sr=o.sc.map(([id,t,od])=>{const p=state.players[id];if(!p)return '';
    return '<tr'+(t===state.team?' class="me"':'')+'><td><div class="od-pl">'+face(p)+playerLink(p)+'</div></td><td><div class="od-club">'+crest(p.team)+'<span>'+jrC(p.team)+'</span></div></td><td class="od-nat">'+(p.nationality?flagIcon(p.nationality):'')+'</td><td class="od-odd">'+od+'</td></tr>';}).join('');
  const lp=o.last!=null?state.players[o.last]:null;
  const side='<aside class="od-side"><span class="od-comp">'+esc(o.label)+'</span>'+
    (o.holder!=null&&clubs[o.holder]?'<div class="od-box"><small>Detentor do título</small>'+crestBadge(o.holder,54)+'<b>'+jrC(o.holder)+'</b></div>':'')+
    (lp?'<div class="od-box"><small>Melhor marcador da época passada</small>'+face(lp)+'<b>'+playerLink(lp)+'</b><em>'+esc(club(lp.team))+'</em></div>':'')+
    '<div class="od-box"><small>Equipas</small><b>'+o.n+'</b></div></aside>';
  return '<article class="ap-art od-art"><span class="ap-src">'+esc(o.bk)+'</span><h4>Probabilidades da '+esc(o.bk)+' para '+esc(od46Of(o.label))+'</h4>'+
    '<div class="od-grid"><div class="od-main"><h5>Vencedor</h5><table class="od-table"><thead><tr><th>Clube</th><th>Odd</th></tr></thead><tbody>'+tr+'</tbody></table>'+
    '<h5>Melhor marcador</h5><table class="od-table"><thead><tr><th>Jogador</th><th>Clube</th><th>Nac.</th><th>Odd</th></tr></thead><tbody>'+sr+'</tbody></table></div>'+side+'</div></article>';
}
ibCard=(prev=>function(n){
  if(n?.od46){try{return od46Html(n.od46,n);}catch(e){console.error(e);return '';}}
  return prev(n);
})(ibCard);
"""

CSS = """
.od-grid{display:grid;grid-template-columns:minmax(0,1fr) 230px;gap:16px;align-items:start}
.od-main h5,.od-side small{margin:6px 0 6px;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:#ffd56e}
.od-table{width:100%;border-collapse:collapse;margin-bottom:12px}
.od-table th{font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:#8f9bb0;text-align:left;padding:4px 6px;border-bottom:1px solid rgba(255,255,255,.08)}
.od-table td{padding:5px 6px;border-bottom:1px solid rgba(255,255,255,.05);vertical-align:middle}
.od-table tr.me td{background:rgba(255,213,110,.08)}
.od-club{display:flex;align-items:center;gap:8px}
.od-pl{display:flex;align-items:center;gap:8px}
.od-odd{font-weight:800;text-align:right;width:70px;color:#fff}
.od-table th:last-child{text-align:right}
.od-face{width:28px;height:28px;border-radius:50%;object-fit:cover;object-position:top;background:rgba(255,255,255,.06);flex:none}
.od-face.od-none{display:inline-block}
.od-side{display:flex;flex-direction:column;gap:10px}
.od-comp{font-weight:800;text-transform:uppercase;letter-spacing:.08em;color:#ffd56e;text-align:center}
.od-box{display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px;border-radius:10px;background:rgba(255,255,255,.04);text-align:center}
.od-box .od-face{width:54px;height:54px}
.od-box em{font-style:normal;color:#8f9bb0;font-size:.85rem}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v546-js")
once("</style>\n</head>", CSS + "</style>\n</head>", "v546-css")
OUT.write_text(html, encoding="utf-8")
