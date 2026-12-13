"""V6.56 · 6.ª análise ao jogo todo («Sim, corrige tudo»).
Carreira de teste FC Porto + Portugal de 01/09/2026 a agosto de 2029 (281 jogos ao vivo em 206 formatos, ≈ 1 600
ecrãs, 3 mudanças de época) e carreira nova com as passagens clube e seleção → só seleção → sem clube.
1. «JOGO» encravado: com Carreira › «Seleção» aberta (sem seleção, por exemplo depois de a federação te dispensar)
   o JOGO fazia os passos escondidos e o ecrã ficava em «Sem seleção». Os passos do dia de jogo fecham essa página;
   ser dispensado pela federação volta ao lado do clube, como a demissão.
2. Depois de seres despedido do clube deixam de chegar à caixa de correio as mensagens do clube antigo (orçamento,
   numeração, provas, lesões); as de antes do despedimento ficam.
3. Renovações: uma só mensagem de desfecho por renovação («X renovou até 30/06/AAAA»), em vez de uma por cada aviso
   «continua sem renovação».
4. Jornalistas com nomes do país (o gerador de nomes dava erro sem a lista de nomes já usados e caía sempre nos
   nomes portugueses; 611 erros na consola em 3 épocas). Visto no teste: em Itália, França e Alemanha/Suíça os
   nomes inventados esgotavam e saíam com número («Davide Ferrara Galli 2», 641 jogadores em 3 épocas): listas de
   nomes maiores (também Inglaterra) e as gravações recebem nomes novos para esses jogadores ao abrir.
5. Equipas B/C: quando faltam jogadores (2 guarda-redes e 8 de campo) jogam juniores Sub-19 do clube nesse jogo;
   no teu clube «Chamar à B» em Plantel › Sub-19 (o júnior joga também pela B, sem sair dos Sub-19). Os clubes da
   IA mandam para a B/C curta os juniores que fazem 19 anos (em vez de os dispensar) e mantêm na B os mais velhos
   quando a B ficaria sem gente.
6. Aviso do diretor desportivo quando a tua equipa A tem menos de 2 guarda-redes ou 8 jogadores de campo: no início
   da época, 10 dias antes do 1.º jogo oficial e 3 dias antes de fechar cada janela de mercado.
7. Dinheiro a mais nos clubes da IA: os apoios por jogo, os prémios das provas e a dotação anual descem para 30% num
   clube que já tem em caixa mais de 3 anos dos seus salários (o teu clube não muda). Um corte pela dimensão do
   clube empurrava muitos clubes de Espanha, Itália e França para prejuízo; assim só trava quem acumula.
8. Rapidez: a força de cada clube (top 8 do plantel) passa a ser calculada uma vez por dia para todos os clubes
   (era refeita milhares de vezes, sobretudo à segunda-feira e no mercado de verão); no mercado de verão o índice
   dos plantéis da V6.55 e o mapa dos plantéis da V5.90 já não são refeitos por inteiro a cada transferência.
9. Mensagens de convites, propostas de contrato e do clube antigo deixam de dizer «O meu clube»."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


# 1) a página «Seleção» (sem seleção) não fica por cima do dia de jogo do clube
once("if(!NT21V.on||!state||titleOpen||careerMenuOpen||state.match||state.matchSummary||!state.coachProfileDone)return;",
     "if(!NT21V.on||!state||titleOpen||careerMenuOpen||state.match||state.matchSummary||!state.coachProfileDone||prematchOpen||PM22?.on)return;",
     "nt21-overlay")

# 8b) mercado: o mapa dos plantéis (V5.90) era deitado fora a cada transferência e refeito logo a seguir
once("completeTransfer=(prev=>function(...a){try{return prev(...a);}finally{SQ90.map=null;}})(completeTransfer);",
     "completeTransfer=(prev=>function(p,...a){const M=SQ90.map;try{return prev(p,...a);}finally{if(M&&p&&p.team!=null){let L=M.get(p.team);if(!L)M.set(p.team,L=[]);if(!L.includes(p))L.push(p);SQ90.map=M;}else SQ90.map=null;}})(completeTransfer);",
     "sq90-incremental")

JS = r"""
// ===== V6.56 · 6.ª análise ao jogo todo =====
// 1) JOGO com a página «Seleção» aberta: os passos do dia de jogo fecham-na
pm22Go=(prev=>function(step){try{NT21V.on=false;}catch{}return prev(step);})(pm22Go);
// ser dispensado pela federação volta ao lado do clube (como a demissão)
nt21Judge=(prev=>function(E,c,final){
  let had=null;try{had=userCoach()?.nt??null;}catch{}
  const r=prev(E,c,final);
  try{if(had&&!userCoach()?.nt){const was=NT23.on;NT23.side='club';NT23.on=false;NT21V.on=false;if(was)tab=tabs[0];}}catch(e){console.error(e);}
  return r;
})(nt21Judge);

