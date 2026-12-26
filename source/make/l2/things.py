import sys; sys.path.insert(0,'/home/claude/game/tools/l2')
from kit2 import *
BK=(.020,.018,.017); TAN=(.42,.22,.085); WH=(.72,.68,.60); PK=(.72,.22,.22)
def dogcol(v,base=BK): return np.tile(np.array(base,np.float32),(len(v),1))
def soft(c,m,col): m=np.clip(m,0,1)[:,None]; return c*(1-m)+np.array(col)*m
def dog():
    # 頭：原點在頭顱中心，臉朝 +z
    def head(p):
        x,y,z=p; ax=np.abs(x); q=(ax,y,z)
        d=ell(p,(0,.4,-.6),(6.0,5.5,6.6)); d=su(d,ell(q,(3.1,-1.6,2.2),(3.0,3.2,4.2)),2.); mz=su(cap(p,(0,-1.1,4.5),(0,-1.9,12.6),3.5,2.35),ell(p,(0,-1.8,12.2),(2.7,2.0,2.4)),1.2); d=su(d,mz,2.2); d=su(d,ell(q,(2.1,3.1,4.2),(1.7,1.2,1.7)),1.4)
        d=su(d,cap(p,(0,-3.0,-3.5),(0,-9.5,-6.5),5.6,6.4),2.5)
        e=[ax-4.1-.17*(y-3.5),y,z+1.6+.05*(y-3.5)]; t=np.clip((y-2.5)/9.5,0,1); ear=np.maximum(L(e[0]/(3.1*(1-t)**.75+.35),e[2]/(1.5*(1-t)+.45))-1,np.abs(y-6.6)-5.2)*.7; d=su(d,ear,1.1); hol=ell((e[0]-.05,e[1],e[2]-1.35),(0,6.6,0),(1.75,3.4,1.25)); d=ss(d,hol,.5)
        d=np.maximum(d,-(cap(p,(0,-4.5,2.5),(0,-4.9,16),3.4,3.0)+.0)); d=ss(d,sph(q,(2.55,1.55,5.0),1.32),.35)
        return np.maximum(d,-(y+10.5))
    v,f=mesh(head,(-10,-11.5,-14),(10,12.5,17),.34,7000,.0025); c=dogcol(v); x,y,z=v.T; ax=np.abs(x)
    c=soft(c,1.4-np.hypot(ax-2.2,(y-3.7)*1.2)/.95,TAN); c=soft(c,np.clip((z-5.5)/3,0,1)*np.clip((-1.0-y)/1.0+.3+.25*(ax-1.6),0,1),TAN); c=soft(c,np.clip((ax-3.4)/1.2,0,1)*np.clip((-1.6-y)/1.4,0,1)*np.clip((z+1)/2,0,1)*np.clip((y+6)/1.5,0,1),TAN)
    e0=ax-4.1-.17*(y-3.5); c=soft(c,(1.25-np.hypot(e0/1.5,(y-6.6)/3.1))*3*(z>-1.4),(.34,.16,.13)); K=Kit2(); K.add((v,f),c,3)
    K.add(mesh(lambda p:su(ell(p,(0,-.2,14.3),(1.55,1.15,1.1)),ell(p,(0,-1.1,14.2),(.6,.9,.7)),.5),(-2.4,-2.6,12.6),(2.4,1.6,16),.22,500,.006),(.012,.011,.012),6)
    for s in(-1,1): K.add(bodies.tube([(s*1.55,-3.0,11.6),(s*1.6,-4.2,11.8),(s*1.5,-5.0,11.7)],[.36,.26,.05],6),(.88,.85,.76),6)
    V,F,C,M=K.out(); dump2(B2+'dogH.json',V,F,C,M,None,k=36,far=6)
    # 下巴（樞紐在 0,-3.6,2.5）
    def jaw(p):
        x,y,z=p; d=su(cap(p,(0,-5.0,2.6),(0,-5.1,10.8),2.6,1.75),ell(p,(0,-5.2,10.6),(2.0,1.2,1.8)),.8); return np.maximum(d,y+4.0+.0*z)
    v,f=mesh(jaw,(-4,-9,-1),(4,-3,14),.26,1500,.004); c=dogcol(v); c=soft(c,np.clip((v[:,1]+5.0)/-.6,0,1)*np.clip((v[:,2]-3)/3,0,1),TAN); up=(v[:,1]>-4.25); c[up]=(.30,.075,.075); K=Kit2(); K.add((v,f),c,3)
    K.add(mesh(lambda p:np.maximum(ell(p,(0,-4.0,8.0),(1.45,.55,5.0)),-1e3),(-2.4,-5.2,2),(2.4,-3,14),.2,500,.006),PK,6)
    for s in(-1,1): K.add(bodies.tube([(s*1.25,-4.2,11.0),(s*1.35,-3.3,11.2),(s*1.3,-2.6,11.1)],[.32,.22,.05],6),(.88,.85,.76),6)
    V,F,C,M=K.out(); V=V-np.array([0,-3.6,2.5]); dump2(B2+'dogJ.json',V,F,C,M,None,k=24,far=4)
    # 眼珠：看 +z
    v,f=bodies.ball((0,0,0),1.24,22,30); a=np.arccos(np.clip(v[:,2]/1.24,-1,1)); c=np.tile(np.array([.80,.76,.70],np.float32),(len(v),1)); c[a<.98]=(.20,.085,.025); c[a<.55]=(.006,.005,.005); c[(a>.90)&(a<1.05)]=(.03,.02,.015); K=Kit2(); K.add((v,f),c,6); K.add(bodies.ball((-.36,.46,1.12),(.20,.20,.10),6,8),(1,1,1),5); V,F,C,M=K.out(); dump2(B2+'dogE.json',V,F,C,M,None,ao=False)
    # 坐著的身體：原點在地上
    def sit(p):
        x,y,z=p; ax=np.abs(x); q=(ax,y,z); d=su(ell(p,(0,30,4),(9.4,13,9.0)),ell(p,(0,15,-9),(11.2,12.5,12.5)),6); d=su(d,cap(p,(0,38,5),(0,51,8.5),7.4,6.0),4); d=su(d,ell(q,(8.6,10.5,-4),(5.0,9.6,10.0)),2.2); d=su(d,cap(q,(5.2,28,8),(4.8,5,11.5),3.9,2.6),2.6); d=su(d,ell(q,(4.8,2.3,14),(3.0,2.4,4.4)),1.6); d=su(d,ell(q,(9.6,2.4,6.5),(3.2,2.4,6.6)),1.6); return np.maximum(d+.12*np.sin(y*1.1+z*.9+ax),-(y))
    v,f=mesh(sit,(-16,-1,-25),(16,57,21),.8,5200,.004); c=dogcol(v); x,y,z=v.T; ax=np.abs(x); c=soft(c,1.5-np.hypot(x/5.0,(y-33)/8.5)+(z-9)*.12,WH); c=soft(c,np.clip((8-y)/4,0,1)*(z>5),TAN); c=soft(c,np.clip((3.2-y)/1.4,0,1)*(z>10)*(ax<9),WH); K=Kit2(); K.add((v,f),c,3); collar(K,(0,46.5,7.3),6.95,.25); V,F,C,M=K.out(); dump2(B2+'dogS.json',V,F,C,M,None,k=30,far=12)
    v,f=mesh(lambda p:np.minimum.reduce([cap(p,a,b,ra,rb) for a,b,ra,rb in (((0,0,0),(0,7,-7),2.5,2.6),((0,7,-7),(0,16,-7.5),2.6,2.3),((0,16,-7.5),(0,22,-2.5),2.3,1.0))]),(-4,-4,-12),(4,25,4),.5,700,.005); c=dogcol(v); c=soft(c,(v[:,1]-19)/2,WH); dump2(B2+'dogT.json',v,f,c,np.full(len(v),3),None,k=20,far=5)
    # 跑步的身體：原點＝身體中心
    def run(p):
        x,y,z=p; ax=np.abs(x); d=su(ell(p,(0,0,11),(8.4,9.6,12)),ell(p,(0,1.0,-9),(7.2,8.0,14)),5); d=su(d,cap(p,(0,4,18),(0,13,26),7.0,5.9),4); return d+.12*np.sin(y*1.1+z*.9+ax)
    v,f=mesh(run,(-11,-12,-26),(11,22,34),.8,3000,.004); c=dogcol(v); x,y,z=v.T; c=soft(c,1.4-np.hypot(x/5.0,(z-22)/6)-(y+1)*.25,WH); K=Kit2(); K.add((v,f),c,3); collar(K,(0,9.6,23.0),6.75,.85); V,F,C,M=K.out(); dump2(B2+'dogR.json',V,F,C,M,None,k=24,far=10)
    v,f=mesh(lambda p:cap(p,(0,0,0),(0,-18,1.5),4.6,2.7),(-6,-22,-6),(6,6,7),.6,500,.005); dump2(B2+'dogL1.json',v,f,dogcol(v),np.full(len(v),3),None,k=16,far=8)
    v,f=mesh(lambda p:su(cap(p,(0,0,0),(0,-17,-1.0),2.7,2.0),ell(p,(0,-18.6,1.6),(2.7,2.0,4.0)),1.4),(-5,-22,-5),(5,4,8),.5,600,.005); c=dogcol(v); c=soft(c,np.clip((-6-v[:,1])/5,0,1),TAN); c=soft(c,np.clip((-15.5-v[:,1])/1.5,0,1),WH); dump2(B2+'dogL2.json',v,f,c,np.full(len(v),3),None,k=16,far=8)
