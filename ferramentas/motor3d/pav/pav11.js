// ===================== câmaras (pedido do utilizador): só «Vista Alta» e «Pista Inteira», e o botão «Mudar de lado» =====================
// «Mudar de lado»: a câmara de transmissão fica do lado da mesa e dos bancos a olhar para o lado de lá; com o botão passa para o lado oposto
// (roda 180° à volta do meio da pista) e vê-se a bancada que estava atrás dela. Vale para todos os pavilhões. A escolha fica guardada ao
// mudar de clube. Objetos em PAV.hideN (estruturas altas do lado de lá que ficariam por baixo da câmara) escondem-se com a câmara desse lado.
// Saem «Por cima» e «Televisão»; a câmara livre passou a ser o botão «3D» (arrastar o rato só roda nesse modo).
{
PAV.flip=(()=>{try{return sessionStorage.getItem('pvFlip')==='1';}catch(e){return false;}})();
// «3D» (pedido do utilizador, 16/12/2026): câmara que roda à volta do meio do pavilhão com o rato (arrastar = rodar, roda = aproximar/afastar),
// sem sair das paredes; também durante a repetição dos lances. Os objetos de PAV.hideN ficam à vista.
PAV.fc=[0,1.4,0];PAV.ff=40;
// a câmara fica por cima da pista (dentro das tabelas) ou, para ver as bancadas de longe, acima do teto (que se esconde), sem sair das paredes:
// se o ponto pedido não serve, aproxima-se do meio pela mesma direção até servir
PAV.fok=p=>{const W=PAV.WD||{N:18.5,S:18.5,E:25.5,W:25.5},m=.8;if(p[1]<.9||p[0]>W.E-m||p[0]<-W.W+m||p[2]>W.S-m||p[2]<-W.N+m)return false;
 if(Math.abs(p[0])<19.6&&Math.abs(p[2])<11.2)return true;return p[1]>=((PAV.RF&&PAV.RF.c)||13)+.3;};
PAV.fclamp=(e,c)=>{const at=k=>[c[0]+(e[0]-c[0])*k,c[1]+(e[1]-c[1])*k,c[2]+(e[2]-c[2])*k];let k=1;while(k>.12&&!PAV.fok(at(k)))k-=.01;return at(k);};
// «TV» a seguir a bola (pedido do utilizador, 16/12/2026: «TV sempre a seguir a bola, assim como na repetição»): a mesma vista da pista
// inteira, mas a câmara anda ao longo da pista atrás da bola (metade do caminho, até 8 m para cada lado) e um pouco para a frente e para trás;
// vale no jogo e nas repetições. Fica por dentro do «Mudar de lado» (a bola espelhada dá o lado certo).
{const _ca=camAt;camAt=function(k,t){if(k!=='all')return _ca(k,t);const b=ballSm(t,1.3),Z=VIEW.z,c=[clamp(b[0]*.5,-8,8),0,1.5+clamp(b[2]*.12,-1,1)];
 return {e:[c[0],21*Z,c[2]+31*Z],c,f:31};};}
{const _bs=ballSm;ballSm=function(t,w){const b=_bs(t,w);return PAV.mirB?[-b[0],b[1],-b[2]]:b;};}
{const _ca=camAt;camAt=function(k,t){if(VIEW.k==='free'&&k!=='mxf'&&k!=='x')k='free';PAV.mirB=PAV.flip&&k!=='free'&&k!=='mxf'&&k!=='x';let c;try{c=_ca(k,t);}finally{PAV.mirB=false;}for(const o of PAV.hideN||[])o.visible=k==='free'||!PAV.flip;
 if(!PAV.flip||k==='free'||k==='mxf')return c;
 return {e:[-c.e[0],c.e[1],-c.e[2]],c:[-c.c[0],c.c[1],-c.c[2]],f:c.f};};}
{const bf=document.querySelector('#ctl [data-c="fm"]'),ba=document.querySelector('#ctl [data-c="all"]'),bt=document.querySelector('#ctl [data-c="tv"]');
 if(ba&&bf){ba.textContent='TV';ba.title='Câmara de televisão: a pista inteira, a acompanhar a bola';bf.before(ba);bf.remove();if(bt)bt.remove();for(const x of document.querySelectorAll('#ctl [data-c]'))x.classList.toggle('on',x===ba);VIEW.k='all';}
 for(const k of ['top','free']){const b=document.querySelector(`#ctl [data-c="${k}"]`);if(b)b.remove();}
 document.title=document.title.replace('Vista alta (FM)','TV');{const tg=document.querySelector('.tag');if(tg)tg.textContent=tg.textContent.replace('vista alta ao jeito do FM','câmara TV');}
 if(ba){ba.insertAdjacentHTML('afterend','<button data-side title="Põe a câmara do outro lado do pavilhão: vês a bancada que fica atrás da câmara de transmissão">⇄ Mudar de lado</button>');
  const b=document.querySelector('#ctl [data-side]');b.classList.toggle('on',PAV.flip);
  b.addEventListener('click',e=>{e.stopPropagation();PAV.flip=!PAV.flip;b.classList.toggle('on',PAV.flip);if(VIEW.k==='free')FREE.yaw+=Math.PI;try{sessionStorage.setItem('pvFlip',PAV.flip?'1':'0');}catch(_){}});
  // botão «3D» entre «Pista Inteira» e «Mudar de lado»
  ba.insertAdjacentHTML('afterend','<button data-c="free" title="Roda à volta do pavilhão: arrasta com o rato para rodar e usa a roda para aproximar ou afastar">3D</button>');
  document.querySelector('#ctl [data-c="free"]').addEventListener('click',()=>{FREE.yaw=(PAV.flip?-1:1)*Math.PI/2+.45;FREE.pit=.62;FREE.d=34;});}
 // arrastar com o rato só roda a câmara no «3D»
 const cvs=document.getElementById('c');addEventListener('pointerdown',e=>{if(e.target===cvs&&VIEW.k!=='free')e.stopPropagation();},true);
 const hp=document.querySelector('.help');
 PAV.help=()=>{if(hp)hp.textContent=VIEW.k==='all'?'TV: a pista inteira, a câmara acompanha a bola · roda do rato: aproximar/afastar':VIEW.k==='free'?'3D: arrasta com o rato para rodar à volta · roda do rato: aproximar/afastar':'Roda do rato: aproximar/afastar';};PAV.help();
 document.getElementById('ctl').addEventListener('click',()=>setTimeout(PAV.help,0));
 cvs.style.cursor='';addEventListener('pointerdown',e=>{if(e.target===cvs&&VIEW.k==='free')cvs.style.cursor='grabbing';});addEventListener('pointerup',()=>{cvs.style.cursor=VIEW.k==='free'?'grab':'';});
 document.getElementById('ctl').addEventListener('click',()=>setTimeout(()=>{cvs.style.cursor=VIEW.k==='free'?'grab':'';},0));}
}
// «TV» = a antiga «Pista Inteira» (pedido do utilizador, 16/12/2026: «Pista Inteira para a TV · a TV de agora desaparece · repetições são da
// nova TV»): a prévia abre nela e as repetições dos golos também passam a ser vistas nela (antes: câmara baixa perto do lance); no «3D» as
// repetições continuam na câmara que roda.
{const _ca=camAt;camAt=function(k,t){if(k==='rep'&&VIEW.k!=='free')k='all';return _ca(k,t);};}
