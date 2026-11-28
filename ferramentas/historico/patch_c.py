import base64, pathlib, sys

SRC = pathlib.Path(r"C:\Users\CHIP7\Downloads\Hoquei_Manager_2026-27_V3.0.html")
OUT = pathlib.Path(sys.argv[1])
FONTS = pathlib.Path(r"C:\Users\CHIP7\AppData\Local\Temp\claude\3a385018a8360b33\8f696d1e-7805-448d-9753-3f7a305ad3cf\scratchpad\fonts\assets\fonts")

html = SRC.read_text(encoding="utf-8")

def replace_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    return text.replace(old, new)

def b64(name):
    return base64.b64encode((FONTS / name).read_bytes()).decode()

LATIN = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
LATIN_EXT = "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF"

CSS = """
/* ===== V3.1 · Proposta C «Clube em Casa»: área de trabalho clara, moldura escura e cor do clube gerido ===== */
@font-face{font-family:"Archivo";font-style:normal;font-weight:400 800;font-display:swap;src:url(data:font/woff2;base64,%LATIN%) format("woff2");unicode-range:%R_LATIN%}
@font-face{font-family:"Archivo";font-style:normal;font-weight:400 800;font-display:swap;src:url(data:font/woff2;base64,%LATIN_EXT%) format("woff2");unicode-range:%R_LATIN_EXT%}
:root{color-scheme:light;
  --bg:#f3f5f8;--card:#fff;--line:#dde3ea;--line-strong:#c9d2dd;--muted:#5b6879;--ink:#18202b;
  --frame:#141a23;--frame-ink:#c9d2de;--frame-dim:#8f9bad;--frame-line:#ffffff1f;
  --club:#2b3a4f;--club-ink:#fff;--club-text:#2b3a4f;--club-soft:#eef1f5;--accent:var(--club-text);
  --good:#1d7a46;--draw:#6f7a8a;--bad:#b3261e}
body{background:var(--bg);color:var(--ink);font:16px/1.5 "Archivo",system-ui,sans-serif}
body::before,body::after{display:none}
::selection{background:var(--club);color:var(--club-ink)}
a,a:visited{color:var(--club-text);text-underline-offset:.18em}
input,select{accent-color:var(--club)}
h2,h3{letter-spacing:-.01em;text-wrap:balance}
.panel{background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:0 1px 2px #18202b0f,0 4px 14px -8px #18202b1f}
.hero{background:var(--card)}
button,select,.file{background:#fff;border:1px solid var(--line-strong);color:var(--ink)}
button:hover:not(:disabled),.file:hover{border-color:var(--club);background:var(--club-soft)}
.primary,[aria-current=true]{background:var(--club);color:var(--club-ink);border-color:var(--club)}
.primary:hover:not(:disabled){background:var(--club);filter:brightness(1.08)}
button:focus-visible,select:focus-visible,input:focus-visible,.file:focus-within{outline:2px solid var(--club-text);outline-offset:2px}
th{color:var(--muted)}
tr.mine{color:var(--club-text);font-weight:700}
.eyebrow,small{color:var(--muted)}
.notice{color:var(--club-text);font-weight:600}
.level-arrow.up{color:var(--good)}.level-arrow.down{color:var(--bad)}
.medical-cross,.medical-badge{color:var(--bad)}
.sponsor-logo:not([hidden]){background:#fff;border:1px solid var(--line)}
.formation{background:var(--bg)}
.formation span{background:var(--card);border:1px solid var(--line)}
input[type=file]{display:block;position:absolute;width:1px;height:1px;opacity:0;overflow:hidden;clip-path:inset(50%)}
.file{position:relative}

/* Cabeçalho: banda escura, compacta durante a carreira */
header.game-header{background:var(--frame);color:var(--frame-ink);border:0;border-radius:14px;padding:16px 20px;align-items:center}
.game-header .eyebrow{display:none}
.game-header #identity{color:var(--frame-ink)}
.game-header button{background:#ffffff10;border-color:#ffffff33;color:#fff}
.game-header button:hover:not(:disabled){background:#ffffff1f;border-color:#ffffff66}
.game-header .primary{background:#ffffff10;border-color:#ffffff33;color:#fff;font-weight:600}
@media(max-width:760px){body.in-career .career-header{grid-row:auto;justify-self:start}}
.game-header button:focus-visible{outline-color:#fff}
body.in-career header.game-header{padding:10px 16px}
body.in-career .game-header>div:first-child{display:flex;align-items:center;gap:.6rem 1.2rem;flex-wrap:wrap;min-width:0}
body.in-career .game-brand{margin:0}
body.in-career .game-brand img{width:clamp(140px,14vw,190px)}
body.in-career #identity{font-size:.92rem;font-variant-numeric:tabular-nums}

/* Menu lateral agrupado */
.app-shell{display:grid;grid-template-columns:220px minmax(0,1fr);gap:20px;align-items:start;margin-top:16px}
.app-content{min-width:0}
.app-content>:first-child{margin-top:0}
nav.side-nav{position:sticky;top:16px;display:grid;gap:12px;margin:0;background:var(--frame);color:var(--frame-ink);border-radius:14px;padding:12px 10px 14px;max-height:calc(100vh - 32px);overflow:auto;scrollbar-width:thin;scrollbar-color:#ffffff33 transparent}
.side-club{display:flex;align-items:center;gap:10px;padding:4px 8px 12px;border-bottom:1px solid var(--frame-line);color:#fff;font-weight:800;line-height:1.2;overflow-wrap:anywhere}
.side-club img{width:38px;height:38px;object-fit:contain;flex:none}
.side-crest{width:28px;height:32px;border-radius:5px 5px 14px 14px;background:var(--club);flex:none}
.side-group{display:grid;gap:2px}
.side-group-label{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.1em;color:var(--frame-dim);padding:4px 10px}
.side-nav button{display:flex;justify-content:space-between;align-items:center;gap:8px;width:100%;text-align:left;background:none;border:0;border-radius:8px;color:var(--frame-ink);padding:8px 10px;font-weight:500}
.side-nav button:hover:not(:disabled){background:#ffffff14;color:#fff}
.side-nav button[aria-current=page]{background:var(--club);color:var(--club-ink);font-weight:700}
.side-nav button:focus-visible{outline:2px solid #fff;outline-offset:-2px}
.side-badge{min-width:22px;padding:1px 7px;border-radius:99px;background:#ffd7d3;color:#6b1610;font-size:12px;font-weight:800;text-align:center}
@media(max-width:900px){
  .app-shell{grid-template-columns:minmax(0,1fr);gap:14px}
  nav.side-nav{top:0;z-index:5;display:flex;flex-wrap:nowrap;gap:4px;overflow-x:auto;max-height:none;padding:6px;border-radius:12px}
  .side-club,.side-group-label{display:none}
  .side-group{display:flex;flex-wrap:nowrap;gap:2px;flex:none}
  .side-group+.side-group{border-left:1px solid var(--frame-line);padding-left:4px}
  .side-nav button{white-space:nowrap;width:auto}
}

/* Gabinete */
.office-top{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:16px;align-items:start;margin:0 0 16px}
.office-top>.panel{margin:0}
.office-next{background:var(--club-soft);border-color:color-mix(in srgb,var(--club) 30%,var(--line))}
.office-next .score{font-size:clamp(26px,3.2vw,40px);letter-spacing:-.02em;line-height:1.1;margin:8px 0 6px}
.office-next p{margin:.2rem 0}
.office-form{display:flex;align-items:center;gap:10px;margin:12px 0 16px;flex-wrap:wrap}
.office-form>span{font-size:13px;color:var(--muted)}
.office-form ol{display:flex;gap:4px;list-style:none;margin:0;padding:0}
.office-form li{width:26px;height:26px;border-radius:6px;display:grid;place-items:center;font-size:12px;font-weight:800;color:#fff}
.form-v{background:var(--good)}.form-e{background:var(--draw)}.form-d{background:var(--bad)}
.office-numbers{padding:14px 20px}
.office-numbers dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px 24px;margin:0}
.office-numbers dt{font-size:13px;color:var(--muted)}
.office-numbers dd{margin:2px 0 0;font-size:1.15rem;font-weight:700;font-variant-numeric:tabular-nums}
@media(max-width:900px){.office-top{grid-template-columns:minmax(0,1fr)}}

/* Ecrã de jogo no tema claro */
.match-feed .fixture.report-goal{background:var(--club-soft);color:var(--ink);border:1px solid color-mix(in srgb,var(--club) 30%,var(--line));border-radius:8px}
.report-goal .goal-heading{color:var(--club-text);font-weight:700}
.latest-action{background:var(--card);border-color:var(--line-strong)}
.latest-action.is-goal{border-color:#d9a21b;background:#fff8e6}
.latest-action.is-goal .goal-heading{color:#7a5300}
.latest-action.is-save{border-color:#4aa3c0;background:#eef8fb}
.latest-action.is-save>strong{color:#0e5f78}
.rink-control{background:var(--card);border-color:var(--line-strong)}
.control-teams span:first-child strong{color:#1f5fa8}
.control-teams span:last-child strong{color:#8a4c12}
.chance-panel{border-color:var(--line-strong)}
.chance-goal{color:#eef3f8}
"""
CSS = (CSS.replace("%LATIN%", b64("archivo-latin.woff2"))
          .replace("%LATIN_EXT%", b64("archivo-latin-ext.woff2"))
          .replace("%R_LATIN%", LATIN).replace("%R_LATIN_EXT%", LATIN_EXT))

