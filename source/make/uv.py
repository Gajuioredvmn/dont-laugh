import numpy as np
R='/home/claude/dl/ict/FaceXModel/generic_neutral_mesh.obj'
vt=[];f=[]
for l in open(R):
    if l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('f '): f.append([tuple(int(y)-1 if y else -1 for y in x.split('/')) for x in l.split()[1:]])
vt=np.array(vt)
# 每個頂點對到的 uv（有接縫的會有多個）
from collections import defaultdict
m=defaultdict(set)
for q in f:
    for t in q: m[t[0]].add(t[1])
print('vt',vt.shape,'min',vt.min(0),'max',vt.max(0),'verts with >1 uv in face/head:',sum(len(m[i])>1 for i in range(11248)))
reg={'face':(0,9409),'head':(9409,11248),'mouth':(11248,13294),'eyeL':(21451,23021)}
for k,(a,b) in reg.items():
    u=np.array([vt[list(m[i])[0]] for i in range(a,b)]); print(k,u.min(0),u.max(0))
np.savez('/home/claude/game/build/uv.npz',vt=vt,**{'n':0}); import pickle; pickle.dump(f,open('/home/claude/game/build/faces_uv.pkl','wb'))
