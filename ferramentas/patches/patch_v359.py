import pathlib, sys, re

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# --- nível mais baixo: formação e limiar da IA ---
once("rating=pick(39,51)", "rating=pick(22,42)", "youthrating")
once("potential:pick(72,91)", "potential:pick(40,80)", "youthpot")
once("p.rating>=clubBase(buyer)-14", "p.rating>=clubBase(buyer)*.83-12", "aibuy")
# sem nacionalidade inventada pelo país do clube (fica a do registo antigo, ou nenhuma)
once("  if(r&&!r[3])p.nationality=countries[clubs[p.team]?.country]??null;\n", "", "nonat")

once("  if(s.portugueseDivisionsBalanced===true)return;", "  s.portugueseDivisionsBalanced=true;return;", "nobalance")
once("const playerNationality=p=>confirmedNationalitiesByPlayerId[p.id]??", "const playerNationality=p=>", "natid")
# --- plantel do clube (página de clube/adversário) ---
start = html.index("    '<section class=\"panel open-panel\"><h2>Plantel</h2><div class=\"scroll\"><table class=\"squad-roster\">")
end = html.index("'</tbody></table></div></section>';\n}", start) + len("'</tbody></table></div></section>';\n}")
html = html[:start] + "    '<section class=\"panel open-panel\"><h2>Plantel</h2>'+squadTable(players,{star})+'</section>';\n}" + html[end:]
once("'<span class=\"star-name\">'+esc(star.name)+'</span>", "'<span class=\"star-name\">'+playerLink(star)+'</span>", "star")
once("<strong>'+esc(scorer.name)+'</strong>", "<strong>'+playerLink(scorer)+'</strong>", "scorer")
# --- o nosso plantel: tabela (com opção de cartões) ---
once("+squadCards()+reserveOverview()", "+(squadView==='cards'?squadViewSwitch()+squadCards():squadTableBlock())+reserveOverview()", "ourSquad")

# --- todos os nomes de jogadores clicáveis (fora do jogo ao vivo, botões e atributos) ---
SKIP_LINE = ('live', 'penaltyShots', 'openingFiveOf', 'duel-card', 'taker-card', 'so-taker', 'bench-card', 'data-sub=', 'Proposta · ', 'Empréstimo · ', 'Histórico · ', '<option', 'lvl-pill')
lines = html.split('\n')
count = 0
for i, line in enumerate(lines):
    if 'esc(p.name)' not in line or any(k in line for k in SKIP_LINE): continue
    if line.lstrip().startswith('function playerLink'): continue
    out = []; pos = 0
    for m in re.finditer(r"esc\(p\.name\)", line):
        before = line[:m.start()]
        attr = before.rfind('="') > before.rfind('"', 0, len(before) - 1) if False else False
        last_q = before.rfind("aria-label=\"")
        in_attr = last_q != -1 and '"' not in before[last_q + 12:].replace("'+", "").replace("+'", "")[:0]
        tag_open = before.rfind('<'); tag_close = before.rfind('>')
        inside_tag = tag_open > tag_close
        in_button = before.rfind('<button') > before.rfind('</button>')
        if inside_tag or in_button:
            continue
        out.append((m.start(), m.end()))
    if not out: continue
    new = line
    for s, e in reversed(out):
        new = new[:s] + "playerLink(p)" + new[e:]; count += 1
    lines[i] = new
html = '\n'.join(lines)
print("links:", count)
once("aria-label=\"Energia de '+playerLink(p)+'\"", "aria-label=\"Energia de '+esc(p.name)+'\"", "fixaria")
once("'<td><strong>'+playerLink(p)+'</strong>'+(id===captain", "'<td><strong>'+esc(p.name)+'</strong>'+(id===captain", "fixlive")
once("'<h2>'+playerLink(p)+'</h2><p>'+esc(p.nationality??'Nacionalidade por confirmar')", "'<h2>'+esc(p.name)+'</h2><p>'+natCell(p.nationality)", "fixpp")

