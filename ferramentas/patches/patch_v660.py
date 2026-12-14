"""V6.60 · Clube do coração com sentido e aba «Informação» no perfil do jogador.

Pergunta do utilizador «como é que sabes que é o clube preferido?» (o jogo sorteava um dos 6 maiores clubes do país
para todos os jogadores) → «todos os países» + «fazer uma aba ao lado de visão geral a dizer informação».
1. Clube do coração (`fav60Info`, usado por `trFavClub` e `vt55Fav`, por esta ordem):
   - jogadores reais com dados do zerozero (`base/formacao/formacao.json`, feito por `ferramentas/formacao_dados.py`):
     o clube onde se formou (mais épocas nos escalões jovens) ou, sem formação, o clube da terra natal;
   - jovens formados no jogo (formação e Sub-19): o clube que os formou (`p.form60`);
   - quem joga 4 ou mais épocas seguidas no mesmo clube (épocas reais antes de 2026/27 contam): esse clube;
   - os outros: só 1 em cada 3 é adepto de um dos 6 maiores clubes do seu país (como antes); os restantes não têm.
2. Perfil › «Informação» (ao lado de Visão geral): clube do coração e porquê, dados pessoais (nome completo, terra
   natal) em primeiro, clube do coração e porquê por baixo, e a formação (clubes e épocas, zerozero.pt) ao lado
   (o percurso até 2025/26 saiu a pedido do utilizador). Perfil › Histórico: as épocas reais antes de 2026/27
   (clube, idade, jogos e golos do zerozero) seguidas às da carreira, sem separação; um clube por linha (quem muda de
   clube a meio da época fica com uma linha por clube, com os números de cada um)."""
import json
import pathlib
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)


F = ROOT / 'base' / 'formacao' / 'formacao.json'
data = json.loads(F.read_text(encoding='utf-8')) if F.exists() else {'c': [], 'j': []}
DATA = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

# separador novo no perfil
once("[['overview','Visão geral'],['contract','Contrato'],['transfer','Transferência'],['history','Histórico']]",
     "[['overview','Visão geral'],['info','Informação'],['contract','Contrato'],['transfer','Transferência'],['history','Histórico']]",
     "pp-tabs")
once("  if(playerPageTab==='history')return '<div class=\"fx-page pp-page\">'+nav+hero+playerHistoryPage(p)+'</div>';",
     "  if(playerPageTab==='info')return '<div class=\"fx-page pp-page\">'+nav+hero+ppInfoPage(p)+'</div>';\n"
     "  if(playerPageTab==='history')return '<div class=\"fx-page pp-page\">'+nav+hero+playerHistoryPage(p)+'</div>';",
     "pp-info-route")

