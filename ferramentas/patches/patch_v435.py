"""V4.35 · Perfil e barra de cima:
- «Acordos e alterações» sai do separador Contrato (quase sempre vazio, não existe no FM); as alterações ao
  contrato passam para o separador Histórico;
- Mercado (separador Transferência): «Situação de transferência» e «Propostas» passam a listas que descem,
  com ✓ na opção atual (como no FM); escolher uma opção grava logo;
- barra de cima: «Gravar jogo» passa a um botão com uma disquete ao lado do Menu (lado esquerdo) e o botão
  «Avançar dia / DEVE RESPONDER» fica o primeiro da direita."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("""+'</div></section>'+
    '<section class="fx-month"><header><span>Acordos e alterações</span><small>O que mudou no contrato</small></header>'+
    (dl.length?'<ul class="pp-deals">'+dl.map(d=>'<li><small>'+shortDate(d.day)+'</small> '+esc(d.text)+'</li>').join('')+'</ul>':'<p class="fx-empty">Sem alterações ao contrato.</p>')+'</section>';""",
     """+'</div></section>';""", "deals-out")

JS = r"""
// ===== V4.35 · Perfil (histórico do contrato, listas que descem) e barra de cima =====
playerHistoryPage=(prev=>function(p){
  const h=prev(p),dl=(p.dealLog??[]).slice().reverse();
  if(!dl.length)return h;
  return h+'<section class="fx-month"><header><span>Alterações ao contrato</span><small>Renovações, aumentos e acordos</small></header><ul class="pp-deals">'+dl.map(d=>'<li><small>'+shortDate(d.day)+'</small> '+esc(d.text)+'</li>').join('')+'</ul></section>';
})(playerHistoryPage);
const TR_RULES={none:'Avaliar uma a uma',acima:'Aceitar as que chegarem ao preço pedido',rejeitar:'Rejeitar todas'};
function ddHtml(label,cur,items){
  return '<div class="dd"><small class="dd-lab">'+label+'</small><button type="button" class="dd-btn">'+esc(cur)+'<i>▾</i></button><div class="dd-menu">'+
    items.map(([attrs,txt,on])=>'<button type="button" class="dd-item'+(on?' on':'')+'" '+attrs+'><span class="dd-chk">'+(on?'✓':'')+'</span>'+esc(txt)+'</button>').join('')+'</div></div>';
}
trMarketPanel=function(p){
  if(p.team!==state.team)return '';
  const st=trStatus(p),rule=p.offerRule||'none';
  const stDD=ddHtml('Situação de transferência',TR_STATUS[st]??'Sem estado',Object.entries(TR_STATUS).map(([k,l])=>['data-tr-status="'+k+'" data-pid="'+p.id+'"',l,st===k]));
  const ruleDD=ddHtml('Propostas',TR_RULES[rule]??TR_RULES.none,Object.entries(TR_RULES).map(([k,l])=>['data-tr-rule="'+k+'" data-pid="'+p.id+'"',l,rule===k]));
  return '<section class="fx-month tr-mk"><header><span>Mercado</span><small>Como o clube trata as propostas por '+esc(p.name)+'</small></header><div class="tr-mk-body">'+
    stDD+ruleDD+
    '<select id="trRule" hidden>'+Object.keys(TR_RULES).map(k=>'<option value="'+k+'"'+(rule===k?' selected':'')+'></option>').join('')+'</select>'+
    '<div class="dd-price"><label>Preço pedido (€)<input id="trAsk" type="number" min="0" step="250" value="'+(p.askPrice??'')+'" placeholder="'+trRound(price(p)*1.1)+'"></label><button data-tr-save="'+p.id+'">Guardar</button></div>'+
    '<p class="tr-how">Valor de mercado: '+cash(price(p))+'. Na lista e dispensáveis recebem mais propostas (mais baixas); intransferíveis quase nenhuma (muito altas).</p></div></section>';
};
window.addEventListener('click',e=>{
  if(!state)return;
  const btn=e.target.closest?.('.dd-btn');
  if(btn){e.preventDefault();e.stopImmediatePropagation();const d=btn.closest('.dd'),open=d.classList.contains('open');document.querySelectorAll('.dd.open').forEach(x=>x.classList.remove('open'));if(!open)d.classList.add('open');return;}
  const r=e.target.closest?.('[data-tr-rule]');
  if(r){e.preventDefault();e.stopImmediatePropagation();const p=state.players[Number(r.dataset.pid)];if(!p||p.team!==state.team)return;const v=r.dataset.trRule;p.offerRule=v==='none'?undefined:v;commit('Propostas por '+p.name+': '+TR_RULES[v].toLowerCase()+'.');return;}
  if(!e.target.closest?.('.dd'))document.querySelectorAll('.dd.open').forEach(x=>x.classList.remove('open'));
},true);
// barra de cima: gravar (disquete) junto ao Menu; Avançar dia / DEVE RESPONDER à direita
function hdrLayout(){
  try{
    const s=document.getElementById('saveGame'),m=document.getElementById('toMenu');
    if(s&&!s.classList.contains('save-mini')){s.classList.add('menu-mini','save-mini');s.title='Gravar jogo';s.setAttribute('aria-label','Gravar jogo');
      s.innerHTML='<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm2 2v5h9V5H7zm5 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"/></svg>';}
    if(s&&m&&s.previousElementSibling!==m)m.after(s);
    const a=document.getElementById('advanceDay');if(a?.parentElement&&a.parentElement.lastElementChild!==a)a.parentElement.append(a);
  }catch(e){console.error(e);}
}
hdrLayout();
renderView=(prev=>function(){prev();hdrLayout();})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.35 ===== */
.dd{position:relative;display:flex;flex-direction:column;gap:4px;margin-bottom:12px}
.dd-lab{color:#aab3c5;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;font-weight:700}
.dd-btn{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;padding:8px 12px;border-radius:8px;background:#ffffff0d;border:1px solid #ffffff22;color:#fff;font:inherit;font-weight:700;text-align:left;cursor:pointer}
.dd-btn i{font-style:normal;color:#ffd56e}
.dd-menu{display:none;position:absolute;left:0;right:0;top:100%;margin-top:4px;z-index:50;background:#121826;border:1px solid #ffd56e55;border-radius:10px;box-shadow:0 14px 30px #000b;padding:4px}
.dd.open .dd-menu{display:block}
.dd-item{display:flex;align-items:center;gap:8px;width:100%;padding:8px 10px;border:0;border-radius:6px;background:transparent;color:#e9edf5;font:inherit;text-align:left;cursor:pointer}
.dd-item:hover{background:#ffffff12}
.dd-item.on{color:#ffd56e;font-weight:800}
.dd-chk{width:14px;display:inline-block;color:#ffd56e}
.dd-price{display:flex;align-items:flex-end;gap:8px;margin-bottom:8px}
.dd-price label{display:flex;flex-direction:column;gap:4px;flex:1;color:#aab3c5;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;font-weight:700}
.dd-price input{padding:8px 10px;border-radius:8px;background:#ffffff0d;border:1px solid #ffffff22;color:#fff;font:inherit}
.game-header .save-mini{display:inline-flex;align-items:center;justify-content:center;padding:6px 9px;margin-left:6px;vertical-align:middle}
.game-header .save-mini[hidden]{display:none}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
