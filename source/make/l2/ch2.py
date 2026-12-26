import sys; sys.path.insert(0,'/home/claude/game/tools/l2')
from kit2 import *; from mk_cast import face,both,big,push
HC=(.030,.025,.022)
def buzz(ch,hc,n=1500,ln=.62,seed=3,hl=None,rad=.115):   # 平頭：一根一根很短、直直站著
    rng=np.random.default_rng(seed); P=ch.P[:11248]; gn=N[:11248]; F=tri(0,9409); m=scalp_mask(gn,.05,.1)>.5; fs=F[m[F].all(1)]
    if hl is not None: c=gn[fs].mean(1); fs=fs[hl(c)]
    a=np.linalg.norm(np.cross(P[fs[:,1]]-P[fs[:,0]],P[fs[:,2]]-P[fs[:,0]]),axis=1); pr=a/a.sum(); k=rng.choice(len(fs),n,p=pr); r=rng.random((n,2)); r=np.where(r.sum(1,keepdims=True)>1,1-r,r); out=[]
    for t,(u,v) in zip(fs[k],r):
        q=P[t[0]]*(1-u-v)+P[t[1]]*u+P[t[2]]*v; nn=ch.n[t].mean(0); nn/=np.linalg.norm(nn); g=gn[t].mean(0); d=nn*1.0+np.array([0,-.25 if g[1]<7 else .15,.30 if g[1]>8 else -.1])+rng.normal(size=3)*.16; d/=np.linalg.norm(d); l=ln*rng.uniform(.75,1.2)*(1 if g[1]>7.5 else .62); s=np.cross(d,rng.normal(size=3)); s/=np.linalg.norm(s); w=np.cross(d,s)
        b=q-nn*.10; R=rad; V=[b+R*(np.cos(x)*s+np.sin(x)*w) for x in (0,2.094,4.189)]+[b+d*l]; out.append((np.array(V),np.array([(0,1,3),(1,2,3),(2,0,3)])))
    v,f=merge(out); v,f=v,(f if sdf.vol(v,f)>0 else f[:,::-1]); ch.add(v,f,np.array(hc)*1.25,1); return n
def cut_low(v): return v
def save2(ch,V,A,Bb,K,far=8,q=88):
    cv2.imwrite(B2+ch.name+'_a.jpg',A[...,::-1],[1,q]); cv2.imwrite(B2+ch.name+'_b.jpg',Bb[...,::-1],[1,88]); v,f,c,m=K.out(); dump2(B2+'suit_'+ch.name+'.json',v,f,c,m,ch.P[ALLT],k=32)
def me():
    def warp(p):
        p=p.copy()
        for s in(-1,1):
            p+=fall(p,(s*5.0,-2.2,7.5),(5,5.2,7))[:,None]*np.array([s*.75,0,.25]); c=np.array([s*3.12,3.6,8.0]); w=fall(p,c,(3.6,3.4,5))[:,None]; p=p+(p-c)*w*np.array([.17,.24,.10]); e=np.array([s*7.2,2,.8]); w=fall(p,e+np.array([s*1.6,0,0]),(3.2,6,5))[:,None]; p=p+w*np.array([s*.55,0,.15])+(p-e)*w*.16
        c=np.array([0,-.2,11.6]); w=fall(p,c,(3.0,3.4,3.6))[:,None]; p=p+(p-c)*w*np.array([.26,.14,.18]); c=np.array([0,-3.4,9]); w=fall(p,c,(5.2,3.2,5))[:,None]; return p+(p-c)*w*np.array([.20,.06,.0])
    ch=Char('me2',coef(4,1.15)+ASIA*.25,warp,1.12,(.76,.515,.385)); brows(ch,HC,1.05,30,1.35); lashes(ch,(.02,.016,.014),.40,15); buzz(ch,HC,3000,.60,5)
    K,_=fatigue(1.,0,0,7000,.62); v,f,c,m=K.out(); V,T=export(ch,B2+'me2.json',1.,.34,56,extraT=v[f],front=False)
    A,Bb=paint(ch,1024,age=.0,stub=.14,hairc=HC,hoff=.0,brow=HC,blush=.95,mole=[(2.9,-1.1,.16)],lip=(.58,.31,.27),lipk=.85); save2(ch,V,A,Bb,K)