JS = r"""
// ===== V3.59 · Plantel em tabela, potencial em estrelas e bandeiras =====
const FLAG_DEF={
  'Portugal':'<rect width="9" height="12" fill="#046a38"/><rect x="9" width="9" height="12" fill="#da291c"/><circle cx="9" cy="6" r="2.6" fill="#ffe900"/>',
  'Espanha':'<rect width="18" height="12" fill="#c60b1e"/><rect y="3" width="18" height="6" fill="#ffc400"/>',
  'Itália':'<rect width="6" height="12" fill="#009246"/><rect x="6" width="6" height="12" fill="#fff"/><rect x="12" width="6" height="12" fill="#ce2b37"/>',
  'França':'<rect width="6" height="12" fill="#0055a4"/><rect x="6" width="6" height="12" fill="#fff"/><rect x="12" width="6" height="12" fill="#ef4135"/>',
  'Inglaterra':'<rect width="18" height="12" fill="#fff"/><rect x="7.5" width="3" height="12" fill="#ce1124"/><rect y="4.5" width="18" height="3" fill="#ce1124"/>',
  'Argentina':'<rect width="18" height="12" fill="#74acdf"/><rect y="4" width="18" height="4" fill="#fff"/><circle cx="9" cy="6" r="1.4" fill="#f6b40e"/>',
  'Colômbia':'<rect width="18" height="12" fill="#ce1126"/><rect width="18" height="9" fill="#003893"/><rect width="18" height="6" fill="#fcd116"/>',
  'Brasil':'<rect width="18" height="12" fill="#009c3b"/><path d="M9 1.5 16 6 9 10.5 2 6z" fill="#ffdf00"/><circle cx="9" cy="6" r="2.4" fill="#002776"/>',
  'Suíça':'<rect width="18" height="12" fill="#d52b1e"/><rect x="7.7" y="2.5" width="2.6" height="7" fill="#fff"/><rect x="5.5" y="4.7" width="7" height="2.6" fill="#fff"/>',
  'Angola':'<rect width="18" height="6" fill="#cc092f"/><rect y="6" width="18" height="6" fill="#000"/><circle cx="9" cy="6" r="2" fill="none" stroke="#ffcb00" stroke-width="1"/>',
  'Alemanha':'<rect width="18" height="4" fill="#000"/><rect y="4" width="18" height="4" fill="#dd0000"/><rect y="8" width="18" height="4" fill="#ffce00"/>',
  'Chile':'<rect width="18" height="6" fill="#fff"/><rect y="6" width="18" height="6" fill="#d52b1e"/><rect width="6" height="6" fill="#0039a6"/><circle cx="3" cy="3" r="1.1" fill="#fff"/>',
  'México':'<rect width="6" height="12" fill="#006847"/><rect x="6" width="6" height="12" fill="#fff"/><rect x="12" width="6" height="12" fill="#ce1126"/><circle cx="9" cy="6" r="1.4" fill="#8c5a2b"/>',
  'Japão':'<rect width="18" height="12" fill="#fff"/><circle cx="9" cy="6" r="3.4" fill="#bc002d"/>',
  'Estados Unidos':'<rect width="18" height="12" fill="#b22234"/><g fill="#fff"><rect y="1.85" width="18" height=".92"/><rect y="3.7" width="18" height=".92"/><rect y="5.55" width="18" height=".92"/><rect y="7.4" width="18" height=".92"/><rect y="9.25" width="18" height=".92"/></g><rect width="8" height="6.5" fill="#3c3b6e"/>',
  'Áustria':'<rect width="18" height="12" fill="#ed2939"/><rect y="4" width="18" height="4" fill="#fff"/>',
  'Países Baixos':'<rect width="18" height="4" fill="#ae1c28"/><rect y="4" width="18" height="4" fill="#fff"/><rect y="8" width="18" height="4" fill="#21468b"/>',
  'Ucrânia':'<rect width="18" height="6" fill="#0057b7"/><rect y="6" width="18" height="6" fill="#ffd700"/>',
  'Moçambique':'<rect width="18" height="4" fill="#007168"/><rect y="4" width="18" height="4" fill="#000"/><rect y="8" width="18" height="4" fill="#fce100"/><path d="M0 0 7 6 0 12z" fill="#d21034"/>',
  'Andorra':'<rect width="6" height="12" fill="#10069f"/><rect x="6" width="6" height="12" fill="#fedd00"/><rect x="12" width="6" height="12" fill="#d50032"/>',
  'Bélgica':'<rect width="6" height="12" fill="#000"/><rect x="6" width="6" height="12" fill="#fdda24"/><rect x="12" width="6" height="12" fill="#ef3340"/>',
  'Uruguai':'<rect width="18" height="12" fill="#fff"/><g fill="#0038a8"><rect y="1.3" width="18" height="1.3"/><rect y="4" width="18" height="1.3"/><rect y="6.7" width="18" height="1.3"/><rect y="9.4" width="18" height="1.3"/></g><rect width="6.5" height="6.5" fill="#fff"/><circle cx="3.2" cy="3.2" r="1.6" fill="#fcd116"/>',
  'Venezuela':'<rect width="18" height="4" fill="#ffcc00"/><rect y="4" width="18" height="4" fill="#00247d"/><rect y="8" width="18" height="4" fill="#cf142b"/>',
  'Austrália':'<rect width="18" height="12" fill="#012169"/><circle cx="13" cy="7" r="1" fill="#fff"/><circle cx="4" cy="9" r="1.2" fill="#fff"/>',
  'Nova Zelândia':'<rect width="18" height="12" fill="#012169"/><circle cx="13" cy="5" r="1" fill="#cc142b"/><circle cx="15" cy="8" r="1" fill="#cc142b"/>'
};
function flagIcon(country){
  const def=FLAG_DEF[country];
  if(!def)return '<span class="flag flag-none" aria-hidden="true"></span>';
  return '<svg class="flag" viewBox="0 0 18 12" aria-hidden="true">'+def+'</svg>';
}
function natCell(country){return country?flagIcon(country)+' '+esc(country):'<span class="muted">—</span>';}
function potentialStars(p){
  const v=Math.max(.5,Math.min(5,Math.round((p.potential??p.rating)/5/3.4*2)/2));
  let s='';for(let i=1;i<=5;i++)s+='<i class="'+(v>=i?'on':v>=i-.5?'half':'')+'">★</i>';
  return '<span class="pp-stars" title="Potencial · '+v.toString().replace('.',',')+' de 5">'+s+'</span>';
}
function stars(v){ // nível e potencial no perfil, mesma escala das estrelas da tabela
  const n=Math.max(.5,Math.min(5,Math.round(v/5/3.4*2)/2));
  let s='';for(let i=1;i<=5;i++)s+='<i class="'+(n>=i?'on':n>=i-.5?'half':'')+'">★</i>';
  return '<span class="pp-stars" aria-label="'+n+' de 5">'+s+'</span>';
}
function squadTable(list,{star=null}={}){
  const order={GR:0,DefesaMedio:1,Avancado:2};
  const rows=[...list].filter(p=>!p.retired).sort((a,b)=>order[a.role]-order[b.role]||b.rating-a.rating||a.name.localeCompare(b.name,'pt'));
  return '<div class="scroll"><table class="squad-roster sq-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Nacionalidade</th><th>Idade</th><th>Potencial</th><th>Jogos</th><th>Golos</th><th>Contrato até</th></tr></thead><tbody>'+
    rows.map(p=>'<tr'+(p===star?' class="star"':'')+'><td>'+(p.shirt?'<b class="pc-num">'+p.shirt+'</b> ':'')+playerLink(p)+medicalBadge(p)+'</td><td>'+roles[p.role]+'</td><td>'+natCell(p.nationality)+'</td><td>'+
      (Number.isFinite(p.age)?p.age:'—')+'</td><td>'+potentialStars(p)+'</td><td>'+(p.gamesPlayed??0)+'</td><td>'+(p.goals??0)+'</td><td>'+
      (p.team===freeAgent?'Livre':p.contractEnd?p.contractEnd+'/'+String(p.contractEnd+1).slice(-2):'—')+'</td></tr>').join('')+
    '</tbody></table></div>';
}
let squadView='table';
function squadViewSwitch(){
  return '<div class="fx-switch sq-switch"><button data-squad-view="table"'+(squadView==='table'?' class="on"':'')+'>Tabela</button><button data-squad-view="cards"'+(squadView==='cards'?' class="on"':'')+'>Cartões</button></div>';
}
function squadTableBlock(){
  const list=squad().filter(p=>!p.retired&&(squadFilter==='all'||p.role===squadFilter));
  return '<section class="fx-month" id="squad-list"><header><span>Plantel</span><small>'+list.length+' jogadores · clica no nome para abrir o perfil</small></header>'+squadViewSwitch()+squadTable(list)+'</section>';
}
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-squad-view]');
  if(!b)return;
  e.preventDefault();e.stopImmediatePropagation();squadView=b.dataset.squadView;render();
},true);
// nível reescalado da base (o 20 deixa de ser comum): 19,8 -> 17
applyRealData=(function(prev){return function(p){
  const r=p.db===undefined?null:realDb.players[p.db];
  p=prev(p);
  if(!r)return p;
  const sc=v=>Math.round((v*.83+.6)*5);
  p.rating=Math.max(5,sc(r[0]));p.baseRating=p.rating;
  p.potential=Math.max(p.rating,sc(r[1]));
  if(p.role==='GR')p.directFreeHit=Math.max(15,Math.min(60,p.rating-30));
  return p;
};})(applyRealData);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.59 · Plantel em tabela ===== */
.flag{display:inline-block;width:20px;height:13px;vertical-align:-2px;border-radius:2px;box-shadow:0 0 0 1px #ffffff26}
.flag-none{background:#ffffff1a}
.sq-table td{vertical-align:middle}
.sq-table .pp-stars i{font-size:1rem}
.sq-table tr.star td:first-child .plink{font-weight:800}
.sq-switch{margin:8px 14px 0}
.fx-month .sq-table{margin-top:4px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.58", "Versão 3.59")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
