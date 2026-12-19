"""V7.02 — a seleção no histórico do jogador e troféus em linhas (prévia aprovada `versoes/previa_selecao_historico.html`,
«Sim e quero todos os historicos de trofeus em linhas»: tudo A).

1. Títulos da seleção nos troféus dos convocados: cada prova ganha pela seleção na carreira (Mundial, Intercontinental,
   Europeu, Pan-Americano, Africano, Torneio de Montreux) passa para os troféus dos 12 convocados da prova, mesmo quem não
   jogou (A); só o campeão (A); particulares não dão troféu. Os títulos de antes do jogo não (não se sabe quem jogou).
2. Perfil › Histórico com o separador «Seleção» (entre Histórico e Troféus, só para internacionais): uma linha por prova
   (época, prova e sede, jogos, golos, nota e resultado) e uma por estágio de particulares (A), linha «Antes do jogo» com
   os números reais (V6.04) e o total pela seleção. Jogos pela lista de quem jogou (`f.p97`, V6.97); nos jogos de antes
   dessa versão conta a convocatória.
3. Troféus em linhas: o separador Troféus do jogador e o do treinador passam de cartões a uma tabela
   (Época · Troféu · Equipa), os da seleção com a bandeira e a etiqueta «Seleção».
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


# troféus do jogador em linhas
once("""  const sec='<section class="fx-month"><header><span>Troféus</span><small>'+tr.length+(tr.length===1?' conquista':' conquistas')+'</small></header>'+
    (tr.length?'<div class="pp-trophies">'+tr.map(t=>'<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t.label)+'</b><small>'+t.year+'/'+String(t.year+1).slice(-2)+' · '+esc(club(t.team))+'</small></div></div>').join('')+'</div>':
      '<p class="fx-empty">Ainda sem troféus.</p>')+'</section>';""",
     """  const sec='<section class="fx-month"><header><span>Troféus</span><small>'+tr702Head(tr)+'</small></header>'+
    tr702Table(tr.map(t=>({s:t.year,label:t.label,team:t.team,nt:t.nt})))+'</section>';""",
     'troféus do jogador')

JS = r"""
// ===== V7.02 · a seleção no histórico do jogador e troféus em linhas =====
const PH702={id:null,on:false};
function ph702Season(d){if(!Number.isFinite(d))return state.year;const x=new Date(d),y=x.getUTCFullYear();return x.getUTCMonth()>=7?y:y-1;}
function ph702D0(E){const ds=(E.fx??[]).map(f=>f.d).filter(Number.isFinite);return Number.isFinite(E.d0)?E.d0:ds.length?Math.min(...ds):NaN;}
function ph702Ro(E,id){for(const [c,ro] of Object.entries(E.ro??{}))if(c!==NT92_MHC&&(ro??[]).some(x=>x&&x.id===id))return c;return null;}
// jogou: lista de quem jogou (V6.97); antes disso conta a convocatória
function ph702Played(f,c,id){const P=f.p97?.[c];return P?(P.g===id||(P.t??[]).includes(id)||(P.r??[]).includes(id)):true;}
function ph702Count(E,c,id){
  let j=0,g=0;
  for(const f of E.fx??[]){
    if(f.A==null||(f.h!==c&&f.a!==c))continue;
    if(ph702Played(f,c,id))j++;
    for(const s of f.sc??[])if(s[0]===c&&s[1]===id)g++;
  }
  return {j,g};
}
function ph702Rows(p){
  const out=[];
  for(const E of Object.values(state.nt92?.e??{})){
    if(!E||E.pf)continue;
    const c=ph702Ro(E,p.id);if(!c)continue;
    const {j,g}=ph702Count(E,c,p.id),r=p.n97?.e?.[nt97Key(E)],d=ph702D0(E);
    let res='—';try{res=nt92Stage(nt92TT(E),c)??'—';}catch(e){}
    out.push({d,s:ph702Season(d),lab:(NT92_C[E.k]?.n??E.k)+' '+E.y,ven:E.venue??'',c,j,g,n:r&&r[0]?r[1]/r[0]:null,res,ch:!!E.ord&&E.ch===c});
  }
  // particulares: uma linha por estágio, só com jogos já feitos
  const by=new Map();
  for(const E of Object.values(state.nt24?.e??{})){
    if(!E?.pf)continue;
    const c=ph702Ro(E,p.id),f=E.fx?.[0];if(!c||!f||f.A==null)continue;
    const {j,g}=ph702Count(E,c,p.id);
    let L=by.get(E.sid);
    if(!L){const r=p.n97?.e?.[nt97Key(E)];by.set(E.sid,L={d:f.d,s:ph702Season(f.d),lab:'Particulares (estágio do '+nt24Lab(E.t)+')',ven:'',c,j:0,g:0,n:r&&r[0]?r[1]/r[0]:null,res:'—',pf:1});}
    L.j+=j;L.g+=g;L.d=Math.min(L.d,f.d);
  }
  out.push(...by.values());
  return out.sort((a,b)=>b.d-a.d);
}
function ph702Num(v){return v==null?'—':v.toFixed(1).replace('.',',');}
function ph702Mr(v){if(v==null)return '—';const k=v>=7.5?'a':v>=6.8?'b':v>=6.2?'c':'d';return '<span class="ph702-mr m'+k+'">'+ph702Num(v)+'</span>';}
function ph702Res(t){
  if(!t||t==='—')return '—';
  const k=t==='Campeão'?'r1':/^2\.º|Finalista/.test(t)?'r2':/^3\.º/.test(t)?'r3':'';
  return '<span class="ph702-r '+k+'">'+(k==='r1'?'🏆 ':'')+esc(t)+'</span>';
}
function ph702Sec(p){
  const R=ph702Rows(p),T=p.nt91??{c:0,g:0},real=Array.isArray(T.r604)?T.r604:null;
  if(!R.length&&!(T.c>0))return '';
  const cs=[...new Set(R.map(r=>r.c))],c=cs[0]??real?.[2]??'';
  const tit=R.filter(r=>r.ch).length,avg=(()=>{try{return nt97Avg(p);}catch{return null;}})();
  const rows=R.map(r=>'<tr><td>'+fm60Season(r.s)+'</td><td>'+(cs.length>1?flagIcon(r.c)+' ':'')+esc(r.lab)+(r.ven?'<small class="ph702-v">'+esc(r.ven)+'</small>':'')+'</td><td class="n">'+r.j+'</td><td class="n">'+r.g+'</td><td class="n">'+ph702Mr(r.n)+'</td><td>'+ph702Res(r.res)+'</td></tr>').join('')+
    (real?'<tr class="ph702-pre"><td>Até 2025/26</td><td>Antes do jogo</td><td class="n">'+real[0]+'</td><td class="n">'+real[1]+'</td><td class="n">—</td><td>—</td></tr>':'')+
    '<tr class="ph702-tot"><td colspan="2">Total pela seleção</td><td class="n">'+(T.c??0)+'</td><td class="n">'+(T.g??0)+'</td><td class="n">'+ph702Num(avg)+'</td><td>'+(tit?tit+(tit===1?' título':' títulos'):'—')+'</td></tr>';
  return '<section class="fx-month ph702"><header><span>'+(c?'Seleção '+esc(nt91De(c)):'Seleção')+'</span><small>'+(T.c??0)+((T.c??0)===1?' jogo':' jogos')+' · '+(T.g??0)+((T.g??0)===1?' golo':' golos')+(tit?' · '+tit+(tit===1?' título':' títulos')+' com a seleção':'')+'</small></header>'+
    '<div class="scroll"><table class="fx-table pp-table"><thead><tr><th>Época</th><th>Prova</th><th class="n">Jogos</th><th class="n">Golos</th><th class="n">Nota</th><th>Resultado</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
}
// títulos da seleção nos troféus dos convocados (só o campeão; particulares não)
playerTrophies=(prev=>function(p){
  const L=prev(p);
  try{
    for(const E of Object.values(state.nt92?.e??{})){
      if(!E||E.pf||!E.ord||!E.ch||E.ch===NT92_MHC)continue;
      if(!(E.ro?.[E.ch]??[]).some(x=>x&&x.id===p.id))continue;
      L.push({year:ph702Season(ph702D0(E)),team:-1,label:(NT92_C[E.k]?.n??E.k)+' '+E.y,nt:E.ch});
    }
    L.sort((a,b)=>b.year-a.year);
  }catch(e){console.error(e);}
  return L;
})(playerTrophies);
// troféus em linhas (jogador e treinador)
function tr702Head(L){const n=L.length,k=L.filter(t=>t.nt).length;return n+(n===1?' conquista':' conquistas')+(k?' · '+k+' com a seleção':'');}
function tr702Table(L){
  if(!L.length)return '<p class="fx-empty">Ainda sem troféus.</p>';
  return '<div class="scroll"><table class="fx-table pp-table tr702"><thead><tr><th>Época</th><th>Troféu</th><th>Equipa</th></tr></thead><tbody>'+
    L.map(t=>'<tr'+(t.nt?' class="tr702-nt"':'')+'><td>'+fm60Season(t.s)+(t.now?' <small class="tr702-now">em curso</small>':'')+'</td>'+
      '<td><span class="tr702-cup">🏆</span><b>'+esc(t.label)+'</b>'+(t.nt?'<span class="tr702-tag">Seleção</span>':'')+'</td>'+
      '<td>'+(t.nt?flagIcon(t.nt)+' '+esc(t.nt):clubs[t.team]?crestBadge(t.team,18)+' '+esc(club(t.team)):'—')+'</td></tr>').join('')+'</tbody></table></div>';
}
x48CoachTro=(prev=>function(c){
  const L=prev(c);
  try{for(const t of L)if(t.nt){const o=(c?.ntTro??[]).find(z=>z.y===t.y&&z.c===t.c&&t.label.startsWith(NT92_C[z.k]?.n??String(z.k)));if(o)t.k=o.k;}}catch(e){console.error(e);}
  return L;
})(x48CoachTro);
x48TroSec=function(c){
  const L=x48CoachTro(c).map(t=>({s:t.nt?(t.k==='mon'?t.y-1:t.y):t.y,label:t.label,team:t.team,nt:t.nt?t.c:null,now:t.now}));
  L.sort((a,b)=>b.s-a.s);
  return '<section class="fx-month x48-tro"><header><span>Troféus</span><small>'+tr702Head(L)+'</small></header>'+tr702Table(L)+'</section>';
};
// separador «Seleção» no Histórico do jogador
playerHistoryPage=(prev=>function(p){
  if(p?.id!==PH702.id){PH702.id=p?.id;PH702.on=false;}
  const h=prev(p);
  try{
    const sec=ph702Sec(p);if(!sec){PH702.on=false;return h;}
    const t=document.createElement('template');t.innerHTML=h;
    const sw=t.content.querySelector('.x628-sw');if(!sw)return h;
    const b=document.createElement('button');b.dataset.ph702='nt';b.textContent='Seleção';
    const first=sw.querySelector('[data-ph628="hist"]');if(first)first.after(b);else sw.prepend(b);
    if(PH702.on){
      sw.querySelectorAll('button').forEach(x=>{x.classList.remove('on');x.removeAttribute('aria-pressed');});
      b.classList.add('on');b.setAttribute('aria-pressed','true');
      const wrap=sw.parentElement;
      [...wrap.children].forEach(ch=>{if(ch!==sw)ch.remove();});
      wrap.insertAdjacentHTML('beforeend',sec);
    }
    const d=document.createElement('div');d.appendChild(t.content);return d.innerHTML;
  }catch(e){console.error(e);return h;}
})(playerHistoryPage);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ph702],[data-ph628]');if(!b)return;
  if(b.dataset.ph628){if(PH702.on){PH702.on=false;render();}return;}
  e.preventDefault();e.stopPropagation();PH702.on=true;render();
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

