"""V6.61 — clubes preferidos (até 3 por jogador), pedido do utilizador «e os jogadores podem ficar a gostar dos clubes por
passarem muitos anos? ou ganharem títulos muito importantes?» → «sim avança».

1. Lista `fav61List(p)`: o clube do coração da V6.60 (`fav60Info`: formação, terra natal, formado no clube, 4+ épocas
   seguidas, adepto) fica em primeiro, com o peso todo (1); até completar 3, os clubes onde o jogador
   - passou 5 ou mais épocas (seguidas ou não; equipas B contam para o clube principal), ou
   - ganhou um título grande (campeonato da 1.ª divisão do país, WSE Champions League, Pan-Americano de Clubes,
     Mundial de Clubes / Taça Intercontinental, Superliga Argentina), ou 2 títulos mais pequenos (taças, supertaças,
     outras provas europeias, divisões abaixo),
   pesam 0,65 (`FAV61_W`), ordenados por épocas + 4 × títulos grandes + 1,5 × pequenos.
   Épocas reais antes de 2026/27 (zerozero, `r[9]` do V6.60) e títulos reais nessas épocas (`PL605`, o mesmo do
   Palmarés: vencedores das tabelas «antes do jogo»; anos de um só número contam na época que acaba nesse ano ou na
   que começa) + épocas e títulos da carreira (`playerSeasons`, `titlesFor`, época atual com os títulos já decididos).
   Guardada por jogador e por semana (`FAV61`).
2. Peso nas contas (`fav61W`): pedido de salário (−15% × peso), aceitar a proposta (+12% × peso), interesse nas
   propostas pelos teus (+25/−20 × peso), vontade de ficar (+12 × peso) e de mudar (+25/−20 × peso); os textos dizem
   «passou lá N épocas / ganhou lá títulos» nos clubes que não são o do coração (na vontade de mudar, sem repetir
   o motivo quando «Está bem no …» já o diz).
3. Perfil › Informação: «Clube do coração» passa a «Clubes preferidos» (até 3, com o motivo, épocas e títulos).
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


# ---- peso de cada clube preferido nas contas ----
once("if(trFavClub(p)===owningClub(buyer)){w*=.85;n.fav=true;}",
     "{const fw=fav61W(p,buyer);if(fw>0){w*=1-.15*fw;if(fw>=1)n.fav=true;else n.fav61=fw;}}", "pedido")
once("if(n.fav)P+=.12;", "if(n.fav)P+=.12;else if(n.fav61)P+=.12*n.fav61;", "aceitar")
once("try{const fav=trFavClub(p);if(fav!=null&&owningClub(fav)===owningClub(o.suitor))add(25,'O '+club(o.suitor)+' é o clube do coração');else if(fav!=null&&owningClub(fav)===owningClub(state.team))add(-20,'Joga no clube do coração');}catch{}",
     "try{const fs=fav61Of(p,o.suitor),fc=fav61Of(p,state.team);"
     "if(fs)add(Math.round(25*fs.w),fs.w>=1?'O '+club(o.suitor)+' é o clube do coração':fav61Txt(fs,o.suitor));"
     "else if(fc)add(-Math.round(20*fc.w),fc.w>=1?'Joga no clube do coração':'Tem uma ligação forte ao clube onde joga');}catch{}",
     "interesse")
once("const fav=vt55Fav(p);if(fav!=null&&owningClub(fav)===own)add(12,'Joga no clube do coração','fav');",
     "const fav=fav61Of(p,own);if(fav)add(Math.round(12*fav.w),fav.w>=1?'Joga no clube do coração':'Tem uma ligação forte ao clube','fav');",
     "ficar")
once("const fav=vt55Fav(p);\n  if(fav!=null&&owningClub(fav)===B)add(25,vt55O(B)+' é o clube do coração');else if(!free&&fav!=null&&owningClub(fav)===cur)add(-20,'Joga no clube do coração');\n",
     "const fB=fav61Of(p,B),fC=free?null:fav61Of(p,cur);\n"
     "  if(fB)add(Math.round(25*fB.w),fB.w>=1?vt55O(B)+' é o clube do coração':fav61Txt(fB,B));"
     "else if(fC){const dup=why.some(x=>/clube do coração|ligação forte/.test(x[1]));"
     "add(-Math.round(20*fC.w),dup?'':fC.w>=1?'Joga no clube do coração':'Tem uma ligação forte ao clube onde joga');}\n",
     "mudar")

JS = r"""
// ===== V6.61 · clubes preferidos (até 3 por jogador) =====
const FAV61={k:'',m:new Map(),ps:null,tf:new Map(),real:null},FAV61_W=.65;
// título grande: campeonato da 1.ª divisão, Liga dos Campeões, Pan-Americano, Mundial de Clubes / Intercontinental
function fav61Big(label){
  if(!label)return false;
  if(label===MW82||/Intercontinental/i.test(label)||label==='WSE Champions League'||label===AM80_PAN||label==='Superliga Argentina')return true;
  let g=leagues.indexOf(label);
  if(g<0&&/^(Clausura|Apertura)\b/.test(label)){const l=leagues.filter(x=>label.includes(x)).sort((a,b)=>b.length-a.length)[0];g=l?leagues.indexOf(l):-1;}
  if(g<0)return false;
  try{return division(g)===1||[17,18,19,20,21,22].includes(g);}catch{return false;}
}
// títulos reais por clube (vencedores das tabelas «antes do jogo», os mesmos do Palmarés)
function fav61Real(){
  if(FAV61.real)return FAV61.real;
  const R=new Map();
  try{
    PL605??=pl605Build();
    for(const [id,L] of PL605)for(const [label0,m] of L)for(const ys of m.w){
      const s=String(ys),label=x48Lab(label0);let a=/^(\d{4})\s*[\/-]\s*\d{2,4}/.exec(s),y1,y2=null;
      if(a)y1=+a[1];else if((a=/^(\d{4})$/.exec(s))){y1=+a[1]-1;y2=+a[1];}else continue;
      let T=R.get(id);if(!T)R.set(id,T=[]);T.push({l:label,s,y1,y2,big:fav61Big(label)});
    }
  }catch(e){console.error(e);}
  return FAV61.real=R;
}
function fav61Key(){return state.year+'|'+(state.playerSeasons?.length??0)+'|'+(state.compHistory?.length??0)+'|'+Math.floor((state.today??0)/(7*864e5));}
// épocas da carreira: [{y, ids}] (quem mudou a meio da época conta nos clubes onde jogou)
function fav61Seasons(p){
  if(!FAV61.ps){
    const m=FAV61.ps=new Map();
    for(const row of state.playerSeasons??[]){
      if(!row)continue;let a=m.get(row.id);if(!a)m.set(row.id,a=[]);
      const ts=row.teamStats??{};let ids=(row.clubs??[]).filter(id=>clubs[id]);
      if(ids.length>1){const w=ids.filter(id=>(ts[id]?.gamesPlayed??0)>0);if(w.length)ids=w;}
      a.push({y:row.year,ids});
    }
  }
  const out=[...(FAV61.ps.get(p.id)??[])];
  if(!p.retired&&p.team>=0&&clubs[p.team]&&!out.some(s=>s.y===state.year)){
    const ids=new Set([p.team]);for(const [id,s] of Object.entries(p.teamStats??{}))if(clubs[id]&&(s?.gamesPlayed??0)>0)ids.add(Number(id));
    out.push({y:state.year,ids:[...ids]});
  }
  return out;
}
function fav61Make(p){
  const prim=fav60Info(p),r=fm60Rec(p),C=new Map();
  const get=id=>{const o=fm60Own(id);if(o==null)return null;let c=C.get(o);if(!c)C.set(o,c={id:o,ys:new Set(),t:new Map()});return c;};
  const addT=(c,l,s,big)=>{if(c&&!c.t.has(l+'|'+s))c.t.set(l+'|'+s,{l,s,big});};
  // épocas reais antes de 2026/27 e títulos ganhos nelas
  const real=new Map();
  for(const [y,ci,jg,g,id] of r?.[9]??[]){if(!(id>=0)||!clubs[id])continue;const c=get(id);if(!c)continue;c.ys.add(y);let s=real.get(id);if(!s)real.set(id,s=new Set());s.add(y);}
  if(real.size){const R=fav61Real();for(const [id,ys] of real)for(const t of R.get(id)??[])if(ys.has(t.y1)||(t.y2!=null&&ys.has(t.y2)))addT(get(id),t.l,t.s,t.big);}
  // épocas e títulos da carreira
  for(const s of fav61Seasons(p))for(const id of s.ids){
    const c=get(id);if(!c)continue;c.ys.add(s.y);
    const k=id+'|'+s.y;let T=FAV61.tf.get(k);if(!T){try{T=titlesFor(id,s.y);}catch{T=[];}FAV61.tf.set(k,T);}
    for(const l0 of T){const l=x48Lab(l0);addT(c,l,fm60Season(s.y),fav61Big(l));}
  }
  const tl=c=>{const t=c?[...c.t.values()]:[];return {t,big:t.filter(x=>x.big).length,small:t.filter(x=>!x.big).length};};
  const out=[];
  if(prim&&prim.id!=null){const c=C.get(prim.id);out.push({id:prim.id,w:1,prim:true,why:prim.why,n:prim.n,ys:c?c.ys.size:0,...tl(c)});}
  const sec=[];
  for(const c of C.values()){
    if(prim&&c.id===prim.id)continue;
    const T=tl(c),n=c.ys.size;
    if(n>=5||T.big>=1||T.small>=2)sec.push({id:c.id,w:FAV61_W,ys:n,...T,sc:n+4*T.big+1.5*T.small});
  }
  sec.sort((a,b)=>b.sc-a.sc||b.ys-a.ys||a.id-b.id);
  out.push(...sec.slice(0,3-out.length));
  return out;
}
function fav61List(p){
  if(!p||!state)return [];
  const k=fav61Key();
  if(FAV61.k!==k){FAV61.k=k;FAV61.m=new Map();FAV61.ps=null;FAV61.tf=new Map();}
  let L=FAV61.m.get(p.id);
  if(!L){try{L=fav61Make(p);}catch(e){console.error(e);const f=fav60Info(p);L=f?[{id:f.id,w:1,prim:true,why:f.why,n:f.n,ys:0,t:[],big:0,small:0}]:[];}FAV61.m.set(p.id,L);}
  return L;
}
function fav61Of(p,id){if(id==null||!clubs[id])return null;const o=fm60Own(id);return o==null?null:fav61List(p).find(x=>x.id===o)??null;}
function fav61W(p,id){return fav61Of(p,id)?.w??0;}
// motivo dos clubes que não são o do coração (nas propostas e na vontade de mudar)
function fav61Txt(f,id){
  const n=f.big+f.small,t=n?(n===1?'ganhou lá um título':'ganhou lá '+n+' títulos'):'';
  return club(id)+': '+(f.ys>=5?'passou lá '+f.ys+' épocas'+(t?' e '+t:''):t);
}
// perfil › Informação: «Clubes preferidos»
function fav61Html(p){
  const L=fav61List(p);
  if(!L.length)return '<p class="fm60-none">Não tem clubes preferidos.</p><p class="muted">Escolhe para onde vai pelo contrato, pelos minutos e pela dimensão do clube.</p>';
  const rows=L.map(f=>{
    const tags=[];
    if(f.prim)tags.push('<span class="fm60-tag">'+esc(fav60Why(f))+'</span>');
    if(f.ys>=2&&f.why!=='l')tags.push('<span class="fv61-tag">'+f.ys+' épocas</span>');
    const n=f.t.length;if(n)tags.push('<span class="fv61-tag">'+n+(n===1?' título':' títulos')+'</span>');
    const by=new Map();for(const x of [...f.t].sort((a,b)=>(b.big-a.big)||String(b.s).localeCompare(String(a.s)))){const o=by.get(x.l)??{n:0,y:[]};o.n++;o.y.push(x.s);by.set(x.l,o);}
    const tt=[...by].map(([l,o])=>'<span title="'+esc(o.y.join(', '))+'">'+esc(l)+(o.n>1?' ×'+o.n:'')+'</span>').join(' · ');
    return '<div class="fv61-row'+(f.prim?' prim':'')+'">'+crestBadge(f.id,f.prim?40:34)+'<div class="fv61-tx"><div class="fv61-l1"><b>'+esc(club(f.id))+'</b>'+
      (f.prim?'':'<em>Ligação forte</em>')+tags.join('')+'</div>'+(tt?'<small class="fv61-tt">'+tt+'</small>':'')+'</div></div>';
  }).join('');
  return '<div class="fv61-list" title="Aceita melhor uma proposta destes clubes e custa-lhe mais sair deles; o clube do coração pesa mais.">'+rows+'</div>';
}
ppInfoPage=(prev=>function(p){
  const h=prev(p);
  try{return h.replace(/<section class="fx-month pp-card fm60-c "><header><span>Clube do coração<\/span><\/header>[\s\S]*?<\/section>/,
    '<section class="fx-month pp-card fm60-c "><header><span>Clubes preferidos</span>'+(fav61List(p).length?'<small>o do coração pesa mais</small>':'')+'</header>'+fav61Html(p)+'</section>');}
  catch(e){console.error(e);return h;}
})(ppInfoPage);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* ===== V6.61 · clubes preferidos ===== */
#app .fm60-dl{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:24px}
#app .fm60-c>.fv61-list{margin:10px 16px 0;display:flex;flex-direction:column;gap:6px}
#app .fv61-row{display:flex;align-items:center;gap:12px;padding:5px 8px;border-radius:8px;background:rgba(255,255,255,.03)}
#app .fv61-row.prim{background:rgba(255,213,110,.06)}
#app .fv61-tx{min-width:0;flex:1}
#app .fv61-l1{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
#app .fv61-l1 b{font-size:1.05rem;margin-right:4px}
#app .fv61-row.prim .fv61-l1 b{font-size:1.15rem}
#app .fv61-l1 em{font-style:normal;font-size:.72rem;font-weight:700;color:#9aa3b8;text-transform:uppercase;letter-spacing:.04em}
#app .fv61-l1 .fm60-tag{margin-top:0}
#app .fv61-tag{display:inline-block;padding:2px 9px;border-radius:10px;background:rgba(255,255,255,.07);color:#c3c9d8;font-size:.82rem;font-weight:700}
#app .fv61-tt{display:block;margin-top:2px;color:#9aa3b8;font-size:.8rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
