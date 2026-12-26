// 黑白電影打光：所有材質共用。uCol=這個東西有多少顏色；uWave=顏色擴散的球（結局用）
const Film=(()=>{
const NM=27;
const VC=`
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;
in vec3 position;in vec3 normal;in vec2 uv;in vec3 color;in vec2 aMA; // aMA: 材質編號, 遮蔽
#ifdef MORPH
uniform highp sampler2DArray uMo;uniform vec2 uMw[${NM}];uniform int uMi[${NM}];uniform int uMn,uMv;uniform float uHideT,uCut,uBigT;uniform vec4 uHc[10];uniform vec4 uHd[10];uniform vec4 uLump;uniform vec4 uBul[2];uniform vec4 uNk; // 脖子：下半截留在領子裡，上半截跟著頭彎
vec3 rotA(vec3 v,vec3 k,float a){float c=cos(a),s=sin(a);return v*c+cross(k,v)*s+k*dot(k,v)*(1.-c);}
#endif
#ifdef BEND
uniform vec4 uBend; // 繞 x 軸彎：樞紐 y,z、角度、長度
uniform vec4 uTwist;
#endif
#ifdef INST
in mat4 instanceMatrix;in vec4 iDat;
#endif
vec3 P0;
void deform(out vec3 p,out vec3 n){p=position;n=normal;P0=position;
#ifdef MORPH
 int id=gl_VertexID;ivec2 q=ivec2(id%256,id/256);float s=clamp(.5+position.x/4.3,0.,1.);
 if(uHideT>.5&&abs(aMA.x-3.)<.5){p=vec3(0.,-2.,0.);return;}
 if(abs(aMA.x-1.)<.5&&position.y>uCut){p=position*.55+vec3(0.,2.,0.);return;}
 if(id<uMv)for(int k=0;k<uMn;k++){int i=uMi[k];float w=mix(uMw[i].x,uMw[i].y,s);if(abs(w)<.002)continue;p+=texelFetch(uMo,ivec3(q,i*2),0).xyz*w;n+=texelFetch(uMo,ivec3(q,i*2+1),0).xyz*w;}
 if(uBigT>0.&&abs(aMA.x-3.)<.5){vec3 q=position-vec3(0.,-3.3,7.6);p+=q*vec3(.02,.17,.02)*uBigT+vec3(0.,0.,.12*uBigT);}
 n=normalize(n);vec3 a=abs(n.y)<.9?vec3(0,1,0):vec3(1,0,0);vec3 t=normalize(cross(a,n)),b=cross(n,t),T=t,B=b,D=vec3(0);
 for(int k=0;k<10;k++){float R=uHc[k].w;if(R<=0.)continue;vec3 v=P0-uHc[k].xyz;float r2=dot(v,v)/(R*R);if(r2>=1.)continue;float g=1.-r2,w=g*g;vec3 gr=-4.*g/(R*R)*v;vec3 d=uHd[k].w>.5?n*uHd[k].x:uHd[k].xyz;D+=d*w;T+=d*dot(gr,t);B+=d*dot(gr,b);}
 if(uLump.w>0.){vec3 v=P0-uLump.xyz;float R=5.4,r2=dot(v,v)/(R*R);if(r2<1.){float g=1.-r2,w=g*g;vec3 gr=-4.*g/(R*R)*v;vec3 d=normalize(vec3(n.x,n.y*.3,n.z))*uLump.w;D+=d*w;T+=d*dot(gr,t);B+=d*dot(gr,b);}}
 for(int k=0;k<2;k++)if(uBul[k].w>.01){vec3 v=P0-uBul[k].xyz;float R=2.7,r2=dot(v,v)/(R*R);if(r2<1.){float g=1.-r2,w=g*g;vec3 gr=-4.*g/(R*R)*v;vec3 d=n*uBul[k].w;D+=d*w;T+=d*dot(gr,t);B+=d*dot(gr,b);}}
 p+=D;n=normalize(cross(T,B));
 if(abs(uNk.w)>.001){float w=smoothstep(-6.2,-15.,position.y+.38*max(position.z-1.5,0.));if(w>0.){vec3 pv=vec3(0.,-9.,-2.);p=pv+rotA(p-pv,uNk.xyz,-uNk.w*w);n=rotA(n,uNk.xyz,-uNk.w*w);}}
#endif
#ifdef BEND
 {float l=clamp((p.y-uBend.x)/uBend.w,0.,1.);l=l*l*(3.-2.*l);float a=uBend.z*l,c=cos(a),s2=sin(a);vec3 o=vec3(0,uBend.x,uBend.y);vec3 v=p-o;p=o+vec3(v.x,v.y*c-v.z*s2,v.y*s2+v.z*c);n=vec3(n.x,n.y*c-n.z*s2,n.y*s2+n.z*c);
 float a2=uTwist.x*l,c2=cos(a2),s3=sin(a2);v=p-o;p=o+vec3(v.x*c2+v.z*s3,v.y,-v.x*s3+v.z*c2);n=vec3(n.x*c2+n.z*s3,n.y,-n.x*s3+n.z*c2);
 float a3=uTwist.y*l,c3=cos(a3),s4=sin(a3);v=p-o;p=o+vec3(v.x*c3-v.y*s4,v.x*s4+v.y*c3,v.z);n=vec3(n.x*c3-n.y*s4,n.x*s4+n.y*c3,n.z);}
#endif
}`;
const VS=VC+`
out vec3 vN,vW,vR,vC;out vec2 vU,vM;out vec4 vS;out vec3 vO;uniform mat4 uSM;
void main(){vec3 p,n;deform(p,n);mat4 M=modelMatrix;
#ifdef INST
 M=modelMatrix*instanceMatrix;
#endif
 vec4 w=M*vec4(p,1.);vN=normalize(mat3(M)*n);vW=w.xyz;vR=position;vO=p;vC=color;vU=uv;vM=aMA;
#ifdef INST
 vC*=iDat.rgb;vU.y+=iDat.w;
#endif
vS=uSM*(w+vec4(vN*uSbias(),0.));gl_Position=projectionMatrix*viewMatrix*w;}`.replace('uSbias()','.012');
const DV=VC+`uniform mat4 uSM;void main(){vec3 p,n;deform(p,n);mat4 M=modelMatrix;
#ifdef INST
 M=modelMatrix*instanceMatrix;
#endif
 gl_Position=uSM*M*vec4(p,1.);}`;
const COL=`
vec3 toneC(vec3 c){c=max(c,0.);return c*(1.+c*.12)/(1.+c*.62);}
vec3 film(vec3 c,float amt){c=toneC(c);c=pow(c,vec3(1./2.2));float g=dot(c,vec3(.34,.56,.10));g=mix(g,smoothstep(.0,1.,g),.62);vec3 bw=vec3(g)*vec3(1.,.988,.965)+vec3(.012,.012,.016);vec3 col=mix(c,smoothstep(vec3(0.),vec3(1.),c),.35);return mix(bw,col,amt);}`;
const FS=`precision highp float;precision highp sampler2D;
in vec3 vN,vW,vR,vC,vO;in vec2 vU,vM;in vec4 vS;out vec4 o;
uniform vec3 cameraPosition;uniform vec3 uKd,uFd,uRd;uniform vec4 uL;uniform vec3 uKc,uAc; // 主光、補光、輪廓光方向；強度(key,fill,rim,amb)
uniform sampler2D uSh;uniform vec4 uShP;uniform float uCol;uniform vec4 uWave;uniform float uWaveS;uniform float uDim;uniform vec3 uTint;uniform float uAlpha;uniform vec4 uSpec; // 粗糙, 強度, 絨, 金屬
uniform vec4 uFog;uniform float uT;
#ifdef SKIN
uniform sampler2D uA,uB;uniform vec4 uWr;uniform vec4 uLump;uniform vec3 uGlow;uniform vec4 uGaze;uniform vec4 uEyeC[2];uniform vec4 uTear;uniform float uFlush;uniform vec3 uIris;uniform float uEyeR;uniform float uSweat;uniform vec4 uGp;uniform vec4 uNc;
#endif
#ifdef TEX
uniform sampler2D uTx;
#endif
#ifdef LMAP
uniform sampler2D uLm;uniform float uLk;
#endif
uniform vec4 uSun; // 大太陽：x=1 開；影子偏藍、亮面偏暖
`+COL+`
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float shadow(vec3 n){if(uShP.x<.5)return 1.;vec3 s=vS.xyz/vS.w*.5+.5;if(s.x<0.||s.y<0.||s.x>1.||s.y>1.||s.z>1.)return 1.;float a=0.,r=uShP.y;float th=h12(gl_FragCoord.xy)*6.283;vec2 e=vec2(cos(th),sin(th));mat2 m=mat2(e.x,e.y,-e.y,e.x);
 const vec2 k[8]=vec2[8](vec2(-.33,.12),vec2(.31,-.34),vec2(.1,.72),vec2(-.75,-.28),vec2(.76,.3),vec2(-.42,.83),vec2(-.12,-.86),vec2(.62,-.75));for(int i=0;i<8;i++)a+=step(s.z-uShP.z,texture(uSh,s.xy+m*k[i]*r).r);return a*.125;}
#ifdef CAMO
float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 camo(vec3 c){const float S=1.05;vec3 q=(floor(c/S)+.5)*S;float j=(h13(q+9.)-.5)*.13;float a=vn3(q*vec3(.105,.15,.12)+3.)+j,b=vn3(q*vec3(.12,.19,.13)+27.)+j,d=vn3(q*vec3(.15,.23,.16)+61.)+j;vec3 k=vec3(.330,.315,.185);k=mix(k,vec3(.125,.180,.075),step(.50,a));k=mix(k,vec3(.165,.100,.050),step(.62,b));k=mix(k,vec3(.034,.040,.028),step(.70,d));vec3 w=fwidth(c)/S;float e=smoothstep(.45,1.6,max(w.x,max(w.y,w.z)));return mix(k,mix(k,vec3(.190,.185,.100),.8),e);}
#endif
void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vW);if(!gl_FrontFacing)n=-n;float id=floor(vM.x+.5),ao=vM.y;vec3 al=vC*vC;float gloss=uSpec.y,rough=uSpec.x,col=uCol,sss=0.;vec3 em=vec3(0);float wet=0.;
#ifdef TEX
 {vec4 t=texture(uTx,vU);al=t.rgb*t.rgb*uTint;}
#else
 al*=uTint;
#endif
#ifndef SKIN
#ifdef CAMO
 if(id<.5)al=camo(CAMO>1?vec3(vU,CAMO==3?40.:7.):vR)*uTint;
#endif
 if(id>4.5&&id<5.5)em+=al*1.1;else if(id>5.5&&id<6.5){rough=.16;gloss=.85;}
#endif
#ifdef SKIN
 if(id<.5){vec4 a=texture(uA,vU),b=texture(uB,vU);al=a.rgb*a.rgb;sss=1.;
  float y=vR.y;float dw=y>4.2&&abs(vR.x)<1.15&&y<7.6?uWr.y:y>7.?uWr.x:uWr.z;float cr=(.5-b.g)*2.*dw;al*=1.-.30*clamp(cr,0.,1.);
  vec2 dx=dFdx(vU),dy=dFdy(vU);float h0=b.r+(b.g-.5)*dw,hx=texture(uB,vU+dx).r+(texture(uB,vU+dx).g-.5)*dw,hy=texture(uB,vU+dy).r+(texture(uB,vU+dy).g-.5)*dw;vec3 px=dFdx(vW),py=dFdy(vW);vec3 r1=cross(py,n),r2=cross(n,px);float dt=dot(px,r1);vec3 g=sign(dt)*((hx-h0)*r1+(hy-h0)*r2)*uGp.x;n=normalize(abs(dt)*n-g);
  if(uNc.w>0.){float q=smoothstep(-9.5,-13.6,vR.y+.25*max(vR.z,0.));al=mix(al,uNc.rgb,q);ao=mix(ao,max(ao,.8),q);}
  float hr=smoothstep(.012,.12,dot(al,vec3(.33)));gloss=(.08+.36*b.b)*mix(.25,1.,hr);rough=.43-.12*b.b;
  float fl=uFlush;float zone=exp(-dot((vR-vec3(4.2*sign(vR.x),.4,9.))*vec3(.26,.3,.16),(vR-vec3(4.2*sign(vR.x),.4,9.))*vec3(.26,.3,.16)))+.9*exp(-dot((vR-vec3(0.,-.1,12.5))*vec3(.5,.5,.3),(vR-vec3(0.,-.1,12.5))*vec3(.5,.5,.3)))+.8*exp(-dot((vR-vec3(7.8*sign(vR.x),2.,1.))*vec3(.4,.22,.25),(vR-vec3(7.8*sign(vR.x),2.,1.))*vec3(.4,.22,.25)));zone=clamp(zone,0.,1.);
  float f2=clamp(fl*1.25-(1.-zone)*.55,0.,1.);al=mix(al,al*vec3(1.02,.50,.42),f2*.75);col=max(col,clamp(f2*1.15+fl*.12,0.,1.));
  wet=uSweat*smoothstep(.55,.9,h12(floor(vR.xy*2.2))*.6+.4*b.b);gloss+=wet*.9;rough=mix(rough,.12,wet*.7);
  if(uLump.w>0.){float d=length((vR-uLump.xyz)*vec3(1.,.95,.62));float gl=exp(-d*d/uGp.y)*uGp.z;em+=uGlow*gl;col=max(col,clamp(gl*1.9,0.,1.));}
  if(uTear.x>0.){for(int s=0;s<2;s++){float sg=s==0?-1.:1.;float x0=3.35*sg+.35*sin(vR.y*.9+sg)+.12*sin(vR.y*2.7)+sg*(3.-vR.y)*.10;float dx2=abs(vR.x-x0);float top=2.6,bot=mix(2.4,-8.2,clamp(uTear.x*1.15-(s==1?.12:0.),0.,1.));float k=smoothstep(.40,.12,dx2)*step(bot,vR.y)*step(vR.y,top)*step(5.,vR.z);float hd=smoothstep(.62,.0,length(vec2(dx2,(vR.y-bot)*.8)))*step(5.,vR.z);k=max(k,hd);gloss+=k*2.4;rough=mix(rough,.09,k);al*=1.-.16*k;wet=max(wet,k);}}
 }else if(id>3.5&&id<4.5){int e=vR.x<0.?0:1;vec3 c=uEyeC[e].xyz;vec3 d=normalize(vR-c);float cg=e==0?uGaze.z:uGaze.w;vec3 gz=normalize(vec3(uGaze.x+cg,uGaze.y,1.));float a=acos(clamp(dot(d,gz),-1.,1.));float R=uEyeR;
  vec3 up=vec3(0,1,0);vec3 tx=normalize(cross(up,gz)),ty=cross(gz,tx);float an=atan(dot(d,ty),dot(d,tx));float st=.75+.25*sin(an*23.+sin(an*7.)*2.);float ir=smoothstep(R+.035,R-.035,a);float pu=smoothstep(R*.47+.03,R*.47-.03,a);float lb=smoothstep(R*.72,R,a);
  vec3 sc=vec3(.80,.77,.73)*(1.-.10*smoothstep(.6,1.4,a));sc=mix(sc,sc*vec3(1.,.70,.66),clamp(uFlush*.5+uTear.y*.45,0.,.7)*smoothstep(.45,1.1,a));vec3 ic=uIris*st*(1.-.55*lb)*(.75+.7*max(0.,-dot(d,ty)*2.));al=mix(sc,ic,ir);al=mix(al,vec3(.004),pu);gloss=.9;rough=.10;ao=mix(ao*ao*.75+.25*ao,1.,.42);
  vec3 hd=normalize(d-gz*0.);vec2 q=vec2(dot(d,tx),dot(d,ty));float s1=smoothstep(.115,.085,length(q-vec2(-.16,.20))),s2=smoothstep(.055,.03,length(q-vec2(.15,-.13)));em+=vec3(1.25)*s1*ao+vec3(.4)*s2*ao;
  float tl=uTear.y;if(tl>0.){float k=smoothstep(.10,.0,abs(vR.y-c.y+.95-.35*tl+.10*sin(vR.x*7.+uT*3.)))*.8+step(vR.y-c.y+.95-.35*tl,0.)*.35;em+=vec3(.55)*k*tl*ao;gloss+=k*tl;}
 }else if(id>1.5&&id<2.5){rough=.25;gloss=.4;ao*=ao;col=max(col,uFlush);}else if(id>2.5&&id<3.5){rough=.18;gloss=.6;ao=mix(ao,1.,.86);em+=al*.16*uL.x;col=max(col,uFlush);}else{rough=.42;gloss=.24;}
#endif
 vec3 L=uKd,H=normalize(L+v);float nl=dot(n,L),wr=mix(.12,.34,sss);float d=clamp((nl+wr)/(1.+wr),0.,1.);d=d*d*(1.-.35*sss)+d*.35*sss;float sh=shadow(n);sh=mix(sh,1.,smoothstep(.1,-.25,nl)*.0);float dk=d*mix(.10,1.,sh);
 float f=max(0.,dot(n,uFd)*.5+.5);f*=f;float am=.55+.45*n.y;float ka=mix(.45,1.,ao);
 vec3 lc=uKc*(dk*uL.x*ka)+vec3(f*uL.y*ao)+uAc*(am*uL.w*ao*ao);
 if(sss>.5){float tr=smoothstep(.0,.35,d)*(1.-smoothstep(.25,.7,d))*sh;lc*=1.+vec3(.30,.02,-.03)*tr;}
#ifdef LMAP
 {float l=texture(uLm,vU).r;l*=l;l*=uLk*mix(mix(.55,.40,uSun.x),1.,sh);lc=vec3(l)*mix(vec3(1.),mix(vec3(.70,.90,1.22),vec3(1.10,1.02,.88),smoothstep(.25,1.1,l)),uSun.x);}
#endif
 float nh=max(0.,dot(n,H)),nv=max(.02,dot(n,v));float a2=rough*rough;a2*=a2;float D=a2/(3.14*pow(nh*nh*(a2-1.)+1.,2.));float F=.04+.96*pow(1.-max(0.,dot(H,v)),5.);float sp=D*(F*3.2+.30)*gloss*clamp(nl*3.+.3,0.,1.)*mix(.15,1.,sh)*ka*uL.x*.5;sp=min(sp,2.2);
 float rm=pow(1.-nv,3.2)*smoothstep(-.35,.55,dot(n,uRd))*uL.z*ao;float fz=uSpec.z*pow(1.-nv,2.5)*.35*(am+.3)*ao;
 vec3 c=al*lc+vec3(sp)*mix(vec3(1.),al*2.,uSpec.w)+vec3(rm)*(.25+al)+vec3(fz)*(al+.06);c*=uDim;c+=em;
 if(uFog.w>0.){float z=length(cameraPosition-vW);c=mix(c,uFog.rgb,clamp((z-uFog.w)*.06,0.,.75));}
 float wv=uWave.w>0.?smoothstep(uWave.w,uWave.w-uWaveS,length(vW-uWave.xyz)):0.;float edge=uWave.w>0.?exp(-pow((length(vW-uWave.xyz)-uWave.w+uWaveS*.5)/(uWaveS*.35),2.))*.22:0.;c+=al*edge*vec3(1.,.8,.45);
 o=vec4(film(c,max(col,wv)),uAlpha);
 o.rgb+=(h12(gl_FragCoord.xy+fract(uT*7.)*91.)-.5)*.022;}`;
const DF=`precision highp float;out vec4 o;void main(){o=vec4(gl_FragCoord.z,0.,0.,1.);}`;
const V3=(x,y,z)=>new THREE.Vector3(x,y,z),nz=(x,y,z)=>V3(x,y,z).normalize();
// 一個「鏡頭組」：燈光＋影子
class Rig{constructor(sz=1024){this.rt=new THREE.WebGLRenderTarget(sz,sz,{format:THREE.RedFormat,type:THREE.HalfFloatType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});this.cam=new THREE.OrthographicCamera(-1,1,1,-1,.1,50);
 this.u={uKd:{value:nz(-.5,.75,.7)},uFd:{value:nz(.9,.1,.5)},uRd:{value:nz(.7,.4,-.8)},uL:{value:new THREE.Vector4(1.7,.22,.8,.3)},uKc:{value:V3(1,1,1)},uAc:{value:V3(1,1,1)},uSh:{value:this.rt.texture},uShP:{value:new THREE.Vector4(1,.006,.004,0)},uSM:{value:new THREE.Matrix4()},uWave:{value:new THREE.Vector4(0,0,0,0)},uWaveS:{value:1},uDim:{value:1},uSun:{value:new THREE.Vector4()},uFog:{value:new THREE.Vector4(0,0,0,0)},uT:{value:0}}}
 aim(c,r,dist=6){const d=this.u.uKd.value;this.cam.position.copy(c).addScaledVector(d,dist);this.cam.up.set(0,Math.abs(d.y)>.95?0:1,Math.abs(d.y)>.95?1:0);this.cam.lookAt(c);this.cam.left=-r;this.cam.right=r;this.cam.top=r;this.cam.bottom=-r;this.cam.near=.05;this.cam.far=dist*2;this.cam.updateProjectionMatrix();this.cam.updateMatrixWorld();this.u.uSM.value.multiplyMatrices(this.cam.projectionMatrix,this.cam.matrixWorldInverse)}
 shadow(R,scene){const old=R.getRenderTarget();const L=[];scene.traverseVisible(o=>{if(o.isMesh){L.push([o,o.material]);if(o.material.depthMat&&!o.noShadow)o.material=o.material.depthMat;else o.visible=false,L[L.length-1].push(1)}});R.setRenderTarget(this.rt);const cc=new THREE.Color();R.getClearColor(cc);const ca=R.getClearAlpha();R.setClearColor(0xffffff,1);R.clear(true,true,false);const sc=R.getScissorTest();R.setScissorTest(false);R.render(scene,this.cam);R.setScissorTest(sc);for(const[o,m,h]of L){o.material=m;if(h)o.visible=true}R.setClearColor(cc,ca);R.setRenderTarget(old)}}
function mat(rig,o={}){const def={};if(o.morph)def.MORPH=1;if(o.skin)def.SKIN=1;if(o.bend)def.BEND=1;if(o.tex)def.TEX=1;if(o.lmap)def.LMAP=1;if(o.inst)def.INST=1;if(o.camo)def.CAMO=o.camo;
 const own={uCol:{value:o.col||rig.col||0},uTint:{value:V3(...(o.tint||[1,1,1]))},uAlpha:{value:1},uSpec:{value:new THREE.Vector4(o.rough??.55,o.gloss??.12,o.fuzz??0,o.metal??0)}};
 if(o.morph)Object.assign(own,{uMo:{value:o.morph},uMw:{value:Array.from({length:NM},()=>new THREE.Vector2())},uMi:{value:new Int32Array(NM)},uMn:{value:0},uMv:{value:0},uHideT:{value:0},uCut:{value:99},uBigT:{value:0},uHc:{value:Array.from({length:10},()=>new THREE.Vector4())},uHd:{value:Array.from({length:10},()=>new THREE.Vector4())},uLump:{value:new THREE.Vector4()},uBul:{value:[new THREE.Vector4(),new THREE.Vector4()]},uNk:{value:new THREE.Vector4(0,1,0,0)}});
 if(o.bend)Object.assign(own,{uBend:{value:new THREE.Vector4(-30,0,0,14)},uTwist:{value:new THREE.Vector4()}});
 if(o.skin)Object.assign(own,{uA:{value:o.skin[0]},uB:{value:o.skin[1]},uWr:{value:new THREE.Vector4()},uGlow:{value:V3(1.9,.62,.10)},uGaze:{value:new THREE.Vector4()},uEyeC:{value:[new THREE.Vector4(),new THREE.Vector4()]},uTear:{value:new THREE.Vector4()},uFlush:{value:0},uIris:{value:V3(...(o.iris||[.045,.024,.014]))},uEyeR:{value:o.eyeR||.50},uSweat:{value:0},uGp:{value:new THREE.Vector4(o.bump||.0016,16,0,0)},uNc:{value:new THREE.Vector4(...(o.neck||[0,0,0,0]))}});
 if(o.tex)own.uTx={value:o.tex};if(o.lmap){own.uLm={value:o.lmap};own.uLk={value:o.lk||1.6}}
 const U={...rig.u,...own};const m=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:VS,fragmentShader:FS,uniforms:U,defines:def,side:o.double?THREE.DoubleSide:THREE.FrontSide,transparent:!!o.trans});
 m.depthMat=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:DV,fragmentShader:DF,uniforms:U,defines:def,side:THREE.DoubleSide});m.u=U;return m}
return{Rig,mat,NM,COL,V3,nz}})();