def li():   # 連長：方下巴、濃眉、頭頂全光
    c=coef(17,1.25)+ASIA*.35; ch=Char('li',c,face((.02,.04,.05),(.30,.16,.22),(.20,.04,0),.12,.15,1.25,(0,-.1,.2),.05),1.15,(.68,.455,.33)); hc=(.030,.026,.024); brows(ch,hc,1.9,36,1.55,.45,.05,4); lashes(ch,(.02,.016,.014),.24,11)
    hl=lambda c:(c[:,1]<6.9)|((c[:,2]<-6.8)&(c[:,1]<7.8)); buzz(ch,hc,700,.42,6,hl)
    K,_=fatigue(1.12,2.6,0,5200,.7,rank=3); v,f,c_,m=K.out(); V=export(ch,B2+'li.json',.36,.45,36,extraT=v[f],tk=1.1); A,Bb=paint(ch,768,age=.62,stub=.20,hairc=hc,hoff=.1,brow=hc,blush=.8,lip=(.50,.29,.25),lipk=.8,bald=lambda P:1-np.clip((P[:,1]-6.3)/1.2,0,1)*np.clip((P[:,2]+7.4)/1.6,0,1),mole=None,spots=2); save2(ch,V,A,Bb,K); wig(ch)
def wig(ch):  # 假髮：旁分、又厚又亮
    w=Char('wig',np.zeros(100)); w.P=ch.P.copy(); w.M=ch.M; w.n=ch.n; w.tree=ch.tree; w.extra=[]; hc=(.050,.026,.014); C0=np.array([0,4.5,-1.]); Pd=ch.P[:9409]-C0; Rr=np.linalg.norm(Pd,axis=1); T=cKDTree(Pd/Rr[:,None])
    def sur(d): d=d/np.linalg.norm(d); k=T.query(d,4)[1]; return C0+d*Rr[k].mean()
    nA,nB=64,11; G=[]
    for i in range(nA):
        az=2*np.pi*i/nA; hz=float(hairline(np.degrees((az+np.pi)%(2*np.pi)-np.pi)))+.15; lo,hi=.2,2.75
        for _ in range(24): md=(lo+hi)/2; y=sur(np.array([np.sin(md)*np.sin(az),np.cos(md),np.sin(md)*np.cos(az)]))[1]; lo,hi=(md,hi) if y>hz else (lo,md)
        G.append([sur(np.array([np.sin(t)*np.sin(az),np.cos(t),np.sin(t)*np.cos(az)]))+(np.array([np.sin(t)*np.sin(az),np.cos(t),np.sin(t)*np.cos(az)]))*.34 for t in np.linspace(.02,lo,nB)])
    G=np.array(G); v0=G.reshape(-1,3); f0=[]
    for i in range(nA):
        for j in range(nB-1): p,q=i*nB+j,((i+1)%nA)*nB+j; f0+=[(p,p+1,q),(q,p+1,q+1)]
    f0=np.array(f0); print('殼',len(v0))
    def st(p,az,r):
        x,y,z=p; px=-3.1
        if y>7.0 or (z<1 and y>4.5):
            side=1 if x>px else -1; fr=np.clip((z-3)/5,0,1); return 7.6+r.uniform(-.4,.5),np.array([side*(1.15 if side>0 else .55),.30*fr+.02,-.50+.85*fr*(1 if side>0 else .4)]),.20,1.2
        if y<2.4: return 2.2,np.array([np.sign(x)*.04,-.9,-.35]),.08,.9
        return 3.9+r.uniform(-.3,.4),np.array([np.sign(x)*.05,-.85,-.50]),.10,1.
    hair(w,hc,st,430,11,.60,8,5,.55,.035); e=w.extra[-1]; v=np.concatenate([v0,e['v']+ch.n[ch.tree.query(e['v'])[1]]*.34]); f=np.concatenate([f0,e['f']+len(v0)]); c=np.tile(np.array(hc),(len(v),1)); c[:len(v0)]*=.45; c*=1+.35*np.sin(v[:,0:1]*3.1+v[:,2:3]*1.7); dump2(B2+'wig.json',v,f,c,np.full(len(v),1),ch.P[ALLT],k=40,far=5)
