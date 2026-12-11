"""V6.50 · Conferências de imprensa com sentido (prévia aprovada `versoes/previa_conferencias.html`, «1A, 2A e 3A»;
ideias do CM4 lido no REA: textos da imprensa escolhidos pela expectativa, pela zona da tabela, pela altura da época,
pela série de resultados, pelo dérbi, sempre com a prova e a fase; órgãos de comunicação com nome; imagens do FM24):
- antes de cada conferência o jogo monta a «ficha do momento»: prova e fase (jornada N de M, ronda da taça, jogo único
  ou 1.ª/2.ª mão, série do play-off, fase de grupos, final), altura da época (antes do 1.º jogo oficial, início, meio,
  reta final), situação (lugar, pontos, distância ao líder e à descida, série, último jogo), adversário (divisão, lugar,
  rival, detentor, último jogo entre os dois) e o objetivo da direção (V6.47);
- cada pergunta tem condições escritas no próprio ficheiro (`base/interacoes/*.txt`, «[liga,fim,lider @titulo] …»):
  só aparece quando faz sentido e com os dados no texto; perguntas novas por situação em
  `imprensa_tema_antes.txt`, `imprensa_tema_depois.txt`, `imprensa_tema_apresentacao.txt` e `imprensa_selecao.txt`;
  as perguntas gerais foram revistas uma a uma (marcadas com as condições; as que não faziam sentido ficam «nunca»);
- a 1.ª pergunta (o tema principal) é sempre da situação; as outras misturam situação e perguntas gerais (2A);
  3 perguntas antes e depois do jogo, 5 na apresentação (3A);
- depois do jogo o tema principal vem do que aconteceu (título, final perdida, passou, eliminado, série, liderança
  ganha/perdida, descida, goleada, reviravolta…);
- apresentação: sabe se é pré-época ou época a decorrer, subidas/descidas, provas, títulos que defende, objetivo e
  antecessor;
- jornalistas com nomes inventados de órgãos de comunicação reais de cada país (1A);
- conferência de antevisão dos jogos da tua seleção (Mundial, Europeu…), na véspera ou no dia, na sala da seleção;
- o resumo passa a artigo da assessoria de imprensa ao jeito do FM: título pela resposta ao tema principal, texto com
  o jogo, a fase, os órgãos e as perguntas e respostas, e um quadro com Jogo, Prova, Data, Jornalistas, Órgãos,
  Ambiente, Efeitos e Promessa;
- as reações em tom de piada que ainda havia (resposta evasiva) passam a reações a sério."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.50 · Conferências de imprensa com sentido =====
const CF50={F:null,ap:null,post:null,nt:null,art:null};
const CF50_TAG={};
const CF50_RX=/\{[A-Za-z_][A-Za-z0-9_]*\}/;
function cf50Parse(s){
  const T={all:[],any:[],not:[],tp:null,nunca:false};
  for(const tok of String(s).split(/[,\s]+/).filter(Boolean)){
    if(tok==='nunca')T.nunca=true;else if(tok[0]==='@')T.tp=tok.slice(1);else if(tok[0]==='!')T.not.push(tok.slice(1));
    else if(tok.includes('/'))T.any.push(tok.split('/'));else T.all.push(tok);
  }
  T.sc=T.all.length+T.any.length;return T;
}
// as condições escritas no início da pergunta («[liga,fim @titulo] …») saem do texto e ficam à parte
(()=>{for(const c of Object.keys(IX_BANK)){const B=IX_BANK[c];if(!Array.isArray(B))continue;
  B.forEach((r,i)=>{if(!Array.isArray(r)||typeof r[0]!=='string')return;const m=r[0].match(/^\[([^\]]*)\]\s*/);if(!m)return;
    r[0]=r[0].slice(m[0].length);(CF50_TAG[c]??={})[i]=cf50Parse(m[1]);});}
  // perguntas da apresentação que estão no código (V5.37)
  const A={ap_meio:{0:'meio',1:'meio,abaixo_obj'},ap_novato:{2:'idade'},ap_plantel:{1:'!meio,!equipa_b @mercado'}};
  for(const c in A)for(const i in A[c])(CF50_TAG[c]??={})[i]=cf50Parse(A[c][i]);
})();
function cf50Ok(T,F){
  if(!T)return true;if(T.nunca)return false;const t=F?.t??{};
  return T.all.every(k=>t[k])&&T.any.every(g=>g.some(k=>t[k]))&&T.not.every(k=>!t[k]);
}
// sem ficha (outras conversas), as perguntas com condições não saem
ixPick=(prev=>function(cat,filter){
  const T=CF50_TAG[cat];if(!T)return prev(cat,filter);
  const B=IX_BANK[cat],F=CF50.F;
  return prev(cat,row=>{if(filter&&!filter(row))return false;const t=T[B.indexOf(row)];return !t||(F?cf50Ok(t,F):!t.nunca&&!t.sc&&!t.not.length);});
})(ixPick);
// artigos e género certos antes do nome do clube («a AD Valongo», «os Corujas», «a AD Valongo é favorita»)
const CF50_AF={o:'a',O:'A',do:'da',Do:'Da',no:'na',No:'Na',ao:'à',Ao:'À',pelo:'pela',Pelo:'Pela',um:'uma',Um:'Uma',este:'esta',Este:'Esta',deste:'desta',Deste:'Desta',neste:'nesta',Neste:'Nesta'};
const CF50_AP={o:'os',O:'Os',do:'dos',Do:'Dos',no:'nos',No:'Nos',ao:'aos',Ao:'Aos',pelo:'pelos',Pelo:'Pelos'};
const CF50_WF={favorito:'favorita',preparado:'preparada',candidato:'candidata',detentor:'detentora','campeão':'campeã',obrigado:'obrigada',o:'a',um:'uma'};
function cf50Gender(s,c){
  for(const k of ['clube','adv']){
    if(!s.includes('{'+k+'}'))continue;
    let id=c?.[k+'_id'];
    try{if(id==null){if(k==='clube'&&state?.team!=null&&c?.clube===club(state.team))id=state.team;else if(k==='adv'&&c?.opp!=null&&c.adv===club(c.opp))id=c.opp;}}catch{}
    if(id==null||!clubs[id])continue;
    let pl=false,fem=false;try{pl=jrPl(id);fem=!pl&&jrFem(id);}catch{}
    if(!pl&&!fem)continue;
    s=s.replace(new RegExp('\\b(O|o|do|Do|no|No|ao|Ao|pelo|Pelo|um|Um|este|Este|deste|Deste|neste|Neste) \\{'+k+'\\}','g'),(m,a)=>pl?(CF50_AP[a]?CF50_AP[a]+' '+club(id).replace(/^Os /,''):m):CF50_AF[a]+' {'+k+'}');
    if(fem)s=s.replace(new RegExp('\\{'+k+'\\} (é|está|foi|parece|fica) (o |um )?(favorito|preparado|candidato|detentor|campeão|obrigado|grande|melhor|líder)(?![A-Za-zÀ-ú])','g'),(m,v,a,w)=>'{'+k+'} '+v+' '+(a?CF50_WF[a.trim()]+' ':'')+(CF50_WF[w]??w));
  }
  return s;
}
// palavras entre { } com os dados da ficha; {O_adv} = {o_adv} com maiúscula
ixFill=(prev=>function(t,c){
  let s=String(t);
  if(c&&s.includes('{'))s=cf50Gender(s,c);
  if(c&&s.includes('{'))s=s.replace(/\{([A-Za-z][A-Za-z0-9_]*)\}/g,(m,k)=>{
    let v=c[k];
    if(v==null&&/^[A-Z]/.test(k)){const lo=c[k[0].toLowerCase()+k.slice(1)];if(lo!=null)v=String(lo).replace(/^./,x=>x.toUpperCase());}
    return v==null||v===''?m:String(v);});
  return prev(s,c);
})(ixFill);

// ---------- palavras ----------
const CF50_FEM=/^(Taça|Supertaça|Copa|Coppa|Coupe|Super|Liga|Serie|OK Liga|Premier|Bundesliga|Nationale|Japan League|Harvest|NLB|WSE|Continental|Elite Cup|DRIV|Regionalliga|Final (Four|Eight|Six)|Fase|Divisão|Colorado Cup|Taca|Primera|Ascenso|Liguilha)/i;
function cf50Prova(l){l=String(l??'');return l==='WSE Champions League'?'Liga dos Campeões':l;}
function cf50Fem(n){return CF50_FEM.test(n)||/^\d+\.ª?\s/.test(n);}
function cf50Arts(n){const f=cf50Fem(n);return {a:(f?'a ':'o ')+n,na:(f?'na ':'no ')+n,da:(f?'da ':'do ')+n,ao:(f?'à ':'ao ')+n};}
function cf50No(id){return jrPl(id)?'nos '+club(id).slice(3):(jrFem(id)?'na ':'no ')+club(id);}
function cf50N(n,s,p,fem){return n===1?(fem?'uma ':'um ')+s:n===0?'zero '+p:n+' '+p;}
function cf50Lc(s){return String(s??'').replace(/^./,c=>c.toLowerCase());}
function cf50Fz(s){return String(s??'').split(' · ').map((x,i)=>i===0&&/^(Grupo|Zona|Poule|Girone|Liga)\b/.test(x)?x:cf50Lc(x)).join(', ');}
function cf50Da(name){const n=cf50Lc(name);if(/^(quartos|oitavos|\d+ avos)/.test(n))return 'dos '+n;if(/^meias/.test(n))return 'das '+n;if(/^final (four|eight|six)/i.test(name))return 'da '+name;return 'da '+n;}
function cf50Os(name){const n=cf50Lc(name);if(/^(quartos|oitavos|\d+ avos)/.test(n))return 'os '+n;if(/^meias/.test(n))return 'as '+n;if(/^final (four|eight|six)/i.test(name))return 'a '+name;return 'a '+n;}
const CF50_ADJ={Portugal:'português',Espanha:'espanhol',Argentina:'argentino','França':'francês','Itália':'italiano','Suíça':'suíço',Alemanha:'alemão',Inglaterra:'inglês',Chile:'chileno',Brasil:'brasileiro',Angola:'angolano','Colômbia':'colombiano','México':'mexicano','Estados Unidos':'norte-americano','Japão':'japonês'};
// seleções: o Chile, a Argentina, os Estados Unidos, Portugal
function cf50CArt(c){return NT91_DA.has(c)||c==='África do Sul'?'a':NT91_DO.has(c)||c==='Egito'?'o':c==='Estados Unidos'||c==='Países Baixos'?'os':'';}
function cf50CO(c){const a=cf50CArt(c);return (a?a+' ':'')+c;}
function cf50CAo(c){const a=cf50CArt(c);return (a==='a'?'à ':a==='o'?'ao ':a==='os'?'aos ':'a ')+c;}
function cf50CDo(c){const a=cf50CArt(c);return (a==='a'?'da ':a==='o'?'do ':a==='os'?'dos ':'de ')+c;}

// ---------- jogos ----------
function cf50R(g,t){if(g.winner!=null&&clubs[g.winner])return g.winner===t?'v':'d';const f=g.home===t?g.a:g.b,a=g.home===t?g.b:g.a;return f>a?'v':f<a?'d':'e';}
function cf50GF(g,t){return [g.home===t?g.a:g.b,g.home===t?g.b:g.a];}
function cf50Streak(list,t,r){let n=0;for(const g of list){if(cf50R(g,t)===r)n++;else break;}return n;}
function cf50Day(g){try{return fixtureDay(g);}catch{return null;}}
function cf50Cal(){let c=[];try{c=teamCalendar().filter(g=>!g.friendly);}catch{}return c.map(g=>[cf50Day(g),g]).filter(x=>x[0]!=null).sort((a,b)=>a[0]-b[0]);}
function cf50League(team){
  let g=-1;try{g=ob47Gof(team);}catch{}if(g<0)return null;
  let rows=[];try{rows=table(g)??[];}catch{}
  const i=rows.findIndex(r=>r.id===team),r=rows[i];
  let tot=0,pl=0,dn=0;try{tot=ld52R(g);pl=ld52Played(g);}catch{}try{dn=ob47Feat(g).dn;}catch{}
  return {g,label:leagues[g],rows,i,pos:i>=0?i+1:null,r,j:r?.j??0,n:rows.length,tot,pl,dn};
}
function cf50Phase(tot,k){if(!tot)return 'meio';const left=tot-k+1;return k<=Math.max(3,Math.ceil(tot*.25))?'inicio':left<=5||k>tot*.8?'fim':'meio';}
function cf50Series(f,team){
  const opp=f.home===team?f.away:f.home,st=Math.floor((f.round??0)/10)-1,find=L=>(L??[]).find(x=>[x.a,x.b].includes(team)&&[x.a,x.b].includes(opp));
  try{
    if(f.it59&&IT59_S[f.it59]){const o=it59Get(f.it59),sp=IT59_S[f.it59][st];if(!o||!sp)return null;const s=find(o.st?.[st]);
      return s?{s,W:sp.W??1,t:sp.t,name:sp.name,next:IT59_S[f.it59][st+1]?.name??null,o,st}:null;}
    if(f.label===PO54){const o=po54Get();const s=o&&find(o.st?.[st]);return s?{s,W:PO54_W[st],t:'bo',name:PO54_ST[st],next:PO54_ST[st+1]??null,st}:null;}
    const c=pl55Of(f.label);if(c){const o=pl55Get(c);const s=o&&find(o.st?.[st]);return s?{s,W:c.W[st],t:'bo',name:PL55_ST[st],next:PL55_ST[st+1]??null,st}:null;}
  }catch{}
  return null;
}
function cf50NextStage(stage){
  if(/32 avos/i.test(stage))return '16 avos de final';if(/16 avos/i.test(stage))return 'Oitavos de final';if(/Oitavos/i.test(stage))return 'Quartos de final';
  if(/Quartos/i.test(stage))return 'Meias-finais';if(/Meias/i.test(stage))return 'Final';return null;
}
function cf50IsFinal(stage){return /^Final\b/.test(stage)&&!/^Final (Four|Eight|Six)/i.test(stage);}
function cf50Inter(label){return cups.includes(label)||/WSE|Continental Cup|Pan-Americano|Sul-Americano|Copa do Brasil Internacional|Intercontinental/i.test(label);}
function cf50Cup(label){return !leagues.includes(label)&&!cf50Inter(label)&&label!=='Mundial de Clubes'&&/Taça|Copa|Coppa|Coupe|Pokal|Cup|Super/i.test(label);}
function cf50Obj(team){try{return ob47Of(team);}catch{return null;}}
const CF50_OBJK={campeao:'obj_campeao',titulo:'obj_titulo',cl:'obj_eu',eu:'obj_eu',po:'obj_eu',metade:'obj_meio',meio:'obj_meio',digna:'obj_meio',manter:'obj_manut',descida:'obj_manut',subir:'obj_subida',lsubir:'obj_subida',formar:'obj_formar'};
function cf50CupGoal(team,label){
  try{const R=ob47CupRows(team).find(r=>r.label===label);if(!R)return null;
    const goal=String(R.goal??'');let depth=null;for(const [k,v] of Object.entries(stageGoalLabels))if(v===goal)depth=Number(k);
    return {txt:cf50Lc(goal),depth};}catch{return null;}
}
function cf50Pow(id){try{return clubStrength(id);}catch{return 0;}}
function cf50Mr(p){if(!(p.mr&&p.mr.y===state.year&&(p.mr.n??0)>=3))return null;const L=p.mrL??[];return L.length>=3?L.slice(-3).reduce((a,b)=>a+b,0)/3:null;}

// ---------- jornalistas ----------
const CF50_MEDIA={
  Portugal:['A Bola|','Record|o','O Jogo|','zerozero.pt|o','RTP|a','SIC|a','TVI|a','TSF|a','Rádio Renascença|a','Lusa|a'],
  Espanha:['Mundo Deportivo|o','Sport|o','Marca|a','AS|o','El Periódico|','La Vanguardia|','Catalunya Ràdio|a','COPE|a'],
  Argentina:['Olé|o','Clarín|o','La Nación|','TyC Sports|a','Diario de Cuyo|o','Diario Huarpe|o','Los Andes|'],
  'França':["L'Équipe|",'Ouest-France|o','Le Télégramme|','France Bleu|a','Sud Ouest|o','La Voix du Nord|'],
  'Itália':['La Gazzetta dello Sport|','Corriere dello Sport|o','Tuttosport|o','Il Giornale di Vicenza|','Il Tirreno|','La Nazione|','RAI Sport|a'],
  'Suíça':['Blick|o','Berner Zeitung|o','Le Temps|','24 heures|o','SRF|a','RTS|a'],
  Alemanha:['Kicker|o','Rheinische Post|o','WAZ|o','Westdeutsche Zeitung|o','Sport1|a','WDR|a'],
  Inglaterra:['BBC Sport|a','The Guardian|','The Times|','Sky Sports|a','The Telegraph|'],
  Chile:['El Mercurio|','La Tercera|','ADN Radio|a','Las Últimas Noticias|','TVN|a'],
  Brasil:['ge.globo|o','Folha de S.Paulo|a','Estadão|o','Lance!|o','SporTV|o'],
  Angola:['Jornal de Angola|o','Jornal dos Desportos|o','TPA|a','Rádio Nacional de Angola|a','ANGOP|a'],
  'Colômbia':['El Tiempo|','El Espectador|','Caracol Radio|a','RCN|a'],
  'México':['Récord|o','ESPN Deportes|a','Milenio|o','El Universal|','TUDN|a'],
  'Estados Unidos':['ESPN|a','USA Today|o','Associated Press|a'],
  'Japão':['Nikkan Sports|o','Sports Nippon|o','NHK|a','Asahi Shimbun|o','Kyodo|a']};
const CF50_PT_F=['Ana','Marta','Sofia','Inês','Carla','Joana','Rita','Catarina','Beatriz','Helena'];
const CF50_PT_M=['Rui','Pedro','Nuno','Tiago','Miguel','Hugo','Bruno','João','Ricardo','Luís'];
const CF50_PT_L=['Moreira','Teixeira','Lopes','Antunes','Vieira','Correia','Matos','Freitas','Pinto','Carvalho','Sardinha','Barros','Fonseca','Rocha','Nogueira'];
function cf50Outlet(s){const [n,a]=String(s).split('|');const own=/^(A|O) /.test(n);
  return {n,sub:a?a[0].toUpperCase()+a.slice(1)+' '+n:n,em:own?"n'"+n:a==='o'?'no '+n:a==='a'?'na '+n:'em '+n,de:own?"d'"+n:a==='o'?'do '+n:a==='a'?'da '+n:'de '+n};}
function cf50Press(sess,F){
  const ctry=F.S.ctry??'Portugal',list=CF50_MEDIA[ctry]??CF50_MEDIA.Portugal,r=lrRnd('cf50|'+sess.id+'|'+state.today+'|'+(state.calendarSeed??'')+'|'+(state.team??'')+'|'+(sess.ctx?.adv??''));
  const L=[...list];for(let i=L.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[L[i],L[j]]=[L[j],L[i]];}
  const big=(F.t.final||F.t.titulo||F.t.grande||F.t.rival?2:0)+(F.t.clube_grande?1:0)+(sess.kind==='press_ap'?2:0)+(sess.kind==='press_nt'?2:0);
  const no=Math.min(L.length,3+big+Math.floor(r()*2)),orgs=L.slice(0,no);
  const pt=['Portugal','Angola','Brasil'].includes(ctry);let team=null;
  try{team=sess.kind==='press_nt'?(clubs.find(x=>countries[x.country]===ctry)?.id??state.team):state.team;}catch{team=state.team;}
  const J=[];
  for(let k=0;k<sess.items.length;k++){
    const o=cf50Outlet(orgs[k%orgs.length]);let name,fem=false;
    if(pt||team==null){fem=r()<.45;const fl=fem?CF50_PT_F:CF50_PT_M;name=fl[Math.floor(r()*fl.length)]+' '+CF50_PT_L[Math.floor(r()*CF50_PT_L.length)];}
    else{try{name=academyName(team);}catch{name='';}if(!name){name=CF50_PT_M[Math.floor(r()*CF50_PT_M.length)]+' '+CF50_PT_L[Math.floor(r()*CF50_PT_L.length)];}}
    const w=String(name).split(/\s+/).filter(Boolean);
    J.push({name,fem,o:o.n,sub:o.sub,em:o.em,de:o.de,ini:((w[0]?.[0]??'')+(w.at(-1)?.[0]??'')).toUpperCase()});
  }
  sess.j50=J;sess.m50={n:no+Math.floor(r()*3),o:orgs.map(x=>cf50Outlet(x).n)};
}
pc23Journalist=(prev=>function(sess,k){
  const J=sess?.j50?.[k];if(J)return {name:J.name,outlet:J.o,ini:J.ini};
  return prev(sess,k);
})(pc23Journalist);

// ---------- ficha do momento: antes do jogo ----------
function cf50Base(f,team,post){
  const opp=f.home===team?f.away:f.home,F={t:{},v:{},j:{},S:{}},t=F.t,v=F.v;
  const label=f.label,prova=cf50Prova(label),A=cf50Arts(prova),stage=String((()=>{try{return fxStage(f);}catch{return f.stage;}})()??'');
  Object.assign(v,{prova,a_prova:A.a,na_prova:A.na,da_prova:A.da,clube:club(team),clube_id:team,adv_id:opp,adv:club(opp),o_adv:jrO(opp),ao_adv:jrAo(opp),do_adv:jrDo(opp),no_adv:cf50No(opp)});
  const ctry=countries[clubs[team]?.country]??'Portugal';F.S.ctry=ctry;
  t.pais_pt=ctry==='Portugal';t.equipa_b=parentOf.has(team);
  const liga=isLeagueGame(f);t.liga=liga;
  t.casa=f.home===team&&!f.neutral;t.fora=f.away===team&&!f.neutral;t.neutro=!!f.neutral;
  t.rival=(()=>{try{return frRival(team,opp);}catch{return false;}})();
  const L=cf50League(team);F.L=L;
  const O=cf50Obj(team);F.O=O;
  if(O){v.obj=ob47Lc(ob47Txt(O)).replace(/\s*\([^)]*\)\s*$/,'');F.S.objL=ob47Lc(ob47Txt(O));t.candidato=['campeao','titulo'].includes(O.k);t.obj_eu=['cl','eu'].includes(O.k);t.expect_alta=t.candidato;}
  let star=0;try{star=clubStarValue(team);}catch{}t.clube_grande=star>=4;if(t.clube_grande)t.expect_alta=true;
  // liga: lugar, pontos, líder, descida
  let jornada=null;
  if(liga){try{jornada=jrJornada(leagues.indexOf(label),f.round);}catch{}}
  const tot=L?.tot??0,k=jornada??((L?.pl??0)+(post?0:1));
  F.S.jornada=jornada;
  if(liga&&L){v.jornada=jornada;v.jtotal=tot;const left=tot-jornada+(post?0:1);v.faltam=left;v.faltam_txt=cf50N(left,'jornada','jornadas',true);t.ultima=!post&&jornada===tot;
    t.volta1_fim=!post&&tot>=6&&jornada===Math.floor(tot/2)+1;t.volta1=tot>=6&&jornada===Math.ceil(tot/2);}
  const ph=cf50Phase(tot,k);t[ph]=true;F.S.ph=ph;
  if(L&&L.pos){
    const R=L.r,rows=L.rows;t.jogou=L.j>=1;t.jogou3=L.j>=3;
    v.lugar=L.pos+'.º';v.pontos=R.p;v.jogados_txt=cf50N(L.j,'jornada','jornadas',true);
    const lead=rows[0];
    if(L.j>=1){
      t.lider=lead.id===team;
      if(t.lider&&rows[1]){const d=R.p-rows[1].p;v.avanco_txt=cf50N(d,'ponto','pontos');}
      else{const d=lead.p-R.p;v.difl=d;v.difl_txt=cf50N(d,'ponto','pontos');v.o_lider=jrO(lead.id);v.do_lider=jrDo(lead.id);t.perto_lider=d<=3;t.longe_lider=d>=7;}
      t.topo=L.pos<=3;
      if(L.dn>0){const first=L.n-L.dn;t.zona_descida=L.pos>first;if(!t.zona_descida&&rows[first]){const d=R.p-rows[first].p;v.desc_txt=cf50N(d,'ponto','pontos');t.perto_descida=d<=3;}}
      if(O&&L.j>=3){t.abaixo_obj=L.pos>O.t+ob47Tol(O);t.sensacao=!t.candidato&&L.pos<=O.t-3&&L.pos<=Math.ceil(L.n/2);}
    }
    if(liga&&L.j>=1){const io=rows.findIndex(r=>r.id===opp);if(io>=0){v.adv_lugar=(io+1)+'.º';t.adv_lider=io===0;t.topo_vs=L.pos<=4&&io<4;
      try{const def=[...rows].filter(r=>r.j>=3).sort((a,b)=>a.a/a.j-b.a/b.j)[0];t.adv_melhor_defesa=def?.id===opp;}catch{}
      try{t.adv_candidato=['campeao','titulo'].includes(cf50Obj(opp)?.k);}catch{}}}
  }
  // prova, fase e eliminatórias
  t.taca=cf50Cup(label);t.super=/Super/i.test(label);t.europa=cf50Inter(label);t.mundial=label==='Mundial de Clubes';
  const ML=Boolean(f.it59&&typeof IT59_ML!=='undefined'&&IT59_ML[f.it59]);
  t.grupo=ML||/Fase de liga/i.test(stage);
  const S=cf50Series(f,team);F.ser=S;
  t.final=cf50IsFinal(stage)||(S&&/^Final$/.test(S.name));t.meia=/^Meias/i.test(stage);
  t.ko=!liga&&!t.grupo&&Boolean(f.knockout||S||/mão/.test(stage)||f.firstLeg!==undefined||stageDepth(stage)>1);
  t.ida=/1\.ª mão/.test(stage)||(S?.t==='agg'&&S.s.n===(post?1:0));
  t.volta=/2\.ª mão/.test(stage)||f.firstLeg!==undefined||(S?.t==='agg'&&S.s.n===(post?2:1));
  t.serie=S?.t==='bo';
  t.unico=t.ko&&!t.ida&&!t.volta&&!t.serie;
  t.cedo=t.taca&&stageDepth(stage)<=2&&!t.final&&!t.meia;
  F.S.stage=stage;
  let fase=stage.split(' · ')[0];
  if(t.serie){const s=S.s,me=s.a===team?s.wa:s.wb,them=s.a===team?s.wb:s.wa,n=me+them+(post?0:1);
    v.serie_res=me+'–'+them;v.jogo_n=n;v.melhor_de='à melhor de '+(S.W*2-1)+' jogos';v.da_fase=cf50Da(S.name);fase=S.name;
    t.serie_jogo1=!post&&me+them===0;t.serie_emp=me===them&&me+them>0;t.serie_vant=me>them;t.serie_desv=me<them;
    t.serie_decisivo=!post&&me===S.W-1&&them===S.W-1;t.serie_fecha=!post&&me===S.W-1&&them<S.W-1;
    F.S.ser={me,them,W:S.W,n};}
  if(t.volta){let fl=null;try{fl=jrFirstLeg(f);}catch{}
    if(!fl&&S?.t==='agg'){try{fl=S.o.games.find(x=>x.it59s===S.s.st*10+S.s.i&&x.round%10===1);}catch{}}
    if(fl&&Number.isFinite(fl.a)){const [a,b]=cf50GF(fl,team);v.ida_res=Math.max(a,b)+'–'+Math.min(a,b);const d=a-b;
      t.ida_v=d>0;t.ida_d=d<0;t.ida_e=d===0;v.ida_txt=d>0?'uma vantagem de '+cf50N(d,'golo','golos'):d<0?'uma desvantagem de '+cf50N(-d,'golo','golos'):'um empate';F.S.ida=[a,b];}}
  if(t.grupo){fase=/Fase de liga/i.test(stage)?'fase de liga':'fase de grupos';v.fase=fase;
    let pts=0,n=0;try{for(const g of gsAll()){if(!g||g.label!==label||!isPlayed(g)||![g.home,g.away].includes(team))continue;if(f.it59&&g.it59&&g.it59!==f.it59)continue;
      if(!ML&&!/Fase de liga/i.test(g.stage??''))continue;n++;const r=cf50R(g,team);pts+=r==='v'?3:r==='e'?1:0;}}catch{}
    t.jogou_grupo=n>=1;t.grupo2=n>=2;v.g_pontos_txt=cf50N(pts,'ponto','pontos');v.g_jogos_txt=cf50N(n,'jogo','jogos');v.em_g_jogos=n===1?'num jogo':'em '+n+' jogos';
    if(/Fase de liga/i.test(stage))t.grupo_ultimo=!post&&n===5;}
  else v.fase=cf50Lc(fase);
  F.S.fase=fase;
  // detentor
  let hold=null;try{hold=jrHolder(label);}catch{}
  t.adv_detentor=hold===opp;t.nos_detentor=hold===team;
  // divisões
  let gO=-1;try{gO=ob47Gof(opp);}catch{}
  if(gO>=0&&L){const dT=ob47Div(L.g),dO=ob47Div(gO);if(clubs[opp].country===clubs[team].country&&gO!==L.g){t.adv_div_baixo=dO>dT;t.adv_div_cima=dO<dT;v.na_adv_liga=cf50Arts(String(leagues[gO]).replace(/ · (.+)$/,' ($1)')).na;}}
  t.adv_estrangeiro=clubs[opp].country!==clubs[team].country;v.adv_pais_adj=CF50_ADJ[countries[clubs[opp].country]]??'';
  // força
  const pT=cf50Pow(team),pO=cf50Pow(opp);t.adv_forte=pO-pT>=.8;t.adv_fraco=pT-pO>=.8;F.S.pow=[pT,pO];
  try{t.adv_rico=(state.finances?.[owningClub(opp)]?.balance??0)>3*Math.max(1,state.finances?.[owningClub(team)]?.balance??0)&&t.adv_forte;}catch{}
  t.grande=t.rival||t.topo_vs||t.final||t.meia||(()=>{try{return clubStarValue(opp)>=4;}catch{return false;}})();
  if(!post){t.primeiro=(()=>{try{return !ixSeasonStarted();}catch{return false;}})();}
  // objetivo na taça
  if(t.taca||t.europa){const cg=cf50CupGoal(team,label);if(cg){v.obj_taca=cg.txt;t.obj_taca=true;F.cg=cg;}}
  return {F,opp,label,stage,liga,jornada,tot};
}
function cf50Pre(f){
  const team=state.team,{F,opp,label,stage,liga,jornada,tot}=cf50Base(f,team,false),t=F.t,v=F.v;
  const fd=cf50Day(f);
  t.hoje=fd!=null&&Math.floor(fd/DAY)===Math.floor(state.today/DAY);
  // forma e calendário
  const pl=nwOfficial(),rec=[...pl].reverse(),last=rec[0];
  if(last){const r=cf50R(last,team),[a,b]=cf50GF(last,team),o=last.home===team?last.away:last.home;t['ult_'+r]=true;
    v.do_ult_txt=(r==='v'?'da vitória por ':r==='d'?'da derrota por ':'do empate a ')+(r==='d'?b+'–'+a:a+'–'+b)+' com '+jrO(o);
    try{const c=last.cards?.[last.home===team?'a':'b'];t.ult_cartoes=(c?.red??0)>0||(c?.blue??0)>=2;}catch{}
    const ld=cf50Day(last);if(ld!=null&&fd!=null&&fd-ld<=3*DAY)t.apertado=true;}
  const w=cf50Streak(rec,team,'v'),l=cf50Streak(rec,team,'d');
  const last4=rec.slice(0,4),wins4=last4.filter(g=>cf50R(g,team)==='v').length,loss4=last4.filter(g=>cf50R(g,team)==='d').length;
  t.boa_fase=last4.length>=3&&wins4>=3;t.maus_resultados=last4.length>=3&&loss4>=3;
  const gf3=rec.slice(0,3).reduce((s,g)=>s+cf50GF(g,team)[0],0),ga3=rec.slice(0,3).reduce((s,g)=>s+cf50GF(g,team)[1],0);
  t.poucos_golos=rec.length>=3&&gf3<=6;t.muitos_sofridos=rec.length>=3&&ga3>=15;
  const away=rec.filter(g=>g.away===team&&!g.neutral).slice(0,3);t.derrotas_fora=away.length>=2&&away.filter(g=>cf50R(g,team)==='d').length>=2;
  if(liga&&L_firstHome(team,label,f))t.liga_casa1=true;
  // adversário
  const ro=(()=>{try{return pm22Recent(opp,5);}catch{return [];}})();
  t.adv_jogou=ro.length>=1;t.adv_jogou3=ro.length>=3;
  const ws=cf50Streak(ro,opp,'v'),ls=cf50Streak(ro,opp,'d');t.adv_serie_v=ws>=3;t.adv_serie_d=ls>=3;if(ws>=3)v.adv_serie_txt=ws+' vitórias seguidas';
  t.adv_forma_boa=ro.length>=4&&ro.filter(g=>cf50R(g,opp)==='v').length>=4;
  const oa=ro.filter(g=>g.away===opp);t.adv_perde_fora=oa.length>=2&&oa.filter(g=>cf50R(g,opp)==='d').length>=2;
  try{const co=clubCoach(opp);if(co?.stint?.team===opp){const T=clubTally(opp),b=co.stint.base??{w:0,d:0,l:0};t.adv_novo_treinador=(T.w+T.d+T.l)-(b.w+b.d+b.l)<4&&co.stint.year===state.year;}}catch{}
  try{const st=coachStyle(opp);t.adv_estilo_ca=/contra-ataque|Pressão alta/i.test(st?.label??'');}catch{}
  // último jogo entre os dois nesta época
  try{const h=gsAll().filter(g=>g&&isPlayed(g)&&!g.friendly&&[g.home,g.away].includes(team)&&[g.home,g.away].includes(opp)).map(g=>[cf50Day(g)??0,g]).sort((a,b)=>b[0]-a[0])[0]?.[1];
    if(h){t.h2h=true;const r=cf50R(h,team),[a,b]=cf50GF(h,team);if(r==='d'){t.vinganca=true;v.h2h_res=Math.max(a,b)+'–'+Math.min(a,b);}F.S.h2h=[a,b,h.label];}}catch{}
  // próximo jogo depois deste
  try{const cal=cf50Cal(),nx=cal.find(([d,g])=>d>fd&&!isPlayed(g));
    if(nx&&fd!=null){const dd=Math.round((nx[0]-fd)/DAY),g2=nx[1],o2=g2.home===team?g2.away:g2.home;
      if(dd<=4){t.prox_perto=true;v.prox_dias_txt=cf50N(dd,'dia','dias');v.prox_txt=(cf50Inter(g2.label)||cf50Cup(g2.label)||g2.label!==label?'o jogo com '+jrO(o2)+' '+cf50Arts(cf50Prova(g2.label)).na:'o jogo com '+jrO(o2));}}}catch{}
  // plantel: jogadores com perguntas
  cf50Squad(F,team,opp,f);
  t.mercado=(()=>{try{return windowOpen();}catch{return false;}})();
  try{const co=userCoach();if(co?.stint?.team===team){const T=clubTally(team),b=co.stint.base??{w:0,d:0,l:0};t.treinador_novo=(T.w+T.d+T.l)-(b.w+b.d+b.l)<5;}}catch{}
  t.pressao=(()=>{try{return boardSatisfaction()<40;}catch{return false;}})();
  F.S.k='pre';cf50Sum(F,f,team,opp,false);
  return F;
}
function L_firstHome(team,label,f){
  try{return !gsAll().some(g=>g&&g.label===label&&g.home===team&&isPlayed(g)&&!g.friendly);}catch{return false;}
}
function cf50Squad(F,team,opp,f){
  const t=F.t,j=F.j;let sq=[];try{sq=ixSquad();}catch{}
  const top=[...sq].sort((a,b)=>b.rating-a.rating),d=cf50Day(f)??state.today;
  const B=(k,p)=>{if(p&&!j[k])j[k]={jog:p.name,pid:p.id};t[k]=Boolean(j[k]);};
  const hot=sq.map(p=>[p,cf50Mr(p)]).filter(([,a])=>a!=null&&a>=7.4).sort((a,b)=>b[1]-a[1])[0];if(hot)B('jog_hot',hot[0]);
  const cold=top.slice(0,8).map(p=>[p,cf50Mr(p)]).filter(([,a])=>a!=null&&a<=5.9).sort((a,b)=>a[1]-b[1])[0];if(cold)B('jog_cold',cold[0]);
  const inj=top.slice(0,8).filter(p=>{try{return injuredOn(p,state.today);}catch{return false;}});
  t.lesionados=inj.length>=1;t.lesionados2=inj.length>=3;
  const back=inj.find(p=>p.injury&&p.injury.until<=d+DAY);if(back)B('jog_duvida',back);
  const grs=top.filter(p=>p.role==='GR');
  if(grs[0]){try{t.gr_duvida=injuredOn(grs[0],d);}catch{}}
  let cap=null;try{cap=state.players[state.leadership?.[state.team]?.captain];}catch{}
  if(!cap||cap.team!==team)cap=[...sq].sort((a,b)=>(attrOf(b,'Liderança',10)-attrOf(a,'Liderança',10)))[0];
  if(cap)B('jog_cap',cap);
  const gs=sq.filter(p=>(p.goals??0)>=5).sort((a,b)=>(b.goals??0)-(a.goals??0))[0];
  if(gs){const tot=sq.reduce((s,p)=>s+(p.goals??0),0);if(tot&&(gs.goals/tot)>=.25)B('jog_goleador',gs);}
  try{const rum=rmList().filter(i=>i.stage!=='closed').map(i=>state.players[i.pid]).find(p=>p&&p.team===team);if(rum)B('jog_rumor',rum);}catch{}
  try{const ban=top.slice(0,8).find(p=>bannedFor(p,f.label));if(ban){B('jog_castigado',ban);t.castigado=true;}}catch{}
  const sel=top.slice(0,5).find(p=>!(p.nt91?.c>0)&&(p.age??30)<=25&&(()=>{try{return nt20Tier(p.nationality)<=2;}catch{return false;}})());if(sel)B('jog_sel',sel);
  try{const ids=new Set(state.groups[F.L?.g]??[]);let best=null;for(const p of state.players)if(p&&!p.retired&&ids.has(p.team)&&(!best||p.rating>best.rating))best=p;if(best&&best.team===team)B('jog_top',best);}catch{}
  t.veteranos=top.slice(0,10).filter(p=>(p.age??0)>=33).length>=3;
  try{t.emprestados=state.players.some(p=>p&&!p.retired&&activeLoan(p)&&owningClub(activeLoan(p).from??-1)===owningClub(team));}catch{}
  try{let best=null;for(const p of state.players)if(p&&p.team===opp&&!p.retired&&(!best||p.rating>best.rating))best=p;if(best&&(injuredOn(best,d)||bannedFor(best,f.label)))t.adv_sem_melhor=true;
    const gr=state.players.filter(p=>p&&p.team===opp&&!p.retired&&p.role==='GR').sort((a,b)=>b.rating-a.rating)[0];
    if(gr){const av=state.players.filter(p=>p&&p.team===opp&&!p.retired).map(p=>p.rating).sort((a,b)=>b-a).slice(0,8);if(av.length&&gr.rating>=av.reduce((s,x)=>s+x,0)/av.length+2)t.adv_gr_bom=true;}}catch{}
  t.liga_empate=t.liga&&!(typeof DE62_ND!=='undefined'&&DE62_ND.includes(F.L?.g))&&F.L?.g!==5&&F.L?.g!==51;
}

// ---------- ficha depois do jogo ----------
function cf50Post(game){
  const team=state.team,{F,opp,label,stage,liga,jornada}=cf50Base(game,team,true),t=F.t,v=F.v;
  const r=cf50R(game,team),[gf,ga]=cf50GF(game,team);t[r]=true;
  v.res=gf+'–'+ga;v.res_max=Math.max(gf,ga)+'–'+Math.min(gf,ga);
  t.goleada=r==='v'&&gf-ga>=4;t.goleada_d=r==='d'&&ga-gf>=4;t.curto=Math.abs(gf-ga)===1;
  t.sofreu_muitos=ga>=6;
  t.pen=Boolean(game.penalties||game.penaltyScore);t.prol=Boolean(game.extraTime);
  let T=null;try{T=trophyFor(game);}catch{}
  t.titulo=T?.team===team;t.final_perdida=Boolean(T&&T.loser===team)||(t.final&&r==='d'&&!t.serie&&!t.ida);
  if(T&&(t.titulo||t.final_perdida)){const A=cf50Arts(cf50Prova(T.label??label));v.a_prova=A.a;v.da_prova=A.da;v.prova=cf50Prova(T.label??label);}
  // eliminatórias
  const S=F.ser;
  if(t.serie){const s=S.s;if(s.w!=null){t.serie_ganha=s.w===team;t.serie_perdida=s.w!==team;}}
  else if(t.ko&&!t.ida){
    let w=game.winner;if(w==null){const ag=game.aggregate;if(ag)w=ag[0]>ag[1]?game.home:ag[1]>ag[0]?game.away:null;else w=r==='v'?team:r==='d'?opp:null;}
    if(w!=null){t.passou=w===team&&!t.titulo;t.eliminado=w!==team;if(t.final)t.final_perdida=w!==team;}
    const nx=(S?.next)??cf50NextStage(stage);if(t.passou&&nx){t.tem_fase_seg=true;v.os_fase_seg=cf50Os(nx);}
    if(F.cg?.depth){const cur=stageDepth(stage),next=cur+1;t.obj_taca_ok=t.passou&&next>=F.cg.depth&&cur<F.cg.depth;t.obj_taca_falhado=t.eliminado&&cur<F.cg.depth;}
  }
  if(t.serie_ganha){const nx=S?.next;if(nx){t.tem_fase_seg=true;v.os_fase_seg=cf50Os(nx);v.na_fase_seg=cf50Os(nx).replace(/^os /,'nos ').replace(/^as /,'nas ').replace(/^a /,'na ');}}
  // já se sabe quem vem a seguir?
  if(t.tem_fase_seg){try{const gd=cf50Day(game),nx=cf50Cal().find(([d,g])=>d>=gd&&g!==game&&!isPlayed(g)&&g.label===label&&!(g.home===game.home&&g.away===game.away)&&!(g.home===game.away&&g.away===game.home));
    if(nx){const o2=nx[1].home===team?nx[1].away:nx[1].home;t.seg_conhecido=true;v.o_prox=jrO(o2);}}catch{}}
  // grupo
  if(t.grupo){/* apuramento decide-se no fim do grupo; fica a fase */}
  // liga: antes e depois do jogo
  if(liga&&F.L&&F.L.pos){
    const rows=F.L.rows.map(x=>({...x})),me=rows.find(x=>x.id===team),them=rows.find(x=>x.id===opp);
    if(me){const pts=x=>x==='v'?3:x==='e'?1:0;me.p-=pts(r);me.f-=gf;me.a-=ga;me.j--;if(them){them.p-=pts(r==='v'?'d':r==='d'?'v':'e');them.f-=ga;them.a-=gf;them.j--;}
      rows.sort((a,b)=>b.p-a.p||(b.f-b.a)-(a.f-a.a)||b.f-a.f);const before=rows.findIndex(x=>x.id===team)+1,now=F.L.pos;
      if(me.j>=1||now===1){t.lider_ganha=now===1&&before>1&&F.L.j>=2;t.lider_mantem=now===1&&before===1&&F.L.j>=2;t.lider_perdida=before===1&&now>1&&me.j>=1;}
      if(F.L.dn>0){const first=F.L.n-F.L.dn;t.saiu_descida=before>first&&now<=first;t.entrou_descida=before<=first&&now>first;}}
  }
  // forma
  const pl=nwOfficial(),rec=[...pl].reverse(),idx=rec.findIndex(g=>gsKeySafe(g)===gsKeySafe(game)),list=idx>=0?rec.slice(idx):[game,...rec];
  t.serie_v=cf50Streak(list,team,'v')>=3;t.serie_d=cf50Streak(list,team,'d')>=3;
  const prevG=list[1];if(prevG){const pr=cf50R(prevG,team);t.ult_d_antes=pr==='d';t.ult_v_antes=pr==='v';}
  t.serie_v_antes=r!=='v'&&cf50Streak(list.slice(1),team,'v')>=3;
  t.sem_ganhar=list.slice(0,3).length>=3&&list.slice(0,3).every(g=>cf50R(g,team)!=='v');
  t.boa_fase=list.slice(0,4).filter(g=>cf50R(g,team)==='v').length>=3;
  t.primeiro=list.length===1;
  // o jogo por dentro
  try{cf50Events(F,game,team,opp,r,gf,ga);}catch(e){console.error(e);}
  const [pT,pO]=F.S.pow;t.surpresa_v=r==='v'&&pO-pT>=.8;t.surpresa_d=r==='d'&&pT-pO>=.8;
  try{const cp=cwPostFor(state.matchSummary);if(cp&&cp.opp===opp){t.adv_queixa=['queixa','arbitro'].includes(cp.kind);t.adv_sorte=cp.kind==='sorte';}}catch{}
  try{const cal=cf50Cal(),gd=cf50Day(game),nx=cal.find(([d,g])=>d>gd&&!isPlayed(g));t.tem_prox=Boolean(nx&&nx[0]-gd<=4*DAY);}catch{}
  try{t.rumores=rmList().some(i=>i.stage!=='closed'&&state.players[i.pid]?.team===team);}catch{}
  try{const od=state.tactic?.organizedDefense;t.tat_zona=/^zone/.test(od??'');t.tat_individual=od==='individual';}catch{}
  t.pressao=(()=>{try{return boardSatisfaction()<40;}catch{return false;}})();
  F.S.k='post';F.S.r=r;F.S.res=[gf,ga];cf50Sum(F,game,team,opp,true);
  return F;
}
function gsKeySafe(g){try{return gsKey(g);}catch{return g?.label+'|'+g?.round+'|'+g?.home+'|'+g?.away;}}
function cf50Events(F,game,team,opp,r,gf,ga){
  const t=F.t,j=F.j,E=Array.isArray(game.events)?game.events:[];
  const mine=e=>e.team===team||(e.team==='home'&&game.home===team)||(e.team==='away'&&game.away===team);
  const goals=E.filter(e=>e.type==='goal'||e.kind==='goal'||(e.scorerId!=null&&e.minute!=null&&('a' in e)));
  let me=0,them=0,led=false,trailed=false,ht=null,lastLead=null;
  const sc={},as={};
  for(const e of [...goals].sort((a,b)=>(a.minute??0)-(b.minute??0))){
    const m=mine(e);if(m)me++;else them++;
    if((e.minute??0)<=25)ht=[me,them];
    if(me>them)led=true;if(me<them)trailed=true;
    if(m&&me===them+1)lastLead=e;
    if(m&&e.scorerId!=null){sc[e.scorerId]=(sc[e.scorerId]??0)+1;}
    if(m&&e.assistId!=null){as[e.assistId]=(as[e.assistId]??0)+1;}
    if(!m&&(e.minute??0)>=45&&r==='v')t.sofreu_fim=true;
    if(m&&e.direct)t.ld_golos=true;
  }
  if(!ht)ht=[0,0];
  t.reviravolta=r==='v'&&trailed;t.perdeu_vantagem=r==='e'&&led;t['1p_fraca']=r==='v'&&ht[0]<=ht[1];
  const P=id=>state.players[id];
  const hat=Object.entries(sc).sort((a,b)=>b[1]-a[1])[0];
  if(hat&&hat[1]>=3&&P(hat[0])){t.hattrick=true;F.v.marcador=P(hat[0]).name;F.v.golos_m_txt=hat[1]+' golos';}
  if(r==='v'&&Math.abs(gf-ga)===1&&lastLead&&P(lastLead.scorerId)){j.golo_vitoria={jog:P(lastLead.scorerId).name,pid:lastLead.scorerId};t.golo_vitoria=true;}
  const a2=Object.entries(as).find(([,n])=>n>=2);if(a2&&P(a2[0])){j.assist2={jog:P(a2[0]).name,pid:Number(a2[0])};t.assist2=true;}
  const miss=E.filter(e=>(e.type==='miss'||e.kind==='miss')&&mine(e)&&(e.minute??0)>=45).at(-1);
  if(r==='e'&&miss){const p=state.players.find(x=>x&&x.name===miss.name&&x.team===team);if(p){j.falhou_fim={jog:p.name,pid:p.id};t.falhou_fim=true;}}
  const inj=E.find(e=>(e.type==='injury'||e.kind==='injury')&&mine(e));
  if(inj){const p=state.players.find(x=>x&&x.name===inj.name&&x.team===team);if(p){j.lesao_jogo={jog:p.name,pid:p.id};t.lesao_jogo=true;}}
  const dirs=E.filter(e=>(e.type==='direct'||e.kind==='direct')&&mine(e)&&!e.scored);t.ld_falhados=dirs.length>=2;
  try{const c=game.cards?.[game.home===team?'a':'b'];t.vermelho=(c?.red??0)>0;}catch{}
  // notas
  let R=state.matchSummary?.ratings??game.ratings;const rt=new Map();
  if(Array.isArray(R))for(const x of R){if(Array.isArray(x))rt.set(Number(x[0]),Number(x[1]));else if(x&&x.id!=null)rt.set(Number(x.id),Number(x.r??x.rating??x.n));}
  else if(R&&typeof R==='object')for(const [k,x] of Object.entries(R))rt.set(Number(k),Number(x?.r??x?.rating??x));
  const ours=[...rt].filter(([id])=>P(id)?.team===team),theirs=[...rt].filter(([id])=>P(id)?.team===opp);
  const isGR=p=>p&&p.role==='GR';
  const gr=ours.filter(([id])=>isGR(P(id))).sort((a,b)=>b[1]-a[1])[0];if(gr){t.gr_enorme=gr[1]>=8;t.gr_mal=gr[1]<=5.4;}
  const gr2=theirs.filter(([id])=>isGR(P(id))).sort((a,b)=>b[1]-a[1])[0];if(gr2)t.gr_adv_enorme=gr2[1]>=8;
  const best=ours.sort((a,b)=>b[1]-a[1])[0];if(best&&best[1]>=8&&P(best[0])){j.jog_decisivo={jog:P(best[0]).name,pid:best[0]};t.jog_decisivo=true;}
  const worst=ours.filter(([id])=>!isGR(P(id))).sort((a,b)=>a[1]-b[1])[0];if(worst&&worst[1]<=5.4&&P(worst[0])){j.jog_mau={jog:P(worst[0]).name,pid:worst[0]};t.jog_mau=true;}
  const young=ours.filter(([id])=>(P(id)?.age??30)<=21).length;t.jovens_jogaram=young>=2;
  try{const top=[...ixSquad()].sort((a,b)=>b.rating-a.rating)[0];if(top&&rt.size&&!rt.has(top.id))t.sem_melhor=true;}catch{}
}

// ---------- resumo da ficha (fica gravado na conferência) ----------
const CF50_PH={inicio:'Início da época',meio:'Meio da época',fim:'Reta final'};
function cf50Sum(F,f,team,opp,post){
  const t=F.t,v=F.v,S=F.S,L=F.L,prova=v.prova;
  let fase=S.jornada!=null&&L?.tot?'Jornada '+S.jornada+' de '+L.tot:S.stage||'';
  if(t.serie&&S.ser)fase=S.fase+' · jogo '+S.ser.n+(post?'':' (série '+v.serie_res+')');
  if(t.ida||t.volta)fase=(S.fase||S.stage.split(' · ')[0])+' · '+(t.ida?'1.ª':'2.ª')+' mão';
  else if(t.unico&&!t.serie&&S.stage)fase=S.stage.split(' · ')[0]+' · jogo único';
  S.pv=prova;S.fz=fase;
  S.hd=[prova,fase].filter(Boolean).join(' · ');
  const alt=t.primeiro&&!post?'1.º jogo oficial da época':t.final||t.serie_decisivo||(t.volta&&!post)?'Jogo decisivo':CF50_PH[S.ph]??'';
  const sit=[];
  if(L&&L.pos&&L.j>=1){sit.push(L.pos+'.º '+cf50Arts(L.label).na,L.r.p+' pts');if(!t.lider&&v.difl!=null)sit.push('a '+v.difl+' do líder');else if(t.lider)sit.push('líder');}
  const ser=[];const w=cf50Streak([...nwOfficial()].reverse(),team,'v'),l=cf50Streak([...nwOfficial()].reverse(),team,'d');
  if(w>=2)ser.push(w+' vitórias seguidas');if(l>=2)ser.push(l+' derrotas seguidas');
  const adv=[club(opp)];if(v.adv_lugar)adv.push(v.adv_lugar+' lugar');if(t.rival)adv.push('rival');if(t.adv_detentor)adv.push('detentor');if(t.adv_div_baixo||t.adv_div_cima)adv.push(leagues[ob47Gof(opp)]??'');
  S.L=[['Prova',S.hd],['Altura',alt],['Situação',[...sit,...ser].join(' · ')||'—'],['Adversário',adv.filter(Boolean).join(' · ')],['Objetivo',v.obj_taca&&!t.liga?v.obj_taca:S.objL??v.obj??'—']].filter(x=>x[1]);
  S.amb=t.titulo||t.passou||t.lider_ganha||(t.boa_fase&&!t.rival)?'festa':t.rival||t.pressao||t.maus_resultados||t.zona_descida||t.eliminado||t.goleada_d||t.final?'tensa':'calma';
  S.opp=opp;S.team=team;S.home=f.home;S.away=f.away;S.d=cf50Day(f);S.ven=(()=>{try{return gameVenue(f)?.name??'';}catch{return '';}})();
  S.tg={liga:t.liga,final:t.final,titulo:t.titulo,passou:t.passou,eliminado:t.eliminado,rival:t.rival,serie:t.serie,volta:t.volta,ida:t.ida,primeiro:t.primeiro,final_perdida:t.final_perdida};
  if(v.os_fase_seg)S.os=v.os_fase_seg;
}

// ---------- apresentação ----------
function cf50Ap(team,A){
  const F={t:{},v:{},j:{},S:{}},t=F.t,v=F.v;
  const ctry=countries[clubs[team]?.country]??'Portugal';F.S.ctry=ctry;
  v.clube=club(team);v.clube_id=team;t.equipa_b=parentOf.has(team);t.novato=!A.exp;t.veterano=!!A.exp;t.idade=Boolean(A.age);
  t.pre=(()=>{try{return !ixSeasonStarted();}catch{return true;}})();t.meio=!t.pre;
  const L=cf50League(team);F.L=L;
  if(L){const a=cf50Arts(L.label);v.liga=L.label;v.da_liga=a.da;v.na_liga=a.na;v.a_div=a.ao;
    if(L.pos&&L.j>=1){t.tem_lugar=true;v.lugar=L.pos+'.º';if(L.dn>0)t.zona_descida=L.pos>L.n-L.dn;}}
  const O=cf50Obj(team);F.O=O;
  if(O){v.obj=ob47Lc(ob47Txt(O)).replace(/\s*\([^)]*\)\s*$/,'');F.S.objL=ob47Lc(ob47Txt(O));const k=CF50_OBJK[O.k];if(k)t[k]=true;
    if(L?.pos&&L.j>=3)t.abaixo_obj=L.pos>O.t+ob47Tol(O);
    const why=String(O.why??'');t.subiu=/subiu/.test(why);t.desceu=/desceu/.test(why);}
  // títulos que defende
  try{const H=(state.compHistory??[]).filter(x=>x.year===state.year-1&&x.podium?.[0]===team);
    if(L&&H.some(x=>x.label===L.label))t.defende_liga=true;
    const cup=H.find(x=>!leagues.includes(x.label));if(cup){t.defende_taca=true;const a=cf50Arts(cf50Prova(cup.label));v.da_taca_def=a.da;v.a_taca_def=a.a;}}catch{}
  // calendário
  const cal=cf50Cal(),nx=cal.find(([d,g])=>!isPlayed(g)&&d>=state.today);
  if(nx){const dd=Math.round((nx[0]-state.today)/DAY),g=nx[1],o=g.home===team?g.away:g.home;
    t.prox_perto=dd<=7;v.prox_quando=dd<=0?'hoje':dd===1?'amanhã':'daqui a '+dd+' dias';v.prox_dias_txt=cf50N(Math.max(1,dd),'dia','dias');
    v.prox_txt=cf50Arts(cf50Prova(g.label)).a+', frente '+jrAo(o);}
  const eu=cal.map(x=>x[1]).find(g=>cf50Inter(g.label));if(eu){t.europa=true;v.a_eu=cf50Arts(cf50Prova(eu.label)).a;}
  if(t.meio){const cup=cal.map(x=>x[1]).find(g=>!isPlayed(g)&&cf50Cup(g.label));if(cup){t.taca_viva=true;v.na_taca_viva=cf50Arts(cf50Prova(cup.label)).na;}}
  try{const m=marketWindowOn(state.today);t.mercado=m>0;v.mercado_fim=m===1?'15 de outubro':'15 de janeiro';}catch{}
  try{t.clube_grande=clubStarValue(team)>=4;}catch{}
  try{const co=userCoach(),nat=co?.nationality;
    if(nat&&nat!==ctry){const before=(co.moves??[]).some(m=>m.to!=null&&m.to!==team&&clubs[m.to]&&countries[clubs[m.to].country]===ctry);if(!before){t.estrangeiro=true;v.pais_adj=CF50_ADJ[ctry]??'';}}}catch{}
  try{const c=nt21C();if(c){t.tambem_selecao=true;v.da_selecao=nt91De(c);}}catch{}
  F.S.k='ap';F.S.team=team;F.S.pv='Apresentação';F.S.fz=t.pre?'Pré-época':'Época a decorrer';
  F.S.hd='Apresentação do treinador · '+(t.pre?'pré-época':'época a decorrer');
  F.S.L=[['Clube',club(team)+(L?' · '+L.label:'')],['Altura',t.pre?'Pré-época'+(nx?' · 1.º jogo oficial a '+shortDate(nx[0]):''):'Época a decorrer'+(v.lugar?' · '+v.lugar+' lugar':'')],
    ['Objetivo',F.S.objL??v.obj??'—'],['Antecessor',A.prev??'—']];
  F.S.amb=t.clube_grande?'festa':'calma';F.S.tg={ap:1,pre:t.pre};F.S.prev=A.prev??null;
  return F;
}
apObjective=(prev=>function(){try{const O=ob47Of(state.team);if(O)return ob47Lc(ob47Txt(O));}catch{}return prev();})(apObjective);

// ---------- seleção ----------
const CF50_NTRIV=[['Portugal','Espanha'],['Argentina','Chile'],['Espanha','Itália'],['Portugal','Itália'],['Argentina','Brasil'],['França','Itália'],['Portugal','Angola'],['Angola','Moçambique'],['Suíça','Alemanha'],['Colômbia','Chile'],['Estados Unidos','México'],['Portugal','França'],['Espanha','Argentina']];
function cf50NtProva(E){return (NT92_C[E.k]?.s??E.k)+' '+E.y;}
function cf50NtHolder(E){
  try{const prev=Object.values(state.nt92.e).filter(x=>x.k===E.k&&x.y<E.y&&(x.ch||x.champion||x.w)).sort((a,b)=>b.y-a.y)[0];if(prev)return prev.ch??prev.champion??prev.w;}catch{}
  try{const H=NT92_H[E.k];if(H?.length)return String(H.at(-1)).split('|')[2];}catch{}
  return null;
}
function cf50NtF(E,f,c){
  const F={t:{},v:{},j:{},S:{}},t=F.t,v=F.v,opp=f.h===c?f.a:f.h;
  F.S.ctry=c;
  const prova=NT92_C[E.k]?.n+' '+E.y,A=cf50Arts(prova);
  Object.assign(v,{selecao:c,a_selecao:cf50CO(c),da_selecao:cf50CDo(c),clube:c,adv:opp,o_adv:cf50CO(opp),ao_adv:cf50CAo(opp),do_adv:cf50CDo(opp),prova,a_prova:A.a,na_prova:A.na,da_prova:A.da});
  t[E.k==='wm'?'mundial':E.k==='eu'?'europeu':E.k]=true;
  t.anfitriao=E.host===c;t.hoje=nt22DayN(f.d)===nt22DayN(state.today);t.rival=CF50_NTRIV.some(([a,b])=>(a===c&&b===opp)||(a===opp&&b===c));
  const ph=f.ph;
  if(ph==='g'){t.grupo=true;const gi=f.gi??0;v.fase=E.G?.length>1?'Grupo '+'AB'[gi]:'grupo';
    const mine=E.fx.filter(x=>x.ph==='g'&&(x.h===c||x.a===c));const played=mine.filter(x=>x.A!=null),left=mine.filter(x=>x.A==null);
    t.grupo1=played.length===0;t.jogou_grupo=played.length>=1;t.grupo_ultimo=left.length===1;
    try{const row=nt92Tab(E,gi).find(r=>r.c===c);v.g_pontos_txt=cf50N(row?.p??0,'ponto','pontos');}catch{}}
  else{t.ko=true;t.qf=ph==='qf';t.sf=ph==='sf';t.final=ph==='f';t.p3=ph==='p3';t.lugares=['sf58','p5','p7'].includes(ph);v.fase=cf50Lc(NT21_PH[ph]??'');}
  const pc=(()=>{try{return nt92Pow(E,c);}catch{return 0;}})(),po=(()=>{try{return nt92Pow(E,opp);}catch{return 0;}})();
  t.adv_forte=po-pc>=3;t.adv_fraco=pc-po>=3;
  const hold=cf50NtHolder(E);t.adv_detentor=hold===opp;t.nos_detentor=hold===c;
  const lastG=E.fx.filter(x=>x.A!=null&&(x.h===c||x.a===c)).sort((a,b)=>b.d-a.d)[0];
  if(lastG){const me=lastG.h===c?lastG.A:lastG.B,them=lastG.h===c?lastG.B:lastG.A,w=lastG.w??(me>them?c:me<them?(lastG.h===c?lastG.a:lastG.h):null);
    const o=lastG.h===c?lastG.a:lastG.h;t.ult_v=w===c;t.ult_d=w!=null&&w!==c;v.ult_adv=cf50CO(o);}
  try{const T=NT20_T[nt20Tier(c)];const S=nt21S();v.obj=cf50Lc(T.goal.replace(/\s*\(.*\)$/,''));t.obj_final=nt20Tier(c)===0&&!t.final;t.obj_grupos=nt20Tier(c)===2&&t.grupo;}catch{}
  // convocados
  try{const ro=(E.ro?.[c]??[]).map(x=>state.players[x.id??x.pid??x]).filter(Boolean);
    if(ro.length){
      const own=state.team!=null&&!unempSafe()?ro.filter(p=>clubs[p.team]&&owningClub(p.team)===owningClub(state.team)):[];
      if(own.length>=3){t.jog_clube=true;v.n_clube=own.length;v.do_meu_clube=jrDo(state.team);}
      const yg=[...ro].sort((a,b)=>(a.age??99)-(b.age??99))[0];if(yg&&(yg.age??99)<=21){F.j.jog_jovem={jog:yg.name,pid:yg.id};t.jog_jovem=true;v.idade_jog=yg.age;}
      const cp=[...ro].sort((a,b)=>(b.nt91?.c??0)-(a.nt91?.c??0))[0];if(cp&&(cp.nt91?.c??0)>=50){F.j.jog_cap={jog:cp.name,pid:cp.id};t.jog_cap=true;v.caps_jog=cp.nt91.c;}
      const gl=[...ro].sort((a,b)=>(b.nt91?.g??0)-(a.nt91?.g??0))[0];if(gl&&(gl.nt91?.g??0)>=30&&gl!==cp){F.j.jog_goleador={jog:gl.name,pid:gl.id};t.jog_goleador=true;v.golos_jog=gl.nt91.g;}
    }}catch{}
  let stg='';try{stg=nt22Stage(E,f);}catch{}
  F.S.k='nt';F.S.pv=cf50NtProva(E);F.S.fz=stg;F.S.hd=c+' × '+opp+' · '+F.S.pv+(stg?' · '+stg:'');
  F.S.c=c;F.S.opp=opp;F.S.d=f.d;F.S.ven=(()=>{try{const V=nt22Venue(E);return V?.name??V?.city??E.host??'';}catch{return E.host??'';}})();F.S.ek=E.k+E.y;
  F.S.L=[['Prova',F.S.pv+(stg?' · '+stg:'')],['Situação',t.grupo?(v.g_pontos_txt+' no '+v.fase):(cf50Lc(NT21_PH[ph]??''))],['Adversário',opp+(t.adv_detentor?' · detentor':'')+(t.rival?' · rival':'')],['Objetivo',v.obj??'—']];
  F.S.amb=t.final||t.rival?'tensa':'calma';F.S.tg={nt:1,final:t.final,rival:t.rival};
  return F;
}

// ---------- escolher as perguntas ----------
const CF50_W={
  pre:{abertura:10,final:10,meia:5,serie:6,volta:5,ida:3,grupo:3,detentor:3,europa:2,rival:3,vinganca:2,favorito:2,titulo:2,descida:3,objetivo:2,arranque:2,fim:3,grande:2,casa:1.5,adv:1,rotacao:1,gestao:1,fisico:1,neutro:1,treinador:1.5},
  post:{titulo:60,final:15,passou:8,eliminado:8,serie:8,ida:4,lideranca:6,descida:5,grupo:4,objetivo:4,resultado:2,jogador:1.5,disciplina:2,rival:2},
  ap:{obj:4,divisao:6,titulo:5,europa:2,calendario:1.5,mercado:1,clube:1.5,pais:3,selecao:3,meio:5},
  nt:{final:10,ko:6,lugares:4,grupo:3,arranque:4,adv:2,rival:3,resposta:2,objetivo:2,convocatoria:1.5,prova:1}};
function cf50Bind(T,F){if(!T)return null;for(const k of [...T.all,...T.any.flat()])if(F.j[k])return F.j[k];return null;}
function cf50Cands(cat,F,ctx,avoid,minSc){
  const B=IX_BANK[cat],T=CF50_TAG[cat]??{},out=[];if(!Array.isArray(B))return out;
  for(let i=0;i<B.length;i++){
    const t=T[i];if(t?.nunca)continue;if(t&&!cf50Ok(t,F))continue;if(F.t.hoje&&B[i].some(x=>/amanhã/i.test(String(x))))continue;const sc=t?.sc??0;if(sc<(minSc??0))continue;if(t?.tp&&avoid.has(t.tp))continue;
    const x=cf50Bind(t,F),c2={...ctx,...(x??{})};
    let bad=false;for(const s of B[i]){if(CF50_RX.test(ixFill(s,c2))){bad=true;break;}}if(bad)continue;
    out.push({i,sc,tp:t?.tp??null,x});
  }
  return out;
}
function cf50Take(cat,cands,W){
  if(!cands.length)return null;const s=ixState(),used=s.used[cat]??=[];
  let free=cands.filter(c=>!used.includes(c.i));if(!free.length){s.used[cat]=used.filter(i=>!cands.some(c=>c.i===i));free=cands;}
  const w=free.map(c=>Math.max(.01,W(c)));let r=Math.random()*w.reduce((a,b)=>a+b,0),k=0;
  for(;k<free.length-1;k++){if((r-=w[k])<0)break;}
  const c=free[k];s.used[cat].push(c.i);const it={cat,i:c.i,ord:ixShuffle(),tp:c.tp};if(c.x)it.x=c.x;return it;
}
const CF50_CWT={cw_forma:'forma',cw_baixo:'forma',cw_serie_v:'serie_res',cw_serie_d:'serie_res',cw_arbitro:'arbitro',cw_lesao:'lesao',cw_rumor:'rumor',cw_sair:'rumor',cw_idolo:'idolo'};
function cf50Items(sess,F){
  const k=sess.kind,ctx=sess.ctx,avoid=new Set(),items=[],W=CF50_W[k==='press_pre'?'pre':k==='press_post'?'post':k==='press_ap'?'ap':'nt'];
  const add=it=>{if(!it)return false;const tp=it.tp??CF50_CWT[it.cat];if(CF50_CWT[it.cat]&&tp&&avoid.has(tp))return false;items.push(it);if(tp)avoid.add(tp);return true;};
  const has=(cat,c)=>items.some(it=>it.cat===cat&&it.i===c.i);
  const main=(cat,min)=>cf50Take(cat,cf50Cands(cat,F,ctx,avoid,min).filter(c=>!has(cat,c)),c=>Math.pow(c.sc,1.5)*Math.pow(W[c.tp]??1,2));
  const gen=(cat,min)=>cf50Take(cat,cf50Cands(cat,F,ctx,avoid,min??0).filter(c=>!has(cat,c)),c=>1+c.sc);
  const old=sess.items??[],cw=old.filter(it=>/^cw_/.test(it.cat)),prom=old.filter(it=>/promessa/.test(it.cat));
  if(k==='press_pre'){
    add(main('imprensa_tema_antes',1))||add(gen('imprensa_antes',1))||add(gen('imprensa_antes'));
    const pv=cw.find(it=>it.cat==='cw_provoca');
    if(pv)add(pv);
    else if(cw[0]&&Math.random()<.6&&add(cw[0]));
    else add(Math.random()<.5?main('imprensa_tema_antes',1):null)||add(gen('imprensa_antes',1))||add(gen('imprensa_antes'));
    while(items.length<3&&add(gen('imprensa_antes')));
  }else if(k==='press_post'){
    const rc={v:'imprensa_vitoria',d:'imprensa_derrota',e:'imprensa_empate'}[F.S.r]??'imprensa_vitoria';
    add(main('imprensa_tema_depois',1))||add(gen(rc,1))||add(gen(rc));
    items.push(...prom);
    // não repete o que já se perguntou na antevisão deste jogo
    const pre=ixState().pre,asked=new Set((pre?.items??[]).map(it=>it.cat+'#'+it.i));
    for(let i=cw.length-1;i>=0;i--)if(asked.has(cw[i].cat+'#'+cw[i].i))cw.splice(i,1);
    const pol=cw.find(it=>/^cw_post_/.test(it.cat));
    if(pol)add(pol);
    else if(cw[0]&&Math.random()<.5&&add(cw[0]));
    else add(Math.random()<.5?main('imprensa_tema_depois',1):null)||add(gen(rc,1))||add(gen(rc));
    while(items.length<3&&add(gen(rc)));
  }else if(k==='press_ap'){
    const A=CF50.ap?.A??{};
    add(main('imprensa_tema_apresentacao',1));
    add(gen(A.exp?'ap_veterano':'ap_novato'));
    if(A.prev)add(gen('ap_anterior'));else add(main('imprensa_tema_apresentacao',1));
    add(gen('ap_estilo'));
    add(gen(F.t.meio?'ap_meio':'ap_plantel'));
    if(items.length<5)add(gen('ap_plantel'));
  }else{
    add(main('imprensa_selecao',1));
    add(main('imprensa_selecao',1));
    add(main('imprensa_selecao',1))||add(gen('imprensa_selecao',1));
  }
  return items.slice(0,k==='press_ap'?5:3).filter(Boolean);
}
function cf50Build(sess){
  const k=sess.kind;let F=null;
  if(k==='press_pre'){const f=ixNextOfficial();if(!f)return;F=cf50Pre(f);}
  else if(k==='press_post'){const g=CF50.post??state.matchSummary?.game??null;if(!g||!Number.isFinite(g.a))return;F=cf50Post(g);}
  else if(k==='press_ap'){const P=CF50.ap;if(!P)return;F=cf50Ap(P.team,P.A);}
  else if(k==='press_nt'){const P=CF50.nt;if(!P)return;F=cf50NtF(P.E,P.f,P.c);}
  if(!F)return;
  CF50.F=F;
  try{
    sess.ctx={...sess.ctx,...F.v};
    const old=sess.items??[],items=cf50Items(sess,F);
    if(items.length){
      const s=ixState();
      for(const it of old)if(!items.some(x=>x.cat===it.cat&&x.i===it.i)){const u=s.used[it.cat];if(u){const j=u.lastIndexOf(it.i);if(j>=0)u.splice(j,1);}}
      sess.items=items.map(({tp,...x})=>x);
    }
    sess.f50=F.S;
    cf50Press(sess,F);
  }finally{CF50.F=null;}
}
ixNew=(prev=>function(kind,title,cats,ctx){
  const sess=prev(kind,title,cats,ctx);
  if(['press_pre','press_post','press_ap','press_nt'].includes(kind)){try{cf50Build(sess);}catch(e){console.error(e);}}
  return sess;
})(ixNew);
mediaPanels=(prev=>function(game){CF50.post=game;try{return prev(game);}finally{CF50.post=null;}})(mediaPanels);
apOpenConf=(prev=>function(team,A){CF50.ap={team,A};try{return prev(team,A);}finally{CF50.ap=null;}})(apOpenConf);

// ---------- reações a sério (sem piadas) ----------
(()=>{
  IX_TXT.press[3]=['A prudência foi bem aceite. Os jornalistas perceberam que não querias alimentar polémicas.','Os jornalistas acharam que fugiste à pergunta.'];
  IX_TXT.locker[3]=['O grupo aceitou e seguiu em frente.','A tua autoridade ficou em causa. Há quem tenha reparado.'];
  IX_TXT.player[3]=['{jog} percebeu e saiu mais tranquilo.','{jog} sentiu que não levaste o assunto a sério.'];
  IX_TXT.board[3]=['A direção aceitou a tua prudência.','A direção achou que não estás a levar a reunião a sério.'];
  IX_TXT.fans[3]=['Os adeptos aceitaram a resposta.','Os adeptos acharam a resposta vaga.'];
  CW_PLAYER_TXT[3]=['{jog} percebeu que o treinador o quis proteger.','{jog} esperava outra resposta do treinador.'];
  CW_PROV_TXT[3]=['A resposta tranquila tirou força à provocação.','Os jornais acharam que fugiste à pergunta.'];
  CW_POST_TXT[3]=['A resposta discreta acalmou o ambiente.','Os jornais acharam a resposta vaga.'];
})();

// ---------- sala: fase no cabeçalho e ficha do momento ----------
pc23Room=(prev=>function(sess){
  const h=prev(sess),hd=sess?.f50?.hd;if(!hd)return h;
  return h.replace('</div><button class="pc-x"','<p class="pc50-ph">'+esc(hd)+'</p></div><button class="pc-x"');
})(pc23Room);
function cf50Box(sess){
  const L=sess?.f50?.L;if(!L?.length)return '';
  return '<section class="pc-box pc50-f"><h4>Ficha do momento</h4><dl>'+L.map(([k,v])=>'<dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd>').join('')+'</dl></section>';
}
pc23Game=(prev=>function(sess){return sess?.kind==='press_nt'?null:prev(sess);})(pc23Game);
function cf50Flag(c,sz){const u=nt22Flag(c);return u?'<img class="pc50-fl" src="'+u+'" alt="" style="width:'+sz+'px;height:'+sz+'px">':'';}
pc23Side=(prev=>function(sess){
  if(sess?.kind==='press_nt'){
    const S=sess.f50??{},c=S.c,o=S.opp;let h=cf50Box(sess);
    if(c&&o)h+='<section class="pc-box"><h4>Próximo jogo</h4><div class="pc-vs">'+cf50Flag(c,40)+'<em>×</em>'+cf50Flag(o,40)+'</div><p>'+esc(c)+' – '+esc(o)+'</p><small>'+esc(S.pv??'')+(S.d?' · '+esc(shortDate(S.d)):'')+(S.ven?' · '+esc(S.ven):'')+'</small></section>';
    try{const E=state.nt92.e[S.ek],f=E?.fx?.find(x=>x.ph==='g'&&(x.h===c||x.a===c));
      if(E&&f){const rows=nt92Tab(E,f.gi??0);h+='<section class="pc-box"><h4>'+(E.G.length>1?'Grupo '+'AB'[f.gi??0]:'Grupo')+'</h4><ul class="pc50-tab">'+rows.map((r,i)=>'<li'+(r.c===c?' class="me"':'')+'><b>'+(i+1)+'</b>'+cf50Flag(r.c,16)+'<span>'+esc(r.c)+'</span><em>'+r.j+' j · '+r.p+' pts</em></li>').join('')+'</ul></section>';}}catch{}
    return h;
  }
  return cf50Box(sess)+prev(sess);
})(pc23Side);

// ---------- conferência da seleção ----------
const CF50_NT_TXT=[['A federação gostou da serenidade.','A resposta soube a pouco aos jornalistas.'],
  ['A confiança passou para os adeptos da seleção.','A promessa pareceu exagerada. Vão cobrar-te.'],
  ['A firmeza caiu bem junto dos adeptos.','O tom duro não caiu bem na federação.'],
  ['A prudência foi bem aceite.','Os jornalistas acharam que fugiste à pergunta.']];
function cf50NtDay(day){
  const c=nt21C();if(!c||!state?.nt92?.e||state.match)return;
  const s=ixState();s.nt50??={};
  for(const x of [...s.pending])if(x.kind==='press_nt'&&x.nt50&&nt22DayN(x.nt50.due)<nt22DayN(day)){
    s.pending=s.pending.filter(y=>y!==x);
    const n=state.dailyNews?.find(m=>m.ix===x.id);
    if(n&&!n.answered){n.answered='Não foste à conferência de antevisão.';try{const S=nt21S();S.conf=Math.max(0,(S.conf??60)-1);}catch{}}
  }
  const dn=nt22DayN(day);
  for(const [ek,E] of Object.entries(state.nt92.e)){
    if(!NT92_C[E.k]||!Array.isArray(E.fx))continue;
    const i=E.fx.findIndex(f=>f.A==null&&(f.h===c||f.a===c)&&[dn,dn+1].includes(nt22DayN(f.d)));
    if(i<0)continue;
    const f=E.fx[i],key=ek+'|'+i;if(s.nt50[key])continue;s.nt50[key]=1;
    const opp=f.h===c?f.a:f.h;
    let sess=null;CF50.nt={E,f,c};
    try{sess=ixNew('press_nt','Conferência de antevisão · Seleção',[],{clube:c,adv:opp,opp:null,jog:'',jog2:'',pid:null,pid2:null});}finally{CF50.nt=null;}
    if(!sess?.items?.length)continue;
    sess.nt50={due:f.d,key,c,opp};s.pending.push(sess);s.ntLast=sess;
    pushNews({kind:'press23',mine:true,nt23:1,team:state.team,ix:sess.id,text:'Conferência de imprensa de antevisão do jogo '+(nt22DayN(f.d)===dn?'de hoje':'de amanhã')+' com '+cf50CO(opp)+' ('+cf50NtProva(E)+'). Os jornalistas esperam por ti na sala de imprensa da seleção.'});
    break;
  }
}
moodDay=(prev=>function(day){prev(day);try{cf50NtDay(day);}catch(e){console.error(e);}})(moodDay);
// as fases seguintes (final, 3.º lugar) nascem depois: volta a ver quando o calendário das seleções anda
nt92Tick=(prev=>function(day){prev(day);try{if(state&&!state.match&&state.today!=null)cf50NtDay(state.today);}catch(e){console.error(e);}})(nt92Tick);
ixFind=(prev=>function(id){const r=prev(id);if(r)return r;const L=ixState().ntLast;return L?.id===id?L:null;})(ixFind);
ixResolve=(prev=>function(sess,tone){
  if(sess?.kind!=='press_nt')return prev(sess,tone);
  const good=Math.random()<[.75,.6,.45,.5][tone];let nf=0,na=0;
  if(tone===0){nf=good?1:0;na=good?1:-1;}
  if(tone===1){nf=good?1:-1;na=good?3:-2;}
  if(tone===2){nf=good?1:-2;na=good?2:-2;}
  if(tone===3){nf=good?1:-1;na=good?0:-2;}
  const note=[nf?'Federação '+(nf>0?'+':'')+nf:'',na?'Adeptos da seleção '+(na>0?'+':'')+na:''].filter(Boolean).join(' · ')||'Sem efeito';
  return {good,fx:{nt50:{f:nf,a:na},note},text:CF50_NT_TXT[tone][good?0:1]};
})(ixResolve);
ixApply=(prev=>function(fx){
  if(!fx?.nt50)return prev(fx);
  try{const S=nt21S(),cf=nt23Cf();S.conf=Math.max(0,Math.min(100,(S.conf??60)+fx.nt50.f));cf.as=Math.max(0,Math.min(100,(cf.as??60)+fx.nt50.a));
    if(fx.nt50.f||fx.nt50.a)cf.L.push({d:state.today,t:'Conferência de imprensa: '+fx.note});}catch(e){console.error(e);}
})(ixApply);
ixModal=(prev=>function(){
  try{const sess=ixFind(ixOpen);
    if(sess?.kind==='press_nt')return pc23Room(sess).replace('<h2>Conferência de imprensa</h2>','<h2>Conferência de antevisão · Seleção</h2>').replace('aria-label="Conferência de imprensa"','aria-label="Conferência de antevisão da seleção"');}catch(e){console.error(e);}
  return prev();
})(ixModal);
newsButtons=(prev=>function(n){
  const h=prev(n);
  try{if(n?.ix!=null&&!n.answered&&typeof h==='string'){const x=ixFind(n.ix);if(x&&(x.kind==='press_nt'||x.kind==='press_ap'))return h.replace('>Responder</button>','>Ir à conferência ›</button>');}}catch{}
  return h;
})(newsButtons);
pc24Wall=(prev=>function(sess){
  if(sess?.kind!=='press_nt')return prev(sess);
  const c=sess.nt50?.c??nt21C(),fl=c?nt22Flag(c):null,comp=sess.f50?.pv??'';
  const T={fl:fl?'<div class="pw-t w"><img src="'+fl+'" alt=""></div>':'<div class="pw-t hm"><b>'+esc(c??'')+'</b></div>',
    nm:'<div class="pw-t w men"><b>'+esc(String(c??'').toUpperCase())+'</b></div>',comp:'<div class="pw-t w comp"><b>'+esc(comp)+'</b></div>',
    hm:'<div class="pw-t hm"><b>HOQUEI</b><small>MANAGER</small></div>',roll:'<div class="pw-t w roll"><b>ROLL<i>LINE</i></b></div>'};
  const seq=['fl','comp','nm','hm','fl','roll','comp','nm'];let rows='';
  for(let r=0;r<9;r++){let cells='';const off=(r*3)%seq.length;for(let i=0;i<15;i++)cells+=T[seq[(off+i)%seq.length]];rows+='<div class="pw-row'+(r%2?' odd':'')+'">'+cells+'</div>';}
  return '<div class="pc-scene pc24"><div class="pw-wall">'+rows+'</div><div class="pw-shade"></div><div class="pw-desk"><i class="pw-mic m1"></i><i class="pw-mic m2"></i><i class="pw-mic m3"></i><i class="pw-mic blue"></i></div></div>';
})(pc24Wall);

// ---------- artigo da assessoria de imprensa ----------
function cf50Coach(){try{const c=userCoach();return c?coachName(c):'O treinador';}catch{return 'O treinador';}}
function cf50Pick(a,seed){const r=lrRnd(seed)();return a[Math.floor(r*a.length)];}
function cf50Event(sess){
  const S=sess.f50??{},tg=S.tg??{},v=sess.ctx??{},k=sess.kind;
  if(k==='press_ap')return null;
  if(k==='press_nt')return 'do jogo com '+(v.o_adv??S.opp)+' '+(v.na_prova??'');
  const o=v.o_adv??'',no=S.pv&&!tg.liga?' '+cf50Arts(S.pv).na:'';
  if(k==='press_pre'){
    if(tg.final)return 'da final '+(v.da_prova??'');
    if(tg.serie&&v.jogo_n)return 'do jogo '+v.jogo_n+' '+(v.da_fase??'')+' com '+o;
    if(tg.volta)return 'da 2.ª mão com '+o+no;
    return 'do jogo com '+o+no;
  }
  if(tg.titulo)return 'da conquista '+(v.da_prova??'');
  if(tg.final_perdida)return 'da final perdida '+(v.da_prova??'');
  if(tg.eliminado)return 'da eliminação '+(v.na_prova??'');
  if(tg.passou&&S.os)return 'da passagem '+S.os.replace(/^os /,'aos ').replace(/^as /,'às ').replace(/^a /,'à ');
  const r=S.r;return (r==='v'?'da vitória sobre ':r==='d'?'da derrota com ':'do empate com ')+o;
}
function cf50Title(sess){
  const T=cf50Coach(),k=sess.kind,ev=cf50Event(sess),S=sess.f50??{},v=sess.ctx??{};
  const t0=sess.results?.[0]?.tone??0,seed='cf50t|'+sess.id;
  if(k==='press_ap'){const id=S.team,no=cf50No(id),ao=jrAo(id);return cf50Pick([[T+' apresentado com humildade '+no,T+' chega '+ao+' com os pés no chão'],[T+' chega '+ao+' com ambição',T+' promete lutar por tudo '+no],[T+' chega '+ao+' a exigir trabalho',T+' avisa que '+no+' ninguém tem lugar garantido'],[T+' apresentado '+no+' sem promessas',T+' prefere falar depois do trabalho feito']][t0],seed);}
  if(k==='press_post'){
    if(S.tg?.titulo)return cf50Pick([[T+' orgulhoso depois '+ev],[T+' quer mais depois '+ev],[T+' exige mais mesmo depois '+ev],[T+' dedica o troféu aos jogadores e aos adeptos']][t0],seed);
    return cf50Pick([[T+' sereno depois '+ev,T+' tranquilo depois '+ev],[T+' confiante depois '+ev,T+' promete mais depois '+ev],[T+' exigente depois '+ev,T+' cobra mais à equipa depois '+ev],[T+' discreto depois '+ev,T+' evita polémicas depois '+ev]][t0],seed);
  }
  return cf50Pick([[T+' sereno antes '+ev,T+' pede calma antes '+ev],[T+' confiante antes '+ev,T+' quer ganhar antes '+ev],[T+' exige concentração máxima antes '+ev,T+' quer a equipa no máximo antes '+ev],[T+' cauteloso antes '+ev,T+' prefere não fazer previsões antes '+ev]][t0],seed);
}
function cf50Article(n,s){
  const S=s.f50,J=s.j50??[],R=s.results??[];if(!S||!R.length)return null;
  const T=cf50Coach(),k=s.kind,ctx=s.ctx??{},M=s.m50??{n:J.length,o:[]},kk={press_pre:'pre',press_post:'post',press_ap:'ap',press_nt:'nt'}[k];
  const orgs=M.o.length?M.o:[...new Set(J.map(x=>x.o))];
  const lst=orgs.length>1?orgs.slice(0,-1).join(', ')+' e '+orgs.at(-1):orgs[0]??'';
  const nO=orgs.length;
  const fase=S.fz?cf50Fz(S.fz):'';
  let p1;
  if(k==='press_ap')p1='Na conferência de apresentação como novo treinador '+jrDo(S.team)+', '+T+' respondeu às perguntas de '+nO+' órgãos de comunicação social ('+lst+').';
  else if(k==='press_nt')p1='Na antevisão do jogo '+cf50CDo(S.c)+' frente '+cf50CAo(S.opp)+', a contar para o '+S.pv+(fase?' ('+fase+')':'')+', '+T+' respondeu às perguntas de '+nO+' órgãos de comunicação social ('+lst+').';
  else if(k==='press_pre')p1='Na antevisão do jogo '+jrDo(S.team)+' frente '+jrAo(S.opp)+', a contar '+(S.tg?.liga?'para '+cf50Arts(S.pv).a:'para '+cf50Arts(S.pv).a)+(fase?' ('+fase+')':'')+', '+T+' respondeu às perguntas de '+nO+' órgãos de comunicação social ('+lst+').';
  else{const [gf,ga]=S.res??[0,0],o=jrO(S.opp),r=S.r;
    const what=S.tg?.titulo?'Depois da conquista '+cf50Arts(S.pv).da+', com '+(r==='d'?'derrota por '+ga+'–'+gf:r==='e'?'empate a '+gf+'–'+ga:'vitória por '+gf+'–'+ga)+' frente '+jrAo(S.opp):
      r==='v'?'Depois da vitória por '+gf+'–'+ga+' sobre '+o:r==='d'?'Depois da derrota por '+ga+'–'+gf+' com '+o:'Depois do empate a '+gf+'–'+ga+' com '+o;
    p1=what+(S.tg?.titulo?'':', a contar para '+cf50Arts(S.pv).a+(fase?' ('+fase+')':''))+', '+T+' respondeu às perguntas de '+nO+' órgãos de comunicação social ('+lst+').';}
  const Q=x=>ixFill(x.q,ctx),A=x=>ixFill(x.a,ctx);
  const jn=i=>{const j=J[i];return j?(j.fem?'a jornalista ':'o jornalista ')+j.name:'um jornalista';};
  const p=[p1];
  const j0=J[0];p.push((j0?j0.sub:'A imprensa')+' escolheu o tema principal, com '+jn(0)+' a perguntar: «'+Q(R[0])+'» '+T+' respondeu: «'+A(R[0])+'»');
  const lead=['Depois, ','A seguir, ','Já '];
  for(let i=1;i<R.length;i++){const j=J[i],last=i===R.length-1;
    p.push((last&&R.length>2?'Por fim, ':lead[(i-1)%3])+(j?jn(i)+' ('+j.o+')':'um jornalista')+' quis saber: «'+Q(R[i])+'» A resposta: «'+A(R[i])+'»');}
  const reac=[...new Set(R.flatMap(x=>String(ixFill(x.t,ctx)).match(/[^.!?]+[.!?»]+/g)??[]).map(x=>x.trim()))].filter(x=>!/(-te|-ta|-to)\b|\b(te|tu|teu|tua|teus|tuas|contigo|ti)\b/i.test(x)).join(' ');
  const v=r40Verdict(R);
  p.push((reac?reac+' ':'')+['No geral, as palavras do treinador não caíram bem.','No geral, as reações ficaram divididas.','No geral, as palavras do treinador foram bem recebidas.'][v+1]);
  // efeitos somados
  const fx={team:0,fans:0,board:0,press:0};let nf=0,na=0;
  for(const x of R){for(const kk in fx)fx[kk]+=x.fx?.[kk]??0;if(x.fx?.nt50){nf+=x.fx.nt50.f;na+=x.fx.nt50.a;}}
  const nt=[nf?'Federação '+(nf>0?'+':'')+nf:'',na?'Adeptos da seleção '+(na>0?'+':'')+na:''].filter(Boolean).join(' · ');
  const prom=k==='press_pre'&&R.some(x=>x.tone===1);
  const amb={festa:'Ambiente de festa',tensa:'Sala cheia e tensa',calma:'Ambiente calmo'}[S.amb]??'Ambiente calmo';
  const h=cf50Title(s);
  return {h,p,o:j0?.o??'',oem:j0?.em??'',k:kk,team:S.team,opp:S.opp,c:S.c,home:S.home,away:S.away,pv:S.pv,fz:S.fz,d:S.d,ven:S.ven,nJ:J.length,nO,orgs,amb,fx,nt,prom,res:S.res??null};
}
// guarda o tom de cada resposta para o artigo
ixAnswer=(prev=>function(sess,pos){
  const it=sess?.items?.[sess?.step],n0=sess?.results?.length??0;
  const r=prev(sess,pos);
  try{if(it&&sess.results.length>n0){const x=sess.results[n0];x.tone=it.ord[pos];}}catch{}
  // a conferência depois do jogo não tem mensagem própria: o artigo sai logo
  try{if(sess?.done&&sess.kind==='press_post'&&sess.f50&&!sess.a50&&!state.dailyNews?.some(n=>n.ix===sess.id)){
    sess.a50=1;const A=cf50Article(null,sess);
    if(A){pushNews({kind:'press23',mine:true,team:state.team,subj:A.h,text:A.p.join(' '),cf50:A,b40:''});commit();}}}catch(e){console.error(e);}
  return r;
})(ixAnswer);
r40Conf=(prev=>function(n,s){
  const r=prev(n,s);
  try{if(s&&['press_pre','press_post','press_ap','press_nt'].includes(s.kind)&&s.f50){
    const A=cf50Article(n,s);if(A){CF50.art={src:n.id,a:A,nt:s.kind==='press_nt'};return {...r,subj:A.h,body:A.p.join(' ')};}}}catch(e){console.error(e);}
  return r;
})(r40Conf);
pushNews=(prev=>function(item){
  if(item&&CF50.art&&item.r40src===CF50.art.src){item={...item,cf50:CF50.art.a};if(CF50.art.nt)item.nt23=1;CF50.art=null;}
  return prev(item);
})(pushNews);
function cf50Html(n){
  const a=n.cf50;if(!a)return '';
  let who='',team=a.team;try{if(a.k==='nt')who='Assessoria de imprensa da federação';else who='Assessoria de imprensa '+jrDo(team);}catch{}
  const r=lrRnd('cf50a|'+n.id),fem=r()<.5,nm=(fem?CF50_PT_F:CF50_PT_M)[Math.floor(r()*10)]+' '+CF50_PT_L[Math.floor(r()*CF50_PT_L.length)];
  const ini=nm.split(' ').map(w=>w[0]).join('').slice(0,2);
  const vs=a.k==='ap'?'<div class="pc-vs">'+crestBadge(team,40)+'</div><p>'+esc(club(team))+'</p>':
    a.k==='nt'?'<div class="pc-vs">'+cf50Flag(a.c,34)+'<em>×</em>'+cf50Flag(a.opp,34)+'</div><p>'+esc(a.c)+' – '+esc(a.opp)+'</p>':
    '<div class="pc-vs">'+crestBadge(a.home,34)+(a.res?'<b>'+esc((a.home===team?a.res:[...a.res].reverse()).join(' – '))+'</b>':'<em>×</em>')+crestBadge(a.away,34)+'</div><p>'+esc(club(a.home))+' – '+esc(club(a.away))+'</p>';
  const fx=a.k==='nt'?(a.nt?'<span class="n">'+esc(a.nt)+'</span>':''):ixFxChips(a.fx,{});
  const row=(k,v)=>v?'<dt>'+esc(k)+'</dt><dd>'+v+'</dd>':'';
  const side='<aside class="cf50-side"><h5>'+(a.k==='ap'?'Apresentação':'Jogo')+'</h5>'+vs+'<dl>'+
    (a.k==='ap'?row('Altura',esc(a.fz??'')):row('Prova',esc(a.pv??''))+row('Fase',esc(a.fz??'')))+row('Data',a.d?esc(shortDate(a.d)):'')+row('Pavilhão',esc(a.ven??''))+
    row('Jornalistas',String(a.nJ))+row('Órgãos',esc((a.orgs??[]).join(', ')))+row('Ambiente',esc(a.amb??''))+
    row('Efeitos','<span class="ix-fx">'+(fx||'<span class="n">Sem efeito</span>')+'</span>')+
    (a.k==='pre'||a.prom?row('Promessa',a.prom?'Disseste que vais ganhar. Vão lembrar-se.':'Sem promessas.'):'')+'</dl></aside>';
  return '<div class="cf50"><div class="cf50-from"><span class="cf50-av">'+esc(ini)+'</span><div><b>'+esc(nm)+'</b><small>'+esc(who)+'</small></div></div>'+
    '<p class="cf50-intro">Achei que querias ver este artigo publicado '+esc(a.oem||'na imprensa')+' sobre a conferência de imprensa.</p>'+
    '<div class="cf50-grid"><article class="cf50-art">'+(a.o?'<span class="cf50-src">'+esc(a.o)+'</span>':'')+'<h4>'+esc(a.h)+'</h4>'+a.p.map(x=>'<p>'+esc(x)+'</p>').join('')+'</article>'+side+'</div></div>';
}
ibCard=(prev=>function(n){
  if(n?.cf50){try{return cf50Html(n);}catch(e){console.error(e);return '';}}
  return prev(n);
})(ibCard);
renderView=(prev=>function(){
  prev();
  try{const el=document.querySelector('.ib-read[data-ib-open]');if(!el)return;
    const n=state.dailyNews?.find(x=>x.id===Number(el.dataset.ibOpen));if(!n?.cf50)return;
    const b=el.querySelector('.ib-body');if(!b)return;
    b.querySelectorAll(':scope > p').forEach(p=>{if(!p.classList.contains('news-answer'))p.remove();});
    const t=b.querySelector(':scope > .cf50');if(t&&b.firstElementChild!==t)b.prepend(t);}catch(e){console.error(e);}
})(renderView);
"""

