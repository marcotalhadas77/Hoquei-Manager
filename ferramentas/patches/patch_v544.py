"""V5.44 · Limpeza (pedido do utilizador: «apagar todos os comandos antigos que não fazem falta» = coisas que estão no
jogo e já não fazem falta; não muda nada no que se vê). Tira à mão os restos dos patrocínios antigos, desligados desde a
V5.27 (as propostas passaram a chegar por mensagem):
- tarefa «Escolher patrocinadores» do Portal e os cliques que a abriam;
- assinatura automática dos patrocínios antigos no início de cada carreira/época (já não fazia nada);
- botão «Aceitar proposta» e catálogo de marcas do painel antigo (o painel de Finanças › Patrocínio é o da V5.27).
Depois corre ferramentas/limpeza.js --embrulhos (duas passagens: a 2.ª apanha o que só a 1.ª deixou sem uso) e
ferramentas/limpeza_css.js. Relatórios em ferramentas/historico/limpeza_v544.txt, limpeza_v544b.txt e
limpeza_css_v544.txt. Patches depois do v544 só podem usar âncoras de código e estilos que ainda existem."""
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
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# --- patrocínios antigos (desligados na V5.27) ---
once("  if(newGame)signSponsors(s);\n", "", "sp-novo-jogo")
once("  signSponsors(state,destination??state.team);\n", "", "sp-nova-epoca")
# tarefa «Escolher patrocinadores» (o if e a linha seguinte)
k = "  if(!finished&&Object.keys(sponsorSlots).some(slot=>sponsorOffers(state,state.team,slot).length))\n    rows.push({text:'Escolher patrocinadores',"
if html.count(k) != 1:
    raise SystemExit("[sp-tarefa] expected 1 match")
i = html.index(k); j = html.index("\n", i + len(k)) + 1
html = html[:i] + html[j:]
once("// o sistema antigo deixa de propor e de assinar (sai a tarefa «Escolher patrocinadores»)\n"
     "sponsorOffers=function(){return [];};\nsignSponsors=function(){};\n", "", "sp-stubs")
once("""    case 'sponsor-sign':{
      const brand=sponsorBrands[id];
      if(tab!=='Finanças'||(financeTeam??state.team)!==state.team||state.match||state.matchSummary||!brand)break;
      const slot=button.dataset.slot;
      if(!signSponsor(state,state.team,slot,brand))return message('Esta proposta já não está disponível.');
      commit(brand.name+' assinou o patrocínio '+(slot==='shirt'?'da camisola.':'dos calções.'));
      break;
    }
""", "", "sp-assinar")
once("""  if(el.id==='sponsorCatalogCountry'&&sponsorCountries.includes(el.value)){
    sponsorCatalogCountry=el.value;openSections.set('sponsor-catalog',true);render();$('sponsorCatalogCountry')?.focus();
  }
""", "", "sp-catalogo")
once("const sponsorCountries=[...new Set(sponsorBrands.map(brand=>brand.country))].sort((a,b)=>a.localeCompare(b,'pt'));\nlet sponsorCatalogCountry='Portugal';\n",
     "", "sp-catalogo-vars")
once("""// --- Portal: «Escolher patrocinadores» abre logo o separador Patrocínio ---
document.addEventListener('click',e=>{const t=e.target.closest?.('[data-act="open-pending"][data-view="sponsors"]');if(t)finView='patrocinio';},true);
""", "", "sp-abrir-tarefa")
once("""  const t=e.target.closest?.('[data-vision],[data-fin],[data-target="sponsors"],.pp-page [data-act="buy"],.pp-page [data-act="loan-open"]');""",
     """  const t=e.target.closest?.('[data-vision],[data-fin],.pp-page [data-act="buy"],.pp-page [data-act="loan-open"]');""", "sp-alvo1")
once("  if(t.dataset.target==='sponsors'){finView='patrocinio';return;}\n", "", "sp-alvo2")
once("const IB_BLOCK=t=>['news','offers','numbers','sponsors','Treino'].includes(t.target)",
     "const IB_BLOCK=t=>['news','offers','numbers','Treino'].includes(t.target)", "sp-bloqueio")

# --- limpeza automática (duas passagens) ---
man = OUT.with_suffix(".man544.html"); man.write_text(html, encoding="utf-8")
mid = OUT.with_suffix(".pre544.html"); mid2 = OUT.with_suffix(".pre544b.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(man), str(mid), str(hist / "limpeza_v544.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza.js"), str(mid), str(mid2), str(hist / "limpeza_v544b.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid2), str(OUT), str(hist / "limpeza_css_v544.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    for f in (man, mid, mid2):
        f.unlink(missing_ok=True)
