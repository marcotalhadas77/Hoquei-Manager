"""Gera versoes/previa_lances_reais.html a partir de base/lances/catalogo.jsonl.
Cada lance real é desenhado numa pista a mexer (posições de cada momento ligadas suavemente, bola com o portador,
passes e remate), com a ligação ao momento do vídeo do YouTube, para o utilizador comparar com o original.
Uso: python ferramentas/previa_lances.py
"""
import json, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CAT = RAIZ / "base" / "lances" / "catalogo.jsonl"
OUT = RAIZ / "versoes" / "previa_lances_reais.html"

lances = [json.loads(l) for l in CAT.read_text(encoding="utf-8").splitlines() if l.strip()]

TIPOS = {"ao": "Ataque organizado", "ca": "Contra-ataque", "ar": "Ataque rápido", "ld": "Livre direto",
         "pen": "Penálti", "pp": "Superioridade numérica", "ip": "Inferioridade numérica", "bp": "Bola parada",
         "rec": "Recuperação lá à frente", "gr": "5 contra 4 (GR fora)"}
SUBS = {"ind": "jogada individual", "tras": "por trás da baliza", "lateral": "pela tabela", "cruzado": "passe para o 2.º poste",
        "circ": "circulação", "centro": "pelo meio", "conducao": "conduz até ao GR", "canto": "no canto", "2x1": "2 contra 1",
        "1x0": "isolado", "fundo": "pela linha de fundo", "tabela": "tabela", "meia": "meia distância",
        "remate": "remate de fora", "deserta": "baliza deserta"}
DESF = {"golo": "Golo", "defesa": "Defesa do GR", "fora": "Ao lado", "poste": "Poste", "corte": "Corte"}


def forma(l):
    """Forma em que o ataque começa, pelas posições dos 4 jogadores de campo no 1.º momento (ataque para x=40)."""
    if l["tipo"] not in ("ao", "ar", "rec", "gr"):
        return None
    xs = sorted(p[0] for p in l["k"][0]["A"])
    frente = sum(1 for x in xs if x >= 31)
    if frente == 0:
        return "4-0"
    if frente >= 2:
        return "2-2"
    # 1-2-1: um jogador claramente mais recuado do que os outros; 3-1: os três de fora mais ou menos à mesma altura
    return "1-2-1" if xs[1] - xs[0] > 3 else "3-1"


def resumo_html(lances):
    import collections
    tipos = collections.OrderedDict()
    for l in lances:
        t = tipos.setdefault(l["tipo"], [0, 0])
        t[0 if l["desf"] == "golo" else 1] += 1
    linhas = "".join(f"<tr><td>{TIPOS.get(k, k)}</td><td>{g}</td><td>{s}</td></tr>" for k, (g, s) in tipos.items())
    g = sum(v[0] for v in tipos.values()); s = sum(v[1] for v in tipos.values())
    des = collections.Counter(l["desf"] for l in lances)
    fz = collections.Counter(forma(l) for l in lances if forma(l))
    fz_txt = " · ".join(f"{k}: {fz.get(k, 0)}" for k in ("2-2", "1-2-1", "3-1", "4-0"))
    des_txt = " · ".join(f"{DESF[k]}: {des.get(k, 0)}" for k in ("defesa", "corte", "fora", "poste"))
    return (f"<table class='rs'><tr><th>Tipo de lance</th><th>Golo</th><th>Sem golo</th></tr>{linhas}"
            f"<tr class='tt'><td>Total</td><td>{g}</td><td>{s}</td></tr></table>"
            f"<div class='rsn'><b>Sem golo:</b> {des_txt}</div>"
            f"<div class='rsn'><b>Como começam os ataques (organizados e rápidos):</b> {fz_txt}</div>")

