"""V5.08 · Renovações: avisar que o jogador sai a custo zero no fim da época (pedido do utilizador).
- Janela da renovação: «Está no último ano de contrato: se não renovar, sai a custo zero no fim da época.»
- Conversas falhadas: a janela diz quando o empresário volta a falar e, se for o último ano de contrato, que o jogador
  sai a custo zero se não renovar; o mesmo aviso fica na caixa de correio.
- Aviso semanal «continua sem renovação» também diz que sai a custo zero."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("""' Está no último ano de contrato.'""",
     """' Está no último ano de contrato: se não renovar, sai a custo zero no fim da época.'""", "hint")
once("""text:p.name+' continua sem renovação. O contrato termina no fim da época.'""",
     """text:p.name+' continua sem renovação. O contrato termina no fim da época e, se não renovar, sai a custo zero.'""", "weekly")
once("""  if(r.end){p.rnCool=state.today+30*DAY;n.stage='done';rnFinish(n,false,'As conversas para renovar falharam.');commit();return;}""",
     """  if(r.end){p.rnCool=state.today+30*DAY;n.stage='done';
    const back=' O empresário só volta a conversar a partir de '+shortDate(p.rnCool)+'.',last=(p.contractEnd??state.year)<=state.year&&p.preAgreed==null;
    const warn=last?' Atenção: se não renovar até ao fim da época, '+p.name+' sai a custo zero.':'';
    n.msg=(n.msg?n.msg+' ':'')+back.trim()+warn;
    try{pushNews({kind:'contract',mine:true,team:state.team,pid:p.id,text:'As conversas para renovar com '+p.name+' falharam.'+back+warn});}catch{}
    rnFinish(n,false,'As conversas para renovar falharam.');commit();return;}""", "fail")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
