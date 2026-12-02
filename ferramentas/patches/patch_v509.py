"""V5.09 · Promessas e renovações (pedido do utilizador: «que promessa?» e «colocar uma outra: falamos mais para o final
da temporada»).
- «Sente-se enganado» / «ficou satisfeito» dizem agora qual foi a promessa: ser titular ou ter minutos, e se veio da
  renovação ou da contratação (estatuto prometido: Peça-chave/Titular = titular; Rotação = jogar).
- Mensagem «continua sem renovação» com uma terceira resposta: «Falamos perto do fim da época» (até meados de fevereiro).
  Contente → aceita; mais ou menos → aceita mas preferia já; descontente → não gosta. Combinam falar a partir de 1 de
  março; até lá não há mais avisos semanais desse jogador. A 1 de março chega a mensagem «Chegou a altura» com
  «Propor renovação». Se em 30 dias não o chamares para renovar, sente-se esquecido. Fica em Felicidade como
  «Disseste-lhe…». Aviso: até lá outros clubes podem fazer-lhe um pré-contrato."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# 1 · de onde vem a promessa
once("if(t.role==='chave'||t.role==='titular')p.promise={type:'start',left:t.role==='chave'?3:4};else if(t.role==='rotacao')p.promise={type:'play',left:4};",
     "if(t.role==='chave'||t.role==='titular')p.promise={type:'start',left:t.role==='chave'?3:4,from:'rn',role:t.role};else if(t.role==='rotacao')p.promise={type:'play',left:4,from:'rn',role:t.role};", "rn")
once("""    if(x.role==='chave'||x.role==='titular')p.promise={type:'start',left:x.role==='chave'?3:4};
    else if(x.role==='rotacao')p.promise={type:'play',left:4};""",
     """    if(x.role==='chave'||x.role==='titular')p.promise={type:'start',left:x.role==='chave'?3:4,from:'tr',role:x.role};
    else if(x.role==='rotacao')p.promise={type:'play',left:4,from:'tr',role:x.role};""", "tr")
once("""pushNews({kind:'unrest',mine:true,team:state.team,text:p.name+' ficou satisfeito: cumpriste a promessa que lhe fizeste.'});""",
     """pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' ficou satisfeito: cumpriste a promessa ('+promWhat(pr)+').'});""", "kept")
once("""pushNews({kind:'unrest',mine:true,team:state.team,text:p.name+' sente-se enganado: não cumpriste a promessa que lhe fizeste.'+(m.wantsOut?' Já pediu para sair.':'')});""",
     """pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' sente-se enganado: '+promWhat(pr)+', mas '+(pr.type==='start'?'não foi titular':'não jogou')+' nos jogos seguintes.'+(m.wantsOut?' Já pediu para sair.':'')});""", "broken")

# 2 · «Falamos perto do fim da época»
once("const open=expiring.filter(p=>!mood(p).refuseRenew&&!mood(p).retireAtEnd);",
     "const open=expiring.filter(p=>!mood(p).refuseRenew&&!mood(p).retireAtEnd&&!(p.rnLater&&day<p.rnLater));", "weekly-skip")
once("""pid:p.id,actions:['renew','wait'],text:p.name+' continua sem renovação.""",
     """pid:p.id,actions:rnLaterOk(p,day)?['renew','later','wait']:['renew','wait'],text:p.name+' continua sem renovação.""", "weekly-actions")

# 3 · 2 ou 3 conversas falhadas no último ano de contrato → não volta a negociar e sai a custo zero
once("""    n.msg=(n.msg?n.msg+' ':'')+back.trim()+warn;
    try{pushNews({kind:'contract',mine:true,team:state.team,pid:p.id,text:'As conversas para renovar com '+p.name+' falharam.'+back+warn});}catch{}""",
     """    let gone='',lastCh='';
    if(last){if(p.rnFailsYear!==state.year){p.rnFails=0;p.rnFailsYear=state.year;}p.rnFails=(p.rnFails??0)+1;
      const lim=rnFailLimit(p);
      if(p.rnFails>=lim){const m=mood(p);m.refuseRenew=true;m.unrest=Math.min(100,(m.unrest??0)+10);p.rnCool=undefined;p.rnLater=undefined;
        gone=' '+p.name+' fartou-se de esperar: depois de '+p.rnFails+' conversas falhadas não volta a negociar e sai a custo zero no fim da época.';}
      else if(p.rnFails===lim-1)lastCh=' Última oportunidade: se a próxima conversa falhar, '+p.name+' não volta a negociar e sai a custo zero.';}
    n.msg=(n.msg?n.msg+' ':'')+(gone?gone.trim():back.trim()+warn+lastCh);
    try{pushNews({kind:'contract',mine:true,team:state.team,pid:p.id,text:'As conversas para renovar com '+p.name+' falharam.'+(gone||back+warn+lastCh)});}catch{}""", "fails")