# 1) CSS no fim do <style> do <head>
html = replace_once(html, "</style>\n</head>", CSS + "</style>\n</head>", "css")

# 2) Título da versão
html = replace_once(html, "<title>Hoquei Manager 2026 — By Marco Talhadas</title>",
                    "<title>Hoquei Manager 2026 — By Marco Talhadas</title>", "title")

# 3) Navegação: separadores -> menu lateral
OLD_NAV = """  $('app').innerHTML='<nav aria-label="Gestão da equipa">'+tabs.map((name,i)=>'<button data-act="tab" data-id="'+i+'" aria-current="'+(name===tab)+'">'+name+(name==='Treinador'&&state.coach.offers.length?' ('+state.coach.offers.length+')':'')+'</button>').join('')+'</nav>'+[center,plantel,finances,standings,nationalCups,international,world,europa,america,market,coachView,clubRankingPanel][tabs.indexOf(tab)]();"""
NEW_NAV = """  $('app').innerHTML='<div class="app-shell">'+sideNav()+'<div class="app-content">'+[center,plantel,finances,standings,nationalCups,international,world,europa,america,market,coachView,clubRankingPanel][tabs.indexOf(tab)]()+'</div></div>';"""
html = replace_once(html, OLD_NAV, NEW_NAV, "nav")

