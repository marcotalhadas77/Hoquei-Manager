"""V5.68 · Reputação do treinador que mexe (pedido do utilizador: «reputação não mexe ao fim de 3 anos?» → «Sim, avança»).
Antes: só no fim da época, +0,12 por vitória, +0,03 por empate, −0,05 por derrota, título +6/+4, despedimento −5
(3 épocas a meio da tabela ≈ 3 pontos; um despedimento deixava a 0).
Agora (vale para todos os treinadores):
- jogo a jogo (todos os dias, só jogos oficiais): vitória +0,3, empate +0,1, derrota −0,2;
- fim da época: objetivo (o teu = objetivo da direção, os outros = lugar esperado pela força do plantel):
  +1 se cumprido, ±1,5 por lugar acima/abaixo (máx. ±6);
- títulos: campeão da 1.ª divisão +10, das outras +5, WSE Champions League/Intercontinental +12, outras provas
  internacionais +8, taças +5, supertaças +3; subida de divisão +5, descida −4;
- dimensão do clube: a reputação aproxima-se da do clube (`cvTarget` = estrelas × 18): sobe 25% da diferença por época,
  desce 10% se estiver acima;
- quem entra depois de metade da época não perde pela classificação nem pela descida (`c.rp68late`);
- despedimento −3 (antes −5); jogos no clube que deixas a meio da época contam;
- ganhos abrandam com a reputação alta (`rp68Gain`: ×(1 − rep/110), mínimo 25%);
- correção: notícia das odds com melhor marcador sem clube (`od46Html`);
- carreiras em curso: o teu treinador é recalculado uma vez pelo histórico (`state.rp68v`), nunca desce."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

once("uc.rep=Math.max(0,(uc.rep??0)-5)", "uc.rep=Math.max(0,(uc.rep??0)-RP68.fired)", 'despedido-tu')
once("c.rep=Math.max(0,c.rep-5)", "c.rep=Math.max(0,c.rep-RP68.fired)", 'despedido-ia')
# correção: notícia das odds (V5.46) falhava com um melhor marcador sem clube
once("crest(p.team)+\'<span>\'+jrC(p.team)+\'</span>", "crest(p.team)+\'<span>\'+(clubs[p.team]?jrC(p.team):\'Sem clube\')+\'</span>", 'odds-sem-clube')
once("<em>\'+esc(club(lp.team))+\'</em>", "<em>\'+(clubs[lp.team]?esc(club(lp.team)):\'Sem clube\')+\'</em>", 'odds-sem-clube-2')

JS = r"""
// ===== V5.68 · Reputação do treinador que mexe ao longo da carreira =====
const RP68={w:.3,d:.1,l:-.2,goal:1,place:1.5,placeMax:6,div1:10,divN:5,top:12,intl:8,cup:5,sup:3,up:5,down:-4,driftUp:.25,driftDown:.1,fired:3};
function rp68Clamp(v){return Math.max(0,Math.min(100,Math.round(v*10)/10));}
// ganhos abrandam com a reputação alta (de 100% a 0 até 25% a 100)
function rp68Gain(rep,g){return g>0?g*Math.max(.25,1-(rep??0)/110):g;}
// vitórias/empates/derrotas da época em jogos oficiais, de todas as equipas de uma vez
function rp68Tally(){
  const m=new Map(),row=id=>{let r=m.get(id);if(!r){r={w:0,d:0,l:0};m.set(id,r);}return r;};
  for(const g of seasonGamesAll()){
    if(g.friendly||g.label==='Jogo particular')continue;
    const hw=g.winner!=null?g.winner===g.home:g.a>g.b,aw=g.winner!=null?g.winner===g.away:g.b>g.a;
    if(hw){row(g.home).w++;row(g.away).l++;}else if(aw){row(g.away).w++;row(g.home).l++;}else{row(g.home).d++;row(g.away).d++;}
  }
  return m;
}
function rp68CreditOne(c,map){
  if(c.team==null)return;
  const t=map.get(c.team)??{w:0,d:0,l:0},b=c.stint?.year===state.year?c.stint.base:{w:0,d:0,l:0};
  const cur={w:Math.max(0,t.w-b.w),d:Math.max(0,t.d-b.d),l:Math.max(0,t.l-b.l)};
  const s=c.rp68?.year===state.year&&c.rp68.team===c.team?c.rp68:{w:0,d:0,l:0};
  const dw=Math.max(0,cur.w-s.w),dd=Math.max(0,cur.d-s.d),dl=Math.max(0,cur.l-s.l);
  if(dw||dd||dl)c.rep=rp68Clamp((c.rep??0)+rp68Gain(c.rep,dw*RP68.w+dd*RP68.d+dl*RP68.l));
  c.rp68={year:state.year,team:c.team,...cur};
}
creditCoaches=function(){
  if(!state?.coaches?.length)return;
  const map=rp68Tally();
  for(const c of state.coaches)rp68CreditOne(c,map);
};
// quem sai a meio da época leva os jogos que fez
closeStint=(prev=>function(c,reason){
  try{if(c?.team!=null&&state?.coaches)rp68CreditOne(c,rp68Tally());}catch(e){console.error(e);}
  return prev(c,reason);
})(closeStint);
function rp68TitleValue(t){
  if(/Play-off|Play-out|Final Six|Final Four|Fase final|lugar d/.test(t))return 0;
  const g=leagues.indexOf(t);
  if(g>=0)return division(g)===1?RP68.div1:RP68.divN;
  if(/WSE Champions League|Intercontinental/.test(t))return RP68.top;
  if(cups.includes(t)||/WSE|Continental|Sul-?[Aa]meric|Sudameric|Europ/.test(t))return RP68.intl;
  if(/Super/.test(t))return RP68.sup;
  return RP68.cup;
}
function rp68Objective(c){
  const g=state.groups.findIndex(x=>x.includes(c.team));if(g<0)return 0;
  const rows=table(g),place=rows.findIndex(r=>r.id===c.team)+1;
  if(!place||!rows.some(r=>r.id===c.team&&r.j>0))return 0;
  let exp;
  if(c.user&&state.board?.team===c.team&&Number.isFinite(state.board.target))exp=state.board.target;
  else exp=expectedPlace(c.team)?.exp;
  if(!exp)return 0;
  const diff=exp-place;
  return (diff>=0?RP68.goal:0)+Math.max(-RP68.placeMax,Math.min(RP68.placeMax,diff*RP68.place));
}
function rp68Drift(rep,team){
  const t=cvTarget(team);
  return rep<t?rep+(t-rep)*RP68.driftUp:rep-(rep-t)*RP68.driftDown;
}
coachSeasonEnd=function(){
  for(const c of state.coaches??[]){
    if(c.team==null)continue;
    let rep=c.rep??0;
    // entrou depois de metade dos jogos da época: classificação e descida que já vinham de trás não contam
    const tt=clubTally(c.team),bb=c.stint?.year===state.year?c.stint.base:{w:0,d:0,l:0};
    c.rp68late=(bb.w+bb.d+bb.l)*2>(tt.w+tt.d+tt.l);
    try{
      for(const t of titlesFor(c.team,state.year)){c.trophies.push({year:state.year,label:t,team:c.team});rep+=rp68Gain(rep,rp68TitleValue(t));}
      {const ob=rp68Objective(c);if(ob>0||!c.rp68late)rep+=rp68Gain(rep,ob);}
      rep=rp68Drift(rep,c.team);
    }catch(e){console.error(e);}
    c.rep=rp68Clamp(rep);
    const t=clubTally(c.team),b=c.stint?.year===state.year?c.stint.base:{w:0,d:0,l:0};
    const row={year:state.year,team:c.team,w:Math.max(0,t.w-b.w),d:Math.max(0,t.d-b.d),l:Math.max(0,t.l-b.l)};
    if(row.w+row.d+row.l)c.history.push(row);
    c.stint={team:c.team,year:state.year+1,base:{w:0,d:0,l:0}};c.contractEnd=state.year+1;c.repSeen=null;c.rp68=null;
  }
};
// subidas e descidas: divisão do clube antes e depois da mudança de época
function rp68Div(team){const g=state.groups.findIndex(x=>x.includes(team));return g<0?null:division(g);}
advanceSeason=(prev=>function(...a){
  let before=null;
  try{if(state?.coaches)before=new Map(state.coaches.filter(c=>c.team!=null).map(c=>[c.id,{team:c.team,div:rp68Div(c.team)}]));}catch(e){console.error(e);}
  const out=prev(...a);
  try{
    if(before)for(const c of state.coaches??[]){
      const b=before.get(c.id);if(!b||c.team!==b.team||b.div==null)continue;
      const d=rp68Div(c.team);if(d==null||d===b.div||(d>b.div&&c.rp68late))continue;
      c.rep=rp68Clamp((c.rep??0)+rp68Gain(c.rep,d<b.div?RP68.up:RP68.down));
    }
  }catch(e){console.error(e);}
  return out;
})(advanceSeason);
// carreiras em curso: o teu treinador é recalculado uma vez pelo histórico (nunca desce)
function rp68Convert(){
  if(!state?.coaches||state.rp68v===1)return;
  state.rp68v=1;
  const c=userCoach();if(!c)return;
  try{
    let rep=0;
    const years=[...new Set([...(c.history??[]).map(r=>r.year),...(c.trophies??[]).map(t=>t.year)])].filter(y=>y<state.year).sort((a,b)=>a-b);
    for(const y of years){
      const rows=(c.history??[]).filter(r=>r.year===y);
      for(const r of rows)rep+=r.w*RP68.w+r.d*RP68.d+r.l*RP68.l;
      for(const t of (c.trophies??[]).filter(t=>t.year===y))rep+=rp68TitleValue(t.label);
      const fired=(c.moves??[]).filter(m=>m.year===y&&m.reason==='Despedido').length;
      rep-=fired*RP68.fired;
      const last=rows.at(-1)?.team;
      if(last!=null&&!fired)rep=rp68Drift(Math.max(0,rep),last);
      rep=Math.max(0,rep);
    }
    if((c.moves??[]).some(m=>m.year===state.year&&m.reason==='Despedido'))rep=Math.max(0,rep-RP68.fired);
    for(const r of (c.history??[]).filter(r=>r.year===state.year))rep+=r.w*RP68.w+r.d*RP68.d+r.l*RP68.l;
    const old=c.rep??0;
    c.rp68=null;c.rep=rp68Clamp(Math.max(0,rep));
    rp68CreditOne(c,rp68Tally());
    if(c.rep<old)c.rep=old;
  }catch(e){console.error(e);}
}
moodDay=(prev=>function(day){prev(day);try{if(state?.coachProfileDone){rp68Convert();creditCoaches();}}catch(e){console.error(e);}})(moodDay);
render=(prev=>function(...a){try{if(state?.coaches&&state.rp68v!==1)rp68Convert();}catch(e){console.error(e);}return prev(...a);})(render);
// emblemas novos do Brasil (enviados pelo utilizador): Mogiana é preto e branco → tom neutro, como o Santos
const BR68_NEUTRAL=[BR67_SANTOS,clubs.find(c=>c.country===9&&c.name==='Mogiana HC')?.id].filter(id=>id!=null);
br67Tint=function(){for(const id of BR68_NEUTRAL)if(clubTints.get(id)!==neutralTint)clubTints.set(id,neutralTint);};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.68 aplicado: reputação do treinador jogo a jogo, objetivos, títulos, subidas e dimensão do clube")
