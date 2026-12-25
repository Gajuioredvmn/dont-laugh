import tts,soundfile as sf,os
from script import CAST
for s in (1,2,3):
    for k,(d,t) in CAST.items():
        f=f'out/c_{k}_{s}.wav'
        if os.path.exists(f): continue
        y,sr,dt=tts.say(t,d,seed=s*11,maxlen=200); sf.write(f,y,sr); print(k,s,f'{len(y)/sr:.1f}s took {dt:.0f}s max {abs(y).max():.2f}',flush=True)
print('cast-done',flush=True)
