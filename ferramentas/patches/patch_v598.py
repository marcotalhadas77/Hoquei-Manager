"""V5.98 · Histórico com os nomes do jogo (prévia aprovada `versoes/previa_historico.html`, «Aprovo, avança»; parte 1)
- Nos separadores «Histórico» de todas as provas (Ligas, Taças, Europa, América, Mundo), os vencedores reais de antes do jogo
  que estavam escritos com o nome real («Barcelona», «Trissino», «Andes Talleres»…) passam a ter o nome do clube no jogo,
  com emblema e clique para a Ficha do clube (`H98_ALIAS`, tabela feita à mão; `h98Link` corre antes do `h95Merge`, dentro
  do `frFit`). Nomes iguais aos do jogo também ficam com clique. Clubes que não existem no jogo ficam só com o nome.
  Ficam de fora de propósito: «Novara» (o antigo Hockey Novara não é a Azzurra Novara), «Phoenix Club» e outros clubes
  do Japão, Brasil, Angola, EUA que não existem no jogo.
- Voltam, por anos, os campeões da Suíça (desde 1924/25, `SW74_D.champs`) e de Inglaterra (desde 1973/74,
  `EN98_CH`, Wikipédia «England Roller Hockey»): na V5.96 tinham saído por estarem em tabelas «Clube · Títulos».
- Correção (erro desde a V4.93): o tratamento dos botões dos jogos particulares (`[data-fr]`) apanhava também as caixas com
  barra própria que o `frFit` marca com `data-fr="1"` e parava o clique — nomes de clubes e jogadores dentro de tabelas
  encolhidas não abriam a Ficha/perfil. Agora ignora `data-fr="1"`."""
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
// ===== V5.98 · Histórico com os nomes do jogo (emblema + clique) =====
const H98_ALIAS={
  'Barcelona':'FC Barcelona','Oliveirense':'UD Oliveirense','Trissino':'Hockey Trissino','Vic':'CP Vic','Liceo':'HC Liceo',
  'Bassano':'Hockey Bassano','Follonica':'Follonica Hockey','Igualada':'Igualada HC','Seregno':'Seregno Hockey',
  'Monza':'HRC Monza','HC Monza':'HRC Monza','Noia':'CE Noia','Giovinazzo':'AFP Giovinazzo','Vilanova':'CP Vilanova',
  'Voltregà':'CP Voltregà','Lleida':'CE Lleida','Calafell':'CP Calafell','Sarzana':'Hockey Sarzana','Viareggio':'CGC Viareggio',
  'CV Vilafranca':'CP Vilafranca','Breganze':'Hockey Breganze','Vendrell':'CE Vendrell','Mataró':'CH Mataró','CL Lloret':'CH Lloret',
  'Valdagno':'HC Valdagno','Paço de Arcos':'CD Paço de Arcos','Gulpilhares':'ACD Gulpilhares','Tordera':'CP Tordera',
  'Thiene':'Hockey Thiene','Cerdanyola':'Cerdanyola CH','Sesimbra':'GD Sesimbra','SL Lichtstad':'SG Lichtstad/Calenberg',
  'Lichtstad':'SG Lichtstad/Calenberg','Sanjoanense':'AD Sanjoanense','Andes Talleres':'A. Talleres',
  'Club Atlético Huracán':'Huracan','Concepción Patín Club':'CPC','Reus':'Reus Deportiu','Amatori Vercelli':'Amatori Vercelli',
  'Amatori Lodi':'Amatori Lodi','Herne Bay United':'Herne Bay United',"King's Lynn":'King´s Lynn RHC','Middlesbrough':'Middlesbrough RHC',
  'Grimsby':'Grimsby RHC','Unión Vecinal Trinidad':'UVT','M L. Murialdo Guaymallén':'Murialdo','Centro Valenciano':'Valenciano',
  'CA Unión Villa Krause':'Unión','C C Ciudad de Buenos Aires':'Ciudad','P Club Petroleros YPF':'Petroleros','Sport Club do Recife':'Sport',
  'Olimpia PC Trinidad':'Olimpia','Unión Estudiantil':'Estudiantil','Club Atlético Palmira':'Palmira','Unión Social San Juan':'Social'
};
let H98_ID=null;
function h98Id(n){
  if(!H98_ID){
    H98_ID=new Map();const dup=new Set();
    clubs.forEach(c=>{const k=c.name;if(H98_ID.has(k))dup.add(k);else H98_ID.set(k,c.id);});
    dup.forEach(k=>H98_ID.delete(k));
  }
  const t=String(n??'').replace(/\s+/g,' ').trim();if(!t)return null;
  const id=H98_ID.get(H98_ALIAS[t]??t);return id??null;
}
function h98Link(){
  if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary||compView!=='hist'||!H95_TABS.has(tab))return;
  const c=document.querySelector('#app .app-content');if(!c||c.dataset.h98)return;
  c.dataset.h98='1';
  for(const td of c.querySelectorAll('section.fx-month table.fx-table tbody td')){
    if(td.querySelector('.plink,button,a,[data-act]'))continue;
    const id=h98Id(td.textContent);if(id==null)continue;
    td.innerHTML=crestBadge(id,22)+' <button type="button" class="plink" data-act="club" data-id="'+id+'">'+esc(club(id))+'</button>';
  }
}
frFit=(prev=>function(...a){try{h98Link();}catch(e){console.error(e);}return prev.apply(this,a);})(frFit);
// campeões da Suíça e de Inglaterra por anos (saíram na V5.96 por estarem em tabelas de títulos por clube)
const EN98_CH=[['1973/74','Wolverhampton'],['1974/75','Wolverhampton'],['1975/76','Folkestone'],['1976/77',''],['1977/78','Wolverhampton'],
  ['1978/79','Middlesbrough'],['1979/80','Middlesbrough'],['1980/81','Southsea'],['1981/82','Southsea'],['1982/83','Southsea'],['1983/84','Southsea'],
  ['1984/85','Southsea'],['1985/86','Southsea'],['1986/87','Southsea'],['1987/88','Southsea'],['1988/89','Southsea'],['1989/90','Southsea'],
  ['1990/91','Southsea'],['1991/92','Southsea'],['1992/93','Herne Bay United'],['1993/94','Herne Bay United'],['1994/95','Herne Bay United'],
  ['1995/96','Herne Bay United'],['1996/97','Herne Bay United'],['1997/98','Herne Bay United'],['1998/99','Halifax'],['1999/00','Herne Bay United'],
  ['2000/01','Herne Bay United'],['2001/02','Herne Bay United'],['2002/03','Herne Bay United'],['2003/04','Herne Bay United'],
  ['2004/05','Bury St. Edmunds'],['2005/06','Herne Bay United'],['2006/07','Herne Bay United'],['2007/08','Herne Bay United'],
  ['2008/09','Herne Bay United'],['2009/10','Herne Bay United'],['2010/11','Middlesbrough'],['2011/12','Grimsby'],['2012/13','Middlesbrough'],
  ['2013/14','Grimsby'],['2014/15','Grimsby'],['2015/16',"King's Lynn"],['2016/17',"King's Lynn"],['2017/18',"King's Lynn"],
  ['2018/19',"King's Lynn"],['2019/20',"King's Lynn"],['2020/21',null],['2021/22',"King's Lynn"],['2022/23',"King's Lynn"],
  ['2023/24',"King's Lynn"],['2024/25',"King's Lynn"],['2025/26',"King's Lynn"]];
