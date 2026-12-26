# 樹：大王椰子、榕樹、矮樹叢；天空圖；招牌字
import sys; sys.path.insert(0,'/home/claude/game/tools/l2')
from kit2 import *
rng=np.random.default_rng(9)
def palm(K,x,z,h,s=1.):
    a0=rng.uniform(0,6); P=[(x+.10*np.sin(t*3+a0)*t,h*t,z+.08*np.cos(t*3+a0)*t) for t in np.linspace(0,1,9)]; K.add(bodies.tube(P,np.interp(np.linspace(0,1,9),[0,.12,.45,.85,1],[.27,.20,.25,.17,.15])*s,9),(.50,.47,.40),1); K.add(bodies.tube([(P[-1][0],h,P[-1][2]),(P[-1][0],h+.55,P[-1][2]),(P[-1][0],h+1.15,P[-1][2])],[.16*s,.17*s,.07*s],9),(.20,.32,.09),1)
    top=np.array([P[-1][0],h+1.05,P[-1][2]])
    for i in range(14):
        a=i*2.4+a0; up=np.interp(i,[0,13],[1.05,-.05]); d=np.array([np.cos(a),0,np.sin(a)]); L=2.7*s*rng.uniform(.9,1.1); pts=[]; n=8
        for t in np.linspace(0,1,n): pts.append(top+d*L*(np.sin(t*1.45)/1.0*.92)+np.array([0,L*(up*t*.62-1.02*t*t*(.55+.45*(1-up))),0]))
        pts=np.array(pts); sd=np.cross(d,[0,1.,0]); w=np.interp(np.linspace(0,1,n),[0,.12,.5,.85,1],[.05,.30,.40,.25,.03])*s; V=[];F=[]
        for j in range(n): V+=[pts[j]-sd*w[j]-np.array([0,w[j]*.75,0]),pts[j],pts[j]+sd*w[j]-np.array([0,w[j]*.75,0])]
        for j in range(n-1):
            for q in(0,1): b=j*3+q; F+=[(b,b+1,b+4),(b,b+4,b+3)]
        c=np.array([.12,.235,.045])*rng.uniform(.8,1.2); K.add((np.array(V),np.array(F)),c,1)
def blob(K,c,r,n=9,col=(.085,.17,.04)):   # 一團一團的樹冠
    v,f=bodies.ball((0,0,0),1.,9,14); k=1+.22*np.sin(v[:,0]*5+c[0])*np.sin(v[:,1]*6+c[2])+.13*np.sin(v[:,2]*9+c[1]); v=v*k[:,None]*np.array(r)+np.array(c); K.add((v,f),np.array(col)*rng.uniform(.8,1.25),1)
def banyan(K,x,z,s):
    K.add(bodies.tube([(x,0,z),(x+.1,1.3*s,z),(x-.1,2.4*s,z+.1)],[.34*s,.24*s,.30*s],8),(.24,.18,.12),1)
    for i in range(9): a=i*2.4; r=1.5*s*np.sqrt(i/9); blob(K,(x+r*np.cos(a),3.0*s+.75*s*rng.uniform(-.4,1),z+r*np.sin(a)),(1.15*s,.82*s,1.15*s))
K=Kit2()
for x,z,h in((-12.4,-6.6,6.4),(12.2,-6.9,6.9),(-14.5,2.2,7.2),(14.8,1.0,6.6),(-14.2,9.8,6.8),(14.4,10.2,7.3),(-8.4,18.6,6.6),(8.6,18.4,7.0),(-15.6,-13,7.4),(17.4,-12,7.1)): palm(K,x,z,h,1.12)
for x,z,s in((-18.5,16.6,1.35),(-24,8,1.5),(18.8,16.9,1.4),(23,6,1.45),(-3.2,24.4,1.0),(-12.6,17.6,.95),(12.9,17.4,.95),(-20,-4,1.3),(20.5,-5,1.35)): banyan(K,x,z,s)
for s in(-1,1):
    for i in range(12): blob(K,(s*(3.75+i*.84),.52,-9.75+rng.uniform(-.06,.06)),(.42,.29,.33),col=(.10,.20,.045))
