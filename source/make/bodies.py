# 衣服：西裝、洋裝、花襯衫（公分；跟頭同一個原點，領口約 y=-9~-13）
import sys; sys.path.insert(0,'/home/claude/game/tools')
from sdf import *
from scipy.interpolate import CubicSpline
def torso(p,w=1.,belly=0.,sh=0.,lean=0.):
    x,y,z=p; a=cap(p,(-15.0*w,-20.8+sh,-3.0),(15.0*w,-20.8+sh,-3.0),4.7); b=ell(p,(0,-31,-2.0),(17.2*w,17,10.0+belly)); c=ell(p,(0,-46,-1.8),(16.4*w,18,10+belly*1.35)); n=cap(p,(0,-20,-3.2),(0,-13.4,-2.2),8.0,6.3)
    t=su(su(a,b,6),c,6); return su(t,n,4.5)
def spl(P,n):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(d/d[-1],P)(np.linspace(0,1,n))
def front(T,x,y,lv):                       # 從前方投影到衣服表面
    z=np.full(x.shape,22.,np.float32)
    for _ in range(40): d=T((x.astype(np.float32),y.astype(np.float32),z))-lv; z=z-np.clip(d,-2,2)*.9
    return z
def shell(G,off,th,closeu=False):          # G: nu×nv×3 中心面 → 有厚度、圓邊的封閉殼
    nu,nv,_=G.shape; du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9
    if n[...,2].mean()<0 and not closeu: n=-n
    u=np.linspace(-1,1,nu)[:,None]; v=np.linspace(-1,1,nv)[None]; pr=np.minimum(1,(1-np.abs(v)**14))**.5*(1 if closeu else np.minimum(1,(1-np.abs(u)**30))**.5); a=G+n*(off+th*pr)[...,None]; b=G+n*(off-.12*pr)[...,None]
    V=np.concatenate([a.reshape(-1,3),b.reshape(-1,3)]); N_=nu*nv; f=[]
    for i in range(nu-1):
        for j in range(nv-1): p=i*nv+j; f+=[(p,p+nv,p+1),(p+1,p+nv,p+nv+1),(N_+p,N_+p+1,N_+p+nv),(N_+p+1,N_+p+nv+1,N_+p+nv)]
    e=[(i*nv,(i+1)*nv) for i in range(nu-1)]+[((nu-1)*nv+j,(nu-1)*nv+j+1) for j in range(nv-1)]+[((i+1)*nv+nv-1,i*nv+nv-1) for i in range(nu-1)]+[(j+1,j) for j in range(nv-1)]
    for p,q in e: f+=[(p,N_+p,q),(q,N_+p,N_+q)]
    f=np.array(f); 
    # 朝外
    c=V.mean(0); fn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); k=(fn[:2*(nu-1)*(nv-1):2]).sum(0)
    t=f[0]; nn=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]); 
    if nn@n[0,0]<0: f=f[:,::-1]
    return V.astype(np.float32),f.astype(np.int32)
def tube(P,r,k=8,flat=1.,nor=None):
    P=np.asarray(P,float); n=len(P); r=np.broadcast_to(np.asarray(r,float),(n,)); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; up=np.array(nor if nor is not None else [0,0,1.]); b=np.cross(t,up); b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9; u=np.cross(b,t); a=2*np.pi*np.arange(k)/k
    V=(P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*b[:,None]+np.sin(a)[None,:,None]*u[:,None]*flat)).reshape(-1,3); f=[]
    for i in range(n-1):
        for j in range(k): p,q=i*k+j,i*k+(j+1)%k; f+=[(p,q,p+k),(q,q+k,p+k)]
    f+=[(0,j+1,j) for j in range(1,k-1)]; o=(n-1)*k; f+=[(o,o+j,o+j+1) for j in range(1,k-1)]; return V.astype(np.float32),np.array(f,np.int32)[:,::-1].copy()
def ball(c,r,n=10,k=14):
    r=np.broadcast_to(np.asarray(r,float),(3,)); v=[];f=[]
    for i in range(n+1):
        a=np.pi*i/n
        for j in range(k): b=2*np.pi*j/k; v.append([c[0]+r[0]*np.sin(a)*np.cos(b),c[1]+r[1]*np.cos(a),c[2]+r[2]*np.sin(a)*np.sin(b)])
    for i in range(n):
        for j in range(k): p,q=i*k+j,i*k+(j+1)%k; f+=[(p,q,p+k),(q,q+k,p+k)]
    return np.array(v,np.float32),np.array(f,np.int32)
