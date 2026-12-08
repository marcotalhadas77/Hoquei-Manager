"""V6.13 · Finanças ao jeito do FM (prévia aprovada `versoes/previa_financas.html`, «Aprovo, avança»; imagens do FM24
Sumário/Receitas/Despesas/Projecção).
- Cada movimento do teu clube passa a guardar o dia (`e.d` no extrato, `postFinance` embrulhado). Movimentos antigos
  sem dia: tirado do texto (dd/mm/aaaa dos jogos; «Salários de outubro», «… · outubro» = dia 1 desse mês), senão o
  dia do movimento anterior (`f613Dates`).
- Separadores (`finView`): Resumo · Receitas · Despesas · Salários · Patrocínio · Bilhetes · Projeção · Extrato
  («Preço dos bilhetes» e «Previsão próxima semana» juntam-se em Bilhetes; 'semana' → 'bilhetes').
- Cabeçalho com a Situação financeira (`f613Status`: saldo ÷ folha mensal → Segura ≥ 12 meses, Estável ≥ 6,
  Em risco ≥ 2, Crítica).
- Resumo: gráficos do saldo e do lucro/prejuízo dia a dia na época, receitas e despesas deste mês com gráfico e
  pormenor; à direita Orçamentos (transferências, salários com barra até ao limite, prémios coletivos, botão
  «Pedir à direção mais verba para salários» = reunião `data-ix-board="salarios"`) e Próxima semana.
- Receitas / Despesas: total com Este mês · Último mês · Esta época · Última época, gráfico mês a mês empilhado por
  tipo e tabela por tipo (Salários abre em Jogadores / Treinador).
- Salários: cada jogador pago pelo clube (equipa A, equipas B, emprestados), salário por mês e por época (11 meses,
  julho é férias), prémios, contrato, % da folha; totais; folha da equipa A face ao limite; contratos a acabar.
- Projeção a 3 épocas: saldo, receita sem transferências, despesas, ganho/perda, salários (só contratos assinados)
  e orçamento de transferências (30% do saldo), com pequenos gráficos e setas.
- Extrato: coluna Data e filtro Tudo / Receitas / Despesas (`F613.ex`); épocas anteriores por baixo."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.13 · Finanças ao jeito do FM =====
const F613={ex:'all'};
const F613_MS=['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'];
const F613_MI={janeiro:0,fevereiro:1,'março':2,abril:3,maio:4,junho:5,julho:6,agosto:7,setembro:8,outubro:9,novembro:10,dezembro:11};
const F613_COL=['#ffd56e','#5fd38d','#38bdf8','#a78bfa','#f472b6','#fb923c','#22d3ee','#94a3b8','#e879f9','#facc15','#4ade80','#60a5fa','#f87171','#c084fc','#2dd4bf','#fda4af'];
const F613_TRANSFER=new Set(['opening','buy','sell','boardBudget']);
const F613_TABS=[['resumo','Resumo'],['receitas','Receitas'],['despesas','Despesas'],['salarios','Salários'],['patrocinio','Patrocínio'],['bilhetes','Bilhetes'],['projecao','Projeção'],['extrato','Extrato']];
postFinance=(prev=>function(s,id,type,amount,note=''){
  const n=s.financeJournal?.length??0;prev(s,id,type,amount,note);
  try{if(id===s.team&&s.financeJournal?.length>n&&Number.isFinite(s.today))s.financeJournal[s.financeJournal.length-1].d=s.today;}catch{}
})(postFinance);
function f613Dates(list){
  const out=[];let last=null;
  const first=list.find(e=>Number.isFinite(e.d)||/(\d{2})\/(\d{2})\/(\d{4})/.test(e.note??''));
  if(first){const m=/(\d{2})\/(\d{2})\/(\d{4})/.exec(first.note??'');last=Number.isFinite(first.d)?first.d:Date.UTC(+m[3],+m[2]-1,+m[1]);}
  for(const e of list){
    let d=Number.isFinite(e.d)?e.d:null;
    if(d==null){const m=/(\d{2})\/(\d{2})\/(\d{4})/.exec(e.note??'');if(m)d=Date.UTC(+m[3],+m[2]-1,+m[1]);}
    if(d==null){const m=/\b(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b/i.exec(e.note??'');
      if(m){const mi=F613_MI[m[1].toLowerCase()];d=Date.UTC(mi>=7?e.year:e.year+1,mi,1);}}
    if(d==null)d=last??Date.UTC(e.year,8,1);
    if(last!=null&&d<last&&!Number.isFinite(e.d))d=last;
    out.push(d);last=d;
  }
  return out;
}
const f613Mk=d=>{const x=new Date(d);return x.getUTCFullYear()*12+x.getUTCMonth();};
const f613MkName=(k,full)=>F613_MS[k%12]+(full?' '+Math.floor(k/12):'');
function f613Lab(t){return financeTypes[t]??t;}
function f613Data(id){
  const Y=state.year,acc=state.finances[id];
  const all=state.financeJournal.filter(e=>(e.team??id)===id);
  const J=all.filter(e=>e.year===Y),D=f613Dates(J);
  const JP=all.filter(e=>e.year===Y-1);
  const cm=f613Mk(state.today),pm=cm-1;
  const sum=(pred)=>{const o={};J.forEach((e,i)=>{if(e.type!=='opening'&&pred(D[i]))o[e.type]=(o[e.type]??0)+e.amount;});return o;};
  const thisM=sum(d=>f613Mk(d)===cm),lastM=sum(d=>f613Mk(d)===pm);
  const yr=acc.years[Y]??{},py=acc.years[Y-1]??null;
  const types=new Set([...Object.keys(yr),...Object.keys(py??{}),...Object.keys(thisM),...Object.keys(lastM)]);types.delete('opening');
  const sign=t=>{const v=yr[t]||py?.[t]||thisM[t]||lastM[t]||0;return v>=0?1:-1;};
  const S0=D.length?D[0]:Math.min(state.today,Date.UTC(Y,8,1));
  return {Y,acc,J,D,JP,cm,pm,thisM,lastM,yr,py,types:[...types],sign,S0};
}
function f613Pay(){
  const fam=owningClub(state.team),teams=new Set(reserveTeams(state.team)),rows=[];
  const loans=new Map((state.loans??[]).filter(l=>l.minutes===null).map(l=>[l.player,l]));
  for(const p of state.players){
    if(!p.wage||p.retired||p.team<0)continue;
    const loan=loans.get(p.id),share=loan?Math.round(p.wage*loan.share/100):p.wage;
    if(owningClub(p.team)===fam)rows.push({p,pay:share,g:loan?'in':p.team===fam?'A':'B',where:loan?'Emprestado pelo '+club(loan.parent):p.team===fam?'Equipa A':club(p.team)});
    if(loan&&owningClub(loan.parent)===fam&&p.wage-share>0)rows.push({p,pay:p.wage-share,g:'out',where:'Emprestado ao '+club(p.team)});
  }
  rows.sort((a,b)=>b.pay-a.pay);
  const coach=(state.coaches??[]).find(c=>c.user&&c.team===state.team)??(state.coaches??[]).find(c=>c.team===state.team);
  const total=rows.reduce((s,r)=>s+r.pay,0)+(coach?.wage??0);
  return {rows,coach,total,teams};
}
function f613Status(id){
  const bal=state.finances[id].balance,m=f613Pay().total||1,k=bal/m;
  return k>=12?['Segura','pos']:k>=6?['Estável','pos']:k>=2?['Em risco','warn']:['Crítica','neg'];
}
const f613Short=v=>{const a=Math.abs(v),s=v<0?'−':'';return a>=1e6?s+(a/1e6).toFixed(a>=1e7?0:1).replace('.',',')+' M€':a>=1e3?s+Math.round(a/1e3)+' mil €':s+Math.round(a)+' €';};
// gráfico de área; várias séries = empilhadas
function f613Chart(series,labels,{h=150,w=1500,cols=['#ffd56e'],zero=true,fs=14}={}){
  const n=labels.length;if(n<2)return '<p class="fx-empty">Ainda sem movimentos suficientes para o gráfico.</p>';
  const pad={l:fs*6.4,r:fs*1.2,t:fs,b:fs*2};
  const stack=series[0].map((_,i)=>series.reduce((a,s)=>a+s[i],0));
  let mx=zero?Math.max(0,...stack):Math.max(...stack),mn=zero?Math.min(0,...stack):Math.min(...stack);
  if(!zero){const sp=(mx-mn)||Math.abs(mx)*.05||1;mn-=sp*.2;mx+=sp*.2;}
  if(mx===mn)mx=mn+1;
  const X=i=>pad.l+(w-pad.l-pad.r)*i/(n-1),Y=v=>pad.t+(h-pad.t-pad.b)*(1-(v-mn)/(mx-mn));
  let s='<svg class="f613-ch" viewBox="0 0 '+w+' '+h+'">';
  const st=(mx-mn)/4,dec=st>=1e6?0:st>=1e5?1:st>=1e4?2:3;
  const fv=v=>Math.abs(v)>=1e6&&st<1e6?(v<0?'−':'')+(Math.abs(v)/1e6).toFixed(dec).replace('.',',')+' M€':f613Short(v);
  for(let k=0;k<=4;k++){const v=mn+(mx-mn)*k/4;s+='<line x1="'+pad.l+'" x2="'+(w-pad.r)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="#ffffff14"/><text x="'+(pad.l-8)+'" y="'+(Y(v)+4).toFixed(1)+'" fill="#8a93a6" font-size="'+fs+'" text-anchor="end">'+fv(v)+'</text>';}
  let lx=-1e9;labels.forEach((x,i)=>{if(x&&i<n-1&&i>0&&(X(i)-lx<fs*4.5||X(n-1)-X(i)<fs*3.5))return;if(x)lx=X(i);if(x)s+='<text x="'+X(i).toFixed(1)+'" y="'+(h-fs*.45)+'" fill="#8a93a6" font-size="'+fs+'" text-anchor="'+(i===0?'start':i===n-1?'end':'middle')+'">'+esc(x)+'</text>';});
  let base=series[0].map(()=>zero?0:mn);
  series.forEach((sr,si)=>{const top=sr.map((v,i)=>zero||si?base[i]+v:v);
    const pts=top.map((v,i)=>X(i).toFixed(1)+','+Y(v).toFixed(1)).join(' ')+' '+base.map((v,i)=>X(i).toFixed(1)+','+Y(v).toFixed(1)).reverse().join(' ');
    s+='<polygon points="'+pts+'" fill="'+cols[si%cols.length]+'" fill-opacity=".82"/>';base=top;});
  return s+'</svg>';
}
// saldo no fim de cada dia, de `from` a hoje
function f613Daily(F,from){
  const days=[],lab=[];let bal=F.J.length?F.J[0].balance-F.J[0].amount:F.acc.balance,i=0;
  for(let d=from;d<=state.today;d+=DAY){
    while(i<F.J.length&&F.D[i]<=d){bal=F.J[i].balance;i++;}
    days.push(bal);
    const x=new Date(d);lab.push(d===from?F613_MS[x.getUTCMonth()]+' '+x.getUTCFullYear():x.getUTCDate()===1?F613_MS[x.getUTCMonth()]:'');
  }
  if(lab.length>1)lab[lab.length-1]='Hoje';
  return {days,lab};
}
function f613Base(F){let b=null;F.J.forEach((e,i)=>{if(b==null&&e.type!=='opening')b=e.balance-e.amount;});return b??F.acc.balance;}
function f613MonthCum(F,sgn){
  const from=Date.UTC(new Date(state.today).getUTCFullYear(),new Date(state.today).getUTCMonth(),1),v=[],lab=[];let c=0,i=0;
  while(i<F.J.length&&F.D[i]<from)i++;
  for(let d=from;d<=state.today;d+=DAY){
    while(i<F.J.length&&F.D[i]<=d){const e=F.J[i];if(e.type!=='opening'&&Math.sign(e.amount)===sgn)c+=Math.abs(e.amount);i++;}
    v.push(c);lab.push(d===from?'1 '+F613_MS[new Date(d).getUTCMonth()]:'');
  }
  if(lab.length>1)lab[lab.length-1]='Hoje';
  return {v,lab};
}
function f613Det(F,sgn,n=4){
  const l=F.types.filter(t=>F.sign(t)===sgn).map(t=>[t,Math.abs(F.thisM[t]??0)]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1]);
  if(!l.length)return '<p class="fx-empty">Sem movimentos este mês.</p>';
  return '<div class="f613-det">'+l.slice(0,n).map(([t,v])=>'<div><span>'+esc(f613Lab(t))+'</span><b>'+cash(v)+'</b></div>').join('')+'</div>';
}
function f613Week(){
  try{const d=document.createElement('div');d.innerHTML=weekForecast();
    const t=[...d.querySelectorAll('.fx-tile')].map(x=>[x.querySelector('small')?.textContent??'',x.querySelector('b')?.textContent??'']);
    const head=d.querySelector('header small')?.textContent??'';
    return '<section class="fx-month"><header><span>Próxima semana</span><small>'+esc(head)+'</small></header><div class="f613-det">'+
      t.map(([a,b])=>'<div><span>'+esc(a)+'</span><b>'+esc(b)+'</b></div>').join('')+'</div><p class="f613-hint">Os jogos da semana, um a um, estão em <button class="plink" data-fin="bilhetes">Bilhetes</button>.</p></section>';
  }catch(e){console.error(e);return '';}
}
function f613Budget(){
  let h='';
  try{const b=trBudgetGet(),left=trBudgetLeft(),wt=trWageTotal(),pct=Math.min(100,Math.round(wt/Math.max(1,b.wage)*100));
    h+='<h4>Transferências</h4><div class="f613-v'+(left<0?' neg':'')+'">'+cash(left)+'</div><p>disponíveis de '+cash(b.transfer)+(b.earned?' + '+cash(b.earned)+' das vendas':'')+'</p><p>'+b.pct+'% do valor de cada venda volta ao orçamento.</p>'+
      '<h4>Salários da equipa A</h4><div class="f613-v'+(wt>b.wage?' neg':'')+'">'+cash(wt)+' /mês</div><div class="f613-bar"><i style="width:'+pct+'%"></i></div><p>limite da direção '+cash(b.wage)+' /mês · '+(wt<=b.wage?'margem '+cash(b.wage-wt):'acima do limite')+'</p>';
  }catch(e){console.error(e);}
  try{const s=pb47Cur();if(s){h+='<h4>Prémios coletivos</h4><p><b>'+(s.done?pb47LvName(s.lg)+' · '+pb47LvName(s.cp):'Por decidir')+'</b> · '+(s.paid?'pagos: '+cash(s.out?.total??0):s.done?'campeonato '+cash(pb47Amt(s.base,'lg',s.lg))+' · taças '+cash(pb47Amt(s.base,'cp',s.cp))+' cada · pagos no fim da época':'decide na mensagem do Portal')+'</p>';}}catch{}
  try{const s=ixState(),wait=s.boardNext&&state.today<s.boardNext;
    h+='<button class="f613-btn" data-ix-board="salarios"'+(wait?' disabled title="Próxima reunião possível a '+shortDate(s.boardNext)+'"':'')+'>Pedir à direção mais verba para salários</button>'+(wait?'<p class="f613-hint">Próxima reunião possível a '+shortDate(s.boardNext)+'.</p>':'');}catch{}
  return '<section class="fx-month"><header><span>Orçamentos</span><small>época '+state.year+'/'+String(state.year+1).slice(-2)+'</small></header><div class="f613-bud">'+h+'</div></section>';
}
function f613Resumo(id){
  const F=f613Data(id),{days,lab}=f613Daily(F,F.S0),base=f613Base(F);
  const net=o=>Object.entries(o).filter(([t])=>t!=='opening').reduce((a,[,v])=>a+v,0);
  const lucroE=net(F.yr),lucroM=net(F.thisM),lucroP=F.py?net(F.py):null;
  const low=days.length?Math.min(...days):F.acc.balance;
  const big=l=>'<div class="f613-big">'+l.map(([a,b,c])=>'<div><span>'+a+'</span><b class="'+(c??'')+'">'+b+'</b></div>').join('')+'</div>';
  const rc=f613MonthCum(F,1),dc=f613MonthCum(F,-1);
  const inM=Object.entries(F.thisM).filter(([t])=>F.sign(t)>0).reduce((a,[,v])=>a+Math.abs(v),0),outM=Object.entries(F.thisM).filter(([t])=>F.sign(t)<0).reduce((a,[,v])=>a+Math.abs(v),0);
  const pn=v=>v>0?'pos':v<0?'neg':'';
  return '<div class="f613-res"><div class="f613-col">'+
    '<section class="fx-month"><header><span>Saldo</span><small>dia a dia desde o início da época</small></header>'+big([['Saldo hoje',cash(F.acc.balance)],['Início da época',cash(base)],['Mais baixo',cash(low)]])+f613Chart([days],lab,{zero:false,cols:['#ffd56e']})+'</section>'+
    '<section class="fx-month"><header><span>Lucro / prejuízo</span><small>acumulado na época</small></header>'+big([['Este mês',cash(lucroM),pn(lucroM)],['Esta época',cash(lucroE),pn(lucroE)],['Última época',lucroP==null?'—':cash(lucroP),lucroP==null?'muted':pn(lucroP)]])+
      f613Chart([days.map(v=>v-base)],lab,{cols:[lucroE<0?'#ef6b6b':'#5fd38d']})+'</section>'+
    '<div class="f613-two"><section class="fx-month"><header><span>Receitas este mês</span><small>'+cash(inM)+'</small></header>'+f613Chart([rc.v],rc.lab,{h:120,w:1000,fs:17,cols:['#5fd38d']})+f613Det(F,1,3)+'</section>'+
      '<section class="fx-month"><header><span>Despesas este mês</span><small>'+cash(outM)+'</small></header>'+f613Chart([dc.v],dc.lab,{h:120,w:1000,fs:17,cols:['#ef6b6b']})+f613Det(F,-1,3)+'</section></div>'+
    '</div><div class="f613-col">'+f613Budget()+f613Week()+'</div></div>';
}
function f613Flow(id,sgn){
  const F=f613Data(id),list=F.types.filter(t=>F.sign(t)===sgn);
  const abs=(o,t)=>Math.abs(o?.[t]??0);
  const tot=o=>o?list.reduce((a,t)=>a+abs(o,t),0):null;
  const sY=list.map(t=>[t,abs(F.yr,t)]).sort((a,b)=>b[1]-a[1]||abs(F.py,b[0])-abs(F.py,a[0]));
  const col=new Map(sY.map(([t],i)=>[t,F613_COL[i%F613_COL.length]]));
  // gráfico mês a mês (início de cada mês + hoje), empilhado
  const k0=f613Mk(F.S0),pts=[];for(let k=k0+1;k<=F.cm;k++)pts.push(Date.UTC(Math.floor(k/12),k%12,1));pts.push(state.today+DAY);
  const series=sY.map(([t])=>{let c=0,i=0;return [0,...pts.map(p=>{while(i<F.J.length&&F.D[i]<p){const e=F.J[i];if(e.type===t)c+=Math.abs(e.amount);i++;}return c;})];});
  const labels=[f613MkName(k0,true),...pts.slice(0,-1).map(p=>f613MkName(f613Mk(p))),'Hoje'];
  const chart=sY.length?f613Chart(series,labels,{h:220,w:1500,fs:13,cols:sY.map(([t])=>col.get(t))}):'';
  const head=sgn>0?['Receita total','tudo o que entrou']:['Gasto total','tudo o que saiu'];
  const c=v=>v==null?'<span class="muted">—</span>':cash(v);
  // salários: jogadores / treinador
  const split=(arr,dates,pred)=>{const o={j:0,t:0};arr.forEach((e,i)=>{if(e.type==='payroll'&&pred(dates?dates[i]:0))o[/treinador/i.test(e.note??'')?'t':'j']+=Math.abs(e.amount);});return o;};
  let sub='';
  if(sgn<0&&list.includes('payroll')){
    const DP=f613Dates(F.JP),m=split(F.J,F.D,d=>f613Mk(d)===F.cm),l=split(F.J,F.D,d=>f613Mk(d)===F.pm),y=split(F.J,null,()=>true),p=F.JP.length?split(F.JP,DP,()=>true):null;
    sub='<tr class="f613-sub"><td>Jogadores</td><td class="r">'+cash(m.j)+'</td><td class="r">'+cash(l.j)+'</td><td class="r">'+cash(y.j)+'</td><td class="r">'+c(p?.j)+'</td></tr>'+
      '<tr class="f613-sub"><td>Treinador</td><td class="r">'+cash(m.t)+'</td><td class="r">'+cash(l.t)+'</td><td class="r">'+cash(y.t)+'</td><td class="r">'+c(p?.t)+'</td></tr>';
  }
  const rows=sY.map(([t])=>'<tr><td><i class="f613-dot" style="background:'+col.get(t)+'"></i>'+esc(f613Lab(t))+'</td><td class="r">'+cash(abs(F.thisM,t))+'</td><td class="r">'+cash(abs(F.lastM,t))+'</td><td class="r">'+cash(abs(F.yr,t))+'</td><td class="r">'+(F.py?cash(abs(F.py,t)):'<span class="muted">—</span>')+'</td></tr>'+(t==='payroll'?sub:'')).join('');
  return '<section class="fx-month f613-flow"><div class="f613-sum"><div class="t"><b>'+head[0]+'</b><span>'+head[1]+'</span></div>'+
    [['Este mês',tot(F.thisM)],['Último mês',tot(F.lastM)],['Esta época',tot(F.yr)],['Última época',tot(F.py)]].map(([a,v])=>'<div><span>'+a+'</span><b>'+c(v)+'</b></div>').join('')+'</div>'+
    chart+(sY.length?'<div class="f613-lg">'+sY.map(([t])=>'<span><i class="f613-dot" style="background:'+col.get(t)+'"></i>'+esc(f613Lab(t))+'</span>').join('')+'</div>':'')+
    '<div class="scroll"><table class="fx-table"><thead><tr><th>Detalhe</th><th class="r">Este mês</th><th class="r">Último mês</th><th class="r">Esta época</th><th class="r">Última época</th></tr></thead><tbody>'+
    (rows||'<tr><td colspan="5" class="muted">'+(sgn>0?'Ainda sem receitas.':'Ainda sem despesas.')+'</td></tr>')+'</tbody></table></div></section>';
}
function f613Salarios(){
  const P=f613Pay(),tot=P.total||1,pct=v=>(Math.round(v/tot*1000)/10).toLocaleString('pt-PT')+'%';
  const prem=p=>[p.goalBonus?'golo '+cash(p.goalBonus):'',p.appBonus?'jogo '+cash(p.appBonus):''].filter(Boolean).join(' · ')||'<span class="muted">—</span>';
  const row=r=>'<tr><td>'+playerLink(r.p)+'</td><td>'+esc(r.p.role==='GR'?'Guarda-redes':String(r.p.role??'').replace(/([a-z])([A-Z])/g,'$1/$2').replace('Medio','Médio').replace('Avancado','Avançado'))+'</td><td>'+esc(r.where)+'</td><td class="r">'+cash(r.pay)+'</td><td class="r">'+cash(r.pay*11)+'</td><td>'+prem(r.p)+'</td><td>'+esc(contractLabel(r.p))+'</td><td class="r">'+pct(r.pay)+'</td></tr>';
  const grp=[['A','Equipa A'],['B','Equipas B'],['in','Emprestados ao clube'],['out','Emprestados (parte paga pelo clube)']].map(([g,n])=>{const l=P.rows.filter(r=>r.g===g);if(!l.length)return '';const v=l.reduce((a,r)=>a+r.pay,0);
    return '<tr class="f613-tot"><td>'+n+' ('+l.length+')</td><td></td><td></td><td class="r">'+cash(v)+'</td><td class="r">'+cash(v*11)+'</td><td></td><td></td><td class="r">'+pct(v)+'</td></tr>';}).join('')+
    (P.coach?'<tr class="f613-tot"><td>Treinador</td><td></td><td></td><td class="r">'+cash(P.coach.wage)+'</td><td class="r">'+cash(P.coach.wage*11)+'</td><td></td><td></td><td class="r">'+pct(P.coach.wage)+'</td></tr>':'')+
    '<tr class="f613-tot f613-all"><td>Total</td><td></td><td></td><td class="r">'+cash(P.total)+'</td><td class="r">'+cash(P.total*11)+'</td><td></td><td></td><td class="r">100%</td></tr>';
  const table='<section class="fx-month"><header><span>Salários</span><small>pagos pelo clube · por época = 11 meses (julho é férias)</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Equipa</th><th class="r">Salário /mês</th><th class="r">Por época</th><th>Prémios</th><th>Contrato até</th><th class="r">% da folha</th></tr></thead><tbody>'+
    P.rows.map(row).join('')+grp+'</tbody></table></div></section>';
  let side='';
  try{const b=trBudgetGet(),wt=trWageTotal(),p=Math.min(100,Math.round(wt/Math.max(1,b.wage)*100));
    const ends=new Map();for(const r of P.rows)if(r.g==='A'||r.g==='B'){const k=r.p.contractEnd;const o=ends.get(k)??{n:0,v:0};o.n++;o.v+=r.pay;ends.set(k,o);}
    const el=[...ends].sort((a,b)=>a[0]-b[0]).slice(0,3).map(([k,o])=>'<p>'+(k===state.year?'Fim desta época':k+'/'+(k+1))+' · '+o.n+(o.n===1?' jogador':' jogadores')+' · '+cash(o.v)+' /mês</p>').join('');
    const top=P.rows[0];
    side='<section class="fx-month"><header><span>Folha salarial</span></header><div class="f613-bud"><h4>Total por mês</h4><div class="f613-v">'+cash(P.total)+'</div>'+
      '<h4>Equipa A face ao limite</h4><div class="f613-v'+(wt>b.wage?' neg':'')+'">'+cash(wt)+'</div><div class="f613-bar"><i style="width:'+p+'%"></i></div><p>limite da direção '+cash(b.wage)+' /mês</p>'+
      (el?'<h4>Contratos a acabar</h4>'+el:'')+(top?'<h4>Maior salário</h4><p>'+cash(top.pay)+' · '+esc(top.p.name)+'</p>':'')+'</div></section>';
  }catch(e){console.error(e);}
  return '<div class="f613-res"><div class="f613-col">'+table+'</div><div class="f613-col">'+side+'</div></div>';
}
function f613Proj(id){
  const F=f613Data(id),Y=F.Y,P=f613Pay();
  const E=Date.UTC(Y+1,5,30),el=Math.max(30,(state.today-F.S0)/DAY),rem=Math.max(0,(E-state.today)/DAY);
  let inc=0,oth=0,pay=0;
  for(const [t,v] of Object.entries(F.yr)){if(F613_TRANSFER.has(t))continue;if(t==='payroll')pay+=-v;else if(v>0)inc+=v;else oth+=-v;}
  let mLeft=0;{const k1=f613Mk(state.today)+1,k2=(Y+1)*12+5;for(let k=k1;k<=k2;k++)if(k%12!==6)mLeft++;}
  const incY=inc+inc/el*rem,othY=oth+oth/el*rem,payY=pay+P.total*mLeft;
  const bal0=F.acc.balance,endY=bal0+inc/el*rem-oth/el*rem-P.total*mLeft;
  let b=null;try{b=trBudgetGet();}catch{}
  const cols=[{lab:Y,saldo:endY,rec:incY,desp:payY+othY,sal:payY,tr:b?b.transfer+(b.earned??0):null}];
  const incF=inc/el*335,othF=oth/el*335;let s=endY;
  for(const S of [Y+1,Y+2]){
    const wage=P.rows.filter(r=>r.p.contractEnd>=S||r.g==='out').reduce((a,r)=>a+r.pay,0)+(P.coach?.wage??0);
    const salS=wage*11,desp=salS+othF,start=s;s+=incF-desp;
    cols.push({lab:S,saldo:s,rec:incF,desp,sal:salS,tr:Math.max(0,Math.round(start*.3/1000)*1000)});
  }
  cols.forEach(c=>c.gan=c.rec-c.desp);
  const rows=[['Saldo','saldo','#ffd56e',false],['Receita (sem transferências)','rec','#38bdf8',false],['Despesas','desp','#ef6b6b',true],['Ganho / (perda)','gan','#a78bfa',false],['Total em salários','sal','#f472b6',true],['Orçamento de transferências','tr','#5fd38d',false]];
  const ep=y=>y+'/'+String(y+1).slice(-2);
  const val=v=>v==null?'—':v<0?'('+f613Short(-v)+')':f613Short(v);
  const html=rows.map(([n,k,col,inv])=>{
    const vs=cols.map(c=>c[k]);
    const cells=vs.map((v,i)=>{let a='';if(i&&v!=null&&vs[i-1]!=null&&Math.abs(v-vs[i-1])>Math.max(500,Math.abs(vs[i-1])*.005)){const up=v>vs[i-1],good=inv?!up:up;a='<span class="'+(good?'pos':'neg')+'">'+(up?'▲':'▼')+'</span> ';}
      return '<div><b class="'+(v!=null&&v<0?'neg':'')+'">'+a+val(v)+'</b></div>';}).join('');
    return '<div class="f613-proj"><div>'+(vs.some(v=>v==null)?'':f613Chart([vs],cols.map(c=>ep(c.lab)),{h:84,w:480,fs:11,cols:[col]}))+'</div><div><b>'+n+'</b></div>'+cells+'</div>';
  }).join('');
  return '<section class="fx-month"><header><span>Projeção</span><small>se tudo continuar como até agora</small></header>'+
    '<div class="f613-proj f613-ph"><div>Evolução</div><div>Área</div>'+cols.map(c=>'<div>Fim da época '+ep(c.lab)+'</div>').join('')+'</div>'+html+
    '<p class="f613-hint">Estimativa: receitas e despesas ao ritmo desta época, salários dos contratos assinados (quem acaba contrato deixa de contar, por isso os salários descem), sem compras, vendas nem renovações novas. O orçamento de transferências das épocas seguintes é 30% do saldo no início de cada época. Muda com cada contratação, venda ou renovação.</p></section>';
}
function f613Extrato(id,account){
  const all=state.financeJournal.filter(e=>(e.team??id)===id);
  const byY=new Map();for(const e of all){const l=byY.get(e.year)??[];l.push(e);byY.set(e.year,l);}
  const dated=[];for(const [y,l] of byY){const D=f613Dates(l);l.forEach((e,i)=>dated.push([e,D[i]]));}
  const f=F613.ex,list=dated.filter(([e])=>f==='all'||(f==='in'?e.amount>0&&e.type!=='opening':e.amount<0)).reverse();
  const sw='<div class="fx-switch f613-ex">'+[['all','Tudo'],['in','Receitas'],['out','Despesas']].map(([k,v])=>'<button data-f613x="'+k+'"'+(f===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const summary=l=>l.map(([type,amount])=>'<div class="fin-row"><span>'+esc(f613Lab(type))+'</span><b class="'+(amount>=0?'pos':'neg')+'">'+cash(amount)+'</b></div>').join('');
  const history=Object.keys(account.years).map(Number).filter(y=>y!==state.year).sort((a,b)=>b-a)
    .map(y=>'<details class="fixture"><summary>'+y+'/'+(y+1)+'</summary>'+summary(Object.entries(account.years[y]))+'</details>').join('');
  return '<section class="fx-month"><header><span>Extrato do clube</span><small>'+sw+'</small></header>'+(list.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Data</th><th>Movimento</th><th class="r">Valor</th><th class="r">Saldo</th></tr></thead><tbody>'+
    list.map(([e,d])=>'<tr><td>'+shortDate(d)+'/'+new Date(d).getUTCFullYear()+'</td><td>'+esc(f613Lab(e.type))+(e.note?' · '+esc(e.note):'')+'</td><td class="r '+(e.amount>=0?'pos':'neg')+'">'+cash(e.amount)+'</td><td class="r">'+cash(e.balance)+'</td></tr>').join('')+'</tbody></table></div>':'<p class="fx-empty">Sem movimentos.</p>')+'</section>'+
    (history?'<section class="fx-month"><header><span>Épocas anteriores</span></header><div class="fin-list">'+history+'</div></section>':'');
}
finances=function(){
  const id=state.team;financeTeam=null;
  if(finView==='semana')finView='bilhetes';
  if(!F613_TABS.some(([k])=>k===finView))finView='resumo';
  const account=state.finances[id],totals=account.years[state.year]??{};
  const activity=Object.entries(totals).filter(([code])=>code!=='opening');
  const income=activity.reduce((s,[,a])=>s+Math.max(0,a),0),expenses=activity.reduce((s,[,a])=>s+Math.max(0,-a),0);
  const tint=crestTint(id).club;
  const sw='<div class="fx-switch fin-switch">'+F613_TABS.map(([k,v])=>'<button data-fin="'+k+'"'+(finView===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  let st=['—',''];try{st=f613Status(id);}catch(e){console.error(e);}
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(id,64)+'<div><span class="fx-kicker">Finanças · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span><h2>'+esc(club(id))+'</h2>'+
    '<p class="f613-st">Situação financeira: <b class="'+st[1]+'">'+st[0]+'</b></p>'+sw+'</div></div>'+
    '<div class="fx-tiles"><div class="fx-tile"><b>'+cash(account.balance)+'</b><small>Saldo</small></div><div class="fx-tile"><b>'+cash(income)+'</b><small>Receitas da época</small></div><div class="fx-tile d"><b>'+cash(expenses)+'</b><small>Despesas da época</small></div></div></section>';
  let body='';
  try{
    if(finView==='patrocinio')body=sponsorPanel(id);
    else if(finView==='bilhetes'){
      const att=homeAttendance(id),arena=clubArenas.get(id);
      body='<div class="ck-grid f613-bil">'+ticketControls()+'<section class="fx-month"><header><span>Bilheteira em casa</span></header>'+clubRows([
        ['Pavilhão',esc(arena?.name??'Por confirmar')],['Lugares',arena?.capacity?arena.capacity.toLocaleString('pt-PT'):'Estimada'],['Preço atual',cash(ticketPrice(id))],
        ['Média de espectadores',att?att.att.toLocaleString('pt-PT'):'Ainda sem jogos em casa'],['Ocupação média',att?att.fill+'%':'—']])+'</section></div>'+
        '<div class="fin-week f613-bilw">'+weekForecast()+'</div>'+gameAccounts(id);
    }
    else if(finView==='receitas')body=f613Flow(id,1);
    else if(finView==='despesas')body=f613Flow(id,-1);
    else if(finView==='salarios')body=f613Salarios();
    else if(finView==='projecao')body=f613Proj(id);
    else if(finView==='extrato')body=f613Extrato(id,account);
    else body=f613Resumo(id);
  }catch(e){console.error(e);body='<p class="fx-empty">Não foi possível mostrar esta página.</p>';}
  return '<div class="fx-page fin-page f613">'+hero+body+'</div>';
};
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-f613x]');if(!b||!state)return;
  e.preventDefault();e.stopPropagation();F613.ex=b.dataset.f613x;render();
},true);
"""

