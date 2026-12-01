"""V4.31 · Promessas como no CM4 (lido com o REA: cada jogador tem uma lista de compromissos do treinador,
4 promessas e 3 avisos, mostrados como linhas na informação do jogador):
- sai o separador «Promessas» do perfil; os compromissos aparecem como linhas na caixa Felicidade
  («Prometeste-lhe: …», «Disseste-lhe: …»); a lista geral continua em Plantel › Promessas;
- promessas novas nas conversas: «Prometo vender-te no fim da época» (quando quer sair) e
  «Se jogares bem no próximo mês, tens contrato novo» (quando se queixa do salário);
- avisos registados: «disseste-lhe que fica no clube», «que não vai ter contrato novo», «que vai ter a
  oportunidade quando chegar a altura»;
- avisos quando a promessa está atrasada (renovação em maio, venda uma semana antes do fecho do mercado)
  e notícia quando é cumprida ou quebrada."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("['promises','Promessas'],", "", "pp-tab")
once("if(p.promise)R.push(['~','À espera que cumpras a promessa: '+(IX_PROM[p.promise.type]??'').toLowerCase()]);",
     "for(const l of promLines(p))R.push(['~',l]);", "hap-lines")
once("e.left=p.promise.left??null;", "e.left=p.promise.left??null;e.until=p.promise.until??null;", "log-until")
once("o.status=p.promiseResult==='broken'?'broken':p.promiseResult==='kept'?'kept':'kept';",
     "o.status=p.promiseResult==='broken'?'broken':p.promiseResult==='void'?'void':'kept';", "log-void")
once("(x.type==='renew'?'até ao fim da época':x.left!=null?", "(x.type==='renew'?'até ao fim da época':x.until?'até '+shortDate(x.until):x.left!=null?", "list-until")
once("x.status==='kept'?'<span class=\"pr-st g\">Cumprida</span>':x.status==='broken'?'<span class=\"pr-st r\">Quebrada</span>':'<span class=\"pr-st n\">Substituída</span>';",
     "x.status==='kept'?'<span class=\"pr-st g\">Cumprida</span>':x.status==='broken'?'<span class=\"pr-st r\">Quebrada</span>':x.status==='void'?'<span class=\"pr-st n\">Sem efeito</span>':'<span class=\"pr-st n\">Substituída</span>';",
     "list-void")

JS = r"""
// ===== V4.31 · Promessas como no CM4 =====
IX_PROM.renew='Contrato melhor no fim da época';
IX_PROM.goodRenew='Contrato novo se jogar bem no próximo mês';
IX_PROM.renewNow='Contrato novo (jogou bem)';
IX_PROM.sell='Vendê-lo no fim da época';
function promLines(p){
  const out=[],pr=p.promise,n=x=>x+(x===1?' jogo':' jogos');
  if(pr){
    if(pr.type==='start')out.push('Prometeste-lhe: ser titular nos próximos jogos'+(pr.left!=null?' (faltam '+n(pr.left)+')':''));
    else if(pr.type==='play')out.push('Prometeste-lhe: jogar nos próximos jogos'+(pr.left!=null?' (faltam '+n(pr.left)+')':''));
    else if(pr.type==='renew')out.push('Prometeste-lhe: um contrato melhor no fim da época');
    else if(pr.type==='goodRenew')out.push('Prometeste-lhe: contrato novo se jogar bem (avalias a '+shortDate(pr.until)+')');
    else if(pr.type==='renewNow')out.push('Prometeste-lhe contrato novo e ele jogou bem: espera-o até '+shortDate(pr.until));
    else if(pr.type==='sell')out.push('Prometeste-lhe: vendê-lo no fim da época (até '+shortDate(pr.until-DAY)+'/'+new Date(pr.until).getUTCFullYear()+', fecho do mercado)');
    else out.push('Prometeste-lhe: '+(IX_PROM[pr.type]??'').toLowerCase());
  }
  const t=p.told??{};
  if(t.stay&&t.stay>=state.year)out.push('Disseste-lhe que fica no clube');
  if(p.noRenew)out.push('Disseste-lhe que não vai ter contrato novo');
  if(t.wait&&t.wait>=state.year)out.push('Disseste-lhe que vai ter a oportunidade quando chegar a altura');
  return out;
}
// conversas: as duas promessas que faltavam
try{
  if(!HC.out.a.some(x=>x[0]==='sell'))HC.out.a.splice(1,0,['sell','Prometo vender-te no fim da época','Promessa: vendê-lo no fim da época']);
  if(!HC.wage.a.some(x=>x[0]==='good'))HC.wage.a.splice(2,0,['good','Se jogares bem no próximo mês, tens contrato novo','Promessa: contrato novo se jogar bem']);
}catch(e){console.error(e);}
hcApply=(prev=>function(p,key,ans){
  const k=key+':'+ans,m=mood(p);
  if(k==='out:sell'){
    p.promise={type:'sell',until:Date.UTC(state.year+1,9,16),year:state.year};moodShift(p,{unrest:-20,confidence:2});m.wantsOut=false;
    p.talkCooldownUntil=state.today+28*DAY;m.talkedDay=state.today;
    return p.name+' aceita esperar. Prometeste vendê-lo no fim da época: tens até ao fecho do mercado de verão ('+shortDate(p.promise.until-DAY)+'/'+new Date(p.promise.until).getUTCFullYear()+').';
  }
  if(k==='wage:good'){
    p.promise={type:'goodRenew',until:state.today+30*DAY,gp0:p.gamesPlayed??0,year:state.year};moodShift(p,{unrest:-12,confidence:3});
    p.talkCooldownUntil=state.today+28*DAY;m.talkedDay=state.today;
    return p.name+' aceita o desafio. Daqui a um mês vê se jogou bem: se sim, espera contrato novo.';
  }
  const r=prev(p,key,ans);
  try{
    p.told??={};
    if(k==='out:no')p.told.stay=state.year;
    if(k==='minutes:wait')p.told.wait=state.year;
  }catch{}
  return r;
})(hcApply);
// recusar uma proposta por quem queria ir também conta como «disseste-lhe que fica»
ofRefuse=(prev=>function(o){const r=prev(o);try{const p=state.players[o.pid];if(p&&p.team===state.team){const it=ofInterest(o);if(it.lvl==='yes'){(p.told??={}).stay=state.year;}}}catch{}return r;})(ofRefuse);
function promDay(day){
  if(!state?.players||(typeof unemp==='function'&&unemp()))return;
  const sq=ixSquad();
  for(const p of sq){
    const pr=p.promise;if(!pr)continue;const m=mood(p);
    if(pr.type==='goodRenew'&&day>=pr.until){
      let g=(p.gamesPlayed??0)-(pr.gp0??0);if(g<0)g=p.gamesPlayed??0;
      if(g>=2&&(m.form??0)>=0){
        p.promise={type:'renewNow',until:day+14*DAY,end0:p.contractEnd??state.year,year:state.year};
        pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' fez um bom mês e lembra-te da promessa: espera contrato novo até '+shortDate(day+14*DAY)+' (perfil › Contrato › Renovação).'});
      }else{
        p.promise=null;p.promiseResult='void';
        pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' não jogou o suficiente no último mês: aceita que o contrato novo fica para depois.'});
      }
      continue;
    }
    if(pr.type==='renewNow'){
      if((p.contractEnd??0)>(pr.end0??0)){p.promise=null;p.promiseResult='kept';moodShift(p,{confidence:5,unrest:-10});pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' ficou satisfeito: cumpriste a promessa e deste-lhe contrato novo.'});}
      else if(day>pr.until){p.promise=null;p.promiseResult='broken';m.unrest=Math.min(100,(m.unrest??0)+25);p.confidence=Math.max(25,(p.confidence??70)-8);if(m.unrest>=60)m.wantsOut=true;
        pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' diz aos jornais que se sente enganado: jogou bem e não recebeu o contrato novo prometido.'+(m.wantsOut?' Já pediu para sair.':'')});}
      continue;
    }
    if(pr.type==='sell'){
      if(!pr.warned&&day>=pr.until-8*DAY){pr.warned=true;pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' está preocupado: prometeste vendê-lo e o mercado fecha a '+shortDate(pr.until-DAY)+'. Põe-no na lista ou aceita uma proposta.'});}
      if(day>pr.until){p.promise=null;p.promiseResult='broken';m.unrest=Math.min(100,(m.unrest??0)+30);m.wantsOut=true;p.confidence=Math.max(25,(p.confidence??70)-10);
        pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' está furioso: prometeste vendê-lo no fim da época e continua no clube. Queixou-se aos jornais.'});}
      continue;
    }
    if(pr.type==='renew'&&!pr.warned&&new Date(day).getUTCMonth()===4&&(p.contractEnd??state.year)<=state.year){
      pr.warned=true;pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' está preocupado: prometeste-lhe um contrato melhor no fim da época e ainda não falaram.'});
    }
  }
  // compromissos de jogadores que já saíram do clube
  const ids=new Set(sq.map(p=>p.id));
  for(const x of state.promiseLog??[]){
    if(x.status!=='open'||x.pid==null||ids.has(x.pid))continue;
    x.status=x.type==='sell'?'kept':'void';x.end=day;
    const p=state.players[x.pid];if(p&&p.team!==state.team)p.promise=null;
  }
}
moodDay=(prev=>function(day){prev(day);try{promDay(day);}catch(e){console.error(e);}})(moodDay);
// nova época: os avisos «fica no clube» e «vais ter a tua oportunidade» deixam de valer
advanceSeason=(prev=>function(...a){const r=prev(...a);try{for(const p of state.players??[])if(p.told){delete p.told.wait;if((p.told.stay??0)<state.year)delete p.told.stay;}}catch{}return r;})(advanceSeason);
renderView=(prev=>function(){try{if(typeof playerPageTab!=='undefined'&&playerPageTab==='promises')playerPageTab='overview';}catch{}prev();})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
