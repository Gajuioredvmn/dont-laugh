import sys,json,struct; sys.path.insert(0,'/home/claude/game/tools')
import numpy as np, sdf
from chars import b64,rs,TriangleMesh
p='/home/claude/dl/hands/package/dist/profiles/generic-hand/right.glb'; b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bn=b[20+n+8:]
CT={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k=NC[a['type']]; t=CT[a['componentType']]; st=v.get('byteStride',0); sz=np.dtype(t).itemsize*k
    if st and st!=sz: return np.stack([np.frombuffer(bn,t,k,o+st*q) for q in range(a['count'])])
    return np.frombuffer(bn,t,a['count']*k,o).reshape(-1,k)
pr=j['meshes'][0]['primitives'][0]; V=acc(pr['attributes']['POSITION']).astype(float); T=acc(pr['indices']).reshape(-1,3).astype(np.int32); JI=acc(pr['attributes']['JOINTS_0']); W=acc(pr['attributes']['WEIGHTS_0']).astype(float); W/=W.sum(1,keepdims=True)
sk=j['skins'][0]; names=[j['nodes'][i]['name'] for i in sk['joints']]; IB=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); JP=np.array([np.linalg.inv(m)[:3,3] for m in IB]); ix={k:i for i,k in enumerate(names)}
# 建立手的座標：手腕原點、指尖 +Y、掌心 +Z，單位公分（手長約 18）
w0=JP[ix['wrist']]; my=JP[ix['middle-finger-phalanx-proximal']]-w0; y=my/np.linalg.norm(my); xr=JP[ix['index-finger-phalanx-proximal']]-JP[ix['pinky-finger-phalanx-proximal']]; x=xr-y*(xr@y); x/=np.linalg.norm(x); z=np.cross(x,y)
R=np.stack([x,y,z]); L=np.linalg.norm(JP[ix['middle-finger-tip']]-w0); S=17.6/L; V=(V-w0)@R.T*S; JP=(JP-w0)@R.T*S
th=JP[ix['thumb-tip']]; print('thumb tip',th.round(1),'mid tip',JP[ix['middle-finger-tip']].round(1),'bbox',V.min(0).round(1),V.max(0).round(1))
# 掌心朝哪：拇指根往掌側偏
palm=1 if JP[ix['thumb-phalanx-proximal']][2]>0 else -1; print('palm z sign',palm)
if palm<0: V[:,2]*=-1; V[:,0]*=-1; JP[:,2]*=-1; JP[:,0]*=-1   # 轉到掌心 +Z（旋轉 180，不鏡射）
F={'thumb':['thumb-metacarpal','thumb-phalanx-proximal','thumb-phalanx-distal','thumb-tip'],**{f:[f'{f}-finger-metacarpal',f'{f}-finger-phalanx-proximal',f'{f}-finger-phalanx-intermediate',f'{f}-finger-phalanx-distal',f'{f}-finger-tip'] for f in('index','middle','ring','pinky')}}
def rot(a,t): a=a/np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def pose(c,spread=0.,th=(0,0,0),thx=0.,wr=0.):
    # c: 每指 (根,中,末) 彎曲角度(度)；th 拇指三節；thx 拇指往掌心轉
    M={k:(np.eye(3),JP[ix[k]].copy()) for k in names}
    for f,ks in F.items():
        G=np.eye(3); pos=JP[ix[ks[0]]].copy(); M[ks[0]]=(G,pos)
        d0=JP[ix[ks[2 if f!='thumb' else 1]]]-JP[ix[ks[1 if f!='thumb' else 0]]]; d0/=np.linalg.norm(d0); pal=np.array([0,0,1.])
        ax=np.cross(d0,pal); ax/=np.linalg.norm(ax)
        if f=='thumb':
            ax=np.cross(d0,np.array([-.75 if JP[ix['thumb-tip']][0]>0 else .75,.0,.65])); ax/=np.linalg.norm(ax); an=[*th]; G=rot(np.array([0,1.,0]),np.radians(-thx if JP[ix['thumb-tip']][0]>0 else thx)); M[ks[0]]=(G@rot(ax,np.radians(an[0])),pos); G=M[ks[0]][0]; rng=range(1,len(ks)); an=an[1:]+[0]
        else:
            an=c[f]; sp={'index':1,'middle':.15,'ring':-.6,'pinky':-1.3}[f]*spread*(1 if JP[ix['thumb-tip']][0]>0 else -1); rng=range(1,len(ks)); an=[*an,0]
        for q,i in enumerate(rng):
            k=ks[i]; pk=ks[i-1]; pos=M[pk][1]+M[pk][0]@(JP[ix[k]]-JP[ix[pk]])
            if f!='thumb' and q==0: G=rot(np.array([0,0,1.]),np.radians(-sp))
            G=G@rot(ax,np.radians(an[q])) if q<len(an) else G; M[k]=(G.copy(),pos)
    P=np.zeros_like(V)
    for q in range(4):
        for i,k in enumerate(names):
            m=JI[:,q]==i
            if m.any(): G,pos=M[k]; P[m]+=W[m,q][:,None]*((V[m]-JP[i])@G.T+pos)
    return P,{k:M[k][1] for k in names}
allf=lambda *a:{f:a for f in('index','middle','ring','pinky')}
def fan(a,b,c,d): return dict(index=a,middle=b,ring=c,pinky=d)
PO={'rest':(fan((12,18,10),(18,24,14),(24,28,16),(28,30,16)),4,(6,10,8),0),'open':(allf(-6,2,2),9,(-14,-4,-4),-8),'flat':(allf(2,3,2),-1.5,(4,8,4),4),'grip':(fan((58,66,34),(62,70,36),(66,72,36),(70,72,36)),0,(24,30,34),34),
 'fist':(allf(78,88,52),0,(26,40,46),44),'point':(fan((0,4,4),(78,88,50),(82,90,50),(84,90,50)),0,(26,40,42),42),'thumb':(allf(80,90,54),0,(-26,-10,-14),-12),'pinch':(fan((44,42,20),(40,44,24),(34,40,24),(28,36,22)),1,(16,26,14),40),'cup':(allf(20,24,14),0,(8,14,10),18),'pull':(fan((38,60,30),(44,66,34),(50,70,36),(54,70,36)),2,(10,30,30),46)}
out={}
def aov(P):
    n=sdf.normals(P,T); sc=rs.EmbreeScene(); TriangleMesh(sc,P[T].astype(np.float32)); rng=np.random.default_rng(1); z=rng.normal(size=(40,3)); z/=np.linalg.norm(z,axis=1,keepdims=True); s=np.zeros(len(P),np.float32)
    for r in z: d=n+r*.98; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); h=sc.run((P+n*.06).astype(np.float32),d.astype(np.float32),query='DISTANCE'); s+=np.clip(h/4,0,1)
    return s/40
for k,(c,sp,th,thx) in PO.items():
    P,Mj=pose(c,sp,th,thx); lo=P.min(0);hi=P.max(0); out[k]=dict(n=len(P),lo=lo.tolist(),hi=hi.tolist(),p=b64(np.round((P-lo)/(hi-lo)*65535).astype(np.uint16)),a=b64((aov(P)*255).astype(np.uint8)),tip=Mj['index-finger-tip'].round(2).tolist(),th=Mj['thumb-tip'].round(2).tolist(),mid=Mj['middle-finger-phalanx-proximal'].round(2).tolist())
json.dump(dict(i=b64(T.astype(np.uint16)),po=out),open('/home/claude/game/build/hands.json','w')); print({k:(v['tip'],v['th']) for k,v in out.items()})
