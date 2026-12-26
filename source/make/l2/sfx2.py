# 第二關音效：全部自己合成；狗叫、鼓掌底噪取自已授權的 GeneralUser GS 音色庫
src=open('/home/claude/game/audio/sfx.py').read(); exec(src[:src.index('S={}')]); S={}
import sys,types; sys.modules['pyaudio']=types.ModuleType('pyaudio'); import tinysoundfont as tsf
def sf2(bank,prog,note,sec,v=110,hold=None):
    y=tsf.Synth(samplerate=SR); i=y.sfload('gu.sf2'); y.program_select(0,i,bank,prog); y.noteon(0,note,v); a=np.frombuffer(bytes(y.generate(int(SR*(hold or sec)))),np.float32).reshape(-1,2).mean(1); y.noteoff(0,note); b=np.frombuffer(bytes(y.generate(int(SR*(sec-(hold or sec))+1))),np.float32).reshape(-1,2).mean(1); return np.r_[a,b].astype(float)
def tr(x,th=.03): i=np.where(np.abs(x)>np.abs(x).max()*th)[0]; return x[max(0,i[0]-200):i[-1]+400]
def fade(x,a=.004,b=.03): x=x.copy(); n=int(a*SR); m=int(b*SR); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
# 狗
d=tr(sf2(1,123,60,1.2)); e=np.abs(d); 
one=d[:int(.34*SR)]; S['bark']=room(fade(one,.002,.05),.6,.22); D2=tr(sf2(1,123,57,1.2))[:int(.36*SR)]; S['bark2']=room(mix([(0,fade(D2,.002,.05)*1.0),(.30,fade(D2,.002,.05)*1.15)],.72),.6,.22)
# 蟬
t=T(4.0); c=np.zeros(len(t))
for f,a,r in((4300,1,71),(4710,.7,83),(5250,.5,97),(3900,.45,64)): c+=a*bp(N(4.0),f*.94,f*1.06)*(.5+.5*np.sin(2*np.pi*r*t+f))**2
c*=.72+.28*np.sin(2*np.pi*t/2.0); k=int(.25*SR); c[:k]=c[:k]*np.linspace(0,1,k)+c[-k:]*np.linspace(1,0,k); S['cicada']=c[:-k]
S['step']=room(lp(N(.10),700)*np.exp(-T(.10)*52)*1.3+bp(N(.10),1500,5000)*np.exp(-T(.10)*80)*.35,.35,.18)
S['heel']=room(modal([1250,2300,520],[.010,.006,.02],[1,.6,.8],.12)+bp(N(.12),900,5000)*np.exp(-T(.12)*130)*.7,.5,.28)
S['stomp']=room(mix([(R.uniform(0,.035),lp(N(.13),520)*np.exp(-T(.13)*36)*R.uniform(.6,1.2)+bp(N(.13),900,3600)*np.exp(-T(.13)*70)*.35) for _ in range(16)],.22),.7,.35)
t=T(.42); f=520+420*(t/.42)**1.4+40*np.sin(t*55); S['slip']=(swp(t,f)*.55+.25*swp(t,f*2.02)+bp(N(.42),1200,5000)*.16)*np.sin(np.pi*np.minimum(1,t/.42))**.6*(.65+.35*np.sin(t*150))
S['drip']=mix([(0,bub(700,1700,.06) if 'bub' in globals() else np.sin(2*np.pi*(700+9000*T(.06))*T(.06))*np.exp(-T(.06)*40))],.12) if False else (lambda t:swp(t,900+9000*t)*np.exp(-t*36))(T(.12))
t=T(1.5); S['shine']=room(sum(a*np.sin(2*np.pi*f*t)*np.exp(-np.maximum(0,t-o)*4.2)*(t>o) for f,a,o in((2093,.6,0),(2637,.5,.05),(3136,.5,.10),(4186,.45,.15),(5274,.25,.19))),1.0,.3)
t=T(2.0); w=np.zeros(len(t)); ph=np.cumsum(395+9*np.sin(2*np.pi*1.5*t)+3*np.sin(2*np.pi*6.5*t))/SR
for q in range(1,16): w+=np.sin(2*np.pi*q*ph)/q**.75*(1.4 if q in(2,3,5) else 1)
S['buzz']=w; t=T(.55); S['buzz1']=np.sign(np.sin(2*np.pi*np.cumsum(620-260*t/.55)/SR))*.3*np.sin(np.pi*t/.55)+swp(t,620-260*t/.55)*np.sin(np.pi*t/.55)
t=T(.46); S['blow']=bp(N(.46),350,2600)*np.minimum(1,t/.02)*np.exp(-t*7)*1.2+bp(N(.46),2500,8000)*np.minimum(1,t/.02)*np.exp(-t*12)*.4
S['bite']=(lambda t:swp(t,2100-5200*t)*np.exp(-t*24)+.5*swp(t,3300-6000*t)*np.exp(-t*30))(T(.18))
S['slap']=room(mix([(0,bp(N(.09),500,6000)*np.exp(-T(.09)*62)*1.5),(0,lp(N(.12),260)*np.exp(-T(.12)*32)*1.1)],.16),.8,.45)
t=T(2.4); S['gust']=bp(N(2.4),160,900)*np.sin(np.pi*np.minimum(1,t/2.4))**1.4*(1+.4*np.sin(t*7))+bp(N(2.4),900,3600)*np.sin(np.pi*t/2.4)**2.4*.35
def whis(s): t=T(s); f=2650+38*np.sign(np.sin(2*np.pi*31*t)); return (swp(t,f)*.8+.35*swp(t,f*1.5)+bp(N(s),2000,7000)*.18)*np.minimum(1,t/.012)*np.minimum(1,(s-t)/.03)*(.72+.28*np.sin(2*np.pi*31*t))
S['whis']=room(whis(.24),.6,.25)
S['chomp']=room(mix([(0,bp(N(.06),300,2600)*np.exp(-T(.06)*60)*1.2),(.02,modal([900,1700],[.01,.007],[.8,.5],.08))],.12),.3,.2)
def sq(f0,f1,s): t=T(s); f=f0+(f1-f0)*t/s+30*np.sin(t*90); return (swp(t,f)+.4*swp(t,f*2)+.2*swp(t,f*3))*np.sin(np.pi*t/s)**.5
S['squeak2']=room(sq(880,1240,.17),.5,.25)
t=T(1.6); S['clip']=(np.mod(np.cumsum(118+6*np.sin(t*9))/SR,1)*2-1)*.35*np.minimum(1,t/.06)*np.minimum(1,(1.6-t)/.08)+bp(N(1.6),2500,7000)*.16*np.minimum(1,t/.06)*np.minimum(1,(1.6-t)/.08)
S['swish']=bp(N(.28),700,5200)*np.sin(np.pi*T(.28)/.28)**2
S['capfly']=room(mix([(R.uniform(0,.28),bp(N(.3),500,2800)*np.sin(np.pi*T(.3)/.3)**2*R.uniform(.5,1)) for _ in range(9)],.75),.8,.3)
S['stamp']=room(mix([(0,lp(N(.12),300)*np.exp(-T(.12)*40)*1.6),(.0,modal([240,520],[.03,.02],[1,.5],.12))],.2),.3,.15)
S['pencil']=mix([(i*.085+R.uniform(0,.02),bp(N(.07),1800,6500)*np.sin(np.pi*T(.07)/.07)*R.uniform(.4,1)) for i in range(9)],.85)
t=T(1.1); f=np.where(t<.55,392*np.exp(-t*.12),330*np.exp(-(t-.55)*.3)); S['crow']=room((np.mod(np.cumsum(f)/SR,1)*2-1)*.5*(np.where(t<.42,np.sin(np.pi*np.clip(t/.42,0,1)),np.sin(np.pi*np.clip((t-.55)/.5,0,1))*(t>.55)))*(1+.5*np.sin(2*np.pi*55*t)),.8,.3)
mk=np.zeros(int(.1*SR)); tt=np.arange(int(.003*SR))/SR; mk[int(.05*SR):int(.05*SR)+len(tt)]=.95*np.sin(2*np.pi*900*tt+.8); out=[mk];idx={};pos=len(mk)
for k,x in S.items():
    x=np.asarray(x,float); g=dict(cicada=.30,buzz=.45,step=.5,shine=.42,clip=.4,slip=.42,whis=.55,gust=.7,drip=.4,squeak2=.45,pencil=.4,crow=.4).get(k,.75); x=x/np.abs(x).max()*g; out.append(x); idx[k]=[round(pos/SR,4),round(len(x)/SR,4)]; pos+=len(x); z=int(.06*SR); out.append(np.zeros(z)); pos+=z
y=np.concatenate(out).astype(np.float32); sf.write('/tmp/s2.wav',y,SR); subprocess.run('ffmpeg -y -loglevel error -i /tmp/s2.wav -ac 1 -b:a 96k ../build2/sfx2.mp3',shell=True); json.dump(idx,open('../build2/sfx2.json','w')); print(len(S),'音效',round(pos/SR,1),'秒',{k:v[1] for k,v in idx.items()})
