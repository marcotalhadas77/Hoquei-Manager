"""V5.21 · Fichas com substituições, adversário que roda sempre, botões nas notícias (pedidos do utilizador com imagens).
- Fichas dos outros jogos («ou não houve substituições ou não há nota»): as trocas que os treinadores fazem durante os
  jogos simulados ficam registadas (`g.sh.s` = [[min, lado, sai, entra]]) e quem entrou recebe nota (antes só tinha nota
  quem teve a bola várias vezes). A ficha mostra «Substituições» e, nas equipas, ↑ minuto em quem entrou, ↓ em quem saiu;
  suplentes que não jogaram ficam apagados. Os teus jogos também mostram as substituições (eventos do jogo ao vivo).
- Treinador adversário no teu jogo («aos 30 e tal minutos o treinador adversário não mexeu na equipa»): não rodava
  enquanto um jogador dele estava a cumprir castigo (azul/expulsão). Agora roda na mesma; o castigado continua de fora.
- Antevisão/resumo da jornada: os dois botões «Jogos ›» e «Classificação ›» abriam o mesmo painel → um só «Ver competição ›».
- Aviso da numeração com botão «Escolher os números ›» (abre Plantel › Numeração)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# adversário roda mesmo com um jogador a cumprir castigo (aiRotateLive já não tira o castigado)
once("if(aiRotateMinute(live)&&\n    !live.opponent.some(id=>isSuspended(live,id)))rotateAI(live.opponentCalled,live.opponent,live);",
     "if(aiRotateMinute(live))rotateAI(live.opponentCalled,live.opponent,live);", "queueMinute")

# um só botão na antevisão/resumo da jornada
once("return '<div class=\"jr-btns\"><button '+a+'>Jogos ›</button><button '+a+'>Classificação ›</button></div>';",
     "return '<div class=\"jr-btns\"><button '+a+'>Ver competição ›</button></div>';", "jrNavBtns")

JS = r"""
// ===== V5.21 · Substituições e notas nas fichas, botão da numeração =====
// substituições dos jogos simulados (rotateAI sem jogo ao vivo troca ids no cinco a cada 10 minutos)
const GS21=new WeakMap();
rotateAI=(prev=>function(ids,five,live=null){
  const C=GS.cur;
  if(live||!C||!five?.length)return prev(ids,five,live);
  const before=five.slice();
  const r=prev(ids,five,live);
  try{
    const n=(GS21.get(five)??0)+1;GS21.set(five,n);
    const t=state.players[five[0]]?.team,s=t===C.home?0:t===C.away?1:-1;
    if(s>=0){C.subs??=[];for(let i=0;i<five.length;i++)if(five[i]!==before[i])C.subs.push([Math.max(1,n*10-Math.floor(Math.random()*4)),s,before[i],five[i]]);}
  }catch(e){console.error(e);}
  return r;
})(rotateAI);
// quem jogou e não teve a bola vezes suficientes recebe nota na mesma (cinco inicial e quem entrou)
plRatings=(prev=>function(g){
  const out=prev(g),C=GS.cur;
  try{
    if(!C||g.home!==C.home||g.away!==C.away||g.events?.some?.(e=>e.type==='sub'))return out;
    const have=new Set(out.map(x=>x.id)),played=new Set();
    for(const L of C.lin??[])for(const id of L?.[0]??[])played.add(id);
    for(const x of C.subs??[])played.add(x[3]);
    for(const id of played){
      const p=state.players[id];if(!p||have.has(id)||p.role==='GR'||![g.home,g.away].includes(p.team))continue;
      const gf=p.team===g.home?g.a:g.b,ga=p.team===g.home?g.b:g.a,w=gf>ga?.3:gf<ga?-.3:0;
      const r=5.9+w+(Math.random()-.5)*.7;
      out.push({id,team:p.team,name:p.name,role:p.role,r:Math.round(plClamp(r,3,10)*10)/10,g:0,a:0,sv:0,s:{}});
    }
    out.sort((x,y)=>y.r-x.r);
  }catch(e){console.error(e);}
  return out;
})(plRatings);
gsStore=(prev=>function(g,C){
  prev(g,C);
  try{if(g.sh&&C.subs?.length)g.sh.s=C.subs.slice();}catch(e){console.error(e);}
})(gsStore);
gsData=(prev=>function(g){
  const D=prev(g);
  try{
    if(Array.isArray(g.events)){
      const ids=s=>[...(D.lin[s]?.[0]??[]),...(D.lin[s]?.[1]??[])];
      const byName=(s,nm)=>ids(s).find(id=>state.players[id]?.name===nm)??null;
      D.subs=g.events.filter(e=>e.type==='sub').map(e=>{const s=e.team===g.home?0:1;return {m:e.minute??0,s,o:byName(s,e.out),i:byName(s,e.in),on:e.out,inn:e.in};});
    }else D.subs=(g.sh?.s??[]).map(x=>({m:x[0],s:x[1],o:x[2],i:x[3]}));
  }catch(e){console.error(e);D.subs=[];}
  return D;
})(gsData);
gsHtml=(prev=>function(g,lim=Infinity){
  const html=prev(g,lim);
  try{
    const subs=(gsData(g).subs??[]).filter(x=>x.m<=lim).sort((a,b)=>a.m-b.m);
    if(!subs.length)return html;
    const tpl=document.createElement('template');tpl.innerHTML=html;
    const box=tpl.content.querySelector('.gs-box');if(!box)return html;
    const nm=(id,name)=>{const p=state.players[id];return p?esc(p.name):esc(name??'—');};
    const rows=subs.map(x=>{
      const t='<span class="gs-sub"><i class="in">↑</i>'+nm(x.i,x.inn)+' <i class="out">↓</i>'+nm(x.o,x.on)+'</span>';
      return '<div class="gs-ev"><span class="h">'+(x.s===0?t:'')+'</span><b>'+Math.max(1,Math.round(x.m))+'′</b><span class="a">'+(x.s===1?t:'')+'</span></div>';
    }).join('');
    const sec=document.createElement('section');sec.className='gs-sec gs-subsec';
    sec.innerHTML='<details open><summary><h4>Substituições <small>'+subs.length+'</small></h4></summary>'+rows+'</details>';
    const lin=box.querySelector('.gs-lin')?.closest('.gs-sec');
    if(lin)box.insertBefore(sec,lin);else box.appendChild(sec);
    // marcas nas equipas: ↑ minuto em quem entrou, ↓ em quem saiu, suplentes que não jogaram apagados
    const firstIn=new Map(),firstOut=new Map();
    for(const x of subs){if(x.i!=null&&!firstIn.has(x.i))firstIn.set(x.i,x.m);if(x.o!=null&&!firstOut.has(x.o))firstOut.set(x.o,x.m);}
    for(const li of box.querySelectorAll('.gs-lin li')){
      const b=li.querySelector('[data-player]');if(!b)continue;
      const id=Number(b.dataset.player),span=li.querySelector('.nm');if(!span)continue;
      const bench=li.parentElement?.previousElementSibling?.textContent==='Suplentes';
      if(firstIn.has(id)&&bench)span.insertAdjacentHTML('beforeend',' <small class="gs-in">↑'+Math.max(1,Math.round(firstIn.get(id)))+'′</small>');
      else if(firstOut.has(id)&&!bench)span.insertAdjacentHTML('beforeend',' <small class="gs-out">↓'+Math.max(1,Math.round(firstOut.get(id)))+'′</small>');
      else if(bench&&state.players[id]?.role!=='GR')li.classList.add('gs-unused');
    }
    return tpl.innerHTML;
  }catch(e){console.error(e);return html;}
})(gsHtml);
// aviso da numeração com botão
newsButtons=(prev=>function(n){
  const h=prev(n);
  try{
    if(n?.kind==='club'&&n.mine&&/escolher a numeração/i.test(n.text??'')&&numbersOpen()&&state.numbersConfirmed!==state.year)
      return h+'<div class="news-actions"><button data-act="open-pending" data-view="numbers">Escolher os números ›</button></div>';
  }catch(e){console.error(e);}
  return h;
})(newsButtons);
"""
CSS = r"""
/* ===== V5.21 · Substituições nas fichas ===== */
.gs-subsec details>summary{list-style:none;cursor:pointer}
.gs-subsec details>summary::-webkit-details-marker{display:none}
.gs-subsec h4 small{color:#9aa4b2;font-weight:400;margin-left:6px}
.gs-sub i{font-style:normal;font-weight:700;margin:0 3px}
.gs-sub i.in,.gs-lin .gs-in{color:#7ee2a0}
.gs-sub i.out,.gs-lin .gs-out{color:#ff8a7a}
.gs-lin li.gs-unused{opacity:.45}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
