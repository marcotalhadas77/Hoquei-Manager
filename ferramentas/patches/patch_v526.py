"""V5.26 · Limpeza (pedido do utilizador: «retira tudo o que é códigos que já não funcionam e tudo aquilo que está a mais»;
não muda nada no que se vê). Tira à mão restos de coisas desligadas depois da limpeza da V5.15:
- sala de imprensa antiga (parede com faixa, luzes e mesa com 5 microfones): era desenhada e logo trocada pela parede de
  patrocinadores da V5.24; agora o `pc23Room` desenha logo a parede (`pc24Wall`) e sai o embrulho que fazia a troca;
- palestra antiga antes do jogo (`preTalk`, `data-ix-pretalk`, banco `palestra_antes`): desde a V5.22 o balneário
  é a palestra e esta caixa era preparada mas nunca aparecia (o ficheiro base/interacoes/palestra_antes.txt saiu);
- botão «Lance seguinte / Próximo penálti» do prolongamento e penáltis (`data-lv="step"`): saiu na V4.85, mas ainda havia
  o código que o criava, o que o tirava e dois tratamentos de clique.
Depois corre ferramentas/limpeza.js --embrulhos (funções substituídas, repetidas, nunca chamadas ou só embrulhadas) e
ferramentas/limpeza_css.js (estilos cujas classes já não aparecem, ex.: os da sala antiga). Relatórios em
ferramentas/historico/limpeza_v526.txt e limpeza_css_v526.txt. Patches depois do v526 só podem usar âncoras de código e
estilos que ainda existem."""
import pathlib, re, shutil, subprocess, sys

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

def once_re(rx, new, label):
    global html
    m = list(re.finditer(rx, html))
    if len(m) != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {len(m)}")
    html = html[:m[0].start()] + new + html[m[0].end():]

# --- sala de imprensa: desenha logo a parede de patrocinadores ---
once_re(r"  const crest=pc23Crest\(state\.team\),tint=crestTint\(state\.team\)\.club\|\|'#ffd56e';\n"
        r"  const scene='<div class=\"pc-scene\" style=\"--tint:[^\n]*\n[^\n]*<span class=\"pc-plate\">[^\n]*\n",
        "  const scene=pc24Wall(sess);\n", "pc-scene")
once("""pc23Room=(prev=>function(sess){
  const h=prev(sess);
  try{return h.replace(/<div class="pc-scene"[\\s\\S]*?<\\/span><\\/div><\\/div>/,()=>pc24Wall(sess));}catch(e){console.error(e);return h;}
})(pc23Room);
""", "", "pc24-wrap")

# --- palestra antiga antes do jogo (nunca aparecia desde a V5.22) ---
once("  if(!s.preTalk||s.preTalk.opp!==opp||state.today-s.preTalk.day>3*DAY)s.preTalk=ixTalkMake('pre',null,opp);\n", "", "pretalk1")
once("+ixQuestionHtml(s.pre,'data-ix-inline')+'</section>'+\n    ixTalkPanel(s.preTalk,'data-ix-pretalk','Palestra antes do jogo')+'</div>';",
     "+ixQuestionHtml(s.pre,'data-ix-inline')+'</section></div>';", "pretalk2")
once("[data-ix-inline],[data-ix-pretalk],[data-ix-endtalk]", "[data-ix-inline],[data-ix-endtalk]", "pretalk3")
once("  if(t.dataset.ixPretalk!=null&&s.preTalk){ixTalkResolve(s.preTalk,Number(t.dataset.ixPretalk));return;}\n", "", "pretalk4")
once("""  const s=ixState(),cat=kind==='pre'?'palestra_antes':'palestra_fim';
  const bank=IX_BANK[cat].map((r,i)=>kind==='pre'?{tone:r[0],text:r[1],i}:{res:r[0],tone:r[1],text:r[2],i}).filter(l=>kind==='pre'||l.res===res);""",
"""  const s=ixState(),cat='palestra_fim';
  const bank=IX_BANK[cat].map((r,i)=>({res:r[0],tone:r[1],text:r[2],i})).filter(l=>l.res===res);""", "pretalk5")
once("good=r<((t.kind==='pre'&&lastLost)||(t.kind==='end'&&t.res!=='v')?.6:.35);", "good=r<(t.kind==='end'&&t.res!=='v'?.6:.35);", "pretalk6")
once("  const r=Math.random(),lastLost=(()=>{try{const g=teamCalendar().filter(g=>isPlayed(g)&&!g.friendly).slice(-1)[0];return g?matchOutcome(g).lost:false;}catch{return false;}})();\n",
     "  const r=Math.random();\n", "pretalk7")
once("    if(t.kind==='pre')moodShift(p,{form:d>=3?.5:d<=-3?-.5:0});\n", "", "pretalk8")

# --- botão «Lance seguinte / Próximo penálti» (saiu na V4.85) ---
once("  h=h.replace('data-act=\"live-action\">Lance seguinte','data-lv=\"step\">'+(live.so?'Próximo penálti':'Lance seguinte'));\n", "", "step1")
once("""document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-lv="step"]');if(!b||!state?.match)return;
  e.preventDefault();e.stopImmediatePropagation();try{lvStep(state.match);}catch(err){console.error(err);}
},true);
""", "", "step2")
once("""  const b=e.target.closest?.('[data-lv="tab"],[data-lv="step"]');if(!b||!state?.match)return;
  e.preventDefault();e.stopImmediatePropagation();
  try{if(b.dataset.lv==='tab'){LV.tab=b.dataset.t;LV.userTab=LV.tab;render();}else lvStep(state.match);}catch(err){console.error(err);}""",
"""  const b=e.target.closest?.('[data-lv="tab"]');if(!b||!state?.match)return;
  e.preventDefault();e.stopImmediatePropagation();
  try{LV.tab=b.dataset.t;LV.userTab=LV.tab;render();}catch(err){console.error(err);}""", "step3")
once("""    // botões do prolongamento/penáltis que saem
    h=h.replace(/<button type="button" data-lv="step">[^<]*<\\/button>/,'');
""", "", "step4")

# --- limpeza automática ---
man = OUT.with_suffix(".man526.html"); man.write_text(html, encoding="utf-8")
mid = OUT.with_suffix(".pre526.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(man), str(mid), str(hist / "limpeza_v526.txt"), "--embrulhos"],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid), str(OUT), str(hist / "limpeza_css_v526.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    mid.unlink(missing_ok=True); man.unlink(missing_ok=True)
