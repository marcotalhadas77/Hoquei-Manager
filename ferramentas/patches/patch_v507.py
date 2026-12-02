"""V5.07 · Tática: sem listas na coluna «Jogador» da tabela (pedido do utilizador: «não faz sentido ter o atleta para mudar
no quadro uma vez que se pode arrastar»).
- No jogo ao vivo (Em pista e suplentes) e antes do jogo (Seleção) a coluna Jogador mostra só o nome (abre o perfil).
- Substituições e trocas fazem-se a arrastar: um suplente para cima de um jogador, na pista ou na tabela.
- Antes do jogo, um lugar vazio na convocatória continua com a lista «Escolher jogador» (não há ninguém para arrastar
  para cima dele)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# antes do jogo (Seleção)
once("""'<td class="tq-pl">'+pSel(idx,p?.id??null,gk)+'</td>'""",
     """'<td class="tq-pl">'+(p?tqFull(p):pSel(idx,null,gk))+'</td>'""", "pre")
once("""'+inside.size+'/10 convocados · escolhe aqui os jogadores e as instruções</small>""",
     """'+inside.size+'/10 convocados · arrasta um jogador para cima de outro para trocar</small>""", "pre-txt")
# no jogo ao vivo (Em pista e suplentes)
once("""gk,tqLiveSubSel(live,0,gk),'tq-start')""", """gk,tqFull(gk),'tq-start')""", "live-gk")
once("""s.p,tqLiveSubSel(live,live.five.indexOf(s.p.id),s.p),'tq-start')""", """s.p,tqFull(s.p),'tq-start')""", "live-five")
once("""p,tqLink(p),'tq-bench-row'):''""", """p,tqFull(p),'tq-bench-row'):''""", "live-bench")
once("""<small>Escolhe um suplente na lista do jogador para fazer a substituição</small>""",
     """<small>Arrasta um suplente para cima de um jogador (na pista ou na tabela) para fazer a substituição</small>""", "live-txt")
once("const tqLink=p=>",
     "const tqFull=p=>p?'<button class=\"plink tq-name\" data-player=\"'+p.id+'\">'+esc(p.name)+'</button>':'<b class=\"tq-name\">—</b>';\nconst tqLink=p=>", "fn")
CSS = r"""
/* ===== V5.07 · Nome do jogador na tabela da Tática (sem lista) ===== */
.tq-table td.tq-pl .tq-name{font-weight:700;color:#fff;text-align:left}
.tq-table tr[data-dnd]{cursor:grab}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
