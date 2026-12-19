"""Editor de equipamentos (à parte do jogo), feito a partir da prévia aprovada em 18/12/2026.

Junta num só ficheiro HTML: os dados dos clubes e seleções tirados do jogo (versoes/editor_dados.json, feito com
ferramentas/editor/extrair_dados.js), o three.js do motor 3D, os bonecos do jogador e do guarda-redes (base/3d/modelos.json)
e o boneco 3D pintado por zonas (ferramentas/editor/ed3d.js).

O editor grava sozinho no navegador (localStorage) e «Exportar» cria equipamentos.json, que depois entra no jogo.

Uso:  python ferramentas/editor/fazer_editor.py            -> versoes/Editor_equipamentos.html + versoes/Editor de equipamentos.exe
                                                            (ícone editor.ico, lançador EditorEquipamentos.cs como o do jogo)
                                                            + o .exe copiado para o Ambiente de Trabalho
      --sem-exe  só o HTML;  --sem-copia  não copia para o Ambiente de Trabalho
"""
import json, os, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
LIB = open(os.path.join(RAIZ, 'ferramentas', 'motor3d', 'bibliotecas.js'), encoding='utf-8').read()
_M = json.load(open(os.path.join(RAIZ, 'base', '3d', 'modelos.json'), encoding='utf-8'))
MODS = 'window.MXB=' + json.dumps({'jogador': _M['MXB']['jogador'], 'gk': _M['MXB']['gk']}) + ';'
ED3D = open(os.path.join(AQUI, 'ed3d.js'), encoding='utf-8').read()
D = json.load(open(os.path.join(RAIZ, 'versoes', 'editor_dados.json'), encoding='utf-8'))
OUT = os.path.join(RAIZ, 'versoes', 'Editor_equipamentos.html')
VERSAO = open(os.path.join(RAIZ, 'VERSAO'), encoding='utf-8').read().strip()

CL = [{'t': 'cl', 'n': c['n'], 'co': c['co'], 'g': c['g'], 'lg': c['lg'], 'dv': c['dv'], 'par': c['par'], 'crest': c['crest'],
       'img': c['img'], 'kit': c['kit'], 'rgb': c['rgb'], 'pv': c['pv']} for c in D['clubs']]
NT = [{'t': 'nt', 'n': o['n'], 'crest': o['flag'], 'img': o['img'], 'col': o['col'],
       'kit': {'p': 's', 'a': o['col'][0], 'b': o['col'][1], 's': None} if o['col'] else None} for o in D['nt']]
for s in (LIB, ED3D):
    assert '</script' not in s

