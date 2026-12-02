"""V4.99 · Tática: posições fixas e arrastar jogadores (pedido do utilizador: «não dá para arrastar o jogador em vez de o
escolher? é que quando faço substituições na tática parece que troca tudo»):
- As posições ficam fixas: quem entra fica no lugar de quem sai (antes, a cada troca o jogo voltava a escolher as bases
  e o pivô pelos atributos e mexia nos outros). Só se volta a arrumar quando se muda de sistema.
- Arrastar e largar, antes do jogo e durante o jogo:
  · um suplente (na coluna dos suplentes ou na tabela) largado dentro da pista, em cima ou perto de um jogador (conta o
    mais próximo), ou em cima de uma linha da tabela → entra para o lugar dele (durante o jogo é uma substituição, com as mesmas regras de sempre);
  · dois jogadores em pista → trocam de posição;
  · antes do jogo também dá para trazer um jogador de fora da convocatória.
- As listas da tabela continuam a funcionar."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V4.99 · Tática: posições fixas e arrastar jogadores =====
TQ.ctx=null;
tqLivePage=(prev=>function(live){TQ.ctx=live;try{return prev(live);}finally{TQ.ctx=null;}})(tqLivePage);
tqAssign=(prev=>function(plan,five){
  const ctx=TQ.ctx??state,sys=plan?.organizedAttack;
  const sk=five.slice(1).filter(Boolean),ids=sk.map(p=>p.id);
  const pos=TQ_POS[sys]??TQ_POS.square;
  const m=ctx.tqSlots;
  if(!m||m.sys!==sys||!Array.isArray(m.ids)||m.ids.length!==pos.length){
    const res=prev(plan,five);ctx.tqSlots={sys,ids:res.map(s=>s.p?.id??null)};return res;}
  const keep=m.ids.map(id=>ids.includes(id)?id:null),fresh=ids.filter(id=>!keep.includes(id));
  for(let i=0;i<keep.length;i++)if(keep[i]==null&&fresh.length)keep[i]=fresh.shift();
  m.ids=keep;
  return pos.map((q,i)=>({short:q[0],label:q[1],x:q[2],y:q[3],p:keep[i]!=null?state.players[keep[i]]:null}));
})(tqAssign);
// arrastar e largar
function tqDndMark(){
  try{
    const page=document.querySelector('.tq-page');if(!page)return;
    const pid=el=>el.querySelector('[data-player]')?.dataset.player??el.querySelector('select[data-sub],select[data-callup]')?.value??'';
    for(const el of page.querySelectorAll('.tq-rink .tq-slot,.tq-bench .tq-sub,.tq-table tbody tr.tq-start,.tq-table tbody tr.tq-bench-row,.tq-table tbody tr.tq-out')){
      const id=pid(el);if(!id)continue;el.dataset.dnd=id;el.draggable=true;}
  }catch(e){console.error(e);}
}
renderView=(prev=>function(){prev();tqDndMark();})(renderView);
function tqSwapSlots(ctx,a,b){const m=ctx.tqSlots;if(!m)return false;const i=m.ids.indexOf(a),j=m.ids.indexOf(b);if(i<0||j<0)return false;[m.ids[i],m.ids[j]]=[m.ids[j],m.ids[i]];return true;}
function tqDrop(src,dst){
  if(!src||!dst||src===dst)return;
  const live=document.querySelector('.tq-live')?state.match:null,P=state.players;
  if(!P[src]||!P[dst]||P[src].team!==state.team||P[dst].team!==state.team)return;
  if(live){
    const inF=id=>live.five.includes(id);
    if(inF(src)&&inF(dst)){if(P[src].role!=='GR'&&P[dst].role!=='GR'&&tqSwapSlots(live,src,dst)){save();render();}return;}
    let out=inF(dst)?dst:inF(src)?src:null,inc=out===dst?src:dst;if(out==null)return;
    const i=live.five.indexOf(out),o=P[out],n=P[inc];
    if(live.pendingChance||live.pendingDirect||inc===live.extraAttacker||i===0&&extraSkater(live)||!live.called.includes(inc)||!canEnterLive(n,live)||isSuspended(live,out)||isSuspended(live,inc)||(n.role==='GR')!==(o.role==='GR'))
      return message('Esta substituição não é possível agora.');
    substituteLive(live,live.five,i,n);commit();return;
  }
  const call=callupSlots(),fi=id=>call.indexOf(id);
  if(fi(src)>0&&fi(src)<5&&fi(dst)>0&&fi(dst)<5){if(tqSwapSlots(state,src,dst)){save();render();}return;}
  if(fi(dst)>=0)changeCallup(fi(dst),src);else if(fi(src)>=0)changeCallup(fi(src),dst);
}
let tqDragId=null;
document.addEventListener('dragstart',e=>{const el=e.target.closest?.('.tq-page [data-dnd]');if(!el)return;tqDragId=Number(el.dataset.dnd);try{e.dataTransfer.setData('text/plain',String(tqDragId));e.dataTransfer.effectAllowed='move';}catch{}el.classList.add('tq-dragging');});
document.addEventListener('dragend',()=>{tqDragId=null;document.querySelectorAll('.tq-dragging,.tq-drop').forEach(x=>x.classList.remove('tq-dragging','tq-drop'));});
// largar em qualquer sítio da pista: conta o jogador mais próximo do sítio onde se larga
function tqNearSlot(e){
  const rink=e.target.closest?.('.tq-page .tq-rink');if(!rink)return null;
  let best=null,bd=1e9;for(const s of rink.querySelectorAll('.tq-slot[data-dnd]')){const r=s.querySelector('.tq-shirt')?.getBoundingClientRect()??s.getBoundingClientRect();
    const d=Math.hypot(e.clientX-(r.left+r.width/2),e.clientY-(r.top+r.height/2));if(d<bd){bd=d;best=s;}}
  return best;
}
document.addEventListener('dragover',e=>{const el=e.target.closest?.('.tq-page [data-dnd]')??tqNearSlot(e);if(!el||tqDragId==null)return;e.preventDefault();document.querySelectorAll('.tq-drop').forEach(x=>x!==el&&x.classList.remove('tq-drop'));el.classList.add('tq-drop');});
document.addEventListener('drop',e=>{const el=e.target.closest?.('.tq-page [data-dnd]')??tqNearSlot(e);if(!el||tqDragId==null)return;e.preventDefault();const src=tqDragId;tqDragId=null;try{tqDrop(src,Number(el.dataset.dnd));}catch(err){console.error(err);}});
"""
CSS = r"""
/* ===== V4.99 · Arrastar jogadores na Tática ===== */
.tq-page [data-dnd]{cursor:grab}
.tq-page [data-dnd].tq-dragging{opacity:.45}
.tq-page .tq-slot.tq-drop .tq-shirt{box-shadow:0 0 0 4px #ffd56e,0 3px 8px #0008}
.tq-page .tq-sub.tq-drop,.tq-page tr.tq-drop td{outline:2px solid #ffd56e;outline-offset:-2px;background:#ffd56e1a}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