def collar(K,c,r,tilt):
    th=np.linspace(0,2*np.pi,41); ct,st=np.cos(tilt),np.sin(tilt); P=[]
    for t in th: x,z=r*np.sin(t),r*np.cos(t)*1.02; P.append((c[0]+x,c[1]-z*st*.62,c[2]+z*ct))
    K.add(bodies.tube(P,1.05,8,.55,(0,1,0)),(.62,.03,.03),1); q=P[0]; K.add(bodies.ball((q[0],q[1]-2.4,q[2]+.7),(1.7,1.7,.32),10,16),(.80,.62,.22),6)
def misc():
    K=cap_mesh(); v,f,c,m=K.out(); dump2(B2+'cap.json',v,f,c,m,None,k=30,far=8)
    K=Kit2(); K.add(mesh(lambda p:ss(su(cyl(p,(0,0,0),1.55,1.0,.25,0),box(p,(0,.95,2.0),(.85,.45,2.1),.25),.3),box(p,(0,1.5,.55),(.6,.8,.35),.1),.1),(-1.4,-2,-2),(1.4,2,4.6),.16,1500,.004),(.62,.62,.60),6); K.add(bodies.tube([(0,-1.3,-1.2),(0,-1.9,-2.1),(0,-2.6,-1.7),(0,-2.4,-.9),(0,-1.5,-1.0)],.16,6),(.5,.5,.48),6); v,f,c,m=K.out(); dump2(B2+'whis.json',v,f,c,m,None,k=20,far=2)
    K=Kit2(); legs(K,4200,.95); v,f,c,m=K.out(); dump2(B2+'trou.json',v,f,c,m,None,k=26,far=12)