HTML = r'''<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8"><title>Editor de equipamentos · Hoquei Manager</title><style>
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:#0b0f17;color:#e8ecf3;font-family:Archivo,system-ui,sans-serif;font-size:13px;line-height:1.45;overflow:hidden}
.wrap{max-width:1880px;margin:0 auto;padding:12px 18px;height:100%;display:flex;flex-direction:column;gap:10px}
.top{display:flex;align-items:center;gap:14px;background:linear-gradient(90deg,#16203a,#0e121b 70%);border:1px solid #ffffff1c;border-radius:12px;padding:9px 16px}
.logo{font-weight:900;letter-spacing:.06em;line-height:1}.logo small{display:block;background:#ffd56e;color:#1a1200;font-size:.62rem;padding:1px 6px;margin-top:2px;letter-spacing:.2em}
.top .t{font-weight:900;text-transform:uppercase;letter-spacing:.05em;display:flex;gap:8px;align-items:center}
.top .t:before{content:"";width:9px;height:9px;border-radius:50%;background:#ffd56e}
.top .help{color:#aab3c5;font-size:.85rem;max-width:760px;line-height:1.35}.top .help b{color:#ffd56e}
.top .sp{flex:1}
.top .st{color:#8a93a6;font-size:.8rem;text-align:right;white-space:nowrap}.top .st b{color:#ffd56e}
.btn{background:#1b2333;border:1px solid #ffffff26;color:#e8ecf3;border-radius:8px;padding:7px 13px;font:inherit;font-weight:700;cursor:pointer}
.btn:hover{border-color:#ffd56e88}.btn.gold{background:#ffd56e;color:#1a1200;border-color:#ffd56e}.btn[disabled]{opacity:.4;cursor:default}
.grid{display:grid;grid-template-columns:300px minmax(0,1fr) 450px;gap:12px;flex:1;min-height:0}
.card{background:#121826;border:1px solid #ffffff22;border-radius:12px;overflow:hidden;display:flex;flex-direction:column;min-height:0}
.card>header{display:flex;justify-content:space-between;align-items:center;padding:9px 14px;border-bottom:1px solid #ffffff14;gap:10px}
.card>header b{text-transform:uppercase;letter-spacing:.05em;display:flex;gap:8px;align-items:center;font-size:.85rem}
.card>header b:before{content:"";width:8px;height:8px;border-radius:50%;background:#ffd56e}
.card>header small{color:#8a93a6}
.flt{display:grid;grid-template-columns:1fr;gap:6px;padding:10px 12px;border-bottom:1px solid #ffffff10}
.flt select,.flt input{background:#0b0f17;border:1px solid #ffffff24;border-radius:7px;color:#e8ecf3;padding:6px 8px;font:inherit;width:100%}
.list{overflow:auto;flex:1}
.gh{position:sticky;top:0;background:#0f1522;color:#ffd56e;font-size:.72rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;padding:5px 12px;border-bottom:1px solid #ffffff10;z-index:1}
.cl{display:grid;grid-template-columns:30px 1fr auto;gap:10px;align-items:center;padding:6px 12px;border-bottom:1px solid #ffffff0a;cursor:pointer}
.cl:hover{background:#ffffff08}.cl.on{background:#ffd56e1a;box-shadow:inset 3px 0 0 #ffd56e}
.cl img{width:30px;height:30px;object-fit:contain}
.cl .ph{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;font-size:.62rem;font-weight:900;color:#fff;border:2px solid #ffffff55}
.cl b{font-weight:700;line-height:1.2}.cl b small{display:block;font-weight:500;color:#8a93a6;font-size:.75rem}
.chip{font-size:.68rem;font-weight:800;letter-spacing:.04em;padding:2px 7px;border-radius:999px;text-transform:uppercase;white-space:nowrap}
.chip.a{background:#ffffff14;color:#aab3c5}.chip.m{background:#ffd56e;color:#1a1200}.chip.b{background:#2b3a5a;color:#cfe0ff}
.cnt{padding:8px 12px;color:#8a93a6;border-top:1px solid #ffffff10;font-size:.85rem}
.cnt a{color:#aab3c5}.cnt a.on{color:#ffd56e;font-weight:700}
.mid{display:grid;grid-template-rows:auto 1fr;gap:12px;min-height:0}
.hero{display:flex;align-items:center;gap:14px;background:linear-gradient(90deg,var(--c1,#5a0d0d),#141a28 75%);border:1px solid #ffffff22;border-radius:12px;padding:10px 16px}
.hero img{width:50px;height:50px;object-fit:contain}
.hero h3{margin:0;font-size:1.3rem;text-transform:uppercase}
.hero .k{font-size:.78rem;color:#ffd56e;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.hero .sp{flex:1}
.pills{display:flex;gap:4px;background:#0006;border-radius:999px;padding:3px}
.pills button{background:none;border:0;color:#cfd5e1;padding:5px 14px;border-radius:999px;font:inherit;font-weight:700;cursor:pointer}
.pills button.on{background:#ffd56e;color:#1a1200}
.views{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.6fr);gap:12px;min-height:0}
.real{display:flex;align-items:center;justify-content:center;padding:14px;flex:1;background:radial-gradient(circle,#ffffff10,transparent 70%);min-height:0}
.real img{max-width:100%;max-height:100%;object-fit:contain}
.real .none{color:#8a93a6;text-align:center}
.game{flex:1;display:flex;align-items:center;justify-content:center;padding:6px;background:radial-gradient(ellipse at center,#1d2740,#0f1420 70%);min-height:0;position:relative}
.game canvas{position:absolute;inset:0}
.note{padding:7px 14px;color:#8a93a6;font-size:.8rem;border-top:1px solid #ffffff10}
.note b{color:#ffd56e;font-weight:700}
.ctl{overflow:auto;flex:1;padding:4px 0}
.sec{padding:9px 14px;border-bottom:1px solid #ffffff0e}
.sec h4{margin:0 0 7px;font-size:.78rem;letter-spacing:.1em;text-transform:uppercase;color:#aab3c5}
.sec.info{background:#2b3a5a55;color:#cfe0ff;font-size:.85rem}.sec.info b{color:#fff}
.row{display:grid;grid-template-columns:96px 1fr;gap:8px;align-items:center;margin:5px 0}
.row>span{color:#cfd5e1}
.seg{display:flex;flex-wrap:wrap;gap:4px}
.seg button{background:#0b0f17;border:1px solid #ffffff24;color:#cfd5e1;border-radius:7px;padding:3px 8px;font:inherit;font-size:.85rem;cursor:pointer}
.seg button.on{background:#ffd56e;color:#1a1200;border-color:#ffd56e;font-weight:800}
.col{display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.col input[type=color]{width:34px;height:26px;border:1px solid #ffffff30;border-radius:6px;background:none;padding:0;cursor:pointer}
.sw{width:20px;height:20px;border-radius:5px;border:1px solid #ffffff40;cursor:pointer}
.sw.clip{outline:2px dashed #ffd56e;outline-offset:2px}
.cp{width:22px;height:22px;padding:0;border-radius:5px;border:1px solid #ffffff30;background:#ffffff10;color:#e8ecf3;font-size:13px;line-height:1;cursor:pointer}
.cp:hover{border-color:#ffd56e;color:#ffd56e}
.clipbar{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.clipbar>span:first-child{font-weight:700}.clipbar button{margin-left:auto;background:none;border:0;color:#9aa3b2;cursor:pointer;font-size:14px}
.sw:hover{outline:2px solid #ffd56e}
.off{color:#8a93a6;font-size:.8rem}
.chk{display:flex;align-items:center;gap:6px;cursor:pointer;color:#cfd5e1}
.foot{display:flex;gap:6px;flex-wrap:wrap;padding:10px 14px;border-top:1px solid #ffffff14;background:#0f1420}
@media(max-width:1500px){.grid{grid-template-columns:250px minmax(0,1fr) 400px}.top .help{font-size:.76rem}.views{grid-template-columns:minmax(0,.65fr) minmax(0,1.6fr)}.hero h3{font-size:1.1rem}}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#ffd56e;color:#1a1200;font-weight:800;padding:10px 18px;border-radius:10px;box-shadow:0 8px 30px #0008;display:none;max-width:760px;text-align:center;z-index:9}
</style></head><body><div class="wrap">
<div class="top"><div class="logo">HOQUEI<small>MANAGER</small></div><div class="t">Editor de equipamentos</div>
<div class="help">Escolhe o país e a divisão, depois o clube. Tudo o que mudas fica <b>gravado sozinho</b> neste computador. Quando acabares, carrega em <b>Exportar</b> e manda-me o ficheiro <b>equipamentos.json</b>.</div>
<div class="sp"></div><div class="st" id="st"></div>
<button class="btn" id="imp">Importar…</button><button class="btn gold" id="exp">Exportar</button></div>
<div class="grid">
 <section class="card"><header><b id="lTit">Clubes</b><small id="nAcert"></small></header>
  <div class="flt"><select id="pais"></select><select id="liga"></select><input id="q" placeholder="Procurar em todos os países…"></div>
  <div class="list" id="list"></div><div class="cnt">Mostrar: <a href="#" id="fAll" class="on">todos</a> · <a href="#" id="fAuto">só automáticos</a> · <a href="#" id="fMine">só acertados</a></div></section>
 <section class="mid">
  <div class="hero" id="hero"></div>
  <div class="views">
   <section class="card"><header><b>Camisola verdadeira</b><small id="realK">base/camisolas</small></header><div class="real" id="real"></div></section>
   <section class="card"><header><b>No jogo</b><span style="display:flex;gap:8px;align-items:center"><small>Frente · Costas · arrasta para rodar</small><button class="btn" id="spin" style="padding:3px 10px">Rodar</button></span></header><div class="game" id="game"></div>
    <div class="note">É o <b>boneco 3D do jogo</b>, pintado como fica nos lances: muda com cada escolha. Arrasta para o rodar.</div></section>
  </div>
 </section>
 <section class="card"><header><b>Escolhas</b><small id="kitTab">Principal</small></header><div class="ctl" id="ctl"></div>
  <div class="foot"><button class="btn" id="auto">Tirar da camisola</button><button class="btn gold" id="next">Seguinte ›</button></div></section>
</div></div><div class="toast" id="toast"></div><input type="file" id="file" accept=".json,application/json" hidden>
<script>__LIB__</script><script>__MODS__</script>
<script>
const CL=__DATA__,COUNTRIES=__CO__,VERSAO='__VERSAO__';
const W='#ffffff',K='#111111',LS='hm-editor-equipamentos-v1';
const hx=h=>{const v=parseInt(String(h||'#888888').slice(1),16);return [v>>16&255,v>>8&255,v&255];};
const toHex=a=>'#'+a.map(v=>Math.round(Math.max(0,Math.min(255,v))).toString(16).padStart(2,'0')).join('');
const lum=h=>{const [r,g,b]=hx(h);return (.2126*r+.7152*g+.0722*b)/255;};
const ink=h=>lum(h)>.6?'#141414':'#ffffff';
const dist=(p,q)=>{const A=hx(p),B=hx(q);return Math.hypot(A[0]-B[0],A[1]-B[1],A[2]-B[2]);};
const K_=c=>c.t+':'+c.n;const BY={};for(const c of CL)BY[K_(c)]=c;
const PARENT=c=>c&&c.t==='cl'&&c.par?BY['cl:'+c.par]||null:null;
const esc=s=>String(s??'').replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));
const fold=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
// ---------- equipamento automático (o que o jogo tira hoje da camisola ou do emblema) ----------
function kitData(c){if(c.kit)return c.kit;const p=PARENT(c);if(p&&p.kit)return p.kit;const rgb=c.rgb||(p&&p.rgb);return {p:'s',a:rgb?toHex(rgb):'#7a8496',b:null,s:null};}
function autoKit(c){const k=kitData(c),a=k.a,b=k.b&&k.b!==a?k.b:ink(a);
 const d=k.p==='v'?'riscas':k.p==='h'?'listas':'lisa';
 const main={d,a,b,mangas:k.s&&dist(k.s,a)>90?k.s:null,gola:{c:null,f:'redonda',w:'media'},ombros:{n:0,modo:'ombro',c:W},punho:null,faixa:{dir:'d',w:'media'},rw:'med',lg:'fina',mp:'meio',inv:0,
  pe:{n:0,c:['#f2c200','#1b3f9c','#ffffff'],w:'media',f:'volta'},cor:null,lado:{n:0,c:'#ffffff',w:'media'},gd:{dir:'v',onde:'meio',w:'media'},nf:'nao',nomeS:'simples',nomeC:null,num:ink(a),nome:null,numC:null,costas:'igual',numS:'simples',numZ:'medio',cx:{f:'nao',r:'quadrada',c:d==='lisa'?'#ffffff':(lum(b)>lum(a)?b:a)},
  cal:{c:lum(a)>.6?K:a,risca:{n:0,c:W},bainha:null,num:false,numC:null,emb:true},mei:{c:a,cano:null,riscas:{n:0,c:W}},joe:null};
 const alt=JSON.parse(JSON.stringify(main));alt.d='lisa';alt.a=lum(a)>.6?'#1b2a5a':W;alt.b=a;alt.mangas=null;alt.num=ink(alt.a);alt.cal.c=alt.a;alt.mei.c=alt.a;alt.gola.c=a;
 return {m:main,alt,gk:{cam:lum(a)>.55?'#1d6b3a':'#f2b21b',cal:K,can:lum(a)>.55?'#1d6b3a':'#f2b21b',num:K,numS:'simples',numC:null,nomeS:'simples',nomeC:null}};}
const AUTO={};const autoOf=key=>AUTO[key]||(AUTO[key]=autoKit(BY[key]));
// junta o que falta (gravações antigas ou importadas) ao modelo completo
function fill(t,s){if(s==null||typeof s!=='object'||Array.isArray(s))return s===undefined?t:s;const o=Array.isArray(t)?t.slice():{...t};for(const k of Object.keys(s))o[k]=t&&typeof t[k]==='object'&&t[k]!==null&&!Array.isArray(t[k])?fill(t[k],s[k]):s[k];return o;}
// ---------- gravado ----------
let SAVED={},FIRST=false;
try{const r=localStorage.getItem(LS);if(r)SAVED=JSON.parse(r).kits||{};else FIRST=true;}catch{FIRST=true;}
let lastSave=null,saveT=null;
function persist(){clearTimeout(saveT);saveT=setTimeout(()=>{try{localStorage.setItem(LS,JSON.stringify({versao:1,gravado:Date.now(),kits:SAVED}));lastSave=new Date();status();}catch(e){toast('Não foi possível gravar neste computador: usa «Exportar» para não perder o trabalho.');}},250);}
const isB=c=>Boolean(c&&c.t==='cl'&&c.par);
// estado de cada um: m = acertado por ti, b = igual ao clube principal (equipas B), a = automático
function stOf(key){const s=SAVED[key],c=BY[key];if(s&&!s.same)return 'm';if(isB(c))return 'b';return 'a';}
function kitOf(key){const s=SAVED[key],c=BY[key];
 if(s&&!s.same){const A=autoOf(key);return {m:fill(A.m,s.m),alt:fill(A.alt,s.alt),gk:fill(A.gk,s.gk)};}
 if(isB(c)&&PARENT(c))return kitOf('cl:'+c.par);
 return autoOf(key);}
// exemplos já acertados na prévia (só na primeira vez que o editor abre neste computador)
if(FIRST){const put=(key,f)=>{if(!BY[key])return;const k=JSON.parse(JSON.stringify(autoOf(key)));f(k);SAVED[key]=k;};
 put('cl:Benfica',b=>{Object.assign(b.m,{d:'lisa',a:'#d10d0d',b:'#ffffff',mangas:null,num:'#ffffff'});b.m.gola={c:'#ffffff',f:'redonda',w:'media'};b.m.ombros={n:3,modo:'ombro',c:'#ffffff'};
  b.m.cal={c:'#ffffff',risca:{n:0,c:'#d10d0d'},bainha:'#d10d0d',num:true,numC:null,emb:true};b.m.mei={c:'#d10d0d',cano:'#ffffff',riscas:{n:0,c:'#ffffff'}};});
 put('cl:Sporting',sp=>{Object.assign(sp.m,{num:'#111111',nome:'#111111',numS:'duplo',numC:'#ffffff',numZ:'grande'});sp.m.cx={f:'tudo',r:'quadrada',c:'#ffffff'};});
 put('cl:OC Barcelos',o=>{o.m.pe.n=2;o.m.pe.c=['#f2c200','#1b3f9c','#ffffff'];});
 put('cl:Juventude Pacense',j=>{Object.assign(j.m,{d:'meio',mp:'esq',rw:'est'});});
 put('nt:Portugal',p=>{Object.assign(p.m,{d:'lisa',a:'#c8102e',b:'#046a38',mangas:null,num:'#ffe900'});p.m.gola={c:'#046a38',f:'redonda',w:'media'};p.m.punho='#046a38';p.m.ombros={n:1,modo:'ombro',c:'#046a38'};
  p.m.cal={c:'#046a38',risca:{n:1,c:'#c8102e'},bainha:null,num:false,numC:null,emb:true};p.m.mei={c:'#c8102e',cano:'#046a38',riscas:{n:0,c:'#ffffff'}};
  Object.assign(p.alt,{d:'lisa',a:'#ffffff',b:'#c8102e',num:'#c8102e'});p.alt.gola={c:'#c8102e',f:'redonda',w:'media'};p.alt.cal={c:'#ffffff',risca:{n:1,c:'#c8102e'},bainha:null,num:false,numC:null,emb:true};p.alt.mei={c:'#ffffff',cano:'#c8102e',riscas:{n:0,c:'#ffffff'}};});
 persist();}
// ---------- lista ----------
let cur='cl:Benfica',tab='m',flt='all',pais='0',liga='all';const C_=()=>BY[cur];
const $=id=>document.getElementById(id);
function groupsOf(co){const M=new Map();for(const c of CL)if(c.t==='cl'&&String(c.co)===co)if(!M.has(c.g))M.set(c.g,{g:c.g,lg:c.lg,dv:c.dv??9});return [...M.values()].sort((a,b)=>a.dv-b.dv||a.lg.localeCompare(b.lg,'pt'));}
function filters(){$('pais').innerHTML=COUNTRIES.map((n,i)=>`<option value="${i}"${pais===String(i)?' selected':''}>${esc(n)}</option>`).join('')+`<option value="nt"${pais==='nt'?' selected':''}>Seleções</option>`;
 if(pais==='nt'){$('liga').innerHTML='<option value="all">Todas as seleções (21)</option>';$('liga').disabled=true;return;}
 $('liga').disabled=false;const G=groupsOf(pais);$('liga').innerHTML=`<option value="all"${liga==='all'?' selected':''}>Todas as divisões</option>`+G.map(x=>`<option value="${x.g}"${liga===String(x.g)?' selected':''}>${esc(x.lg)}</option>`).join('');}
function shown(){const q=fold($('q').value.trim());
 let L=q?CL.filter(c=>fold(c.n).includes(q)):pais==='nt'?CL.filter(c=>c.t==='nt'):CL.filter(c=>c.t==='cl'&&String(c.co)===pais&&(liga==='all'||String(c.g)===liga));
 if(flt==='auto')L=L.filter(c=>stOf(K_(c))!=='m');else if(flt==='mine')L=L.filter(c=>stOf(K_(c))==='m');
 if(!q&&pais!=='nt'){const G=groupsOf(pais),ord=new Map(G.map((x,i)=>[x.g,i]));L=L.slice().sort((a,b)=>(ord.get(a.g)-ord.get(b.g))||(isB(a)-isB(b))||a.n.localeCompare(b.n,'pt'));}
 return L;}
function badge(c){if(c.crest)return `<img src="${c.crest}" alt=""${c.t==='nt'?' style="height:20px;border-radius:2px"':''}>`;
 const a=kitData(c).a;return `<span class="ph" style="background:${a};color:${ink(a)}">${esc(c.n.split(/\s+/).filter(w=>w.length>2||/^[A-Z]{2}$/.test(w)).map(w=>w[0]).join('').slice(0,3).toUpperCase())}</span>`;}
const CHIP={m:['m','Acertado por ti'],b:['b','Igual ao principal'],a:['a','Automático']};
function list(){const L=shown(),q=$('q').value.trim();let h='',lastG=null;
 for(const c of L){if(!q&&pais!=='nt'&&liga==='all'&&c.g!==lastG){lastG=c.g;h+=`<div class="gh">${esc(c.lg)}</div>`;}
  const st=stOf(K_(c)),[cc,lab]=CHIP[st];
  h+=`<div class="cl${K_(c)===cur?' on':''}" data-c="${esc(K_(c))}">${badge(c)}<b>${esc(c.n)}${q?`<small>${c.t==='nt'?'Seleção':esc(COUNTRIES[c.co]+' · '+c.lg)}</small>`:isB(c)?`<small>Equipa B do ${esc(c.par)}</small>`:''}</b><span class="chip ${cc}">${lab}</span></div>`;}
 $('list').innerHTML=h||'<p class="off" style="padding:12px">Nenhum clube com esse nome.</p>';
 const all=q?L:shown().length?(pais==='nt'?CL.filter(c=>c.t==='nt'):CL.filter(c=>c.t==='cl'&&String(c.co)===pais&&(liga==='all'||String(c.g)===liga))):[];
 $('nAcert').textContent=all.filter(c=>stOf(K_(c))==='m').length+' de '+all.length+' acertados';$('lTit').textContent=pais==='nt'&&!q?'Seleções':'Clubes';
 for(const id of ['fAll','fAuto','fMine'])$(id).classList.toggle('on',{fAll:'all',fAuto:'auto',fMine:'mine'}[id]===flt);
 const on=$('list').querySelector('.on');if(on&&list.scroll){on.scrollIntoView({block:'nearest'});list.scroll=false;}}
function status(){const n=Object.keys(SAVED).filter(k=>!SAVED[k].same&&BY[k]).length,cl=CL.filter(c=>c.t==='cl').length,nt=CL.length-cl;
 $('st').innerHTML=`<b>${n}</b> acertados · ${cl} clubes e ${nt} seleções<br>${lastSave?'Gravado às '+lastSave.toLocaleTimeString('pt-PT',{hour:'2-digit',minute:'2-digit'}):'Grava sozinho'}`;}
function hero(){const c=C_(),k=kitOf(cur),p=PARENT(c);
 $('hero').style.setProperty('--c1',(k.m.cor||(Array.isArray(c.rgb)?'#'+c.rgb.map(v=>(v|0).toString(16).padStart(2,'0')).join(''):(c.t==='nt'&&c.col&&c.col[0])||k.m.a))+'99');
 const kick=c.t==='nt'?'Seleção nacional':esc(COUNTRIES[c.co]+' · '+c.lg)+(p?' · Equipa B do '+esc(p.n):'');
 $('hero').innerHTML=`${c.crest?`<img src="${c.crest}" alt=""${c.t==='nt'?' style="width:60px;height:40px;border-radius:3px"':''}>`:badge(c)}<div><div class="k">${kick}</div><h3>${esc(c.n)}</h3><small style="color:#cfd5e1">${c.t==='nt'?'Camisola em base/camisolas/selecoes':esc(c.pv||'')}</small></div><div class="sp"></div>
 <div class="pills">${[['m','Principal'],['alt','Alternativo'],['gk','Guarda-redes']].map(([v,l])=>`<button data-tab="${v}" class="${tab===v?'on':''}">${l}</button>`).join('')}</div>`;
 const img=c.img||(p&&p.img);
 $('real').innerHTML=img?`<img src="${img}" alt="">`:`<div class="none">Sem imagem da camisola.<br>O jogo usa as cores ${c.t==='nt'?'da bandeira':'do emblema'}.</div>`;
 $('realK').textContent=c.img?'base/camisolas':p&&p.img?'do '+p.n:'';
 $('auto').textContent=isB(c)?'Igual ao clube principal':c.t==='nt'?'Cores da seleção':c.img||(p&&p.img)?'Tirar da camisola':'Cores do emblema';}
const NSZ={pequeno:.85,medio:1,grande:1.3};
function draw(){$('kitTab').textContent={m:'Equipamento principal',alt:'Equipamento alternativo',gk:'Guarda-redes'}[tab];E3.apply();}
__ED3D__
// ---------- escolhas ----------
const SEG=(path,opts,def)=>`<div class="seg">${opts.map(([v,l])=>`<button data-set="${path}" data-v="${v}" class="${String(get(path)??def)===String(v)?'on':''}">${l}</button>`).join('')}</div>`;
function sw(){const c=C_(),k=kitData(c);return [...new Set([k.a,k.b,k.s,...(c.col||[]),'#ffffff','#111111'].filter(Boolean))];}
// copiar e colar cores: ⧉ copia a cor dessa linha; o quadrado com contorno dourado (em todas as linhas) cola-a
let CLIP=localStorage.getItem('hm-editor-cor')||null;
const COL=(path,none,lbl)=>{const v=get(path);lbl=lbl||'igual à camisola';return `<div class="col"><button class="cp" data-copy="${path}" title="Copiar esta cor">⧉</button>${CLIP?`<span class="sw clip" data-set="${path}" data-v="${CLIP}" style="background:${CLIP}" title="Colar a cor copiada (${CLIP})"></span>`:''}${none?`<button class="sw" data-set="${path}" data-v="" title="${lbl}" style="background:repeating-linear-gradient(45deg,#333 0 4px,#555 4px 8px)"></button>`:''}<input type="color" data-col="${path}" value="${v||'#888888'}">${sw().map(h=>`<span class="sw" data-set="${path}" data-v="${h}" style="background:${h}" title="Cor do clube"></span>`).join('')}${none&&!v?`<span class="off">${lbl}</span>`:''}</div>`;};
function part(o){return tab==='alt'?o.alt:tab==='gk'?o.gk:o.m;}
function get(p){return p.split('.').reduce((o,k)=>o==null?o:o[k],part(kitOf(cur)));}
// mexer num automático (ou numa equipa B igual à principal) passa-o a acertado por ti, a partir do que está a ver
function set(p,v){if(stOf(cur)!=='m')SAVED[cur]=JSON.parse(JSON.stringify(kitOf(cur)));else SAVED[cur]=kitOf(cur);
 const ks=p.split('.'),last=ks.pop();const o=ks.reduce((o,k)=>o[k]??(o[k]={}),part(SAVED[cur]));o[last]=v;persist();}
function ctl(){let h='';const c=C_(),st=stOf(cur),p=PARENT(c);
 if(CLIP)h+=`<div class="sec clipbar"><span>Cor copiada</span><span class="sw" style="background:${CLIP};cursor:default"></span><b>${CLIP}</b><span class="off">cola-a no quadrado com contorno dourado</span><button data-clipx title="Deixar de mostrar a cor copiada">✕</button></div>`;
 if(st==='b')h+=`<div class="sec info">Esta equipa B usa o equipamento do <b>${esc(p?p.n:'clube principal')}</b> (só o emblema é o dela). Se mudares alguma coisa aqui, passa a ter equipamento próprio.</div>`;
 if(tab==='gk'){h+=`<div class="sec"><h4>Guarda-redes</h4><div class="row"><span>Camisola</span>${COL('cam')}</div><div class="row"><span>Calções</span>${COL('cal')}</div><div class="row"><span>Caneleiras</span>${COL('can')}</div><div class="row"><span>Número e nome</span>${COL('num')}</div>
  <div class="row"><span>Contorno do número</span>${SEG('numS',[['sem','Sem'],['simples','Simples'],['duplo','Duplo']],'simples')}</div>${(get('numS')||'simples')!=='sem'?`<div class="row"><span>Cor do contorno do número</span>${COL('numC',1,'automático')}</div>`:''}
  <div class="row"><span>Contorno do nome</span>${SEG('nomeS',[['sem','Sem'],['simples','Simples'],['duplo','Duplo']],'simples')}</div>${(get('nomeS')||'simples')!=='sem'?`<div class="row"><span>Cor do contorno do nome</span>${COL('nomeC',1,'automático')}</div>`:''}</div>
  <div class="sec off">O guarda-redes não usa meias à vista: tem as caneleiras. As luvas são pretas. A cor tem de ser diferente das camisolas das duas equipas.</div>`;}
 else{const k=part(kitOf(cur));
 if(tab==='m')h+=`<div class="sec"><h4>${c.t==='nt'?'Cor da seleção no jogo':'Cor do clube no jogo'}</h4><div class="row"><span>Cor principal</span>${COL('cor',1,'automática')}</div><div class="off" style="margin-top:4px">É a cor da faixa de cima das páginas do jogo. Automática = a que o jogo tira da camisola ou do emblema. Vês como fica na faixa por cima do boneco.</div></div>`;
 h+=`<div class="sec"><h4>Camisola</h4><div class="row"><span>Desenho</span>${SEG('d',[['lisa','Lisa'],['riscas','Riscas verticais'],['meio','1 risca vertical'],['meio2','2 riscas verticais'],['linv','Linhas verticais'],['listas','Listas horizontais'],['linh','Linhas horizontais'],['linx','Linhas cruzadas'],['metade','Metade e metade'],['degrade','Degradê'],['faixa1','1 faixa diagonal'],['faixa2','2 faixas diagonais']])}</div>
  <div class="row"><span>Cor principal</span>${COL('a')}</div>${k.d!=='lisa'?`<div class="row"><span>${k.d.startsWith('lin')?'Cor das linhas':(k.d==='meio'||k.d==='meio2')?(k.d==='meio2'?'Cor das riscas':'Cor da risca'):'2.ª cor'}</span>${COL('b')}</div>`:''}
  ${k.d==='riscas'||k.d==='listas'?`<div class="row"><span>Largura</span>${SEG('rw',[['est','Estreitas'],['med','Médias'],['lar','Largas']])}</div>`:''}${k.d==='degrade'?`<div class="row"><span>Sentido</span>${SEG('gd.dir',[['v','De cima para baixo'],['h','Da esquerda para a direita']],'v')}</div>${(get('gd.dir')||'v')==='v'?`<div class="row"><span>Onde muda</span>${SEG('gd.onde',[['cima','Mais acima'],['meio','Ao meio'],['baixo','Mais abaixo']],'meio')}</div>`:''}<div class="row"><span>Passagem</span>${SEG('gd.w',[['curta','Curta'],['media','Média'],['longa','Longa']],'media')}</div>`:''}${k.d==='riscas'||k.d==='listas'||k.d==='metade'||k.d==='degrade'?`<div class="row"><span>Ordem</span>${SEG('inv',[[0,'Normal'],[1,'Invertida']])}</div>`:''}${(k.d==='meio'||k.d==='meio2')?`<div class="row"><span>Onde</span>${SEG('mp',[['meio','Ao meio'],['esq','À esquerda'],['dir','À direita'],['dois','Dos dois lados']])}</div><div class="row"><span>Largura</span>${SEG('rw',[['est','Estreita'],['med','Média'],['lar','Larga']])}</div>`:''}${k.d.startsWith('lin')?`<div class="row"><span>Espaço entre linhas</span>${SEG('rw',[['est','Juntas'],['med','Normal'],['lar','Afastadas']])}</div><div class="row"><span>Grossura</span>${SEG('lg',[['fina','Finas'],['grossa','Grossas']])}</div>`:''}
  ${k.d==='faixa1'||k.d==='faixa2'?`<div class="row"><span>Faixa</span>${SEG('faixa.dir',[['d','Do ombro direito'],['e','Do ombro esquerdo']])}</div><div class="row"><span>Largura</span>${SEG('faixa.w',[['fina','Fina'],['media','Média'],['larga','Larga']])}</div>`:''}
  <div class="row"><span>Mangas</span>${COL('mangas',1)}</div>
  <div class="row"><span>Riscas de lado</span>${SEG('lado.n',[[0,'Nenhuma'],[1,'1'],[2,'2'],[3,'3']],0)}</div>${(get('lado.n')||0)>0?`<div class="row"><span>Cor das riscas de lado</span>${COL('lado.c')}</div><div class="row"><span>Largura</span>${SEG('lado.w',[['fina','Finas'],['media','Médias'],['larga','Largas']],'media')}</div>`:''}</div>
 <div class="sec"><h4>Faixas no peito</h4><div class="row"><span>Quantas</span>${SEG('pe.n',[[0,'Nenhuma'],[1,'1'],[2,'2'],[3,'3']])}</div>${[0,1,2].filter(i=>i<k.pe.n).map(i=>`<div class="row"><span>Cor da ${i+1}.ª faixa</span>${COL('pe.c.'+i)}</div>`).join('')}${k.pe.n?`<div class="row"><span>Largura</span>${SEG('pe.w',[['fina','Fina'],['media','Média'],['larga','Larga']])}</div><div class="row"><span>Onde</span>${SEG('pe.f',[['volta','À frente e atrás'],['frente','Só à frente']])}</div>`:''}</div>
 <div class="sec"><h4>Costas e número</h4><div class="row"><span>Costas</span>${k.d==='lisa'?'<span class="off">A camisola é lisa: as costas são iguais.</span>':SEG('costas',[['igual','Com o desenho'],['lisa','Lisas']])}</div>
  <div class="row"><span>Número à frente</span>${SEG('nf',[['nao','Não'],['esq','À esquerda'],['meio','Ao meio']],'nao')}</div>
  <div class="row"><span>Tamanho do número nas costas</span>${SEG('numZ',[['pequeno','Pequeno'],['medio','Médio'],['grande','Grande']])}</div>
  <div class="row"><span>Cor do número</span>${COL('num')}</div>
  <div class="row"><span>Contorno do número</span>${SEG('numS',[['sem','Sem'],['simples','Simples'],['duplo','Duplo']],'simples')}</div>${k.numS!=='sem'?`<div class="row"><span>Cor do contorno do número</span>${COL('numC',1,'automático')}</div>`:''}
  <div class="row"><span>Cor do nome</span>${COL('nome',1,'igual ao número')}</div>
  <div class="row"><span>Contorno do nome</span>${SEG('nomeS',[['sem','Sem'],['simples','Simples'],['duplo','Duplo']],'simples')}</div>${(k.nomeS||'simples')!=='sem'?`<div class="row"><span>Cor do contorno do nome</span>${COL('nomeC',1,'automático')}</div>`:''}
  <div class="row"><span>Caixa</span>${SEG('cx.f',[['nao','Sem caixa'],['num','Só o número'],['tudo','Nome e número']])}</div>${k.cx.f!=='nao'?`<div class="row"><span>Forma</span>${SEG('cx.r',[['quadrada','Quadrada'],['redonda','Arredondada']])}</div><div class="row"><span>Cor da caixa</span>${COL('cx.c')}</div>`:''}</div>
 <div class="sec"><h4>Gola</h4><div class="row"><span>Largura</span>${SEG('gola.w',[['fina','Fina'],['media','Média'],['larga','Larga']])}</div><div class="row"><span>Cor</span>${COL('gola.c',1)}</div></div>
 <div class="sec"><h4>Riscas nas mangas</h4><div class="row"><span>Quantas</span>${SEG('ombros.n',[[0,'Nenhuma'],[1,'1'],[2,'2'],[3,'3']])}</div>
  ${k.ombros.n?`<div class="row"><span>Onde</span>${SEG('ombros.modo',[['ombro','Por cima do ombro'],['volta','À volta da manga']])}</div><div class="row"><span>Grossura</span>${SEG('ombros.w',[['fina','Fina'],['media','Média'],['grossa','Grossa']],'fina')}</div><div class="row"><span>Cor</span>${COL('ombros.c')}</div>`:''}</div>
 <div class="sec"><h4>Punho</h4><div class="row"><span>Cor</span>${COL('punho',1)}</div></div>
 <div class="sec"><h4>Calções</h4><div class="row"><span>Cor</span>${COL('cal.c')}</div><div class="row"><span>Risca lateral</span>${SEG('cal.risca.n',[[0,'Nenhuma'],[1,'1'],[2,'2'],[3,'3']])}</div>
  ${k.cal.risca.n?`<div class="row"><span>Cor da risca</span>${COL('cal.risca.c')}</div>`:''}<div class="row"><span>Bainha</span>${COL('cal.bainha',1)}</div>
  <div class="row"><span>Número</span><label class="chk"><input type="checkbox" data-chk="cal.num" ${k.cal.num?'checked':''}> número em baixo, numa perna</label></div><div class="row"><span>Emblema</span><label class="chk"><input type="checkbox" data-chk="cal.emb" ${k.cal.emb!==false?'checked':''}> emblema em baixo, na outra perna</label></div>
  <div class="row"><span>Lado do número</span>${SEG('cal.numL',[['e','Número à esquerda · emblema à direita'],['d','Número à direita · emblema à esquerda']],'e')}</div>${k.cal.num?`<div class="row"><span>Cor do número</span>${COL('cal.numC',1,'automático')}</div>`:''}</div>
 <div class="sec"><h4>Meias</h4><div class="row"><span>Cor</span>${COL('mei.c')}</div><div class="row"><span>Cano</span>${COL('mei.cano',1)}</div>
  <div class="row"><span>Riscas</span>${SEG('mei.riscas.n',[[0,'Nenhuma'],[1,'1'],[2,'2'],[3,'3'],['todas','Às riscas']])}</div>${k.mei.riscas.n?`<div class="row"><span>Cor das riscas</span>${COL('mei.riscas.c')}</div>`:''}</div>
 <div class="sec"><h4>Joelheiras</h4><div class="row"><span>Cor</span>${COL('joe',1,'brancas (como vêm)')}</div></div>`;
 if(tab==='alt')h+=`<div class="sec off">O alternativo é usado quando as cores das duas equipas são parecidas.</div>`;}
 const y=$('ctl').scrollTop;$('ctl').innerHTML=h;$('ctl').scrollTop=y;}
function all(){filters();list();hero();draw();ctl();status();}
document.addEventListener('click',e=>{const t=e.target;
 const c=t.closest('[data-c]');if(c){cur=c.dataset.c;$('ctl').scrollTop=0;all();return;}
 const tb=t.closest('[data-tab]');if(tb){tab=tb.dataset.tab;$('ctl').scrollTop=0;all();return;}
 const cp=t.closest('[data-copy]');if(cp){const v=get(cp.dataset.copy);if(!v){toast('Esta linha não tem cor própria (está «igual» a outra). Escolhe primeiro uma cor.');return;}CLIP=v;localStorage.setItem('hm-editor-cor',v);try{navigator.clipboard.writeText(v);}catch(_){}ctl();toast('Cor copiada ('+v+'). Para a colar, carrega no quadrado com contorno dourado ao lado de outra cor.',5000);return;}
 if(t.closest('[data-clipx]')){CLIP=null;localStorage.removeItem('hm-editor-cor');ctl();return;}
 const st=t.closest('[data-set]');if(st){let v=st.dataset.v;if(v==='')v=null;else if(/^\d+$/.test(v))v=+v;set(st.dataset.set,v);list();hero();draw();ctl();status();return;}
 if(t.id==='auto'){const c=C_();delete SAVED[cur];persist();all();toast(isB(c)?'A equipa B volta a usar o equipamento do clube principal.':c.t==='nt'?'Voltou às cores da seleção.':'Voltou ao que o jogo tira da camisola ou do emblema.');}
 if(t.id==='next'){const L=shown(),i=L.findIndex(x=>K_(x)===cur);const nx=L.slice(i+1).concat(L.slice(0,i)).find(x=>stOf(K_(x))==='a')||L[(i+1)%L.length];if(nx){cur=K_(nx);list.scroll=true;$('ctl').scrollTop=0;all();}}
 if(t.id==='exp')exportar();
 if(t.id==='imp')importar();
 if(t.id==='spin'){E3.spin=!E3.spin;t.classList.toggle('gold',E3.spin);}
 if(t.id==='fAll'||t.id==='fAuto'||t.id==='fMine'){e.preventDefault();flt={fAll:'all',fAuto:'auto',fMine:'mine'}[t.id];list();}});
document.addEventListener('change',e=>{const t=e.target;
 if(t.id==='pais'){pais=t.value;liga='all';$('q').value='';const L=shown();const f=L.find(c=>!isB(c))||L[0];if(f)cur=K_(f);all();}
 else if(t.id==='liga'){liga=t.value;const L=shown();if(!L.some(c=>K_(c)===cur)&&L[0])cur=K_(L[0]);all();}
 else if(t.dataset.col){ctl();}
 else if(t.dataset.chk){set(t.dataset.chk,t.checked);list();draw();ctl();status();}});
document.addEventListener('input',e=>{const t=e.target;if(t.dataset.col){set(t.dataset.col,t.value);list();hero();draw();status();}if(t.id==='q')list();});
let tt;function toast(m,ms){const x=$('toast');x.textContent=m;x.style.display='block';clearTimeout(tt);tt=setTimeout(()=>x.style.display='none',ms||4200);}
// ---------- exportar / importar ----------
const PL=n=>n===1?'1 equipamento acertado':n+' equipamentos acertados';
// cada equipamento acertado vai completo (o jogo não tem de adivinhar o que falta)
function ficheiro(){const kits={};for(const k of Object.keys(SAVED))if(BY[k]&&stOf(k)==='m')kits[k]=kitOf(k);
 return JSON.stringify({jogo:'Hoquei Manager',tipo:'equipamentos',versao:1,editor:VERSAO,gravado:new Date().toISOString(),kits},null,1);}
async function exportar(){const txt=ficheiro(),n=Object.values(JSON.parse(txt).kits).filter(v=>!v.same).length;
 if(typeof showSaveFilePicker==='function'){try{const h=await showSaveFilePicker({suggestedName:'equipamentos.json',types:[{description:'Equipamentos do Hoquei Manager',accept:{'application/json':['.json']}}]});
   const w=await h.createWritable();await w.write(new Blob([txt],{type:'application/json'}));await w.close();toast('Gravado «'+h.name+'» com '+PL(n)+'. Manda-me este ficheiro.',6000);return;}
  catch(e){if(e&&e.name==='AbortError')return;}}
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([txt],{type:'application/json'}));a.download='equipamentos.json';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove();},2000);
 toast('Ficheiro «equipamentos.json» na pasta das transferências, com '+PL(n)+'. Manda-me este ficheiro.',6000);}
function importar(){$('file').value='';$('file').click();}
$('file').addEventListener('change',async()=>{const f=$('file').files[0];if(!f)return;
 try{const o=JSON.parse(await f.text()),kits=o&&o.tipo==='equipamentos'?o.kits:o&&o.kits?o.kits:null;if(!kits||typeof kits!=='object')throw new Error('x');
  let n=0;for(const [k,v] of Object.entries(kits))if(BY[k]&&v&&typeof v==='object'){SAVED[k]=v;n++;}
  persist();all();toast((n===1?'Importado 1 equipamento':'Importados '+n+' equipamentos')+' de «'+f.name+'».');}
 catch{toast('Este ficheiro não é um ficheiro de equipamentos do Hoquei Manager.');}});
const st0=BY[cur]?cur:K_(CL[0]);cur=st0;
all();E3.init();
</script></body></html>'''

