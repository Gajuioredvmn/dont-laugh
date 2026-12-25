# 讀 ICT-FaceKit（MIT）：中性臉、表情差值、身分主成分，存成 npz
import numpy as np, glob, os, json
R='/home/claude/dl/ict/FaceXModel/'
def rd(p):
    v=[];f=[];vt=[];ft=[]
    for l in open(p):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f ') and 'neutral' in p:
            t=l.split()[1:]; f.append([int(x.split('/')[0])-1 for x in t])
    return np.array(v,np.float32),f
N,F=rd(R+'generic_neutral_mesh.obj')
print('verts',N.shape,'faces',len(F),'quads',sum(len(x)==4 for x in F),'bbox',N.min(0),N.max(0))
ex={}
for p in sorted(glob.glob(R+'*.obj')):
    n=os.path.basename(p)[:-4]
    if n.startswith('identity') or n=='generic_neutral_mesh': continue
    v,_=rd(p); ex[n]=(v-N)
idn=[]
for i in range(100):
    v,_=rd(R+f'identity{i:03d}.obj'); idn.append(v-N)
Fq=np.array([x if len(x)==4 else x+[-1] for x in F],np.int32)
np.savez('/home/claude/game/build/ict.npz',N=N,F=Fq,ID=np.array(idn,np.float32),EN=np.array(list(ex)),EX=np.array(list(ex.values()),np.float32))
print(len(ex),list(ex)[:5],'id rms',[round(float(np.sqrt((d**2).sum(1).mean())),3) for d in idn[:12]])
print({k:round(float(np.abs(v).max()),2) for k,v in ex.items()})
