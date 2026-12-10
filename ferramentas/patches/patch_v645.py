"""V6.45 · Limpeza do código antigo (pedido do utilizador «retirar codigos antigos que nao façam falta»).
Não muda nada no que se vê no jogo. Tira à mão restos desligados que a limpeza automática não apanha:
1. Notícia antiga das odds da pré-época (`oddsNews`): desligada desde a V5.46 (começava por `return;`), mas continuava a ser
   chamada todos os dias de setembro.
2. Caixa «Sem clube» no topo das páginas: escondida desde a V6.29 (`X629_UE` sempre falso). Saem o desenho da caixa, o
   valor `X629_UE`, o texto «Só seleção» que a V6.21 lhe mudava, e as vagas que a V3.99 lhe juntava (`cvSection`, vazia
   desde a V6.25; também no Mercado › Treinadores livres).
3. Mensagens do empresário (sem clube): o resumo das vagas (`kind:'jobs'`) e o «Conselho do teu empresário» de 2 em 2
   semanas da V6.33 já não saíam desde a V6.39 (uma só mensagem às segundas); sai o código e o truque que os calava.
4. Taça Nacional de Inglaterra: as notícias jogo a jogo («Taça Nacional: X – Y») eram feitas e logo deitadas fora pela V6.44
   (a notícia do sorteio da ronda substitui-as); saem as duas coisas.
Depois corre ferramentas/limpeza.js --embrulhos (duas passagens) e ferramentas/limpeza_css.js (relatórios
ferramentas/historico/limpeza_v645.txt, limpeza_v645b.txt e limpeza_css_v645.txt). Patches depois do v645 só podem usar
âncoras de código e estilos que ainda existem."""
import pathlib, shutil, subprocess, sys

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

def cut(start, end, label, keep_end=False):
    """Tira o pedaço que começa em `start` (único) até à 1.ª ocorrência de `end` a seguir (inclusive)."""
    global html
    if html.count(start) != 1:
        raise SystemExit(f"[{label}] início encontrado {html.count(start)} vezes")
    i = html.index(start)
    j = html.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f"[{label}] fim não encontrado")
    j = j if keep_end else j + len(end)
    if j - i > 6000:
        raise SystemExit(f"[{label}] pedaço grande de mais ({j - i})")
    html = html[:i] + html[j:]

# 1) odds antigas da pré-época
cut("function oddsNews(){\n  return;\n", "\n}\n", "oddsNews")
once("if(new Date(day).getUTCMonth()===8)oddsNews();", "", "oddsNews-dia")
once(",'trStatusEffects','oddsNews']", ",'trStatusEffects']", "oddsNews-lista")

# 2) caixa «Sem clube» (escondida desde a V6.29) e o que se pendurava nela
cut("  try{\n    const u=unemp();if(!u||state.match||!X629_UE)return;", "    box.prepend(el);\n  }catch(e){console.error(e);}\n", "ue-caixa")
once("// 3) a caixa «Sem clube» já não aparece no topo das páginas: convites e vagas no Centro de emprego\nvar X629_UE=false;\n", "", "X629_UE")
cut("// «Só seleção»: o quadro «Sem clube» diz que és selecionador\nrenderView=(prev=>function(){", "})(renderView);\n", "nt21-ue")
once("marketCoaches=(prev=>function(){return cvSection()+prev();})(marketCoaches);\n", "", "cv-mercado")
i = html.index("    const p=document.querySelector('.ue-panel .ue-body');if(!p||p.querySelector('.cv-sec'))return;")
s = html.rindex("renderView=(prev=>function(){", 0, i)
if i - s > 200:
    raise SystemExit("[cv-ue] embrulho não encontrado")
e = html.index("})(renderView);\n", i) + len("})(renderView);\n")
html = html[:s] + html[e:]
once("// Mercado › Treinadores livres e quadro «Sem clube» já não mostram as vagas (estão no Centro de emprego)\ncvSection=function(){return '';};\n", "", "cvSection")

# 3) mensagens do empresário: resumo das vagas e conselho de 2 em 2 semanas (calados desde a V6.39)
cut("  if(nwMonday(day)&&S.wk!==day){\n    S.wk=day;\n    const top=", "subj:'Conselho do teu empresário',text:u33Advice()});}\n", "u33-semana")
once("  S.ag=day; // o conselho de 2 em 2 semanas já vai na mensagem semanal\n  const keep=S.wk;S.wk=day;            // a anterior não volta a mandar o resumo\n  try{prev(day);}finally{S.wk=keep;}\n",
     "  prev(day);   // boas-vindas e avisos dos clubes preferidos\n", "x639-embrulho")

# 4) Taça Nacional: notícias jogo a jogo que a V6.44 deitava fora
cut("// sorteio das rondas seguintes: notícia para a tua equipa\nit59Advance=(prev=>function(k,o){", "})(it59Advance);\n", "en66-ronda")
once("  try{if(/^Taça Nacional: .+ – /.test(item?.subj??''))return null;}catch{}   // passa a ser a notícia do sorteio da ronda\n", "", "d44-filtro")

# --- limpeza automática (duas passagens) ---
man = OUT.with_suffix(".man645.html"); man.write_text(html, encoding="utf-8")
mid = OUT.with_suffix(".pre645.html"); mid2 = OUT.with_suffix(".pre645b.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(man), str(mid), str(hist / "limpeza_v645.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza.js"), str(mid), str(mid2), str(hist / "limpeza_v645b.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid2), str(OUT), str(hist / "limpeza_css_v645.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    for f in (man, mid, mid2):
        f.unlink(missing_ok=True)
print("V6.45 aplicado: limpeza do código antigo (odds antigas, caixa «Sem clube», mensagens caladas do empresário, notícias da Taça Nacional)")
