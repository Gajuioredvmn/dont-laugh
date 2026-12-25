# 靈堂：座標公尺，y 朝上，祭壇在 -z。輸出 hall.json（含光照貼圖座標）、實例資料、招牌字
import sys,json,math; sys.path.insert(0,'/home/claude/game/tools')
import numpy as np
from chars import b64
B='/home/claude/game/build/'
class G:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.n=0
    def quad(s,a,b,c,d,col,nu=1,nv=1):
        a,b,c,d=map(lambda q:np.array(q,float),(a,b,c,d)); o=s.n
        for i in range(nv+1):
            for j in range(nu+1):
                u,v=j/nu,i/nv; s.v.append((a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v); s.c.append(col)
        for i in range(nv):
            for j in range(nu): p=o+i*(nu+1)+j; s.f+=[(p,p+1,p+nu+2),(p,p+nu+2,p+nu+1)]
        s.n+=(nu+1)*(nv+1)
    def box(s,c,h,col,ry=0,bot=True,top=None,bev=0):
        cx,cy,cz=c;x,y,z=h;R=lambda p:(cx+p[0]*math.cos(ry)+p[2]*math.sin(ry),cy+p[1],cz-p[0]*math.sin(ry)+p[2]*math.cos(ry)); q=lambda *P:[R(p) for p in P]; t=top or col
        s.quad(*q((-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)),col); s.quad(*q((x,-y,-z),(-x,-y,-z),(-x,y,-z),(x,y,-z)),col); s.quad(*q((x,-y,z),(x,-y,-z),(x,y,-z),(x,y,z)),col); s.quad(*q((-x,-y,-z),(-x,-y,z),(-x,y,z),(-x,y,-z)),col); s.quad(*q((-x,y,z),(x,y,z),(x,y,-z),(-x,y,-z)),t)
        if bot: s.quad(*q((-x,-y,-z),(x,-y,-z),(x,-y,z),(-x,-y,z)),col)
    def lathe(s,c,prof,col,k=20,caps=True):
        o=s.n; prof=list(prof)
        for r,y in prof:
            for j in range(k): a=2*math.pi*j/k; s.v.append(np.array([c[0]+r*math.cos(a),c[1]+y,c[2]+r*math.sin(a)])); s.c.append(col)
        for i in range(len(prof)-1):
            for j in range(k): p,q=o+i*k+j,o+i*k+(j+1)%k; s.f+=[(p,p+k,q),(q,p+k,q+k)]
        s.n+=len(prof)*k
    def curtain(s,x0,x1,z,y0,y1,col,folds=9,amp=.05,nx=80,ny=10,tie=None):
        o=s.n
        for i in range(ny+1):
            t=i/ny; y=y1+(y0-y1)*t
            for j in range(nx+1):
                u=j/nx; x=x0+(x1-x0)*u; pinch=0
                if tie: k=math.exp(-((t-tie[1])/.16)**2)*tie[2]; x=x+(tie[0]-x)*k
                s.v.append(np.array([x,y,z+amp*math.sin(u*folds*2*math.pi)*(0.55+.45*t)])); s.c.append(col)
        for i in range(ny):
            for j in range(nx): p=o+i*(nx+1)+j; s.f+=[(p,p+nx+1,p+1),(p+1,p+nx+1,p+nx+2)]
        s.n+=(ny+1)*(nx+1)
    def arr(s): return np.array(s.v,np.float32),np.array(s.f,np.int32),np.array(s.c,np.float32)
g=G(); X,Zb,Zf,Hh=5.0,-6.0,8.0,4.5
wall=(.62,.58,.50); wood=(.20,.10,.05); dark=(.035,.03,.03); white=(.80,.79,.76); floor=(.42,.40,.37); gold=(.75,.52,.16)
# 房間
g.quad((-X,0,Zf),(X,0,Zf),(X,0,Zb),(-X,0,Zb),floor,10,14)
g.quad((-X,Hh,Zb),(X,Hh,Zb),(X,Hh,Zf),(-X,Hh,Zf),(.55,.53,.50),4,6)
g.quad((-X,0,Zb),(X,0,Zb),(X,Hh,Zb),(-X,Hh,Zb),wall,6,4)
g.quad((X,0,Zf),(-X,0,Zf),(-X,Hh,Zf),(X,Hh,Zf),wall,6,4)
for s in(-1,1):
    a,b=((s*X,0,Zf),(s*X,0,Zb)) if s<0 else ((s*X,0,Zb),(s*X,0,Zf)); 
    g.quad(a,b,(b[0],Hh,b[2]),(a[0],Hh,a[2]),wall,8,4)
    g.box((s*(X-.03),.55,1),(.03,.55,7),wood); g.box((s*(X-.05),1.12,1),(.05,.03,7),wood)
    for z in (-4.6,-1.6,1.4,4.4,7.2): g.box((s*(X-.09),2.25,z),(.09,2.25,.16),(.50,.46,.39))
# 地毯
g.quad((-.75,.006,Zf),(.75,.006,Zf),(.75,.006,-3.0),(-.75,.006,-3.0),(.10,.03,.03),2,10)
# 祭壇後牆布幔＋兩側垂幔
g.curtain(-4.2,4.2,-5.86,.0,4.2,(.72,.70,.64),26,.045,150,6)
for s in(-1,1): g.curtain(s*4.95,s*3.35,-5.60,0,4.3,(.09,.09,.11),8,.055,72,6)
# 上方波浪幔
for i in range(6):
    x0=-4.4+i*8.8/6; o=g.n; n=14
    for r in range(6):
        for j in range(n+1): u=j/n; sag=.34*math.sin(math.pi*u); t=r/5; g.v.append(np.array([x0+u*8.8/6,4.28-t*(.16+sag),-5.52+.05*math.sin(t*9)+.04*t])); g.c.append((.10,.10,.12) if r%2==0 else (.13,.13,.15))
    for r in range(5):
        for j in range(n): p=o+r*(n+1)+j; g.f+=[(p,p+n+1,p+1),(p+1,p+n+1,p+n+2)]
    g.n+=6*(n+1)
# 花階（花用實例，這裡是底座）
ST=[(.45,-4.55,3.2),(.80,-4.85,3.1),(1.15,-5.10,3.0),(1.50,-5.32,2.75)]
for h,z,w in ST: g.box((0,h/2,(z-5.8)/2),(w,h/2,(z+5.8)/2),(.70,.69,.64))
# 遺照框（照片另貼）
PC=(0,2.52,-5.18); g.box((0,2.52,-5.24),(.62,.80,.05),dark); g.box((0,2.52,-5.20),(.57,.75,.03),gold); 
# 供桌
g.box((0,.46,-3.85),(1.25,.46,.36),(.74,.72,.66),0,False); g.box((0,.935,-3.85),(1.32,.02,.42),(.82,.80,.74))
for i in range(9): # 桌裙褶
    x=-1.1+i*.275; g.box((x,.62,-3.475),(.012,.28,.012),(.62,.60,.54))
# 香爐、燭台、果盤
g.lathe((0,.955,-3.74),[(.0,.0),(.075,.0),(.09,.03),(.115,.09),(.105,.15),(.125,.165),(.125,.18),(.10,.18),(.095,.13),(0,.125)],(.24,.16,.07),24)
for s in(-1,1):
    g.lathe((s*.55,.955,-3.78),[(0,0),(.07,0),(.075,.015),(.03,.03),(.022,.10),(.045,.125),(.05,.14),(.0,.14)],gold,18); g.lathe((s*.55,1.095,-3.78),[(.022,0),(.022,.20),(0,.205)],(.86,.84,.80),12)
    for k,(cx,cz) in enumerate(((.92,-3.86),)): g.lathe((s*cx,.955,cz),[(0,0),(.08,0),(.05,.03),(.05,.06),(.17,.085),(.175,.095),(0,.08)],white,24)
# 司儀台
P0=(2.35,-3.05); g.box((P0[0],.03,P0[1]),(.36,.03,.28),dark,-.22); g.box((P0[0],.56,P0[1]),(.30,.50,.21),wood,-.22); g.box((P0[0],1.07,P0[1]),(.36,.025,.27),(.26,.14,.07),-.22); g.box((P0[0]+.045,.62,P0[1]+.205),(.20,.30,.012),(.27,.15,.075),-.22)
# 椅子：第一排給家屬，後面幾排
CH=[]
for r,z in enumerate((.55,1.75,2.85,3.95,5.05)):
    for x in (-3.3,-2.6,-1.9,-1.2,1.2,1.9,2.6,3.3): CH.append((x,z))
for x,z in CH:
    g.box((x,.45,z),(.23,.03,.22),white); g.box((x,.76,z+.235),(.225,.27,.022),white)
    for a in(-.2,.2): g.box((x+a,.21,z+.2),(.013,.21,.013),dark,0,False); g.box((x+a,.21,z-.19),(.013,.21,.013),dark,0,False)
# 側牆窗（霧面，發光面在烘焙時加）
WIN=[]
for z in(-3.1,-.1,2.9): WIN.append((-X+.02,2.55,z)); g.box((-X+.03,2.55,z),(.03,1.02,.82),(.30,.26,.20))
# 後門
g.box((0,1.25,Zf-.04),(1.25,1.28,.04),(.24,.13,.07)); 
# 掛鐘
g.box((X-.10,3.15,-2.9),(.03,.20,.20),dark)
v,f,c=g.arr(); print('room',v.shape,f.shape)
np.savez(B+'hall_raw.npz',v=v,f=f,c=c)
# 花：位置
rng=np.random.default_rng(7); fl=[]
def flower(x,y,z,s,kind,nx,ny,nz): fl.append((x,y,z,s,kind,nx,ny,nz))
for i,(h,z,w) in enumerate(ST):
    for row in range(2):
        n=int(w*2/.115)
        for k in range(n):
            x=-w+(k+.5+.5*(row%2))*2*w/n+rng.normal()*.012
            if abs(x)<.66 and h>1.2: continue
            band=0 if (abs(x)*2+i*.5)%2.2<1.35 else 1
            flower(x,h+.05+row*.055+rng.normal()*.012,z-.05-row*.12+rng.normal()*.01,.075*rng.uniform(.88,1.15),band,rng.normal()*.25,.62+.1*row,.75)
        for k in range(int(n*.9)):
            x=-w+(k+.5)*2*w/(n*.9); flower(x,h-.07-row*.12+rng.normal()*.014,z+.035+rng.normal()*.01,.072*rng.uniform(.9,1.12),2 if (k+i)%7==0 else band*0+ (1 if (abs(x)*2+i*.5)%2.2>=1.35 else 0),rng.normal()*.2,.1,1.)
for k in range(64):  # 遺照圈
    a=2*math.pi*k/64
    for q in range(2): r=1.0+.085*q; flower((.66*r)*math.copysign(abs(math.cos(a))**.72,math.cos(a)),2.52+(.86*r)*math.copysign(abs(math.sin(a))**.72,math.sin(a)),-5.12-.05*q,.074*rng.uniform(.9,1.1),1 if (k//4)%2 else 0,.5*math.cos(a),.5*math.sin(a),.8)
for s in(-1,1):   # 立式花籃
    for (bx,bz) in((3.55,-4.2),(4.25,-3.6)):
        for k in range(74):
            t=rng.uniform(0,1); a=rng.uniform(0,2*math.pi); r=(.40*(1-t)**.75+.04); y=.95+t*1.05; flower(s*bx+r*math.cos(a),y,bz+r*math.sin(a),.074*rng.uniform(.85,1.2),[0,0,1,2][rng.integers(4)],math.cos(a),.45,math.sin(a))
# 罐頭塔
cans=[]
for s in(-1,1):
    cx,cz=s*3.05,-3.35; y=.06; 
    for L in range(13):
        R=.36-.021*L; n=max(5,int(2*math.pi*R/.082)); 
        for k in range(n): a=2*math.pi*(k+.5*(L%2))/n; cans.append((cx+R*math.cos(a),y+.055+L*.112,cz+R*math.sin(a),-a+math.pi/2,L%3 if s<0 else (L+1)%3))
print('flowers',len(fl),'cans',len(cans))
json.dump(dict(flowers=[[round(q,3) for q in x] for x in fl],cans=[[round(q,3) for q in x] for x in cans],portrait=PC,podium=P0,chairs=CH,win=WIN),open(B+'hall_inst.json','w'))
