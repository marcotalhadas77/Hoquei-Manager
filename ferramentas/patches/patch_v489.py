"""V4.89 · Gravar como… (pedido do utilizador: «o save não gera um ficheiro? para depois carregar e salvar com o nome?»):
- Botão «Gravar como…» ao lado da disquete: abre a janela do Windows para escolher a pasta e escrever o nome
  (ex.: «Benfica 2027.hoquei»). A partir daí a disquete grava também por cima desse ficheiro (como o «Gravar» do FM);
  as gravações automáticas continuam só por dentro do jogo.
- «Abrir gravação…» no ecrã inicial e em «Carregar jogo»: escolhe um ficheiro .hoquei (ou .json exportado antes) e o
  jogo continua a partir dele; essa carreira fica ligada ao ficheiro.
- O ficheiro guarda a carreira inteira (`{jogo,gravado,careerId,career}`); a ligação carreira ↔ ficheiro fica
  numa base própria (`hm-ficheiros`), por isso a disquete continua a gravar no ficheiro depois de fechar e abrir o jogo
  (o Windows pode pedir autorização uma vez).
- Sem a janela do Windows (navegador antigo): «Gravar como…» pede o nome e descarrega o ficheiro; «Abrir» usa a escolha
  de ficheiro normal."""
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
// ===== V4.89 · Gravar como… / Abrir gravação… (ficheiros com nome) =====
const HMF={handle:null,career:null,name:''};
const HMF_TYPES=[{description:'Gravação do Hoquei Manager',accept:{'application/json':['.hoquei','.json']}}];
let hmfDb=null;
function hmfOpenDb(){
  if(!globalThis.indexedDB)return Promise.reject(new Error('sem base'));
  hmfDb??=new Promise((res,rej)=>{const r=indexedDB.open('hm-ficheiros',1);r.onupgradeneeded=()=>r.result.createObjectStore('handles');r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error);}).catch(e=>{hmfDb=null;throw e;});
  return hmfDb;
}
async function hmfRemember(id,h){try{const db=await hmfOpenDb();await new Promise((res,rej)=>{const t=db.transaction('handles','readwrite');t.objectStore('handles').put(h,id);t.oncomplete=res;t.onerror=()=>rej(t.error);});}catch{}}
async function hmfRecall(id){try{const db=await hmfOpenDb();return await new Promise(res=>{const q=db.transaction('handles').objectStore('handles').get(id);q.onsuccess=()=>res(q.result??null);q.onerror=()=>res(null);});}catch{return null;}}
function hmfText(){return JSON.stringify({jogo:'Hoquei Manager',gravado:Date.now(),careerId,career:state});}
async function hmfWrite(h){const w=await h.createWritable();await w.write(new Blob([hmfText()],{type:'application/json'}));await w.close();}
async function hmfAllowed(h){
  try{const o={mode:'readwrite'};if(!h.queryPermission)return true;if(await h.queryPermission(o)==='granted')return true;return await h.requestPermission(o)==='granted';}catch{return false;}
}
function hmfSuggested(){
  try{const y=state.year;return (club(state.team)+' '+y+'-'+String(y+1).slice(-2)).replace(/[\\/:*?"<>|]/g,'');}catch{return 'Hoquei Manager';}
}
async function hmfSaveAs(){
  if(!state)return;
  careerId??=careerIdNew();
  try{await storeCareer();}catch{}
  if(typeof showSaveFilePicker==='function'){
    let h;try{h=await showSaveFilePicker({suggestedName:hmfSuggested()+'.hoquei',types:HMF_TYPES});}catch(e){if(e?.name!=='AbortError')message('Não foi possível abrir a janela para gravar.');return;}
    try{await hmfWrite(h);HMF.handle=h;HMF.career=careerId;HMF.name=h.name;await hmfRemember(careerId,h);hdrLayout();
      message('Jogo gravado no ficheiro «'+h.name+'». A disquete passa a gravar também neste ficheiro.');}
    catch{message('Não foi possível escrever o ficheiro «'+(h?.name??'')+'».');}
    return;
  }
  const n=prompt('Nome da gravação:',hmfSuggested());if(n==null)return;
  const name=(n.trim()||hmfSuggested()).replace(/[\\/:*?"<>|]/g,'')+'.hoquei';
  downloadText(hmfText(),name);message('Ficheiro «'+name+'» guardado na pasta Transferências.');
}
async function hmfOpen(){
  if(typeof showOpenFilePicker!=='function'){document.getElementById('import')?.click();return;}
  let h;try{[h]=await showOpenFilePicker({types:HMF_TYPES,multiple:false});}catch(e){if(e?.name!=='AbortError')message('Não foi possível abrir a janela para escolher o ficheiro.');return;}
  try{
    const raw=JSON.parse(await (await h.getFile()).text()),data=raw&&raw.career&&raw.jogo==='Hoquei Manager'?raw.career:raw;
    const imported=validate(data);
    if(state)try{await storeCareer();}catch{}
    const id=typeof raw?.careerId==='string'&&raw.careerId?raw.careerId:careerIdNew();
    setCareer(imported,id);titleOpen=false;careerMenuOpen=false;
    HMF.handle=h;HMF.career=id;HMF.name=h.name;await hmfRemember(id,h);
    commit('Gravação «'+h.name+'» aberta. A disquete grava por cima deste ficheiro; «Gravar como…» cria outro.');
  }catch(e){console.error(e);message('Este ficheiro não é uma gravação do Hoquei Manager que esta versão consiga abrir.');}
}
// a disquete grava por dentro e, se a carreira estiver ligada a um ficheiro, também no ficheiro
saveNow=(prev=>async function(){
  await prev();
  try{
    if(!state||!careerId)return;
    let h=HMF.career===careerId?HMF.handle:null;
    if(!h){h=await hmfRecall(careerId);if(h){HMF.handle=h;HMF.career=careerId;HMF.name=h.name;}}
    if(!h)return;
    if(!(await hmfAllowed(h)))return message('Jogo gravado. O ficheiro «'+h.name+'» não foi atualizado (sem autorização do Windows).');
    await hmfWrite(h);
    message('Jogo gravado às '+new Date().toLocaleTimeString('pt-PT',{hour:'2-digit',minute:'2-digit'})+' e no ficheiro «'+h.name+'».');
  }catch(e){console.error(e);message('Jogo gravado, mas o ficheiro não foi atualizado. Usa «Gravar como…».');}
})(saveNow);
$('saveGame').onclick=()=>{void saveNow();};
// botões
hdrLayout=(prev=>function(){
  prev();
  try{
    const s=document.getElementById('saveGame');if(!s)return;
    let b=document.getElementById('hmSaveAs');
    if(!b){b=document.createElement('button');b.id='hmSaveAs';b.type='button';b.className='menu-mini hm-saveas';b.textContent='Gravar como…';b.dataset.hmf='saveas';}
    if(s.nextElementSibling!==b)s.after(b);
    b.hidden=s.hidden||!state;
    const linked=HMF.career===careerId&&HMF.name;
    b.title=linked?'Gravar a carreira noutro ficheiro (agora ligada a «'+HMF.name+'»)':'Gravar a carreira num ficheiro com nome, numa pasta à escolha';
    s.title=linked?'Gravar jogo (também no ficheiro «'+HMF.name+'»)':'Gravar jogo';
    for(const t of document.querySelectorAll('[data-act="title-load"],[data-act="career-new"]')){
      if(t.parentElement.querySelector('[data-hmf="open"]'))continue;
      const o=document.createElement('button');o.type='button';o.dataset.hmf='open';
      if(t.dataset.act==='title-load'){o.innerHTML='Abrir gravação…<small>Abre um ficheiro .hoquei guardado numa pasta</small>';}
      else o.textContent='Abrir gravação…';
      t.after(o);
    }
  }catch(e){console.error(e);}
})(hdrLayout);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-hmf]');if(!t)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.hmf==='saveas')void hmfSaveAs();else if(t.dataset.hmf==='open')void hmfOpen();
},true);
hdrLayout();
"""
CSS = r"""
/* ===== V4.89 · Gravar como… ===== */
.hm-saveas{white-space:nowrap}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
