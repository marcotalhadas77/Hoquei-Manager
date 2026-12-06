// Limpeza do código morto do jogo (usado pelo patch v440).
//   node ferramentas/limpeza.js <entrada.html> <saída.html> [relatorio.txt]
// 1) versões antigas de funções que mais à frente são substituídas por completo (nome=function… / nome=algo sem usar o nome);
// 2) declarações repetidas (só a última conta);
// 3) funções nunca referidas em lado nenhum.
// Conservador: se um nome é usado fora de funções (ao carregar o jogo) antes da substituição, ou aparece em textos, não mexe.
'use strict';
const fs=require('fs');
const [,,inp,out,rep]=process.argv;
const html=fs.readFileSync(inp,'utf8');
// o bloco <script> principal (o maior)
let best=null;for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g)){if(!best||m[1].length>best[1].length)best=m;}
const S=best[1],base=best.index+'<script>'.length;

// ---------- tokenizador simples (strings, templates, regex, comentários, profundidade) ----------
const toks=[];// {t:'id'|'str'|'p', v, s, e, bd(brace depth), pd(paren+bracket depth)}
{
  let i=0,bd=0,pd=0;const stack=[];// para templates: guardamos bd ao entrar em ${
  let prevSig='';// último token significativo (valor) para decidir regex
  const regexOk=()=>{if(!prevSig)return true;if(/^[A-Za-z_$][\w$]*$/.test(prevSig))return /^(return|typeof|case|in|of|new|delete|void|throw|else|do|instanceof|yield|await)$/.test(prevSig);return !/[)\]}\w'"`]$/.test(prevSig);};
  const L=S.length;
  while(i<L){
    const c=S[i];
    if(c==='/'&&S[i+1]==='/'){while(i<L&&S[i]!=='\n')i++;continue;}
    if(c==='/'&&S[i+1]==='*'){const j=S.indexOf('*/',i+2);i=j<0?L:j+2;continue;}
    if(c==='\''||c==='"'){let j=i+1;while(j<L&&S[j]!==c){if(S[j]==='\\')j++;j++;}toks.push({t:'str',v:S.slice(i+1,j),s:i,e:j+1,bd,pd});prevSig='"';i=j+1;continue;}
    if(c==='`'||(c==='}'&&stack.length&&stack[stack.length-1]===bd)){
      // texto do template até ` ou ${
      if(c==='}'){stack.pop();}
      let j=i+1,txt='';
      while(j<L){if(S[j]==='\\'){txt+=S[j]+S[j+1];j+=2;continue;}if(S[j]==='`'){break;}if(S[j]==='$'&&S[j+1]==='{'){break;}txt+=S[j];j++;}
      toks.push({t:'str',v:txt,s:i,e:j,bd,pd});
      if(S[j]==='`'){i=j+1;prevSig='"';continue;}
      stack.push(bd);i=j+2;prevSig='(';continue;
    }
    if(c==='/'&&regexOk()){let j=i+1,cls=false;while(j<L){const d=S[j];if(d==='\\'){j+=2;continue;}if(d==='['){cls=true;}else if(d===']'){cls=false;}else if(d==='/'&&!cls)break;else if(d==='\n')break;j++;}j++;while(j<L&&/[a-z]/i.test(S[j]))j++;toks.push({t:'re',v:S.slice(i,j),s:i,e:j,bd,pd});prevSig='"';i=j;continue;}
    if(/[A-Za-z_$]/.test(c)){let j=i+1;while(j<L&&/[\w$]/.test(S[j]))j++;const v=S.slice(i,j);toks.push({t:'id',v,s:i,e:j,bd,pd});prevSig=v;i=j;continue;}
    if(/[0-9]/.test(c)){let j=i+1;while(j<L&&/[\w.]/.test(S[j]))j++;prevSig='0';i=j;continue;}
    if(/\s/.test(c)){if(c==='\n')toks.push({t:'nl',s:i,e:i+1,bd,pd});i++;continue;}
    // pontuação
    toks.push({t:'p',v:c,s:i,e:i+1,bd:c==='}'?bd-1:bd,pd});
    if(c==='{')bd++;
    if(c==='}')bd--;
    if(c==='('||c==='[')pd++;if(c===')'||c===']')pd--;
    prevSig=c;i++;
  }
}
// ---------- declarações e atribuições de topo ----------
const sig=toks.filter(t=>t.t!=='nl');
const atTop=t=>t.bd===0&&t.pd===0;
const items=[];// {kind:'decl'|'asg', name, s, e, wrapper:boolean, idx}
function endOfBraceBlock(k){// sig index de '{' → índice do '}' correspondente
  const d=sig[k].bd;for(let m=k+1;m<sig.length;m++)if(sig[m].t==='p'&&sig[m].v==='}'&&sig[m].bd===d)return m;return -1;
}
for(let k=0;k<sig.length;k++){
  const t=sig[k];
  if(t.t!=='id'||!atTop(t))continue;
  const prev=sig[k-1];
  const stmtStart=!prev||(prev.t==='p'&&(prev.v===';'||prev.v==='}'||prev.v===')'));
  if(t.v==='function'&&stmtStart&&sig[k+1]?.t==='id'&&sig[k+2]?.v==='('){
    // corpo: primeira '{' de topo depois dos parâmetros
    let m=k+2;while(m<sig.length&&!(sig[m].t==='p'&&sig[m].v==='{'&&sig[m].bd===0&&sig[m].pd===0))m++;
    const end=endOfBraceBlock(m);if(end<0)continue;
    items.push({kind:'decl',name:sig[k+1].v,s:t.s,e:sig[end].e,ks:k,ke:end});k=end;continue;
  }
  if(stmtStart&&sig[k+1]?.t==='p'&&sig[k+1].v==='='&&!(sig[k+2]?.t==='p'&&(sig[k+2].v==='='||sig[k+2].v==='>'))&&!/^(const|let|var)$/.test(prev?.v??'')){
    // fim: ';' de topo
    let m=k+2;while(m<sig.length&&!(sig[m].t==='p'&&sig[m].v===';'&&atTop(sig[m])))m++;
    if(m>=sig.length)continue;
    const name=t.v;
    // o nome aparece no lado direito fora de funções? (bd relativo 0) → embrulho/captura
    let wrapper=false;for(let q=k+2;q<m;q++){const u=sig[q];if(u.t==='id'&&u.v===name&&u.bd===0&&sig[q-1]?.v!=='.'){wrapper=true;break;}}
    items.push({kind:'asg',name,s:t.s,e:sig[m].e,wrapper,ks:k,ke:m});k=m;continue;
  }
}
// referências por nome (fora de acessos .nome), com posição e se é de topo
const refs=new Map();const strRefs=new Map();
// «...nome» (espalhar) é uso do nome, não acesso a propriedade (V5.78: o co71Days foi tirado por engano)
const isProp=k=>sig[k-1]?.v==='.'&&sig[k-2]?.v!=='.';
for(let k=0;k<sig.length;k++){const t=sig[k];if(t.t==='id'&&!isProp(k)){let a=refs.get(t.v);if(!a)refs.set(t.v,a=[]);a.push(k);}}
const strText=sig.filter(t=>t.t==='str'||t.t==='re').map(t=>t.v).join('\n');
const inStrings=name=>new RegExp('(^|[^\\w$])'+name.replace(/\$/g,'\\$')+'([^\\w$]|$)').test(strText);
// ---------- 1) substituídas por completo + declarações repetidas ----------
const byName=new Map();for(const it of items){let a=byName.get(it.name);if(!a)byName.set(it.name,a=[]);a.push(it);}
const kill=new Set();const report=[];
const insideAny=(k,list)=>list.some(it=>k>=it.ks&&k<=it.ke);
for(const [name,list] of byName){
  if(/^(state|tab|render|window|document)$/.test(name))continue;
  const fulls=list.filter(it=>it.kind==='asg'&&!it.wrapper);
  const decls=list.filter(it=>it.kind==='decl');
  let F=null;if(fulls.length)F=fulls[fulls.length-1];
  if(F){
    const before=list.filter(it=>it!==F&&it.ks<F.ks);
    // declarações depois de F também morrem (são içadas e F substitui-as)
    const deadDecls=decls.filter(d=>d.ks>F.ks);
    const dead=[...before,...deadDecls];if(!dead.length)continue;
    const first=Math.min(...dead.map(d=>d.ks),F.ks);
    // segurança: nenhuma referência de topo ao nome (fora destas definições) entre a primeira definição e F
    const unsafe=(refs.get(name)??[]).some(k=>k>first&&k<F.ks&&!insideAny(k,dead)&&atTop(sig[k])&&!insideAny(k,[F]))||
      sig.some((t,k)=>k>first&&k<F.ks&&(t.t==='str')&&t.v===name&&atTop(t));
    if(unsafe){report.push('MANTIDO (usado ao carregar): '+name);continue;}
    for(const d of dead){kill.add(d);}
    report.push('substituída: '+name+' ('+dead.length+' versões antigas)');
  }else if(decls.length>1){
    const dead=decls.slice(0,-1);for(const d of dead)kill.add(d);
    report.push('declaração repetida: '+name+' ('+dead.length+')');
  }
}
// ---------- 2) funções nunca usadas (repete até estabilizar) ----------
let changed=true,round=0;
const alive=it=>!kill.has(it);
while(changed&&round<8){
  changed=false;round++;
  const live=items.filter(alive);
  for(const d of live.filter(it=>it.kind==='decl')){
    const name=d.name;
    if(live.some(it=>it!==d&&it.name===name))continue;// tem embrulhos/atribuições vivas
    const used=(refs.get(name)??[]).some(k=>!(k>=d.ks&&k<=d.ke)&&!items.some(it=>kill.has(it)&&k>=it.ks&&k<=it.ke));
    if(used||inStrings(name))continue;
    kill.add(d);changed=true;report.push('nunca usada: '+name);
  }
}
// ---------- 3) (opção --embrulhos, patch v515) funções que só são embrulhadas/substituídas mas nunca chamadas ----------
if(process.argv.includes('--embrulhos')){
  const outside=html.slice(0,best.index)+html.slice(best.index+best[0].length);
  const winRef=name=>sig.some((t,k)=>t.t==='id'&&t.v===name&&sig[k-1]?.v==='.'&&/^(window|globalThis|self)$/.test(sig[k-2]?.v??''));
  let ch=true,r2=0;
  while(ch&&r2<8){
    ch=false;r2++;
    const live=items.filter(alive);
    const names=new Set(live.map(it=>it.name));
    for(const name of names){
      if(/^(state|tab|render|window|document)$/.test(name))continue;
      const mine=live.filter(it=>it.name===name);
      if(!(byName.get(name)??[]).some(it=>it.kind==='decl'))continue;// só funções declaradas (também as que já só tinham a declaração vazia)
      const used=(refs.get(name)??[]).some(k=>!mine.some(it=>k>=it.ks&&k<=it.ke)&&!items.some(it=>kill.has(it)&&k>=it.ks&&k<=it.ke));
      if(used||inStrings(name)||winRef(name)||new RegExp('(^|[^\w$])'+name+'([^\w$]|$)').test(outside))continue;
      for(const it of mine)kill.add(it);ch=true;report.push('nunca chamada (só embrulhada): '+name+' ('+mine.length+' blocos)');
    }
  }
}
// ---------- aplicar ----------
// nomes que deixam de ter declaração mas continuam a ser atribuídos (nome=function…) precisam de uma declaração (modo estrito)
const stubs=new Map();
for(const [name,list] of byName){
  const killedDecls=list.filter(it=>it.kind==='decl'&&kill.has(it));
  if(!killedDecls.length)continue;
  const liveDecl=list.some(it=>it.kind==='decl'&&!kill.has(it));
  const liveAsg=list.some(it=>it.kind==='asg'&&!kill.has(it));
  if(!liveDecl&&liveAsg)stubs.set(killedDecls[0],'function '+name+'(){}');
}
const cuts=[...kill].map(it=>[it.s,it.e,stubs.get(it)??'']).sort((a,b)=>b[0]-a[0]);
let code=S;let removed=0;
for(const [s,e,stub] of cuts){code=code.slice(0,s)+stub+(stub?code.slice(e):code.slice(e).replace(/^;?[ \t]*\r?\n?/,''));removed+=e-s-stub.length;}
try{new Function(code);}catch(err){
  if(rep)fs.writeFileSync(rep,report.join(String.fromCharCode(10))+String.fromCharCode(10),'utf8');
  for(const it of kill){const c2=S.slice(0,it.s)+S.slice(it.e);try{new Function(c2);}catch(e2){console.error('corte problemático: '+it.kind+' '+it.name+' -> '+JSON.stringify(S.slice(it.s,Math.min(it.e,it.s+160)))+' ... '+JSON.stringify(S.slice(Math.max(it.s,it.e-80),it.e+40)));}}
  console.error('ERRO de sintaxe depois da limpeza: '+err.message);process.exit(1);}
const outHtml=html.slice(0,base)+code+html.slice(base+S.length);
fs.writeFileSync(out,outHtml,'utf8');
if(rep)fs.writeFileSync(rep,report.join('\n')+'\n','utf8');
console.log('limpeza: '+kill.size+' blocos removidos · '+removed+' caracteres · '+report.filter(r=>r.startsWith('MANTIDO')).length+' mantidos por segurança');
