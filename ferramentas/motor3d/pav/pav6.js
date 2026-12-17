// ===================== passo 2: o pavilhão e a equipa da casa são os do clube escolhido =====================
// Cores das cadeiras, paredes, cantos, faixas e bancos pela cor do clube; emblema no centro da pista e na camisola;
// a equipa da casa joga com a camisola e os jogadores do clube (guarda-redes, 2 defesas e 2 avançados mais fortes do plantel);
// relato, marcador e aviso de golo com esses nomes; adeptos da casa vestidos nas cores do clube;
// publicidade com patrocinadores do país do clube e o nome do campeonato.
// O visitante é o Sporting; joga o FC Porto quando a casa é o Sporting (ou equipa B dele) ou veste de verde.
PAV.hx=a=>'#'+a.map(v=>Math.round(Math.max(0,Math.min(255,v))).toString(16).padStart(2,'0')).join('');
PAV.rgbOf=h=>{const n=parseInt(h.slice(1),16);return [n>>16&255,n>>8&255,n&255];};
PAV.lum=h=>{const [r,g,b]=PAV.rgbOf(h).map(v=>v/255);return .2126*r+.7152*g+.0722*b;};
PAV.toHsl=h=>{const [r,g,b]=PAV.rgbOf(h).map(v=>v/255),mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=(mx+mn)/2;if(mx===mn)return [0,0,l];
 const d=mx-mn,s=l>.5?d/(2-mx-mn):d/(mx+mn),hh=mx===r?(g-b)/d+(g<b?6:0):mx===g?(b-r)/d+2:(r-g)/d+4;return [hh*60,s,l];};
PAV.fromHsl=(h,s,l)=>{const k=n=>(n+h/30)%12,a=s*Math.min(l,1-l),f=n=>l-a*Math.max(-1,Math.min(k(n)-3,9-k(n),1));return PAV.hx([f(0),f(8),f(4)].map(v=>v*255));};
PAV.mix=(a,b,t)=>{const A=PAV.rgbOf(a),B=PAV.rgbOf(b);return PAV.hx(A.map((v,i)=>v+(B[i]-v)*t));};
// clara = branca ou quase (o amarelo vivo não conta como branco)
PAV.light=h=>{const l=PAV.lum(h);return l>.9||l>.68&&PAV.toHsl(h)[1]<.45;};
PAV.dist=(a,b)=>{const A=PAV.rgbOf(a),B=PAV.rgbOf(b);return Math.hypot(A[0]-B[0],A[1]-B[1],A[2]-B[2]);};
PAV.near=(h,hue,dh,smin)=>{const [x,s,l]=PAV.toHsl(h);const d=Math.min(Math.abs(x-hue),360-Math.abs(x-hue));return d<dh&&s>smin&&l>.12&&l<.85;};
// cor principal do clube (calções, meias, adeptos): a da camisola que não é branca, senão a cor do clube no jogo
PAV.main=c=>{const k=c.kit,rgb=c.rgb?PAV.hx(c.rgb):'#2b3a4f';
 const L=(k?[k.a,k.s,rgb,k.b]:[rgb]).filter(Boolean).filter(h=>!PAV.light(h));return L[0]||'#1b2433';};
// cor das cadeiras: a do clube, nem muito escura nem muito clara (preto e cinzento ficam cinzento-escuro)
PAV.seatCol=c=>{const sp={'FC Porto':'#1d4fa6','Sporting':'#0b7a3f'},f=c.par!=null?PAVD.clubs[c.par].n:c.n;if(sp[f])return sp[f];
 const [h,s,l]=PAV.toHsl(PAV.main(c));if(s<.14)return PAV.fromHsl(h,s,Math.max(.13,Math.min(.26,l)));return PAV.fromHsl(h,Math.min(s,.8),Math.max(.3,Math.min(.48,l)));};
PAV.kitOf=c=>{const k=c.kit,M=PAV.main(c),dk=(h,t)=>PAV.mix(h,'#000000',t),W='#f4f4f2';
 let shirt='s',a=k?k.a:M,b=k&&k.b?k.b:W,slv=k&&k.s?k.s:a;
 if(k&&(k.p==='h'||k.p==='v')){shirt=k.p;if(PAV.lum(a)>PAV.lum(b))[a,b]=[b,a];}
 const white=shirt==='s'&&PAV.light(a),shorts=white?M:shirt!=='s'?dk(M,.1):dk(a,.25);
 const num=shirt==='s'&&PAV.lum(a)>.55?(PAV.lum(M)<.45?M:'#111111'):'#ffffff',ns=num==='#ffffff'?dk(M,.55):'#ffffff';
 return {shirt,a,b,shorts,sock:shorts,sock2:white||shirt==='s'?W:b,glove:M,num,ns,slv,tr1:dk(M,.4),tr2:W};};
