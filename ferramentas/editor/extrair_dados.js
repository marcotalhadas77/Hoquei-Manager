// Tira do jogo construído os dados de que o editor de equipamentos precisa (clubes, emblemas, camisolas, cores, seleções).
// Como usar (o jogo não deixa a própria página mandar dados para fora):
//  1. pôr em jogo/ uma página _ex.html com <iframe id="f" src="Hoquei_Manager.html" style="width:1400px;height:900px;border:0"></iframe>
//  2. correr no navegador de teste: python scratchpad/p4/recebe.py (recebe ficheiros na porta 8766) e abrir http://localhost:8765/_ex.html
//  3. colar este ficheiro no javascript_tool; grava editor_dados.json na pasta img do recebe.py -> copiar para versoes/editor_dados.json
//  4. apagar jogo/_ex.html e correr python ferramentas/editor/fazer_editor.py
const w=document.getElementById('f').contentWindow,d=w.document;
for(let i=0;i<80&&!(w.clubs||d.title);i++)await new Promise(r=>setTimeout(r,500));
await new Promise(r=>setTimeout(r,3000));
const code=`(async()=>{const ld=src=>new Promise(r=>{if(!src)return r(null);const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src;});
const small=(im,S)=>{const c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d');const s=Math.min(S/im.width,S/im.height);g.drawImage(im,(S-im.width*s)/2,(S-im.height*s)/2,im.width*s,im.height*s);return c;};
const EX={clubs:[],nt:[]};
for(const c of clubs){const id=c.id,par=parentOf.get(id),pn=par!=null?clubs[par]?.name:null;
 const src=crestFor(id)||(par!=null?crestFor(par):null);let crest=null,dom=null;
 if(src){const im=await ld(src);if(im){const cv=small(im,96);crest=cv.toDataURL('image/webp',.9);try{const s2=document.createElement('canvas');s2.width=s2.height=48;s2.getContext('2d').drawImage(cv,0,0,48,48);dom=dominantCrestColour(s2.getContext('2d').getImageData(0,0,48,48).data);}catch{}}}
 const kimg=clubKits[c.name]||null;let kit=null;if(kimg){const im=await ld(kimg);if(im){try{kit=m3dKit(im);}catch{}}}
 const kc=kitColors[c.name]||(pn?kitColors[pn]:null);let dv=null;try{dv=division(c.group)}catch{}
 EX.clubs.push({id,n:c.name,co:c.country,g:c.group,lg:leagues[c.group]||'',dv,par:pn,crest,img:kimg,kit,rgb:kc?.rgb||dom||null,pv:clubArenas.get(id)?.name||null});}
EX.nt=SU23_NT.map(n=>{const def=FLAG_DEF[n];return {n,flag:def?'data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 12">'+def+'</svg>'):null,img:(NT607_IMG&&NT607_IMG[n])||null,col:(NT607_COL&&NT607_COL[n])||null};});
EX.countries=countries.slice();EX.leagues=leagues.slice();window.__EX=EX;})().catch(e=>{window.__EXERR=String(e);});`;
const sc=d.createElement('script');sc.textContent=code;d.body.appendChild(sc);
for(let i=0;i<40&&!w.__EX&&!w.__EXERR;i++)await new Promise(r=>setTimeout(r,300));
if(w.__EXERR)throw new Error(w.__EXERR);
const js=JSON.stringify(w.__EX);const b64=btoa(unescape(encodeURIComponent(js)));
const r=await fetch('http://127.0.0.1:8766/',{method:'POST',body:JSON.stringify({n:'editor_dados.json',d:'data:application/json;base64,'+b64})});
({clubes:w.__EX.clubs.length,selecoes:w.__EX.nt.length,ok:await r.text(),kb:Math.round(js.length/1024)})
