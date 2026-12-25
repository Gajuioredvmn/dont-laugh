import sys; sys.path.insert(0,'/home/claude/game/tools')
from sdf import *; import bodies,json,numpy as np
from chars import b64; from mk_me import dump
B='/home/claude/game/build/'
# ── 大伯的褲子（公分，頭部原點座標；髖部 y≈-58）
def pants(p):
    x,y,z=p; ax=np.abs(x)
    b=su(ell(p,(-7.2,-68,-6.8),(9.6,10.2,9.4)),ell(p,(7.2,-68,-6.8),(9.6,10.2,9.4)),2.2); h=ell(p,(0,-60,-1.5),(17.5,11,12.5)); w=cyl(p,(0,-56,-1.2),16.2,3.2,1.0,1); q=[(p[0]-0),p[1],p[2]]; b=su(su(b,h,3.5),w,3)
    for s in(-1,1): b=su(b,cap(p,(s*8.4,-70,-2.2),(s*9.2,-104,-1.2),8.9,7.0),2.6); b=su(b,cap(p,(s*9.2,-104,-1.2),(s*9.6,-146,-2.4),7.0,6.2),2.)
    b=b+.14*np.sin(y*.55+ax*.3)*np.exp(-((y+80)/9)**2)+.16*np.sin(y*.9)*np.exp(-((y+140)/7)**2); return np.maximum(b,-(y+148))
v,f=mesh(pants,(-24,-150,-20),(24,-51,15),.9,7000,.003); K=bodies.Kit(); K.add((v,f),(.030,.030,.036))
for s in(-1,1):
    vs,fs=mesh(lambda p:su(ell(p,(s*9.9,-150.5,3.5),(5.0,4.2,12.5)),box(p,(s*9.9,-153.2,3.5),(4.6,1.1,11.5),1.),1.),(s*9.9-7,-156,-11),(s*9.9+7,-144,18),.7,900,.005); K.add((vs,fs),(.018,.016,.016))
v,f,c=K.out(); dump(B+'pants.json',v,f,c,None,k=30,far=12)
# 後面的高度場，給裂縫貼上去用
xs=np.linspace(-11,11,23);ys=np.linspace(-54,-84,31); X,Y=np.meshgrid(xs,ys); Z=np.full(X.shape,-34.,np.float32)
for _ in range(70): d=pants((X.astype(np.float32),Y.astype(np.float32),Z)); Z=Z+np.clip(d,-2,2)*.8
json.dump(dict(xs=[-11,11,23],ys=[-54,-84,31],z=np.round(Z,2).tolist()),open(B+'seat.json','w'))
# ── 筊（一面平一面凸的彎月）
def jiao(p):
    x,y,z=p; r=L(x,z+5.2); arc=np.abs(r-6.6)-(1.9*np.clip(1-np.abs(x)/7.0,0,1)**.55+.05); ends=np.abs(x)-6.1; two=np.maximum(np.maximum(arc,ends),-(z+2.5)); dome=y-1.55*np.sqrt(np.clip(1-(np.clip(np.abs(r-6.6)/2.0,0,1))**2,0,1))*np.clip(1-(np.abs(x)/6.4)**4,.0,1); return si(si(two,dome,.35),-y-.0,.25)
v,f=mesh(jiao,(-7.5,-.6,-3.2),(7.5,2.4,3.4),.22,1500,.004); v=v-np.array([0,.55,.6]); c=np.tile(np.array([.55,.05,.035],np.float32),(len(v),1)); c[v[:,1]<-.42]=(.72,.46,.22); dump(B+'jiao.json',v,f,c,None,k=24,far=3); print('jiao y',v[:,1].min(),v[:,1].max())
# ── 假牙：上下兩排
def denture(up):
    K=bodies.Kit(); n=12; th=np.linspace(-1.18,1.18,n); P=lambda t,r=1.:np.array([2.75*r*np.sin(t),0,2.9*r*np.cos(t)-1.2]); s=1 if up else -1
    arch=[P(t,1.02)+np.array([0,s*.95,0]) for t in np.linspace(-1.45,1.45,26)]
    def gum(p): return np.minimum.reduce([cap(p,arch[i],arch[i+1],.62,.62) for i in range(25)])
    v,f=mesh(gum,(-4,-2 if not up else -.4,-3),(4,.4 if not up else 2,3),.17,1500,.006); K.add((v,f),(.80,.24,.27))
    for i,t in enumerate(th):
        c=P(t,1.08)+np.array([0,s*.38,0]); w=[.30,.31,.30,.29,.27,.33,.33,.27,.29,.30,.31,.30][i]*(1 if up else .9); h=[.42,.44,.46,.52,.50,.60,.60,.50,.52,.46,.44,.42][i]; ca,sa=np.cos(t),np.sin(t)
        def tooth(p): q=[(p[0]-c[0])*ca-(p[2]-c[2])*sa,p[1]-c[1],(p[0]-c[0])*sa+(p[2]-c[2])*ca]; return box(q,(0,0,0),(w,h,.24),.17)
        v,f=mesh(tooth,(c[0]-.8,c[1]-.8,c[2]-.8),(c[0]+.8,c[1]+.8,c[2]+.8),.11,130,.02); K.add((v,f),(.90,.87,.78))
    return K.out()