H = HTML.replace('__DATA__', json.dumps(CL + NT, ensure_ascii=False)).replace('__CO__', json.dumps(D['countries'], ensure_ascii=False))
H = H.replace('__VERSAO__', VERSAO).replace('__ED3D__', ED3D)
H = H.replace('__MODS__', MODS).replace('__LIB__', LIB)
open(OUT, 'w', encoding='utf-8').write(H)
print('ok', OUT, round(os.path.getsize(OUT) / 1024 / 1024, 1), 'MB')
EXE = None
if '--sem-exe' not in sys.argv:
    # executável com o ícone da camisola: guarda o editor numa pasta da aplicação e abre-o numa janela do Edge
    CSC = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Microsoft.NET', 'Framework64', 'v4.0.30319', 'csc.exe')
    EXE = os.path.join(os.path.dirname(OUT), 'Editor de equipamentos.exe')
    subprocess.run([CSC, '/nologo', '/codepage:65001', '/optimize+', '/target:winexe',
                    '/win32icon:' + os.path.join(AQUI, 'editor.ico'), f'/resource:{OUT},editor.html',
                    '/reference:System.Windows.Forms.dll', '/out:' + EXE, os.path.join(AQUI, 'EditorEquipamentos.cs')], check=True)
    print('ok', EXE)
if '--sem-copia' not in sys.argv:
    dt = os.path.join(os.path.expanduser('~'), 'Desktop')
    if os.path.isdir(dt):
        shutil.copyfile(EXE or OUT, os.path.join(dt, 'Editor de equipamentos.exe' if EXE else 'Editor de equipamentos.html'))
        print('copiado para o Ambiente de Trabalho')