def ba():   # 班長：瘦、尖、眉毛很兇
    c=coef(12,1.25)+ASIA*.45; ch=Char('ba',c,face((-.03,-.04,.05),(.16,.14,.24),(.10,.03,0),.10,-.55,.45,(0,-.2,.35),.10),1.15,(.64,.42,.29)); brows(ch,HC,1.45,34,1.5,.1,-.12,4); lashes(ch,(.02,.016,.014),.26,11); buzz(ch,HC,1100,.50,6)
    K,_=fatigue(.98,0,0,5200,.7,sash=True); v,f,c_,m=K.out(); V=export(ch,B2+'ba.json',.36,.45,36,extraT=v[f],tk=1.1); A,Bb=paint(ch,768,age=.22,stub=.10,hairc=HC,brow=HC,blush=.8,lip=(.50,.29,.25),lipk=.75); save2(ch,V,A,Bb,K)
def lin():  # 黑輪：圓臉、招風耳、小眼睛
    c=coef(118,.9)+ASIA*.5; ch=Char('lin',c,face((-.02,.02,.0),(.24,.02,.10),(.22,.10,0),.42,1.55,.75,(0,.1,.1)),1.2,(.62,.41,.28)); brows(ch,HC,1.0,24,1.1,0,.35,5); lashes(ch,(.02,.016,.014),.22,10); buzz(ch,HC,1100,.55,7)
    K,_=fatigue(1.10,3.4,0,5200,.7); v,f,c_,m=K.out(); V=export(ch,B2+'lin.json',.40,.5,36,extraT=v[f],tk=1.1); A,Bb=paint(ch,768,age=.0,stub=.04,hairc=HC,brow=HC,blush=1.1,lip=(.54,.30,.26),lipk=.8,mole=[(-3.0,-4.2,.14)]); save2(ch,V,A,Bb,K)
SOL=dict(s1=(104,1.2,((.05,.03,0),(.2,.1,.1),(.1,0,0),.05,.3,.9),1.08,1.5,(.60,.40,.28)),s2=(8,1.1,((.18,.20,.1),(.05,.05,.1),(0,.02,0),.35,-.5,-.1,(0,0,.1),.10),.90,-.5,(.72,.49,.37)),s3=(114,1.2,((-.02,-.02,0),(.35,.2,.2),(.25,.08,0),.15,.5,1.0),1.05,1.,(.55,.36,.25)),s4=(19,1.1,((.12,.10,.05),(.1,.08,.15),(.15,.04,0),.22,.0,.1),.96,0,(.70,.48,.36)))
def sol(k):
    s,a,fa,w,b,tn=SOL[k]; ch=Char(k,coef(s,a)+ASIA*.4,face(*fa),1.12,tn); brows(ch,HC,1.1,24,1.2,0,.05,s); lashes(ch,(.02,.016,.014),.24,10); buzz(ch,HC,700,.55,s)
    K,_=fatigue(w,b,0,3400,.8); v,f,c_,m=K.out(); V=export(ch,B2+k+'.json',.20,.42,24,extraT=v[f],tk=1.); A,Bb=paint(ch,512,hairc=HC,brow=HC,blush=.9,stub=.05); save2(ch,V,A,Bb,K)
ALL2=dict(me=me,li=li,ba=ba,lin=lin,**{k:(lambda k=k:sol(k)) for k in SOL})
if __name__=='__main__':
    for k in (sys.argv[1:] or ALL2): ALL2[k]()
