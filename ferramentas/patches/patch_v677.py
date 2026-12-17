"""V6.77 — fase 2 do 3D, passo 2: jogos das seleções também em 3D («Sim, avança»).
Os jogos ao vivo da tua seleção (Mundial, Europeu, Pan-Americano, Intercontinental, Africano, Torneio de Montreux e os jogos
particulares dos estágios) usam as duas equipas provisórias da V6.22 (`nt22Start`: nome do país, bandeira, camisola
`NT607_IMG`). O `m3dClubLive` deixava-os de fora (`live.nt22`); agora passam como os jogos de clubes em campo neutro (V6.76):
pavilhão da sede (`nt22Venue`/`nt24Ven`; pavilhão de um clube do país quando o nome bate, senão pavilhão sem clube), adeptos
metade para cada lado com as cores da seleção, placas com o nome da prova e as empresas do país da sede.
Nas seleções (`m3dClub` embrulhado, clubes com `nt22`): emblema = bandeira inteira (desenhada em PNG a partir de `FLAG_DEF`,
sem a moldura escura do ícone), cor = 1.ª cor de `NT607_COL`, siglas de 3 letras no marcador (`M3NT_INI`: POR, ESP, ITA…).
Pavilhão sem clube numa prova de seleções: as placas usam as empresas do país anfitrião (`E.host`) quando as há
(`m3dVenueCo`); se o país não tiver empresas com logótipo, ficam as do país da equipa da casa (antes ficava sem nenhuma).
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


# --- todos os jogos ao vivo passam em 3D (também as seleções) ---
once("""function m3dClubLive(live){
  if(!live||live.nt22)return false;
  return !!(clubs[live.home]&&clubs[live.away]);
}""", """function m3dClubLive(live){
  if(!live)return false;
  return !!(clubs[live.home]&&clubs[live.away]);
}""", "seleções em 3D")

# --- pavilhão sem clube: empresas do país anfitrião; sem empresas, ficam as da equipa da casa ---
once("co:P.clubs[hi].co,lg:null,div:1,", "co:m3dVenueCo(live,P.clubs[hi].co),lg:null,div:1,", "país do pavilhão")
once("    P.sp[vc.co]=sp;}", "    if(sp.length)P.sp[vc.co]=sp;}", "placas sem empresas")

JS = r"""
// ===== V6.77 · 3D nos jogos das seleções =====
const M3NT_INI={'Portugal':'POR','Espanha':'ESP','Itália':'ITA','França':'FRA','Inglaterra':'ENG','Argentina':'ARG','Colômbia':'COL','Brasil':'BRA',
  'Suíça':'SUI','Angola':'ANG','Alemanha':'GER','Chile':'CHI','México':'MEX','Japão':'JPN','Estados Unidos':'USA','Áustria':'AUT','Países Baixos':'NED',
  'Ucrânia':'UKR','Moçambique':'MOZ','Andorra':'AND','Bélgica':'BEL','Uruguai':'URU','Venezuela':'VEN','Austrália':'AUS','Nova Zelândia':'NZL',
  'Egito':'EGY','África do Sul':'RSA','Paraguai':'PAR'};
// país do pavilhão sem clube: nas provas das seleções, o anfitrião
function m3dVenueCo(live,co){
  try{const k=live?.nt22;if(k&&k.k!=='pf'){const E=state.nt92?.e?.[k.k+k.y],h=E?.host;if(h&&SP7_CO[h])return h;}}catch{}
  return co;
}
// bandeira inteira em PNG (o ícone do jogo tem uma moldura escura à volta)
async function m3dFlag(n){
  const def=FLAG_DEF[n];if(!def)return null;
  const im=await m3dImg('data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="160" viewBox="0 0 18 12">'+def+'</svg>'));
  if(!im)return null;
  try{const [c,g]=m3dCv(240,160);g.drawImage(im,0,0,240,160);return c.toDataURL('image/png');}catch{return null;}
}
m3dClub=(prev=>async function(id,full,P){
  const r=await prev(id,full,P);
  try{
    const c=clubs[id];
    if(c?.nt22&&r){
      const n=c.name,fl=await m3dFlag(n);
      if(fl)r.crest=P.crests.push(fl)-1;
      const h=NT607_COL?.[n]?.[0];if(h){const v=parseInt(h.slice(1),16);r.rgb=[v>>16&255,v>>8&255,v&255];}
      if(M3NT_INI[n])r.ini=M3NT_INI[n];
    }
  }catch(e){console.error(e);}
  return r;
})(m3dClub);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