JS = r"""
// ===== V5.09 · Promessas com o motivo e «Falamos perto do fim da época» =====
function promWhat(pr){
  const w=pr?.type==='start'?'ser titular':'ter minutos de jogo';
  const R={chave:'Peça-chave',titular:'Titular',rotacao:'Rotação'};
  if(pr?.from==='rn'&&R[pr.role])return 'na renovação prometeste-lhe o estatuto de '+R[pr.role]+' ('+w+')';
  if(pr?.from==='tr'&&R[pr.role])return 'quando o contrataste prometeste-lhe o estatuto de '+R[pr.role]+' ('+w+')';
  return 'prometeste-lhe '+w;
}
function rnFailLimit(p){let lim=3;try{if(hapOf(p).tone==='r')lim=2;}catch{}return lim;}
rnCheck=(prev=>function(p){const r=prev(p);if(r)return r;try{if(mood(p).refuseRenew&&(p.contractEnd??state.year)<=state.year)return p.name+' já não quer renovar: sai a custo zero no fim da época.';}catch{}return null;})(rnCheck);
rnStart=(prev=>function(p,...a){prev(p,...a);try{const n=rnOpen;if(n&&n.pid===p?.id&&p.rnFailsYear===state.year&&p.rnFails>0&&!n.hint.includes('conversa')){const left=rnFailLimit(p)-p.rnFails;n.hint+=(p.rnFails===1?' Já falhou 1 conversa':' Já falharam '+p.rnFails+' conversas')+': '+(left<=1?'se esta falhar, não volta a negociar e sai a custo zero.':'faltam '+left+' até ele desistir de renovar.');}}catch{}})(rnStart);
newsActions.later='Falamos perto do fim da época';
const rnLaterDay=()=>Date.UTC(state.year+1,2,1);
function rnLaterOk(p,day){return !p.rnLater&&(p.contractEnd??state.year)<=state.year&&(day??state.today)<rnLaterDay()-14*DAY;}
newsAnswer=(prev=>function(id,key){
  if(key!=='later')return prev(id,key);
  const n=(state.dailyNews??[]).find(x=>x.id===id),p=state.players[n?.pid];
  if(!n||n.answered||!p)return prev(id,key);
  if(p.team!==state.team){n.answered='Já não está no clube.';return commit();}
  const m=mood(p);let tone='y';try{tone=hapOf(p).tone;}catch{}
  let out;
  if(tone==='r'||m.wantsOut){moodShift(p,{unrest:8});out=p.name+' não gostou: queria resolver já o futuro dele.';}
  else if(tone==='y'){moodShift(p,{unrest:2});out=p.name+' aceita, mas preferia resolver já.';}
  else out=p.name+' aceita: falam da renovação perto do fim da época.';
  const when=rnLaterDay();p.rnLater=when;p.rnLaterYear=state.year;
  out+=' Combinaram voltar a falar a partir de '+shortDate(when)+'. Atenção: até lá outros clubes podem fazer-lhe um pré-contrato e, se não renovar, sai a custo zero no fim da época.';
  n.answered=out;commit(out);
})(newsAnswer);
rnStart=(prev=>function(p,...a){try{if(p)p.rnAsked=state.today;}catch{}return prev(p,...a);})(rnStart);
function rnLaterDayCheck(day){
  for(const p of ixSquad()){
    if(!p.rnLater)continue;
    if(p.rnLaterYear!==state.year||(p.contractEnd??state.year)>state.year||p.preAgreed!=null||mood(p).retireAtEnd){p.rnLater=undefined;p.rnLaterNote=undefined;p.rnLaterYear=undefined;continue;}
    if(day>=p.rnLater&&!p.rnLaterNote){p.rnLaterNote=1;
      pushNews({kind:'contract',mine:true,team:state.team,pid:p.id,actions:['renew','wait'],text:'Chegou a altura: combinaste falar com '+p.name+' sobre a renovação perto do fim da época. O contrato termina no fim da época e, se não renovar, sai a custo zero.'});}
    if(p.rnLaterNote===1&&day>p.rnLater+30*DAY&&!((p.rnAsked??0)>=p.rnLater)){p.rnLaterNote=2;const m=mood(p);m.unrest=Math.min(100,(m.unrest??0)+12);p.confidence=Math.max(25,(p.confidence??70)-5);
      pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' sente-se esquecido: combinaste falar da renovação perto do fim da época e ainda não o chamaste.'});}
  }
}
moodDay=(prev=>function(day){prev(day);try{if(!(typeof unemp==='function'&&unemp()))rnLaterDayCheck(day);}catch(e){console.error(e);}})(moodDay);
promLines=(prev=>function(p){const out=prev(p);try{if(p.rnLater&&p.rnLaterYear===state.year&&(p.contractEnd??state.year)<=state.year)out.push('Disseste-lhe que falam da renovação perto do fim da época (a partir de '+shortDate(p.rnLater)+')');}catch{}return out;})(promLines);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