// 2) despedido do clube: as mensagens do clube antigo depois do despedimento não aparecem
dailyFeed=(prev=>function(){
  const u=state?unemp():null;
  if(!u||u.start23||u.old==null)return prev();
  const all=state.dailyNews??[],old=owningClub(u.old),since=u.since??0;
  const hide=n=>n.mine&&n.day>since&&n.team!=null&&clubs[n.team]&&owningClub(n.team)===old&&n.iv32inv==null&&n.iv32o==null&&!nt23IsNt(n);
  if(!all.some(hide))return prev();
  state.dailyNews=all.filter(n=>!hide(n));
  try{return prev();}finally{state.dailyNews=all;}
})(dailyFeed);

// 3) renovações: um só desfecho por renovação
function x656RenewNews(n){return !!n?.actions?.includes('renew')&&/já renovou até/.test(String(n.answered??''));}
r40Sweep=(prev=>function(){
  try{
    const L=state?.dailyNews;
    if(L&&state.r40){
      const last=new Map();
      for(const n of L)if(!n.r40&&!n.r40src&&x656RenewNews(n)&&n.pid!=null){const k=n.pid+'|'+n.answered;const o=last.get(k);if(!o||n.id>o.id)last.set(k,n);}
      for(const n of L)if(!n.r40&&!n.r40src&&x656RenewNews(n)&&n.pid!=null&&last.get(n.pid+'|'+n.answered)!==n)n.r40=2;
    }
  }catch(e){console.error(e);}
  return prev();
})(r40Sweep);
r40Build=(prev=>function(n,out){
  try{
    if(x656RenewNews(n)){
      const p=state.players[n.pid],m=String(out??n.answered).match(/até (\d\d\/\d\d\/\d{4})/);
      if(p&&m){
        const where=p.team!=null&&clubs[p.team]?' n'+r40Art(p.team):'';
        let who='';try{who=nb40Who(p);}catch{}
        return {kind:n.kind,team:n.team??p.team,pid:p.id,subj:p.name+' renovou até '+m[1],
          body:(who||p.name)+' renovou o contrato'+where+' até '+m[1]+', com um salário de '+cash(p.wage||0)+' por mês.'};
      }
    }
  }catch(e){console.error(e);}
  return prev(n,out);
})(r40Build);

// 4) nomes inventados (jornalistas e outros) sem a lista de nomes já usados
academyName=(prev=>function(team,names){
  return prev(team,names instanceof Set?names:new Set(Array.isArray(names)?names:[]));
})(academyName);

