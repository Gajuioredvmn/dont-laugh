import sys,os,glob,warnings; warnings.filterwarnings('ignore')
import numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
W=None
def hear(f):
    global W
    if W is None: W=WhisperModel('/home/claude/tts/m/wh',device='cpu',compute_type='int8',cpu_threads=2)
    y,sr=sf.read(f,dtype='float32'); y=y if y.ndim==1 else y[:,0]; y=librosa.resample(y,orig_sr=sr,target_sr=16000); y=y/(abs(y).max()+1e-6)*.7
    s,_=W.transcribe(y,language='zh',beam_size=3,initial_prompt='以下是台灣繁體中文的對話。',vad_filter=False,condition_on_previous_text=False); s=list(s)
    return ''.join(x.text for x in s).strip(), min([x.avg_logprob for x in s] or [-9])
def pit(f):
    y,sr=sf.read(f); y=y if y.ndim==1 else y[:,0]; y=librosa.resample(y,orig_sr=sr,target_sr=16000); f0=librosa.yin(y,fmin=70,fmax=600,sr=16000,frame_length=1024); r=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; n=min(len(f0),len(r)); g=f0[:n][r[:n]>r.max()*.25]; return np.median(g),np.percentile(g,90),len(y)/16000,20*np.log10(np.sqrt((y**2).mean())+1e-9)
if __name__=='__main__':
    for f in sorted(sys.argv[1:]):
        t,l=hear(f); p=pit(f); print(os.path.basename(f),f'{p[2]:.1f}s 音高{p[0]:.0f}/{p[1]:.0f} {p[3]:.0f}dB 信心{l:.2f}',t,flush=True)