def man():   # 後排的兵：一整個人，低面數
    from ch2 import SOL,HC,buzz,face,Char,coef,ASIA,brows,paint
    ch=Char('man',coef(104,.9)+ASIA*.4,face((.1,.05,0),(.15,.1,.1),(.1,0,0),.2,.1,.4),1.,(.62,.42,.30)); A,_=paint(ch,512,hairc=HC,hoff=.35,brow=HC,browk=1.3,blush=.8)
    import scipy.ndimage as nd
    key={};V=[];U=[];Fc=[]
    for q in FU[:11144]:
        if max(x[0] for x in q)>=11248 or all(N[x[0]][1]<-15.5 for x in q): continue
        t=[]
        for a,b in q[:4]:
            if (a,b) not in key: key[(a,b)]=len(V); V.append(ch.P[a]); U.append(VT[b])
            t.append(key[(a,b)])
        Fc.append((t[0],t[1],t[2])); 
        if len(t)==4: Fc.append((t[0],t[2],t[3]))
    V=np.array(V,np.float32);U=np.array(U);h,w=A.shape[:2]; px=np.clip((U[:,0]*.5*w).astype(int),0,w-1); py=np.clip(((1-U[:,1])*h).astype(int),0,h-1); C=(cv2.blur(A,(3,3))[py,px]/255.)**2.2
    # 合併接縫再減面
    k=np.round(V*50).astype(np.int64); _,fi,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); V2=V[fi];C2=C[fi];F2=inv[np.array(Fc)]; F2=F2[(F2[:,0]!=F2[:,1])&(F2[:,1]!=F2[:,2])&(F2[:,0]!=F2[:,2])]; g=sdf.simplify(V2,F2,760,.05,only_index=True); u,iv=np.unique(g,return_inverse=True)
    K=Kit2(); K.add((V2[u],iv.reshape(-1,3)),C2[u],1)
    for (ec,er) in ch.eyes:
        v,f=bodies.ball((0,0,0),er*1.0,8,12); v=v[:,[0,2,1]]*np.array([1,1,-1]); v=v@np.array([[1,0,0],[0,1,0],[0,0,1.]]); a=np.arccos(np.clip(v[:,2]/er,-1,1)); keep=a<1.75; c=np.where((a<.62)[:,None],np.array([.012,.010,.010]),np.array([.62,.58,.54])); K.add((v+ec+np.array([0,0,.22]),f),c,1)
    for s in(-1,1): P=[ch.P[LM[i]]+np.array([0,.15,.25]) for i in ((17,18,19,20,21) if s<0 else (26,25,24,23,22))]; K.add(bodies.tube(P,[.12,.34,.40,.36,.18],5,.6),(.03,.025,.022),1)
    q=[ch.P[LM[i]]+np.array([0,0,.10]) for i in (48,60,62,64,54)]; K.add(bodies.tube(q,[.05,.12,.13,.12,.05],4,.5),(.20,.08,.07),1)
    S,_=fatigue(1.0,0,0,700,1.1,detail=None); v,f,c,m=S.out(); K.V.append(v);K.F.append(f+K.o);K.C.append(c);K.M.append(m);K.o+=len(v); legs(K,560,1.5)
    for s in(-1,1): v,f=mesh(lambda p:np.minimum(cap(p,(s*15.6,-21,-3.2),(s*19.6,-47,-3.4),5.0,4.2),cap(p,(s*19.6,-47,-3.4),(s*18.6,-72,-.6),4.2,3.3)),(min(s*12,s*26),-77,-10),(max(s*12,s*26),-14,6),1.3,130,.02); K.add((v,f),(.2,.2,.13),0); K.add(mesh(lambda p:su(ell(p,(s*18.0,-78.5,.6),(1.7,6.2,3.9)),cap(p,(s*17.8,-82,.8),(s*17.6,-91,1.6),1.5,1.0),1.),(s*18-4,-93,-6),(s*18+4,-70,7),.9,90,.02),(.60,.40,.28),1)
    v,f,c,m=K.out(); dump2(B2+'man.json',v,f,c,m,None,k=30,far=16)
if __name__=='__main__':
    for k in (sys.argv[1:] or ['dog','misc','man']): globals()[k]()
