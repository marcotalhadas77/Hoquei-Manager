"""V6.42 · Títulos (prévia aprovada versoes/previa_noticias.html, 3A + «opção extra»):
- títulos grandes (teu clube ou seleção, provas internacionais de clubes e seleções, 1.ª divisão e taças principais do
  teu país) têm notícia de festa: taça a brilhar, emblema/camisola a entrar, carimbo CAMPEÃO, confettis nas cores do
  vencedor (uma vez ao abrir, «↻ Ver de novo»), resultado da final e títulos no palmarés;
- títulos dos outros países (e divisões abaixo do teu país) deixam de ter notícia própria: juntam-se em
  «Campeões pelo mundo» às segundas-feiras (tabela prova · campeão · país · final · data);
- taças sem notícia de campeão (Taça de Portugal, Supertaça, Elite Cup, Copa del Rey…) passam a ter."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.42 · Títulos: festa e «Campeões pelo mundo» =====
const T42_INT=/WSE|Champions League|Continental Cup|Trophy|Pan-American|Sul-American|Copa do Brasil Internacional|Mundial|Intercontinental|mundo de clubes|campeão do mundo|Europeu|Montreux|Africano/i;
const T42_LOW=/2\.ª|3\.ª|Divisão|Plata|Bronce|Serie A2|Serie B|Nationale 2|Nationale 3|NLB|2\. Bundesliga|Regionalliga|Liga Regular|Oeste|regional|Counties|Sub-19|Juniores/i;
const T42_RX=/^(?:Está feito! |Campeões! |Troféu no museu: )?(.+?) (é campeão|é campeã|são campeões|sagra-se campeão|ganha (?:a|o|as|os)|conquista (?:a|o))( .*)?$/;
function t42S(){const S=state.t42??={wk:[],an:[],sa:[]};S.wk??=[];S.an??=[];S.sa??=[];return S;}
function t42Ctry(){try{if(state.unemployed)return u33Ctry();}catch{}return clubs[state.team]?.country??0;}
function t42Head(n){return String(n?.subj||String(n?.text??'').split(/[:!]|\.\s/)[0]).trim().replace(/[!.]+$/,'');}
function t42Parse(n){
  const head=t42Head(n);if(!head||/perde|falha|derrota/i.test(head))return null;
  const m=head.match(T42_RX);if(!m)return null;
  let who=m[1].trim(),cid=clubs.findIndex(c=>c?.name===who),nat=cid<0?countries.indexOf(who):-1;
  if(cid<0&&nat<0&&/^(A|O|Os|As) /.test(who)){who=who.replace(/^(A|O|Os|As) /,'');cid=clubs.findIndex(c=>c?.name===who);nat=cid<0?countries.indexOf(who):-1;}
  if(cid<0&&nat<0)return null;
  let comp=(m[3]??'').trim();
  if(/^(é|são|sagra-se) campe/.test(m[2]))comp=(m[2].replace(/^(é|são|sagra-se) /,'')+' '+comp).trim();
  comp=comp.replace(/^./,c=>c.toUpperCase());
  const all=(n.subj?n.subj+'. ':'')+(n.text??'');
  const sm=all.match(/(\d{1,2})\s*[–-]\s*(\d{1,2})(\s*\((?:g\.p\.|a\.p\.|pen\.)\))?/);
  let opp=null;
  if(cid>=0){let best='';for(let i=0;i<clubs.length;i++){const nm=clubs[i]?.name;if(i!==cid&&nm&&nm.length>best.length&&nm.length>3&&all.includes(nm)){best=nm;opp=i;}}}
  else{let best='';countries.forEach((c,i)=>{if(i!==nat&&c&&c.length>best.length&&all.includes(c)&&all.indexOf(c)>all.indexOf(who)+who.length){best=c;opp=i;}});}
  let score=sm?sm[1]+'–'+sm[2]+(sm[3]?' (g.p.)':''):null;
  if(!score&&cid>=0&&opp!=null){try{const g=[...gsAll()].reverse().find(x=>Number.isInteger(x.a)&&Number.isInteger(x.b)&&((x.home===cid&&x.away===opp)||(x.home===opp&&x.away===cid)));
    if(g){const et=g.extraTime??[0,0],ga=g.a+(et[0]??0),gb=g.b+(et[1]??0),w=g.home===cid?ga:gb,l=g.home===cid?gb:ga;score=w+'–'+l+(g.penalties||w===l?' (g.p.)':'');}}catch{}}
  if(nat>=0)comp=comp.replace(/ em [^,]+$/,'');
  if(/^Campe/.test(comp)){try{let best='';const L=[...leagues,...allCupEditions().map(c=>c.label),...Object.values(IT59_LBL??{})];for(const x of L)if(x&&x.length>best.length&&all.includes(x))best=x;if(best)comp=best;}catch{}}
  return {cid:cid>=0?cid:null,nat:nat>=0?nat:null,comp,head,score,opp,y:state.year};
}
function t42Big(p,n){
  if(p.nat!=null)return true;
  if(p.cid===state.team||n.mine)return true;
  try{const nt=nt21C();if(nt!=null&&p.nat===nt)return true;}catch{}
  if(T42_INT.test(p.comp)||T42_INT.test(p.head))return true;
  if(clubs[p.cid]?.country!==t42Ctry())return false;
  return !T42_LOW.test(p.comp+' '+p.head);
}
function t42Mark(p){const S=t42S(),k=(p.cid??'n'+p.nat)+'|'+p.comp+'|'+p.y;if(S.an.includes(k))return false;S.an.push(k);
  try{for(const c of allCupEditions())if(c.label&&(p.head.includes(c.label)||p.comp.includes(c.label))){const kk='cup|'+c.label+'|'+p.y;if(!S.an.includes(kk))S.an.push(kk);}}catch{}
  if(S.an.length>400)S.an.splice(0,S.an.length-400);return true;}
pushNews=(prev=>function(item,...a){
  const n=prev(item,...a);
  try{
    if(n&&n.id>0&&!n.t42w&&!n.t42&&state?.dailyNews?.includes(n)){
      const p=t42Parse(n);
      if(p){
        if(!t42Mark(p)){const i=state.dailyNews.indexOf(n);if(i>=0)state.dailyNews.splice(i,1);return n;}  // repetida
        if(t42Big(p,n))n.t42=p;
        else{const i=state.dailyNews.indexOf(n);if(i>=0)state.dailyNews.splice(i,1);t42S().wk.push({d:state.today,...p});}
      }
    }
  }catch(e){console.error(e);}
  return n;
})(pushNews);
// taças sem notícia própria do campeão
function t42Cups(){
  const S=t42S();
  for(const c of allCupEditions()){
    if(c?.champion==null||!clubs[c.champion]||c.v80||c.v82)continue;
    const k='cup|'+c.label+'|'+state.year;if(S.an.includes(k))continue;
    if(!S.init){S.an.push(k);continue;}
    const fin=[...(c.games??[])].reverse().find(g=>g.stage==='Final'&&Number.isInteger(g.a));
    const opp=fin?(fin.home===c.champion?fin.away:fin.home):null;
    let sc='';if(fin){const w=fin.home===c.champion?fin.a:fin.b,l=fin.home===c.champion?fin.b:fin.a;sc=' por '+w+'–'+l+(w===l?' (g.p.)':'');}
    pushNews({kind:'cup',mine:c.champion===state.team||opp===state.team,team:c.champion,subj:club(c.champion)+' ganha '+(/^(Taça|Supertaça|Copa|Coppa|Coupe|Elite)/.test(c.label)?'a ':'o ')+c.label,
      text:jrO(c.champion,true)+' venceu a final'+(opp!=null?' '+jrAo(opp):'')+sc+' e conquista '+(/^(Taça|Supertaça|Copa|Coppa|Coupe|Elite)/.test(c.label)?'a ':'o ')+c.label+'.'});
    if(!S.an.includes(k))S.an.push(k);
  }
  S.init=1;
}
function t42Week(day){
  const S=t42S();if(!S.wk.length)return;
  const L=S.wk.splice(0);
  const top=L.slice(0,3).map(r=>(r.cid!=null?club(r.cid):countries[r.nat])+' ('+r.comp+')');
  pushNews({kind:'cup',mine:false,t42w:L,subj:'Campeões pelo mundo: '+(L.length===1?'um título':L.length+' títulos')+' esta semana',
    text:'Os títulos decididos nos últimos dias noutros países e divisões: '+top.join(', ')+(L.length>3?' e mais '+(L.length-3)+'.':'.')});
}
moodDay=(prev=>function(day){prev(day);try{t42Cups();if(nwMonday(day))t42Week(day);}catch(e){console.error(e);}})(moodDay);
finishRound=(prev=>function(...a){const r=prev(...a);try{t42Cups();}catch(e){console.error(e);}return r;})(finishRound);
finishOpeningDay=(prev=>function(...a){const r=prev(...a);try{t42Cups();}catch(e){console.error(e);}return r;})(finishOpeningDay);
// ---- desenho ----
function t42Titles(p){try{if(p.cid!=null)return palmaresData(p.cid).reduce((s,m)=>s+m.w.length,0);if(p.nat!=null)return nt606Count(countries[p.nat]);}catch{}return null;}
function t42Cols(p){
  if(p.nat!=null){const c=NT607_COL[countries[p.nat]]??[];return [c[0]??'#ffd56e',c[1]??'#ffffff'];}
  let a='#ffd56e';try{a=crestTint(p.cid).club;}catch{}return [a,'#ffffff'];
}
function t42Hero(p){
  if(p.cid!=null){const s=crestFor(p.cid);return s?'<img class="t42-hero" src="'+s+'" alt="">':crestBadge(p.cid,96);}
  const nm=countries[p.nat],k=NT607_IMG?.[nm];
  return k?'<img class="t42-kit" src="'+k+'" alt="">':'<span class="t42-flag">'+flagIcon(nm)+'</span>';
}
function t42Side(id,nat){return nat?'<div>'+flagIcon(countries[id])+'<small>'+esc(countries[id])+'</small></div>':'<div>'+crestBadge(id,34)+'<small>'+esc(club(id))+'</small></div>';}
const T42_CUP='<svg class="t42-cup" viewBox="0 0 70 84" aria-hidden="true"><defs><linearGradient id="t42g" x1="0" x2="1"><stop offset="0" stop-color="#b8860b"/><stop offset=".5" stop-color="#ffe9a8"/><stop offset="1" stop-color="#b8860b"/></linearGradient></defs><path d="M14 6h42v14c0 16-9 27-21 29C23 47 14 36 14 20z" fill="url(#t42g)"/><path d="M14 10H4c0 12 6 20 14 22M56 10h10c0 12-6 20-14 22" fill="none" stroke="url(#t42g)" stroke-width="4"/><rect x="30" y="48" width="10" height="16" fill="url(#t42g)"/><rect x="18" y="64" width="34" height="8" rx="2" fill="url(#t42g)"/><rect x="14" y="72" width="42" height="8" rx="2" fill="#6b4e12"/></svg>';
function t42Fest(n){
  const p=n.t42,isN=p.nat!=null,col=t42Cols(p),tt=t42Titles(p);
  const season=p.y+'/'+String(p.y+1).slice(-2),hasY=/\b(19|20)\d\d\b/.test(p.comp);
  const score=p.score&&p.opp!=null?'<div class="t42-sc">'+t42Side(isN?p.nat:p.cid,isN)+'<b>'+esc(p.score.replace(' (g.p.)',''))+'</b>'+t42Side(p.opp,isN)+'</div>'+(/g\.p\./.test(p.score)?'<small class="t42-pen">Decidido nos penáltis</small>':''):'';
  return '<div class="t42-fest" data-t42="'+n.id+'" style="--t42c:'+col[0]+'"><button class="t42-again" data-t42-again="'+n.id+'">↻ Ver de novo</button>'+
    '<div class="t42-shine"></div><div class="t42-conf" data-c="'+esc(col.join(',')+',#ffd56e,#ffffff')+'"></div>'+T42_CUP+t42Hero(p)+
    '<div class="t42-stamp">'+(isN?'CAMPEÕES':'CAMPEÃO')+'</div><div class="t42-ttl">'+esc(p.comp)+(hasY?'':' · '+season)+'</div>'+score+'</div>'+
    '<div class="t42-mini"><div><small>Prova</small><b>'+esc(p.comp)+'</b></div>'+(hasY?'':'<div><small>Época</small><b>'+season+'</b></div>')+'<div><small>'+(isN?'Títulos da seleção':'Títulos do clube')+'</small><b>'+(tt==null?'—':tt)+'</b></div></div>';
}
function t42Week Html(){}
"""

