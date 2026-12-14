"""V6.66 — apresentação do treinador com mais perguntas (pedido do utilizador: «as perguntas da entrada do treinador
são sempre as mesmas?» → «Sim, acrescenta»).

Antes: 5 perguntas, a 1.ª pela situação do clube (23 possíveis, `imprensa_tema_apresentacao.txt`) e as outras 4 de
listas escritas no código (V5.37) com 2 ou 3 perguntas cada (sobre ti, o treinador anterior, a forma de jogar, o
plantel ou a chegada a meio da época): à 3.ª ou 4.ª mudança de clube voltavam as mesmas. As reações dos jornalistas
eram 8 frases fixas.

Agora as 4 perguntas depois da 1.ª vêm do ficheiro novo `base/interacoes/imprensa_apresentacao.txt` (75 perguntas:
as 18 antigas e 57 novas, com condições e temas como as outras conferências desde a V6.50; o utilizador pode
acrescentar as suas). Ordem: sobre ti (@ti) · o treinador anterior (65% quando há) ou outro tema · a forma de jogar ·
o plantel (pré-época) ou a chegada a meio da época (60%) ou outro tema. Temas novos: adeptos, rival, formação,
pavilhão, direção e contrato, história do clube, clube anterior do treinador. Condições novas na ficha da
apresentação (`cf50Ap` embrulhado): tem_anterior, clube_ant/primeiro_clube, titulos_treinador, rival (`frRival`),
formador, pavilhao_grande/pequeno, cidade, adeptos_tristes/felizes, contas_dificeis, investidor, contrato_curto,
jovem, clube_pequeno; palavras {o_rival} {do_rival} {ao_rival} {o_clube_ant} {do_clube_ant} {no_clube_ant} {jovem}
{cidade} {lugares} {n_titulos_txt}. As reações dos jornalistas passam a 32 frases (4 por tom e por resultado), sem
repetir as últimas 12.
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
// ===== V6.66 · apresentação do treinador com mais perguntas =====
const X66_C='imprensa_apresentacao',X66_EXTRA=['adeptos','rival','formacao','pavilhao','direcao','historia','obj','mercado','pais'];
function x66No(id){return jrPl(id)?'nos '+club(id).slice(3):(jrFem(id)?'na ':'no ')+club(id);}
function x66Rival(team){
  let best=null,bs=-1;const T=clubs[team];if(!T)return null;
  for(const c of clubs){
    if(c.id===team||parentOf.has(c.id)||c.country!==T.country)continue;
    let r=false;try{r=frRival(team,c.id);}catch{}if(!r)continue;
    let s=0;try{s=clubStarValue(c.id)+(sameLeague(owningClub(team),c.id)?2:0);}catch{}
    if(s>bs){bs=s;best=c.id;}
  }
  return best;
}
function x66ApF(F,team,A){
  const t=F.t,v=F.v,co=userCoach();
  t.tem_anterior=!!A?.prev;
  // clube anterior do treinador (o último clube antes deste)
  let ant=null;const mv=co?.moves??[];
  for(let i=mv.length-1;i>=0;i--){const m=mv[i];if(m&&m.to!=null&&m.to!==team&&clubs[m.to]){ant=m.to;break;}}
  if(ant!=null){t.clube_ant=true;v.o_clube_ant=jrO(ant);v.do_clube_ant=jrDo(ant);v.no_clube_ant=x66No(ant);}else t.primeiro_clube=true;
  const nT=(co?.trophies??[]).length;if(nT>0){t.titulos_treinador=true;v.n_titulos_txt=nT+' '+(nT===1?'título':'títulos');}
  const riv=x66Rival(team);if(riv!=null){t.rival=true;v.o_rival=jrO(riv);v.do_rival=jrDo(riv);v.ao_rival=jrAo(riv);}
  try{if(formadorOf(team))t.formador=true;}catch{}
  try{const other=clubs.find(c=>c.id!==team)?.id??0;const ven=gameVenue({home:team,away:other,label:leagues[membership(state.groups,team)]});
    let cap=ven?.capacity??0;try{cap=prjArenaCap(team)||cap;}catch{}
    if(cap>0){v.lugares=Math.round(cap).toLocaleString('pt-PT');t.pavilhao_grande=cap>=2500;t.pavilhao_pequeno=cap<=900;}
    if(ven?.city&&ven.city!==club(team)){t.cidade=true;v.cidade=ven.city;}}catch{}
  try{const m=fansState().mood;t.adeptos_tristes=m<40;t.adeptos_felizes=m>=70;}catch{}
  try{t.contas_dificeis=trBal(team)<0||!!state.crisis?.[owningClub(team)];}catch{}
  try{t.investidor=!!prjOf(team);}catch{}
  try{t.contrato_curto=co?.contractEnd!=null&&co.contractEnd<=state.year;}catch{}
  try{t.clube_pequeno=!t.equipa_b&&clubStarValue(team)<=2;}catch{}
  try{const j=squad(team).filter(p=>(p.age??30)<=21&&!p.u19).sort((a,b)=>b.rating-a.rating)[0];if(j){t.jovem=true;v.jovem=j.name;}}catch{}
}
cf50Ap=(prev=>function(team,A){const F=prev(team,A);try{x66ApF(F,team,A);}catch(e){console.error(e);}return F;})(cf50Ap);
// as 4 perguntas depois da 1.ª vêm do ficheiro novo, por temas
cf50Items=(prev=>function(sess,F){
  const out=prev(sess,F);
  if(sess?.kind!=='press_ap'||!Array.isArray(IX_BANK[X66_C])||!IX_BANK[X66_C].length)return out;
  try{
    const ctx=sess.ctx,avoid=new Set(),items=[];
    const first=out.find(it=>it.cat==='imprensa_tema_apresentacao');
    if(first){items.push(first);if(first.tp)avoid.add(first.tp);}
    const take=tps=>{
      const c=cf50Cands(X66_C,F,ctx,avoid,0).filter(c=>!tps||tps.includes(c.tp));
      const it=cf50Take(X66_C,c,c=>1+c.sc*1.5);
      if(it){items.push(it);if(it.tp)avoid.add(it.tp);}
      return it;
    };
    take(['ti','pais']);
    if(F.t.tem_anterior&&Math.random()<.65)take(['anterior'])||take(X66_EXTRA);else take(X66_EXTRA);
    take(['estilo']);
    if(Math.random()<.6)take([F.t.meio?'meio':'plantel'])||take(X66_EXTRA);else take(X66_EXTRA);
    while(items.length<5&&take(null));
    for(const it of out)if(items.length<5&&!items.includes(it))items.push(it);
    // as que a escolha antiga marcou como usadas e não ficaram voltam a estar livres
    const s=ixState();
    for(const it of out)if(!items.includes(it)){const u=s.used[it.cat];if(u){const j=u.lastIndexOf(it.i);if(j>=0)u.splice(j,1);}}
    return items.slice(0,5);
  }catch(e){console.error(e);return out;}
})(cf50Items);
// reações dos jornalistas mais variadas (o efeito fica igual)
const AP66_TXT=[
  [['Os jornalistas gostaram da serenidade do novo treinador.','A resposta tranquila passou bem na sala.','A calma do treinador deixou boa impressão nos jornalistas.','Discurso sereno e sem promessas fáceis: a imprensa gostou.'],
   ['A resposta soube a pouco. Os jornalistas esperavam mais do novo treinador.','A resposta pareceu demasiado cautelosa para os jornalistas.','Na sala ficou a ideia de um discurso morno.','Os jornalistas queriam mais convicção na resposta.']],
  [['A ambição caiu bem junto dos adeptos.','As palavras ambiciosas foram bem recebidas pelos adeptos.','A confiança do novo treinador entusiasmou os adeptos.','Os adeptos gostaram de ouvir um treinador sem medo de sonhar.'],
   ['A promessa pareceu exagerada. A imprensa vai lembrar-se dela.','A ambição soou a excesso de confiança para alguns jornalistas.','Os jornalistas tomaram nota: a promessa vai ser cobrada.','A resposta pareceu arriscada logo no primeiro dia.']],
  [['A firmeza agradou: chegou um treinador com ideias claras.','O tom exigente foi bem recebido: há regras novas no balneário.','Os adeptos gostaram de um treinador que fala claro.','A frontalidade da resposta caiu bem na sala.'],
   ['O tom duro não caiu bem logo no primeiro dia.','A resposta pareceu demasiado dura para uma apresentação.','Alguns jornalistas acharam o tom pouco simpático.','A frontalidade deixou a sala desconfortável.']],
  [['A prudência foi bem aceite. Primeiro o trabalho, depois as palavras.','A resposta curta foi vista como sinal de prudência.','Os jornalistas aceitaram a reserva do novo treinador.','Sem grandes palavras, o treinador deixou o trabalho falar primeiro.'],
   ['A resposta evasiva deixou os jornalistas desconfiados.','Os jornalistas ficaram sem a resposta que procuravam.','A fuga à pergunta não passou despercebida.','A resposta pouco clara deixou dúvidas na sala.']]];
ixResolve=(prev=>function(sess,tone){
  const r=prev(sess,tone);
  try{if(sess?.kind==='press_ap'&&r&&AP66_TXT[tone]){
    const g=r.good?0:1,L=AP66_TXT[tone][g],S=ixState(),u=S.ap66??=[],key=k=>tone*10+g*5+k;
    let opts=L.map((_,k)=>k).filter(k=>!u.includes(key(k)));if(!opts.length)opts=L.map((_,k)=>k);
    const k=opts[Math.floor(Math.random()*opts.length)];u.push(key(k));while(u.length>12)u.shift();
    r.text=L[k];
  }}catch(e){console.error(e);}
  return r;
})(ixResolve);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
