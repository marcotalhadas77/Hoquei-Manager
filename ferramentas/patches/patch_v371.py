"""V3.71 · Mercado › Treinadores livres e nomes de treinadores clicáveis nas notícias."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V3.71 · Treinadores livres =====
function marketCoaches(){
  try{ensureCoaches();}catch{}
  const list=(state.coaches??[]).filter(c=>!c.user&&c.team==null).sort((a,b)=>b.rep-a.rep);
  const ep=y=>y+'/'+String(y+1).slice(-2);
  const rows=list.map(c=>{
    const out=[...c.moves].reverse().find(m=>m.to==null);
    const age=c.birth?state.year-Number(c.birth.slice(0,4)):'—';
    const {tot}=coachTotals(c),games=tot.w+tot.d+tot.l;
    return '<tr><td>'+coachLink(c)+'</td><td>'+natCell(c.nationality)+'</td><td>'+age+'</td><td>'+starRow(repStars(c.rep))+' <span class="muted">'+Math.round(c.rep)+'</span></td>'+
      '<td>'+(out?.from!=null?crestBadge(out.from,18)+' '+esc(club(out.from)):'—')+'</td><td>'+(out?esc(out.reason)+' · '+ep(out.year):'—')+'</td><td>'+(games?tot.w+'V '+tot.d+'E '+tot.l+'D':'—')+'</td><td>'+(c.trophies.length+(c.realTitles?.length??0))+'</td></tr>';
  }).join('');
  return '<section class="fx-month"><header><span>Treinadores livres</span><small>'+list.length+' sem clube · ordenados pela reputação · clica no nome para abrir o perfil</small></header>'+
    (list.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Treinador</th><th>Nacionalidade</th><th>Idade</th><th>Reputação</th><th>Último clube</th><th>Saída</th><th>Registo</th><th>Troféus</th></tr></thead><tbody>'+rows+'</tbody></table></div>':
      '<p class="fx-empty">Neste momento não há treinadores sem clube.</p>')+'</section>';
}
function market(){
  if(!['targets','free','coaches','loans','transfers'].includes(marketView))marketView='targets';
  const options=[['targets','Lista de alvos'],['free','Jogadores livres'],['coaches','Treinadores livres'],['loans','Empréstimos'],['transfers','Todas as transferências']];
  return '<nav class="actions" aria-label="Mercado">'+options.map(([id,name])=>
    '<button type="button" data-act="market-tab" data-view="'+id+'" aria-current="'+(marketView===id)+'">'+name+'</button>').join('')+'</nav>'+
    (marketView==='coaches'?'':'<p class="tr-how">Para contratar ou pedir emprestado um jogador de outro clube, clica no nome dele (em qualquer plantel, tabela ou notícia) e usa os botões do perfil.</p>'+transferProposal()+loanProposal())+
    {targets:marketTargets,free:marketFree,coaches:marketCoaches,loans:loanView,transfers:allTransfers}[marketView]();
}
// nomes de treinadores clicáveis nas notícias
function linkCoachesIn(nodes){
  if(!state?.coaches?.length||!nodes.length)return;
  const counts=new Map();for(const c of state.coaches)counts.set(coachName(c),(counts.get(coachName(c))??0)+1);
  const names=[...counts.keys()].filter(n=>counts.get(n)===1&&n.length>4).sort((a,b)=>b.length-a.length);
  if(!names.length)return;
  const ids=new Map(state.coaches.map(c=>[coachName(c),c.id]));
  const re=new RegExp('(?<![\\p{L}\\p{N}])('+names.map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![\\p{L}\\p{N}])','gu');
  for(const root of nodes){
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>!n.nodeValue.trim()||n.parentElement?.closest('button,a,select,option,svg')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
    const list=[];while(walker.nextNode())list.push(walker.currentNode);
    for(const node of list){
      const text=node.nodeValue;re.lastIndex=0;if(!re.test(text))continue;re.lastIndex=0;
      const frag=document.createDocumentFragment();let last=0;
      for(const m of text.matchAll(re)){frag.append(text.slice(last,m.index));const b=document.createElement('button');b.type='button';b.className='plink';b.dataset.coach=ids.get(m[1]);b.textContent=m[1];frag.append(b);last=m.index+m[1].length;}
      frag.append(text.slice(last));node.replaceWith(frag);
    }
  }
}
renderView=(prev=>function(){prev();try{if(state&&!titleOpen&&!state.match&&!state.matchSummary)linkCoachesIn([...document.querySelectorAll('.news-day')]);}catch(e){console.error(e);}})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
