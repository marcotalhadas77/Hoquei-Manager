"""V5.47 · Prémios coletivos (pedido do utilizador com imagem do FM24 «Prémios colectivos a serem decididos»).
No arranque da época chega a mensagem «Prémios coletivos a decidir»: escolhe-se Fraco / Normal / Alto para o campeonato
e para as taças (valores em euros pela folha salarial da equipa A) e confirma-se. Conta como «Deve responder» até ao
primeiro jogo oficial; sem resposta, a direção fixa o nível normal. Subir ou descer os prémios mexe no orçamento de
transferências na mesma medida; prémios altos motivam o plantel, fracos desagradam. O pagamento é feito no fim da
época (linha «Prémios coletivos» em Finanças): campeonato pelo lugar final face ao objetivo da direção, taças por cada
taça ganha (final perdida 40%, Supertaças metade). Finanças › Resumo mostra os níveis e a previsão."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.47 · Prémios coletivos =====
financeTypes.teamBonus='Prémios coletivos';
const PB47_LV=[['fraco','Fraco',.6],['normal','Normal',1],['alto','Alto',1.5]];
const PB47_SUPER=/super\s*(ta[çc]a|copa|coppa|coupe|cup)/i;
let PB47D=null;// escolha ainda por confirmar {lg,cp}
function pb47R(v){return Math.max(500,Math.round(v/500)*500);}
function pb47Base(){const W=Math.max(3000,trWageTotal());return {lg:pb47R(W),cp:pb47R(W*.35)};}
function pb47Amt(base,kind,lv){const f=(PB47_LV.find(x=>x[0]===lv)??PB47_LV[1])[2];return pb47R(base[kind]*f);}
function pb47LvName(lv){return (PB47_LV.find(x=>x[0]===lv)??PB47_LV[1])[1];}
function pb47LgLabel(){try{return leagues[teamGroup()]??'Campeonato';}catch{return 'Campeonato';}}
function pb47Goal(){
  const b=state.board;if(!b||b.year!==state.year||b.team!==state.team)return null;
  return b.goal==='title'?'conquistar o título':b.goal==='survival'?'garantir a manutenção':'terminar entre os primeiros '+b.target;
}
function pb47Cur(){const s=state.pb47;return s&&s.y===state.year&&s.team===state.team?s:null;}
function pb47Diff(s,lg,cp){return (pb47Amt(s.base,'lg',lg)-s.base.lg)+(pb47Amt(s.base,'cp',cp)-s.base.cp);}
function pb47Apply(s,lg,cp,auto){
  s.lg=lg;s.cp=cp;s.done=true;s.day=state.today;s.auto=!!auto;
  const diff=pb47Diff(s,lg,cp);s.adj=diff;
  try{const b=trBudgetGet();b.transfer=Math.max(0,b.transfer-diff);}catch(e){console.error(e);}
  const sc=PB47_LV.findIndex(x=>x[0]===lg)-1+PB47_LV.findIndex(x=>x[0]===cp)-1;
  if(sc&&!auto)for(const p of squad(state.team))if(!p.retired)try{moodShift(p,sc>0?{confidence:sc*2}:{confidence:sc*2,unrest:-sc*3});}catch{}
  const lgT='prémio '+pb47LvName(lg).toLowerCase()+' no '+pb47LgLabel()+' ('+cash(pb47Amt(s.base,'lg',lg))+')';
  const cpT='prémio '+pb47LvName(cp).toLowerCase()+' nas taças ('+cash(pb47Amt(s.base,'cp',cp))+' por taça)';
  const mood=auto?'':sc>=2?' O plantel recebeu muito bem a notícia.':sc>0?' O plantel ficou satisfeito.':sc<=-2?' Os jogadores não esconderam o desagrado.':sc<0?' Alguns jogadores ficaram desagradados.':' O plantel aceitou sem problemas.';
  pushNews({kind:'club',mine:true,team:state.team,b40:'',subj:auto?'Direção fixou os prémios coletivos':'Prémios coletivos definidos',
    text:(auto?'Direção fixou os prémios coletivos. Como não houve resposta, ficou o nível normal: ':'Prémios coletivos definidos. Ficou acertado: ')+lgT+' e '+cpT+'. São pagos no fim da época.'+
      (diff>0?' O orçamento de transferências desce '+cash(diff)+'.':diff<0?' O orçamento de transferências sobe '+cash(-diff)+'.':'')+mood});
}
function pb47Day(day){
  if(!state?.coachProfileDone||state.match)return;
  try{if(typeof unemp==='function'&&unemp())return;}catch{}
  if(state.pb47?.y===state.year&&state.pb47.team===state.team){
    const s=state.pb47,f=firstOfficialDay();
    if(!s.done&&f!=null&&day>=f)pb47Apply(s,'normal','normal',true);
    return;
  }
  const f=firstOfficialDay(),s=state.pb47={y:state.year,team:state.team,base:pb47Base(),lg:'normal',cp:'normal',done:false};
  if(f==null||day>=f){s.done=true;s.auto=true;s.late=true;return;}// chegou a meio da época: fica o normal, sem mensagem
  PB47D=null;
  pushNews({kind:'club',mine:true,team:state.team,pb47:state.year,b40:'',subj:'Prémios coletivos a decidir',
    text:'Prémios coletivos a decidir. Tens de decidir qual será esta época o prémio coletivo a oferecer aos jogadores e à equipa técnica, tanto para o campeonato como para as taças.'});
  s.nid=state.newsSeq;
}
moodDay=(prev=>function(day){prev(day);try{pb47Day(day);}catch(e){console.error(e);}})(moodDay);
function pb47Open(n){const s=pb47Cur();return !!(n?.pb47&&s&&!s.done&&n.id===s.nid);}
openNews=(prev=>function(){
  const a=prev();
  try{const s=pb47Cur();if(s&&!s.done){const n=(state.dailyNews??[]).find(x=>x.id===s.nid);if(n&&!a.includes(n))a.push(n);}}catch(e){console.error(e);}
  return a;
})(openNews);
ibPending=(prev=>function(n){if(n?.pb47)return pb47Open(n);return prev(n);})(ibPending);
// quanto se paga com o lugar e as taças desta época
function pb47Calc(s,final){
  let place=null,size=0;
  try{const rows=table(teamGroup());size=rows.length;const r=rows.findIndex(x=>x.id===state.team);if(r>=0&&rows[r].j>0)place=r+1;}catch{}
  const b=state.board,target=b&&b.year===state.year&&b.team===state.team?b.target:Math.max(1,Math.ceil(size/2));
  let f=0;if(place!=null)f=place<=target?1+Math.min(.5,(target-place)*.1):Math.max(0,1-(place-target)*.3);
  const lg=pb47R(pb47Amt(s.base,'lg',s.lg)*f)*(f>0?1:0);
  const cups=[];let cp=0;
  if(final){
    try{recordCompetitionHistory();}catch{}
    for(const h of state.compHistory??[]){
      if(h.year!==state.year||h.kind!=='cup'||!h.podium)continue;
      const k=PB47_SUPER.test(h.label)?.5:1,full=pb47Amt(s.base,'cp',s.cp);
      if(h.podium[0]===state.team){const v=pb47R(full*k);cp+=v;cups.push(h.label+' ganha');}
      else if(h.podium[1]===state.team){const v=pb47R(full*k*.4);cp+=v;cups.push('final da '+h.label);}
    }
  }
  return {place,target,f,lg,cp,cups,total:lg+cp};
}
function pb47Pay(){
  const s=pb47Cur();if(!s||s.paid||!s.done)return;
  s.paid=true;const r=pb47Calc(s,true);s.out=r;
  if(r.total>0)postFinance(state,state.team,'teamBonus',-r.total,[r.place?pb47LgLabel()+' ('+r.place+'.º)':'',...r.cups].filter(Boolean).join(' · '));
  const lgTxt=r.place==null?'':r.lg>0?cash(r.lg)+' pelo campeonato ('+r.place+'.º lugar; objetivo: '+r.target+'.º ou melhor)':'nada pelo campeonato ('+r.place+'.º lugar, longe do objetivo: '+r.target+'.º)';
  const cpTxt=r.cp>0?cash(r.cp)+' pelas taças ('+r.cups.join(', ')+')':'';
  pushNews({kind:'club',mine:true,team:state.team,b40:'',subj:r.total>0?'Prémios coletivos pagos':'Sem prémios coletivos esta época',
    text:r.total>0?'Prémios coletivos pagos. O clube pagou '+cash(r.total)+' aos jogadores e à equipa técnica: '+[lgTxt,cpTxt].filter(Boolean).join(' e ')+'.':
      'Sem prémios coletivos esta época. A equipa não cumpriu o objetivo do campeonato'+(r.place?' (acabou em '+r.place+'.º, o objetivo era '+r.target+'.º)':'')+' e não ganhou nenhuma taça.'});
}
advanceSeason=(prev=>function(...a){try{pb47Pay();}catch(e){console.error(e);}return prev(...a);})(advanceSeason);
// cartão da mensagem (como no FM: uma linha por prova com Fraco · Normal · Alto)
function pb47Html(n){
  const s=state.pb47;if(!s||s.y!==n.pb47)return '';
  const live=pb47Open(n),d=PB47D??={lg:s.lg,cp:s.cp};
  const lg=live?d.lg:s.lg,cp=live?d.cp:s.cp;
  let tr=0;try{tr=trBudgetGet().transfer;}catch{}
  const now=live?tr:tr+(s.adj??0),after=Math.max(0,now-pb47Diff(s,lg,cp));
  const goal=pb47Goal();
  const row=(kind,label,cur)=>'<div class="pb-row"><b>'+esc(label)+'</b>'+PB47_LV.map(([k,v])=>'<button'+(live?' data-pb47="'+kind+':'+k+'"':' disabled')+(cur===k?' class="on"':'')+'>'+v+' ('+cash(pb47Amt(s.base,kind,k))+(kind==='cp'?' por taça':'')+')</button>').join('')+'</div>';
  return '<div class="pb-card">'+
    '<p>Qualquer aumento ou redução nos prémios tem correspondência no orçamento para transferências. O orçamento para transferências está agora em '+cash(now)+' e será de '+cash(after)+' com os prémios '+(live?'escolhidos':'acertados')+'.</p>'+
    '<p>O prémio do campeonato é pago por inteiro se a equipa '+(goal?'cumprir o objetivo da direção ('+goal+')':'cumprir o objetivo da direção')+'; cada lugar acima dá mais 10%, cada lugar abaixo tira 30%. O das taças é pago por cada taça ganha (final perdida 40%, Supertaças metade). Tudo é pago no fim da época.</p>'+
    row('lg',pb47LgLabel(),lg)+row('cp','Taças',cp)+
    (live?'<div class="pb-foot"><button class="primary" data-pb47="ok">Confirmar</button></div>':
      '<p class="pb-done">'+(s.auto?'Sem resposta: a direção fixou o nível normal.':'Decidido a '+shortDate(s.day)+'.')+'</p>')+'</div>';
}
ibCard=(prev=>function(n){
  if(n?.pb47){try{return pb47Html(n);}catch(e){console.error(e);return '';}}
  return prev(n);
})(ibCard);
document.addEventListener('click',e=>{
  const b=e.target?.closest?.('[data-pb47]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const s=pb47Cur();if(!s||s.done)return;
  const v=b.dataset.pb47;PB47D??={lg:s.lg,cp:s.cp};
  if(v==='ok'){const d=PB47D;PB47D=null;pb47Apply(s,d.lg,d.cp,false);commit('Prémios coletivos definidos.');return;}
  const [k,lv]=v.split(':');PB47D[k]=lv;render();
},true);
// Finanças › Resumo: níveis e previsão
trBudgetBox=(prev=>function(){
  const h=prev();
  try{const s=pb47Cur();if(!s||!h)return h;
    const r=pb47Calc(s,false);
    const box='<div><small>Prémios coletivos</small><b>'+(s.done?pb47LvName(s.lg)+' · '+pb47LvName(s.cp):'Por decidir')+'</b><span>'+
      (s.paid?'pagos: '+cash(s.out?.total??0):s.done?'campeonato '+cash(pb47Amt(s.base,'lg',s.lg))+' · taças '+cash(pb47Amt(s.base,'cp',s.cp))+' cada · '+(r.place?'no '+r.place+'.º lugar seriam '+cash(r.lg):'pagos no fim da época'):'decide na mensagem do Portal')+'</span></div>';
    const i=h.lastIndexOf('</div>');return h.slice(0,i)+box+h.slice(i);
  }catch(e){console.error(e);return h;}
})(trBudgetBox);
"""

CSS = """
.pb-card{margin-top:10px}
.pb-card p{margin:0 0 10px;line-height:1.5}
.pb-row{display:grid;grid-template-columns:200px repeat(3,minmax(0,1fr));gap:8px;align-items:center;padding:10px;border-radius:8px;background:rgba(255,255,255,.04);margin-bottom:8px}
.pb-row b{font-weight:800}
.pb-row button{padding:8px 6px;border-radius:6px;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.05);color:#dfe6f2;font-weight:600;cursor:pointer}
.pb-row button.on{background:#ffd56e;color:#1a1a1a;border-color:#ffd56e;font-weight:800}
.pb-row button:disabled{cursor:default;opacity:.55}
.pb-row button.on:disabled{opacity:1}
.pb-foot{display:flex;justify-content:flex-end;margin-top:6px}
.pb-done{color:#8f9bb0;font-size:.9rem}
@media (min-width:1000px){.fin-page .mk-budget:has(> div:nth-child(4)){grid-template-columns:repeat(4,minmax(0,1fr))}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v547-js")
once("</style>\n</head>", CSS + "</style>\n</head>", "v547-css")
OUT.write_text(html, encoding="utf-8")
