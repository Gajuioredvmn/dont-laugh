// 第二關的玩法：偷笑、報數、吹蚊子、互扮鬼臉、聽口令擺表情、照鏡子
const ROW=['s1','s2','s3','s4','lin','me','dog'],CNUM={s1:'一！',s2:'二！',s3:'三！',s4:'四！',lin:'五！',me:'六！',dog:'汪！'};
const help=()=>S.help,hd=(a,b)=>S.hard?b:a;
// 剛剛有沒有把嘴巴張開（很快點一下也算）
const opened=()=>F.ch>.5||F.chT!==undefined&&G.T-F.chT<.14;
const quiver=(k,v)=>{G.A[k].shk=v};
const giggle=['am_s1','am_s2','am_s3'];
// ── 誰在看：away 背對、tell 快回頭、look 正在看、shut 他自己閉眼忍笑
const eye=(st,o={})=>{const e=S.eye=S.eye||{sus:0,t:0,o:0};if(e.st!==st){e.st=st;e.t=0;e.g=o.g??.16;if(st!=='look')e.sus=Math.min(e.sus,.35)}e.who=o.who||e.who||'ba';e.lab=o.lab;return e};
const noEye=()=>{S.eye=null};
const spotted=()=>{const e=S.eye;S.strikes++;S.stats.caught++;e.sus=0;e.g=1.6;e.t=0;G.shake=.45;F.hp=-.08;F.touch={};F.free=null;sfx('sting',{rate:.75});UI.toast('被抓包','bad');F.L=Math.min(.92,F.L+.04);if(navigator.vibrate)try{navigator.vibrate(80)}catch(_){}bg(async()=>{if(!Object.values(G.speak).some(s=>s.a===G.A[e.who]))await say(e.who,e.who==='li'?'li_16':pick(['ba_05','ba_06']),{gap:.1})});if(S.strikes>=3)setTimeout(()=>fail('caught'),1300)};
function drillUp(dt){const e=S.eye,T=G.T;if(e){e.t+=dt;const op={away:0,shut:0,tell:.45,look:1}[e.st];e.o=damp(e.o,op,e.st==='look'?26:12,dt);if(e.st==='look'&&e.t>e.g&&!e.free){const s=e.mir?clamp((Math.min(F.s.mL,F.s.mR)-.35)*2.2):F.sign()*((F.att.mL||F.att.mR)&&!F.touch_any()?hd(.30,.45):1);if(s>.10)e.sus+=s*dt*(S.hard?2.8:1.75)*D().rate/.86;else e.sus=Math.max(0,e.sus-dt*.8);if(e.sus>=1)spotted()}else e.sus=Math.max(0,e.sus-dt*.7)}
 // 偷笑的聲音和氣音
 if(F.smi>.34&&S.st==='play'&&!F.burst){S.stats.sneak=(S.stats.sneak||0)+dt;S.gig=(S.gig||0)-dt;S.gigP=(S.gigP||0)-dt;if(S.gig<0){S.gigv=Snd.voice(pick(giggle),{v:.75});S.gig=rnd(1.1,1.6)}if(S.gigP<0){const c=POS('lip');if(c)UI.pop(pick(['嘻','嘻嘻','呵','噗']),c.x+pick([-1,1])*rnd(54,92),c.y+rnd(-30,40),{s:rnd(20,30),c:'#fff',vy:-34,l:.8});S.gigP=.32}if(F.smi>.7&&(S.snk||0)<S.act+1&&F.L>.25){S.snk=S.act+1;setTimeout(()=>{if(S.st==='play')snapFace('sneak')},160)}}else{if(S.gigv&&S.gig>.1){S.gigv.stop();S.gigv=null}S.gig=Math.min(S.gig||0,.05)}
 if(S.duel)duelUp(dt);if(S.close){const c=S.close;c.t+=dt;if(F.ch<.24)S.close=null;else if(c.t>c.lim){S.close=null;F.L=Math.min(.95,F.L+.10);const p=POS('lip');if(p)UI.pop('哈',p.x,p.y+20,{s:44});sfx('pfft',{v:.6})}}}
