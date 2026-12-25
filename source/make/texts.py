# 招牌、罐頭標籤等貼圖
from PIL import Image,ImageDraw,ImageFont; import numpy as np,random
S='/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'; Sb='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'; H='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; B='/home/claude/game/build/'
import os; S=S if os.path.exists(S) else Sb
F=lambda p,s:ImageFont.truetype(p,s,index=3)
def mid(d,xy,t,f,c,sp=0):
    if sp:
        w=sum(d.textlength(ch,font=f)+sp for ch in t)-sp; x=xy[0]-w/2
        for ch in t: d.text((x,xy[1]),ch,font=f,fill=c,anchor='lm'); x+=d.textlength(ch,font=f)+sp
    else: d.text(xy,t,font=f,fill=c,anchor='mm')
# 一張圖集 1024x1024：橫匾、名字橫幅、直聯×2
im=Image.new('RGB',(1024,1024),(20,18,18)); d=ImageDraw.Draw(im)
d.rectangle((0,0,1023,170),fill=(24,22,24)); d.rectangle((8,8,1015,162),outline=(190,150,70),width=5); mid(d,(512,82),'陳公歡喜老先生　告別式',F(S,80),(236,230,214))
d.rectangle((0,180,1023,380),fill=(232,226,210)); d.rectangle((10,190,1013,370),outline=(40,36,34),width=6); mid(d,(512,278),'音容宛在',F(S,140),(24,20,20),46)
for i,t in enumerate(('一生歡喜留人間','滿堂淚眼送君行')):
    x=i*200; d.rectangle((x,390,x+190,1023),fill=(228,222,206)); d.rectangle((x+8,398,x+182,1015),outline=(40,36,34),width=4)
    for k,ch in enumerate(t): d.text((x+95,446+k*86),ch,font=F(S,74),fill=(24,20,20),anchor='mm')
# 奠字圓牌、鐘面、花籃緞帶
d.ellipse((420,400,660,640),fill=(236,232,220),outline=(40,36,34),width=8); mid(d,(540,516),'奠',F(S,150),(24,20,20))
d.ellipse((690,400,930,640),fill=(240,238,230),outline=(20,20,20),width=12)
import math
for h in range(12): a=h*math.pi/6; d.line((810+100*math.sin(a),520-100*math.cos(a),810+(82 if h%3 else 74)*math.sin(a),520-(82 if h%3 else 74)*math.cos(a)),fill=(20,20,20),width=5 if h%3 else 9)
d.rectangle((420,660,1023,760),fill=(236,234,226)); mid(d,(720,708),'駕鶴西歸　親友敬輓',F(Sb,54),(30,26,26))
d.rectangle((420,770,1023,1023),fill=(240,238,232)); d.rectangle((430,780,1013,1013),outline=(60,50,46),width=3); mid(d,(720,840),'司 儀',F(Sb,80),(30,26,26))
im.save(B+'signs.jpg',quality=88)
# 罐頭標籤：三種，每種一條（環繞）
im=Image.new('RGB',(1024,512),(200,200,200)); d=ImageDraw.Draw(im)
for i,(bg,fg,t,sub,acc) in enumerate(((( 214,44,34),(255,240,190),'土豆麵筋','古早味',(250,200,40)),((250,196,30),(150,30,20),'旺來鳳梨','大片切',(60,140,50)),((40,120,70),(255,250,220),'蔭瓜','配稀飯',(240,190,40)))):
    y=i*170; d.rectangle((0,y,1023,y+169),fill=bg); d.rectangle((0,y,1023,y+16),fill=(214,214,210)); d.rectangle((0,y+153,1023,y+169),fill=(214,214,210)); d.rectangle((0,y+18,1023,y+26),fill=acc); d.rectangle((0,y+143,1023,y+151),fill=acc)
    for x in (256,768): d.ellipse((x-150,y+34,x+150,y+136),fill=acc); mid(d,(x,y+78),t,F(H,66 if len(t)>2 else 84),bg if i!=1 else (255,255,250)); d.text((x+176,y+84),sub,font=F(H,30),fill=fg,anchor='lm')
im.save(B+'cans.jpg',quality=88)
