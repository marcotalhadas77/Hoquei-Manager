"""V3.85 · Instalações de formação (0–100, mostradas por palavras) em todos os clubes, no separador Pavilhão principal.
Quanto melhores, maior o potencial dos jovens que saem da formação. Apostar na formação (pedido à direção) melhora-as."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# o pedido «Apostar na formação» melhora as instalações (em vez de um reforço só para uma época)
once("state.ix.youthBoost=(state.ix.youthBoost??0)+1;fx.board=4;fx.fans=2;fx.cost=cost;fx.note='Mais apoio à formação: os jovens da próxima época vão ter mais potencial';",
     "{const before=youthFacility(state.team),after=youthFacilityRaise(state.team,4+Math.floor(Math.random()*5));fx.board=4;fx.fans=2;fx.cost=cost;fx.note='Instalações de formação melhoradas: '+facilityWord(before).toLowerCase()+' → '+facilityWord(after).toLowerCase()+'. Os jovens que saírem da formação vão ter mais potencial.';}", "formacao")

JS = r"""
// ===== V3.85 · Instalações de formação =====
function facilityBase(id,s=state){
  // orçamento inicial do clube (base de dados) + reputação: grandes clubes com instalações de topo, divisões baixas fracas
  let bud=0;try{const a=s?.finances?.[id];const ys=Object.keys(a?.years??{}).map(Number).sort((x,y)=>x-y);bud=(ys.length?a.years[ys[0]]?.opening:null)??a?.balance??0;}catch{}
  const b=Math.max(8000,bud),rep=clubBase(clubs[id])??70,noise=((id*37)%9)-4;
  return Math.max(5,Math.min(95,Math.round(8+40*Math.log10(b/8000)+(rep-75)*.4+noise)));
}
function youthFacility(team){
  if(!state)return 50;
  const id=owningClub(team),f=state.youthFac??={};
  if(f[id]==null)f[id]=facilityBase(id);
  return f[id];
}
function youthFacilityRaise(team,d){const id=owningClub(team),v=Math.min(100,youthFacility(id)+d);state.youthFac[id]=v;return v;}
function facilityWord(v){return v>=92?'De topo':v>=82?'Excelentes':v>=70?'Muito boas':v>=58?'Boas':v>=45?'Razoáveis':v>=32?'Medíocres':v>=18?'Más':'Péssimas';}
function facilityTone(v){return v>=70?'g':v>=45?'y':'r';}
// jovens da formação: potencial conforme as instalações do clube
academyPlayer=(prev=>function(s,team,role,names){
  prev(s,team,role,names);
  const p=s.players[s.players.length-1];if(!p?.academy)return;
  let fac=50;try{const id=owningClub(team);s.youthFac??={};if(s.youthFac[id]==null)s.youthFac[id]=facilityBase(id,s);fac=s.youthFac[id];}catch{}
  const d=(fac-50)*.36;
  p.potential=Math.max(25,Math.min(97,Math.round((p.potential??60)+d+(Math.random()-.5)*6)));
  p.rating=Math.max(15,Math.min(60,Math.round(p.rating+(fac-50)*.07)));
})(academyPlayer);
// Pavilhão principal: mostra as instalações
clubTabsPage=(prev=>function(id,own,extra={}){
  const html=prev(id,own,extra);
  if(!/<span>Pavilhão principal<\/span><\/header>/.test(html))return html;
  const v=youthFacility(id),w=facilityWord(v),me=owningClub(id)===owningClub(state.team);
  const seats=me?(state.ix?.works?.seats??0):0;
  const rows=[['Instalações de treino e formação','<span class="fac '+facilityTone(v)+'">'+w+'</span>'],
    ['Jovens que saem da formação',v>=82?'Muitos com potencial de estrela':v>=58?'Bons jovens, alguns com grande potencial':v>=32?'Poucos jovens com grande potencial':'Raramente sai um jovem de qualidade']];
  if(me)rows.push(['Obras pedidas à direção',(state.ix?.works?.count??0)?state.ix.works.count+' · +'+seats+' lugares':'Nenhuma']);
  if(me)rows.push(['Como melhorar','Pede à direção para apostar na formação (Visão do clube › Direção)']);
  const sec='<section class="fx-month ck-one"><header><span>Instalações</span><small>Estão dentro do pavilhão principal</small></header>'+clubRows(rows)+'</section>';
  return html.replace(/(<section class="fx-month ck-one"><header><span>Pavilhão principal<\/span><\/header>[\s\S]*?<\/section>)/,'$1'+sec);
})(clubTabsPage);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.85 ===== */
.fac{font-weight:800}.fac.g{color:#7be0a0}.fac.y{color:#ffd56e}.fac.r{color:#ff8f8f}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
