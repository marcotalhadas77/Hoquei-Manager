"""V6.39 · Sem clube: o resumo semanal das vagas (Centro de emprego, às segundas) e o conselho do empresário
(de 2 em 2 semanas) passam a uma só mensagem do empresário às segundas (pedido do utilizador: «podes juntar estas
duas numa» — cada mensagem parava os dias a correr). Textos sem «vaga(s)»/«clube(s)»: plural certo."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.39 · Sem clube: uma só mensagem semanal do empresário =====
function x639Vagas(n){return n===0?'nenhuma vaga aberta':n===1?'uma vaga aberta':n+' vagas abertas';}
u33Advice=(prev=>function(){
  let t=prev();
  return t.replace(/Há (\d+) vaga\(s\) em que só entras/,(m,n)=>Number(n)===1?'Há uma vaga em que só entras':'Há '+n+' vagas em que só entras');
})(u33Advice);
function x639Week(day){
  const S=u33S(),R=u33Rows(),okR=R.filter(r=>r.ch[0]!=='x'),ok=okR.length;
  const top=okR.slice(0,3).map(r=>club(r.team)+' ('+r.ch[1].toLowerCase()+')');
  const subj=R.length===0?'Semana sem vagas de treinador'
    :ok===0?(R.length===1?'Uma vaga aberta, fora do teu alcance':R.length+' vagas abertas, nenhuma ao teu alcance')
    :(ok===1?'Uma vaga ao teu alcance esta semana':ok+' vagas ao teu alcance esta semana');
  const res=R.length===0?'Esta semana nenhum clube anda à procura de treinador.'
    :'Esta semana há '+(R.length===1?'um clube':R.length+' clubes')+' à procura de treinador'+(R.length===1?(ok?' e tens hipótese':', mas não está ao teu alcance por agora'):ok?', '+(ok===1?'um deles':ok+' deles')+' com hipótese para ti':', mas nenhum ao teu alcance por agora')+'.'+
     (top.length?' Ao teu alcance: '+top.join(', ')+'.':'');
  let adv='';try{adv=u33Advice();}catch{}
  pushNews({kind:'agent',mine:false,u33:0,x639:1,subj,text:res+(adv?' '+adv:'')});
  S.ag=day;
}
u33Mail=(prev=>function(day){
  if(!u33On())return;
  const S=u33S(),u=unemp();
  if(S.w!==u.since||day==null){
    const r=prev(day);
    // texto de boas-vindas com o plural certo
    try{const n=(state.dailyNews??[]).find(x=>x.kind==='agent'&&x.subj==='Bem-vindo ao mercado de treinadores'&&/vaga\(s\)/.test(x.text??''));
      if(n)n.text=n.text.replace(/Há (\d+) vaga\(s\) aberta\(s\) e (\d+) em que tens hipótese/,(m,a,b)=>{a=Number(a);b=Number(b);return a===0?'Não há vagas abertas neste momento':'Há '+(a===1?'uma vaga aberta':a+' vagas abertas')+(b===0?', mas nenhuma ao teu alcance':' e '+(b===1?(a===1?'tens hipótese nela':'uma em que tens hipótese'):b+' em que tens hipótese'));});}catch(e){console.error(e);}
    return r;
  }
  // semana: a mensagem única substitui o resumo das vagas e o conselho de 2 em 2 semanas
  if(nwMonday(day)&&S.wk!==day){S.wk=day;try{x639Week(day);}catch(e){console.error(e);}}
  S.ag=day; // o conselho de 2 em 2 semanas já vai na mensagem semanal
  const keep=S.wk;S.wk=day;            // a anterior não volta a mandar o resumo
  try{prev(day);}finally{S.wk=keep;}
})(u33Mail);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.39 · uma só mensagem semanal do empresário")
