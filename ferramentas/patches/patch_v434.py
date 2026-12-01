"""V4.34 · Jogadores em fim de carreira (31 anos ou mais) que jogam pouco aceitam mais vezes clubes mais pequenos
(os veteranos titulares continuam a preferir ficar):
- «clube mais pequeno» pesa muito menos;
- jogar pouco e estar no último ano de contrato pesam mais a favor;
- se o clube interessado precisa da posição dele, conta «Vão-lhe dar minutos e mais um contrato»;
- mudar de país continua a pesar contra."""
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
// ===== V4.34 · Interesse dos veteranos =====
ofInterest=function(o){
  const p=state.players[o.pid];if(!p)return {lvl:'maybe',s:0,label:'Admite sair',pro:[],con:[],why:[]};
  const why=[];let s=5;
  const add=(v,t)=>{s+=v;if(t)why.push([v,t]);};
  const age=p.age??25,diff=trRep(o.suitor)-trRep(state.team);
  const st=typeof stOf==='function'?stOf(p):'';
  const vet=age>=31&&!(st==='chave'||st==='titular'); // veterano que não joga regularmente
  if(diff>=2)add(Math.min(35,diff*2.5),'O '+club(o.suitor)+' é um clube maior');
  else if(diff<=-4)add(vet?Math.max(-12,diff*.6):Math.max(-30,diff*1.6),'O '+club(o.suitor)+' é um clube mais pequeno');
  if(diff>=2&&age<=23)add(6,'Quer dar o salto na carreira');
  const m=state.playerMood?.[p.id]??{};
  if(m.wantsOut)add(40,'Quer sair do clube');
  try{const h=hapOf(p);if(h.tone==='r')add(15,'Anda descontente no clube');else if(h.tone==='g')add(-8,'Está contente no clube');}catch{}
  if(st==='chave'||st==='titular')add(-8,'É titular aqui');
  else if(st==='suplente'||st==='dispensavel')add(vet?18:12,'Joga pouco aqui');
  if(p.tStatus==='lista'||p.tStatus==='dispensavel')add(12,'Está na lista de transferências');
  const sc=clubs[o.suitor]?.country,mc=clubs[state.team]?.country;
  if(sc!=null&&mc!=null&&sc!==mc){if(age>=29)add(-12,'Não quer mudar de país nesta fase da carreira');else if(age>=24)add(-3,'Teria de ir para o estrangeiro');}
  if(vet){let need=null;try{need=clubNeeds(o.suitor).find(n=>n.role===p.role);}catch{}if(need&&diff<0)add(10,'Vão-lhe dar minutos e mais um contrato');}
  else if(age>=33)add(-6,'Com '+age+' anos prefere estabilidade');
  if(p.contractEnd===state.year)add(vet?12:6,'Está no último ano de contrato');
  try{const fav=trFavClub(p);if(fav!=null&&owningClub(fav)===owningClub(o.suitor))add(25,'O '+club(o.suitor)+' é o clube do coração');else if(fav!=null&&owningClub(fav)===owningClub(state.team))add(-20,'Joga no clube do coração');}catch{}
  if(p.promise)add(-5,'Está à espera de uma promessa tua');
  s+=(trHash(o.id*7+p.id,31)-50)/5;
  const lvl=s>=12?'yes':s>=-6?'maybe':'no';
  const pro=why.filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).map(x=>x[1]),con=why.filter(x=>x[0]<0).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
  return {lvl,s,label:lvl==='yes'?'Quer ir':lvl==='maybe'?'Admite sair':'Não quer ir',pro,con,why:(lvl==='no'?con:pro).slice(0,3)};
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
