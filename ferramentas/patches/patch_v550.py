"""V5.50 · Números dos jogadores anunciados ao jeito do FM (pedido do utilizador com imagem do FM24; prévia aprovada em
versoes/previa_numeros.html). Ao enviar a numeração (ou quando ela fecha sem ter sido enviada) chega a mensagem da
assessoria de imprensa com o artigo «X anunciou os números dos jogadores»: camisolas com a cor do clube e o número
(guarda-redes a dourado), nome e situação — Inalterado / Mudou do n.º X / Reforço / Subiu da equipa B / Da formação,
comparando com os números do início da época (`state.nb50`, guardados na mudança de época, no primeiro dia ou ao abrir a
Numeração). A mensagem «Número para X» mostra a camisola do jogador.
Correção: «Amanhã é o último dia para escolher a numeração» e «Numeração fechada…» já não aparecem depois de enviada."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

# o aviso da véspera só aparece se a numeração ainda não foi enviada
once("  if(state.numbersNewsYear!==state.year&&state.today>=d-DAY&&state.today<=d){",
     "  if(state.numbersNewsYear!==state.year&&state.numbersConfirmed!==state.year&&state.today>=d-DAY&&state.today<=d){",
     "aviso-vespera")
# ao fechar: sem a notícia «Numeração fechada…»; se não foi enviada, sai o anúncio com os números
once("  pushNews({kind:'club',mine:true,team:state.team,text:'Numeração fechada para a época '+state.year+'/'+String(state.year+1).slice(-2)+'. Os outros clubes também já escolheram os números dos seus jogadores.'});",
     "  if(state.coachProfileDone&&state.numbersConfirmed!==state.year)try{nb46Announce();}catch(e){console.error(e);}",
     "fecho-anuncio")

JS = r"""
// ===== V5.50 · Números anunciados com camisolas =====
newsKinds.nb50=['Assessoria de imprensa','✎'];
function nb50Snap(){
  const m={};for(const t of reserveTeams(state.team))for(const p of squad(t))if(!p.retired)m[p.id]=[p.shirt??null,t];
  state.nb50={y:state.year,team:state.team,m};
}
function nb50Ensure(){
  if(!state?.coachProfileDone)return;
  try{if(typeof unemp==='function'&&unemp())return;}catch{}
  if(!state.nb50||state.nb50.y!==state.year||state.nb50.team!==state.team)nb50Snap();
}
advanceSeason=(prev=>function(...a){const r=prev(...a);try{if(state?.coachProfileDone)nb50Snap();}catch(e){console.error(e);}return r;})(advanceSeason);
moodDay=(prev=>function(day){try{nb50Ensure();}catch(e){console.error(e);}prev(day);})(moodDay);
numbersPage=(prev=>function(...a){try{nb50Ensure();}catch(e){console.error(e);}return prev(...a);})(numbersPage);
function nb50St(p){
  const e=state.nb50&&state.nb50.y===state.year&&state.nb50.team===state.team?state.nb50.m[p.id]:undefined;
  if(!e)return p.academy?['sub','Da formação']:['novo','Reforço'];
  if(e[1]!==state.team&&p.team===state.team)return ['sub','Subiu da equipa B'];
  if(e[0]!=null&&p.shirt!=null&&e[0]!==p.shirt)return ['mud','Mudou do n.º '+e[0]];
  return ['','Inalterado'];
}
function nb50Kit(n,gk,team){
  let c='#c8102e';try{c=crestTint(team).club||c;}catch{}
  return '<svg class="nb-kit" viewBox="0 0 200 200" aria-hidden="true"><path d="M70 22 L52 30 L18 58 L36 92 L54 82 L54 182 L146 182 L146 82 L164 92 L182 58 L148 30 L130 22 Q100 48 70 22Z" fill="'+(gk?'#ffd56e':c)+'" stroke="#fff" stroke-width="6"/>'+
    '<path d="M70 22 Q100 48 130 22 L124 20 Q100 40 76 20Z" fill="#fff"/><text x="100" y="112" fill="'+(gk?'#1a1200':'#fff')+'">'+esc(String(n??'—'))+'</text></svg>';
}
function nb50Row(id,shirt,gk,cls,label,team){
  const p=state.players[id];if(!p)return '';
  return '<div class="nb-pl">'+nb50Kit(shirt,gk,team)+'<div><b>'+playerLink(p)+'</b><small'+(cls?' class="'+cls+'"':'')+'>'+esc(label)+'</small></div></div>';
}
nb46Announce=function(){
  if(state.nb46ann===state.year)return;state.nb46ann=state.year;
  const list=squad(state.team).filter(p=>!p.retired&&p.shirt).sort((a,b)=>a.shirt-b.shirt);
  const T=of41Cap(of41Art(state.team)),ep=state.year+'/'+String(state.year+1).slice(-2);
  let outlet='Jornal da Pista';try{outlet=AP_OUT[state.year%AP_OUT.length]??outlet;}catch{}
  let coach='o treinador';try{const c=userCoach();if(c)coach=coachName(c);}catch{}
  const L=list.map(p=>{const [cls,lab]=nb50St(p);return [p.id,p.shirt,p.role==='GR'?1:0,cls,lab];});
  pushNews({kind:'nb50',mine:true,team:state.team,b40:'',subj:T+' anunciou os números dos jogadores para a época '+ep,
    nb50:{t:state.team,ep,outlet,coach,L},
    text:T+' anunciou os números dos jogadores para a época '+ep+'. Queria reencaminhar o seguinte artigo para seu conhecimento:'});
};
function nb50Html(n){
  const d=n.nb50;
  return '<article class="ap-art nb-art"><span class="ap-src">'+esc(d.outlet)+'</span><h4>'+esc(club(d.t))+' anunciou os números dos jogadores</h4>'+
    '<p>O treinador '+jrDo(d.t)+', '+esc(d.coach)+', revelou a numeração do plantel para a época '+esc(d.ep)+'.</p>'+
    '<div class="nb-grid">'+d.L.map(([id,sh,gk,cls,lab])=>nb50Row(id,sh,gk,cls,lab,d.t)).join('')+'</div></article>';
}
function nb50New(n){
  const p=state.players[n.pid];if(!p)return '';
  const open=p.numberLock!==state.year;
  return '<div class="nb-grid nb-one">'+nb50Row(p.id,p.shirt,p.role==='GR',open?'novo':'',open?'Reforço · número provisório':'Número escolhido',p.team)+'</div>';
}
ibCard=(prev=>function(n){
  try{if(n?.nb50)return nb50Html(n);if(n?.nb46==='new')return nb50New(n)+prev(n);}catch(e){console.error(e);}
  return prev(n);
})(ibCard);
"""

CSS = """
.nb-art>p{margin:0 0 12px;line-height:1.5}
.nb-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:22px}
.nb-grid.nb-one{margin-top:10px;max-width:420px;grid-template-columns:1fr}
.nb-pl{display:flex;align-items:center;gap:12px;padding:8px 4px;border-bottom:1px solid #ffffff12}
.nb-kit{width:40px;height:40px;flex:none}
.nb-kit text{font:900 64px Archivo,system-ui,sans-serif;text-anchor:middle;dominant-baseline:central}
.nb-pl b{display:block;font-weight:800;color:#fff}
.nb-pl small{font-size:.85rem;color:#8f9bb0}
.nb-pl small.mud{color:#ffd56e}
.nb-pl small.novo{color:#5fd38a}
.nb-pl small.sub{color:#7fb2ff}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v550-js")
once("</style>\n</head>", CSS + "</style>\n</head>", "v550-css")
OUT.write_text(html, encoding="utf-8")
