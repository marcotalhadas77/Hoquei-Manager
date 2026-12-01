"""V4.79 · O ecrã do jogo ao jeito do CM4 (pedidos do utilizador; CM4 lido com o REA/leitura estática dos textos do
programa: painéis MATCH_TIME_BOX, MATCH_HIGHLIGHTS_PANEL, MATCH_PITCH_PANEL, MATCH_KEY_INCIDENT, modos «Only Commentary /
Highlights / Extended / Full Match», fases «Kick Off / First Half / Half Time / Second Half», «Score at half time»).
- O relato e o resultado já não se adiantam ao lance: enquanto a pista mostra (ou vai mostrar) um lance, todo o ecrã
  (resultado, aviso de golo, faixa do relato, fichas, estatísticas) fica no momento antes desse lance (`lvHoldIndex`); quando
  o desenho acaba, o ecrã atualiza-se.
- Destaques como no CM4: em modo automático (`LV.auto`, ligado por defeito e ao escolher Pista ou Resumo) a zona central mostra
  a Pista só quando há um lance para mostrar e volta sozinha ao Resumo quando não há; escolher Estatísticas, Notas, Relato
  ou Outros jogos fixa esse separador.
- Relógio: conta os segundos desde o pontapé de saída (00:00 → 25:00 → 50:00) entre os minutos de jogo (`LV.lastTick`) e
  pára aos 25:00 para o intervalo (palestra automática, «Intervalo», carrega em «Continuar» para a 2.ª parte)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("if(b.dataset.lv==='tab'){LV.tab=b.dataset.t;render();}",
     "if(b.dataset.lv==='tab'){LV.tab=b.dataset.t;LV.auto=LV.tab==='pista'||LV.tab==='resumo';render();}", "tab-auto")

JS = r"""
// ===== V4.79 · Ecrã do jogo ao jeito do CM4: destaques, relato no tempo certo e relógio =====
LV.auto=true;
const lvIsLance=e=>['goal','chance','miss','direct'].includes(e?.type)&&!(e.type==='goal'&&e.direct);
function lvShowsPista(){return !p2Set().off&&lvSpeed()!==8&&(LV.auto||LV.tab==='pista');}
// primeiro acontecimento ainda por mostrar na pista (tudo a partir dele fica escondido até o desenho acabar)
function lvHoldIndex(live){
  if(!live?.events||!lvShowsPista())return live?.events?.length??0;
  let idx=live.events.length;
  if(P2.match===live){for(let i=P2.seen;i<live.events.length;i++)if(lvIsLance(live.events[i])){idx=Math.min(idx,i);break;}}
  const pend=[];if(P2.lance&&!P2.lance.done&&P2.lance.ev)pend.push(P2.lance.ev);for(const L of P2.queue)if(L.ev)pend.push(L.ev);
  for(const e of pend){const i=live.events.indexOf(e);if(i>=0)idx=Math.min(idx,i);}
  return idx;
}
function lvLanceSoon(live){
  if(!live||!lvShowsPista())return false;
  if(P2.lance&&(!P2.lance.done||performance.now()-(P2.lance.doneAt??0)<1300))return true;
  if(P2.queue.length)return true;
  if(P2.match===live)for(let i=P2.seen;i<live.events.length;i++)if(lvIsLance(live.events[i]))return true;
  return false;
}
p2Build=(prev=>function(live,e){const L=prev(live,e);if(L)L.ev=e;return L;})(p2Build);
lv2View=(prev=>function(live){
  if(LV.auto&&!live.so)LV.tab=lvLanceSoon(live)?'pista':'resumo';
  const hold=lvHoldIndex(live),evs=live.events,a0=live.a,b0=live.b;let h;
  if(hold<evs.length){
    const later=evs.slice(hold).filter(e=>e.type==='goal');
    live.a-=later.filter(e=>e.team===live.home).length;live.b-=later.filter(e=>e.team===live.away).length;live.events=evs.slice(0,hold);
  }
  try{h=prev(live);}finally{live.events=evs;live.a=a0;live.b=b0;}
  if(atHalfTime(live)&&!live.et)h=h.replace(/(<span class="lv2-status[^"]*">)[^<]*(<\/span>)/,'$1Intervalo$2').replace('▶ Continuar','▶ 2.ª parte');
  return h;
})(lv2View);
lvTicker=(prev=>function(live){
  const hold=lvHoldIndex(live);if(hold>=live.events.length)return prev(live);
  return prev(Object.assign(Object.create(Object.getPrototypeOf(live)),live,{events:live.events.slice(0,hold)}));
})(lvTicker);
// quando o desenho acaba, o ecrã mostra o lance (relato, resultado) e depois volta ao resumo
p2Step=(prev=>function(L,dt){
  const was=L?.done;prev(L,dt);
  if(L&&!was&&L.done){setTimeout(()=>{try{if(state?.match)render();}catch{}},60);setTimeout(()=>{try{if(state?.match&&LV.auto)render();}catch{}},1400);}
})(p2Step);
// intervalo: o relógio pára aos 25:00; a 2.ª parte começa quando carregares em «Continuar»
lvStep=(prev=>function(live){
  if(!live.et&&!live.so&&atHalfTime(live)&&!live.htStop){
    if(live.halfTimeTalk==null){try{giveTeamTalk(lvTalkIndex());}catch(e){console.error(e);}}
    live.htStop=true;LV.paused=true;LV.lastTick=0;return render();
  }
  LV.lastTick=performance.now();
  return prev(live);
})(lvStep);
// relógio a contar os segundos entre os minutos de jogo
setInterval(()=>{
  try{
    const live=state?.match,el=document.querySelector('.lv2 .bug-clock b');if(!live||!el||live.et||live.so)return;
    let f=0;if(!LV.paused&&LV.lastTick&&!atHalfTime(live)&&live.minute<matchLength)f=Math.min(.98,(performance.now()-LV.lastTick)/(LV_DELAY[lvSpeed()]||1500));
    el.textContent=formatClock(Math.min(matchLength*60,Math.floor((live.minute+f)*60)));
  }catch{}
},200);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