for n,u in(('dentU',1),('dentL',0)): v,f,c=denture(u); dump(B+n+'.json',v,f,c,None,k=24,far=2)
# ── 草帽
def hat(p):
    x,y,z=p; r=L(x,z*1.06); brim=np.abs(y-.10*np.sin(np.arctan2(z,x)*2)*np.clip((r-8)/8,0,1)*8*.35+.0-.004*(r-9)**2*np.where(r>9,1,0))-.28; brim=np.maximum(brim,r-17.5); crown=su(cyl(p,(0,4.2,0),8.6,4.6,2.6,1),ell(p,(0,7.4,0),(8.2,3.0,8.2)),1.5); inner=cyl(p,(0,2.4,0),7.8,5.2,1.6,1); return ss(su(brim,crown,1.0),inner,.4)
v,f=mesh(hat,(-19,-2,-19),(19,12,19),.62,5200,.003); r=np.hypot(v[:,0],v[:,2]*1.06); c=np.tile(np.array([.78,.58,.28],np.float32),(len(v),1)); c*=(1-.16*(np.sin(r*5.5)>.3))[:,None]; b=(v[:,1]>.9)&(v[:,1]<3.4)&(r>7.9)&(r<10.2); c[b]=(.62,.07,.06); dump(B+'hat.json',v,f,c,None,k=28,far=9)
# ── 墨鏡
def glasses(p):
    x,y,z=p; ax=np.abs(x); lens=box((ax,y+.35,z+.012*(ax-3)**2),(3.55,0,0),(2.95,2.35,.30),1.75); br=cap((ax,y,z),(0,.75,.15),(1.2,.75,.1),.30); tm=np.minimum(cap((ax,y,z),(6.55,.9,-.45),(7.9,.9,-9.8),.34),cap((ax,y,z),(4.6,.9,-.05),(6.55,.9,-.45),.34)); return np.minimum(su(lens,br,.3),su(lens,tm,.25))
v,f=mesh(glasses,(-9,-3,-11),(9,3,1.4),.24,7000,.0008); dump(B+'shades.json',v,f,np.array([.012,.012,.014]),None,k=16,far=3) if False else dump(B+'shades.json',v,f,np.tile(np.array([.012,.012,.014],np.float32),(len(v),1)),None,k=16,far=3)
# ── 坐著的下半身（男褲、女裙）
def sit(f):
    K=bodies.Kit()
    def d(p):
        q=ell(p,(0,-61,-1),(16.5,9.5,11.5))
        for s in(-1,1):
            q=su(q,cap(p,(s*8,-61,3),(s*9.2,-61.5,40),8.2,6.6),3); q=su(q,cap(p,(s*9.2,-61.5,40),(s*9.0,-101,41),6.5,4.6 if f else 5.6),2.2)
        if f: sk=np.maximum(su(ell(p,(0,-62,14),(17.5,10.5,30)),ell(p,(0,-68,38),(16,16,10)),5),-(p[1]+80)); q=su(np.maximum(q,-1e3),sk,1.5)
        q=q+.12*np.sin(p[1]*.7+p[2]*.4); return np.maximum(q,-(p[1]+103))
    v,g=mesh(d,(-22,-105,-15),(22,-49,52),1.0,3000,.004); c=np.tile(np.array([.030,.030,.036],np.float32),(len(v),1)); 
    if f: c[(v[:,1]<-80.5)]=(.10,.085,.075)
    K.add((v,g),c)
    for s in(-1,1): K.add(mesh(lambda p:su(ell(p,(s*9.0,-105.5,45),(4.4,3.8,11.5)),box(p,(s*9.0,-107.8,45),(4.0,1.0,10.5),.9),1.),(s*9-6,-110,31),(s*9+6,-99,58),.7,600,.006),(.018,.016,.016))
    return K.out()
for n,q in(('sitM',0),('sitF',1)): v,f,c=sit(q); dump(B+n+'.json',v,f,c,None,k=24,far=12)
