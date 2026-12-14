"""V6.62 — pedidos do utilizador com imagens do perfil do Conti Acevedo:
«tirar o quadro que diz formação, pois está tudo nos clubes favoritos. colocar esse quadrado do lado direito»,
«tirar o do coração pesa mais (frase)», «colocar troféus onde há essa ligação».

1. Perfil › Informação: sai a caixa «Formação»; Dados pessoais à esquerda, «Clubes preferidos» à direita, sem a
   frase «o do coração pesa mais».
2. Perfil › Histórico › Troféus: além dos títulos da carreira, os títulos reais ganhos antes de 2026/27 nos clubes
   onde jogou (as mesmas contas dos clubes preferidos: épocas reais do zerozero × vencedores reais do Palmarés);
   sem troféus nenhuns diz só «Ainda sem troféus.».
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


once("'<p class=\"fx-empty\">Ainda sem troféus desde o início da carreira.</p>'",
     "'<p class=\"fx-empty\">Ainda sem troféus.</p>'", "sem troféus")

JS = r"""
// ===== V6.62 · Informação sem «Formação» e troféus reais =====
ppInfoPage=(prev=>function(p){
  const h=prev(p);
  try{
    const sec=t=>{const m=new RegExp('<section class="fx-month pp-card fm60-c "><header><span>'+t+'</span>[\\s\\S]*?</section>').exec(h);return m?m[0]:'';};
    const dp=sec('Dados pessoais'),cp=sec('Clubes preferidos').replace(/<small>o do coração pesa mais<\/small>/,'');
    if(!dp||!cp)return h;
    return '<div class="fm60-grid fv62-grid"><div class="fm60-col">'+dp+'</div><div class="fm60-col">'+cp+'</div></div>';
  }catch(e){console.error(e);return h;}
})(ppInfoPage);
// troféus do jogador: os da carreira + os reais nas épocas antes de 2026/27
playerTrophies=(prev=>function(p){
  const L=prev(p);
  try{
    const r=fm60Rec(p);if(!r?.[9]?.length)return L;
    const seen=new Set(L.map(t=>t.label+'|'+t.year+'|'+t.team)),real=new Map();
    for(const [y,ci,jg,g,id] of r[9]){if(!(id>=0)||!clubs[id])continue;let s=real.get(id);if(!s)real.set(id,s=new Set());s.add(y);}
    if(!real.size)return L;
    const R=fav61Real();
    for(const [id,ys] of real)for(const t of R.get(id)??[]){
      const y=ys.has(t.y1)?t.y1:(t.y2!=null&&ys.has(t.y2)?t.y2:null);if(y==null)continue;
      const k=t.l+'|'+y+'|'+id;if(seen.has(k))continue;seen.add(k);
      L.push({year:y,team:id,label:t.l,real:true});
    }
    L.sort((a,b)=>b.year-a.year||String(a.label).localeCompare(String(b.label)));
  }catch(e){console.error(e);}
  return L;
})(playerTrophies);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* ===== V6.62 · Informação em 2 colunas iguais ===== */
#app .fm60-grid.fv62-grid{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
