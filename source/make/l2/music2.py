# 第二關配樂：自己寫的旋律。進行曲（低音號走路）、偷偷摸摸（撥弦）、忍住（小鼓）、放假了
exec(open('/home/claude/game/audio/music.py').read().split("if __name__=='__main__':")[0])
def save2(m,name,kb=96): sf.write('/tmp/m2.wav',m.astype(np.float32),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/m2.wav','-ac','2','-b:a',f'{kb}k','-ar','44100',f'../build2/a2_{name}.mp3']); print(name,round(len(m)/SR,2),'s')
# 主題：上行三音、停一下、又滑下來——像在忍笑
TH=[(1,.5),(3,.5),(5,1),(5,.5),(6,.5),(5,1),(4,.5),(3,.5),(2,1),(5,1),(0,1),(2,.5),(4,.5),(6,1),(6,.5),(7,.5),(6,1),(5,.5),(4,.5),(3,1),(1,1),(0,1)]
TB=[(8,1),(7,.5),(6,.5),(5,1),(3,1),(4,.5),(5,.5),(6,1),(5,1),(0,1),(4,1),(3,.5),(2,.5),(5,1),(2,1),(1,.5),(5,.5),(1,1),(0,2)]
def line(s,ch,b,seq,root,v,sc=MAJ,ln=.55,oc=0):
    for d,l in seq:
        if d: s.note(ch,b,l*ln,P(d,root+oc,sc),v)
        b+=l
    return b
def drum(s,b0,n,v=70,roll=False):
    for q in np.arange(0,n,1): s.note(9,b0+q,.2,35,v+12 if q%2==0 else v-8)
    for q in np.arange(0,n,.5): s.note(9,b0+q,.1,38,v-6 if (q*2)%4==2 else v-34)
    for q in range(0,int(n),4): [s.note(9,b0+q+3+k*.25,.1,38,v-22+k*5) for k in range(4)]
    for q in np.arange(1,n,2): s.note(9,b0+q,.2,49 if False else 42,v-20)
CHM=[1,1,5,5,5,5,1,1,1,4,2,5,4,1,5,1]
def march():
    s=Song(112,64,2.2); R=58; s.inst(0,58,0,1.1,.45); s.inst(1,72,0,.62,.62); s.inst(2,71,0,.75,.38); s.inst(3,60,0,.7,.55); s.inst(4,70,0,.8,.3); s.inst(9,0,128,.62,.5)
    for rep in range(2):
        o=rep*32
        for i,d in enumerate(CHM): b=o+i*2; s.note(0,b,.6,P(d,R-24),96); s.note(0,b+1,.6,P(d+4,R-24-12),84); [s.note(3,b+.5+q,.3,P(d+k,R-12 if d>3 else R),54) for q in(0,1) for k in(0,2,4)]
        drum(s,o,32,66)
        if rep==0: line(s,2,o,TH,R,84); line(s,4,o,TH,R-12,62); line(s,1,o+16,TB,R+12,76); line(s,2,o+16,TB,R,70)
        else: line(s,1,o,TH,R+12,82); line(s,2,o,TH,R,66,oc=0); line(s,4,o+16,TB,R-12,84); line(s,1,o+16,TB,R+12,72)
    save2(s.render(.16,1.3,.5),'march')
def sneak():
    s=Song(96,32,2.0,swing=.10); R=57; s.inst(0,45,0,1.1,.4); s.inst(1,70,0,.85,.6); s.inst(2,32,0,1.0,.5); s.inst(3,11,0,.55,.7); s.inst(9,0,128,.5,.5); Bs=[1,1,4,1,6,4,5,5]
    for rep in range(2):
        o=rep*16
        for i,d in enumerate(Bs):
            b=o+i*2; s.note(2,b,.5,P(d,R-24,MIN),92); s.note(2,b+1.5,.3,P(d+4,R-24,MIN),70); s.note(0,b+.5,.25,P(d+2,R,MIN),66); s.note(0,b+1,.25,P(d+4,R,MIN),72); s.note(0,b+1.5,.25,P(d+2,R,MIN),58); s.note(9,b+1,.1,37,52); s.note(9,b+.5,.1,42,34); s.note(9,b+1.5,.1,42,34)
        m=[(1,.5),(2,.5),(3,.5),(0,.5),(5,.5),(0,.5),(3,1),(4,.5),(3,.5),(2,.5),(0,.5),(1,1),(0,1),(1,.5),(2,.5),(3,.5),(0,.5),(6,.5),(0,.5),(5,1),(4,.5),(0,.5),(5,.5),(0,.5),(5,1),(0,1)]
        line(s,1,o,m,R,86,MIN,.6); (line(s,3,o,m,R+12,54,MIN,.4) if rep else 0)
    save2(s.render(.20,1.4,.5),'sneak')
def tense():
    s=Song(120,32,2.0); R=52; s.inst(0,48,0,.55,.5); s.inst(1,43,0,1.0,.5); s.inst(2,47,0,.9,.5); s.inst(3,13,0,.5,.65); s.inst(9,0,128,.55,.5)
    for i in range(8):
        b=i*4; d=[1,1,2,1,1,1,2,5][i]; [s.note(1,b+q,.3,P(d,R-12,MIN)+(1 if (q==3.5) else 0),84 if q%1==0 else 58) for q in np.arange(0,4,.5)]; s.note(2,b,.8,P(1,R-12,MIN),70)
        for q in np.arange(0,4,.25): s.note(9,b+q,.1,38,24+int(20*((i%4)*4+q)/16))
        s.note(3,b+2,.2,P(5 if i%2 else 3,R+24,MIN),48); s.note(3,b+2.5,.2,P(6 if i%2 else 4,R+24,MIN),44); [s.note(0,b,3.9,P(d+k,R,MIN),40) for k in(0,2)]
    save2(s.render(.24,1.8,.4),'tense')
def leave():
    s=Song(132,68,3.0); R=58; s.inst(0,58,0,1.1,.45); s.inst(1,72,0,.75,.62); s.inst(2,61,0,.85,.42); s.inst(3,56,0,.9,.55); s.inst(4,60,0,.7,.35); s.inst(9,0,128,.8,.5)
    for rep in range(2):
        o=rep*32
        for i,d in enumerate(CHM): b=o+i*2; s.note(0,b,.6,P(d,R-24),104); s.note(0,b+1,.6,P(d+4,R-36),92); [s.note(4,b+.5+q,.3,P(d+k,R),66) for q in(0,1) for k in(0,2,4)]
        drum(s,o,32,84); s.note(9,o,1,49,96); s.note(9,o+16,1,49,86)
        line(s,3,o,TH,R,98); line(s,1,o,TH,R+12,86); [line(s,2,o,[(d+2 if d else 0,l) for d,l in TH],R-0,70)]; line(s,3,o+16,TB,R,98); line(s,1,o+16,TB,R+12,88); line(s,2,o+16,[(d-2 if d>2 else 0,l) for d,l in TB],R,72)
    for k in(0,2,4,7): s.note(2,64,2.5,P(1+k,R),100); s.note(3,64,2.5,P(1+k,R) if k==0 else P(1,R+12),90)
    s.note(0,64,1.5,R-24,110); s.note(9,64,1,49,110); s.note(9,64,.3,35,110)
    save2(s.render(.18,1.5,.6,loop=False),'leave')
if __name__=='__main__':
    for f in (sys.argv[1:] or ['march','sneak','tense','leave']): globals()[f]()
