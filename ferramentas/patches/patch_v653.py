"""V6.53 · Animação na notícia da apresentação do treinador (pedido do utilizador com imagem: «faz uma animação
pequena na notícia de apresentação do treinador, sempre que há uma mudança»):
- faixa no topo da mensagem da assessoria de imprensa («X contrata Y como treinador», carreira nova e cada mudança
  de clube): emblema do clube com anel dourado, flashes das máquinas fotográficas, «NOVO TREINADOR», o nome do
  treinador a aparecer, clube · época · pavilhão e a camisola do clube a subir; luz a passar no fim;
- o mesmo na notícia «Novo selecionador de X» quando entras numa seleção (bandeira, camisola da seleção, federação
  e contrato);
- toca uma vez por notícia (a primeira vez que a abres); «↻ Ver de novo» repete."""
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
// ===== V6.53 · Animação na notícia da apresentação do treinador =====
function ap53S(){return state.ap53??=[];}
function ap53Season(n){
  const d=new Date(n?.day??state.today);if(isNaN(d))return '';
  const y=d.getUTCMonth()>=7?d.getUTCFullYear():d.getUTCFullYear()-1;return y+'/'+String(y+1).slice(-2);
}
function ap53Flashes(id){
  const r=lrRnd('ap53|'+id);let h='';
  for(let i=0;i<7;i++)h+='<i style="left:'+(4+r()*88).toFixed(1)+'%;top:'+(6+r()*70).toFixed(1)+'%;--d:'+(.12+i*.19+r()*.12).toFixed(2)+'s;--s:'+(40+r()*50).toFixed(0)+'px"></i>';
  return h;
}
function ap53Banner(n,o){
  return '<div class="ap53-box" data-ap53b="'+n.id+'"><div class="ap53" data-ap53="'+n.id+'" style="--c:'+o.col+'"><div class="ap53-sw"></div><div class="ap53-fl">'+ap53Flashes(n.id)+'</div>'+
    '<button type="button" class="ap53-again" data-ap53-again="'+n.id+'">↻ Ver de novo</button>'+
    '<div class="ap53-cr">'+o.crest+'</div>'+
    '<div class="ap53-tx"><span class="ap53-k">'+o.kick+'</span><b class="ap53-nm">'+esc(o.name)+'</b><small class="ap53-sub">'+o.sub.filter(Boolean).map(esc).join(' · ')+'</small></div>'+
    '<div class="ap53-kit">'+(o.kit??'')+'</div></div></div>';
}
function ap53Club(n){
  const A=n.ap,t=A.team;if(!clubs[t])return '';
  let col='#c8102e';try{col=crestTint(t).club||col;}catch{}
  let kit='';try{kit=lvKitImg(t);}catch{}
  let arena=null;try{arena=clubArenas.get(t)?.name??null;}catch{}
  return ap53Banner(n,{col,crest:crestBadge(t,84),kick:'NOVO TREINADOR',name:A.name||'Novo treinador',sub:[club(t),'Época '+ap53Season(n),arena],kit});
}
function ap53Nt(n){
  const N=n.ap53n,c=N?.c;if(!c)return '';
  const col=NT607_COL?.[c]?.[0]??'#2b3a4f',img=NT607_IMG?.[c];
  let fed='';try{fed=nt21Fed(c);}catch{}
  const fl='<span class="ap53-flag">'+(typeof cf50Flag==='function'?cf50Flag(c,96):flagIcon(c))+'</span>';
  return ap53Banner(n,{col,crest:fl,kick:'NOVO SELECIONADOR',name:N.name||'Selecionador',sub:[c,fed?fed.charAt(0).toUpperCase()+fed.slice(1):'',N.until?'Contrato até ao '+N.until:''],kit:img?'<img src="'+img+'" alt="">':''});
}
ibCard=(prev=>function(n){
  try{
    if(n?.ap)return ap53Club(n)+prev(n);
    if(n?.ap53n)return ap53Nt(n)+prev(n);
  }catch(e){console.error(e);}
  return prev(n);
})(ibCard);
// a notícia «Novo selecionador de X» guarda o nome e o contrato para a faixa
nt21Take=(prev=>function(c,how){
  const r=prev(c,how);
  try{const n=[...(state.dailyNews??[])].reverse().find(x=>x.kind==='nt91'&&/^Novo selecionador /.test(x.subj??'')&&!x.ap53n);
    if(n){let until='';try{until=nt20TargetLabel(state.nt20.m[c].t);}catch{}let name='';try{name=coachName(userCoach());}catch{}n.ap53n={c,name,until};}}catch(e){console.error(e);}
  return r;
})(nt21Take);
const AP53T={};
function ap53Play(el){el.classList.remove('play');void el.offsetWidth;el.classList.add('play');}
renderView=(prev=>function(){
  prev();
  try{
    for(const f of document.querySelectorAll('#app .ap53')){
      const box=f.parentElement,body=f.closest('.ib-body');if(body&&box&&body.firstElementChild!==box)body.prepend(box);
      const id=Number(f.dataset.ap53),S=ap53S();
      if(!S.includes(id)){S.push(id);if(S.length>60)S.splice(0,S.length-60);AP53T[id]=Date.now();ap53Play(f);}
      else if(Date.now()-(AP53T[id]??0)<700)ap53Play(f); // ecrã redesenhado logo a seguir: recomeça
    }
  }catch(e){console.error(e);}
})(renderView);
window.addEventListener('click',e=>{const b=e.target.closest?.('[data-ap53-again]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();const f=b.closest('.ap53');if(f)ap53Play(f);},true);
"""

CSS = r"""
/* ===== V6.53 · animação da apresentação do treinador ===== */
.ap53-box{margin:0 0 14px}
.ap53{position:relative;overflow:hidden;border-radius:12px;min-height:150px;display:grid;grid-template-columns:120px minmax(0,1fr) 140px;align-items:center;gap:18px;padding:12px 22px;
 background:radial-gradient(ellipse at 12% 50%,color-mix(in srgb,var(--c,#c8102e) 55%,transparent),transparent 58%),radial-gradient(ellipse at 92% 110%,color-mix(in srgb,var(--c,#c8102e) 35%,transparent),transparent 55%),linear-gradient(100deg,#151b29,#0b0f17 72%);
 border:1px solid #ffd56e44;box-shadow:inset 0 1px 0 #ffffff10}
.ap53-cr{position:relative;width:108px;height:108px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle,#ffffff14,transparent 70%);box-shadow:0 0 0 3px #ffd56e,0 0 22px #ffd56e55;z-index:1}
.ap53-cr .crest-badge{margin:0}
.ap53-flag img,.ap53-flag svg,.ap53-flag .flag{width:78px;height:52px;border-radius:5px;object-fit:cover;display:block}
.ap53-tx{position:relative;z-index:1;min-width:0}
.ap53-k{display:inline-block;font-weight:900;font-size:.72rem;letter-spacing:.2em;color:#0b0f17;background:#ffd56e;padding:3px 10px;border-radius:4px}
.ap53-nm{display:block;margin:8px 0 6px;font-size:2rem;line-height:1.05;font-weight:900;letter-spacing:.04em;text-transform:uppercase;color:#fff;text-shadow:0 3px 14px #000a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap53-sub{display:block;color:#c9d1e0;font-size:.85rem}
.ap53-kit{position:relative;z-index:1;align-self:end;height:132px;display:flex;align-items:flex-end;justify-content:center}
.ap53-kit img,.ap53-kit svg{max-width:132px;max-height:132px;object-fit:contain;filter:drop-shadow(0 6px 14px #000a)}
.ap53-sw{position:absolute;inset:0;background:linear-gradient(105deg,transparent 38%,#ffffff26 50%,transparent 62%);transform:translateX(-110%);pointer-events:none;z-index:2}
.ap53-fl{position:absolute;inset:0;pointer-events:none;z-index:2}
.ap53-fl i{position:absolute;width:var(--s,60px);height:var(--s,60px);margin:calc(var(--s,60px)/-2) 0 0 calc(var(--s,60px)/-2);border-radius:50%;background:radial-gradient(circle,#fff 0,#ffffffcc 18%,#ffffff33 45%,transparent 70%);opacity:0}
.ap53-again{position:absolute;right:170px;top:10px;font:inherit;font-size:.7rem;background:#0b0f17cc;color:#ffd56e;border:1px solid #ffd56e66;border-radius:20px;padding:3px 10px;cursor:pointer;z-index:3}
.ap53.play{animation:ap53in .5s ease-out 1 both}
.ap53.play .ap53-cr{animation:ap53pop .8s .15s cubic-bezier(.2,1.6,.4,1) 1 both,ap53ring 1.6s 1s ease-out 1}
.ap53.play .ap53-k{animation:ap53slide .45s .55s ease-out 1 both}
.ap53.play .ap53-nm{animation:ap53wipe .75s .75s cubic-bezier(.6,0,.2,1) 1 both}
.ap53.play .ap53-sub{animation:ap53up .5s 1.25s ease-out 1 both}
.ap53.play .ap53-kit{animation:ap53kit .8s .9s cubic-bezier(.2,1.3,.4,1) 1 both}
.ap53.play .ap53-fl i{animation:ap53flash .32s var(--d,0s) ease-out 1 both}
.ap53.play .ap53-sw{animation:ap53sweep 1.1s 1.7s ease-out 1 forwards}
@keyframes ap53in{0%{opacity:0;transform:scale(.98)}100%{opacity:1;transform:none}}
@keyframes ap53pop{0%{opacity:0;transform:scale(.3) rotate(-14deg)}100%{opacity:1;transform:none}}
@keyframes ap53ring{0%{box-shadow:0 0 0 3px #ffd56e,0 0 0 0 #ffd56eaa}100%{box-shadow:0 0 0 3px #ffd56e,0 0 0 22px #ffd56e00}}
@keyframes ap53slide{0%{opacity:0;transform:translateX(-30px)}100%{opacity:1;transform:none}}
@keyframes ap53wipe{0%{clip-path:inset(0 100% 0 0);opacity:.2}100%{clip-path:inset(0 0 0 0);opacity:1}}
@keyframes ap53up{0%{opacity:0;transform:translateY(8px)}100%{opacity:1;transform:none}}
@keyframes ap53kit{0%{opacity:0;transform:translateY(60px) rotate(6deg)}100%{opacity:1;transform:none}}
@keyframes ap53flash{0%{opacity:0;transform:scale(.4)}35%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(1.25)}}
@keyframes ap53sweep{to{transform:translateX(110%)}}
.ap53-box{container-type:inline-size;container-name:ap53}
@container ap53 (max-width:720px){.ap53{grid-template-columns:84px minmax(0,1fr) 96px;gap:12px;padding:10px 14px}.ap53-cr{width:78px;height:78px}.ap53-cr .crest-badge{width:60px!important;height:60px!important}.ap53-flag img,.ap53-flag svg,.ap53-flag .flag{width:58px;height:39px}.ap53-nm{font-size:1.45rem;white-space:normal}.ap53-sub{font-size:.78rem}.ap53-kit{height:100px}.ap53-kit img,.ap53-kit svg{max-width:96px;max-height:96px}.ap53-again{right:118px}}
@media (prefers-reduced-motion:reduce){.ap53.play,.ap53.play *{animation:none!important}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
