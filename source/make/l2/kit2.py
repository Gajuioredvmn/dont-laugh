# 第二關共用：軍服、褲子、靴子、小帽、輸出（多一個材質編號：0=迷彩 1=照頂點顏色 2=皮膚 5=自己發亮）
import sys; sys.path.insert(0,'/home/claude/game/tools')
from chars import *; import bodies,cv2
from sdf import *
B2='/home/claude/game/build2/'
class Kit2(bodies.Kit):
    def __init__(s): super().__init__(); s.M=[]
    def add(s,vf,c,m=1):
        super().add(vf,c); s.M.append(np.full(len(vf[0]),m,np.uint8)); return s
    def out(s): return (*super().out(),np.concatenate(s.M))
def dump2(path,v,f,c,m=None,extra=None,k=32,far=8,bias=.08,ao=True):
    v=np.asarray(v,np.float32); f=np.asarray(f,np.int32); n=sdf.normals(v.astype(np.float64),f); a=np.ones(len(v))
    if ao:
        tr=[v[f].astype(np.float32)]+([extra.astype(np.float32)] if extra is not None else []); s_=rs.EmbreeScene(); TriangleMesh(s_,np.concatenate(tr)); rng=np.random.default_rng(1); z=rng.normal(size=(k,3)); z/=np.linalg.norm(z,axis=1,keepdims=True); s=np.zeros(len(v),np.float32)
        for r in z: d=n+r*.98; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); h=s_.run((v+n*bias).astype(np.float32),d.astype(np.float32),query='DISTANCE'); s+=np.clip(h/far,0,1)
        a=s/k
    lo=v.min(0);hi=v.max(0); js=dict(n=len(v),lo=lo.tolist(),hi=hi.tolist(),p=b64(np.round((v-lo)/(hi-lo+1e-9)*65535).astype(np.uint16)),i=b64(f.astype(np.uint16 if len(v)<65536 else np.uint32)),c=b64((np.clip(c,0,1)**.5*255).astype(np.uint8)),a=b64((a*255).astype(np.uint8)))
    if m is not None: js['m']=b64(np.asarray(m,np.uint8))
    json.dump(js,open(path,'w')); print(os.path.basename(path),len(v),len(f),os.path.getsize(path)//1024,'KB',flush=True)
OL=(.15,.17,.09)   # 內衣草綠
def fatigue(w=1.,belly=0.,sh=0.,target=5200,h=.7,sash=False,tie=False,lo=-57,rank=0,detail=True):
    K=Kit2(); T=lambda p:bodies.torso(p,w,belly,sh)
    def jd(p):
        x,y,z=p; ax=np.abs(x); d=T(p)-.75
        d=d+.14*np.sin(y*.55+ax*.3+np.sin(x*.4)*1.3)*np.exp(-((y+46)/8)**2)+.10*np.sin(ax*1.0+y*.5)*np.exp(-((y+26)/5)**2-((ax-14*w)/3.5)**2)
        d=np.maximum(d,-(y-lo)); vv=np.maximum((ax-np.interp(y,[-21,-14,-9],[0,3.8,6.2]))*.9,-z); vv=np.maximum(vv,-(T(p)+.35)); d=np.maximum(d,-vv)
        return bodies.ss(d,bodies.cap(p,(0,-14.6,-1.4),(0,-4,-1.6),6.9,6.6),.4)
    v,f=mesh(jd,(-27*w,lo,-15-belly*.3),(27*w,-9.5,13+belly*1.7),h,target,.004); K.add((v,f),(.2,.2,.13),0)
    if detail is None: return K,jd
    # 裡面的草綠內衣（圓領）
    y=np.linspace(-13.6,-23,10); u=np.linspace(-1,1,11); X=np.interp(y,[-23,-14.5,-13.6],[1.2,5.6,5.0])[:,None]*u[None]; Y=np.repeat(y[:,None],11,1); Y=Y-.9*(1-u[None]**2)*np.clip((y[:,None]+17)/3.4,0,1); K.add(bodies.shell(np.stack([X,Y,np.maximum(bodies.front(T,X,Y,.15),1.)],2),0,.12),OL,1)
    C=bodies.Kit(); bodies.shirtcollar(C,(.2,.2,.13),.9,jd,.34); K.add(C.out()[:2],(.2,.2,.13),0)
    fr=lambda X,Y,o:bodies.front(jd,X,Y,o)
    def patch(x0,x1,y0,y1,o,th,col,m,nx=8,ny=6): X=np.repeat(np.linspace(x0,x1,nx)[None],ny,0); Y=np.repeat(np.linspace(y0,y1,ny)[:,None],nx,1); K.add(bodies.shell(np.stack([X,Y,fr(X,Y,o)],2),0,th),col,m)
    if detail:
        y=np.linspace(-20.5,lo+1.2,24); X=np.linspace(-1.7,1.7,4)[None]*np.ones((24,1)); Y=np.repeat(y[:,None],4,1); K.add(bodies.shell(np.stack([X,Y,fr(X,Y,.12)],2),0,.22),(.2,.2,.13),0)
        for s in(-1,1):
            patch(s*4.2*w,s*12.0*w,-41.5,-30.0,.1,.25,(.2,.2,.13),0,8,10); patch(s*4.0*w,s*12.2*w,-32.6,-28.9,.38,.22,(.2,.2,.13),0,8,5); K.add(bodies.ball((s*8.1*w,-32.0,float(fr(np.array([s*8.1*w]),np.array([-32.]),.75)[0])),(.55,.55,.2),6,10),(.05,.055,.035),1)
        patch(-12.0*w,-4.2*w,-28.4,-26.1,.12,.16,(.10,.12,.06),1); patch(4.2*w,12.0*w,-28.4,-26.1,.12,.16,(.10,.12,.06),1)
        for i in range(4): yy=-25-i*8.2; K.add(bodies.ball((0,yy,float(fr(np.array([0.]),np.array([yy]),.42)[0])),(.6,.6,.2),6,10),(.05,.055,.035),1)
        if rank: # 領章：小梅花一樣的亮點
            for s in(-1,1):
                for i in range(rank): yy=-15.9-i*1.3; xx=s*(5.2+.35*i); K.add(bodies.ball((xx,yy,float(fr(np.array([xx]),np.array([yy]),.75)[0])),(.55,.55,.25),6,10),(.85,.62,.15),1)
    if sash:   # 值星帶：右肩斜到左腰，紅底白邊
        A=np.array([-11.0*w,-14.6,-2.6]);Bp=np.array([14.2*w,-54,-1.]); 
        for (o0,o1,col) in ((-2.7,-1.9,(.86,.84,.78)),(-1.9,1.9,(.62,.03,.025)),(1.9,2.7,(.86,.84,.78))):
            G=[]; ax=(Bp-A)/np.linalg.norm(Bp-A); wd=np.cross(ax,[0,0,1.]); wd/=np.linalg.norm(wd); M=(A+Bp)/2; L=np.linalg.norm(Bp-A)/2
            for th in np.linspace(0,2*np.pi,61):
                row=[]
                for o in np.linspace(o0,o1,3):
                    c=M+wd*o; d=ax*np.cos(th)+np.array([0,0,1.])*np.sin(th)*.62; d=d/np.linalg.norm(d); r=60.
                    for _ in range(50): q=c+d*r; e=float(jd((np.array([q[0]],np.float32),np.array([q[1]],np.float32),np.array([q[2]],np.float32)))[0])-.75; r-=np.clip(e,-2,2)*.8
                    row.append(c+d*r)
                G.append(row)
            K.add(bodies.shell(np.array(G),0,.22,True),col,1)
    return K,jd
def trouser(p,gap=0.):
    x,y,z=p; b=su(ell(p,(-6.8,-67,-6.0),(9.4,10.2,9.0)),ell(p,(6.8,-67,-6.0),(9.4,10.2,9.0)),2.4); h=ell(p,(0,-60,-1.5),(16.6,11,11.8)); w=cyl(p,(0,-56,-1.2),15.4,3.2,1.0,1); b=su(su(b,h,3.5),w,3)
    for s in(-1,1): b=su(b,cap(p,(s*7.6,-70,-2.0),(s*(6.9+gap),-103,-1.2),8.6,6.9),2.2); b=su(b,cap(p,(s*(6.9+gap),-103,-1.2),(s*(6.4+gap),-136,-2.2),6.9,6.4),1.6)
    return b+.16*np.sin(y*.5+np.abs(x)*.3)*np.exp(-((y+80)/9)**2)+.24*np.sin(y*.85)*np.exp(-((y+130)/9)**2)
def legs(K,target=4200,h=.95,gap=0.,boots=True):
    v,f=mesh(lambda p:np.maximum(trouser(p,gap),-(p[1]+137.5)),(-24,-139,-20),(24,-51,15),h,target,.004); K.add((v,f),(.2,.2,.13),0)
    v,f=mesh(lambda p:np.maximum(np.abs(cyl(p,(0,-57.2,-1.2),16.3,1.9,.6,1)+.2)-.45,-1e3),(-19,-61,-19),(19,-53,17),.7,900 if target>1000 else 160,.006 if target>1000 else .02); K.add((v,f),(.05,.055,.035),1); K.add(bodies.ball((0,-57.2,14.9),(2.6,1.9,.7),6,12),(.62,.50,.18),1)
    if boots:
        for s in(-1,1):   # 立正：腳跟併攏、腳尖打開
            x0=s*(6.4+gap); a=s*np.radians(24)
            def bt(p,x0=x0,a=a):
                X=p[0]-x0; Z=p[2]+2.2; q=[X*np.cos(a)-Z*np.sin(a),p[1],X*np.sin(a)+Z*np.cos(a)]; return su(su(cap(q,(0,-133,0),(0,-149,0),6.1,5.0),ell(q,(0,-151.2,6.4),(4.9,4.4,11.2)),2.4),box(q,(0,-154.4,5.4),(4.9,1.1,11.8),1.),.9)
            v,f=mesh(bt,(x0-13,-157,-13),(x0+13,-126,20),.8,1000 if target>1000 else 200,.006 if target>1000 else .02); K.add((v,f),(.022,.020,.018),1)
def capG(p):   # 小帽
    x,y,z=p; r=L(x,z*.93); crown=su(cyl(p,(0,4.0,0),9.0,4.2,1.8,1),cyl(p,(0,7.3,0),9.7,.9,.7,1),1.4)+.10*np.sin(np.arctan2(z,x)*8)*np.clip((y-2)/5,0,1)
    zz=z-9.2; bill=np.maximum(np.abs(y+.55+.055*zz+.022*x*x*.55)-.30,np.maximum(L(x*.95,(z-3.4)*.86)-9.6,-(z-5.2))); inner=cyl(p,(0,1.6,0),8.35,5.6,1.4,1); return np.minimum(ss(crown,inner,.35),np.maximum(bill,-(inner)))
def cap_mesh(target=3600):
    v,f=mesh(capG,(-11.5,-3.2,-11.5),(11.5,9.4,15.5),.45,target,.004); K=Kit2(); K.add((v,f),(.2,.2,.13),0); return K
