# 第一眼：把一排長相匯出給瀏覽器看
import numpy as np, json, base64, pickle
d=np.load('build/ict.npz'); N,ID,EX,EN,F=d['N'],d['ID'],d['EX'],list(d['EN']),d['F']
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
def tri(F,a,b):
    o=[]
    for q in F:
        if min(x for x in q if x>=0)>=a and max(q)<b:
            o.append((q[0],q[1],q[2])); 
            if q[3]>=0: o.append((q[0],q[2],q[3]))
    return np.array(o,np.int32)
T=tri(F,0,24591)
def nrm(P,T):
    n=np.zeros_like(P); a=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for i in range(3): np.add.at(n,T[:,i],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def ao(P,T,n,k=48,far=9):
    sc=rs.EmbreeScene(); TriangleMesh(sc,P[T].astype(np.float32)); rng=np.random.default_rng(1)
    z=rng.normal(size=(k,3)); z/=np.linalg.norm(z,axis=1,keepdims=True); s=np.zeros(len(P),np.float32)
    for r in z:
        D=n+r; D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-6)
        h=sc.run((P+n*.05).astype(np.float32),D.astype(np.float32),query='DISTANCE'); s+=np.clip(h/far,0,1)
    return s/k
rng=np.random.default_rng(5); out=[]
for i in range(12):
    c=rng.normal(size=100)*(1.7 if i else 0); c[30:]*=.5
    P=N+np.tensordot(c,ID,1); n=nrm(P,T); A=ao(P,T,n,32)
    out.append(dict(p=base64.b64encode(P[:24591].astype(np.float32).tobytes()).decode(),a=base64.b64encode((A[:24591]*255).astype(np.uint8).tobytes()).decode()))
part=np.zeros(24591,np.uint8); part[11248:13294]=1; part[13294:14062]=1; part[14062:17039]=2; part[17039:21451]=3; part[21451:22221]=4; part[22221:23021]=5; part[23021:23791]=4; part[23791:]=5
json.dump(dict(t=base64.b64encode(T.astype(np.uint32).tobytes()).decode(),part=base64.b64encode(part.tobytes()).decode(),h=out),open('build/look1.json','w'))
print(len(T))
