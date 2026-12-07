"""V5.92 · Seleções, 2.º passo: competições reais (prévia aprovada `versoes/previa_competicoes_selecoes.html`, «1-A»
+ jogadores reais das seleções novas como livres, «2-B» só nas 1.ªs divisões).

- Saem o Mundial e o Europeu inventados de fevereiro (`nationalPause` desligado nas épocas começadas com esta versão,
  `state.nt92s`); gravações antigas acabam a época como estão.
- Provas reais (`NT92_C`, edições em `state.nt92.e[k+ano]`): Mundial A (`wm`) e Intercontinental (`ic`) em outubro dos
  anos pares (2026 = 12–18/10 em Assunção com os grupos e as seleções reais; depois a segunda-feira entre 10 e 16/10);
  Europeu (`eu`) 01–06/09 dos anos ímpares (2027 em Mouilleron-le-Captif; na realidade 28/08–04/09, mas a época começa a
  01/09); Africano (`afr`) 20–24/10; Pan-Americano (`pan`) uma semana depois do Pan-Americano de clubes (2027: 15–21/11);
  Taça das Nações de Montreux (`mon`) na semana da Páscoa dos anos pares (quarta a domingo, com o Montreux HC).
- Formatos (`nt92Fmt`): g2q = 2 grupos de 4, todos aos quartos (A1–B4, B2–A3, A2–B3, B1–A4), meias, 5.º–8.º, final;
  g2s = 2 grupos de 4, 2 primeiros às meias, 5.º–8.º; g1s = grupo único, meias 1.º–4.º e 2.º–3.º (+ 5.º lugar com 6).
  Eliminatórias com prolongamento e penáltis (5.º lugar do Intercontinental 2026 direto a penáltis).
- Apuramento (`nt92Teams`): Mundial = 5 primeiros do Europeu + 2 do Pan-Americano + campeão africano do ano anterior;
  Intercontinental (8) = Europa 2, América 3, África 1, Austrália e Japão; Europeu = 7 primeiros do anterior + o mais
  forte dos restantes; Montreux = Suíça + 6 melhores do último Mundial + Montreux HC. Sede sorteada entre os países que
  jogam (`nt92Host`), exceto as conhecidas.
- Convocatória de 12 (3 GR + 9), 10 na ficha de cada jogo (`nt92Roster`, `nt91Pick` refeito). Convocados falham os
  jogos do clube desde a véspera do 1.º jogo até à final (`playerUnavailable` embrulhado, «Na seleção» no
  `playerStatus`) e voltam cansados; as 1.ªs divisões dos países que jogam a prova param nesses dias (`ld53TeamDays`
  embrulhado → jogos adiados para o dia livre seguinte).
- Seleções novas com jogadores reais (Intercontinental 2026, Rolari): Egito, Moçambique, África do Sul e Austrália,
  criados como jogadores livres (`nt92Players`, `NT92_P`; nível estimado pelos resultados, GR pelos números).
  Quem foi convocado nas últimas 2 épocas não sai do hóquei por estar sem clube (`fa76Season` embrulhado).
- Menu Seleções: grelha + competições (`nt92View`: provas, edições, grupos, eliminatórias, classificação final,
  vencedores na carreira e «antes do jogo» `NT92_H`). Página da seleção com as provas novas (`nt91Tours` unificado).
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.92 · Seleções: competições reais =====
Object.assign(FLAG_DEF,{
  'Egito':'<rect width="18" height="4" fill="#ce1126"/><rect y="4" width="18" height="4" fill="#fff"/><rect y="8" width="18" height="4" fill="#000"/><circle cx="9" cy="6" r="1.3" fill="#c09300"/>',
  'África do Sul':'<rect width="18" height="12" fill="#fff"/><path d="M0 0H18V4H8z" fill="#e03c31"/><path d="M0 12H18V8H8z" fill="#001489"/><path d="M0 0 8.6 5H18V7H8.6L0 12V10L5.6 6 0 2z" fill="#007749"/><path d="M0 2 5.6 6 0 10z" fill="#ffb81c"/><path d="M0 3.2 3.9 6 0 8.8z" fill="#000"/>'
});
Object.assign(NT91_CONT,{'Egito':'África','África do Sul':'África'});
Object.assign(NT91_NAMEFROM,{'África do Sul':'Inglaterra'});
NT91_DA.add('África do Sul');NT91_DO.add('Egito');
const NT92_C={wm:{n:'Campeonato do Mundo',s:'Mundial'},ic:{n:'Campeonato Intercontinental',s:'Intercontinental'},eu:{n:'Campeonato Europeu',s:'Europeu'},
  pan:{n:'Pan-Americano de Nações',s:'Pan-Americano'},afr:{n:'Campeonato Africano',s:'Africano'},mon:{n:'Taça das Nações de Montreux',s:'Taça das Nações'}};
const NT92_K=['wm','ic','eu','pan','afr','mon'];
const NT92_D=86400000,NT92_MHC='Montreux HC',NT92_MHCID=80;
const NT92_EU25=['Portugal','França','Itália','Espanha','Andorra','Suíça','Alemanha','Áustria'];
const NT92_PAN=['Argentina','Chile','Colômbia','Brasil','Estados Unidos','México'];
const NT92_PAN25=['Chile','Argentina','Colômbia','Brasil','Estados Unidos'];
const NT92_AFR=['Angola','Moçambique','Egito','África do Sul'];
const NT92_WM24=['Espanha','Argentina','Itália','Portugal','França','Angola','Suíça','Andorra'];
const NT92_NEED=new Set([...NT92_EU25,'Inglaterra',...NT92_PAN,...NT92_AFR,'Austrália','Japão']);
const NT92_LV={'Andorra':53,'Áustria':42,'Moçambique':40,'Egito':33,'Austrália':33,'África do Sul':27};
// sedes conhecidas quando os pavilhões dos clubes do país não têm nome no jogo
const NT92_VEN={'Estados Unidos':'Pepsi Roller Sports Arena, Colorado Springs','Japão':'Tsukuba Roller Stadium, Tsukuba'};
const NT92_EL={wm:()=>true,ic:()=>true,eu:c=>NT91_CONT[c]==='Europa',pan:c=>NT91_CONT[c]==='América',afr:c=>NT91_CONT[c]==='África',mon:()=>true};
const NT92_EGF=['Omar','Mohamed','Ahmed','Mahmoud','Youssef','Karim','Ziad','Mazen','Hassan','Ali','Tarek','Amr','Belal','Eiad'];
const NT92_EGS=['Hassan','Ibrahim','Mostafa','Salah','Fathy','Ghanem','Rashed','Saad','Nabil','Kamal','Said','Farouk','Batran','Khalil'];
// jogadores reais (plantéis publicados do Intercontinental 2026, Rolari): [nome, posição, nível estimado, ano de nascimento estimado]
const NT92_P={
  'Moçambique':[['Alfredo Mandlate','GR',41,1995],['Gabriel Pimentel','GR',36,2001],['Celso Marron','Avancado',43,1996],['Diego Simões','DefesaMedio',44,1997],['Absalão Miquissene','DefesaMedio',39,1994],
    ['Luís Silva','Avancado',40,1999],['Artur Mapinguissa','DefesaMedio',38,1993],['Pedro Júnior','Avancado',41,2000],['Pedro Tivane','DefesaMedio',37,1998],['Thiago Simões','Avancado',42,2002]],
  'Egito':[['Omar Khalil','GR',34,1998],['Mazen Abdelrahman','GR',30,2003],['Omar Mohamed','Avancado',36,1999],['Eiad Abdelhalem','DefesaMedio',34,2000],['Mohamed Ghanem','DefesaMedio',33,1997],
    ['Omar Rashed','Avancado',35,2001],['Mohamed Mohamed','DefesaMedio',31,2002],['Mohamed Batran','Avancado',33,1996],['Belal Housien','DefesaMedio',32,2003],['Mahmoud Mohamed','Avancado',34,1998],['Ziad Abdelhalim','Avancado',32,2004]],
  'África do Sul':[['Kanya Mekeni','GR',26,2000],['Marco van Tonder','GR',24,2003],['Tiago Madeira','Avancado',29,1999],['Nkosinathi Xaba','DefesaMedio',25,1998],['Ricardo Madeira','DefesaMedio',28,1996],
    ['Márcio Coimbra','Avancado',30,1995],['Hélder Namburete','DefesaMedio',27,1997],['Leandro Coimbra','Avancado',29,1998],['Sebastião Mortágua','DefesaMedio',26,2001],['Daniel Mortágua','Avancado',27,2003],
    ['Richard Gonçalves','DefesaMedio',25,1994],['Lebohang Gusha','Avancado',24,2002]],
  'Austrália':[['Jay Cook','GR',33,1996],['Brock Larcombe','GR',29,2001],['Isaac Stevenson','DefesaMedio',34,1998],['Jorge Miranda Pinto','Avancado',37,1993],['Bevan Hurley','DefesaMedio',32,1997],
    ['Phillip Capewell','Avancado',33,1999],['Jordan Letty','DefesaMedio',32,2000],['Timothy Edwards','Avancado',34,1995],['Ashley Clee','DefesaMedio',31,1992],['Lachlan Nichols','Avancado',33,2002]]
};
// vencedores antes do jogo: ano|sede|campeão|2.º|3.º
const NT92_H={
  wm:['1936|Estugarda|Inglaterra|Itália|Portugal','1939|Montreux|Inglaterra|Itália|Portugal','1947|Lisboa|Portugal|Bélgica|Espanha','1948|Montreux|Portugal|Inglaterra|Itália','1949|Lisboa|Portugal|Espanha|Itália',
    '1950|Milão|Portugal|Itália|Suíça','1951|Barcelona|Espanha|Portugal|Itália','1952|Porto|Portugal|Itália|Espanha','1953|Genebra|Itália|Portugal|Espanha','1954|Barcelona|Espanha|Portugal|Itália','1955|Milão|Espanha|Itália|Portugal',
    '1956|Porto|Portugal|Espanha|Itália','1958|Porto|Portugal|Espanha|Itália','1960|Madrid|Portugal|Espanha|Argentina','1962|Santiago|Portugal|Itália|Espanha','1964|Barcelona|Espanha|Portugal|Itália','1966|São Paulo|Espanha|Portugal|Argentina',
    '1968|Porto|Portugal|Espanha|Argentina','1970|San Juan|Espanha|Portugal|Itália','1972|A Corunha|Espanha|Portugal|Argentina','1974|Lisboa|Portugal|Espanha|Argentina','1976|Oviedo|Espanha|Argentina|Portugal','1978|San Juan|Argentina|Espanha|Portugal',
    '1980|Talcahuano|Espanha|Argentina|Portugal','1982|Barcelos|Portugal|Espanha|Argentina','1984|Novara|Argentina|Itália|Portugal','1986|Sertãozinho|Itália|Espanha|Portugal','1988|A Corunha|Itália|Espanha|Portugal','1989|San Juan|Espanha|Portugal|Itália',
    '1991|Porto|Portugal|Países Baixos|Argentina','1993|Bassano del Grappa|Portugal|Itália|Argentina','1995|Recife|Argentina|Portugal|Espanha','1997|Wuppertal|Itália|Argentina|Espanha','1999|Reus|Argentina|Espanha|Portugal','2001|San Juan|Espanha|Argentina|Itália',
    '2003|Oliveira de Azeméis|Portugal|Itália|Espanha','2005|San José|Espanha|Argentina|Portugal','2007|Montreux|Espanha|Suíça|Argentina','2009|Vigo|Espanha|Argentina|Portugal','2011|San Juan|Espanha|Argentina|Portugal','2013|Luanda|Espanha|Argentina|Portugal',
    '2015|La Roche-sur-Yon|Argentina|Espanha|Portugal','2017|Nanjing|Espanha|Portugal|Argentina','2019|Barcelona|Portugal|Argentina|Espanha','2022|San Juan|Argentina|Portugal|França','2024|Novara|Espanha|Argentina|Itália'],
  ic:['2022|San Juan|Colômbia|Moçambique|Andorra','2024|Novara|Chile|Grã-Bretanha|Colômbia'],
  eu:['1926|Herne Bay|Inglaterra|França|Alemanha','1927|Montreux|Inglaterra|França|Suíça','1928|Herne Bay|Inglaterra|França|Suíça','1929|Montreux|Inglaterra|Itália|França','1930|Herne Bay|Inglaterra|França|Alemanha',
    '1931|Montreux|Inglaterra|França|Suíça','1932|Herne Bay|Inglaterra|Alemanha|França','1934|Herne Bay|Inglaterra|Alemanha|Suíça','1936|Estugarda|Inglaterra|Itália|Portugal','1937|Herne Bay|Inglaterra|Suíça|Portugal',
    '1938|Antuérpia|Inglaterra|Itália|Bélgica','1939|Montreux|Inglaterra|Itália|Portugal','1947|Lisboa|Portugal|Bélgica|Espanha','1948|Montreux|Portugal|Inglaterra|Itália','1949|Lisboa|Portugal|Espanha|Itália','1950|Milão|Portugal|Itália|Suíça',
    '1951|Barcelona|Espanha|Portugal|—','1952|Porto|Portugal|Itália|Espanha','1953|Genebra|Itália|Portugal|Espanha','1954|Barcelona|Espanha|Portugal|Itália','1955|Milão|Espanha|Itália|Portugal','1956|Porto|Portugal|Espanha|Itália',
    '1957|Barcelona|Espanha|Portugal|Itália','1959|Genebra|Portugal|Espanha|Itália','1961|Turim|Portugal|Espanha|Itália','1963|Porto|Portugal|Espanha|Países Baixos','1965|Lisboa|Portugal|Espanha|Itália','1967|Bilbau|Portugal|Espanha|Países Baixos',
    '1969|Lausana|Espanha|Portugal|Países Baixos','1971|Lisboa|Portugal|Espanha|Itália','1973|Iserlohn|Portugal|Espanha|Alemanha Ocidental','1975|Viareggio|Portugal|Espanha|Itália','1977|Porto|Portugal|Espanha|Itália','1979|Barcelona|Espanha|Portugal|Itália',
    '1981|Essen|Espanha|Portugal|Itália','1983|Vercelli|Espanha|Portugal|Itália','1985|Barcelos|Espanha|Itália|Portugal','1987|Oviedo|Portugal|Espanha|Itália','1990|Lodi|Itália|Espanha|Portugal','1992|Wuppertal|Portugal|Itália|Espanha',
    '1994|Funchal|Portugal|Espanha|Itália','1996|Salsomaggiore|Portugal|Itália|Espanha','1998|Paços de Ferreira|Portugal|Espanha|Itália','2000|Wimmis|Espanha|Portugal|Itália','2002|Florença|Espanha|Portugal|Itália','2004|La Roche-sur-Yon|Espanha|Itália|Portugal',
    '2006|Monza|Espanha|Suíça|Portugal','2008|Oviedo|Espanha|Portugal|Itália','2010|Wuppertal|Espanha|Portugal|França','2012|Paredes|Espanha|Portugal|Itália','2014|Alcobendas|Itália|Espanha|Portugal','2016|Oliveira de Azeméis|Portugal|Itália|Espanha',
    '2018|A Corunha|Espanha|Portugal|Itália','2021|Paredes|Espanha|França|—','2023|Sant Sadurní d\'Anoia|Espanha|Portugal|Itália','2025|Paredes|Portugal|França|Itália'],
  pan:['2025|San Juan|Chile|Argentina|Colômbia'],
  afr:['2019|Luanda|Angola|Moçambique|—','2023|Cairo|Angola|—|—','2025|Luanda|Angola|Moçambique|Egito'],
  mon:['1921|Montreux|Suíça|Alemanha|—','1922|Montreux|Suíça|França|—','1923|Montreux|Inglaterra|Suíça|—','1924|Montreux|Inglaterra|Suíça|França','1925|Montreux|Inglaterra|Suíça|França','1926|Montreux|França|Suíça|—',
    '1927|Montreux|Inglaterra|França|Suíça','1929|Montreux|Inglaterra|Itália|França','1930|Montreux|Inglaterra|França|Alemanha','1931|Montreux|Inglaterra|França|Suíça','1932|Montreux|Inglaterra|Alemanha|Suíça','1933|Montreux|Alemanha|Suíça|França',
    '1934|Montreux|Suíça|Alemanha|—','1935|Montreux|Suíça|Itália|—','1937|Montreux|Alemanha|Itália|França','1938|Montreux|Inglaterra|Itália|Suíça','1939|Montreux|Inglaterra|Itália|Portugal','1941|Montreux|Suíça|França|—',
    '1946|Montreux|Itália|Portugal|Bélgica','1947|Montreux|Portugal|Inglaterra|Itália','1948|Montreux|Portugal|Inglaterra|Itália','1949|Montreux|Portugal|Espanha|Suíça','1950|Montreux|Inglaterra|Portugal|—','1951|Montreux|Bélgica|Suíça|Inglaterra',
    '1952|Montreux|Espanha|Portugal|Suíça','1953|Montreux|Espanha|Portugal|—','1954|Montreux|Portugal|Suíça|—','1955|Montreux|Portugal|Espanha|—','1956|Montreux|Portugal|Espanha|Suíça','1957|Montreux|Espanha|Portugal|Itália',
    '1958|Montreux|Portugal|Espanha|Suíça','1959|Montreux|Espanha|—|—','1960|Montreux|Espanha|Portugal|Itália','1961|Montreux|Espanha|Portugal|Itália','1962|Montreux|Portugal|Itália|Inglaterra','1963|Montreux|Portugal|Espanha|Suíça',
    '1964|Montreux|Espanha|Suíça|Alemanha Ocidental','1965|Montreux|Portugal|Espanha|Itália','1967|Montreux|Espanha|Suíça|Países Baixos','1968|Montreux|Portugal|Espanha|Suíça','1970|Montreux|Portugal|Espanha|Itália','1971|Montreux|Espanha|Portugal|França',
    '1973|Montreux|Portugal|Espanha|Países Baixos','1975|Montreux|Espanha|Portugal|Itália','1976|Montreux|Espanha|Portugal|Alemanha Ocidental','1978|Montreux|Espanha|Portugal|Alemanha Ocidental','1980|Montreux|Espanha|Argentina|Países Baixos',
    '1982|Montreux|Itália|Argentina|Portugal','1984|Montreux|Portugal|Espanha|Alemanha Ocidental','1987|Montreux|Portugal|Argentina|Estados Unidos','1989|Montreux|Argentina|Itália|Portugal','1991|Montreux|Espanha|Portugal|Itália',
    '1993|Montreux|Argentina|Itália|Espanha','1994|Montreux|Portugal|Itália|Espanha','1995|Montreux|Espanha|Portugal|Argentina','1997|Montreux|Portugal|Espanha|Itália','1999|Montreux|Espanha|Portugal|Suíça','2001|Montreux|Espanha|Portugal|Itália',
    '2003|Montreux|Espanha|Portugal|França','2005|Montreux|Espanha|Portugal|Itália','2007|Montreux|Espanha|Portugal|Suíça','2009|Montreux|Portugal|Espanha|Argentina','2011|Montreux|Portugal|Espanha|Argentina','2013|Montreux|Portugal|Espanha|Angola',
    '2015|Montreux|Portugal|Espanha|Itália','2017|Montreux|Argentina|Portugal|Espanha','2019|Montreux|Portugal|Argentina|Itália','2024|Montreux|Argentina|Portugal|França','2026|Montreux|Argentina|Itália|Portugal']
};
const NT92_PH={g:'Fase de grupos',qf:'Quartos de final',sf:'Meias-finais',sf58:'Meias-finais 5.º–8.º',p7:'Jogo do 7.º lugar',p5:'Jogo do 5.º lugar',p3:'Jogo do 3.º lugar',f:'Final'};
const NT92V={k:null,y:null};
// ---- datas e calendário ----
function nt92On(s=state){return !!s&&Number.isInteger(s.nt92s)&&s.year>=s.nt92s;}
function nt92S(s=state){const N=s.nt92??={e:{}};N.e??={};return N;}
function nt92Easter(y){
  const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,
    i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),n=h+l-7*m+114;
  return Date.UTC(y,Math.floor(n/31)-1,n%31+1);
}
function nt92Start(k,y){
  if(k==='wm'||k==='ic'){if(y===2026)return Date.UTC(2026,9,12);const d=Date.UTC(y,9,10),w=new Date(d).getUTCDay();return d+((8-w)%7)*NT92_D;}
  if(k==='eu')return Date.UTC(y,8,1);
  if(k==='afr')return Date.UTC(y,9,20);
  if(k==='pan')return Date.UTC(2026,10,16)+ld52Shift(y);
  return nt92Easter(y)-4*NT92_D;
}
// provas da época S (setembro de S a julho de S+1)
function nt92Plan(S){return S%2===0?[['wm',S],['ic',S]]:[['eu',S],['afr',S],['pan',S],['mon',S+1]];}
function nt92Fmt(k,y,n){
  if(k==='wm'||k==='eu')return {f:'g2q',sd:k==='wm'?[0,1,2,3,4,5,6]:[0,1,2,3,4,5,5]};
  if(k==='mon')return {f:'g2s',sd:[0,1,2,3,4]};
  if(k==='ic'&&n===8)return {f:'g2s',sd:[0,1,2,4,6]};
  const R=n%2?n:n-1,sd=[];for(let i=0;i<R;i++)sd.push(i);sd.push(R,R+1);return {f:'g1s',sd};
}
function nt92Steps(E){const R=E.sd.length-(E.f==='g2q'?4:2);return [...Array(R).fill('g'),...(E.f==='g2q'?['qf','sf','pl','fin']:['sf','fin'])];}
function nt92Last(E){return E.d0+Math.max(...E.sd)*NT92_D;}
function nt92Fd(t){return calendarFormat.format(t).slice(0,5);}
function nt92Lab(E){return NT92_C[E.k].s+' '+E.y;}
// ---- seleções: força, convocatória, nomes ----
function nt92Needs(c){return NT92_NEED.has(c)||nationalFormats.some(f=>f.flat().includes(c));}
function nt92Name(c,used){
  if(c==='Egito')for(let i=0;i<80;i++){const n=NT92_EGF[Math.floor(Math.random()*NT92_EGF.length)]+' '+NT92_EGS[Math.floor(Math.random()*NT92_EGS.length)];if(!used.has(n))return n;}
  const from=NT91_NAMEFROM[c]??c,team=clubs.find(x=>countries[x.country]===from)?.id??clubs.find(x=>countries[x.country]==='Portugal').id;
  return academyName(team,used);
}
function nt92Top(c){
  const F=(state.nt92f??={})[c]??=(()=>{
    const l=(state.nt91f?.[c]??[]).map(x=>[...x]),used=new Set([...state.players.map(p=>p.name),...l.map(x=>x[0])]);
    const add=(gk,n)=>{while(l.filter(x=>(x[1]==='GR')===gk).length<n){const nm=nt92Name(c,used);used.add(nm);l.push([nm,gk?'GR':(l.length%2?'Avancado':'DefesaMedio')]);}};
    add(true,3);add(false,11);return l;})();
  const rt=(nationalRatings[c]??NT92_LV[c]??50)-12,mk=([name,role])=>({id:null,name,role,rating:rt});
  return {gk:F.filter(x=>x[1]==='GR').map(mk),fp:F.filter(x=>x[1]!=='GR').map(mk)};
}
// lista do selecionador: 12 (3 GR + 9), como no regulamento World Skate
function nt91Pick(c){
  const {real,ref,day}=nt91Pool(c);
  const all=[...real.filter(p=>!injuredOn(p,day)),...ref];
  let gk=all.filter(p=>p.role==='GR'),fp=all.filter(p=>p.role!=='GR');
  if((gk.length<3||fp.length<9)&&nt92Needs(c)){const t=nt92Top(c);gk=[...gk,...t.gk];fp=[...fp,...t.fp];}
  const sel=[...gk.slice(0,3),...fp.slice(0,9)];
  const obs=[...gk.slice(3,5),...fp.slice(9,13)].sort((a,b)=>b.rating-a.rating).slice(0,6);
  return {sel,obs,ok:gk.length>=2&&fp.length>=8,n:real.length};
}
const NT92Q={key:'',m:new Map()};
function nt92Str(c){
  const key=state.today+'|'+state.players.length;
  if(NT92Q.key!==key||NT92Q.st!==state){NT92Q.key=key;NT92Q.st=state;NT92Q.m=new Map();}
  if(NT92Q.m.has(c))return NT92Q.m.get(c);
  let v;
  if(c===NT92_MHC){const r=state.players.filter(p=>p.team===NT92_MHCID&&!p.retired).map(p=>p.rating).sort((a,b)=>b-a).slice(0,10);v=r.length?r.reduce((a,b)=>a+b,0)/r.length:40;}
  else{const pk=nt91Pick(c);v=pk.ok?nt91Str(c):0;}
  NT92Q.m.set(c,v);return v;
}
function nt92Ok(c){return c===NT92_MHC||nt92Str(c)>0;}
function nt92By(list){return [...list].sort((a,b)=>nt92Str(b)-nt92Str(a)||a.localeCompare(b));}
function nt92Cont(cont){return nt91All().filter(c=>NT91_CONT[c]===cont&&nt92Ok(c));}
function nt92Ord(k,y){
  const E=state.nt92?.e?.[k+y];if(E?.ord)return E.ord;
  if(k==='eu'&&y===2025)return NT92_EU25;
  if(k==='pan'&&y===2025)return NT92_PAN25;
  if(k==='afr'&&y===2025)return NT92_AFR;
  if(k==='wm'&&y===2024)return NT92_WM24;
  return null;
}
function nt92Fill(L,pool,n){for(const c of pool){if(L.length>=n)break;if(!L.includes(c)&&nt92Ok(c))L.push(c);}return L;}
function nt92Seed(L,prev){const p=prev??[],i=c=>{const x=p.indexOf(c);return x<0?99:x;};return [...L].sort((a,b)=>i(a)-i(b)||nt92Str(b)-nt92Str(a));}
function nt92Snake(s){return [[s[0],s[3],s[4],s[7]],[s[1],s[2],s[5],s[6]]].map(g=>g.filter(x=>x!=null));}
const NT92T={key:'',m:new Map()};
function nt92Teams(k,y){
  const key=state.year+'|'+Object.keys(state.nt92?.e??{}).length;
  if(NT92T.key!==key||NT92T.st!==state){NT92T.key=key;NT92T.st=state;NT92T.m=new Map();}
  if(NT92T.m.has(k+y))return NT92T.m.get(k+y);
  const E=state.nt92?.e?.[k+y];let r;
  if(E)r={G:E.G,host:E.host,venue:E.venue};
  else if(k==='wm'){
    if(y===2026)r={G:[['Espanha','Portugal','Itália','Suíça'],['França','Argentina','Angola','Chile']],host:'Paraguai',venue:'Assunção'};
    else{
      const L=[];nt92Fill(L,nt92Ord('eu',y-1)??nt92By(nt92Cont('Europa')),5);nt92Fill(L,nt92Ord('pan',y-1)??nt92By(NT92_PAN),L.length+2);
      nt92Fill(L,nt92Ord('afr',y-1)??nt92By(NT92_AFR),L.length+1);nt92Fill(L,nt92By(nt91All()),8);
      r={G:nt92Snake(nt92Seed(L,nt92Ord('wm',y-2)))};
    }
  }else if(k==='ic'){
    if(y===2026)r={G:[['Áustria','Colômbia','Brasil','México','Austrália','África do Sul']],host:'Paraguai',venue:'Assunção'};
    else{
      const W=nt92Teams('wm',y).G.flat(),ex=c=>!W.includes(c),L=[];
      nt92Fill(L,(nt92Ord('eu',y-1)??nt92By(nt92Cont('Europa'))).filter(ex),2);nt92Fill(L,(nt92Ord('pan',y-1)??nt92By(NT92_PAN)).filter(ex),L.length+3);
      nt92Fill(L,(nt92Ord('afr',y-1)??nt92By(NT92_AFR)).filter(ex),L.length+1);nt92Fill(L,['Austrália'],L.length+1);nt92Fill(L,['Japão'],L.length+1);
      nt92Fill(L,nt92By(nt91All().filter(ex)),8);
      r={G:nt92Snake(nt92By(L))};
    }
  }else if(k==='eu'){
    const prev=nt92Ord('eu',y-2);let L;
    if(y===2027)L=[...NT92_EU25];else{L=nt92Fill([],prev??nt92By(nt92Cont('Europa')),7);nt92Fill(L,nt92By(nt92Cont('Europa')),8);}
    const s=nt92Seed(L,prev);r={G:[s.slice(0,4),s.slice(4,8)]};
    if(y===2027){r.host='França';r.venue='Vendéspace, Mouilleron-le-Captif';}
  }else if(k==='pan')r={G:[[...NT92_PAN]]};
  else if(k==='afr')r={G:[[...NT92_AFR]]};
  else{
    const six=nt92Fill([],(nt92Ord('wm',y-2)??nt92By(nt91All())).filter(c=>c!=='Suíça'),6);nt92Fill(six,nt92By(nt91All().filter(c=>c!=='Suíça')),6);
    r={G:nt92Snake([...six,'Suíça',NT92_MHC]),host:'Suíça',venue:'Pierrier, Montreux'};
  }
  NT92T.m.set(k+y,r);return r;
}
function nt92Host(k,y,teams){
  const has=c=>clubs.some(x=>countries[x.country]===c),cands=teams.filter(c=>c!==NT92_MHC&&has(c));
  const c=calendarDraw(state,'nt92h-'+k+y,cands.length?cands:teams.filter(c=>c!==NT92_MHC))[0];
  let best=null;
  for(const x of clubs)if(countries[x.country]===c){try{const v=gameVenue({home:x.id,away:x.id,label:''});if(v&&(!best||(v.capacity??0)>(best.capacity??0)))best=v;}catch{}}
  if(!best?.name&&NT92_VEN[c])return {host:c,venue:NT92_VEN[c]};
  return {host:c,venue:best?(best.name&&best.city?best.name+', '+best.city:best.city??best.name):c};
}
function nt92Roster(c,day){
  const pack=p=>({id:p.id,name:p.name,role:p.role,rating:Math.round(p.rating)});
  if(c===NT92_MHC){const sq=state.players.filter(p=>p.team===NT92_MHCID&&!p.retired&&!injuredOn(p,day)).sort((a,b)=>b.rating-a.rating);
    return [...sq.filter(p=>p.role==='GR').slice(0,2),...sq.filter(p=>p.role!=='GR').slice(0,8)].map(pack);}
  return nt91Pick(c).sel.map(x=>Number.isInteger(x.id)?pack(x):{...x});
}
// ---- jogadores reais das seleções novas (livres) ----
function nt92Players(s){
  if(!s||!Array.isArray(s.players)||s.nt92p)return;
  const keys=new Set(s.players.map(p=>nationalityKey(p.name))),Y=Number.isInteger(s.year)?s.year:2026;
  for(const [c,list] of Object.entries(NT92_P))list.forEach(([name,role,rating,by],i)=>{
    if(keys.has(nationalityKey(name)))return;
    keys.add(nationalityKey(name));
    const age=Y-by;
    s.players.push({id:s.players.length,team:freeAgent,role,name,real:true,academy:false,nationality:c,birth:by+'-0'+(1+i%9)+'-15',age,rating,
      potential:Math.min(95,rating+Math.max(0,25-age)*2+3),directFreeHit:Math.max(20,rating-6),fitness:100,goals:0,assists:0,saves:0,minutes:0,
      directAttempts:0,directGoals:0,ratingChange:0,directChange:0,contractEnd:null,lastMove:null,wage:0,prep:45,morale:70,nt92y:2026});
  });
  s.nt92p=1;s.nt92mig=1;
}
// a validação refaz a nacionalidade pelas listas antigas das seleções e apagava a destes jogadores: repõe-na depois
const NT92_NAT=new Map(Object.entries(NT92_P).flatMap(([c,l])=>l.map(x=>[nationalityKey(x[0]),c])));
validate=(prev=>function(s,...a){
  try{nt92Players(s);}catch(e){console.error(e);}
  const r=prev.call(this,s,...a);
  try{for(const p of (r&&r.players?r:s)?.players??[])if(p&&p.db==null&&!p.nationality&&Number.isInteger(p.nt92y)){const c=NT92_NAT.get(nationalityKey(p.name));if(c)p.nationality=c;}}catch(e){console.error(e);}
  return r;
})(validate);
fa76Season=(prev=>function(s){
  const keep=s.players.filter(p=>!p.retired&&p.team<0&&Number.isInteger(p.nt92y)&&s.year-p.nt92y<=2);
  const r=prev(s);
  for(const p of keep)if(p.retired&&p.ret76){p.retired=false;delete p.ret76;delete p.left76;p.team=freeAgent;p.fa76=0;}
  return r;
})(fa76Season);
// ---- criar, jogar e acabar as edições ----
function nt92Create(k,y){
  const N=nt92S(),id=k+y;if(N.e[id])return N.e[id];
  const T=nt92Teams(k,y),teams=T.G.flat(),fm=nt92Fmt(k,y,teams.length),W=k==='ic'?N.e['wm'+y]:null,h=T.host?{host:T.host,venue:T.venue??T.host}:W?{host:W.host,venue:W.venue}:nt92Host(k,y,teams);
  const E={k,y,id,d0:nt92Start(k,y),f:fm.f,sd:fm.sd,G:T.G.map(g=>[...g]),teams,host:h.host,venue:h.venue,fx:[],ro:{},ch:null,ord:null};
  E.G.forEach((g,gi)=>fixtures(calendarDraw(state,'nt92-'+id+'-'+gi,g),false).forEach((pairs,r)=>pairs.forEach(([a,b])=>{
    if(a!=null&&b!=null)E.fx.push({ph:'g',gi,r,st:r,d:E.d0+E.sd[r]*NT92_D,h:a,a:b});})));
  for(const c of teams){E.ro[c]=nt92Roster(c,E.d0);for(const x of E.ro[c])if(c!==NT92_MHC&&Number.isInteger(x.id)&&state.players[x.id])state.players[x.id].nt92y=y;}
  N.e[id]=E;NT92T.key='';NT92A.key='';NT92P.key='';
  try{nt92NewsStart(E);}catch(e){console.error(e);}
  return E;
}
function nt92Tab(E,gi){
  const rows=new Map(E.G[gi].map(c=>[c,{c,j:0,v:0,e:0,d:0,gf:0,ga:0,p:0}]));
  for(const f of E.fx){if(f.ph!=='g'||f.gi!==gi||f.A==null)continue;const h=rows.get(f.h),a=rows.get(f.a);if(!h||!a)continue;
    h.j++;a.j++;h.gf+=f.A;h.ga+=f.B;a.gf+=f.B;a.ga+=f.A;
    if(f.A>f.B){h.v++;a.d++;h.p+=3;}else if(f.A<f.B){a.v++;h.d++;a.p+=3;}else{h.e++;a.e++;h.p++;a.p++;}}
  return [...rows.values()].sort((x,y)=>y.p-x.p||(y.gf-y.ga)-(x.gf-x.ga)||y.gf-x.gf||nt92Str(y.c)-nt92Str(x.c));
}
function nt92Pow(E,c){
  const ro=E.ro[c]??[],l=[...ro.filter(x=>x.role==='GR').slice(0,2),...ro.filter(x=>x.role!=='GR').slice(0,8)];
  return l.length?l.reduce((a,x)=>a+x.rating,0)/l.length:40;
}
function nt92Play(E,f){
  const diff=nt92Pow(E,f.h)-nt92Pow(E,f.a),mean=v=>Math.max(1,Math.min(6.5,3.1+v/16));
  f.A=poisson(mean(diff));f.B=poisson(mean(-diff));
  if(f.ph!=='g'&&f.A===f.B){
    if(!f.dp){f.et=1;f.A+=poisson(Math.max(.2,.55+diff/60));f.B+=poisson(Math.max(.2,.55-diff/60));}
    if(f.A===f.B){f.pen=1;f.w=Math.random()<Math.max(.3,Math.min(.7,.5+diff/100))?f.h:f.a;}
  }
  if(f.ph!=='g'&&!f.w)f.w=f.A>f.B?f.h:f.a;
  try{nt92Credit(E,f);}catch(e){console.error(e);}
}
function nt92Credit(E,f){
  f.sc=[];
  const fam=owningClub(state.team);
  for(const [c,goals,opp] of [[f.h,f.A,f.a],[f.a,f.B,f.h]]){
    const ro=E.ro[c];if(!ro)continue;
    const club=c===NT92_MHC,gks=ro.filter(x=>x.role==='GR'),fp=ro.filter(x=>x.role!=='GR').sort((a,b)=>b.rating-a.rating);
    const gk=gks[f.ph==='g'&&f.r===2&&gks[1]?1:0];
    const out=fp.length>8?(f.ph==='g'?8-(f.r%3):8):-1,on=fp.filter((_,i)=>i!==out).slice(0,8);
    if(!club)for(const x of [gk,...on]){
      const p=x&&Number.isInteger(x.id)?state.players[x.id]:null;if(!p)continue;
      const r=p.nt91??={c:0,g:0};r.c++;
      if(r.c===1){r.d=[E.y,opp,p.age??30];
        if((p.age??30)<=23&&clubs[p.team]&&owningClub(p.team)===fam)pushNews({kind:'nt91',mine:true,team:state.team,pid:p.id,text:p.name+' estreou-se pela seleção '+nt91De(c)+', frente a '+(opp===NT92_MHC?'o Montreux HC':opp)+' ('+nt92Lab(E)+'), com '+p.age+' anos.'});}
    }
    const w=on.map(x=>Math.max(1,x.rating-30)*(x.role==='Avancado'?1.7:1)),tot=w.reduce((a,b)=>a+b,0);
    for(let k=0;k<goals&&on.length;k++){
      let r=Math.random()*tot,i=0;while(i<w.length-1&&(r-=w[i])>=0)i++;
      const x=on[i];f.sc.push([c,x.id,x.name]);
      const p=!club&&Number.isInteger(x.id)?state.players[x.id]:null;if(p)(p.nt91??={c:0,g:0}).g++;
    }
  }
}
function nt92Gen(E){
  const steps=nt92Steps(E);
  for(let i=0;i<steps.length;i++){
    const st=steps[i];if(st==='g'||E.fx.some(f=>f.st===i&&f.ph!=='g'))continue;
    if(E.fx.some(f=>f.A==null))return false;
    const d=E.d0+E.sd[i]*NT92_D,add=(ph,h,a,x)=>{if(h!=null&&a!=null)E.fx.push({ph,st:i,d,h,a,...(x??{})});};
    const W=ph=>E.fx.filter(f=>f.ph===ph).map(f=>f.w),L=ph=>E.fx.filter(f=>f.ph===ph).map(f=>f.w===f.h?f.a:f.h);
    const AB=()=>E.G.map((_,gi)=>nt92Tab(E,gi).map(r=>r.c));
    if(st==='qf'){const [A,B]=AB();add('qf',A[0],B[3]);add('qf',B[1],A[2]);add('qf',A[1],B[2]);add('qf',B[0],A[3]);}
    else if(st==='sf'){
      if(E.f==='g2q'){const w=W('qf'),l=L('qf');add('sf',w[0],w[1]);add('sf',w[2],w[3]);add('sf58',l[0],l[1]);add('sf58',l[2],l[3]);}
      else if(E.f==='g2s'){const [A,B]=AB();add('sf',A[0],B[1]);add('sf',B[0],A[1]);add('sf58',A[2],B[3]);add('sf58',B[2],A[3]);}
      else{const T=AB()[0];add('sf',T[0],T[3]);add('sf',T[1],T[2]);if(T.length>=6)add('p5',T[4],T[5],E.k==='ic'&&E.y===2026?{dp:1}:null);}
    }else if(st==='pl'){const w=W('sf58'),l=L('sf58');add('p7',l[0],l[1]);add('p5',w[0],w[1]);}
    else{
      if(E.f==='g2s'){const w=W('sf58'),l=L('sf58');add('p7',l[0],l[1]);add('p5',w[0],w[1]);}
      const w=W('sf'),l=L('sf');add('p3',l[0],l[1]);add('f',w[0],w[1]);
    }
    return true;
  }
  return false;
}
function nt92End(E){
  const one=ph=>E.fx.find(f=>f.ph===ph),pr=f=>f?[f.w,f.w===f.h?f.a:f.h]:[];
  const ord=[...pr(one('f')),...pr(one('p3'))];
  if(E.f==='g1s'){ord.push(...pr(one('p5')));for(const r of nt92Tab(E,0))if(!ord.includes(r.c))ord.push(r.c);}
  else ord.push(...pr(one('p5')),...pr(one('p7')));
  E.ord=ord;E.ch=ord[0];
  for(const [c,ro] of Object.entries(E.ro))if(c!==NT92_MHC)for(const x of ro){const p=Number.isInteger(x.id)?state.players[x.id]:null;if(p&&!p.retired)p.fitness=Math.min(p.fitness??100,72);}
  try{nt92NewsEnd(E);}catch(e){console.error(e);}
}
function nt92Run(day){
  for(const E of Object.values(nt92S().e)){
    if(E.ch)continue;
    for(let g=0;g<30;g++){
      let n=0;
      for(const f of E.fx)if(f.A==null&&f.d<=day){nt92Play(E,f);n++;}
      if(!nt92Gen(E)&&!n)break;
    }
    if(E.fx.some(f=>f.ph==='f'&&f.A!=null)&&E.fx.every(f=>f.A!=null))nt92End(E);
  }
}
function nt92Tick(day){
  if(!state||!nt92On(state))return;
  for(const [k,y] of nt92Plan(state.year))if(state.today>=nt92Start(k,y)-12*NT92_D)nt92Create(k,y);
  nt92Run(day);
}
// ---- notícias ----
function nt92Art(c,cap){const a=NT91_DA.has(c)?'a ':NT91_DO.has(c)?'o ':c==='Estados Unidos'||c==='Países Baixos'?'os ':'';const s=a+(c===NT92_MHC?'o Montreux HC':c);return cap?s.charAt(0).toUpperCase()+s.slice(1):s;}
function nt92Sc(f){return f.A+'–'+f.B+(f.pen?' (g.p.)':f.et?' (a.p.)':'');}
function nt92O(E){return E.k==='mon'?'a':'o';}
function nt92List(l){return l.length>1?l.slice(0,-1).join(', ')+' e '+l.at(-1):l.join('');}
function nt92NewsStart(E){
  const fam=owningClub(state.team),from=nt92Fd(E.d0-NT92_D),to=nt92Fd(nt92Last(E));
  for(const c of E.teams){
    if(c===NT92_MHC)continue;
    const mine=(E.ro[c]??[]).filter(x=>Number.isInteger(x.id)&&clubs[state.players[x.id]?.team]&&owningClub(state.players[x.id].team)===fam);
    if(mine.length)pushNews({kind:'nt91',mine:true,team:state.team,text:'Convocatória '+nt91De(c)+' para '+nt92O(E)+' '+nt92Lab(E)+': '+nt92List(mine.map(x=>x.name))+(mine.length>1?' são chamados':' é chamado')+' pelo selecionador '+nt91Coach(c)+
      ' e '+(mine.length>1?'falham':'falha')+' os jogos do clube de '+from+' a '+to+'.'});
  }
  const myc=countries[clubs[state.team]?.country];
  if(E.k==='wm'||E.k==='eu'||E.teams.includes(myc)){
    const grp=E.G.length>1?E.G.map((g,i)=>'Grupo '+'AB'[i]+': '+g.join(', ')).join('. '):'Jogam '+E.teams.join(', ');
    pushNews({kind:'nt91',mine:false,team:state.team,text:nt92O(E).toUpperCase()+' '+NT92_C[E.k].n+' '+E.y+' joga-se em '+E.venue+' de '+nt92Fd(E.d0)+' a '+to+'. '+grp+'.'});
  }
}
function nt92NewsEnd(E){
  const myc=countries[clubs[state.team]?.country],f=E.fx.find(x=>x.ph==='f');
  if(!(E.k==='wm'||E.k==='eu'||E.teams.includes(myc))||!f)return;
  const lo=f.w===f.h?f.a:f.h,sc=f.w===f.h?nt92Sc(f):f.B+'–'+f.A+(f.pen?' (g.p.)':f.et?' (a.p.)':'');
  pushNews({kind:'nt91',mine:false,team:state.team,text:nt92Art(E.ch,true)+' ganha '+nt92O(E)+' '+nt92Lab(E)+' em '+E.venue+': '+sc+' frente '+(nt92Art(lo).startsWith('a ')?'à '+nt92Art(lo).slice(2):nt92Art(lo).startsWith('o ')?'ao '+nt92Art(lo).slice(2):nt92Art(lo).startsWith('os ')?'aos '+nt92Art(lo).slice(3):'a '+nt92Art(lo))+' na final.'+
    (E.teams.includes(myc)&&myc!==E.ch?' '+nt92Art(myc,true)+' acaba em '+(E.ord.indexOf(myc)+1)+'.º lugar.':'')});
}
// ---- ligações ao jogo ----
ld52CatchUp=(prev=>function(day){const r=prev.apply(this,arguments);try{nt92Tick(day);}catch(e){console.error(e);}return r;})(ld52CatchUp);
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{nt92Players(s);if(!Number.isInteger(s.nt92s))s.nt92s=s.year;if(s===state)nt92Tick(s.today-NT92_D);}catch(e){console.error(e);}
  return r;
})(startSeason);
nationalPause=(prev=>function(s){return nt92On(s)?false:prev(s);})(nationalPause);
// convocados: fora dos jogos do clube desde a véspera do 1.º jogo até à final
const NT92A={key:'',m:new Map()};
function nt92Away(){
  const N=state?.nt92?.e;if(!N)return NT92A.m;
  const key=state.year+'|'+Object.keys(N).length;
  if(NT92A.key===key&&NT92A.st===state)return NT92A.m;
  NT92A.key=key;NT92A.st=state;const m=new Map();
  for(const E of Object.values(N)){
    if(E.y<state.year-1)continue;
    const a=E.d0-NT92_D,b=nt92Last(E);
    for(const ro of Object.values(E.ro))for(const x of ro)if(Number.isInteger(x.id)){if(!m.has(x.id))m.set(x.id,[]);m.get(x.id).push([a,b,E]);}
  }
  NT92A.m=m;return m;
}
function nt92AwayOn(p,day){const l=p?nt92Away().get(p.id):null;return l?l.find(([a,b])=>day>=a&&day<=b)??null:null;}
playerUnavailable=(prev=>function(p,day){return prev(p,day)||!!nt92AwayOn(p,day);})(playerUnavailable);
playerStatus=(prev=>function(p){const r=prev(p);try{const x=nt92AwayOn(p,healthDay());if(x)return r+' · Na seleção ('+nt92Lab(x[2])+')';}catch(e){}return r;})(playerStatus);
// 1.ªs divisões dos países que jogam a prova param nesses dias (jogos adiados para o dia livre seguinte)
const NT92P={key:'',m:new Map()};
function nt92Pause(){
  const key=state.year+'|'+Object.keys(state.nt92?.e??{}).length+'|'+(state.nt92s??'');
  if(NT92P.key===key&&NT92P.st===state)return NT92P.m;
  NT92P.key=key;NT92P.st=state;const m=new Map();
  if(nt92On(state)){
    const days=new Map();
    for(const [k,y] of nt92Plan(state.year)){
      const E=state.nt92?.e?.[k+y],teams=E?E.teams:nt92Teams(k,y).G.flat(),fm=E??nt92Fmt(k,y,teams.length),d0=nt92Start(k,y),last=d0+Math.max(...fm.sd)*NT92_D;
      for(const c of teams){if(c===NT92_MHC)continue;const l=days.get(c)??[];for(let t=d0-NT92_D;t<=last;t+=NT92_D)l.push(t);days.set(c,l);}
    }
    state.groups.forEach((g,gi)=>{let d=0;try{d=division(gi);}catch{}if(d!==1||!g?.length)return;const l=days.get(countries[clubs[g[0]]?.country]);if(l)for(const id of g)m.set(id,l);});
  }
  NT92P.m=m;return m;
}
let NT92OFF=false;
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  try{if(!NT92OFF&&team!=null&&state){const l=nt92Pause().get(team);if(l)return new Set([...s,...l]);}}catch(e){console.error(e);}
  return s;
})(ld53TeamDays);
// jornadas que calham na pausa: uma depois da outra, com 3 dias de intervalo, a seguir à pausa (antes iam todas para o mesmo dia)
ld52Game=(prev=>function(game,year=state.year){
  const t=prev(game,year);
  try{
    if(t==null||year!==state?.year||game?.home==null||game.away==null||!nt92On(state))return t;
    const P=nt92Pause(),ph=P.get(game.home),pa=P.get(game.away);if(!ph&&!pa)return t;
    NT92OFF=true;let t0;try{t0=prev(game,year);}finally{NT92OFF=false;}
    const S=new Set([...(ph??[]),...(pa??[])]);if(t0==null||!S.has(t0))return t;
    let a=t0,b=t0;while(S.has(a-NT92_D))a-=NT92_D;while(S.has(b+NT92_D))b+=NT92_D;
    const g=membership(state.groups,game.home),i=g<0?0:ld52Dates(g,year).filter(d=>d>=a&&d<t0).length;
    const h=ld53TeamDays(game.home),w=ld53TeamDays(game.away),lh=ld52Busy(game.home,year),la=ld52Busy(game.away,year),ch=[];
    for(let x=b+NT92_D;x<=b+60*NT92_D;x+=NT92_D){
      if(h.has(x)||w.has(x)||lh.has(x)||la.has(x)||ch.length&&x-ch.at(-1)<3*NT92_D)continue;
      ch.push(x);if(ch.length>i)return x;
    }
  }catch(e){console.error(e);}
  return t;
})(ld52Game);
// ---- página da seleção: provas antigas e novas juntas ----
function nt92Old(y,idx,t,date){
  return {y,t0:Date.UTC(y,1,1),k:'old'+idx,cname:internationalLabels[idx],lab:internationalLabels[idx]+' '+y+'/'+String(y+1).slice(-2),teams:nationalFormats[idx].flat(),ro:t.rosters,ch:t.champion,done:t.round>=nationalRounds,
    games:t.games.map(g=>({h:g.home,a:g.away,A:g.a,B:g.b,w:g.winner,pen:g.penalties,ph:internationalStages[g.round]??'',lv:g.round<3?0:g.round,d:date(g.round),sc:g.sc91})),
    pos:null};
}
function nt92TT(E){
  const lv={g:0,sf58:2,p7:2,p5:2,qf:3,sf:4,p3:4,f:5};
  return {y:E.y,t0:E.d0,k:E.k,cname:NT92_C[E.k].n,lab:NT92_C[E.k].n+' '+E.y,teams:E.teams,ro:E.ro,ch:E.ch,done:!!E.ch,E,
    games:E.fx.filter(f=>f.A!=null).map(f=>({h:f.h,a:f.a,A:f.A,B:f.B,w:f.w,pen:f.pen,et:f.et,ph:f.ph==='g'?(E.G.length>1?'Grupo '+'AB'[f.gi]:'Fase de grupos'):NT92_PH[f.ph],lv:lv[f.ph],d:calendarFormat.format(f.d),sc:f.sc})),
    pos:c=>E.ord?E.ord.indexOf(c)+1:0};
}
function nt91Tours(){
  const out=[];
  for(const [y,t] of Object.entries(state.nationalBreaks??{}))if(t){const Y=Number(y);out.push(nt92Old(Y,activeNationalIndex(Y),t,r=>nationalRoundDate(Y,r)));}
  for(const [y,ed] of Object.entries(state.internationalCalendar??{}))(ed??[]).forEach((t,idx)=>{if(t&&t.games?.length){const Y=Number(y);out.push(nt92Old(Y,idx,t,r=>{try{return roundDate(internationalDates[r],Y);}catch{return '';}}));}});
  for(const E of Object.values(state.nt92?.e??{}))out.push(nt92TT(E));
  return out.sort((a,b)=>a.t0-b.t0);
}
function nt92Stage(T,c){
  if(!T.teams.includes(c))return null;
  if(T.ch===c)return 'Campeão';
  if(T.pos&&T.done){const p=T.pos(c);return p?p+'.º lugar':'—';}
  const G=T.games.filter(g=>g.h===c||g.a===c);
  if(!T.done)return G.length?'Em curso':'Por jogar';
  const lv=Math.max(-1,...G.map(g=>g.lv));
  return lv>=5?'Finalista':lv===4?'Meias-finais':lv===3?'Quartos de final':lv>=0?'Fase de grupos':'—';
}
function nt91Games(c){
  const out=[];
  for(const T of nt91Tours())for(const g of T.games)if(g.h===c||g.a===c){
    const me=g.h===c?g.A:g.B,op=g.h===c?g.B:g.A,r=g.w===c?'v':g.w&&g.w!==c?'d':me>op?'v':me<op?'d':'e';
    out.push({T,g,date:g.d,r,me,op,opp:g.h===c?g.a:g.h});
  }
  return out;
}
function nt91Titles(c){return nt91Tours().filter(T=>T.ch===c);}
function nt91Squad(c){
  const T=nt91Tours().filter(T=>T.ro?.[c]).at(-1);
  if(T)return {ro:T.ro[c],title:'Convocatória · '+T.lab};
  return {ro:nt91Pick(c).sel,title:'Lista do selecionador'};
}
function nt91GameRow(G,c,compact){
  const cnt=new Map();for(const x of (G.g.sc??[]).filter(x=>x[0]===c))cnt.set(x[2],(cnt.get(x[2])??0)+1);
  const scorers=[...cnt].map(([n,k])=>esc(n)+(k>1?' ('+k+')':'')).join(', ');
  return '<tr><td>'+esc(G.date)+'</td>'+(compact?'':'<td>'+esc(G.T.cname)+'</td>')+'<td>'+esc(G.g.ph)+'</td>'+
    '<td>'+esc(G.g.h)+' <b>'+G.g.A+'–'+G.g.B+'</b> '+esc(G.g.a)+(G.g.pen?' <small>(g.p.)</small>':G.g.et?' <small>(a.p.)</small>':'')+'</td>'+
    '<td class="c"><i class="nt91-r '+G.r+'">'+G.r.toUpperCase()+'</i></td>'+(compact?'':'<td>'+(scorers||'<span class="muted">—</span>')+'</td>')+'</tr>';
}
function nt91Next(c){
  if(!nt92On(state)){
    const cur=state.nationalBreaks?.[state.year];
    if(state.year>=state.nationalWindowsFrom&&!(cur&&cur.round>=nationalRounds)){const idx=activeNationalIndex(state.year);
      if(nationalFormats[idx].flat().includes(c))return {lab:internationalLabels[idx]+' '+state.year+'/'+String(state.year+1).slice(-2),G:nationalFormats[idx],st:cur?'Em curso':'Começa a '+nationalRoundDate(state.year,0)};}
  }
  if(!Number.isInteger(state.nt92s))return null;
  for(const S of [state.year,state.year+1]){
    if(S<state.nt92s)continue;
    for(const [k,y] of nt92Plan(S)){
      const E=state.nt92?.e?.[k+y];if(E?.ch)continue;
      const G=E?E.G:nt92Teams(k,y).G;if(!G.flat().includes(c))continue;
      return {lab:NT92_C[k].n+' '+y,G,st:E?'Em curso · '+E.venue:'Começa a '+calendarFormat.format(nt92Start(k,y))};
    }
  }
  return null;
}
function nt91Expect(N,c){
  const ranked=nt92By(N.G.flat()),pos=ranked.indexOf(c)+1;
  return pos===1?'ganhar o '+N.lab:pos===2?'chegar à final':pos<=4?'chegar às meias-finais':'fazer um bom torneio e defender a honra do país';
}
function nt91Page(c){
  const pick=nt91Pick(c),games=nt91Games(c),titles=nt91Titles(c),tally={v:0,e:0,d:0};
  for(const G of games)tally[G.r]++;
  const tile=(v,l,k='')=>'<div class="fx-tile'+(k?' '+k:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const nav='<div class="pp-nav"><button data-nt91="back">← Seleções</button>'+NT91_SUBS.map(([k,v])=>'<button data-nt91-sub="'+k+'"'+(NT91.sub===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero nt91-hero" style="--h:#2a4a6a"><div class="fx-hero-id"><span class="nt91-flag">'+flagIcon(c)+'</span><div><span class="fx-kicker">Seleções · '+esc(NT91_CONT[c]??'Mundo')+'</span>'+
    '<h2>Seleção '+esc(nt91De(c))+'</h2><p class="nt91-coach">Selecionador: <b>'+esc(nt91Coach(c))+'</b></p></div></div>'+
    '<div class="fx-tiles">'+tile(games.length,'Jogos')+tile(tally.v,'Vitórias','v')+tile(tally.e,'Empates')+tile(tally.d,'Derrotas','d')+tile(titles.length,'Títulos')+'</div></section>';
  const tours=nt91Tours();
  if(!pick.ok&&!tours.some(T=>T.ro?.[c])){
    const {real}=nt91Pool(c);
    return '<div class="fx-page nt91">'+nav+hero+'<section class="fx-month"><header><span>Seleção por formar</span></header><p class="fx-empty">Ainda não há jogadores suficientes '+esc(nt91De(c))+' no jogo para formar uma seleção (são precisos 2 guarda-redes e 8 jogadores de campo).</p></section>'+
      '<section class="fx-month"><header><span>Jogadores '+esc(nt91De(c))+'</span><small>'+real.length+'</small></header>'+nt91Rows(real)+'</section></div>';
  }
  const sub=NT91.sub;let body='';
  if(sub==='geral'){
    const N=nt91Next(c),sq=nt91Squad(c);
    let next='<p class="fx-empty">Esta seleção não tem provas marcadas nas próximas épocas.</p>';
    if(N){
      const gi=N.G.findIndex(g=>g.includes(c)),mates=N.G[gi].filter(x=>x!==c);
      next='<p><b>'+esc(N.lab)+'</b> · '+esc(N.st)+'</p><p>'+(N.G.length>1?'Grupo '+'AB'[gi]+' com ':'Com ')+mates.map(x=>esc(x)).join(', ')+'.</p>'+
        '<p class="muted">A federação espera: <b>'+esc(nt91Expect(N,c))+'</b>.</p>';
    }
    const by=new Map();for(const T of titles){const l=by.get(T.cname)??[];l.push(T.y);by.set(T.cname,l);}
    const pal=[...by].map(([n,l])=>'<p><b>'+esc(n)+'</b> · '+l.length+' ('+l.join(', ')+')</p>').join('');
    body='<div class="nt91-cols"><div>'+
      '<section class="fx-month"><header><span>Próxima prova</span></header>'+next+'</section>'+
      '<section class="fx-month"><header><span>Últimos jogos</span></header>'+nt91GamesTable(games.slice(-5).reverse(),c,true)+'</section>'+
      '<section class="fx-month"><header><span>Palmarés</span><small>na carreira</small></header>'+(pal||'<p class="fx-empty">Ainda sem títulos na carreira.</p>')+'</section>'+
      '</div><div><section class="fx-month"><header><span>'+esc(sq.title)+'</span><small>'+sq.ro.length+' jogadores</small></header>'+nt91Rows(sq.ro,{short:true})+'</section></div></div>';
  }else if(sub==='conv'){
    const sq=nt91Squad(c);
    body='<section class="fx-month"><header><span>'+esc(sq.title)+'</span><small>Escolhida pelo selecionador '+esc(nt91Coach(c))+'</small></header>'+nt91Rows(sq.ro)+'</section>'+
      (sq.title!=='Lista do selecionador'?'<section class="fx-month"><header><span>Lista do selecionador hoje</span><small>quem seria chamado agora</small></header>'+nt91Rows(pick.sel)+'</section>':'')+
      '<section class="fx-month"><header><span>Em observação</span><small>os seguintes da lista</small></header>'+nt91Rows(pick.obs)+'</section>';
  }else if(sub==='jogos'){
    body='<section class="fx-month"><header><span>Jogos e resultados</span><small>'+tally.v+'V · '+tally.e+'E · '+tally.d+'D</small></header>'+nt91GamesTable([...games].reverse(),c)+'</section>';
  }else if(sub==='comp'){
    const keys=[...NT92_K.filter(k=>NT92_EL[k](c)||tours.some(T=>T.k===k&&T.teams.includes(c))),...new Set(tours.filter(T=>T.k.startsWith('old')&&T.teams.includes(c)).map(T=>T.k))];
    const rows=keys.map(k=>{
      const Ts=tours.filter(T=>T.k===k&&T.teams.includes(c)),name=NT92_C[k]?.n??Ts[0]?.cname??k,st=Ts.map(T=>nt92Stage(T,c)).filter(Boolean);
      const real=(NT92_H[k]??[]).map(x=>x.split('|')).filter(x=>x[2]===c).length;
      const rank=s=>s==='Campeão'?1:s==='Finalista'?2:/^\d+\.º/.test(s)?parseInt(s):s==='Meias-finais'?3.5:s==='Quartos de final'?5:s==='Fase de grupos'?9:99;
      const best=st.filter(s=>rank(s)<99).sort((a,b)=>rank(a)-rank(b))[0];
      return '<tr><td><b>'+esc(name)+'</b></td><td class="c">'+Ts.length+'</td><td class="c">'+st.filter(x=>x==='Campeão').length+'</td><td class="c">'+real+'</td><td>'+(best??'—')+'</td></tr>';
    }).join('');
    body='<section class="fx-month"><header><span>Competições</span><small>na carreira e títulos antes do jogo</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Prova</th><th class="c">Edições</th><th class="c">Títulos</th><th class="c">Antes do jogo</th><th>Melhor resultado</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
  }else if(sub==='rec'){
    const ps=state.players.filter(p=>p.nationality===c&&p.nt91?.c);
    const top=(k,lab)=>{const l=[...ps].filter(p=>p.nt91[k]>0).sort((a,b)=>b.nt91[k]-a.nt91[k]||b.nt91.c-a.nt91.c).slice(0,10);
      return '<section class="fx-month"><header><span>'+lab+'</span></header>'+(l.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>#</th><th>Jogador</th><th>Clube</th><th class="c">Jogos</th><th class="c">Golos</th><th>Estreia</th></tr></thead><tbody>'+
        l.map((p,i)=>'<tr><td>'+(i+1)+'</td><td>'+playerLink(p)+(p.retired?' <small class="muted">(retirado)</small>':'')+'</td><td>'+nt91Club(p)+'</td><td class="c">'+p.nt91.c+'</td><td class="c">'+p.nt91.g+'</td><td>'+(p.nt91.d&&(p.nt91.d[2]??99)<=23?p.nt91.d[0]+' · '+esc(p.nt91.d[1]):'—')+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">Ainda sem jogos na carreira.</p>')+'</section>';};
    body='<div class="nt91-cols">'+top('c','Mais internacionalizações')+top('g','Melhores marcadores')+'</div>';
  }else{
    const Ts=tours.filter(T=>T.teams.includes(c)&&T.games.length);
    body='<section class="fx-month"><header><span>Histórico</span></header>'+(Ts.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Prova</th><th>Classificação</th><th class="c">J</th><th class="c">V</th><th class="c">E</th><th class="c">D</th><th class="c">Golos</th></tr></thead><tbody>'+
      [...Ts].reverse().map(T=>{const G=games.filter(G=>G.T===T),k={v:0,e:0,d:0};let gf=0,ga=0;for(const x of G){k[x.r]++;gf+=x.me;ga+=x.op;}
        return '<tr><td>'+esc(T.lab)+'</td><td>'+(nt92Stage(T,c)??'—')+'</td><td class="c">'+G.length+'</td><td class="c">'+k.v+'</td><td class="c">'+k.e+'</td><td class="c">'+k.d+'</td><td class="c">'+gf+'–'+ga+'</td></tr>';}).join('')+'</tbody></table></div>':'<p class="fx-empty">Ainda sem provas jogadas na carreira.</p>')+'</section>';
  }
  return '<div class="fx-page nt91">'+nav+hero+body+'</div>';
}
// ---- menu Seleções: competições ----
function nt92Tm(c){return c===NT92_MHC?crestBadge(NT92_MHCID,14)+' <button class="plink" data-act="club" data-id="'+NT92_MHCID+'">Montreux HC</button>':flagIcon(c)+' '+esc(c);}
function nt92Hc(c){return FLAG_DEF[c]?nt92Tm(c):esc(c);}
function nt92Years(k){
  const ys=new Set(Object.values(state.nt92?.e??{}).filter(E=>E.k===k).map(E=>E.y));
  if(Number.isInteger(state.nt92s))for(const S of [state.year,state.year+1])if(S>=state.nt92s)for(const [kk,y] of nt92Plan(S))if(kk===k)ys.add(y);
  return [...ys].sort((a,b)=>b-a);
}
function nt92DefK(){
  if(Number.isInteger(state.nt92s))for(const S of [state.year,state.year+1])for(const [k,y] of nt92Plan(S))if(!state.nt92?.e?.[k+y]?.ch)return k;
  return 'wm';
}
function nt92GroupTable(E,gi){
  const rows=nt92Tab(E,gi),q=E.f==='g2q'?4:E.f==='g2s'?2:4;
  return '<section class="fx-month"><header><span>'+(E.G.length>1?'Grupo '+'AB'[gi]:'Classificação')+'</span><small>'+(E.f==='g2q'?'todos passam aos quartos':'os '+q+' primeiros às meias-finais')+'</small></header>'+
    '<div class="scroll"><table class="fx-table nt92-t"><thead><tr><th>#</th><th>Seleção</th><th class="c">J</th><th class="c">V</th><th class="c">E</th><th class="c">D</th><th class="c">Golos</th><th class="c">Pts</th></tr></thead><tbody>'+
    rows.map((r,i)=>'<tr><td class="'+(i<q?'q':'')+'">'+(i+1)+'</td><td>'+nt92Tm(r.c)+'</td><td class="c">'+r.j+'</td><td class="c">'+r.v+'</td><td class="c">'+r.e+'</td><td class="c">'+r.d+'</td><td class="c">'+r.gf+'–'+r.ga+'</td><td class="c"><b>'+r.p+'</b></td></tr>').join('')+
    '</tbody></table></div></section>';
}
function nt92Games(list){
  return '<div class="scroll"><table class="fx-table"><tbody>'+list.map(f=>'<tr><td class="muted">'+nt92Fd(f.d)+'</td><td'+(f.w===f.h?' class="nt92-w"':'')+'>'+nt92Tm(f.h)+'</td><td class="nt92-sc">'+(f.A==null?'–':nt92Sc(f))+'</td><td'+(f.w===f.a?' class="nt92-w"':'')+'>'+nt92Tm(f.a)+'</td></tr>').join('')+'</tbody></table></div>';
}
function nt92View(){
  const k=NT92V.k&&NT92_C[NT92V.k]?NT92V.k:nt92DefK(),ys=nt92Years(k);
  const y=ys.includes(NT92V.y)?NT92V.y:(ys.find(y=>state.nt92?.e?.[k+y]&&!state.nt92.e[k+y].ch)??ys.find(y=>!state.nt92?.e?.[k+y])??ys[0]);
  const nav='<div class="pp-nav nt92-nav">'+NT92_K.map(x=>'<button data-nt92k="'+x+'"'+(x===k?' class="on" aria-pressed="true"':'')+'>'+NT92_C[x].s+'</button>').join('')+'</div>'+
    (ys.length>1?'<div class="pp-nav nt92-nav">'+ys.map(v=>'<button data-nt92y="'+v+'"'+(v===y?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>':'');
  const E=y!=null?state.nt92?.e?.[k+y]:null;let body='';
  if(E){
    const steps=['qf','sf','sf58','p7','p5','p3','f'].filter(ph=>E.fx.some(f=>f.ph===ph));
    body='<section class="fx-month"><header><span>'+esc(NT92_C[k].n+' '+y)+'</span><small>'+esc(E.venue)+' · '+nt92Fd(E.d0)+' a '+calendarFormat.format(nt92Last(E))+'</small></header>'+
      (E.ch?'<p>Campeão: <b>'+nt92Tm(E.ch)+'</b></p>':'<p class="muted">Convocatórias de 12 jogadores (3 guarda-redes), 10 na ficha de cada jogo. Os convocados falham os jogos do clube e as 1.ªs divisões dos países que jogam param nestes dias.</p>')+'</section>'+
      '<div class="nt92-grid">'+E.G.map((_,gi)=>nt92GroupTable(E,gi)+'<section class="fx-month"><header><span>Jogos · '+(E.G.length>1?'Grupo '+'AB'[gi]:'Fase de grupos')+'</span></header>'+nt92Games(E.fx.filter(f=>f.ph==='g'&&f.gi===gi))+'</section>').join('')+'</div>'+
      (steps.length?'<div class="nt92-grid">'+steps.map(ph=>'<section class="fx-month"><header><span>'+NT92_PH[ph]+'</span></header>'+nt92Games(E.fx.filter(f=>f.ph===ph))+'</section>').join('')+'</div>':'')+
      (E.ord?'<section class="fx-month"><header><span>Classificação final</span></header><div class="scroll"><table class="fx-table nt92-fin"><tbody>'+E.ord.map((c,i)=>'<tr><td>'+(i+1)+'.º</td><td>'+nt92Tm(c)+'</td></tr>').join('')+'</tbody></table></div></section>':'');
  }else if(y!=null){
    const T=nt92Teams(k,y),teams=T.G.flat(),fm=nt92Fmt(k,y,teams.length),d0=nt92Start(k,y);
    body='<section class="fx-month"><header><span>'+esc(NT92_C[k].n+' '+y)+'</span><small>Por jogar · '+nt92Fd(d0)+' a '+calendarFormat.format(d0+Math.max(...fm.sd)*NT92_D)+(T.venue?' · '+esc(T.venue):' · sede sorteada entre os participantes')+'</small></header>'+
      '<p class="muted">As convocatórias saem 12 dias antes. '+(k==='wm'||k==='ic'?'Apurados pelo Europeu, Pan-Americano e Africano do ano anterior.':'')+'</p></section>'+
      '<div class="nt92-grid">'+T.G.map((g,gi)=>'<section class="fx-month"><header><span>'+(T.G.length>1?'Grupo '+'AB'[gi]:'Participantes')+'</span></header><div class="scroll"><table class="fx-table"><tbody>'+g.map(c=>'<tr><td>'+nt92Tm(c)+'</td></tr>').join('')+'</tbody></table></div></section>').join('')+'</div>';
  }
  const car=Object.values(state.nt92?.e??{}).filter(E=>E.k===k&&E.ch).sort((a,b)=>b.y-a.y);
  const H=(NT92_H[k]??[]).map(x=>x.split('|')).reverse();
  const tit=new Map();for(const x of H)tit.set(x[2],(tit.get(x[2])??0)+1);for(const E of car)tit.set(E.ch,(tit.get(E.ch)??0)+1);
  const hist='<div class="nt92-grid"><section class="fx-month"><header><span>Vencedores</span><small>na carreira e antes do jogo</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Ano</th><th>Sede</th><th>Campeão</th><th>2.º</th><th>3.º</th></tr></thead><tbody>'+
    car.map(E=>'<tr><td><b>'+E.y+'</b></td><td>'+esc(E.venue)+'</td><td>'+nt92Tm(E.ord[0])+'</td><td>'+nt92Tm(E.ord[1])+'</td><td>'+nt92Tm(E.ord[2])+'</td></tr>').join('')+
    H.map(x=>'<tr><td>'+x[0]+'</td><td>'+esc(x[1])+'</td><td>'+nt92Hc(x[2])+'</td><td>'+nt92Hc(x[3])+'</td><td>'+nt92Hc(x[4])+'</td></tr>').join('')+
    (car.length||H.length?'':'<tr><td colspan="5" class="muted">Sem edições.</td></tr>')+'</tbody></table></div></section>'+
    '<section class="fx-month"><header><span>Títulos</span></header><div class="scroll"><table class="fx-table"><tbody>'+[...tit].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).map(([c,n])=>'<tr><td>'+(FLAG_DEF[c]?nt92Tm(c):esc(c))+'</td><td class="c"><b>'+n+'</b></td></tr>').join('')+'</tbody></table></div></section></div>';
  return '<div class="nt92">'+nav+body+hist+'</div>';
}
international=(prev=>function(){
  if(NT91.c&&FLAG_DEF[NT91.c])return prev();
  if(!Number.isInteger(state.nt92s))return prev();
  const old=Object.keys(state.nationalBreaks??{}).length>0;
  return nt91Grid()+nt92View()+(old?prev().replace(nt91Grid(),''):'');
})(international);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-nt92k],[data-nt92y]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.nt92k){NT92V.k=t.dataset.nt92k;NT92V.y=null;}else NT92V.y=Number(t.dataset.nt92y);
  render();
},true);
"""
once("s.sw74mig!==undefined||(i>=playerCount", "s.sw74mig!==undefined||s.nt92mig!==undefined||(i>=playerCount", "validate-mig")
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = """
/* V5.92 · competições das seleções */
.nt92-nav{margin-bottom:8px}
.nt92-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:12px;align-items:start}
.nt92-t td.q{color:#6fd08c;font-weight:700}
.nt92-sc{white-space:nowrap;font-weight:700;text-align:center}
.nt92-w{font-weight:700}
.nt92-fin{width:auto;min-width:260px}
.nt92-fin td:first-child{width:3.5em;color:#ffd56e;font-weight:700}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("V5.92 aplicado: competições reais das seleções")
