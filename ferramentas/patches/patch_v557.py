"""V5.57 · pedidos do utilizador (05/12/2026):
- Ranking Clubes: o 1.º de cada zona da OK Liga Plata e da OK Liga Bronce deixa de receber os pontos de campeão
  (como a 2.ª e a 3.ª de Portugal); só os campeonatos principais dão esses pontos.
- Nomes clicáveis em todo o jogo (menos no jogo ao vivo e no resumo do jogo): qualquer nome de clube abre a Ficha do clube
  e qualquer nome de jogador abre o perfil. Depois de cada `renderView`, `nl57Link` percorre o texto do `#app` e troca
  os nomes por botões `.plink` (`data-act="club"` / `data-player`). Nomes de uma só palavra («Sport», «Santos», «Social»…)
  só quando aparecem sozinhos (célula de tabela, etc.), para não ligar palavras no meio das frases. Ignora botões, listas,
  campos, cabeçalhos das tabelas e o jogo ao vivo."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

once("if(promotionGroups.includes(group)||second.includes(group)||third.includes(group))return;\n      const leader=table(group)[0];",
     "if(promotionGroups.includes(group)||second.includes(group)||third.includes(group)||group>=23)return;\n      const leader=table(group)[0];", 'ranking')

JS = r"""
// ===== V5.57 · nomes de clubes e jogadores clicáveis em todo o jogo =====
const NL57={key:'',re:null,map:new Map(),solo:new Map()};
function nl57Index(){
  const key=state.players.length+':'+state.year+':'+state.team+':'+(state.transfers?.length??0)+':'+clubs.length;
  if(key===NL57.key)return;
  NL57.key=key;
  const map=new Map(),solo=new Map(),counts=new Map(),pid=new Map();
  for(const p of state.players){if(p.retired||!p.name||p.name.length<5)continue;counts.set(p.name,(counts.get(p.name)??0)+1);pid.set(p.name,p.id);}
  const mine=new Set(squad().map(p=>p.name));
  for(const p of squad())pid.set(p.name,p.id);
  for(const [n,id] of pid)if(counts.get(n)===1||mine.has(n)){const v={player:id};if(/\s/.test(n))map.set(n,v);else solo.set(n,v);}
  const cn=new Map();for(const c of clubs){const n=club(c.id);if(n&&n.length>=3)cn.set(n,(cn.get(n)??0)+1);}
  for(const c of clubs){const n=club(c.id);if(!n||n.length<3||cn.get(n)!==1)continue;const v={club:c.id};if(/\s/.test(n))map.set(n,v);else solo.set(n,v);}
  const names=[...map.keys()].sort((a,b)=>b.length-a.length);
  NL57.map=map;NL57.solo=solo;
  NL57.re=names.length?new RegExp('(?<![\\p{L}\\p{N}])('+names.map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![\\p{L}\\p{N}])','gu'):null;
}
function nl57Btn(name,v){
  const b=document.createElement('button');b.type='button';b.className='plink';
  if(v.club!=null){b.dataset.act='club';b.dataset.id=v.club;}else b.dataset.player=v.player;
  b.textContent=name;return b;
}
const NL57_SKIP='button,a,select,option,textarea,input,label,svg,canvas,th,[data-nolink],.lv2,.match-screen,.plink';
function nl57Link(root){
  if(!root||!state?.players)return;
  nl57Index();
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>!n.nodeValue.trim()||n.parentElement?.closest(NL57_SKIP)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  const list=[];while(walker.nextNode())list.push(walker.currentNode);
  for(const node of list){
    const text=node.nodeValue,t=text.trim();
    const sv=NL57.solo.get(t)??(NL57.map.get(t));
    if(sv){
      const i=text.indexOf(t),frag=document.createDocumentFragment();
      frag.append(text.slice(0,i),nl57Btn(t,sv),text.slice(i+t.length));node.replaceWith(frag);continue;
    }
    const re=NL57.re;if(!re)continue;
    re.lastIndex=0;if(!re.test(text))continue;re.lastIndex=0;
    const frag=document.createDocumentFragment();let last=0;
    for(const m of text.matchAll(re)){frag.append(text.slice(last,m.index),nl57Btn(m[1],NL57.map.get(m[1])));last=m.index+m[1].length;}
    frag.append(text.slice(last));node.replaceWith(frag);
  }
}
renderView=(prev=>function(...a){
  const r=prev.apply(this,a);
  try{if(state&&!titleOpen&&!careerMenuOpen&&!state.match&&!state.matchSummary)nl57Link(document.getElementById('app'));}catch(e){console.error(e);}
  return r;
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.57 aplicado")
