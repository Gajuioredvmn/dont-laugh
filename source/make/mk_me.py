import sys; sys.path.insert(0,'/home/claude/game/tools')
from chars import *; import bodies,cv2
# 西裝也輸出（遮蔽）
def dump(path,v,f,c,extra=None,mat=0,k=40,far=8,bias=.08):
    n=sdf.normals(v.astype(np.float64),f); tr=[v[f].astype(np.float32)]+([extra.astype(np.float32)] if extra is not None else []); s_=rs.EmbreeScene(); TriangleMesh(s_,np.concatenate(tr)); rng=np.random.default_rng(1); z=rng.normal(size=(k,3)); z/=np.linalg.norm(z,axis=1,keepdims=True); s=np.zeros(len(v),np.float32)
    for r in z:
        d=n+r*.98; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); h=s_.run((v+n*bias).astype(np.float32),d.astype(np.float32),query='DISTANCE'); s+=np.clip(h/far,0,1)
    a=s/k; lo=v.min(0);hi=v.max(0); js=dict(n=len(v),lo=lo.tolist(),hi=hi.tolist(),p=b64(np.round((v-lo)/(hi-lo)*65535).astype(np.uint16)),i=b64(f.astype(np.uint16 if len(v)<65536 else np.uint32)),c=b64((np.clip(c,0,1)**.5*255).astype(np.uint8)),a=b64((a*255).astype(np.uint8))); json.dump(js,open(path,'w')); print(path,len(v),len(f),os.path.getsize(path)//1024,'KB')
if __name__=="__main__":
    def warp(p):
        p=p.copy(); 
        # 誇張：臉頰圓、鼻子大一點、眼睛大一點、耳朵大
        for s in(-1,1):
            p+=fall(p,(s*5.0,-2.2,7.5),(5,5.2,7))[:,None]*np.array([s*.75,0,.25])
            c=np.array([s*3.12,3.6,8.0]); w=fall(p,c,(3.6,3.4,5))[:,None]; p=p+(p-c)*w*np.array([.17,.24,.10])
            e=np.array([s*7.2,2,.8]); w=fall(p,e+np.array([s*1.6,0,0]),(3.2,6,5))[:,None]; p=p+w*np.array([s*.55,0,.15])+(p-e)*w*.16
        c=np.array([0,-.2,11.6]); w=fall(p,c,(3.0,3.4,3.6))[:,None]; p=p+(p-c)*w*np.array([.26,.14,.18])
        p+=fall(p,(0,-3.4,10.5),(4.8,2.6,4))[:,None]*np.array([0,0,0]) ; c=np.array([0,-3.4,9]); w=fall(p,c,(5.2,3.2,5))[:,None]; p=p+(p-c)*w*np.array([.20,.06,.0])
        return p
    c=coef(4,1.15)+ASIA*.25; me=Char('me',c,warp,1.12,(.80,.585,.455))
    hc=(.030,.024,.021)
    brows(me,hc,1.05,30,1.35)
    lashes(me,(.02,.016,.014),.40,15)
    def style(p,az,rng):
        x,y,z=p; a=abs(az); cr=np.array([1.2,13.2,-4.5]); d=p-cr; d=d/np.linalg.norm(d)
        if y>7.5 and z>-1.5:                 # 頭頂往前往旁邊的瀏海
            l=4.6+1.4*np.clip((z-2)/7,0,1)+rng.uniform(-.6,.6); return l,np.array([.55+.25*np.sin(x*1.3),-.35,1.0])*1.0+d*.5,.46,1.12
        if a>52 and y<6.5 and z>-4: return 2.0+rng.uniform(-.3,.4),np.array([np.sign(x)*.1,-1,-.35]),.18,.62
        if z<=-1.5 and y>4: return 4.2+rng.uniform(-.5,.5),d+np.array([0,-.4,-.3]),.30,1.05
        return 2.6,np.array([0,-1,-.1]),.18,.8
    top=lambda p,az,rng:None if (abs(az)>50 and p[1]<7.0 and p[2]>-6) else style(p,az,rng)
    side=lambda p,az,rng:(1.9+rng.uniform(-.3,.4),np.array([np.sign(p[0])*.1,-1,-.30]),.16,1.) if (abs(az)>44 and p[1]<8.2) else None
    print('locks',hair(me,hc,top,230,2,.66,7,6,.5),hair(me,hc,side,420,5,.36,5,5,.5))
    sv,sf,sc=bodies.suit().out(); np.savez('/home/claude/game/build/suit_me.npz',v=sv,f=sf,c=sc)
    V,T=export(me,'/home/claude/game/build/me.json',1.,.34,56,extraT=sv[sf],front=False)
    A,B=paint(me,1024,age=.0,stub=.10,hairc=hc,hoff=-.25,brow=hc,blush=.55,mole=[(2.9,-1.1,.16)],lip=(.60,.34,.29),lipk=.85)
    cv2.imwrite('/home/claude/game/build/me_a.jpg',A[...,::-1],[1,88]); cv2.imwrite('/home/claude/game/build/me_b.jpg',B[...,::-1],[1,90])

    dump("/home/claude/game/build/suit_me.json",sv,sf,sc,me.P[ALLT])
