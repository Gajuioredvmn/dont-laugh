# 角色產生器：身分 + 誇張化 → 頭部網格、表情差值、眉睫髮、皮膚貼圖
import sys,json,base64,pickle,os; sys.path.insert(0,'/home/claude/game/tools')
from facelib import *; import sdf
from scipy.spatial import cKDTree
import numba as nb
FU=pickle.load(open('/home/claude/game/build/faces_uv.pkl','rb')); VT=np.load('/home/claude/game/build/uv.npz')['vt']
SYM=['mouthSmile','mouthFrown','cheekPuff','mouthPress','mouthStretch','mouthDimple','mouthUpperUp','mouthLowerDown','noseSneer','browDown','browInnerUp','browOuterUp','cheekSquint','eyeBlink','eyeSquint','eyeWide','eyeLookUp','eyeLookDown']
CEN=['jawOpen','mouthPucker','mouthFunnel','mouthRollUpper','mouthRollLower','mouthShrugUpper','mouthShrugLower','mouthClose','jawForward']
MN=SYM+CEN
MOR=np.array([E[k+'_L']+E[k+'_R'] for k in SYM]+[E[k] for k in CEN],np.float32)
ALLT=tri(0,24591)
def coef(seed,amp): c=np.random.default_rng(seed).normal(size=100)*amp; c[25:]*=.5; return c
_as=np.mean([coef(s,1) for s in (4,8,17,114,118,119)],0); _al=np.mean([coef(s,1) for s in list(range(24))+list(range(100,124))],0); ASIA=_as-_al
fade=np.clip((N[:,1]+13)/4,0,1); fade=(fade*fade*(3-2*fade))[:,None]
def hairline(a):  # a=方位角(度,0正面) → 髮際高度
    return np.interp(np.abs(a),[0,20,34,46,56,64,70,76,81,104,112,122,135,180],[9.7,9.9,9.7,8.0,6.4,4.0,.9,1.0,5.7,5.7,3.0,-1.5,-4.2,-5.6])
def scalp_mask(P,off=0,soft=.5):
    a=np.degrees(np.arctan2(P[:,0],P[:,2]-1.0)); return np.clip((P[:,1]-hairline(a)-off)/soft+.5,0,1)
def neckfit(p):
    p=p.copy(); r=np.hypot(p[:,0],p[:,2]+1.8)+1e-6; k=np.clip((-7.0-p[:,1])/3.4,0,1); k=k*k*(3-2*k); mx=6.0; q=np.where(r>mx-1,mx-1+1-np.exp(-(r-mx+1)),r); f=1+(q/r-1)*k; p[:,0]*=f; p[:,2]=(p[:,2]+1.8)*f-1.8; return p
class Char:
    def __init__(s,name,c,warp=None,gain=1.0,tone=(.80,.58,.45)):
        s.name=name; s.tone=np.array(tone); P=N+fade*np.tensordot(c,ID,1); s.w=warp or (lambda p:p); b0=s.w(P.copy()); s.P=neckfit(b0).astype(np.float32)
        s.M=np.array([s.w(P+m*gain)-b0 for m in MOR],np.float32); k=slice(11248,13294); c=s.P[k].mean(0); f=np.array([.90,.82,.90]); low=np.clip((c[1]+.5-s.P[k][:,1])/2,0,1)[:,None]; s.P[k]=c+(s.P[k]-c)*(1-(1-f)*low); s.M[:,k]*=(1-.16*low)[None]; s.extra=[]; s.n=nrm(s.P,ALLT)
        s.eyes=[]
        for a,b in ((23021,23791),(21451,22221)):
            p=s.P[a:b]; A=np.c_[2*p,np.ones(len(p))]; q=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0]; s.eyes.append((q[:3],float(np.sqrt(q[3]+q[:3]@q[:3]))))
        s.tree=cKDTree(s.P[:11248])
    # 依附在臉皮上的東西：差值取最近幾點
    def bind(s,Q,k=4):
        d,i=s.tree.query(Q,k); w=1/(d+.05); w/=w.sum(1,keepdims=True); return (s.M[:,i]*w[None,:,:,None]).sum(2)
    def add(s,v,f,col,mat=0,root=None,ao=1.):
        v=np.asarray(v,np.float32); col=np.asarray(col,np.float32); col=np.broadcast_to(col,(len(v),3)) if col.ndim==1 else col
        m=np.zeros((len(MN),len(v),3),np.float32) if root is None else s.bind(root)
        s.extra.append(dict(v=v,f=np.asarray(f,np.int32),c=col,m=m,mat=mat,ao=ao))