JS = r"""
// ===== V6.60 · Clube do coração com sentido + perfil › Informação =====
// dados do zerozero.pt (recolhidos a 13/12/2026): c = nomes de clubes; j = [clube no jogo, nome, nascimento,
// coração (id ou -1), motivo f/t, épocas seguidas no clube até 2026/27, nome completo, terra natal,
// formação [[clube, 1.ª época, última, id]], épocas antes de 2026/27 [[ano, clube, jogos, golos, id]]]
const FM60=__DATA__;
const FM60C={m:null,sk:'',si:null,ak:'',ai:null};
function fm60Map(){
  if(FM60C.m)return FM60C.m;
  const key=new Map(),m=new Map();
  for(const [cid,lst] of Object.entries(realDb?.rosters??{}))for(const e of lst??[])if(e)key.set(cid+'|'+e[0],e[2]);
  for(const r of FM60.j){const i=key.get(r[0]+'|'+r[1]);if(i!=null)m.set(i,r);}
  return FM60C.m=m;
}
function fm60Rec(p){return p&&p.db!=null?fm60Map().get(p.db)??null:null;}
function fm60Own(id){try{return id!=null&&clubs[id]?owningClub(id):null;}catch{return null;}}
// jovens formados no jogo: o clube que os formou
academyPlayer=(prev=>function(s,team,...a){
  const r=prev(s,team,...a);
  try{const p=s.players[s.players.length-1];if(p&&p.academy&&p.form60==null)p.form60=parentOf?.get?.(team)??team;}catch{}
  return r;
})(academyPlayer);
function fm60Academy(p){
  if(!p?.academy)return null;
  if(p.form60!=null&&clubs[p.form60])return fm60Own(p.form60);
  const k=state.year+'|'+(state.transfers?.length??0)+'|'+(state.clubDepartures?.length??0);
  if(FM60C.ak!==k){
    FM60C.ak=k;const m=FM60C.ai=new Map();
    for(const t of state.transfers??[])if(t&&!m.has(t.player)&&clubs[t.seller])m.set(t.player,t.seller);
    for(const d of state.clubDepartures??[])if(d&&!m.has(d.player)&&clubs[d.team])m.set(d.player,d.team);
  }
  const f=FM60C.ai.get(p.id);
  if(f!=null)return fm60Own(f);
  return p.lastMove==null&&p.team>=0?fm60Own(p.team):null;
}
// épocas seguidas no clube atual (as reais antes de 2026/27 contam se nunca saiu desde então)
function fm60Stay(p,r){
  if(!(p.team>=0)||!clubs[p.team]||p.retired)return 0;
  const X=fm60Own(p.team),k=state.year+'|'+(state.playerSeasons?.length??0);
  if(FM60C.sk!==k){
    FM60C.sk=k;const m=FM60C.si=new Map();
    for(const row of state.playerSeasons??[]){if(!row)continue;let a=m.get(row.id);if(!a)m.set(row.id,a=new Map());const s=a.get(row.year)??new Set();for(const c of row.clubs??[])s.add(fm60Own(c));a.set(row.year,s);}
  }
  const rows=FM60C.si.get(p.id);
  let n=1,y=state.year-1;
  while(y>=2026&&rows?.get(y)?.has(X)){n++;y--;}
  if(y<2026&&r&&r[5]>1&&r[0]!=null&&fm60Own(r[0])===X)n+=r[5]-1;
  return n;
}
function fm60Fan(p){
  if(p.fav60d!==undefined)return p.fav60d>=0?p.fav60d:null;
  let v=-1;
  if(trHash(p.id,61)<1/3){
    const nat=countries.indexOf(p.nationality),cc=nat>=0?nat:(clubs[p.team]?.country??0);
    const top=clubs.filter(c=>!parentOf.has(c.id)&&c.country===cc).sort((a,b)=>clubBase(b)-clubBase(a)).slice(0,6);
    if(top.length)v=top[Math.floor(trHash(p.id,9)*top.length)].id;
  }
  p.fav60d=v;return v>=0?v:null;
}
function fav60Info(p){
  if(!p||!state)return null;
  const r=fm60Rec(p);
  if(r&&r[3]>=0&&clubs[r[3]])return {id:fm60Own(r[3]),why:r[4]||'f'};
  const a=fm60Academy(p);if(a!=null)return {id:a,why:'a'};
  const n=fm60Stay(p,r);if(n>=4)return {id:fm60Own(p.team),why:'l',n};
  const d=fm60Fan(p);return d!=null?{id:d,why:'d'}:null;
}
function fav60Why(f){
  return !f?'':f.why==='f'?'Formou-se no clube':f.why==='t'?'Clube da terra natal':f.why==='a'?'Formado no clube':
    f.why==='l'?'Há '+f.n+' épocas no clube':'Adepto';
}
function trFavClub(p){const f=fav60Info(p);return f?f.id:null;}
function vt55Fav(p){const f=fav60Info(p);return f?f.id:null;}
// perfil › Histórico: épocas reais e da carreira seguidas; um clube por linha (quem muda a meio da época tem duas)
function fm60HistRows(p){
  const out=[],cur=p.retired?[]:[playerSeasonRow(p)];
  const seasons=(state.playerSeasons??[]).filter(row=>row.id===p.id).concat(cur).sort((a,b)=>b.year-a.year);
  for(const row of seasons){
    const ts=row.teamStats??{},ids=(row.clubs??[]).filter(id=>clubs[id]);
    // ordem dentro da época: pela sequência das transferências desse ano (a mais recente primeiro)
    const seq=[];for(const t of state.transfers??[])if(t.player===p.id&&t.year===row.year){if(clubs[t.seller]&&!seq.includes(t.seller))seq.push(t.seller);if(clubs[t.buyer]&&!seq.includes(t.buyer))seq.push(t.buyer);}
    const order=[...seq.filter(id=>ids.includes(id)),...ids.filter(id=>!seq.includes(id))].reverse();
    let list=order.length>1?order.filter(id=>(ts[id]?.gamesPlayed??0)>0):order;
    if(!list.length)list=order.slice(0,1);
    const one=list.length===1;
    for(const id of list){
      const s=one?{gamesPlayed:row.gamesPlayed??0,goals:row.goals??0,assists:row.assists??0,minutes:row.minutes??0}:(ts[id]??{gamesPlayed:0,goals:0,assists:0,minutes:0});
      out.push({y:row.year,club:crestBadge(id,18)+' '+esc(club(id)),age:row.age,rat:stars(row.rating),j:s.gamesPlayed??0,g:s.goals??0,a:s.assists??0,m:s.minutes??0});
    }
  }
  const r=fm60Rec(p),by=Number(String(p.birth??'').slice(0,4))||null;
  for(const [y,c,jg,g,id] of r?.[9]??[])
    out.push({y,club:id>=0&&clubs[id]?crestBadge(id,18)+' '+esc(club(id)):esc(FM60.c[c]),age:by?y-by:'—',rat:'—',j:jg??'—',g:g??'—',a:'—',m:'—'});
  return out;
}
playerHistoryPage=(prev=>function(p){
  const h=prev(p);
  try{
    const i=h.indexOf('Época a época');if(i<0)return h;
    const a=h.indexOf('<tbody>',i),b=h.indexOf('</tbody>',a);if(a<0||b<0)return h;
    const R=fm60HistRows(p);
    const rows=R.map(x=>'<tr><td>'+fm60Season(x.y)+'</td><td>'+x.club+'</td><td>'+x.age+'</td><td>'+x.rat+'</td><td>'+x.j+'</td><td>'+x.g+'</td><td>'+x.a+'</td><td>'+x.m+'</td></tr>').join('');
    let out=h.slice(0,a+7)+rows+h.slice(b);
    // totais do cabeçalho com as épocas todas
    const n=new Set(R.map(x=>x.y)).size,num=k=>R.reduce((s,x)=>s+(typeof x[k]==='number'?x[k]:0),0);
    out=out.replace(/(Época a época<\/span><small>)[^<]*(<\/small>)/,'$1'+n+(n===1?' época':' épocas')+' · '+num('j')+' jogos · '+num('g')+' golos$2');
    return out;
  }catch(e){console.error(e);return h;}
})(playerHistoryPage);
function fm60Season(y){return y+'/'+String(y+1).slice(-2);}
function ppInfoPage(p){
  const r=fm60Rec(p),f=fav60Info(p),a=displayAttrs(p);
  const sec=(t,b,cls='')=>'<section class="fx-month pp-card fm60-c '+cls+'"><header><span>'+t+'</span></header>'+b+'</section>';
  const cn=(id,nm)=>(id>=0&&clubs[id]?crestBadge(id,20)+' <span>'+esc(club(id))+'</span>':'<span>'+esc(nm)+'</span>');
  const heart=f?'<div class="fm60-heart">'+crestBadge(f.id,54)+'<div><b>'+esc(club(f.id))+'</b><span class="fm60-tag">'+esc(fav60Why(f))+'</span></div></div>'+
      '<p class="muted">Aceita melhor uma proposta deste clube e custa-lhe mais sair dele.</p>'
    :'<p class="fm60-none">Não tem um clube do coração.</p><p class="muted">Escolhe para onde vai pelo contrato, pelos minutos e pela dimensão do clube.</p>';
  const birth=p.birth&&!p.simulatedAge?p.birth.split('-').reverse().join('/'):'—';
  const dl=[['Nome completo',r?.[6]||p.name],['Data de nascimento',birth+' ('+p.age+' anos)'],['Terra natal',r?.[7]||'—'],
    ['Nacionalidade',null],['Posição',roles[p.role]],['Mão',p.hand?p.hand==='Esquerda'?'Esquerda (canhoto)':'Direita (destro)':'—'],
    ['Personalidade',personality(a)]];
  const dados='<dl class="fm60-dl">'+dl.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+(v===null?natCell(p.nationality):esc(String(v)))+'</dd></div>').join('')+'</dl>';
  let form='';
  if(r&&r[8].length)form='<div class="scroll"><table class="fx-table fm60-t"><thead><tr><th>Clube</th><th>Épocas</th></tr></thead><tbody>'+
    r[8].map(([c,y1,y2,id])=>'<tr><td>'+cn(id,FM60.c[c])+'</td><td>'+fm60Season(y1)+(y2>y1?' – '+fm60Season(y2):'')+'</td></tr>').join('')+'</tbody></table></div>';
  else if(p.academy){const fc=fm60Academy(p);form=fc!=null?'<p>'+cn(fc)+'</p><p class="muted">Formado nas camadas jovens do clube.</p>':'';}
  if(!form)form='<p class="muted">Sem dados sobre a formação.</p>';
  return '<div class="fm60-grid"><div class="fm60-col">'+sec('Dados pessoais',dados)+sec('Clube do coração',heart)+'</div>'+
    '<div class="fm60-col">'+sec('Formação',form)+'</div></div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS.replace('__DATA__', DATA) + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* ===== V6.60 · perfil › Informação ===== */
#app .fm60-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:14px;margin-top:12px}
#app .fm60-col{display:flex;flex-direction:column;gap:14px;min-width:0}
#app .fm60-c{padding-bottom:12px}
#app .fm60-c>p,#app .fm60-c>.fm60-heart,#app .fm60-c>dl,#app .fm60-c>.scroll,#app .fm60-c>button{margin-left:16px;margin-right:16px}
#app .fm60-heart{display:flex;align-items:center;gap:14px;margin-top:12px}
#app .fm60-heart b{display:block;font-size:1.35rem}
#app .fm60-tag{display:inline-block;margin-top:5px;padding:2px 9px;border-radius:10px;background:rgba(255,213,110,.14);color:#ffd56e;font-size:.85rem;font-weight:700}
#app .fm60-none{font-size:1.1rem;font-weight:700;margin-top:12px}
#app .fm60-dl{margin-top:8px}
#app .fm60-dl div{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.06)}
#app .fm60-dl dt{color:#9aa3b8}
#app .fm60-dl dd{margin:0;font-weight:700;text-align:right}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(data['j']), "jogadores com dados")
