"""V6.32 · Entrevistas de emprego (prévias aprovadas `versoes/previa_entrevista.html`, «A B A», e
`versoes/previa_sala_entrevista.html`, «Aprovo, avança»).
- Antes de qualquer contrato novo há sempre uma entrevista: convites e candidaturas de clubes (sem clube ou com
  clube) e de seleções. Os botões «Aceitar» dos convites passam a «Aceitar a entrevista» (`iv32Dom` troca os
  atributos depois de cada `renderView`, para os tratamentos antigos não os apanharem); a candidatura a uma
  seleção abre logo a entrevista com a federação. As candidaturas a clubes continuam como estavam (o clube
  responde com um convite para entrevista ou com a recusa).
- Sala `#iv32Ov` com a imagem do utilizador (`base/entrevista/sala.webp`) e a identidade de quem entrevista
  (`iv32Room`: emblema na moldura do meio, camisola na moldura da rede, nome em letras douradas, pavilhão, luzes com a cor do clube). 5 perguntas (`IV32_Q`), 4 respostas, reação à anterior. O que o
  clube procura não se vê (`iv32Prof`: ambição, formação, dinheiro, forma de jogar).
- Decisão 1–2 dias depois por mensagem (`iv32Decide`): proposta (salário, contrato 1–3 épocas, prémios por
  títulos, objetivo) com «Aceitar e assinar · Pedir mais… · Recusar», ou recusa com o motivo (a vaga fecha).
  «Pedir mais» negoceia com um máximo escondido: aceita, faz uma última proposta ou retira-se.
- Assinar usa o caminho de sempre (botão escondido com os atributos antigos) e depois aplica salário, épocas
  (`k32end`) e prémios (`k32`, multiplica o `ct25Terms`).
- «Portal» passa a chamar-se «Caixa de correio» em todo o jogo.
"""
import base64
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


sala = "data:image/webp;base64," + base64.b64encode((ROOT / "base" / "entrevista" / "sala.webp").read_bytes()).decode()

# ---- Portal → Caixa de correio ----
once("const NAV_LABELS={'Gabinete':'Portal',", "const NAV_LABELS={'Gabinete':'Caixa de correio',", "nav")
html = html.replace("decide na mensagem do Portal", "decide na mensagem da Caixa de correio")

