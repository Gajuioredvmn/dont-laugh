# 在瀏覽器裡玩：play.py 輸出 [步驟...]；步驟 = js:... | step:秒 | shot:名字 | tap:x,y
import sys,asyncio,time
from playwright.async_api import async_playwright
HERE=__import__('os').path.dirname(__import__('os').path.abspath(__file__));sys.path.insert(0,HERE); from snap import ARGS
STEP="""async(sec)=>{const n=Math.round(sec*30);for(let i=0;i<n;i++){if(window.__bot)window.__bot(1/30);step(1/30);if(window.__aud)AUD.run(1/30);UI.ps=UI.ps.filter(p=>(p.a+=1/30)<p.l);S.prog+=(S.progT-S.prog)*.05;for(let k=0;k<6;k++)await 0}draw(1/60);return S.st+' '+S.act+' '+S.prog.toFixed(2)+' L'+F.L.toFixed(2)+' x'+S.strikes}"""
import os
async def main(out,*steps):
    w,h=int(os.environ.get('VW','390')),int(os.environ.get('VH','844')); Z=float(os.environ.get('Z','1')); CR=os.environ.get('CR')
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=Z,has_touch=True,is_mobile=True); pg=await c.new_page()
        pg.on('pageerror',lambda e:print('ERR',str(e)[:400])); pg.on('console',lambda m:print('LOG',m.text[:500]) if m.type=='error' and '404' not in m.text else 0)
        await pg.add_init_script('window.__manual=true'); t=time.time(); await pg.goto('http://127.0.0.1:8123/index.html?keep'); await pg.wait_for_function("window.S0||typeof S!=='undefined'&&S.st==='title'",timeout=90000); print('load',round(time.time()-t,1)); fs=[]
        await pg.add_script_tag(path=HERE+'/bot.js')
        for s in steps:
            k,_,v=s.partition(':')
            if k=='js': r=await pg.evaluate('v=>{const r=(0,eval)(v);return r&&typeof r==="object"?null:r}',v); (r is not None and print('js>',str(r)[:int(os.environ.get("JL","600"))]))
            elif k=='wait': await pg.wait_for_function('window.'+v,timeout=120000); r=await pg.evaluate('window.'+v); (r!=1 and print('wait>',r))
            elif k=='file': await pg.add_script_tag(path=v)
            elif k=='act': await pg.evaluate('i=>{document.querySelector("#title").className="";newRun();S.tissue=i>1?1:0;start(i);window.__bot=mkBot({rt:.32,miss:0})}',int(v))
            elif k=='step': print(v,await pg.evaluate(STEP,float(v)))
            elif k=='run':
                q=v.split(','); n=int(q[1]) if len(q)>1 else 0
                for i in range(int(float(q[0])*10)):
                    await pg.evaluate(STEP,0.1)
                    if n and i%n==n-1: f=f'{out}.{len(fs)}.jpg'; await pg.screenshot(path=f,type='jpeg',quality=85); fs.append(f)
            elif k=='clip': q=[float(x) for x in v.split(',')]; f=f'{out}.{len(fs)}.jpg'; await pg.screenshot(path=f,type='jpeg',quality=90,clip=dict(x=q[0],y=q[1],width=q[2],height=q[3])); fs.append(f)
            elif k=='shot': f=f'{out}.{len(fs)}.jpg'; await pg.screenshot(path=f,type='jpeg',quality=85); fs.append(f)
            elif k=='tap': x,y=map(float,v.split(',')); await pg.touchscreen.tap(x,y)
        await b.close()
    if fs:
        from PIL import Image
        ims=[Image.open(f) for f in fs]; ims=[i.crop((0,0,i.width,int(i.height*float(CR)))) for i in ims] if CR else ims; w,h=ims[0].size; n=min(6,len(ims)); r=(len(ims)+n-1)//n; o=Image.new('RGB',(n*w,r*h)); [o.paste(i,((k%n)*w,(k//n)*h)) for k,i in enumerate(ims)]; k=float(os.environ.get('RS','.6')); o=o.resize((int(o.width*k),int(o.height*k))); o.save(out,quality=84)
if __name__=='__main__': asyncio.run(main(*sys.argv[1:]))