// 4b) Itália, França e Alemanha/Suíça (e Inglaterra): os nomes inventados esgotavam (≈ 800 combinações) e saíam
// com número («Davide Ferrara Galli 2»); listas maiores e, se ainda assim estiver ocupado, dois apelidos sem número
const X656_NM={
  it:['Alessandro Andrea Antonio Davide Emanuele Francesco Gabriele Giacomo Giovanni Giuseppe Leonardo Lorenzo Luca Marco Matteo Mattia Michele Nicola Paolo Pietro Riccardo Roberto Samuele Simone Stefano Tommaso Federico Filippo Alberto Alessio Christian Claudio Cristian Daniele Dario Diego Edoardo Elia Enrico Fabio Gianluca Giorgio Jacopo Manuel Massimo Mirko Nicolò Raffaele Salvatore Sergio Thomas Valerio Vincenzo Vittorio Achille Denis Ivan Kevin Luigi Mario Nicholas Omar Patrick Ruben Tobia',
      'Rossi Russo Ferrari Esposito Bianchi Romano Colombo Ricci Marino Greco Bruno Gallo Conti De_Luca Mancini Costa Giordano Rizzo Lombardi Moretti Barbieri Fontana Santoro Mariani Rinaldi Caruso Ferrara Galli Martini Leone Longo Gentile Martinelli Vitale Lombardo Serra Coppola De_Santis Marchetti Parisi Villa Conte Ferraro Ferri Fabbri Bianco Marini Grasso Valentini Messina Sala De_Angelis Gatti Pellegrini Palumbo Sanna Farina Rizzi Monti Cattaneo Morelli Amato Silvestri Mazza Testa Grassi Pellegrino Carbone Giuliani Benedetti Barone Rossetti Caputo Montanari Guerra Palmieri Bernardi Martino Fiore De_Rosa Ferretti Bellini Basile Riva Donati Piras Vitali Battaglia Sartori Neri Costantini Milani Pagano Ruggiero Sorrentino Orlando Negri Zanetti Bonetti Zanella Dal_Santo Pozzan Zordan Tognon Dalla_Valle Pegoraro Cappellari Toniolo Bertoldo Visentin Zanon Marcon Bortolato Fabris Benetti Dal_Pra Zambon Tessaro Lovato Bertacco Nardi Baldi Carraro'],
  fr:['Lucas Hugo Louis Gabriel Arthur Jules Nathan Léo Raphaël Adam Ethan Tom Noah Enzo Mathis Théo Maxime Clément Antoine Alexandre Baptiste Paul Victor Martin Quentin Romain Thomas Nicolas Julien Pierre Bastien Florian Kévin Valentin Corentin Dylan Axel Evan Timéo Sacha Mathéo Liam Nolan Robin Simon Benjamin Adrien Damien Guillaume Jérémy Loïc Mathieu Rémi Sébastien Thibault Vincent Yanis Erwan Gaël Killian Malo Titouan Yann Gwenaël Aurélien',
      'Martin Bernard Thomas Petit Robert Richard Durand Dubois Moreau Laurent Simon Michel Lefebvre Leroy Roux David Bertrand Morel Fournier Girard Bonnet Dupont Lambert Fontaine Rousseau Vincent Muller Lefèvre Faure André Mercier Blanc Guérin Boyer Garnier Chevalier François Legrand Gauthier Garcia Perrin Robin Clément Morin Nicolas Henry Roussel Mathieu Gautier Masson Marchand Duval Denis Dumont Lemaire Noël Meyer Dufour Meunier Brun Blanchard Giraud Joly Rivière Brunet Gaillard Barbier Arnaud Martinez Gérard Roche Renard Schmitt Roy Leroux Colin Vidal Caron Picard Roger Fabre Aubert Lemoine Renaud Dumas Lacroix Olivier Philippe Bourgeois Benoît Rey Leclerc Rolland Leclercq Lecomte Lopez Dupuy Guillot Hubert Berger Carpentier Dupuis Moulin Deschamps Huet Vasseur Boucher Fleury Royer Klein Jacquet Poirier Marty Aubry Guyot Carré Charpentier Ménard Maillard Baron Bertin Bailly Hervé Schneider Le_Gall Le_Goff Le_Roux Tanguy Riou Guillou'],
  de:['Lukas Leon Finn Jonas Noah Elias Paul Ben Luis Felix Maximilian Henry Moritz Tim Niklas Julian Jan Philipp Tobias Fabian Simon Florian Sebastian Marcel Dominik Kevin Patrick Daniel David Alexander Jannik Lennard Lennart Nils Malte Matthias Johannes Christian Stefan Marco Marvin Robin Pascal Dennis Sven Jonathan Leo Emil Anton Theo Max Oskar Mats Erik Till Mika Ole Hannes Lars Timo Kai Benedikt Valentin Raphael Samuel Levin Joel Nico Yannick Luca Fynn Jakob Linus Cedric Silvan Dario Gian Reto Andrin',
      'Müller Schmidt Schneider Fischer Weber Meyer Wagner Becker Schulz Hoffmann Schäfer Koch Bauer Richter Klein Wolf Schröder Neumann Schwarz Zimmermann Braun Krüger Hofmann Hartmann Lange Schmitt Werner Schmitz Krause Meier Lehmann Schmid Schulze Maier Köhler Herrmann König Walter Mayer Huber Kaiser Fuchs Peters Lang Scholz Möller Weiß Jung Hahn Schubert Vogel Friedrich Keller Günther Frank Berger Winkler Roth Beck Lorenz Baumann Franke Albrecht Schuster Ludwig Böhm Winter Kraus Schumacher Krämer Vogt Stein Jäger Otto Sommer Groß Seidel Heinrich Brandt Haas Schreiber Graf Schulte Dietrich Ziegler Kuhn Pohl Engel Horn Busch Bergmann Voigt Sauer Arnold Wolff Pfeiffer Gerber Brunner Steiner Moser Wyss Baumgartner Zürcher Bühler Rüegg Studer Fankhauser Aebi Hug Kunz Lüthi Burri Siegrist Bachmann Hostettler Meister Gfeller Ammann Egli Frei Graber Kern Marti Odermatt Rohrer'],
  en:['Oliver George Harry Jack Jacob Charlie Thomas Oscar William James Joshua Alfie Henry Leo Archie Ethan Joseph Freddie Samuel Alexander Logan Daniel Isaac Max Benjamin Mason Lucas Edward Harrison Jake Dylan Riley Finley Theo Sebastian Adam Zachary Arthur Toby Jayden Luke Harley Lewis Tyler Callum Matthew Ryan Liam Connor Kieran Nathan Aaron Jamie Ben Sam Tom Joe Rory Owen Jordan Elliot Ellis Reece Bradley Kyle',
      'Smith Jones Williams Taylor Brown Davies Evans Wilson Thomas Johnson Roberts Robinson Thompson Wright Walker White Edwards Hughes Green Hall Lewis Harris Clarke Patel Jackson Wood Turner Martin Cooper Hill Ward Morris Moore Clark Lee King Baker Harrison Morgan Allen James Scott Phillips Watson Davis Parker Price Bennett Young Griffiths Mitchell Kelly Cook Carter Richardson Bailey Collins Bell Shaw Murphy Miller Cox Richards Khan Marshall Anderson Simpson Ellis Adams Wilkinson Foster Chapman Powell Webb Rogers Gray Mason Hunt Campbell Matthews Owen Palmer Holmes Mills Barnes Knight Lloyd Butler Russell Barker Fisher Stevens Jenkins Murray Dixon Harvey Graham Pearson Fletcher Walsh Gibson Howard Andrews Stewart Elliott Reynolds Saunders Payne Fox Ford Pearce Day Brooks West Lawrence Cole Atkinson Spencer Gill Dawson Ball Burton']
};
function x656Loc(team){let l=null;try{l=a36Locale(team);}catch{}if(l==='fr'||l==='it')return l;const c=clubs[team]?.country;return c==null?null:academyLocale[c]??null;}
function x656Fresh(loc,S){
  const P=X656_NM[loc]??['',''],base=academyNamePools[loc]??academyNamePools.pt??['',''];
  const f=[...new Set((P[0]+' '+base[0]).split(' ').filter(Boolean))],l=[...new Set((P[1]+' '+base[1]).split(' ').filter(Boolean))].map(x=>x.replaceAll('_',' '));
  if(!f.length||!l.length)return null;
  const r=a=>a[Math.floor(Math.random()*a.length)];
  for(let i=0;i<600;i++){const n=r(f)+' '+r(l);if(!S.has(n))return n;}
  // ainda ocupado: dois apelidos diferentes, sem número
  for(let i=0;i<600;i++){const a=r(l),b=r(l);if(a===b)continue;const n=r(f)+' '+a+' '+b;if(!S.has(n))return n;}
  return null;
}
academyName=(prev=>function(team,names){
  const r=prev(team,names);
  try{if(/ \d+$/.test(r)){const n=x656Fresh(x656Loc(team),names instanceof Set?names:new Set());if(n)return n;}}catch(e){console.error(e);}
  return r;
})(academyName);
// gravações com nomes numerados: nome novo uma vez (também no histórico dos Sub-19)
function x656NameFix(s){
  if(!s||!Array.isArray(s.players)||!s.players.some(p=>/ \d+$/.test(p?.name??'')))return;
  const names=new Set(s.players.map(p=>p.name)),moved=new Map();
  const ctryClub=new Map();for(const c of clubs)if(!ctryClub.has(c.country))ctryClub.set(c.country,c.id);
  for(const p of s.players){
    if(!/ \d+$/.test(p.name??''))continue;
    let team=p.team>=0&&clubs[p.team]?p.team:null;
    if(team==null){const ci=countries.indexOf(p.nationality);if(ci>=0)team=ctryClub.get(ci)??null;}
    if(team==null)continue;
    const n=x656Fresh(x656Loc(team),names);if(!n)continue;
    names.add(n);p.name=n;moved.set(p.id,n);
  }
  for(const H of Object.values(s.u35?.h??{}))for(const x of H)for(const k of ['top','rev'])if(x?.[k]&&moved.has(x[k][0]))x[k][1]=moved.get(x[k][0]);
  for(const C of Object.values(s.u35?.c??{}))for(const k of ['top','rev'])if(C?.[k]&&moved.has(C[k][0]))C[k][1]=moved.get(C[k][0]);
}
validate=(prev=>function(s,...a){const r=prev.call(this,s,...a);try{x656NameFix(r);}catch(e){console.error(e);}return r;})(validate);