HTML = r"""<!DOCTYPE html>
<html lang="pt"><head><meta charset="utf-8"><title>Prévia · lances reais</title>
<style>
:root{--g:#ffd56e;--bg:#0d1117;--pn:#151b24;--ln:#26303d;--tx:#e6e9ee;--mu:#8b95a5}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.45 Archivo,Segoe UI,Arial,sans-serif;height:100vh;display:grid;grid-template-columns:330px 1fr;overflow:hidden}
aside{border-right:1px solid var(--ln);display:flex;flex-direction:column;min-height:0}
h1{font-size:15px;letter-spacing:.06em;text-transform:uppercase;margin:16px 16px 4px}h1::before{content:'';display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--g);margin-right:8px;vertical-align:2px}
.sub{color:var(--mu);font-size:12px;margin:0 16px 10px}
.flt{display:flex;flex-wrap:wrap;gap:6px;padding:0 16px 10px}.flt button{background:var(--pn);border:1px solid var(--ln);color:var(--tx);border-radius:14px;padding:3px 10px;font-size:12px;cursor:pointer}.flt button.on{border-color:var(--g);color:var(--g)}
ul{list-style:none;margin:0;padding:0 8px 16px;overflow:auto;flex:1}
li{padding:8px 10px;border-radius:8px;cursor:pointer;border:1px solid transparent;margin-bottom:4px}li:hover{background:var(--pn)}li.on{background:var(--pn);border-color:var(--g)}
li b{display:block;font-size:13px}li span{color:var(--mu);font-size:12px}
.tag{display:inline-block;font-size:11px;padding:0 6px;border-radius:9px;margin-left:6px;vertical-align:1px}.tg{background:#1f6f3d;color:#d7ffe3}.td{background:#5a3b12;color:#ffe2b0}
main{display:flex;flex-direction:column;min-height:0;padding:16px 20px;gap:12px}
.hd{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}.hd h2{margin:0;font-size:18px}.hd a{color:var(--g)}
.cv{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}canvas{max-width:100%;max-height:100%;border-radius:10px;background:#123}
.bar{display:flex;gap:10px;align-items:center}.bar button{background:var(--g);color:#1b1b1b;border:0;border-radius:6px;padding:6px 14px;font-weight:700;cursor:pointer}.bar button.s{background:var(--pn);color:var(--tx);border:1px solid var(--ln)}
input[type=range]{flex:1}
.info{display:grid;grid-template-columns:1fr 1fr;gap:12px}.box{background:var(--pn);border:1px solid var(--ln);border-radius:10px;padding:10px 14px}.box h3{margin:0 0 4px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--mu)}
.lg{display:flex;gap:14px;color:var(--mu);font-size:12px}.lg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}
details{margin:0 16px 10px;background:var(--pn);border:1px solid var(--ln);border-radius:10px;padding:6px 10px;font-size:12px}summary{cursor:pointer;color:var(--g);font-weight:700}
.rs{width:100%;border-collapse:collapse;margin:6px 0}.rs th,.rs td{padding:2px 4px;text-align:right;border-bottom:1px solid var(--ln)}.rs th:first-child,.rs td:first-child{text-align:left}.rs .tt td{font-weight:700;border:0}
.rsn{color:var(--mu);margin-top:4px}
</style></head><body>
<aside><h1>Lances reais</h1><div class="sub">__N__ lances de __V__ resumos do canal Som D'hoquei · clica num lance</div><details><summary>Contas dos lances</summary>__RESUMO__</details><div class="flt" id="flt"></div><div class="flt" id="flt2"></div><ul id="list"></ul></aside>
<main><div class="hd"><h2 id="tt"></h2><span id="mt" style="color:var(--mu)"></span><a id="yt" target="_blank" rel="noopener">Ver no vídeo ›</a></div>
<div class="cv"><canvas id="cv" width="1200" height="620"></canvas></div>
<div class="bar"><button id="pl">▶ Ver lance</button><button class="s" id="sl">Velocidade 1×</button><input type="range" id="rg" min="0" max="1000" value="0"><span id="tm" style="min-width:60px;text-align:right">0,0 s</span></div>
<div class="lg"><span><i style="background:#ff8a3d"></i>Equipa que ataca (→ baliza da direita)</span><span><i style="background:#5aa7ff"></i>Equipa que defende</span><span><i style="background:#fff"></i>Bola</span><span><i style="background:#ffd56e"></i>Quem tem a bola</span></div>
<div class="info"><div class="box"><h3>O que se vê no vídeo</h3><div id="nt"></div></div><div class="box"><h3>Guarda-redes</h3><div id="gr"></div></div></div></main>
<script>
const L=__DATA__,TIPOS=__TIPOS__,SUBS=__SUBS__,DESF=__DESF__;
const cv=document.getElementById('cv'),g=cv.getContext('2d');const M=40,S=28,OX=40,OY=30;const X=x=>OX+x*S,Y=y=>OY+y*S;
let cur=null,t=0,play=false,spd=1,last=0,flt='';
function rink(){g.fillStyle='#0b1a2e';g.fillRect(0,0,cv.width,cv.height);g.fillStyle='#1d4f8f';rr(X(0),Y(0),40*S,20*S,48);g.fill();g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=2;rr(X(0),Y(0),40*S,20*S,48);g.stroke();
 g.beginPath();g.moveTo(X(20),Y(0));g.lineTo(X(20),Y(20));g.stroke();g.beginPath();g.arc(X(20),Y(10),3*S,0,7);g.stroke();
 for(const s of [1,-1]){const gx=s>0?37.3:2.7,ax=s>0?31.9:2.7;g.strokeRect(X(s>0?31.9:2.7),Y(5.5),5.4*S,9*S);
  const px=s>0?31.9:8.1,fx=s>0?29.9:10.1;for(const q of [px,fx]){g.beginPath();g.arc(X(q),Y(10),3,0,7);g.fillStyle='#fff';g.fill();}
  g.fillStyle='rgba(0,0,0,.55)';g.fillRect(X(s>0?gx:gx-.9),Y(8.4),.9*S,3.2*S);g.strokeStyle='#ff9f43';g.lineWidth=3;g.beginPath();g.moveTo(X(gx),Y(8.4));g.lineTo(X(s>0?gx+.9:gx-.9),Y(8.4));g.lineTo(X(s>0?gx+.9:gx-.9),Y(11.6));g.lineTo(X(gx),Y(11.6));g.stroke();g.lineWidth=2;g.strokeStyle='rgba(255,255,255,.85)';}
}
function rr(x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();}
const lerp=(a,b,u)=>a+(b-a)*u,sm=u=>u*u*(3-2*u);
function kAt(l,tt){const K=l.k;if(tt<=K[0].t)return [K[0],K[0],0];for(let i=0;i<K.length-1;i++){if(tt<=K[i+1].t){const u=(tt-K[i].t)/((K[i+1].t-K[i].t)||1);return [K[i],K[i+1],sm(u)];}}const z=K[K.length-1];return [z,z,0];}
function pos(l,tt,side,i){const [a,b,u]=kAt(l,tt);const p=a[side][i]||a[side][0],q=b[side][i]||p;return [lerp(p[0],q[0],u),lerp(p[1],q[1],u)];}
function carrier(l,tt){let b=l.k[0].b;for(const k of l.k)if(k.t<=tt+1e-6)b=k.b;return b;}
function shotEnd(l){const r=(l.ev||[]).find(e=>e.r!=null);return r?r.t:l.k[l.k.length-1].t;}
function exp(l){if(l._x!=null)return l._x;const r=(l.ev||[]).find(e=>e.r!=null);l._x=!!(r&&l.k.some(k=>k.bola&&k.t>r.t));return l._x;}
function tEnd(l){return exp(l)?l.k[l.k.length-1].t+.6:shotEnd(l)+1.4;}
function lastShot(l){const r=(l.ev||[]).filter(e=>e.r!=null);return r.length?r[r.length-1]:null;}
function kBall(l,k){if(k.bola)return k.bola;const c=k.b;if(typeof c==='number'&&c>=0)return [k.A[c][0]+.45,k.A[c][1]+.25];if(typeof c==='string')return [k.D[+c.slice(1)][0]-.45,k.D[+c.slice(1)][1]+.25];return null;}
function ballX(l,tt){const K=l.k;const evs=l.ev||[];
 for(const e of evs)if(e.p&&tt>=e.t){const nx=K.find(k=>k.t>e.t);if(nx&&nx.bola)continue;const a=pos(l,e.t,'A',e.p[0]);const d=Math.hypot(pos(l,e.t+.35,'A',e.p[1])[0]-a[0],pos(l,e.t+.35,'A',e.p[1])[1]-a[1]);const dur=Math.max(.25,d/11);if(tt<e.t+dur){const u=(tt-e.t)/dur;const q=pos(l,e.t+dur,'A',e.p[1]);return [lerp(a[0],q[0],u),lerp(a[1],q[1],u)];}}
 if(tt<=K[0].t)return kBall(l,K[0]);for(let i=0;i<K.length-1;i++){if(tt<=K[i+1].t){const a=K[i],b=K[i+1];const u=(tt-a.t)/((b.t-a.t)||1);
   if(!a.bola&&!b.bola&&a.b===b.b){const c=a.b;if(typeof c==='number'&&c>=0){const p=pos(l,tt,'A',c);return [p[0]+.45,p[1]+.25];}if(typeof c==='string'){const p=pos(l,tt,'D',+c.slice(1));return [p[0]-.45,p[1]+.25];}}
   const p=kBall(l,a),q=kBall(l,b);if(!p||!q)return p||q;return [lerp(p[0],q[0],u),lerp(p[1],q[1],u)];}}
 return kBall(l,K[K.length-1]);}
function ball(l,tt){if(exp(l))return ballX(l,tt);const evs=l.ev||[];
 const sh=evs.find(e=>e.r!=null);if(sh&&tt>=sh.t){const p=pos(l,sh.t,'A',sh.r);const z=sh.z||'ce';const shooterY=p[1];
   let ty=10;if(z==='pc')ty=shooterY>10?11.3:8.7;else if(z==='pl')ty=shooterY>10?8.7:11.3;const tx=37.6;const u=Math.min(1,(tt-sh.t)/.32);
   if(l.desf==='golo'){return [lerp(p[0]+.4,tx,u),lerp(p[1],ty,u)];}
   const gx=36.4,gy=gk(l,sh.t)[1];if(u<1)return [lerp(p[0]+.4,gx,u),lerp(p[1],gy,u)];const v=Math.min(1,(tt-sh.t-.32)/.8);return [lerp(gx,gx-1.6,v),lerp(gy,gy+(shooterY>10?1.4:-1.4),v)];}
 for(const e of evs)if(e.p&&tt>=e.t){const a=pos(l,e.t,'A',e.p[0]),bb=pos(l,e.t+.35,'A',e.p[1]);const d=Math.hypot(bb[0]-a[0],bb[1]-a[1]);const dur=Math.max(.25,d/11);if(tt<e.t+dur){const u=(tt-e.t)/dur;const q=pos(l,e.t+dur,'A',e.p[1]);return [lerp(a[0],q[0],u),lerp(a[1],q[1],u)];}}
 const c=carrier(l,tt);if(typeof c==='number'&&c>=0){const p=pos(l,tt,'A',c);return [p[0]+.45,p[1]+.25];}
 if(typeof c==='string'&&c[0]==='d'){const p=pos(l,tt,'D',+c.slice(1));return [p[0]-.45,p[1]+.25];}
 const k0=l.k.find(k=>k.bola);if(k0&&tt<=k0.t+.01)return k0.bola;return null;}
function gk(l,tt){const b=(tt>0?ballRaw(l,tt):null)||[30,10];return [36.6-(b[0]>30?Math.min(.8,(b[0]-30)*.12):0),Math.max(8.8,Math.min(11.2,10+(b[1]-10)*.18))];}
let _br=0;function ballRaw(l,tt){if(_br)return null;_br=1;try{return ball(l,tt);}finally{_br=0;}}
function dot(x,y,c,r,ring,label){g.beginPath();g.arc(X(x),Y(y),r,0,7);g.fillStyle=c;g.fill();g.lineWidth=2;g.strokeStyle='rgba(0,0,0,.6)';g.stroke();if(ring){g.beginPath();g.arc(X(x),Y(y),r+5,0,7);g.strokeStyle='#ffd56e';g.lineWidth=3;g.stroke();}if(label){g.fillStyle='#fff';g.font='bold 12px Segoe UI';g.textAlign='center';g.fillText(label,X(x),Y(y)+4);}}
function draw(){rink();if(!cur)return;const l=cur,tt=t;const c=carrier(l,tt),sh=(l.ev||[]).find(e=>e.r!=null);
 for(let i=0;i<4;i++){if((l.ausD||[]).includes(i))continue;const p=pos(l,tt,'D',i);dot(p[0],p[1],'#5aa7ff',13,typeof c==='string'&&c==='d'+i,'');}
 for(let i=0;i<4;i++){if((l.ausA||[]).includes(i))continue;const p=pos(l,tt,'A',i);dot(p[0],p[1],'#ff8a3d',13,c===i&&!(sh&&tt>=sh.t),String(i+1));}
 const gp=gk(l,tt);dot(gp[0],gp[1],'#9b59ff',14,false,'GR');dot(3.2,10,'#ff8a3d',12,false,'GR');
 const b=ball(l,tt);if(b){g.beginPath();g.arc(X(b[0]),Y(b[1]),6,0,7);g.fillStyle='#fff';g.fill();g.strokeStyle='#000';g.lineWidth=1.5;g.stroke();}
 const ap=(l.ev||[]).find(e=>e.apito&&tt>=e.t&&tt<e.t+1);if(ap){g.fillStyle='#ffd56e';g.font='bold 22px Segoe UI';g.textAlign='left';g.fillText('Apito!',X(1),Y(1.6));}
 const ls=lastShot(l),rb=(l.ev||[]).find(e=>e.roubo),tl=exp(l)?(ls?ls.t+.35:(rb?rb.t:tEnd(l)-.8)):(sh?sh.t+.35:(rb?rb.t:tEnd(l)-.8));
 if(tt>=tl){g.fillStyle=l.desf==='golo'?'#7dff9b':'#ffd56e';g.font='bold 34px Segoe UI';g.textAlign='center';g.fillText(l.desf==='golo'?'GOLO':(DESF[l.desf]||'').toUpperCase(),X(20),Y(4));}
 document.getElementById('tm').textContent=tt.toFixed(1).replace('.',',')+' s';document.getElementById('rg').value=Math.round(1000*tt/tEnd(l));}
function sel(l){cur=l;t=0;play=false;document.getElementById('pl').textContent='▶ Ver lance';
 document.getElementById('tt').textContent=(TIPOS[l.tipo]||l.tipo)+(l.sub?' · '+(SUBS[l.sub]||l.sub):'')+' — '+(DESF[l.desf]||l.desf);
 document.getElementById('mt').textContent=l.id+' · '+l.jogo+' · '+l.liga+(l.min?' · '+l.min:'')+' · ataca '+(l.quem==='casa'?'a equipa da casa':'a equipa de fora')+((l.ausA||l.ausD)?' · '+(4-(l.ausA||[]).length)+' contra '+(4-(l.ausD||[]).length):'');
 const a=document.getElementById('yt');a.href='https://www.youtube.com/watch?v='+l.v+'&t='+Math.max(0,Math.floor(l.t))+'s';
 document.getElementById('nt').textContent=l.nota||'';document.getElementById('gr').textContent=l.gr||'';
 for(const li of document.querySelectorAll('li'))li.classList.toggle('on',li.dataset.id===l.id);draw();}
let fd='';function list(){const ul=document.getElementById('list');ul.innerHTML='';for(const l of L){if(flt&&l.tipo!==flt)continue;if(fd==='golo'&&l.desf!=='golo')continue;if(fd==='sem'&&l.desf==='golo')continue;const li=document.createElement('li');li.dataset.id=l.id;
 li.innerHTML='<b>'+l.id+' · '+(TIPOS[l.tipo]||l.tipo)+'<span class="tag '+(l.desf==='golo'?'tg':'td')+'">'+(DESF[l.desf]||l.desf)+'</span></b><span>'+(SUBS[l.sub]||l.sub||'')+' · '+l.jogo+'</span>';li.onclick=()=>sel(l);ul.appendChild(li);}}
function filters(){const f=document.getElementById('flt');const ts=[...new Set(L.map(l=>l.tipo))];const mk=(k,txt)=>{const b=document.createElement('button');b.textContent=txt;b.className=flt===k?'on':'';b.onclick=()=>{flt=k;filters();list();};f.appendChild(b);};f.innerHTML='';mk('','Todos ('+L.length+')');for(const k of ts)mk(k,(TIPOS[k]||k)+' ('+L.filter(l=>l.tipo===k).length+')');
 const f2=document.getElementById('flt2');f2.innerHTML='';for(const [k,txt] of [['','Golo e sem golo'],['golo','Só golos ('+L.filter(l=>l.desf==='golo').length+')'],['sem','Só sem golo ('+L.filter(l=>l.desf!=='golo').length+')']]){const b=document.createElement('button');b.textContent=txt;b.className=fd===k?'on':'';b.onclick=()=>{fd=k;filters();list();};f2.appendChild(b);}}
function loop(ts){if(play&&cur){const dt=Math.min(.05,(ts-last)/1000);t+=dt*spd;if(t>=tEnd(cur)){t=tEnd(cur);play=false;document.getElementById('pl').textContent='↻ Outra vez';}draw();}last=ts;requestAnimationFrame(loop);}
document.getElementById('pl').onclick=()=>{if(!cur)return;if(t>=tEnd(cur))t=0;play=!play;document.getElementById('pl').textContent=play?'❚❚ Pausa':'▶ Ver lance';};
document.getElementById('sl').onclick=e=>{spd=spd===1?.5:spd===.5?2:1;e.target.textContent='Velocidade '+String(spd).replace('.',',')+'×';};
document.getElementById('rg').oninput=e=>{if(!cur)return;t=tEnd(cur)*e.target.value/1000;draw();};
filters();list();sel(L[0]);requestAnimationFrame(loop);
</script></body></html>"""

vids = len({l["v"] for l in lances})
out = (HTML.replace("__DATA__", json.dumps(lances, ensure_ascii=False))
       .replace("__TIPOS__", json.dumps(TIPOS, ensure_ascii=False))
       .replace("__SUBS__", json.dumps(SUBS, ensure_ascii=False))
       .replace("__DESF__", json.dumps(DESF, ensure_ascii=False))
       .replace("__RESUMO__", resumo_html(lances))
       .replace("__N__", str(len(lances))).replace("__V__", str(vids)))
OUT.write_text(out, encoding="utf-8")
print(OUT, len(lances), "lances")
