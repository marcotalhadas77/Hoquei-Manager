"""V5.27 · Patrocínios ao longo da época (pedido do utilizador; prévia aprovada em versoes/previa_patrocinios.html e
lista de empresas em versoes/lista_empresas_patrocinio.html).
- Sai a tarefa «Escolher patrocinadores» e a escolha de uma vez no início da época (`sponsorOffers` devolve [],
  `signSponsors` deixa de assinar). Os contratos antigos das gravações passam para o sistema novo e acabam na data deles.
- As propostas chegam como mensagens ao longo da época (mais na pré-época, ago–out, e em janeiro): camisola, calções e
  8 placas no pavilhão (propostas pequenas, 500–5 000 €). Aceitar / Negociar / Recusar; sem resposta acaba ao fim de
  7 dias e nunca impede de avançar o dia.
- Negociação numa janela própria (`#sp7Ov`): valor, duração 1–4 épocas, prémio de campeão e prémio por taça ganha;
  a empresa tem um máximo escondido e paciência; contraproposta, «última proposta», desiste. A janela explica as regras.
- Valores pela dimensão do clube (`sp7Fair`): elite ≈ 100 mil € a camisola, fortes ≈ 40 mil, os outros 6% do capital
  inicial (2–25 mil); calções 28%; placas 4,5% (500–5 000 €); sobem ou descem com a reputação ganha/perdida.
- Empresas reais de cada país (`SP7_CO`, grandes para clubes de topo, médias para os outros e placas) e as marcas de
  hóquei (`SP7_HK`) em todos os países. Os outros clubes fazem o mesmo (assinam logo); notícias só dos grandes
  negócios da camisola no teu país.
- Pagamento mensal de setembro a junho (1/10 do valor por época em cada mês); prémios pagos no fecho da época.
- Finanças › Patrocínio refeita (`sponsorPanel`): camisola, calções, 8 placas, propostas abertas, totais e histórico.
- Pista 2D do jogo ao vivo: placas por cima e por baixo da pista com as empresas do clube da casa (lugar vazio = nome
  do clube); campo neutro = marcas da competição. O chão (AZEMAD) e o emblema no centro ficam iguais.
Dados em `state.sp7` = {c:{[clube]:{shirt,shorts,b:[8],last}}, off:[propostas], hist:[contratos], seq, pm, by}."""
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
// ===== V5.27 · Patrocínios ao longo da época (propostas, negociação, placas do pavilhão) =====
const SP7_CO={
  'Portugal':[['Galp','EDP','Millennium bcp','Caixa Geral de Depósitos','Novo Banco','Fidelidade','Ageas','MEO','NOS','Vodafone','Continente','Pingo Doce','Super Bock','Sagres','Delta Cafés','Mota-Engil','Brisa','CTT'],
    ['Sumol','Compal','Mimosa','Nobre','Ramirez','Nicola','Sical','Renova','Vista Alegre','Corticeira Amorim','Bial','Science4you','Intermarché','Tranquilidade']],
  'Espanha':[['Santander','BBVA','CaixaBank','Movistar','Iberdrola','Repsol','Mapfre','Mercadona','El Corte Inglés','Estrella Damm','Mahou'],
    ['Estrella Galicia','Seur','Campofrío','Cuétara','ColaCao','Font Vella','Chupa Chups','Freixenet','Codorníu','Nocilla']],
  'Itália':[['Enel','Eni','UniCredit','Intesa Sanpaolo','Generali','TIM','Barilla','Ferrero','Lavazza','Pirelli'],
    ['Peroni','Birra Moretti','Mutti','Rana','Kimbo','Segafredo','Balocco','San Pellegrino','Illy','Conad','Esselunga']],
  'França':[['TotalEnergies','BNP Paribas','Crédit Agricole','Société Générale','Orange','Carrefour','E.Leclerc','AXA','Michelin','Renault'],
    ['Intermarché','Système U','Groupama','Bonduelle','Président','Le Gaulois','Kronenbourg','Brioche Pasquier','St Michel']],
  'Suíça':[['UBS','Swisscom','Nestlé','Migros','Coop','Swiss Life','Raiffeisen'],['Rivella','Lindt','Ricola','Emmi','Ovomaltine']],
  'Alemanha':[['Deutsche Telekom','Allianz','Volkswagen','Lidl','Aldi','Sparkasse'],['Haribo','Bitburger','Krombacher','Erdinger','Puma']],
  'Inglaterra':[['Barclays','HSBC','Tesco',"Sainsbury's",'BT','Aviva'],['Lucozade','Carling','Greggs','Warburtons']],
  'Argentina':[['YPF','Banco Galicia','Banco Nación','Personal','Mercado Libre','Quilmes'],['Arcor','Andesmar','Banco San Juan','La Serenísima','Havanna']],
  'Brasil':[['Itaú','Bradesco','Banco do Brasil','Caixa','Petrobras','Vivo','Magazine Luiza'],['Guaraná Antarctica','Brahma','Natura','Havaianas','Sadia']],
  'Chile':[['Banco de Chile','Entel','Falabella','Copec','LATAM'],['Cristal','Concha y Toro','Jumbo',"Watt's"]],
  'Angola':[['Sonangol','Unitel','BAI','BFA','Banco Atlântico'],['Cuca','Movicel','Refriango','Nocal']],
  'Colômbia':[['Bancolombia','Avianca','Ecopetrol','Claro','Davivienda'],['Postobón','Águila','Alpina']],
  'México':[['Telcel','Banorte','Pemex','Cemex','Bimbo'],['Corona','Tecate','Oxxo','Jumex']],
  'Estados Unidos':[['Bank of America','Verizon','State Farm','Coca-Cola','Pepsi'],['Gatorade','Chick-fil-A','Subway']],
  'Japão':[['Toyota','Sony','Panasonic','Rakuten','Uniqlo'],['Asahi','Kirin','Yamaha','Pocari Sweat']]
};
const SP7_HK=['AZEMAD','Reno','Roll Line','Meneghini','TVT'];
const SP7_COL={'Galp':['#ff6a13','#fff'],'Delta Cafés':['#1d1d1b','#d6b46a'],'Fidelidade':['#e2001a','#fff'],'Continente':['#e30613','#fff'],
  'MEO':['#fff','#00a3e0'],'Super Bock':['#c4161c','#fff'],'EDP':['#e1261c','#fff'],'NOS':['#111','#fff'],'CTT':['#fff','#e2001a'],
  'Mota-Engil':['#fff','#1a3c80'],'Millennium bcp':['#c8005a','#fff'],'Caixa Geral de Depósitos':['#0063af','#fff'],'Novo Banco':['#00a09a','#fff'],
  'Ageas':['#003a70','#fff'],'Vodafone':['#e60000','#fff'],'Pingo Doce':['#00843d','#fff'],'Sagres':['#8a1c22','#f2d27a'],'Brisa':['#003b71','#fff'],
  'Sumol':['#ff8200','#fff'],'Compal':['#00843d','#fff'],'Nicola':['#3a1f14','#e8c27a'],'Intermarché':['#e2001a','#fff'],'Tranquilidade':['#002d72','#fff'],
  'Santander':['#ec0000','#fff'],'BBVA':['#004481','#fff'],'CaixaBank':['#007eae','#fff'],'Movistar':['#019df4','#fff'],'Iberdrola':['#5ba02e','#fff'],
  'Repsol':['#ff8200','#fff'],'Mapfre':['#d81e05','#fff'],'Mercadona':['#00843d','#fff'],'El Corte Inglés':['#00853f','#fff'],'Estrella Damm':['#c8102e','#fff'],
  'Mahou':['#d6001c','#fff'],'Estrella Galicia':['#c8102e','#fff'],'Enel':['#0555fa','#fff'],'Eni':['#ffd100','#1a1a1a'],'UniCredit':['#e2001a','#fff'],
  'Generali':['#c21b17','#fff'],'TIM':['#004691','#fff'],'Barilla':['#1d4f91','#fff'],'Ferrero':['#5b3a1e','#e9c46a'],'Lavazza':['#1b2a4a','#fff'],
  'Pirelli':['#ffd100','#d6001c'],'TotalEnergies':['#ed0000','#fff'],'BNP Paribas':['#00915a','#fff'],'Crédit Agricole':['#009597','#fff'],'Orange':['#ff7900','#fff'],
  'Carrefour':['#004e9f','#fff'],'AXA':['#00008f','#fff'],'Michelin':['#27509b','#ffd100'],'Renault':['#ffcc33','#111'],'UBS':['#e60000','#fff'],
  'Swisscom':['#001155','#fff'],'Nestlé':['#fff','#6b6b6b'],'Migros':['#ff6600','#fff'],'Coop':['#e2001a','#fff'],'Allianz':['#003781','#fff'],
  'Volkswagen':['#001e50','#fff'],'Lidl':['#0050aa','#fff200'],'Aldi':['#00005f','#fff'],'Haribo':['#e30613','#ffd100'],'Puma':['#111','#fff'],
  'Barclays':['#00aeef','#fff'],'HSBC':['#db0011','#fff'],'Tesco':['#00539f','#fff'],'YPF':['#0055a5','#fff'],'Quilmes':['#003da5','#fff'],
  'Itaú':['#ec7000','#003399'],'Bradesco':['#cc092f','#fff'],'Petrobras':['#008542','#ffd100'],'Vivo':['#660099','#fff'],'Sonangol':['#e2001a','#ffd100'],
  'Unitel':['#f58220','#fff'],'Cuca':['#c8102e','#fff'],'Toyota':['#eb0a1e','#fff'],'Sony':['#111','#fff'],'Coca-Cola':['#e61d2b','#fff'],'Pepsi':['#004b93','#fff'],
  'AZEMAD':['#fff','#111'],'Reno':['#1f56b8','#fff'],'Roll Line':['#fff','#d71920'],'Meneghini':['#111','#fff'],'TVT':['#ffd100','#111'],
  'HOQUEI MANAGER':['#0f141e','#ffd56e']};