JS = r"""
// ===== V6.32 · Entrevistas de emprego (clubes e seleções) =====
const IV32_SALA="__SALA__";
const IV32={pass:false,open:null,view:'q',neg:null,msg:''};
function iv32S(){return state.iv32??={n:0,L:[]};}
function iv32Act(key){return iv32S().L.find(x=>x.key===key&&['inv','room','wait','offer'].includes(x.st))??null;}
function iv32ById(id){return iv32S().L.find(x=>x.id===id)??null;}
function iv32Hash(s){let h=7;for(const ch of String(s))h=(h*31+ch.charCodeAt(0))>>>0;return h;}
function iv32ClubOffer(team){const u=unemp();return (u?u.offers??[]:state.coachJobOffers??[]).find(o=>o.team===team)??null;}
function iv32Live(it){
  if(it.k==='club')return !!iv32ClubOffer(it.t);
  const S=state.nt21,uc=userCoach();if(!state.nt20?.m?.[it.t]||uc?.nt===it.t)return false;
  return it.src==='app'?true:!!(S?.inv&&S.inv.c===it.t);
}
function iv32Keep(it,until){
  try{
    if(it.k==='club'){const o=iv32ClubOffer(it.t);if(o)o.expires=Math.max(o.expires,until);const v=cvOf(it.t);if(v&&v.waitUser)v.waitUser=Math.max(v.waitUser,until);}
    else{const S=state.nt21;if(S?.inv&&S.inv.c===it.t)S.inv.exp=Math.max(S.inv.exp,until);if(it.src==='app'&&state.nt20?.m?.[it.t]?.int)state.nt20.m[it.t].int=Math.max(state.nt20.m[it.t].int,until);}
  }catch(e){console.error(e);}
}
function iv32Name(it){return it.k==='club'?club(it.t):'Seleção '+nt91De(it.t);}
function iv32Who(it){return it.k==='club'?'a direção '+jrDo(it.t):'a '+nt21Fed(it.t);}
// ---- o que o clube/federação procura (escondido) ----
function iv32Prof(it){
  const h=iv32Hash(it.k+it.t),P={jogo:['ataque','equilibrio','defesa'][h%3]};
  if(it.k==='nt'){P.tier=nt20Tier(it.t);P.jov=(h>>3)%2;P.amb=['titulo','titulo','meio','manter'][P.tier];return P;}
  const team=it.t,g=state.groups.findIndex(x=>x.includes(team)),div=g>=0?division(g):1,e=expectedPlace(team);
  P.div=div;P.amb=e?(div===1&&e.exp<=2?'titulo':div>1&&e.exp<=3?'subir':e.exp>=e.size-2?'manter':'meio'):'meio';
  P.jov=formadorOf(team)?1:(h>>3)%3===0?1:0;
  const bal=state.finances[owningClub(team)]?.balance??0,w=coachWage(team);
  P.din=bal>=w*240?'rico':bal<w*40?'pobre':'medio';
  P.exper=div===1||clubStarValue(team)>=4?1:0;
  return P;
}
function iv32Games(){try{const t=coachTotals(userCoach()).tot;return t.w+t.d+t.l;}catch{return 0;}}
// perguntas: [tema, quem, pergunta, [[etiqueta, resposta, pontos(P,it)],…]]
function iv32Q(it,topic){
  const P=iv32Prof(it),nt=it.k==='nt',uc=userCoach(),rep=uc?.rep??0;
  const m=(o,k)=>o[k]??0;
  if(topic==='obj'){
    if(nt){const pr=nt20TargetLabel(state.nt20.m[it.t]?.t)||'próxima grande prova';
      const lv=(a)=>{const d=Math.abs(a-P.tier);return [2,1,-1,-2][d];};
      return ['obj','Presidente da federação','«Que objetivo propõe para o '+pr+'?»',[['Ganhar','Ganhar a prova. Esta seleção tem de lutar pelo título.',lv(0)],['Chegar à final','Chegar à final e discutir o título até ao fim.',lv(1)],['Meias-finais','Chegar às meias-finais e crescer a partir daí.',lv(2)],['Crescer','Passar a fase de grupos e preparar o futuro.',lv(3)]]];}
    const up=P.div>1?'Subir de divisão já este ano. É para isso que venho.':'Lutar pelo título já este ano. É para isso que venho.';
    return ['obj','Presidente','«Que objetivo propõe para esta época?»',[
      ['Ambicioso',up,m({titulo:2,subir:2,meio:-1,manter:-2},P.amb)],
      ['Realista','Lutar pelos lugares da frente e crescer jogo a jogo.',m({titulo:0,subir:1,meio:2,manter:0},P.amb)],
      ['Prudente','Uma época tranquila, longe dos lugares de descida.',m({titulo:-2,subir:-1,meio:0,manter:2},P.amb)],
      ['A longo prazo','Construir uma equipa com os jovens da casa para ganhar daqui a duas épocas.',m({titulo:-2,subir:-1,meio:0,manter:0},P.amb)+(P.jov?1:0)]]];
  }
  if(topic==='jogo')return ['jogo',nt?'Diretor técnico':'Diretor desportivo','«Como quer ver a equipa a jogar?»',[
      ['Ataque','Ataque organizado, com a bola nos stiques e muitos remates.',m({ataque:2,equilibrio:0,defesa:-1},P.jogo)],
      ['Contra-ataque','Defender bem e sair rápido em contra-ataque.',m({ataque:-1,equilibrio:1,defesa:2},P.jogo)],
      ['Pressão','Pressão alta, para recuperar a bola perto da baliza adversária.',m({ataque:1,equilibrio:0,defesa:0},P.jogo)],
      ['Depende','Depende do adversário: preparo um plano para cada jogo.',m({ataque:0,equilibrio:2,defesa:0},P.jogo)]]];
  if(topic==='jov'){
    if(nt)return ['jov','Presidente da federação','«Que espaço vai dar aos jogadores mais novos na seleção?»',[
      ['Muito','Quero levar dois ou três jovens a cada prova para prepararem o futuro.',P.jov?2:-1],
      ['Equilíbrio','Os melhores jogam, mas os jovens que mereçam terão lugar.',1],
      ['Pouco','Na seleção joga quem está melhor agora. Os jovens têm de esperar.',P.jov?-2:1],
      ['Pelo mérito','Não olho à idade: escolho pelas notas e pelos minutos nos clubes.',P.jov?0:1]]];
    return ['jov','Vice-presidente','«Que lugar terão os jovens da formação?»',[
      ['Muito','Os melhores jovens treinam com a equipa principal desde o primeiro dia.',P.jov?2:0],
      ['Equilíbrio','Jogam quando merecerem, sem pressa.',1],
      ['Pouco','A equipa principal é para quem está pronto. Os jovens rodam na equipa B ou emprestados.',P.jov?-2:1],
      ['Contratar jovens','Prefiro ir buscar jovens com potencial a outros clubes.',(P.jov?-1:0)+m({rico:1,medio:0,pobre:-1},P.din)]]];
  }
  if(topic==='ref')return ['ref','Diretor desportivo','«De que reforços precisa?»',[
      ['Grandes reforços','Dois ou três jogadores feitos, para lutar já pelos objetivos.',m({rico:2,medio:0,pobre:-2},P.din)],
      ['Poucos e certos','Um ou dois reforços para as posições que fazem falta.',m({rico:1,medio:2,pobre:1},P.din)],
      ['Nenhum','Trabalho com o plantel que existe. Conheço-o e acredito nele.',m({rico:-1,medio:0,pobre:2},P.din)],
      ['Vender primeiro','Primeiro vender quem não conta, depois contratar com esse dinheiro.',m({rico:0,medio:1,pobre:1},P.din)]]];
  if(topic==='bal')return ['bal','Vice-presidente','«Como lida com os jogadores no balneário?»',[
      ['Exigente','Exigência máxima. Quem não cumpre, não joga.',P.amb==='titulo'||P.amb==='manter'?1:0],
      ['Próximo','Falo muito com cada um. Um jogador feliz rende mais.',P.jov?1:0],
      ['Pelo mérito','Jogam os que estão melhor nos treinos, seja quem for.',1],
      ['Pelos capitães','Os capitães são a minha ligação ao grupo; dou-lhes responsabilidade.',P.exper?1:0]]];
  if(topic==='cer'){
    const t=nt?nt21Need(it.t):cvTarget(it.t),local=nt?uc?.nationality===it.t:clubs[it.t]?.country===countries.indexOf(uc?.nationality);
    return ['cer','Presidente','«Porque é o treinador certo para '+(nt?'esta seleção':'este clube')+'?»',[
      ['Resultados','Pelos resultados. Onde estive, as equipas ganharam.',rep>=t?2:-1],
      ['Conhecimento',nt?'Conheço os jogadores deste país e os campeonatos onde jogam.':'Conheço bem esta liga e os jogadores desta divisão.',local?1:-1],
      ['Ideias','Tenho um projeto claro, pensado para '+(nt?'esta seleção':'este clube')+'.',1],
      ['Vontade','Pela vontade de vencer. Vou dar tudo por esta camisola.',P.exper?-1:0]]];
  }
  if(topic==='cal'){const own=club(state.team);
    return ['cal','Vice-presidente','«Como vai conciliar a seleção com o '+own+'?»',[
      ['Planeamento','Com planeamento: os jogos da seleção têm datas próprias.',2],
      ['Adjuntos','Terei um adjunto de confiança em cada lado.',1],
      ['Seleção primeiro','Nas provas, a seleção está primeiro.',1],
      ['Clube primeiro','O clube paga-me o salário. A seleção vem depois.',-2]]];}
  if(topic==='exp'){
    if(iv32Games()<30)return ['exp','Presidente',nt?'«Nunca orientou uma seleção nem tem muitos jogos como treinador. Porque devemos arriscar?»':'«Ainda tem poucos jogos como treinador principal. Porque devemos arriscar?»',[
      ['Preparação','Preparei-me durante anos: conheço o jogo e tenho ideias claras.',1],
      ['Equipa técnica','Vou ter ao meu lado uma equipa técnica com experiência.',P.exper?1:0],
      ['Os jovens','Sou próximo da geração dos jogadores: vou entendê-los bem.',P.jov?1:0],
      ['Avaliem-me','Avaliem-me pelos resultados ao fim de dez jogos.',P.exper?-1:0]]];
    const tit=(uc?.trophies?.length??0)>0;
    return ['exp','Presidente','«Que experiência traz para '+(nt?'esta seleção':'este clube')+'?»',[
      ['Títulos','Já ganhei e sei o que é preciso para ganhar.',tit?2:-1],
      ['Jogos','Muitos jogos em bancos difíceis. Nada me assusta.',1],
      ['Formação','Já lancei vários jovens na equipa principal.',P.jov?2:0],
      ['Gestão',nt?'Sei gerir um grupo em poucos dias de trabalho.':'Sei trabalhar com orçamentos curtos e tirar o máximo do plantel.',nt?1:m({rico:-1,medio:1,pobre:2},P.din)]]];
  }
  if(topic==='sai'){
    const u=unemp();
    if(!u&&state.team!=null)return ['sai','Presidente','«Porque quer deixar o '+club(state.team)+'?»',[
      ['Ambição','É um passo em frente na minha carreira.',1],
      ['Projeto','O vosso projeto é mais forte e mais ambicioso.',1],
      ['Sem comentários','Prefiro não falar do meu clube. Estou concentrado neste.',0],
      ['Críticas','Lá não me davam condições para trabalhar.',-2]]];
    const old=u?.old!=null?club(u.old):'o seu último clube';
    return ['sai','Presidente','«Porque saiu do '+old+'?»',[
      ['Assumo','Os resultados não apareceram e eu assumo a minha parte.',1],
      ['Condições','Não tive condições para trabalhar como queria.',-1],
      ['Página virada','É uma página virada. Aprendi muito com isso.',1],
      ['A direção','A direção não teve paciência com o projeto.',-2]]];
  }
  return null;
}
function iv32Pick(it){
  const h=iv32Hash(it.key+state.today),uc=userCoach();
  const pool=it.k==='nt'?['cer','bal']:['jov','ref','bal','cer'];
  const a=pool[h%pool.length],b=pool.filter(x=>x!==a)[(h>>4)%(pool.length-1)];
  const last=it.k==='nt'?(!unemp()&&state.team!=null?'cal':'exp'):(((uc?.moves?.length??0)>1||!unemp())&&iv32Games()>=1?(h>>8)%2?'sai':'exp':'exp');
  return it.k==='nt'?['obj','jov','jogo',a,last]:['obj','jogo',a,b,last];
}
// ---- sala com a identidade de quem entrevista ----
function iv32Hex(c,a){const n=parseInt(String(c||'#2b3a4f').replace('#','').padEnd(6,'0').slice(0,6),16);return 'rgba('+(n>>16)+','+((n>>8)&255)+','+(n&255)+','+a+')';}
function iv32Ident(it){
  if(it.k==='nt'){
    const c=it.t,e=state.nt20?.m?.[c],T=NT20_T[nt20Tier(c)];
    return {crest:'<span class="iv32-flag">'+flagIcon(c)+'</span>',kit:NT607_IMG?.[c]?'<img src="'+NT607_IMG[c]+'" alt="">':'',name:c.toUpperCase(),sub:'Seleção nacional',cap:'Objetivo: '+T.goal,col:(NT607_COL[c]??['#2b3a4f'])[0],who:'Presidente da federação, vice-presidente e diretor técnico',fed:nt21Fed(c)};
  }
  const t=it.t,info=realDb.info[owningClub(t)]??[],ar=clubArenas.get(t)??clubArenas.get(owningClub(t));
  const src=crestFor(t);
  return {crest:src?'<img src="'+src+'" alt="">':'<b class="iv32-ini">'+esc(club(t).split(/\s+/).map(w=>w[0]).join('').slice(0,3))+'</b>',kit:lvKitImg(t),name:club(t).toUpperCase(),
    sub:info[3]?'Desde '+info[3]:esc(countries[clubs[t].country]??''),
    cap:ar?.name?ar.name+(ar.capacity?' · '+Number(ar.capacity).toLocaleString('pt-PT')+' lugares':''):'',col:crestTint(t)?.club??'#2b3a4f',who:'Presidente, vice-presidente e diretor desportivo'};
}
function iv32Room(it){
  const I=iv32Ident(it),px=(x,y,w,h)=>'left:'+(x/16.72)+'%;top:'+(y/9.41)+'%;width:'+(w/16.72)+'%;height:'+(h/9.41)+'%';
  const long=I.name.length>16;let nm=esc(I.name);
  if(long){const w=I.name.split(' '),h=Math.ceil(w.length/2);nm=esc(w.slice(0,h).join(' '))+'<br>'+esc(w.slice(h).join(' '));}
  return '<div class="iv32-room">'+
    '<img class="bg" src="'+IV32_SALA+'" alt="">'+
    '<div class="o mat" style="'+px(672,128,233,240)+'">'+I.crest+'</div>'+
    (I.kit?'<div class="o mat kit" style="'+px(1023,130,154,134)+'">'+I.kit+'</div>':'')+
    '<div class="o nmb" style="'+px(700,418,312,400)+'"><div><div class="letters" style="font-size:'+(long?1.75:3.2)+'cqw;letter-spacing:'+(long?.12:.35)+'cqw">'+nm+'</div><div class="subl">'+esc(I.sub)+'</div></div></div>'+
    (I.cap?'<div class="o cap" style="'+px(110,272,190,22)+'">'+esc(I.cap)+'</div>':'')+
    '<div class="tint" style="background:radial-gradient(ellipse 22% 30% at 36% 0%,'+iv32Hex(I.col,.95)+',transparent),radial-gradient(ellipse 18% 26% at 60% 2%,'+iv32Hex(I.col,.9)+',transparent),radial-gradient(ellipse 18% 26% at 79% 4%,'+iv32Hex(I.col,.9)+',transparent)"></div>'+
    '<div class="tint2" style="background:'+esc(I.col)+'"></div>'+
    '<div class="bar"><div><b>Entrevista · '+esc(iv32Name(it))+'</b><small>'+esc(I.who)+'</small></div></div></div>';
}
// ---- janela ----
function iv32Close(){document.getElementById('iv32Ov')?.remove();IV32.open=null;IV32.neg=null;IV32.msg='';try{render();}catch{}}
function iv32Show(id,view){
  const it=iv32ById(id);if(!it)return;
  IV32.open=id;IV32.view=view||(it.st==='offer'?'off':it.st==='wait'?'end':'q');
  let ov=document.getElementById('iv32Ov');
  if(!ov){ov=document.createElement('div');ov.id='iv32Ov';ov.className='iv32-ov';document.body.appendChild(ov);}
  ov.innerHTML='<div class="iv32-box" role="dialog" aria-label="Entrevista">'+iv32Room(it)+'<div class="iv32-panel">'+iv32Panel(it)+'</div><button class="iv32-x" data-iv32="close" aria-label="Fechar">×</button></div>';
}
function iv32React(sc,who){
  return sc>=2?who+' acena com a cabeça e toma nota: é isto que querem ouvir.':sc===1?who+' concorda.':sc===0?who+' não mostra reação e passa à pergunta seguinte.':sc===-1?who+' franze a testa.':who+' troca um olhar com os outros: a resposta não caiu bem.';
}
function iv32Panel(it){
  const v=IV32.view;
  if(v==='q'){
    const i=it.a.length,Q=iv32Q(it,it.q[i]);
    const dots='<span class="iv32-dots">'+it.q.map((x,j)=>'<i class="'+(j<i?'done':j===i?'on':'')+'"></i>').join('')+'</span>';
    let prev='';
    if(i>0){const PQ=iv32Q(it,it.q[i-1]),ans=PQ[3][it.a[i-1]];prev='<p class="iv32-prev">«'+esc(ans[1])+'» — '+esc(iv32React(it.s[i-1],PQ[1]))+'</p>';}
    return '<div class="iv32-qh"><span class="fx-kicker">'+esc(Q[1])+' · pergunta '+(i+1)+' de '+it.q.length+'</span>'+dots+'</div><h3 class="iv32-qt">'+esc(Q[2])+'</h3>'+
      '<div class="iv32-ans">'+Q[3].map((a,j)=>'<button data-iv32="ans:'+j+'"><b>'+esc(a[0])+'</b><span>'+esc(a[1])+'</span></button>').join('')+'</div>'+prev;
  }
  if(v==='end'){
    const last=it.a.length?(()=>{const PQ=iv32Q(it,it.q.at(-1)),ans=PQ[3][it.a.at(-1)];return '<p class="iv32-prev">«'+esc(ans[1])+'» — '+esc(iv32React(it.s.at(-1),PQ[1]))+'</p>';})():'';
    return '<h3 class="iv32-qt">Obrigado pela sua presença.</h3><p>'+esc(iv32Who(it).replace(/^./,c=>c.toUpperCase()))+' vai pensar e dá uma resposta até '+shortDate(it.dec)+', por mensagem na Caixa de correio.</p>'+last+
      '<div class="iv32-foot"><button class="primary" data-iv32="close">Sair da sala</button></div>';
  }
  if(v==='off'||v==='neg'){
    const o=it.off,club_=it.k==='club';
    const rows=[['Salário',cash(o.w)+' / mês'+(club_?'':' (pago pela federação)')],['Contrato',club_?(o.y===1?'1 época':o.y+' épocas')+' · até 30/06/'+(state.year+o.y):'até ao '+nt20TargetLabel(state.nt20.m[it.t]?.t)],
      ['Objetivo',o.goal],club_?['Prémios por títulos',IV32_B[o.b]]:null].filter(Boolean);
    const tab='<div class="iv32-off">'+rows.map(([a,b])=>'<div><small>'+esc(a)+'</small><b>'+esc(b)+'</b></div>').join('')+'</div>';
    const note=IV32.msg?'<p class="iv32-msg">'+esc(IV32.msg)+'</p>':'';
    if(v==='off')return '<h3 class="iv32-qt">'+(o.fin?'Última proposta '+(club_?jrDo(it.t):'da federação'):'Proposta '+(club_?jrDo(it.t):'da '+nt21Fed(it.t)))+'</h3>'+tab+note+
      '<p class="muted">Válida até '+shortDate(it.exp)+'.</p><div class="iv32-foot"><button data-iv32="no">Recusar</button>'+(o.fin||o.gone?'':'<button data-iv32="neg">Pedir mais…</button>')+'<button class="primary" data-iv32="sign">Aceitar e assinar</button></div>';
    const N=IV32.neg;
    return '<h3 class="iv32-qt">Pedir mais</h3>'+tab+'<div class="iv32-neg"><label>Salário por mês<input type="number" min="0" step="50" data-iv32f="w" value="'+N.w+'"></label>'+
      (club_?'<label>Contrato<select data-iv32f="y">'+[1,2,3].map(y=>'<option value="'+y+'"'+(N.y===y?' selected':'')+'>'+(y===1?'1 época':y+' épocas')+'</option>').join('')+'</select></label>'+
        '<label>Prémios por títulos<select data-iv32f="b">'+Object.entries(IV32_B).map(([k,l])=>'<option value="'+k+'"'+(String(N.b)===k?' selected':'')+'>'+l+'</option>').join('')+'</select></label>':'')+'</div>'+
      '<p class="muted">'+(club_?'A direção':'A federação')+' tem um limite que não diz. Dentro dele aceita; um pouco acima faz uma última proposta; muito acima retira-se.</p>'+
      '<div class="iv32-foot"><button data-iv32="back">Voltar</button><button class="primary" data-iv32="ask">Enviar pedido</button></div>';
  }
  return '';
}
const IV32_B={'1':'Normais','1.25':'+25%','1.5':'+50%'};
// ---- começar uma entrevista ----
function iv32Start(k,t,src){
  const key=(k==='club'?'c:':'n:')+t;
  let it=iv32Act(key);
  if(!it){const S=iv32S();it={id:++S.n,key,k,t,src,st:'inv',day:state.today,q:[],a:[],s:[]};it.q=iv32Pick(it);S.L.push(it);}
  if(it.st==='inv')it.st='room';
  iv32Show(it.id);
}
function iv32Answer(it,j){
  const Q=iv32Q(it,it.q[it.a.length]);if(!Q)return;
  it.a.push(j);it.s.push(Q[3][j][2]);
  if(it.a.length>=it.q.length){
    it.st='wait';it.dec=state.today+(1+iv32Hash(it.key+it.day)%2)*DAY;iv32Keep(it,it.dec+10*DAY);
    try{save();}catch{}
    IV32.view='end';
  }
  iv32Show(it.id,IV32.view==='end'?'end':'q');
}
// ---- decisão ----
const IV32_WHY={obj:['«Queríamos outra ambição para esta época, e a sua ideia de objetivo não era a nossa.»'],jogo:['«A forma de jogar que propôs não encaixa no que queremos para a equipa.»'],
  jov:['«A formação é uma prioridade e não sentimos que fosse uma prioridade sua.»','«Queríamos alguém mais virado para os resultados imediatos.»'],ref:['«O que pediu para o plantel não encaixa nas contas do clube.»'],
  bal:['«Não ficámos convencidos com a forma como lida com o balneário.»'],cer:['«Não nos convenceu de que era o treinador certo para nós.»'],cal:['«Precisamos de alguém que dê à seleção o tempo que ela merece.»'],
  exp:['«Preferimos um treinador com mais experiência.»'],sai:['«Não gostámos da forma como falou do seu antigo clube.»']};
function iv32Decide(it){
  const uc=userCoach(),rep=uc?.rep??0,s=it.s.reduce((a,b)=>a+b,0);
  let need,inv=it.src!=='app';
  if(it.k==='club')need=cvTarget(it.t)-15;else need=nt21Need(it.t);
  const base=.47+.22*Math.max(-1,Math.min(1,(rep-need)/25));
  const p=Math.max(.06,Math.min(.95,base+(inv?.14:0)+.055*s));
  const r=(iv32Hash(it.key+it.dec+'d')%1000)/1000;
  const nm=iv32Name(it),nt=it.k==='nt';
  if(r<p){
    let w0;
    if(nt)w0=NT20_T[nt20Tier(it.t)].wage;
    else{w0=coachWage(it.t);if(!unemp()&&uc?.wage)w0=Math.max(w0,Math.round(uc.wage*1.1/50)*50);}
    const y0=!nt&&s>=6?2:1;
    const goal=nt?NT20_T[nt20Tier(it.t)].goal:({titulo:'Lutar pelo título',subir:'Lugares de subida',meio:'Meio da tabela para cima',manter:'Garantir a manutenção'}[iv32Prof(it).amb]);
    const max=1+Math.max(.04,Math.min(.45,.1+.03*s+(rep-need)/150));
    it.off={w:w0,y:y0,b:'1',w0,y0,goal,max,fin:false};
    it.st='offer';it.exp=state.today+7*DAY;iv32Keep(it,it.exp+DAY);
    const good=[...it.s.keys()].sort((a,b)=>it.s[b]-it.s[a])[0],gq=iv32Q(it,it.q[good]);
    const quote=s>=6?'«Mostrou ideias claras: '+gq[3][it.a[good]][1].replace(/\.$/,'').replace(/^./,c=>c.toLowerCase())+'. É o que queremos.»':'«Gostámos da conversa e acreditamos no seu trabalho.»';
    pushNews({kind:nt?'nt91':'board',mine:true,team:nt?state.team:it.t,iv32o:it.id,subj:(nt?'A '+nt21Fed(it.t)+' quer-te como selecionador':(jrO(it.t).replace(/^./,c=>c.toUpperCase())+' quer-te como treinador')),
      text:(nt?'A federação':'A direção')+' gostou da entrevista: '+quote+' A proposta fica de pé até '+shortDate(it.exp)+'.'});
    it.nid=state.newsSeq;
    return;
  }
  // recusa: o motivo é a pior resposta (ou a reputação, se correu tudo bem)
  const worst=[...it.s.keys()].sort((a,b)=>it.s[a]-it.s[b])[0];
  let why;
  if(it.s[worst]>=0)why='«Gostámos da entrevista, mas escolhemos um treinador com mais currículo.»';
  else{const t=it.q[worst],L=IV32_WHY[t]??IV32_WHY.cer;why=t==='jov'?L[iv32Prof(it).jov?0:1]:L[0];}
  it.st='no';it.why=why;
  iv32Drop(it);
  pushNews({kind:nt?'nt91':'board',mine:true,team:nt?state.team:it.t,subj:nt?'A '+nt21Fed(it.t)+' escolheu outro selecionador':(jrO(it.t).replace(/^./,c=>c.toUpperCase())+' escolheu outro treinador'),
    text:'Depois das entrevistas, '+(nt?'a federação':'a direção')+' decidiu não avançar contigo. Explicaram-te porquê: '+why+' '+(nt?'Esta seleção':'Esta vaga')+' fecha para ti. Podes candidatar-te às outras no Centro de emprego.'});
}
// tirar o convite de baixo (recusa ou proposta recusada/expirada)
function iv32Drop(it){
  try{
    if(it.k==='club'){
      const u=unemp();
      if(u){u.offers=(u.offers??[]).filter(o=>o.team!==it.t);(u.refused??=[]).push(it.t);}
      else state.coachJobOffers=(state.coachJobOffers??[]).filter(o=>o.team!==it.t);
      const v=cvOf(it.t);if(v){v.applied=false;v.userAsked=true;v.waitUser=0;v.decide=Math.max(v.decide,state.today+DAY);}
    }else{
      const S=state.nt21;if(S){if(S.inv&&S.inv.c===it.t)S.inv=null;S.ref[it.t]=state.year;}
    }
  }catch(e){console.error(e);}
}
// ---- negociação ----
function iv32Cost(it,w,y,b){const o=it.off;return w/o.w0+(it.k==='club'?(y-o.y0)*.06+(Number(b)-1)*.4:0);}
function iv32Ask(it){
  const ov=document.getElementById('iv32Ov'),g=k=>ov?.querySelector('[data-iv32f="'+k+'"]')?.value;
  const o=it.off,w=Math.max(0,Math.round(Number(g('w'))/50)*50||o.w),y=it.k==='club'?Number(g('y'))||o.y:o.y,b=it.k==='club'?String(g('b')??o.b):o.b;
  const c=iv32Cost(it,w,y,b),who=it.k==='club'?'A direção':'A federação';
  if(c<=o.max){Object.assign(o,{w,y,b,fin:true});IV32.msg=who+' aceitou o teu pedido.';}
  else if(c<=o.max*1.3&&!o.fin){
    // última proposta: o máximo, a começar pelo salário
    let nw=w,ny=y,nb=b;
    while(iv32Cost(it,nw,ny,nb)>o.max&&nb!=='1')nb=nb==='1.5'?'1.25':'1';
    while(iv32Cost(it,nw,ny,nb)>o.max&&ny>o.y0)ny--;
    if(iv32Cost(it,nw,ny,nb)>o.max)nw=Math.floor(o.w0*(o.max-(iv32Cost(it,0,ny,nb)))/50)*50;
    Object.assign(o,{w:Math.max(o.w,nw),y:ny,b:nb,fin:true});IV32.msg=who+' não chega ao que pediste e fez uma última proposta.';
  }else{
    it.st='gone';o.gone=true;iv32Drop(it);IV32.msg='';
    const n=(state.dailyNews??[]).find(x=>x.id===it.nid);if(n)n.iv32res=who+' achou o pedido exagerado e retirou a proposta.';
    try{save();}catch{}
    document.querySelector('#iv32Ov .iv32-panel').innerHTML='<h3 class="iv32-qt">Proposta retirada</h3><p>'+esc(who)+' achou o teu pedido exagerado e retirou a proposta. '+(it.k==='club'?'Esta vaga':'Esta seleção')+' fecha para ti.</p><div class="iv32-foot"><button class="primary" data-iv32="close">Sair</button></div>';
    return;
  }
  IV32.neg=null;try{save();}catch{}iv32Show(it.id,'off');
}
// ---- assinar: o caminho de sempre e depois os termos ----
function iv32Sign(it){
  if(!iv32Live(it)){IV32.msg='O convite já não está de pé.';return iv32Show(it.id,'off');}
  const o=it.off,uc=userCoach();
  document.getElementById('iv32Ov')?.remove();IV32.open=null;
  it.st='done';
  const n=(state.dailyNews??[]).find(x=>x.id===it.nid);if(n)n.iv32res='Assinaste.';
  try{
    if(it.k==='club'){
      const u=unemp(),b=document.createElement('button');b.hidden=true;b.setAttribute(u?'data-ue-accept':'data-cv-accept',String(it.t));
      document.body.appendChild(b);IV32.pass=true;try{b.click();}finally{IV32.pass=false;b.remove();}
      if(uc&&uc.team===it.t){uc.wage=o.w;uc.contractEnd=state.year+o.y-1;uc.k32end=uc.contractEnd;uc.k32=Number(o.b);uc.k32t=it.t;}
      commit('Assinaste pelo '+club(it.t)+': '+cash(o.w)+' por mês, '+(o.y===1?'1 época':o.y+' épocas')+'.');
    }else{
      const S=state.nt21,c=it.t;
      if(it.src!=='app'&&S?.inv&&S.inv.c===c){
        const b=document.createElement('button');b.hidden=true;b.setAttribute('data-nt21-acc',c);document.body.appendChild(b);
        IV32.pass=true;try{b.click();}finally{IV32.pass=false;b.remove();}
      }else{
        if(state.nt20.m[c])delete state.nt20.m[c].int;nt21Take(c,'cand');NT21V.sub='call';
      }
      if(uc&&uc.nt===c)uc.ntWage=o.w;
      commit('És o novo selecionador '+nt91De(c)+': '+cash(o.w)+' por mês.');
    }
  }catch(e){console.error(e);}
}
// prémios por títulos e contrato de várias épocas
ct25Terms=(prev=>function(c){const r=prev(c);try{const m=Number(c?.k32)||1;if(m!==1&&c?.k32t===c?.team){r.camp=ct25R5(r.camp*m);r.taca=ct25R5(r.taca*m);r.sup=ct25R5(r.sup*m);}}catch{}return r;})(ct25Terms);
advanceSeason=(prev=>function(...a){
  const uc=state?.coaches?userCoach():null,keep=uc&&uc.k32end!=null&&uc.k32t===uc.team?uc.k32end:null;
  const r=prev(...a);
  try{const u2=userCoach();if(keep!=null&&u2&&u2.team===u2.k32t&&keep>(u2.contractEnd??0))u2.contractEnd=keep;}catch(e){console.error(e);}
  return r;
})(advanceSeason);
// ---- todos os dias ----
moodDay=(prev=>function(day){
  prev(day);
  try{
    for(const it of iv32S().L){
      if(!['inv','room','wait','offer'].includes(it.st))continue;
      if(it.st==='wait'&&day>=it.dec){iv32Keep(it,day+9*DAY);if(iv32Live(it))iv32Decide(it);else it.st='gone';continue;}
      if(!iv32Live(it)){it.st='gone';continue;}
      if(it.st==='offer'&&day>it.exp){it.st='gone';iv32Drop(it);const n=(state.dailyNews??[]).find(x=>x.id===it.nid);if(n)n.iv32res='Não respondeste e a proposta caducou.';}
    }
    const S=iv32S();if(S.L.length>40)S.L=S.L.filter(x=>['inv','room','wait','offer'].includes(x.st)||x.day>day-400*DAY);
  }catch(e){console.error(e);}
})(moodDay);
// ---- mensagens: convites reescritos e proposta ----
pushNews=(prev=>function(item){
  try{
    const t=item?.text??'';let m;
    if(item&&!item.iv32inv&&(m=t.match(/^Convite: o (.+?) \((.*?)\) (quer contratar-te como treinador|procura treinador e escolheu-te)\. Responde até (.+?)\.$/))&&clubs[item.team]){
      item.subj=jrO(item.team).replace(/^./,c=>c.toUpperCase())+' convida-te para uma entrevista';
      item.text=jrO(item.team).replace(/^./,c=>c.toUpperCase())+' ('+m[2]+') '+(m[3].startsWith('procura')?'procura treinador e':'')+' quer conhecer-te: antes de qualquer proposta, a direção quer entrevistar-te. Responde até '+m[4]+'.';
      item.text=item.text.replace('  ',' ');item.iv32inv=item.team;
    }else if(item&&!item.iv32inv&&(m=t.match(/^O (.+?) pediu autorização à tua direção para falar contigo: querem-te como treinador\. Responde até (.+?) \(Gabinete\)\.$/))&&clubs[item.team]){
      item.subj=jrO(item.team).replace(/^./,c=>c.toUpperCase())+' convida-te para uma entrevista';
      item.text=jrO(item.team).replace(/^./,c=>c.toUpperCase())+' pediu autorização à tua direção para falar contigo e quer entrevistar-te antes de fazer uma proposta. Responde até '+m[2]+'. A direção '+jrDo(state.team)+' vai saber.';
      item.iv32inv=item.team;
    }else if(item?.nt21inv&&item.text){item.subj=item.nt21inv+' convida-te para uma entrevista';item.text=item.text.replace('vê no teu trabalho o perfil certo para o próximo ciclo.','vê no teu trabalho o perfil certo para o próximo ciclo e quer entrevistar-te.');}
  }catch(e){console.error(e);}
  return prev(item);
})(pushNews);
ibCard=(prev=>function(n){
  let h=prev(n);
  try{
    if(n?.iv32inv!=null&&clubs[n.iv32inv]){
      const t=n.iv32inv,it=iv32Act('c:'+t),o=iv32ClubOffer(t);
      if(it&&it.st==='wait')h+='<p class="pb-done">Entrevista feita. A direção decide até '+shortDate(it.dec)+'.</p>';
      else if(it&&it.st==='offer')h+='<div class="pb-foot"><button class="primary" data-iv32="open:'+it.id+'">Ver a proposta ›</button></div>';
      else if(o){const a=unemp()?'ue':'cv';h+='<div class="pb-foot"><button data-'+a+'-refuse="'+t+'">Recusar</button><button class="primary" data-'+a+'-accept="'+t+'">Aceitar a entrevista</button></div>';}
      else{const x=iv32S().L.filter(y=>y.key==='c:'+t).at(-1);h+='<p class="pb-done">'+esc(x?.st==='done'?'Assinaste.':x?.st==='no'?'Escolheram outro treinador.':'O convite já não está de pé.')+'</p>';}
    }
    if(n?.iv32o){
      const it=iv32ById(n.iv32o);
      if(it&&it.st==='offer'&&state.today<=it.exp){const o=it.off;
        h+='<div class="iv32-off sm"><div><small>Salário</small><b>'+cash(o.w)+' / mês</b></div><div><small>Contrato</small><b>'+(it.k==='club'?(o.y===1?'1 época':o.y+' épocas'):'até ao '+esc(nt20TargetLabel(state.nt20.m[it.t]?.t)))+'</b></div><div><small>Objetivo</small><b>'+esc(o.goal)+'</b></div></div>'+
          '<div class="pb-foot"><button class="primary" data-iv32="open:'+it.id+'">Ver a proposta ›</button></div>';}
      else h+='<p class="pb-done">'+esc(n.iv32res??(it?.st==='done'?'Assinaste.':'A proposta já não está de pé.'))+'</p>';
    }
  }catch(e){console.error(e);}
  return h;
})(ibCard);
// ---- depois de desenhar: os «Aceitar» passam a «Aceitar a entrevista» ----
function iv32Dom(){
  const root=document.getElementById('app');if(!root||!state)return;
  const fix=(b,k,t)=>{
    const it=iv32Act((k==='club'?'c:':'n:')+t);
    for(const a of ['data-ue-accept','data-cv-accept','data-nt21-acc','data-nt21'])b.removeAttribute(a);
    if(it&&it.st==='wait'){b.disabled=true;b.textContent='Decisão até '+shortDate(it.dec);b.classList.remove('primary');return;}
    if(it&&it.st==='offer'){b.setAttribute('data-iv32','open:'+it.id);b.textContent='Ver a proposta ›';return;}
    b.setAttribute('data-iv32',(k==='club'?'club:':'nt:')+t);
    b.textContent=it&&it.st==='room'?'Continuar a entrevista':(b.textContent.includes('Candidatar')?'Candidatar-me (entrevista)':'Aceitar a entrevista');
  };
  root.querySelectorAll('[data-ue-accept],[data-cv-accept]').forEach(b=>fix(b,'club',b.getAttribute('data-ue-accept')??b.getAttribute('data-cv-accept')));
  root.querySelectorAll('[data-nt21-acc]').forEach(b=>fix(b,'nt',b.getAttribute('data-nt21-acc')));
  root.querySelectorAll('.cv-panel .tr-how').forEach(p=>{if(!p.dataset.iv32){p.dataset.iv32=1;p.textContent='Aceitar a entrevista: a direção '+jrDo(state.team)+' vai saber. Só mudas de clube se depois assinares a proposta (o '+club(state.team)+' recebe uma indemnização).';}});
  root.querySelectorAll('[data-nt21^="apply:"]').forEach(b=>{const c=b.getAttribute('data-nt21').slice(6);fix(b,'nt',c);if(!b.disabled&&!iv32Act('n:'+c))b.setAttribute('data-iv32-app','1');});
}
renderView=(prev=>function(){prev();try{iv32Dom();}catch(e){console.error(e);}})(renderView);
// ---- cliques ----
window.addEventListener('click',e=>{
  if(!state||IV32.pass)return;
  const t=e.target.closest?.('[data-iv32]');
  if(!t){if(e.target?.id==='iv32Ov'){e.preventDefault();e.stopImmediatePropagation();iv32Close();}return;}
  if(t.disabled)return;
  e.preventDefault();e.stopImmediatePropagation();
  const v=t.getAttribute('data-iv32');
  if(v==='close')return iv32Close();
  if(v.startsWith('club:'))return iv32Start('club',Number(v.slice(5)),unemp()?'ue':'cv');
  if(v.startsWith('nt:')){const c=v.slice(3);return iv32Start('nt',c,t.hasAttribute('data-iv32-app')?'app':(iv32Act('n:'+c)?.src??'inv'));}
  if(v.startsWith('open:'))return iv32Show(Number(v.slice(5)));
  const it=iv32ById(IV32.open);if(!it)return iv32Close();
  if(v.startsWith('ans:'))return iv32Answer(it,Number(v.slice(4)));
  if(v==='neg'){IV32.neg={w:it.off.w,y:it.off.y,b:it.off.b};IV32.msg='';return iv32Show(it.id,'neg');}
  if(v==='back'){IV32.neg=null;return iv32Show(it.id,'off');}
  if(v==='ask')return iv32Ask(it);
  if(v==='sign')return iv32Sign(it);
  if(v==='no'){it.st='gone';iv32Drop(it);const n=(state.dailyNews??[]).find(x=>x.id===it.nid);if(n)n.iv32res='Recusaste a proposta.';document.getElementById('iv32Ov')?.remove();IV32.open=null;
    commit('Recusaste a proposta '+(it.k==='club'?jrDo(it.t):'da '+nt21Fed(it.t))+'.');}
},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.getElementById('iv32Ov')){e.preventDefault();e.stopImmediatePropagation();iv32Close();}},true);
"""

