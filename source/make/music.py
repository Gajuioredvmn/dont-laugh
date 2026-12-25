# 主旋律「歡喜」：哀樂版（小調）→ 結局烏克麗麗版（大調）
import sys,types,subprocess; sys.modules['pyaudio']=types.ModuleType('pyaudio')
import tinysoundfont as tsf,numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt
SR=44100; rng=np.random.default_rng(4)
def ir(sec,bright=.5,seed=1):
    r=np.random.default_rng(seed); n=int(SR*sec); t=np.arange(n)/SR; x=r.normal(size=(n,2))*np.exp(-t*6.0/sec)[:,None]; so=butter(2,[180,2500+5000*bright],'band',fs=SR,output='sos'); x=sosfilt(so,x,axis=0); x[:int(.012*SR)]*=0; return x/np.sqrt((x**2).sum(0))
class Song:
    def __init__(s,bpm,beats,tail=2.5,swing=0): s.b=60/bpm; s.n=beats; s.ev=[]; s.ch={}; s.tail=tail; s.sw=swing
    def inst(s,ch,prog,bank=0,vol=1.,pan=.5): s.ch[ch]=(prog,bank,vol,pan)
    def note(s,ch,beat,dur,n,v=90,hum=.008):
        if s.sw: f=beat%1; beat=int(beat)+(f+s.sw*np.interp(f,[0,.5,1],[0,1,0]))
        t=max(0,beat*s.b+rng.normal()*hum); s.ev.append((t,1,ch,n,int(np.clip(v+rng.normal()*4,1,127)))); s.ev.append((t+dur*s.b*.97,0,ch,n,0))
    def render(s,rev=.25,sec=2.2,bright=.4,loop=True,lp=None):
        y=tsf.Synth(samplerate=SR); i=y.sfload('gu.sf2'); 
        for c,(p,b,v,pn) in s.ch.items():
            y.program_select(c,i,b,p,b==128) if b==128 else y.program_select(c,i,b,p); y.control_change(c,7,int(100*v)); y.control_change(c,10,int(127*pn))
        L=int((s.n*s.b+s.tail)*SR); out=np.zeros((L,2),np.float32); pos=0
        for t,on,c,n,v in sorted(s.ev,key=lambda e:(e[0],e[1])):
            q=min(L,int(t*SR)); 
            if q>pos: out[pos:q]=np.frombuffer(bytes(y.generate(q-pos)),np.float32).reshape(-1,2); pos=q
            (y.noteon(c,n,v) if on else y.noteoff(c,n))
        if pos<L: out[pos:]=np.frombuffer(bytes(y.generate(L-pos)),np.float32).reshape(-1,2)
        w=ir(sec,bright); wet=np.stack([fftconvolve(out[:,k],w[:,k])[:L] for k in(0,1)],1); m=out*(1-rev*.35)+wet*rev*1.7
        if lp: m=sosfilt(butter(2,lp,'low',fs=SR,output='sos'),m,axis=0)
        if loop: B=int(s.n*s.b*SR); h=m[B:].copy(); m=m[:B]; m[:len(h)]+=h
        return m/np.abs(m).max()*.89