const SP7_PAL=[['#0f2c5c','#fff'],['#1b5e20','#fff'],['#7a1020','#fff'],['#f2f2f2','#163a70'],['#222','#ffd56e'],['#e8e1d0','#7a1020'],
  ['#0b6e78','#fff'],['#4a2a7a','#fff'],['#f5c400','#1a1a1a'],['#fff','#c4161c']];
function sp7Col(name){
  if(SP7_COL[name])return SP7_COL[name];
  let h=7;for(const ch of String(name))h=(h*31+ch.charCodeAt(0))%100003;
  return SP7_PAL[h%SP7_PAL.length];
}
function sp7Fg(bg){
  const m=/^#?([0-9a-f]{6}|[0-9a-f]{3})$/i.exec(String(bg??'').trim());if(!m)return '#fff';
  let x=m[1];if(x.length===3)x=x.split('').map(c=>c+c).join('');
  const r=parseInt(x.slice(0,2),16),g=parseInt(x.slice(2,4),16),b=parseInt(x.slice(4,6),16);
  return (r*299+g*587+b*114)/1000>150?'#111':'#fff';
}
const SP7_SLOT={shirt:'Camisola',shorts:'Calções',b:'Placa do pavilhão'};
const SP7_FT={shirt:'sponsorShirt',shorts:'sponsorShorts',b:'sponsorBoards'};
const SP7_MES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
financeTypes.sponsorBoards='Publicidade no pavilhão';financeTypes.sponsorBonus='Prémios de patrocínio';
newsKinds.sp7=['Patrocínio','€'];newsKinds.sp7n=['Patrocínio','€'];
// o sistema antigo deixa de propor e de assinar (sai a tarefa «Escolher patrocinadores»)
sponsorOffers=function(){return [];};
signSponsors=function(){};
function sp7R(a,b){return a+Math.random()*(b-a);}
function sp7Int(a,b){return a+Math.floor(Math.random()*(b-a+1));}
function sp7Round(v){return v>=20000?Math.round(v/1000)*1000:v>=3000?Math.round(v/500)*500:Math.max(100,Math.round(v/100)*100);}
function sp7Main(id){return Boolean(clubs[id])&&owningClub(id)===id;}
function sp7Season(y){return y+'/'+String(y+1).slice(-2);}
// valor justo da camisola por época (dimensão do clube × reputação ganha ou perdida desde o início)
function sp7Fair(id){
  const t=wageTierOf(id);let f;
  if(t&&t[1])f=100000;else if(t)f=40000;
  else{const cap=realDb.info?.[id]?.[5]??150000;f=Math.max(2000,Math.min(25000,cap*.06));}
  let k=1;try{k=Math.max(.6,Math.min(1.6,1+(clubReputation(state,id)-clubBaseStatic(clubs[id]))/25));}catch{}
  return f*k;
}
function sp7Base(id,slot){const f=sp7Fair(id);return slot==='shirt'?f:slot==='shorts'?Math.max(800,f*.28):Math.max(500,Math.min(5000,f*.045));}
function sp7Range(id,slot){const b=sp7Base(id,slot);return [sp7Round(b*.8),sp7Round(b*1.25)];}
function sp7C(id){const s=state.sp7;const c=s.c[id]??={shirt:null,shorts:null,b:[null,null,null,null,null,null,null,null],last:{}};
  if(!Array.isArray(c.b)||c.b.length!==8)c.b=Array.from({length:8},(_,i)=>c.b?.[i]??null);c.last??={};return c;}
