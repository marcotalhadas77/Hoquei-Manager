"""V4.64 · Teto salarial fechado em todos os caminhos + limpeza do código antigo.
1) Salários (indicação do utilizador): 20 000 € continua a ser a referência (`WAGE_TOP`: salário justo dos clubes, o que
   a IA paga por iniciativa própria), mas um jogador pode ganhar um pouco mais (pedidos ao mudar/renovar, aumentos, o que
   o utilizador aceita pagar) — nunca acima de 30 000 € (`WAGE_MAX`): pedidos e valores sugeridos dos empresários
   (contratar e renovar), valor escrito nas negociações (`trTermsRespond`), aumentos automáticos (+5% a renovar, +8%/+10%
   nas conversas) e gravações antigas (`wgCapAll`, antes de cada ecrã e antes de pagar os salários).
2) Limpeza (não muda nada no que se vê): ferramentas/limpeza.js (funções substituídas por completo ou nunca chamadas) e
   ferramentas/limpeza_css.js (estilos cujas classes já não aparecem). Relatórios em ferramentas/historico/limpeza_v464.txt e
   limpeza_css_v464.txt. Patches depois do v464 só podem usar âncoras de código e estilos que ainda existem."""
import pathlib, shutil, subprocess, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# pedidos e valores sugeridos nunca acima do máximo absoluto (30 000 €)
once("try{n.demand=Math.max(n.demand,clubFairWage(p,buyer,n.expRole));}catch{}",
     "try{n.demand=Math.max(n.demand,clubFairWage(p,buyer,n.expRole));}catch{}n.demand=Math.min(n.demand,WAGE_MAX);", "tr-cap")
once("  const hint=Math.round(n.demand*(.95+Math.random()*.12)/50)*50;",
     "  const hint=Math.min(WAGE_MAX,Math.round(n.demand*(.95+Math.random()*.12)/50)*50);", "tr-hint")
once("n.demand=Math.max(n.demand,f);}catch{}\n",
     "n.demand=Math.max(n.demand,f);}catch{}\n  n.demand=Math.min(n.demand,WAGE_MAX);\n", "rn-cap")
once("  const hint=Math.max(Math.round(n.demand*(.95+Math.random()*.12)/50)*50,p.wage??0);",
     "  const hint=Math.min(WAGE_MAX,Math.max(Math.round(n.demand*(.95+Math.random()*.12)/50)*50,p.wage??0));", "rn-hint")

JS = r"""
// ===== V4.64 · Salários: referência 20 000 € (WAGE_TOP, nível dos clubes) e máximo absoluto 30 000 € em todos os caminhos =====
const WAGE_MAX=30000;
function wgCapAll(){
  if(!state?.players)return;
  for(const p of state.players)if(p&&p.wage>WAGE_MAX)p.wage=WAGE_MAX;
  for(const x of state.futureTransfers??[])if(x&&x.wage>WAGE_MAX)x.wage=WAGE_MAX;
}
trTermsRespond=(prev=>function(n,...a){
  try{if(n?.terms&&n.terms.wage>WAGE_MAX)n.terms.wage=WAGE_MAX;if(n&&n.demand>WAGE_MAX)n.demand=WAGE_MAX;}catch{}
  return prev(n,...a);
})(trTermsRespond);
renderView=(prev=>function(){try{wgCapAll();}catch{}prev();})(renderView);
payMonthlyWages=(prev=>function(){try{wgCapAll();}catch{}prev();})(payMonthlyWages);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

# limpeza (código e estilos)
raiz = pathlib.Path(__file__).resolve().parent.parent.parent
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
hist = raiz / "ferramentas" / "historico"; hist.mkdir(parents=True, exist_ok=True)
mid0 = OUT.with_suffix(".pre464a.html"); mid1 = OUT.with_suffix(".pre464b.html")
mid0.write_text(html, encoding="utf-8")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(mid0), str(mid1), str(hist / "limpeza_v464.txt")],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid1), str(OUT), str(hist / "limpeza_css_v464.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    mid0.unlink(missing_ok=True); mid1.unlink(missing_ok=True)