// ── 開口喊：按住下巴往下拉，喊完趕快閉嘴
async function yell(id,o={}){F.okCh=1;S.ask=o.t||'';S.askT=G.T;const ok=await new Promise((r,j)=>{Clk.until(opened,o.mx||60).then(()=>r(opened()),j)});S.ask=null;if(!ok&&!o.force){F.okCh=0;return false}const c=POS('lip');if(c){UI.burst(c.x,c.y+10,10,{k:'drop',c:'rgba(255,255,255,.85)',v:320,s:3.4,up:60})}G.shake=Math.max(G.shake,.16);UI.speak({k:'me',t:LINES[id]?LINES[id].d||LINES[id].t:o.t,st:'shout',name:''});const v=Snd.voice(id,{v:1.15});for(const g of o.with||[])Snd.voice(g,{v:.62});F.L=Math.max(0,F.L-.03);bg(async()=>{await wait(o.hold??Math.min(1.5,vlen(id)+.1));UI.say()});S.close={t:0,lim:Math.max(.62,(o.len??vlen(id)*.7))+.25+help()*.15};bg(async()=>{await wait(S.close?S.close.lim:.6);F.okCh=0});return true}
// 教學：時間停住，做對了才往下
async function learn(key,txt,hand,until,o={}){if(S.seen[key])return;S.seen[key]=1;const r=F.rate;F.rate=0;S.teach=key;S.hand=hand;S.handD=o.d||null;UI.hint(txt);await Clk.until(until,60);UI.hint();S.hand=null;S.handD=null;S.teach=null;F.rate=r;sfx('good');await wait(o.post??.25)}
const lift=(k,t)=>{let s=0;return()=>{const ok=k();s=ok?s+1/60:0;return s>t}};
// ── 班長巡邏：背對你的時候放手笑，回頭之前收好
const baAt=(x,z,ry)=>{const b=G.A.ba;b.root.position.x=x;b.root.position.z=z;if(ry!==undefined)b.root.rotation.y=ry};
async function baWalk(x1,z1,t,ry){const b=G.A.ba,x0=b.root.position.x,z0=b.root.position.z,r0=b.root.rotation.y,y=POST.ba[1];let st=0;const dir=Math.atan2(x1-x0,z1-z0);await loop(t,q=>{const e=q;b.root.position.set(lerp(x0,x1,e),y-Math.abs(Math.sin(q*t*6.6))*.018,lerp(z0,z1,e));const w=clamp(q*4);b.root.rotation.y=q<.86?r0+Math.atan2(Math.sin(dir-r0),Math.cos(dir-r0))*w:dir+Math.atan2(Math.sin(ry-dir),Math.cos(ry-dir))*clamp((q-.86)/.14);const n=q*t*2.1|0;if(n!==st){st=n;sfx('step',{v:.55,rate:rnd(.92,1.06)})}});b.root.position.y=y;b.root.rotation.y=ry}
const sideW=()=>G.w/G.h>.82?1.5:1;
async function patrol(o={}){const b=G.A.ba,d=D();let s=o.s||pick([-1,1]);const n=o.n||1;for(let i=0;i<n;i++){
  if(S.st!=='play')return;s=-s;const g=o.gags&&o.gags[i];eye('away',{who:'ba'});face('ba','stern',8);b.look=null;b.ty=b.tt=0;G.shot('c_pov',{m:1});await baWalk(s*.50*sideW(),-1.50,.95,s*(Math.PI/2+.62));
  if(g)await g();if(i===0&&o.first)await o.first();
  await wait((rnd(...(o.safe||[1.7,2.9]))+help()*.35));
  // 快回頭了
  const fake=o.fake&&i>0&&Math.random()<o.fake;eye('tell',{who:'ba'});sfx('heel',{v:.9});b.ty=-s*.35;b.hs=14;await wait(.18);if(o.tell1&&i===0)await o.tell1();await wait((S.hard?.40:.62)*d.tel/1.4);
  if(fake){b.ty=0;eye('away');await wait(rnd(.5,.9));eye('tell');sfx('heel');b.ty=-s*.35;await wait((S.hard?.36:.55)*d.tel/1.4)}
  b.ty=0;b.hs=20;eye('look',{who:'ba',g:.20});sfx('turn',{v:.8,rate:1.2});sfx('sting',{v:.55,rate:1.1});face('ba','glare',18);const x0=b.root.position.x,z0=b.root.position.z,r0=b.root.rotation.y,r1=Math.atan2(-s*.20,1.05);bg(()=>loop(.22,q=>{const e=1-(1-q)**3;b.root.position.x=lerp(x0,s*.20,e);b.root.position.z=lerp(z0,-1.06,e);b.root.rotation.y=r0+Math.atan2(Math.sin(r1-r0),Math.cos(r1-r0))*e}));b.look=V3(0,1.62,-.1);
  if(o.att!==0&&(i>0||o.att)){await wait(.35);for(const p of (o.att&&o.att[i])||[pick(['mL','mR'])])atk(p,{need:.45,tel:.40,now:1})}
  if(o.line&&o.line[i])bg(()=>say('ba',o.line[i]));await wait(rnd(...(o.look||[1.3,2.0]))*(S.hard?1.15:1));if(o.ask&&i===n-1)return;await Clk.until(()=>!Object.values(G.speak).some(q=>q.a===b),2.5)}
 eye('away');b.look=null;await baWalk(-s*.9,-1.5,.8,-s*Math.PI/2)}
