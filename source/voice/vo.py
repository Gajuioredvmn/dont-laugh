# 台詞後製：修剪、去低頻、壓縮、音量一致、對嘴曲線、每人一條 mp3
import numpy as np,soundfile as sf,json,os,subprocess,sys
from scipy.signal import butter,sosfilt,resample_poly
sys.path.insert(0,'/home/claude/tts'); from script import L
O='/home/claude/tts/out/'; B='/home/claude/game/build/'; SR=44100
PICK=json.load(open('/home/claude/tts/pick.json')) if os.path.exists('/home/claude/tts/pick.json') else {}
SPD={'mc':1.0}
def load(f):
    y,sr=sf.read(f); y=y if y.ndim==1 else y[:,0]; y=resample_poly(y,147,160) if sr==48000 else y; return sosfilt(butter(2,75,'high',fs=SR,output='sos'),y)
def rms(y,w): n=len(y)//w; return np.sqrt((y[:n*w].reshape(n,w)**2).mean(1)+1e-12)
def trim(y):
    e=rms(y,441); t=max(e.max()*.035,2e-4); i=np.where(e>t)[0]; a=max(0,i[0]*441-int(.02*SR)); b=min(len(y),(i[-1]+1)*441+int(.09*SR)); y=y[a:b].copy(); f=int(.008*SR); y[:f]*=np.linspace(0,1,f); g=int(.06*SR); y[-g:]*=np.linspace(1,0,g); return y
def comp(y):
    e=np.repeat(rms(np.pad(y,(0,441)),441),441)[:len(y)]; k=np.ones(882)/882; e=np.convolve(e,k,'same')+1e-6; r=np.percentile(e,92); g=np.minimum(3.,(r/np.maximum(e,r*.12))**.42); return y*g
clips={};files=[];mark=np.zeros(int(.1*SR)); t=np.arange(int(.003*SR))/SR; mark[int(.05*SR):int(.05*SR)+len(t)]=.95*np.sin(2*np.pi*900*t+.8)
SRC=''.join(open('/home/claude/game/src/'+f,encoding='utf-8').read() for f in ('main.js','story.js','close.js','direct.js','core.js','panel.js')); who={}
for x in L:
    if x['id'] not in SRC: print('沒用到',x['id'],end=' '); continue
    f=O+f"{x['id']}_{PICK.get(x['id'],1)}.wav"
    if os.path.exists(f): who.setdefault(x['who'],[]).append((x['id'],f))
for w,rows in who.items():
    out=[mark];pos=len(mark)
    for i,f in rows:
        y=trim(load(f)); y=comp(y); e=rms(y,441); y=y/np.sqrt((e[e>e.max()*.2]**2).mean())*(.205 if '_l' not in i else .23)*(.8 if i.startswith('me_') and '_l' not in i else 1); y=np.tanh(y*1.15)/1.15
        h=SR/30; n=int(np.ceil(len(y)/h)); op=np.zeros(n); rd=np.zeros(n)
        for k in range(n):
            s=y[int(k*h):int((k+1.3)*h)]; 
            if len(s)<200: continue
            op[k]=np.sqrt((s**2).mean()); S=np.abs(np.fft.rfft(s*np.hanning(len(s)),2048)); fr=np.fft.rfftfreq(2048,1/SR); m=(fr>200)&(fr<4500); rd[k]=1-np.clip(((S[m]*fr[m]).sum()/(S[m].sum()+1e-9)-650)/1500,0,1)
        p=np.percentile(op,93)+1e-9; q=np.clip((op/p-.10)/.9,0,1)**.8; enc=lambda a:''.join(chr(48+int(round(v*40))) for v in np.clip(a,0,1))
        clips[i]=[w,round(pos/SR,4),round(len(y)/SR,3),[enc(q),enc(rd)]]; g=np.zeros(int(.12*SR)); out+=[y,g]; pos+=len(y)+len(g)
    z=np.concatenate(out).astype(np.float32); sf.write('/tmp/v.wav',z,SR); subprocess.run(f'ffmpeg -y -loglevel error -i /tmp/v.wav -ac 1 -b:a 64k {B}v_{w}.mp3',shell=True,check=True); files.append(w); print(w,len(rows),'句',round(len(z)/SR,1),'秒',os.path.getsize(f'{B}v_{w}.mp3')//1024,'KB')
json.dump(dict(clips=clips,files=files),open(B+'vo.json','w'))
miss=[x['id'] for x in L if x['id'] not in clips]; print('缺',len(miss),miss[:12])
