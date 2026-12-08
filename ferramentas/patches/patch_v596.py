"""V5.96 · Histórico igual em todas as provas (pedido do utilizador com imagem do Histórico do Campeonato do Mundo)
- Provas das seleções: o Histórico fica só com a tabela das edições, a toda a largura, como nas provas de clubes
  (sai a tabela «Títulos» ao lado).
- Todas as competições: saem as tabelas de títulos do Histórico («Títulos», «Títulos antes do jogo»…; no v595 somavam os
  títulos do jogo).
- Europa, América e Mundo iguais aos campeonatos e taças (pedido «quero as provas todas iguais aos campeonatos e taças»): sai a fila de
  botões das provas por cima (escolhem-se no menu de cima), o cabeçalho da prova aparece também no Histórico
  («Europa · Histórico»), «Taça · Época» passa a «Europa/América/Mundo · Época»; seleções com o continente no cabeçalho
  («Seleções · Mundo · Edição 2030»)."""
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
// ===== V5.96 · Histórico igual em todas as provas: uma só tabela, sem tabelas de títulos =====
nt95Hist=function(k){
  const car=Object.values(state.nt92?.e??{}).filter(E=>E.k===k&&E.ch).sort((a,b)=>b.y-a.y);
  const H=(NT92_H[k]??[]).map(x=>x.split('|')).reverse(),n=car.length+H.length;
  return '<section class="fx-month"><header><span>Histórico · '+esc(NT92_C[k].n)+'</span><small>'+n+' edições</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Ano</th><th>Sede</th><th>🏆 Campeão</th><th>🥈 2.º</th><th>🥉 3.º</th></tr></thead><tbody>'+
    car.map(E=>'<tr><td><b>'+E.y+'</b></td><td>'+esc(E.venue)+'</td><td>'+nt92Tm(E.ord[0])+'</td><td>'+nt92Tm(E.ord[1])+'</td><td>'+nt92Tm(E.ord[2])+'</td></tr>').join('')+
    H.map(x=>'<tr><td>'+x[0]+'</td><td>'+esc(x[1])+'</td><td>'+nt92Hc(x[2])+'</td><td>'+nt92Hc(x[3])+'</td><td>'+nt92Hc(x[4])+'</td></tr>').join('')+
    (n?'':'<tr><td colspan="5" class="muted">Sem edições.</td></tr>')+'</tbody></table></div></section>';
};
h95Merge=(prev=>function(){
  prev.apply(this,arguments);
  if(!state||compView!=='hist'||!H95_TABS.has(tab))return;
  const c=document.querySelector('#app .app-content');if(!c)return;
  for(const s of [...c.querySelectorAll('section.fx-month')]){
    if(s.parentElement.closest('section.fx-month'))continue;
    if(/^Títulos/i.test((s.querySelector(':scope>header>span')?.textContent??'').trim()))s.remove();
  }
})(h95Merge);
// Europa, América e Mundo iguais aos campeonatos e taças: sem a fila de botões das provas (escolhem-se no menu de cima),
// cabeçalho da prova também no Histórico, «Europa · Época …» em vez de «Taça · Época …»; seleções com o continente
const U96_CONT={'Europa-WSE':'Europa','América-CPRS':'América','World':'Mundo'};
const U96_NT={wm:'Mundo',ic:'Mundo',eu:'Europa',mon:'Europa',pan:'América',afr:'África'};
function u96Fix(){
  if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary)return;
  const c=document.querySelector('#app .app-content');if(!c||c.dataset.u96)return;
  c.dataset.u96='1';
  if(tab==='Seleções'){
    const k=c.querySelector(':scope>.comp-hero .fx-kicker');const nk=NT92V.k&&NT92_C[NT92V.k]?NT92V.k:null;
    if(k&&nk&&/^Seleções/.test(k.textContent)){const y=(k.textContent.match(/Edição (\d{4})/)??[])[1];k.textContent='Seleções · '+U96_NT[nk]+' · '+(compView==='hist'?'Histórico':y?'Edição '+y:'');}
    return;
  }
  const cont=U96_CONT[tab];if(!cont)return;
  const bar=c.querySelector(':scope>.fx-round-bar');
  const name=(bar?.querySelector('.fx-switch .on')?.textContent??'').trim()||(tab==='World'?MW82:'');
  if(bar)bar.remove();
  const cs=c.querySelector(':scope>.comp-switch');
  if(compView==='hist'&&cs&&!c.querySelector(':scope>.comp-hero')&&name){
    try{cs.insertAdjacentHTML('afterend',compHero(name,cont+' · Histórico',''));}catch(e){console.error(e);}
  }
  const k=c.querySelector(':scope>.comp-hero .fx-kicker');
  if(k&&/^Taça · /.test(k.textContent))k.textContent=k.textContent.replace(/^Taça · /,cont+' · ');
}
frFit=(prev=>function(...a){try{u96Fix();}catch(e){console.error(e);}return prev.apply(this,a);})(frFit);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.96 aplicado: histórico só com a tabela das edições em todas as provas")
