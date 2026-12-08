"""V6.05 · Palmarés dos clubes com os títulos reais de antes do jogo (pedido do utilizador «Aplica os títulos nos clubes,
palmarés?» → «Sim, avança»).
- Antes: Clube › Palmarés só mostrava o que foi ganho desde o início da carreira.
- Agora junta, por prova, os títulos reais que já estão no Histórico das competições (Vencedor, Vice/Finalista e
  Terceiro lugar quando a fonte os tem) aos da carreira, que continuam a somar:
  · `H99_DATA` (V5.99–V6.02: ligas e taças de Portugal, Espanha, Itália, França, Alemanha, Suíça, Argentina e divisões
    abaixo); listas iguais em várias páginas (OK Liga Plata Norte/Sul, gironi da Serie A2 e da Serie B) contam uma vez,
    com o nome da prova sem a zona; títulos «X ou Y» (disputados) não contam;
  · Europa `W79_HIST` (Liga dos Campeões, WSE Cup, Trophy, Continental Cup), América `AM80_D.hist`, Mundo `MW82_D.hist`
    (Mundial de Clubes e Taça Intercontinental);
  · as outras tabelas «… antes do jogo» das páginas de Histórico das ligas e taças (Angola, Brasil, Japão, México, EUA,
    Suíça, Inglaterra…), lidas do próprio `compHistoryView`.
- Clubes ligados pelos mesmos nomes do Histórico (`h98Id`, `w79By`, `am80By`, `mw82By`); clubes que não existem no jogo
  ficam só no Histórico. Calculado uma vez por sessão (`PL605`).
- Cabeçalho da Ficha de outro clube: «Títulos» conta os reais e os da carreira (antes só os da carreira).
- Anos: as épocas da carreira em «2026/27»; os reais como estão no Histórico («1938/39», «2025»), por ordem."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.05 · Palmarés com os títulos reais de antes do jogo =====
let PL605=null;
function pl605Key(s){const m=String(s).match(/\d{4}/);return m?Number(m[0]):0;}
function pl605Year(s){return String(s??'').replace(/\s+/g,' ').trim().replace(/^\d+\.ª · /,'');}
function pl605Cell(td){
  const b=td.querySelector('[data-id]');if(b&&Number.isInteger(Number(b.dataset.id)))return Number(b.dataset.id);
  const alt=td.querySelector('img[alt^="Emblema de "]')?.getAttribute('alt')?.slice(11);
  if(alt){const id=h98Id(alt);if(id!=null)return id;}
  td.querySelectorAll('.crest-badge').forEach(x=>x.remove());
  return h98Id(td.textContent);
}
function pl605Build(){
  const M=new Map();
  const add=(id,label,pos,y)=>{
    if(id==null||!clubs[id]||!y||!label)return;
    let L=M.get(id);if(!L)M.set(id,L=new Map());
    let m=L.get(label);if(!m)L.set(label,m={w:new Set(),v:new Set(),t:new Set()});
    [m.w,m.v,m.t][pos].add(y);
  };
  // 1) histórico real das V5.99–V6.02
  const groups=new Map();
  for(const [label,D] of Object.entries(typeof H99_DATA==='object'?H99_DATA:{})){if(!D?.rows)continue;if(!groups.has(D))groups.set(D,[]);groups.get(D).push(label);}
  for(const [D,labels] of groups){
    const label=labels.length>1?labels[0].split(' · ')[0]:labels[0];
    const lg=leagues.includes(labels[0])||labels[0]===IT59_LBL.p2c||labels[0]===IT59_LBL.p3c;
    for(const r of D.rows){
      if(r.nota)continue;
      const y=pl605Year(r.y);
      (lg?['a','b','c']:['a','b']).forEach((k,pos)=>{
        if(r.j?.[k]==='ou')return;
        for(const n of r[k]??[])if(n&&!n.startsWith('~'))add(h98Id(n),label,pos,y);
      });
    }
  }
  // 2) Europa, América e Mundo
  try{for(const [key,label] of [['cl','WSE Champions League'],['cup','WSE Cup'],['tr',W79_TR],['cc',W79_CC]])
    for(const r of String(W79_HIST[key]??'').split(';').filter(Boolean).map(r=>r.split('|')))
      [r[1],r[2]].forEach((n,pos)=>{if(n&&!/^Não se jogou/.test(n))add(w79By(n),label,pos,pl605Year(r[0].replace('-','/')));});}catch(e){console.error(e);}
  try{for(const [key,label] of [['pan',AM80_PAN],['sa',AM80_SA],['cb',AM80_CB]])
    for(const r of AM80_D.hist?.[key]??[])[r[1],r[2]].forEach((n,pos)=>{if(n)add(am80By(AM80_D.nomes?.[n]??n),label,pos,pl605Year(r[0]));});}catch(e){console.error(e);}
  try{for(const r of MW82_D.hist??[])[r[2],r[3]].forEach((n,pos)=>{if(n)add(mw82By(n),r[1]===MW82?MW82:r[1],pos,pl605Year(r[0]));});}catch(e){console.error(e);}
  // 3) as outras tabelas «antes do jogo» das páginas de Histórico das ligas e taças
  const labs=leagues.map(l=>[l,'league']);
  for(const c of [0,1,2,3,4,5,6,7,10,12,13,14])try{for(const x of countryCups(c))labs.push([x.rule.label,'cup']);}catch{}
  const seen=new Set();
  for(const [label,kind] of labs){
    if(seen.has(label))continue;seen.add(label);
    let out='';try{out=compHistoryView(label,kind);}catch{continue;}
    if(!/antes do jogo/i.test(out))continue;
    const doc=new DOMParser().parseFromString(out,'text/html');
    for(const sec of doc.querySelectorAll('section')){
      const h=sec.querySelector('header span')?.textContent??'';
      if(!/antes do jogo/i.test(h)||/antes do jogo · /.test(h))continue;
      const ths=[...sec.querySelectorAll('thead th')].map(t=>t.textContent);
      const col=[ths.findIndex(t=>/1\.º|Vencedor|Campeão/.test(t)),ths.findIndex(t=>/2\.º|Finalista|Vice/.test(t)),ths.findIndex(t=>/3\.º/.test(t))];
      if(col[0]<1)continue;
      for(const tr of sec.querySelectorAll('tbody tr')){
        const td=[...tr.children];if(td.some(x=>x.colSpan>1))continue;
        const y=pl605Year(td[0]?.textContent);
        col.forEach((ci,pos)=>{if(ci>0&&td[ci])add(pl605Cell(td[ci]),label,pos,y);});
      }
    }
  }
  return M;
}
palmaresData=(prev=>function(id){
  const out=prev(id);
  try{
    PL605??=pl605Build();
    const L=PL605.get(id);if(!L)return out;
    const car=y=>typeof y==='number'?y+'/'+String(y+1).slice(-2):String(y);
    const by=new Map(out.map(m=>[m.label,{label:m.label,w:m.w.map(car),v:m.v.map(car),t:m.t.map(car)}]));
    for(const [label,m] of L){
      const o=by.get(label)??{label,w:[],v:[],t:[]};
      for(const k of ['w','v','t'])for(const y of m[k])if(!o[k].includes(y))o[k].push(y);
      by.set(label,o);
    }
    return [...by.values()].sort((a,b)=>b.w.length-a.w.length||b.v.length-a.v.length||b.t.length-a.t.length||a.label.localeCompare(b.label,'pt'));
  }catch(e){console.error(e);return out;}
})(palmaresData);
"""
once("const yrs=l=>[...new Set(l)].sort((a,b)=>a-b).map(y=>y+'/'+String(y+1).slice(-2)).join(', ');",
     "const yrs=l=>[...new Set(l.map(y=>typeof y==='number'?y+'/'+String(y+1).slice(-2):String(y)))].sort((a,b)=>pl605Key(a)-pl605Key(b)||a.localeCompare(b)).join(', ');", 'yrs')
once("<header><span>Palmarés</span><small>Desde o início da tua carreira</small></header>",
     "<header><span>Palmarés</span><small>Títulos reais de antes do jogo e da tua carreira</small></header>", 'sub')
once("if(!data.length)return '<p class=\"fx-empty\">Ainda sem títulos nem pódios desde o início da tua carreira.</p>';",
     "if(!data.length)return '<p class=\"fx-empty\">Ainda sem títulos nem pódios.</p>';", 'vazio')
once("'<div class=\"fx-tile\"><b>'+palm.length+'</b><small>'+(own?'Títulos na carreira':'Títulos registados')",
     "'<div class=\"fx-tile\"><b>'+(own?palm.length:palmaresData(id).reduce((n,m)=>n+m.w.length,0))+'</b><small>'+(own?'Títulos na carreira':'Títulos')", 'tile')
once("\n// ===== V3.1 · Menu lateral", JS +"\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.05 aplicado: palmarés dos clubes com os títulos reais de antes do jogo")