// 8) força dos clubes calculada uma vez por dia para todos (e refeita só para quem muda de plantel)
const CS656={st:null,d:null,m:null,dirty:new Set()};
function cs656Dirty(...ids){for(const t of ids)if(t!=null)CS656.dirty.add(t);}
clubStrength=(prev=>function(id){
  if(!state?.players)return prev(id);
  if(CS656.st!==state||CS656.d!==state.today||!CS656.m){
    CS656.st=state;CS656.d=state.today;CS656.dirty.clear();
    const g=new Map();
    for(const p of state.players){if(p.retired)continue;let a=g.get(p.team);if(!a)g.set(p.team,a=[]);a.push(p.rating/5);}
    const m=new Map();for(const [t,a] of g){a.sort((x,y)=>y-x);const top=a.slice(0,8);m.set(t,top.length?average(top):0);}
    CS656.m=m;
  }
  if(CS656.dirty.has(id)){CS656.dirty.delete(id);const v=prev(id);CS656.m.set(id,v);return v;}
  return CS656.m.get(id)??0;
})(clubStrength);
completeTransfer=(prev=>function(p,buyer,...a){const from=p?.team;try{return prev(p,buyer,...a);}finally{cs656Dirty(from,p?.team,buyer);}})(completeTransfer);
routeProdigy=(prev=>function(p,team,...a){const from=p?.team;try{return prev(p,team,...a);}finally{cs656Dirty(from,p?.team,team);}})(routeProdigy);
// mercado de verão: o índice dos plantéis (V6.55) era refeito por inteiro a cada transferência; agora só mudam
// as duas equipas do negócio
completeTransfer=(prev=>function(p,buyer,...a){
  let T=null,from=null;
  try{const key=state.today+'|'+(state.transfers?.length??0)+'|'+VT55.v;if(VT55.idx&&VT55.ik===key){T=VT55.idx;from=p?.team;}}catch{}
  const r=prev(p,buyer,...a);
  try{
    if(T&&p){
      const by=(x,y)=>y.rating-x.rating;
      const lvl=t=>{const s=t.all.map(q=>q.rating).sort((x,y)=>y-x).slice(0,5);t.lvl=s.length?s.reduce((u,x)=>u+x,0)/s.length:50;t.mg=t.all.reduce((m,q)=>Math.max(m,q.gamesPlayed??0),0);};
      const out=T.get(from);if(out){for(const k of ['g','f','all']){const i=out[k].indexOf(p);if(i>=0)out[k].splice(i,1);}lvl(out);}
      if(!p.retired&&!p.u19&&p.team!=null&&p.team>=0&&clubs[p.team]){
        let t=T.get(p.team);if(!t)T.set(p.team,t={g:[],f:[],all:[],mg:0,lvl:50});
        const arr=p.role==='GR'?t.g:t.f;if(!arr.includes(p)){arr.push(p);arr.sort(by);}if(!t.all.includes(p))t.all.push(p);lvl(t);
      }
      VT55.ik=state.today+'|'+(state.transfers?.length??0)+'|'+VT55.v;
    }
  }catch(e){console.error(e);VT55.ik=null;}
  return r;
})(completeTransfer);
// mudanças em massa (fim e início da época): volta a calcular tudo
advanceSeason=(prev=>function(...a){CS656.m=null;try{return prev.apply(this,a);}finally{CS656.m=null;}})(advanceSeason);
startSeason=(prev=>function(...a){CS656.m=null;try{return prev.apply(this,a);}finally{CS656.m=null;}})(startSeason);
closeContracts=(prev=>function(...a){CS656.m=null;try{return prev.apply(this,a);}finally{CS656.m=null;}})(closeContracts);
promoteAcademy=(prev=>function(...a){CS656.m=null;try{return prev.apply(this,a);}finally{CS656.m=null;}})(promoteAcademy);

