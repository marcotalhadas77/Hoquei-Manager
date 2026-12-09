"""V6.31 · Correções do teste ao modo «Clube e seleção» (V6.30).
1. O aviso «Tens N jogadores do <clube> na lista…» passa a aparecer também na Observação, onde agora se faz a
   convocatória (antes só no Plantel).
2. No dia de um jogo do clube, a Observação deixa de mostrar «Convocar», «Dispensar», «Desfazer» e «Escolha do
   adjunto» (pareciam funcionar mas eram recusados); fica o aviso de que a convocatória não muda hoje.
"""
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
// ===== V6.31 · Observação: aviso de jogadores do teu clube e sem botões no dia de jogo do clube =====
function nt31Own(c){
  try{
    if(!nt23Dual())return 0;
    const fam=owningClub(state.team),{ro}=nt30Roster(c);
    return ro.filter(r=>{const p=Number.isInteger(r.id)?state.players[r.id]:null;return p&&clubs[p.team]&&owningClub(p.team)===fam;}).length;
  }catch(e){console.error(e);return 0;}
}
nt23Obs=(prev=>function(c){
  let h=prev(c);
  try{
    const n=nt31Own(c);
    if(n>=6&&!h.includes('jogadores do '+esc(club(state.team))+' na lista'))
      h=h.replace('<div class="scroll">','<p class="nt23-warn">Tens '+n+' jogadores do '+esc(club(state.team))+' na lista. Se houver no país jogadores do mesmo nível que ficam de fora, a imprensa e os adeptos vão criticar.</p><div class="scroll">');
    if(nt23Dual()&&b86MatchToday()){
      h=h.replace(/<button class="nt23-call[^"]*" data-nt23-call="\d+">[^<]*<\/button>/g,'')
         .replace(/<span class="nt21-act">[\s\S]*?<\/span>/,'')
         .replace('«Convocar» e «Dispensar» mudam logo a convocatória','hoje o '+esc(club(state.team))+' joga: volta amanhã para mudar a convocatória');
    }
  }catch(e){console.error(e);}
  return h;
})(nt23Obs);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
