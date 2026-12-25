import numpy as np,soundfile as sf,subprocess,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; R=np.random.default_rng(11); T=lambda s:np.arange(int(SR*s))/SR
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2): return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
N=lambda s:R.normal(size=int(SR*s))
def env(t,a,d): return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
def swp(t,f): return np.sin(2*np.pi*np.cumsum(f)/SR)
def pad(x,s): return np.r_[x,np.zeros(max(0,int(SR*s)-len(x)))]
def mix(L,s): o=np.zeros(int(SR*s)); [o.__setitem__(slice(int(a*SR),min(len(o),int(a*SR)+len(x))),o[int(a*SR):int(a*SR)+len(x)]+x[:max(0,len(o)-int(a*SR))]) for a,x in L]; return o
def room(x,s=.9,w=.25): n=int(SR*s); h=N(s)*np.exp(-np.arange(n)/SR*7/s); h=bp(h,250,5000); h/=np.sqrt((h**2).sum()); y=pad(x,len(x)/SR+s*.8); return y+w*fftconvolve(y,h)[:len(y)]*2.2
def modal(fs,ds,am,s,cl=.0015): t=T(s); x=sum(a*np.exp(-t/d)*np.sin(2*np.pi*f*t+i) for i,(f,d,a) in enumerate(zip(fs,ds,am))); return x*np.minimum(1,t/cl)
S={}
# 麥克風尖叫
t=T(1.5); f=2350+260*np.minimum(1,t*2)+14*np.sin(t*36); S['feedback']=room((swp(t,f)+.35*swp(t,f*2.01))*np.minimum(1,t/.25)**2*np.minimum(1,(1.5-t)/.05)*.6,.6,.3)
# 金屬軟管慢慢垂下
t=T(1.7); f=330-150*t/1.7+22*np.sin(t*23); c=swp(t,f)*(.5+.5*np.sign(np.sin(2*np.pi*(26+8*t)*t))*.5); S['droop']=room(bp(c+.35*N(1.7)*(np.sin(2*np.pi*31*t)>.6),180,3200)*np.minimum(1,t/.1)*np.minimum(1,(1.7-t)/.15)*.7,.4,.15)
S['tap']=room(mix([(0,modal([190,410,900],[.03,.02,.01],[1,.5,.3],.12)),(.17,modal([190,410,900],[.03,.02,.01],[1,.5,.3],.12))],.4),.7,.35)
# 假牙漏風哨音
t=T(.42); f=1760*(1+.012*np.sin(t*40))+60*np.exp(-t*18); S['whistle']=room((swp(t,f)*.8+.22*bp(N(.42),1500,5200))*np.minimum(1,t/.03)*np.minimum(1,(.42-t)/.09),.7,.25)
t=T(.85); f=1500+1100*np.sin(np.pi*t/.85)**2; S['whistle2']=room((swp(t,f)*.8+.2*bp(N(.85),1500,6200))*np.minimum(1,t/.04)*np.minimum(1,(.85-t)/.1),.7,.25)
# 假牙噴出、飛行、喀、落水
t=T(.16); S['pop']=room(swp(t,420*np.exp(-t*14)+90)*np.exp(-t*20)*1.3+bp(N(.16),600,4000)*np.exp(-t*50)*.5,.4,.2)
t=T(.8); S['fly']=(swp(t,900-520*t/.8+90*np.sin(t*50))*.35+bp(N(.8),500,1800)*.35)*np.sin(np.pi*np.minimum(1,t/.8))**.7
S['clack']=room(mix([(0,modal([1900,3100,4700],[.012,.01,.006],[1,.8,.5],.08)),(.07,modal([1700,2900,4300],[.012,.01,.006],[.8,.7,.4],.08))],.25),.5,.25)
def bub(f0,f1,s): t=T(s); return swp(t,f0+(f1-f0)*(t/s)**1.6)*np.exp(-t*7/s*.6)*np.minimum(1,t/.004)
S['plop']=room(mix([(0,bub(240,820,.11)*1.2),(.03,bp(N(.2),900,5000)*np.exp(-T(.2)*22)*.5),(.16,bub(420,1100,.07)*.6),(.27,bub(520,1400,.06)*.4)],.6),.7,.3)
# 布料緊繃、裂開
def creakc(s,f0,f1,dn): t=T(s); ph=np.cumsum(dn+(dn*.8)*(t/s))/SR; g=(np.diff(np.floor(ph),prepend=0)>0).astype(float); k=T(.02); h=np.sin(2*np.pi*900*k)*np.exp(-k*260)+.6*np.sin(2*np.pi*1900*k)*np.exp(-k*420); x=fftconvolve(g*(.5+R.random(len(t))*.8),h)[:len(t)]; return x*np.linspace(.5,1,len(t))
S['seam1']=room(creakc(.8,0,0,30)*.9,.4,.2); S['seam2']=room(creakc(1.1,0,0,46),.4,.2)
t=T(.95); g=np.minimum(1,t/.03)*np.exp(-np.maximum(0,t-.55)*9); am=(.55+.45*np.sign(np.sin(2*np.pi*np.cumsum(55+130*t/.95)/SR))); S['rip']=room(hp(bp(N(.95),700,9000),600)*g*am*1.2+.5*bp(N(.95),250,900)*g,.7,.3)
S['boing']=(lambda t:swp(t,190+110*np.sin(t*42)*np.exp(-t*4))*np.exp(-t*4.2))(T(.8))
# 筊
def wood(f,s=.16,v=1): return modal([f,f*2.71,f*4.9,f*7.1],[.035,.02,.012,.006],[1,.55,.35,.2],s)*v+bp(N(s),1500,7000)*np.exp(-T(s)*150)*.35*v
S['jiao1']=room(wood(620),.9,.35); S['jiao2']=room(wood(540)*.8,.9,.35); S['jiao3']=room(wood(700)*.45,.9,.35)
L=[];q=0.;d=.12
while q<1.35: L.append((q,wood(580+R.uniform(-60,60),.05,.30*(1-q/1.5)+.06))); q+=d; d=max(.018,d*.90)
S['jiaospin']=room(mix(L,1.7),.8,.3)
# 罐頭：掉、滾、停
can=lambda v=1,s=.5:modal([820,1340,2210,3170,4630],[.10,.07,.05,.035,.02],[.8,1,.7,.5,.3],s)*v+modal([210],[.03],[.9],s)*v
S['candrop']=room(mix([(0,can(1)),(.23,can(.5)),(.38,can(.3)),(.47,can(.18))],1.0),1.1,.4)
t=T(4.); ph=2*np.pi*np.cumsum(2.4*np.ones(len(t)))/SR; rl=bp(N(4.),250,1500)*(.5+.32*np.sin(ph)+.12*np.sin(3*ph))+.10*modal([1340],[9],[1],4.)*(.5+.5*np.sin(ph*1.)); fd=int(.25*SR); rl[:fd]=rl[:fd]*np.linspace(0,1,fd)+rl[-fd:]*np.linspace(1,0,fd); S['roll']=rl[:-fd]*.55
S['cantap']=room(can(.6,.3),1.1,.4)
rr=np.random.default_rng(5); q=[(0.02*i+abs(rr.normal())*.28,can(.55*rr.uniform(.4,1),.22)) for i in range(26)]+[(.45+rr.uniform(0,1.1)**1.3,can(.22*rr.uniform(.4,1),.2)) for i in range(34)]; S['cancrash']=room(np.tanh(mix(q,2.0)*.8),1.2,.45)
# 鐘
S['tick']=room(modal([2600,4100,880],[.006,.004,.012],[1,.6,.5],.05)*.8,.8,.4); S['tock']=room(modal([2100,3500,700],[.007,.004,.014],[1,.5,.6],.05)*.8,.8,.4)
# 肚子叫
t=T(1.5); f=95+55*np.sin(t*5.3)+38*np.sin(t*11.7+1); S['belly']=room(lp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(.4+.6*np.abs(np.sin(t*9.)))*np.sin(np.pi*t/1.5)**.6,480)*1.1,.5,.2)
# 打呼＋哨音
t=T(1.3); sn=lp(N(1.3)*(.5+.5*np.sign(np.sin(2*np.pi*38*t))),900)*np.sin(np.pi*t/1.3)**1.2; t2=T(1.1); S['snore']=mix([(0,sn*.9),(1.35,(swp(t2,1250+260*np.sin(np.pi*t2/1.1))*.35+bp(N(1.1),900,3000)*.12)*np.sin(np.pi*t2/1.1))],2.6)
# 臉
t=T(.30); S['stretch']=bp(swp(t,260+420*(t/.3)**1.4)*.7+.3*N(.3),220,2600)*np.sin(np.pi*t/.3)**.8*.6
t=T(.5); S['wobble']=swp(t,250+90*np.sin(2*np.pi*13*t)*np.exp(-t*5)-120*t)*np.exp(-t*7)*.8
t=T(.05); S['twitch']=(swp(t,1500+900*t/.05)*np.exp(-t*70)+modal([3100],[.006],[.6],.05))*.8
S['spring']=(lambda t:swp(t,300+620*(1-np.exp(-t*16)))*np.exp(-t*11)*.9)(T(.32))
S['good']=(lambda t:(np.sin(2*np.pi*523*t)*np.exp(-t*12)+.55*np.sin(2*np.pi*784*t)*np.exp(-t*9)*(t>.05))*np.minimum(1,t/.004)*.7)(T(.4))
S['perfect']=(lambda t:(np.sin(2*np.pi*784*t)*np.exp(-t*10)+.7*np.sin(2*np.pi*1175*t)*np.exp(-t*7)*(t>.05)+.4*np.sin(2*np.pi*1568*t)*np.exp(-t*6)*(t>.1))*np.minimum(1,t/.004)*.6)(T(.7))
S['gulp']=mix([(0,swp(T(.12),300-150*T(.12)/.12)*np.sin(np.pi*T(.12)/.12)*.9),(.13,bub(150,420,.13)*1.1),(.12,lp(N(.1),600)*np.exp(-T(.1)*40)*.6)],.35)
t=T(.42); S['pfft']=room(bp(N(.42),300,5200)*(.45+.55*np.sign(np.sin(2*np.pi*np.cumsum(62-24*t/.42)/SR)))*np.minimum(1,t/.008)*np.exp(-t*3.2)*1.3,.9,.4)
t=T(1.0); h=hp(bp(N(1.0),2500,9000),2000)*.5; h[:4410]=h[:4410]*np.linspace(0,1,4410)+h[-4410:]*np.linspace(1,0,4410); S['hiss']=h[:-4410]
t=T(.5); S['snort']=room(bp(lp(N(.5),2600)*(.35+.65*np.sign(np.sin(2*np.pi*np.cumsum(48+30*t)/SR))),180,2200)*np.sin(np.pi*np.minimum(1,t/.5))**.7*1.8,.8,.35)
t=T(.6); S['heart']=mix([(0,swp(T(.14),70*np.exp(-T(.14)*6)+34)*np.exp(-T(.14)*18)*1.3),(.20,swp(T(.14),62*np.exp(-T(.14)*6)+30)*np.exp(-T(.14)*20))],.6)
t=T(.5); S['breath']=bp(N(.5),500,2400)*np.sin(np.pi*t/.5)**2*.35
# 視線
t=T(1.1); S['turn']=room(creakc(1.1,0,0,15)*.55,.9,.4)
t=T(1.3); sting=sum(np.sign(np.sin(2*np.pi*f*t*(1+.002*np.sin(t*38))))*a for f,a in((233,.5),(247,.5),(466,.35),(494,.35),(932,.2))); S['sting']=room(lp(sting,3400)*np.minimum(1,t/.008)*np.exp(-t*2.6)*.5,1.2,.4)
S['eyes']=room(mix([(i*.045,modal([1300+i*110,2900+i*160],[.018,.01],[1,.5],.08)) for i in range(7)],.6),1.,.4)
# 人群
def murmur(s,n=16): t=T(s); o=np.zeros(len(t)); 
def crowd(s,n,lo=.6): 
    t=T(s); o=np.zeros(len(t))
    for i in range(n):
        f0=R.uniform(95,230); sy=np.cumsum(R.uniform(3.2,5.)*np.ones(len(t)))/SR; g=np.clip(np.sin(2*np.pi*sy+R.uniform(0,6)),0,1)**.7*(np.sin(2*np.pi*R.uniform(.2,.5)*t+R.uniform(0,6))>-.2); v=np.sign(np.sin(2*np.pi*np.cumsum(f0*(1+.10*np.sin(2*np.pi*R.uniform(.6,1.5)*t+R.uniform(0,6))))/SR)); fm=R.uniform(350,800); o+=bp(v+.3*N(s),fm,fm*3.1)*g*R.uniform(.4,1)
    return o/np.sqrt(n)