// 5) equipas B/C curtas: juniores Sub-19 do clube jogam nesse jogo (e os que chamaste à B jogam sempre)
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  const moved=[];
  try{
    if(state?.u19){
      let day=null;
      for(const t of [home,away]){
        const main=owningClub(t);if(main===t||!clubs[t]||!u19Has(main))continue;
        day??=fixtureDay({...fixture,label,round});
        const ok=p=>!p.b86&&!activeLoan(p)&&!playerUnavailable(p,day)&&!(label&&bannedFor(p,label));
        const pool=u19List(main).filter(ok).sort((a,b)=>b.rating-a.rating);
        const flag=pool.filter(p=>p.x56b===t),pick=new Set(flag),need=b86Short(t,day,label);
        let gk=need.gk-flag.filter(p=>p.role==='GR').length,sk=need.sk-flag.filter(p=>p.role!=='GR').length;
        for(const p of pool){if(pick.has(p)||(p.role==='GR'?gk<=0:sk<=0))continue;if(p.role==='GR')gk--;else sk--;pick.add(p);}
        for(const p of pick){moved.push([p,p.team]);p.b86={from:main,d:day,tmp:1,x656:1};p.team=t;}
      }
      if(moved.length){if(SQ90.on)SQ90.map=null;cs656Dirty(home,away,...moved.map(x=>x[1]));}
    }
  }catch(e){console.error(e);}
  try{return prev(home,away,label,round,knockout,fixture);}
  finally{
    if(moved.length){for(const [p,t] of moved){if(!p.retired)p.team=t;if(p.b86?.x656)delete p.b86;}
      if(SQ90.on)SQ90.map=null;cs656Dirty(home,away,...moved.map(x=>x[1]));}
  }
})(play);
// juniores que fazem 19 anos: a IA manda-os para a equipa de reserva que precisa (em vez de os dispensar)
function x656Gap(t,gk){try{return (gk?2:9)-squad(t).filter(q=>!q.retired&&!q.u19&&(q.role==='GR')===gk).length;}catch{return 0;}}
u19Apply=(prev=>function(p,d){
  try{
    delete p.x56b;
    const main=owningClub(p.team),mine=!unempSafe()&&main===owningClub(state.team);
    const R=reserveTeams(main).filter(t=>t!==main);
    if(R.length&&(d==='b'||(d==='x'&&!mine))){
      const gk=p.role==='GR';let best=null,gap=0;
      for(const t of R){const g=x656Gap(t,gk);if(g>gap){gap=g;best=t;}}
      if(best!=null){const r=prev(p,'b');if(r==='b'&&p.team!==best){p.team=best;cs656Dirty(best);}return r;}
    }
  }catch(e){console.error(e);}
  return prev(p,d);
})(u19Apply);
// fim de contrato: a B fica com os mais velhos quando ficaria sem gente
vt55ClubKeep=(prev=>function(p){
  const r=prev(p);
  try{
    if(!r.keep){const own=owningClub(p.team);
      if(p.team!==own&&(p.age??25)<=34){const gk=p.role==='GR',n=squad(p.team).filter(q=>!q.retired&&!q.u19&&q.id!==p.id&&(q.role==='GR')===gk).length;
        if(n<(gk?2:8))return {...r,keep:true,s:Math.max(1,r.s)};}}
  }catch{}
  return r;
})(vt55ClubKeep);
// Plantel › Sub-19: «Chamar à B» / «Tirar da B»
u19Page=(prev=>function(...a){
  const h=prev(...a);
  try{
    const main=state.team,B=u19Kid(main);if(!B)return h;
    const t=document.createElement('template');t.innerHTML=h;
    for(const tr of t.content.querySelectorAll('.u19-table tbody tr')){
      const bt=tr.querySelector('[data-b86]');if(!bt)continue;
      const p=state.players[Number(String(bt.dataset.b86).split(':')[1])];if(!p)continue;
      const acts=tr.querySelector('.u19-acts');
      if(acts)acts.insertAdjacentHTML('beforeend',p.x56b===B?'<button class="mk-mini" data-x656="nob:'+p.id+'">Tirar da B</button>':'<button class="mk-mini" data-x656="b:'+p.id+'">Chamar à B</button>');
      if(p.x56b===B&&!p.b86){const st=tr.querySelector('.u19-st');if(st){st.className='u19-st b';st.textContent='Joga pela B';}}
    }
    const n=u19List(main).filter(p=>p.x56b===B).length,f=t.content.querySelector('.u19-facts');
    if(f)f.insertAdjacentHTML('beforeend','<div><span>Jogam pela B</span><b>'+n+'</b></div>');
    return t.innerHTML;
  }catch(e){console.error(e);return h;}
})(u19Page);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-x656]');if(!b||typeof state==='undefined'||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(state.match||state.matchSummary)return;
  const [act,id]=String(b.dataset.x656).split(':'),p=state.players[Number(id)];
  if(!p?.u19||owningClub(p.team)!==state.team)return;
  const B=u19Kid(state.team);if(!B)return;
  if(act==='b'){p.x56b=B;commit(p.name+' passa a jogar também pela '+club(B)+' (continua nos Sub-19).');}
  else if(act==='nob'){delete p.x56b;commit(p.name+' deixa de jogar pela '+club(B)+'.');}
},true);

