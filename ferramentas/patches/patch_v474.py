"""V4.74 · Mais linguagem do hóquei no relato (4.º vídeo do utilizador: jogo completo Candelária–Juventude de Viana, oitavos
da Taça de Portugal 25/26, com prolongamento; só expressões, sem copiar o comentário).
- Frases novas em `P2_LINES`: «faz a mancha», «grande parada», defesa com a máscara, «bascula entre os postes», «levava
  lume», «fura, livre de marcação», «na cara do guarda-redes», «a bola anda a passear junto à linha de golo», remate
  cruzado sem ninguém para a emenda, «zona frontal», «jogo partido: a bola cá, a bola lá», «encontrou uma muralha»,
  recarga a simular o remate e a meter por cima, superioridade com os jogadores parados.
- Relato dos contra-ataques: quando quem recupera a bola é o mesmo que sai com ela, deixa de dizer «X recupera… e lança X»
  (`plViaText`).
- Contexto do golo (`lvGoalCtx`): «Golo ao cair do pano!» nos últimos 30 segundos de cada parte e «Golo solitário…» quando
  é o único golo do jogo a meio da 2.ª parte."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V4.74 · Mais linguagem do hóquei no relato =====
(function(){
  const add=(st,k,arr)=>{const P=P2_LINES[st];if(P)(P[k]??=[]).push(...arr);};
  add('bomba','goal',['Remate de longe que levava lume. Golo!']);
  add('bomba','save',['Remate que levava lume, mas o guarda-redes faz a mancha e segura.','Tiro da zona frontal e grande parada do guarda-redes!']);
  add('desvio','miss',['Remate cruzado a atravessar toda a área e não aparece ninguém para a emenda.']);
  add('isolado','goal',['Fura, livre de marcação, fica na cara do guarda-redes e faz o golo!']);
  add('isolado','save',['O guarda-redes bascula entre os postes e fecha junto ao poste. Grande defesa!','Na cara do guarda-redes, mas ele faz a mancha e tira-lhe o golo da boca!','Defesa com a máscara! O guarda-redes está em todas.']);
  add('recarga','goal',['O guarda-redes fica no chão depois da primeira defesa e a recarga, a simular o remate, mete a bola por cima!']);
  add('poste','miss',['A bola anda a passear junto à linha de golo, mas não entra!']);
  add('transicao','goal',['Jogo partido, a bola cá, a bola lá — e desta vez entra!']);
  add('transicao','miss',['Jogo partido: a transição sai rápida, mas o remate vai à bancada.']);
  add('combinacao','save',['Tenta furar pelo meio, mas encontra uma muralha e o guarda-redes fica com a bola.']);
  add('powerplay','miss',['Na superioridade, a bola circula mas os jogadores estão parados; o remate sai ao lado.']);
})();
// contra-ataque em que quem recupera é o mesmo que segue com a bola
plViaText=(prev=>function(v){
  if(v&&v.c&&v.r&&v.r===v.rc){const N=n=>'<strong>'+reportName(n)+'</strong>';
    let t='Contra-ataque! '+N(v.r)+' recupera a bola'+(v.ro?' a '+reportName(v.ro):'')+' e sai a toda a velocidade'+(v.m?', deixando '+reportName(v.m)+' para trás':'')+'.';
    if(v.s&&v.s!==v.rc)t+=' A bola chega a '+N(v.s)+'.';return t+' ';}
  return prev(v);
})(plViaText);
lvGoalCtx=(prev=>function(e){
  let t=prev(e);
  try{const live=state?.match;if(!live?.events?.includes(e))return t;
    const m=e.minute??0,half=matchLength/2,end=m<=half?half:matchLength;
    if(end-m<=.5&&end-m>=0&&!live.et)t='Golo ao cair do pano! '+t;
    const goals=live.events.filter(x=>x.type==='goal');
    if(goals.length===1&&m>half+10&&!live.et)t+='Golo solitário a decidir, para já. ';
  }catch{}
  return t;
})(lvGoalCtx);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