JS = JS.replace("function t42Week Html(){}\n", "")

JS += r"""
function t42WeekHtml(n){
  const L=n.t42w??[];
  return '<div class="t42-wk"><table class="fx-table"><thead><tr><th>Prova</th><th>Campeão</th><th>País</th><th>Final</th><th>Data</th></tr></thead><tbody>'+
    L.map(r=>{const c=r.cid!=null&&clubs[r.cid];return '<tr><td>'+esc(r.comp)+'</td><td>'+(c?crestBadge(r.cid,22)+' <button class="plink" data-act="club" data-id="'+r.cid+'">'+esc(club(r.cid))+'</button>':esc(countries[r.nat]??''))+'</td><td>'+(c?flagIcon(countries[clubs[r.cid].country])+' '+esc(countries[clubs[r.cid].country]??''):'')+'</td><td>'+(r.score?esc(r.score)+(r.opp!=null&&clubs[r.opp]?' · '+esc(club(r.opp)):''):'—')+'</td><td>'+(r.d?new Date(r.d).toLocaleDateString('pt-PT',{day:'2-digit',month:'2-digit',timeZone:'UTC'}):'')+'</td></tr>';}).join('')+
    '</tbody></table></div>';
}
ibCard=(prev=>function(n){
  try{if(n?.t42)return t42Fest(n)+prev(n);if(n?.t42w)return t42WeekHtml(n);}catch(e){console.error(e);}
  return prev(n);
})(ibCard);
function t42Play(el){
  for(const c of el.querySelectorAll('.t42-conf')){c.innerHTML='';const cols=(c.dataset.c||'#ffd56e').split(',');
    for(let i=0;i<70;i++){const s=document.createElement('i');s.style.left=(Math.random()*100)+'%';s.style.background=cols[i%cols.length];
      s.style.setProperty('--d',(Math.random()*1.2).toFixed(2)+'s');s.style.setProperty('--t',(2+Math.random()*1.4).toFixed(2)+'s');c.appendChild(s);}}
  el.classList.remove('play');void el.offsetWidth;el.classList.add('play');
}
renderView=(prev=>function(){
  prev();
  try{
    for(const f of document.querySelectorAll('#app .t42-fest')){
      const body=f.closest('.ib-body');const mini=f.nextElementSibling?.classList?.contains('t42-mini')?f.nextElementSibling:null;
      if(body&&body.firstElementChild!==f){body.prepend(f);if(mini)f.after(mini);}
      const id=Number(f.dataset.t42),S=t42S();
      if(!S.sa.includes(id)){S.sa.push(id);if(S.sa.length>200)S.sa.splice(0,S.sa.length-200);t42Play(f);}
    }
  }catch(e){console.error(e);}
})(renderView);
window.addEventListener('click',e=>{const b=e.target.closest?.('[data-t42-again]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();const f=b.closest('.t42-fest');if(f)t42Play(f);},true);
"""

