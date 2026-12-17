// ===================== correção: no golo, os árbitros param para apontar (antes deslizavam) =====================
// Os árbitros apontam para o centro a seguir ao golo, mas o caminho deles continuava a 2,1 m/s enquanto apontavam:
// com as pernas paradas na pose de apontar, iam a deslizar pela pista (pergunta do utilizador). Agora travam logo
// a seguir ao golo (meio segundo antes de começarem a apontar), ficam parados enquanto apontam e só depois voltam a andar.
// (P5 está noutro bloco do código, montado depois: o caminho é refeito na 1.ª imagem em que os árbitros já existem.)
frame=(prev=>function(t,cam){
 if(typeof P5!=='undefined'&&P5.ok&&!P5.stop15){let n=0;
  for(const p of PL)if(p.ref&&p.o&&p.o.tr&&p.o.C&&p.o.C.rpoint){
   const pt=GOAL_T+(p.id==='r1'?.7:1.15),s0=pt-.6,s1=pt+p.o.C.rpoint.duration-.15;
   const N=p.o.tr.N,dt=1/P5.HZ,X=new Float32Array(N),Z=new Float32Array(N),D=new Float32Array(N);
   let [x,z]=basePos(p,0),vx=0,vz=0,d=0;
   for(let i=0;i<N;i++){const tt=i*dt,stop=tt>=s0&&tt<s1;let ux=0,uz=0;
    if(!stop){const T=basePos(p,tt);ux=(T[0]-x)*1.6;uz=(T[1]-z)*1.6;const u=Math.hypot(ux,uz);if(u>P5.VMAX){ux*=P5.VMAX/u;uz*=P5.VMAX/u;}}
    // a travar: até 4,5 m/s² (pára em meio segundo); a andar como antes: 2,5 m/s²
    const am=stop?4.5:2.5;let ax=(ux-vx)/dt,az=(uz-vz)/dt;const a=Math.hypot(ax,az);if(a>am){ax*=am/a;az*=am/a;}
    vx+=ax*dt;vz+=az*dt;x+=vx*dt;z+=vz*dt;d+=Math.hypot(vx,vz)*dt;X[i]=x;Z[i]=z;D[i]=d;}
   p.o.tr={X,Z,D,N};n++;}
  if(n)P5.stop15=1;}
 prev(t,cam);})(frame);

// ===================== correção: braço direito a piscar (pedido do utilizador, 16/12/2026: «é o braço direito que aparece e desaparece») =====================
// Acima de 3,2 m/s o jogador larga o stick com a mão direita e balança o braço; abaixo, as duas mãos vão ao stick. A troca era de uma vez:
// quem patinava mesmo à volta dos 3,2 m/s (no lance, o 3.º jogador de campo dos visitantes, quase 5 segundos seguidos) tinha o braço a saltar
// entre as duas posições a cada imagem. Agora a passagem é gradual (de 3,2 a 4,7 m/s): a mão sai do stick devagar e o balanço cresce aos poucos.
{const _ao=actionOf;actionOf=function(p,t){const a=_ao(p,t);
 if(!p.ref&&!p.gk&&a.arms&&a.free&&a.free.length===1&&a.free[0]===-1&&!(p.cel&&t>GOAL_T+.35)){
  const v=velOf(p,t),sp=Math.hypot(v[0],v[1]),k=sm((sp-3.2)/1.5),ph=distAt(p,t)/2.5*Math.PI*2+p.num,B=p.o.B;
  const L=(x,y)=>x.map((q,i)=>q+(y[i]-q)*k);
  a.stick={b:L([.22,.5,.03],[.2,.75,.03]),t:L([-.05,.12,.93],[-.08,.24,.9]),bl:0};
  a.arms=(armTo,toW,hT,hL,Rt,F)=>{const Lf=Rt.clone().negate();
   armTo(1,hT,wp(B.lowerarm_l).add(Lf.clone().multiplyScalar(.4)).add(new V3(0,-.3,0)).add(F.clone().multiplyScalar(-.2)).lerp(toW([-.6,-.2,.9]),k));
   const pr=wp(B.lowerarm_r).add(Rt.clone().multiplyScalar(.4)).add(new V3(0,-.4,0)).add(F.clone().multiplyScalar(-.1)).lerp(toW([.7,-.3,.9]),k);
   armTo(-1,hL.clone().lerp(toW([.3,.1+.32*Math.sin(ph)*k,.72+.1*Math.cos(ph)*k]),k),pr);};
  delete a.free;}
 return a;};}
