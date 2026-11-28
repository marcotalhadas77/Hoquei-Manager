"""V3.74 · Palestras ao intervalo com efeitos escondidos (positivos ou negativos), revelados só depois de escolher."""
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
// ===== V3.74 · Palestras com efeitos escondidos =====
teamTalks.splice(0,teamTalks.length,
  {key:'calm',label:'Acalmar e manter o plano',quote:'Estamos a fazer bem. Calma, paciência e cabeça fria.'},
  {key:'demand',label:'Exigir mais intensidade',quote:'Quero mais pressão e mais vontade na segunda parte!'},
  {key:'praise',label:'Elogiar o grupo',quote:'Grande primeira parte. Continuem assim, estou orgulhoso.'},
  {key:'blast',label:'Criticar duramente',quote:'Isto não chega! Estão a envergonhar a camisola!'},
  {key:'captain',label:'Dar a palavra ao capitão',quote:'Capitão, fala tu com eles.'},
  {key:'silence',label:'Ficar em silêncio',quote:'(O treinador olha para os jogadores e não diz nada.)'}
);
function talkOutcome(key,live){
  const diff=live.home===state.team?live.a-live.b:live.b-live.a;
  const winning=diff>0,losing=diff<0,big=Math.abs(diff)>=2;
  const r=Math.random();
  // devolve efeito base para todos (energia, confiança) e texto da reação
  switch(key){
    case 'calm':return losing&&big&&r<.5?{e:3,c:-3,t:'A equipa achou a mensagem passiva demais para quem está a perder.'}:{e:5,c:1,t:'Os jogadores voltaram serenos e focados.'};
    case 'demand':return winning&&r<.4?{e:-2,c:-3,t:'Os jogadores acharam injusto: estão a ganhar e sentem-se pouco valorizados.'}:{e:-1,c:3,t:'A equipa entrou com outra garra.'};
    case 'praise':return losing&&r<.6?{e:0,c:-2,t:'O elogio soou falso a quem está a perder. Alguns jogadores relaxaram.'}:winning&&big&&r<.3?{e:-2,c:2,t:'Os jogadores ficaram confiantes… talvez demasiado.'}:{e:2,c:4,t:'O grupo sentiu-se valorizado.'};
    case 'blast':return losing?(r<.55?{e:3,c:4,t:'A equipa reagiu ao choque e voltou com sangue na guelra.'}:{e:0,c:-5,t:'A crítica caiu mal no balneário. Há jogadores de cabeça baixa.'}):(r<.25?{e:2,c:1,t:'Ninguém relaxou depois do aviso.'}:{e:0,c:-6,t:'Os jogadores não perceberam a fúria do treinador. O ambiente ficou pesado.'});
    case 'captain':{
      const capId=state.leadership?.[state.team]?.captain,cap=state.players[capId]??state.players[live.called?.[0]];
      const lead=attrOf(cap,'Liderança',10);
      return lead>=14?{e:2,c:4,t:(cap?cap.name:'O capitão')+' (liderança '+lead+') puxou pela equipa. Os colegas responderam.'}:lead>=10?{e:1,c:1,t:(cap?cap.name:'O capitão')+' disse umas palavras. Efeito pequeno.'}:{e:0,c:-2,t:(cap?cap.name:'O capitão')+' não conseguiu motivar ninguém (liderança '+lead+').'};
    }
    default:return r<.5?{e:1,c:-1,t:'O silêncio deixou os jogadores desconfortáveis.'}:{e:2,c:2,t:'O silêncio pesou mais do que qualquer grito. A equipa percebeu a mensagem.'};
  }
}
function giveTeamTalk(index){
  const live=state.match,talk=teamTalks[index];
  if(!live||!talk||!atHalfTime(live)||live.halfTimeTalk!=null)return;
  live.halfTimeTalk=index;
  const o=talkOutcome(talk.key,live),reactions=[];
  for(const id of live.called){
    const p=state.players[id];if(!p)continue;
    // reação individual: disciplina e confiança mudam o efeito
    const disc=attrOf(p,'Disciplina',10);let c=o.c,e=o.e;
    if(o.c<0&&disc>=15)c=Math.round(c/2);
    if(o.c>0&&disc<=6&&Math.random()<.35){c=-2;reactions.push(p.name+' ignorou a palestra');}
    else if(o.c<0&&disc<=7&&Math.random()<.4){c-=3;reactions.push(p.name+' reagiu mal');}
    p.fitness=Math.max(5,Math.min(100,p.fitness+e));
    p.confidence=Math.max(25,Math.min(100,(p.confidence??70)+c));
  }
  live.talkResult={label:talk.label,quote:talk.quote,text:o.t,e:o.e,c:o.c,reactions:reactions.slice(0,3)};
  commit('Palestra dada: '+talk.label+'.');
}
function halfTimeTalkPanel(live){
  if(!atHalfTime(live)||live.pendingChance||live.pendingDirect)return '';
  const diff=live.home===state.team?live.a-live.b:live.b-live.a;
  const mood=diff>0?'A equipa vai a ganhar.':diff<0?'A equipa está a perder.':'O jogo está empatado.';
  const res=live.halfTimeTalk!=null?live.talkResult:null;
  const fx=(v,u)=>v?(v>0?'+':'')+v+u:'';
  return '<section class="panel talk-panel"><div class="duel-head"><h2>Palestra ao intervalo</h2><span class="duel-read"><b>Balneário</b> '+mood+' O que dizes aos jogadores? O efeito só se sabe depois de falares.</span></div>'+
    (res?'<p class="press-result talk-res '+(res.c>=0?'ok':'bad')+'"><strong>'+esc(res.label)+'.</strong> «'+esc(res.quote)+'»<br>'+esc(res.text)+'<br><small>'+
      [fx(res.e,'% de energia'),fx(res.c,' de confiança')].filter(Boolean).join(' · ')+(res.reactions?.length?' · '+res.reactions.map(esc).join(' · '):'')+'</small></p>':
      '<div class="talk-options">'+teamTalks.map((t,i)=>'<button class="taker-card" data-act="live-talk" data-id="'+i+'"><strong>'+esc(t.label)+'</strong>'+
        '<small>«'+esc(t.quote)+'»</small><span class="edge even">Efeito desconhecido</span></button>').join('')+'</div>')+'</section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.74 ===== */
.talk-options{grid-template-columns:repeat(3,minmax(0,1fr))!important}
.talk-res.ok{border-left:3px solid #7be0a0;padding-left:10px}
.talk-res.bad{border-left:3px solid #ff8f8f;padding-left:10px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
