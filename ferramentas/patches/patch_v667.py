"""V6.67 — pedidos do utilizador com imagens (Finanças, Plantel do Benfica):
1. Finanças › Resumo › Orçamentos sem o botão «Pedir à direção mais verba para salários» (os pedidos à direção
   fazem-se em Visão do clube › Direção, com a reunião da V6.64).
3. Sub-19 ao lado da equipa B em todos os clubes: no teu Plantel a fila «Benfica · Benfica B» passa a ter
   «Benfica Sub-19» (a tabela dos juniores com os botões de sempre, a competição Sub-19, Formação e «Saem no fim da
   época» ao lado); sai o botão «Sub-19» da fila de cima (os botões antigos que abriam Plantel › Sub-19 abrem o
   separador novo). Na Ficha dos outros clubes aparece o separador Sub-19 desse clube (só para ver); clubes sem
   equipa B ficam com «Equipa A · Sub-19».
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


# 1. Finanças sem o botão da direção
once("""  try{const s=ixState(),wait=s.boardNext&&state.today<s.boardNext;
    h+='<button class="f613-btn" data-ix-board="salarios"'""",
     """  if(0)try{const s=ixState(),wait=s.boardNext&&state.today<s.boardNext;
    h+='<button class="f613-btn" data-ix-board="salarios"'""", "fin-btn")

JS = r"""
// ===== V6.67 · Sub-19 ao lado da equipa B =====
const U67={on:false,club:new Map()};
function u67Has(main){return !!state?.u19&&main!=null&&main>=0&&owningClub(main)===main&&!parentOf.has(main);}
function u67Sort(L){const o={GR:0,DefesaMedio:1,Avancado:2};return [...L].sort((a,b)=>(o[a.role]??3)-(o[b.role]??3)||b.rating-a.rating||a.name.localeCompare(b.name,'pt'));}
function u67Label(main){return esc(club(main))+' Sub-19';}
// tabela só para ver (outros clubes)
function u67Table(L){
  const y=state.year;
  return '<div class="scroll"><table class="squad-roster sq-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Nacionalidade</th><th>Idade</th><th>Potencial</th><th>Jogos Sub-19</th><th>Golos Sub-19</th><th>Jogos A</th></tr></thead><tbody>'+
    (L.length?u67Sort(L).map(p=>{const u=p.u35?.y===y?p.u35:{j:0,g:0};
      return '<tr><td>'+(p.shirt?'<b class="pc-num">'+p.shirt+'</b> ':'')+playerLink(p)+medicalBadge(p)+'</td><td>'+roles[p.role]+'</td><td>'+natCell(p.nationality)+'</td><td>'+
        (Number.isFinite(p.age)?p.age:'—')+'</td><td>'+potentialStars(p)+'</td><td>'+u.j+'</td><td>'+u.g+'</td><td>'+(p.gamesPlayed??0)+'</td></tr>';}).join('')
     :'<tr><td colspan="8" class="muted">Sem juniores neste momento.</td></tr>')+'</tbody></table></div>';
}
// o teu Plantel: botão na fila das equipas
squadTableBlock=(prev=>function(){
  const main=state.team;
  if(!u67Has(main)){U67.on=false;return prev();}
  if(U67.on)return u67OwnBlock();
  let h=prev();
  const btn='<button data-u67="'+main+'">'+u67Label(main)+'</button>';
  if(/<div class="fx-switch sq-switch">/.test(h))h=h.replace(/(<div class="fx-switch sq-switch">[\s\S]*?)<\/div>/,'$1'+btn+'</div>');
  else h=h.replace(/(<div class="sq-sub">[\s\S]*?<\/div>)/,'$1<div class="fx-switch sq-switch"><button class="on" aria-pressed="true" data-squad-team="'+main+'">'+esc(club(main))+'</button>'+btn+'</div>');
  return h;
})(squadTableBlock);
function u67OwnBlock(){
  const main=state.team,teams=reserveTeams(main);
  // fila de cima igual à das outras equipas, sem o «Sub-19» antigo
  let sub='';try{const m=/<div class="sq-sub">[\s\S]*?<\/div>/.exec(U67.base??'');sub=m?m[0]:'';}catch{}
  const sw='<div class="fx-switch sq-switch">'+teams.map(t=>'<button data-squad-team="'+t+'">'+esc(club(t))+'</button>').join('')+
    '<button class="on" aria-pressed="true" data-u67="'+main+'">'+u67Label(main)+'</button></div>';
  let table='',side='',n=0;
  try{
    const t=document.createElement('template');t.innerHTML=u19Page();
    const tb=t.content.querySelector('.u19-table');table=tb?(tb.closest('.scroll')??tb).outerHTML:'<p class="fx-empty">Sem juniores neste momento.</p>';
    n=t.content.querySelectorAll('.u19-table tbody tr').length;
    const box=t.content.querySelector('.u35-box'),sd=t.content.querySelector('.u19-side');
    U67.box=box?box.outerHTML:'';side=sd?sd.innerHTML:'';
  }catch(e){console.error(e);}
  return '<div class="u67-grid"><div class="u67-main"><section class="fx-month" id="squad-list"><header><span>Plantel · '+u67Label(main)+'</span><small>'+n+' juniores · não contam para os '+u19SqMax()+' da equipa A · contam para o mínimo e podem ser chamados aos jogos</small></header>'+
    sub+sw+'<div class="u67-tb">'+table+'</div></section>'+(U67.box??'')+'</div><div class="u67-side">'+side+'</div></div>';
}
squadPage=(prev=>function(){
  if(squadSub==='sub19'){squadSub=null;U67.on=true;}
  // a fila de cima (Estatuto, Numeração…) é a da equipa A
  if(U67.on&&u67Has(state.team)){const o=U67.on;U67.on=false;try{U67.base=squadTableBlock();}catch{U67.base='';}U67.on=o;}
  let h=prev();
  h=h.replace(/<button data-squad-sub="sub19"[^>]*>Sub-19<\/button>/g,'');
  // nos Sub-19 não aparece o «Balneário» da equipa A
  if(U67.on&&h.includes('id="dressing"')){try{const t=document.createElement('template');t.innerHTML=h;t.content.querySelector('#dressing')?.remove();h=t.innerHTML;}catch(e){console.error(e);}}
  return h;
})(squadPage);
// Ficha dos outros clubes
clubSquadTabs=(prev=>function(id,players,star){
  const owner=owningClub(id);
  if(!u67Has(owner))return prev(id,players,star);
  const teams=reserveTeams(id);
  if(U67.club.get(owner)){
    const sw='<div class="fx-switch sq-switch">'+teams.map(t=>'<button data-club-squad="'+t+'" data-owner="'+teams[0]+'">'+(teams.length<2?'Equipa A':esc(club(t)))+'</button>').join('')+
      '<button class="on" aria-pressed="true" data-u67c="'+owner+'">'+u67Label(owner)+'</button></div>';
    return sw+u67Table(u19List(owner));
  }
  let h=prev(id,players,star);
  const btn='<button data-u67c="'+owner+'">'+u67Label(owner)+'</button>';
  if(/<div class="fx-switch sq-switch">/.test(h))h=h.replace(/(<div class="fx-switch sq-switch">[\s\S]*?)<\/div>/,'$1'+btn+'</div>');
  else h='<div class="fx-switch sq-switch"><button class="on" aria-pressed="true" data-club-squad="'+id+'" data-owner="'+owner+'">Equipa A</button>'+btn+'</div>'+h;
  return h;
})(clubSquadTabs);
window.addEventListener('click',e=>{
  if(!state)return;
  const t=e.target.closest?.('[data-u67],[data-u67c],[data-squad-team],[data-club-squad]');if(!t)return;
  if(t.dataset.u67!==undefined){e.preventDefault();e.stopImmediatePropagation();U67.on=true;squadSub=null;render();return;}
  if(t.dataset.u67c!==undefined){e.preventDefault();e.stopImmediatePropagation();U67.club.set(Number(t.dataset.u67c),true);render();return;}
  if(t.dataset.squadTeam!==undefined)U67.on=false;
  if(t.dataset.clubSquad!==undefined)U67.club.delete(Number(t.dataset.owner));
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* V6.67 · Sub-19 ao lado da equipa B */
#app .u67-grid{display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:14px;align-items:start}
#app .u67-main,#app .u67-side{display:flex;flex-direction:column;gap:14px;min-width:0}
#app .u67-main>.fx-month,#app .u67-side .fx-month{margin:0}
#app .u67-tb{padding:0 0 6px}
@media (max-width:1250px){#app .u67-grid{grid-template-columns:1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
