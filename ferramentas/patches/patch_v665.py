"""V6.65 — correções da 7.ª análise ao jogo todo («Sim, corrige tudo»).

1. Treinador que chega a meio da época: a direção nova já não herda o que ficou das conversas e conferências com a
   direção do clube anterior (`ix.boardMod` e a parte da direção de `ix.cw.L` voltam a zero ao mudar de clube); nos
   primeiros 60 dias não há voto de confiança (os treinadores da IA já tinham 60 dias) e nos primeiros 25 dias não sai
   a nota mensal «Confiança da direção»; na época em que chega, o lugar é julgado a meio caminho entre o objetivo e o
   lugar em que a equipa estava quando chegou (`state.x65b`). Antes: assinava a 14/11, voto de confiança a 15/11 com
   «Confiança 0/100», despedido a 24/01.
2. Tática sem guarda-redes sénior: `callupSlots` e `individualPanel` davam erro (Visão geral e Instruções individuais
   não abriam).
3. Conferência de antevisão de um jogo da seleção a 01/09 criada a 01/08 («de hoje»), porque a mudança de época corre
   com a data de 01/09 antes de voltar a 01/08 (V6.55): `cf50NtDay` não corre durante a mudança de época.
4. Convites de clubes com o teu clube: a caixa «Interesse noutro clube» passa a uma linha por cima da Caixa de correio
   (os convites respondem-se na mensagem e no Centro de emprego) e só aparece na Caixa de correio; a caixa de correio
   encolhe para caber; clubes do teu país de uma divisão abaixo deixam de te convidar (candidaturas tuas continuam).
5. Perfil › Transferência › «Interesse falado»: só clubes para onde o jogador admite ir (`vt55Join`), sem juniores
   Sub-19, menores de 19 anos só no seu país, estrangeiros só com nível 55+ (outro continente 70+) e no máximo 1 de
   fora (nas transferências entre os outros clubes só 6% são para outro país).
6. Artigos e verbos nas notícias: «o AD Valongo» → «a AD Valongo», «do Casa de Italia» → «da Casa de Italia», «O
   Juventude Salesiana foi buscar…» → «A Juventude Salesiana…», «Os Corujas contrata» → «Os Corujas contratam»,
   «segue para as final» → «segue para a final» (corrigido em todas as notícias novas, `x65Art` no `pushNews`).
7. Selecionador que entra quando a federação te dispensa a meio do contrato: contrato até à próxima grande prova
   (antes saltava um Mundial: 2030 em vez de 2028).
8. Perfil (Visão geral) de jogadores de outros clubes: o «Relatório do olheiro» passa a uma faixa baixa e a página
   deixa de descer a 1900×1010.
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


# 1) direção: sem voto de confiança nos primeiros 60 dias, sem nota mensal nos primeiros 25
once("  pushNews({kind:'board',mine:true,team:state.team,text:'Confiança da direção: '+c+'/100. '+word});\n  if(L.stage===0&&c<35){",
     "  if(!x65New(25))pushNews({kind:'board',mine:true,team:state.team,text:'Confiança da direção: '+c+'/100. '+word});\n  if(L.stage===0&&c<35&&!x65New(X65.grace)){",
     "bdMonthly")
# 2) Tática sem guarda-redes
once("  const starters=selection(state.team).map(p=>p.id);",
     "  const starters=selection(state.team).map(p=>p?.id??null);", "callupSlots")
once("players.filter(p=>p.role!=='GR').map(p=>'<div class=\"phase-card instr-card\">",
     "players.filter(p=>p&&p.role!=='GR').map(p=>'<div class=\"phase-card instr-card\">", "individualPanel")
# 5) Interesse falado
once("  let list=[];try{list=interestedClubs(p,v);}catch{}",
     "  let list=[];try{list=x65TalkList(p,interestedClubs(p,v));}catch{}", "interesse falado")
# 7) selecionador novo depois de seres dispensado
once("  const nw=nt20Pick(c,[uc.id]);nt20Appoint(c,nw,E.y+2);",
     "  const nw=nt20Pick(c,[uc.id]);nt20Appoint(c,nw,E.y+1);", "nt21Judge")

JS = r"""
// ===== V6.65 · correções da 7.ª análise =====
const X65={grace:60};
// (1) treinador novo: contas limpas com a direção nova e tolerância
function x65Place(){try{const rows=table(teamGroup()),i=rows.findIndex(r=>r.id===state.team);return i>=0&&rows[i].j>0?i+1:null;}catch{return null;}}
function x65New(days){try{const B=state.x65b;return !!(B&&B.team===state.team&&state.today-B.day<days*DAY);}catch{return false;}}
recordAppointment=(prev=>function(team){
  const before=state?.team;
  prev(team);
  try{if(state&&before!=null&&before!==team){
    const s=ixState();s.boardMod=0;
    const cw=s.cw;if(cw?.L){for(const e of cw.L){e.board=0;e.b0=0;}cw.L=cw.L.filter(e=>e.amb||Math.abs(e.press??0)>=.25);}
    state.bdLadder={stage:0,year:state.year};
    state.x65b={team,day:state.today,y:state.year,p0:x65Place()};
  }}catch(e){console.error(e);}
})(recordAppointment);
boardSatisfaction=(prev=>function(){
  const v=prev();
  try{const B=state.x65b;if(!B||B.team!==state.team||B.y!==state.year||B.p0==null)return v;
    const t=state.board?.target??1;if(B.p0<=t)return v;
    const g=boardProgress(false);if(g.place==null||g.league||g.place<=t)return v;
    const t2=t+Math.floor((B.p0-t)/2),pen=x=>Math.min(40,Math.max(0,(g.place-x)*6));
    return ixClamp(Math.round(v+pen(t)-pen(t2)),0,100);
  }catch{return v;}
})(boardSatisfaction);
// (3) conferência da seleção: não durante a mudança de época (a data ainda está a 01/09)
cf50NtDay=(prev=>function(day){try{if(typeof VT55!=='undefined'&&VT55.adv!=null)return;}catch{}return prev(day);})(cf50NtDay);
// (4) convites: clubes de uma divisão abaixo no teu país não convidam
cvUserFits=(prev=>function(v){
  if(!prev(v))return false;
  try{if(!v.applied&&!unemp()&&state.team!=null&&clubs[v.team]&&clubs[state.team]&&clubs[v.team].country===clubs[state.team].country){
    const dv=division(membership(state.groups,v.team)),dm=division(membership(state.groups,state.team));
    if(dv>dm)return false;}}catch{}
  return true;
})(cvUserFits);
function x65CvStrip(){
  const box=document.querySelector('#app .app-content');if(!box)return;
  const el=box.querySelector(':scope > .cv-panel');if(!el)return;
  if(!box.querySelector('.ib-wrap')){el.remove();return;}
  if(el.dataset.x65)return;
  const offers=(state.coachJobOffers??[]).filter(o=>clubs[o.team]);if(!offers.length){el.remove();return;}
  el.dataset.x65='1';el.classList.add('x65-cv');
  el.innerHTML='<div class="x65-cv-row"><b>Interesse noutro clube</b><span class="x65-cv-n">'+offers.length+' '+(offers.length===1?'convite':'convites')+' · a tua reputação: '+Math.round(userCoach()?.rep??0)+'/100</span>'+
    offers.map(o=>'<span class="x65-cv-c" title="'+esc(club(o.team)+' · '+(leagues[membership(state.groups,o.team)]??'')+' · '+(countries[clubs[o.team].country]??''))+'">'+crestBadge(o.team,18)+' '+esc(club(o.team))+' <small>até '+shortDate(o.expires)+'</small></span>').join('')+
    '<button data-act="tab" data-id="'+tabs.indexOf('Centro de emprego')+'">Ver convites ›</button></div>';
}
function x65MailFit(){
  const box=document.querySelector('#app .app-content');if(!box)return;
  const L=box.querySelector('.ib-wrap .ib-list'),R=box.querySelector('.ib-wrap .ib-read');if(!L&&!R)return;
  const over=box.scrollHeight-box.clientHeight;if(over<=2)return;
  for(const e of [L,R])if(e&&e.offsetHeight>0)e.style.setProperty('height',Math.max(260,e.offsetHeight-over)+'px','important');
}
// (8) perfil de outro clube: se ainda descer, os cartões de baixo encolhem e descem na sua caixa
function x65ProfFit(){
  const box=document.querySelector('#app .app-content'),pg=box?.querySelector('.pp-page');if(!pg||!pg.querySelector(':scope > .sc-rep'))return;
  const bt=pg.querySelector(':scope > .pp-bottom');if(!bt)return;
  const over=box.scrollHeight-box.clientHeight;if(over<=0)return;
  const top=Math.max(0,...[...bt.children].map(c=>c.offsetHeight)),h=Math.max(140,top-over-2);
  for(const c of bt.children){c.style.maxHeight=h+'px';c.style.overflowY='auto';}
}
function x65ProfFitLater(){const id=playerPageId;setTimeout(()=>{try{if(state&&playerPageId===id)x65ProfFit();}catch{}},250);}
renderView=(prev=>function(){prev();try{if(state&&!state.match&&state.coachProfileDone){x65CvStrip();x65MailFit();x65ProfFit();x65ProfFitLater();}}catch(e){console.error(e);}})(renderView);
// (5) interesse falado: só clubes realistas para o jogador
function x65TalkOk(p,cid){
  const c=clubs[cid];if(!c)return false;
  if(p.u19)return false;
  const nat=countries.indexOf(p.nationality),from=clubs[p.team]?.country??(nat>=0?nat:c.country),age=p.age??25;
  const home=c.country===from||c.country===nat;
  if(!home){
    if(age<19||(p.rating??0)<55)return false;
    const k=clubContinent(c.country);
    if(k!==clubContinent(from)&&(nat<0||k!==clubContinent(nat))&&(p.rating??0)<70)return false;
  }
  try{if(vt55Join(p,cid)?.lvl==='no')return false;}catch{}
  return true;
}
function x65TalkList(p,list){
  const out=[],far=[];
  for(const x of list??[]){
    if(!x65TalkOk(p,x.c.id))continue;
    const nat=countries.indexOf(p.nationality),from=clubs[p.team]?.country;
    if(x.c.country===from||x.c.country===nat)out.push(x);else if(far.length<1)far.push(x);
  }
  return [...out,...far];
}
// (6) artigos e verbos nas notícias (clubes femininos e no plural)
const X65A={n:-1,f:null,p:null,v:null};
const X65_F={o:'a',O:'A',do:'da',Do:'Da',ao:'à',Ao:'À',no:'na',No:'Na',pelo:'pela',Pelo:'Pela',num:'numa',Num:'Numa',dum:'duma',Dum:'Duma'};
const X65_P={o:'os',O:'Os',do:'dos',Do:'Dos',ao:'aos',Ao:'Aos',no:'nos',No:'Nos',pelo:'pelos',Pelo:'Pelos'};
const X65_V={contrata:'contratam',vence:'vencem',perde:'perdem',empata:'empatam',segue:'seguem',ganha:'ganham',conquista:'conquistam',recebe:'recebem',visita:'visitam',defronta:'defrontam',joga:'jogam',anuncia:'anunciam',garante:'garantem',sobe:'sobem',desce:'descem',foi:'foram','está':'estão','é':'são',quer:'querem',tem:'têm',fez:'fizeram',vai:'vão',renova:'renovam',despede:'despedem',apresenta:'apresentam',convida:'convidam',procura:'procuram',assina:'assinam',aposta:'apostam',empresta:'emprestam',vende:'vendem',chega:'chegam','mantém':'mantêm',pede:'pedem',falha:'falham',passa:'passam',termina:'terminam',acaba:'acabam',cai:'caem',elimina:'eliminam',bate:'batem','reforça':'reforçam',contratou:'contrataram',venceu:'venceram',perdeu:'perderam',empatou:'empataram',ganhou:'ganharam',garantiu:'garantiram',assinou:'assinaram',anunciou:'anunciaram',renovou:'renovaram',despediu:'despediram',emprestou:'emprestaram',vendeu:'venderam',pediu:'pediram',fechou:'fecharam',conquistou:'conquistaram'};
function x65Re(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');}
function x65ArtBuild(){
  if(X65A.n===clubs.length)return;X65A.n=clubs.length;
  const fem=[],pl=[];
  for(const c of clubs){let nm='';try{nm=club(c.id);}catch{}if(!nm)continue;
    if(jrPl(c.id))pl.push(nm.slice(3));else if(jrFem(c.id))fem.push(nm);}
  const alt=a=>[...new Set(a)].sort((x,y)=>y.length-x.length).map(x65Re).join('|');
  const B='(^|[\\s(«"“\'—–/])',E='(?=$|[\\s.,;:!?)»"”\'—–/])';
  X65A.f=fem.length?new RegExp(B+'(o|O|do|Do|ao|Ao|no|No|pelo|Pelo|num|Num|dum|Dum) ('+alt(fem)+')'+E,'g'):null;
  X65A.p=pl.length?new RegExp(B+'(o|O|do|Do|ao|Ao|no|No|pelo|Pelo) Os ('+alt(pl)+')'+E,'g'):null;
  X65A.v=pl.length?new RegExp('(^|[.!?:]\\s+|—\\s*|«)(Os (?:'+alt(pl)+')) ('+Object.keys(X65_V).map(x65Re).join('|')+')(?=[\\s.,;:!?]|$)','g'):null;
}
function x65Art(s){
  if(typeof s!=='string'||!s)return s;
  try{x65ArtBuild();
    if(X65A.f)s=s.replace(X65A.f,(m,a,art,nm)=>a+X65_F[art]+' '+nm);
    if(X65A.p)s=s.replace(X65A.p,(m,a,art,nm)=>a+X65_P[art]+' '+nm);
    if(X65A.v)s=s.replace(X65A.v,(m,a,nm,v)=>a+nm+' '+X65_V[v]);
    s=s.replace(/\bpara as (final|meia-final)\b/g,'para a $1').replace(/\bpara as (quartos|oitavos)\b/g,'para os $1');
  }catch{}
  return s;
}
function x65Key(n){return (n.text?.length??0)+(n.subj?.length??0)*1e4+(typeof n.b40==='string'?n.b40.length:0)*1e8;}
function x65Fix(n){
  for(const k of ['text','subj','text0','b40','headline'])if(typeof n[k]==='string')n[k]=x65Art(n[k]);
  if(Array.isArray(n.tf46?.p))n.tf46.p=n.tf46.p.map(x65Art);
  n.x65=x65Key(n);
}
// notícias a que se acrescenta texto depois de criadas (e as das gravações antigas): corrigidas antes de desenhar
function x65Sweep(){const L=state?.dailyNews;if(!Array.isArray(L))return;for(const n of L)if(n&&typeof n==='object'&&n.x65!==x65Key(n))x65Fix(n);}
pushNews=(prev=>function(item,...a){
  const n=prev(item,...a);
  try{if(n&&typeof n==='object')x65Fix(n);}catch(e){console.error(e);}
  return n;
})(pushNews);
renderView=(prev=>function(){try{if(state&&state.coachProfileDone)x65Sweep();}catch(e){console.error(e);}prev();})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
#app .cv-panel.x65-cv{padding:7px 14px;margin:0 0 10px}
#app .x65-cv-row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
#app .x65-cv-row>b{text-transform:uppercase;letter-spacing:.05em;font-size:.8rem;color:#ffd56e}
#app .x65-cv-n{font-size:.8rem;color:#aab3c5}
#app .x65-cv-c{display:inline-flex;align-items:center;gap:6px;padding:3px 9px;border-radius:7px;background:#ffffff0d;font-size:.86rem}
#app .x65-cv-c small{color:#8a93a6}
#app .x65-cv-row button{margin-left:auto}
#app .pp-page .sc-rep{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
#app .pp-page .sc-rep>header{border:0;background:none;padding:6px 0 6px 16px;flex-direction:column;align-items:flex-start;gap:2px}
#app .pp-page .sc-rep .sc-body{display:flex;align-items:center;gap:16px;flex-wrap:wrap;flex:1;padding:6px 16px 6px 0}
#app .pp-page .sc-rep .sc-body p{margin:0}
#app .pp-page .sc-rep .sc-body .tk-actions{margin:0}
#app .pp-page .pp-bottom>.fx-month{margin-bottom:0}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
