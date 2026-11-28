"""V3.89 · Pré-época: sem perguntas sobre resultados, jogos, minutos ou classificação (direção, adeptos, jogadores, balneário)
antes do primeiro jogo oficial. Pedidos já criados com esse tipo de pergunta são retirados."""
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
// ===== V3.89 · Pré-época sem perguntas sobre resultados =====
const IX_PRE_RE=/resultad|derrot|vitóri|ganh|perd|empat|\bjogo|\bjogos|jogou|jogar|joguei|jogo-|minuto|banco|titular|tabela|classifica|lugar na|série|último|últimos|até agora|impacient|critic|assobi|protest|exig|objetivo da época|na época|esta época|convocad|substitu|golo|marc[ao]|pontos|liderança da liga|rival|taça|final|não joga|árbitro|escolhas táticas/i;
function ixSeasonStarted(){
  try{return teamCalendar().some(g=>isPlayed(g)&&!g.friendly);}catch{return true;}
}
const IX_PRE_CATS=/^(direcao_avaliacao|adeptos_|jogador_|balneario)/;
ixPick=(prev=>function(cat,filter){
  if(!filter&&state&&IX_PRE_CATS.test(cat)&&!ixSeasonStarted())filter=cat==='adeptos_protesto'?()=>false:row=>!IX_PRE_RE.test(row[0]);
  return prev(cat,filter);
})(ixPick);
ixPlayerTopic=(prev=>function(p){
  const t=prev(p);
  if(!ixSeasonStarted()&&['minutos','sair'].includes(t)&&!mood(p).wantsOut)return newsRandom(['pessoal','treino','posicao','aumento']);
  return t;
})(ixPlayerTopic);
// gravações já com um pedido destes na pré-época: retirar
function ixPreseasonCleanup(){
  if(!state?.ix?.pending?.length||ixSeasonStarted())return;
  const s=state.ix,bad=s.pending.filter(x=>x.step===0&&x.items?.[0]&&IX_PRE_CATS.test(x.items[0].cat)&&(x.items[0].cat==='adeptos_protesto'||IX_PRE_RE.test(IX_BANK[x.items[0].cat]?.[x.items[0].i]?.[0]??'')));
  if(!bad.length)return;
  const ids=new Set(bad.map(x=>x.id));
  s.pending=s.pending.filter(x=>!ids.has(x.id));
  state.dailyNews=(state.dailyNews??[]).filter(n=>!ids.has(n.ix));
  if(ids.has(ixOpen))ixOpen=null;
  s.lastEvent=null;
}
renderView=(prev=>function(){try{ixPreseasonCleanup();}catch(e){console.error(e);}prev();})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
