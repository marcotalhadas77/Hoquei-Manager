"""V5.85 · OK Liga: série 9.º × 10.º e datas reais do play-off do título
(prévia `versoes/previa_okliga_9_10.html`; utilizador: «A, série + datas»).

Regulamento RFEP 2026/27 (cap. 9, OK Liga Masculina):
- o 9.º e o 10.º da fase regular jogam um play-off a 3 jogos para decidir quem fica em 9.º; vantagem de casa do 9.º;
  só quando há uma vaga europeia em disputa entre os dois; jogos a 01/05, 15/05 e 05/06/2027.
- meias-finais do título a 04, 06, 08, 13 e 15/06; final a 18, 20, 25, 27 e 29/06 (o jogo tinha datas aproximadas).

No jogo a série usa o motor das eliminatórias (IT59, chave `ok9`): à melhor de 3, jogos 1 e 3 em casa do 9.º, cada jogo com
vencedor (prolongamento e penáltis). Joga-se só se o 9.º e o 10.º (sem equipas B) derem provas europeias diferentes com as
vagas de Espanha desta época (`w79Quotas`: hoje 4 Liga dos Campeões, 5 WSE Cup, 1 WSE Trophy → 9.º WSE Cup, 10.º Trophy).
Se o 10.º ganhar, troca com o 9.º na classificação final (`table(1)`), que é a que dá as vagas europeias da época seguinte.
Ativa só em épocas começadas com esta versão (`state.ok85s`).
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
// ===== V5.85 · OK Liga: série 9.º × 10.º (vaga europeia) e datas reais do play-off do título =====
// datas reais 2026/27 (RFEP): meias 04/06/08/13/15-06, final 18/20/25/27/29-06
try{
  const c85=PL55.find(c=>c.g===1);
  if(c85){c85.D[1]=['2027-06-04','2027-06-06','2027-06-08','2027-06-13','2027-06-15'];
    c85.D[2]=['2027-06-18','2027-06-20','2027-06-25','2027-06-27','2027-06-29'];PL55C.days.clear();}
}catch(e){console.error(e);}
const OK85_G=1,OK85_ES=1;
IT59_LBL.ok9='Play-off do 9.º lugar da OK Liga';
IT59_K[IT59_LBL.ok9]='ok9';
IT59_ORDER.push('ok9');
IT59_S.ok9=[{name:'Série 9.º × 10.º',t:'bo',W:2,H:[1,0,1],D:['2027-05-01','2027-05-15','2027-06-05']}];
function ok85Active(){return !!state&&state.ok85s===state.year&&Array.isArray(state.groups?.[OK85_G]);}
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(s&&Array.isArray(s.groups?.[OK85_G]))s.ok85s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// prova europeia que cada lugar da OK Liga dá com as vagas de Espanha desta época (sem equipas B)
const OK85_COMP=['Liga dos Campeões','WSE Cup','WSE Trophy'];
function ok85Spot(id,rows){
  let n=[4,5,1];
  try{const Q=w79Quotas(state.year,state);if(Array.isArray(Q))n=[0,1,2].map(k=>Q[k]?.[OK85_ES]??0);}catch(e){console.error(e);}
  const i=rows.filter(x=>!parentOf.has(x)).indexOf(id);if(i<0)return null;
  let acc=0;for(let k=0;k<3;k++){acc+=n[k];if(i<acc)return OK85_COMP[k];}
  return null;
}
function ok85Create(){
  if(!ok85Active())return null;
  const c=PL55.find(x=>x.g===OK85_G);if(!c||!pl55Ready(c))return null;
  const rows=table(OK85_G).map(r=>r.id),t9=rows[8],t10=rows[9];
  if(t9==null||t10==null)return it59Put('ok9',{y:state.year,k:'ok9',none:true,done:true});
  const p9=ok85Spot(t9,rows),p10=ok85Spot(t10,rows);
  if(parentOf.has(t9)||parentOf.has(t10)||p9===p10)
    return it59Put('ok9',{y:state.year,k:'ok9',none:true,done:true,seeds:[t9,t10],why:p9?'Os dois lugares dão a mesma prova europeia ('+p9+').':'Nem o 9.º nem o 10.º têm vaga europeia.'});
  const o=it59Make('ok9',[t9,t10],[it59Ser(0,0,t9,t10,1,2)]);
  o.lab={[t9]:'9.º',[t10]:'10.º'};o.prize=[p9,p10];
  o.sh=it59Shift(o,IT59_S.ok9[0].D[0]);
  return it59Put('ok9',o);
}
it59Create=(prev=>function(k){
  if(k!=='ok9')return prev(k);
  try{return ok85Create();}catch(e){console.error(e);return it59Put('ok9',{y:state.year,k:'ok9',none:true,done:true});}
})(it59Create);
it59Done=(prev=>function(){
  const r=prev();
  if(!r||!ok85Active())return r;
  const o=it59Get('ok9');return !!o&&(o.none||o.done);
})(it59Done);
// --- notícias ---
function ok85Near(o){const me=state.team;return (o.seeds??[]).includes(me)||clubs[me]?.country===OK85_ES||membership(state.groups,me)===OK85_G;}
function ok85News(o,subj,text,mine,team){try{if(mine||ok85Near(o))pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??o.seeds?.[0]),subj,text});}catch(e){console.error(e);}}
function ok85Prize(o,i){const p=o.prize?.[i];return p?' ('+p+' na próxima época)':' ';}
it59CreateNews=(prev=>function(k,o){
  if(k!=='ok9')return prev(k,o);
  if(!o)return;
  const me=state.team;
  if(o.none){if(o.seeds?.includes(me))ok85News(o,'OK Liga: sem série do 9.º lugar','Não há série 9.º × 10.º esta época. '+(o.why??'')+' A classificação fica como acabou a fase regular.',true);return;}
  const [a,b]=o.seeds,dd=iso=>calendarFormat.format(it59D(iso,o)).slice(0,5),D=IT59_S.ok9[0].D;
  ok85News(o,'OK Liga: série do 9.º lugar definida',
    'Acabou a fase regular da OK Liga. '+jrO(a,true)+' (9.º) e '+jrO(b)+' (10.º) jogam à melhor de 3 pelo 9.º lugar, que dá a '+o.prize[0]+'; quem perde fica com '+(o.prize[1]?'o '+o.prize[1]:'o 10.º lugar')+
    '. Jogos a '+dd(D[0])+', '+dd(D[1])+' e, se for preciso, '+dd(D[2])+'; '+jrO(a)+' joga em casa o 1.º e o 3.º.',o.seeds.includes(me));
})(it59CreateNews);
it59SerNews=(prev=>function(k,o,s){
  if(k!=='ok9')return prev(k,o,s);
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const opp=s.a===me?s.b:s.a,my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa;
  if(s.w==null){
    const f=it59Next(k,s);if(!f)return;
    const d=calendarFormat.format(it59FixDay(f)).slice(0,5);
    ok85News(o,'Série do 9.º lugar: '+(my===op?'empatada '+my+'–'+op+' com '+jrO(opp):my>op?club(me)+' lidera por '+my+'–'+op:club(me)+' perde por '+my+'–'+op),
      'Série 9.º × 10.º da OK Liga frente '+jrAo(opp)+' (à melhor de 3). '+(my===1&&op===1?'Tudo se decide no 3.º jogo':'Próximo jogo')+' a '+d+', '+(f.home===me?'em casa':'fora')+'.',true);
    return;
  }
  const won=s.w===me;
  ok85News(o,club(me)+(won?' fica em 9.º na OK Liga':' fica em 10.º na OK Liga'),
    (won?'Venceu':'Perdeu')+' a série frente '+jrAo(opp)+' por '+my+'–'+op+' e fica com o '+(won?'9.º':'10.º')+' lugar'+(won?ok85Prize(o,0):ok85Prize(o,1)).trimEnd()+'.',true);
})(it59SerNews);
it59EndNews=(prev=>function(k,o){
  if(k!=='ok9')return prev(k,o);
  if(!o||o.none||o.champion==null)return;
  const me=state.team;if(o.champion===me||o.finalist===me)return;
  const s=o.st[0][0],w=Math.max(s.wa,s.wb),l=Math.min(s.wa,s.wb);
  ok85News(o,club(o.champion)+' fica com o 9.º lugar da OK Liga',jrO(o.champion,true)+' venceu a série frente '+jrAo(o.finalist)+' por '+w+'–'+l+'.',false,o.champion);
})(it59EndNews);
// --- classificação final: quem ganha a série fica em 9.º (dá as vagas europeias da época seguinte) ---
table=(prev=>function(group){
  const rows=prev(group);
  if(group!==OK85_G||!state)return rows;
  try{
    const o=it59Get('ok9');if(!o||o.none||!o.done||o.champion==null||o.champion!==o.seeds?.[1])return rows;
    const i=rows.findIndex(r=>r.id===o.seeds[0]),j=rows.findIndex(r=>r.id===o.seeds[1]);
    if(i<0||j<0||j<i)return rows;
    const out=rows.slice();[out[i],out[j]]=[out[j],out[i]];return out;
  }catch(e){console.error(e);return rows;}
})(table);
// --- página da OK Liga: nota e quadro da série ---
es56Note=(prev=>function(g){
  const t=prev(g);
  if(g!==OK85_G||!ok85Active())return t;
  return (t?t+' ':'')+'O 9.º e o 10.º jogam uma série à melhor de 3 pelo 9.º lugar quando os dois lugares dão provas europeias diferentes.';
})(es56Note);
standings=(prev=>function(){
  const out=prev();
  if(league!==OK85_G||compView==='hist'||!ok85Active())return out;
  try{
    const o=it59Get('ok9'),D=IT59_S.ok9[0].D,dd=iso=>calendarFormat.format(it59D(iso,o??{y:state.year})).slice(0,5);
    const prize=o?.prize?' Quem ganha fica em 9.º ('+o.prize[0]+'); quem perde fica em 10.º ('+(o.prize[1]??'sem Europa')+').':' Quem ganha fica em 9.º lugar.';
    const info='À melhor de 3: '+dd(D[0])+', '+dd(D[1])+' e '+dd(D[2])+' (se for preciso); jogos 1 e 3 em casa do 9.º.'+prize;
    if(o?.none){
      const why=o.why?esc(o.why)+' ':'';
      return out+'<section class="fx-month po54"><header><span>Série 9.º × 10.º</span><small>'+esc(info)+'</small></header><p class="fx-empty">Não se joga esta época. '+why+'</p></section>';
    }
    return out+it59BracketSection('ok9','Série 9.º × 10.º',info,'Fica definida no fim da fase regular, se houver vaga europeia em disputa.');
  }catch(e){console.error(e);return out;}
})(standings);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.85 aplicado: série 9.º × 10.º da OK Liga e datas reais do play-off do título")
