"""V5.60 · pedido do utilizador (05/12/2026, «Colocar as taças à parte como nos outros países»):
- A Coppa Italia e a Supercoppa Italiana saem da página da Serie A1 e passam a ter página própria em Taças, como as taças de
  Portugal, Espanha e França: menu Países › Itália › Taças, lista «País» da página Taças, botões «Ver competição ›» e nomes
  das provas clicáveis (`countryCups(4)`, `nationalCups` embrulhado → `it60Page`; o separador Histórico usa o mesmo de sempre). Na Serie A1 ficam o play-off e o play-out."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

def every(old, new, n, label):
    global html
    if html.count(old) != n:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes (esperadas " + str(n) + ")")
    html = html.replace(old, new)

# Itália entra nas listas de países com taças
every("[0,1,3].map(id=>option(id,countries[id],", "[0,1,3,4].map(id=>option(id,countries[id],", 2, 'cup-select')
every("const cs=[0,1,3].includes(i)?countryCups(i)", "const cs=[0,1,3,4].includes(i)?countryCups(i)", 2, 'menu')
once("if(el.id==='cupCountry'&&[0,1,3].includes(Number(el.value)))", "if(el.id==='cupCountry'&&[0,1,3,4].includes(Number(el.value)))", 'cupCountry')
once("if(el.id==='nationalCupCountry'&&[0,1,3].includes(Number(el.value)))", "if(el.id==='nationalCupCountry'&&[0,1,3,4].includes(Number(el.value)))", 'nationalCupCountry')
once("for(const i of [own,0,1,3].filter(", "for(const i of [own,0,1,3,4].filter(", 'ixCompIndex')
# a página da Serie A1 deixa de mostrar a Coppa e a Supercoppa
a = html.find("+\n      it59BracketSection('ci','Coppa Italia',")
b = html.find("'—');", a)
if a < 0 or b < 0 or html.count("it59BracketSection('ci','Coppa Italia',") != 1:
    raise SystemExit('[a1-taças] âncora não encontrada')
html = html[:a] + ";" + html[b + len("'—');"):]

JS = r"""
// ===== V5.60 · Coppa Italia e Supercoppa com página própria em Taças =====
const IT60={ci:'8 primeiros da Serie A1 no fim da 1.ª volta. Quartos num só jogo em casa do mais bem classificado; Final Four em Lodi.',
  sc:'Campeão contra o vencedor da Coppa Italia (o finalista, se for o mesmo clube), a duas mãos; a 2.ª mão em casa do campeão. Agregado; se empatar, prolongamento e penáltis.'};
countryCups=(prev=>function(country){
  if(country!==4)return prev(country);
  return ['ci','sc'].map(k=>({rule:{label:IT59_LBL[k],title:IT60[k],country:4},cup:null,intro:''}));
})(countryCups);
function it60Page(){
  const list=countryCups(4);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0].rule.label;
  const k=IT59_K[cupPick];
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,3,4].map(id=>option(id,countries[id],4)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · Itália · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const o=it59Get(k);
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Campeão · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
  const sec=k==='ci'?
    it59BracketSection('ci','Coppa Italia','Quartos '+dd('2027-01-19')+'–'+dd('2027-01-27')+' num só jogo em casa do mais bem classificado; Final Four em Lodi ('+dd('2027-03-06')+' e '+dd('2027-03-07')+').','Jogam os 8 primeiros da Serie A1 no fim da 1.ª volta. O quadro fica definido nessa altura.'):
    it59BracketSection('sc','Supercoppa Italiana','1.ª mão '+dd('2026-12-27')+' em casa do vencedor da Coppa, 2.ª mão '+dd('2027-01-03')+' em casa do campeão. Agregado; se empatar, prolongamento e penáltis.','Joga-se entre o campeão de Itália e o vencedor da Coppa Italia.');
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(IT60[k])+'</p>'+sec;
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==4||compView==='hist')return prev();
  try{return compSwitch()+it60Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.60 aplicado")
