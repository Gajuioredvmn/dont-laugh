import tts,soundfile as sf,os,sys,numpy as np
from script import L
REF=dict(mc='c_mc_3',bo='c_bo_3',gu='c_gu_2',tu='c_tu_1',ma='c_ma_2',kid='c_kid_1',me='c_me_1',go=os.environ.get('GO',''))
who=sys.argv[1].split(','); seeds=[int(x) for x in sys.argv[2].split(',')]; only=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
for sd in seeds:
    for x in L:
        if x['who'] not in who or (only and x['id'] not in only): continue
        f=f"out/{x['id']}_{sd}.wav"
        if os.path.exists(f) or not REF[x['who']]: continue
        n=len(x['t']); y,sr,dt=tts.say(x['t'],x['st'],ref=f"out/{REF[x['who']]}.wav",seed=sd,maxlen=int(40+n*9)); sf.write(f,y,sr); print(x['id'],sd,f'{len(y)/sr:.1f}s took {dt:.0f}s',flush=True)
print('gen-done',flush=True)
