"""V6.51 · Dia de jogo ao jeito do FM (prévia aprovada `versoes/previa_palestras.html`, «1A, 2A, 3A» e «tudo ok»;
pedido do utilizador com 4 imagens do FM24 e a imagem do balneário; ideias do CM4 lido no REA: estado de cada jogador
antes da palestra, reação de cada um à frase, efeito só nesse jogo):
1 Tática › 2 Ficha de jogo › 3 Balneário antes do jogo › 4 Balneário ao intervalo › 5 Balneário no fim do jogo ›
6 Conferência de imprensa em janela própria com animação › 7 Folha do jogo › «Continuar ›» volta à Caixa de correio.
- fundo do balneário (`base/balneario/balneario.webp`): camisolas pintadas com a cor do clube (máscara
  `camisolas_mascara.png`) e emblema na moldura do fundo (3A); na ficha de jogo fica escurecido;
- ficha de jogo: o adjunto sobre o adversário (alterações face ao último jogo, como joga, a vigiar, conselho com
  «Fazer isso» que põe uma instrução individual só neste jogo, ausências), folha oficial em papel, adeptos nas
  redes, casas de apostas e a conferência de antevisão;
- balneário (antes, intervalo, fim): cartões com o estado de cada jogador e o motivo, papel no grupo, nota e golos;
  «Falar com» Toda a equipa · Cinco inicial · Suplentes · Um jogador (1A); tom Calmo/Confiante/Exigente/
  Apaixonado (2A); o adjunto recomenda uma frase; frases pelo jogo em `base/palestras/*.txt` com condições;
  antes e ao intervalo o estado conta só neste jogo (Motivado/Focado +2%, Confiante +1%, Ansioso, Descontraído a
  mais, Frustrado, Desmotivado −2%, Furioso −3%); no fim muda a confiança para os próximos jogos;
- conferência depois do jogo numa janela com animação (luzes, flashes, jornalista que levanta a mão, pergunta
  escrita, respostas, efeitos a voar) e, a seguir, a folha do jogo com estatística, notas, balneário e a análise da
  conferência; só o «Continuar ›» em cima; sai a palestra antiga do resumo."""
import base64
import json
import pathlib
import re
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


IMG = "data:image/webp;base64," + base64.b64encode((ROOT / "base" / "balneario" / "balneario.webp").read_bytes()).decode()
MASK = "data:image/png;base64," + base64.b64encode((ROOT / "base" / "balneario" / "camisolas_mascara.png").read_bytes()).decode()

MOMENTOS = {"antes", "intervalo", "fim"}
TIPOS = {"calma", "divertir", "exigir", "aviso", "confianca", "coragem", "adeptos", "trofeu", "vinganca", "elogio",
         "consolo", "desilusao", "objetivo", "capitao"}


def ler(nome):
    out = {m: [] for m in MOMENTOS}
    vistos = set()
    for n, linha in enumerate((ROOT / "base" / "palestras" / nome).read_text(encoding="utf-8").splitlines(), 1):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        partes = [p.strip() for p in linha.split("|")]
        if len(partes) != 3:
            sys.exit(f"{nome}:{n}: são precisas 3 partes (momento | tipo | frase)")
        m, k, q = partes
        if m not in MOMENTOS or k not in TIPOS:
            sys.exit(f"{nome}:{n}: momento ou tipo desconhecido ({m}, {k})")
        cond = ""
        mm = re.match(r"^\[([^\]]*)\]\s*", q)
        if mm:
            cond, q = mm.group(1), q[mm.end():]
        if (m, q) in vistos:
            sys.exit(f"{nome}:{n}: frase repetida")
        vistos.add((m, q))
        out[m].append([k, cond, q])
    return out


PL = {"team": ler("balneario.txt"), "jog": ler("jogador.txt")}

