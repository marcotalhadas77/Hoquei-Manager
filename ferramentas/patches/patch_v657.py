"""V6.57 · Treinadores para o estrangeiro (prévia aprovada versoes/previa_treinadores_estrangeiro.html, «+9, como na
prévia»; pedido do utilizador: «não faz sentido ter 40 mínimo para sair para o estrangeiro»).
Antes: um treinador só podia ir para um clube de outro país com 40 de reputação (os da IA com 60) e os convites a
quem está sem clube vinham sempre de Portugal, mesmo em carreiras de outros países.
Agora cada clube estrangeiro pede o mesmo que um clube igual do teu país, mais 9 de reputação (meia estrela) por
vires de fora; sem esse acréscimo se o país tem a tua língua, se é a tua nacionalidade, se já lá treinaste (ou és
selecionador desse país) ou se já tens 40 de reputação (nunca pedem mais do que pediam antes).
1. Tu: Centro de emprego (hipótese e «pedem N (base + 9 por vires de fora)»), convites das vagas, entrevistas,
   treinadores em risco do Início e convites quando estás sem clube (do teu país e, menos vezes, de fora).
2. Treinadores da IA: a mesma regra em vez dos 60 (com uma pequena preferência pelos da casa).
3. Notícia quando o treinador de um clube do teu país sai para o estrangeiro.
4. Textos do Início e da mensagem de boas-vindas do empresário."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)


# 1) convites a quem está sem clube: o país da carreira (não Portugal fixo) + clubes de fora pela regra nova
once("const cand=clubs.filter(c=>!parentOf.has(c.id)&&(c.country===0||rep>=40)).sort((a,b)=>clubBase(a)-clubBase(b));",
     "const home=tr57UserCtry(),uc57=userCoach(),cand=clubs.filter(c=>!parentOf.has(c.id)&&(c.country===home||rep>=TR57.free||rep>=tr57Need(uc57,c.id,cvTarget(c.id)-15))).sort((a,b)=>clubBase(a)-clubBase(b));",
     "ue-cand")
# abaixo de 40 os convites de fora são cerca de 3 em 10 (há muitos mais clubes pequenos lá fora do que no teu país)
once("const w=c=>c.country===0?1:.4;",
     "const nh57=pool.filter(c=>c.country===home).length,nf57=pool.length-nh57,"
     "kf57=rep>=TR57.free||!nh57||!nf57?TR57.inv:Math.min(TR57.inv,TR57.share/(1-TR57.share)*nh57/nf57),w=c=>c.country===home?1:kf57;",
     "ue-w")
once("primeiro clubes mais modestos de Portugal, mais tarde clubes maiores e do estrangeiro.",
     "primeiro clubes mais modestos do teu país, depois também clubes pequenos lá fora e, mais tarde, clubes maiores.",
     "setup-text")

# 2) vagas: o clube de fora pede mais 9 (em vez de 40 fixos)
once("if(!cvLocal(v.team)&&rep<40)return false;", "", "fits-40")
once("return rep>=cvTarget(v.team)-(v.applied?22:15);",
     "return rep>=tr57Need(uc,v.team,cvTarget(v.team)-(v.applied?22:15));", "fits-need")

# 3) treinadores da IA (vagas e «principal candidato» do Centro de emprego): sem os 60
once("if(clubs[c.team].country!==clubs[v.team].country&&c.rep<60)continue;", "", "ai-60", 2)
once("if(c.rep<t-15||c.rep>t+30)continue;", "if(c.rep<tr57Need(c,v.team,t-15)||c.rep>t+30)continue;", "ai-need", 2)
once("out.push({c,score:34-Math.abs(c.rep-t)*.8+Math.random()*10});",
     "out.push({c,score:34-Math.abs(c.rep-t)*.8+Math.random()*10-tr57Far(c,v.team)});", "ai-score")
once("sc=39-Math.abs(c.rep-t)*.8;", "sc=39-Math.abs(c.rep-t)*.8-tr57Far(c,v.team);", "fav-score")

# 4) notícias: o treinador de um clube do teu país que sai para fora (ou recusa ir)
once("cvNews(v.team,coachName(c)+' recusou o convite do '+club(v.team)+' e fica no '+club(from)+'.');",
     "cvNews(v.team,coachName(c)+' recusou o convite do '+club(v.team)+(clubs[v.team].country!==clubs[from].country?', '+tr57Em(v.team)+',':'')+' e fica no '+club(from)+'.',from);",
     "news-refuse")
once("cvNews(v.team,'O '+club(v.team)+' foi buscar '+coachName(c)+' ao '+club(from)+' (indemnização de '+cash(comp)+'). O '+club(from)+' procura agora um novo treinador.');",
     "cvNews(v.team,tr57MoveText(v.team,from,c,comp),from);", "news-move")

# 5) Centro de emprego
once("const u=unemp(),rep=uc.rep??0,t=cvTarget(v.team),need=Math.round(t-15);",
     "const u=unemp(),rep=uc.rep??0,t=cvTarget(v.team),N=b=>tr57Need(uc,v.team,b),need=Math.round(N(t-15)),why=tr57Why(uc,v.team,t-15);",
     "ce-need")
once("  if(!cvLocal(v.team)&&rep<40)return ['x','Não','clube estrangeiro: precisas de 40'];\n", "", "ce-40")
once("  if(rep>=t)return ['a','Boa','pedem '+need];", "  if(rep>=N(t))return ['a','Boa','pedem '+need+why];", "ce-a")
once("  if(rep>=t-15)return ['b','Possível','pedem '+need];", "  if(rep>=N(t-15))return ['b','Possível','pedem '+need+why];", "ce-b")
once("  if(rep>=t-22)return v.applied?['c','Fraca','a candidatura ajuda']:['c','Fraca','só se te candidatares'];",
     "  if(rep>=N(t-22))return v.applied?['c','Fraca','a candidatura ajuda']:['c','Fraca','só se te candidatares'];", "ce-c")
once("  return ['x','Não','pedem '+need];", "  return ['x','Não','pedem '+need+why];", "ce-x")

# 6) entrevista: a direção estrangeira faz a mesma conta
once("if(it.k==='club')need=cvTarget(it.t)-15;", "if(it.k==='club')need=tr57Need(uc,it.t,cvTarget(it.t)-15);", "iv-need")

# 7) Início (sem clube): treinadores em risco e textos
once("if(parentOf.has(team))continue;if(clubs[team].country!==ci&&rep<40)continue;",
     "if(parentOf.has(team))continue;if(clubs[team].country!==ci&&rep<TR57.free&&rep<tr57Need(userCoach(),team,cvTarget(team)-22))continue;",
     "risk")
once("' (qualquer país a partir de 40 de reputação)'",
     "' e lá fora (nos países de outra língua pedem-te mais 9 de reputação até chegares a 40)'", "home-text")
once("Clubes de outro país só a partir de reputação 40.",
     "Os clubes de outro país pedem mais 9 a quem vem de fora, exceto se for um país da tua língua, da tua nacionalidade, "
     "onde já treinaste, ou se já tiveres 40 de reputação.", "ce-how")
once("', por isso para já só os clubes do teu país olham para ti (os de fora a partir de 40).'",
     "'. Lá fora, os clubes de países com outra língua pedem-te mais 9 de reputação do que a um treinador da casa; a partir de 40 deixa de contar.'",
     "welcome-text")

JS = r"""
// ===== V6.57 · Treinadores para o estrangeiro =====
// pen = acréscimo para quem vem de fora; free = a partir daqui já és conhecido lá fora; inv = peso dos convites de fora
// a quem está sem clube (40 ou mais)
// share = parte dos convites de fora abaixo de 40; aiNear/aiFar = desconto na escolha da IA para um treinador de fora
// da mesma língua (ou que já lá treinou) / de outra língua (medido: ≈ 8% das contratações vêm de fora, 3% de outra língua)
const TR57={pen:9,free:40,aiNear:7,aiFar:9,inv:.4,share:.3};
const TR57_LANG={'Portugal':'pt','Brasil':'pt','Angola':'pt','Moçambique':'pt','Cabo Verde':'pt','Guiné-Bissau':'pt','São Tomé e Príncipe':'pt',
  'Timor-Leste':'pt','Macau':'pt','Espanha':'es','Argentina':'es','Chile':'es','Colômbia':'es','México':'es','Uruguai':'es','Venezuela':'es',
  'Paraguai':'es','Peru':'es','Bolívia':'es','Equador':'es','Cuba':'es','Costa Rica':'es','Panamá':'es','Guatemala':'es','Honduras':'es',
  'Nicarágua':'es','El Salvador':'es','República Dominicana':'es','Guiné Equatorial':'es','Andorra':'es','França':'fr','Mónaco':'fr',
  'Bélgica':['fr','nl'],'Luxemburgo':['fr','de'],'Canadá':['en','fr'],'Itália':'it','San Marino':'it','Alemanha':'de','Áustria':'de',
  'Listenstaine':'de','Inglaterra':'en','Escócia':'en','País de Gales':'en','Irlanda':'en','Irlanda do Norte':'en','Estados Unidos':'en',
  'Austrália':'en','Nova Zelândia':'en','África do Sul':'en','Japão':'ja','Países Baixos':'nl','Egito':'ar'};