class Kit:
    def __init__(s): s.V=[];s.F=[];s.C=[];s.o=0
    def add(s,vf,c):
        v,f=vf; c=np.asarray(c,np.float32); s.V.append(np.asarray(v,np.float32));s.F.append(np.asarray(f,np.int32)+s.o);s.C.append(np.broadcast_to(c,(len(v),3)).astype(np.float32) if c.ndim==1 else c.astype(np.float32));s.o+=len(v); return s
    def out(s): return np.concatenate(s.V),np.concatenate(s.F),np.concatenate(s.C)
def mir(vf): v,f=vf; v=v.copy(); v[:,0]*=-1; return v,f[:,::-1].copy()
VW=lambda y: np.interp(y,[-41.5,-36,-24,-15,-12],[0.2,2.4,6.2,7.4,7.4])
def suit(w=1.,belly=0.,sh=0.,tie=(.028,.028,.034),jac=(.030,.030,.036),shirt=(.86,.86,.86),lo=-56,h=.7,target=5200,sleeve=True,vest=False,lap=True,wrink=.12):
    K=Kit(); T=lambda p:torso(p,w,belly,sh)
    def jd(p):
        x,y,z=p; ax=np.abs(x); d=T(p)-.8
        arm=np.minimum(cap(p,(-16.6*w,-21.5+sh,-3.2),(-20.0*w,-44,-3.4),4.5,3.9),cap(p,(16.6*w,-21.5+sh,-3.2),(20.0*w,-44,-3.4),4.5,3.9)) if sleeve else None
        if sleeve: d=su(d,arm,1.6)
        d=d+wrink*np.sin(y*.62+ax*.35+np.sin(x*.4)*1.3)*np.exp(-((y+42)/8)**2)+wrink*.8*np.sin(ax*1.1+y*.5)*np.exp(-((y+26)/5)**2-((ax-14*w)/3.5)**2)
        return np.maximum(d,-(y-lo))
    v,f=mesh(jd,(-27*w,lo,-15-belly*.3),(27*w,-9.5,13+belly*1.7),h,None); 
    # 挖 V 領與脖子洞（邊緣藏在翻領底下）
    c=v[f].mean(1); inV=(np.abs(c[:,0])<VW(c[:,1])+1.1*np.clip((c[:,1]+41)/6,0,1)-.4)&(c[:,2]>-1.5)&(c[:,1]>-41.5) if lap else np.zeros(len(c),bool); hole=(np.hypot(c[:,0],c[:,2]+1.9)<7.0)&(c[:,1]>-19); f=f[~(inV|hole)]; v,f=simplify(v,f,target,.004,True); K.add((v,f),jac)
    if lap:
        y=np.linspace(-13.6,-42.5,22); u=np.linspace(-1,1,13); X=np.minimum(VW(y)+1.2,np.interp(y,[-19,-15,-13.6],[8.8,6.6,4.6]))[:,None]*u[None]; Y=np.repeat(y[:,None],13,1); Z=np.maximum(front(T,X,Y,-.05),1.); G=np.stack([X,Y,Z],2); K.add(shell(G,0,.05),shirt)
        for s in(0,1):
            fn=mir if s else (lambda q:q)
            y=np.linspace(-41.6,-25.6,20); a=VW(y)-.35; b=np.interp(y,[-41.6,-37,-28,-25.6],[.9,4.6,11.6,12.6]); vv=np.linspace(0,1,8)[None]; X=a[:,None]*(1-vv)+b[:,None]*vv; Y=np.repeat(y[:,None],8,1)+np.linspace(0,1,8)[None]*np.interp(y,[-41.6,-30,-25.6],[0,.2,.9])[:,None]; Z=front(T,X,Y,1.05); K.add(fn(shell(np.stack([X,Y,Z],2),0,.42)),tuple(c*1.25 for c in jac))
            y=np.linspace(-24.6,-13.8,14); a=VW(y)-.35; b=np.interp(y,[-24.6,-20,-13.8],[10.8,10.9,9.6]); X=a[:,None]*(1-vv)+b[:,None]*vv; Y=np.repeat(y[:,None],8,1)+np.linspace(0,1,8)[None]*np.interp(y,[-24.6,-13.8],[-.1,.2])[:,None]; Z=front(T,X,Y,1.05); K.add(fn(shell(np.stack([X,Y,Z],2),0,.42)),tuple(c*1.25 for c in jac))
        # 後領
        th=np.linspace(-2.35,2.35,34)+np.pi; g=[]
        for t in th:
            sx,cz=np.sin(t),np.cos(t); hgt=np.interp(abs(t-np.pi),[0,1.4,2.35],[-11.6,-12.6,-13.9]); g.append([[7.5*sx,hgt,-1.9+7.6*cz],[8.2*sx,hgt-.5,-1.9+8.2*cz],[8.9*sx,hgt-1.9,-1.9+9.0*cz],[9.5*sx,hgt-3.6,-1.9+9.6*cz]])
        K.add(shell(np.array(g),0,.4,False),tuple(c*1.25 for c in jac))
    shirtcollar(K,shirt)
    if tie is not None and lap:
        y=np.linspace(-17.2,-42,20); tw=np.interp(y,[-42,-36,-19,-17.2],[3.3,2.9,1.45,1.2]); u=np.linspace(-1,1,9); X=tw[:,None]*u[None]; Y=np.repeat(y[:,None],9,1); Z=front(T,X,Y,.55); Z=Z+.28*(1-u[None]**2); K.add(shell(np.stack([X,Y,Z],2),0,.35),tie)
        v,f=ball((0,-15.9,front(T,np.array([0.]),np.array([-16.3]),.7)[0]+.1),(1.25,1.25,.85),10,14); v[:,0]*=1+.34*(v[:,1]+15.9)/1.25; K.add((v,f),tuple(c*1.15 for c in tie))
    if lap:
        for yy in(-43.5,-49): z=front(lambda p:T(p)-.8,np.array([0.]),np.array([yy]),0)[0]; K.add(ball((1.2,yy,z+.1),(.75,.75,.3),6,10),tuple(c*1.7+.01 for c in jac))
    return K