JS = r"""
// ===== V6.51 · Dia de jogo: balneário com fundo, palestras pelo jogo, conferência em janela própria e folha do jogo =====
const BL51={img:'__IMG__',mask:'__MASK__',fr:{x:967,y:194,w:255,h:97},c:{},busy:{}};
const PL51=__PL__;
(()=>{for(const g of ['team','jog'])for(const m in PL51[g])PL51[g][m]=PL51[g][m].map(([k,c,q])=>({k,T:c?cf50Parse(c):null,q}));})();
// ---------- estados ----------
Object.assign(LR_ST,{focado:['Focado','g',2],ansioso:['Ansioso','y',-2],frustrado:['Frustrado','y',-2],furioso:['Furioso','r',-3]});
LR_ST.descontraido=['Descontraído a mais','y',-2];LR_ST.desmotivado=['Desmotivado','r',-2];
LR_ST.nervoso=['Ansioso','y',-2];LR_ST.irritado=['Furioso','r',-3];
const L51N=s=>s==='nervoso'?'ansioso':s==='irritado'?'furioso':LR_ST[s]?s:'sereno';
const L51_TY={trofeu:'Troféu',coragem:'Coragem',adeptos:'Adeptos',exigir:'Exigir',calma:'Acalmar',vinganca:'Desforra',divertir:'Sem pressão',confianca:'Confiança',aviso:'Avisar',elogio:'Elogiar',desilusao:'Desilusão',objetivo:'Objetivo',consolo:'Consolar',capitao:'Capitão'};
// reação: tipo de frase × estado → [[novo estado, probabilidade]]
const L51_T={
 calma:{ansioso:[['sereno',.65],['focado',.15]],frustrado:[['sereno',.55]],furioso:[['sereno',.45]],desmotivado:[['sereno',.35]],motivado:[['sereno',.2]]},
 divertir:{ansioso:[['sereno',.6]],sereno:[['confiante',.3],['descontraido',.15]],confiante:[['descontraido',.35]],focado:[['descontraido',.25]],frustrado:[['sereno',.3]]},
 exigir:{descontraido:[['focado',.65]],sereno:[['focado',.45],['motivado',.15]],confiante:[['focado',.4]],ansioso:[['furioso',.15]],frustrado:[['motivado',.3],['furioso',.3]],desmotivado:[['motivado',.25],['furioso',.35]]},
 aviso:{descontraido:[['focado',.7]],confiante:[['focado',.45]],sereno:[['focado',.4]],motivado:[['focado',.3]]},
 confianca:{ansioso:[['confiante',.5],['sereno',.2]],desmotivado:[['motivado',.4],['sereno',.3]],sereno:[['confiante',.5]],frustrado:[['confiante',.35]],confiante:[['descontraido',.15]],focado:[['confiante',.2]]},
 coragem:{ansioso:[['motivado',.4]],sereno:[['motivado',.5]],desmotivado:[['motivado',.4]],descontraido:[['motivado',.4]],confiante:[['motivado',.4]],frustrado:[['motivado',.3]]},
 adeptos:{sereno:[['motivado',.55]],confiante:[['motivado',.45]],desmotivado:[['motivado',.35]],ansioso:[['motivado',.2]],descontraido:[['motivado',.35]]},
 trofeu:{sereno:[['motivado',.5]],confiante:[['motivado',.5]],focado:[['motivado',.3]],ansioso:[['motivado',.15]],descontraido:[['focado',.3]]},
 vinganca:{sereno:[['motivado',.5]],confiante:[['motivado',.45]],descontraido:[['focado',.5]],frustrado:[['motivado',.35]]},
 elogio:{sereno:[['confiante',.55]],ansioso:[['confiante',.4]],frustrado:[['sereno',.4]],desmotivado:[['sereno',.4]],motivado:[['confiante',.3]],focado:[['confiante',.3]],confiante:[['descontraido',.2]]},
 consolo:{desmotivado:[['sereno',.55]],frustrado:[['sereno',.5]],furioso:[['sereno',.35]],ansioso:[['sereno',.4]]},
 desilusao:{descontraido:[['focado',.55]],confiante:[['focado',.3],['frustrado',.2]],sereno:[['focado',.35],['frustrado',.25]],ansioso:[['desmotivado',.4]],frustrado:[['furioso',.35],['motivado',.2]],motivado:[['frustrado',.3]]},
 objetivo:{sereno:[['focado',.5]],descontraido:[['focado',.5]],confiante:[['focado',.35]],ansioso:[['focado',.2]]},
 capitao:{ansioso:[['sereno',.45]],sereno:[['motivado',.35]],desmotivado:[['motivado',.4]],descontraido:[['focado',.4]],frustrado:[['sereno',.4]]}
};
const L51_TONES=[['calmo','Calmo'],['confiante','Confiante'],['exigente','Exigente'],['apaixonado','Apaixonado']];
const L51_TF={calmo:{calma:1.25,divertir:1.2,consolo:1.25,elogio:1.1,exigir:.6,desilusao:.7,coragem:.8,adeptos:.8},
 confiante:{confianca:1.25,elogio:1.15,objetivo:1.1,trofeu:1.1,vinganca:1.05},
 exigente:{exigir:1.25,aviso:1.2,desilusao:1.15,objetivo:1.1,elogio:.6,calma:.7,divertir:.5,consolo:.55},
 apaixonado:{adeptos:1.3,coragem:1.25,trofeu:1.2,vinganca:1.2,calma:.6,consolo:.8,aviso:.9}};
const L51_SAY={motivado:['Bate palmas','Levanta-se de punhos cerrados','Grita «vamos!»'],focado:['Acena, concentrado','Olhar fixo, em silêncio'],confiante:['Sorri, confiante','Acena, convencido'],sereno:['Respira fundo','Mais tranquilo'],ansioso:['Mexe nas joelheiras, nervoso','Fica mais tenso'],descontraido:['Já acha o jogo ganho','Sorri demasiado'],frustrado:['Abana a cabeça','Suspira'],desmotivado:['Olha para o chão','Desanimado'],furioso:['Não gostou do tom','Responde entre dentes','Atira a garrafa de água ao chão']};
const L51_ADV={calma:'Eu começava por acalmá-los.',divertir:'Tirava-lhes a pressão.',exigir:'Eu exigia mais deles.',aviso:'Eu avisava-os.',confianca:'Precisam de ouvir que acreditas neles.',coragem:'Precisam de coragem.',adeptos:'Falava-lhes dos adeptos.',trofeu:'Lembrava-lhes o que está em jogo.',vinganca:'Lembrava-lhes o último jogo.',elogio:'Merecem ouvir um elogio.',consolo:'Agora precisam de apoio, não de críticas.',desilusao:'Eu dizia-lhes que não estou satisfeito.',objetivo:'Lembrava-lhes o objetivo.',capitao:'Deixava o capitão falar.'};
const L51_ADV1={calma:'Eu acalmava-o.',divertir:'Tirava-lhe a pressão.',exigir:'Eu exigia mais dele.',aviso:'Eu avisava-o.',confianca:'Precisa de ouvir que acreditas nele.',coragem:'Precisa de coragem.',adeptos:'Falava-lhe dos adeptos.',trofeu:'Lembrava-lhe o que está em jogo.',vinganca:'Lembrava-lhe o último jogo.',elogio:'Merece ouvir um elogio.',consolo:'Agora precisa de apoio, não de críticas.',desilusao:'Eu dizia-lhe que não estou satisfeito.',objetivo:'Lembrava-lhe o objetivo.',capitao:'Pedia-lhe que falasse com o grupo.'};
const L51_FX='O estado de cada jogador conta só neste jogo: Motivado e Focado +2%, Confiante +1%, Ansioso, Descontraído a mais, Frustrado e Desmotivado −2%, Furioso −3%.';
// estado antes do jogo: os mesmos motivos de sempre, com «Focado» e os nomes novos
lrState=(prev=>function(p,ctx,r){
  let [s,w]=prev(p,ctx,r);s=L51N(s);
  try{
    const conc=attrOf(p,'Concentração',10),lead=attrOf(p,'Liderança',10);
    if(s==='sereno'&&!ctx.friendly&&(ctx.big||ctx.diff<=-.6)&&(conc>=13||lead>=14)){s='focado';w=[ctx.big?'Jogo grande · concentrado':'Adversário forte · concentrado'];}
    else if(s==='motivado'&&conc>=15&&r()<.4)s='focado';
  }catch{}
  return [s,w];
})(lrState);
function l51Opts(k,s,tone,capF){
  const f=(L51_TF[tone]??{})[k]??1;
  let o=(L51_T[k]?.[s]??[]).map(([to,p])=>[to,LR_ST[to][2]>LR_ST[s][2]?Math.min(.95,p*f*(k==='capitao'?capF:1)):Math.min(.95,p*(2-f))]);
  if(tone==='exigente'&&(s==='desmotivado'||s==='frustrado'))o=o.map(([t,p])=>[t,t==='furioso'?Math.min(.9,p*1.3):p]);
  return o;
}
function l51React(k,s,tone,p,r,capF){
  const o=l51Opts(k,s,tone,capF),x=r();let acc=0,to=s;
  for(const [t,pr] of o){acc+=pr;if(x<acc){to=t;break;}}
  try{if(to==='furioso'&&attrOf(p,'Disciplina',10)>=14)to=s;if(LR_ST[to][2]<LR_ST[s][2]&&attrOf(p,'Liderança',10)>=15&&r()<.5)to=s;}catch{}
  return to;
}
function l51Ev(k,ids,st,tone,capF){let s=0;for(const id of ids){const m=L51N(st[id]);for(const [t,p] of l51Opts(k,m,tone,capF))s+=p*(LR_ST[t][2]-LR_ST[m][2]);}return s;}
function l51CapF(cap){try{const L=attrOf(state.players[cap],'Liderança',10);return L>=14?1.2:L>=10?1:.6;}catch{return 1;}}
function l51Pct(v){return (v>0?'+':v<0?'−':'')+Math.abs(Math.round(v*10)/10).toFixed(1).replace('.',',')+'%';}
function l51Avg(ids,st){const v=ids.map(id=>LR_ST[L51N(st[id])][2]);return v.length?v.reduce((a,b)=>a+b,0)/v.length:0;}
function l51Conf(s){return Math.round(LR_ST[L51N(s)][2]*1.5);}
function l51Nota(n){return n==null?'':(Math.round(n*10)/10).toFixed(1).replace('.',',');}
function l51Golos(g){return ['zero','um','dois','três','quatro','cinco','seis'][g]??String(g);}
function l51Words(team,opp){
  const v={clube:club(team),clube_id:team};
  if(opp!=null)Object.assign(v,{adv:club(opp),adv_id:opp,o_adv:jrO(opp),do_adv:jrDo(opp),ao_adv:jrAo(opp)});
  return v;
}
// ---------- papel no grupo e posição ----------
const L51LD={k:'',s:new Set()};
function l51Leaders(ids){
  const k=ids.join(',');if(L51LD.k===k)return L51LD.s;
  let s=[];try{s=ids.map(id=>state.players[id]).filter(Boolean).map(p=>[p.id,attrOf(p,'Liderança',10)]).filter(x=>x[1]>=14).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>x[0]);}catch{}
  L51LD.k=k;L51LD.s=new Set(s);return L51LD.s;
}
function l51Role(p,cap,ids){
  const L=[];if(p.id===cap)L.push('Capitão');
  if(ids&&l51Leaders(ids).has(p.id))L.push('Líder da equipa');
  if(L.length)return L.join(' · ');
  let s='';try{s=stOf(p);}catch{}
  return s==='chave'?'Jogador de grande influência':s==='titular'?'Jogador influente':'Outros jogadores';
}
function l51Pos(five){
  const o={};
  try{const fp=five.map(id=>state.players[id]).filter(Boolean),sl=tqAssign(state.tactic,fp);if(fp[0])o[fp[0].id]='GR';for(const s of sl??[])if(s?.p)o[s.p.id]=s.short;}catch{}
  return o;
}
function l51PTags(p,o){
  const t={},role=p.role;
  t.gr=role==='GR';t.campo=!t.gr;t.avancado=role==='Avancado';t.defesa=role==='DefesaMedio';
  t.cinco=o.five.includes(p.id);t.banco=!t.cinco;t.capitao=p.id===o.cap;
  t.lider=l51Leaders([...o.five,...o.bench]).has(p.id);
  t.jovem=(p.age??25)<=20;t.veterano=(p.age??25)>=32;t[L51N(o.st[p.id])]=true;
  let f=0;try{f=playerForm(p);}catch{}t.em_forma=f>=2;t.sem_forma=f<=-2;
  if(o.m!=='antes'){
    const R=o.rt?.[p.id];
    if(R){t.jogou=true;t.nota_alta=R.r>=7.5;t.nota_baixa=R.r<=6.2;t.marcou=R.g>=1;t.bisou=R.g>=2;t.hattrick=R.g>=3;t.defesas=t.gr&&(R.sv??0)>=5;t.sofreu_muitos=t.gr&&(o.ga??0)>=5;}
    else t.nao_jogou=true;
    const c=o.cards?.[p.id];if(c){t.azul=c.includes('blue');t.vermelho=c.includes('red');}
    t.melhor=o.best===p.id;
  }
  return t;
}
// ---------- frases pelo jogo ----------
function l51Lines(m,F,extra,seed,ind,words){
  const L=(ind?PL51.jog:PL51.team)[m]??[],T={t:{...(F?.t??{}),...extra}},W={...(F?.v??{}),...(words??{})},r=lrRnd(seed),by={};
  for(const x of L){
    if(!cf50Ok(x.T,T))continue;
    let q=x.q;try{q=ixFill(q,W);}catch{}
    if(/\{[A-Za-z_]+\}/.test(q))continue;
    const sc=(x.T?.sc??0)+(x.T?.all??[]).reduce((s,k)=>s+(L51_W[k]??0),0)+r()*.5;
    if(!by[x.k]||by[x.k].sc<sc)by[x.k]={q,k:x.k,sc};
  }
  return Object.values(by).sort((a,b)=>b.sc-a.sc).slice(0,ind?5:7);
}
// peso das situações raras na escolha das frases (um título pesa mais do que «ganhámos»)
const L51_W={titulo:4,final_perdida:4,eliminado:3,passou:2,final:2,meia:1,reviravolta:2,goleada:1.5,goleada_d:1.5,lider_ganha:2,lider_perdida:2,entrou_descida:2,saiu_descida:2,surpresa_v:1.5,surpresa_d:1.5,rival:1.5,vinganca:1.5,perdeu_vantagem:2,hattrick:2,bisou:1,melhor:1.5,vermelho:2,vermelho_1p:2,sofreu_fim_1p:1,agg_atras:2,agg_frente:1.5,agg_empate:1.5,particular:1};
// ---------- fundo do balneário (camisolas na cor do clube, emblema na moldura) ----------
function bl51Rgb(team){
  let c='';try{c=(clubTints.get(team)??crestTint(team))?.club??'';}catch{}
  const cv=document.createElement('canvas').getContext('2d');cv.fillStyle='#2b3a4f';cv.fillStyle=c||'#2b3a4f';
  const h=cv.fillStyle;let rgb=[43,58,79];
  if(/^#[0-9a-f]{6}$/i.test(h))rgb=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
  else{const m=h.match(/\d+(\.\d+)?/g);if(m)rgb=m.slice(0,3).map(Number);}
  const mx=Math.max(...rgb,1),k=Math.min(1.6,Math.max(1,200/mx));
  return rgb.map(v=>Math.min(255,Math.round(v*k)));
}
function bl51Load(src){return new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src;});}
async function bl51Make(team,rgb){
  const [bg,mk]=await Promise.all([bl51Load(BL51.img),bl51Load(BL51.mask)]);if(!bg)return null;
  let crest=null;try{const src=pc23Crest(team);if(src)crest=await bl51Load(src);}catch{}
  const W=bg.width,H=bg.height,cv=document.createElement('canvas');cv.width=W;cv.height=H;
  const g=cv.getContext('2d',{willReadFrequently:true});g.drawImage(bg,0,0);
  if(mk){const m=document.createElement('canvas');m.width=W;m.height=H;const mg=m.getContext('2d',{willReadFrequently:true});mg.drawImage(mk,0,0,W,H);
    const D=g.getImageData(0,0,W,H),M=mg.getImageData(0,0,W,H).data,d=D.data;
    for(let i=0;i<d.length;i+=4){const a=M[i]/255;if(!a)continue;const l=(0.3*d[i]+0.59*d[i+1]+0.11*d[i+2])/255,k=Math.pow(l/0.86,1.25);
      for(let j=0;j<3;j++){const t=Math.min(255,rgb[j]*k);d[i+j]=d[i+j]*(1-a)+t*a;}}
    g.putImageData(D,0,0);}
  const f=BL51.fr,gr=g.createLinearGradient(f.x,f.y,f.x+f.w,f.y+f.h);
  gr.addColorStop(0,'rgb('+rgb.map(v=>v*.35|0)+')');gr.addColorStop(1,'rgb('+rgb.map(v=>v*.12|0)+')');
  g.fillStyle=gr;g.fillRect(f.x,f.y,f.w,f.h);
  if(crest&&crest.width){const s=Math.min(f.h*.82/crest.height,f.w*.5/crest.width),cw=crest.width*s,ch=crest.height*s;g.drawImage(crest,f.x+(f.w-cw)/2,f.y+(f.h-ch)/2,cw,ch);}
  g.strokeStyle='rgba(255,213,110,.35)';g.lineWidth=1;g.strokeRect(f.x+4.5,f.y+4.5,f.w-9,f.h-9);
  return cv.toDataURL('image/jpeg',.86);
}
function bl51Apply(){
  const els=[...document.querySelectorAll('[data-bl51]')];if(!els.length)return;
  for(const el of els){
    const team=Number(el.dataset.bl51);if(!Number.isFinite(team))continue;
    const rgb=bl51Rgb(team),key=team+'|'+rgb.join(',');
    if(BL51.c[key]){el.style.backgroundImage='url('+BL51.c[key]+')';continue;}
    // enquanto a cor não chega, a imagem simples
    el.style.backgroundImage='url('+BL51.img+')';
    if(BL51.busy[key])continue;BL51.busy[key]=1;
    bl51Make(team,rgb).then(u=>{if(!u)return;BL51.c[key]=u;for(const e of document.querySelectorAll('[data-bl51="'+team+'"]'))e.style.backgroundImage='url('+u+')';}).catch(e=>console.error(e));
  }
  // a cor do emblema pode chegar depois: tenta outra vez
  if(!BL51.retry){BL51.retry=setTimeout(()=>{BL51.retry=null;try{for(const el of document.querySelectorAll('[data-bl51]')){const t=Number(el.dataset.bl51),k=t+'|'+bl51Rgb(t).join(',');if(!BL51.c[k]&&!BL51.busy[k]){bl51Apply();break;}}}catch{}},900);}
}
// ---------- sala (antes, intervalo, fim) ----------
// o: {m, five, bench, st, why, R, F, extra, cap, seed, chips, title, rt, cards, best, ga, fx}
function l51Aud(o){const R=o.R;return R.aud==='sala'?[...o.five,...o.bench]:R.aud==='cinco'?o.five.slice():R.aud==='supl'?o.bench.slice():(R.sel!=null?[R.sel]:[]);}
function l51Spoke(R){return R.aud==='ind'?R.spoke['ind:'+R.sel]:(R.spoke[R.aud]||(R.aud!=='sala'&&R.spoke.sala)||(R.aud==='sala'&&(R.spoke.cinco||R.spoke.supl)));}
function l51CurLines(o){
  const R=o.R;
  if(R.aud!=='ind')return l51Lines(o.m,o.F,{...o.extra,particular:!!o.friendly},o.seed+'|'+o.m,false,{cap:o.capName});
  if(R.sel==null)return [];
  const p=state.players[R.sel];if(!p)return [];
  const pt=l51PTags(p,o),g=o.rt?.[p.id]?.g??0;
  return l51Lines(o.m,o.F,{...o.extra,...pt,particular:!!o.friendly},o.seed+'|'+o.m+'|'+p.id,true,{golos:l51Golos(g)});
}
function l51Card(o,id,pos){
  const p=state.players[id];if(!p)return '';const R=o.R,s=L51N(o.st[id]),L=LR_ST[s],lr=R.last[id],why=(o.why?.[id]??[]);
  const W=Array.isArray(why)?why.join(' · '):String(why??'');
  const rt=o.rt?.[id],n=rt?.r,g=rt?.g??0,c=o.cards?.[id]??[];
  const extra=(g?'<span class="l51-g">'+'●'.repeat(Math.min(g,4))+'</span>':'')+(c.includes('red')?'<span class="l51-cd r"></span>':c.includes('blue')?'<span class="l51-cd b"></span>':'');
  return '<div class="l51-card'+(R.aud==='ind'&&R.sel===id?' sel':'')+'" data-l51="pl:'+id+'"><div class="top"><span class="num">'+(p.shirt??'')+'</span><span class="pos">'+esc(pos[id]??PM22_POS[p.role]??'')+'</span>'+
    '<div class="nm"><b>'+esc(p.name)+'</b><small>'+esc(l51Role(p,o.cap,[...o.five,...o.bench]))+'</small></div>'+extra+(n!=null&&o.m!=='antes'?'<span class="nt '+(n>=7.5?'hi':n<6.2?'lo':'')+'">'+l51Nota(n)+'</span>':'')+'</div>'+
    '<div class="l51-mood '+L[1]+'" title="'+esc(W)+'"><span class="fc"></span>'+(lr&&lr[0]!==lr[1]?'<s>'+LR_ST[lr[0]][0]+'</s> ':'')+L[0]+'<em>'+esc(W)+'</em></div>'+
    (lr?'<div class="l51-re">'+esc(lr[2])+'</div>':'')+'</div>';
}
function l51Room(o){
  const R=o.R,ids=l51Aud(o),lines=l51CurLines(o),spoke=l51Spoke(R),pos=l51Pos(o.five),capF=l51CapF(o.cap);
  const init=R.init??{};let best=-1,bv=-1e9;lines.forEach((x,i)=>{const v=l51Ev(x.k,ids,init,'',capF);if(v>bv){bv=v;best=i;}});
  const cnt={};for(const id of [...o.five,...o.bench]){const m=L51N(init[id]??o.st[id]);cnt[m]=(cnt[m]??0)+1;}
  const tops=R.aud==='ind'?(R.sel!=null&&o.st[R.sel]?LR_ST[L51N(o.st[R.sel])][0]:''):Object.entries(cnt).sort((a,b)=>b[1]-a[1]).map(([m,n])=>n+' '+LR_ST[m][0]).join(' · ');
  const nerv=cnt.ansioso??0,rel=cnt.descontraido??0,down=(cnt.desmotivado??0)+(cnt.frustrado??0)+(cnt.furioso??0);
  const bt=lines[best]?.k,why=rel>=2?'Há quem já ache o jogo ganho. ':nerv>=2?'Há nervos no balneário. ':down>=2?'Há cabeças baixas. ':'O grupo está bem. ';
  const adv=R.aud==='ind'?(R.sel!=null?(L51_ADV1[bt]??''):'Escolhe um jogador nos cartões.'):why+(L51_ADV[bt]??'');
  const all=[...o.five,...o.bench];
  const fx=o.m==='fim'?(()=>{const v=all.map(id=>l51Conf(o.st[id])*(o.friendly?.5:1)),a=v.length?v.reduce((x,y)=>x+y,0)/v.length:0;
      return '<span>Confiança para os próximos jogos · <b class="'+(a>=0?'g':'r')+'">'+(a>=0?'+':'−')+String(Math.abs(Math.round(a*10)/10)).replace('.',',')+'</b> em média</span>';})():
    '<span>Efeito neste jogo · cinco inicial <b class="'+(l51Avg(o.five,o.st)>=0?'g':'r')+'">'+l51Pct(l51Avg(o.five,o.st))+'</b></span><span>suplentes <b class="'+(l51Avg(o.bench,o.st)>=0?'g':'r')+'">'+l51Pct(l51Avg(o.bench,o.st))+'</b></span>';
  const audN={sala:'toda a equipa',cinco:'o cinco inicial',supl:'os suplentes',ind:'este jogador'};
  return '<div class="l51-room"><div class="l51-col"><h6>Cinco inicial</h6>'+o.five.map(id=>l51Card(o,id,pos)).join('')+'</div>'+
    '<div class="l51-mid"><div class="l51-ctx">'+(o.chips??[]).map(x=>'<span>'+x+'</span>').join('')+'</div>'+
    '<div class="l51-talk"><div class="trow"><b>Falar com</b>'+[['sala','Toda a equipa'],['cinco','Cinco inicial'],['supl','Suplentes'],['ind','Um jogador']].map(([k,t])=>'<button type="button" class="pill'+(R.aud===k?' on':'')+'" data-l51="aud:'+k+'">'+t+'</button>').join('')+'</div>'+
    '<div class="trow"><b>Tom</b>'+L51_TONES.map(([k,t])=>'<button type="button" class="pill'+(R.tone===k?' on':'')+'" data-l51="tone:'+k+'">'+t+'</button>').join('')+'</div>'+
    (spoke?'':'<div class="adv"><b>Adjunto:</b> «'+esc(adv)+'»'+(tops?' <span>· '+esc(tops)+'</span>':'')+'</div>')+
    (R.said?'<div class="said '+(R.said.cls??'')+'"><p class="q">Tu <span>('+esc(R.said.tone)+', a '+esc(R.said.to)+')</span>: «<b>'+esc(R.said.q)+'</b>»</p><p>'+esc(R.said.txt)+'</p></div>':'')+
    '<div class="dl">'+esc(o.title.toUpperCase())+(R.aud==='ind'?(R.sel!=null&&state.players[R.sel]?' · '+esc(state.players[R.sel].name.toUpperCase()):' · CARREGA NUM JOGADOR'):'')+'</div>'+
    '<div class="lines'+(spoke?' done':'')+'">'+lines.map((x,i)=>'<button type="button" class="ln" data-l51="ln:'+i+'"'+(spoke?' disabled':'')+'>«'+esc(x.q)+'»<span class="ty">'+(L51_TY[x.k]??'')+'</span>'+(i===best&&!spoke?'<span class="tg">ADJUNTO RECOMENDA</span>':'')+'</button>').join('')+
    (!lines.length&&R.aud==='ind'&&R.sel!=null?'<p class="muted">Nada a dizer a este jogador neste momento.</p>':'')+
    (spoke?'<p class="muted">Já falaste com '+audN[R.aud]+'. Podes ainda falar com cada jogador uma vez.</p>':'')+'</div>'+
    '<div class="fx">'+fx+'</div>'+(o.m!=='fim'?'<p class="l51-note">'+esc(L51_FX)+'</p>':'')+'</div></div>'+
    '<div class="l51-col"><h6>Suplentes</h6>'+(o.bench.map(id=>l51Card(o,id,pos)).join('')||'<p class="muted">Sem suplentes.</p>')+'</div></div>';
}
function l51Say(o,i){
  const R=o.R,ids=l51Aud(o);if(!ids.length||l51Spoke(R))return false;
  const L=l51CurLines(o)[i];if(!L)return false;
  const key=R.aud==='ind'?'ind:'+R.sel:R.aud,r=lrRnd(o.seed+'|'+o.m+'|'+key+'|'+L.q+'|'+R.tone),capF=l51CapF(o.cap);let up=0,down=0;
  for(const id of ids){
    const p=state.players[id];if(!p)continue;
    const from=L51N(o.st[id]),to=l51React(L.k,from,R.tone,p,r,capF),pick=a=>a[Math.floor(r()*a.length)%a.length];
    const txt=to===from?(LR_ST[to][2]>0?pick(['Acena com a cabeça','Pronto']):pick(['Ouve em silêncio','Não reagiu'])):pick(L51_SAY[to]??['Ouve em silêncio']);
    if(LR_ST[to][2]>LR_ST[from][2])up++;else if(LR_ST[to][2]<LR_ST[from][2])down++;
    o.st[id]=to;R.last[id]=[from,to,txt];
  }
  const one=ids.length===1;
  const txt=one?(up?'Gostou de ouvir.':down?'Não gostou do que ouviu.':'Ouviu sem reagir muito.'):up>=2&&up>=down*2?'A mensagem passou. O balneário reagiu bem.':down>up?'A mensagem caiu mal em parte do grupo.':up&&down?'Reações divididas.':up?'Só alguns reagiram.':'Ouviram em silêncio. Pouco mudou.';
  const to={sala:'toda a equipa',cinco:'cinco inicial',supl:'suplentes'}[R.aud]??(state.players[R.sel]?.name??'');
  R.said={q:L.q,txt,tone:(L51_TONES.find(t=>t[0]===R.tone)?.[1]??'Calmo').toLowerCase(),to,cls:down>up?'bad':up&&down?'mix':'',k:L.k};
  if(!one)R.main??=R.said;
  R.spoke[key]=1;
  return true;
}
function l51Do(o,a){
  const [k,v]=String(a).split(':'),R=o.R;
  if(k==='aud'){R.aud=v;if(v!=='ind')R.sel=null;return true;}
  if(k==='tone'){R.tone=v;return true;}
  if(k==='pl'){R.sel=Number(v);R.aud='ind';return true;}
  if(k==='ln')return l51Say(o,Number(v));
  return false;
}
// ---------- antes do jogo ----------
function l51PreF(n){
  if(PM22.f51?.key===PM22.key&&PM22.f51.F)return PM22.f51.F;
  let F=null;try{if(!n.friendly){const x=cf50Pre(n);F={t:{...x.t},v:{...x.v}};}}catch(e){console.error(e);}
  const opp=n.home===state.team?n.away:n.home;
  if(!F)F={t:{},v:{}};F.v={...l51Words(state.team,opp),...F.v};F.t.particular=!!n.friendly;
  try{if(!F.t.casa&&!F.t.fora&&!F.t.neutro){F.t.casa=n.home===state.team&&!n.neutral;F.t.fora=n.away===state.team&&!n.neutral;F.t.neutro=!!n.neutral;}}catch{}
  PM22.f51={key:PM22.key,F};return F;
}
function l51H2H(team,opp){
  try{const g=pm22Recent(team,60).find(g=>[g.home,g.away].includes(opp));if(!g)return '';
    const me=g.home===team,a=me?g.a:g.b,b=me?g.b:g.a,r=g.winner==null?'empate':g.winner===team?'vitória':'derrota';
    return 'Último jogo com '+esc(jrO(opp))+': <b>'+r+' '+a+'–'+b+'</b>'+(g.label?' ('+esc(g.label)+')':'');}catch{return '';}
}
function l51PreChips(n,F){
  const v=F.v,t=F.t,opp=n.home===state.team?n.away:n.home,out=[];
  let fase='';try{fase=String(fxStage(n)??n.stage??'');}catch{fase=n.stage??'';}
  if(n.friendly)out.push('<b>Jogo particular</b>');
  else out.push(esc(cf50Prova(n.label))+(t.liga&&v.jornada?' · <b>jornada '+esc(v.jornada)+(v.jtotal?' de '+esc(v.jtotal):'')+'</b>':fase?' · <b>'+esc(fase)+'</b>':''));
  let ven='';try{const g=gameVenue(n);ven=g?.name??'';}catch{}
  out.push((t.neutro?'Campo neutro':t.casa?'Em casa':'Fora')+(ven?' · '+esc(ven):''));
  if(t.liga&&v.lugar)out.push(esc(club(state.team))+' '+esc(v.lugar)+'.º'+(v.pontos!=null?' com <b>'+esc(v.pontos)+' pontos</b>':'')+(v.adv_lugar?' · '+esc(club(opp))+' '+esc(v.adv_lugar)+'.º':''));
  if(v.ida_res)out.push('1.ª mão: <b>'+esc(v.ida_res)+'</b>');
  const h=l51H2H(state.team,opp);if(h)out.push(h);
  if(v.obj&&!n.friendly)out.push('Direção: <b>'+esc(v.obj)+'</b>');
  return out.slice(0,5);
}
function l51PreR(n,ids){
  if(PM22.r51?.key!==PM22.key)PM22.r51={key:PM22.key,init:{},last:{},spoke:{},said:null,main:null,aud:'sala',tone:'calmo',sel:null};
  const R=PM22.r51;for(const id of ids)if(R.init[id]==null&&PM22.st?.[id])R.init[id]=L51N(PM22.st[id]);
  return R;
}
function l51PreO(n){
  const {mine}=pm22Sheet(n),ctx=lrCtx(n);lrEnsure(n,mine.called);
  for(const id of mine.called)if(PM22.st[id])PM22.st[id]=L51N(PM22.st[id]);
  const bench=mine.called.filter(id=>!mine.five.includes(id)),cap=pm22Captain(state.team,mine.called),F=l51PreF(n);
  return {m:'antes',five:mine.five,bench,st:PM22.st,why:PM22.why,R:l51PreR(n,mine.called),F,extra:{},cap,capName:state.players[cap]?.name,seed:PM22.key,
    chips:l51PreChips(n,F),title:'Palestra antes do jogo',friendly:!!n.friendly,ctx};
}
pm22Room=function(n){
  const o=l51PreO(n);
  return '<div class="fx-page pm-page pm22-page bl51-page" data-bl51="'+state.team+'">'+pm22Bar(n,'balneario')+l51Room(o)+'</div>';
};
// ---------- intervalo ----------
function l51Rt(game){
  const o={};try{for(const x of plRatings(game)??[])if(x&&x.id!=null)o[x.id]={r:x.r,g:x.g??0,a:x.a??0,sv:x.sv??0};}catch{}
  return o;
}
function l51Cards(events,team){
  const o={};for(const e of events??[])if(e.type==='card'&&e.team===team&&e.playerId!=null){const c=e.color==='red'||e.doubleYellow||e.thirdBlue?'red':e.color;(o[e.playerId]??=[]).push(c);}
  return o;
}
function l51HtTags(live){
  const me=state.team,own=live.home===me,opp=own?live.away:live.home,gf=own?live.a:live.b,ga=own?live.b:live.a,d=gf-ga,t={},ev=live.events??[];
  t.a_ganhar=d>0;t.a_perder=d<0;t.empatado=d===0;t.por1=Math.abs(d)===1;t.por2=Math.abs(d)>=2;t.por3=Math.abs(d)>=3;t.sem_golos=gf+ga===0;t.sofreu=ga>0;
  t.sofreu_fim_1p=ev.some(e=>e.type==='goal'&&e.team===opp&&e.minute>=22&&e.minute<=25);
  t.marcou_fim_1p=ev.some(e=>e.type==='goal'&&e.team===me&&e.minute>=22&&e.minute<=25);
  const shots=x=>ev.filter(e=>e.team===x&&['goal','chance','miss','direct'].includes(e.type)&&!(e.type==='goal'&&e.direct)).length,sm=shots(me),so=shots(opp);
  t.mais_remates=sm>=so+4;t.menos_remates=so>=sm+4;
  t.vermelho_1p=ev.some(e=>e.type==='card'&&e.team===me&&(e.color==='red'||e.doubleYellow||e.thirdBlue));
  let agg=null;try{const fl=firstLegOf(live);if(fl){const a1=fl.home===me?fl.a:fl.b,b1=fl.home===me?fl.b:fl.a;agg=[gf+a1,ga+b1];const x=agg[0]-agg[1];t.agg_frente=x>0;t.agg_atras=x<0;t.agg_empate=x===0;}}catch{}
  return {t,gf,ga,sm,so,opp,agg};
}
lrHalfShift=function(live){
  const L=live.lr22??={st:{},k:null};const H=l51HtTags(live),d=H.gf-H.ga,r=lrRnd(pm22Key(live)+'|ht51|'+live.a+'-'+live.b);
  const rt=l51Rt(live),cards=l51Cards(live.events,state.team),why={},five=activeFive(live,state.team).filter(x=>x!=null);
  const played=new Set([...(live.appearances??[]),...Object.keys(rt).map(Number)]);
  const scorer=(live.events??[]).filter(e=>e.type==='goal'&&e.team===H.opp).at(-1);
  for(const id of live.called){
    const p=state.players[id];if(!p)continue;
    let s=L51N(L.st[id]??'sereno'),w='';const R=rt[id],g=R?.g??0,n=R?.r,c=cards[id]??[],x=r();
    if(!played.has(id)){
      w='Ainda não jogou';
      if(d<0)s=(p.age??25)<=21&&x<.6?'ansioso':x<.3?'frustrado':'focado';
      else if(d>=2)s=x<.25?'descontraido':'sereno';
      else s=(p.age??25)<=21&&x<.4?'ansioso':s==='desmotivado'?s:'sereno';
    }
    else if(c.includes('red')){s=x<.5?'furioso':'frustrado';w='Expulso';}
    else if(g>=2){s='motivado';w=l51Golos(g).replace(/^./,m=>m.toUpperCase())+' golos';}
    else if(p.role==='GR'&&five.includes(id)&&H.t.sofreu_fim_1p&&d<=0){s='frustrado';w='Sofreu golo no fim da 1.ª parte';}
    else if(n!=null&&n>=7.5){s=d<0?'focado':'confiante';w='Grande 1.ª parte';}
    else if(n!=null&&n<=6.0){s=x<.6?'frustrado':'desmotivado';w='1.ª parte fraca';}
    else if(c.includes('blue')){s=x<.5?'frustrado':'focado';w='Viu um cartão azul';}
    else if(d<=-2){s=x<.45?'desmotivado':x<.75?'frustrado':'focado';w='A perder por '+(-d);}
    else if(d===-1){s=x<.35?'ansioso':x<.6?'focado':s==='descontraido'?'sereno':s;w='A perder pela margem mínima';}
    else if(d>=3){s=x<.45?'descontraido':'confiante';w='A ganhar por '+d+' ao intervalo';}
    else if(d>=1){s=x<.3?'confiante':x<.45?'focado':s==='ansioso'?'sereno':s;w='A ganhar ao intervalo';}
    else{s=x<.2?'ansioso':x<.4?'focado':s;w='Empate ao intervalo';}
    if(s==='furioso'&&!c.includes('red')&&r()<.5)s='frustrado';
    L.st[id]=s;why[id]=[w];
  }
  L.h51={init:{...L.st},why,last:{},spoke:{},said:null,main:null,aud:'sala',tone:'calmo',sel:null};L.ht={done:null};
};
function l51HtChips(live,H,F){
  const out=[];
  out.push('Intervalo · <b>'+(H.gf>H.ga?'a ganhar ':H.gf<H.ga?'a perder ':'empate ')+H.gf+'–'+H.ga+'</b>');
  out.push('Remates '+H.sm+'–'+H.so);
  if(H.agg)out.push('Eliminatória: <b>'+H.agg[0]+'–'+H.agg[1]+'</b>');
  const ev=live.events??[],last=ev.filter(e=>e.type==='goal'&&e.team===H.opp&&e.minute>=22).at(-1);
  if(last)out.push(esc(club(H.opp))+' marcou no fim da 1.ª parte ('+esc(last.name)+', '+last.minute+'′)');
  const g={};for(const e of ev)if(e.type==='goal'&&e.team===state.team&&e.scorerId!=null)g[e.scorerId]=(g[e.scorerId]??0)+1;
  const b=Object.entries(g).sort((a,b)=>b[1]-a[1])[0];if(b&&b[1]>=2)out.push(esc(state.players[b[0]]?.name??'')+(b[1]===2?' bisou':' marcou '+b[1]));
  if(F?.v?.obj&&F.t?.liga)out.push('Direção: <b>'+esc(F.v.obj)+'</b>');
  return out.slice(0,5);
}
function l51HtO(live){
  const L=live.lr22;if(!L?.h51)return null;
  const five=activeFive(live,state.team).filter(x=>x!=null),bench=live.called.filter(id=>!five.includes(id)),H=l51HtTags(live);
  for(const id of live.called)if(L.st[id]!=null)L.st[id]=L51N(L.st[id]);
  const rt=l51Rt(live),cap=pm22Captain(state.team,live.called),F=live.l51F??{t:{},v:l51Words(state.team,H.opp)};
  const best=Object.entries(rt).filter(([id])=>state.players[id]?.team===state.team).sort((a,b)=>b[1].r-a[1].r)[0]?.[0];
  return {m:'intervalo',five,bench,st:L.st,why:L.h51.why,R:L.h51,F,extra:H.t,cap,capName:state.players[cap]?.name,seed:pm22Key(live)+'|'+live.a+'-'+live.b,
    chips:l51HtChips(live,H,F),title:'Palestra ao intervalo · '+H.gf+'–'+H.ga,rt,cards:l51Cards(live.events,state.team),best:best!=null?Number(best):null,ga:H.ga,friendly:!!live.friendly};
}
lv2View=(prev=>function(live){
  const h=prev(live);
  try{
    if(!live?.lr22?.h51||!live.lr22.ht||!live.htStop||!atHalfTime(live)||live.et||live.so)return h;
    const o=l51HtO(live);if(!o)return h;
    const tpl=document.createElement('template');tpl.innerHTML=h;
    const box=tpl.content.querySelector('.lr-ht')??tpl.content.querySelector('.lv2-grid');if(!box)return h;
    const d=document.createElement('div');d.className='lr-ht l51-ht bl51-page';d.dataset.bl51=String(state.team);d.innerHTML=l51Room(o);
    box.replaceWith(d);
    return tpl.innerHTML;
  }catch(e){console.error(e);return h;}
})(lv2View);
// ---------- o jogo guarda o que precisa ----------
createLiveMatch=(prev=>function(fixture){
  const live=prev(fixture);
  try{
    const n=pm22Next();
    if(n&&pm22Key(n)===PM22.key&&n.home===live.home&&n.away===live.away){
      try{live.l51F=l51PreF(n);}catch{}
      if(PM22.r51?.key===PM22.key){const S=PM22.r51.main??PM22.r51.said;if(S)live.lr22.pre51={q:S.q,txt:S.txt,k:S.k};}
      const A=PM22.adv51;
      if(A?.key===PM22.key&&A.on&&A.who?.length){live.instructions={...(live.instructions??{})};for(const id of A.who)if(live.called.includes(id))live.instructions[id]=A.instr;live.adv51={txt:A.txt};}
    }
    if(live.lr22?.st)for(const id in live.lr22.st)live.lr22.st[id]=L51N(live.lr22.st[id]);
  }catch(e){console.error(e);}
  return live;
})(createLiveMatch);
// ---------- fim do jogo: balneário → conferência → folha ----------
finishLive=(prev=>function(){
  const live=state?.match;
  if(!live||live.nt22)return prev();
  let pre=null,ht=null,st=null;
  try{pre=live.lr22?.pre51??null;const H=live.lr22?.h51;ht=H?(H.main??H.said):null;if(ht)ht={q:ht.q,txt:ht.txt,k:ht.k};st={...(live.lr22?.st??{})};}catch{}
  // o resumo pode ser desenhado dentro do finishLive: o d51 entra no primeiro desenho (d51Attach)
  D51P={home:live.home,away:live.away,log:{pre,ht,ft:null},st0:st};
  let r;
  try{r=prev();}finally{try{d51Attach();}catch(e){console.error(e);}D51P=null;}
  return r;
})(finishLive);
var D51P=null;
function d51Attach(){
  const g=state?.matchSummary;
  if(!D51P||!g||g.d51||g.home!==D51P.home||g.away!==D51P.away||![g.home,g.away].includes(state.team))return;
  g.d51={s:'ft',log:D51P.log,st0:D51P.st0};
}
function d51Opp(g){return g.home===state.team?g.away:g.home;}
function d51F(g){
  const D=g.d51;if(D.F)return D.F;
  let F=null;try{if(!g.friendly){const x=cf50Post(g);F={t:{...x.t},v:{...x.v}};}}catch(e){console.error(e);}
  if(!F)F={t:{},v:{}};
  const own=g.home===state.team,gf=own?g.a:g.b,ga=own?g.b:g.a;
  F.v={...l51Words(state.team,d51Opp(g)),...F.v};F.t.particular=!!g.friendly;
  if(!F.t.v&&!F.t.e&&!F.t.d){const w=g.winner;F.t[w===state.team?'v':w==null?'e':'d']=true;}
  F.t.muitos_sofridos=ga>=5;
  D.F=F;return F;
}
function d51Res(g){
  const D=g.d51,t=d51F(g).t,own=g.home===state.team,gf=own?g.a:g.b,ga=own?g.b:g.a;
  return t.titulo?'Campeões!':t.eliminado?'Eliminados':t.final_perdida?'Final perdida':t.passou?'Apurados':g.winner===state.team?'Vitória':g.winner==null&&gf===ga?'Empate':'Derrota';
}
function d51Moods(g){
  const D=g.d51;if(D.st)return;
  const F=d51F(g),t=F.t,me=state.team,own=g.home===me,ga=own?g.b:g.a,ids=g.sheet?.called??[];
  const rt={};for(const x of g.ratings??[])if(x.team===me)rt[x.id]=x;
  const best=(g.ratings??[]).filter(x=>x.team===me).sort((a,b)=>b.r-a.r)[0]?.id;
  const cards=l51Cards(g.events,me),r=lrRnd('d51|'+(g.home)+'|'+g.away+'|'+state.today),st={},why={};
  const res=t.titulo?'tit':g.winner===me?'v':g.winner==null?'e':'d';
  for(const id of ids){
    const p=state.players[id];if(!p)continue;const R=rt[id],n=R?.r,gl=R?.g??0,c=cards[id]??[],x=r();let s,w;
    if(res==='tit'){s=R?'motivado':'confiante';w=R?'Campeão'+(gl?' · '+gl+' golo'+(gl>1?'s':''):''):'Campeão · não jogou';if(!R&&(t.final||t.unico)&&x<.4){s='frustrado';w='Não jogou na final';}}
    else if(c.includes('red')){s=res==='d'?'furioso':'frustrado';w='Expulso';}
    else if(!R){s=res==='d'||x<.55?'sereno':'frustrado';w='Não jogou';}
    else if(gl>=3){s='motivado';w='Hat-trick';}
    else if(id===best&&n>=7.2){s=res==='d'?'confiante':'motivado';w='Melhor em pista · nota '+l51Nota(n);}
    else if(gl>=2){s=res==='d'?'confiante':'motivado';w='Bisou';}
    else if(p.role==='GR'&&ga>=6&&res!=='v'){s='desmotivado';w=ga+' golos sofridos';}
    else if(n!=null&&n<=5.9){s=res==='d'?'desmotivado':'frustrado';w='Nota baixa ('+l51Nota(n)+')';}
    else if(res==='v'){s=t.goleada||x<.35?'motivado':'confiante';w=t.goleada?'Goleada':t.passou?'Apurados':'Vitória';}
    else if(res==='e'){s=t.reviravolta?'confiante':x<.4?'frustrado':'sereno';w=t.reviravolta?'Lutou até ao fim':'Empate';}
    else{s=t.eliminado||t.final_perdida||t.goleada_d?(x<.6?'desmotivado':'frustrado'):(x<.55?'frustrado':'sereno');w=t.eliminado?'Eliminados':t.final_perdida?'Final perdida':t.goleada_d?'Goleada sofrida':'Derrota';}
    st[id]=s;why[id]=[w];
  }
  D.st=st;D.why=why;D.R={init:{...st},last:{},spoke:{},said:null,main:null,aud:'sala',tone:'calmo',sel:null};
}
function d51FtChips(g,F){
  const t=F.t,v=F.v,own=g.home===state.team,gf=own?g.a:g.b,ga=own?g.b:g.a,out=[];
  out.push('Final · <b>'+gf+'–'+ga+'</b>'+(g.penaltyShots?' (penáltis)':g.extraLog?' (após prolongamento)':''));
  if(t.titulo)out.push('<b>Vencedores · '+esc(v.prova??g.label)+'</b>');
  else if(t.eliminado)out.push('<b>Eliminados</b> · '+esc(v.prova??g.label));
  else if(t.passou)out.push('<b>Apurados</b> · '+esc(v.prova??g.label));
  else out.push(esc(g.friendly?'Jogo particular':cf50Prova(g.label)));
  const sc={};for(const e of g.events??[])if(e.type==='goal'&&e.team===state.team){const k=e.name;sc[k]=(sc[k]??0)+1;}
  const S=Object.entries(sc).map(([k,n])=>k+(n>1?' ('+n+')':''));if(S.length)out.push('Golos: '+esc(S.join(', ')));
  if(t.liga&&v.lugar)out.push(esc(club(state.team))+' '+esc(v.lugar)+'.º'+(v.pontos!=null?' com '+esc(v.pontos)+' pontos':''));
  return out.slice(0,5);
}
function d51FtO(g){
  d51Moods(g);const D=g.d51,F=d51F(g),sh=g.sheet??{},called=sh.called??[],five=(sh.openingFive?.length?sh.openingFive:called.slice(0,5)).filter(id=>called.includes(id));
  const bench=called.filter(id=>!five.includes(id)),cap=pm22Captain(state.team,called),own=g.home===state.team,ga=own?g.b:g.a;
  const rt={};for(const x of g.ratings??[])if(x.team===state.team)rt[x.id]={r:x.r,g:x.g??0,a:x.a??0,sv:x.sv??0};
  const best=(g.ratings??[]).filter(x=>x.team===state.team).sort((a,b)=>b.r-a.r)[0]?.id;
  const gf=own?g.a:g.b;
  return {m:'fim',five,bench,st:D.st,why:D.why,R:D.R,F,extra:{},cap,capName:state.players[cap]?.name,seed:'d51|'+g.home+'|'+g.away+'|'+state.today,
    chips:d51FtChips(g,F),title:'Palestra no fim do jogo · '+gf+'–'+ga+' · '+d51Res(g),rt,cards:l51Cards(g.events,state.team),best,ga,friendly:!!g.friendly};
}
function d51Sess(g){
  if(g.friendly)return null;
  try{const s=ixState(),p=s.post,opp=d51Opp(g);if(p&&p.kind==='press_post'&&p.ctx?.opp===opp&&p.day===state.today)return p;}catch{}
  return null;
}
function d51Bar(g,k,go,attr){
  const own=g.home===state.team;let fz='';try{fz=g.d51?.F?.v?.fase??String(fxStage(g)??g.stage??'');}catch{}
  return '<div class="d51-bar"><span class="k">'+k+'</span><div class="mt">'+crestBadge(g.home,26)+'<span>'+esc(club(g.home))+'</span><b>'+g.a+'–'+g.b+'</b><span>'+esc(club(g.away))+'</span>'+crestBadge(g.away,26)+
    '<small>'+esc(g.friendly?'Jogo particular':cf50Prova(g.label))+(fz?' · '+esc(fz):'')+'</small></div>'+(go?'<button type="button" class="d51-go" '+attr+'>'+go+'</button>':'')+'</div>';
}
function d51FtPage(g){
  const o=d51FtO(g),sess=d51Sess(g);
  const go=sess&&!g.d51.skip?'Continuar ▶ Conferência de imprensa':'Continuar ▶ Folha do jogo';
  return '<div class="fx-page d51-page bl51-page" data-bl51="'+state.team+'">'+d51Bar(g,'FIM DO JOGO',go,'data-d51="next"')+l51Room(o)+'</div>';
}
function d51ApplyConf(g){
  const D=g.d51;if(D.cf)return;D.cf=1;
  for(const id of g.sheet?.called??[]){const p=state.players[id];if(!p||!D.st?.[id])continue;
    const d=Math.round(l51Conf(D.st[id])*(g.friendly?.5:1));if(d)p.confidence=Math.max(5,Math.min(100,Math.round((p.confidence??70)+d)));}
  const S=D.R?.main??D.R?.said;D.log.ft=S?{q:S.q,txt:S.txt,k:S.k}:null;
}
function d51Lobby(g){
  const sess=d51Sess(g),done=sess?.done;
  return '<div class="fx-page d51-page bl51-page dim" data-bl51="'+state.team+'">'+d51Bar(g,'CONFERÊNCIA DE IMPRENSA',done?'Continuar ▶ Folha do jogo':'','data-d51="folha"')+
    '<div class="d51-lobby"><h3>'+(done?'Conferência terminada':'A sala de imprensa está à tua espera')+'</h3><p>'+(done?'Os jornalistas já arrumaram os gravadores.':'Os jornalistas esperam pelo treinador depois do jogo.')+'</p>'+
    (done?'':'<button type="button" class="d51-go" data-d51="enter">Entrar na sala ▶</button><button type="button" class="d51-skip" data-d51="skip">Não falar à imprensa (Imprensa −1)</button>')+'</div></div>';
}
// ---------- folha do jogo ----------
function d51Stats(g){
  const ev=g.events??[],H=g.home,A=g.away,shot=['goal','chance','miss','direct'];
  const c=(t,f)=>ev.filter(e=>f(e,t)).length;
  const plt=g.plt??{},pa=plt.a??{},pb=plt.b??{},pos=(pa.poss??0)+(pb.poss??0);
  const rows=[];
  if(pos)rows.push(['Posse de bola',Math.round(100*(pa.poss??0)/pos)+'%',Math.round(100*(pb.poss??0)/pos)+'%']);
  rows.push(['Remates',c(H,(e,t)=>e.team===t&&shot.includes(e.type)&&!(e.type==='goal'&&e.direct)),c(A,(e,t)=>e.team===t&&shot.includes(e.type)&&!(e.type==='goal'&&e.direct))]);
  rows.push(['Defesas do guarda-redes',c(H,(e,t)=>e.team!==t&&[H,A].includes(e.team)&&(e.type==='chance'||e.type==='direct'&&!e.scored&&e.keeper)),c(A,(e,t)=>e.team!==t&&[H,A].includes(e.team)&&(e.type==='chance'||e.type==='direct'&&!e.scored&&e.keeper))]);
  const ld=t=>c(t,(e,x)=>e.team===x&&e.type==='direct'&&e.scored)+' em '+c(t,(e,x)=>e.team===x&&e.type==='direct');
  rows.push(['Livres diretos e penáltis',ld(H),ld(A)]);
  rows.push(['Faltas de equipa',g.fouls?.a??0,g.fouls?.b??0]);
  rows.push(['Cartões azuis',c(H,(e,t)=>e.team===t&&e.type==='card'&&e.color==='blue'),c(A,(e,t)=>e.team===t&&e.type==='card'&&e.color==='blue')]);
  const rd=t=>c(t,(e,x)=>e.team===x&&e.type==='card'&&(e.color==='red'||e.doubleYellow||e.thirdBlue));if(rd(H)+rd(A))rows.push(['Cartões vermelhos',rd(H),rd(A)]);
  if(pa.rec!=null||pb.rec!=null)rows.push(['Bolas recuperadas',pa.rec??0,pb.rec??0]);
  if(pa.pas||pb.pas)rows.push(['Passes certos',(pa.pas?Math.round(100*(pa.ok??0)/pa.pas):0)+'%',(pb.pas?Math.round(100*(pb.ok??0)/pb.pas):0)+'%']);
  return rows;
}
function d51Scorers(g,team){
  const by=new Map();
  for(const e of g.events??[])if(e.type==='goal'&&e.team===team){if(!by.has(e.name))by.set(e.name,[]);by.get(e.name).push(e.minute+'′'+(e.pen?' pen.':e.direct?' ld':''));}
  return [...by].map(([n,m])=>'<li>'+esc(n)+' <b>'+esc(m.join(', '))+'</b></li>').join('');
}
const D51_TONE=['Calmo','Ambicioso','Firme','Evasivo'];
function d51ConfHtml(g){
  if(g.friendly)return '<p class="muted">Jogo particular: não há conferência de imprensa.</p>';
  const sess=d51Sess(g);
  if(!sess||!sess.results?.length)return '<p class="muted">'+(g.d51.skip?'Não falaste à imprensa depois do jogo. Imprensa −1.':'Sem conferência de imprensa neste jogo.')+'</p>';
  const ctx=sess.ctx??{},R=sess.results,o=sess.j50?.[0]?.o??'';
  let head='';try{head=cf50Title(sess);}catch{}
  const tot={board:0,fans:0,team:0,press:0};for(const x of R)for(const k in tot)tot[k]+=x.fx?.[k]??0;
  const fill=s=>{try{return ixFill(s,ctx);}catch{return s;}};
  return (head?'<p class="hl">Manchete de amanhã'+(o?' ('+esc(o)+')':'')+': <b>'+esc(head)+'</b></p>':'')+
    '<ol class="cfa">'+R.map(x=>'<li><p class="q">'+esc(fill(x.q))+'</p><p><span class="tn t'+(x.tone??0)+'">'+(D51_TONE[x.tone??0]??'')+'</span> «'+esc(fill(x.a))+'»</p><p class="rr">'+esc(fill(x.t))+'</p></li>').join('')+'</ol>'+
    '<div class="cft">'+[['Direção','board'],['Adeptos','fans'],['Plantel','team'],['Imprensa','press']].map(([n,k])=>'<span>'+n+' <b class="'+(tot[k]>0?'g':tot[k]<0?'r':'')+'">'+(tot[k]>0?'+':'')+tot[k]+'</b></span>').join('')+'</div>';
}
function d51Folha(g){
  const D=g.d51,F=d51F(g),H=g.home,A=g.away,[ch,ca]=(()=>{try{return teamColours(H,A);}catch{return ['#e01a22','#5b6b8a'];}})();
  const ps=Array.isArray(g.penaltyShots)?[H,A].map(t=>g.penaltyShots.filter(p=>p&&p.team===t&&p.scored).length):null;
  let fz='';try{fz=F.v.fase??String(fxStage(g)??g.stage??'');}catch{}
  const head='<div class="fh"><div class="tm">'+crestBadge(H,56)+'<b>'+esc(club(H))+'</b><ul>'+d51Scorers(g,H)+'</ul></div>'+
    '<div class="sc"><small>'+esc(g.friendly?'Jogo particular':cf50Prova(g.label))+(fz?' · '+esc(fz):'')+'</small><b>'+g.a+'–'+g.b+'</b><small>'+(ps?'Penáltis '+ps[0]+'–'+ps[1]+' · ':g.extraLog?'Após prolongamento · ':'')+esc(d51Res(g))+'</small></div>'+
    '<div class="tm r">'+crestBadge(A,56)+'<b>'+esc(club(A))+'</b><ul>'+d51Scorers(g,A)+'</ul></div></div>';
  let ven='',refs='';try{ven=gameVenue(g)?.name??g.finance?.arena??'';}catch{}try{const r=gameReferees(g);if(r)refs=r.map(x=>esc(x[1])).join(' e ');}catch{}
  const rat=(g.ratings??[]).slice().sort((a,b)=>b.r-a.r),mvp=rat[0];
  const meta='<p class="fm">'+[ven?esc(ven):'',g.finance?.attendance?'Público: '+Number(g.finance.attendance).toLocaleString('pt-PT'):'',refs?'Árbitros: '+refs:'',mvp?'Melhor em pista: <b>'+esc(mvp.name)+' ('+l51Nota(mvp.r)+')</b>':''].filter(Boolean).join(' · ')+'</p>';
  const stats='<table class="stt">'+d51Stats(g).map(([n,a,b])=>{const x=parseFloat(a)||0,y=parseFloat(b)||0,s=x+y||1;return '<tr><td class="a">'+a+'</td><td><span class="lb">'+n+'</span><div class="br"><i style="width:'+(x/s*100)+'%;background:'+ch+'"></i><i style="width:'+(y/s*100)+'%;background:'+ca+'"></i></div></td><td class="b">'+b+'</td></tr>';}).join('')+'</table>';
  const nl=t=>rat.filter(x=>x.team===t).map(x=>{const p=state.players[x.id];return '<li><span>'+(p?playerLink(p):esc(x.name))+'</span><b class="'+(x.r>=7.5?'hi':x.r<6.2?'lo':'')+'">'+l51Nota(x.r)+'</b></li>';}).join('')||'<li class="muted">—</li>';
  const talk=[['Antes do jogo',D.log?.pre],['Intervalo',D.log?.ht],['Fim do jogo',D.log?.ft]].map(([n,s])=>'<li><b>'+n+'</b> '+(s?'«'+esc(s.q)+'» <span class="na">— '+esc(s.txt)+'</span>':'<span class="na">Sem palestra (o adjunto falou por ti)</span>')+'</li>').join('');
  return '<div class="fx-page d51-page d51-folha bl51-page dim" data-bl51="'+state.team+'">'+d51Bar(g,'FOLHA DO JOGO','Continuar ›','data-d51="close"')+
    '<div class="folha">'+head+meta+'<div class="fg"><div class="pnl"><h5>Estatísticas do jogo</h5>'+stats+'</div>'+
    '<div class="pnl"><h5>Notas dos jogadores</h5><div class="nts"><div><h6>'+esc(club(H))+'</h6><ul>'+nl(H)+'</ul></div><div><h6>'+esc(club(A))+'</h6><ul>'+nl(A)+'</ul></div></div>'+
    '<h5 class="sub">Balneário</h5><ul class="tk">'+talk+'</ul></div>'+
    '<div class="pnl"><h5>Análise da conferência de imprensa</h5>'+d51ConfHtml(g)+'</div></div></div></div>';
}
function d51Render(){
  if(typeof state==='undefined'||!state)return;
  try{d51Attach();}catch{}
  const g=state.matchSummary,D=g?.d51;if(!D)return;
  try{if(careerMenuOpen||titleOpen)return;}catch{}
  const cs=document.getElementById('closeSummary');if(cs)cs.hidden=true;
  if(D.s==='conf'&&(!d51Sess(g)||state.match))D.s='folha';
  const app=document.getElementById('app');if(!app)return;
  app.innerHTML=D.s==='ft'?d51FtPage(g):D.s==='conf'?d51Lobby(g):d51Folha(g);
}
function d51Go(to){
  const g=state.matchSummary,D=g?.d51;if(!D)return;
  if(to==='next'){
    d51ApplyConf(g);
    const sess=d51Sess(g);
    if(sess&&!D.skip&&!state.match){D.s='conf';CF51.sid=null;ixOpen=sess.id;}else D.s='folha';
  }else if(to==='enter'){const sess=d51Sess(g);if(sess){CF51.sid=null;ixOpen=sess.id;}}
  else if(to==='skip'){if(!D.skip){D.skip=1;try{ixApply({press:-1});}catch{}}D.s='folha';ixOpen=null;}
  else if(to==='folha'){D.s='folha';ixOpen=null;}
  else if(to==='close'){ixOpen=null;const b=document.getElementById('closeSummary');if(b?.onclick){b.onclick();return;}state.matchSummary=null;tab=tabs[0];}
  commit();try{document.getElementById('app')?.scrollTo?.(0,0);}catch{}
}
// ---------- conferência depois do jogo em janela própria, com animação ----------
const CF51={sid:null,ack:0,inn:false,typed:{},fl:{},T:[],fly:null,flash:0};
function cf51Clear(){CF51.T.forEach(clearTimeout);CF51.T=[];}
function cf51Fx(sess,fly){
  const t={board:0,fans:0,team:0,press:0};for(const x of sess.results)for(const k in t)t[k]+=x.fx?.[k]??0;
  return [['Direção','board'],['Adeptos','fans'],['Plantel','team'],['Imprensa','press']].map(([n,k])=>'<div class="fx1"><span>'+n+'</span><b class="'+(t[k]>0?'g':t[k]<0?'r':'')+'">'+(t[k]>0?'+':'')+t[k]+'</b>'+(fly&&fly[k]?'<em class="'+(fly[k]>0?'g':'r')+'">'+(fly[k]>0?'+':'')+fly[k]+'</em>':'')+'</div>').join('');
}
function cf51Pick(sess,idx){
  const x=sess.results[idx],it=sess.items[idx];if(!x||!it)return -1;
  if(x.tone!=null)return it.ord.indexOf(x.tone);
  const row=IX_BANK[it.cat]?.[it.i];return row?it.ord.findIndex(t=>row[1+t]===x.a):-1;
}
function cf51Room(sess){
  if(CF51.sid!==sess.id){cf51Clear();Object.assign(CF51,{sid:sess.id,ack:sess.results.length,inn:false,typed:{},fl:{},fly:null,flash:0});}
  const g=state.matchSummary,S=sess.f50??{},ctx=sess.ctx??{},R=sess.results,n=R.length;
  const mode=n>CF51.ack?'ans':(!sess.done&&sess.items[sess.step])?'q':'end';
  const fill=(s,c)=>{try{return ixFill(s,c);}catch{return s;}};
  const dots=sess.items.map((q,i)=>'<b class="'+(i<n?'ok':i===sess.step&&mode==='q'?'cur':'')+'"></b>').join('')+'<span>'+(mode==='end'?'Fim':'Pergunta '+Math.min(sess.items.length,(mode==='ans'?n:sess.step+1))+' de '+sess.items.length)+'</span>';
  let fz='';try{fz=S.fz??String(fxStage(g)??g?.stage??'');}catch{}
  const head='<div class="pcx-head"><h2>'+esc(S.pv??cf50Prova(g?.label??''))+'</h2>'+(fz?'<p class="fase">'+esc(fz)+'</p>':'')+(g?'<p class="res">'+crestBadge(g.home,34)+'<span>'+esc(club(g.home))+' '+g.a+'–'+g.b+' '+esc(club(g.away))+'</span>'+crestBadge(g.away,34)+'</p>':'')+'</div>';
  const L=S.L??[];
  let fly=null;if(mode==='ans'&&!CF51.fl[n]){fly=R[n-1].fx??{};CF51.fl[n]=1;CF51.flash=n;}
  const side='<div class="pcx-side"><h5>Ficha do momento</h5><dl>'+L.slice(0,7).map(([k,v])=>'<dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd>').join('')+'</dl><div class="fxs">'+cf51Fx(sess,fly)+'</div></div>';
  let q='';
  const jr=(i)=>{const J=pc23Journalist(sess,i),left=sess.items.length-i-1;return '<div class="jr"><span class="hand">✋</span><span class="ini">'+esc(J.ini)+'</span><div><b>'+esc(J.name)+'</b><small>'+esc(J.outlet)+'</small></div><span class="more">'+(left?left+' jornalista'+(left>1?'s':'')+' com a mão no ar':'Última pergunta')+'</span></div>';};
  if(mode==='q'){
    const i=sess.step,it=sess.items[i],row=IX_BANK[it.cat][it.i],cq={...ctx,...(it.x??{})},full=fill(row[0],cq),typed=CF51.typed[i];
    q=jr(i)+'<p class="qq"><span class="ty" data-full="'+esc(full)+'">'+(typed?esc(full):'')+'</span>'+(typed?'':'<i class="cur">|</i>')+'</p>'+
      '<div class="ans'+(typed?' now':' wait')+'">'+it.ord.map((tone,pos)=>'<button type="button" class="an" data-ix-ans="'+sess.id+':'+pos+'" style="animation-delay:'+(pos*90)+'ms"><b>'+(D51_TONE[tone]??'')+'</b>«'+esc(fill(row[1+tone],cq))+'»</button>').join('')+'</div>';
  }else if(mode==='ans'){
    const i=n-1,it=sess.items[i],row=IX_BANK[it.cat][it.i],cq={...ctx,...(it.x??{})},x=R[i],pk=cf51Pick(sess,i),J=pc23Journalist(sess,i),last=sess.done;
    q=jr(i)+'<p class="qq">'+esc(fill(row[0],cq))+'</p><div class="ans now">'+it.ord.map((tone,pos)=>'<button type="button" class="an '+(pos===pk?'pick':'off')+'" disabled><b>'+(D51_TONE[tone]??'')+'</b>«'+esc(fill(row[1+tone],cq))+'»</button>').join('')+'</div>'+
      '<p class="reac"><b>'+esc(J.name)+':</b> '+esc(fill(x.t,ctx))+'</p><button type="button" class="nx" data-cf51="next">'+(last?'Terminar a conferência ›':'Pergunta seguinte ›')+'</button>';
  }else{
    q='<div class="endc"><h3>FIM DA CONFERÊNCIA</h3><p>Os jornalistas arrumam os gravadores. A seguir: a folha do jogo, com a estatística e a análise desta conferência.</p><button type="button" class="nx" data-cf51="folha">Avançar ▶</button></div>';
  }
  return '<div class="ix-overlay pc-ov pcx51'+(CF51.inn?' enter on':'')+(mode==='end'?' out':'')+'" role="dialog" aria-modal="true" aria-label="Conferência de imprensa">'+pc24Wall(sess)+'<div class="pcx-fl"></div>'+
    '<div class="pcx-top"><span class="live"><i></i>EM DIRETO</span><span class="kick">CONFERÊNCIA DE IMPRENSA · DEPOIS DO JOGO</span><span class="dots">'+dots+'</span></div>'+head+side+'<div class="pcx-q">'+q+'</div></div>';
}
function cf51Flash(k){
  const L=document.querySelector('.pcx51 .pcx-fl');if(!L)return;
  for(let i=0;i<k;i++)CF51.T.push(setTimeout(()=>{const f=document.createElement('i');f.style.left=(4+Math.random()*92)+'%';f.style.top=(35+Math.random()*55)+'%';f.style.transform='scale('+(.6+Math.random()*.9)+')';L.appendChild(f);setTimeout(()=>f.remove(),420);
    if(Math.random()<.35){L.classList.add('all');setTimeout(()=>L.classList.remove('all'),90);}},Math.random()*900+i*40));
}
function cf51Run(){
  const x=document.querySelector('.pcx51');if(!x){cf51Clear();return;}
  cf51Clear();
  if(!CF51.inn){CF51.inn=true;CF51.T.push(setTimeout(()=>x.classList.add('enter'),40));CF51.T.push(setTimeout(()=>cf51Flash(18),700));}
  if(CF51.flash){const k=CF51.flash;CF51.flash=0;cf51Flash(k%2?12:8);}
  const ty=x.querySelector('.qq .ty[data-full]'),ans=x.querySelector('.ans.wait');
  if(ty&&ans){
    const sess=ixFind(CF51.sid),i=sess?.step;if(i!=null)CF51.typed[i]=1;
    const full=ty.dataset.full;let k=0;
    const step=()=>{k+=2;ty.textContent=full.slice(0,k);if(k<full.length)CF51.T.push(setTimeout(step,22));else CF51.T.push(setTimeout(()=>{x.querySelector('.qq .cur')?.remove();ans.classList.remove('wait');},250));};
    CF51.T.push(setTimeout(step,x.classList.contains('on')?250:1100));
  }
}
pc23Room=(prev=>function(sess){
  try{const D=state?.matchSummary?.d51;if(D&&D.s==='conf'&&sess?.kind==='press_post'&&d51Sess(state.matchSummary)?.id===sess.id)return cf51Room(sess);}catch(e){console.error(e);}
  return prev(sess);
})(pc23Room);
// ---------- ficha de jogo ----------
function f51Nm(p,cap){const w=String(p.name).split(' '),l=w.pop();return '<button class="plink" data-player="'+p.id+'">'+(w.length?esc(w.join(' '))+' ':'')+'<b>'+esc(l.toUpperCase())+'</b></button>'+(p.id===cap?' (c)':'');}
function f51Coach(team){try{const c=clubCoach(team);return c?coachName(c):'';}catch{return '';}}
function f51Changes(opp,L2){
  const g=pm22Recent(opp,1)[0];if(!g)return '';
  let lin=null;try{lin=gsData(g).lin[g.home===opp?0:1];}catch{}
  if(!lin?.[0]?.length)return '';
  const last=lin[0],now=L2.five,IN=now.filter(id=>!last.includes(id)),OUT=last.filter(id=>!now.includes(id));
  const other=g.home===opp?g.away:g.home,sc=g.home===opp?g.a+'–'+g.b:g.b+'–'+g.a,rr=g.winner==null?'empate a':g.winner===opp?'vitória por':'derrota por';
  const nm=id=>{const p=state.players[id];return p?playerLink(p):'—';};
  return '<p><b>Alterações face ao último jogo</b> <span class="muted">('+esc(rr+' '+sc+' com '+jrO(other))+')</span>:</p>'+
    (IN.length||OUT.length?'<ul class="f51-chg">'+(IN.length?'<li class="in">↑ '+IN.map(nm).join(' · ')+'</li>':'')+(OUT.length?'<li class="out">↓ '+OUT.map(nm).join(' · ')+'</li>':'')+'</ul>':'<p class="muted">O mesmo cinco do último jogo.</p>');
}
function f51Advice(n,L1,L2){
  if(PM22.adv51?.key===PM22.key)return PM22.adv51;
  const P=id=>state.players[id],opp=L2.team,mineF=L1.five.map(P).filter(p=>p&&p.role!=='GR');
  const dang=L2.called.map(P).filter(p=>p&&p.role!=='GR').sort((a,b)=>(b.goals??0)-(a.goals??0)||b.rating-a.rating);
  const sk=p=>{try{return skillValues(p);}catch{return {};}};
  let st=null;try{st=coachStyle(opp);}catch{}
  const lab=String(st?.label??'')+' '+String(st?.hint??'');
  let A;
  if(dang[0]&&(dang[0].goals??0)>=3&&(dang[0].goals??0)-(dang[1]?.goals??0)>=2&&mineF.length){
    const m=[...mineF].sort((a,b)=>(sk(b).marking??10)-(sk(a).marking??10))[0];
    A={instr:'mark',who:[m.id],txt:'Marcar '+dang[0].name+' de perto deve melhorar as nossas hipóteses.',how:'põe a instrução «Marcar o principal rematador» em '+m.name+', só neste jogo.'};
  }else if(/contra|transi|rápid/i.test(lab)&&mineF.length){
    const b=[...mineF].filter(p=>p.role==='DefesaMedio').sort((a,b)=>(sk(b).positioning??10)-(sk(a).positioning??10))[0]??mineF[0];
    A={instr:'base',who:[b.id],txt:'Ficar com um jogador na base trava os contra-ataques deles.',how:'põe a instrução «Ficar na base» em '+b.name+', só neste jogo.'};
  }else{
    const f=mineF.filter(p=>p.role==='Avancado').slice(0,2);const who=(f.length?f:mineF.slice(0,2));
    A={instr:'press',who:who.map(p=>p.id),txt:'Pressionar quando saem a jogar deve melhorar as nossas hipóteses.',how:'põe a instrução «Pressionar o portador» em '+who.map(p=>p.name).join(' e ')+', só neste jogo.'};
  }
  PM22.adv51={key:PM22.key,on:null,...A};return PM22.adv51;
}
function f51Posts(n,L1,ctx){
  if(PM22.posts51?.key===PM22.key)return PM22.posts51.L;
  const P=id=>state.players[id],opp=n.home===state.team?n.away:n.home,C=[];
  const young=L1.called.map(P).filter(p=>p&&(p.age??25)<=20)[0];if(young)C.push('Contente por ver o '+young.name+' na convocatória. Merece.');
  let cold=null,hot=null;try{cold=L1.five.map(P).filter(p=>p&&p.role!=='GR'&&playerForm(p)<=-2)[0];hot=L1.five.map(P).filter(p=>p&&playerForm(p)>=2)[0];}catch{}
  if(cold)C.push(cold.name+' outra vez no cinco? Não está em boa forma.');
  if(hot)C.push('O '+hot.name+' está num grande momento. Hoje marca.');
  try{const a=pm22Absent(state.team,pm22Day(n),n.label)[0];if(a)C.push('Sem o '+a[1].name+' vai ser mais difícil. Espero que o banco responda.');}catch{}
  const fin=/final/i.test(String(n.stage??''));
  C.push(n.friendly?'É um particular, mas quero ver o que vale este plantel.':ctx.rival?'Dia de dérbi! Hoje não há desculpas.':fin?'Dia de final! Vamos buscar a taça!':ctx.diff>=1?'Hoje é para ganhar com autoridade.':ctx.diff<=-1?'Contra '+jrO(opp)+' é difícil, mas acredito.':'Acho que esta é a nossa equipa mais forte. Vamos!');
  const dang=(pm22Sheet(n).opp.called??[]).map(P).filter(p=>p&&p.role!=='GR').sort((a,b)=>(b.goals??0)-(a.goals??0))[0];
  if(C.length<3&&dang&&(dang.goals??0)>=2)C.splice(C.length-1,0,'Cuidado com o '+dang.name+'. Já leva '+dang.goals+' golos esta época.');
  const cap=state.players[pm22Captain(state.team,L1.called)];
  if(C.length<3&&cap)C.splice(C.length-1,0,cap.name+' de capitão. Confio neste grupo.');
  if(C.length<3)C.splice(C.length-1,0,n.friendly?'Bom teste antes do que aí vem.':/taça|cup|copa|coupe|pokal/i.test(String(n.label))?'Dia de taça. Aqui não há segunda oportunidade.':'Vamos, '+club(state.team)+'! Estamos convosco.');
  const pick=C.slice(-3),r=lrRnd('f51p|'+PM22.key),col=['#2a6fb0','#8a3a1a','#1f6f43','#6a3aa0'];
  const L=pick.map((t,i)=>{let nm='Adepto';try{nm=academyName(state.team,new Set());}catch{}
    return {nm,ini:nm.split(' ').map(w=>w[0]).join('').slice(0,2),t,c:col[i%col.length],h:i===2?'Há 2 minutos':'Há momentos',lk:Math.round(300+r()*2200)};});
  PM22.posts51={key:PM22.key,L};return L;
}
pm22Ficha=function(n,old){
  const {opp:L2,mine:L1,day}=pm22Sheet(n),opp=L2.team,ctx=lrCtx(n);
  const H=n.home===state.team?L1:L2,A=n.home===state.team?L2:L1,P=id=>state.players[id];
  let ko='';try{ko=n.friendly?'18:00':kickoff(n)??'';}catch{}
  let venue='';try{const v=gameVenue(n);venue=v?.name??('Pavilhão de '+(v?.city??'—'));}catch{}
  let refs='';try{const r=typeof gameReferees==='function'?gameReferees(n):null;if(r)refs=r.map(x=>{const w=String(x[1]).split(' '),l=w.pop();return esc(w.join(' '))+' <b>'+esc(l.toUpperCase())+'</b>';}).join(' e ')+refTag(r);}catch{}
  let date='';try{date=n.friendly?shortDate(n.day):matchDate(n);}catch{}
  let fase='';try{fase=String(fxStage(n)??n.stage??'');}catch{fase=n.stage??'';}
  const prova=n.friendly?'Jogo particular':cf50Prova(n.label);
  // esquerda: o adjunto
  let style='';try{const st=coachStyle(opp),co=clubCoach(opp),sys=attackSystems[st.plan?.organizedAttack]?.label;style=(co?esc(coachName(co))+' · ':'')+esc(st.label)+(sys?' · '+esc(sys):'');}catch{}
  const dang=L2.called.map(P).filter(p=>p&&p.role!=='GR').sort((a,b)=>(b.goals??0)-(a.goals??0)||b.rating-a.rating).slice(0,2);
  const A1=f51Advice(n,L1,L2);
  const tip='<div class="tipbox"><p>«'+esc(A1.txt)+'»</p>'+(A1.on==null?'<button type="button" data-f51="adv:yes">Fazer isso</button><button type="button" class="o" data-f51="adv:no">Eu resolvo</button><small>«Fazer isso» '+esc(A1.how)+'</small>':
    '<small>'+(A1.on?'Feito: '+esc(A1.how.replace(/^põe/,'pus')):'Ficou contigo.')+'</small>')+'</div>';
  const ab=t=>{const li=pm22Absent(t,day,n.label);return li.length?li.slice(0,3).map(([k,p,w])=>playerLink(p)+' <small>('+w+')</small>').join(', '):'ninguém';};
  const left='<div class="f51-pnl"><h5>O adjunto sobre '+esc(jrO(opp))+'</h5>'+f51Changes(opp,L2)+
    (style?'<p><b>Como joga:</b> '+style+'</p>':'')+
    (dang.length?'<p><b>A vigiar:</b> '+dang.map(p=>playerLink(p)+' <small>('+((p.goals??0)?(p.goals)+' golo'+(p.goals===1?'':'s'):({DefesaMedio:'defesa/médio',Avancado:'avançado'}[p.role]??'jogador')+', dos melhores do plantel')+')</small>').join(' · ')+'</p>':'')+tip+
    '<div class="who"><i>A</i> Adjunto · Ausências</div><p>'+esc(club(opp))+': '+ab(opp)+'.</p><p>'+esc(club(state.team))+': '+ab(state.team)+'.</p></div>';
  // centro: folha oficial
  const capH=pm22Captain(H.team,H.called),capA=pm22Captain(A.team,A.called);
  const row=(a,b)=>{const pa=P(a),pb=P(b);return '<tr><td class="r">'+(pa?f51Nm(pa,capH):'')+'</td><td class="n">'+(pa?.shirt??'')+'</td><td class="n">'+(pb?.shirt??'')+'</td><td>'+(pb?f51Nm(pb,capA):'')+'</td></tr>';};
  const rows=(x,y)=>{const k=Math.max(x.length,y.length);let h='';for(let i=0;i<k;i++)h+=row(x[i],y[i]);return h;};
  const bH=H.called.filter(id=>!H.five.includes(id)),bA=A.called.filter(id=>!A.five.includes(id));
  const col=t=>{try{return crestTint(t).club;}catch{return '#2b3a4f';}};
  const centre='<div class="f51-sheet"><div class="hd">'+[esc(date)+(ko?' · '+esc(ko):''),esc(prova)+(fase?' · '+esc(fase):''),venue?esc(venue):''].filter(Boolean).join(' · ')+'</div>'+
    '<div class="tm"><div class="cr" style="background:'+col(H.team)+'">'+crestBadge(H.team,62)+'</div><div class="t"><b>FICHA DE JOGO OFICIAL</b><small>'+esc(prova)+(fase?' · '+esc(fase):'')+'</small></div><div class="cr" style="background:'+col(A.team)+'">'+crestBadge(A.team,62)+'</div></div>'+
    '<div class="nm2"><div>'+esc(club(H.team).toUpperCase())+'<small>Treinador: '+esc(f51Coach(H.team)||'—')+'</small></div><div>–</div><div>'+esc(club(A.team).toUpperCase())+'<small>Treinador: '+esc(f51Coach(A.team)||'—')+'</small></div></div>'+
    '<table>'+rows(H.five,A.five)+'</table><div class="sb">SUPLENTES</div><table>'+rows(bH,bA)+'</table>'+(refs?'<div class="ref">Árbitros: '+refs+'</div>':'')+'</div>';
  // direita: adeptos, apostas, imprensa
  const posts=f51Posts(n,L1,ctx).map(x=>'<div class="post"><div class="h"><i style="background:'+x.c+'">'+esc(x.ini)+'</i><div><b>'+esc(x.nm)+'</b><small>'+esc(x.h)+'</small></div></div><p>'+esc(x.t)+'</p><span class="lk">👍 '+x.lk.toLocaleString('pt-PT')+'</span></div>').join('');
  let odds='';
  if(!n.friendly)try{const [o1,ox,o2]=jrOdds(n),bk=OD46_BK[countries[clubs[state.team]?.country]]??'bet365';
    odds='<h5 class="sub">Casas de apostas · '+esc(bk)+'</h5><div class="odds"><div>'+esc(club(n.home))+' <b>'+o1+'</b></div><div>Empate <b>'+ox+'</b></div><div>'+esc(club(n.away))+' <b>'+o2+'</b></div></div>';}catch{}
  let press='';
  try{const tpl=document.createElement('template');tpl.innerHTML=old;const s=tpl.content.querySelector('.ix-press');if(s){s.classList.add('pm22-press','f51-press');press=s.outerHTML.replace('<h2>Conferência de antevisão</h2>','<h5 class="sub">Conferência de antevisão</h5>');}}catch(e){console.error(e);}
  const right='<div class="f51-pnl"><h5>Adeptos nas redes</h5>'+posts+odds+press+'</div>';
  return '<div class="fx-page pm-page pm22-page bl51-page dim" data-bl51="'+state.team+'">'+pm22Bar(n,'ficha')+'<div class="f51-grid">'+left+centre+right+'</div></div>';
};
// ---------- cliques ----------
window.addEventListener('click',e=>{
  if(typeof state==='undefined'||!state)return;
  const t=e.target.closest?.('[data-l51],[data-d51],[data-cf51],[data-f51]');if(!t)return;
  if(t.closest('.plink')&&!t.matches('[data-l51^="pl:"]'))return;
  e.preventDefault();e.stopImmediatePropagation();
  try{
    if(t.dataset.f51){const A=PM22.adv51;if(A&&A.key===PM22.key&&A.on==null)A.on=t.dataset.f51==='adv:yes';render();return;}
    if(t.dataset.cf51){
      if(t.dataset.cf51==='next'){const s=ixFind(CF51.sid);CF51.ack=s?.results?.length??CF51.ack;render();return;}
      if(t.dataset.cf51==='folha')return d51Go('folha');
      return;
    }
    if(t.dataset.d51)return d51Go(t.dataset.d51);
    const a=t.dataset.l51;let o=null,where='';
    const g=state.matchSummary;
    if(g?.d51?.s==='ft'){o=d51FtO(g);where='ft';}
    else if(state.match?.lr22?.h51&&state.match.htStop&&atHalfTime(state.match)){o=l51HtO(state.match);where='ht';}
    else{const n=pm22Sync();if(n&&PM22.on&&PM22.step==='balneario'){o=l51PreO(n);where='pre';}}
    if(!o)return;
    const ch=l51Do(o,a);if(!ch)return;
    if(where==='ht'){try{plCache=new Map();}catch{}commit();}
    else if(where==='ft')commit();
    else render();
  }catch(err){console.error(err);}
},true);
renderView=(prev=>function(){
  prev();
  try{d51Render();}catch(e){console.error(e);}
  try{bl51Apply();}catch(e){console.error(e);}
  try{cf51Run();}catch(e){console.error(e);}
})(renderView);
"""

