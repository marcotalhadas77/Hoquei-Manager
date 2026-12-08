"""V6.09 · Visão geral da seleção ao jeito do FM (prévia aprovada `versoes/previa_selecao_perfil.html`, com a correção
do utilizador «tirar a bandeira do perfil do país, para dar espaço para o equipamento»).
- Esquerda: «Perfil do país» (`nt609Profile`: continente, federação, provas que joga, melhor resultado no Mundial,
  último título, clubes no jogo, jogadores com clube) e por baixo o «Equipamento» (`nt607Kit`).
- Sai a lista do selecionador (continua em «Convocados»). Direita: «Próximo jogo» (`nt609Next`: jogo por jogar mais
  próximo das provas já criadas ou, antes disso, o 1.º jogo sorteado da próxima prova — `nt95Plan` + `nt97Preview`, o
  mesmo sorteio que vai ser jogado; senão a próxima prova e quando começa) e três listas como no FM: «Maiores clubes»
  (5, pela reputação, sem equipas B nem os clubes austríacos da liga suíça), «Jogadores de topo» (5 melhores da
  nacionalidade) e «Competições» (campeonatos do país com clubes, sem taças; reputação = média dos clubes).
- Tudo com clique: clubes → Ficha do clube, jogadores → perfil, campeonatos → página da liga (`data-nav-league`),
  seleções → página da seleção, prova → menu da prova (`data-nav-nt`)."""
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
// ===== V6.09 · Visão geral da seleção ao jeito do FM =====
function nt609Stars(v){
  const n=starsFromRating(v),f=Math.floor(n),h=n-f>=.5;
  return '<span class="nt609-st" title="'+String(n).replace('.',',')+' estrelas">'+'★'.repeat(f)+(h?'½':'')+'<s>'+'★'.repeat(Math.max(0,5-f-(h?1:0)))+'</s></span>';
}
function nt609Ci(c){return typeof countries!=='undefined'?countries.indexOf(c):-1;}
function nt609Clubs(c){
  const i=nt609Ci(c);if(i<0)return [];
  const aut=typeof SW75_AUT!=='undefined'?SW75_AUT:new Set();
  return clubs.filter(x=>x.country===i&&!parentOf.has(x.id)&&!aut.has(x.name));
}
function nt609Leagues(c){
  const i=nt609Ci(c);if(i<0)return [];
  const out=[];
  leagues.forEach((l,j)=>{
    try{if(standingCountry(j)!==i)return;const ids=groupTeams(j);if(!ids.length)return;
      out.push({l,j,r:ids.reduce((s,id)=>s+clubReputation(state,id),0)/ids.length});}catch{}
  });
  return out;
}
function nt609Profile(c){
  const L=[['Continente',esc(NT91_CONT[c]??'Mundo')]];
  if(NT607_FED[c])L.push(['Federação',esc(NT607_FED[c])]);
  try{const ks=NT92_K.filter(k=>NT92_EL[k](c)).map(k=>NT92_C[k].s);if(ks.length)L.push(['Provas que joga',ks.map(esc).join(' · ')]);}catch{}
  const D=nt606Data(c),wm=D.find(m=>m.label===NT92_C.wm.n),vz=n=>n+(n===1?' vez)':' vezes)');
  L.push(['Melhor resultado no Mundial',!wm?'—':wm.w.length?'Campeão ('+vz(wm.w.length):wm.v.length?'Finalista ('+vz(wm.v.length):'3.º lugar ('+vz(wm.t.length)]);
  let last=null;for(const m of D)for(const y of m.w)if(!last||pl605Key(y)>pl605Key(last[1]))last=[m.label,y];
  L.push(['Último título',last?esc(last[0])+' '+esc(last[1]):'—']);
  L.push(['Clubes no jogo',String(nt609Clubs(c).length)]);
  L.push(['Jogadores com clube',state.players.filter(p=>p.nationality===c&&!p.retired&&clubs[p.team]).length.toLocaleString('pt-PT')]);
  return '<div class="nt609-prof">'+L.map(([a,b])=>'<div><span>'+a+'</span><b>'+b+'</b></div>').join('')+'</div>';
}
function nt609Team(c){return '<div class="nt609-t">'+(FLAG_DEF[c]?'<span class="nt609-fl">'+flagIcon(c)+'</span><button class="plink" data-nat91="'+esc(c)+'">'+esc(c)+'</button>':'<b>'+esc(c)+'</b>')+'</div>';}
function nt609Next(c){
  let best=null;
  const take=(k,y,P,f,gl)=>{if(f.h==null||f.a==null||f.A!=null||f.d<state.today)return;if(f.h!==c&&f.a!==c)return;if(!best||f.d<best.f.d)best={k,y,P,f,gl};};
  try{
    for(const E of Object.values(state.nt92?.e??{})){if(E.ch)continue;for(const f of E.fx)take(E.k,E.y,{venue:E.venue,G:E.G},f);}
    if(!best&&Number.isInteger(state.nt92s))for(const S of [state.year,state.year+1]){
      if(S<state.nt92s||best)continue;
      for(const [k,y] of nt92Plan(S)){if(best)break;if(state.nt92?.e?.[k+y])continue;
        const P=nt95Plan(k,y);if(!P.G.flat().includes(c))continue;
        for(const f of nt97Preview(P).fx)take(k,y,P,f);}
    }
  }catch(e){console.error(e);}
  if(!best){
    const N=nt91Next(c);
    return '<p class="fx-empty">'+(N?esc(N.lab)+' · '+esc(N.st):'Esta seleção não tem provas marcadas nas próximas épocas.')+'</p>';
  }
  const {k,y,P,f}=best,days=Math.round((f.d-state.today)/NT92_D);
  const ph=f.ph==='g'?(P.G.length>1?'Grupo '+'AB'[f.gi]+' · ':'')+(f.r+1)+'.ª jornada':(NT92_PH[f.ph]??'');
  return '<div class="nt609-nh"><button class="plink" data-nav-nt="'+k+'">'+esc(NT92_C[k].n+' '+y)+'</button> · '+esc(ph)+(P.venue?' · '+esc(P.venue):'')+'</div>'+
    '<div class="nt609-next">'+nt609Team(f.h)+'<b class="nt609-vs">–</b>'+nt609Team(f.a)+'</div>'+
    '<div class="nt609-when">'+calendarFormat.format(f.d)+(days>0?' · daqui a '+days+(days===1?' dia':' dias'):' · hoje')+'</div>';
}
function nt609Lists(c){
  const sec=(t,s,body)=>'<section class="fx-month"><header><span>'+t+'</span>'+(s?'<small>'+s+'</small>':'')+'</header>'+body+'</section>';
  const tab=(h,rows)=>'<div class="scroll"><table class="fx-table"><thead><tr>'+h.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows+'</tbody></table></div>';
  const cl=nt609Clubs(c).map(x=>({id:x.id,r:clubReputation(state,x.id)})).sort((a,b)=>b.r-a.r).slice(0,5);
  const de=nt91De(c);
  const A=sec('Maiores clubes',cl.length?'5 primeiros':'',cl.length?tab(['Nome','Reputação'],cl.map(x=>'<tr><td>'+crestBadge(x.id,18)+' <button class="plink" data-act="club" data-id="'+x.id+'">'+esc(club(x.id))+'</button></td><td>'+nt609Stars(x.r)+'</td></tr>').join('')):'<p class="fx-empty">Não há clubes '+esc(de)+' no jogo.</p>');
  const pl=state.players.filter(p=>p.nationality===c&&!p.retired).sort((a,b)=>b.rating-a.rating||a.id-b.id).slice(0,5);
  const B=sec('Jogadores de topo',pl.length?'5 primeiros':'',pl.length?tab(['Nome','Clube'],pl.map(p=>'<tr><td>'+playerLink(p)+'</td><td>'+(clubs[p.team]?crestBadge(p.team,18)+' <button class="plink" data-act="club" data-id="'+p.team+'">'+esc(club(p.team))+'</button>':'<span class="muted">Sem clube</span>')+'</td></tr>').join('')):'<p class="fx-empty">Sem jogadores no jogo.</p>');
  const lg=nt609Leagues(c);
  const C=sec('Competições',lg.length?'campeonatos':'',lg.length?tab(['Nome','Reputação'],lg.map(x=>'<tr><td><button class="plink" data-nav-league="'+x.j+'">'+esc(x.l)+'</button></td><td>'+nt609Stars(x.r)+'</td></tr>').join('')):'<p class="fx-empty">Não há campeonatos '+esc(de)+' no jogo.</p>');
  return '<div class="nt609-three">'+A+B+C+'</div>';
}
function nt609Geral(c){
  return '<div class="nt609"><div class="nt609-l">'+
    '<section class="fx-month"><header><span>Perfil do país</span></header>'+nt609Profile(c)+'</section>'+
    '<section class="fx-month"><header><span>Equipamento</span><small>época '+state.year+'/'+String(state.year+1).slice(-2)+'</small></header>'+nt607Kit(c)+'</section>'+
    '</div><div class="nt609-r">'+
    '<section class="fx-month"><header><span>Próximo jogo</span></header>'+nt609Next(c)+'</section>'+nt609Lists(c)+
    '</div></div>';
}
"""
once("""body='<div class="nt91-cols nt607"><div>'+
      '<section class="fx-month"><header><span>Equipamento</span><small>época '+state.year+'/'+String(state.year+1).slice(-2)+'</small></header>'+nt607Kit(c)+nt607Facts(c)+'</section>'+
      '</div><div><section class="fx-month"><header><span>'+esc(sq.title)+'</span><small>'+sq.ro.length+' jogadores</small></header>'+nt91Rows(sq.ro,{short:true})+'</section></div></div>';""",
     "body=nt609Geral(c);", 'geral')
# seleções por formar (sem jogadores suficientes): Visão geral igual, com o aviso por cima
once("if(!pick.ok&&!tours.some(T=>T.ro?.[c])){\n",
     "if(!pick.ok&&!tours.some(T=>T.ro?.[c])){\n    if(NT91.sub==='geral')return '<div class=\"fx-page nt91\">'+nav+hero+'<p class=\"nt609-pf\">Seleção por formar: ainda não há jogadores suficientes '+esc(nt91De(c))+' no jogo (são precisos 2 guarda-redes e 8 jogadores de campo).</p>'+nt609Geral(c)+'</div>';\n", 'por-formar')
once("\n// ===== V3.1 · Menu lateral", JS +"\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>",
     ".nt609{display:grid;grid-template-columns:minmax(330px,400px) 1fr;gap:12px;align-items:start}\n"
     ".nt609-l,.nt609-r{display:flex;flex-direction:column;gap:12px;min-width:0}.nt609 .fx-month{margin:0}\n"
     ".nt609-prof{padding:8px 14px 12px}.nt609-prof div{display:flex;justify-content:space-between;gap:12px;padding:6px 8px;border-radius:6px}"
     ".nt609-prof div:nth-child(even){background:#ffffff06}.nt609-prof span{color:var(--muted)}.nt609-prof b{text-align:right}\n"
     ".nt609 .ck-kit img{max-width:260px}\n"
     ".nt609-nh{padding:10px 16px 0;color:var(--muted)}.nt609-next{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;padding:12px 16px 4px}"
     ".nt609-t{display:flex;flex-direction:column;align-items:center;gap:6px;font-weight:700}.nt609-fl svg{width:72px;height:auto;border-radius:4px;box-shadow:0 2px 8px #0008}"
     ".nt609-vs{font-size:1.6rem;color:var(--muted)}.nt609-when{text-align:center;color:var(--muted);padding:0 16px 12px}\n"
     ".nt609-three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;align-items:start}\n"
     ".nt609-st{color:#ffd56e;letter-spacing:1px;white-space:nowrap}.nt609-st s{color:#ffffff30;text-decoration:none}\n"
     ".nt609-pf{margin:0 0 12px;padding:10px 14px;border:1px solid #ffd56e44;border-radius:10px;background:#ffd56e0d;color:var(--muted)}\n"
     "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.09 aplicado: Visão geral da seleção ao jeito do FM")
