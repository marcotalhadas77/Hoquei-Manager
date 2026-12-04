"""V5.43 · Notícias com frases variadas (pedido do utilizador: «está tudo muito repetitivo»).
Cada notícia é escrita como sempre e, logo a seguir, a frase é trocada por uma de 3 ou 4 maneiras de dizer o mesmo
(a original continua a ser uma delas). A escolha fica gravada na notícia (não muda ao redesenhar).
Grupos: transferências oficiais, empréstimos e reforços; lesões e regressos; castigos; Equipa da jornada e Jogador do
mês; relatórios do treino e do olheiro; mercado (fecho, corridas) e patrocínios; adeptos e direção; desfechos das
transferências da V5.41 (certo no…, rejeitou…, vai pensar…, aceita…, recusa…). Corrige também o artigo dos clubes
femininos nestas notícias («a AD Valongo», «pela Académica»). Sem piadas."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# o valor total da transferência continua a ser corrigido mesmo com a frase trocada
once("const n=[...(state.dailyNews??[])].reverse().find(x=>typeof x.text==='string'&&x.text.startsWith('Oficial: '+p.name));if(n)n.text=n.text.split(cash(shown)).join(cash(total));",
     "const n=[...(state.dailyNews??[])].reverse().find(x=>typeof x.text==='string'&&(x.text0??x.text).startsWith('Oficial: '+p.name));if(n){n.text=n.text.split(cash(shown)).join(cash(total));if(n.text0)n.text0=n.text0.split(cash(shown)).join(cash(total));}",
     "fixDealFee-text0")

JS = r"""
// ===== V5.43 · Notícias com frases variadas =====
function v43A(nm){const id=nb40Team(nm);return id!=null?of41Art(id):'o '+nm;}
function v43Ao(nm){const id=nb40Team(nm);return id!=null?of41Ao(id):'ao '+nm;}
function v43Cap(s){return of41Cap(s);}
function v43Pl(k,one,many){return k===1?'1 '+one:k+' '+many;}
const V43_TEXT=[
  // transferência entre clubes
  [/^Oficial: (.+?) troca o (.+?) pelo (.+?) por (.+?)\.$/,(m)=>{const [,P,A,B,F]=m,a=v43A(A),b=v43A(B);return [
    'Oficial: '+P+' troca '+a+' pel'+b+' por '+F+'.',
    P+' é o novo reforço d'+b+', que paga '+F+' pelo jogador.',
    'Negócio fechado: '+P+' deixa '+a+' e assina pel'+b+' a troco de '+F+'.',
    v43Cap(b)+' contrata '+P+' '+v43Ao(A)+' por '+F+'.',
    P+' despede-se d'+a+' e segue para '+b+' num negócio de '+F+'.'];}],
  // reforço do teu clube
  [/^Oficial: (.+?) é reforço do (.+?)( por .+?)? · (contrato de .+)$/,(m)=>{const [,P,C,F,R]=m,c=v43A(C),f=F??'';return [
    'Oficial: '+P+' é reforço d'+c+f+' · '+R,
    P+' assina pel'+c+f+' · '+R,
    'Reforço confirmado: '+P+' chega '+v43Ao(C)+f+' · '+R,
    P+' é o novo jogador d'+c+f+' · '+R];}],
  // empréstimo de um jogador teu
  [/^Oficial: (.+?) vai emprestado ao (.+?) até ao fim da época \((\d+)% do salário pago por eles\)\.$/,(m)=>{const [,P,B,S]=m,b=v43A(B);return [
    'Oficial: '+P+' vai emprestado '+v43Ao(B)+' até ao fim da época ('+S+'% do salário pago por eles).',
    'Empréstimo confirmado: '+P+' joga n'+b+' até ao fim da época, com '+S+'% do salário pago por eles.',
    v43Cap(b)+' recebe '+P+' por empréstimo até ao fim da época e paga '+S+'% do salário.'];}],
  // lesões
  [/^(?:Boletim clínico: |Baixa no .+?: )(.+?) está lesionado\. Regresso previsto a (.+?)\.$/,(m,n)=>{const [o,P,D]=m,T=of41Art(n.team);return [
    n.mine?o:'Baixa n'+T+': '+P+' está lesionado. Regresso previsto a '+D+'.',
    P+' lesionou-se e vai desfalcar '+T+' até '+D+'.',
    'Contrariedade: '+P+' fica de fora por lesão e desfalca '+T+' até '+D+'.',
    'O departamento médico d'+T+' confirma a lesão de '+P+'. Regresso previsto a '+D+'.'];}],
  // regresso de lesão
  [/^(.+?) recebeu alta clínica e volta a treinar com o grupo\. Vai precisar de tempo para recuperar o ritmo\.$/,(m)=>{const [o,P]=m;return [o,
    P+' está recuperado da lesão e já treina com os colegas. O ritmo de jogo vai demorar a voltar.',
    'Boa notícia: '+P+' voltou aos treinos depois da lesão. Ainda precisa de tempo para estar a cem por cento.',
    P+' já trabalha com o grupo depois da lesão. A equipa técnica vai dar-lhe minutos aos poucos.'];}],
  // castigos
  [/^(.+?) foi castigado com (\d+) (jogos?) de suspensão (?:\(expulso em (.+?)\)|em (.+?))\. (Cumpre [\s\S]+)$/,(m)=>{const [o,P,N,J,L1,L2,R]=m,L=L1??L2;return [o,
    P+' vai cumprir '+N+' '+J+' de castigo depois da expulsão em '+L+'. '+R,
    'Suspensão para '+P+': '+N+' '+J+' de castigo em '+L+'. '+R,
    'O conselho de disciplina castigou '+P+' com '+N+' '+J+' de suspensão em '+L+'. '+R];}],
  // Equipa da jornada
  [/^Equipa da jornada( \d+)? — (.+?): (.+?)\. Melhor da jornada: (.+?)\.([\s\S]*)$/,(m)=>{const [o,r0,L,X,B,T]=m,r=r0??'';return [o,
    'Os melhores da jornada'+r+' — '+L+': '+X+'. '+B+' foi o mais destacado.'+T,
    'Equipa ideal da jornada'+r+' — '+L+': '+X+'. Destaque para '+B+'.'+T,
    'Os escolhidos da jornada'+r+' — '+L+': '+X+'. O melhor foi '+B+'.'+T];}],
  // Jogador do mês
  [/^Jogador do mês de (\S+) — (.+?): (.+?) \(([^()]+)\), média de (\S+) em (\d+) jogos\.$/,(m)=>{const [o,M,L,P,C,X,J]=m;return [o,
    P+' ('+C+') é o jogador do mês de '+M+' — '+L+': média de '+X+' em '+J+' jogos.',
    v43Cap(M)+' teve um nome: '+P+' ('+C+'), eleito o melhor do mês — '+L+'. Média de '+X+' em '+J+' jogos.',
    'Prémio de jogador do mês de '+M+' — '+L+' para '+P+' ('+C+'): média de '+X+' em '+J+' jogos.'];}],
  // relatório do treino
  [/^Relatório do treino de (\S+)( \(adjunto [^)]*\))?: (\d+) jogador(?:es)? (?:evoluiu|evoluíram) e (\d+) (?:perdeu|perderam) qualidade\.([\s\S]*)$/,(m,n)=>{
    const [o,M,A0,U0,D0,T]=m,A=A0??'',U=Number(U0),D=Number(D0);
    const b1=v43Pl(U,'jogador evoluiu','jogadores evoluíram')+' e '+(D===1?'1 perdeu':D+' perderam')+' qualidade.';
    const b2=(U===0?'nenhum jogador subiu de rendimento':v43Pl(U,'jogador subiu de rendimento','jogadores subiram de rendimento'))+' e '+(D===0?'nenhum baixou':D===1?'1 baixou':D+' baixaram')+'.';
    const h=['Relatório do treino de '+M,'Balanço do treino de '+M,'O mês de treino em revista — '+M],k=r40Seed(n);
    return [h[k%3]+A+': '+((k>>2)%2?b2:b1)+T];}],
  // relatório do olheiro
  [/^Relatório do olheiro sobre (.+?) \(([^()]+)\): ([\s\S]+?)\. Vê o perfil do jogador\.$/,(m)=>{const [o,P,C,R]=m;return [o,
    'O olheiro já viu '+P+' ('+C+') e entregou o relatório: '+R+'. Vê o perfil do jogador.',
    'Chegou o relatório sobre '+P+' ('+C+'): '+R+'. Vê o perfil do jogador.',
    P+' ('+C+') foi observado pelo olheiro: '+R+'. Vê o perfil do jogador.'];}],
  // mercado
  [/^Falta uma semana para o fecho do mercado \((.+?)\)\.$/,(m)=>{const [o,D]=m;return [o,
    'Contagem decrescente: o mercado de transferências fecha daqui a uma semana, a '+D+'.',
    'Última semana de mercado: as transferências fecham a '+D+'.',
    'O mercado de transferências entra na última semana e fecha a '+D+'.'];}],
  [/^Último dia do mercado! Os clubes fazem os negócios de última hora\.$/,(m)=>[m[0],
    'Últimas horas do mercado: os clubes tentam fechar os negócios que faltam.',
    'O mercado fecha hoje e os clubes correm para fechar os últimos negócios.',
    'Dia de fecho do mercado: é a última oportunidade para reforçar os plantéis.']],
  [/^Corrida por (.+?): (.+?) e (.+?) disputaram o jogador\. Ganhou o (.+?) \((.+?)\)\.$/,(m)=>{const [,P,A,B,W,F]=m,a=v43A(A),b=v43A(B);return [
    'Corrida por '+P+': '+A+' e '+B+' disputaram o jogador. Ganhou '+a+' ('+F+').',
    v43Cap(a)+' ganhou a corrida por '+P+' '+v43Ao(B)+' e pagou '+F+'.',
    P+' esteve a ser disputado pel'+a+' e pel'+b+'. Ficou n'+a+', por '+F+'.',
    'Disputa resolvida: '+P+' assina pel'+a+', que bateu a concorrência d'+b+' com '+F+'.'];}],
  // patrocínios
  [/^Patrocínio fechado: (.+?) fica com o patrocínio (da camisola|dos calções|de uma placa no pavilhão)\. ([\s\S]*)$/,(m)=>{const [o,C,W,R]=m;return [o,
    'Novo patrocinador: '+C+' fica com o patrocínio '+W+'. '+R,
    C+' junta-se ao clube e fica com o patrocínio '+W+'. '+R,
    'Acordo assinado com '+C+' para o patrocínio '+W+'. '+R];}],
  [/^(.+?) fecha o patrocínio (da camisola|dos calções) com (.+?): (.+?) por época, até (\S+?)\.$/,(m)=>{const [o,L,W,C,V,S]=m,a=v43A(L);return [o,
    C+' é o novo patrocinador '+W+' d'+a+': '+V+' por época, até '+S+'.',
    v43Cap(a)+' tem novo patrocinador '+(W==='da camisola'?'na camisola':'nos calções')+': '+C+', com '+V+' por época até '+S+'.'];}],
  // adeptos
  [/^Sondagem de um jornal: (\d+)% dos adeptos querem (.+?) no cinco inicial\.$/,(m)=>{const [o,X,P]=m;return [o,
    'Os adeptos pedem '+P+' a titular, com '+X+'% dos votos numa sondagem de um jornal.',
    X+'% dos adeptos querem ver '+P+' no cinco inicial, segundo uma sondagem de um jornal.',
    'Numa sondagem de um jornal, '+X+'% dos adeptos pedem '+P+' no cinco inicial.'];}],
  [/^Sondagem de um jornal depois da derrota com o (.+?) \(([^()]+)\): (\d+)% dos adeptos ainda confiam no treinador\.([\s\S]*)$/,(m)=>{const [,O,S,X,T]=m,a=v43A(O);return [
    'Sondagem de um jornal depois da derrota com '+a+' ('+S+'): '+X+'% dos adeptos ainda confiam no treinador.'+T,
    'Depois da derrota com '+a+' ('+S+'), '+X+'% dos adeptos ainda confiam no treinador, diz uma sondagem.'+T,
    'Sondagem de um jornal: '+X+'% dos adeptos continuam a confiar no treinador depois do '+S+' com '+a+'.'+T];}],
  [/^Protesto dos adeptos depois de três derrotas seguidas\. Espera-se menos público no próximo jogo em casa\.$/,(m)=>[m[0],
    'As bancadas mostram o descontentamento: são três derrotas seguidas. Espera-se menos público no próximo jogo em casa.',
    'Três derrotas seguidas e os adeptos protestam. O próximo jogo em casa deve ter menos público.',
    'Os adeptos contestam a equipa depois da terceira derrota seguida. Espera-se uma assistência mais fraca no próximo jogo em casa.']],
  [/^Festa nas bancadas: quatro vitórias seguidas\. Espera-se casa cheia no próximo jogo\.$/,(m)=>[m[0],
    'As bancadas fizeram a festa: são quatro vitórias seguidas. Espera-se casa cheia no próximo jogo.',
    'Quatro vitórias seguidas e os adeptos estão com a equipa. O próximo jogo deve ter casa cheia.',
    'Os adeptos celebram a quarta vitória seguida. Espera-se um pavilhão cheio no próximo jogo.']],
  // direção
  [/^Voto de confiança: a direção mantém-te no cargo, mas exige pelo menos 2 vitórias nos próximos 4 jogos oficiais\.$/,(m)=>[m[0],
    'A direção renova a confiança no treinador, mas exige pelo menos 2 vitórias nos próximos 4 jogos oficiais.',
    'Voto de confiança: continuas no cargo, desde que venças 2 dos próximos 4 jogos oficiais.',
    'A direção dá-te mais tempo, mas quer pelo menos 2 vitórias nos próximos 4 jogos oficiais.']],
  [/^Último aviso da direção: se não venceres 2 dos próximos 3 jogos oficiais, serás despedido\.$/,(m)=>[m[0],
    'A direção deixa o último aviso: sem 2 vitórias nos próximos 3 jogos oficiais, serás despedido.',
    'Ultimato da direção: tens de vencer 2 dos próximos 3 jogos oficiais para continuar no cargo.',
    'A paciência da direção chegou ao fim: ou vences 2 dos próximos 3 jogos oficiais, ou serás despedido.']],
  [/^Objetivo cumprido: a direção volta a confiar em ti\.$/,(m)=>[m[0],
    'Os resultados apareceram e a direção volta a confiar em ti.',
    'Objetivo alcançado: a direção dá o caso por encerrado e volta a confiar no teu trabalho.',
    'A direção ficou satisfeita com a resposta da equipa e volta a confiar em ti.']]
];
// desfechos das transferências (V5.41): o título está em n.subj e também no início do texto
function v43Subj(n){
  const P=state.players[n.pid]?.name;if(!P||!n.subj)return null;
  const s=n.subj,t=n.team,me=state.team;
  if(s.startsWith(P+' certo n'))return Object.assign([s,P+' dá o sim '+of41Ao(t),'Acordo alcançado: '+P+' segue para '+of41Art(t),P+' vai mudar-se para '+of41Art(t)],{k:'a'});
  if(s.startsWith(P+' rejeitou a proposta d'))return Object.assign([s,P+' diz não '+of41Ao(t),P+' recusa mudar-se para '+of41Art(t),P+' não aceita a proposta d'+of41Art(t)],{k:'b'});
  if(s===P+' vai pensar na proposta')return Object.assign([s,P+' está a ponderar a proposta',P+' pediu tempo para decidir','A decisão está agora nas mãos de '+P],{k:'c'});
  if(s===P+' aceita e é reforço d'+of41Art(me))return Object.assign([s,P+' assina pel'+of41Art(me),P+' dá o sim e é reforço d'+of41Art(me),P+' é o novo jogador d'+of41Art(me)],{k:'d'});
  if(s===P+' recusa '+of41Art(me))return Object.assign([s,P+' diz não '+of41Ao(me),P+' não aceita a proposta d'+of41Art(me),P+' recusa o contrato d'+of41Art(me)],{k:'e'});
  return null;
}
// escolhe pela notícia, mas nunca a mesma frase da notícia anterior do mesmo tipo
function v43Pick(L,n,key){
  let i=r40Seed(n)%L.length;
  try{const M=state.v43L??(state.v43L={});if(L.length>1&&M[key]===i)i=(i+1)%L.length;M[key]=i;}catch{}
  return L[i];
}
function v43Apply(n){
  if(typeof n.text!=='string')return;
  if(n.subj){
    const L=v43Subj(n);if(!L)return;
    const ns=v43Pick(L,n,'s'+L.k);if(ns===n.subj)return;
    const old=r40Dot(n.subj);
    if(n.text.startsWith(old))n.text=r40Dot(ns)+n.text.slice(old.length);
    n.subj=ns;return;
  }
  for(let i=0;i<V43_TEXT.length;i++){
    const [rx,fn]=V43_TEXT[i],m=n.text.match(rx);if(!m)continue;
    const L=fn(m,n);if(!L||!L.length)return;
    const t=v43Pick(L,n,'t'+i);
    if(t&&t!==n.text){n.text0=n.text;n.text=t;}
    return;
  }
}
pushNews=(prev=>function(item){
  const n=prev(item);
  try{if(n&&typeof state!=='undefined'&&state&&n.id===state.newsSeq&&!n.v43){n.v43=1;v43Apply(n);}}catch(e){console.error(e);}
  return n;
})(pushNews);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v543-js")
OUT.write_text(html, encoding="utf-8")
