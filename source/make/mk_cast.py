import sys; sys.path.insert(0,'/home/claude/game/tools')
from chars import *; import bodies,cv2
from mk_me import dump
B='/home/claude/game/build/'
def big(p,c,r,s): c=np.array(c,float); w=fall(p,c,r)[:,None]; return p+(p-c)*w*np.array(s,float)
def push(p,c,r,d): return p+fall(p,c,r)[:,None]*np.array(d,float)
def both(p,f):
    for s in(-1,1): p=f(p,s)
    return p
def face(eye=(.15,.2,.1),nose=(.2,.1,.15),mouth=(.15,.05,0),ear=.1,cheek=0.,jaw=0.,nosed=(0,0,0),long=0.,brain=0.):
    def w(p):
        p=p.copy(); p=both(p,lambda p,s:big(p,(s*3.12,3.6,8),(3.6,3.4,5),eye)); p=big(p,(0,-.2,11.6),(3.0,3.4,3.8),nose); p=push(p,(0,-.4,12.6),(2.0,2.4,3.),nosed); p=big(p,(0,-3.4,9),(5.2,3.2,5),mouth)
        p=both(p,lambda p,s:push(big(p,(s*7.4,2,.8),(3.4,6,5),(ear,ear,ear)),(s*8.6,2.4,.6),(2.6,5,4),(s*ear*2.4,0,0))); p=both(p,lambda p,s:push(p,(s*5.2,-2.4,6.5),(4.6,5,6.5),(s*cheek,-abs(cheek)*.25,cheek*.35))); p=both(p,lambda p,s:push(p,(s*5.6,-5.4,3.5),(4.5,4.5,6.5),(s*jaw,-jaw*.3,0)))
        if long: p[:,1]=np.where(p[:,1]<2.5,2.5+(p[:,1]-2.5)*(1+long*np.clip((p[:,1]+13)/6,0,1)),p[:,1])
        if brain: k=np.clip((p[:,1]-4)/6,0,1)[:,None]; p=p+(p-np.array([0,4,0]))*k*brain
        return p
    return w
def save(ch,V,A,B_,body,extra=None):
    q=88; cv2.imwrite(B+ch.name+'_a.jpg',A[...,::-1],[1,q]); cv2.imwrite(B+ch.name+'_b.jpg',B_[...,::-1],[1,88])
    v,f,c=body; dump(B+'suit_'+ch.name+'.json',v,f,c,ch.P[ALLT],k=32)
grey=lambda g:(g,g*.985,g*.96)
which=sys.argv[1:]
def bo():
    c=coef(114,1.35)+ASIA*.15; ch=Char('bo',c,face((.05,.02,.05),(.32,.12,.22),(.22,.05,0),.05,.9,1.3),1.15,(.70,.49,.37)); hc=(.032,.027,.025)
    brows(ch,hc,1.75,34,1.5,.35,.1,4); lashes(ch,(.02,.016,.014),.24,11)
    def st(p,az,r):
        if p[1]>8.6 and p[2]>-4.5: return None
        return (2.4+r.uniform(-.3,.4),np.array([np.sign(p[0])*.1,-1,-.35]),.15,1.)
    hair(ch,hc,st,330,6,.44,5,5,.5)
    # 條碼頭：從左邊蓋到右邊
    out=[];rng=np.random.default_rng(4)
    for i in range(15):
        z=7.6-i*.88; pts=[]
        for t in np.linspace(-1.05,1.05,11): a=t*1.12; g=np.array([8.2*np.sin(a),4.6+10.2*np.cos(a)-.05*z*z*.6,z+.5*np.sin(t*3+i)]); k=ch.tree.query(g)[1]; q=ch.P[k]; d=(g-q)@ch.n[k]; pts.append(g-ch.n[k]*(d-.26-.1*rng.uniform()))
        out.append(strand(pts,np.array([.16,.24,.27,.27,.27,.26,.25,.24,.21,.15,.04])*rng.uniform(.8,1.2),np.array([0,1,.1]),.6,5))
    v,f=merge(out); ch.add(v,f,hc,1)
    V=export(ch,B+'bo.json',.30,.45,32,tk=1.1); A,Bb=paint(ch,512,age=.62,stub=.20,hairc=hc,brow=hc,blush=.7,lip=(.50,.29,.25),lipk=.8,bald=lambda P:1-.92*np.clip((P[:,1]-7.6)/1.6,0,1)*np.clip((P[:,2]+5.5)/2,0,1),spots=4); save(ch,V,A,Bb,bodies.suit(1.10,4.5,0,sleeve=False).out())
