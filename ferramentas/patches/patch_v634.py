"""V6.34 · Equipas Sub-19 (juniores), parte 1 (prévia aprovada versoes/previa_sub19.html, «sim» às 4 escolhas A).
Cada clube principal tem um plantel Sub-19 fora dos 19 da equipa A: p.u19 = true, p.team = clube principal.
- squad() não mostra os juniores, a não ser chamados à equipa A (p.b86, o mesmo sistema dos jovens da B, V5.86);
- os juniores contam para o mínimo da A e são chamados quando falta gente (tu e a IA);
- carreira nova: ≈ 11 juniores por clube (2 GR), com os reais de base/Juniores_reais.xlsx quando existem;
- formação: os 5 jovens de cada época vão para os Sub-19 do clube principal (as equipas B deixam de os receber);
- junho: mensagem «Juniores que fazem 19 anos» (equipa A, B, emprestar ou dispensar; sem resposta segue o conselho);
- Plantel › Sub-19, juniores no Mercado (estado «Sub-19»), juniores comprados vão para os Sub-19 do comprador;
- gravações antigas: na mudança de época os jovens da formação até 18 anos passam aos Sub-19 e os clubes recebem os que faltam."""
import sys, json, re, pathlib, datetime

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
RAIZ = pathlib.Path(__file__).resolve().parents[2]


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


# ---------- juniores reais do Excel ----------
POS = {"gr": "GR", "guarda-redes": "GR", "defesa/médio": "DefesaMedio", "defesa/medio": "DefesaMedio", "defesa": "DefesaMedio",
       "médio": "DefesaMedio", "medio": "DefesaMedio", "avançado": "Avancado", "avancado": "Avancado"}
real = {}
x = RAIZ / "base" / "Juniores_reais.xlsx"
if x.exists():
    from openpyxl import load_workbook
    wb = load_workbook(x, data_only=True)
    ws = wb["Juniores"] if "Juniores" in wb.sheetnames else wb.active
    for r in ws.iter_rows(min_row=2, values_only=True):
        r = (list(r) + [None] * 8)[:8]
        clube, nome, pos, nasc, nac, num, dest = r[:7]
        if not clube or not nome:
            continue
        role = POS.get(str(pos or "").strip().lower())
        if not role:
            print("aviso: posição desconhecida:", clube, nome, pos)
            continue
        if isinstance(nasc, (datetime.datetime, datetime.date)):
            b = nasc.strftime("%Y-%m-%d")
        else:
            s = str(nasc or "").strip()
            m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", s)
            b = f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else (f"{int(float(s))}-07-01" if re.fullmatch(r"\d{4}(\.0)?", s) else "")
        if not b or int(b[:4]) < 2008:
            print("aviso: fica de fora (sem data ou nascido antes de 2008):", clube, nome, nasc)
            continue
        try:
            num = int(num) if num not in (None, "") else None
        except (TypeError, ValueError):
            num = None
        real.setdefault(str(clube).strip(), []).append([str(nome).strip(), role, b, str(nac).strip() if nac else "", num,
                                                       1 if str(dest or "").strip().lower() in ("sim", "s", "x", "1") else 0])
print("juniores reais:", sum(len(v) for v in real.values()), "em", len(real), "clubes")

