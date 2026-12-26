// 第二關的模擬玩家：rt=反應時間 greed=回頭訊號出現後多久才放手 mx=最多幾根手指
window.mkBot2=o=>{o=Object.assign({rt:.40,sd:.12,greed:0,mx:2,laze:.12,blowErr:.12},o);const fx={};let t=0;const seen=new Map();const N=()=>Math.max(.14,o.rt+o.sd*(Math.random()+Math.random()+Math.random()-1.5)*1.3);const R=(k)=>{if(!seen.has(k))seen.set(k,t+N());return t>=seen.get(k)};let ug=0,un=0,cK=null,eK=null,rk=null,look=0;const n=()=>Object.keys(fx).length;
return dt=>{t+=dt;if(S.st!=='play'&&S.st!=='rel'&&S.st!=='rel1'){for(const k in fx){F.up(k);delete fx[k]}return}F.view(0,0,G.w,G.h);F.grp.updateMatrixWorld(true);const A=F.anchors(),pp=F.ppc;
 window.__mf=Math.max(window.__mf||0,n());
 const up=k=>{if(fx[k]){F.up(k);delete fx[k]}},put=(k,p,c)=>{if(fx[k]||n()>=o.mx)return false;const a=A[p];if(!a)return false;const r=F.down(k,a.x+(Math.random()-.5)*12,a.y+(Math.random()-.5)*12);if(!r)return false;if(c.need&&r.k!==c.need){F.up(k);window.__wr=(window.__wr||0)+1;window.__wl=(window.__wl||'')+c.need+'>'+r.k+' ';return false}fx[k]=Object.assign({t:0,x0:r.x0,y0:r.y0,d:.14},c);return true};
 for(const k in fx){const f=fx[k];f.t+=dt;const q=Math.min(1,f.t/f.d);F.move(k,f.x0+(f.dx||0)*q,f.y0+(f.dy||0)*q);if(f.end(f))up(k)}
 const e=S.eye,danger=e&&(e.st==='look'||e.st==='tell');
 if(danger&&eK!==e.st+e.t.toFixed(0)){}
 if(S.st==='rel'){for(const p of['mL','mR'])if(!F.held(p)&&F.s[p]<.99)put('r'+p,p,{dy:-pp*2.6,end:f=>f.t>.8});return}
 // 開口
 const mine=S.cnt&&S.cnt.q[S.cnt.i]==='me'&&!S.cnt.res,ask=S.ask!=null||S.teach==='chin';if(mine||ask){const key=mine?S.cnt:S.ask!=null?S.askT:'tc';if(R(key)&&!fx.ch){for(const k in fx)up(k);put('ch','chin',{dy:pp*2.3,need:'chin',end:f=>F.ch>.55&&f.t>.12||f.t>1.5})}return}
 // 吹
 if(F.blowOn){for(const k in fx)if(k!=='bl')up(k);const m=G.mos,c=A.lip;if(S.eye&&S.eye.st==='look'){up('bl');return}
  if(m.g.visible&&c){const p=POS2(m.p),dx=p.x-c.x,dy=p.y-c.y,l=Math.hypot(dx,dy)||1,er=(Math.random()-.5)*o.blowErr*6;const go=(ax,ay,min)=>{if(!fx.bl){put('bl','lip',{dx:ax*pp*3+er*10,dy:ay*pp*3+er*10,need:'mo',end:f=>f.go&&f.go()});if(fx.bl){fx.bl.at=t}}return fx.bl&&F.mo.c>=min};
   if(S.mos&&m.st==='sit'){if(R(m.at)){if(go(dx/l,dy/l,.80)&&fx.bl.t>.25)up('bl')}}
   else if(S.onBlow&&(m.st==="fly"||m.st==="hov")){const fwd=S.act===2&&S.seen.fwd&&G.A.lin.t.cheekPuff>1&&Math.abs(m.p.z-.17)<.03;if(fwd){if(go(0,0,.97)&&fx.bl.t>.55)up('bl')}else{const d=m.p.distanceTo(V3(0,-.03,.12));if(d<.30)go(-1,0,.3);if(fx.bl&&d<.13&&R('r'+(rk=rk||0)))up('bl')}}
   else if(S.onBlow&&m.st==='sit'){if(go(-1,0,.3)&&fx.bl.t>.2){up('bl')}}else if(fx.bl&&fx.bl.t>1.5)up('bl')}return}
 // 口令
 if(S.order){if(!R(S.order.k+S.order.lim))return;const L={fierce:[['bL',1],['bR',1]],up:[['bL',-1],['bR',-1]],down:[['mL',1],['mR',1]],worse:F.s.bL<-.5&&F.s.bR<-.5?[['mL',1],['mR',1]]:[['bL',1],['bR',1]]}[S.order.k];for(const k in fx)if(!L.some(q=>'o'+q[0]===k))up(k);for(const[p,d]of L)if(!F.held(p))put('o'+p,p,{dy:d*pp*2.4,need:p,end:f=>!S.order});return}
 // 扮鬼臉
 if(S.duel&&!S.duel.hold&&S.duel.rate>0&&!(e&&e.st==='look'&&!S.duel.mir)&&!(danger&&!S.duel.mir)&&F.L<.80){const atts=Object.keys(F.att);if(atts.length&&F.L>.6){for(const k in fx)if(k[0]==='u')up(k)}else{ug-=dt;if(ug<0){for(const k in fx)if(k[0]==='u')up(k);un++;ug=1.5+Math.random()*.6;const mv=[[['no',0,-2.6]],[['cL',0,0],['cR',0,0]],[['mL',-2.6,1],['mR',2.6,1]],[['cL',0,0]],[['mL',0,-2],['mR',0,2]],[['no',2.6,0]],[['bL',0,-2],['bR',0,2]]][un%7];mv.forEach((q,i)=>put('u'+i,q[0],{dx:q[1]*pp,dy:q[2]*pp,end:f=>false}))}return}}
 for(const k in fx)if(k[0]==='u')up(k);
 // 他要回頭了 / 正在看：放手
 if(danger){if(!look)look=t+N()+o.greed;if(t>look){for(const k in fx)if(k[0]==='s')up(k)}}else look=0;
 // 自己翹起來的嘴角
 for(const k in F.att){const a=F.att[k];if(a.t<a.tel||!R(a))continue;if(k[0]==='m'||k==='no'){up('s'+k);if(!F.held(k))put('a'+k,k,{dy:k==='no'?0:pp*2.3,end:f=>!F.att[k]&&f.t>.1})}}
 // 偷笑
 const safe=e&&(e.st==='away'||e.st==='shut')||S.teach==='sneak';if(safe&&!danger&&F.L>(S.teach?0:o.laze)&&!Object.keys(F.att).length&&!(S.duel?.rate&&!S.duel.hold)){if(R(S.teach?'teach':e))for(const p of['mL','mR'])if(!F.held(p))put('s'+p,p,{dy:-pp*2.3,need:p,end:f=>F.L<.03&&!S.teach||F.att.mL||F.att.mR})}}};
