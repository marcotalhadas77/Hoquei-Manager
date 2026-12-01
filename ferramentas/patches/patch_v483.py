"""V4.83 · Ecrã do jogo (pedidos do utilizador, com imagem):
- A faixa do relato passa para cima, no lugar do aviso «GOLO» do cabeçalho (o aviso dourado sai; num golo a faixa fica
  realçada com «GOLO»), e sai de baixo da zona central.
- A pista aparece sempre que há um lance 2D, esteja-se em que separador for (Resumo, Estatísticas, Notas, Relato, Outros
  jogos), e depois volta ao separador onde se estava (`LV.userTab`); continua a dar para mudar de separador a qualquer
  momento (escolher Pista fixa a pista).
- Tempo mais devagar: 1× = 4 s por minuto de jogo (antes 1,5 s), 2× = 2 s, 4× = 1 s; Rápido igual (0,15 s).
- Salvaguarda: se a animação da pista parar (janela sem ser redesenhada), continua por temporizador (`P2.lastFrame`).
- Saem os botões «Rever lance» e «Lance seguinte» (e «Lance seguinte/Próximo penálti» no prolongamento e penáltis)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("if(b.dataset.lv==='tab'){LV.tab=b.dataset.t;LV.auto=LV.tab==='pista'||LV.tab==='resumo';render();}",
     "if(b.dataset.lv==='tab'){LV.tab=b.dataset.t;LV.userTab=LV.tab;render();}", "tab-user")
once('<button type="button" data-lv="replay">Rever lance</button><button type="button" data-act="live-action">Lance seguinte</button>', '', "buttons")
once("LV_DELAY[8]=150;", "LV_DELAY[8]=150;LV_DELAY[1]=4000;LV_DELAY[2]=2000;LV_DELAY[4]=1000;", "slower")

JS = r"""
// ===== V4.83 · Relato no cabeçalho, pista em qualquer separador, tempo mais devagar =====
LV.userTab='resumo';
lv2View=(prev=>function(live){
  let soon=false;
  if(!live.so){LV.auto=true;try{soon=lvLanceSoon(live);}catch{}LV.auto=false;
    LV.tab=soon?'pista':(LV.userTab??'resumo');}
  let h=prev(live);
  try{
    // botões do prolongamento/penáltis que saem
    h=h.replace(/<button type="button" data-lv="step">[^<]*<\/button>/,'');
    // a faixa do relato vai para o cabeçalho, no lugar do aviso de golo
    const m=h.match(/<div class="lv2-ticker[\s\S]*?<\/span><\/div>/);
    if(m){let t=m[0];h=h.replace(m[0],'');
      if(/lv2-ticker goal/.test(t))t=t.replace('<span>','<em class="lv2-golo">GOLO</em><span>');
      t=t.replace('class="lv2-ticker','class="lv2-ticker lv2-top');
      if(/<div class="goal-banner"[\s\S]*?<\/div>/.test(h))h=h.replace(/<div class="goal-banner"[\s\S]*?<\/div>/,t);
      else{const i=h.indexOf('<div class="bug-commentator');const j=i>=0?i:h.indexOf('<div class="bug-latest"');
        if(j>=0)h=h.slice(0,j)+t+h.slice(j);else{const k=h.indexOf('</section>');if(k>=0)h=h.slice(0,k)+t+h.slice(k);}}}
  }catch(e){console.error(e);}
  return h;
})(lv2View);
// quando o lance acaba, volta ao separador onde se estava
p2Step=(prev=>function(L,dt){const was=L?.done;prev(L,dt);if(L&&!was&&L.done)setTimeout(()=>{try{if(state?.match&&document.querySelector('.lv2'))render();}catch{}},1450);})(p2Step);
// salvaguarda: se o desenho parar (janela sem ser redesenhada), continua por temporizador — o jogo nunca encrava
p2Loop=(prev=>function(ts){P2.lastFrame=performance.now();return prev(ts);})(p2Loop);
setInterval(()=>{try{if(P2.box&&document.body.contains(P2.box)&&P2.lance&&!P2.lance.done&&performance.now()-(P2.lastFrame??0)>300){P2.last=performance.now()-100;p2Loop(performance.now());}}catch{}},100);
// enquanto o relato passo a passo escreve, tira o realce de golo antigo
p2Say=(prev=>function(L){prev(L);try{document.querySelector('.lv2 .lv2-golo')?.remove();}catch{}})(p2Say);
"""
CSS = r"""
/* ===== V4.83 · Relato no cabeçalho ===== */
.lv2 .lv2-ticker.lv2-top{grid-column:1/-1;width:100%;box-sizing:border-box;margin:14px 0 0;min-height:56px;font-size:1rem}
.lv2 .lv2-ticker .lv2-golo{font-style:normal;font-weight:900;letter-spacing:.3em;font-size:1.15rem;margin-right:4px}
.lv2 .lv2-ticker.goal{background:#ffd56e;box-shadow:none}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