const TR57_EM={'Portugal':'em Portugal','Espanha':'em Espanha','Argentina':'na Argentina','França':'em França','Itália':'em Itália','Suíça':'na Suíça',
  'Alemanha':'na Alemanha','Inglaterra':'em Inglaterra','Chile':'no Chile','Brasil':'no Brasil','Angola':'em Angola','Colômbia':'na Colômbia',
  'México':'no México','Estados Unidos':'nos Estados Unidos','Japão':'no Japão'};
function tr57Langs(name){if(name==='Suíça')return ['fr','it','de'];const l=TR57_LANG[name]??String(name??'');return Array.isArray(l)?l:[l];}
// país da tua carreira: o do clube (ou o do antigo clube / da nacionalidade, se estás sem clube)
function tr57UserCtry(){
  try{if(unemp())return u33Ctry();}catch(e){console.error(e);}
  return clubs[state.team]?.country??0;
}
function tr57CoachHome(c){return c?.user?tr57UserCtry():(c?.team!=null?clubs[c.team]?.country:null);}
// porque é que um clube de fora não pede mais: '' = pede, senão o motivo
function tr57Known(c,ctry){
  if(!c)return '';
  const cn=countries[ctry];
  if(c.nationality===cn)return 'é o teu país';
  if(c.nt&&c.nt===cn)return 'és o selecionador';
  if((c.moves??[]).some(m=>clubs[m.to]?.country===ctry)||(c.team!=null&&clubs[c.team]?.country===ctry))return 'já treinaste neste país';
  const a=tr57Langs(c.nationality),b=tr57Langs(cn);
  if(a.some(x=>b.includes(x)))return 'mesma língua';
  return '';
}
// reputação que o clube pede a este treinador (base = o que pede a um treinador da casa)
function tr57Need(c,team,base){
  const cl=clubs[team];if(!c||!cl)return base;
  if(cl.country===tr57CoachHome(c)||(c.rep??0)>=TR57.free||tr57Known(c,cl.country))return base;
  return Math.min(base+TR57.pen,Math.max(base,TR57.free));
}
function tr57Why(c,team,base){
  const cl=clubs[team];if(!c||!cl||cl.country===tr57CoachHome(c))return '';
  const n=tr57Need(c,team,base);
  if(n>base)return ' ('+Math.round(base)+' + '+Math.round(n-base)+' por vires de fora)';
  const k=tr57Known(c,cl.country);return k?' · '+k:'';
}
function tr57Far(c,team){
  if(c?.team==null||!clubs[c.team]||!clubs[team]||clubs[c.team].country===clubs[team].country)return 0;
  return tr57Known(c,clubs[team].country)?TR57.aiNear:TR57.aiFar;
}
function tr57Em(team){const cl=clubs[team];if(!cl)return '';if(SW75_AUT.has(cl.name))return 'na Áustria';const n=countries[cl.country];return TR57_EM[n]??('em '+n);}
function tr57Lg(team){const g=state.groups.findIndex(x=>x.includes(team));return g>=0?leagues[g]??'':'';}
function tr57Mine(team){return team!=null&&clubs[team]&&(cvLocal(team)||owningClub(team)===owningClub(state.team));}
function tr57MoveText(team,from,c,comp){
  const far=clubs[team].country!==clubs[from].country;
  if(far&&!tr57Mine(team)&&tr57Mine(from)){
    const lg=tr57Lg(team);
    return jrO(from,true)+' perdeu o treinador: '+coachName(c)+' vai treinar '+jrO(team)+', '+tr57Em(team)+(lg?' ('+lg+')':'')+'. '+
      jrO(from,true)+' recebe '+cash(comp)+' de indemnização e procura agora um novo treinador.';
  }
  return 'O '+club(team)+' foi buscar '+coachName(c)+' ao '+club(from)+(far?', '+tr57Em(from):'')+' (indemnização de '+cash(comp)+'). O '+club(from)+' procura agora um novo treinador.';
}
// notícias do mercado de treinadores: também quando o clube que perde o treinador é do teu país
function cvNews(team,text,from){
  if(tr57Mine(team))return pushNews({kind:'board',mine:false,team,text});
  if(from!=null&&tr57Mine(from))pushNews({kind:'board',mine:false,team:from,text});
}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
