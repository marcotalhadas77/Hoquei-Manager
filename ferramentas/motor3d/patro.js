// ===== V6.96 · patrocínios no equipamento 3D (comum ao jogo e ao Editor de equipamentos) =====
// Camisola: logótipo no peito, logo por baixo do emblema (SP96.CR; mais acima do que a meio do peito porque nos jogos a luva tapa a barriga). Calções: atrás, em cima (SP96.SR). Medidas no boneco em pose em T.
// Cor: «auto» = uma cor do clube que se leia bem por cima do equipamento (contraste ≥ 3,2; senão branco ou preto);
// em camisolas de duas cores (riscas, listas, metade…) uma caixa com a cor clara do clube e o logótipo na escura;
// «branco», «preto», «esc» (cor à escolha) e «orig» (cores da marca dentro de uma caixa branca).
// Empresas sem logótipo aparecem com o nome escrito.
const SP96={CR:[-.13,.13,1.19,1.30],SR:[-.13,.13,.79,.875],CW:[520,220],SW:[520,170],IMG:new Map(),
 TWO:new Set(['riscas','listas','metade','meio','meio2','meio3','linv','linh','linx','degrade','faixa1','faixa2'])};
SP96.hex=h=>{h=String(h||'#888888').replace('#','');if(h.length===3)h=h.split('').map(c=>c+c).join('');return [0,2,4].map(i=>parseInt(h.slice(i,i+2),16)||0);};
SP96.rl=c=>{const f=v=>{v/=255;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]);};
SP96.ctr=(a,b)=>{const x=SP96.rl(a),y=SP96.rl(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);};
SP96.same=(a,b)=>a[0]===b[0]&&a[1]===b[1]&&a[2]===b[2];
SP96.pick=(bgs,team)=>{for(const c of [...team,[255,255,255],[17,17,17]])if(bgs.every(b=>SP96.ctr(c,b)>=3.2))return {mode:'mono',col:c};
 const s=[...team].sort((a,b)=>SP96.rl(b)-SP96.rl(a));return {mode:'box',box:s[0],col:s[s.length-1]};};
// equipamento do editor (k) ou automático do jogo (t de TEAM) → {a, b, two, pe, sh}
SP96.ofEd=k=>({a:k.a,b:k.b||k.a,two:SP96.TWO.has(k.d),pe:k.pe&&k.pe.n?k.pe.c.slice(0,k.pe.n):[],sh:k.cal&&k.cal.c||k.a});
SP96.ofAuto=t=>({a:t.a,b:t.b||t.a,two:t.shirt==='h'||t.shirt==='v',pe:[],sh:t.shorts||t.a});
// K = {a,b,two,pe,sh}; m = escolhas do editor {c, cc, s, sc} (sem nada = automática) → {c: peito, s: calções}
SP96.modes=(K,m)=>{m=m||{};const A=SP96.hex(K.a),B=SP96.hex(K.b||K.a),Cc=SP96.hex(K.sh||K.a);
 const team=[A];if(K.two)team.push(B);for(const p of K.pe||[])team.push(SP96.hex(p));if(!team.some(t=>SP96.same(t,Cc)))team.push(Cc);
 const one=(v,cc,bgs,cand)=>v==='orig'?{mode:'orig'}:v==='branco'?{mode:'mono',col:[255,255,255]}:v==='preto'?{mode:'mono',col:[17,17,17]}:
  v==='esc'&&cc?{mode:'mono',col:SP96.hex(cc)}:SP96.pick(bgs,cand);
 return {c:one(m.c,m.cc,K.two?[A,B]:[A],team.filter(t=>K.two||!SP96.same(t,A))),s:one(m.s,m.sc,[Cc],team.filter(t=>!SP96.same(t,Cc)))};};
// guarda-redes: o peito sobre a camisola de guarda-redes, com as cores do clube
SP96.gkMode=(gkShirt,K)=>SP96.modes({a:gkShirt,b:gkShirt,two:false,pe:[K.a,K.b,K.sh].filter(Boolean),sh:gkShirt},{}).c;
SP96.img=src=>{if(!src)return Promise.resolve(null);if(SP96.IMG.has(src))return SP96.IMG.get(src);
 const p=new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src;});SP96.IMG.set(src,p);return p;};