function h98Champs(src,rows){
  return '<section class="fx-month"><header><span>Campeões antes do jogo</span><small>'+esc(src)+'</small></header>'+
    '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Época</th><th>🏆 Campeão</th></tr></thead><tbody>'+
    rows.map(([y,n])=>n?'<tr><td>'+esc(y)+'</td><td>'+esc(n)+'</td></tr>':'<tr><td>'+esc(y)+'</td><td colspan="2" class="muted">'+(n===null?'Época anulada (pandemia)':'Sem campeão')+'</td></tr>').join('')+
    '</tbody></table></div></section>';
}
compHistoryView=(prev=>function(label,kind){
  let out=prev(label,kind);
  try{
    if(label===leagues[SW74_HNL]){
      out=out.replace(/<section class="fx-month"><header><span>Campeões antes do jogo<\/span>[\s\S]*?<\/table><\/div><\/section>/,'');
      out+=h98Champs('Federação suíça e Wikipédia · campeonato desde 1924/25',[...SW74_D.champs].sort((a,b)=>b[0]-a[0]).map(([y,n])=>[(y-1)+'/'+String(y).slice(-2),n]));
    }else if(label===leagues[EN66_PL]){
      out=out.replace(/<section class="fx-month"><header><span>Títulos antes do jogo<\/span>[\s\S]*?<\/table><\/div><\/section>/,'');
      out+=h98Champs('England Roller Hockey e Wikipédia · desde 1973/74',[...EN98_CH].reverse());
    }
  }catch(e){console.error(e);}
  return out;
})(compHistoryView);
"""
once("const t=e.target.closest?.('[data-train-view],[data-fr]');", "const t=e.target.closest?.('[data-train-view],[data-fr]:not([data-fr=\"1\"])');", 'fr-click')
once("\n// ===== V3.1 · Menu lateral", JS +"\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.98 aplicado: histórico com os nomes do jogo e campeões da Suíça e de Inglaterra por anos")
