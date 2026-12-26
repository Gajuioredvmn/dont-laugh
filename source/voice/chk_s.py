# 短句：同一段重複三次再聽，比較聽得出來
import sys,re,difflib,os,json,numpy as np,soundfile as sf,librosa; import asr; from script2 import L; from pypinyin import lazy_pinyin as py
N=lambda s:re.sub(r'\[.*?\]|[^\u4e00-\u9fff]','',s); ids=sys.argv[1].split(',')
P=json.load(open('pick2.json'))
for x in L:
    if x['id'] not in ids: continue
    R=[]
    for sd in range(1,8):
        f=f"out/{x['id']}_{sd}.wav"
        if not os.path.exists(f): continue
        y,sr=sf.read(f,dtype='float32'); y=y if y.ndim==1 else y[:,0]; i=np.where(abs(y)>abs(y).max()*.05)[0]; y=y[i[0]:i[-1]]; z=np.zeros(int(sr*.35),np.float32); sf.write('/tmp/r3.wav',np.concatenate([y,z,y,z,y,z]),sr); t,l=asr.hear('/tmp/r3.wav'); a,b=py(N(x['t'])*3),py(N(t)); r=difflib.SequenceMatcher(None,a,b).ratio(); R.append((round(r,2),sd,round(len(y)/sr,2),N(t)))
    R.sort(reverse=True); print(x['id'],N(x['t']),R,flush=True)
    if R: P[x['id']]=R[0][1]
json.dump(P,open('pick2.json','w'))
