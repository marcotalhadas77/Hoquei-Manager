"""V6.37 · Apagar carreiras guardadas (pedido do utilizador com imagem do ecrã «Carreiras guardadas»).
Cada linha (carreiras, cópias de fim de época e gravações que não abriram) ganha «Apagar», menos a carreira aberta
agora («Atual»). Confirmação numa janela do jogo; apaga a gravação de dentro do jogo (metadata + careers) e a ligação
ao ficheiro da «Gravar como…»; os ficheiros .hoquei gravados numa pasta não são tocados."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.37 · Apagar carreiras guardadas =====
function del37Label(e){
  if(!e)return 'esta gravação';
  const when=new Date(e.time).toLocaleString('pt-PT',{dateStyle:'short',timeStyle:'short'});
  if(e.kind==='recovery')return 'Gravação que não abriu · '+when;
  let nm='';try{nm=club(e.team)+' · ';}catch{}
  return nm+e.year+'/'+String(e.year+1).slice(-2)+' · '+when+(e.kind==='backup'?' (cópia de fim de época)':'');
}
careerMenu=(prev=>function(){
  const html=prev();
  return html.replace(/(<button data-act="career-export" data-save-id="([^"]*)"[^>]*>Exportar<\/button>)/g,(m,b,id)=>{
    const raw=id.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
    if(raw===careerId)return m;
    return b+' <button class="del37" data-del37="'+id+'" '+(careerBusy?'disabled':'')+' title="Apagar esta gravação do jogo">Apagar</button>';
  });
})(careerMenu);
function del37Close(){document.getElementById('del37Ov')?.remove();}
function del37Ask(id){
  del37Close();
  const e=careerEntries.find(x=>x.id===id);
  const o=document.createElement('div');o.id='del37Ov';
  o.innerHTML='<div class="of39-box del37-box" role="dialog" aria-modal="true"><header><div><small>Carreiras guardadas</small><h3>Apagar a gravação?</h3></div>'+
    '<button class="of39-x" data-del37x aria-label="Fechar">×</button></header>'+
    '<p class="del37-nm">'+esc(del37Label(e))+'</p>'+
    '<p class="del37-tx">A gravação sai do jogo e não se pode recuperar. Os ficheiros .hoquei que gravaste numa pasta com «Gravar como…» ficam como estão.</p>'+
    '<div class="del37-bt"><button data-del37x>Cancelar</button><button class="primary del37-go" data-del37go="'+esc(id)+'">Apagar</button></div></div>';
  document.body.appendChild(o);
  o.querySelector('[data-del37x]')?.focus();
}
async function del37Do(id){
  if(careerBusy||id===careerId)return;
  careerBusy=true;del37Close();render();
  try{
    const db=await openCareerDatabase();
    await new Promise((resolve,reject)=>{
      const t=db.transaction(['metadata','careers'],'readwrite');
      t.objectStore('metadata').delete(id);t.objectStore('careers').delete(id);
      t.oncomplete=resolve;t.onabort=t.onerror=()=>reject(t.error??new Error('Não foi possível apagar.'));
    });
    try{const h=await hmfOpenDb();await new Promise(res=>{const t=h.transaction('handles','readwrite');t.objectStore('handles').delete(id);t.oncomplete=res;t.onerror=t.onabort=res;});}catch{}
    careerEntries=careerEntries.filter(x=>x.id!==id);
    message('Gravação apagada.');
  }catch(e){console.error(e);message('Não foi possível apagar a gravação.');}
  finally{careerBusy=false;render();}
}
window.addEventListener('click',ev=>{
  const t=ev.target.closest?.('[data-del37],[data-del37x],[data-del37go]');
  if(!t){if(ev.target?.id==='del37Ov')del37Close();return;}
  ev.preventDefault();ev.stopPropagation();
  if(t.hasAttribute('data-del37')){if(!t.disabled)del37Ask(t.dataset.del37);}
  else if(t.hasAttribute('data-del37go'))void del37Do(t.dataset.del37go);
  else del37Close();
},true);
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&document.getElementById('del37Ov')){ev.stopPropagation();del37Close();}},true);
"""

CSS = r"""
/* V6.37 · Apagar carreiras guardadas */
#del37Ov{position:fixed;inset:0;z-index:95;display:grid;place-items:center;background:rgba(3,6,12,.72)}
.del37-box .del37-nm{margin:0 0 8px;font-weight:800;color:#ffd56e}
.del37-box .del37-tx{margin:0 0 16px;color:#c7cedb;line-height:1.45}
.del37-bt{display:flex;justify-content:flex-end;gap:8px}
.del37-bt .del37-go{background:#c81e2b;border-color:#c81e2b;color:#fff}
button.del37{color:#ff8b8b;border-color:rgba(255,120,120,.35)}
button.del37:hover{background:rgba(200,30,43,.18);color:#fff}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.37 · apagar carreiras guardadas")