PAV.fam=c=>c.par!=null?PAVD.clubs[c.par].n:c.n;
// nome curto: primeiro nome e apelido, com as partículas do apelido (Di Benedetto, De la Fuente, dos Santos)
PAV.PART=/^(di|de|da|do|dos|das|del|della|la|le|van|von|der|du|mac|mc|st\.?)$/i;
PAV.last=n=>{const w=String(n).split(/\s+/);let i=w.length-1;while(i>1&&PAV.PART.test(w[i-1]))i--;return w.slice(i).join(' ');};
PAV.short=n=>{const w=String(n).split(/\s+/);return w.length<=2?n:w[0]+' '+PAV.last(n);};
PAV.o=c=>c.pl?'os '+c.n.slice(3):(c.fem?'a ':'o ')+c.n;
PAV.pelo=c=>c.pl?'pelos '+c.n.slice(3):(c.fem?'pela ':'pelo ')+c.n;
// emblema desenhado para os clubes que não têm emblema no jogo (círculo na cor do clube com as iniciais)
PAV.badge=c=>{const cv=document.createElement('canvas');cv.width=cv.height=144;const g=cv.getContext('2d'),M=PAV.main(c);
 g.fillStyle='#ffffff';g.beginPath();g.arc(72,72,70,0,7);g.fill();g.fillStyle=M;g.beginPath();g.arc(72,72,62,0,7);g.fill();
 g.fillStyle='#ffffff';g.textAlign='center';g.textBaseline='middle';const t=c.ini||'?';g.font='900 '+(t.length>3?40:52)+'px Arial,sans-serif';g.fillText(t,72,76);return cv.toDataURL('image/png');};
