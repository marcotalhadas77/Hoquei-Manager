// Limpeza de estilos (CSS) que já não são usados por nenhum ecrã.
//   node ferramentas/limpeza_css.js <entrada.html> <saída.html> [relatorio.txt] [--so-ver]
// Conservador: um seletor só sai se tiver uma classe (≥4 letras) que não aparece em lado nenhum fora do CSS
// (nem como pedaço de texto) e se nenhum texto do código terminar com um prefixo dessa classe (ex.: 'tr-'+x).
'use strict';
const fs=require('fs');
const [,,inp,out,rep,flag]=process.argv;
const html=fs.readFileSync(inp,'utf8');
const styles=[...html.matchAll(/<style>([\s\S]*?)<\/style>/g)];
let rest=html;for(const m of styles)rest=rest.replace(m[0],'');
const has=t=>rest.includes(t);
// prefixos dinâmicos: textos do código que acabam em '-' (ex.: 'tr-', "fx-")
const dynPrefixes=new Set([...[...rest.matchAll(/['"`]([a-z][a-z0-9-]*-)['"`]\s*\+/gi)].map(m=>m[1]),...[...rest.matchAll(/([a-z][a-z0-9-]*-)\$\{/gi)].map(m=>m[1]),...[...rest.matchAll(/([a-z][a-z0-9-]*-)['"]\s*\+/gi)].map(m=>m[1])]);
const deadClass=c=>c.length>=4&&!has(c)&&![...dynPrefixes].some(p=>c.startsWith(p));
const report=[];let removed=0;
function cleanCss(css){
  // percorre regras de topo; @media/@supports são tratadas por dentro; @keyframes/@font-face ficam
  let i=0,outCss='';
  while(i<css.length){
    const open=css.indexOf('{',i);if(open<0){outCss+=css.slice(i);break;}
    const sel=css.slice(i,open);
    // encontra o fecho correspondente
    let d=1,j=open+1;while(j<css.length&&d){if(css[j]==='{')d++;else if(css[j]==='}')d--;j++;}
    const body=css.slice(open+1,j-1),s=sel.trim();
    if(/^@(media|supports)/.test(s)){const inner=cleanCss(body);outCss+=inner.trim()?sel+'{'+inner+'}':'';if(!inner.trim())report.push('bloco vazio removido: '+s);i=j;continue;}
    if(s.startsWith('@')){outCss+=css.slice(i,j);i=j;continue;}
    const parts=sel.split(',');
    const keep=parts.filter(p=>{const cls=[...p.matchAll(/\.([a-zA-Z][\w-]*)/g)].map(m=>m[1]);const dead=cls.find(deadClass);if(dead){report.push(p.trim()+'   (classe «'+dead+'» não é usada)');return false;}return true;});
    if(keep.length){outCss+=keep.join(',')+'{'+body+'}';}else removed+=j-i;
    i=j;
  }
  return outCss;
}
let res=html;
for(const m of styles){const c=cleanCss(m[1]);removed+=m[1].length-c.length-0;res=res.replace(m[0],'<style>'+c+'</style>');}
if(rep)fs.writeFileSync(rep,report.join('\n')+'\n','utf8');
// lista dos seletores removidos (para confirmar no browser que nenhum ecrã os usa)
if(process.env.CSS_SEL_JSON)fs.writeFileSync(process.env.CSS_SEL_JSON,JSON.stringify([...new Set(report.filter(r=>!r.startsWith('bloco')).map(r=>r.split('   (')[0]))]),'utf8');
if(flag!=='--so-ver')fs.writeFileSync(out,res,'utf8');
console.log('limpeza CSS: '+report.length+' seletores removidos · '+(html.length-res.length)+' caracteres');