// 連長一吼，假髮就動一下
async function bellow(id,w,o={}){const li=G.A.li;li.hs=16;li.tl=-.05;bg(async()=>{await wait(.10);li.tl=.10;await wait(.22);G.wig.kick({up:5,yaw:rnd(-2,2),pit:3});if(w)G.wig.to(w);sfx('slip',{v:.7,rate:rnd(.9,1.2)});li.tl=0});await say('li',id,{gap:.05,...o});lol(o.lol??.08,{q:1})}
// ── 報數
async function bark(o={}){const d=G.A.dog;d.pant=0;sfx(o.big?'bark2':'bark',{v:o.v??1,rate:o.rate||rnd(.97,1.04)});UI.speak({k:'dog',t:o.t||'汪！',st:'shout',name:'學長'});d.mouth=1;d.tp=-.22;await wait(.17);d.mouth=0;d.tp=0;await wait(.20);if(o.keep!==1)UI.say();d.pant=1}
async function count(o){const q=o.rev?[...ROW].reverse():ROW,T=o.T,me5=q.indexOf('me'),li=G.A.li;noEye();S.cnt={q,i:-1,res:0};F.okCh=1;let bad=0;for(let i=0;i<q.length;i++){const k=q[i];if(i<me5&&i<me5-1&&F.ch>.5&&bad===0){bad=2}if(bad)break;S.cnt.i=i;S.cnt.t=G.T;o.beat&&o.beat(k,i);
  if(k==='me'){const win=T*1.25+.10+help()*.16+(S.hard?-.10:.12),id=o.v||'am_12';sfx('tick',{v:.5});const ok=await Clk.until(opened,win).then(opened);if(!ok){bad=1;break}S.cnt.res=1;const c=POS('lip');if(c)UI.burst(c.x,c.y+8,9,{k:'drop',c:'rgba(255,255,255,.85)',v:300,s:3.4,up:60});G.shake=Math.max(G.shake,.14);UI.speak({k:'me',t:'六！',st:'shout',name:''});Snd.voice(id,{v:1.15});sfx('good',{v:.5});S.close={t:0,lim:Math.max(.55,T*1.5)+help()*.15};await wait(Math.max(.26,T*.78))}
  else if(k==='dog'){bg(()=>bark({keep:1}));await wait(o.rev?T*.92:.42)}
  else{const a=G.A[k];bg(()=>say(k,o.loud?(k==='lin'?'lin_23':k+'_2'):(k==='lin'?'lin_01':k+'_1'),{gap:0,nosub:1}));UI.speak({k,t:CNUM[k],st:'shout',name:''});a.hs=16;a.tl=.05;bg(async()=>{await wait(.15);a.tl=0});await wait(T)}}
 UI.say();const r=bad?bad:0;if(bad)S.cnt.res=-1;await wait(.12);if(!S.close)F.okCh=0;else bg(async()=>{await wait(.7);F.okCh=0});bg(async()=>{const c=S.cnt;await wait(.55);if(S.cnt===c)S.cnt=null});return r}