CSS = r"""
/* V6.42 · festa dos títulos */
.t42-fest{position:relative;overflow:hidden;border-radius:12px;margin:0 0 14px;padding:20px 20px 16px;text-align:center;
 background:radial-gradient(ellipse at 50% 0%,color-mix(in srgb,var(--t42c,#ffd56e) 30%,transparent),transparent 62%),linear-gradient(180deg,#1a1f2d,#0e1320);border:1px solid #ffd56e55}
.t42-cup{width:64px;height:78px;margin:0 auto -4px;display:block;filter:drop-shadow(0 4px 12px #ffd56e66)}
.t42-hero{width:92px;height:92px;object-fit:contain;display:block;margin:6px auto 4px}
.t42-fest .crest-badge{margin:6px auto 4px}
.t42-kit{width:120px;height:120px;object-fit:contain;display:block;margin:4px auto}
.t42-flag{display:block;margin:8px auto}.t42-flag .flag{width:72px;height:48px}
.t42-stamp{display:inline-block;font-weight:900;font-size:1.45rem;letter-spacing:.18em;color:#0b0f17;background:#ffd56e;padding:3px 16px;border-radius:6px;margin:6px 0 4px}
.t42-ttl{font-size:.78rem;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e;font-weight:800}
.t42-sc{display:flex;align-items:center;justify-content:center;gap:18px;margin-top:12px}
.t42-sc>b{font-size:1.9rem;color:#fff;letter-spacing:.04em}.t42-sc>div{display:flex;flex-direction:column;align-items:center;gap:4px}
.t42-sc small{color:#aab3c5;font-size:.72rem}.t42-sc .flag{width:34px;height:23px}.t42-pen{display:block;color:#aab3c5;margin-top:4px}
.t42-shine{position:absolute;inset:0;background:linear-gradient(105deg,transparent 40%,#ffffff22 50%,transparent 60%);transform:translateX(-100%);pointer-events:none}
.t42-conf{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.t42-conf i{position:absolute;top:-14px;width:8px;height:13px;border-radius:2px;opacity:0}
.t42-again{position:absolute;right:12px;top:12px;font:inherit;font-size:.72rem;background:#0b0f17cc;color:#ffd56e;border:1px solid #ffd56e66;border-radius:20px;padding:3px 10px;cursor:pointer;z-index:2}
.t42-fest.play .t42-shine{animation:t42shine 1.6s .5s ease-out 1 forwards}
.t42-fest.play .t42-hero,.t42-fest.play .t42-kit,.t42-fest.play .t42-flag,.t42-fest.play .crest-badge{animation:t42pop .8s cubic-bezier(.2,1.6,.4,1) 1 both}
.t42-fest.play .t42-stamp{animation:t42stamp .5s .6s cubic-bezier(.2,1.8,.4,1) 1 both}
.t42-fest.play .t42-cup{animation:t42cup 1.2s ease-in-out .2s 2}
.t42-fest.play .t42-conf i{animation:t42fall var(--t,2.6s) var(--d,0s) linear 1 forwards}
@keyframes t42shine{to{transform:translateX(100%)}}
@keyframes t42pop{0%{transform:scale(.2) rotate(-12deg);opacity:0}100%{transform:none;opacity:1}}
@keyframes t42stamp{0%{transform:scale(2.4);opacity:0}100%{transform:none;opacity:1}}
@keyframes t42cup{50%{transform:translateY(-6px) rotate(-4deg)}}
@keyframes t42fall{0%{opacity:1;transform:translateY(0) rotate(0)}85%{opacity:1}100%{opacity:0;transform:translateY(340px) rotate(540deg)}}
.t42-mini{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px;margin:0 0 14px}
.t42-mini>div{background:#0e1320;border:1px solid #ffffff12;border-radius:8px;padding:8px 10px}
.t42-mini small{display:block;color:#8a93a6;font-size:.68rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700}
.t42-wk{margin:4px 0 12px}.t42-wk .flag{width:20px;height:13px;vertical-align:middle}
@media (prefers-reduced-motion:reduce){.t42-fest.play *{animation:none!important}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.42 · festa dos títulos e Campeões pelo mundo")
