"""V4.05 · Renovação de contrato negociada (modelo CM4):
- perfil › Contrato ganha a caixa «Renovação» com «Renovar contrato», a qualquer altura;
- os botões «Renovar» (Plantel, cartões, fecho da época) e «Propor renovação» das notícias abrem a mesma janela;
- janela igual à das contratações: salário, contrato até (1 a 4 épocas), prémio de assinatura, estatuto, prémio por golo;
  o empresário pede conforme o salário atual, o valor, a felicidade, o tempo de contrato que falta e o estatuto;
  quem quer sair ou recusa renovar complica (ou fecha) as conversas; paciência limitada;
- respeita o limite salarial da direção; falhar dá 30 dias sem voltar a negociar."""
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
// ===== V4.05 · Renovação negociada =====
let rnOpen=null;
function rnOwned(p){return p&&!p.retired&&isTransferable(p)&&playerContractClub(p)===owningClub(state.team);}
function rnCheck(p){
  if(!rnOwned(p))return 'Só podes renovar jogadores do teu clube.';
  if(state.match)return 'Não é possível durante um jogo.';
  if(p.preAgreed!=null&&owningClub(p.preAgreed)!==owningClub(state.team))return p.name+' já assinou pré-contrato com o '+club(p.preAgreed)+'.';
  if(mood(p).retireAtEnd)return p.name+' já anunciou que termina a carreira no fim da época.';
  if(p.rnCool&&state.today<p.rnCool)return 'O empresário de '+p.name+' só volta a conversar a partir de '+shortDate(p.rnCool)+'.';
  if((p.contractEnd??state.year)>=state.year+4)return 'O contrato de '+p.name+' já é o mais longo possível.';
  return null;
}
function rnStart(p,newsId){
  const why=rnCheck(p);if(why)return message(why);
  const m=mood(p),left=(p.contractEnd??state.year)-state.year;
  let base=Math.max((p.wage??0)*1.05,price(p)/40);
  const tone=(typeof hapOf==='function'?hapOf(p).tone:'y');
  base*=tone==='g'?.95:tone==='r'?1.2:1;
  if(left>=1)base*=1.08;
  if(p.age<=28&&p.rating>=65)base*=1.05;
  const st=typeof stOf==='function'?stOf(p):'rotacao';
  const expRole=TR_ROLE[st]?st:st==='jovem'?'promessa':'suplente';
  const n={pid:p.id,newsId,demand:Math.round(base/50)*50,expRole,expYears:p.age>=31?1:p.rating>=70?3:2,patience:4,block:null,stage:'terms',msg:'',renew:true};
  if(m.refuseRenew)n.block={reason:'recusa renovar: quer jogar noutro clube',breakAt:99};
  else if(m.wantsOut)n.block={reason:'quer sair do clube',breakAt:1.5};
  n.demand=Math.max(n.demand,Math.round((p.wage??0)*1.03/50)*50);
  const hint=Math.max(Math.round(n.demand*(.95+Math.random()*.12)/50)*50,p.wage??0);
  n.hint='O empresário de '+p.name+' pede à volta de '+hint.toLocaleString('pt-PT')+' €/mês (agora ganha '+(p.wage??0).toLocaleString('pt-PT')+' €), '+n.expYears+(n.expYears===1?' época':' épocas')+' a mais e o estatuto de '+TR_ROLE[n.expRole]+'.'+
    (tone==='g'?' Está contente no clube.':tone==='r'?' Anda descontente, o que encarece a renovação.':'')+(left>=1?' Ainda tem '+(left+1)+' épocas de contrato, por isso não tem pressa.':' Está no último ano de contrato.')+(n.block?' Atenção: '+p.name+' '+n.block.reason+'.':'');
  const firstEnd=Math.max(state.year+1,(p.contractEnd??state.year)+1);
  n.terms={wage:Math.max(hint,p.wage??0),years:Math.min(state.year+4,Math.max(firstEnd,state.year+n.expYears))-state.year,sign:0,role:n.expRole,gb:p.goalBonus??0};
  rnOpen=n;tnOpen=null;render();
}
function rnRoom(){try{const b=trBudgetGet();return b.wage-trWageTotal();}catch{return Infinity;}}
function rnModal(){
  const n=rnOpen,p=state.players[n?.pid];if(!p)return '';
  const sel=(id,opts,cur)=>'<select id="'+id+'">'+opts.map(([k,l])=>'<option value="'+k+'"'+(String(cur)===String(k)?' selected':'')+'>'+esc(l)+'</option>').join('')+'</select>';
  const end=p.contractEnd??state.year;
  const head='<header>'+crestBadge(state.team,34)+'<div><small>Renovação de contrato</small><b>'+playerLink(p)+'</b><span class="tn-sub">Contrato até 30/06/'+(end+1)+' · ganha '+(p.wage??0).toLocaleString('pt-PT')+' €/mês · '+(p.age??'—')+' anos</span></div><button class="tk-x" data-rn="close" aria-label="Fechar">×</button></header>';
  const msg=n.msg?'<p class="tn-msg '+(n.msgKind||'')+'">'+esc(n.msg)+'</p>':'';
  if(n.stage==='done')return '<div class="tk-overlay tn-overlay rn-overlay" role="dialog" aria-modal="true"><div class="tk-box tn-box">'+head+msg+'<div class="tk-actions"><button class="primary" data-rn="close">Fechar</button></div></div></div>';
  const t=n.terms,ends=[];
  for(let k=1;k<=4;k++){const e=state.year+k;if(e>end)ends.push([k,'Até 30/06/'+(e+1)+' ('+k+(k===1?' época':' épocas')+')']);}
  const room=rnRoom();
  const body='<p class="tn-hint">'+esc(n.hint)+'</p><div class="tn-grid">'+
    '<label>Salário mensal (€)<input id="rnWage" type="number" min="0" step="50" value="'+t.wage+'"></label>'+
    '<label>Contrato'+sel('rnYears',ends,t.years)+'</label>'+
    '<label>Prémio de assinatura (€)<input id="rnSign" type="number" min="0" step="250" value="'+t.sign+'"></label>'+
    '<label>Estatuto prometido'+sel('rnRole',Object.entries(TR_ROLE),t.role)+'</label>'+
    '<label>Prémio por golo'+sel('rnGb',[[0,'Nenhum'],[100,'100 €'],[250,'250 €'],[500,'500 €']],t.gb)+'</label>'+
    '<label class="tn-pat">Paciência do jogador<span>'+'●'.repeat(Math.max(0,n.patience))+'○'.repeat(Math.max(0,4-n.patience))+'</span></label></div>'+
    '<p class="tr-how">Margem no limite salarial da direção: '+(Number.isFinite(room)?room.toLocaleString('pt-PT')+' €/mês':'—')+'. O estatuto prometido fica como promessa. Se as conversas falharem, o empresário só volta daqui a 30 dias.</p>'+
    '<div class="tk-actions"><button class="primary" data-rn="send">Propor renovação</button></div>';
  return '<div class="tk-overlay tn-overlay rn-overlay" role="dialog" aria-modal="true"><div class="tk-box tn-box">'+head+msg+body+'</div></div>';
}
renderView=(prev=>function(){prev();document.body.querySelector('.rn-overlay')?.remove();if(state&&rnOpen&&!state.match){const d=document.createElement('div');d.innerHTML=rnModal();if(d.firstChild)document.body.append(d.firstChild);}})(renderView);
function rnFinish(n,ok,text){
  const nw=(state.dailyNews??[]).find(x=>x.id===n.newsId);if(nw&&!nw.answered)nw.answered=text;
}
window.addEventListener('click',e=>{
  if(!state)return;
  const o=e.target.closest?.('[data-act="renew"],[data-rn-open]');
  if(o){e.preventDefault();e.stopImmediatePropagation();if(o.disabled)return;rnStart(state.players[Number(o.dataset.id??o.dataset.rnOpen)]);return;}
  const b=e.target.closest?.('[data-rn]');if(!b||!rnOpen)return;
  e.preventDefault();e.stopImmediatePropagation();
  const n=rnOpen,p=state.players[n.pid];
  if(b.dataset.rn==='close'||!p){rnOpen=null;render();return;}
  const t=n.terms;
  t.wage=Math.max(0,Math.round(Number(document.getElementById('rnWage')?.value)||0));t.years=Number(document.getElementById('rnYears')?.value)||t.years;
  t.sign=Math.max(0,Math.round(Number(document.getElementById('rnSign')?.value)||0));t.role=document.getElementById('rnRole')?.value||t.role;t.gb=Number(document.getElementById('rnGb')?.value)||0;
  const why=rnCheck(p);if(why){n.msg=why;n.msgKind='bad';n.stage='done';render();return;}
  const raise=t.wage-(p.wage??0);
  if(raise>0&&raise>rnRoom()){n.msg='A direção não autoriza: o aumento passa o limite salarial (margem de '+Math.max(0,rnRoom()).toLocaleString('pt-PT')+' €/mês). Podes pedir mais verba à direção.';n.msgKind='bad';render();return;}
  const r=trTermsRespond(n);n.msg=r.text;n.msgKind=r.kind==='yes'?'ok':r.kind==='close'?'mid':'bad';
  if(r.kind==='yes'){
    const old=p.wage??0,end=state.year+t.years;
    p.wage=t.wage;p.contractEnd=end;p.goalBonus=t.gb||0;p.ctRole=t.role;try{if(typeof stSet==='function')stSet(p,t.role);}catch{}
    if(t.sign)postFinance(state,owningClub(state.team),'playerDeal',-t.sign,'Prémio de assinatura · '+p.name);
    if(t.role==='chave'||t.role==='titular')p.promise={type:'start',left:t.role==='chave'?3:4};else if(t.role==='rotacao')p.promise={type:'play',left:4};
    moodShift(p,{unrest:-15,confidence:3});
    (p.dealLog??=[]).push({day:state.today,text:'Renovou até '+(end+1)+' · salário '+old.toLocaleString('pt-PT')+' → '+t.wage.toLocaleString('pt-PT')+' €'+(t.sign?' · prémio de assinatura '+cash(t.sign):'')});
    pushNews({kind:'transfer',mine:true,team:state.team,pid:p.id,text:p.name+' renovou até 30/06/'+(end+1)+' ('+t.wage.toLocaleString('pt-PT')+' €/mês, estatuto de '+TR_ROLE[t.role]+').'});
    n.msg=p.name+' renovou até 30/06/'+(end+1)+'!';n.stage='done';rnFinish(n,true,'Renovou até 30/06/'+(end+1)+'.');commit();return;
  }
  if(r.end){p.rnCool=state.today+30*DAY;n.stage='done';rnFinish(n,false,'As conversas para renovar falharam.');commit();return;}
  render();
},true);
// «Propor renovação» nas notícias abre a janela
newsAnswer=(prev=>function(id,key){
  if(key==='renew'){const n=(state.dailyNews??[]).find(x=>x.id===id),p=state.players[n?.pid];if(n&&p&&!n.answered){rnStart(p,id);return;}}
  return prev(id,key);
})(newsAnswer);
// Plantel: botão «Renovar» na coluna do contrato (último ano)
renderView=(prev=>function(){
  prev();
  try{
    if(!state||state.match||tab!=='Plantel'||playerPageId!=null)return;
    for(const tb of document.querySelectorAll('.app-content table.sq-table')){
      const ci=[...tb.querySelectorAll('thead th')].findIndex(th=>/^Contrato/.test(th.textContent.trim()));if(ci<0)continue;
      for(const tr of tb.querySelectorAll('tbody tr')){
        const a=tr.querySelector('[data-player]'),td=tr.children[ci];if(!a||!td||td.querySelector('[data-rn-open]'))continue;
        const p=state.players[Number(a.dataset.player)];
        if(p&&rnOwned(p)&&(p.contractEnd??state.year)<=state.year)td.insertAdjacentHTML('beforeend',' <button class="mk-mini" data-rn-open="'+p.id+'">Renovar</button>');
      }
    }
  }catch(e){console.error(e);}
})(renderView);
// perfil › Contrato: caixa «Renovação»
ppContractPage=(prev=>function(p){
  const h=prev(p);
  if(!rnOwned(p))return h;
  const why=rnCheck(p),end=p.contractEnd??state.year,left=end-state.year+1;
  const box='<section class="fx-month rn-box"><header><span>Renovação</span><small>'+(left<=1?'Último ano de contrato':'Faltam '+left+' épocas')+'</small></header><div class="rn-row"><p>'+
    (why?esc(why):'Podes propor um contrato novo a qualquer altura: o empresário diz o que pede e respondes com salário, duração, prémio e estatuto.')+'</p>'+
    '<button class="primary" data-rn-open="'+p.id+'"'+(why?' disabled':'')+'>Renovar contrato</button></div></section>';
  return box+h;
})(ppContractPage);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.05 · renovação ===== */
.rn-box{margin-bottom:14px}
.rn-row{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:12px 16px}
.rn-row p{margin:0;color:var(--muted)}
.tn-msg.mid{color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