CSS = r"""
.iv32-ov{position:fixed;inset:0;z-index:9000;background:#04070dd9;display:flex;align-items:center;justify-content:center;padding:14px}
.iv32-box{position:relative;width:min(1180px,96vw,calc((100vh - 290px) * 1.777));min-width:760px;background:#0f1522;border:1px solid #ffffff22;border-radius:14px;overflow:hidden;box-shadow:0 20px 60px #000a}
.iv32-x{position:absolute;top:8px;right:10px;z-index:3;width:34px;height:34px;border-radius:50%;border:1px solid #ffffff44;background:#0009;color:#fff;font-size:1.3rem;cursor:pointer}
.iv32-room{position:relative;width:100%;aspect-ratio:1672/941;overflow:hidden;container-type:inline-size;background:#222}
.iv32-room>img.bg{position:absolute;inset:0;width:100%;height:100%;display:block}
.iv32-room .o{position:absolute}
.iv32-room .mat{background:#ece5d6;display:flex;align-items:center;justify-content:center;box-shadow:inset 0 0 1.2cqw #0000002e}
.iv32-room .mat img,.iv32-room .mat svg{max-width:82%;max-height:84%;object-fit:contain;filter:drop-shadow(0 .3cqw .4cqw #0005)}
.iv32-room .mat .iv32-flag{display:flex;width:80%;height:60%}.iv32-room .mat .iv32-flag *{width:100%!important;height:100%!important}
.iv32-room .iv32-ini{font-size:5cqw;color:#3a2808;letter-spacing:.2cqw}
.iv32-room .nmb{display:flex;flex-direction:column;align-items:center;gap:1.1cqw}
.iv32-room .letters{text-align:center;font-weight:800;line-height:1.05;background:linear-gradient(180deg,#f6e3a2 0%,#c99a3e 45%,#8a6420 55%,#e9c778 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(.12cqw .18cqw .1cqw #00000066)}
.iv32-room .subl{text-align:center;font-weight:700;color:#6a5a45;letter-spacing:.3cqw;text-transform:uppercase;font-size:1cqw;margin-top:.5cqw}
.iv32-room .cap{background:linear-gradient(135deg,#e9cf8a,#b88a3a);color:#2a1c04;font-weight:800;font-size:.72cqw;text-align:center;border-radius:.25cqw;padding:.25cqw .4cqw;box-shadow:0 .2cqw .4cqw #0005;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.iv32-room .tint{position:absolute;inset:0;pointer-events:none;mix-blend-mode:soft-light;opacity:.55}
.iv32-room .tint2{position:absolute;inset:0;pointer-events:none;mix-blend-mode:color;opacity:.1}
.iv32-room .bar{position:absolute;left:0;right:0;bottom:0;padding:1.2cqw 1.6cqw;background:linear-gradient(transparent,#000d)}
.iv32-room .bar b{display:block;font-size:1.35cqw;color:#fff;text-shadow:0 2px 6px #000}.iv32-room .bar small{color:#e3e7ee;font-size:.95cqw}
.iv32-panel{padding:14px 18px 16px}
.iv32-qh{display:flex;justify-content:space-between;align-items:center;gap:10px}
.iv32-dots{display:flex;gap:6px}.iv32-dots i{width:22px;height:6px;border-radius:3px;background:#ffffff26}.iv32-dots i.done{background:#ffd56e88}.iv32-dots i.on{background:#ffd56e}
.iv32-qt{margin:6px 0 10px;font-size:1.25rem;color:#fff}
.iv32-ans{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.iv32-ans button{display:flex;flex-direction:column;gap:4px;text-align:left;padding:10px 12px;border-radius:10px;background:#18202f;border:1px solid #ffffff22;color:#e8ecf3;font:inherit;cursor:pointer}
.iv32-ans button:hover,.iv32-ans button:focus-visible{border-color:#ffd56e;background:#1f2a3d}
.iv32-ans b{color:#ffd56e;text-transform:uppercase;font-size:.8rem;letter-spacing:.05em}.iv32-ans span{font-size:.95rem;line-height:1.35}
.iv32-prev{margin:10px 0 0;color:#c3cad8;font-style:italic}
.iv32-msg{margin:8px 0 0;color:#ffd56e;font-weight:700}
.iv32-foot{display:flex;justify-content:flex-end;gap:8px;margin-top:12px}
.iv32-off{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.iv32-off>div{background:#18202f;border:1px solid #ffffff1c;border-radius:10px;padding:8px 12px;display:flex;flex-direction:column;gap:2px}
.iv32-off small{color:#aab3c5;text-transform:uppercase;font-size:.72rem;letter-spacing:.05em}.iv32-off b{color:#fff}
.iv32-off.sm{margin:10px 0 0;grid-template-columns:repeat(3,1fr)}
.iv32-neg{display:flex;gap:14px;margin-top:12px;flex-wrap:wrap}
.iv32-neg label{display:flex;flex-direction:column;gap:4px;color:#c3cad8;font-size:.85rem}
.iv32-neg input,.iv32-neg select{background:#18202f;color:#fff;border:1px solid #ffffff33;border-radius:8px;padding:6px 8px;font:inherit;min-width:150px}
"""

once("\n// ===== V3.1 · Menu lateral", JS.replace("__SALA__", sala) + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
