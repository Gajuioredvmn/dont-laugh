# 小型 SDF 雕塑工具：numpy 取樣 → marching cubes → meshopt 減面
import numpy as np, subprocess, json, tempfile, os
from skimage.measure import marching_cubes
sm=lambda x:x*x*(3-2*x)
def L(*a): return np.sqrt(sum(x*x for x in a))
def ell(p,c,r):
    q=[(p[i]-c[i])/r[i] for i in range(3)]; k=L(*q); g=L(*[q[i]/r[i] for i in range(3)]); return k*(k-1)/np.maximum(g,1e-6)
def sph(p,c,r): return L(p[0]-c[0],p[1]-c[1],p[2]-c[2])-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb; ba=[b[i]-a[i] for i in range(3)]; d=sum(x*x for x in ba); h=np.clip(sum((p[i]-a[i])*ba[i] for i in range(3))/d,0,1)
    return L(*[p[i]-a[i]-ba[i]*h for i in range(3)])-(ra+(rb-ra)*h)
def box(p,c,h,r=0):
    q=[np.abs(p[i]-c[i])-h[i]+r for i in range(3)]; return L(*[np.maximum(x,0) for x in q])+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def cyl(p,c,r,h,rd=0,ax=1):
    o=[i for i in range(3) if i!=ax]; d0=L(p[o[0]]-c[o[0]],p[o[1]]-c[o[1]])-r+rd; d1=np.abs(p[ax]-c[ax])-h+rd
    return L(np.maximum(d0,0),np.maximum(d1,0))+np.minimum(np.maximum(d0,d1),0)-rd
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ss(a,b,k): return -su(-a,b,k)           # a 減 b
def si(a,b,k): return -su(-a,-b,k)
def poly(x,y,P):                             # 2D 多邊形有號距離
    P=np.asarray(P,float); d=np.full(x.shape,1e9,np.float32); s=np.ones(x.shape,np.float32); n=len(P); j=n-1
    for i in range(n):
        e=P[j]-P[i]; wx,wy=x-P[i,0],y-P[i,1]; t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2)
        c1=y>=P[i,1]; c2=y<P[j,1]; c3=e[0]*wy>e[1]*wx; f=(c1&c2&c3)|(~c1&~c2&~c3); s=np.where(f,-s,s); j=i
    return s*np.sqrt(d)
def grid(lo,hi,h):
    ax=[np.arange(lo[i],hi[i]+h,h,dtype=np.float32) for i in range(3)]
    return np.meshgrid(*ax,indexing='ij',sparse=False)
def mesh(fn,lo,hi,h,target=None,err=.02):
    p=grid(lo,hi,h); d=fn(p); pad=np.pad(d,1,constant_values=5.)
    v,f,_,_=marching_cubes(pad,0.,spacing=(h,h,h)); v=(v+np.array(lo)-h).astype(np.float32); f=f[:,::-1].astype(np.int32)
    v,f=orient(v,f)
    if target: v,f=simplify(v,f,target,err)
    return v,f
def simplify(v,f,target,err=.02,border=False,only_index=False):
    d=tempfile.mkdtemp(); v=np.asarray(v,np.float32); f=np.asarray(f,np.uint32); v.tofile(d+'/v'); f.tofile(d+'/f')
    r=subprocess.run(['node','/home/claude/game/tools/simp.mjs',d,str(int(target)*3),str(err),'1' if border else '0'],capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[:400])
    g=np.fromfile(d+'/o',np.uint32).reshape(-1,3).astype(np.int32)
    if only_index: return g
    u,inv=np.unique(g,return_inverse=True); return v[u],inv.reshape(-1,3).astype(np.int32)
def normals(P,T):
    n=np.zeros_like(P); a=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for i in range(3): np.add.at(n,T[:,i],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)

def vol(v,f): a,b,c=v[f[:,0]].astype(float),v[f[:,1]].astype(float),v[f[:,2]].astype(float); return (a*np.cross(b,c)).sum()/6
def orient(v,f): return (v,f if vol(v-v.mean(0),f)>0 else f[:,::-1].copy())
