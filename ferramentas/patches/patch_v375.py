"""V3.75 · Conversas com perguntas e respostas (efeitos escondidos, promessas que o jogador lembra, pausa de 4 semanas)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V3.75 · Conversas com perguntas e respostas =====
let talkOpen=null;
function talkTopic(p){
  const m=state.playerMood?.[p.id]??{},pref=naturalStarters(),role=expectedSquadRole(p,pref);
  if(m.wantsOut)return 'leave';
  if(role==='starter'&&(p.benchStreak??0)>=3)return 'bench';
  if((m.form??0)<=-1.5||(p.confidence??70)<50)return 'slump';
  return 'future';
}
const TALKS={
  bench:{q:'Mister, porque é que não estou a jogar? Sinto que mereço o cinco inicial.',a:[
    ['promise','Vais voltar ao cinco inicial no próximo jogo.'],
    ['train','Tens de mostrar mais nos treinos.'],
    ['rotation','Neste momento és opção de rotação.'],
    ['door','Se não estás contente, podes procurar outro clube.']]},
  leave:{q:'Mister, tenho interesse de outro clube e quero sair.',a:[
    ['key','És fundamental para nós. Não sais.'],
    ['raise','Fica e falamos de renovação no fim da época.'],
    ['price','Se pagarem o que vales, deixo-te sair.'],
    ['nobody','Ninguém sai a meio da época.']]},
  slump:{q:'Mister, não estou a conseguir render. Sinto que falhei à equipa.',a:[
    ['trust','Confio em ti. Vais continuar a jogar.'],
    ['rest','Descansa uns dias e volta mais forte.'],
    ['work','Tens de trabalhar mais. Ninguém tem lugar garantido.'],
    ['joke','Isto acontece a todos. Não penses nisso.']]},
  future:{q:'Mister, queria saber o que pensa de mim e do meu futuro no clube.',a:[
    ['big','Vejo-te como peça importante desta equipa.'],
    ['patience','Tens de ter paciência. A tua oportunidade vai chegar.'],
    ['honest','Sinceramente, há colegas à tua frente.'],
    ['young','Quero ver-te mais concentrado nos treinos.']]}
};
function talkResolve(p,key){
  const m=mood(p),disc=attrOf(p,'Disciplina',10),lead=attrOf(p,'Liderança',10),r=Math.random();
  const conf=p.confidence??70,grade=p.trainGrade??6,top=naturalStarters().includes(p.id);
  let c=0,u=0,t='',extra='';
  switch(key){
    case 'promise':c=6;u=-15;t=p.name+' sai confiante. Mas vai lembrar-se desta promessa: se não for titular nos próximos 2 jogos, vai ficar furioso.';p.promise={type:'start',left:2};break;
    case 'train':if(grade>=7){c=-4;u=10;t=p.name+' acha injusto: tem tido notas altas no treino ('+String(grade).replace('.',',')+').';}else{c=2;u=-5;t=p.name+' aceita a crítica e promete trabalhar mais.';}break;
    case 'rotation':p.squadRole='rotation';c=lead>=14?-5:-2;u=lead>=14?12:4;t=lead>=14?p.name+' não gostou de perder o estatuto. É um líder e sente-se desvalorizado.':p.name+' aceita o novo papel, sem grande entusiasmo.';break;
    case 'door':m.wantsOut=true;c=-6;u=40;t=p.name+' fica magoado e pede ao empresário para lhe procurar outro clube.';break;
    case 'key':if(top&&r<.65){u=-25;c=4;m.wantsOut=false;t=p.name+' sente-se valorizado e decide ficar.';}else{u=12;c=-2;t=p.name+' não acredita: "Se sou fundamental, porque não jogo?"';}break;
    case 'raise':if(r<.55+disc/60){u=-20;m.wantsOut=false;p.promise={type:'renew',year:state.year};t=p.name+' aceita esperar pela renovação. Não te esqueças: prometeste falar de contrato no fim da época.';}else{u=10;t=p.name+' quer garantias agora, não promessas.';}break;
    case 'price':u=-15;c=1;t=p.name+' agradece a franqueza. Continua a querer sair, mas fica tranquilo até aparecer proposta.';break;
    case 'nobody':u=disc>=13?-5:18;c=disc>=13?0:-4;t=disc>=13?p.name+' é profissional e aceita a decisão.':p.name+' reage mal. O ambiente no balneário ficou tenso.';break;
    case 'trust':c=7;u=-10;p.promise={type:'play',left:2};m.form=Math.min(10,(m.form??0)+1);t=p.name+' agradece a confiança. Espera jogar nos próximos 2 jogos.';break;
    case 'rest':p.fitness=Math.min(100,p.fitness+10);m.form=Math.min(10,(m.form??0)+1.5);c=1;t=p.name+' volta mais fresco: forma e energia melhoram.';break;
    case 'work':if(disc>=13||r<.4){c=3;m.form=Math.min(10,(m.form??0)+1);t=p.name+' encara a crítica como motivação.';}else{c=-6;u=8;t=p.name+' sentiu-se atacado. A confiança caiu ainda mais.';}break;
    case 'joke':c=r<.5?3:-1;t=c>0?p.name+' ri-se e alivia a pressão.':p.name+' acha que não estás a levar o problema a sério.';break;
    case 'big':if(top){c=5;u=-10;t=p.name+' fica motivado.';}else{c=4;u=-6;p.promise={type:'play',left:3};t=p.name+' acredita em ti. Espera jogar mais vezes nos próximos jogos.';}break;
    case 'patience':c=conf>=70?1:-2;u=conf>=70?-5:6;t=conf>=70?p.name+' aceita esperar.':p.name+' está cansado de esperar.';break;
    case 'honest':c=-4;u=disc>=13?2:10;t=disc>=13?p.name+' agradece a honestidade, mesmo custando ouvir.':p.name+' não gostou de ouvir a verdade.';break;
    default:c=grade>=7?-3:2;t=grade>=7?p.name+' acha que já está a dar tudo nos treinos.':p.name+' promete mais concentração.';
  }
  p.confidence=Math.max(25,Math.min(100,(p.confidence??70)+c));
  m.unrest=Math.max(0,Math.min(100,(m.unrest??0)+u));
  m.talkedDay=state.today;p.talkCooldownUntil=state.today+28*DAY;p.benchStreak=0;
  return {t,c,u};
}
function talkModal(){
  const p=state.players[talkOpen?.pid];
  if(!p)return '';
  const topic=talkOpen.topic,T=TALKS[topic];
  const fx=(v,u,inv)=>v?'<span class="'+((inv?-v:v)>0?'g':'r')+'">'+(v>0?'+':'')+v+u+'</span>':'';
  return '<div class="tk-overlay" role="dialog" aria-modal="true"><div class="tk-box"><header>'+crestBadge(p.team,34)+'<div><small>Conversa no gabinete</small><b>'+playerLink(p)+'</b></div><button class="tk-x" data-talk="close" aria-label="Fechar">×</button></header>'+
    '<p class="tk-q">«'+esc(T.q)+'»</p>'+
    (talkOpen.result?'<p class="tk-ans">Tu: «'+esc(T.a.find(x=>x[0]===talkOpen.answer)[1])+'»</p><p class="tk-res">'+esc(talkOpen.result.t)+'</p><p class="tk-fx">'+
      [fx(talkOpen.result.c,' confiança'),fx(talkOpen.result.u,' inquietação',true)].filter(Boolean).join(' · ')+'</p><div class="tk-actions"><button class="primary" data-talk="close">Fechar</button></div>':
      '<div class="tk-opts">'+T.a.map(([k,txt])=>'<button data-talk-answer="'+k+'">«'+esc(txt)+'»<small>Efeito desconhecido</small></button>').join('')+'</div>')+
    '</div></div>';
}
renderView=(prev=>function(){prev();if(state&&talkOpen&&!state.match){const d=document.createElement('div');d.innerHTML=talkModal();document.body.querySelector('.tk-overlay')?.remove();if(d.firstChild)document.body.append(d.firstChild);}else document.body.querySelector('.tk-overlay')?.remove();})(renderView);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-act="talk-player"],[data-act="mood-talk"],[data-talk],[data-talk-answer]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.talk==='close'){talkOpen=null;render();return;}
  if(t.dataset.talkAnswer){
    const p=state.players[talkOpen?.pid];if(!p||talkOpen.result)return;
    talkOpen.answer=t.dataset.talkAnswer;talkOpen.result=talkResolve(p,talkOpen.answer);commit();return;
  }
  const p=state.players[Number(t.dataset.id)];
  if(!p||p.team!==state.team||state.match)return;
  if(state.playerMood?.[p.id]?.talkedDay===state.today)return message('Já falaste hoje com '+p.name+'.');
  talkOpen={pid:p.id,topic:talkTopic(p)};render();
},true);
// pausa de 4 semanas depois de uma conversa e promessas que o jogador lembra
updateSquadConfidence=(prev=>function(live,result){
  prev(live,result);
  for(const p of squad().filter(isTransferable)){
    if(p.talkCooldownUntil&&state.today<p.talkCooldownUntil)p.benchStreak=Math.min(p.benchStreak??0,2);
    const pr=p.promise;if(!pr||!['start','play'].includes(pr.type))continue;
    const started=(live.openingFive??[]).includes(p.id),used=started||(live.managedMinutes?.[p.id]??0)>=15;
    if(pr.type==='start'?started:used){p.promise=null;p.confidence=Math.min(100,(p.confidence??70)+5);pushNews({kind:'unrest',mine:true,team:state.team,text:p.name+' ficou satisfeito: cumpriste a promessa que lhe fizeste.'});}
    else if(--pr.left<=0){p.promise=null;const m=mood(p);m.unrest=Math.min(100,(m.unrest??0)+30);p.confidence=Math.max(25,(p.confidence??70)-10);if(m.unrest>=60)m.wantsOut=true;
      pushNews({kind:'unrest',mine:true,team:state.team,text:p.name+' sente-se enganado: não cumpriste a promessa que lhe fizeste.'+(m.wantsOut?' Já pediu para sair.':'')});}
  }
})(updateSquadConfidence);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.75 ===== */
.tk-overlay{position:fixed;inset:0;z-index:200;display:grid;place-items:center;background:#000a;backdrop-filter:blur(3px)}
.tk-box{width:min(720px,92vw);border-radius:16px;background:#121826;border:1px solid #ffd56e55;box-shadow:0 24px 60px #000c;padding:18px 20px}
.tk-box header{display:flex;align-items:center;gap:12px;margin-bottom:10px}
.tk-box header div{display:flex;flex-direction:column;flex:1}
.tk-box header small{color:#ffd56e;text-transform:uppercase;letter-spacing:.08em;font-size:.7rem}
.tk-box header b{font-size:1.2rem}
.tk-x{all:unset;cursor:pointer;font-size:1.6rem;line-height:1;padding:0 6px;color:var(--muted)}
.tk-q{font-size:1.05rem;font-style:italic;margin:4px 0 14px;padding:12px 14px;border-radius:12px;background:#ffffff08}
.tk-opts{display:grid;gap:8px}
.tk-opts button{display:flex;flex-direction:column;align-items:flex-start;gap:4px;padding:12px 14px;border-radius:12px;background:#ffffff0a;border:1px solid #ffffff1a;text-align:left;font-weight:600}
.tk-opts button:hover{border-color:#ffd56e}
.tk-opts small{color:var(--muted);font-weight:500}
.tk-ans{color:var(--muted);margin:0 0 8px}
.tk-res{font-size:1rem;margin:0 0 8px}
.tk-fx .g{color:#7be0a0}.tk-fx .r{color:#ff8f8f}
.tk-actions{display:flex;justify-content:flex-end;margin-top:10px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
