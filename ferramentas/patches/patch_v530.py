"""V5.30 · Propostas de patrocínio param os dias a correr (indicação do utilizador: «não parou para poder escolher»).
- Quando chega uma proposta nova de patrocínio, o «Avançar dia» que está a correr sozinho pára e abre a mensagem
  (`SP7SEEN` = propostas abertas no clique em «Avançar dia»; `ixShouldStop` pára se houver outra).
- Na caixa de correio a proposta aberta aparece como «Responder» e entra no filtro «À espera de resposta» (`ibPending`).
- Continua a não bloquear o «Avançar dia»: se não responderes, acaba ao fim de 7 dias."""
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
// ===== V5.30 · Propostas de patrocínio param os dias a correr e aparecem como «Responder» =====
function sp7OpenIds(){try{return (state?.sp7?.off??[]).filter(o=>o.st==='open'&&o.team===state.team).map(o=>o.id);}catch{return [];}}
// propostas que já existiam quando carregaste em «Avançar dia» (as que chegam depois param os dias, mesmo no 1.º dia)
let SP7SEEN=new Set();
window.addEventListener('click',e=>{if(e.target.closest?.('#advanceDay')&&!ixRun)SP7SEEN=new Set(sp7OpenIds());},true);
ixShouldStop=(prev=>function(before){
  if(prev(before))return true;
  try{return sp7OpenIds().some(id=>!SP7SEEN.has(id));}catch{return false;}
})(ixShouldStop);
// quando os dias param por causa de uma proposta, abre essa mensagem
ixShowUnread=(prev=>function(){
  prev();
  try{
    if(!state||state.match||state.matchSummary||tab!==tabs[0]||playerPageId!=null)return;
    const o=(state.sp7?.off??[]).filter(o=>o.st==='open'&&o.team===state.team&&!SP7SEEN.has(o.id)).at(-1);
    if(o?.nid!=null){ibSel='n'+o.nid;ibUserPick=true;SP7SEEN.add(o.id);render();}
  }catch(e){console.error(e);}
})(ixShowUnread);
ibPending=(prev=>function(n){
  if(prev(n))return true;
  try{if(n?.kind!=='sp7'||n.outcome)return false;const o=sp7Find(n.sp7);return Boolean(o&&o.st==='open'&&o.team===state.team);}catch{return false;}
})(ibPending);
// notícia quando fechas um patrocínio (pedido do utilizador)
sp7Sign=(prev=>function(o,a,n,bt,bc){
  const ok=prev(o,a,n,bt,bc);
  try{
    if(ok&&o.team===state.team){
      const d=o.slot==='b'?sp7C(o.team).b.filter(Boolean).at(-1):sp7C(o.team)[o.slot];
      const what=o.slot==='shirt'?'da camisola':o.slot==='shorts'?'dos calções':'de uma placa no pavilhão';
      const prem=d&&(d.bt||d.bc)?', com '+cash(d.bt)+' se formos campeões e '+cash(d.bc)+' por cada taça ganha':'';
      pushNews({kind:'sp7n',mine:true,team:state.team,text:'Patrocínio fechado: '+o.co+' fica com o patrocínio '+what+'. '+cash(a)+' por época até '+sp7Season(state.year+Math.max(1,n)-1)+prem+'.'});
    }
  }catch(e){console.error(e);}
  return ok;
})(sp7Sign);
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
