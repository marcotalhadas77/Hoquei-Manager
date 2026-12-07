"""V5.94 · Menu de cima ao jeito do FM24 (imagens do utilizador; prévia `versoes/previa_menu_competicoes.html`,
correções do utilizador: uma só linha «Seleções» no Mundo, África sem coluna Clube, data ao lado do «Avançar dia»).
- Menu de cima: 🌍 Países · Mundo · Europa · América · África; cada continente abre um painel com as colunas
  Internacional (provas das seleções, `data-nav-nt`) e Clube (provas de clubes); saem os botões «Internacional» e «Seleções».
  Mundo: Campeonato do Mundo, Intercontinental, Seleções (grelha de todas as bandeiras) · Mundial de Clubes, Ranking Clubes.
  Europa: Campeonato Europeu, Taça das Nações de Montreux · WSE Champions League, WSE Cup, WSE Trophy, Continental Cup, Ranking WSE.
  América: Pan-Americano de Nações · Pan-Americano de Clubes, Sul-Americano de Clubes, Copa do Brasil Internacional (`data-nav-am`).
  África: Campeonato Africano (só a coluna Internacional).
- Página das seleções: aberta por uma prova mostra só essa prova (`NT94.mode='comp'`); por «Seleções» só a grelha
  (`NT94.mode='grid'`); pelo menu lateral fica como estava.
- A data (`#todayChip`) passa para o lado esquerdo do «Avançar dia» (`hdrLayout` embrulhado)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.94 · Menu de cima ao jeito do FM: continentes com Internacional e Clube =====
const NT94={mode:null};
const NT94_MENU=[
  {n:'Mundo',i:[['nt','wm','Campeonato do Mundo'],['nt','ic','Campeonato Intercontinental'],['nt','grid','Seleções']],
            c:[['tab','World','Mundial de Clubes'],['tab','Ranking Clubes','Ranking Clubes']]},
  {n:'Europa',i:[['nt','eu','Campeonato Europeu'],['nt','mon','Taça das Nações de Montreux']],
            c:null},
  {n:'América',i:[['nt','pan','Pan-Americano de Nações']],
            c:[['am','0','Pan-Americano de Clubes'],['am','1','Sul-Americano de Clubes'],['am','2','Copa do Brasil Internacional']]},
  {n:'África',i:[['nt','afr','Campeonato Africano']],c:[]}
];
function nt94Btn([k,v,label]){
  const a=k==='nt'?'data-nav-nt':k==='am'?'data-nav-am':k==='euro'?'data-nav-euro':'data-nav-tab';
  return '<button '+a+'="'+esc(v)+'">'+esc(label)+'</button>';
}
function nt94Menu(m,i){
  const club=m.c===null?W79_MENU.map((n,j)=>['euro',String(j),n]):m.c;
  const col=(t,list)=>'<div><h5 class="cn94-h">'+t+'</h5>'+list.map(nt94Btn).join('')+'</div>';
  const one=!club.length;
  return '<details class="cn-item cn-text"><summary>'+esc(m.n)+'</summary><div class="cn-menu cn94'+(one?' one':'')+(i>=2?' cn94r':'')+'">'+
    col('Internacional',m.i)+(one?'':col('Clube',club))+'</div></details>';
}
headerNavHtml=(prev=>function(){
  const h=prev();
  try{
    const i=h.indexOf('</details>');if(i<0)return h;
    return h.slice(0,i+10)+NT94_MENU.map(nt94Menu).join('');
  }catch(e){console.error(e);return h;}
})(headerNavHtml);
// página das seleções: só a prova ou só a grelha, conforme o que se escolheu no menu
international=(prev=>function(){
  try{
    if(!(NT91.c&&FLAG_DEF[NT91.c])&&NT94.mode){
      if(NT94.mode==='grid')return nt91Grid();
      if(NT94.mode==='comp'&&Number.isInteger(state.nt92s))return nt92View();
    }
  }catch(e){console.error(e);}
  return prev();
})(international);
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-nav-nt],[data-nav-am],[data-act="tab"],[data-nav-tab],[data-nav-euro],[data-nav-league],[data-nav-cup]');
  if(!t||!state)return;
  if(!t.matches('[data-nav-nt],[data-nav-am]')){NT94.mode=null;return;}
  e.preventDefault();e.stopImmediatePropagation();
  for(const o of document.querySelectorAll('.cn-item[open]'))o.open=false;
  playerPageId=null;prematchOpen=false;
  if(t.dataset.navNt!=null){
    const k=t.dataset.navNt;NT91.c=null;tab='Seleções';
    if(k==='grid')NT94.mode='grid';else{NT94.mode='comp';NT92V.k=k;NT92V.y=null;}
  }else{tab='América-CPRS';AM80V=Number(t.dataset.navAm)||0;compView='comp';NT94.mode=null;}
  render();window.scrollTo(0,0);
},true);
// data ao lado do «Avançar dia»
hdrLayout=(prev=>function(...a){
  const r=prev.apply(this,a);
  try{const d=document.getElementById('advanceDay'),t=document.getElementById('todayChip');if(d&&t&&d.previousElementSibling!==t)d.before(t);}catch(e){console.error(e);}
  return r;
})(hdrLayout);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')

CSS = """
/* V5.94 · menu de cima por continentes */
.cn94{display:grid!important;grid-template-columns:repeat(2,minmax(220px,1fr));gap:0;min-width:480px;padding:12px 6px!important}
.cn94.one{grid-template-columns:minmax(240px,1fr);min-width:260px}
.cn94>div{display:flex;flex-direction:column;gap:2px;padding:0 10px}
.cn94>div+div{border-left:1px solid #ffffff14}
.cn94r{left:auto!important;right:0}
.cn94 .cn94-h{font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#ffd56e;margin:0 0 6px}
.cn94 .cn94-h:before{content:"";width:7px;height:7px;border-radius:50%;background:#ffd56e}
.cn94 button{display:flex;justify-content:space-between;border-bottom:1px solid #ffffff10}
.cn94 button:after{content:"›";color:#8a93a6}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V5.94 aplicado: menu de cima por continentes (Internacional / Clube) e data ao lado do «Avançar dia»")