def mc():
    c=coef(105,1.35)+ASIA*.45; ch=Char('mc',c,face((.02,.12,.05),(.10,.16,.12),(.05,.02,0),.12,-.35,0,(0,-.35,.2),.10),1.1,(.76,.56,.44)); hc=(.026,.022,.021)
    brows(ch,hc,.85,26,1.3,0,.25,5); lashes(ch,(.02,.016,.014),.26,11)
    def st(p,az,r):
        x,y,z=p
        if y>7.4 or (z<0 and y>5): return 5.6+r.uniform(-.4,.4),np.array([.50 if x>-2.6 else -.75,.12,-1.0]),.20,1.15
        return 2.3+r.uniform(-.3,.3),np.array([np.sign(x)*.05,-.9,-.6]),.12,.72
    hair(ch,hc,st,240,7,.60,7,5,.42,.05)
    out=[];rts=[];rng=np.random.default_rng(8)
    for i in range(26):   # 八字鬍
        u=(i%13)/12; s=-1 if i<13 else 1; q=surf_ch(ch,s*(.35+u*2.0),-1.95-u*.35); n=ch.n[ch.tree.query(q)[1]]; d=np.array([s*(.75+.3*u),-.75+.25*u,.1]); d/=np.linalg.norm(d); l=.95-.25*u; pts=[q+n*.05,q+d*l*.5+n*.17,q+d*l+n*.10]; out.append(strand(pts,[.10,.12,.02],n,.6,5)); rts.append(np.repeat(q[None],15,0))
    v,f=merge(out); ch.add(v,f,hc,1,np.concatenate(rts))
    V=export(ch,B+'mc.json',.30,.45,32,tk=1.1); A,Bb=paint(ch,512,age=.45,stub=.06,hairc=hc,hoff=.1,brow=hc,blush=.35,lip=(.52,.32,.28),lipk=.75,wr=dict(bag=1.5)); K=bodies.suit(.98,.5,.4,sleeve=False); K.add(bodies.ball((9.2,-27.5,8.6),(1.5,1.5,.7),8,12),(.82,.82,.82)); K.add(bodies.tube([(9.0,-28.5,8.9),(8.4,-32,9.2),(8.2,-34,9.3)],[.55,.7,.75],6,.2),(.82,.82,.82)); K.add(bodies.tube([(9.4,-28.5,8.9),(10.2,-32,9.0),(10.6,-34,9.0)],[.55,.7,.75],6,.2),(.82,.82,.82)); save(ch,V,A,Bb,K.out())
def surf_ch(ch,x,y):
    k=np.argmin((ch.P[:9409,0]-x)**2+(ch.P[:9409,1]-y)**2-np.maximum(ch.P[:9409,2]-3,0)*.02); return ch.P[k].astype(float)
def curls(ch,col,cond,n,r0,seed=1,jit=.35,lift=.55):
    rng=np.random.default_rng(seed); gn=N[:11248]; idx=[i for i in rng.permutation(len(gn)) if cond(gn[i],np.degrees(np.arctan2(gn[i][0],gn[i][2]-1.)))]; ch_=[]
    for i in idx:
        if len(ch_)>=n: break
        if all(np.linalg.norm(ch.P[i]-ch.P[j])>r0*1.05 for j in ch_): ch_.append(i)
    out=[]
    for i in ch_:   # 小螺旋
        p=ch.P[i]+ch.n[i]*r0*lift; nn=ch.n[i]; t=np.cross(nn,rng.normal(size=3)); t/=np.linalg.norm(t); b=np.cross(nn,t); r=r0*rng.uniform(.85,1.15); th=np.linspace(0,2*np.pi*1.25,11)+rng.uniform(0,6); rr=r*np.linspace(.78,.30,11)
        out.append(strand(p+np.cos(th)[:,None]*t*rr[:,None]+np.sin(th)[:,None]*b*rr[:,None]+nn*np.linspace(0,r*.75,11)[:,None],r*np.interp(np.linspace(0,1,11),[0,.15,.8,1],[.30,.42,.40,.12]),nn,.9,5))
    v,f=merge(out); ch.add(v,f,col,1); return len(ch_)
