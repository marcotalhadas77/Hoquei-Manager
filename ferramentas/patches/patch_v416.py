"""V4.16 · Uma só mensagem por proposta:
- o desfecho de uma proposta ou pedido de empréstimo (jogador recusou, expirou, retirada, vendido, recusada)
  fica escrito na mensagem original («↳ …») em vez de criar uma mensagem nova repetida;
- quando a proposta já está fechada, a mensagem deixa de mostrar «Ver propostas» e mostra o que aconteceu."""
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
// ===== V4.16 · Desfecho das propostas na mensagem original =====
function ofOrigNews(pid,team){let r=null;for(const n of state.dailyNews??[])if((n.ofLink||n.lnLink)&&n.pid===pid&&n.team===team&&state.today-n.day<=30*DAY)r=n;return r;}
pushNews=(prev=>function(item){
  try{
    if(state&&item?.kind==='offer'&&!item.ofLink&&!item.lnLink&&!item.actions&&item.pid!=null){
      const o=ofOrigNews(item.pid,item.team);
      const closed=o&&(o.ofLink?(()=>{const x=ofFor(o);return x&&x.status!=='open'&&x.status!=='final';})():(()=>{const x=lnFor(o);return x&&x.status!=='open';})());
      if(o&&closed&&!o.outcome){o.outcome=item.text;return o;}
    }
  }catch(e){console.error(e);}
  return prev(item);
})(pushNews);
function ofFor(n){let r=null;for(const o of (typeof ofIn==='function'?ofIn():[]))if(o.pid===n.pid&&o.suitor===n.team&&(o.day??0)>=n.day-DAY&&(o.day??0)<=n.day+DAY)r=o;return r;}
function lnFor(n){let r=null;for(const o of (typeof lnOffers==='function'?lnOffers():[]))if(o.pid===n.pid&&o.borrower===n.team&&(o.day??0)>=n.day-DAY&&(o.day??0)<=n.day+DAY)r=o;return r;}
function ofOutcomeText(o){
  const last=o.log?.[o.log.length-1]??'';
  return o.status==='accepted'?'Vendido: '+last.replace(/^Aceite por /,'aceitaste ')+'.':o.status==='refused'?'Recusaste a proposta.':o.status==='expired'?'A proposta expirou sem resposta.':
    o.status==='playerNo'?'O jogador recusou ir. O negócio caiu.':o.status==='withdrawn'?'Proposta retirada'+(last.includes(':')?': '+last.split(':').slice(1).join(':').trim():'.'):'';
}
newsButtons=(prev=>function(n){
  try{
    if(n?.ofLink||n?.lnLink){
      let out=n.outcome??'';
      if(n.ofLink){const o=ofFor(n);if(o&&o.status!=='open'&&o.status!=='final'&&!out)out=ofOutcomeText(o);if(o&&(o.status==='open'||o.status==='final'))out='';}
      if(n.lnLink){const o=lnFor(n);if(o&&o.status!=='open'&&!out)out=o.status==='accepted'?'Aceitaste o empréstimo.':o.status==='refused'?'Recusaste o pedido.':'O pedido expirou sem resposta.';if(o&&o.status==='open')out='';}
      if(out)return '<p class="news-answer">↳ '+esc(out)+'</p>';
    }
  }catch(e){console.error(e);}
  return prev(n);
})(newsButtons);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
