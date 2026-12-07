"""V5.89 · Fases das taças como nos campeonatos, ao jeito do FM24 (imagens do utilizador: Taça de Portugal e Liga dos
Campeões no FM24; «quero o mesmo modelo que fizeste para os campeonatos para as taças, através do exemplo»).

Nas taças (Taças de cada país, Europa, América e Mundo) a lista «Fases» do separador Jogos e resultados passa a ter:
- cada ronda como opção (1.ª eliminatória, …, oitavos, quartos, meias-finais, final; Fase de liga, Play-in, Final Eight…),
  também as que ainda não foram sorteadas (com a data e «Ainda sem jogos»); escolher uma ronda mostra os jogos dela e a
  lista acompanha as setas ‹ › dos jogos;
- ao escolher uma ronda aparecem só os jogos dessa ronda: o quadro com as rondas todas deixa de aparecer
  (pedido do utilizador: «quero que apareça apenas o que escolhemos para o ecrã não ficar tão grande»);
- nas fases de grupos ou zonas, um submenu com cada grupo e «Todos os grupos» (por omissão), como na Liga dos Campeões
  do FM; só aparecem as tabelas escolhidas;
- a legenda das cores das taças diz «Passa à fase seguinte».
As ligas ficam como estavam (V5.87). Não muda regras nem resultados.
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

# as fases que o fr87Apply monta ficam à vista para o passo seguinte
once("FR87.nph=phases.length;", "FR87.nph=phases.length;FR87.ph=phases;", "fases")

JS = r"""
// ===== V5.89 · Fases das taças: cada ronda e cada grupo na lista «Fases» (como no FM24) =====
const FR89={sub:{},items:[]};
const FR89_RX_J=/^(J|Jornada )\d+$/;
function fr89Hd(s){return (s.querySelector(':scope>header>span')?.textContent??'').trim();}
function fr89Match(lab,n){
  lab=String(lab??'');if(lab===n||lab.startsWith(n+' · '))return true;
  const b=lab.split(' · ')[0];if(b===n)return true;
  if(n.includes(' · ')){const [a,z]=n.split(' · ');return lab.toLowerCase()===z.toLowerCase()||(b===a||lab.startsWith(a))&&lab.toLowerCase().includes(z.toLowerCase());}
  return false;
}
function fr89Active(r){
  const st=resultSelections.get(r.key);if(r.entries[st])return st;
  return Math.max(0,r.entries.findLastIndex(e=>e.played));
}
function fr89Items(p){
  if(p.sw.length)return null;
  // grupos ou zonas: uma opção por grupo + «Todos os grupos»
  const gs=p.secs.filter(s=>s.querySelector('table.fx-table'));
  const gname=s=>{const h=fr89Hd(s);return h.startsWith(p.name+' · ')?h.slice(p.name.length+3):h;};
  if(gs.length>=2&&gs.every(s=>/^(Grupo|Zona|Poule) \S+$/.test(gname(s)))){
    const w=gname(gs[0]).split(' ')[0];
    return [...gs.map(s=>({t:gname(s),kind:'g',s})),{t:w==='Zona'?'Todas as zonas':w==='Poule'?'Todas as poules':'Todos os grupos',kind:'all'}];
  }
  // rondas: uma opção por ronda (também as que ainda não se jogaram)
  const recs=p.secs.flatMap(fr87Recs);
  let canon=null;
  for(const s of p.secs){const k=s.dataset.k87;if(k&&IT59_S[k]&&(s.classList.contains('po54')||s.querySelector('.po54-grid'))){
    canon=IT59_S[k].map((sp,st)=>({t:sp.name,sp:fr87SpecSpan(k,st)}));break;}}
  if(!canon&&p.main){try{const LB=fr87LdBoxes(FR87.cname);if(LB)canon=LB.map(b=>({t:b.name,sp:b.sp}));}catch{}}
  const items=[];let jor=null;
  for(const r of recs)r.entries.forEach((e,i)=>{
    const lab=String(e.label??'');let it;
    if(FR89_RX_J.test(lab))it=jor??=(()=>{const x={t:p.name,kind:'r',idx:[],j:true};items.unshift(x);return x;})();
    else{
      const ci=(canon??[]).findIndex(x=>fr89Match(lab,x.t)),t=ci>=0?canon[ci].t:lab.split(' · ')[0];
      it=items.find(x=>x!==jor&&x.t===t&&x.key===r.key)??(()=>{const x={t,kind:'r',idx:[],ci,key:r.key,sp:ci>=0?canon[ci].sp:null};items.push(x);return x;})();
    }
    it.key??=r.key;if(it.key!==r.key)return;
    it.idx.push(i);it.go??={k:r.key,i};if(e.played)it.go={k:r.key,i};
    if(/ · (J|Jornada )\d+$/.test(lab))it.j=true;
  });
  // rondas ainda por jogar (só quando as que já existem seguem a mesma ordem)
  if(canon&&!items.some(x=>!x.j&&x.ci<0)){
    const last=Math.max(-1,...items.map(x=>x.ci??-1));
    canon.forEach((c,ci)=>{if(ci>last&&!items.some(x=>x.ci===ci))items.push({t:c.t,kind:'r',sp:c.sp,idx:[],ci});});
  }
  return items.length>=2?items:null;
}
function fr89Cur(p,pi,items,key){
  const sub=FR89.sub[key]?.pi===pi?FR89.sub[key]:null;
  if(items[0].kind==='g'||items[0].kind==='all')return items.find(x=>x.t===sub?.t)??items.at(-1);
  const recs=p.secs.flatMap(fr87Recs),at=r=>{const a=fr89Active(r);return items.find(x=>x.key===r.key&&x.idx.includes(a));};
  if(sub){
    const it=items.find(x=>x.t===sub.t&&(!x.key||!sub.rk||x.key===sub.rk));
    if(it&&!it.go&&String(resultSelections.get(sub.rk))===String(sub.rs))return it;
    const r=recs.find(x=>x.key===sub.rk);if(r){const x=at(r);if(x)return x;}
  }
  const r=recs[0];if(r){const x=at(r);if(x)return x;}
  return items.find(x=>x.go)??items[0];
}
fr87Apply=(prev=>function(){
  FR87.ph=null;
  prev();
  try{
    if(!state||tab==='Ligas'||compView!=='comp'||!FR87_TABS.has(tab)||!FR87.ph)return;
    const c=document.querySelector('#app .app-content');if(!c)return;
    const cs=c.querySelector(':scope>.comp-switch');if(!cs||cs.dataset.fr89)return;cs.dataset.fr89='1';
    for(const l of c.querySelectorAll('.fr87-leg span'))if(l.lastChild?.textContent==='Sobe ou passa à fase seguinte')l.lastChild.textContent='Passa à fase seguinte';
    const phases=FR87.ph,key=FR87.key,hero=c.querySelector(':scope>.comp-hero');
    let sel=FR87.sel[key]??0;if(!phases[sel])sel=0;
    FR89.items=phases.map(fr89Items);
    // lista
    const one=phases.length===1,opt=(v,t,on)=>'<option value="'+v+'"'+(on?' selected':'')+'>'+esc(t)+'</option>';
    let cur=null,n=0;
    const html=phases.map((p,pi)=>{
      if(p.sw.length){n+=p.sw.length;return p.sw.map((b,j)=>opt('s:'+pi+':'+j,b.textContent.trim(),pi===sel&&b.classList.contains('on'))).join('');}
      const items=FR89.items[pi];
      if(!items){n++;return opt('p:'+pi,p.name,pi===sel);}
      if(pi===sel)cur=fr89Cur(p,pi,items,key);
      n+=items.length;
      const o=items.map((it,ii)=>opt('i:'+pi+':'+ii,it.t,it===cur)).join('');
      return one?o:'<optgroup label="'+esc(p.name)+'">'+o+'</optgroup>';
    }).join('');
    c.querySelector(':scope>.fr87-bar')?.remove();
    if(n<2)return;
    const bar=document.createElement('div');bar.className='fr87-bar';
    bar.innerHTML='<b>Fases</b><select id="fr89Phase" aria-label="Fases">'+html+'</select>';
    (hero??cs).after(bar);
    // o que se vê
    const p=phases[sel];
    if(cur&&p){
      if(cur.kind==='g'){for(const s of p.secs)if(s.querySelector('table.fx-table'))s.hidden=s!==cur.s;}
      else if(cur.kind==='r'){
        const hasGames=p.secs.some(s=>s.querySelector('[data-rt87]'));
        if(!cur.j&&hasGames)for(const s of p.secs)if(!s.querySelector('[data-rt87]')&&s.querySelector('table.fx-table th:last-child')?.textContent==='Pts')s.hidden=true;
        // só a ronda escolhida: sem o quadro com as rondas todas (pedido do utilizador)
        if(hasGames)for(const s of p.secs){
          if(!s.querySelector('[data-rt87]')&&!s.querySelector('table.fx-table')&&fr89Hd(s))s.hidden=true;
          for(const g of s.querySelectorAll('.po54-grid'))g.hidden=true;
          if(cur.key&&s.querySelector('[data-rt87]')&&!fr87Recs(s).some(r=>r.key===cur.key))s.hidden=true;
        }
        if(!cur.go){
          for(const s of p.secs)if(s.querySelector('[data-rt87]'))for(const x of s.querySelectorAll(':scope>.fx-round-bar,:scope>.fx-round-games,:scope>p.fx-empty'))x.hidden=true;
          const dd=t=>FR87_DF.format(t),sp=cur.sp??[null,null];
          const d5=t=>calendarFormat.format(t).slice(0,5),when=sp[0]==null?'':sp[0]===sp[1]||sp[1]==null?'Joga-se a '+dd(sp[0])+'.':'Joga-se de '+d5(sp[0])+' a '+d5(sp[1])+'.';
          const box=document.createElement('section');box.className='fx-month fr89-wait';
          const past=sp[1]!=null&&sp[1]<state.today;
          box.innerHTML='<header><span>'+esc(cur.t)+'</span></header><p class="fx-empty">'+(past?'Não há jogos desta fase para mostrar.':'Ainda sem jogos. '+when)+'</p>';
          bar.after(box);
        }
      }
      for(const g of c.querySelectorAll('.comp-grid,.comp-groups')){
        g.hidden=![...g.querySelectorAll(':scope>section,:scope>.comp-col>section')].some(s=>!s.hidden);
        if(!g.hidden&&g.matches('.comp-grid')&&[...g.children].some(x=>x.hidden))g.style.gridTemplateColumns='minmax(0,1fr)';
      }
    }
  }catch(e){console.error(e);}
})(fr87Apply);
document.addEventListener('change',e=>{
  const t=e.target;if(t?.id!=='fr89Phase')return;
  e.stopPropagation();
  try{
    const [k,a,b]=t.value.split(':'),pi=Number(a),key=FR87.key;
    FR87.sel[key]=pi;FR87.sw=null;delete FR89.sub[key];
    if(k==='s')FR87.sw={p:pi,j:Number(b)};
    if(k==='i'){
      const it=FR89.items[pi]?.[Number(b)];
      if(it){
        if(it.go)resultSelections.set(it.go.k,it.go.i);
        const rk=it.key??FR87.ph?.[pi]?.secs.flatMap(fr87Recs)[0]?.key;
        FR89.sub[key]={pi,t:it.t,rk,rs:rk?resultSelections.get(rk):undefined};
      }
    }
    render();
  }catch(err){console.error(err);}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.89 aplicado: rondas e grupos das taças na lista «Fases»")