def gu():
    c=coef(118,1.2)+ASIA*.1; ch=Char('gu',c,face((.22,.26,.12),(.12,.05,.05),(.10,.10,0),0,1.15,.6),1.15,(.84,.63,.51)); hc=(.040,.027,.022)
    brows(ch,(.05,.035,.03),.5,22,1.0,0,.45,6); lashes(ch,(.015,.012,.012),.62,17)
    hair(ch,hc,lambda p,az,r:(2.2,np.array([0,-1,-.2]),.1,.8),90,3,.5,5,5,.5)
    print('curls',curls(ch,hc,lambda g,az:g[1]>hairline(az)-(.6 if abs(az)<70 else 3.4 if g[2]<3 else 0) and not(abs(g[0])>7.6 and g[1]<5.2 and g[2]>-1.5),165,1.75))
    V=export(ch,B+'gu.json',.30,.45,32,tk=1.1); A,Bb=paint(ch,512,age=.30,hairc=hc,brow=hc,blush=1.0,lip=(.44,.13,.14),lipk=.95,lid=.75,mole=[(-2.7,-1.6,.15)]); save(ch,V,A,Bb,dress((.030,.030,.036),pearl=True).out())
def dress(col,pearl=False,w=.92,round_=True,h=.75,extra=None,arms=False):
    K=bodies.Kit(); T=lambda p:bodies.torso(p,w,1.0,.6)
    def d(p):
        x,y,z=p; q=T(p)-.7; arm=np.minimum(bodies.cap(p,(-15*w,-21.5,-3),(-18.4*w,-44,-3.2),4.3,3.6),bodies.cap(p,(15*w,-21.5,-3),(18.4*w,-44,-3.2),4.3,3.6)); q=bodies.su(q,arm,1.6) if arms else q; q=bodies.su(q,bodies.ell(p,(0,-31,4),(11.5,6.5,7.5)),4) if pearl or extra=='f' else q; q=q+.10*np.sin(y*.7+np.abs(x)*.4); q=np.maximum(q,-(y+56)); return bodies.ss(q,bodies.cap(p,(0,-15.2,-1.0),(0,-4,-1.4),6.7,6.5),.4)
    v,f=bodies.mesh(d,(-24,-56,-15),(24,-10,15),h,4600,.004); K.add((v,f),col); th=np.linspace(0,2*np.pi,45); ring=[(7.0*np.sin(t),np.interp(np.cos(t),[-1,1],[-11.6,-14.9]),-1.6+7.3*np.cos(t)) for t in th]; K.add(bodies.tube(ring,.95,10,.8),tuple(c*1.5 for c in col)); th=np.linspace(0,2*np.pi,49); sc=[[[ (6.25+.28*k)*np.sin(t),np.interp(np.cos(t),[-1,1],[-9.6,-12.6])-k*1.25,-1.8+(6.45+.28*k)*np.cos(t)] for k in range(4)] for t in th]; K.add(bodies.shell(np.array(sc),0,.3,True),tuple(c*1.35 for c in col))
    if pearl:
        for i in range(27): t=(i-13)*.165; x=7.0*np.sin(t); y=-15.2-4.4*np.cos(t)**2*np.clip(np.cos(t),0,1); z=bodies.front(T,np.array([x]),np.array([y]),1.3)[0]; K.add(bodies.ball((x,y,min(z,9.8)),.52,7,9),(.86,.84,.80))
    K.add(bodies.ball((-8.2,-25,bodies.front(T,np.array([-8.2]),np.array([-25.]),1.2)[0]),(1.3,1.3,.7),8,12),(.85,.85,.85)); return K
def tu():
    c=coef(110,1.25)+ASIA*.25; ch=Char('tu',c,face((-.02,.02,.0),(.48,.28,.38),(.05,.05,0),.30,.35,.2,(0,-.4,.4)),1.15,(.66,.47,.36)); hc=(.62,.61,.59)
    brows(ch,hc,1.5,28,1.8,.9,.1,7); lashes(ch,(.10,.09,.085),.20,9)
    hair(ch,hc,lambda p,az,r:None if (p[1]>7.4 and p[2]>-6.5) or p[2]>2.5 else (2.6+r.uniform(-.5,.8),np.array([np.sign(p[0])*.75,-.35,-.6]),.34,1.),190,8,.42,5,5,.5,.35)
    V=export(ch,B+'tu.json',.32,.5,32,tk=1.1); A,Bb=paint(ch,512,age=1.15,stub=.05,hairc=hc,hoff=.2,brow=(.55,.5,.46),browk=.2,blush=.9,lip=(.47,.29,.26),lipk=.55,spots=22,bald=lambda P:1-np.clip((P[:,1]-6.6)/1.4,0,1)*np.clip((P[:,2]+7.5)/2,0,1)); save(ch,V,A,Bb,bodies.suit(.96,2.2,-.6,None,(.16,.155,.145),(.52,.52,.50),sleeve=False).out())
