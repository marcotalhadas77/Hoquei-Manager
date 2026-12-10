"""V6.36 · Nomes dos jovens inventados de acordo com o país (pedido do utilizador «agora já», visto no teste da V6.35).
Antes: Argentina, Chile, Colômbia e México usavam os nomes de Espanha (com nomes catalães: Oriol, Nil, Puig…),
Brasil e Angola os de Portugal, Estados Unidos os de Inglaterra, e a Suíça só nomes alemães.
Agora cada país tem a sua lista (academyName embrulhado → a36Name): Espanha sem nomes catalães, a não ser nos clubes
da Catalunha e das Baleares (pela localização do pavilhão); Argentina, Chile, Colômbia, México, Brasil, Angola e EUA com
nomes próprios; Suíça francesa (oeste) com nomes franceses e Ticino com italianos. Vale para os jovens da formação,
os juniores Sub-19 e os nomes inventados que usam a mesma função (selecionadores, convocados de seleções sem jogadores).
Carreiras já começadas: os juniores Sub-19 inventados desses países recebem um nome novo uma vez (state.a36)."""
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
// ===== V6.36 · Nomes dos jovens de acordo com o país =====
const A36_POOLS={
  es:['Lucas Diego Pablo Mateo Daniel Hugo Martín Adrián Nico Bruno Álvaro Marcos Leo Samuel David Javier Sergio Raúl Iván Jorge Alejandro Gonzalo Carlos Unai Iker Aitor Íñigo Mario Manuel Rubén Héctor Óscar Izan Rodrigo Andrés',
      'García Martín Romero Ruiz Navarro Ortega Gil Molina Torres Ramos Serrano Vega Iglesias Moreno Fernández López Sánchez Pérez Gómez Díaz Muñoz Álvarez Jiménez Hernández Castro Rubio Ortiz Marín Sanz Núñez Domínguez Vázquez Ramírez Blanco Suárez Medina Cortés Garrido Rodríguez Varela Otero Rey Prieto Delgado Cabrera Herrero'],
  ca:['Marc Pol Arnau Jordi Oriol Biel Eric Nil Àlex Joel Gerard Roger Jan Martí Bernat Guillem Pau Albert Ferran Xavier Adrià Lluc Aleix Sergi Iker Hugo Lucas Èric Quim',
      'Garcia Martínez Puig Vila Soler Roca Ferrer Font Serra Vidal Pujol Bosch Casas Coll Sala Mas Prat Riera Camps Ribas Torres Rovira Esteve Costa Batlle Canals Pons Sabaté Oliveras Planas López Sánchez Fernández Pérez Ruiz Martí Grau'],
  ar:['Santiago Mateo Thiago Bautista Benjamín Valentín Joaquín Lautaro Tomás Agustín Facundo Franco Nicolás Matías Lucas Ignacio Juan_Cruz Gonzalo Ramiro Bruno Felipe Máximo Julián Emiliano Lisandro Gael Enzo Ciro Santino Federico',
      'González Rodríguez Fernández López Martínez Pérez Gómez Díaz Sánchez Romero Sosa Álvarez Torres Ruiz Ramírez Flores Acosta Benítez Medina Herrera Suárez Aguirre Giménez Gutiérrez Pereyra Molina Castro Ortiz Silva Ferreyra Godoy Coria Quiroga Videla Luna Morales Peralta Cabrera Cáceres Montaño Garcés'],
  cl:['Benjamín Vicente Agustín Martín Matías Tomás Joaquín Maximiliano Cristóbal Lucas Bastián Diego Felipe Ignacio Sebastián Gaspar Mateo Alonso Simón Nicolás Francisco Renato Fernando',
      'González Muñoz Rojas Díaz Pérez Soto Contreras Silva Martínez Sepúlveda Morales Rodríguez López Fuentes Hernández Torres Araya Flores Espinoza Valenzuela Castillo Tapia Reyes Gutiérrez Castro Pizarro Álvarez Vásquez Sánchez Fernández Ramírez Carrasco Gómez Cortés Herrera Núñez Jara Vergara Rivera Figueroa'],
  co:['Santiago Samuel Matías Sebastián Alejandro Nicolás Juan_José Juan_David Juan_Esteban Daniel Mateo Tomás Emmanuel Jerónimo Martín Andrés_Felipe David Simón Esteban Miguel_Ángel Jacobo Julián Thiago',
      'Rodríguez Gómez González Martínez García López Hernández Sánchez Ramírez Pérez Díaz Muñoz Rojas Moreno Jiménez Vargas Castro Gutiérrez Restrepo Cardona Ospina Giraldo Quintero Valencia Mosquera Arango Vélez Montoya Salazar Osorio Henao Zapata Ríos Mejía Agudelo Londoño Castaño Duque Cárdenas'],
  mx:['Santiago Mateo Sebastián Leonardo Emiliano Diego Iker Ángel Daniel Alejandro Miguel_Ángel José_Luis Matías Gael Rodrigo Fernando Emilio Andrés Carlos Luis Ricardo Jesús Eduardo',
      'Hernández García Martínez López González Pérez Rodríguez Sánchez Ramírez Cruz Flores Gómez Morales Vázquez Reyes Jiménez Torres Díaz Gutiérrez Ruiz Mendoza Aguilar Ortiz Moreno Castillo Romero Álvarez Méndez Chávez Rivera Juárez Ramos Domínguez Herrera Medina Castro Vargas Guzmán Velázquez Rojas Salazar'],
  br:['Gabriel Arthur Miguel Davi Heitor Bernardo Enzo Pedro Lucas Matheus Rafael Guilherme Gustavo Felipe Vinícius Caio Thiago Bruno Leonardo Eduardo João_Pedro Pedro_Henrique João_Vitor Luiz_Felipe Kauã Ryan Murilo Samuel Henrique Diego Igor',
      'Silva Santos Oliveira Souza Rodrigues Ferreira Alves Pereira Lima Gomes Costa Ribeiro Martins Carvalho Almeida Lopes Soares Fernandes Vieira Barbosa Rocha Dias Nascimento Andrade Moreira Nunes Marques Machado Mendes Freitas Cardoso Ramos Gonçalves Santana Teixeira Araújo Moraes Borges Campos Pinheiro'],
  ao:['Edson Hélder Wilson Nelson Adilson Kelson Valdemar Domingos Manuel António Paulo Mauro Joaquim Francisco Edvaldo Ivo Délcio Celso Erickson Stélvio Gelson Nilton Josué Cláudio Dário Osvaldo Afonso Teodoro Isaac Mateus',
      'da_Silva dos_Santos Fernandes Domingos Neto Sebastião Mateus Kiala Mbala Lukeny Cassoma Quiteque Chilala Kapinga Muhongo Kiluange Tchipa Mussungo Cristóvão Bento Manuel João Pedro Afonso Lopes Gaspar Miguel Paulo Dala Ngola Simão Jamba Sapalo Chissende'],
  us:['Liam Noah Oliver James Elijah William Henry Lucas Benjamin Mason Ethan Logan Jackson Aiden Carter Owen Tyler Ryan Dylan Caleb Nathan Austin Cole Hunter Wyatt',
      'Smith Johnson Williams Brown Jones Garcia Miller Davis Rodriguez Martinez Wilson Anderson Taylor Thomas Moore Jackson Martin Lee Thompson White Harris Clark Lewis Robinson Walker Young Allen King Wright Scott Hill Adams Nelson Baker Campbell Mitchell Carter Roberts Turner Phillips Parker Evans Collins']
};
const A36_DOUBLE={es:.55,ca:.55,cl:.55,co:.55,mx:.55,br:.4,ao:.3,ar:.15,us:0};
const A36_CTRY={1:'es',2:'ar',8:'cl',9:'br',10:'ao',11:'co',12:'mx',13:'us'};
function a36Locale(team){
  const c=clubs[team]?.country,l=(()=>{try{return travelLocations.get(owningClub(team))??travelLocations.get(team);}catch{return null;}})();
  if(c===1&&l&&(l.lat>40.5&&l.lng>.16||l.lat>38.6&&l.lat<40.2&&l.lng>1.1))return 'ca';
  if(c===5&&l){if(l.lat<46.4&&l.lng>8.4)return 'it';if(l.lng<7.15)return 'fr';}
  return A36_CTRY[c]??null;
}
function a36Name(loc,names){
  const P=A36_POOLS[loc],first=P[0].split(' ').map(x=>x.replaceAll('_',' ')),last=P[1].split(' ').map(x=>x.replaceAll('_',' '));
  const r=list=>list[Math.floor(Math.random()*list.length)],dbl=A36_DOUBLE[loc]??0;
  for(let i=0;i<300;i++){
    const f1=r(last),f2=r(last);
    const name=r(first)+' '+(Math.random()<dbl&&f1!==f2?f1+' '+f2:f1);
    if(!names.has(name))return name;
  }
  let n=2,name;do name=r(first)+' '+r(last)+' '+r(last)+' '+(n++);while(names.has(name));
  return name;
}
academyName=(prev=>function(team,names){
  try{
    const loc=a36Locale(team);
    if(loc==='fr'||loc==='it'){const base=academyNamePools[loc],extra=academyExtraPools[loc];
      const first=(base[0]+' '+extra[0]).split(' ').filter(Boolean),last=(base[1]+' '+extra[1]).split(' ').filter(Boolean).map(x=>x.replaceAll('_',' '));
      const r=list=>list[Math.floor(Math.random()*list.length)];
      for(let i=0;i<300;i++){const name=r(first)+' '+r(last);if(!names.has(name))return name;}}
    if(loc&&A36_POOLS[loc])return a36Name(loc,names);
  }catch(e){console.error(e);}
  return prev(team,names);
})(academyName);
// carreiras já começadas: os juniores Sub-19 inventados destes países recebem um nome do país, uma vez
function a36Fix(s){
  if(!s||s.a36||!Array.isArray(s.players)||!Array.isArray(s.groups))return;
  s.a36=1;
  const names=new Set(s.players.map(p=>p.name)),moved=new Map();
  for(const p of s.players){
    if(!p.u19||!p.academy||p.u19r||p.real||p.retired||!(p.team>=0)||!clubs[p.team])continue;
    const loc=a36Locale(p.team);if(!loc)continue;
    if(p.nationality&&p.nationality!==countries[clubs[owningClub(p.team)]?.country])continue;
    const name=academyName(p.team,names);
    names.add(name);p.name=name;moved.set(p.id,name);
  }
  for(const H of Object.values(s.u35?.h??{}))for(const x of H)for(const k of ['top','rev'])if(x[k]&&moved.has(x[k][0]))x[k][1]=moved.get(x[k][0]);
  for(const C of Object.values(s.u35?.c??{}))for(const k of ['top','rev'])if(C[k]&&moved.has(C[k][0]))C[k][1]=moved.get(C[k][0]);
}
validate=(prev=>function(s,...a){const r=prev.call(this,s,...a);try{a36Fix(r);}catch(e){console.error(e);}return r;})(validate);
newCareer=(prev=>function(...a){const s=prev(...a);try{if(s)s.a36=1;}catch(e){console.error(e);}return s;})(newCareer);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.36 · nomes dos jovens por país")