def shirtcollar(K,col,open_=0.,T=None,lift=.30):
    A=[(.85+open_,-13.1-open_*.7,5.0),(3.6+open_*.3,-11.7-open_*.3,4.15),(5.9,-10.5,1.3),(6.35,-9.8,-2.2),(4.5,-9.4,-6.1),(0,-9.3,-7.9)]
    B=[(3.3+open_*1.6,-18.0-open_*.4,6.1),(6.9+open_*.5,-15.2,3.7),(8.0,-13.6,.2),(7.9,-12.9,-3.6),(5.2,-12.5,-7.6),(0,-12.4,-9.5)]
    a=spl(A,26);b=spl(B,26); G=[]
    for i in range(26):
        q=[]
        for t in np.linspace(0,1,7): p=a[i]*(1-t)+b[i]*t; o=p-np.array([0,p[1],-1.8]); o=o/ (np.linalg.norm(o)+1e-9); q.append(p+o*.38*np.sin(np.pi*min(1,t*1.15))+np.array([0,.30*np.sin(np.pi*t)*(1-t),0]))
        G.append(q)
    G=np.array(G)
    if T is not None:      # 領子翻下來的部分浮在衣服表面上，不互相穿過
        Q=G.reshape(-1,3).copy(); k=np.tile(np.linspace(0,1,7),26); f=lambda q:T((q[:,0].astype(np.float32),q[:,1].astype(np.float32),q[:,2].astype(np.float32)))
        for _ in range(30):
            d0=f(Q); g=np.stack([f(Q+e)-f(Q-e) for e in np.eye(3)*.25],1)/.5; g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-6; Q+=g*np.clip(lift-d0,0,.4)[:,None]*(k>.30)[:,None]
        G=Q.reshape(26,7,3)
    vf=shell(G,.18,.30); 
    n=np.cross(G[1,0]-G[0,0],G[0,1]-G[0,0]); K.add(vf,col); K.add(mir(vf),col)
    # 領台（貼脖子的一圈）
    th=np.linspace(0,2*np.pi,41); g=[[[ (6.12-.05*k)*np.sin(t),np.interp(np.cos(t),[-1,1],[-9.7,-13.0-open_*2])-k*1.1,-1.85+(6.35 if np.cos(t)<0 else 6.75)*np.cos(t)] for k in range(4)] for t in th]
    if open_<=0: K.add(shell(np.array(g),0,.12,True),tuple(c*.93 for c in col))
if __name__=='__main__':
    v,f,c=suit().out(); print(v.shape,f.shape)
