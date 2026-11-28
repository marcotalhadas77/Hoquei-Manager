"""V3.88 · A época começa a 01/09. Janelas de transferências por datas: 1 de agosto a 15 de outubro e 2 a 15 de janeiro.
Os outros clubes fazem negócios dentro das janelas; as transferências guardam o dia certo."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# a época (pré-época) começa a 1 de setembro
once("month===8&&day===1?Date.UTC(year,8,2):", "month===8&&day===1?Date.UTC(year,8,1):", "sep1")
# mercado dos outros clubes: deixa de ser nas jornadas 1 e 8 e passa para dentro das janelas (por datas)
once("if(state.round===1||state.round===8)simulateClubMarket();", "", "airounds")
# cada transferência guarda o dia
once("(state.transfers??=[]).push({year:state.year,round:state.round,player:p.id,seller,buyer,fee,years});",
     "(state.transfers??=[]).push({year:state.year,round:state.round,day:state.today,player:p.id,seller,buyer,fee,years});", "trday")
once("'<tr'+(m?' class=\"mine\"':'')+'><td>'+roundDate(t.round+1,t.year)",
     "'<tr'+(m?' class=\"mine\"':'')+'><td>'+(t.day?shortDate(t.day)+'/'+new Date(t.day).getUTCFullYear():roundDate(t.round+1,t.year))", "trdate")
once(".slice().reverse().sort((a,b)=>b.round-a.round);", ".slice().reverse().sort((a,b)=>(b.day??0)-(a.day??0)||b.round-a.round);", "trsort")

JS = r"""
// ===== V3.88 · Janelas de transferências =====
function marketWindowOn(day){
  const d=new Date(day),m=d.getUTCMonth(),dd=d.getUTCDate();
  if(m===7||m===8||(m===9&&dd<=15))return 1;        // 1 de agosto a 15 de outubro
  if(m===0&&dd>=2&&dd<=15)return 2;                  // 2 a 15 de janeiro
  return 0;
}
function windowOpen(){return state&&Number.isFinite(state.today)?marketWindowOn(state.today)>0:true;}
function marketWindowText(){
  if(!state)return '';
  const d=new Date(state.today),y=d.getUTCFullYear(),w=marketWindowOn(state.today);
  if(w===1)return 'Mercado aberto · 1.º período até 15/10';
  if(w===2)return 'Mercado aberto · janela de inverno até 15/01';
  const m=d.getUTCMonth();
  return 'Mercado fechado · abre a '+(m>=9||m===0?'02/01':'01/08');
}
// os outros clubes negoceiam uma vez em cada janela, num dia ao acaso dentro dela
function aiMarketDay(day){
  if(!state?.players)return;
  const w=marketWindowOn(day);if(!w)return;
  const y=new Date(day).getUTCFullYear(),key=state.year+'-'+w,plan=state.aiMarket??={};
  if(plan[key]==='done')return;
  if(plan[key]==null){
    const from=w===1?Math.max(day,Date.UTC(y,8,8)):Math.max(day,Date.UTC(y,0,4));
    const to=w===1?Date.UTC(y,9,10):Date.UTC(y,0,13);
    plan[key]=from+Math.floor(Math.random()*Math.max(1,Math.round((to-from)/DAY)+1))*DAY;
  }
  if(day>=plan[key]){
    plan[key]='done';
    try{simulateClubMarket();}catch(e){console.error(e);}
    pushNews({kind:'transfer',mine:false,team:state.team,text:w===1?'Mercado: os clubes reforçam-se para a nova época. Vê tudo em Mercado › Todas as transferências.':'Janela de inverno: os clubes fazem os últimos ajustes nos plantéis.'});
  }
  for(const k of Object.keys(plan))if(!k.startsWith(state.year+'-')&&!k.startsWith((state.year-1)+'-'))delete plan[k];
}
moodDay=(prev=>function(day){prev(day);try{aiMarketDay(day);}catch(e){console.error(e);}})(moodDay);
market=(prev=>function(){
  const open=windowOpen();
  return '<p class="mk-win '+(open?'on':'off')+'">'+esc(marketWindowText())+' · Períodos: 1 de agosto a 15 de outubro e 2 a 15 de janeiro</p>'+prev();
})(market);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.88 ===== */
.mk-win{margin:0 0 12px;padding:10px 14px;border-radius:12px;font-weight:700;background:#ffffff08;border-left:4px solid #ff8f8f}
.mk-win.on{border-left-color:#7be0a0}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
