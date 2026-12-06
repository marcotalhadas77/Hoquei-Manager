"""V5.78 · Jogadores sem clube (regras novas do utilizador) e limpeza do código antigo
(pedidos do utilizador: «apagar todos os codigos antigos que nao fazem falta ao jogo» e as regras abaixo).
1. Jogadores sem clube (contagem `p.fa76` da V5.76, no fecho de cada época):
   - jovens da formação dispensados saem do hóquei ao fim de 2 épocas inteiras sem clube (antes 4);
   - qualquer jogador sai ao fim de 4 épocas inteiras sem clube (antes só os de 30+ e os jovens da formação);
     com 30 anos ou mais continua a bastar 3 épocas (retira-se);
   - fica, mesmo sem clube, só quem tem nível para a 2.ª divisão (`fa78Level`: nível do jogador do meio entre os 8 que mais
     jogam em cada equipa das 2.ªs divisões, `division(g)===2`; medido 49 — antes era o jogador do meio de todos os que têm
     clube, 38–41).
2. Limpeza (não muda nada no que se vê): tira à mão uma lista antiga de nacionalidades que nada lia
   (`confirmedNationalitiesByPlayerId`, 35 mil letras), 8 valores soltos sem uso, os restos do antigo filtro do calendário
   (`calComp`/`calRound`, ações `cal-round`/`calComp` sem botão), e as rotinas antigas da Taça de Portugal e da Copa del Rey
   (`finishPortugueseCupRound`/`finishSpanishCupRound`, vazias desde a V5.53/V5.55, e as chamadas no fim da jornada).
   Depois corre ferramentas/limpeza.js --embrulhos (duas passagens) e ferramentas/limpeza_css.js. Relatórios em
   ferramentas/historico/limpeza_v578.txt, limpeza_v578b.txt e limpeza_css_v578.txt. Patches depois do v578 só podem usar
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

def drop_line(start, label):
    """Tira a linha inteira que começa por `start` (tem de existir uma só)."""
    global html
    k = "\n" + start
    if html.count(k) != 1:
        raise SystemExit(f"[{label}] linha encontrada {html.count(k)} vezes")
    i = html.index(k) + 1
    j = html.index("\n", i)
    if not html[i:j].rstrip().endswith(";"):
        raise SystemExit(f"[{label}] a linha não acaba em ;")
    html = html[:i] + html[j + 1:]

# --- valores e listas que nada lê ---
for start, label in [("const confirmedNationalitiesByPlayerId=", "nacionalidades-antigas"),
                     ("const sponsorSlotLabels=", "sponsorSlotLabels"),
                     ("const weekdayFormat=", "weekdayFormat"),
                     ("const calShortDay=", "calShortDay"),
                     ("const PHYSICAL_ATTRS=", "PHYSICAL_ATTRS"),
                     ("const IX_TOTAL=", "IX_TOTAL"),
                     ("const trMarketNav=", "trMarketNav"),
                     ("const plOldAttackRate=", "plOldAttackRate"),
                     ("const apEp=", "apEp")]:
    drop_line(start, label)
# --- antigo filtro do calendário (sem botões nem listas que o usem) ---
once("let calView='team',calComp=null,calRound=null;\n", "", "cal-vars")
once("    case 'cal-round':calRound=Number(button.dataset.round);render();break;\n", "", "cal-round")
once("  if(el.id==='calComp'){calComp=el.value;calRound=null;render();}\n", "", "cal-comp")
# --- rotinas antigas da Taça de Portugal e da Copa del Rey (vazias desde a V5.53/V5.55) ---
once("  finishPortugueseCupRound();\n  finishSpanishCupRound();\n", "", "taças-antigas-chamadas")
once("finishPortugueseCupRound=function(){};\n", "", "taça-pt-vazia")
once("finishSpanishCupRound=function(){};\n", "", "copa-vazia")

JS = r"""
// ===== V5.78 · Jogadores sem clube: jovens dispensados 2 épocas, todos 4 épocas; fica quem tem nível para a 2.ª divisão =====
// nível para a 2.ª divisão: jogador do meio entre os 8 que mais jogam em cada equipa das 2.ªs divisões
function fa78Level(s){
  const by=new Map();
  for(const p of s.players){if(p.retired||p.team<0)continue;if(!by.has(p.team))by.set(p.team,[]);by.get(p.team).push(p.rating);}
  const r=[];
  for(let g=0;g<s.groups.length;g++){
    let d=0;try{d=division(g);}catch{}
    if(d!==2)continue;
    for(const id of s.groups[g]??[])r.push(...(by.get(id)??[]).sort((a,b)=>b-a).slice(0,8));
  }
  if(!r.length)return fa76Level(s);
  r.sort((a,b)=>a-b);return r[Math.floor(r.length/2)];
}
fa76Season=function(s){
  const lvl=fa78Level(s),out={retired:0,left:0};
  for(const p of s.players){
    if(p.retired)continue;
    if(p.team>=0||(p.gamesPlayed??0)>0||Object.keys(p.teamStats??{}).length){if(p.fa76!==undefined)delete p.fa76;continue;}
    p.fa76=(p.fa76??fa76Boot(s,p))+1;
    if(p.rating>=lvl)continue;
    const age=p.birth?s.year+1-Number(p.birth.slice(0,4))-(p.birth.slice(5)>'06-01'?1:0):(p.age??0);
    const old=age>=30&&p.fa76>=3;
    const gone=old||(p.academy&&p.fa76>=2)||p.fa76>=4;
    if(!gone)continue;
    p.retired=true;p.ret76=1;p.age=age;p.team=freeAgent;p.contractEnd=null;
    if(!old)p.left76=1;
    delete p.tProg;delete p.tMon;
    out[old?'retired':'left']++;
  }
  s.fa76log=[s.year,out.retired,out.left,lvl];
  return out;
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')

# --- limpeza automática (duas passagens) ---
man = OUT.with_suffix(".man578.html"); man.write_text(html, encoding="utf-8")
mid = OUT.with_suffix(".pre578.html"); mid2 = OUT.with_suffix(".pre578b.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(man), str(mid), str(hist / "limpeza_v578.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza.js"), str(mid), str(mid2), str(hist / "limpeza_v578b.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid2), str(OUT), str(hist / "limpeza_css_v578.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    for f in (man, mid, mid2):
        f.unlink(missing_ok=True)
print("V5.78 aplicado: jogadores sem clube (2/4 épocas, nível da 2.ª divisão) e limpeza do código antigo")
