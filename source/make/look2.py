import sys,json,base64; sys.path.insert(0,'tools')
from facelib import *
seed0=int(sys.argv[1]); amp=float(sys.argv[2]); n=int(sys.argv[3])
T=tri(0,24591); out=[]
part=np.zeros(24591,np.uint8); part[11248:14062]=1; part[14062:17039]=2; part[17039:21451]=3; part[21451:22221]=4; part[22221:23021]=5; part[23021:23791]=4; part[23791:]=5
for i in range(n):
    rng=np.random.default_rng(seed0+i); c=rng.normal(size=100)*amp; c[25:]*=.5
    P=N+np.tensordot(c,ID,1); A=ao(P,T,nrm(P,T),20)
    out.append(dict(p=base64.b64encode(P[:24591].astype(np.float32).tobytes()).decode(),a=base64.b64encode((A[:24591]*255).astype(np.uint8).tobytes()).decode()))
json.dump(dict(t=base64.b64encode(T.astype(np.uint32).tobytes()).decode(),part=base64.b64encode(part.tobytes()).decode(),h=out),open('build/look1.json','w'))
if seed0==0: print('lm nose',N[LM[30]],'mouthL/R',N[LM[54]],N[LM[48]],'chin',N[LM[8]],'eyeR',N[LM[36]],N[LM[39]],'browR',N[LM[17]],N[LM[21]],'jaw',N[LM[0]],'nostril',N[LM[31]],N[LM[35]],'lipU/L',N[LM[51]],N[LM[57]])