MAJ=[0,2,4,5,7,9,11]; MIN=[0,2,3,5,7,8,10]
def deg(d,root,sc): o=0; 
def P(d,root,sc=MAJ): d=int(d)-1; return root+12*(d//7)+sc[d%7]
MEL=[(5,1.5),(6,.5),(8,2),(6,1),(5,1),(3,2),(2,1.5),(3,.5),(5,2),(3,1),(2,1),(1,2), (8,1.5),(9,.5),(10,2),(9,1),(8,1),(6,2),(5,1),(6,1),(8,1),(6,1),(5,4)]
CH=[(1,4),(1,4),(5,4),(1,4),(4,4),(4,4),(5,4),(5,4)] # 級數
def save(m,name,kb=96): sf.write('/tmp/m.wav',m.astype(np.float32),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/m.wav','-ac','2','-b:a',f'{kb}k','-ar','44100',f'../build/a_{name}.mp3']); print(name,round(len(m)/SR,2),'s')
def dirge():
    s=Song(56,32,4); R=57; s.inst(0,20,0,.75,.5); s.inst(1,42,0,1.0,.38); s.inst(2,48,0,.55,.62); s.inst(3,14,0,.5,.5); s.inst(4,58,0,.6,.5); b=0
    for d,l in MEL: s.note(0,b,l,P(d,R,MIN),62,.03); s.note(1,b+.04,l,P(d,R-12,MIN),80,.03); b+=l
    b=0
    for d,l in CH:
        for q in(0,2,4): s.note(2,b,l,P(d+q,R-12 if d>3 else R,MIN),46,.03)
        s.note(4,b,l*.9,P(d,R-24,MIN),58,.03); s.note(3,b,l,P(d,R-12,MIN),34) if b%8==0 else 0; b+=l
    save(s.render(.42,3.4,.25,lp=5200),'dirge',80)
def tense():
    s=Song(96,16,2); s.inst(0,44,0,.9,.4); s.inst(1,47,0,1.,.5); s.inst(2,43,0,.9,.5); s.inst(3,44,0,.5,.7)
    for k in range(4): s.note(0,k*4,4,57+[0,1,0,1][k],58+k*8); s.note(3,k*4,4,63+[0,0,1,1][k],50+k*8); s.note(2,k*4,4,33+[0,1,0,1][k],80)
    for b in np.arange(0,16,2): s.note(1,b,.4,33,88); s.note(1,b+.42,.4,33,60)
    save(s.render(.3,2.2,.3),'tense',72)
def boss():
    s=Song(138,64,2.5); R=55; s.inst(0,45,0,1.,.35); s.inst(1,58,0,.95,.5); s.inst(2,71,0,.9,.62); s.inst(3,70,0,.8,.4); s.inst(9,0,128,.8,.5); s.inst(4,45,0,.7,.7); s.inst(5,12,0,.55,.3)
    prog=[1,1,4,1,6,4,5,5,1,1,4,1,2,5,1,1]
    for i,d in enumerate(prog):
        b=i*4; r=P(d,R-24,MIN); f=P(d+4,R-24-(12 if d>3 else 0),MIN)
        for q,n in((0,r),(1,f+12 if d<=3 else f+12),(2,r),(3,f+12)): s.note(1,b+q,.42,n if n>28 else n+12,92 if q%2==0 else 70)
        for q in(.5,1.5,2.5,3.5):
            for t in(2,4): s.note(0,b+q,.25,P(d+t,R if d<4 else R-12,MIN),72)
        s.note(9,b,.2,36,76); s.note(9,b+2,.2,36,66); [s.note(9,b+q,.1,76 if q%1 else 77,62) for q in(1,1.5,3)]; s.note(9,b+3.5,.1,77,58)
    # 半音爬上爬下的頑皮旋律
    ph=[[(8,.5),(7,.5),(8,.5),(5,.5),(3,.5),(5,.5),(1,1)],[(2,.5),(3,.5),(4,.5),(3,.5),(2,.5),(1,.5),(-1,1)],[(4,.5),(3,.5),(4,.5),(6,.5),(8,1),(6,1)],[(5,.5),(6,.5),(5,.5),(3,.5),(1,2)]]
    def pl(ch,b0,seq,oc,v):
        b=b0
        for d,l in seq: s.note(ch,b,l*.55,P(d,R+oc,MIN) if d>0 else P(7,R+oc-12,MIN)+1,v); b+=l
    for k in range(4):
        for i in range(4): pl(2 if k%2==0 else 3,(k*4+i)*4,ph[i] if k<3 else ph[(i+1)%4],12 if k%2==0 else 0,82)
        if k>=2:
            for i in range(4): pl(5,(k*4+i)*4,ph[i],24,54)
    save(s.render(.16,1.1,.5),'boss',88)
UKE=lambda: None
def chordn(d,R): return [P(d,R),P(d+2,R),P(d+4,R),P(d+7,R)]
def strum(s,ch,b,d,R,pat,v=74):
    n=[x if x>=60 else x+12 for x in chordn(d,R)]
    for q,dr,vv in pat:
        o=n if dr>0 else n[::-1]
        for i,x in enumerate(o): s.note(ch,b+q+i*.022,.42,x,v*vv,.004)
def uke():
    s=Song(74,32,4); R=60; s.inst(0,24,8,1.,.45); s.inst(1,24,8,.9,.55); s.inst(2,48,0,.38,.5); s.inst(3,42,0,.5,.4); b=0
    for d,l in CH:
        n=[x if x>=60 else x+12 for x in chordn(d,R)]; 
        for i,q in enumerate(np.arange(0,l,.5)): s.note(0,b+q,1.1,n[[0,2,1,3,2,1,3,2][i%8]],56 if i%4 else 66,.012)
        for q in(0,2,4): s.note(2,b,l,P(d+q,R-12),34,.03)
        s.note(3,b,l*.95,P(d,R-24),44,.03); b+=l
    b=0
    for d,l in MEL: s.note(1,b,l*1.1,P(d,R),78,.02); b+=l
    save(s.render(.30,2.4,.5),'uke',80)
def finale():
    s=Song(132,100,3,.10); R=60; s.inst(0,24,8,.95,.35); s.inst(1,78,0,.62,.5); s.inst(2,58,0,.9,.5); s.inst(3,21,0,.55,.7); s.inst(4,61,0,.55,.4); s.inst(9,0,128,.85,.5); s.inst(5,9,0,.5,.65); s.inst(6,57,0,.55,.3)
    pat=[(0,1,1.),(1,1,.75),(1.5,-1,.6),(2.5,-1,.7),(3,1,.85),(3.5,-1,.6)]
    for rep in range(3):
        o=rep*32; b=o
        for i,(d,l) in enumerate(CH):
            strum(s,0,b,d,R,pat,70+rep*5); s.note(2,b,.8,P(d,R-24),88); s.note(2,b+2,.8,P(d+4,R-24-(12 if d>3 else 0)),80)
            if rep>0:
                s.note(9,b,.2,36,84); s.note(9,b+2,.2,36,76); [s.note(9,b+q,.2,39,78) for q in(1,3)]; [s.note(9,b+q,.1,42,46) for q in np.arange(0,4,.5)]
                for q in(2,4): s.note(3,b+.5,.4,P(d+q,R),56); s.note(3,b+2.5,.4,P(d+q,R),56)
            else: [s.note(9,b+q,.2,39,60) for q in(1,3)] if i>3 else 0
            if rep==2:
                for q in(0,2,4): s.note(4,b,.35,P(d+q,R),74); s.note(4,b+1.5,.35,P(d+q,R),66)
                s.note(6,b+2,.9,P(d+4,R-12),62)
            b+=l
        b=o
        for d,l in MEL: s.note(1,b,l*.95,P(d,R+12),80); (s.note(5,b,l,P(d,R+12),56) if rep==2 else 0); (s.note(3,b,l*.9,P(d,R+0),64) if rep==1 else 0); b+=l
    b=96
    for q in(0,2,4,7): s.note(4,b,2.5,P(1+q,R),92); s.note(0,b,2.5,P(1+q,R),90)
    s.note(2,b,1.5,36,100); s.note(9,b,1,49,96); s.note(9,b,.3,36,100)
    save(s.render(.18,1.5,.6,loop=False),'finale',96)
if __name__=='__main__':
    for f in (sys.argv[1:] or ['dirge','tense','boss','uke','finale']): globals()[f]()
