// Cola no javascript_tool do browser, já com uma carreira aberta.
// autoStep(n): carrega nos botões do jogo n vezes (jogos ao vivo, prolongamentos, penáltis, avançar dia).
// teste(n): corre n passos e devolve erros, data, época e se a gravação é válida.
// V4.11: os testes automáticos ignoram o bloqueio «Deve responder»
// V4.83: no ecrã do jogo (sem «Lance seguinte») o teste avança o jogo minuto a minuto com lvStep
// V6.51: depois do jogo carrega em «Continuar» do balneário, responde à conferência e sai da folha do jogo
// V6.52: jogos da seleção — passos antes do jogo (Continuar/Começar) e depois (balneário, conferência, folha)
// V6.58: conferências sem «Pergunta seguinte» — o teste chama cf58Next
window.__ibBypass=true;
window.autoStep=function(n){
  const errs=[];
  for(let i=0;i<n;i++){
    if(typeof state!=='undefined'&&state&&state.match&&document.querySelector('.lv2')&&typeof lvStep==='function'){LV.paused=true;try{lvStep(state.match)}catch(e){errs.push(e.message)}continue;}
    // V6.58: a conferência passa sozinha à pergunta seguinte (com tempo); no teste passa logo
    if(document.querySelector('.pcx51 .nx58')&&typeof cf58Next==='function'){try{cf58Next()}catch(e){errs.push(e.message)}continue;}
    const vis=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&!x.disabled);
    // V6.51: depois do jogo — balneário, conferência (janela própria) e folha do jogo
    const pick=vis.find(x=>x.dataset.cf51)||vis.find(x=>x.dataset.ixAns&&x.closest('.pcx51'))||
      vis.find(x=>x.dataset.d51&&x.dataset.d51!=='skip')||vis.find(x=>/^(next|folha|close|go|nextstep)$/.test(x.dataset.nt51||''))||
      vis.find(x=>/^(chance|so-|et-|direct|shot|pen|live-talk)/.test(x.dataset.act||''))||
      vis.find(x=>x.dataset.act==='live-step')||vis.find(x=>x.dataset.act==='live-action')||
      vis.find(x=>x.id==='closeSummary')||vis.find(x=>x.id==='pmStart')||vis.find(x=>x.id==='advanceDay');
    if(!pick)return {stuck:vis.map(x=>x.dataset.act||x.id).join(','),errs};
    try{pick.click()}catch(e){errs.push(e.message)}
  }
  return {errs};
};
window.teste=function(n){
  const r=autoStep(n);
  let gravacao;
  try{validate(JSON.parse(JSON.stringify(state)));gravacao='válida'}catch(e){gravacao='ERRO: '+e.message}
  return {...r,gravacao,dia:new Date(state.today).toISOString().slice(0,10),epoca:state.year,jornada:state.round,jogadores:state.players.length};
};
'autoplay pronto';