def strand(pts,rad,nor,flat=.55,k=6):
    # 沿曲線的扁管，兩端收尖
    pts=np.asarray(pts,float); n=len(pts); t=np.gradient(pts,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9
    nor=np.asarray(nor,float); nor=np.broadcast_to(nor,(n,3)) if nor.ndim==1 else nor
    b=np.cross(t,nor); b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9; u=np.cross(b,t); v=[]
    for i in range(n):
        for j in range(k):
            a=2*np.pi*j/k; v.append(pts[i]+rad[i]*(np.cos(a)*b[i]+np.sin(a)*u[i]*flat))
    f=[]
    for i in range(n-1):
        for j in range(k):
            a,b2=i*k+j,i*k+(j+1)%k; f+=[(a,b2,a+k),(b2,b2+k,a+k)]
    f+=[(0,j+1,j) for j in range(1,k-1)]; o=(n-1)*k; f+=[(o,o+j,o+j+1) for j in range(1,k-1)]
    return np.array(v),np.array(f)[:,::-1]
def merge(L):
    V=[];Fs=[];o=0
    for v,f in L: V.append(v);Fs.append(np.asarray(f)+o);o+=len(v)
    return np.concatenate(V),np.concatenate(Fs)
def brows(ch,col,thick=1.,dens=26,ln=1.25,bushy=0,shape=0,seed=3):
    rng=np.random.default_rng(seed); out=[];roots=[]
    for side,ids in ((-1,[17,18,19,20,21]),(1,[26,25,24,23,22])):
        c=ch.P[[LM[i] for i in ids]]; cn=ch.n[[LM[i] for i in ids]]
        for i in range(dens):
            u=(i+rng.uniform(0,.8))/dens; x=u*4; j=min(int(x),3); q=c[j]+(c[j+1]-c[j])*(x-j); nn=cn[j]+(cn[j+1]-cn[j])*(x-j)
            tn=(c[min(j+1,4)]-c[j]); tn/=np.linalg.norm(tn)+1e-9; up=np.cross(nn,tn)*side; up=up if up[1]>0 else -up
            wd=(.55-.32*(1-u))*thick; q=q+up*rng.uniform(-wd,wd)*.62+np.array([0,shape*np.sin(u*np.pi),0]); k=ch.tree.query(q)[1]; nn=ch.n[k]
            d=-tn+up*(.9*u*u+rng.uniform(-.1,.25)); d/=np.linalg.norm(d); l=ln*(.7+.5*np.sin(np.pi*min(1,u+.15)))*rng.uniform(.8,1.15)
            ts=np.linspace(0,1,5); pts=[]
            for t in ts:
                r=q+d*l*t; kk=ch.tree.query(r)[1]; r=r+ch.n[kk]*max(0,((ch.P[kk]-r)@ch.n[kk]))+ch.n[kk]*(.10+.16*thick*np.sin(np.pi*min(1,t*.8+.2))+bushy*t*.5); pts.append(r)
            rad=(.075+.075*thick)*np.array([.75,1,.95,.62,.12])*rng.uniform(.85,1.2); v,f=strand(pts,rad,nn,.6,5); out.append((v,f)); roots.append(np.repeat(q[None],len(v),0))
    v,f=merge(out); ch.add(v,f,col,1,np.concatenate(roots))
def lashes(ch,col,ln=.42,n=15,low=0):
    out=[];roots=[]; T=tri(0,9409)
    for (c,r),ids,sg in ((ch.eyes[0],[36,37,38,39],-1),(ch.eyes[1],[45,44,43,42],1)):
        p=ch.P[[LM[i] for i in ids]]; 
        for i in range(n):
            u=.04+.9*i/(n-1); x=u*3; j=min(int(x),2); a=x-j; q=p[j]*(1-a)+p[j+1]*a; q[1]+=.02*np.sin(np.pi*u); o=q-c; o/=np.linalg.norm(o); q=c+o*(r+.12)
            d=o*.8+np.array([sg*(.75-u)*.9,.35,.15]); d/=np.linalg.norm(d); l=ln*(1.15-.5*u); pts=[q,q+d*l*.55+np.array([0,.02,0]),q+d*l+np.array([0,.14*l,0])]
            v,f=strand(pts,np.array([.045,.036,.008]),o,.6,4); out.append((v,f)); roots.append(np.repeat(q[None],len(v),0))
    v,f=merge(out); ch.add(v,f,col,1,np.concatenate(roots))
def hair(ch,col,style,n=170,seed=1,rad=.62,seg=7,ring=6,flat=.5,jit=.18):
    # style(p,az)->(長度, 方向向量(未投影), 抬起量, 粗細倍率) 或 None
    rng=np.random.default_rng(seed); P=ch.P[:11248]; gn=N[:11248]; m=scalp_mask(gn,.15,.1)>.5; idx=np.where(m)[0]
    pts=[];o=list(rng.permutation(idx)); chosen=[]; dmin=np.sqrt(4*np.pi*95/ max(n,1))*.62
    for i in o:
        if len(chosen)>=n: break
        if all(np.linalg.norm(P[i]-P[j])>dmin for j in chosen): chosen.append(i)
    out=[]
    for i in chosen:
        g=gn[i]; az=np.degrees(np.arctan2(g[0],g[2]-1.)); s=style(g,az,rng)
        if s is None: continue
        l,d,lift,rk=s; nn=ch.n[i]; d=np.asarray(d,float)+rng.normal(size=3)*jit; d-=nn*(d@nn); d/=np.linalg.norm(d)+1e-9; v=d*(1-lift)+nn*lift; v/=np.linalg.norm(v); q=P[i]-nn*.12; c=[q]
        for k in range(seg-1):
            q=q+v*l/(seg-1); kk=ch.tree.query(q)[1]; h=(q-P[kk])@ch.n[kk]; need=.16+rad*rk*.42*np.sin(np.pi*(k+1)/(seg))
            if h<need: q=q+ch.n[kk]*(need-h)
            c.append(q); nn2=ch.n[kk]; v=v+np.array([0,-.10,0])*(l/6)-nn2*.16*(h>need+.25); v/=np.linalg.norm(v)
        r=rad*rk*np.interp(np.linspace(0,1,seg),[0,.25,.6,.88,1],[.62,1,.95,.55,.06])*rng.uniform(.85,1.12); out.append(strand(c,r,nn,flat,ring))
    v,f=merge(out); ch.add(v,f,col,1); return len(chosen)
# ───── 皮膚貼圖：在「標準臉」座標上畫，所有角色共用
def seg2(P,pl):
    d=np.full(len(P),1e9,np.float32); pl=np.asarray(pl,np.float32)
    for a,b in zip(pl[:-1],pl[1:]):
        e=b-a; t=np.clip(((P-a)@e)/(e@e+1e-9),0,1); d=np.minimum(d,np.linalg.norm(P-a-t[:,None]*e,axis=1))
    return d
def surf(x,y):  # 標準臉正面投影找 z
    k=np.argmin((N[:9409,0]-x)**2+(N[:9409,1]-y)**2-np.maximum(N[:9409,2]-3,0)*.02); return N[k]
def crv(pts,n=14):
    pts=np.array(pts,float); t=np.linspace(0,len(pts)-1,n); from scipy.interpolate import CubicSpline
    q=CubicSpline(np.arange(len(pts)),pts)(t) if len(pts)>2 else np.array([pts[0]+(pts[1]-pts[0])*u for u in np.linspace(0,1,n)]); return np.array([surf(a,b) for a,b in q])
_W=None
def wrk():
    global _W
    if _W is None:
        W={'fore':[],'glab':[],'crow':[],'bag':[],'naso':[],'mari':[],'chin':[],'neck':[],'lipv':[],'nose':[]}
        for i,y in enumerate((7.9,8.9,9.8,10.6)): W['fore'].append(crv([(-4.4+i*.3,y-.35),(-2.2,y+.12),(0,y-.12),(2.2,y+.12),(4.4-i*.3,y-.35)],18))
        for s in(-1,1):
            W['glab'].append(crv([(s*.75,5.0),(s*.62,6.0),(s*.85,7.0)],7)); W['nose'].append(crv([(s*.15,3.9),(s*1.1,3.2)],6)); W['nose'].append(crv([(s*.1,3.2),(s*1.15,2.4)],6))
            for a,b in ((5.0,5.0),(5.2,3.9),(5.0,2.8)): W['crow'].append(crv([(s*4.75,3.5+(b-3.9)*.25),(s*6.1,b)],6))
            W['bag'].append(crv([(s*1.7,2.75),(s*3.0,2.05),(s*4.5,2.5)],10)); W['bag'].append(crv([(s*1.7,2.3),(s*3.1,1.2),(s*4.9,1.9)],10))
            W['naso'].append(crv([(s*1.75,.1),(s*2.6,-1.2),(s*3.35,-2.9),(s*3.5,-4.0)],14)); W['mari'].append(crv([(s*2.85,-3.9),(s*3.1,-5.0),(s*2.9,-6.2)],9))
        W['chin'].append(crv([(-1.6,-5.55),(0,-5.25),(1.6,-5.55)],9)); 
        for x in np.linspace(-1.9,1.9,9): W['lipv'].append(crv([(x,-2.6+.05*abs(x)),(x*1.12,-1.75)],4))
        _W=W
    return _W
def noise3(P,f,seed=0):
    rng=np.random.default_rng(seed); s=np.zeros(len(P),np.float32)
    for i in range(6):
        k=rng.normal(size=3); k*=f/np.linalg.norm(k)*rng.uniform(.7,1.4); s+=np.sin(P@k+rng.uniform(0,6.28))
    return s/6
def uvmap(size):
    H=size; W=size*2; pos=np.zeros((H,W,3),np.float32); cov=np.zeros((H,W),np.uint8); Tv=[];Tu=[]
    for q in FU[:11144]:
        i=[x[0] for x in q]; 
        if max(i)>=11248: continue
        t=[x[1] for x in q]; 
        for a,b,c in ((0,1,2),(0,2,3))[:len(q)-2]: Tv.append((i[a],i[b],i[c])); Tu.append((t[a],t[b],t[c]))
    Tv=np.array(Tv);Tu=np.array(Tu); uv=VT[Tu]*np.array([.5*W,H]); uv[...,1]=H-uv[...,1]; _ras(uv.astype(np.float64),N[Tv].astype(np.float64),pos,cov); return pos,cov
@nb.njit(cache=True)
def _ras(uv,p,pos,cov):
    H,W=cov.shape
    for t in range(len(uv)):
        a,b,c=uv[t]; x0=max(0,int(min(a[0],b[0],c[0])-1.5));x1=min(W-1,int(max(a[0],b[0],c[0])+1.5));y0=max(0,int(min(a[1],b[1],c[1])-1.5));y1=min(H-1,int(max(a[1],b[1],c[1])+1.5)); den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-9: continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                u=((b[1]-c[1])*(x+.5-c[0])+(c[0]-b[0])*(y+.5-c[1]))/den; v=((c[1]-a[1])*(x+.5-c[0])+(a[0]-c[0])*(y+.5-c[1]))/den; w=1-u-v; m=min(u,v,w)
                if m>=-.0: e=2
                elif m>-.6: e=1
                else: continue
                if cov[y,x]>=e: continue
                cov[y,x]=e; u=max(0.,u);v=max(0.,v);w=max(0.,w);s=u+v+w
                for k in range(3): pos[y,x,k]=(u*p[t,0,k]+v*p[t,1,k]+w*p[t,2,k])/s
_U={}
def paint(ch,size=512,age=0.,lip=(.62,.33,.29),lipk=1.,stub=0.,mole=None,spots=0,hairc=None,hoff=0,blush=.5,brow=None,wr={},browk=.45,bald=None,seed=2,lid=.55):
    import cv2
    if size not in _U: _U[size]=uvmap(size)
    pos,cov=_U[size]; I=cov>0; P=pos[I]; rng=np.random.default_rng(seed); W=wrk()
    x,y,z=P.T; tone=np.ones((len(P),1))*ch.tone; hs=np.zeros(len(P),np.float32); hd=np.zeros(len(P),np.float32)
    # 色斑與血色
    n1=noise3(P,1.1,seed); n2=noise3(P,3.,seed+1); tone*=(1+.035*n1+.02*n2)[:,None]
    red=.55*fall(P,(3.9,.6,9.5),(3.4,2.6,5))+.55*fall(P,(-3.9,.6,9.5),(3.4,2.6,5))+.7*fall(P,(0,-.1,12.4),(1.9,1.7,3))+.5*fall(P,(7.6,2,1),(2.5,5,4))+.5*fall(P,(-7.6,2,1),(2.5,5,4)); red=red*blush*(1+.3*n2)
    tone*=np.stack([1+.05*red,1-.22*red,1-.24*red],1)
    # 眼窩、眼線
    for ids in ([36,37,38,39],[45,44,43,42]):
        c=N[[LM[i] for i in ids]]; d=seg2(P,c); tone*=(1-lid*np.exp(-(d/.13)**2)-.16*np.exp(-(d/.75)**2))[:,None]; hs-=.35*np.exp(-((d-.62)/.10)**2)*(y>3.0)*(P[:,2]>7)
    for ids in ([36,41,40,39],[42,47,46,45]):
        d=seg2(P,N[[LM[i] for i in ids]]); tone*=(1-.22*np.exp(-(d/.12)**2)-.07*np.exp(-(d/.9)**2))[:,None]
    # 嘴唇
    up=N[[LM[i] for i in (48,49,50,51,52,53,54)]]; lo=N[[LM[i] for i in (54,55,56,57,58,59,48)]]; poly=np.concatenate([up,lo[1:-1]])[:,:2]; from scipy.interpolate import splprep,splev
    tck,_=splprep(np.r_[poly,poly[:1]].T,s=0,per=1); pp=np.array(splev(np.linspace(0,1,60),tck)).T; ds=sdf.poly(x,y,pp); lm=np.clip(.5-ds/.16,0,1)*(z>7.5)
    ln_=np.sin(x*17+1.5*noise3(P,4,9))*.5+.5; tone=tone*(1-lm[:,None]*lipk)+np.array(lip)*(1-.18*ln_[:,None])*lm[:,None]*lipk; hs-=.16*lm*ln_
    # 毛孔
    hs+=.05*noise3(P,15,4)*(1-lm)+.03*noise3(P,30,5)
    # 皺紋：固定（年紀）與表情用
    dflt=dict(fore=1,glab=.8,crow=1,bag=.9,naso=1,mari=.8,chin=.6,neck=0,lipv=.5,nose=0); wd=dict(fore=.17,glab=.15,crow=.12,bag=.16,naso=.20,mari=.17,chin=.2,neck=.3,lipv=.09,nose=.12)
    crease=np.zeros(len(P),np.float32)
    for k,cs in W.items():
        for c in cs:
            d=seg2(P,c); s=wd[k]; e=np.minimum(np.linalg.norm(P-c[0],axis=1),np.linalg.norm(P-c[-1],axis=1)); t=np.clip(e/.8,.15,1); g=(np.exp(-(d/s)**2)-.45*np.exp(-((d-2.1*s)/(1.2*s))**2))*t
            st=age*wr.get(k,dflt[k]); hs-=.9*st*g; crease+=st*np.exp(-(d/(s*.9))**2)*t; hd-=.9*g
    if age>0:
        for yy in(-9.6,-11.4): d=np.abs(y-yy-.02*x*x); hs-=.4*age*np.exp(-(d/.22)**2)*(z>1)
    tone*=(1-.30*np.clip(crease,0,1.3))[:,None]
    # 鬍渣、斑、痣
    if stub>0:
        b=np.clip(1-np.maximum(np.abs(x)/6.2,0),0,1)**.5*np.clip((-1.2-y)/.8,0,1)*np.clip((y+9.6)/2.2,0,1)*np.clip((z-1.)/3,0,1)*(1-lm); g=(noise3(P,34,7)*.5+.5); tone*=(1-stub*b*(.55+.6*g))[:,None]
    for _ in range(spots):
        q=N[rng.integers(0,9409)]; r=rng.uniform(.18,.5); d=np.linalg.norm(P-q,axis=1)+.12*n2; tone*=(1-.28*np.clip(1.5-d/r,0,1))[:,None]
    if mole is not None:
        for q in mole: s0=surf(*q[:2]); d=np.linalg.norm(P-s0,axis=1); k=np.clip(1.6-d/q[2]*1.2,0,1); tone=tone*(1-k[:,None])+np.array([.13,.08,.07])*k[:,None]; hs+=1.4*np.clip(1-(d/q[2])**2,0,1)
    if brow is not None:
        for ids in ([17,18,19,20,21],[22,23,24,25,26]):
            d=seg2(P,N[[LM[i] for i in ids]]+np.array([0,-.05,0])); k=browk*.7*np.exp(-(d/.34)**2)*(.75+.35*n2); tone=tone*(1-k[:,None])+np.array(brow)*k[:,None]
    if hairc is not None:
        m=scalp_mask(P+np.c_[np.zeros(len(P)),.35*noise3(P,5,3)+.2*noise3(P,13,6),np.zeros(len(P))],hoff,.5)
        if bald is not None: m*=bald(P)
        tone=tone*(1-m[:,None])+np.array(hairc)*(1+.3*noise3(P,18,8)[:,None])*m[:,None]
    def put(a,ch_=1):
        o=np.zeros(cov.shape+((ch_,) if ch_>1 else ()),np.float32); o[I]=a; k=(~I).astype(np.uint8); u=np.clip(o*255 if ch_>1 else o,0,255).astype(np.uint8); return u,k
    alb=np.clip(tone,0,1)**(1/2.2); A,k=put(alb,3); A=cv2.inpaint(A,k,3,cv2.INPAINT_NS) if size<=512 else fill(A,k)
    H=np.stack([np.clip(.5+hs*.28,0,1),np.clip(.5+hd*.28,0,1),np.clip(.42+.35*lm+.25*red/max(blush,.01)*.4,0,1)],1); B,k=put(H,3); B=cv2.inpaint(B,k,3,cv2.INPAINT_NS) if size<=512 else fill(B,k)
    return A,B
def fill(A,k):
    import cv2; A=A.copy(); k=k.copy()
    for _ in range(12):
        b=cv2.blur(A.astype(np.float32)*(k==0)[...,None],(3,3)); w=cv2.blur((k==0).astype(np.float32),(3,3)); g=(k>0)&(w>.01); A[g]=(b[g]/w[g][:,None]).astype(np.uint8); k[g]=0
    A[k>0]=A[k==0].mean(0); return A
# ───── 匯出
def b64(a): return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def eyeball(c,r,n=14,k=20):
    v=[];f=[]
    for i in range(n+1):
        a=np.radians(108)*i/n
        for j in range(k): b=2*np.pi*j/k; v.append(c+r*np.array([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)]))
    for i in range(n):
        for j in range(k): p,q=i*k+j,i*k+(j+1)%k; f+=[(p,p+k,q),(q,p+k,q+k)]
    return np.array(v,np.float32),np.array(f,np.int32)