def ma():
    c=coef(3,1.25)+ASIA*.35; ch=Char('ma',c,face((.04,.02,.0),(.10,.02,.05),(.08,.05,0),.15,.75,.2),1.1,(.76,.57,.46)); hc=(.58,.575,.56)
    brows(ch,(.32,.30,.28),.45,18,.9,0,.2,9); lashes(ch,(.06,.05,.045),.26,11)
    hair(ch,hc,lambda p,az,r:(6.4,np.array([-p[0]*.10,.06 if p[1]<9 else .25,-1.]),.13,1.),400,9,.60,7,5,.42,.03)
    rng=np.random.default_rng(3); out=[]
    for i in range(20): a=i/20*2*np.pi; pts=[np.array([0,6.2,-10.6])+np.array([np.sin(a)*r*2.5,np.cos(a)*r*2.5,-z]) for r,z in ((1.,.0),(1.12,1.0),(.95,2.1),(.45,2.8),(.05,2.9))]; out.append(strand(pts,[.55,.6,.55,.4,.12],np.array([np.sin(a),np.cos(a),0]),.6,5))
    v,f=merge(out); ch.add(v,f,hc,1); ch.add(*bodies.ball((-6.9,7.6,-3.2),(.8,1.0,1.0),7,10),(.92,.92,.92),1)
    for k in range(5): a=k*1.257; ch.add(*bodies.ball((-7.2,7.6+1.05*np.cos(a),-3.2+1.05*np.sin(a)),(.4,.62,.62),6,8),(.95,.95,.95),1)
    V=export(ch,B+'ma.json',.32,.45,32,tk=1.1); A,Bb=paint(ch,512,age=1.0,hairc=(.34,.335,.325),hoff=.15,brow=(.5,.45,.42),browk=.15,blush=.7,lip=(.54,.33,.30),lipk=.6,spots=12); save(ch,V,A,Bb,dress((.036,.036,.042),w=.84).out())
def kid():
    def w(p):
        p=face((.55,.72,.30),(-.18,-.22,-.22),(-.10,.02,0),.22,.62,.05,(0,.25,-.5),0,.06)(p); k=np.clip((3-p[:,1])/9,0,1)*np.clip((p[:,1]+12)/4,0,1); p[:,1]+=k*1.9; return p
    c=coef(109,.8)+ASIA*.45; ch=Char('kid',c,w,1.15,(.88,.67,.55)); hc=(.026,.021,.020)
    brows(ch,hc,.6,18,1.0,0,.1,3); lashes(ch,(.015,.012,.012),.50,15)
    def st(p,az,r):
        x,y,z=p
        if y<4.6 and z>-3: return None
        d=p-np.array([0,14,-1.]); d=d/np.linalg.norm(d); return (6.6 if y>8 else 4.2),d*1.2+np.array([0,-.35,.35 if z>0 else 0]),.24,1.1
    hair(ch,hc,st,230,2,.62,8,5,.45,.04)
    V=export(ch,B+'kid.json',.42,.45,32,tk=1.1,milk=True,teeth_col=(.92,.89,.82)); A,Bb=paint(ch,512,age=0,hairc=hc,hoff=.3,brow=hc,blush=1.5,lip=(.66,.33,.31),lipk=.85); K=bodies.Kit(); T=lambda p:bodies.torso(p,.72,-.6,1.4)
    def d(p):
        q=T(p)-.4; arm=np.minimum(bodies.cap(p,(-11.6,-21,-3),(-14,-42,-3.2),3.6,3.0),bodies.cap(p,(11.6,-21,-3),(14,-42,-3.2),3.6,3.0)); q=q+.1*np.sin(p[1]*.8+p[0]*.5); q=np.maximum(q,-(p[1]+50)); return bodies.ss(q,bodies.cap(p,(0,-14.4,-1.2),(0,-4,-1.4),6.5),.4)
    v,f=bodies.mesh(d,(-19,-50,-14),(19,-10,11),.7,4200,.004); K.add((v,f),(.82,.82,.82)); bodies.shirtcollar(K,(.86,.86,.86),0.,d)
    for s in(-1,1):
        y=np.linspace(-15.8,-49,16); X=np.linspace(s*6.6,s*4.6,16)[:,None]+np.linspace(-.8,.8,5)[None]; Y=np.repeat(y[:,None],5,1); K.add(bodies.shell(np.stack([X,Y,bodies.front(T,X,Y,.75)],2),0,.25),(.03,.03,.035)); K.add(bodies.ball((s*1.9,-15.6,7.2),(2.0,1.25,.8),8,12),(.03,.03,.035))
    K.add(bodies.ball((0,-15.6,7.6),(.75,.8,.8),7,10),(.05,.05,.055)); save(ch,V,A,Bb,K.out())
