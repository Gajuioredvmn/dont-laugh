// 模擬玩家：反應時間、手速、最多兩根手指
window.mkBot=(o)=>{o=Object.assign({rt:.45,sd:.1,drag:.2,miss:.04,gulp:.5,tis:.8,bubRt:.6,rot:3.2,bubMiss:.12},o);const fx=[null,null];const seen=new Map();let bt=new Map();const N=()=>Math.max(.12,o.rt+o.sd*(Math.random()+Math.random()+Math.random()-1.5)*1.3);let t=0,gc=0,wd=0,wj=0;
return dt=>{t+=dt;if(S.st==='play'){const nf=used()+(S.watch&&S.watch.sad?F.jOn?1:2:0)+(UI.bub.length?1:0);window.__mf=Math.max(window.__mf||0,nf);window.__ma=Math.max(window.__ma||0,used())}if(G.full||(S.st!=='play'&&S.st!=='rel')){for(let i=0;i<2;i++)if(fx[i]){F.up('b'+i);fx[i]=null}return}F.view(0,0,G.w,G.h);F.grp.updateMatrixWorld(true);const A=F.anchors();
 const rel=i=>{const f=fx[i];if(!f)return;F.up('b'+i);fx[i]=null};
 for(let i=0;i<2;i++){const f=fx[i];if(!f)continue;f.t+=dt;if(f.m==='drag'){const k=Math.min(1,f.t/o.drag);F.move('b'+i,f.x0+(f.dx||0)*k,f.y0+(f.dy||0)*k)}else if(f.m==='rot'){if(F.jS<.93)f.a+=dt*o.rot;const c=A.lip,R=F.ppc*4.2;F.move('b'+i,c.x+Math.cos(f.a)*R,c.y+Math.sin(f.a)*R)}
  if(f.end&&f.end(f))rel(i);else if(f.t>(f.mx||6))rel(i)}
 const free=()=>o.one?fx[0]?-1:0:fx[0]?fx[1]?-1:1:0,lk=!S.hard;const put=(p,cfg)=>{const i=free();if(i<0)return false;const a=A[p];if(!a)return false;const r=F.down('b'+i,a.x+(Math.random()-.5)*14,a.y+(Math.random()-.5)*14);if(!r)return false;fx[i]=Object.assign({p,t:0,x0:r.x0,y0:r.y0},cfg);if(r.k!==p&&!(p[0]==='c'&&r.k&&r.k[0]==='c')){rel(i);return false}return true};
 if(S.st==='rel'){for(const p of['mL','mR'])if(!F.held(p)&&F.s[p]<.99&&Math.random()<.05)put(p,{m:'drag',dy:-90,end:f=>f.t>.7});return}
 // 假牙：抓住往旁邊拉
 if(F.denOn&&G.db&&G.db.free&&!F.held('no')&&free()>=0){if(!wd)wd=t+N()+.5;if(t>wd)put('no',{m:'drag',dx:F.ppc*7,dy:0,end:f=>!F.denOn||f.t>1.2})}else wd=0;
 // 筊：轉到哭臉再按住
 if(F.jOn&&S.watch&&S.watch.sad){if(!wj)wj=t+N();const i=free();if(t>wj&&i>=0&&!(F.att.ck&&F.jS>.75)&&!Object.values(F.touch).some(q=>q.k==='jiao')){const c=A.lip,R=F.ppc*4.2,r=F.down('b'+i,c.x+R,c.y);if(r)fx[i]={p:'jiao',m:'rot',t:0,a:0,x0:c.x+R,y0:c.y,mx:99,end:()=>!F.jOn}}}else wj=0;
 // 念頭泡泡
 for(const b of UI.bub){if(!bt.has(b))bt.set(b,t+o.bubRt*(.8+Math.random()*.6)+(Math.random()<o.bubMiss?1.4:0));if(t>bt.get(b)&&free()>=0){bubHit(b.x,b.y);bt.set(b,t+.4)}}
 // 攻擊
 const L=[];for(const k in F.att){const a=F.att[k];if(!seen.has(a))seen.set(a,t+N()+(Math.random()<o.miss?.7:0));if(t>=seen.get(a))L.push(k)}
 L.sort((x,y)=>(x==='ck'?-1:0)-(y==='ck'?-1:0));
 for(const k of L){if(k==='ck'){for(let i=0;i<2;i++)if(fx[i]&&(fx[i].p[0]==='m'&&!F.att[fx[i].p]||fx[i].p==='jiao'&&F.jS>.9))rel(i);if(lk){for(const p of['cL','cR'])if(!F.held(p)&&!(o.one&&F.held(p==='cL'?'cR':'cL')))put(p,{end:f=>!F.att.ck&&f.t>.1})}else if(!F.held('cL')&&!F.held('cR')&&!fx[0]&&!fx[1]){put('cL',{end:f=>!F.att.ck&&f.t>.1});put('cR',{end:f=>!F.att.ck&&f.t>.1})}}
  else if(!F.held(k)){if(o.one&&fx[0]&&!F.att[fx[0].p]&&fx[0].p!=='th')rel(0);put(k,k[0]==='m'?{m:'drag',dy:62+Math.random()*30,end:f=>!F.att[k]&&f.t>.12&&!(S.watch&&S.watch.sad)}:{end:f=>!F.att[k]&&f.t>.1})}}
 if(S.watch&&S.watch.sad&&!L.length&&!F.jOn)for(const k of['mL','mR'])if(!F.held(k)&&!(o.one&&F.s[k]<-.75))put(k,{m:'drag',dy:80,end:f=>!S.watch||o.one&&f.t>o.drag+.15,mx:9});
 gc-=dt;if((F.L>o.gulp||S.teach==='th')&&F.cool<=0&&free()>=0&&gc<0){gc=.5+Math.random()*.3;put('th',{m:'drag',dy:80,end:f=>f.t>.35})}
 if(F.L>o.tis&&!F.denOn&&!F.jOn&&S.tissue>0&&F.tis<=0&&Math.random()<dt*4)tissue()}};