m=crowd(5.,14); k=int(.4*SR); m[:k]=m[:k]*np.linspace(0,1,k)+m[-k:]*np.linspace(1,0,k); S['murmur']=lp(room(m,1.0,.4)[:len(m)-k],2200)*.6
t=T(.75); S['gasp']=room(sum(bp(N(.75),R.uniform(500,900),R.uniform(2200,4200))*np.roll(np.sin(np.pi*np.minimum(1,t/.6))**2*(t<.6),int(R.uniform(0,.08)*SR)) for _ in range(6))*.35,1.1,.45)
S['chairs']=room(mix([(R.uniform(0,.8),bp(N(.18),180,900)*np.sin(np.pi*T(.18)/.18)*R.uniform(.3,.8)) for _ in range(9)]+[(R.uniform(0,.9),creakc(.2,0,0,30)*.3) for _ in range(4)],1.3),1.,.4)
t=T(.35); S['cough']=room(mix([(0,bp(N(.16),350,2600)*np.exp(-T(.16)*16)*1.2),(.24,bp(N(.14),350,2400)*np.exp(-T(.14)*18)*.8)],.5),1.1,.45)
# 影片、相機、紙、衛生紙、字卡
t=T(1.6); s_=hp(N(1.6),800)*.5*(.7+.3*np.sign(np.sin(2*np.pi*59*t))); s_[:3000]=s_[:3000]*np.linspace(0,1,3000)+s_[-3000:]*np.linspace(1,0,3000); S['static']=s_[:-3000]
t=T(.5); S['tvon']=room(swp(t,60+30*np.exp(-t*9))*np.exp(-t*9)*1.2+swp(t,15000*np.ones(len(t)))*.02+modal([900,1700],[.01,.006],[.7,.4],.5),.4,.2)
S['shutter']=room(mix([(0,bp(N(.03),1500,8000)*np.exp(-T(.03)*160)),(.06,modal([700,1500],[.012,.008],[1,.6],.06)),(.11,bp(N(.05),900,6000)*np.exp(-T(.05)*90)*.8)],.25),.6,.3)
t=T(.9); S['flash']=swp(t,3000+7000*t/.9)*np.exp(-t*4)*.10
t=T(.32); S['tissue']=bp(N(.32),900,7000)*np.sin(np.pi*t/.32)**1.4*(.6+.4*np.sin(2*np.pi*38*t))*.9
S['card']=room(mix([(0,modal([480,1100,2300],[.012,.009,.005],[1,.7,.5],.05)),(.045,bp(N(.05),900,5000)*np.exp(-T(.05)*80)*.5)],.2),.4,.2)
t=T(1.); w=(np.sin(2*np.pi*18*t)>.93).astype(float); pj=fftconvolve(w*(.7+.3*R.random(len(t))),bp(N(.012),700,4200)*np.exp(-T(.012)*300))[:len(t)]; S['proj']=(pj*.5+lp(N(1.),240)*.12)
t=T(.8); S['pen']=hp(bp(N(.8),1800,7000),1500)*np.abs(np.sin(2*np.pi*(5+3*t)*t))**1.5*.5
S['paper']=bp(N(.35),700,6000)*np.sin(np.pi*T(.35)/.35)**2*(.5+.5*R.random(int(SR*.35)))*.7
S['pick']=room(mix([(0,modal([660,1320],[.04,.02],[1,.4],.12)),(.07,modal([990,1980],[.06,.03],[1,.4],.18))],.3),.4,.2)
# 顏色湧出
t=T(3.2); ch=sum(np.sin(2*np.pi*f*t)*np.exp(-np.maximum(0,t-i*.11)*1.7)*(t>i*.11) for i,f in enumerate((523,659,784,1047,1319,1568,2093,2637))); wh=bp(N(3.2),300,3800)*np.sin(np.pi*np.minimum(1,t/2.4))**1.5; S['wave']=room(ch*.20+wh*.35,1.8,.5)
S['msg']=mix([(0,modal([880,1760],[.09,.04],[1,.4],.25)),(.09,modal([1320,2640],[.12,.05],[1,.4],.3))],.42)*.7
S['pfcurtain']=bp(N(.5),200,1600)*np.sin(np.pi*T(.5)/.5)*.6
# 橡皮臉：笑氣在皮膚底下竄、口水噴到臉、憋氣、豬鼻子
t=T(.34); f=560+520*np.sin(np.pi*t/.34)**2+60*np.sin(t*170); S['squeak']=room((swp(t,f)*.7+.3*swp(t,f*2.02)+.18*bp(N(.34),700,2600))*np.minimum(1,t/.02)*np.minimum(1,(.34-t)/.08)*(.75+.25*np.sign(np.sin(2*np.pi*62*t)))*.8,.4,.15)
S['splat']=room(mix([(R.uniform(0,.07),(bub(R.uniform(260,420),R.uniform(700,1100),.05)*.8+bp(N(.05),1200,7000)*np.exp(-T(.05)*90)*.6)) for _ in range(5)],.2),.35,.18)
t=T(.42); S['puff']=bp(N(.42),260,1500)*(t/.42)**1.6*np.minimum(1,(.42-t)/.03)*1.1
t=T(.36); S['honk']=room(bp((np.mod(np.cumsum(96+26*np.sin(np.pi*t/.36))/SR,1)*2-1)+.5*N(.36),180,2400)*np.sin(np.pi*np.minimum(1,t/.36))**.6*1.1,.4,.2)
S['whoosh']=bp(N(.5),300,2600)*np.sin(np.pi*T(.5)/.5)**2*.8
S['bubble']=mix([(0,bub(380,900,.09)),(.07,bub(520,1200,.07)*.7)],.2)
S['bpop']=room(mix([(0,bub(900,300,.05)*1.),(.0,bp(N(.05),1500,8000)*np.exp(-T(.05)*110)*.6)],.12),.3,.15)
S['foot']=room(lp(N(.1),420)*np.exp(-T(.1)*45)*1.4+modal([900],[.008],[.25],.1),.8,.3)
mk=np.zeros(int(.1*SR)); tt=np.arange(int(.003*SR))/SR; mk[int(.05*SR):int(.05*SR)+len(tt)]=.95*np.sin(2*np.pi*900*tt+.8)
out=[mk];idx={};pos=len(mk)
for k,x in S.items():
    x=np.asarray(x,float); pk=np.abs(x).max(); g=dict(heart=.8,proj=.35,murmur=.5,hiss=.35,breath=.4,static=.4,tick=.5,tock=.5,roll=.6,good=.45,perfect=.5,twitch=.4,spring=.45,stretch=.42,wobble=.42).get(k,.75); x=x/pk*g; out.append(x); idx[k]=[round(pos/SR,4),round(len(x)/SR,4)]; pos+=len(x); z=int(.06*SR); out.append(np.zeros(z)); pos+=z
y=np.concatenate(out).astype(np.float32); sf.write('/tmp/s.wav',y,SR); subprocess.run('ffmpeg -y -loglevel error -i /tmp/s.wav -ac 1 -b:a 96k ../build/sfx.mp3',shell=True); json.dump(idx,open('../build/sfx.json','w')); print(len(S),'音效',round(pos/SR,1),'秒')
