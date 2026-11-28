import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label, count=1):
    global html
    n = html.count(old)
    if n != count:
        raise SystemExit(f"[{label}] expected {count} match(es), found {n}")
    html = html.replace(old, new)

# --- CSP: o jogo não pode enviar dados para lado nenhum nem carregar scripts externos
once('<meta charset="utf-8"><meta name="viewport"',
     '<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; img-src data: https:; font-src data:; connect-src \'none\'; base-uri \'none\'; form-action \'none\'"><meta name="viewport"',
     "csp")

# --- option(): escapar também o value
once("const option=(value,label,selected)=>'<option value=\"'+value+'\" ",
     "const option=(value,label,selected)=>'<option value=\"'+esc(value)+'\" ", "option")

# --- novas variáveis de estado da gravação
once("let careerId=null,careerMenuOpen=false,careerBusy=false,careerEntries=[],careerDb=null;",
     "let careerId=null,careerMenuOpen=false,careerBusy=false,careerEntries=[],careerDb=null;\n"
     "let booting=false,protectLocalSave=false,saveTimer=null,savePending=false;", "vars")

# --- save(): IndexedDB como gravação principal, no máximo uma escrita a cada 400 ms
NEW_SAVE = r"""function save(){
  if(!state)return true;
  careerId??=careerIdNew();
  if(!globalThis.indexedDB)return saveLocal();
  savePending=true;
  clearTimeout(saveTimer);
  saveTimer=setTimeout(()=>void flushSave(),400);
  return true;
}
function saveLocal(){
  if(protectLocalSave)return false;
  try{
    localStorage.setItem(key,JSON.stringify({careerId,career:state}));
    localStorage.removeItem(key+':fallback');
    return true;
  }catch{return false;}
}
async function flushSave(){
  clearTimeout(saveTimer);saveTimer=null;
  if(!savePending||!state)return;
  savePending=false;
  const id=careerId;
  try{
    await storeCareer();
    try{
      localStorage.setItem(key+':fallback',id);
      if(!protectLocalSave)localStorage.removeItem(key);
    }catch{}
  }catch{
    if(!saveLocal())message('Não foi possível guardar o progresso neste navegador. Usa «Exportar carreira» para não o perder.');
  }
}
addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')void flushSave();});
addEventListener('pagehide',()=>{void flushSave();});
function downloadText(text,name){
  const url=URL.createObjectURL(new Blob([text],{type:'application/json'}));
  const link=document.createElement('a');link.href=url;link.download=name;link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
async function exportStoredCareer(id){
  try{
    const stored=await readCareerStore('careers',id);
    if(!stored?.data)throw Error('Gravação inexistente.');
    downloadText(stored.data,'Hoquei_Manager_Gravacao_'+String(id).replace(/[^\w-]+/g,'_')+'.json');
    message('Gravação exportada para a pasta de transferências.');
  }catch{message('Não foi possível exportar esta gravação.');}
}
async function keepUnreadableSave(raw){
  const id='recuperacao:'+Date.now();
  const db=await openCareerDatabase();
  await new Promise((resolve,reject)=>{
    const transaction=db.transaction(['metadata','careers'],'readwrite');
    transaction.objectStore('metadata').put({id,kind:'recovery',time:Date.now()});
    transaction.objectStore('careers').put({id,data:raw});
    transaction.oncomplete=resolve;
    transaction.onabort=transaction.onerror=()=>reject(transaction.error??new Error('Não foi possível guardar.'));
  });
}
function recoveryEntries(){
  const list=careerEntries.filter(e=>e.kind==='recovery');
  if(!list.length)return '';
  return '<h3>Gravações que não abriram</h3><p>Estas gravações não abriram nesta versão do jogo. Ficaram guardadas para não se perderem. Exporta-as para as guardares fora do navegador.</p>'+
    list.map(e=>'<div class="fixture bar"><span>'+new Date(e.time).toLocaleString('pt-PT',{dateStyle:'short',timeStyle:'short'})+'</span>'+
      '<button data-act="career-export" data-save-id="'+esc(e.id)+'" '+(careerBusy?'disabled':'')+'>Exportar</button></div>').join('');
}
"""
m = re.search(r"function save\(\)\{.*?\n\}\nfunction archiveSeasonBackup\(\)\{", html, re.S)
if not m:
    raise SystemExit("[save] not found")
html = html[:m.start()] + NEW_SAVE + "function archiveSeasonBackup(){" + html[m.end():]

# --- menu de carreiras: exportar qualquer gravação e listar as que não abriram
once("(kind==='backup'?'Abrir como nova carreira':'Retomar')+'</button></div>').join(''):",
     "(kind==='backup'?'Abrir como nova carreira':'Retomar')+'</button> <button data-act=\"career-export\" data-save-id=\"'+esc(e.id)+'\" '+(careerBusy?'disabled':'')+'>Exportar</button></div>').join(''):",
     "menu-export")
once("      '<button data-act=\"'+(kind==='backup'?'career-restore':'career-load')+'\"",
     "      '<span class=\"actions\"><button data-act=\"'+(kind==='backup'?'career-restore':'career-load')+'\"", "menu-wrap-open")
once("'>Exportar</button></div>').join(''):", "'>Exportar</button></span></div>').join(''):", "menu-wrap-close")
once("entries('slot','Carreiras')+entries('backup','Cópias de fim de época')+'</section>'",
     "entries('slot','Carreiras')+entries('backup','Cópias de fim de época')+recoveryEntries()+'</section>'", "menu-recovery")