def go():
    c=coef(20,1.45)+ASIA*.45; ch=Char('go',c,face((.02,.06,.02),(.62,.34,.50),(.34,.10,.0),.42,.85,.4,(0,-.55,.7)),1.25,(.70,.49,.36)); hc=(.80,.80,.78)
    brows(ch,hc,1.9,34,2.1,1.0,.25,7); lashes(ch,(.16,.14,.13),.22,10)
    def st(p,az,r):
        x,y,z=p
        if y>7.2 and z>-5.5:
            return (3.6+r.uniform(-.8,1.4),np.array([r.uniform(-.7,.7),.6,-.4]),.80,.62) if r.random()<.10 else None
        if z>3.0: return None
        return (3.6+r.uniform(-.6,1.6),np.array([np.sign(x)*1.0,.25,-.45]),.46,1.05)
    hair(ch,hc,st,420,11,.56,7,5,.5,.35)
    V=export(ch,B+'go.json',.62,.6,40,tk=1.6,front=False,gold=(18219,18294),teeth_col=(.90,.86,.76)); A,Bb=paint(ch,768,age=1.0,stub=.07,hairc=hc,hoff=.2,brow=(.7,.66,.62),browk=.2,blush=1.7,lip=(.58,.31,.27),lipk=.7,spots=16,bald=lambda P:1-np.clip((P[:,1]-6.6)/1.4,0,1)*np.clip((P[:,2]+7.5)/2,0,1),mole=[(3.6,-5.3,.26)]); K=hawaii(); save(ch,V,A,Bb,K.out())
def hawaii():
    K=bodies.Kit(); T=lambda p:bodies.torso(p,1.02,3.2)
    def d(p):
        q=T(p)-.8+.12*np.sin(p[1]*.6+np.abs(p[0])*.4); q=np.maximum(q,-(p[1]+56)); V=np.maximum((np.abs(p[0])-np.interp(p[1],[-25,-14,-9],[0,5.6,8.2]))*.9,-p[2]); V=np.maximum(V,-(T(p)+.25)); q=np.maximum(q,-V); return bodies.ss(q,bodies.cap(p,(0,-14.4,-1.2),(0,-4,-1.4),6.9),.4)
    v,f=bodies.mesh(d,(-30,-56,-15),(30,-10,18),.42,16000,.0015)
    # 花布：扶桑花與葉子
    rng=np.random.default_rng(12); base=np.array([.02,.30,.42]); col=np.tile(base,(len(v),1)); pts=[]; q=v; 
    for i in range(120):
        k=rng.integers(len(v)); c=v[k]; 
        if any(np.linalg.norm(c-x)<6.6 for x in pts): continue
        pts.append(c); dd=q-c; ang=np.arctan2(dd[:,1],dd[:,0]+dd[:,2]*np.sign(c[0]+.01)*.7); r=np.linalg.norm(dd,axis=1); ph=rng.uniform(0,6); pet=3.1*(.72+.28*np.cos(5*ang+ph)); hue=[(.86,.10,.10),(.95,.50,.04),(.92,.86,.80),(.86,.16,.34)][len(pts)%4]
        lf=(r<5.0*np.abs(np.cos(1.5*ang+ph))**.5)&(r>=pet); col[lf]=(.05,.34,.10); m=r<pet; col[m]=np.array(hue)*(1-.25*(r[m]/3.1)[:,None]**2*0+0); m=r<.85; col[m]=(.98,.80,.12); m=(r<1.5)&(r>=.85); col[m]=np.array(hue)*.55
    K.add((v,f),col)
    for sg in(-1,1):
        yy=np.linspace(-25.6,-13.6,20); xx=sg*np.interp(yy,[-25.6,-25,-14],[0,.25,5.75]); zz=bodies.front(T,xx,yy,.95); K.add(bodies.tube(np.c_[xx,yy,zz],.75,8,.55),(.02,.30,.42))
    # 胸口皮膚＋開領
    y=np.linspace(-13.5,-26,12); u=np.linspace(-1,1,11); X=np.interp(y,[-26,-14.5,-13.5],[1.6,6.6,5.4])[:,None]*u[None]; Y=np.repeat(y[:,None],11,1); K.add(bodies.shell(np.stack([X,Y,np.maximum(bodies.front(T,X,Y,.05),1.)],2),0,.05),(.66,.46,.34)); bodies.shirtcollar(K,(.03,.36,.48),1.5,d,.34); return K