def export(ch,path,lod=1.,inner=.35,k_ao=40,extraT=None,morphs=None,teeth_col=(.86,.80,.70),mouth_col=(.42,.13,.12),gum=(.62,.27,.26),tk=2.3,gold=None,front=True,milk=False):
    # 1. 拆貼圖接縫
    key={};vi=[];uv=[];Fx=[];nF=0
    def vid(a,b):
        k=(a,b)
        if k not in key: key[k]=len(vi); vi.append(a); u=VT[b] if b>=0 else (0,0); uv.append((u[0]*.5,u[1]))
        return key[k]
    G={0:[],1:[],2:[],3:[]}
    rad_=np.hypot(N[:,0],N[:,2]+1.8); cut_=(N[:,1]<-15.5)
    for q in FU[:21496]:
        if all(cut_[x[0]] for x in q): continue
        m=min(x[0] for x in q); g=0 if m<11248 else 1 if m<14062 else 2 if m<17039 else 3
        t=[vid(x[0],x[1] if g==0 else -1) for x in q]; G[g].append((t[0],t[1],t[2])); 
        if len(t)==4: G[g].append((t[0],t[2],t[3]))
    vi=np.array(vi);uv=np.array(uv,np.float32);P=ch.P[vi]; keep=[]
    if front:   # 只留看得到的門牙，省下來的面數拿去做細
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        F3=np.array(G[3],np.int32); e=np.concatenate([F3[:,[0,1]],F3[:,[1,2]]]); _,wl=np.unique(np.round(P,4),axis=0,return_inverse=True); wl=wl.ravel(); n_=wl.max()+1; _,lb=cc(sp.coo_matrix((np.ones(len(e)),(wl[e[:,0]],wl[e[:,1]])),shape=(n_,n_)),directed=False); fl=lb[wl[F3[:,0]]]; tk=99; C=[]
        for q in np.unique(fl): iv=np.unique(F3[fl==q]); C.append((q,P[iv].mean(0),P[iv].min(0),P[iv].max(0),iv))
        ym=np.median([c[1][1] for c in C]); up=sorted([c for c in C if c[1][1]>ym],key=lambda c:c[1][0]); lo=[c for c in C if c[1][1]<=ym]; ok=[]
        if milk:
            fr=sorted(up,key=lambda c:abs(c[1][0]))[:6]; fr=[c for i,c in enumerate(fr) if i!=3]
            for i,c in enumerate(fr):
                iv=c[4]; o=np.array([c[1][0],c[3][1],c[1][2]]); k=np.array([1.24,1.16,1.12]) if i<2 else np.array([1.10,1.02,1.05]); P[iv]=o+(P[iv]-o)*k; h=np.clip((P[iv][:,1]-P[iv][:,1].min())/(np.ptp(P[iv][:,1])+1e-6),0,1); P[iv,0]=c[1][0]*(1.10 if i<2 else 1.13)+(P[iv,0]-c[1][0])*(1+.10*(1-h)); ok.append(c[0])
        else: ok=[c[0] for c in up if abs(c[1][0])<2.9]+[c[0] for c in lo if abs(c[1][0])<1.25]
        G[3]=[tuple(f) for f in F3[np.isin(fl,ok)]]; print('  牙',len(up),len(lo),'留',len(ok),'面',len(G[3]))
    for g,fr in ((0,lod),(1,lod*inner),(2,lod*inner),(3,1. if milk else .5 if front else min(1,lod*inner*tk))):
        f=np.array(G[g],np.int32)
        if fr<.999: f=sdf.simplify(P,f,max(24,int(len(f)*fr)),.08,only_index=True)
        keep.append((g,f))
    A=np.concatenate([f for _,f in keep]); u,inv=np.unique(A,return_inverse=True); T=inv.reshape(-1,3); V=P[u]; UV=uv[u]; src=vi[u]
    mat=np.zeros(len(u),np.uint8); part=np.where(src<11248,0,np.where(src<14062,1,np.where(src<17039,2,3))); mat[part==0]=0; mat[part==1]=2; mat[part==2]=2; mat[part==3]=3
    col=np.ones((len(u),3),np.float32); col[part==1]=mouth_col; col[part==2]=gum; col[part==3]=teeth_col
    if gold: col[(src>=gold[0])&(src<=gold[1])]=(.95,.62,.12)
    MO=ch.M[:,src]; nn=ch.n[src]
    VV=[V];TT=[T];UU=[UV];CC=[col];MM=[mat];DD=[MO];o=len(V); NN=[nn]; eyeinfo=[]
    for ec,er in ch.eyes:
        v,f=eyeball(ec,er*1.0,*( (14,20) if lod>.6 else (7,12))); VV.append(v);TT.append(f+o);UU.append(np.zeros((len(v),2)));CC.append(np.ones((len(v),3))*.86);MM.append(np.full(len(v),4,np.uint8)); DD.append(np.zeros((len(MN),len(v),3),np.float32)); n=v-ec; NN.append(n/np.linalg.norm(n,axis=1,keepdims=True)); o+=len(v); eyeinfo.append([*map(float,ec),er])
    base=o
    ex_=sorted(ch.extra,key=lambda e:0 if np.abs(e['m']).max()>0 else 1); nm=o+sum(len(e['v']) for e in ex_ if np.abs(e['m']).max()>0)
    for e in ex_:
        VV.append(e['v']);TT.append(e['f']+o);UU.append(np.zeros((len(e['v']),2)));CC.append(e['c']);MM.append(np.full(len(e['v']),e['mat'],np.uint8));DD.append(e['m']);NN.append(sdf.normals(e['v'].astype(np.float64),e['f']));o+=len(e['v'])
    V=np.concatenate(VV).astype(np.float32);T=np.concatenate(TT);UV=np.concatenate(UU).astype(np.float32);C=np.concatenate(CC);Mt=np.concatenate(MM);DM=np.concatenate(DD,1);Nn=np.concatenate(NN)
    # 環境遮蔽：完整頭＋附加物＋身體
    full=ch.P[ALLT[~cut_[ALLT].all(1)]].astype(np.float32); ex=[e['v'][e['f']] for e in ch.extra]+([extraT] if extraT is not None else []); tr=np.concatenate([full]+ex) if ex else full
    sc=rs.EmbreeScene(); TriangleMesh(sc,tr.astype(np.float32)); rng=np.random.default_rng(1); z=rng.normal(size=(k_ao,3)); z/=np.linalg.norm(z,axis=1,keepdims=True); s=np.zeros(len(V),np.float32); bi=np.full((len(V),1),.07); bi[base:]=.42
    for r in z:
        d=Nn+r*.98; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); h=sc.run((V+Nn*bi).astype(np.float32),d.astype(np.float32),query='DISTANCE'); s+=np.clip(h/8,0,1)
    a=s/k_ao; a[base:]=np.clip(a[base:]*1.25+.18,0,1); w=np.clip((np.abs(V[:,0])*0+Nn@np.array([0,0,1])),0,1)
    use=morphs or list(range(len(MN))); q=[];sc_=[];mi_=[]
    for i in use:
        m=float(np.abs(DM[i]).max()) or 1.; sc_.append(m/127); dq=np.round(DM[i][:nm]/(m/127)).astype(np.int8); nz=np.where(np.abs(dq).max(1)>0)[0]; mi_.append(nz.astype(np.uint16)); q.append(dq[nz])
    lo=V.min(0);hi=V.max(0); Q=np.round((V-lo)/(hi-lo)*65535).astype(np.uint16)
    js=dict(name=ch.name,n=len(V),nm=int(nm),lo=lo.tolist(),hi=hi.tolist(),p=b64(Q),i=b64(T.astype(np.uint16 if len(V)<65536 else np.uint32)),uv=b64(np.round(np.clip(UV,0,1)*65535).astype(np.uint16)),c=b64((np.clip(C,0,1)**(1/2.2)*255).astype(np.uint8)),m=b64(Mt),a=b64((a*255).astype(np.uint8)),mn=[MN[i] for i in use],ms=sc_,mc=[len(x) for x in mi_],mi=b64(np.concatenate(mi_)),md=b64(np.concatenate(q)),eyes=eyeinfo,skin=int(base),lm=[ch.P[i].round(3).tolist() for i in LM])
    json.dump(js,open(path,'w')); print(ch.name,'verts',len(V),'tris',len(T),'KB',os.path.getsize(path)//1024)
    return V,T