once("    case 'career-restore':void selectSavedCareer(button.dataset.saveId,'backup');break;",
     "    case 'career-restore':void selectSavedCareer(button.dataset.saveId,'backup');break;\n"
     "    case 'career-export':void exportStoredCareer(button.dataset.saveId);break;", "export-case")

# --- mensagens mais claras quando uma gravação não abre
once("catch{message('Não foi possível trocar de carreira. A gravação atual continua disponível.');}",
     "catch{message('Esta gravação não abriu nesta versão do jogo. Continua guardada em «Carregar carreira», onde a podes exportar.');}",
     "select-msg")
once("finally{careerBusy=false;render();}", "finally{careerBusy=false;booting=false;render();}", "finally", count=2)
once("function commit(text=''){const saved=save();render();message([text,saved?'':'Gravação automática indisponível. Usa «Exportar carreira» para guardar o progresso.'].filter(Boolean).join(' '));}",
     "function commit(text=''){const saved=save();render();message([text,saved?'':'Não foi possível guardar o progresso neste navegador. Usa «Exportar carreira» para não o perder.'].filter(Boolean).join(' '));}",
     "commit")

# --- ecrã de espera enquanto a carreira carrega do IndexedDB
once("  if(!state){\n    $('identity').textContent=",
     "  if(!state){\n    if(booting){$('identity').textContent='';$('app').innerHTML='<section class=\"panel\" aria-busy=\"true\"><p>A carregar a carreira…</p></section>';return;}\n    $('identity').textContent=",
     "booting-view")

# --- manter o foco do teclado quando o ecrã é redesenhado
once("function render(){\n  document.body.classList.toggle('in-career',!!state);",
     r"""function render(){
  const app=$('app'),active=document.activeElement;
  let restore=null;
  if(active&&active!==app&&app.contains(active)){
    if(active.id)restore='#'+CSS.escape(active.id);
    else if(active.dataset?.act)restore='[data-act="'+CSS.escape(active.dataset.act)+'"]'+
      (active.dataset.id!==undefined?'[data-id="'+CSS.escape(active.dataset.id)+'"]':'')+
      (active.dataset.saveId!==undefined?'[data-save-id="'+CSS.escape(active.dataset.saveId)+'"]':'');
  }
  renderView();
  if(restore&&(!document.activeElement||document.activeElement===document.body)){
    const target=app.querySelector(restore);
    if(target&&!target.disabled)target.focus({preventScroll:true});
  }
}
function renderView(){
  document.body.classList.toggle('in-career',!!state);""", "render-focus")

# --- arranque: nunca apagar uma gravação que não passa na validação
m = re.search(r"try\{\n  const local=localStorage\.getItem\(key\);\n  if\(local\)\{\n    const stored=JSON\.parse\(local\);\n    const previous=stored\.career\?\?stored;\n    if\(typeof stored\.careerId==='string'\)careerId=stored\.careerId;\n(    const needsUpdate=[^\n]*\n)    state=validate\(previous\);\n    if\(needsUpdate\)save\(\);\n  \}\n\}catch\{\}\nif\(state\)\{syncCoachOffers\(\);league=teamGroup\(\);\}\n\nrender\(\);\ntry\{\n  const fallback=!state&&localStorage\.getItem\(key\+':fallback'\);\n  if\(fallback\)void selectSavedCareer\(fallback,'slot'\);\n\}catch\{\}", html)
if not m:
    raise SystemExit("[boot] not found")
needs = m.group(1)
BOOT = ("let unreadableLocal=null;\n"
        "try{\n"
        "  const local=localStorage.getItem(key);\n"
        "  if(local){\n"
        "    try{\n"
        "      const stored=JSON.parse(local);\n"
        "      const previous=stored.career??stored;\n"
        "      if(typeof stored.careerId==='string')careerId=stored.careerId;\n"
        "  " + needs +
        "      state=validate(previous);\n"
        "      save();\n"
        "    }catch{state=null;careerId=null;unreadableLocal=local;protectLocalSave=true;}\n"
        "  }\n"
        "}catch{}\n"
        "if(state){syncCoachOffers();league=teamGroup();}\n"
        "let bootFallback=null;\n"
        "try{bootFallback=!state&&!unreadableLocal&&localStorage.getItem(key+':fallback');}catch{}\n"
        "booting=Boolean(bootFallback);\n"
        "render();\n"
        "if(bootFallback)void selectSavedCareer(bootFallback,'slot');\n"
        "if(unreadableLocal){\n"
        "  keepUnreadableSave(unreadableLocal).then(()=>{\n"
        "    protectLocalSave=false;\n"
        "    try{localStorage.removeItem(key);}catch{}\n"
        "    message('A carreira guardada não abriu nesta versão do jogo. Não foi apagada: está em «Carregar carreira», na secção «Gravações que não abriram», onde a podes exportar.');\n"
        "  }).catch(()=>message('A carreira guardada não abriu nesta versão do jogo. Não foi apagada: abre a versão anterior do jogo e usa «Exportar carreira».'));\n"
        "}")
html = html[:m.start()] + BOOT + html[m.end():]

OUT.write_text(html, encoding="utf-8")
print("ok", OUT, len(html))