SUB=['mouthSmile','mouthFrown','cheekSquint','eyeBlink','browInnerUp','jawOpen','mouthUpperUp','mouthPress','eyeLookDown','eyeLookUp','cheekPuff','browOuterUp']
def filler(name,seed,amp,w,hairf,body,hc,paintk={},bk=(1.,20),skin=(.78,.57,.45),asia=.35):
    def run():
        ch=Char(name,coef(seed,amp)+ASIA*asia,w,1.1,skin); brows(ch,hc,bk[0],bk[1],1.1,0,.1,seed); hairf(ch,hc)
        V=export(ch,B+name+'.json',.15,.42,20,tk=1.,morphs=[MN.index(k) for k in SUB]); A,Bb=paint(ch,256,hairc=hc,brow=hc,**paintk); save(ch,V,A,Bb,body().out())
    return run
def shorth(ch,hc): hair(ch,hc,lambda p,az,r:(2.8+r.uniform(-.4,.4),np.array([np.sign(p[0])*.3,-.3,-.7 if p[2]<2 else .5]),.2,1.),130,3,.62,5,5,.5)
def longh(ch,hc): hair(ch,hc,lambda p,az,r:(13.5 if p[2]<5 else 9.5,np.array([p[0]*.16,-1.,-.12]),.06,1.15),170,4,.70,8,5,.42,.05)
def bunh(ch,hc):
    hair(ch,hc,lambda p,az,r:(5.6,np.array([-p[0]*.08,.1,-1.]),.10,1.),150,5,.62,6,5,.42,.04); ch.add(*bodies.ball((0,8.2,-9.6),(3.4,3.2,2.8),8,12),hc,1)
def baldh(ch,hc): hair(ch,hc,lambda p,az,r:None if (p[1]>7 and p[2]>-6) else (2.4,np.array([np.sign(p[0])*.2,-.8,-.5]),.18,.9),110,6,.5,5,5,.5)
dk=(.030,.025,.022); gy=(.22,.215,.21)
FL=dict(f1=filler('f1',119,1.1,face((.18,.22,.1),(-.05,-.05,-.05),(0,.05,0),0,.4),longh,lambda:dress((.032,.032,.038),w=.88),dk,dict(blush=.9,lip=(.55,.20,.20)),(.5,18),(.84,.64,.52)),
 f2=filler('f2',12,1.25,face((.02,0,0),(.2,.1,.1),(.1,.05,0),.1,1.3,.8),shorth,lambda:bodies.suit(1.12,4.8,0,sleeve=False),dk,dict(age=.4,stub=.12),(1.3,22),(.70,.50,.38),.2),
 f3=filler('f3',19,1.2,face((0,0,0),(.25,.15,.2),(.1,0,0),.2,.2,.2),baldh,lambda:bodies.suit(.98,1.5,0,None,(.05,.05,.056),(.6,.6,.6),sleeve=False),gy,dict(age=.9,spots=8,bald=lambda P:1-np.clip((P[:,1]-6.6)/1.4,0,1)*np.clip((P[:,2]+7.5)/2,0,1)),(1.2,20),(.68,.49,.38)),
 f4=filler('f4',17,1.0,face((.1,.12,.05),(.05,0,0),(.1,.05,0),.05,.9,.1),bunh,lambda:dress((.036,.036,.04),w=.9),dk,dict(age=.35,blush=.8,lip=(.48,.2,.19)),(.6,18),(.80,.60,.48)),
 f5=filler('f5',104,1.1,face((.08,.1,0),(.1,0,.05),(.1,.05,0),.25,-.2),shorth,lambda:bodies.suit(.94,0,0,sleeve=False),dk,dict(stub=.05),(.9,20),(.74,.54,.42),.7))
ALL=dict(bo=bo,mc=mc,gu=gu,tu=tu,ma=ma,kid=kid,go=go,**FL)
if __name__=='__main__':
    for k in (which or ALL): ALL[k]()