JS = r"""
// ===== V6.34 · Equipas Sub-19 (juniores) =====
const U19_REAL=__U19REAL__;
const U19={max:18,n:11,cache:null,key:'',play:false};
const U19_DEC={a:'Equipa A',b:'Equipa B',l:'Emprestar',x:'Dispensar'};
function u19By(p){const y=Number(String(p?.birth??'').slice(0,4));return y>1900?y:(state?.year??2026)-(p?.age??20);}
function u19AgeIn(p,y=state.year){return y-u19By(p);}
function u19Dirty(){U19.cache=null;}
function u19Map(){
  const k=state.today+'|'+state.players.length+'|'+state.year;
  if(U19.key!==k||!U19.cache){U19.key=k;const m=new Map();for(const p of state.players)if(p.u19&&!p.retired&&p.team>=0&&clubs[p.team]){const o=owningClub(p.team);let a=m.get(o);if(!a)m.set(o,a=[]);a.push(p);}U19.cache=m;}
  return U19.cache;
}
function u19List(main){return (u19Map().get(main)??[]).filter(p=>p.u19&&!p.retired&&p.team>=0&&owningClub(p.team)===main);}
function u19Has(main){return !!state?.u19&&!!u19Map().get(main)?.length;}
function u19Mains(){return clubs.filter(c=>owningClub(c.id)===c.id).map(c=>c.id);}
function u19Kid(main){return reserveTeams(main).find(t=>t!==main)??null;}
function u19SqMax(){try{return SQUAD_MAX;}catch{return 19;}}
// a equipa A não mostra os juniores, a não ser os chamados ao jogo
squad=(prev=>function(team=state.team){const a=prev(team);return state?.u19?a.filter(p=>!p.u19||p.b86):a;})(squad);
// ---- criar juniores ----
function u19Wage(team){return Math.max(50,Math.round(youthWage(team)*.2/50)*50);}
function u19Norm(n){return String(n??'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^a-z0-9]/g,'');}
function u19Make(s,main,role,names,real){
  academyPlayer(s,main,role,names);
  const p=s.players[s.players.length-1];
  p.u19=true;p.shirt=null;p.wage=u19Wage(main);
  if(real){
    names.delete(p.name);p.name=real[0];names.add(p.name);
    if(real[2])p.birth=real[2];
    if(real[3])p.nationality=real[3];
    if(Number.isInteger(real[4])&&real[4]>=1&&real[4]<=99)p.u19n=real[4];
    if(real[5]){p.potential=Math.min(97,(p.potential??60)+10);p.rating=Math.min(60,p.rating+4);}
    p.u19r=1;
  }
  p.age=s.year-u19By(p);
  p.contractEnd=Math.min(s.year+6,Math.max(s.year,u19By(p)+19));
  return p;
}
function u19Fill(s,main,names,seen,cur,target,useReal){
  let gk=cur.filter(p=>p.role==='GR').length,n=cur.length;
  if(useReal){
    const have=new Set(cur.map(p=>u19Norm(p.name)));
    for(const r of U19_REAL[clubs[main]?.name]??[]){
      const by=Number(String(r[2]).slice(0,4)),age=s.year-by;
      if(!(age>=14&&age<=U19.max))continue;
      const k=u19Norm(r[0]);if(have.has(k)||seen.has(k+'|'+by))continue;
      have.add(k);u19Make(s,main,r[1],names,r);n++;if(r[1]==='GR')gk++;
    }
  }
  target=Math.max(target,n);
  while(gk<2){u19Make(s,main,'GR',names);gk++;n++;}
  while(n<target){const id=s.players.length;let role=roleFor('',id);if(role==='GR')role=id%2?'DefesaMedio':'Avancado';u19Make(s,main,role,names);n++;}
}
function u19Seen(s){return new Set(s.players.filter(p=>!p.u19).map(p=>u19Norm(p.name)+'|'+String(p.birth??'').slice(0,4)));}
// carreira nova: Sub-19 completos desde o 1.º dia
newCareer=(prev=>function(...a){
  const s=prev(...a);
  try{
    if(s&&!s.u19){
      s.u19={on:s.year,dec:{},msg:null};
      const names=new Set(s.players.map(p=>p.name)),seen=u19Seen(s);
      for(const id of u19Mains())u19Fill(s,id,names,seen,[],U19.n+(id%3===0?1:0),true);
    }
  }catch(e){console.error(e);}
  return s;
})(newCareer);
// formação: os jovens de cada época vão para os Sub-19 do clube principal
promoteAcademy=(prev=>function(s,count){
  if(!s?.u19)return prev(s,count);
  const names=new Set(s.players.map(p=>p.name)),gk=new Map();
  for(const p of s.players)if(p.u19&&!p.retired&&p.team>=0&&p.role==='GR'&&u19AgeIn(p,s.year)<=U19.max){const o=owningClub(p.team);gk.set(o,(gk.get(o)??0)+1);}
  for(const id of u19Mains())for(let i=0;i<count;i++){
    const k=gk.get(id)??0,pid=s.players.length;
    let role=k<2||pid%7===0?'GR':roleFor('',pid);if(role==='GR')gk.set(id,k+1);
    u19Make(s,id,role,names);
    // entram com 16 anos (1 em 4 com 17), para ficarem 2 a 3 épocas nos Sub-19
    const q=s.players[s.players.length-1];
    if(q&&!q.u19r){const age=(pid%4===0)?17:16,mmdd=String(q.birth??'').slice(4)||'-09-01';q.birth=(s.year-age)+mmdd;q.age=age;q.contractEnd=Math.min(s.year+6,Math.max(s.year,s.year-age+19));}
  }
  U19.cache=null;
})(promoteAcademy);
// ---- tirar um jogador de listas da equipa A ----
function u19Detach(p){
  const main=p.team;
  if(main===state.team){state.lineup=state.lineup.filter(x=>x!==p.id);state.bench=state.bench.filter(x=>x!==p.id);}
  const roles_=state.leadership?.[main];if(roles_)for(const k of Object.keys(roles_))if(roles_[k]===p.id)delete roles_[k];
  if(state.instructions?.[main])delete state.instructions[main][p.id];
  delete p.b86;
}
// ---- conselho do coordenador da formação aos 19 anos ----
function u19Ref(main,gk){
  const A=squad(main).filter(q=>!q.retired&&!q.u19&&!activeLoan(q));
  const r=A.filter(q=>(q.role==='GR')===gk).map(q=>q.rating).sort((a,b)=>b-a);
  return {A,n:r.length,ref:gk?(r[1]??0):(r[7]??0)};
}
function u19Advice(p,ai){
  const main=owningClub(p.team),gk=p.role==='GR',R=u19Ref(main,gk),pot=p.potential??0,hasB=!!u19Kid(main),full=R.A.length>=u19SqMax();
  if(!full&&R.n<(gk?2:8))return 'a';
  if(!full&&p.rating>=R.ref-3)return 'a';
  if(hasB&&pot>=52)return 'b';
  if(pot>=66)return ai?(full?'x':'a'):'l';
  return 'x';
}
function u19Leaving(main){return u19List(main).filter(p=>u19AgeIn(p,state.year+1)>U19.max);}
function u19Apply(p,d){
  const main=owningClub(p.team);
  if(d==='b'&&!u19Kid(main))d='a';
  if(d==='x'){
    u19Detach(p);delete p.u19;p.team=freeAgent;p.contractEnd=null;p.shirt=null;p.loanSt=undefined;p.tStatus=undefined;
    return d;
  }
  delete p.u19;delete p.b86;
  if(d==='b')p.team=u19Kid(main);else p.team=main;
  if(d==='l')p.loanSt='emprest';
  p.contractEnd=Math.min(state.year+6,Math.max(p.contractEnd??state.year,state.year+1));
  p.wage=Math.max(p.wage??0,youthWage(p.team));
  p.shirt=null;try{assignShirt(p);}catch{}
  return d;
}
// ---- mudança de época ----
advanceSeason=(prev=>function(...a){
  const y0=state?.year;
  try{if(state&&!state.u19)state.u19={on:null,dec:{},msg:null};}catch(e){console.error(e);}
  const r=prev.apply(this,a);
  try{if(state&&state.year!==y0)u19Season();}catch(e){console.error(e);}
  return r;
})(advanceSeason);
function u19Season(){
  const S=state.u19,conv=!S.on;U19.cache=null;
  if(conv){
    for(const p of state.players){
      if(!p.academy||p.u19||p.retired||p.team<0||!clubs[p.team]||activeLoan(p)||u19AgeIn(p)>U19.max)continue;
      u19Detach(p);p.team=owningClub(p.team);p.u19=true;p.shirt=null;
      p.contractEnd=Math.min(state.year+6,Math.max(p.contractEnd??state.year,u19By(p)+19));
    }
    S.on=state.year;U19.cache=null;
  }
  const mine=owningClub(state.team)===state.team&&!unempSafe()?state.team:null,done=[];
  for(const p of state.players){
    if(!p.u19||p.retired||p.team<0||!clubs[p.team]||u19AgeIn(p)<=U19.max)continue;
    const me=owningClub(p.team)===mine;
    const d=u19Apply(p,(me?S.dec?.[p.id]:null)??u19Advice(p,!me));
    if(me)done.push([p,d]);
  }
  S.dec={};S.msg=null;U19.cache=null;
  const names=new Set(state.players.map(p=>p.name)),seen=conv?u19Seen(state):new Set();
  for(const id of u19Mains())u19Fill(state,id,names,seen,u19List(id),conv?U19.n:0,conv);
  U19.cache=null;
  if(mine&&(done.length||conv)){
    const by=k=>done.filter(([,d])=>d===k).map(([p])=>p.name);
    const parts=[['a','sobe à equipa A','sobem à equipa A'],['b','vai para a equipa B','vão para a equipa B'],['l','fica na lista de empréstimo','ficam na lista de empréstimo'],['x','deixa o clube','deixam o clube']]
      .map(([k,one,many])=>{const L=by(k);return L.length?(L.length===1?L[0]+' '+one:L.slice(0,-1).join(', ')+' e '+L.at(-1)+' '+many):'';}).filter(Boolean);
    const n=u19List(mine).length;
    try{pushNews({kind:'club',mine:true,team:mine,b40:'',subj:conv?'Os juniores passam a ter plantel próprio':'Juniores: decisões da mudança de época',
      text:(conv?'A partir desta época o '+club(mine)+' tem um plantel Sub-19 fora dos 19 da equipa A. Os jovens da formação até 18 anos passam para lá e podem ser chamados aos jogos da equipa A. ':'')+
        (parts.length?parts.join('; ')+'. ':'')+'Os Sub-19 têm agora '+n+' jogadores (Plantel › Sub-19).'});}catch(e){console.error(e);}
  }
}
// ---- chamar juniores à equipa A (mesmo sistema dos jovens da B) ----
b86Kids=(prev=>function(main){const k=prev(main);return k.length||!state?.u19||!u19Has(main)?k:[-2];})(b86Kids);
b86Pool=(prev=>function(main){
  const a=reserveTeams(main).length>1?prev(main):[];
  if(!state?.u19||U19.play)return a;
  return a.concat(u19List(main).filter(p=>!p.b86&&!activeLoan(p)));
})(b86Pool);
b86Call=(prev=>function(p,auto){const r=prev(p,auto);try{if(r&&p.u19)assignShirt(p);}catch(e){console.error(e);}return r;})(b86Call);
b86AutoUser=function(){
  if(!state||state.match||state.matchSummary||typeof unemp==='function'&&unemp())return;
  const main=state.team,key=state.today+'|'+main;if(B86.k===key)return;
  if(owningClub(main)!==main||!b86Kids(main).length){B86.k=key;return;}
  const f=managedFixtures()[0];if(!f){B86.k=key;return;}
  const day=fixtureDay(f);B86.k=key;if(day!==state.today)return;
  const got=b86Fill(main,day,f.label);if(!got.length)return;
  for(const p of got)b86Call(p,true);
  const names=got.map(p=>p.name),list=names.length===1?names[0]:names.slice(0,-1).join(', ')+' e '+names[names.length-1],one=names.length===1;
  const j=got.filter(p=>p.u19).length,src=!j?'da equipa B':j===got.length?'dos Sub-19':'da equipa B e dos Sub-19';
  try{pushNews({kind:'club',mine:true,team:main,subj:(one?names[0]+' chamado '+src:'Jovens chamados '+src)+' para o jogo de hoje',
    text:'A equipa A não tinha jogadores suficientes para a convocatória de hoje. '+list+(one?' sobe ':' sobem ')+src+' para este jogo e '+(one?'volta':'voltam')+' depois.'});}catch(e){console.error(e);}
};
// outros clubes (e o teu nos jogos simulados): se a A ficar curta, primeiro os jovens da B, depois os Sub-19
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  const tmp=[];
  try{
    if(state?.u19){
      let day=null;
      for(const t of [home,away]){
        if(owningClub(t)!==t||!u19Has(t))continue;
        day??=fixtureDay({...fixture,label,round});
        const need=b86Short(t,day,label);if(!need.gk&&!need.sk)continue;
        let gotB=[];
        if(t!==state.team&&reserveTeams(t).length>1){U19.play=true;try{gotB=b86Fill(t,day,label);}finally{U19.play=false;}}
        let gk=need.gk-gotB.filter(p=>p.role==='GR').length,sk=need.sk-gotB.filter(p=>p.role!=='GR').length;
        if(gk<=0&&sk<=0)continue;
        const pool=u19List(t).filter(p=>!p.b86&&!activeLoan(p)&&!playerUnavailable(p,day)&&!(label&&bannedFor(p,label))).sort((a,b)=>b.rating-a.rating);
        for(const p of pool){
          if(p.role==='GR'?gk<=0:sk<=0)continue;
          if(p.role==='GR')gk--;else sk--;
          p.b86={from:t,d:day,tmp:1};tmp.push(p);
        }
      }
    }
  }catch(e){console.error(e);}
  try{return prev(home,away,label,round,knockout,fixture);}
  finally{for(const p of tmp)if(p.b86?.tmp)delete p.b86;}
})(play);
// Tática: a secção dos jovens também mostra os Sub-19
tqTable=(prev=>function(...a){
  let html=prev(...a);
  try{
    if(!state?.u19||!html.includes('b86-row'))return html;
    html=html.replace('Jovens da equipa B (até 22 anos) · podem jogar pela equipa A',(reserveTeams(state.team).length>1?'Jovens da equipa B (até 22 anos) e Sub-19':'Juniores (Sub-19)')+' · podem jogar pela equipa A');
    const cn=esc(club(state.team));
    for(const p of state.players)if(p.u19&&p.team===state.team){
      const re=new RegExp('(data-b86="(?:call|back):'+p.id+'"[\\s\\S]*?)· '+cn.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'</td>');
      html=html.replace(re,'$1· Sub-19</td>');
    }
  }catch(e){console.error(e);}
  return html;
})(tqTable);
// empréstimo e transferência
lnDo=(prev=>function(p,...a){try{if(p?.u19){u19Detach(p);delete p.u19;U19.cache=null;}}catch(e){console.error(e);}return prev(p,...a);})(lnDo);
completeTransfer=(prev=>function(p,...a){
  const r=prev(p,...a);
  try{if(p?.u19){
    if(p.team<0||!clubs[p.team]||u19AgeIn(p)>U19.max)delete p.u19;
    else{p.team=owningClub(p.team);delete p.b86;p.shirt=null;}
    U19.cache=null;
  }}catch(e){console.error(e);}
  return r;
})(completeTransfer);
// ---- mensagem de junho: juniores que fazem 19 anos ----
function u19Day(day){
  if(!state?.u19||unempSafe())return;
  if(new Date(day).getUTCMonth()!==5||state.u19.msg===state.year)return;
  const main=state.team;state.u19.msg=state.year;
  if(owningClub(main)!==main)return;
  const L=u19Leaving(main);if(!L.length)return;
  pushNews({kind:'club',mine:true,team:main,u19:state.year,b40:'',subj:'Juniores que fazem 19 anos',
    text:L.length+(L.length===1?' júnior deixa':' juniores deixam')+' de poder jogar nos Sub-19 na próxima época. Diz-me o que fazemos com cada um até à mudança de época; se não decidires, sigo o que aconselho.'});
}
moodDay=(prev=>function(day){prev(day);try{u19Day(day);}catch(e){console.error(e);}})(moodDay);
function u19Card(n){
  const live=n.u19===state.year&&owningClub(state.team)===state.team;
  const L=live?u19Leaving(state.team):[];
  if(!live)return '<div class="u19-card"><p class="muted">As decisões foram aplicadas na mudança de época (vê a notícia «Juniores: decisões da mudança de época»).</p></div>';
  if(!L.length)return '';
  const hasB=!!u19Kid(state.team);
  const rows=L.sort((a,b)=>b.rating-a.rating).map(p=>{
    const adv=u19Advice(p,false),cur=state.u19.dec?.[p.id]??adv;
    const btn=k=>'<button class="mk-mini'+(cur===k?' on':'')+'" data-u19="dec:'+p.id+':'+k+'">'+U19_DEC[k]+'</button>';
    return '<tr><td>'+u19Name(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+stars(p.rating)+'</td><td>'+potentialStars(p)+'</td><td>'+U19_DEC[adv]+'</td></tr>'+
      '<tr class="u19-dec"><td colspan="5"><span class="muted">Decisão:</span> '+['a',...(hasB?['b']:[]),'l','x'].map(btn).join('')+(state.u19.dec?.[p.id]?'':'<small class="muted"> (por agora segue o conselho)</small>')+'</td></tr>';
  }).join('');
  return '<div class="u19-card"><table class="fx-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Nível</th><th>Potencial</th><th>Conselho</th></tr></thead><tbody>'+rows+'</tbody></table>'+
    '<p class="muted">A decisão é aplicada na mudança de época. Emprestar = fica na equipa A, na lista de empréstimo. Dispensar = sai do clube a custo zero.</p></div>';
}
ibCard=(prev=>function(n){if(n?.u19){try{return u19Card(n);}catch(e){console.error(e);return '';}}return prev(n);})(ibCard);
ibPending=(prev=>function(n){
  if(n?.u19){try{return n.u19===state.year&&u19Leaving(state.team).some(p=>state.u19.dec?.[p.id]==null);}catch{return false;}}
  return prev(n);
})(ibPending);
// ---- Plantel › Sub-19 ----
function u19Name(p){return '<button class="plink" data-player="'+p.id+'">'+esc(p.name)+'</button>';}
function u19Page(){
  const main=state.team,day=healthDay();
  const L=u19List(main).sort((a,b)=>(b.role==='GR')-(a.role==='GR')||b.rating-a.rating);
  const ref={true:u19Ref(main,true).ref,false:u19Ref(main,false).ref};
  const june=new Date(state.today).getUTCMonth()===5||state.u19.msg===state.year;
  const st=p=>{
    if(p.b86)return '<span class="u19-st b">Chamado à A</span>';
    if(playerUnavailable(p,day))return '<span class="u19-st x">Indisponível</span>';
    if(u19AgeIn(p,state.year+1)>U19.max){const d=state.u19.dec?.[p.id];return '<span class="u19-st x">Faz 19 · '+(d?U19_DEC[d]:june?'decidir':'decide em junho')+'</span>';}
    if(p.rating>=ref[p.role==='GR']-3)return '<span class="u19-st a">Pronto para a A</span>';
    return '<span class="u19-st c">Sub-19</span>';
  };
  const act=p=>p.b86?'<button class="mk-mini" data-b86="back:'+p.id+'">Devolver</button>':
    '<button class="mk-mini" data-b86="call:'+p.id+'">Chamar à A</button><button class="mk-mini" data-u19="up:'+p.id+'">Subir à A</button>';
  const rows=L.map(p=>'<tr><td>'+u19Name(p)+(p.u19r?' <span class="u19-real" title="Júnior real">●</span>':'')+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+u19AgeIn(p)+'</td><td>'+stars(p.rating)+'</td><td>'+potentialStars(p)+
    '</td><td>'+(p.gamesPlayed??0)+'</td><td>'+(p.goals??0)+'</td><td>'+st(p)+'</td><td class="u19-acts">'+act(p)+'</td></tr>').join('');
  const gk=L.filter(p=>p.role==='GR').length,called=L.filter(p=>p.b86).length,avg=L.length?(L.reduce((s,p)=>s+u19AgeIn(p),0)/L.length).toFixed(1).replace('.',','):'—';
  const out=u19Leaving(main);
  const sw='<div class="fx-switch vs-switch"><button data-squad-sub="close">← Plantel</button>'+[['estatuto','Estatuto e felicidade'],['numeros','Numeração'],['capitaes','Capitães'],['promessas','Promessas'],['emprestimos','Empréstimos'],['sub19','Sub-19']]
    .map(([k,v])=>'<button data-squad-sub="'+k+'"'+(k==='sub19'?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero" style="--h:'+crestTint(main).club+'"><div class="fx-hero-id">'+crestBadge(main,64)+'<div><span class="fx-kicker">Plantel · Sub-19</span><h2>'+esc(club(main))+'</h2>'+sw+'</div></div></section>';
  const fact=(l,v)=>'<div><span>'+l+'</span><b>'+v+'</b></div>';
  return '<div class="fx-page">'+hero+'<div class="u19-grid">'+
    '<section class="fx-month"><header><span>Sub-19 · '+L.length+' jogadores</span><small>Não contam para os '+u19SqMax()+' da equipa A · contam para o mínimo e podem ser chamados aos jogos</small></header>'+
      (L.length?'<div class="scroll"><table class="fx-table u19-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th>Nível</th><th>Potencial</th><th>Jogos</th><th>Golos</th><th>Estado</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>':'<p class="fx-empty">Sem juniores.</p>')+'</section>'+
    '<div class="u19-side"><section class="fx-month"><header><span>Formação</span></header><div class="u19-facts">'+fact('Juniores',L.length)+fact('Guarda-redes',gk)+fact('Idade média',avg)+fact('Chamados à A',called)+'</div>'+
      '<ul class="u19-notes"><li>«Chamar à A»: joga o próximo jogo da equipa A e volta aos Sub-19 depois. Se faltar gente no dia do jogo, o jogo chama-os sozinho.</li>'+
      '<li>«Subir à A»: passa de vez para a equipa A (até '+u19SqMax()+' jogadores).</li><li>No início de cada época entram 5 jovens da formação.</li>'+
      '<li>Em junho recebes a mensagem dos juniores que fazem 19 anos: equipa A, equipa B, emprestar ou dispensar.</li></ul></section>'+
      '<section class="fx-month"><header><span>Saem no fim da época</span><small>fazem 19 anos</small></header>'+
      (out.length?'<ul class="u19-out">'+out.map(p=>'<li>'+u19Name(p)+'<span>'+(state.u19.dec?.[p.id]?U19_DEC[state.u19.dec[p.id]]:'Conselho: '+U19_DEC[u19Advice(p,false)])+'</span></li>').join('')+'</ul>':'<p class="fx-empty">Ninguém faz 19 anos esta época.</p>')+'</section></div>'+
  '</div></div>';
}
squadPage=(prev=>function(){
  if(!state?.u19||owningClub(state.team)!==state.team)return prev();
  if(squadSub==='sub19')return u19Page();
  return prev().replace(/(<button data-squad-sub="emprestimos"[^>]*>Empréstimos<\/button>)/,'$1<button data-squad-sub="sub19">Sub-19</button>');
})(squadPage);
// ---- Mercado: estado «Sub-19» ----
mkStatusOf=(prev=>function(p,listMap){const r=prev(p,listMap);return p?.u19&&r.k==='normal'?{k:'u19',l:'Sub-19',why:'Joga nos Sub-19 do clube'}:r;})(mkStatusOf);
mkSearch=(prev=>function(...a){
  const h=prev(...a);
  if(!state?.u19)return h;
  return h.replace(/(<button type="button" data-mkf="st" data-v="all")/,'<button type="button" data-mkf="st" data-v="u19"'+(mkF.st==='u19'?' class="on" aria-pressed="true"':'')+'>Sub-19</button>$1');
})(mkSearch);
// ===== V6.34 · os dias a correr param com convites para entrevista e propostas de contrato (com ou sem clube) =====
function iv34Count(){return (state?.dailyNews??[]).filter(n=>n&&(n.nt21inv||Object.keys(n).some(k=>k.startsWith('iv32')))).length;}
ixWatch=(prev=>function(){const w=prev();try{w.iv34=iv34Count();}catch{w.iv34=0;}return w;})(ixWatch);
ixShouldStop=(prev=>function(before){
  try{if(state&&!state.match&&!state.matchSummary&&!titleOpen&&iv34Count()>(before?.iv34??0))return true;}catch{}
  return prev(before);
})(ixShouldStop);
// ===== V6.34 · entrevista mais segura: a sala é desenhada uma vez, só as perguntas mudam; um erro aparece na janela em vez de deixar o ecrã escuro =====
function iv34Key(it){try{const I=iv32Ident(it);return I.col+'|'+String(I.kit||'').length+'|'+String(I.crest||'').length;}catch{return '';}}
function iv34Err(e){
  const ov=document.getElementById('iv32Ov'),panel=ov?.querySelector('.iv32-panel');
  const txt=String(e?.message??e??'erro desconhecido').slice(0,300);
  if(!panel){document.querySelectorAll('#iv32Ov').forEach(x=>x.remove());IV32.open=null;try{message('A entrevista encontrou um erro: '+txt);}catch{}return;}
  panel.innerHTML='<h3 class="iv32-qt">A entrevista encontrou um erro</h3><p class="iv32-err">'+esc(txt)+'</p><p>Fecha a janela e volta a abrir a entrevista: recomeça na pergunta onde ficaste. Se voltar a acontecer, manda uma imagem deste ecrã.</p>'+
    '<div class="iv32-foot"><button class="primary" data-iv32="close">Fechar</button></div>';
}
function iv34Room(id){
  try{
    const ov=document.getElementById('iv32Ov');if(!ov||IV32.open!==id)return;
    const it=iv32ById(id),k=iv34Key(it);if(!it||k===ov.dataset.rk)return;
    const old=ov.querySelector('.iv32-room');if(!old)return;
    old.outerHTML=iv32Room(it);ov.dataset.rk=k;
  }catch(e){console.error(e);}
}
iv32Show=function(id,view){
  const it=iv32ById(id);if(!it){iv32Close();return;}
  IV32.open=id;IV32.view=view||(it.st==='offer'?'off':it.st==='wait'?'end':'q');
  try{
    let ov=document.getElementById('iv32Ov');
    if(!ov||ov.dataset.k!==String(id)||!ov.querySelector('.iv32-box .iv32-panel')){
      document.querySelectorAll('#iv32Ov').forEach(x=>x.remove());
      ov=document.createElement('div');ov.id='iv32Ov';ov.className='iv32-ov';ov.dataset.k=String(id);ov.dataset.rk=iv34Key(it);
      ov.innerHTML='<div class="iv32-box" role="dialog" aria-label="Entrevista">'+iv32Room(it)+'<div class="iv32-panel"></div><button class="iv32-x" data-iv32="close" aria-label="Fechar">×</button></div>';
      document.body.appendChild(ov);
      for(const ms of [300,1000,2500])setTimeout(()=>iv34Room(id),ms);
    }
    ov.querySelector('.iv32-panel').innerHTML=iv32Panel(it);
  }catch(e){console.error(e);iv34Err(e);}
};
iv32Close=function(){
  document.querySelectorAll('#iv32Ov').forEach(x=>x.remove());IV32.open=null;IV32.neg=null;IV32.msg='';
  try{render();}catch(e){console.error(e);}
};
window.addEventListener('error',e=>{try{if(document.getElementById('iv32Ov')&&/iv32|iv34/.test(String(e.error?.stack??'')))iv34Err(e.error??e.message);}catch{}});
// sorteio das perguntas: o «>>» dava números negativos e a 4.ª pergunta ficava vazia (a janela encravava na 3.ª)
iv32Pick=function(it){
  const h=iv32Hash(it.key+state.today)>>>0,uc=userCoach();
  const pool=it.k==='nt'?['cer','bal']:['jov','ref','bal','cer'];
  const a=pool[h%pool.length],b=pool.filter(x=>x!==a)[(h>>>4)%(pool.length-1)];
  const last=it.k==='nt'?(!unemp()&&state.team!=null?'cal':'exp'):(((uc?.moves?.length??0)>1||!unemp())&&iv32Games()>=1?(h>>>8)%2?'sai':'exp':'exp');
  return it.k==='nt'?['obj','jov','jogo',a,last]:['obj','jogo',a,b,last];
};
// entrevistas já gravadas com uma pergunta vazia: troca-a por uma que ainda não saiu
function iv34Repair(it){
  if(!it||!Array.isArray(it.q)||it.q.every(Boolean))return;
  const pool=it.k==='nt'?['cer','bal','jov','jogo']:['jov','ref','bal','cer'];
  it.q=it.q.map(x=>x||pool.find(t=>!it.q.includes(t))||'cer');
}
iv32Show=(prev=>function(id,view){try{iv34Repair(iv32ById(id));}catch(e){console.error(e);}return prev(id,view);})(iv32Show);
validate=(prev=>function(s,...a){const r=prev.call(this,s,...a);try{for(const it of r?.iv32?.L??[])iv34Repair(it);}catch(e){console.error(e);}return r;})(validate);
// camada escura esquecida sem janela por cima: sai
renderView=(prev=>function(){prev();try{for(const ov of document.querySelectorAll('#iv32Ov'))if(IV32.open==null||!ov.querySelector('.iv32-box'))ov.remove();}catch{}})(renderView);
// «Os Corujas convidam-te» (clubes no plural)
pushNews=(prev=>function(item,...a){
  const r=prev(item,...a);
  try{const n=(state.dailyNews??[]).at(-1);if(n&&/^Os .+ convida-te /.test(n.subj??''))n.subj=n.subj.replace(' convida-te ',' convidam-te ');}catch{}
  return r;
})(pushNews);
// ---- cliques ----
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-u19],[data-b86]');if(!b||!state)return;
  if(b.dataset.u19){
    e.preventDefault();e.stopImmediatePropagation();
    if(state.match||state.matchSummary)return;
    const [act,id,k]=b.dataset.u19.split(':'),p=state.players[Number(id)];if(!p?.u19||owningClub(p.team)!==state.team)return;
    if(act==='dec'&&U19_DEC[k]){(state.u19.dec??={})[p.id]=k;commit(p.name+': '+U19_DEC[k].toLowerCase()+' na mudança de época.');return;}
    if(act==='up'){
      const A=squad(state.team).filter(q=>!q.retired&&!q.b86);
      if(A.length>=u19SqMax())return message('A equipa A já tem '+u19SqMax()+' jogadores. Liberta um lugar primeiro.');
      u19Detach(p);delete p.u19;p.wage=Math.max(p.wage??0,youthWage(p.team));p.contractEnd=Math.min(state.year+6,Math.max(p.contractEnd??state.year,state.year+1));
      try{assignShirt(p);}catch{}U19.cache=null;commit(p.name+' sobe dos Sub-19 à equipa A.');return;
    }
    return;
  }
  const [act,id]=String(b.dataset.b86).split(':'),p=state.players[Number(id)];if(!p?.u19)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(state.match||state.matchSummary)return;
  if(act==='call'){
    if(!b86Pool(state.team).includes(p))return message('Este júnior não pode ser chamado à equipa A.');
    b86Call(p,false);commit(p.name+' foi chamado dos Sub-19. Volta aos Sub-19 depois do próximo jogo da equipa A.');
  }else if(act==='back'&&p.b86){b86Back(p);commit(p.name+' voltou aos Sub-19.');}
},true);
document.head.insertAdjacentHTML('beforeend','<style>'+
  '#app .u19-grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:14px;align-items:start}'+
  '#app .u19-side{display:flex;flex-direction:column;gap:14px}'+
  '#app .u19-st{display:inline-block;border-radius:5px;padding:1px 7px;font-size:.85rem;font-weight:700;white-space:nowrap}'+
  '#app .u19-st.a{background:#5fd38d22;color:#5fd38d}#app .u19-st.b{background:#ffd56e22;color:#ffd56e}#app .u19-st.c{background:#7fb0ff1f;color:#9cc2ff}#app .u19-st.x{background:#ef6b6b22;color:#ef6b6b}'+
  '#app .u19-acts{white-space:nowrap}#app .u19-acts .mk-mini{margin-right:4px}#app .u19-acts .mk-mini.on{background:#ffd56e;color:#1a1200;border-color:#ffd56e}'+
  '#app .u19-facts{display:grid;grid-template-columns:1fr 1fr;gap:8px 14px;padding:10px 14px}#app .u19-facts span{display:block;color:#9aa7b5;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em}#app .u19-facts b{font-size:1.15rem}'+
  '#app .u19-notes{margin:0;padding:4px 14px 12px 30px;color:#c9d1db}#app .u19-notes li{margin:5px 0}'+
  '#app .u19-out{list-style:none;margin:0;padding:6px 14px 10px}#app .u19-out li{display:flex;justify-content:space-between;gap:10px;padding:5px 0;border-bottom:1px solid #ffffff0f}#app .u19-out span{color:#9aa7b5}'+
  '#app .u19-real{color:#ffd56e;font-size:.7rem;vertical-align:1px}'+
  '#app .u19-card{margin:10px 0}#app .u19-card p{margin:8px 2px 0}'+
  '#app .u19-card table{width:100%}#app .u19-dec td{padding-top:0;border-top:0}#app .u19-dec .mk-mini{margin:2px 4px 2px 0}'+
  '#app .mk-st.mk-u19{background:#7fb0ff1f;color:#9cc2ff}'+
  '.iv32-err{color:#ef6b6b;font-weight:700}'+
'</style>');
"""
JS = JS.replace("__U19REAL__", json.dumps(real, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "u19")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