v,f,c,m=K.out(); np.savez(B2+'flora_raw.npz',v=v,f=f); dump2(B2+'flora.json',v,f,c,m,None,k=24,far=1.2,bias=.02)
# ── 天空（等距圓柱，上半球＋一點點地平線以下）
def fbm(h,w,seed,o=6,b=4):
    r=np.random.default_rng(seed); s=np.zeros((h,w),np.float32); a=1.
    for i in range(o): n=b*2**i; g=r.random((max(2,n//2)+1,n)).astype(np.float32); g=np.c_[g,g[:,:1]]; s+=a*cv2.resize(g,(w+w//n,h),interpolation=cv2.INTER_CUBIC)[:,:w]; a*=.52
    s-=s.min(); return s/s.max()
W,H=2048,768; el=np.linspace(68,-9,H)[:,None]; t=np.clip(el/60,0,1); sky=np.stack([np.interp(t,[0,.12,.45,1],a) for a in((.80,.56,.27,.12),(.90,.76,.50,.31),(.97,.95,.88,.70))],2)*np.ones((1,W,1))
n=fbm(H,W,4,7,5); n2=fbm(H,W,9,7,9); dens=np.clip((n*.72+n2*.38-.60-.10*np.clip((el-30)/30,0,1)-.30*np.clip((6-el)/6,0,1))*4.2,0,1); gb=lambda q:cv2.GaussianBlur(dens,(0,0),q); lit=np.clip(1.02-.42*np.roll(gb(10),26,0)+.35*(gb(2)-np.roll(gb(4),8,0)),.70,1.08); cl=np.stack([lit*1.0,lit*.985+.01,lit*.95+.05],2); a=(dens**.8)[...,None]; sky=sky*(1-a)+np.clip(cl,0,1)*a
az=np.linspace(0,1,W,endpoint=False)
def ridge(seed,b,am): r=fbm(4,W,seed,6,b)[1]; r=r*(1-np.clip((az-.94)/.06,0,1))+np.roll(r,W//2)*0+r[0]*np.clip((az-.94)/.06,0,1); return r*am
for seed,b,am,base,col in((3,5,9.5,1.2,(.50,.66,.80)),(5,9,6.0,.4,(.34,.50,.52)),(8,40,2.6,.3,(.13,.24,.11))):
    y=base+ridge(seed,b,am); m=np.clip((y[None]-el)*7,0,1)[...,None]; sky=sky*(1-m)+np.array(col)*(1+.10*(fbm(H,W,seed+20,6,60)[...,None]-.5)*(4 if b>30 else 1))*m
g=np.clip(-el/1.0,0,1)[...,None]; sky=sky*(1-g)+np.array([.28,.33,.18])*g
cv2.imwrite(B2+'sky.jpg',(np.clip(sky[...,::-1],0,1)*255).astype(np.uint8),[1,86]); print('sky',os.path.getsize(B2+'sky.jpg')//1024)
# ── 招牌
from PIL import Image,ImageDraw,ImageFont
S='/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'; S=S if os.path.exists(S) else S.replace('Black','Bold'); HB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; HB=HB if os.path.exists(HB) else HB.replace('Black','Bold'); Fo=lambda p,s:ImageFont.truetype(p,s,index=3)
im=Image.new('RGB',(1024,1024),(238,234,222)); d=ImageDraw.Draw(im)
def sp(x0,x1,y,t,f,c): 
    n=len(t); 
    for i,ch in enumerate(t): d.text((x0+(x1-x0)*(i+.5)/n,y),ch,font=f,fill=c,anchor='mm')
for i in range(-3,9): d.polygon([(258+i*64,780),(258+i*64+32,780),(258+i*64+32+130,910),(258+i*64+130,910)],fill=(196,30,24))
for i,t in enumerate(('合理的要求是訓練','無理的要求是磨練')): d.rectangle((0,i*130,1023,i*130+127),fill=(236,232,218)); sp(20,1004,i*130+62,t,Fo(S,112),(176,26,18))
d.rectangle((0,262,511,389),fill=(18,58,40)); sp(60,452,324,'第三連',Fo(S,100),(244,228,170))
d.rectangle((514,262,1023,389),fill=(238,234,222)); sp(550,990,324,'整肅儀容',Fo(S,96),(186,24,18))
d.rectangle((0,392,255,1023),fill=(236,232,218)); 
for i,ch in enumerate('忠誠營區'): d.text((128,480+i*150),ch,font=Fo(S,132),fill=(20,24,30),anchor='mm')
d.rectangle((258,392,639,647),fill=(96,80,44)); d.rectangle((268,402,629,637),outline=(40,32,16),width=6); sp(280,618,480,'學長',Fo(HB,120),(238,226,190)); sp(300,598,590,'專用座位',Fo(HB,52),(238,226,190))
d.rectangle((642,392,1023,519),fill=(238,234,222)); sp(690,980,454,'衛兵',Fo(S,104),(186,24,18))
d.rectangle((642,522,1023,777),fill=(176,22,20)); d.rectangle((654,534,1011,765),outline=(244,206,80),width=8); sp(680,986,648,'三連',Fo(S,150),(250,214,90))
d.rectangle((640,780,642,1023),fill=(236,232,218)); d.rectangle((900,780,1023,1023),fill=(238,234,222)); d.rectangle((642,912,900,1023),fill=(238,234,222)); d.rectangle((258,912,640,1023),fill=(150,164,176))
im.save(B2+'sign2.jpg',quality=88)
