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
# V6.96: patrocínio de exemplo no boneco — patro.js do motor e as empresas/logótipos do jogo construído (SP7_CO, SP7_LOGO)
PATRO = open(os.path.join(RAIZ, 'ferramentas', 'motor3d', 'patro.js'), encoding='utf-8').read()


def _jsconst(src, nome):
    i = src.find('const ' + nome + '={')
    assert i >= 0, nome
    j = src.index('{', i)
    d, q, k = 0, None, j
    while True:
        ch = src[k]
        if q:
            if ch == '\\':
                k += 1
            elif ch == q:
                q = None
        elif ch in '\'"`':
            q = ch
        elif ch == '{':
            d += 1
        elif ch == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1] + ';'
        k += 1


_JOGO = open(os.path.join(RAIZ, 'jogo', 'Hoquei_Manager.html'), encoding='utf-8').read()
SP7 = _jsconst(_JOGO, 'SP7_CO') + '\n' + _jsconst(_JOGO, 'SP7_LOGO')
del _JOGO
D = json.load(open(os.path.join(RAIZ, 'versoes', 'editor_dados.json'), encoding='utf-8'))
OUT = os.path.join(RAIZ, 'versoes', 'Editor_equipamentos.html')
VERSAO = open(os.path.join(RAIZ, 'VERSAO'), encoding='utf-8').read().strip()

CL = [{'t': 'cl', 'n': c['n'], 'co': c['co'], 'g': c['g'], 'lg': c['lg'], 'dv': c['dv'], 'par': c['par'], 'crest': c['crest'],
       'img': c['img'], 'kit': c['kit'], 'rgb': c['rgb'], 'pv': c['pv']} for c in D['clubs']]
NT = [{'t': 'nt', 'n': o['n'], 'crest': o['flag'], 'img': o['img'], 'col': o['col'],
       'kit': {'p': 's', 'a': o['col'][0], 'b': o['col'][1], 's': None} if o['col'] else None} for o in D['nt']]