CSS = r"""
/* ===== V6.51 · Dia de jogo ===== */
#app .bl51-page{position:relative;background-color:#151a22;background-size:cover;background-position:center;border-radius:14px;overflow:hidden;min-height:calc(100vh - 150px);padding-bottom:10px}
#app .bl51-page::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,8,12,.55),rgba(6,8,12,.25) 30%,rgba(6,8,12,.45) 70%,rgba(6,8,12,.8));pointer-events:none}
#app .bl51-page.dim::before{background:rgba(6,8,12,.66)}
#app .bl51-page>*{position:relative}
#app .bl51-page .pm22-bar{margin:12px 14px 0;background:#0e1219e8;border:1px solid #ffffff1a;border-radius:12px}
#app .l51-room{display:grid;grid-template-columns:300px minmax(0,1fr) 300px;gap:14px;padding:12px 14px;height:calc(100vh - 240px);min-height:380px}
#app .l51-col{max-height:100%;min-height:0;overflow:auto;padding-right:2px}
#app .l51-col h6{margin:0 0 6px;font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;color:#ffd56e;display:flex;align-items:center;gap:6px}
#app .l51-col h6::before{content:"";width:6px;height:6px;border-radius:50%;background:#ffd56e}
#app .l51-card{position:relative;background:#0d1119ec;border:1px solid #ffffff1e;border-radius:10px;padding:7px 9px 8px;margin-bottom:8px;cursor:pointer;transition:border-color .15s}
#app .l51-card:hover{border-color:#ffffff40}
#app .l51-card.sel{border-color:#ffd56e;box-shadow:0 0 0 1px #ffd56e}
#app .l51-card .top{display:flex;align-items:center;gap:8px}
#app .l51-card .num{width:26px;height:26px;border-radius:6px;display:grid;place-items:center;font-weight:900;font-size:.8rem;color:var(--club-ink,#fff);background:var(--club,#2b3a4f);flex:none}
#app .l51-card .pos{font-size:.64rem;font-weight:900;padding:2px 5px;border-radius:4px;background:#2b3346;color:#c9cfdb;flex:none}
#app .l51-card .nm{min-width:0}
#app .l51-card .nm b{display:block;font-size:.9rem;line-height:1.1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#e8ecf3}
#app .l51-card .nm small{color:#8a93a6;font-size:.72rem}
#app .l51-card .l51-g{color:#ffd56e;font-size:.6rem;letter-spacing:1px;margin-left:auto}
#app .l51-card .l51-cd{width:9px;height:12px;border-radius:2px;flex:none}
#app .l51-card .l51-cd.b{background:#2f7be0}#app .l51-card .l51-cd.r{background:#d8333b}
#app .l51-card .nt{margin-left:auto;font-weight:900;font-size:.78rem;padding:1px 6px;border-radius:5px;background:#2b3346;color:#e8ecf3}
#app .l51-card .l51-g+.nt,#app .l51-card .l51-cd+.nt{margin-left:4px}
#app .l51-card .nt.hi{background:#1f8a4c;color:#eafff1}#app .l51-card .nt.lo{background:#8a3a1a;color:#ffe9dc}
#app .l51-mood{display:flex;align-items:center;gap:6px;margin-top:6px;padding:3px 8px;border-radius:6px;font-weight:800;font-size:.8rem}
#app .l51-mood .fc{width:14px;height:14px;border-radius:50%;flex:none;border:2px solid currentColor}
#app .l51-mood.g{background:#5d7a1c;color:#eaffc2}#app .l51-mood.n{background:#38404f;color:#dfe4ee}#app .l51-mood.y{background:#7a4a12;color:#ffe2b8}#app .l51-mood.r{background:#7a1f1f;color:#ffd6d6}
#app .l51-mood s{opacity:.65;font-weight:600}
#app .l51-mood em{margin-left:auto;font-style:normal;font-weight:600;font-size:.7rem;opacity:.85;text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:60%}
#app .l51-re{font-size:.74rem;color:#ffd56e;margin-top:4px}
#app .l51-mid{display:flex;flex-direction:column;min-width:0;min-height:0}
#app .l51-ctx{margin-top:clamp(12px,calc(100vh - 900px),110px);display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
#app .l51-ctx span{background:#0d1119e6;border:1px solid #ffffff1e;border-radius:999px;padding:4px 10px;font-size:.78rem;color:#dfe4ee}
#app .l51-ctx span b{color:#ffd56e}
#app .l51-talk{margin-top:10px;background:#12161fef;border:1px solid #ffffff1e;border-radius:12px;padding:12px 14px;flex:1;min-height:0;display:flex;flex-direction:column}
#app .l51-talk .trow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:8px}
#app .l51-talk .trow>b{font-size:.78rem;color:#aab3c5;min-width:70px}
#app .l51-talk .pill{padding:5px 11px;border-radius:7px;background:#1b2130;border:1px solid #ffffff18;color:#dfe4ee;font:inherit;font-weight:700;cursor:pointer}
#app .l51-talk .pill.on{background:#ffb238;border-color:#ffb238;color:#1a1200}
#app .l51-talk .adv{font-size:.8rem;color:#aab3c5;margin:2px 0 8px;padding:6px 10px;border-left:3px solid #ffd56e;background:#ffffff08;border-radius:0 6px 6px 0}
#app .l51-talk .adv b{color:#ffd56e}#app .l51-talk .adv span{color:#8a93a6}
#app .l51-talk .dl{font-size:.7rem;font-weight:900;letter-spacing:.1em;color:#ffb238;margin:2px 0 6px}
#app .l51-talk .lines{overflow:auto;min-height:0;flex:1}
#app .l51-talk .ln{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:#1a1f2b;border:1px solid #ffffff14;border-radius:7px;padding:8px 11px;margin-bottom:6px;color:#e8ecf3;font:inherit;font-size:.92rem;cursor:pointer}
#app .l51-talk .ln:hover{border-color:#ffd56e88;background:#20263a}
#app .l51-talk .ln .tg{font-size:.66rem;font-weight:900;letter-spacing:.05em;background:#ffb238;color:#1a1200;border-radius:4px;padding:2px 6px;white-space:nowrap}
#app .l51-talk .ln .ty{margin-left:auto;font-size:.66rem;color:#8a93a6;white-space:nowrap}
#app .l51-talk .lines.done{opacity:.4}
#app .l51-talk .said{background:#0e2416;border:1px solid #2f7a4a;border-radius:8px;padding:9px 12px;margin-bottom:8px}
#app .l51-talk .said.bad{background:#2a1212;border-color:#8a3030}#app .l51-talk .said.mix{background:#2a2410;border-color:#8a7a30}
#app .l51-talk .said p{margin:2px 0;color:#e8ecf3}#app .l51-talk .said .q{font-size:.95rem}#app .l51-talk .said .q b{color:#ffd56e}#app .l51-talk .said .q span{color:#8a93a6}
#app .l51-talk .fx{margin-top:auto;padding-top:8px;border-top:1px solid #ffffff14;font-size:.8rem;color:#aab3c5;display:flex;gap:14px;flex-wrap:wrap}
#app .l51-talk .fx b.g{color:#7fe0a0}#app .l51-talk .fx b.r{color:#ff9a9a}
#app .l51-note{margin:6px 0 0;font-size:.7rem;color:#8a93a6}
#app .l51-ht{border-radius:12px;min-height:0;margin-top:8px}
#app .l51-ht .l51-room{height:calc(100vh - 330px);min-height:340px}
#app .l51-ht .l51-ctx{margin-top:clamp(8px,calc(100vh - 960px),40px)}
/* ficha */
#app .f51-grid{display:grid;grid-template-columns:minmax(250px,330px) minmax(380px,560px) minmax(250px,330px);gap:16px;justify-content:center;padding:16px 14px}
#app .f51-pnl{background:#12161fef;border:1px solid #ffffff1e;border-radius:12px;padding:12px 14px;max-height:calc(100vh - 272px);overflow:auto}
#app .f51-pnl h5{margin:0 0 8px;font-size:.72rem;letter-spacing:.09em;text-transform:uppercase;color:#ffd56e;display:flex;gap:6px;align-items:center}
#app .f51-pnl h5::before{content:"";width:6px;height:6px;border-radius:50%;background:#ffd56e}
#app .f51-pnl h5.sub{margin-top:12px}
#app .f51-pnl p{margin:5px 0;color:#cfd6e3}
#app .f51-pnl .who{display:flex;align-items:center;gap:8px;margin:10px 0 4px;color:#8a93a6;font-size:.74rem;font-weight:800;text-transform:uppercase;letter-spacing:.05em}
#app .f51-pnl .who i{width:22px;height:22px;border-radius:50%;background:#2b3a55;display:grid;place-items:center;font-style:normal;color:#ffd56e}
#app .f51-pnl .tipbox{background:#1a1f2b;border:1px solid #ffd56e55;border-radius:8px;padding:9px 11px;margin-top:8px}
#app .f51-pnl .tipbox p{color:#ffd56e;margin:0 0 8px}
#app .f51-pnl .tipbox button{background:#ffb238;border:0;border-radius:6px;padding:5px 12px;font:inherit;font-weight:800;cursor:pointer;margin-right:6px;color:#1a1200}
#app .f51-pnl .tipbox button.o{background:transparent;border:1px solid #ffffff40;color:#e8ecf3}
#app .f51-pnl .tipbox small{display:block;color:#8a93a6;font-size:.74rem;margin-top:6px}
#app .f51-chg{margin:4px 0;padding-left:0;list-style:none}
#app .f51-chg li{margin:3px 0}#app .f51-chg .in{color:#7fe0a0}#app .f51-chg .out{color:#ff9a9a}
#app .f51-sheet{background:#f4f2ee;color:#16181d;border-radius:4px;overflow:hidden;box-shadow:0 10px 40px #0009;align-self:start}
#app .f51-sheet .hd{background:#b3121b;color:#fff;text-align:center;font-size:.8rem;padding:6px}
#app .f51-sheet .tm{display:grid;grid-template-columns:110px 1fr 110px;align-items:center}
#app .f51-sheet .tm .cr{height:80px;display:grid;place-items:center}
#app .f51-sheet .tm .t{text-align:center}
#app .f51-sheet .tm .t b{display:block;font-size:1.05rem;letter-spacing:.02em}
#app .f51-sheet .tm .t small{color:#444}
#app .f51-sheet .nm2{display:grid;grid-template-columns:1fr 16px 1fr;padding:8px 14px 0;font-weight:900;font-size:.95rem}
#app .f51-sheet .nm2 div:first-child{text-align:right}#app .f51-sheet .nm2 div:nth-child(2){text-align:center}
#app .f51-sheet .nm2 small{display:block;font-weight:500;color:#555;font-size:.74rem}
#app .f51-sheet table{width:100%;border-collapse:collapse;margin:6px 0}
#app .f51-sheet td{padding:2px 6px;font-size:.92rem;color:#16181d;border:0;background:none}
#app .f51-sheet td.r{text-align:right}#app .f51-sheet td.n{width:34px;text-align:center;font-weight:800}
#app .f51-sheet .plink{color:#16181d;font-size:.92rem}
#app .f51-sheet .sb{text-align:center;font-size:.7rem;font-weight:900;letter-spacing:.1em;margin-top:6px;color:#333}
#app .f51-sheet .ref{text-align:center;padding:8px;font-size:.85rem;border-top:1px solid #ddd;margin-top:6px}
#app .f51-pnl .post{background:#1a1f2b;border:1px solid #ffffff14;border-radius:8px;padding:9px 11px;margin-bottom:8px}
#app .f51-pnl .post .h{display:flex;gap:8px;align-items:center}
#app .f51-pnl .post .h i{width:32px;height:32px;border-radius:7px;display:grid;place-items:center;font-style:normal;font-weight:900;color:#fff;flex:none}
#app .f51-pnl .post .h b{display:block;color:#e8ecf3}#app .f51-pnl .post .h small{color:#8a93a6}
#app .f51-pnl .post p{margin:6px 0 4px;color:#dfe4ee}
#app .f51-pnl .post .lk{color:#8a93a6;font-size:.78rem}
#app .f51-pnl .odds{display:grid;grid-template-columns:1fr;gap:6px;margin-top:6px}
#app .f51-pnl .odds div{background:#1a1f2b;border:1px solid #ffffff14;border-radius:7px;padding:6px 9px;display:flex;justify-content:space-between;color:#dfe4ee}
#app .f51-pnl .odds b{color:#ffd56e}
#app .f51-pnl .f51-press{background:none;border:0;padding:0;margin:0;box-shadow:none}
/* fim do jogo, conferência e folha */
#app .d51-page{margin:6px}
#app .d51-bar{display:flex;align-items:center;gap:8px;margin:12px 14px 0;padding:9px 12px;background:#0e1219e8;border:1px solid #ffffff1a;border-radius:12px}
#app .d51-bar .k{font-size:.72rem;font-weight:900;letter-spacing:.1em;color:#ffd56e;margin-right:6px}
#app .d51-bar .mt{margin-left:auto;display:flex;align-items:center;gap:8px;font-weight:800;color:#e8ecf3}
#app .d51-bar .mt b{font-size:1.1rem;margin:0 4px}
#app .d51-bar .mt small{color:#8a93a6;font-weight:600}
#app .d51-go{margin-left:12px;background:#e01a22;color:#fff;border:0;border-radius:8px;padding:8px 14px;font:inherit;font-weight:900;cursor:pointer}
#app .d51-skip{display:block;margin:10px auto 0;background:none;border:1px solid #ffffff40;color:#c9cfdb;border-radius:8px;padding:6px 12px;font:inherit;cursor:pointer}
#app .d51-lobby{width:520px;margin:120px auto 0;background:#0d1119f2;border:1px solid #ffd56e66;border-radius:12px;padding:18px 22px;text-align:center}
#app .d51-lobby h3{margin:0 0 6px;color:#ffd56e;letter-spacing:.06em}
#app .d51-lobby p{color:#cfd6e3}
#app .d51-lobby .d51-go{margin:6px 0 0}
#app .folha{padding:12px 14px}
#app .folha .fh{display:grid;grid-template-columns:1fr 280px 1fr;align-items:start;background:#12161ff2;border:1px solid #ffffff1e;border-radius:12px;padding:12px 18px}
#app .folha .fh .tm{display:grid;grid-template-columns:56px 1fr;gap:4px 12px;align-items:center}
#app .folha .fh .tm>:first-child{grid-row:span 2}
#app .folha .fh .tm b{font-size:1.3rem;color:#fff}
#app .folha .fh .tm ul{margin:0;padding:0;list-style:none;font-size:.82rem;color:#cfd6e3}
#app .folha .fh .tm ul b{font-size:.82rem;color:#ffd56e}
#app .folha .fh .tm.r{direction:rtl}#app .folha .fh .tm.r>*{direction:ltr}#app .folha .fh .tm.r ul{text-align:right}
#app .folha .fh .sc{text-align:center}#app .folha .fh .sc b{display:block;font-size:3rem;font-weight:900;line-height:1.05;color:#fff}#app .folha .fh .sc small{color:#aab3c5;display:block}
#app .folha .fm{margin:8px 4px;color:#aab3c5;font-size:.85rem}#app .folha .fm b{color:#ffd56e}
#app .folha .fg{display:grid;grid-template-columns:1fr 1fr 1.25fr;gap:12px}
#app .folha .pnl{background:#12161fef;border:1px solid #ffffff1e;border-radius:12px;padding:12px 14px;max-height:calc(100vh - 360px);overflow:auto}
#app .folha .pnl h5{margin:0 0 8px;font-size:.72rem;letter-spacing:.09em;text-transform:uppercase;color:#ffd56e;display:flex;gap:6px;align-items:center}
#app .folha .pnl h5::before{content:"";width:6px;height:6px;border-radius:50%;background:#ffd56e}
#app .folha .pnl h5.sub{margin-top:10px}
#app .folha .stt{width:100%;border-collapse:collapse}#app .folha .stt td{padding:4px 4px;border:0;background:none;color:#e8ecf3}
#app .folha .stt td.a,#app .folha .stt td.b{width:62px;font-weight:800;font-size:.9rem}#app .folha .stt td.a{text-align:right}#app .folha .stt td.b{text-align:left}
#app .folha .stt .lb{display:block;text-align:center;font-size:.76rem;color:#aab3c5}
#app .folha .stt .br{display:flex;gap:3px;height:6px}#app .folha .stt .br i{display:block;border-radius:3px}
#app .folha .nts{display:grid;grid-template-columns:1fr 1fr;gap:10px}
#app .folha .nts h6{margin:0 0 4px;color:#aab3c5;font-size:.78rem}
#app .folha .nts ul,#app .folha .tk{margin:0;padding:0;list-style:none}
#app .folha .nts li{display:flex;justify-content:space-between;align-items:center;padding:2px 0;font-size:.86rem;border-bottom:1px solid #ffffff0d;color:#e8ecf3}
#app .folha .nts li b{padding:0 6px;border-radius:4px;background:#2b3346}#app .folha .nts li b.hi{background:#1f8a4c}#app .folha .nts li b.lo{background:#8a3a1a}
#app .folha .tk li{font-size:.84rem;margin:4px 0;color:#dfe4ee}#app .folha .tk li>b{display:inline-block;min-width:96px;color:#aab3c5}
#app .folha .na{color:#8a93a6}
#app .folha .hl{background:#ffffff08;border-left:3px solid #ffd56e;padding:6px 10px;border-radius:0 6px 6px 0;margin:2px 0 8px;color:#dfe4ee}
#app .folha .hl b{color:#ffd56e}
#app .folha .cfa{margin:0;padding-left:18px;color:#dfe4ee}#app .folha .cfa li{margin-bottom:8px}#app .folha .cfa p{margin:2px 0;font-size:.86rem}#app .folha .cfa p.q{color:#aab3c5}#app .folha .cfa p.rr{color:#8fb4ff}
#app .folha .tn{font-size:.66rem;font-weight:900;letter-spacing:.06em;text-transform:uppercase;padding:1px 6px;border-radius:4px;background:#2b3346;color:#fff}
#app .folha .tn.t0{background:#2a6fb0}#app .folha .tn.t1{background:#1f6f43}#app .folha .tn.t2{background:#8a3a1a}#app .folha .tn.t3{background:#4a4f5c}
#app .folha .cft{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}#app .folha .cft span{background:#1a1f2b;border-radius:6px;padding:4px 9px;font-size:.82rem;color:#dfe4ee}
#app .folha .cft b.g{color:#7fe0a0}#app .folha .cft b.r{color:#ff9a9a}
/* conferência animada */
.pcx51{background:#07090f}
.pcx51 .pc-scene{z-index:0}
.pcx51 .pc24 .pw-shade{background:rgb(8,12,20);opacity:.97}
.pcx51.enter .pc24 .pw-shade{animation:pcx51l 1.1s ease-out forwards}
.pcx51.on .pc24 .pw-shade{animation:none;opacity:.62}
.pcx51.out .pc24 .pw-shade{animation:pcx51d 1.4s ease-in forwards}
@keyframes pcx51l{0%{opacity:.97}18%{opacity:.72}26%{opacity:.92}40%{opacity:.66}100%{opacity:.62}}
@keyframes pcx51d{from{opacity:.62}to{opacity:.82}}
.pcx51 .pcx-fl{position:absolute;inset:0;pointer-events:none;z-index:6}
.pcx51 .pcx-fl.all{background:rgba(255,255,255,.18)}
.pcx51 .pcx-fl i{position:absolute;width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:50%;background:radial-gradient(circle,#fff 0,#fff 8%,rgba(255,255,255,.55) 22%,rgba(255,255,255,0) 62%);animation:pcx51f .42s ease-out forwards}
@keyframes pcx51f{0%{opacity:0}15%{opacity:1}100%{opacity:0}}
.pcx51 .pcx-top{position:absolute;left:24px;right:24px;top:18px;display:flex;align-items:center;gap:14px;z-index:4}
.pcx51 .pcx-top .live{display:flex;align-items:center;gap:7px;background:#b3121b;color:#fff;font-weight:900;font-size:.75rem;letter-spacing:.1em;padding:4px 10px;border-radius:4px}
.pcx51 .pcx-top .live i{width:8px;height:8px;border-radius:50%;background:#fff;animation:pcx51p 1s infinite}
@keyframes pcx51p{50%{opacity:.2}}
.pcx51 .pcx-top .kick{color:#fff;font-weight:800;letter-spacing:.18em;font-size:.9rem;text-shadow:0 2px 8px #000}
.pcx51 .pcx-top .dots{margin-left:auto;display:flex;align-items:center;gap:6px;color:#fff;font-weight:700;text-shadow:0 2px 6px #000}
.pcx51 .pcx-top .dots b{width:12px;height:12px;border-radius:50%;border:2px solid #ffffffaa}
.pcx51 .pcx-top .dots b.ok{background:#ffd56e;border-color:#ffd56e}.pcx51 .pcx-top .dots b.cur{border-color:#ffd56e;box-shadow:0 0 0 3px #ffd56e44}
.pcx51 .pcx-top .dots span{margin-left:6px}
.pcx51 .pcx-head{position:absolute;left:40px;top:70px;z-index:4;opacity:0;transform:translateY(-10px);transition:all .6s .9s}
.pcx51.enter .pcx-head{opacity:1;transform:none}
.pcx51.on .pcx-head,.pcx51.on .pcx-side{transition:none}
.pcx51 .pcx-head h2{font-size:3.4rem;margin:0;color:#fff;text-shadow:0 0 3px #000,0 2px 6px #000,0 4px 18px rgba(0,0,0,.95)}
.pcx51 .pcx-head .fase{margin:2px 0;color:#ffd56e;font-weight:800;font-size:1.05rem;text-shadow:0 2px 6px #000}
.pcx51 .pcx-head .res{display:flex;align-items:center;gap:10px;color:#fff;font-weight:800;font-size:1.25rem;text-shadow:0 2px 6px #000;margin:6px 0}
.pcx51 .pcx-side{position:absolute;right:24px;top:70px;width:300px;z-index:4;background:#0d1119e8;border:1px solid #ffffff22;border-radius:12px;padding:12px 14px;opacity:0;transition:opacity .6s 1.1s}
.pcx51.enter .pcx-side{opacity:1}
.pcx51 .pcx-side h5{margin:0 0 6px;font-size:.72rem;letter-spacing:.09em;text-transform:uppercase;color:#ffd56e}
.pcx51 .pcx-side dl{display:grid;grid-template-columns:auto 1fr;gap:3px 10px;margin:0;font-size:.82rem}.pcx51 .pcx-side dt{color:#9aa6bd;font-weight:600}.pcx51 .pcx-side dd{margin:0;color:#e8ecf3}
.pcx51 .fxs{margin-top:10px;display:grid;grid-template-columns:1fr 1fr;gap:6px}
.pcx51 .fx1{position:relative;background:#1a1f2b;border-radius:7px;padding:5px 9px;display:flex;justify-content:space-between;font-size:.82rem;color:#e8ecf3}
.pcx51 .fx1 b.g{color:#7fe0a0}.pcx51 .fx1 b.r{color:#ff9a9a}
.pcx51 .fx1 em{position:absolute;right:8px;top:-4px;font-style:normal;font-weight:900;animation:pcx51y 1.6s ease-out forwards}
.pcx51 .fx1 em.g{color:#7fe0a0}.pcx51 .fx1 em.r{color:#ff9a9a}
@keyframes pcx51y{0%{opacity:0;transform:translateY(8px)}20%{opacity:1}100%{opacity:0;transform:translateY(-22px)}}
.pcx51 .pcx-q{position:absolute;left:50%;transform:translateX(-50%);bottom:24px;width:min(1180px,92%);z-index:5}
.pcx51 .pcx-q .jr{display:flex;align-items:center;gap:10px;background:#0d1119ee;border:1px solid #ffffff22;border-radius:10px 10px 0 0;padding:8px 12px;width:max-content;animation:pcx51s .45s ease-out}
@keyframes pcx51s{from{opacity:0;transform:translateX(-30px)}to{opacity:1;transform:none}}
.pcx51 .pcx-q .jr .hand{font-size:1.2rem;animation:pcx51w 1s ease-in-out 2}
@keyframes pcx51w{50%{transform:rotate(-18deg)}}
.pcx51 .pcx-q .jr .ini{width:34px;height:34px;border-radius:50%;background:#2b3a55;display:grid;place-items:center;font-weight:900;color:#ffd56e}
.pcx51 .pcx-q .jr b{display:block;color:#fff}.pcx51 .pcx-q .jr small{color:#8fb4ff;font-weight:700}
.pcx51 .pcx-q .jr .more{margin-left:14px;color:#8a93a6;font-size:.78rem}
.pcx51 .pcx-q .qq{margin:0;background:#0d0f14f2;border:1px solid #ffffff22;border-radius:0 10px 10px 10px;padding:12px 16px;font-size:1.2rem;min-height:56px;color:#fff}
.pcx51 .pcx-q .qq .cur{font-style:normal;color:#ffd56e;animation:pcx51p .8s infinite}
.pcx51 .pcx-q .ans{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:8px}
.pcx51 .pcx-q .ans.wait{visibility:hidden}
.pcx51 .pcx-q .an{text-align:left;background:#121722f2;border:1px solid #ffffff22;border-radius:10px;padding:9px 11px;color:#e8ecf3;font:inherit;font-size:.92rem;cursor:pointer;animation:pcx51u .35s ease-out both}
.pcx51 .pcx-q .ans.now .an{animation:none}
.pcx51 .pcx-q .an b{display:block;color:#ffd56e;margin-bottom:3px;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase}
.pcx51 .pcx-q .an:hover:not(:disabled){border-color:#ffd56e}
.pcx51 .pcx-q .an.pick{border-color:#ffd56e;background:#2a2410f2;box-shadow:0 0 18px #ffd56e55}
.pcx51 .pcx-q .an.off{opacity:.35}
@keyframes pcx51u{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.pcx51 .pcx-q .reac{margin:8px 2px 0;color:#dfe4ee;min-height:20px;text-shadow:0 2px 6px #000}
.pcx51 .pcx-q .reac b{color:#8fb4ff}
.pcx51 .nx{margin-top:8px;background:#e01a22;color:#fff;border:0;border-radius:8px;padding:9px 16px;font:inherit;font-weight:900;cursor:pointer;float:right;animation:pcx51u .3s ease-out}
.pcx51 .endc{background:#0d1119f2;border:1px solid #ffd56e66;border-radius:12px;padding:16px 20px;text-align:center;animation:pcx51u .5s ease-out;color:#e8ecf3}
.pcx51 .endc h3{margin:0 0 6px;letter-spacing:.2em;color:#ffd56e}
.pcx51 .endc .nx{float:none}
"""

js = JS.replace("__IMG__", IMG).replace("__MASK__", MASK).replace("__PL__", json.dumps(PL, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", js + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
