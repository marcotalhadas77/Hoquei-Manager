// ===================== correção: com a pausa, a cabeça dos árbitros e dos treinadores andava à roda =====================
// O misturador de animações só volta a pôr os ossos no sítio quando a pose muda. Com o tempo parado, a viragem da cabeça
// para a bola (P5.look) somava-se imagem a imagem. Agora, se o pescoço e a cabeça ainda estão como os deixámos,
// voltam primeiro à pose da animação e só depois viram para a bola.
// (P5 está noutro bloco do código, montado depois: o embrulho é posto na 1.ª imagem em que existe.)
frame=(prev=>function(t,cam){
 if(typeof P5!=='undefined'&&P5.look&&!P5.look.fix){const L=P5.look,f=function(o,yaw,T,k){
   for(const [b,s] of [[o.neck,o._ln],[o.head,o._lh]])if(b&&s&&b.quaternion.equals(s[1]))b.quaternion.copy(s[0]);
   if(o.neck)o.neck.updateMatrixWorld(true);
   const n0=o.neck&&o.neck.quaternion.clone(),h0=o.head&&o.head.quaternion.clone();L(o,yaw,T,k);
   if(o.neck)o._ln=[n0,o.neck.quaternion.clone()];if(o.head)o._lh=[h0,o.head.quaternion.clone()];};
  f.fix=1;P5.look=f;}
 prev(t,cam);})(frame);
