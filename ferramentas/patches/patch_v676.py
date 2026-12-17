"""V6.76 — fase 2 do 3D, passo 1: jogos em campo neutro também em 3D («Sim, começa»).
Até aqui o 3D só passava os jogos no pavilhão do clube da casa (`m3dClubLive` deixava de fora `live.neutral`, as taças de
abertura e os jogos noutro pavilhão). Agora passa também a Elite Cup, as Supertaças, as Final Four/Final Eight europeias,
o Mundial de Clubes, o Pan-Americano, as fases finais das taças e as ligas jogadas num só pavilhão (Japan League,
torneios da Colômbia, do México e dos EUA). Só ficam de fora as seleções (passo 2).
O pavilhão é o da sede (`gameVenue`): se for o pavilhão de um clube do jogo (`m3dVenueId`: mesmo nome e cidade; principal
primeiro), o 3D monta esse pavilhão (também os especiais: Benfica, FC Porto, Sporting…) com as cores, o emblema no chão e
as letras nas cadeiras desse clube; se for um pavilhão sem clube (Cidadela, Bay Sports Arena, Tsukuba…) monta um pavilhão
neutro, cinzento-azulado e sem emblema no chão. As equipas jogam com os seus equipamentos e emblemas (camisolas, marcador,
bancos, bandeiras, placas com os emblemas); em campo neutro os adeptos de cada equipa ficam numa metade do pavilhão, as placas
têm as empresas do país do pavilhão (sem patrocinadores de clube) e o nome da prova. O motor separa o dono do pavilhão
(`PAV.club`, pelo `CFG.qs`) da equipa da casa (`PAV.team`, `CFG.home`): mudanças em `ferramentas/motor3d/monta_motor.py`.
Jogo em campo neutro no pavilhão da equipa da casa = como antes (jogo em casa). Se o 3D for desligado a meio de um lance
(`m3dDrop`), a pista 2D salta para o fim do lance e o jogo continua.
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


# --- que jogos passam em 3D: todos os jogos de clubes (as seleções ficam para o passo 2) ---
once("""function m3dClubLive(live){
  if(!live||live.nt22||live.neutral||(live.openingDay!==undefined&&!live.friendly))return false;
  try{const v=gameVenue(live),a=clubArenas.get(live.home);if(v?.name&&a?.name&&v.name!==a.name)return false;}catch{}
  return clubs[live.home]&&clubs[live.away];
}""", """function m3dClubLive(live){
  if(!live||live.nt22)return false;
  return !!(clubs[live.home]&&clubs[live.away]);
}""", "jogos de clubes em 3D")

# --- configuração: pavilhão da sede ---
once("""  return {PAVD:P,away:seen.get(A),clash,qs:'?clube='+encodeURIComponent(P.clubs[0].n)+'&lotacao='+Math.round(occ*100)};""",
     """  const C={PAVD:P,away:seen.get(A),clash,qs:'?clube='+encodeURIComponent(P.clubs[0].n)+'&lotacao='+Math.round(occ*100)};
  try{await m3dVenue(live,C,occ);}catch(e){console.error(e);}
  return C;""", "pavilhão da sede")

JS = r"""
// ===== V6.76 · 3D em campo neutro: o pavilhão é o da sede, as equipas são as do jogo =====
// clube dono do pavilhão onde se joga (mesmo nome e cidade; a casa, o visitante e os clubes principais primeiro); null = pavilhão sem clube
function m3dNeutral(live){return !!(live.neutral||(live.openingDay!==undefined&&!live.friendly));}
function m3dVenueId(live,V){
  const ha=clubArenas.get(live.home);
  if(!V)return live.home;
  if(!V.name)return m3dNeutral(live)&&V.city?null:live.home;   // sem nome: em casa é o pavilhão da casa; em campo neutro, um pavilhão da cidade
  if(ha?.name===V.name)return live.home;
  let vid=null,best=-1;
  if(V.name)for(const [id,a] of clubArenas){
    if(!a||a.name!==V.name||!clubs[id])continue;
    const loc=travelLocations.get(id);if(V.city&&loc?.city&&loc.city!==V.city)continue;
    const sc=(id===live.away?2e6:parentOf.get(id)==null?1e6:0)+(a.capacity||0);
    if(sc>best){best=sc;vid=id;}
  }
  return vid;
}
async function m3dVenue(live,C,occ){
  const P=C.PAVD,H=live.home;let V=null;try{V=gameVenue(live);}catch{}
  const vid=m3dVenueId(live,V);
  if(vid===H)return;                       // no pavilhão da casa: como antes
  const neutral=m3dNeutral(live);
  const hi=P.clubs.findIndex(c=>c&&c.id===H);if(hi<0)return;
  let vc;
  if(vid!=null){const k=P.clubs.findIndex(c=>c&&c.id===vid);if(k>=0)vc=P.clubs[k];else{vc=await m3dClub(vid,false,P);P.clubs.push(vc);}}
  else{
    let cap=V?.capacity??null;try{cap=cap||gameEconomics(live)?.capacity||null;}catch{}
    vc={id:-1,n:V?.name||('Pavilhão de '+(V?.city||'')),pv:V?.name||null,cap,city:V?.city||null,co:P.clubs[hi].co,lg:null,div:1,par:null,pid:null,
      rgb:[70,80,96],wh:0,crest:null,kit:null,ini:'',fem:0,pl:0,sq:[],nocrest:1};
    while(P.clubs.some(c=>c&&c.n===vc.n))vc.n+=' ';
    P.clubs.push(vc);
  }
  // placas: em campo neutro só as empresas do país do pavilhão (sem patrocinadores de clube)
  if(neutral&&vc.co){const sp=[],had=new Set();
    for(const L of SP7_CO[vc.co]||[])for(const n of L){if(had.has(n)||sp.length>=8)continue;const src=sp7LogoSrc(n);if(src){had.add(n);sp.push([n,src]);}}
    P.sp[vc.co]=sp;}
  C.home=hi;C.neutral=neutral?1:0;if(neutral)C.comp=live.label||'';
  C.qs='?clube='+encodeURIComponent(vc.n)+'&lotacao='+Math.round(occ*100);
}
// se o 3D for desligado a meio de um lance, a pista 2D salta para o fim do lance e o jogo continua (nunca fica parado à espera)
m3dDrop=(prev=>function(){const L=M3D.L;prev();if(L&&L.m3){L.m3=0;let n=0;while(!L.done&&n++<20000)p2Step(L,.05);}})(m3dDrop);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
