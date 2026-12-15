"""V6.68 — atas da direção com outro aspeto (prévia aprovada `versoes/previa_atas_direcao.html`, «Aprovo, avança»).

A ata de cada reunião com a direção (Caixa de correio, `n.bm64`) deixa de ser uma tabela com texto corrido:
- faixa na cor do clube com o emblema, «Ata n.º N · Gabinete do presidente», o pedido e um carimbo inclinado com a
  decisão (verde aprovado/renovado, dourado com condição/proposta, laranja em parte, vermelho recusado);
- 2 a 4 números à vista (o que pediste e o que mudou: verba, limite salarial, lugares, custo, objetivo…);
- a condição numa caixa própria com o que ganhas se cumprires, o que perdes se falhares e o estado (por cumprir,
  cumprida, falhada);
- a conversa em balões (pergunta do presidente e a tua resposta lado a lado, reação por baixo);
- o «Porquê» em A favor / Sem peso / Contra com uma barra do peso de cada lado, o próximo pedido do mesmo tipo e a
  confiança da direção no dia da reunião (atas novas).
As mensagens de depois da reunião (obras do pavilhão e das instalações de treino concluídas, condição cumprida ou
falhada, outra metade da verba entrou ou não) ganham o mesmo aspeto (`n.bm68`) com o botão «Ver a ata da reunião ›».
Na lista da Caixa de correio cada uma tem uma etiqueta com a decisão.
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


# dados das mensagens de depois da reunião (4.º argumento do bm64Note)
once("""bm64Note(w.team,'Obras do pavilhão concluídas','A bancada nova está pronta: o pavilhão '+jrDo(w.team)+' passa de '+cap.toLocaleString('pt-PT')+' para '+nw.toLocaleString('pt-PT')+' lugares a partir do próximo jogo em casa.');""",
     """bm64Note(w.team,'Obras do pavilhão concluídas','A bancada nova está pronta: o pavilhão '+jrDo(w.team)+' passa de '+cap.toLocaleString('pt-PT')+' para '+nw.toLocaleString('pt-PT')+' lugares a partir do próximo jogo em casa.',{t:'pav',a:cap,b:nw,cost:w.cost,n0:w.n0,d:w.start});""", "pav")
once("""bm64Note(w.team,'Obras nas instalações de treino concluídas','As condições de treino '+jrDo(w.team)+' passam a '+state.facil[own]+' estrelas.');""",
     """bm64Note(w.team,'Obras nas instalações de treino concluídas','As condições de treino '+jrDo(w.team)+' passam a '+state.facil[own]+' estrelas.',{t:'tr',a:f,b:state.facil[own],cost:w.cost,d:w.start});""", "tr")
once("""bm64Note(c.team,'Verba: a outra metade não entrou','Não houve venda até '+bm64D(c.end)+', por isso a outra metade da verba ('+cash(c.rest)+') não entrou, como ficou na ata.');""",
     """bm64Note(c.team,'Verba: a outra metade não entrou','Não houve venda até '+bm64D(c.end)+', por isso a outra metade da verba ('+cash(c.rest)+') não entrou, como ficou na ata.',{t:'sale0',rest:c.rest,end:c.end,req:c.req,d:c.d});""", "sale0")
once("""(ok?'A direção está satisfeita (confiança +'+c.ok+(c.rep?', reputação +'+c.rep:'')+').':'A direção não esquece (confiança −'+c.fail+').'));""",
     """(ok?'A direção está satisfeita (confiança +'+c.ok+(c.rep?', reputação +'+c.rep:'')+').':'A direção não esquece (confiança −'+c.fail+').'),{t:'cond',ok,pos:pos??null,txt:c.txt,okv:c.ok,fail:c.fail,rep:c.rep??0,end:!!end,d:c.d});""", "cond")
once("""bm64Note(c.team,'Venda feita: entrou a outra metade da verba','Como ficou na ata, a venda trouxe a outra metade da verba: mais '+cash(c.rest)+'.');""",
     """bm64Note(c.team,'Venda feita: entrou a outra metade da verba','Como ficou na ata, a venda trouxe a outra metade da verba: mais '+cash(c.rest)+'.',{t:'sale1',rest:c.rest,req:c.req,fee,d:c.d});""", "sale1")

JS = r"""
// ===== V6.68 · atas da direção com outro aspeto =====
const BM68={p:null};
const BM68_TAG={pos:'ok',gold:'cond',warn:'part',neg:'no'};
function bm68Ata(id){return state.bm64?.L?.find(x=>x.id===id)??null;}
function bm68AtaOf(team,d){return (state.bm64?.L??[]).find(A=>A.team===team&&A.d===d)??null;}
function bm68No(A){if(A.no)return A.no;const L=(state.bm64?.L??[]).filter(x=>x.team===A.team&&x.y===A.y);const i=L.indexOf(A);return i>=0?i+1:null;}
// texto de um efeito → número grande + explicação
function bm68Val(v,cls){
  let s=String(v??''),note='';
  const pm=/^(.*?)\s*\(([^()]*)\)(.*)$/.exec(s);if(pm){s=(pm[1]+pm[3]).trim();note=pm[2];}
  const small=[],col=x=>'<em class="bm68-c-'+(BM68_TAG[cls]??'ok')+'">'+x+'</em>';
  let big='';
  const NUM=/^([+−-]?\d[\d\s.,]*(?:\s?€)?(?:\/mês)?)(.*)$/;
  const ai=s.indexOf(' → ');
  if(ai>=0){
    const left=s.slice(0,ai),right=s.slice(ai+3);
    const lm=/^(.*?)([+−-]?\d[\d\s.,]*(?:\s?€)?)$/.exec(left);
    let L=left,pre='';if(lm&&lm[1].trim()){pre=lm[1].trim();L=lm[2];}
    const ci=right.indexOf(', ');let R=ci>=0?right.slice(0,ci):right;const tail=ci>=0?right.slice(ci+2):'';
    const rm=NUM.exec(R);let unit='';if(rm&&/\d/.test(R[0]??'')){unit=rm[2].trim();R=rm[1].trim();}
    if(/^(estrelas|lugares)$/.test(unit)){R+=' '+unit;unit='';}
    big=esc(L.trim())+'<i>→</i>'+col(esc(R));
    [pre,unit,tail].forEach(x=>{if(x)small.push(x);});
  }else{
    const nm=NUM.exec(s);
    if(nm&&/\d/.test(s.replace(/^[+−-]/,'')[0]??'')){
      let rest=nm[2].trim();const um=/^(lugares|estrelas)\b,?\s*(.*)$/.exec(rest);
      big=esc(nm[1].trim()+(um?' '+um[1]:''));if(um)rest=um[2];
      if(rest)small.push(rest.replace(/^,\s*/,''));
    }else{
      const ci=s.indexOf(': ');
      if(ci>0&&ci<40){big=esc(s.slice(0,ci));small.push(s.slice(ci+2));}else big=s.length>24?'<span class="bm68-l">'+esc(s)+'</span>':esc(s);
    }
  }
  if(note)small.push(note);
  return {big,small:small.filter(Boolean).join(' · ')};
}
function bm68Fig(label,v,cls,extra){const x=bm68Val(v,cls);return '<div class="bm68-fig"><span>'+esc(label)+'</span><b>'+(extra??x.big)+'</b>'+(x.small?'<small>'+esc(x.small)+'</small>':'')+'</div>';}
function bm68Stamp(text,cls,sub){
  const t=String(text??''),i=sub===''?-1:t.indexOf(' '),a=i>0?t.slice(0,i):t,b=sub||(i>0?t.slice(i+1):'');
  return '<div class="bm68-stamp bm68-s-'+(BM68_TAG[cls]??'ok')+'">'+esc(a)+(b?'<small>'+esc(b)+'</small>':'')+'</div>';
}
function bm68Band(team,kick,title,line,stamp){
  let tint='#7a1020';try{tint=crestTint(team).club;}catch{}
  return '<div class="bm68-band" style="--c:'+tint+'">'+crestBadge(team,60)+'<div class="bm68-bt"><div class="bm68-bk">'+esc(kick)+'</div><h3>'+esc(title)+'</h3><p>'+esc(line)+'</p></div>'+stamp+'</div>';
}
function bm68Meter(v){return '<span class="bm68-chip bm68-meter">Confiança da direção <span class="bm68-bar"><i style="width:'+Math.max(0,Math.min(100,v))+'%"></i></span> <b>'+v+'</b></span>';}
bm64AtaHtml=function(A){
  const cls=A.cls??'pos',no=bm68No(A);
  const sub=A.stamp==='Renovado'?((A.eff??[]).find(e=>e[0]==='Contrato até')?'até '+(A.eff.find(e=>e[0]==='Contrato até')[1]):''):null;
  let h=bm68Band(A.team,'Ata'+(no?' n.º '+no:'')+' · Gabinete do presidente',BM64_REQ[A.k]??'Reunião com a direção',club(A.team)+' · '+bm64D(A.d)+' · presidente e treinador',bm68Stamp(A.stamp,cls,sub));
  // números
  const figs=[],eff=A.eff??[];let nxtUsed=false;
  if(A.ask)figs.push(bm68Fig('Pediste',A.ask,'pos'));
  for(const e of eff)figs.push(bm68Fig(e[0],e[1],cls));
  if(!eff.length){figs.push('<div class="bm68-fig"><span>Decisão</span><b><em class="bm68-c-'+(BM68_TAG[cls]??'ok')+'">'+esc(A.stamp)+'</em></b><small>'+(A.res==='offer'?'salário, épocas e prémios na proposta':'nada muda')+'</small></div>');
    if(A.nxt){figs.push(bm68Fig('Próximo pedido deste tipo',A.nxt,cls));nxtUsed=true;}}
  h+='<div class="bm68-figs" style="--n:'+Math.min(4,figs.length)+'">'+figs.join('')+'</div>';
  // condição
  if(A.cond){
    const c=String(A.cond),ci=c.lastIndexOf(', '),main=ci>0&&c.length-ci<30?c.slice(0,ci):c,when=ci>0&&c.length-ci<30?c.slice(ci+2):'';
    let st='';if(A.cr==='ok')st='<b class="bm68-c-ok">Cumprida</b>';else if(A.cr==='no')st='<b class="bm68-c-no">Falhada</b>';
    else{const p=(state.bm64?.c??[]).find(x=>x.team===A.team&&x.d===A.d&&x.k!=='pav');st=p&&!p.done?'<b class="bm68-c-cond">Por cumprir</b>':'';}
    const fm=/^(.*?)\s*\(se cumprires, (.*)\)$/.exec(String(A.fail??''));
    const okT=fm?(/^[+−-]\d/.test(fm[2])?'confiança '+fm[2]:fm[2]):'',noT=fm?fm[1]:String(A.fail??'');
    h+='<div class="bm68-cond"><div class="bm68-ci">⚑ Condição</div><div class="bm68-ct">'+esc(main)+'<small>'+(when?esc(when):'ficou escrito na ata')+(st?' · '+st:'')+'</small></div><div class="bm68-res">'+
      (okT?'<div class="bm68-rok">Se cumprires: '+esc(okT)+'</div>':'')+(noT?'<div class="bm68-rno">Se falhares: '+esc(noT.replace(/^Confiança da direção/,'confiança'))+'</div>':'')+'</div></div>';
  }
  // conversa e porquê
  const qa=A.qa??[];
  const talk=qa.length||A.say?'<div class="bm68-box"><h4>Na reunião</h4><div class="bm68-talk">'+qa.map(q=>'<div class="bm68-bub bm68-bp"><small>Presidente</small>'+esc(q[0])+'</div>'+(q[1]?'<div class="bm68-bub bm68-bme"><small>Tu</small>'+esc(q[1])+'</div>':'')+(q[2]?'<div class="bm68-react">'+esc(q[2])+'</div>':'')).join('')+
    (A.say?'<div class="bm68-bub bm68-bp"><small>Presidente</small>'+esc(A.say)+'</div>':'')+'</div></div>':'';
  const W=A.W??[],P=W.filter(w=>w[0]>0),Z=W.filter(w=>!(w[0]>0)&&!(w[0]<0)),N=W.filter(w=>w[0]<0);
  const sp=P.reduce((a,w)=>a+Math.abs(w[0]),0),sn=N.reduce((a,w)=>a+Math.abs(w[0]),0),sz=Z.length*.5,tot=Math.max(.01,sp+sn+sz);
  const grp=(t,L,c,s)=>L.length?'<div class="bm68-wt">'+t+'</div><ul>'+L.map(w=>'<li class="bm68-w'+c+'"><b>'+s+'</b>'+esc(w[1])+'</li>').join('')+'</ul>':'';
  const foot=(A.nxt&&!nxtUsed?'<span class="bm68-chip">Próximo pedido deste tipo: <b>'+esc(ob47Lc?ob47Lc(A.nxt):A.nxt)+'</b></span>':'')+(Number.isFinite(A.cf)?bm68Meter(A.cf):'');
  const why=W.length||foot?'<div class="bm68-box bm68-why"><h4>Porquê</h4>'+(W.length?'<div class="bm68-scale"><i style="width:'+(sp/tot*100).toFixed(1)+'%;background:#5fd38d"></i><i style="width:'+(sz/tot*100).toFixed(1)+'%;background:#8a93a666"></i><i style="width:'+(sn/tot*100).toFixed(1)+'%;background:#ef6b6b"></i></div>':'')+
    grp('A favor',P,'p','+')+grp('Sem peso',Z,'z','=')+grp('Contra',N,'n','−')+(foot?'<div class="bm68-foot">'+foot+'</div>':'')+'</div>':'';
  if(talk||why)h+='<div class="bm68-two'+(talk&&why?'':' one')+'">'+talk+why+'</div>';
  return '<div class="bm68 bm68-ata">'+h+'</div>';
};
// mensagens de depois da reunião
bm64Note=(prev=>function(team,subj,text,x){
  const n0=state.dailyNews?.length??0;
  prev(team,subj,text);
  if(!x)return;
  try{
    const A=bm68AtaOf(team,x.d);if(A){x.ata=A.id;if(x.t==='cond')A.cr=x.ok?'ok':'no';if(x.t==='sale1')A.cr='ok';if(x.t==='sale0')A.cr='no';}
    if(x.t==='sale1'){const b=trBudgetGet();x.after=x.req==='salarios'?b.wage:trBudgetLeft();x.before=x.after-x.rest;const p=BM68.p;if(p){x.pn=p.name;x.to=BM68.to;}}
    if(state.team!=null)try{x.cf=boardSatisfaction();}catch{}
    const n=[...(state.dailyNews??[])].reverse().find(v=>v.team===team&&v.kind==='board'&&(v.subj===subj||String(v.text??'').startsWith(String(text).slice(0,30))));
    if(n&&!n.bm68)n.bm68=x;
  }catch(e){console.error(e);}
})(bm64Note);
completeTransfer=(prev=>function(p,buyer,...a){BM68.p=p;BM68.to=buyer;try{return prev(p,buyer,...a);}finally{BM68.p=null;BM68.to=null;}})(completeTransfer);
function bm68NoteHtml(n){
  const x=n.bm68,team=n.team,A=x.ata!=null?bm68Ata(x.ata):null,no=A?bm68No(A):null,dt=bm64D(n.day??state.today);
  const ataBtn=A?'<button class="bm68-btn" data-bm64="ata:'+A.id+'">Ver a ata da reunião de '+bm64D(A.d)+' ›</button>':'';
  const meter=Number.isFinite(x.cf)?bm68Meter(x.cf):'';
  let kick='Direção',stamp='',figs=[],extra='';
  const pc=v=>Number(v??0).toLocaleString('pt-PT');
  if(x.t==='pav'){kick='Direção · obra'+(no?' da ata n.º '+no:'');stamp=bm68Stamp('Concluídas','pos','');
    figs=['<div class="bm68-fig"><span>Lugares</span><b>'+pc(x.a)+'<i>→</i><em class="bm68-c-ok">'+pc(x.b)+'</em></b><small>+'+pc(x.b-x.a)+' a partir do próximo jogo em casa</small></div>',
      '<div class="bm68-fig"><span>Custo</span><b>'+cash(x.cost??0)+'</b><small>'+(x.n0?x.n0+' prestações mensais':'pago de uma vez')+'</small></div>'];
    const mx=Math.max(x.b,1);extra='<div class="bm68-box"><h4>Lotação</h4><div class="bm68-cap"><div><span>Antes</span><p><i style="width:'+(x.a/mx*100).toFixed(1)+'%;background:#8a93a6"></i></p><b>'+pc(x.a)+'</b></div><div><span>Agora</span><p><i style="width:100%;background:#5fd38d"></i></p><b class="bm68-c-ok">'+pc(x.b)+'</b></div></div></div>';}
  else if(x.t==='tr'){kick='Direção · obra'+(no?' da ata n.º '+no:'');stamp=bm68Stamp('Concluídas','pos','');
    figs=['<div class="bm68-fig"><span>Condições de treino</span><b>'+(x.a??'—')+'<i>→</i><em class="bm68-c-ok">'+x.b+' estrelas</em></b><small>vale já a partir do próximo treino</small></div>',
      '<div class="bm68-fig"><span>Custo</span><b>'+cash(x.cost??0)+'</b><small>pago no dia da reunião</small></div>'];}
  else if(x.t==='cond'){kick='Direção · condição'+(no?' da ata n.º '+no:'');stamp=bm68Stamp(x.ok?'Cumprida':'Falhada',x.ok?'pos':'neg','');
    figs=['<div class="bm68-fig"><span>Ficou escrito na ata</span><b>'+esc(x.txt??'')+'</b><small>reunião de '+bm64D(x.d)+'</small></div>',
      '<div class="bm68-fig"><span>'+(x.end?'Resultado':'Agora')+'</span><b><em class="bm68-c-'+(x.ok?'ok':'no')+'">'+(x.pos?x.pos+'.º lugar':'—')+'</em></b><small>'+(x.end?'no fim da época':'na data marcada')+'</small></div>',
      '<div class="bm68-fig"><span>Efeito</span><b>Confiança '+(x.ok?'+'+x.okv:'−'+x.fail)+'</b><small>'+(x.ok&&x.rep?'reputação de treinador +'+x.rep:x.ok?'a direção está satisfeita':'a direção não esquece')+'</small></div>'];
    extra='<div class="bm68-box"><h4>A direção</h4><div class="bm68-talk"><div class="bm68-bub bm68-bp"><small>Presidente</small>'+(x.ok?'Ficou escrito e foi cumprido. É assim que se trabalha.':'Ficou escrito na ata e não foi cumprido. Não vou esquecer.')+'</div></div></div>';}
  else if(x.t==='sale1'){kick='Direção · condição'+(no?' da ata n.º '+no:'');stamp=bm68Stamp('Entrou','pos','');
    figs=['<div class="bm68-fig"><span>Venda</span><b>'+cash(x.fee??0)+'</b><small>'+(x.pn?esc(x.pn)+(x.to!=null&&clubs[x.to]?' para '+esc(club(x.to)):''):'jogador vendido')+'</small></div>',
      '<div class="bm68-fig"><span>Entrou agora</span><b><em class="bm68-c-ok">+'+cash(x.rest)+'</em></b><small>a outra metade, como ficou na ata</small></div>',
      '<div class="bm68-fig"><span>'+(x.req==='salarios'?'Limite salarial':'Verba de transferências')+'</span><b>'+cash(x.before)+'<i>→</i><em class="bm68-c-ok">'+cash(x.after)+'</em></b><small>'+(x.req==='salarios'?'por mês':'o saldo não muda')+'</small></div>'];}
  else if(x.t==='sale0'){kick='Direção · condição'+(no?' da ata n.º '+no:'');stamp=bm68Stamp('Não entrou','neg','');
    figs=['<div class="bm68-fig"><span>A outra metade</span><b><em class="bm68-c-no">'+cash(x.rest)+'</em></b><small>não entra na '+(x.req==='salarios'?'verba de salários':'verba de transferências')+'</small></div>',
      '<div class="bm68-fig"><span>Prazo</span><b>'+bm64D(x.end)+'</b><small>sem venda até essa data</small></div>'];}
  let h=bm68Band(team,kick,n.subj??'Direção',club(team)+' · '+dt,stamp);
  h+='<div class="bm68-figs" style="--n:'+figs.length+'">'+figs.join('')+'</div>'+extra;
  if(ataBtn||meter)h+='<div class="bm68-foot bm68-row">'+ataBtn+meter+'</div>';
  return '<div class="bm68 bm68-note">'+h+'</div>';
}
ibCard=(prev=>function(n){
  if(n?.bm68&&!n.bm64){try{return bm68NoteHtml(n);}catch(e){console.error(e);}}
  return prev(n);
})(ibCard);
// número da ata e confiança da direção no dia da reunião (atas novas)
bm64Ata=(prev=>function(m,extra){
  let cf=null;try{cf=boardSatisfaction();}catch{}
  const A=prev(m,extra);
  try{if(A){A.cf=cf;const L=(state.bm64?.L??[]).filter(x=>x.team===A.team&&x.y===A.y);A.no=L.indexOf(A)+1||L.length;}}catch(e){console.error(e);}
  return A;
})(bm64Ata);
function bm68Tag(n){
  if(n?.bm64){const A=bm68Ata(n.bm64);if(!A)return '';const t=String(A.stamp??'').replace('Aprovado com condição','Com condição').replace('Aprovado em parte','Em parte').replace('Proposta da direção','Proposta').replace('Recusaste a proposta','Recusaste').replace('Proposta retirada','Retirada');
    return '<span class="bm68-tag bm68-t'+(BM68_TAG[A.cls]??'ok')+'">'+esc(t)+'</span>';}
  if(n?.bm68){const x=n.bm68,M={pav:['Concluídas','ok'],tr:['Concluídas','ok'],sale1:['Entrou','ok'],sale0:['Não entrou','no'],cond:x.ok?['Cumprida','ok']:['Falhada','no']}[x.t];
    return M?'<span class="bm68-tag bm68-t'+M[1]+'">'+M[0]+'</span>':'';}
  return '';
}
renderView=(prev=>function(){
  prev();
  try{
    for(const it of document.querySelectorAll('.ib-item[data-ibk^="n"]')){
      if(it.querySelector('.bm68-tag'))continue;
      const n=state.dailyNews?.find(x=>x.id===Number(it.dataset.ibk.slice(1)));if(!n||!(n.bm64||n.bm68))continue;
      const tg=bm68Tag(n);if(tg)(it.querySelector('.ib-txt b')??it.querySelector('.ib-txt'))?.insertAdjacentHTML('afterend',tg);
    }
    const el=document.querySelector('.ib-read[data-ib-open]');if(!el)return;
    const n=state.dailyNews?.find(x=>x.id===Number(el.dataset.ibOpen));if(!n?.bm64&&!n?.bm68)return;
    const b=el.querySelector('.ib-body');if(!b)return;
    const t=b.querySelector(':scope .bm68');if(!t)return;
    b.querySelector(':scope > p')?.remove();
    if(b.firstElementChild!==t)b.prepend(t);
  }catch(e){console.error(e);}
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* V6.68 · atas da direção */
.bm68{display:flex;flex-direction:column;gap:10px;margin:0 0 6px}
.bm68-band{position:relative;display:grid;grid-template-columns:62px 1fr auto;gap:14px;align-items:center;padding:10px 20px;border-radius:12px;overflow:hidden;
  background:linear-gradient(100deg,var(--c) 0%,color-mix(in srgb,var(--c) 45%,#121826) 55%,#151b2a 100%);border:1px solid #ffffff24}
.bm68-band:after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,#ffffff05 0 1px,transparent 1px 26px);pointer-events:none}
.bm68-band .crest-badge,.bm68-band .crest-fallback{width:60px!important;height:60px!important;object-fit:contain;filter:drop-shadow(0 4px 10px #0008)}
.bm68-bk{font-size:.68rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#ffe9a8}
.bm68-band h3{margin:1px 0;font-size:1.4rem;text-transform:uppercase;letter-spacing:.02em;color:#fff}
.bm68-band p{margin:0!important;color:#e3e7ef;font-size:.84rem!important;line-height:1.35!important}
.bm68-stamp{position:relative;z-index:1;transform:rotate(-7deg);border:3px double currentColor;border-radius:8px;padding:6px 16px;text-align:center;font-weight:900;letter-spacing:.12em;text-transform:uppercase;font-size:1.15rem;line-height:1.1;background:#0b0f17cc;box-shadow:0 6px 18px #0009}
.bm68-stamp small{display:block;font-size:.66rem;letter-spacing:.16em;margin-top:3px}
.bm68-s-ok,.bm68-c-ok,.bm68-tok{color:#5fd38d}.bm68-s-cond,.bm68-c-cond,.bm68-tcond{color:#ffd56e}.bm68-s-part,.bm68-c-part,.bm68-tpart{color:#f3a64a}.bm68-s-no,.bm68-c-no,.bm68-tno{color:#ef6b6b}
.bm68 em{font-style:normal}
.bm68-fig .bm68-l{font-size:.86rem;line-height:1.3;display:block;font-weight:700}
.bm68-figs{display:grid;grid-template-columns:repeat(var(--n,3),minmax(0,1fr));gap:10px}
.bm68-fig{background:#0f1420;border:1px solid #ffffff16;border-radius:10px;padding:7px 14px;min-width:0}
.bm68-fig span{display:block;font-size:.64rem;letter-spacing:.1em;color:#8a93a6;font-weight:800;text-transform:uppercase}
.bm68-fig b{display:block;font-size:1.15rem;margin-top:1px;color:#e8ecf3}
.bm68-fig b i{font-style:normal;color:#8a93a6;font-size:.95rem;margin:0 6px}
.bm68-fig small{display:block;color:#aab3c5;font-size:.78rem;line-height:1.3}
.bm68-cond{display:grid;grid-template-columns:auto 1fr auto;gap:14px;align-items:center;border:1px solid #ffd56e55;background:linear-gradient(90deg,#ffd56e14,#ffd56e05);border-radius:10px;padding:7px 14px}
.bm68-ci{font-size:.66rem;letter-spacing:.12em;font-weight:900;color:#ffd56e;text-transform:uppercase}
.bm68-ct{font-size:1rem;font-weight:700}
.bm68-ct small{display:block;color:#aab3c5;font-weight:400;font-size:.78rem}
.bm68-res{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap}
.bm68-res div{border-radius:8px;padding:5px 10px;font-size:.8rem;border:1px solid}
.bm68-rok{color:#5fd38d;border-color:#5fd38d44!important;background:#5fd38d10}.bm68-rno{color:#ef6b6b;border-color:#ef6b6b44!important;background:#ef6b6b10}
.bm68-two{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:12px;align-items:start}
.bm68-two.one{grid-template-columns:1fr}
.bm68-box{background:#0f1420;border:1px solid #ffffff14;border-radius:10px;padding:8px 14px;min-width:0}
.bm68-box h4{margin:0 0 8px;font-size:.7rem;letter-spacing:.12em;color:#aab3c5;text-transform:uppercase;display:flex;gap:8px;align-items:center}
.bm68-box h4:before{content:"";width:7px;height:7px;border-radius:50%;background:#ffd56e}
.bm68-talk{display:grid;grid-template-columns:1fr 1fr;gap:4px 10px;align-items:start}
.bm68-bub{padding:4px 10px;border-radius:11px;font-size:.81rem;line-height:1.35}
.bm68-bub small{display:block;font-size:.6rem;letter-spacing:.1em;font-weight:800;text-transform:uppercase;opacity:.75;margin-bottom:1px}
.bm68-bp{grid-column:1;background:#1c2434;border:1px solid #ffffff14;border-bottom-left-radius:3px}
.bm68-bme{grid-column:2;margin-top:6px;background:#3a2f0f;border:1px solid #ffd56e44;border-bottom-right-radius:3px;color:#ffe9a8}
.bm68-react{grid-column:1/-1;font-style:italic;color:#aab3c5;font-size:.78rem;padding-left:10px;margin:-2px 0 3px}
.bm68-why{display:flex;flex-direction:column;gap:5px}
.bm68-scale{display:flex;height:8px;border-radius:5px;overflow:hidden;background:#ffffff10}
.bm68-scale i{display:block}
.bm68-why ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:3px}
.bm68-why li{display:flex;gap:7px;font-size:.79rem;line-height:1.35}.bm68-why li b{width:14px;flex:none;text-align:center}
.bm68-wp{color:#5fd38d}.bm68-wz{color:#8a93a6}.bm68-wn{color:#ef6b6b}
.bm68-wt{font-size:.62rem;letter-spacing:.1em;font-weight:800;text-transform:uppercase;color:#8a93a6;margin-top:2px}
.bm68-foot{display:flex;flex-direction:column;gap:6px;margin-top:6px;padding-top:8px;border-top:1px solid #ffffff12}
.bm68-foot.bm68-row{flex-direction:row;flex-wrap:wrap;align-items:center;border-top:0;padding-top:0;margin-top:0}
.bm68-chip{background:#0f1420;border:1px solid #ffffff16;border-radius:8px;padding:5px 12px;font-size:.78rem;color:#cfd5e1}
.bm68-chip b{color:#ffd56e}
.bm68-meter{display:flex;align-items:center;gap:8px}.bm68-bar{width:120px;height:7px;border-radius:4px;background:#ffffff12;overflow:hidden}.bm68-bar i{display:block;height:100%;background:linear-gradient(90deg,#ef6b6b,#ffd56e,#5fd38d)}
.bm68-btn{padding:6px 13px;border-radius:8px;background:#1a2132;border:1px solid #ffd56e66;color:#ffd56e;font:inherit;font-weight:700;cursor:pointer}
.bm68-cap{display:flex;flex-direction:column;gap:6px}
.bm68-cap>div{display:grid;grid-template-columns:70px 1fr 70px;gap:8px;align-items:center;font-size:.8rem}
.bm68-cap p{margin:0!important;height:14px;border-radius:4px;background:#ffffff10;overflow:hidden}.bm68-cap p i{display:block;height:100%}
.bm68-tag{display:inline-block;font-size:.6rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border-radius:4px;padding:1px 6px;margin-top:3px;border:1px solid currentColor;width:max-content;background:#ffffff08}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
