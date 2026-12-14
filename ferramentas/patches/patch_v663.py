"""V6.63 · Limpeza do código antigo (pedido do utilizador «apagar códigos que não são utilizados, como temos feito até
aqui»). Não muda nada no que se vê no jogo. Tira à mão restos desligados que a limpeza automática não apanha:
1. Visão do clube: a caixa «Situação do treinador» e «O clube em números» (separadores que saíram na V6.59) ainda eram
   calculadas sempre que a página abria; o «Histórico da carreira» também era tirado da página da direção sem nunca
   aparecer. Saem os cálculos (e com eles `vsJob`).
2. Imprensa: o embrulho da caixa «As tuas palavras» (V5.14) ficou com `return h;` à cabeça na V6.59 — o resto nunca
   corria. Sai o embrulho inteiro.
3. Perfil › Informação: a função da V6.60 desenhava «Clube do coração» e «Formação» e duas camadas por cima (V6.61 e
   V6.62) trocavam uma e deitavam a outra fora. Passa a uma só função com Dados pessoais e Clubes preferidos.
4. Dados da formação (`FM60`): a lista de clubes e épocas da formação (`r[8]`) só servia para a caixa «Formação», que
   saiu; fica vazia e os nomes de clubes que só ela usava saem da lista `FM60.c`.
Depois corre ferramentas/limpeza.js --embrulhos (duas passagens) e ferramentas/limpeza_css.js (relatórios
ferramentas/historico/limpeza_v663.txt, limpeza_v663b.txt e limpeza_css_v663.txt). Patches depois do v663 só podem usar
âncoras de código e estilos que ainda existem."""
import json, pathlib, shutil, subprocess, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
raiz = pathlib.Path(__file__).resolve().parent.parent.parent
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
hist = raiz / "ferramentas" / "historico"; hist.mkdir(parents=True, exist_ok=True)
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


def cut(start, end, label, keep_end=False, limit=6000):
    """Tira o pedaço que começa em `start` (único) até à 1.ª ocorrência de `end` a seguir (inclusive)."""
    global html
    if html.count(start) != 1:
        raise SystemExit(f"[{label}] início encontrado {html.count(start)} vezes")
    i = html.index(start)
    j = html.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f"[{label}] fim não encontrado")
    j = j if keep_end else j + len(end)
    if j - i > limit:
        raise SystemExit(f"[{label}] pedaço grande de mais ({j - i})")
    html = html[:i] + html[j:]


# 1) Visão do clube: cálculos das caixas que já não aparecem
once("const tint=crestTint(state.team).club,uc=userCoach(),sat=boardSatisfaction(),fm=fansState().mood;",
     "const tint=crestTint(state.team).club,sat=boardSatisfaction(),fm=fansState().mood;", "vs-uc")
cut("  // situação do treinador\n  const [tone,title,txt]=vsJob();\n", "'vs-job vs-job-'+tone);\n", "vs-job")
cut("  const hist=(bp.match(/<section class=\"panel open-panel\"><h2>Histórico da carreira", ")[0];\n", "vs-hist")
cut("  // números\n  let tb=null;try{tb=trBudgetGet();}catch{}\n", "'Das vendas reinvestido')+'</div>');\n", "vs-nums")

# 2) «As tuas palavras»: embrulho que já não fazia nada
cut("clubVisionPage=(prev=>function(){\n  const h=prev();\n  try{return h;\n", "})(clubVisionPage);\n", "cw-palavras")

# 3) Perfil › Informação numa só função
cut("function ppInfoPage(p){\n  const r=fm60Rec(p),f=fav60Info(p),a=displayAttrs(p);\n", "sec('Formação',form)+'</div></div>';\n}\n", "info-v660")
cut("ppInfoPage=(prev=>function(p){\n  const h=prev(p);\n  try{return h.replace(/<section class=\"fx-month pp-card fm60-c \"><header><span>Clube do coração", "})(ppInfoPage);\n", "info-v661")
cut("ppInfoPage=(prev=>function(p){\n  const h=prev(p);\n  try{\n    const sec=t=>{const m=new RegExp(", "})(ppInfoPage);\n", "info-v662")
INFO = r"""
// perfil › Informação: Dados pessoais à esquerda, Clubes preferidos à direita (V6.60–V6.62)
function ppInfoPage(p){
  const r=fm60Rec(p),a=displayAttrs(p);
  const sec=(t,b)=>'<section class="fx-month pp-card fm60-c"><header><span>'+t+'</span></header>'+b+'</section>';
  const birth=p.birth&&!p.simulatedAge?p.birth.split('-').reverse().join('/'):'—';
  const dl=[['Nome completo',r?.[6]||p.name],['Data de nascimento',birth+' ('+p.age+' anos)'],['Terra natal',r?.[7]||'—'],
    ['Nacionalidade',null],['Posição',roles[p.role]],['Mão',p.hand?p.hand==='Esquerda'?'Esquerda (canhoto)':'Direita (destro)':'—'],
    ['Personalidade',personality(a)]];
  const dados='<dl class="fm60-dl">'+dl.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+(v===null?natCell(p.nationality):esc(String(v)))+'</dd></div>').join('')+'</dl>';
  return '<div class="fm60-grid fv62-grid"><div class="fm60-col">'+sec('Dados pessoais',dados)+'</div><div class="fm60-col">'+sec('Clubes preferidos',fav61Html(p))+'</div></div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", INFO + "\n// ===== V3.1 · Menu lateral", "info-nova")

# 4) FM60: sem a lista da formação; nomes de clubes só dos que ainda servem (épocas reais do Histórico)
k = "const FM60="
if html.count(k) != 1:
    raise SystemExit("[fm60] dados não encontrados")
i = html.index(k) + len(k)
j = html.index(";\n", i)
data = json.loads(html[i:j])
used = sorted({e[1] for r in data["j"] for e in r[9]})
remap = {old: new for new, old in enumerate(used)}
for r in data["j"]:
    r[8] = 0
    for e in r[9]:
        e[1] = remap[e[1]]
data["c"] = [data["c"][o] for o in used]
novo = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
print(f"FM60: {j - i} -> {len(novo)} letras")
html = html[:i] + novo + html[j:]

# --- limpeza automática (duas passagens) ---
man = OUT.with_suffix(".man663.html"); man.write_text(html, encoding="utf-8")
mid = OUT.with_suffix(".pre663.html"); mid2 = OUT.with_suffix(".pre663b.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(man), str(mid), str(hist / "limpeza_v663.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza.js"), str(mid), str(mid2), str(hist / "limpeza_v663b.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid2), str(OUT), str(hist / "limpeza_css_v663.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    for f in (man, mid, mid2):
        f.unlink(missing_ok=True)
print("V6.63 aplicado: limpeza do código antigo (Visão do clube, «As tuas palavras», Informação numa só função, dados da formação)")
