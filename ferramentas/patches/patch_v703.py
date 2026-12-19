"""V7.03 — correções da 8.ª análise ao jogo todo («Sim, corrige»).

1. Seleção › Caixa de correio: com mensagens do clube por ler, quem estava noutra página da seleção e carregava em
   «Caixa de correio» ia parar à caixa do clube (o desenho da caixa do clube, por baixo, escolhia uma mensagem do clube e
   o v623 mudava de lado). Agora, ao abrir a caixa da seleção pelo menu, a mensagem escolhida do clube é esquecida, e o
   que a caixa do clube escolher ou marcar como lido enquanto se vê uma página da seleção não conta (antes as mensagens
   do clube ficavam lidas sem nunca terem aparecido).
2. Números de camisola: os juniores Sub-19 não entravam na conta dos números do clube (a equipa A não os mostra), por isso
   um júnior chamado à A podia ficar com o número de outro júnior ou de um jogador que chegasse depois. Agora os números
   dos juniores contam (`teamShirts` embrulhado) e os repetidos são acertados uma vez por gravação e sempre que a
   numeração do clube é arrumada (`u703Dedup`: manda a equipa A/B; o júnior repetido recebe um número livre).
3. «Tommaso 2006 Lora» (Hockey Recoaro): o ano vinha no nome nos dados da federação italiana; nomes de jogadores com um
   ano a meio passam a ficar sem ele (`u703Names`, uma vez por gravação e quando aparecem jogadores novos).
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


# 1) caixa de correio da seleção pelo menu: esquece a mensagem do clube escolhida por baixo
once("NT23.on=true;NT23.pg=v;NT23.quit=0;if(v==='mail'&&unemp())tab=tabs[0];",
     "NT23.on=true;NT23.pg=v;NT23.quit=0;if(v==='mail'&&unemp())tab=tabs[0];if(v==='mail')u703MailReset();",
     'caixa da seleção')

JS = r"""
// ===== V7.03 · correções da 8.ª análise =====
// 1) caixa de correio da seleção: a mensagem escolhida do clube não pode puxar para o lado do clube
function u703MailReset(){
  try{
    const k=String(ibSel??'');if(!k)return;
    const n=k.startsWith('n')?(state.dailyNews??[]).find(x=>x.id===Number(k.slice(1))):null;
    if(k.startsWith('t')||(n&&!nt23IsNt(n))||(!n&&k.startsWith('n'))){ibSel=null;ibUserPick=false;}
  }catch(e){console.error(e);}
}
// 2) números de camisola: os juniores Sub-19 contam
teamShirts=(prev=>function(team,except=null){
  const m=prev(team,except);
  try{
    if(state?.u19&&team!=null&&team>=0&&clubs[team]){
      for(const q of u19List(owningClub(team)))if(q!==except&&!q.retired&&Number.isInteger(q.shirt)&&!m.has(q.shirt))m.set(q.shirt,q);
    }
  }catch(e){console.error(e);}
  return m;
})(teamShirts);
function u703Dedup(o){
  if(!state?.u19||o==null||!clubs[o])return 0;
  const used=new Set();let n=0;
  for(const t of reserveTeams(o))for(const q of squad(t))if(!q.retired&&Number.isInteger(q.shirt))used.add(q.shirt);
  const J=u19List(o).filter(q=>!q.b86&&Number.isInteger(q.shirt));
  for(const q of J){if(used.has(q.shirt)){q.shirt=null;n++;}else used.add(q.shirt);}
  for(const q of J)if(q.shirt==null){q.shirt=freeShirt(q,q.team);n++;}
  return n;
}
normalizeShirts=(prev=>function(team){prev(team);try{u703Dedup(owningClub(team));}catch(e){console.error(e);}})(normalizeShirts);
// 3) nomes com um ano a meio («Tommaso 2006 Lora» → «Tommaso Lora»)
function u703Names(s){
  let n=0;
  for(const p of s.players??[]){
    if(typeof p?.name!=='string'||!/\s(19|20)\d\d\s/.test(p.name))continue;
    p.name=p.name.replace(/\s(19|20)\d\d\s/g,' ').replace(/\s+/g,' ').trim();n++;
  }
  return n;
}
// a caixa do clube é desenhada por baixo das páginas da seleção: o que ela marcar como lido ou escolher não conta
function u703IsClubMsg(k){
  k=String(k??'');if(!k)return false;if(k.startsWith('t'))return true;
  const n=k.startsWith('n')?(state.dailyNews??[]).find(x=>x.id===Number(k.slice(1))):null;
  return !!n&&!nt23IsNt(n);
}
renderView=(prev=>function(...a){
  let snap=null;
  try{
    if(state?.players){
      // uma vez por gravação (e nomes outra vez quando aparecem jogadores novos)
      if(state.u703n!==state.players.length){u703Names(state);state.u703n=state.players.length;}
      if(state.u703!==1&&state.u19){for(const c of clubs)if(owningClub(c.id)===c.id)u703Dedup(c.id);state.u703=1;}
      if(state.coachProfileDone&&nt23Dual())snap={r:new Set(state.newsRead??[]),s:ibSel,p:ibUserPick};
    }
  }catch(e){console.error(e);}
  const out=prev.apply(this,a);
  try{
    if(snap&&NT23.on&&NT23.side==='nt'&&!state.match&&!state.matchSummary){
      const back=(state.newsRead??[]).filter(id=>!snap.r.has(id)&&u703IsClubMsg('n'+id));
      if(back.length){const b=new Set(back);state.newsRead=state.newsRead.filter(id=>!b.has(id));}
      if(String(ibSel??'')!==String(snap.s??'')&&u703IsClubMsg(ibSel)){ibSel=snap.s;ibUserPick=snap.p;}
      if(back.length)try{const t=document.querySelector('[data-nt23-side="club"]');if(t){const n=nt23Unread(false),i=t.querySelector('em');if(i){if(n)i.textContent=String(n);else i.remove();}else if(n)t.insertAdjacentHTML('beforeend','<em>'+n+'</em>');}}catch{}
    }
  }catch(e){console.error(e);}
  return out;
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