// 6) aviso do diretor desportivo: plantel principal curto
function x656Count(n,one,many,zero){return n===0?zero:n===1?one:n+' '+many;}
function x656Warn(day){
  if(!state?.coachProfileDone||unempSafe()||!clubs[state.team]||owningClub(state.team)!==state.team||state.match||state.matchSummary)return;
  const d=new Date(day),m=d.getUTCMonth(),dd=d.getUTCDate();
  let first=null;try{first=firstOfficialDay();}catch{}
  const W=state.x656w=state.x656w?.y===state.year?state.x656w:{y:state.year};
  let k=null,when='';
  if(m===9&&dd>=12&&dd<=15&&!W.c){k='c';when='O mercado fecha a 15/10. ';}
  else if(m===0&&dd>=12&&dd<=15&&!W.d){k='d';when='O mercado fecha a 15/01. ';}
  else if(first!=null&&day<first&&first-day<=10*DAY&&!W.b){k='b';when='O primeiro jogo oficial é a '+shortDate(first)+'. ';}
  else if((m===7||m===8)&&!W.a){k='a';when='';}
  if(!k)return;
  const A=squad(state.team).filter(p=>!p.retired&&!p.u19&&!p.b86);
  const G=A.filter(p=>p.role==='GR').length,F=A.length-G,gk=Math.max(0,B86.GR-G),sk=Math.max(0,B86.SK-F);
  W[k]=1;if(k==='b'||k==='c')W.a=1;
  if(!gk&&!sk)return;
  const parts=[];if(gk)parts.push(gk===1?'um guarda-redes':gk+' guarda-redes');if(sk)parts.push(sk===1?'um jogador de campo':sk+' jogadores de campo');
  const hasB=b86Kids(state.team).length>0,hasU=!!state.u19;
  const src=hasB&&hasU?'jovens da equipa B e dos Sub-19':hasB?'jovens da equipa B':hasU?'juniores dos Sub-19':'jogadores que não estão prontos';
  const how=['contratar no Mercado (jogadores sem clube podem ser contratados mesmo com o mercado fechado)'];
  if(hasU)how.push('subir juniores em Plantel › Sub-19');if(hasB)how.push('chamar jovens da equipa B');
  pushNews({kind:'club',mine:true,team:state.team,subj:'Plantel curto: '+(gk+sk===1?'falta ':'faltam ')+parts.join(' e '),
    text:'O diretor desportivo avisa que a equipa A tem '+x656Count(G,'um guarda-redes','guarda-redes','nenhum guarda-redes')+' e '+x656Count(F,'um jogador de campo','jogadores de campo','nenhum jogador de campo')+
      '. Cada jogo precisa de pelo menos '+B86.GR+' guarda-redes e '+B86.SK+' jogadores de campo. '+when+
      'Enquanto faltarem, nos dias de jogo entram '+src+', o que enfraquece a equipa. Podes '+how.slice(0,-1).join(', ')+(how.length>1?' ou ':'')+how.at(-1)+'.'});
}
moodDay=(prev=>function(day){prev(day);try{x656Warn(day);}catch(e){console.error(e);}})(moodDay);

