# 營區：座標公尺，y 朝上。隊伍在 z=0 面向 -z，連長在 z=-2.5，連部大樓在 -z，營門在 +z
import sys,json,math; sys.path.insert(0,'/home/claude/game/tools/l2')
import numpy as np
src=open('/home/claude/game/tools/hall.py',encoding='utf-8').read(); exec(src[src.index('class G:'):src.index('g=G();')])
B2='/home/claude/game/build2/'
g=G(); CON=(.50,.475,.42); WHT=(.80,.79,.74); CRM=(.78,.73,.58); GRN=(.10,.22,.15); DK=(.045,.05,.05); GLS=(.10,.15,.17); GRS=(.13,.22,.055); RED=(.55,.05,.035); STL=(.46,.48,.50); WD=(.27,.15,.07)
gnd=[]   # 記錄哪些頂點是地面（展開時縮小）
def ground(f): a=g.n; f(); gnd.append((a,g.n))
def fl(x0,x1,z0,z1,y,c,nu=1,nv=1): g.quad((x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),c,nu,nv)
ground(lambda:(fl(-13,13,-9,16,0,CON,26,25),fl(-34,-13,-30,40,-.02,GRS,6,12),fl(13,34,-30,40,-.02,GRS,6,12),fl(-13,13,16,40,-.005,(.40,.38,.34),8,8),fl(-13,13,-9.6,-9,.0,CON,8,1)))
# 白線、伸縮縫
for z in(0,1.2,2.4,3.6): 
    for i in range(9): x=-4.8+i*1.2; g.box((x,.004,z),(.16,.004,.03),WHT,0,False); g.box((x,.004,z),(.03,.004,.16),WHT,0,False)
for x in(-6,6): g.box((x,.004,2),(.05,.004,8),WHT,0,False)
for i in range(6): g.box((0,.002,-8+i*4.0+.55),(13,.002,.012),(.20,.19,.17),0,False)
for i in range(6): g.box((-10.2+i*4.1,.002,3.5),(.012,.002,12.5),(.20,.19,.17),0,False)
# ── 連部：兩層樓
X0,X1,ZF=-15.,15.,-11.5; H1,H2=3.5,6.9
g.quad((X0,.15,ZF+.0),(X1,.15,ZF),(X1,.15,ZF-3.2),(X0,.15,ZF-3.2),(.46,.44,.40),20,2); g.box((0,.075,ZF+.02),(15,.075,.05),(.60,.58,.52),0,False)
def wall_open(z,y0,y1,holes,col):   # 牆面挖窗：把 x 切段
    xs=sorted({X0,X1,*[h[0] for h in holes],*[h[1] for h in holes]}); ys=sorted({y0,y1,*[h[2] for h in holes],*[h[3] for h in holes]})
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            cx=(xs[i]+xs[i+1])/2;cy=(ys[j]+ys[j+1])/2
            if any(h[0]<cx<h[1] and h[2]<cy<h[3] for h in holes): continue
            g.quad((xs[i],ys[j],z),(xs[i+1],ys[j],z),(xs[i+1],ys[j+1],z),(xs[i],ys[j+1],z),col(cy),2,1)
Z1=ZF-3.2; holes=[]; COLX=[-15+i*3.75 for i in range(9)]
for i in range(8):
    c=(COLX[i]+COLX[i+1])/2; holes.append((c-.55,c+.55,.15,2.35) if i in(1,3,6) else (c-1.05,c+1.05,1.15,2.45))
wall_open(Z1,.15,H1,holes,lambda y:GRN if y<1.1 else WHT)
for i,(a,b,c,d) in enumerate(holes):
    if c<.5:
        g.box(((a+b)/2,(c+d)/2,Z1-.06),((b-a)/2,(d-c)/2,.03),(.12,.20,.26)); g.box(((a+b)/2,1.65,Z1-.02),(.32,.42,.02),GLS)
    else:
        g.box(((a+b)/2,(c+d)/2,Z1-.10),((b-a)/2,(d-c)/2,.02),GLS)
        for q in range(4): g.box((a+(b-a)*q/3,(c+d)/2,Z1-.05),(.025,(d-c)/2,.03),STL)
        g.box(((a+b)/2,c-.03,Z1+.05),((b-a)/2+.08,.04,.09),WHT)
for x in COLX:                                   # 柱子
    g.box((x,H1/2,ZF),(.20,H1/2,.20),WHT,0,False); g.box((x,.62,ZF),(.215,.47,.215),GRN,0,False)
g.box((0,H1+.16,ZF-1.55),(15.25,.20,1.85),WHT)      # 二樓樓板
holes=[((COLX[i]+COLX[i+1])/2-1.15,(COLX[i]+COLX[i+1])/2+1.15,H1+1.25,H1+2.65) for i in range(8)]
wall_open(ZF-.9,H1+.36,H2,holes,lambda y:CRM)
for i,(a,b,c,d) in enumerate(holes):
    g.box(((a+b)/2,(c+d)/2,ZF-1.02),((b-a)/2,(d-c)/2,.02),GLS)
    for q in range(4): g.box((a+(b-a)*q/3,(c+d)/2,ZF-.95),(.028,(d-c)/2,.035),STL)
    for q in(c-.03,d+.02): g.box(((a+b)/2,q,ZF-.86),((b-a)/2+.1,.045,.10),WHT)
    if i%2==0: g.box((b-.42,c-.30,ZF-.62),(.42,.28,.24),(.70,.69,.64)); g.box((b-.42,c-.30,ZF-.37),(.34,.22,.012),DK)