CSS = """
#app .ph702 th,#app .ph702 td,#app .tr702 th,#app .tr702 td{text-align:left}
#app .ph702 th:nth-child(1),#app .tr702 th:nth-child(1){width:120px}
#app .ph702 th:nth-child(2){width:46%}
#app .tr702 th:nth-child(2){width:52%}
#app .ph702 td.n,#app .ph702 th.n{text-align:right;padding-right:22px}
#app .tr702 td img,#app .tr702 td .crest-fallback,#app .ph702 td img{vertical-align:middle}
#app .ph702 td.n{font-weight:800}
#app .ph702 .ph702-v{color:var(--muted);margin-left:8px;font-size:.78rem}
#app .ph702 tr.ph702-pre td{color:var(--muted);font-style:italic}
#app .ph702 tr.ph702-tot td{background:#ffd56e12;font-weight:800;color:#ffd56e}
#app .ph702-r{display:inline-block;padding:1px 9px;border-radius:999px;font-size:.74rem;font-weight:800;background:#2b3346;color:#c9cfdb;white-space:nowrap}
#app .ph702-r.r1{background:#6b5200;color:#ffe9a6}
#app .ph702-r.r2{background:#3a4357;color:#dfe5f0}
#app .ph702-r.r3{background:#5a3a1a;color:#ffd9b0}
#app .ph702-mr{display:inline-block;min-width:36px;text-align:center;border-radius:5px;padding:0 5px;font-weight:800;font-size:.8rem}
#app .ph702-mr.ma{background:#1f6f43;color:#d8ffe8}
#app .ph702-mr.mb{background:#55701c;color:#f1ffd8}
#app .ph702-mr.mc{background:#8a6a00;color:#fff3c4}
#app .ph702-mr.md{background:#9a4a12;color:#ffe6d2}
#app .tr702 td{vertical-align:middle}
#app .tr702 td b{font-weight:800}
#app .tr702 .tr702-cup{margin-right:7px}
#app .tr702 .tr702-now{color:var(--muted);margin-left:4px}
#app .tr702-tag{display:inline-block;margin-left:8px;padding:0 7px;border-radius:999px;font-size:.66rem;font-weight:800;background:#ffd56e;color:#1a1200;vertical-align:1px}
#app .tr702 tr.tr702-nt td:first-child{box-shadow:inset 3px 0 0 #ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", 'CSS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