CSS = r"""
/* V6.50 · conferências com sentido */
.pc-ov .pc50-ph{margin:4px 0 0;font-size:.82rem;color:#ffd56e;letter-spacing:.02em}
.pc-ov .pc50-f dl{display:grid;grid-template-columns:auto 1fr;gap:3px 10px;margin:0;font-size:.82rem}
.pc-ov .pc50-f dt{color:#9aa6bd;font-weight:600}
.pc-ov .pc50-f dd{margin:0;color:#e9edf5}
.pc-ov .pc50-fl{border-radius:3px;vertical-align:middle}
.pc-ov .pc50-tab{list-style:none;margin:0;padding:0;font-size:.8rem}
.pc-ov .pc50-tab li{display:grid;grid-template-columns:18px 18px 1fr auto;gap:6px;align-items:center;padding:2px 0}
.pc-ov .pc50-tab li.me{color:#ffd56e}
.pc-ov .pc50-tab em{font-style:normal;color:#9aa6bd}
.ib-body .cf50{margin:0 0 12px}
.ib-body .cf50-from{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.ib-body .cf50-av{width:34px;height:34px;border-radius:50%;background:#1b2540;border:1px solid #ffd56e55;display:grid;place-items:center;font-weight:700;color:#ffd56e;font-size:.82rem}
.ib-body .cf50-from small{display:block;color:#9aa6bd}
.ib-body .cf50-intro{margin:4px 0 10px;color:#c9d1e0}
.ib-body .cf50-grid{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:14px;align-items:start}
.ib-body .cf50-art{background:#f4f1ea;color:#1d1d1d;border-radius:10px;padding:14px 18px 10px}
.ib-body .cf50-art h4{font-size:1.25rem;line-height:1.25;margin:6px 0 10px;color:#111;text-transform:none}
.ib-body .cf50-art p{margin:0 0 9px;line-height:1.5;color:#222}
.ib-body .cf50-src{display:inline-block;background:#0f6f68;color:#fff;font-weight:700;font-size:.74rem;padding:2px 8px;border-radius:4px;letter-spacing:.03em}
.ib-body .cf50-side{background:#121a2b;border:1px solid #ffffff14;border-radius:10px;padding:10px 12px;font-size:.82rem}
.ib-body .cf50-side h5{margin:0 0 6px;color:#ffd56e;text-transform:uppercase;font-size:.74rem;letter-spacing:.06em}
.ib-body .cf50-side .pc-vs{display:flex;align-items:center;justify-content:center;gap:8px;margin:4px 0}
.ib-body .cf50-side .pc-vs b{font-size:1.1rem}
.ib-body .cf50-side .pc-vs em{font-style:normal;color:#9aa6bd}
.ib-body .cf50-side>p{text-align:center;margin:0 0 8px;color:#e9edf5}
.ib-body .cf50-side dl{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;margin:0}
.ib-body .cf50-side dt{color:#9aa6bd;font-weight:600}
.ib-body .cf50-side dd{margin:0;color:#e9edf5}
.ib-body .cf50-side .ix-fx{display:flex;flex-wrap:wrap;gap:4px}
.ib-body .cf50-side .pc50-fl{border-radius:3px}
@media (max-width:1250px){.ib-body .cf50-grid{grid-template-columns:1fr}}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