function sp7Deal(co,a,n,bt=0,bc=0){return {co,a:Math.round(a),y0:state.year,y1:state.year+Math.max(1,n)-1,bt:Math.round(bt),bc:Math.round(bc)};}
function sp7Put(id,slot,deal){
  const c=sp7C(id);
  if(slot==='b'){const i=c.b.findIndex(x=>!x);if(i<0)return false;c.b[i]=deal;return true;}
  if(c[slot])return false;c[slot]=deal;return true;
}
function sp7Deals(c){return [['shirt',c.shirt],['shorts',c.shorts],...c.b.map(d=>['b',d])].filter(x=>x[1]);}
// escolhe uma empresa do país do clube (grandes para os clubes de topo, médias para os outros e para as placas)
function sp7Pool(id,slot){
  const L=SP7_CO[countries[clubs[id].country]]??[[],[]],f=sp7Fair(id);
  let pool=slot==='b'?[...L[1],...(f>=40000?L[0]:[])]:(f>=20000?L[0]:L[1]);
  if(!pool.length)pool=[...L[0],...L[1]];
  return pool;
}
function sp7Taken(id,slot){
  const s=state.sp7,c=sp7C(id),used=new Set(sp7Deals(c).map(x=>x[1].co));
  for(const o of s.off)if(o.team===id&&o.st==='open')used.add(o.co);
  if(slot!=='b'){const g=clubs[id].group;
    for(const [t,x] of Object.entries(s.c))if(Number(t)!==id&&clubs[t]?.group===g){if(x.shirt)used.add(x.shirt.co);if(x.shorts)used.add(x.shorts.co);}}
  return used;
}
function sp7Pick(id,slot){
  const f=sp7Fair(id),used=sp7Taken(id,slot);
  const hk=(slot==='b'||f<20000)&&Math.random()<.15;
  let pool=(hk?SP7_HK:sp7Pool(id,slot)).filter(n=>!used.has(n));
  if(!pool.length)pool=[...sp7Pool(id,slot),...SP7_HK].filter(n=>!used.has(n));
  return pool.length?pool[Math.floor(Math.random()*pool.length)]:null;
}
// estado (criado na primeira vez: contratos antigos passam para aqui; os outros clubes começam com alguns patrocínios)
function sp7S(){
  if(!state)return null;
  const s=state.sp7??={v:1,c:{},off:[],hist:[],seq:0};
  s.c??={};s.off??=[];s.hist??=[];s.seq??=0;
  if(s.init)return s;
  s.init=1;
  try{
    const old=state.sponsorships;
    if(Array.isArray(old))old.forEach((row,id)=>{
      if(!row||!sp7Main(id))return;
      for(const [slot,d] of Object.entries(row)){
        if(!d||!(d.end>=state.year))continue;
        const to=slot==='shorts'?'shorts':'shirt',c=sp7C(id);if(c[to])continue;
        let a=0;try{a=sponsorDealAmount(slot,d);}catch{}
        if(!(a>0))continue;
        const deal={co:sponsorBrands[d.brand]?.name??'Patrocinador',a:Math.round(a),y0:d.start,y1:d.end,bt:0,bc:0};
        if(d.paidThrough>=state.year)deal.pd=state.year;
        c[to]=deal;
        if(id===state.team)s.hist.push({team:id,slot:to,co:deal.co,a:deal.a,y0:deal.y0,y1:deal.y1});
      }
    });
  }catch(e){console.error(e);}
  state.sponsorships=clubs.map(()=>({}));
  for(const {id} of clubs){
    if(!sp7Main(id)||id===state.team)continue;
    const c=sp7C(id);
    for(const [slot,p] of [['shirt',.65],['shorts',.45]])if(!c[slot]&&Math.random()<p)sp7AiSign(id,slot,true);
    for(let i=0;i<8;i++)if(!c.b[i]&&Math.random()<.55)sp7AiSign(id,'b',true);
  }
  return s;
}
function sp7AiSign(id,slot,quiet){
  const co=sp7Pick(id,slot);if(!co)return;
  const base=sp7Base(id,slot),a=Math.min(slot==='b'?5000:Infinity,sp7Round(base*sp7R(.9,1.1))),n=sp7Int(1,3);
  const d=sp7Deal(co,a,n,slot==='b'?0:sp7Round(base*.1),slot==='b'?0:sp7Round(base*.05));
  if(quiet){d.y0=state.year;d.y1=state.year+sp7Int(0,2);}
  if(!sp7Put(id,slot,d))return;
  if(!quiet&&slot==='shirt'&&clubs[id].country===clubs[state.team]?.country&&sp7Fair(id)>=20000)
    pushNews({kind:'sp7n',mine:false,team:id,text:club(id)+' fecha o patrocínio da camisola com '+co+': '+cash(a)+' por época, até '+sp7Season(d.y1)+'.'});
}
// propostas ao teu clube
function sp7OfferText(o){
  const head=o.renew?o.co+' quer renovar o patrocínio '+(o.slot==='shirt'?'da camisola.':'dos calções.'):
    o.slot==='shirt'?o.co+' quer patrocinar a nossa camisola.':o.slot==='shorts'?o.co+' quer patrocinar os nossos calções.':o.co+' quer uma placa de publicidade no nosso pavilhão.';
  const prem=o.bt||o.bc?', mais '+cash(o.bt)+' se formos campeões e '+cash(o.bc)+' por cada taça ganha':'';
  return head+' Propõe '+cash(o.a)+' por época durante '+o.n+(o.n>1?' épocas':' época')+prem+'.';
}
function sp7MakeOffer(slot){
  const s=state.sp7,id=state.team,c=sp7C(id),prevCo=slot!=='b'?c.last?.[slot]:null;
  const renew=Boolean(prevCo)&&Math.random()<.6&&!sp7Taken(id,slot).has(prevCo);
  const co=renew?prevCo:sp7Pick(id,slot);if(!co)return null;
  if(renew)delete c.last[slot];
  const base=sp7Base(id,slot);
  const cap=slot==='b'?5000:Infinity,a=Math.min(cap,sp7Round(base*sp7R(.8,1))),max=Math.min(cap,Math.max(a,sp7Round(base*sp7R(1.05,1.25))));
  const n=slot==='b'?sp7Int(1,2):sp7Int(1,3);
  const o={id:++s.seq,team:id,slot,co,a,n,bt:slot==='b'?0:sp7Round(base*.1),bc:slot==='b'?0:sp7Round(base*.05),max,base:Math.round(base),
    pat:100,th:a,exp:state.today+7*DAY,st:'open',renew};
  o.say='«A nossa proposta é de '+cash(a)+' por época, durante '+n+(n>1?' épocas':' época')+(o.bt?', com '+cash(o.bt)+' se forem campeões':'')+'.»';
  s.off.push(o);
  const nw=pushNews({kind:'sp7',mine:true,team:id,sp7:o.id,text:sp7OfferText(o)});o.nid=nw.id;
  return o;
}
function sp7Find(id){return state.sp7?.off.find(o=>o.id===Number(id))??null;}
function sp7Out(o,txt){o.out=txt;const n=(state.dailyNews??[]).find(x=>x.id===o.nid);if(n)n.outcome=txt;}
function sp7Sign(o,a,n,bt,bc){
  if(!o||o.st!=='open')return false;
  const d=sp7Deal(o.co,a,n,bt,bc);
  if(!sp7Put(o.team,o.slot,d)){o.st='gone';sp7Out(o,'Já não havia lugar livre para este patrocínio.');return false;}
  o.st='ok';
  state.sp7.hist.push({team:o.team,slot:o.slot,co:o.co,a:d.a,y0:d.y0,y1:d.y1,bt:d.bt,bc:d.bc});
  sp7Out(o,'Assinaste com '+o.co+': '+cash(d.a)+' por época, até '+sp7Season(d.y1)+'.');
  if(o.slot!=='b')for(const x of state.sp7.off)if(x!==o&&x.st==='open'&&x.team===o.team&&x.slot===o.slot){x.st='gone';sp7Out(x,'Já assinaste outro patrocínio '+(o.slot==='shirt'?'da camisola.':'dos calções.'));}
  if(o.slot==='b'&&sp7C(o.team).b.every(Boolean))for(const x of state.sp7.off)if(x.st==='open'&&x.team===o.team&&x.slot==='b'){x.st='gone';sp7Out(x,'Já não há placas livres no pavilhão.');}
  return true;
}
function sp7Refuse(o,txt){if(!o||o.st!=='open')return;o.st='no';sp7Out(o,txt??'Recusaste a proposta.');}
// pagamentos: 1/10 do valor por época em cada mês de setembro a junho
function sp7Pay(){
  const s=state.sp7,d=new Date(state.today),key=d.getUTCFullYear()*12+d.getUTCMonth();
  if(s.pm===undefined)s.pm=key-1;
  if(key<=s.pm)return;
  for(let m=s.pm+1;m<=key;m++){
    const mo=m%12;if(mo===6||mo===7)continue;
    for(const [t,c] of Object.entries(s.c)){
      const id=Number(t);if(!state.finances?.[id])continue;
      for(const [slot,deal] of sp7Deals(c)){
        if(deal.y0>state.year||deal.y1<state.year||(deal.pd!=null&&deal.pd>=state.year))continue;
        if(deal.py!==state.year){deal.py=state.year;deal.pc=0;}
        if(deal.pc>=10)continue;deal.pc++;
        postFinance(state,id,SP7_FT[slot],Math.round(deal.a/10),deal.co+' · '+SP7_MES[mo]);
      }
    }
  }
  s.pm=key;
}
function sp7Day(day){
  if(!state?.coachProfileDone||!state.finances)return;
  const s=sp7S();if(!s)return;
  const mo=new Date(state.today).getUTCMonth(),busy=(mo>=7&&mo<=9)||mo===0;
  for(const o of s.off)if(o.st==='open'&&(state.today>o.exp||o.team!==state.team||state.unemployed)){o.st='exp';sp7Out(o,'A proposta acabou sem resposta.');}
  s.off=s.off.filter(o=>o.st==='open'||state.today-o.exp<90*DAY);
  sp7Pay();
  const me=state.unemployed?-1:state.team;
  if(me>=0&&sp7Main(me)){
    const c=sp7C(me),open=slot=>s.off.filter(o=>o.st==='open'&&o.team===me&&o.slot===slot).length;
    for(const slot of ['shirt','shorts'])if(!c[slot]&&!open(slot)){
      let p=busy?1/25:1/80;
      if(slot==='shirt'&&!s.first&&busy)p=1/4;
      if(Math.random()<p){const o=sp7MakeOffer(slot);if(o&&slot==='shirt')s.first=1;}
    }
    const empty=c.b.filter(x=>!x).length,ob=open('b');
    if(empty>ob&&ob<2&&Math.random()<Math.min(.35,(busy?1/60:1/180)*(empty-ob)))sp7MakeOffer('b');
  }
  for(const {id} of clubs){
    if(id===me||!sp7Main(id))continue;
    const c=sp7C(id);
    for(const slot of ['shirt','shorts'])if(!c[slot]&&Math.random()<(busy?1/20:1/60))sp7AiSign(id,slot,false);
    const empty=c.b.filter(x=>!x).length;
    if(empty&&Math.random()<Math.min(.4,(busy?1/40:1/120)*empty))sp7AiSign(id,'b',false);
  }
}
moodDay=(prev=>function(day){prev(day);try{sp7Day(day);}catch(e){console.error(e);}})(moodDay);
// fecho da época: prémios (campeão / taças ganhas), contratos que acabam, renovações dos outros clubes
function sp7SeasonBonus(y){
  const s=state.sp7;if(!s||s.by===y)return;s.by=y;
  try{recordCompetitionHistory();}catch{}
  const won=new Map();
  for(const h of state.compHistory??[]){
    if(h.year!==y||h.podium?.[0]==null)continue;const w=h.podium[0];if(!sp7Main(w))continue;
    const r=won.get(w)??{t:0,c:0};
    if(h.kind==='league'){if(leagues[clubs[w].group]===h.label)r.t=1;}else r.c++;
    won.set(w,r);
  }
  const mine=[];
  for(const [w,r] of won){
    const c=s.c[w];if(!c)continue;
    for(const [slot,d] of sp7Deals(c)){
      if(slot==='b'||d.y0>y||d.y1<y)continue;
      const amt=(r.t?d.bt:0)+r.c*d.bc;if(!(amt>0))continue;
      postFinance(state,w,'sponsorBonus',amt,d.co+' · '+(r.t?'campeão':'')+(r.t&&r.c?' e ':'')+(r.c?r.c+(r.c>1?' taças':' taça'):''));
      if(w===state.team)mine.push(d.co+' pagou '+cash(amt));
    }
  }
  if(mine.length)pushNews({kind:'sp7n',mine:true,team:state.team,text:'Prémios dos patrocinadores pelos títulos da época: '+mine.join(', ')+'.'});
}
function sp7SeasonTurn(){
  const s=state.sp7,Y=state.year,ended=[];
  for(const [t,c] of Object.entries(s.c)){
    const id=Number(t);
    const drop=(slot,i)=>{
      const d=slot==='b'?c.b[i]:c[slot];if(!d||d.y1>=Y)return;
      if(slot==='b')c.b[i]=null;else{c[slot]=null;c.last[slot]=d.co;}
      if(id===state.team&&!state.unemployed)ended.push((slot==='b'?'placa do pavilhão':slot==='shirt'?'camisola':'calções')+' ('+d.co+')');
      else if(sp7Main(id)&&Math.random()<.5){const base=sp7Base(id,slot);sp7Put(id,slot,sp7Deal(d.co,Math.min(slot==='b'?5000:Infinity,sp7Round(base*sp7R(.9,1.1))),sp7Int(1,3),slot==='b'?0:sp7Round(base*.1),slot==='b'?0:sp7Round(base*.05)));}
    };
    drop('shirt');drop('shorts');for(let i=0;i<8;i++)drop('b',i);
  }
  if(ended.length)pushNews({kind:'sp7n',mine:true,team:state.team,text:'Acabaram os contratos de patrocínio: '+ended.join(', ')+'. As empresas vão voltar a fazer propostas ao longo da época.'});
}
advanceSeason=(prev=>function(...a){
  const y=state?.year;
  try{if(state?.sp7)sp7SeasonBonus(y);}catch(e){console.error(e);}
  const r=prev(...a);
  try{if(state?.sp7&&state.year!==y)sp7SeasonTurn();}catch(e){console.error(e);}
  return r;
})(advanceSeason);
// ---------- mensagem com a proposta ----------
function sp7Chip(co,cls=''){const [bg,fg]=sp7Col(co);return '<span class="sp7-chip '+cls+'" style="background:'+bg+';color:'+fg+'">'+esc(co)+'</span>';}
function sp7OfferBox(o){
  const prem=o.bt||o.bc?'<div><small>Prémios</small><b>+'+cash(o.bt)+'</b><span class="muted"> se for campeão · +'+cash(o.bc)+' por taça</span></div>':'';
  return '<div class="sp7-offer">'+sp7Chip(o.co,'big')+'<div class="sp7-og"><div><small>Lugar</small><b>'+SP7_SLOT[o.slot]+'</b></div>'+
    '<div><small>Valor por época</small><b class="sp7-gold">'+cash(o.th)+'</b></div><div><small>Duração</small><b>'+o.n+(o.n>1?' épocas':' época')+'</b><span class="muted"> · até '+sp7Season(state.year+o.n-1)+'</span></div>'+prem+'</div></div>'+
    '<div class="news-actions sp7-acts"><button class="primary" data-sp7-acc="'+o.id+'">Aceitar</button><button data-sp7-neg="'+o.id+'">Negociar</button><button data-sp7-rej="'+o.id+'">Recusar</button>'+
    '<span class="muted">Sem resposta, acaba a '+shortDate(o.exp)+'. Não impede de avançar o dia.</span></div>';
}
newsButtons=(prev=>function(n){
  if(n?.kind!=='sp7')return prev(n);
  try{
    if(n.outcome)return '<p class="news-answer">↳ '+esc(n.outcome)+'</p>';
    const o=sp7Find(n.sp7);
    if(!o)return '<p class="news-answer">↳ A proposta terminou.</p>';
    if(o.st!=='open')return '<p class="news-answer">↳ '+esc(o.out||'A proposta terminou.')+'</p>';
    return sp7OfferBox(o);
  }catch(e){console.error(e);return '';}
})(newsButtons);
// ---------- janela de negociação ----------
const SP7N={o:null,v:null};
function sp7NegHtml(o){
  const done=o.st!=='open',b=o.slot==='b',v=SP7N.v??{a:o.th,n:o.n,bt:o.bt,bc:o.bc};
  const num=(k,val,step)=>'<input type="number" min="0" step="'+step+'" data-sp7f="'+k+'" value="'+Math.round(val)+'"'+(done?' disabled':'')+'>';
  const step=o.base>=20000?1000:o.base>=3000?500:100;
  return '<div class="sp7-ng" role="dialog" aria-modal="true"><header>'+sp7Chip(o.co)+'<div><small class="sp7-k">Negociação · '+SP7_SLOT[o.slot]+'</small><b>'+esc(club(o.team))+' × '+esc(o.co)+'</b></div><button type="button" class="sp7-x" data-sp7m="close" aria-label="Fechar">×</button></header>'+
    '<div class="sp7-body"><div>'+
      '<label class="sp7-fld">Valor por época'+num('a',v.a,step)+'</label>'+
      '<label class="sp7-fld">Duração<select data-sp7f="n"'+(done?' disabled':'')+'>'+[1,2,3,4].map(k=>'<option value="'+k+'"'+(k===Number(v.n)?' selected':'')+'>'+k+(k>1?' épocas':' época')+'</option>').join('')+'</select></label>'+
      (b?'':'<label class="sp7-fld">Prémio se for campeão'+num('bt',v.bt,step)+'</label><label class="sp7-fld">Prémio por cada taça ganha'+num('bc',v.bc,step)+'</label>')+
      '<div class="sp7-how"><b>Como se negoceia</b><ul><li>Escreve o que queres e carrega em «Enviar contraproposta».</li><li>A empresa tem um limite que não diz: se pedires até lá, aceita logo.</li>'+
      '<li>Se pedires um pouco mais, ela sobe a proposta, mas cada contraproposta gasta paciência; à terceira, ou aceitas, ou desiste.</li>'+
      '<li>Pedir muito acima do que vale o clube faz a empresa retirar a proposta.</li><li>Contratos de 3 ou 4 épocas agradam à empresa; prémios mais altos contam como mais dinheiro pedido.</li></ul></div>'+
    '</div><div>'+
      '<div class="sp7-bubble"><small>'+esc(o.co)+'</small><span>'+esc(o.say??'')+'</span></div>'+
      '<p class="muted sp7-pl">Paciência da empresa</p><div class="sp7-pat"><i style="width:'+Math.max(0,o.pat)+'%"></i></div>'+
      '<div class="sp7-sum"><div><span>Proposta deles</span><b>'+cash(o.th)+' · '+o.n+(o.n>1?' épocas':' época')+'</b></div>'+
      '<div><span>Total do contrato</span><b class="sp7-gold">'+cash(o.th*o.n)+'</b></div>'+
      '<div><span>Valor normal para o clube</span><b>'+sp7Range(o.team,o.slot).map(cash).join(' – ')+'</b></div></div>'+
    '</div></div>'+
    '<footer>'+(done?'<span class="sp7-res">'+esc(o.out??'')+'</span><span class="sp7-sp"></span><button class="primary" data-sp7m="close">Fechar</button>':
      '<button class="sp7-goldbtn" data-sp7m="send">Enviar contraproposta</button><button class="primary" data-sp7m="acc">Aceitar a proposta deles</button><span class="sp7-sp"></span><button data-sp7m="quit">Desistir</button><button data-sp7m="close">Fechar</button>')+
    '</footer></div>';
}
function sp7NegOpen(o){
  if(!o)return;SP7N.o=o;SP7N.v=null;
  let ov=document.getElementById('sp7Ov');
  if(!ov){ov=document.createElement('div');ov.id='sp7Ov';ov.className='sp7-ov';document.body.appendChild(ov);}
  ov.innerHTML=sp7NegHtml(o);
}
function sp7NegClose(){document.getElementById('sp7Ov')?.remove();SP7N.o=null;SP7N.v=null;try{render();}catch{}}
function sp7NegRead(){
  const ov=document.getElementById('sp7Ov'),g=k=>Number(ov?.querySelector('[data-sp7f="'+k+'"]')?.value);
  const o=SP7N.o,v={a:Math.max(0,g('a')||0),n:Math.min(4,Math.max(1,g('n')||1)),bt:o.slot==='b'?0:Math.max(0,g('bt')||0),bc:o.slot==='b'?0:Math.max(0,g('bc')||0)};
  return v;
}
function sp7NegSend(){
  const o=SP7N.o;if(!o||o.st!=='open')return;
  const v=sp7NegRead();SP7N.v=v;
  const extra=(v.bt-o.bt)+(v.bc-o.bc),ask=v.a+extra*.4-(v.n>=3?o.base*.06:0);
  if(ask<=o.max){
    o.say='«Aceitamos. '+cash(v.a)+' por época durante '+v.n+(v.n>1?' épocas':' época')+'. Bem-vindos à família '+o.co+'.»';
    sp7Sign(o,v.a,v.n,v.bt,v.bc);save();
  }else if(ask<=o.max*1.35&&o.pat>30){
    o.pat-=40;const st=o.base>=20000?1000:o.base>=3000?500:100;
    o.th=Math.max(o.th,Math.min(o.max,Math.round((o.th+v.a)/2/st)*st));
    o.say=o.pat>30?'«É demasiado para nós. Podemos subir para '+cash(o.th)+' por época.»':'«Não vamos além de '+cash(o.th)+' por época. É a nossa última proposta.»';
    save();
  }else{
    o.pat=0;o.say='«Lamentamos, mas não estamos dispostos a ir tão longe. Retiramos a proposta.»';
    sp7Refuse(o,o.co+' retirou a proposta: pediste demasiado.');save();
  }
  sp7NegOpen(o);SP7N.v=o.st==='open'?v:null;
  if(o.st==='open'){const ov=document.getElementById('sp7Ov');ov.innerHTML=sp7NegHtml(o);}
}
window.addEventListener('click',e=>{
  if(!state)return;
  const t=e.target.closest?.('[data-sp7-acc],[data-sp7-neg],[data-sp7-rej],[data-sp7m]');
  if(!t){if(e.target?.id==='sp7Ov'){e.preventDefault();e.stopImmediatePropagation();sp7NegClose();}return;}
  e.preventDefault();e.stopImmediatePropagation();
  try{
    if(t.dataset.sp7m){
      const o=SP7N.o,k=t.dataset.sp7m;
      if(k==='close'||!o){sp7NegClose();return;}
      if(k==='send'){sp7NegSend();return;}
      if(k==='acc'){o.say='«Excelente. Contrato assinado: '+cash(o.th)+' por época.»';sp7Sign(o,o.th,o.n,o.bt,o.bc);save();sp7NegOpen(o);return;}
      if(k==='quit'){o.say='«Fica para outra altura. Obrigado pelo vosso tempo.»';sp7Refuse(o,'Desististe da negociação com '+o.co+'.');save();sp7NegOpen(o);return;}
      return;
    }
    const o=sp7Find(t.dataset.sp7Acc??t.dataset.sp7Neg??t.dataset.sp7Rej);
    if(!o||o.st!=='open'){render();return;}
    if(t.dataset.sp7Neg!=null){sp7NegOpen(o);return;}
    if(t.dataset.sp7Acc!=null){if(sp7Sign(o,o.th,o.n,o.bt,o.bc))commit(o.co+': patrocínio '+(o.slot==='b'?'da placa do pavilhão':o.slot==='shirt'?'da camisola':'dos calções')+' assinado.');else commit(o.out);return;}
    if(t.dataset.sp7Rej!=null){sp7Refuse(o);commit('Recusaste a proposta de '+o.co+'.');}
  }catch(err){console.error(err);}
},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.getElementById('sp7Ov')){e.preventDefault();e.stopImmediatePropagation();sp7NegClose();}},true);
// ---------- Finanças › Patrocínio ----------
sponsorPanel=function(team){
  const s=sp7S();if(!s)return '';
  const c=sp7C(team),yr=state.year,ft=state.finances[team]?.years?.[yr]??{};
  const until=d=>'até '+sp7Season(d.y1)+(d.y1>d.y0?' ('+(d.y1-d.y0+1)+' épocas)':'');
  const kit=slot=>{const d=c[slot],[lo,hi]=sp7Range(team,slot);
    return '<div class="sp7-kit"><small class="sp7-k">'+SP7_SLOT[slot]+'</small>'+(d?'<div class="sp7-kr">'+sp7Chip(d.co,'big')+'<ul><li><b class="sp7-gold">'+cash(d.a)+'</b> por época</li><li>'+until(d)+'</li>'+
      (d.bt?'<li>+'+cash(d.bt)+' se for campeão</li>':'')+(d.bc?'<li>+'+cash(d.bc)+' por taça ganha</li>':'')+'</ul></div>':
      '<div class="sp7-empty">Ainda sem patrocinador<br><small>Valor esperado: '+cash(lo)+' – '+cash(hi)+' por época. As propostas chegam ao longo da época.</small></div>')+'</div>';};
  const tint=crestTint(team).club||'#333',cname=club(team);
  const boards='<div class="sp7-boards">'+c.b.map((d,i)=>d?'<div class="sp7-bd">'+sp7Chip(d.co)+'<small>'+cash(d.a)+' · '+until(d)+'</small></div>':
    '<div class="sp7-bd free"><span class="sp7-chip" style="background:'+tint+';color:'+sp7Fg(tint)+'">'+esc(cname)+'</span><small>Lugar livre · mostra o nome do clube</small></div>').join('')+'</div>';
  const open=s.off.filter(o=>o.st==='open'&&o.team===team);
  const offers=open.length?'<div class="sp7-open">'+open.map(o=>'<div class="sp7-orow">'+sp7Chip(o.co)+'<span><b>'+SP7_SLOT[o.slot]+'</b><small>'+cash(o.th)+' por época · '+o.n+(o.n>1?' épocas':' época')+' · acaba a '+shortDate(o.exp)+'</small></span>'+
    '<button class="primary" data-sp7-acc="'+o.id+'">Aceitar</button><button data-sp7-neg="'+o.id+'">Negociar</button><button data-sp7-rej="'+o.id+'">Recusar</button></div>').join('')+'</div>':
    '<p class="muted sp7-none">Sem propostas por responder. Chegam como mensagens na caixa de correio.</p>';
  const tot=[['Camisola',(ft.sponsorShirt??0)+(ft.sponsor??0)],['Calções',ft.sponsorShorts??0],['Placas do pavilhão',ft.sponsorBoards??0],['Prémios',ft.sponsorBonus??0]];
  const yearly=sp7Deals(c).filter(([,d])=>d.y0<=yr&&d.y1>=yr).reduce((t,[,d])=>t+d.a,0);
  const hist=s.hist.filter(h=>h.team===team).slice(-8).reverse();
  return '<div class="sp7-page">'+
    '<section class="fx-month"><header><span>Equipamento</span></header><div class="sp7-in">'+kit('shirt')+kit('shorts')+'</div></section>'+
    '<section class="fx-month"><header><span>Placas do pavilhão</span><small class="muted">'+c.b.filter(Boolean).length+' de 8 ocupadas</small></header><div class="sp7-in">'+boards+
      '<p class="muted sp7-note">Os lugares vazios mostram o nome do clube nas tabelas da pista. Propostas pequenas chegam mais vezes do que as da camisola.</p></div></section>'+
    '<div class="sp7-col">'+
      '<section class="fx-month"><header><span>Propostas por responder</span></header><div class="sp7-in">'+offers+'</div></section>'+
      '<section class="fx-month"><header><span>Época '+sp7Season(yr)+'</span></header><div class="sp7-in">'+clubRows([...tot.map(([k,v])=>[k,cash(v)]),['Recebido até agora','<b class="sp7-gold">'+cash(tot.reduce((t,x)=>t+x[1],0))+'</b>'],['Contratado por época',cash(yearly)]])+
        '<p class="muted sp7-note">Pago em 10 mensalidades, de setembro a junho. Os prémios pagam-se no fim da época.</p></div></section>'+
      '<section class="fx-month"><header><span>Histórico</span></header><div class="sp7-in">'+(hist.length?'<table class="sp7-hist"><thead><tr><th>Empresa</th><th>Lugar</th><th>Por época</th><th>Épocas</th></tr></thead><tbody>'+
        hist.map(h=>'<tr><td>'+esc(h.co)+'</td><td>'+SP7_SLOT[h.slot]+'</td><td>'+cash(h.a)+'</td><td>'+sp7Season(h.y0)+(h.y1>h.y0?' a '+sp7Season(h.y1):'')+'</td></tr>').join('')+'</tbody></table>':'<p class="muted sp7-none">Ainda sem contratos assinados.</p>')+'</div></section>'+
    '</div></div>';
};
// ---------- pista 2D: placas à volta da pista (empresas do clube da casa) ----------
function sp7RinkBoards(){
  const live=state?.match;if(!live)return null;
  if(live.neutral)return ['HOQUEI MANAGER','AZEMAD','Reno','Roll Line','HOQUEI MANAGER','Meneghini','TVT','AZEMAD'].map(t=>{const [bg,fg]=sp7Col(t);return {t:t.toUpperCase(),bg,fg};});
  const h=live.home,c=state.sp7?.c?.[owningClub(h)],name=club(h).toUpperCase(),tint=crestTint(h).club||'#333';
  return Array.from({length:8},(_,i)=>{const d=c?.b?.[i];if(d){const [bg,fg]=sp7Col(d.co);return {t:d.co.toUpperCase(),bg,fg};}return {t:name,bg:tint,fg:sp7Fg(tint)};});
}
function sp7Geo(W,H){const bh=Math.round(H*.07),m=Math.round(H*.012),ih=H-2*(bh+m*2),iw=ih*W/H;return {bh,m,ih,iw,ix:(W-iw)/2,iy:bh+m*2};}
function sp7Band(W,H,list){
  const key=W+'x'+H+'|'+list.map(b=>b.t+b.bg+b.fg).join(',');
  if(P2.sp7key===key&&P2.sp7band)return P2.sp7band;
  const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d'),g=sp7Geo(W,H);
  c.fillStyle='#0d1320';p2RR(c,0,0,W,H,W/40*1.2);c.fill();
  const x0=g.ix+g.iw*.06,x1=g.ix+g.iw*.94,gap=Math.round(W*.008),bw=(x1-x0-gap*3)/4;
  list.forEach((b,i)=>{const top=i<4,j=i%4,x=x0+j*(bw+gap),y=top?g.m:H-g.m-g.bh,h=g.bh;
    c.fillStyle=b.bg;c.fillRect(x,y,bw,h);c.strokeStyle='rgba(0,0,0,.45)';c.lineWidth=1;c.strokeRect(x+.5,y+.5,bw-1,h-1);
    c.fillStyle=b.fg;c.textAlign='center';c.textBaseline='middle';let fs=Math.round(h*.5);c.font='900 '+fs+'px Archivo, Arial';
    while(c.measureText(b.t).width>bw-14&&fs>9){fs--;c.font='900 '+fs+'px Archivo, Arial';}
    c.fillText(b.t,x+bw/2,y+h/2+1);});
  P2.sp7band=cv;P2.sp7key=key;return cv;
}
p2Draw=(prev=>function(){
  const real=P2.cv;let list=null;
  try{list=real&&state?.match?sp7RinkBoards():null;}catch(e){console.error(e);}
  if(!list)return prev();
  const W=real.width,H=real.height,off=P2.sp7off??=document.createElement('canvas');
  if(off.width!==W||off.height!==H){off.width=W;off.height=H;}
  P2.cv=off;try{prev();}finally{P2.cv=real;}
  const c=real.getContext('2d'),g=sp7Geo(W,H);
  c.clearRect(0,0,W,H);c.drawImage(sp7Band(W,H,list),0,0);c.drawImage(off,g.ix,g.iy,g.iw,g.ih);
})(p2Draw);
"""

CSS = r"""
/* V5.27 · patrocínios */
.sp7-chip{display:inline-grid;place-items:center;min-width:96px;height:30px;padding:0 12px;border-radius:6px;font-weight:900;letter-spacing:.03em;font-size:.85rem;white-space:nowrap;box-shadow:inset 0 0 0 1px #0000002e}
.sp7-chip.big{min-width:140px;height:42px;font-size:1rem}
.sp7-gold{color:#ffd56e}
.sp7-offer{display:flex;gap:16px;align-items:center;margin:12px 0 6px;padding:12px 14px;border:1px solid #ffffff14;border-radius:12px;background:#0f141e}
.sp7-og{display:grid;grid-template-columns:repeat(4,auto);gap:6px 22px}.sp7-og small{display:block;color:#8f98a8;font-size:.75rem;text-transform:uppercase;letter-spacing:.08em}
.sp7-acts{align-items:center}.sp7-acts .muted{margin-left:auto;font-size:.85rem}
.sp7-ov{position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.6);display:grid;place-items:center}
.sp7-ng{width:min(820px,94vw);background:#141a26;border:1px solid #2f3747;border-radius:14px;overflow:hidden;box-shadow:0 20px 60px #000a}
.sp7-ng header{display:flex;align-items:center;gap:14px;padding:12px 18px;border-bottom:1px solid #2a3140;background:#101520}
.sp7-ng header b{display:block;font-size:1.1rem}.sp7-x{margin-left:auto;font-size:1.3rem;line-height:1;padding:4px 10px}
.sp7-k{display:block;color:#ffd56e;font-size:.75rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase}
.sp7-body{display:grid;grid-template-columns:1fr 1fr;gap:18px;padding:16px 18px}
.sp7-fld{display:flex;flex-direction:column;align-items:stretch;text-align:left;gap:4px;margin-bottom:10px;font-size:.85rem;color:#aab2c0}
.sp7-fld input,.sp7-fld select{width:100%;box-sizing:border-box;text-align:left;font:inherit;font-size:1rem;background:#0c111a;color:#fff;border:1px solid #333b4b;border-radius:8px;padding:7px 10px}
.sp7-how{margin-top:6px;padding:10px 12px;border-left:3px solid #ffd56e;background:#0f141e;border-radius:6px;font-size:.85rem;color:#c9cfdb}
.sp7-how ul{margin:6px 0 0;padding-left:18px;line-height:1.5}
.sp7-bubble{background:#0f141e;border:1px solid #2a3140;border-radius:12px;padding:12px 14px;min-height:84px}.sp7-bubble small{display:block;color:#8f98a8;margin-bottom:4px}
.sp7-pl{margin:14px 0 0}.sp7-pat{height:8px;border-radius:6px;background:#2a3140;overflow:hidden;margin:6px 0 2px}.sp7-pat i{display:block;height:100%;background:#ffd56e;transition:width .3s}
.sp7-sum{margin-top:14px;display:grid;gap:6px}.sp7-sum div{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px solid #ffffff10}
.sp7-ng footer{display:flex;gap:8px;align-items:center;padding:12px 18px;border-top:1px solid #2a3140;background:#101520}.sp7-sp{flex:1}
.sp7-goldbtn{background:#ffd56e!important;color:#1a1408!important;border-color:#ffd56e!important;font-weight:800}
.sp7-res{color:#ffd56e;font-weight:700}
.sp7-page{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr) minmax(0,1.15fr);gap:14px;align-items:start}
.sp7-col{display:grid;gap:14px}.sp7-in{padding:12px 16px}
.sp7-kit+.sp7-kit{margin-top:16px}.sp7-kr{display:flex;gap:14px;align-items:center;margin-top:8px}.sp7-kr ul{margin:0;padding:0;list-style:none;line-height:1.7}
.sp7-empty{border:1px dashed #3a4253;border-radius:10px;padding:14px;text-align:center;color:#8f98a8;margin-top:8px}
.sp7-boards{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.sp7-bd{display:flex;flex-direction:column;gap:6px;border:1px solid #262d3b;border-radius:10px;padding:10px;background:#0f141e}.sp7-bd .sp7-chip{width:100%}
.sp7-bd small{color:#aab2c0;font-size:.8rem}.sp7-bd.free{opacity:.75;border-style:dashed}
.sp7-note{font-size:.82rem;margin:10px 0 0}.sp7-none{margin:0}
.sp7-open{display:grid;gap:8px}.sp7-orow{display:flex;gap:8px;align-items:center}.sp7-orow>span{flex:1;min-width:0}.sp7-orow small{display:block;color:#aab2c0;font-size:.8rem}
.sp7-orow button{padding:4px 10px;font-size:.85rem}
.sp7-hist{width:100%}.sp7-hist td,.sp7-hist th{text-align:left}
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