# 4) Classe de carreira e cor do clube no início de render()
html = replace_once(html, "function render(){\n  $('export').hidden=!state;",
    "function render(){\n  document.body.classList.toggle('in-career',!!state);\n  if(state)applyClubTint(state.team);else resetClubTint();\n  $('export').hidden=!state;", "render")

# 5) Gabinete: bloco superior com próximo jogo + pendentes, forma recente e números-chave
html = replace_once(html, "  return '<section class=\"panel hero\"><div class=\"eyebrow\">'+(pause?'Pausa internacional",
    "  return '<div class=\"office-top\"><section class=\"panel hero office-next\"><div class=\"eyebrow\">'+(pause?'Pausa internacional", "center-open")
html = replace_once(html, "    (finished?'':'<button class=\"primary\" data-act=\"next\">'",
    "    officeForm()+(finished?'':'<button class=\"primary\" data-act=\"next\">'", "center-form")
html = replace_once(html, "+')</button>':'')+'</section>'+\n    pendingActions(finished)+confidenceAlerts()",
    "+')</button>':'')+'</section>'+\n    pendingActions(finished)+'</div>'+officeNumbers()+confidenceAlerts()", "center-close")

JS = r"""
// ===== V3.1 · Menu lateral, Gabinete e cor do clube =====
const navGroups=[['Equipa',['Gabinete','Plantel']],['Competições',['Ligas','Taças','Europa-WSE','América-CPRS','World','Seleções']],['Clube',['Finanças','Mercado']],['Carreira',['Treinador','Ranking Clubes']]];
function crestFor(team){return clubCrests[reserveCrestClubs[team]??team]??null;}
function sideNav(){
  const crest=crestFor(state.team);
  return '<nav class="side-nav" aria-label="Gestão da equipa"><div class="side-club">'+
    (crest?'<img src="'+crest+'" alt="" width="38" height="38">':'<span class="side-crest" aria-hidden="true"></span>')+
    '<span>'+esc(club(state.team))+'</span></div>'+
    navGroups.map(([group,names])=>'<div class="side-group" role="group" aria-label="'+group+'"><span class="side-group-label" aria-hidden="true">'+group+'</span>'+
      names.map(name=>{
        const offers=name==='Treinador'?state.coach.offers.length:0;
        return '<button data-act="tab" data-id="'+tabs.indexOf(name)+'"'+(name===tab?' aria-current="page"':'')+'>'+name+
          (offers?'<span class="side-badge" aria-label="'+offers+(offers===1?' convite':' convites')+'">'+offers+'</span>':'')+'</button>';
      }).join('')+'</div>').join('')+'</nav>';
}
function officeForm(){
  const played=teamCalendar().filter(g=>Number.isInteger(g.a)&&Number.isInteger(g.b)).slice(-5);
  if(!played.length)return '';
  return '<div class="office-form"><span>Últimos jogos</span><ol aria-label="Últimos '+played.length+' jogos, do mais antigo para o mais recente">'+
    played.map(g=>{
      const home=g.home===state.team,gf=home?g.a:g.b,ga=home?g.b:g.a;
      const r=g.winner!=null&&clubs[g.winner]?(g.winner===state.team?'v':'d'):gf>ga?'v':gf<ga?'d':'e';
      const word={v:'Vitória',e:'Empate',d:'Derrota'}[r];
      return '<li class="form-'+r+'" title="'+word+' · '+esc(club(home?g.away:g.home))+' '+gf+'–'+ga+'">'+r.toUpperCase()+'</li>';
    }).join('')+'</ol></div>';
}
function officeNumbers(){
  const group=teamGroup(),rows=table(group),place=rows.findIndex(r=>r.id===state.team)+1,started=rows.some(r=>r.j>0);
  const players=squad().filter(p=>!p.retired);
  const energy=players.length?Math.round(players.reduce((sum,p)=>sum+p.fitness,0)/players.length):0;
  return '<section class="panel office-numbers"><dl>'+
    '<div><dt>'+esc(leagues[group])+'</dt><dd>'+(started&&place?place+'.º lugar':'Por começar')+'</dd></div>'+
    '<div><dt>Orçamento disponível</dt><dd>'+cash(state.budget)+'</dd></div>'+
    '<div><dt>Energia média do plantel</dt><dd>'+energy+'%</dd></div></dl></section>';
}
const clubTints=new Map();let tintTeam=null;
const neutralTint={club:'#2b3a4f',ink:'#fff',text:'#2b3a4f',soft:'#eef1f5'};
function resetClubTint(){
  tintTeam=null;
  for(const name of ['--club','--club-ink','--club-text','--club-soft'])document.documentElement.style.removeProperty(name);
}
function applyClubTint(team){
  if(team===tintTeam)return;
  tintTeam=team;
  const set=t=>{
    if(tintTeam!==team)return;
    const root=document.documentElement.style;
    root.setProperty('--club',t.club);root.setProperty('--club-ink',t.ink);
    root.setProperty('--club-text',t.text);root.setProperty('--club-soft',t.soft);
  };
  if(clubTints.has(team)){set(clubTints.get(team));return;}
  const src=crestFor(team);
  const done=t=>{clubTints.set(team,t);set(t);};
  if(!src){done(neutralTint);return;}
  const img=new Image();
  img.onload=()=>{
    let t=neutralTint;
    try{
      const canvas=document.createElement('canvas');canvas.width=canvas.height=48;
      const ctx=canvas.getContext('2d',{willReadFrequently:true});
      ctx.drawImage(img,0,0,48,48);
      t=tintFromRgb(dominantCrestColour(ctx.getImageData(0,0,48,48).data));
    }catch{}
    done(t);
  };
  img.onerror=()=>done(neutralTint);
  img.src=src;
}
function rgbToHsl(r,g,b){
  r/=255;g/=255;b/=255;
  const max=Math.max(r,g,b),min=Math.min(r,g,b),l=(max+min)/2;
  if(max===min)return [0,0,l];
  const d=max-min,s=l>.5?d/(2-max-min):d/(max+min);
  const h=max===r?(g-b)/d+(g<b?6:0):max===g?(b-r)/d+2:(r-g)/d+4;
  return [h*60,s,l];
}
function hslToRgb(h,s,l){
  const k=n=>(n+h/30)%12,a=s*Math.min(l,1-l);
  const f=n=>l-a*Math.max(-1,Math.min(k(n)-3,9-k(n),1));
  return [f(0)*255,f(8)*255,f(4)*255];
}
function luminance([r,g,b]){
  const c=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4;};
  return .2126*c(r)+.7152*c(g)+.0722*c(b);
}
function contrast(a,b){const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);}
function dominantCrestColour(data){
  const bins=Array.from({length:18},()=>({w:0,r:0,g:0,b:0}));
  for(let i=0;i<data.length;i+=4){
    if(data[i+3]<200)continue;
    const [h,s,l]=rgbToHsl(data[i],data[i+1],data[i+2]);
    if(s<.3||l<.12||l>.9)continue;
    const bin=bins[Math.floor(h/20)%18];
    bin.w+=s;bin.r+=data[i]*s;bin.g+=data[i+1]*s;bin.b+=data[i+2]*s;
  }
  // Dourados e amarelos são quase sempre ornamento (coroas, águias, contornos): contam menos.
  bins.forEach((bin,i)=>{bin.score=bin.w*(i>=1&&i<=3?.35:1);});
  const best=bins.reduce((a,b)=>b.score>a.score?b:a);
  return best.w>12?[best.r/best.w,best.g/best.w,best.b/best.w]:null;
}
function tintFromRgb(rgb){
  if(!rgb)return neutralTint;
  const [h,s0]=rgbToHsl(...rgb),s=Math.max(s0,.45),white=[255,255,255],dark=[23,20,10];
  const css=(l,sat=s)=>'hsl('+Math.round(h)+' '+Math.round(sat*100)+'% '+Math.round(l*100)+'%)';
  const darkest=(start,target)=>{let l=start;while(l>.12&&contrast(hslToRgb(h,s,l),white)<target)l-=.01;return l;};
  let club,ink='#fff';
  const bright=hslToRgb(h,s,.47);
  if(contrast(bright,white)>=4.5)club=css(.47);
  else if(h>=35&&h<=75&&contrast(bright,dark)>=7){club=css(.47);ink='#17140a';}
  else club=css(darkest(.47,4.5));
  return {club,ink,text:css(darkest(.42,5.5)),soft:css(.955,Math.min(s,.55))};
}
"""
# Acrescentar as funções antes de render()
html = replace_once(html, "\nfunction render(){", JS + "\nfunction render(){", "js")

OUT.write_text(html, encoding="utf-8")
print("ok", OUT, len(html))
