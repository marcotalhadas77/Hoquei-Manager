"""V4.22 · Os clubes podem tentar sempre:
- responder «Não está à venda» a um rumor já não fecha o jogador a propostas durante 30 dias: o clube do rumor
  retira-se, mas qualquer clube pode voltar a tentar; sai o texto «Ninguém pode fazer propostas por ele até …»;
- sai o aviso «tirem as mãos» do separador Contrato (e os avisos antigos das gravações deixam de valer)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# rumores: «Não está à venda» sem bloqueio
once("it.stage='closed';p.handsOff=Math.max(p.handsOff??0,state.today+30*DAY);", "it.stage='closed';", "rm-keep")
once("    out+=' Ninguém pode fazer propostas por ele até '+shortDate(p.handsOff)+'.';\n", "", "rm-text")
once("if(key==='keep'){p.handsOff=Math.max(p.handsOff??0,state.today+30*DAY);}", "if(key==='keep'){}", "news-keep")
# sai o aviso «tirem as mãos» do Contrato
once("""+
    '<div class="tk-actions">'+(ho?'<span class="muted">Aviso «tirem as mãos» ativo até '+shortDate(p.handsOff)+'.</span>':'<button data-tr-handsoff="'+p.id+'">Aviso «tirem as mãos» (2 meses sem propostas)</button>')+'</div></div></section>';""",
     """+'</div></section>';""", "ho-box")

JS = r"""
// ===== V4.22 · Sem «tirem as mãos»: os clubes podem tentar sempre =====
renderView=(prev=>function(){
  try{if(state?.players&&!state.hoFix422){state.hoFix422=true;for(const p of state.players)if(p&&p.handsOff!==undefined)p.handsOff=undefined;}}catch{}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
