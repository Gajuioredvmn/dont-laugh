import numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
W=WhisperModel('/home/claude/tts/m/wh',device='cpu',compute_type='int8',cpu_threads=1)
def segs(f):
    y,sr=sf.read(f); y=y if y.ndim==1 else y[:,0]; h=int(sr*.01); e=np.sqrt(np.convolve(y**2,np.ones(h*2)/(h*2),'same')[::h]); return y,sr,h,e
def split(f,n):   # 找 n 段：以最深的 n-1 個谷切開
    y,sr,h,e=segs(f); i=np.where(e>e.max()*.06)[0]; a,b=i[0],i[-1]; s=np.convolve(e,np.ones(5)/5,'same'); L=b-a; cand=[k for k in range(a+8,b-8) if s[k]==s[k-6:k+7].min()]; cand.sort(key=lambda k:s[k]/ (s[max(a,k-25):k+25].max()+1e-9)); C=[]
    for k in cand:
        if all(abs(k-c)>12 for c in C): C.append(k)
        if len(C)==n-1: break
    C=[a]+sorted(C)+[b]; return y,sr,h,C
import sys
for f,n in (('num_s2_1',7),('num_s3_2',7),('num_s4_1',7),('num_me_1',7),('num_lin_1',8),('num_s2_2',7),('num_s4_2',7)):
    y,sr,h,C=split(f'out/{f}.wav',n); print(f,[round((b-a)*.01,2) for a,b in zip(C[:-1],C[1:])]); 
    for k,(a,b) in enumerate(zip(C[:-1],C[1:])): sf.write(f'/tmp/n_{f}_{k}.wav',y[max(0,a*h-int(.01*sr)):b*h],sr)