// 沒喊到就重來；兩次以後放水
async function counts(o){for(let k=0;;k++){const r=await count(o);if(!r){S.stats.done++;return}S.stats.miss=(S.stats.miss||0)+1;S.help=Math.min(4,S.help+.5);o.T*=1.10;o.reset&&o.reset();G.shot('c_li',{});lol(.05,{q:1});await say('li',r===2?'li_16':'li_15');if(k===0&&r===1&&!o.told){o.told=1;UI.hint('輪到「六」的時候，按住下巴往下拉');await wait(1.6);UI.hint()}await wait(.25);o.again&&await o.again()}}
// ── 蚊子
const mosP=k=>{const h=F.h,q={no:F.LM[30],cL:[-5.1,-.9,9],cR:[5.1,-.9,9],fh:[.3,8.4,9]}[k],i=G.mi=G.mi||{},id=i[k]??(i[k]=h.near(...q)),v=h.at(id,V3());const n=k==='no'?V3(0,.35,.95):k==='fh'?V3(0,.35,.95):V3(q[0]>0?.55:-.55,.10,.83);return{p:v.addScaledVector(n,.62).applyMatrix4(h.mesh.matrixWorld),n}};
const linP=()=>{const A=G.A.lin,h=A.head;A.root.updateMatrixWorld(true);const i=G.mil=G.mil||h.near(...h.lm[30]);return{p:h.at(i,V3()).addScaledVector(V3(0,.3,.95),.62).applyMatrix4(h.mesh.matrixWorld),n:V3(0,.35,.95)}};
const orient=(m,n)=>{const up=n.clone().normalize(),f=V3(0,1,0).addScaledVector(up,-up.y).normalize(),x=up.clone().cross(f);m.g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,up,f.negate()))};
async function mosFly(get,t,o={}){const m=G.mos,a=m.p.clone(),sd=rnd(-1,1),up=o.up??.05;m.sit=0;m.st='fly';m.g.scale.setScalar(m.s);let hit=0;await loop(t,q=>{if(hit||m.st!=='fly')return;const b=get().p,e=ease(q);m.p.lerpVectors(a,b,e);m.p.y+=Math.sin(q*Math.PI)*up+Math.sin(q*17)*.006*(1-q);m.p.z+=Math.sin(q*Math.PI)*(o.z??.05);m.p.x+=Math.sin(q*9)*.010*sd*(1-q);const d=b.clone().sub(a);m.g.quaternion.setFromUnitVectors(V3(0,0,1),d.lengthSq()>1e-6?d.normalize():V3(0,0,1))});if(m.st!=='fly')return false;if(!get().n){m.st='hov';return true}m.sit=1;m.st='sit';m.at=get;return true}
Game.prototype.mosTick=function(dt){const m=this.mos;if(!m||!m.g.visible){Snd.loop('buzz',0);if(F)F.crossT=0;}else{const a=POS('no');Snd.loop('buzz',m.st==='sit'?.10:.42*clamp(1.3-m.p.length()*1.2,.2,1),m.st==='sit'?.9:1.0+.12*Math.sin(this.T*5));if(m.st==='sit'&&m.at){const q=m.at();m.p.copy(q.p);orient(m,q.n);m.bt=(m.bt||0)+dt}F.crossT=m.st==='sit'&&m.k==='no'?.20:0;if(!S.watch)F.look=m.g.visible&&m.st!=='sit'?[clamp(m.p.x*2.2,-.5,.5),clamp(m.p.y*2.4,-.3,.4)]:m.k==='no'?[0,-.22]:m.k==='fh'?[0,.40]:[m.k==='cL'?-.45:.45,-.12]}F.cross=damp(F.cross||0,F.crossT||0,14,dt);
 for(const b of this.bumps||[]){F.h.at(b.i,b.m.position);b.a=Math.min(1,b.a+dt*3);b.m.scale.set(.62*b.a,.62*b.a,.40*b.a)}};
