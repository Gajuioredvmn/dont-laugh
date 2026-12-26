import tts,soundfile as sf,os,sys,glob
from script2 import L
REF=dict(me='c_me_1',li='c_li_1',ba=os.environ.get('BA','c_ba_3'),lin='c_lin_3',s1='c_s1_3',s2='c_s2_1',s3='c_s3_1',s4='c_s4_3')
seeds=[int(x) for x in sys.argv[1].split(',')]; only=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None
pr={'li':0,'ba':1,'lin':2,'me':3}; L=sorted(L,key=lambda x:pr.get(x['who'],4))
for sd in seeds:
    for x in L:
        if only and x['id'] not in only: continue
        f=f"out/{x['id']}_{sd}.wav"
        if os.path.exists(f): continue
        n=len(x['t']); y,sr,dt=tts.say(x['t'],x['st'],ref=f"out/{REF[x['who']]}.wav",seed=sd,maxlen=int(40+n*9)); sf.write(f,y,sr); print(x['id'],sd,f'{len(y)/sr:.1f}s took {dt:.0f}s',flush=True)
print('gen-done',flush=True)
