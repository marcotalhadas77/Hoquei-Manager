"""Junta o motor 3D da prévia (ferramentas/motor3d) para entrar no jogo (patch v673).

Devolve três textos, que o patch mete no jogo dentro de <script> que não correm logo (o jogo só os liga quando
um jogo ao vivo começa com os lances 3D ligados):
  bibliotecas  three.js r147 e extras (licença MIT), tal como na prévia;
  modelos      bonecos e animações do Mixamo (JSON {"MXB":…, "MXA":…});
  motor        function m3dBoot(CFG){…}: o motor da prévia (motor_base.js), os pavilhões (pav/*.js, pela ordem de
               pav/ordem.txt), os bonecos (bonecos.js) e a ligação aos lances do jogo (jogo3d.js), tudo dentro de
               uma função: cada jogo ao vivo monta o seu pavilhão e no fim deita tudo fora.
As mudanças ao código da prévia estão todas aqui (once = tem de existir exatamente uma vez)."""
import os, re, json

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))


def ler(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def once(s, a, b, nome=''):
    n = s.count(a)
    assert n == 1, ('motor3d: «%s» aparece %d vezes' % (nome or a[:60], n))
    return s.replace(a, b)


def _base(s, pav):
    # o código dos pavilhões entra antes de `const img=` (as funções buildArena/buildStands de lá substituem as antigas)
    i = s.index('const img=src=>new Promise')
    s = s[:i] + pav + '\n' + s[i:]
    # --- as mudanças da prévia (versoes/3d_trabalho/pav/monta_pav.py) ---
    s = once(s, "std({color:'#ff5a00',roughness:.35,emissive:'#ff4a00',emissiveIntensity:.35})",
             "std({color:'#121212',roughness:.3,metalness:.05,envMapIntensity:.6})", 'bola preta')
    s = once(s, 'g.beginPath();g.arc(X(gx),Y(0),1.5*S,s>0?Math.PI/2:-Math.PI/2,s>0?Math.PI*1.5:Math.PI/2);g.stroke();',
             '{const gc=(1-.7225)/2,gr=1-gc,ga=Math.atan2(.85,gc);g.beginPath();g.arc(X(gx-s*gc),Y(0),gr*S,s>0?ga:ga-Math.PI,s>0?2*Math.PI-ga:Math.PI-ga);g.stroke();}',
             'área do guarda-redes')
    s = once(s, "const I={scp:await img(IMG.scp),fcp:await img(IMG.fcp),aze:await img(IMG.aze)};$('i1').src=IMG.fcp;",
             "const I={scp:await img(IMG.scp),fcp:await img(IMG.fcp),aze:await img(IMG.aze)};I.hcp=IMG.hcp&&IMG.hcp!==IMG.fcp?await img(IMG.hcp):I.fcp;$('i1').src=IMG.hcp||IMG.fcp;", 'emblema da equipa da casa')
    s = once(s, "CREST.fcp=ct(I.fcp);", "CREST.fcp=ct(I.hcp);", 'emblema nas camisolas')
    s = _bandeiras(s)
    s = once(s, 'lg(I.fcp,0,0,4.6,0,.85);', "PAV.cfit(g,I.fcp,X(0),Y(0),PAV.CR*S,4.6*S,.85);", 'emblema do centro')
    s = once(s, 'for(const l of LAMPS)l.visible=cam.e[1]<16.5;', 'for(const l of LAMPS)l.visible=cam.e[1]<(l.userData.vy||16.5);', 'teto')
    s = once(s, "const c=[b[0]*.5,.6,0];return {e:[c[0]+Math.cos(FREE.yaw)*Math.cos(FREE.pit)*FREE.d,Math.sin(FREE.pit)*FREE.d+.3,Math.sin(FREE.yaw)*Math.cos(FREE.pit)*FREE.d],c,f:36};}",
             "const c=(typeof PAV!=='undefined'&&PAV.fc)||[b[0]*.5,.6,0];let e=[c[0]+Math.cos(FREE.yaw)*Math.cos(FREE.pit)*FREE.d,Math.sin(FREE.pit)*FREE.d+.3,Math.sin(FREE.yaw)*Math.cos(FREE.pit)*FREE.d];if(typeof PAV!=='undefined'&&PAV.fclamp)e=PAV.fclamp(e,c);return {e,c,f:(typeof PAV!=='undefined'&&PAV.ff)||36};}",
             'câmara 3D')
    # --- lances do jogo: o lance deixa de ser fixo ---
    s = once(s, 'const GOAL_T=15.12,SAVES=', 'let GOAL_T=15.12;const SAVES=', 'GOAL_T')
    s = once(s, 'const DT=.01,T0=-.6,T1=24,N=Math.round((T1-T0)/DT)+1;let BT;',
             'const DT=.01;let T0=-.6,T1=24,N=Math.round((T1-T0)/DT)+1,BT,M3B0=[8.6,.036,-2.6],M3REST=[17.86,-.38],WIN=1,M3EX=null;', 'DT')
    s = once(s, 'let ball=[8.6,.036,-2.6],cur=null;', 'let ball=M3B0.slice(),cur=null;', 'bola inicial')
    s = once(s, "else{const uu=clamp((t-e.t0)/.7,0,1);ball=lerp(e.b0,[17.86,.036,-.38],sm(uu));",
             "else if(e.k==='stop'){const pv=EV[e.i-1];ball=pv&&pv.k==='carry'?stick(pv.id,t):e.b0.slice();ball[1]=.036;}\n  else{const uu=clamp((t-e.t0)/.7,0,1);ball=lerp(e.b0,[M3REST[0],.036,M3REST[1]],sm(uu));", 'bola parada')
    s = once(s, "poss=u>.35&&nx.team!=null?nx.team:EV[e.i-1].team;}", "poss=u>.35&&nx&&nx.team!=null?nx.team:(EV[e.i-1]||{}).team;}", 'posse')
    # quem leva a bola segue o caminho do lance do jogo (M3EX), para o remate sair do sítio certo
    s = once(s, 's.x=clamp(s.x+s.vx*DT,-19.4,19.4);s.z=clamp(s.z+s.vz*DT,-9.45,9.45);',
             's.x=clamp(s.x+s.vx*DT,-19.4,19.4);s.z=clamp(s.z+s.vz*DT,-9.45,9.45);if(M3EX){const ox=i?p.tr[i*2-2]:s.x,oz=i?p.tr[i*2-1]:s.z,X2=M3EX(p,t,e,{x:ox,z:oz});if(X2){s.x=X2[0];s.z=X2[1];s.vx=(s.x-ox)/DT;s.vz=(s.z-oz)/DT;}}', 'condução exata')
    s = once(s, 'if(p.team===0&&!p.gk&&t>GOAL_T+.6)', 'if(WIN>=0&&p.team===1-WIN&&!p.gk&&!p.up&&t>GOAL_T+.6)', 'cabeça em baixo')
    # V6.83 fintas: a bola vai de um lado para o outro no stick de quem a leva (M3DRB, posto pelo jogo3d.js) e o corpo inclina (act.sl)
    s = once(s, 'WIN=1,M3EX=null;', 'WIN=1,M3EX=null,M3DRB=null;', 'M3DRB')
    # V6.85 remates de primeira: quem vai rematar de primeira espera o passe no sítio do remate (M3PRI, posto pelo jogo3d.js)
    s = once(s, 'WIN=1,M3EX=null,M3DRB=null;', 'WIN=1,M3EX=null,M3DRB=null,M3PRI=null,M3STK=null;', 'M3PRI')
    s = once(s, "else if(recv[p.id]){const D=recv[p.id];", "else if(recv[p.id]&&M3PRI&&M3PRI(p.id,t)){T=M3PRI(p.id,t);k=4;v=8.5;}\n   else if(recv[p.id]){const D=recv[p.id];", 'primeira: receção')
    s = once(s, 'w=Math.sin(t*7.5+BYID[id].num)*.2;return [', 'w=Math.sin(t*7.5+BYID[id].num)*.2+(M3DRB?M3DRB(id,t):0);return [', 'finta: bola')
    s = once(s, 'const dr=Math.sin(t*7.5+p.num)*.2;', 'const dr=Math.sin(t*7.5+p.num)*.2+(M3DRB?M3DRB(p.id,t):0);', 'finta: stick')
    # V6.86 picadinha: a bola sobe logo do stick, passa alta por cima do guarda-redes (pico em e.lp do caminho, altura e.arc) e cai na baliza
    s = once(s, "else if(e.k==='shot'){ball=lerp(e.b0,e.to,u);ball[1]=l1(e.b0[1],e.to[1],u)+Math.sin(u*Math.PI)*.12;}",
             "else if(e.k==='shot'){ball=lerp(e.b0,e.to,u);ball[1]=l1(e.b0[1],e.to[1],u)+(e.lp?(u<e.lp?1-((e.lp-u)/e.lp)**2:1-((u-e.lp)/(1-e.lp))**2)*e.arc:Math.sin(u*Math.PI)*.12);}", 'picadinha: bola')
    # V6.85: nos remates depois de conduzir a bola acompanha o stick enquanto quem remata se vira para a baliza (M3STK: [para onde, 0…1])
    s = once(s, 'const F=[Math.cos(y),Math.sin(y)],Rr=[-F[1],F[0]],w=Math.sin(t*7.5+BYID[id].num)*.2+(M3DRB?M3DRB(id,t):0);return [s.x+F[0]*.62+Rr[0]*(.12+w),.036,s.z+F[1]*.62+Rr[1]*(.12+w)];};',
             'const K3=M3STK?M3STK(id,t,y):null,y3=K3?K3[0]:y,k3=K3?K3[1]:0,F=[Math.cos(y3),Math.sin(y3)],Rr=[-F[1],F[0]],w=(Math.sin(t*7.5+BYID[id].num)*.2+(M3DRB?M3DRB(id,t):0))*(1-k3),fo=.62-.12*k3,so=.12+.08*k3;return [s.x+F[0]*fo+Rr[0]*(so+w),.036,s.z+F[1]*fo+Rr[1]*(so+w)];};', 'remate: bola no stick')
    s = once(s, 'bend(pel,fwdAx.clone(),sway);', 'bend(pel,fwdAx.clone(),sway+(act.sl||0));', 'finta: corpo')
    s = once(s, 'const CROWDU={uTime:{value:0},uJump:{value:0}};', 'const CROWDU={uTime:{value:0},uJump:{value:0},uWS:{value:1}};', 'CROWDU')
    # o arranque não começa a animação nem tira o «a montar»: avisa o jogo (M3.ok / M3.fail)
    s = once(s, "window.READY=1;await window.MXDONE;$('load').remove();requestAnimationFrame(loop);",
             "window.READY=1;await window.MXDONE;M3.ok(M3);", 'arranque')
    s = once(s, "}catch(e){$('load').textContent='ERRO: '+e;console.error(e);}})();", "}catch(e){console.error(e);M3.fail(e);}})();", 'erro no arranque')
    return s


def _pav(s):
    # o visitante é o adversário do jogo (antes: Sporting, ou FC Porto quando a casa era o Sporting)
    s = once(s, "const A=PAV.fam(H)==='Sporting'||(PAV.fam(H)!=='FC Porto'&&PAV.near(PAV.main(H),130,45,.25))?FCP:SCP;PAV.awayClub=A;",
             "const A=PAVD.clubs[CFG.away];PAV.awayClub=A;", 'visitante')
    s = once(s, "PAV.away={c1:tone(A),c2:'#ffffff',ini:A.ini,k:A===SCP?'#0b6b35':'#1238b0'};",
             "PAV.away={c1:tone(A),c2:ink(tone(A)),ini:A.ini,k:A===SCP?'#0b6b35':A===FCP?'#1238b0':PAV.main(A)};"
             # adeptos com as cores de cada clube (a prévia tinha sempre os do FC Porto na casa e os do Sporting fora)
             "PAV.fansPal=c=>{const k=c.kit||{},M=PAV.main(c),st=(k.p==='v'||k.p==='h')&&(!k.b||PAV.light(k.b))?(k.p==='v'?2:1):0;"
             "const two=[k.a,k.b,k.s].filter(h=>h&&!PAV.light(h)&&PAV.dist(h,M)>170)[0];"
             # seleções (V6.87): a 2.ª cor do país (verde de Portugal, amarelo de Espanha) entra a sério na mistura
             "if(c.f2&&PAV.dist(c.f2,M)>120)return [[M,0,.36],[c.f2,0,.3],[PAV.mix(M,'#000000',.45),0,.1],[M,st,.24]];"
             "return [[M,0,.42],[two||'#e9e9e9',0,.18],[PAV.mix(M,'#000000',.45),0,.12],[M,st,.28]];};"
             "PAV.simplePal=(c,o)=>{const f=PAV.fam(c);if(o[f])return o[f];const M=PAV.main(c);return [M,M,PAV.mix(M,'#ffffff',.18),'#f0f0f0','#e8e8e8',PAV.mix(M,'#000000',.45)];};",
             'cores do visitante')
    s = once(s, "const HOME=['#1d3fa6','#1d3fa6','#2a52c8','#f0f0f0','#e8e8e8','#14204a'],AWAY=['#0b6b35','#0f8a45','#f0f0f0','#0b6b35'],OTH=",
             "const P0={'FC Porto':['#1d3fa6','#1d3fa6','#2a52c8','#f0f0f0','#e8e8e8','#14204a'],'Sporting':['#0b6b35','#0f8a45','#f0f0f0','#0b6b35']},"
             "HOME=PAV.simplePal(PAV.team||PAV.club,P0),AWAY=PAV.simplePal(PAV.awayClub,P0),OTH=", 'adeptos simples')
    s = once(s, "if(i)i.style.background=A===SCP?'#0b7a3b':'#1238b0';}", "if(i)i.style.background=PAV.away.k;}", 'marcador do visitante')
    s = once(s, "if(H!==FCP)put(H,hid);if(A!==SCP)put(A,aid);", "put(H,hid);put(A,aid);", 'jogadores')
    # --- campo neutro (V6.76): PAV.club = dono do pavilhão (CFG.qs), PAV.team = equipa da casa (CFG.home) ---
    # o pavilhão (bancadas, paredes, letras nas cadeiras, chão, publicidade do país) é do dono; camisolas, marcador,
    # bancos, bandeiras e adeptos são das equipas que jogam. Sem CFG.home fica tudo como antes.
    s = once(s, "const H=PAV.club,SCP=", "const V=PAV.club,H=PAV.team=(CFG.home!=null&&PAVD.clubs[CFG.home])||PAV.club,SCP=", 'equipa da casa')
    s = once(s, "IMG.fcp=PAV.crestSrc(H);IMG.scp=PAV.crestSrc(A);",
             "PAV.vh=V===H?PAV.home:{c1:tone(V),c2:ink(tone(V)),ini:V.ini||'',k:PAV.main(V)};"
             "IMG.fcp=V.nocrest?'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=':PAV.crestSrc(V);"
             "IMG.hcp=PAV.crestSrc(H);IMG.scp=PAV.crestSrc(A);", 'emblemas do pavilhão e da equipa')
    s = once(s, "const L=(PAVD.sp[H.co]||[]).slice();let hs=0;for(const ch of H.n)",
             "const L=(PAVD.sp[V.co]||PAVD.sp[H.co]||[]).slice();let hs=0;for(const ch of V.n)", 'publicidade do pavilhão')
    s = once(s, "PAV.lg=H.lg||'';", "PAV.lg=CFG.comp||V.lg||H.lg||'';", 'prova nas placas')
    s = once(s, "if(a==='scp'||a==='fcp'){g.fillStyle='#fff';g.fillRect(x,0,w,256);const im=I[a];",
             "if(a==='scp'||a==='fcp'){g.fillStyle='#fff';g.fillRect(x,0,w,256);const im=a==='fcp'?I.hcp||I.fcp:I[a];", 'placas com os emblemas')
    s = once(s, "[...PAV.home.ini].forEach((ch,k)=>mg.fillText(ch,MW*(k+.5)/PAV.home.ini.length,MH*.55));",
             "[...PAV.vh.ini].forEach((ch,k)=>mg.fillText(ch,MW*(k+.5)/PAV.vh.ini.length,MH*.55));", 'letras nas cadeiras')
    s = once(s, "c1=new THREE.Color(PAV.home.c1),c2=new THREE.Color(PAV.home.c2)", "c1=new THREE.Color(PAV.vh.c1),c2=new THREE.Color(PAV.vh.c2)", 'cadeiras')
    s = once(s, "PAV.wallTex(PAV.home)", "PAV.wallTex(PAV.vh)", 'paredes')
    s = once(s, "new THREE.Color(PAV.home.c1).lerp(new THREE.Color('#1b1d22'),.8)", "new THREE.Color(PAV.vh.c1).lerp(new THREE.Color('#1b1d22'),.8)", 'cantos')
    s = once(s, "const dm=new THREE.Object3D(),c1=new THREE.Color(PAV.home.c1),", "const dm=new THREE.Object3D(),c1=new THREE.Color(PAV.vh.c1),", 'vigas')
    s = _bandeiras(s)
    s = once(s, "tex=T(cv),H=PAV.club,A=PAV.awayClub,hs=", "tex=T(cv),H=PAV.team||PAV.club,A=PAV.awayClub,hs=", 'marcador do OC Barcelos')
    s = once(s, "tex=T(cv),H=PAV.club,A=PAV.awayClub;let last=''", "tex=T(cv),H=PAV.team||PAV.club,A=PAV.awayClub;let last=''", 'marcador do FC Porto')
    s = once(s, "board(PAV.club,I.fcp,-1);", "board(PAV.team||PAV.club,I.hcp||I.fcp,-1);", 'marcadores do Benfica')
    s = once(s, "imgFit(g,I.fcp,110,190,120,120);", "imgFit(g,I.hcp||I.fcp,110,190,120,120);", 'marcador do HC Braga')
    return s


def _bandeiras(s):
    # bandeiras dos adeptos: cores e emblema de cada equipa (a prévia tinha sempre o azul do FC Porto e o verde do Sporting)
    s = once(s, "gx.fillStyle='#1238b0';gx.fillRect(0,0,256,160);", "gx.fillStyle=PAV.home.k;gx.fillRect(0,0,256,160);", 'bandeiras da casa')
    s = once(s, "gx.fillStyle='#0b6b35';for(let i=0;i<5;i++)gx.fillRect(0,i*32,256,16);", "gx.fillStyle=PAV.away.k;for(let i=0;i<5;i++)gx.fillRect(0,i*32,256,16);", 'bandeiras do visitante')
    s = once(s, "const im=home?I.fcp:I.scp;", "const im=home?(I.hcp||I.fcp):I.scp;", 'emblema nas bandeiras')
    return s


def _bonecos(s):
    s = once(s, "if(p.gk){const t0=GOAL_T+(p.team===1?.6:1.1);const w=sm((t-t0)/.7);return w>0?(p.team===1?",
             "if(p.gk){const t0=GOAL_T+(p.team===WIN?.6:1.1);const w=sm((t-t0)/.7);return w>0?(p.team===WIN?", 'guarda-redes no golo')
    s = once(s, "if(p.team===0){const t0=GOAL_T+.8;", "if(p.team===1-WIN&&!p.ref){const t0=GOAL_T+.8;", 'desânimo')
    s = once(s, "attribute float aHide;uniform float uTime,uJump;", "attribute float aHide;uniform float uTime,uJump,uWS;", 'adeptos (uniforme)')
    s = once(s, "j=clamp(uJump*1.6-aRnd*.6,0.,1.)*step(.9,aSide);", "j=clamp(uJump*1.6-aRnd*.6,0.,1.)*mix(step(aSide,.05),step(.9,aSide),uWS);", 'adeptos que saltam')
    i = s.index("attribute float aHide;uniform float uTime,uJump,uWS;")
    j = s.rindex("sh.uniforms.uJump=CROWDU.uJump;", 0, i) + len("sh.uniforms.uJump=CROWDU.uJump;")
    s = s[:j] + "sh.uniforms.uWS=CROWDU.uWS;" + s[j:]
    s = once(s, "const N=Math.ceil((GOAL_T+40)*P5.HZ)", "const N=Math.ceil((Math.min(GOAL_T,T1)+40)*P5.HZ)", 'árbitros sem golo')
    s = once(s, "if(o.team===1){wA=win(t,3.5,8,.5);", "if(o.team===(WIN<0?1:WIN)){wA=win(t,3.5,8,.5);", 'treinadores')
    s = once(s, "const w=o.team===1?win(t,g,g+5.5+o.d*2,.3):win(t,g+.3,g+4.5,.4),k=o.team===1?'sclap':'sdis';",
             "const wt=WIN<0?1:WIN,w=o.team===wt?win(t,g,g+5.5+o.d*2,.3):win(t,g+.3,g+4.5,.4),k=o.team===wt?'sclap':'sdis';", 'suplentes')
    s = once(s, "if(!/publico=antigo/.test(location.search))await FANS.init();", "await FANS.init();", 'público')
    # campo neutro: os adeptos de cada equipa ficam numa metade do pavilhão (casa do lado do banco da casa, x < 0)
    s = once(s, "const side=q.side>.9?1:q.side<.05?0:.3;",
             "let side=q.side>.9?1:q.side<.05?0:.3;if(CFG.neutral&&side!==.3)side=q.m.elements[12]<0?1:0;", 'adeptos em campo neutro')
    s = once(s, "FANS.OTH=['#1a1a1a',",
             "{const O={'FC Porto':FANS.HOME,'Sporting':FANS.AWAY},TH=PAV.team||PAV.club;FANS.HOME=O[PAV.fam(TH)]||PAV.fansPal(TH);"
             "FANS.AWAY=O[PAV.fam(PAV.awayClub)]||PAV.fansPal(PAV.awayClub);}\nFANS.OTH=['#1a1a1a',", 'adeptos com as cores dos clubes')
    # guarda-redes novo (18/12/2026, Tripo + Mixamo): zonas de cor pela altura dele em pose em T; o queixo do capacete
    # (branco, ao meio, acima de 1,435 m e mais à frente do que a gola da camisola) não leva a cor da camisola
    s = once(s, "const MXG={uG:{value:new THREE.Vector4(.97,.76,.05,.58)},uTop:{value:1.53}};",
             "const MXG={uG:{value:new THREE.Vector4(.86,.76,.05,.485)},uTop:{value:1.53},uCh:{value:new THREE.Vector3(.1,1.435,.105)}};", 'guarda-redes novo: zonas')
    s = once(s, "uniform float uWr,uDbg,uTop;uniform vec4 uG,uNumR,uNameR,uCrestR;')",
             "uniform float uWr,uDbg,uTop;uniform vec3 uCh;uniform vec4 uG,uNumR,uNameR,uCrestR;')", 'guarda-redes novo: queixo (uniforme)')
    s = once(s, "zSh=step(uG.x,y)*step(y,uTop)*(1.-zGl),",
             "zSh=step(uG.x,y)*step(y,uTop)*(1.-zGl)*(1.-step(ax,uCh.x)*step(uCh.y,y)*step(uCh.z,vB.z)),", 'guarda-redes novo: queixo')
    # V6.90: cores das camisolas com a conversão sRGB (antes as camisolas escuras saíam mais claras do que são)
    s = once(s, "MX.kitMat=(map,p)=>{const t=TEAM[p.team],C=c=>({value:new THREE.Color(c)});",
             "MX.kitMat=(map,p)=>{const t=TEAM[p.team],C=c=>({value:new THREE.Color(c).convertSRGBToLinear()});", 'cores sRGB (jogadores)')
    s = once(s, "MX.gkMat=(map,p)=>{const g=GKC[p.team],t=TEAM[p.team],C=c=>({value:new THREE.Color(c)});",
             "MX.gkMat=(map,p)=>{const g=GKC[p.team],t=TEAM[p.team],C=c=>({value:new THREE.Color(c).convertSRGBToLinear()});", 'cores sRGB (guarda-redes)')
    return s


def _global(s):
    # tudo o que a prévia ia buscar à página passa a ser do ecrã 3D do jogo (CFG.root) ou da configuração (CFG)
    s = s.replace('window.', 'W3.')
    s = s.replace('location.search', 'CFG.qs')
    s = s.replace('document.getElementById(', 'M3Q(')
    s = re.sub(r'document\.querySelectorAll\(', 'M3SA(', s)
    s = re.sub(r'document\.querySelector\(', 'M3S(', s)
    s = re.sub(r'(?<![\w.$])addEventListener\(', 'M3on(', s)
    s = s.replace("'use strict';", '')
    return s


def montar():
    libs = ler(AQUI, 'bibliotecas.js')
    ordem = ler(AQUI, 'pav', 'ordem.txt').split()
    pav = '\n'.join(ler(AQUI, 'pav', n + '.js').rstrip() for n in ordem)
    base = _base(ler(AQUI, 'motor_base.js'), _pav(pav))
    # V6.90: equip.js (equipamentos do editor) depois dos bonecos e antes do jogo3d.js; EQ3.after() depois do jogo3d.js
    # V6.96: patro.js (patrocínios no peito e nos calções, comum ao editor) antes do equip.js
    corpo = base + '\n' + _bonecos(ler(AQUI, 'bonecos.js')) + '\n' + ler(AQUI, 'patro.js') + '\n' + ler(AQUI, 'equip.js') + '\n' + ler(AQUI, 'jogo3d.js') + '\nEQ3.after();\n'
    corpo = _global(corpo)
    motor = ('function m3dBoot(CFG){\n'
             'const ROOT=CFG.root,W3={},M3L=[];\n'
             "const M3Q=id=>ROOT.querySelector('#'+id),M3S=q=>ROOT.querySelector(q),M3SA=q=>ROOT.querySelectorAll(q);\n"
             'const M3on=(t,f,o)=>{M3L.push([t,f,o]);addEventListener(t,f,o);};\n'
             'const {MXB,MXA}=CFG.modelos;const PAVD=CFG.PAVD;\n'
             + corpo + '\nreturn M3;\n}\n')
    mod = ler(RAIZ, 'base', '3d', 'modelos.json')
    json.loads(mod)
    # dentro de <script> não pode aparecer </script (nem <!--): troca-se por formas equivalentes
    for nome, t in (('bibliotecas', libs), ('motor', motor)):
        assert '<!--' not in t, nome
    libs = libs.replace('</script', '<\\/script')
    motor = motor.replace('</script', '<\\/script')
    mod = mod.replace('</', '<\\/')
    return libs, mod, motor


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    l, m, e = montar()
    for n, t in (('bibliotecas', l), ('modelos', m), ('motor', e)):
        print(n, round(len(t.encode('utf-8')) / 1e6, 2), 'MB')
    if len(sys.argv) > 1:
        open(sys.argv[1], 'w', encoding='utf-8').write(e)