const bump=k=>{G.bumps=G.bumps||[];const id=F.h.near(...{no:[.9,.5,12.6],cL:[-5.4,.1,9],cR:[5.2,-1.8,9],fh:[1.4,8.0,9]}[k]);if(G.bumps.some(b=>b.k===k))return;const m=new THREE.Mesh(baseAttr(new THREE.SphereGeometry(1,16,12),[.66,.20,.13]),Film.mat(F.rig,{rough:.4,gloss:.25}));m.frustumCulled=false;F.h.mesh.add(m);G.bumps.push({m,i:id,a:0,k})};
const noBumps=()=>{for(const b of(G&&G.bumps)||[])b.m.removeFromParent();if(G)G.bumps=[]};
// 吹出去的風
const puffFx=(x,y,ax,ay,o={})=>{const an=Math.hypot(ax,ay)<.4?null:Math.atan2(-ay,ax);for(let i=0;i<16;i++)UI.ps.push({k:'d',x,y,vx:an===null?rnd(-260,260):Math.cos(an+rnd(-.26,.26))*rnd(260,620),vy:an===null?rnd(-60,260):Math.sin(an+rnd(-.26,.26))*rnd(260,620),g:0,a:0,l:rnd(.22,.45),s:rnd(5,12),r:0,vr:0,c:'rgba(255,255,255,.75)'})};
function onBlow(M){const p=POS('lip');sfx('blow',{v:.5+.5*M.pc,rate:rnd(.95,1.1)});if(p){puffFx(p.x,p.y,M.ax,M.ay);UI.pop('呼',p.x+M.ax*18,p.y-M.ay*18-6,{s:24+16*M.pc,c:'#fff',l:.6})}S.blow={ax:M.ax,ay:M.ay,c:M.pc,t:G.T};if(S.onBlow)S.onBlow(S.blow)}
// 蚊子停在 k，等你把牠吹走
async function mosSit(k,o={}){const m=G.mos;m.k=k;m.bt=0;F.blowOn=1;F.okBl=!(S.eye&&S.eye.st==='look');S.mos=k;const lim=(o.lim??(S.hard?2.8:4.0))+help()*.8;let gone=0;S.onBlow=b=>{if(m.st!=='sit')return;const a=POS('lip'),t=POS2(m.p);if(!a||!t)return;const dx=(t.x-a.x),dy=-(t.y-a.y),l=Math.hypot(dx,dy)||1,al=Math.hypot(b.ax,b.ay),cs=al<.35?(k==='no'?.8:.3):(dx*b.ax+dy*b.ay)/(l*al);if(cs>(S.hard?.80:.62)&&b.c>(k==='fh'?.72:.34)){gone=1;m.st='off';m.bv=[b.ax,b.ay]}else{F.L=Math.min(.95,F.L+.015);UI.pop('沒中',a.x+b.ax*20,a.y-b.ay*20-30,{s:22,c:'#fff'})}};
 while(!gone){await Clk.until(()=>gone||m.bt>lim&&!S.teach,40);if(!gone){m.bt=0;sfx('bite');const c=POS2(m.p);if(c)UI.pop('叮',c.x+24,c.y-20,{s:34,c:'#ff5a34'});bump(k);lol(.06,{q:1});F.L=Math.min(.95,F.L+.06);F.hp=-.05}}
 S.mos=null;S.stats.done++;sfx('perfect',{v:.6});const b=m.bv,v=V3(b[0],b[1]+.4,1.2).normalize();m.sit=0;const p0=m.p.clone();return{p0,v}}