// 7) clubes da IA com muito dinheiro guardado recebem menos apoios, prémios e dotação
const X656={cut:.3,months:36,floor:2000};
const X656F={st:null,d:null,w:null};
function x656Wages(id){
  if(X656F.st!==state||X656F.d!==state.today||!X656F.w){
    const m=new Map();for(const p of state.players){if(p.retired||p.team<0||p.u19)continue;m.set(p.team,(m.get(p.team)??0)+(p.wage||0));}
    X656F.st=state;X656F.d=state.today;X656F.w=m;
  }
  return X656F.w.get(id)??0;
}
postFinance=(prev=>function(s,id,type,amount,note=''){
  try{
    if(s===state&&amount>0&&clubs[id]&&(type==='matchBonus'||type==='prize'||(type==='boardBudget'&&String(note).startsWith('Dotação anual')))){
      const mine=!unempSafe()&&owningClub(id)===owningClub(state.team);
      const acc=s.finances?.[id];
      if(!mine&&acc&&acc.balance>X656.months*Math.max(X656.floor,x656Wages(id))){
        amount=Math.round(amount*X656.cut);
        note=(note?note+' · ':'')+'reduzido a 30%: o clube já tem em caixa mais de 3 anos de salários';
      }
    }
  }catch(e){console.error(e);}
  return prev(s,id,type,amount,note);
})(postFinance);

