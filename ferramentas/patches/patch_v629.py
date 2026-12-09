"""V6.29 · Ajustes nas seleções (imagens do utilizador; prévia aprovada `versoes/previa_selecao_visao.html`, «Opção A»).
1. Ecrã de escolha: na caixa de baixo («A tua seleção» / «O teu clube») o nome fica seguido das estrelas e, por baixo,
   continente · federação (no clube: país · campeonato).
2. Só seleção / Começar sem clube: o clube usado para arrancar deixa de aparecer — as mensagens da seleção mostram a
   bandeira em vez do emblema desse clube, as mensagens desse clube («Arranca a pré-época…») não aparecem e sai o
   filtro «O meu clube».
3. Sai a caixa «Sem clube» do topo das páginas (os convites e as vagas estão no Centro de emprego).
4. Seleção › Confiança: textos e barras com margem dentro do painel.
5. Visão geral da seleção (opção A): em cima Perfil do país, Equipamento e Próximo jogo lado a lado; por baixo as 3
   listas (Maiores clubes, Jogadores de topo, Competições).
"""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.29 · Ajustes nas seleções =====
// 1) ecrã de escolha: nome + estrelas numa linha, continente/federação (ou país/campeonato) por baixo
setupScreen=(prev=>function(){
  const h=prev();
  try{
    const t=document.createElement('template');t.innerHTML=h;
    const p=t.content.querySelector('.su-prev');if(!p)return h;
    const h3=p.querySelector(':scope>h3'),sub=p.querySelector(':scope>.ck-sub'),st=p.querySelector(':scope>.pp-stars');
    if(!h3||!sub||!st)return h;
    const w=document.createElement('div');w.className='su29-nm';const l1=document.createElement('div');l1.className='su29-l1';
    h3.before(w);l1.append(h3,st);w.append(l1,sub);
    return t.innerHTML;
  }catch(e){console.error(e);return h;}
})(setupScreen);
// 2) só seleção / sem clube: o clube usado para arrancar não aparece na caixa de correio
function x629Flags(h,all,old,c){
  const t=document.createElement('template');t.innerHTML=h;
  const byId=new Map(all.map(n=>[String(n.id),n]));
  const isNt=n=>c&&n&&nt23IsNt(n)&&(n.team==null||n.team===old);
  // notícias gerais marcadas com o clube de arranque (ex.: «Arrancou o mercado de verão») ficam sem emblema
  const gen=n=>n&&!isNt(n)&&n.team===old&&!String(n.text??'').includes(club(old));
  const fix=(el,n,big)=>{const cr=el.querySelector(big?':scope>header>.crest-badge':'.crest-badge');if(!cr)return;
    if(isNt(n))cr.outerHTML='<span class="nt23-fl'+(big?' big':'')+'">'+flagIcon(c)+'</span>';
    else if(gen(n))cr.outerHTML=big?'<i class="news-ico">'+((newsKinds[n.kind]??[])[1]??'•')+'</i>':'';};
  for(const it of t.content.querySelectorAll('.ib-item[data-ibk^="n"]'))fix(it,byId.get(it.dataset.ibk.slice(1)),false);
  for(const rd of t.content.querySelectorAll('.ib-read[data-ib-open]')){
    const n=byId.get(rd.dataset.ibOpen);fix(rd,n,true);
    if(isNt(n)){const sm=rd.querySelector(':scope>header small');if(sm)sm.innerHTML=sm.innerHTML.replace(' · O meu clube',' · Seleção '+esc(nt91De(c)));}
  }
  return t.innerHTML;
}
dailyFeed=(prev=>function(){
  const u=state?unemp():null;
  if(!u?.start23)return prev();
  const all=state.dailyNews??[],old=u.old,c=nt21C(),nf=newsFilter,mf=newsFilters.mine;
  state.dailyNews=all.filter(n=>!(n.mine&&!nt23IsNt(n)&&(n.team==null||n.team===old)));
  delete newsFilters.mine;if(newsFilter==='mine')newsFilter='all';
  try{
    const h=prev();
    try{return x629Flags(h,all,old,c);}catch(e){console.error(e);return h;}
  }finally{state.dailyNews=all;newsFilters.mine=mf;newsFilter=nf==='mine'?'all':nf;}
})(dailyFeed);
// 3) a caixa «Sem clube» já não aparece no topo das páginas: convites e vagas no Centro de emprego
var X629_UE=false;
// 5) Visão geral da seleção: Perfil do país · Equipamento · Próximo jogo lado a lado, por baixo as 3 listas
nt609Geral=function(c){
  return '<div class="nt609 x629">'+
    '<div class="x629-top">'+
      '<section class="fx-month"><header><span>Perfil do país</span></header>'+nt609Profile(c)+'</section>'+
      '<section class="fx-month x629-kit"><header><span>Equipamento</span><small>época '+state.year+'/'+String(state.year+1).slice(-2)+'</small></header>'+nt607Kit(c)+'</section>'+
      '<section class="fx-month"><header><span>Próximo jogo</span></header>'+nt609Next(c)+'</section>'+
    '</div>'+nt609Lists(c)+'</div>';
};
"""

CSS = r"""
/* ===== V6.29 · Ajustes nas seleções ===== */
.su29-nm{display:flex;flex-direction:column;gap:3px;min-width:0}
.su29-l1{display:flex;align-items:center;gap:12px}
.su29-nm .ck-sub{margin:0!important}
#app .nt23-ln{padding:0 14px}
#app .nt23-b{margin-left:14px!important;margin-right:14px!important}
#app .nt609.x629{display:block}
#app .x629-top{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(250px,300px) minmax(0,1fr);gap:12px;align-items:stretch;margin-bottom:12px}
#app .x629-top>.fx-month{margin:0}
#app .x629-kit .ck-kit{justify-content:center;flex:1}
#app .x629-kit .ck-kit img{max-width:250px}
#app .x629-kit .ck-kit-svg svg{max-width:220px}
#app .x629 .nt609-next{padding-top:22px}
#app .x629 .nt609-prof{padding:6px 14px 10px}
#app .x629 .nt609-prof div{padding:4px 8px}
"""

once("    const u=unemp();if(!u||state.match)return;\n    const box=document.querySelector('.app-content');if(!box||box.querySelector('.ue-panel'))return;",
     "    const u=unemp();if(!u||state.match||!X629_UE)return;\n    const box=document.querySelector('.app-content');if(!box||box.querySelector('.ue-panel'))return;",
     'sem-clube')
once("'.nt609-l .ck-kit img,.nt609-l .ck-kit svg'", "'.nt609 .ck-kit img,.nt609 .ck-kit svg'", 'kit-fit')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.29 aplicado: ecrã de escolha, só seleção sem o clube de arranque, sem a caixa «Sem clube», Confiança, Visão geral da seleção")
