"""V4.88 · Tática mais clara (pedido do utilizador, com imagem: «o estilo tático não mostra as táticas 2-2…» e «posse de bola
repete»):
- O sistema (2-2, 1-2-1, 3-1, 4-0, 2-1-1, 1-3) escolhe-se numa lista por cima da pista, como a «Formação» do FM, com a
  explicação por baixo; sai o cartão «Com posse de bola» da esquerda (era repetido).
- Estilo tático: cada estilo mostra o sistema no nome (ex.: «Pressão alta · 4-0») e por baixo o resumo das quatro partes da
  tática (Sistema, Ao recuperar, Ao perder, Defesa); explica que mudar uma parte passa a «Personalizado».
- Nomes das posições na pista abreviados (Av. esquerdo, Base dir.…) para não se sobreporem."""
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
// ===== V4.88 · Tática mais clara: sistema por cima da pista, resumo do estilo, posições abreviadas =====
const tqAbbr=t=>String(t).replace('Avançado','Av.').replace('Exterior','Ext.').replace(/ esquerd[oa]$/,' esq.').replace(/ direit[oa]$/,' dir.');
tqRink=(prev=>function(...a){
  return prev(...a).replace(/<span class="tq-role">([^<]*)<\/span>/g,(m,t)=>'<span class="tq-role" title="'+t+'">'+tqAbbr(t)+'</span>');
})(tqRink);
tqTable=(prev=>function(...a){return prev(...a).replace('>Pos. nat.</th>','>Nat.</th>');})(tqTable);
const tqSysShort=k=>(attackSystems[k]?.label??'').split(' ')[0];
tacticsPage=(prev=>function(){
  if(TQ.sub!=='geral')return prev();
  const html=prev();
  try{
    const plan=state.tactic,five=selection(state.team),slots=tqAssign(plan,five);
    const pi=tqProfile(plan),ment=state.mentality??'eq';
    const v=famOf(plan),[fl,fc]=famLabel(v);
    let load=70;try{load=Math.round(strength(state.team).load);}catch{}
    const il=load>=92?'Muito alta':load>=82?'Alta':load>=70?'Média':'Baixa';
    const sys=attackSystems[plan.organizedAttack],def=defenseSystems[plan.organizedDefense];
    const bul=h=>(h??'').split(/\.\s+/).map(s=>s.replace(/\.$/,'')).filter(Boolean).map(s=>[s,'']);
    const T=tacticalPhases;
    const sum='<ul class="tq-sum"><li><span>Sistema</span><b>'+esc(sys.label)+'</b></li><li><span>Ao recuperar a bola</span><b>'+esc(T.attackingTransition.options[plan.attackingTransition])+'</b></li>'+
      '<li><span>Ao perder a bola</span><b>'+esc(T.defensiveTransition.options[plan.defensiveTransition])+'</b></li><li><span>Defesa</span><b>'+esc(def.label)+'</b></li></ul>';
    const left='<div class="tq-left">'+
      '<section class="tq-card tq-style"><h4>Estilo tático</h4><select data-tq-style aria-label="Estilo tático">'+
        coachProfiles.map((c,i)=>option(String(i),c.label+' · '+tqSysShort(c.plan.organizedAttack),String(pi))).join('')+(pi<0?option('-1','Personalizado (escolhido por ti)','-1'):'')+'</select>'+
        '<p class="tq-hint">'+esc(pi>=0?coachProfiles[pi].hint:'As quatro partes foram escolhidas por ti.')+' Um estilo pronto escolhe de uma vez as quatro partes da tática; se mudares alguma, passa a «Personalizado».</p>'+sum+
        '<h4>Mentalidade</h4><select data-tq-ment aria-label="Mentalidade">'+Object.entries(MENT487).map(([k,m])=>option(k,m.l,ment)).join('')+'</select>'+
        '<p class="tq-hint">'+(ment==='eq'?'Equilíbrio entre atacar e defender.':ment.includes('of')?'Mais gente na frente: mais força no ataque, menos na defesa e mais cansaço.':'Mais cuidado atrás: defesa mais forte, ataque mais fraco e menos cansaço.')+'</p></section>'+
      tqCard('tr','Em transição',[['Ao recuperar a bola · '+T.attackingTransition.options[plan.attackingTransition],''],['Ao perder a bola · '+T.defensiveTransition.options[plan.defensiveTransition],'']],['attackingTransition','defensiveTransition'],plan)+
      tqCard('od','Sem posse de bola',[['Defesa · '+def.label,''],...bul(def.hint)],['organizedDefense'],plan)+'</div>';
    const sysSel='<div class="tq-form"><small>Sistema com bola</small><select data-tq-sys aria-label="Sistema com bola">'+
      Object.entries(T.organizedAttack.options).map(([k,l])=>option(k,l,plan.organizedAttack)).join('')+'</select><p class="tq-hint">'+esc(sys.hint)+'</p></div>';
    const mid='<div class="tq-mid"><div class="tq-meters">'+tqBar('Entrosamento',v,v+'% · '+fl,fc)+tqBar('Intensidade',(load-45)*1.6,il,load>=92?'r':load>=82?'y':'g')+'</div>'+
      '<div class="tq-field">'+sysSel+tqRink(plan,slots,five)+tqBench()+'</div></div>';
    const i=html.indexOf('<div class="tq-grid">');
    if(i<0)return html;
    return html.slice(0,i)+'<div class="tq-grid">'+left+mid+tqTable(slots,five)+'</div></div>';
  }catch(e){console.error(e);return html;}
})(tacticsPage);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.closest?.('.tq-page')||!el.hasAttribute('data-tq-sys'))return;
  const v=el.value;if(!Object.hasOwn(tacticalPhases.organizedAttack.options,v)||state.tactic.organizedAttack===v)return;
  state.tactic.organizedAttack=v;commit('Sistema: '+tacticalPhases.organizedAttack.options[v]+'.');
});
"""
CSS = r"""
/* ===== V4.88 · Tática mais clara ===== */
.tq-sum{list-style:none;margin:0 0 12px;padding:8px 10px;border-radius:10px;background:#ffffff08;border:1px solid #ffffff12;display:grid;gap:5px}
.tq-sum li{display:flex;justify-content:space-between;gap:8px;font-size:.74rem}
.tq-sum span{color:var(--muted)}.tq-sum b{color:#fff;text-align:right}
.tq-form select{display:block;margin:4px auto 0;min-width:220px;font-weight:800;color:#ffd56e;background:#0c121b;border:1px solid #ffd56e66;border-radius:8px;padding:5px 10px;text-align:center}
.tq-form .tq-hint{margin:6px auto 0;max-width:420px;font-size:.74rem;color:var(--muted)}
.tq-role{max-width:100%;overflow:hidden;text-overflow:ellipsis}
.tq-table td.tq-pl{max-width:150px;overflow:hidden;text-overflow:ellipsis}
.tq-table td.tq-fun{max-width:118px;overflow:hidden;text-overflow:ellipsis}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