// 9) convites, propostas e mensagens do clube antigo sem «O meu clube»
function x656Kicker(){
  const rd=document.querySelector('#app .ib-read[data-ib-open]');if(!rd)return;
  const n=(state.dailyNews??[]).find(x=>String(x.id)===rd.dataset.ibOpen);if(!n?.mine)return;
  const sm=rd.querySelector(':scope>header small');if(!sm||!sm.textContent.includes(' · O meu clube'))return;
  const u=unempSafe(),base=sm.textContent.replace(' · O meu clube','');let lab=null;
  if(n.iv32inv!=null&&clubs[n.iv32inv])lab='Convite para treinador · '+club(n.iv32inv);
  else if(n.iv32o!=null)lab='Proposta de contrato';
  else if(n.nt21inv)lab='Convite · Seleção';
  else if(nt23IsNt(n))return;
  else if(u)lab=base+(n.team!=null&&clubs[n.team]&&owningClub(n.team)===owningClub(u.old)?' · Antigo clube':'');
  else if(n.team!=null&&clubs[n.team]&&owningClub(n.team)!==owningClub(state.team))lab=base;
  if(lab!=null)sm.textContent=lab;
}
renderView=(prev=>function(...a){const r=prev(...a);try{if(state&&!state.match)x656Kicker();}catch(e){console.error(e);}return r;})(renderView);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