const POS2=v=>{const p=v.clone().project(F.cam);return{x:(p.x*.5+.5)*G.w,y:(.5-p.y*.5)*G.h}};
const mosOff=async(r,t=.5)=>{const m=G.mos;m.st='fly';await loop(t,q=>{m.p.copy(r.p0).addScaledVector(r.v,.20*Math.sin(q*1.57)*1.0);m.p.y+=.03*q;m.g.rotation.z+=.5})};
// ── 扮鬼臉：同一招用久了就膩，要一直換
const UGW={pig:1.15,nsx:.7,nd:.6,wide:.95,skew:.85,sad:.35,fish:1.15,puff:.95,brow:.75,bup:.35,bdn:.40,jaw:.45,free:.8};
const UGN={pig:'豬鼻子',nsx:'歪鼻子',nd:'大象',wide:'大嘴巴',skew:'歪嘴',fish:'金魚',puff:'肉包',brow:'高低眉',free:'拉皮',jaw:'河馬'};
function duelUp(dt){const d=S.duel,u=F.ugly(),e=S.eye,can=!d.hold&&!(e&&e.st==='look'&&!d.mir);let sc=0,top=null,tv=0;for(const k in UGW){const f=d.fat[k]=d.fat[k]||0,v=u[k]*UGW[k]*(1-f*.92);sc+=v;if(v>tv&&UGN[k]){tv=v;top=k}d.fat[k]=clamp(f+(u[k]>.35?dt/(S.hard?1.5:2.0):-dt/5.5))}sc=Math.min(1.9,sc);d.sc=sc;if(can&&sc>.25){d.v=Math.min(1,d.v+sc*(d.rate||.20)*dt*(S.hard?.85:1)*(1+help()*.15));d.cool=.6;F.L=Math.max(0,F.L-Math.min(1,sc)*dt*(S.hard?.035:.055))}else{d.cool=(d.cool||0)-dt;if(d.cool<0)d.v=Math.max(d.fl||0,d.v-dt*.018)}
 if(top&&tv>.55&&can&&top!==d.top){d.top=top;const a=POS('no');if(a)UI.pop(UGN[top]+'！',a.x+pick([-1,1])*rnd(70,110),a.y-F.ppc*6,{s:30,c:'#ffd23c',l:1.0});sfx('boing',{v:.5,rate:rnd(1,1.4)});if((d.sn=(d.sn||0)+1)<4)setTimeout(()=>{if(S.duel===d)snapFace('ugly')},220)}
 if(top&&d.fat[top]>.86&&!d.bored&&u[top]>.4&&can){d.bored=1.6;const p=G.mouthAt(d.k);UI.pop('膩了，換一招',p?clamp(p.x,90,G.w-90):G.w/2,p?p.y-50:G.h*.3,{s:23,c:'#fff',l:1.2,r:0})}if(d.bored)d.bored=Math.max(0,d.bored-dt);if(u&&tv<.2)d.top=null;d.on&&d.on(d,dt)}
// ── 哨子一響，全連就動
async function tweet(n=1,o={}){for(let i=0;i<n;i++){sfx('whis',{v:o.v??.9,rate:rnd(.96,1.05)});const p=G.mouthAt('ba');if(p&&!o.q)UI.pop('嗶',p.x+rnd(-24,24),p.y-26,{s:rnd(26,38),c:'#fff'});S.rest=S.rest?0:1;ease2(S.rest);bg(async()=>{await wait(.10);sfx('stomp',{v:.8});if(G.cur()&&G.cur().live)G.shake=Math.max(G.shake,.12)});await wait(o.t??.30)}}
const ease2=v=>{const a=G.rst??0;bg(()=>loop(.16,q=>restPose(lerp(a,v,ease(q)))))};
// 立正 ⇄ 稍息：左腳往旁邊、手到背後
const restPose=v=>{G.rst=v;for(const k of['s1','s2','s3','s4','lin']){const A=G.A[k];if(A.inF)continue;const p=POST[k];A.root.position.x=p[0]+.055*v;A.root.position.y=p[1]-.012*v+.03*Math.sin(v*Math.PI);for(const q of G.arm[k]){const s=q.o.s;q.H.set(s*lerp(q.o.hx||.196,.128,v),-A.PY-lerp(.735,.515,v),lerp(-.012,s>0?-.285:-.258,v));q.H.x+=s*(k==="lin"?.135:.115)*Math.sin(Math.pow(v,.62)*Math.PI);q.pole.set(s*lerp(.35,1,v),-.1,lerp(-1,-.3,v));q.palm.set(-s*(1-v),0,lerp(.06,-1,v));q.aim=V3(-s*lerp(.02,.80,v),lerp(-1,-.62,v),lerp(.05,-.05,v))}G.legs2[k].scale.x=CM*({lin:1.10,s1:1.04}[k]||1)*(1+.08*v)}const M=G.st.men,d=G._d=G._d||new THREE.Matrix4();G.st.menL.forEach((l,i)=>{d.copy(l.m);d.elements[12]+=.055*v;d.elements[13]+=.03*Math.sin(v*Math.PI);M.setMatrixAt(i,d)});M.instanceMatrix.needsUpdate=true};
// 光頭的反光
const glint=(k='li',big=1)=>{const A=G.A[k],p=A.inF?POS2(V3(.6,12.6,6.0).applyMatrix4(A.head.mesh.matrixWorld)):G.scr3(A,-1.5,13.2,5.6);G.gl={x:p.x,y:p.y,t:0,s:big,k};sfx('shine',{v:.8})};