CSS = """.f613-st{margin:2px 0 6px;color:var(--muted)}.f613-st b.pos{color:#7be0a0}.f613-st b.warn{color:#ffd56e}.f613-st b.neg{color:#ff8f8f}
.f613 .fin-switch{flex-wrap:wrap}
.f613-res{display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:12px;align-items:start}
.f613-col{display:flex;flex-direction:column;gap:12px;min-width:0}.f613-col>.fx-month{margin:0}
.f613-two{display:grid;grid-template-columns:1fr 1fr;gap:12px}.f613-two>.fx-month{margin:0}
.f613-bil{margin-bottom:6px!important}.f613-bilw{margin-bottom:0!important}.f613-bilw+.panel{margin-top:4px!important}.f613-bilw+.panel h2{margin-bottom:4px!important}.f613-bilw+.panel .scroll{max-height:110px!important}
.f613-big{display:flex;gap:34px;padding:10px 16px 0}.f613-big span{display:block;font-size:.7rem;color:var(--muted);font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.f613-big b{font-size:1.2rem}.f613 .pos{color:#7be0a0}.f613 .neg{color:#ff8f8f}
svg.f613-ch{display:block;width:100%;height:auto;padding:0 8px 4px;box-sizing:border-box}
.f613-det{padding:4px 14px 12px}.f613-det div{display:flex;justify-content:space-between;gap:10px;padding:5px 8px;border-radius:5px}
.f613-det div:nth-child(odd){background:#ffffff06}.f613-det div span{color:var(--muted)}
.f613-bud{padding:4px 16px 14px}.f613-bud h4{margin:12px 0 2px;font-size:.72rem;letter-spacing:.07em;color:var(--muted);text-transform:uppercase}
.f613-bud p{margin:2px 0;color:#c8cfdc}.f613-v{font-size:1.2rem;font-weight:800;color:#ffd56e}.f613-v.neg{color:#ff8f8f}
.f613-bar{height:8px;border-radius:6px;background:#ffffff14;overflow:hidden;margin:6px 0 2px}.f613-bar i{display:block;height:100%;background:linear-gradient(90deg,#5fd38d,#ffd56e)}
.f613-btn{margin-top:12px;padding:7px 12px;border-radius:8px;border:1px solid #ffd56e88;background:transparent;color:#ffd56e;font-weight:700;cursor:pointer}
.f613-btn[disabled]{opacity:.5;cursor:default}
.f613-hint{margin:0;padding:4px 16px 12px;color:var(--muted);font-size:.85rem}
.f613-sum{display:grid;grid-template-columns:1.4fr repeat(4,1fr);align-items:center;padding:12px 18px;border-bottom:1px solid #ffffff14}
.f613-sum span{display:block;font-size:.7rem;color:var(--muted);font-weight:700;letter-spacing:.06em;text-transform:uppercase}.f613-sum b{font-size:1.1rem}
.f613-sum .t span{text-transform:none;letter-spacing:0;font-weight:400}
.f613-lg{display:flex;flex-wrap:wrap;gap:4px 16px;padding:0 16px 10px;color:#c8cfdc;font-size:.85rem}
.f613-dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:8px;vertical-align:-1px}
.f613 .fx-table th.r,.f613 .fx-table td.r{text-align:right}
tr.f613-sub td:first-child{padding-left:34px;color:var(--muted)}
tr.f613-tot td{font-weight:800;border-top:1px solid #ffffff22}tr.f613-all td{color:#ffd56e}
.f613-proj{display:grid;grid-template-columns:480px 1.3fr 1fr 1fr 1fr;align-items:center;border-bottom:1px solid #ffffff0d}
.f613-proj>div{padding:2px 12px}
.f613-ph{font-size:.75rem;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.04em;padding:6px 0}
.f613-ex{vertical-align:middle}.f613-ex button{padding:3px 10px}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.13 aplicado: Finanças ao jeito do FM (Resumo, Receitas, Despesas, Salários, Patrocínio, Bilhetes, Projeção, Extrato)")
