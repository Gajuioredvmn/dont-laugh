import numpy as np
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
D=np.load('/home/claude/game/build/ict.npz'); N,ID,EX,EN,F=D['N'],D['ID'],D['EX'],[str(x) for x in D['EN']],D['F']
E={k:EX[i] for i,k in enumerate(EN)}
LM=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
def tri(a,b):
    o=[]
    for q in F:
        if min(x for x in q if x>=0)>=a and max(q)<b:
            o.append((q[0],q[1],q[2]))
            if q[3]>=0: o.append((q[0],q[2],q[3]))
    return np.array(o,np.int32)
def nrm(P,T):
    n=np.zeros_like(P); a=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for i in range(3): np.add.at(n,T[:,i],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def ao(P,T,n,k=48,far=9,extra=None,eps=.05):
    sc=rs.EmbreeScene(); TriangleMesh(sc,P[T].astype(np.float32))
    if extra is not None: TriangleMesh(sc,extra.astype(np.float32))
    rng=np.random.default_rng(1); z=rng.normal(size=(k,3)); z/=np.linalg.norm(z,axis=1,keepdims=True); s=np.zeros(len(P),np.float32)
    for r in z:
        d=n+r; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)
        h=sc.run((P+n*eps).astype(np.float32),d.astype(np.float32),query='DISTANCE'); s+=np.clip(h/far,0,1)
    return s/k
sm=lambda x:x*x*(3-2*x)
def fall(P,c,r):
    d=np.linalg.norm((P-np.asarray(c))/np.asarray(r),axis=1); return sm(np.clip(1-d,0,1))