g.box((0,H1+.72,ZF+.18),(15.2,.40,.07),WHT)          # 女兒牆（標語貼這裡）
g.box((0,H2+.14,ZF-1.6),(15.7,.16,2.5),WHT); g.box((0,H2+.52,ZF+.55),(15.5,.26,.07),WHT)
for x in(-7.5,-5.6,8.8): g.lathe((x,H2+.55,ZF-1.6),[(0,0),(.70,0),(.74,.05),(.74,1.55),(.70,1.62),(.25,1.86),(.20,1.95),(0,1.96)],(.58,.60,.62),20)
for s in(-1,1): g.box((s*15.1,H2/2+.2,ZF-1.6),(.12,H2/2+.2,1.75),WHT)
g.box((0,3.02,ZF+.05),(1.5,.30,.04),(.05,.12,.09))   # 門牌底
g.box((-9.4,1.75,Z1+.05),(1.0,.62,.04),WD); g.box((-9.4,1.75,Z1+.08),(.93,.55,.012),(.16,.33,.22))   # 公布欄
for i in range(6): g.box((-10.05+(i%3)*.62,2.0-(i//3)*.5,Z1+.095),(.20,.17,.004),(.82,.80,.72))
# 花圃：紅磚、刷白的石頭
for s in(-1,1):
    g.box((s*8.4,.16,-9.75),(5.0,.16,.45),(.34,.12,.07)); g.box((s*8.4,.33,-9.75),(4.86,.02,.33),(.10,.065,.04))
rng=np.random.default_rng(5)
for s in(-1,1):
    for i in range(17): x=s*(3.6+i*.60); r=.11*rng.uniform(.85,1.2); g.lathe((x,.0,-9.05),[(0,0),(r,.0),(r*1.05,r*.6),(r*.7,r*1.15),(0,r*1.3)],(.82,.81,.77),8)
# 圍牆與營門
for a,b in((-34,-3.9),(3.9,34)):
    g.box(((a+b)/2,1.25,20),((b-a)/2,1.25,.12),WHT,0,False); g.box(((a+b)/2,.45,20),((b-a)/2,.45,.14),GRN,0,False); g.box(((a+b)/2,2.54,20),((b-a)/2,.05,.18),(.66,.64,.58))
for s in(-1,1): g.box((s*3.55,1.75,20),(.38,1.75,.38),WHT); g.box((s*3.55,3.56,20),(.46,.07,.46),(.62,.60,.54)); g.box((s*3.55,.45,20),(.39,.45,.39),GRN)
# 崗哨亭（紅白斜紋用貼圖）
sx,sz=5.15,21.1
for dx in(-.72,.72):
    for dz in(-.72,.72): g.box((sx+dx,1.25,sz+dz),(.055,1.25,.055),WHT)
g.box((sx,.55,sz-.72),(.72,.55,.04),WHT); g.box((sx-.72,.55,sz),(.04,.55,.72),WHT); g.box((sx+.72,.55,sz),(.04,.55,.72),WHT); g.box((sx,1.10,sz-.72),(.78,.03,.08),STL); g.box((sx,2.62,sz),(.98,.10,.98),GRN); g.box((sx,2.78,sz),(.70,.07,.70),GRN); g.box((sx,.04,sz),(.85,.04,.85),(.45,.43,.40))
g.lathe((-3.0,0,21.2),[(.10,0),(.10,1.0),(0,1.02)],STL,12)  # 橫桿基座
# 籃球架
g.lathe((10.8,0,8.5),[(.09,0),(.08,3.2),(0,3.2)],STL,12); g.box((10.3,3.0,8.5),(.55,.045,.045),STL); g.box((9.75,3.35,8.5),(.03,.52,.90),WHT)
# 旗座、擴音器柱
g.lathe((-1.75,0,-3.55),[(0,0),(.26,.0),(.26,.05),(.06,.10),(.032,.14),(.032,.55),(0,.55)],STL,18); g.lathe((-7.6,0,-7.6),[(.07,0),(.055,4.4),(0,4.4)],STL,12)
for a in(-.7,.6): 
    c=(-7.6+.25*math.sin(a),4.25,-7.6+.25*math.cos(a)); g.box(c,(.19,.15,.16),(.55,.56,.55),a); g.box((c[0]+.17*math.sin(a),c[1],c[2]+.17*math.cos(a)),(.24,.19,.03),(.62,.62,.60),a); g.box((c[0]+.205*math.sin(a),c[1],c[2]+.205*math.cos(a)),(.20,.15,.006),DK,a)
v,f,c=g.arr(); print('camp',v.shape,f.shape); gm=np.zeros(len(v),bool)
for a,b in gnd: gm[a:b]=1
np.savez(B2+'camp_raw.npz',v=v,f=f,c=c,g=gm)
