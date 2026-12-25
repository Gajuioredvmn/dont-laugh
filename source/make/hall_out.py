import sys; sys.path.insert(0,'/home/claude/game/tools')
import numpy as np,cv2,json; from chars import b64
B='/home/claude/game/build/'; d=np.load(B+'hall_uv.npz'); uv,li,v,c=d['uv'],d['li'],d['v'],d['c']
q=np.round(uv*65535).astype(np.int64); key=li.astype(np.int64)*(1<<34)+q[:,0]*(1<<17)+q[:,1]; u,first,inv=np.unique(key,return_index=True,return_inverse=True); P=v[li[first]]; C=c[li[first]]; U=uv[first]; T=inv.reshape(-1,3)
lo,hi=P.min(0),P.max(0); js=dict(n=len(P),lo=lo.tolist(),hi=hi.tolist(),p=b64(np.round((P-lo)/(hi-lo)*65535).astype(np.uint16)),i=b64(T.astype(np.uint16)),uv=b64(np.round(U*65535).astype(np.uint16)),c=b64((np.clip(C,0,1)**.5*255).astype(np.uint8)),a=b64(np.full(len(P),255,np.uint8))); json.dump(js,open(B+'hall.json','w'))
a=np.load(B+'lm_raw.npy').astype(np.float32); 
l=a@np.array([.33,.56,.11],np.float32); k=int(sys.argv[1]) if len(sys.argv)>1 else 0
if k: l=cv2.bilateralFilter(l,0,.12,k)
e=np.sqrt(np.clip(l/3.0,0,1)); cv2.imwrite(B+'hall_lm.jpg',(e*255).astype(np.uint8),[1,92]); print('verts',len(P),'tris',len(T))