PAV.crestSrc=c=>c.crest!=null?PAVD.crests[c.crest]:PAV.badge(c);
{
 const H=PAV.club,SCP=PAVD.clubs.find(c=>c.n==='Sporting'),FCP=PAVD.clubs.find(c=>c.n==='FC Porto');
 const A=PAV.fam(H)==='Sporting'||(PAV.fam(H)!=='FC Porto'&&PAV.near(PAV.main(H),130,45,.25))?FCP:SCP;PAV.awayClub=A;
 const T0=Object.assign({},TEAM[0]),T1=Object.assign({},TEAM[1]);// camisolas originais: 0 = Sporting, 1 = FC Porto
 const kitFor=c=>c===SCP?T0:c===FCP?T1:PAV.kitOf(c);
 Object.assign(TEAM[1],kitFor(H));Object.assign(TEAM[0],kitFor(A));
 // guarda-redes: muda a cor quando é igual à camisola dos jogadores da outra equipa
 const hm=PAV.main(H);if(H!==FCP&&PAV.near(hm,25,16,.4))GKC[1]={a:'#7b3fe4',b:'#111111'};
 if(PAV.near(TEAM[1].a,48,25,.5)||PAV.near(hm,48,25,.5))GKC[0]={a:'#25b8e8',b:'#111111'};
 // cores do pavilhão
 const tone=c=>c===SCP?'#0b7a3f':c===FCP?'#1d4fa6':PAV.seatCol(c),ink=h=>PAV.lum(h)>.6?'#111111':'#ffffff';
 PAV.home={c1:tone(H),c2:ink(tone(H)),ini:H.ini||'',k:H===FCP?'#1238b0':H===SCP?'#0b6b35':hm,
  nums:H.sq.slice(1).map(s=>String(s[1]||''))};
 PAV.away={c1:tone(A),c2:'#ffffff',ini:A.ini,k:A===SCP?'#0b6b35':'#1238b0'};
 // jogadores: 0 guarda-redes, 1–2 defesas, 3–4 avançados (pela ordem do papel no lance)
 const put=(c,ids)=>{ids.forEach((id,i)=>{const p=BYID[id],s=c.sq[i];if(!s)return;p.name=PAV.short(s[0]);p.num=s[1]||[1,5,3,11,7][i];});
  const S=ids.map(id=>PAV.last(BYID[id].name).toUpperCase());
  ids.forEach((id,i)=>{const p=BYID[id];p.sur=S.filter(x=>x===S[i]).length>1&&p.name.includes(' ')?p.name[0].toUpperCase()+'. '+S[i]:S[i];});};
 const hid=['p1','p5','p3','p11','p7'],aid=['s1','s6','s4','s11','s8'];
 if(H!==FCP)put(H,hid);if(A!==SCP)put(A,aid);
 const n=id=>BYID[id].name,l=id=>PAV.last(BYID[id].name);
 LINES.length=0;LINES.push([-1,n('s4')+' sai a jogar '+PAV.pelo(A)],[2.2,'Passe para '+n('s6')],[4.6,n('s6')+' procura '+n('s11')+' entre linhas'],[6.3,l('s11')+' abre em '+n('s8')],
  [7.4,l('s8')+' remata de meia distância…'],[7.75,'Grande defesa de '+n('p1')+'!'],[8.3,n('p5')+' recupera e lança o contra-ataque'],[10.6,'Passe longo para '+n('p11')+' — dois contra um!'],
  [13.4,n('p11')+' serve '+n('p7')+'…'],[14.05,n('p7')+' remata de primeira…'],[14.33,n('s1')+' defende, a bola fica viva…'],[14.9,'Recarga de '+n('p11')+'…'],[15.12,'GOLO! '+n('p11')+' faz o 3–2 para '+PAV.o(H)+'!']);
 // emblemas (piso, publicidade, camisolas, marcador)
 IMG.fcp=PAV.crestSrc(H);IMG.scp=PAV.crestSrc(A);
 // marcador em cima e aviso de golo
 const sb=c=>{const u=c.n.toUpperCase();return u.length<=16?u:(c.ini||u.slice(0,14));};
 const t1=document.getElementById('i1')?.parentNode,t2=document.getElementById('i2')?.parentNode;
 const txt=el=>[...el.childNodes].find(x=>x.nodeType===3&&x.textContent.trim());
 if(t1){const tn=txt(t1);if(tn)tn.textContent=sb(H);const i=t1.querySelector('i');if(i)i.style.background=PAV.home.k;}
 if(t2){const tn=txt(t2);if(tn)tn.textContent=sb(A);const i=t2.querySelector('i');if(i)i.style.background=A===SCP?'#0b7a3b':'#1238b0';}
 const gb=document.querySelector('#goal .n b'),gs=document.querySelector('#goal .n small');
 if(gb)gb.textContent=n('p11')+' · '+H.n;if(gs)gs.textContent='Recarga depois do remate de '+n('p7')+' · 39′';
 // adeptos (bonecos novos): casa nas cores do clube, visitante nas suas
 const pm=c=>c.kit&&c.kit.p==='h'?1:c.kit&&c.kit.p==='v'?2:0;
 const ORIG={FCP:[['#1d3fa6',0,.42],['#e9e9e9',0,.18],['#14204a',0,.12],['#1d3fa6',2,.28]],SCP:[['#0b6b35',0,.42],['#e9e9e9',0,.18],['#0a4a26',0,.12],['#0b6b35',1,.28]]};
 // camisolas dos adeptos: a cor do clube (mais viva quando é muito escura), a 2.ª cor da camisola quando não é branca;
 // riscas/listas só quando a camisola é de cor com branco (as riscas dos bonecos são sempre com branco)
 const fanCol=h=>{const [x,s2,l2]=PAV.toHsl(h);return s2>.2&&l2<.3?PAV.fromHsl(x,Math.min(s2,.8),.3):h;};
 const pal=c=>{if(c===FCP)return ORIG.FCP;if(c===SCP)return ORIG.SCP;const k=c.kit,P=fanCol(PAV.main(c)),L=[[P,0,.36],['#e9e9e9',0,.16],[PAV.mix(P,'#000000',.4),0,.12]];
  const two=k&&k.b&&!PAV.light(k.b)&&!PAV.light(k.a)&&PAV.dist(k.a,k.b)>80;
  if(two)L.push([fanCol(PAV.lum(k.a)<PAV.lum(k.b)?k.b:k.a),0,.24],[P,0,.12]);else L.push([P,pm(c),.36]);return L;};
 PAV.fansHome=pal(H);PAV.fansAway=pal(A);
 // publicidade: 3 patrocinadores do país do clube (sempre os mesmos para o mesmo clube)
 const L=(PAVD.sp[H.co]||[]).slice();let hs=0;for(const ch of H.n)hs=(hs*31+ch.charCodeAt(0))>>>0;
 PAV.sp=[];while(L.length&&PAV.sp.length<3){const [nm,src]=L.splice(hs%L.length,1)[0];hs=(hs*1103515245+12345)>>>0;const im=new Image();im.src=src;PAV.sp.push({nm,im});}
 PAV.lg=H.lg||'';
}
function adsTex(I){const [c,g]=cnv(4096,256);g.fillStyle='#fff';g.fillRect(0,0,4096,256);
 const ads=['aze','sp0','fcp','roll','lg','sp1','scp','men','sp2','hm'].filter(a=>a[0]!=='s'||a==='scp'||PAV.sp[+a[2]]);let x=0,i=0;
 while(x<4096){const a=ads[i++%ads.length],w=a==='scp'||a==='fcp'?300:560;
  g.save();g.beginPath();g.rect(x,0,w,256);g.clip();
  if(a==='aze'){g.fillStyle='#fff';g.fillRect(x,0,w,256);g.filter='invert(1)';g.drawImage(I.aze,x+40,78,w-80,(w-80)*I.aze.height/I.aze.width);g.filter='none';}
  if(a==='roll'){g.fillStyle='#fff';g.fillRect(x,0,w,256);g.fillStyle='#d71920';fit(g,'ROLL',900,230,120,'italic');const w1=g.measureText('ROLL ').width;g.fillText('ROLL',x+50,168);g.font=g.font.replace('900','400');g.fillText('LINE',x+50+w1,168);}
  if(a==='men'){g.fillStyle='#14171c';g.fillRect(x,0,w,256);g.fillStyle='#fff';fit(g,'MENEGHINI',700,w-80,96);g.fillText('MENEGHINI',x+40,160);}
  if(a==='hm'){g.fillStyle='#101624';g.fillRect(x,0,w,256);g.fillStyle='#ffd56e';fit(g,'HOQUEI',900,w-140,100);g.fillText('HOQUEI',x+70,140);g.fillStyle='#b3121f';g.fillRect(x+150,160,260,52);g.fillStyle='#fff';g.font='800 40px Archivo';g.fillText('MANAGER',x+186,200);}
  if(a==='lg'){g.fillStyle='#fff';g.fillRect(x,0,w,256);g.fillStyle='#0b2a5b';const P=PAV.lg.split(' · '),w0=P[0].split(' ');
   let top='',big=P[0];if(P.length>1){top=P[0];big=P.slice(1).join(' · ');}else if(w0.length>1&&w0[0].length>4){top=w0[0];big=w0.slice(1).join(' ');}
   if(top){fit(g,top.toUpperCase(),700,w-120,46);g.fillText(top.toUpperCase(),x+60,100);fit(g,big.toUpperCase(),900,w-100,100);g.fillText(big.toUpperCase(),x+50,200);}
   else{fit(g,big.toUpperCase(),900,w-100,120);g.fillText(big.toUpperCase(),x+50,170);}}
  if(a.startsWith('sp')){const s=PAV.sp[+a[2]];g.fillStyle='#fff';g.fillRect(x,0,w,256);
   if(s.im.complete&&s.im.naturalWidth){const k=Math.min((w-90)/s.im.naturalWidth,170/s.im.naturalHeight),iw=s.im.naturalWidth*k,ih=s.im.naturalHeight*k;g.drawImage(s.im,x+(w-iw)/2,128-ih/2,iw,ih);}
   else{g.fillStyle='#14171c';fit(g,s.nm.toUpperCase(),900,w-90,100);g.fillText(s.nm.toUpperCase(),x+45,165);}}
  if(a==='scp'||a==='fcp'){g.fillStyle='#fff';g.fillRect(x,0,w,256);const im=I[a];const k=Math.min(200/im.width,200/im.height);g.drawImage(im,x+150-im.width*k/2,128-im.height*k/2,im.width*k,im.height*k);}
  g.restore();g.fillStyle='rgba(0,0,0,.25)';g.fillRect(x+w-3,0,3,256);x+=w;}
 return c;}