for s in (LIB, ED3D, PATRO, SP7):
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
.grid{display:grid;grid-template-columns:290px minmax(0,1fr) 540px;gap:12px;flex:1;min-height:0}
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
.ctlw{display:grid;grid-template-columns:136px minmax(0,1fr);flex:1;min-height:0}
.rail{display:flex;flex-direction:column;gap:3px;padding:10px 7px;border-right:1px solid #ffffff12;background:#0f1420;overflow:auto}
.rail button{display:grid;grid-template-columns:16px 1fr;gap:9px;align-items:center;text-align:left;background:none;border:0;border-radius:9px;padding:9px 8px;color:#cfd5e1;font:inherit;font-weight:800;cursor:pointer;line-height:1.2}
.rail button i{width:16px;height:16px;border-radius:4px;border:1px solid #ffffff66;box-shadow:0 0 0 1px #0006}
.rail button small{display:block;font-weight:500;color:#8a93a6;font-size:.72rem;margin-top:2px}
.rail button:hover{background:#ffffff0a}.rail button.on{background:#ffd56e1f;box-shadow:inset 3px 0 0 #ffd56e;color:#fff}.rail button.on small{color:#e8d9a8}
.ctl{overflow:auto;flex:1;padding:2px 0 12px;min-width:0}
.ptit{padding:12px 14px 4px}.ptit h3{margin:0;font-size:1.02rem;text-transform:uppercase;letter-spacing:.06em;display:flex;align-items:center;gap:8px}.ptit h3:before{content:"";width:9px;height:9px;border-radius:50%;background:#ffd56e}
.ptit p{margin:3px 0 0;color:#8a93a6;font-size:.82rem}
.grp{margin:9px 12px 0;padding:9px 12px 7px;background:#0d121d;border:1px solid #ffffff14;border-radius:10px}
.grp h4{margin:0 0 4px;font-size:.76rem;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e}
.grp .hint{color:#8a93a6;font-size:.78rem;margin:-1px 0 5px}
.row1{margin:4px 0 8px}
.info{margin:9px 12px 0;padding:8px 12px;border-radius:10px;background:#2b3a5a55;color:#cfe0ff;font-size:.84rem}.info b{color:#fff}

.row{display:grid;grid-template-columns:110px 1fr;gap:8px;align-items:center;margin:5px 0}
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
.clipbar{margin:9px 12px 0;padding:7px 12px;border-radius:10px;background:#ffd56e14;border:1px solid #ffd56e44;display:flex;align-items:center;gap:8px;flex-wrap:wrap}.clipbar>span:first-child{font-weight:700}.clipbar button{margin-left:auto;background:none;border:0;color:#9aa3b2;cursor:pointer;font-size:14px}
.sw:hover{outline:2px solid #ffd56e}
.off{color:#8a93a6;font-size:.8rem}
.chk{display:flex;align-items:center;gap:6px;cursor:pointer;color:#cfd5e1}
.foot{display:flex;gap:6px;flex-wrap:wrap;padding:10px 14px;border-top:1px solid #ffffff14;background:#0f1420}
@media(max-width:1500px){.grid{grid-template-columns:240px minmax(0,1fr) 470px}.ctlw{grid-template-columns:118px minmax(0,1fr)}#realK{display:none}.row{grid-template-columns:92px 1fr}.top .help{font-size:.76rem}.views{grid-template-columns:minmax(0,.65fr) minmax(0,1.6fr)}.hero h3{font-size:1.1rem}}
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
 <section class="card"><header><b>Escolhas</b><small id="kitTab">Principal</small></header><div class="ctlw"><nav class="rail" id="rail"></nav><div class="ctl" id="ctl"></div></div>
  <div class="foot"><button class="btn" id="auto">Tirar da camisola</button><button class="btn gold" id="next">Seguinte ›</button></div></section>
</div></div><div class="toast" id="toast"></div><input type="file" id="file" accept=".json,application/json" hidden>
<script>__LIB__</script><script>__MODS__</script>
<script>__SP7__
__PATRO__</script>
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
  pe:{n:0,c:['#f2c200','#1b3f9c','#ffffff'],w:'media',f:'volta'},cor:null,lado:{n:0,c:'#ffffff',w:'media'},bm:{n:0,c:'#ffffff',w:'media',onde:'punho'},gd:{dir:'v',onde:'meio',w:'media'},nf:'nao',nomeS:'simples',nomeC:null,num:ink(a),nome:null,numC:null,costas:'igual',numS:'simples',numZ:'medio',cx:{f:'nao',r:'quadrada',c:d==='lisa'?'#ffffff':(lum(b)>lum(a)?b:a)},
  cal:{c:lum(a)>.6?K:a,risca:{n:0,c:W},bainha:null,num:false,numC:null,emb:true},mei:{c:a,cano:null,riscas:{n:0,c:W}},joe:null,sp:{c:'auto',cc:null,s:'auto',sc:null}};
 const alt=JSON.parse(JSON.stringify(main));alt.d='lisa';alt.a=lum(a)>.6?'#1b2a5a':W;alt.b=a;alt.mangas=null;alt.num=ink(alt.a);alt.cal.c=alt.a;alt.mei.c=alt.a;alt.gola.c=a;
 return {m:main,alt,gk:{cam:lum(a)>.55?'#1d6b3a':'#f2b21b',cal:K,can:lum(a)>.55?'#1d6b3a':'#f2b21b',num:K,numS:'simples',numC:null,nomeS:'simples',nomeC:null}};}
const AUTO={};const autoOf=key=>AUTO[key]||(AUTO[key]=autoKit(BY[key]));
// junta o que falta (gravações antigas ou importadas) ao modelo completo
function fill(t,s){if(s==null||typeof s!=='object'||Array.isArray(s))return s===undefined?t:s;const o=Array.isArray(t)?t.slice():{...t};for(const k of Object.keys(s))o[k]=t&&typeof t[k]==='object'&&t[k]!==null&&!Array.isArray(t[k])?fill(t[k],s[k]):s[k];return o;}
// ---------- gravado ----------
let SAVED={},FIRST=false;
try{const r=localStorage.getItem(LS);if(r)SAVED=JSON.parse(r).kits||{};else FIRST=true;}catch{FIRST=true;}
function mig(v){if(!v||typeof v!=='object')return v;for(const t of ['m','alt']){const k=v[t],o=k&&k.ombros;if(o&&o.modo==='volta'){if(o.n&&!(k.bm&&k.bm.n))k.bm={n:o.n,c:o.c||'#ffffff',w:o.w==='grossa'?'larga':(o.w||'fina'),onde:'punho'};k.ombros={...o,n:0,modo:'ombro'};}}return v;}
for(const k of Object.keys(SAVED))mig(SAVED[k]);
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
 $('hero').style.setProperty('--c1',gameColour(c,k)+'99');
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
// ---------- escolhas arrumadas por partes (V6.92): coluna das partes à esquerda, só a parte escolhida à direita ----------
let PT='cam';
const DES=[['lisa','Lisa'],['riscas','Riscas verticais'],['meio','1 risca vertical'],['meio2','2 riscas verticais'],['meio3','3 riscas verticais'],['linv','Linhas verticais'],['listas','Listas horizontais'],['linh','Linhas horizontais'],['linx','Linhas cruzadas'],['metade','Metade e metade'],['degrade','Degradê'],['faixa1','1 faixa diagonal'],['faixa2','2 faixas diagonais']];
const NOSI=[[0,'Nenhuma'],[1,'1'],[2,'2'],[3,'3']];
const CONT=[['sem','Sem'],['simples','Simples'],['duplo','Duplo']];
const R_=(l,c)=>`<div class="row"><span>${l}</span>${c}</div>`;
// V7.00 · cor de cada risca/faixa: a 1.ª é a cor de sempre, as outras começam «igual à 1.ª»
const ORD=['1.ª','2.ª','3.ª'];
const CORES=(n,p1,p2,p3,nome,um)=>n<=1?R_(um||'Cor',COL(p1)):[p1,p2,p3].slice(0,n).map((q,i)=>R_(`Cor da ${ORD[i]} ${nome}`,i?COL(q,1,'igual à 1.ª'):COL(q))).join('');
const G_=(t,b,hint)=>`<div class="grp"><h4>${t}</h4>${hint?`<div class="hint">${hint}</div>`:''}${b}</div>`;
const pl=(n,a,b)=>n+' '+(n===1?a:b);
function hexOfRgb(a){return '#'+a.map(v=>(v|0).toString(16).padStart(2,'0')).join('');}
function gameColour(c,k){return k.m.cor||(Array.isArray(c.rgb)?hexOfRgb(c.rgb):(c.t==='nt'&&c.col&&c.col[0])||k.m.a);}
// V6.96 · patrocínio de exemplo: empresas do país do clube (primeiro as que têm logótipo); «Trocar exemplo» passa às 2 seguintes
const SPX={},SPM={auto:'Automática',branco:'Branco',preto:'Preto',esc:'Cor à escolha',orig:'Cores originais'};
const spLogo=x=>SP7_LOGO[String(x).replace(/'/g,'')]||null;
function spEx(c){const n=COUNTRIES[c.co]||'',L=SP7_CO[n]||[[],[]],all=[...new Set([...(L[0]||[]),...(L[1]||[])])];
 const lg=all.filter(spLogo),pool=lg.length>=2?lg:all.length>=2?all:['Hoquei Manager','Roll Line'],i=(SPX[K_(c)]||0)%pool.length;
 return [[pool[i],spLogo(pool[i])],[pool[(i+1)%pool.length],spLogo(pool[(i+1)%pool.length])]];}
function spSw(k){const o=SP96.modes(SP96.ofEd(k),k.sp).c;return o.mode==='orig'?'#ffffff':toHex(o.mode==='box'?o.box:o.col);}
function parts(){const c=C_(),K=kitOf(cur);
 if(tab==='gk'){const g=K.gk;return [['gkc','Cores',g.cam,'Camisola, calções, caneleiras'],['gkn','Número e nome',g.num,{sem:'Sem contorno',simples:'Contorno simples',duplo:'Contorno duplo'}[g.numS||'simples']]];}
 const k=part(K),bm=k.bm||{n:0},om=k.ombros||{n:0};
 const L=[['cam','Camisola',k.a,(DES.find(d=>d[0]===k.d)||[0,''])[1]],
  ['man','Mangas',k.mangas||k.a,om.n===1&&om.w==='faixa'?'Faixa ao comprido':om.n?pl(om.n,'risca ao comprido','riscas ao comprido'):bm.n?pl(bm.n,'faixa à volta','faixas à volta'):'Sem riscas'],
  ['gol','Gola',k.gola.c||k.a,{fina:'Fina',media:'Média',larga:'Larga'}[k.gola.w||'media']],
  ['num','Número e nome',k.num,k.nf&&k.nf!=='nao'?'Nas costas e à frente':'Nas costas'],
  ['cal','Calções',k.cal.c,k.cal.risca&&k.cal.risca.n?'Com riscas':'Lisos'],
  ['mei','Meias',k.mei.c,k.mei.riscas&&k.mei.riscas.n?'Com riscas':'Lisas']];
 if(c.t==='cl')L.push(['spo','Patrocínio',spSw(k),SPM[(k.sp&&k.sp.c)||'auto']||'Automática']);
 if(tab==='m')L.push(['cor','Cor no jogo',gameColour(c,K),K.m.cor?'Escolhida por ti':'Automática']);
 return L;}
function ctl(){const c=C_(),st=stOf(cur),p=PARENT(c),P=parts();
 if(!P.some(x=>x[0]===PT))PT=P[0][0];
 $('rail').innerHTML=P.map(([id,n,col,sub])=>`<button data-pt="${id}" class="${PT===id?'on':''}"><i style="background:${col||'#888'}"></i><span>${n}<small>${esc(sub)}</small></span></button>`).join('');
 const cur_=P.find(x=>x[0]===PT);let h='';
 if(CLIP)h+=`<div class="clipbar"><span>Cor copiada</span><span class="sw" style="background:${CLIP};cursor:default"></span><b>${CLIP}</b><span class="off">cola-a no quadrado com contorno dourado</span><button data-clipx title="Deixar de mostrar a cor copiada">✕</button></div>`;
 if(st==='b')h+=`<div class="info">Esta equipa B usa o equipamento do <b>${esc(p?p.n:'clube principal')}</b> (só o emblema é o dela). Se mudares alguma coisa aqui, passa a ter equipamento próprio.</div>`;
 if(tab==='alt')h+=`<div class="info">O alternativo é usado quando as cores das duas equipas são parecidas.</div>`;
 const T={cam:'O desenho e as cores do corpo da camisola.',man:'Cor das mangas e do punho, faixas à volta da manga e riscas ao comprido.',gol:'A gola à volta do pescoço.',num:'Número e nome nas costas, número pequeno à frente e caixa.',cal:'Cor, riscas de lado, bainha, número e emblema.',mei:'Meias e joelheiras.',spo:'O logótipo do patrocinador no peito e atrás nos calções, e de que cor.',cor:'A cor que o jogo usa para este '+(c.t==='nt'?'país':'clube')+'.',gkc:'O guarda-redes tem de ter uma cor diferente das camisolas das duas equipas.',gkn:'O nome tem a mesma cor do número.'};
 h+=`<div class="ptit"><h3>${cur_[1]}</h3><p>${T[PT]}</p></div>`;
 if(tab==='gk'){
  if(PT==='gkc')h+=G_('Cores do guarda-redes',R_('Camisola',COL('cam'))+R_('Calções',COL('cal'))+R_('Caneleiras',COL('can')),'O guarda-redes não usa meias à vista: tem as caneleiras. As luvas são pretas.');
  else h+=G_('Número',R_('Cor do número e do nome',COL('num'))+R_('Contorno',SEG('numS',CONT,'simples'))+((get('numS')||'simples')!=='sem'?R_('Cor do contorno',COL('numC',1,'automático')):''))
   +G_('Nome',R_('Contorno',SEG('nomeS',CONT,'simples'))+((get('nomeS')||'simples')!=='sem'?R_('Cor do contorno',COL('nomeC',1,'automático')):''));}
 else{const k=part(kitOf(cur)),d=k.d;
  if(PT==='cam'){
   const c2=d.startsWith('lin')?'Cor das linhas':d==='meio'?'Cor da risca':d==='faixa1'?'Cor da faixa':d==='degrade'?'Cor de chegada':'2.ª cor';
   const nr=d==='meio3'?3:d==='meio2'?2:d==='faixa2'?2:0;
   let b=`<div class="row1">${SEG('d',DES)}</div>`+R_('Cor principal',COL('a'))+(d==='lisa'?'':nr?CORES(nr,'b','b2','b3',d==='faixa2'?'faixa':'risca'):R_(c2,COL('b')));
   if(d==='riscas'||d==='listas')b+=R_('Largura',SEG('rw',[['est','Estreitas'],['med','Médias'],['lar','Largas']]));
   if(d==='degrade'){b+=R_('Sentido',SEG('gd.dir',[['v','De cima para baixo'],['h','Da esquerda para a direita']],'v'));if((get('gd.dir')||'v')==='v')b+=R_('Onde muda',SEG('gd.onde',[['cima','Mais acima'],['meio','Ao meio'],['baixo','Mais abaixo']],'meio'));b+=R_('Passagem',SEG('gd.w',[['curta','Curta'],['media','Média'],['longa','Longa']],'media'));}
   if(d==='riscas'||d==='listas'||d==='metade'||d==='degrade')b+=R_('Ordem',SEG('inv',[[0,'Normal'],[1,'Invertida']]));
   if(d==='meio'||d==='meio2'||d==='meio3')b+=R_('Onde',SEG('mp',[['meio','Ao meio'],['esq','À esquerda'],['dir','À direita'],['dois','Dos dois lados']]))+R_('Largura',SEG('rw',[['est','Estreita'],['med','Média'],['lar','Larga']]));
   if(d.startsWith('lin'))b+=R_('Espaço entre linhas',SEG('rw',[['est','Juntas'],['med','Normal'],['lar','Afastadas']]))+R_('Grossura',SEG('lg',[['fina','Finas'],['grossa','Grossas']]));
   if(d==='faixa1'||d==='faixa2')b+=R_('Faixa',SEG('faixa.dir',[['d','Do ombro direito'],['e','Do ombro esquerdo']]))+R_('Largura',SEG('faixa.w',[['fina','Fina'],['media','Média'],['larga','Larga']]));
   h+=G_('Desenho e cores',b);
   h+=G_('Faixas no peito',R_('Quantas',SEG('pe.n',NOSI))+[0,1,2].filter(i=>i<k.pe.n).map(i=>R_(`Cor da ${i+1}.ª faixa`,COL('pe.c.'+i))).join('')+(k.pe.n?R_('Largura',SEG('pe.w',[['fina','Fina'],['media','Média'],['larga','Larga']]))+R_('Onde',SEG('pe.f',[['volta','À frente e atrás'],['frente','Só à frente']])):''),'Na horizontal, à volta do peito.');
   h+=G_('Riscas de lado',R_('Quantas',SEG('lado.n',NOSI,0))+((get('lado.n')||0)>0?CORES(get('lado.n'),'lado.c','lado.c2','lado.c3','risca')+R_('Largura',SEG('lado.w',[['fina','Finas'],['media','Médias'],['larga','Largas'],['muito','Muito largas']],'media')):''),'Ao alto, de baixo da camisola até ao braço, dos dois lados. A 1.ª é a que fica mais à frente.');
   h+=G_('Costas',R_('Costas',d==='lisa'?'<span class="off">A camisola é lisa: as costas são iguais.</span>':SEG('costas',[['igual','Com o desenho'],['lisa','Lisas']])));}
  else if(PT==='man'){const bm=k.bm||{n:0};
   h+=G_('Cores',R_('Mangas',COL('mangas',1))+R_('Punho esquerdo',COL('punho',1,'igual à manga'))+R_('Punho direito',COL('punho2',1,'igual ao esquerdo')),'Esquerdo e direito do jogador: o esquerdo é o do lado do emblema.');
   h+=G_('Faixas à volta da manga',R_('Quantas',SEG('bm.n',NOSI,0))+(bm.n?R_('Largura',SEG('bm.w',[['fina','Fina'],['media','Média'],['larga','Larga'],['muito','Muito larga']],'media'))+R_('Onde',SEG('bm.onde',[['punho','Junto ao punho'],['meio','A meio da manga'],['ombro','Junto ao ombro']],'punho'))+CORES(bm.n,'bm.c','bm.c2','bm.c3','faixa'):''),'Na horizontal, à volta do braço. A 1.ª é a que fica mais acima.');
   h+=G_('Riscas ao comprido',R_('Quantas',SEG('ombros.n',NOSI))+(k.ombros.n===1?R_('Grossura',SEG('ombros.w',[['fina','Fina'],['media','Média'],['grossa','Grossa'],['faixa','Faixa larga']],'fina')):'')+(k.ombros.n?CORES(k.ombros.n,'ombros.c','ombros.c2','ombros.c3','risca'):''),'Do pescoço, por cima do ombro, até ao fim da manga. A 1.ª é a que fica mais à frente. Com 1 risca podes escolher a grossura («Faixa larga» = a manga do FC Porto).');}
  else if(PT==='gol')h+=G_('Gola',R_('Largura',SEG('gola.w',[['fina','Fina'],['media','Média'],['larga','Larga']]))+R_('Cor',COL('gola.c',1)));
  else if(PT==='num'){
   h+=G_('Número nas costas',R_('Tamanho',SEG('numZ',[['pequeno','Pequeno'],['medio','Médio'],['grande','Grande']]))+R_('Cor',COL('num'))+R_('Contorno',SEG('numS',CONT,'simples'))+(k.numS!=='sem'?R_('Cor do contorno',COL('numC',1,'automático')):''));
   h+=G_('Nome nas costas',R_('Cor',COL('nome',1,'igual ao número'))+R_('Contorno',SEG('nomeS',CONT,'simples'))+((k.nomeS||'simples')!=='sem'?R_('Cor do contorno',COL('nomeC',1,'automático')):''));
   h+=G_('Número à frente',R_('Número à frente',SEG('nf',[['nao','Não'],['esq','À esquerda'],['meio','Ao meio']],'nao')),'Pequeno, no peito. À esquerda fica do lado contrário ao emblema.');
   h+=G_('Caixa atrás do número',R_('Caixa',SEG('cx.f',[['nao','Sem caixa'],['num','Só o número'],['tudo','Nome e número']]))+(k.cx.f!=='nao'?R_('Forma',SEG('cx.r',[['quadrada','Quadrada'],['redonda','Arredondada']]))+R_('Cor da caixa',COL('cx.c')):''));}
  else if(PT==='cal'){
   h+=G_('Cores',R_('Cor',COL('cal.c'))+R_('Bainha',COL('cal.bainha',1)));
   h+=G_('Riscas de lado',R_('Quantas',SEG('cal.risca.n',NOSI))+(k.cal.risca.n?CORES(k.cal.risca.n,'cal.risca.c','cal.risca.c2','cal.risca.c3','risca'):''));
   h+=G_('Número e emblema',R_('Número',`<label class="chk"><input type="checkbox" data-chk="cal.num" ${k.cal.num?'checked':''}> número em baixo, numa perna</label>`)+R_('Emblema',`<label class="chk"><input type="checkbox" data-chk="cal.emb" ${k.cal.emb!==false?'checked':''}> emblema em baixo, na outra perna</label>`)+R_('Lado',SEG('cal.numL',[['e','Número à esquerda'],['d','Número à direita']],'e'))+(k.cal.num?R_('Cor do número',COL('cal.numC',1,'automático')):''));}
  else if(PT==='mei'){
   h+=G_('Meias',R_('Cor',COL('mei.c'))+R_('Cano',COL('mei.cano',1))+R_('Riscas',SEG('mei.riscas.n',[[0,'Nenhuma'],[1,'1'],[2,'2'],[3,'3'],['todas','Às riscas']]))+(k.mei.riscas.n?(k.mei.riscas.n==='todas'?R_('Cor das riscas',COL('mei.riscas.c')):CORES(k.mei.riscas.n,'mei.riscas.c','mei.riscas.c2','mei.riscas.c3','risca','Cor das riscas')):''));
   h+=G_('Joelheiras',R_('Cor',COL('joe',1,'brancas (como vêm)')));}
  else if(PT==='spo'){const ex=spEx(c),M=[['auto','Automática'],['branco','Branco'],['preto','Preto'],['esc','Cor à escolha'],['orig','Cores originais']];
   h+=`<div class="info">O logótipo aqui é só um <b>exemplo</b>, para veres se a cor fica bem. No jogo aparece o patrocinador que assinares na carreira (os outros clubes têm os seus).</div>`;
   h+=G_('Logótipo de exemplo',R_('Peito',`<b>${esc(ex[0][0])}</b>`)+R_('Calções',`<b>${esc(ex[1][0])}</b>`)+R_('',`<button class="btn" data-spx>Trocar exemplo</button>`),'Empresas da lista do jogo, do país do clube. O exemplo não vai no ficheiro exportado: só a cor.');
   h+=G_('Camisola · peito',R_('Cor do logótipo',SEG('sp.c',M,'auto'))+(get('sp.c')==='esc'?R_('Cor',COL('sp.cc')):''),'Automática = o jogo escolhe uma cor do clube que se leia bem. Em camisolas às riscas ou às listas põe o logótipo numa caixa. O guarda-redes leva o mesmo patrocinador no peito, com a cor automática.');
   h+=G_('Calções · costas',R_('Cor do logótipo',SEG('sp.s',M,'auto'))+(get('sp.s')==='esc'?R_('Cor',COL('sp.sc')):''),'«Cores originais» = o logótipo com as cores da marca, dentro de uma caixa branca.');}
  else if(PT==='cor')h+=G_(c.t==='nt'?'Cor da seleção no jogo':'Cor do clube no jogo',R_('Cor principal',COL('cor',1,'automática')),'É a cor da faixa de cima das páginas do jogo. Automática = a que o jogo tira da camisola ou do emblema. Vês como fica na faixa por cima do boneco.');}
 const y=$('ctl').scrollTop;$('ctl').innerHTML=h;$('ctl').scrollTop=y;}
function all(){filters();list();hero();draw();ctl();status();}
document.addEventListener('click',e=>{const t=e.target;
 const c=t.closest('[data-c]');if(c){cur=c.dataset.c;$('ctl').scrollTop=0;all();return;}
 const tb=t.closest('[data-tab]');if(tb){tab=tb.dataset.tab;$('ctl').scrollTop=0;all();return;}
 const pt=t.closest('[data-pt]');if(pt){PT=pt.dataset.pt;$('ctl').scrollTop=0;ctl();return;}
 if(t.closest('[data-spx]')){SPX[cur]=(SPX[cur]||0)+2;draw();ctl();return;}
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
  let n=0;for(const [k,v] of Object.entries(kits))if(BY[k]&&v&&typeof v==='object'){SAVED[k]=mig(v);n++;}
  persist();all();toast((n===1?'Importado 1 equipamento':'Importados '+n+' equipamentos')+' de «'+f.name+'».');}
 catch{toast('Este ficheiro não é um ficheiro de equipamentos do Hoquei Manager.');}});
const st0=BY[cur]?cur:K_(CL[0]);cur=st0;
all();E3.init();
</script></body></html>'''

H = HTML.replace('__DATA__', json.dumps(CL + NT, ensure_ascii=False)).replace('__CO__', json.dumps(D['countries'], ensure_ascii=False))
H = H.replace('__VERSAO__', VERSAO).replace('__ED3D__', ED3D).replace('__PATRO__', PATRO).replace('__SP7__', SP7)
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