SP96.cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c;};
// desenha no canvas cv o logótipo (img) ou, sem logótipo, o nome escrito
SP96.draw=(cv,o,img,name)=>{const W=cv.width,H=cv.height,g=cv.getContext('2d');g.clearRect(0,0,W,H);if(!o||(!img&&!name))return;
 const col=o.mode==='orig'?[17,17,17]:o.col,pad=o.mode==='mono'?.06:.17,bw=W*(1-2*pad),bh=H*(1-2*pad);
 const q=SP96.cv(W,H),qq=q.getContext('2d');let w,h;
 if(img){const sc=Math.min(bw/img.width,bh/img.height);w=img.width*sc;h=img.height*sc;qq.drawImage(img,(W-w)/2,(H-h)/2,w,h);
  if(o.mode!=='orig'){const d=qq.getImageData(0,0,W,H),p=d.data;
   for(let i=0;i<p.length;i+=4){const l=(p[i]*.2126+p[i+1]*.7152+p[i+2]*.0722)/255,wt=Math.min(1,Math.max(0,(l-.82)/.13));p[i+3]=p[i+3]*(1-wt);p[i]=col[0];p[i+1]=col[1];p[i+2]=col[2];}
   qq.putImageData(d,0,0);}}
 else{let f=bh*.95;const font=s=>`900 ${s}px Archivo, "Arial Black", Arial`;qq.font=font(f);while(qq.measureText(name).width>bw&&f>8){f-=2;qq.font=font(f);}
  w=Math.min(bw,qq.measureText(name).width);h=f*.78;qq.textAlign='center';qq.textBaseline='middle';qq.fillStyle=`rgb(${col})`;qq.fillText(name,W/2,H/2+f*.04);}
 if(o.mode!=='mono'){const x=(W-w)/2,y=(H-h)/2,rx=x-H*.13,ry=y-H*.11,rw=w+H*.26,rh=h+H*.22;g.fillStyle=o.mode==='orig'?'#ffffff':`rgb(${o.box})`;
  g.beginPath();if(g.roundRect)g.roundRect(rx,ry,rw,rh,H*.16);else g.rect(rx,ry,rw,rh);g.fill();}
 g.drawImage(q,0,0);};
// textura de um sítio (peito ou calções): canvas próprio, desenhada quando o logótipo acaba de carregar
SP96.tex=wh=>{const t=new THREE.CanvasTexture(SP96.cv(wh[0],wh[1]));t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return t;};
SP96.put=async(t,d,o)=>{const img=d&&d[1]?await SP96.img(d[1]):null;SP96.draw(t.image,o,img,d?d[0]:'');t.needsUpdate=true;};
// uniformes e pintura no shader do equipamento (usa vB, wm, z e shd, que todos os materiais de equipamento têm)
SP96.U=()=>({uSpC:{value:SP96.blank()},uSpS:{value:SP96.blank()},uSpCo:{value:0},uSpSo:{value:0},
 uSpCR:{value:new THREE.Vector4(...SP96.CR)},uSpSR:{value:new THREE.Vector4(...SP96.SR)}});
SP96.blank=()=>SP96.B0||(SP96.B0=SP96.tex([4,4]));
SP96.inject=(m,U)=>{const pv=m.onBeforeCompile,ck=m.customProgramCacheKey;m.userData.SP96=U;
 m.onBeforeCompile=(s,r)=>{if(pv)pv.call(m,s,r);Object.assign(s.uniforms,U);
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D uSpC,uSpS;uniform vec4 uSpCR,uSpSR;uniform float uSpCo,uSpSo;')
   .replace('#include <roughnessmap_fragment>',`{float sx=vB.x,sy=vB.y;
    if(uSpCo>.5&&vB.z>0.&&sx>uSpCR.x&&sx<uSpCR.y&&sy>uSpCR.z&&sy<uSpCR.w){vec4 c=texture2D(uSpC,vec2((sx-uSpCR.x)/(uSpCR.y-uSpCR.x),(sy-uSpCR.z)/(uSpCR.w-uSpCR.z)));diffuseColor.rgb=mix(diffuseColor.rgb,c.rgb*shd,c.a*wm*z);}
    if(uSpSo>.5&&vB.z<0.&&sx>uSpSR.x&&sx<uSpSR.y&&sy>uSpSR.z&&sy<uSpSR.w){vec4 c=texture2D(uSpS,vec2((uSpSR.y-sx)/(uSpSR.y-uSpSR.x),(sy-uSpSR.z)/(uSpSR.w-uSpSR.z)));diffuseColor.rgb=mix(diffuseColor.rgb,c.rgb*shd,c.a*wm*z);}}
    #include <roughnessmap_fragment>`);};
 m.customProgramCacheKey=()=>(ck?ck.call(m):'')+'+sp96';m.needsUpdate=true;return m;};
