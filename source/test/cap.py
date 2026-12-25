import asyncio,sys,json
from playwright.async_api import async_playwright
HERE=__import__('os').path.dirname(__import__('os').path.abspath(__file__));sys.path.insert(0,HERE); from snap import ARGS
from PIL import Image
RUN="""async([ids,extra])=>{const c=G.say&&0;if(!window.__h){window.__h=1;const o=G.say.bind(G);G.say=(k,id,q)=>{window.__id=id;return o(k,id,q)}}for(let i=0;i<30*260;i++){window.__bot&&__bot(1/30);step(1/30);UI.ps=UI.ps.filter(p=>(p.a+=1/30)<p.l);S.prog+=(S.progT-S.prog)*.05;for(let k=0;k<6;k++)await 0;if(window.__id&&ids.includes(window.__id)){const id=window.__id;window.__id=0;for(let j=0;j<extra*30;j++){__bot(1/30);step(1/30);for(let k=0;k<6;k++)await 0}draw(1/60);return id}if(i%900===0)await new Promise(r=>setTimeout(r))}draw(1/60);return 'timeout '+S.st}"""
async def main(out,start,ids,extra='.7',vp='390x844',crop='1'):
    w,h=map(int,vp.split('x')); ids=ids.split(',')
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=True,is_mobile=True); pg=await c.new_page()
        pg.on('pageerror',lambda e:print('ERR',str(e)[:400])); pg.on('console',lambda m:print('LOG',m.text[:300]) if m.type=='error' and '404' not in m.text else 0)
        await pg.add_init_script('window.__manual=true'); await pg.goto('http://127.0.0.1:8123/index.html?keep'); await pg.wait_for_function("window.S0||typeof S!=='undefined'&&S.st==='title'",timeout=120000); await pg.add_script_tag(path=HERE+'/bot.js')
        await pg.evaluate("s=>{document.querySelector('#title').className='';newRun();window.__bot=mkBot({rt:.4,miss:0});(0,eval)(s)}",start); F=[]
        while ids:
            r=await pg.evaluate(RUN,[ids,float(extra)]); print(r,end=' ')
            if r.startswith('timeout'): break
            ids.remove(r); f=f'/tmp/cap{len(F)}.jpg'; await pg.screenshot(path=f,type='jpeg',quality=86); F.append(f)
        await b.close(); print()
    I=[Image.open(f) for f in F]; I=[i.crop((0,0,i.width,int(i.height*float(crop)))) for i in I]; n=min(6,len(I)); r=(len(I)+n-1)//n; W,H=I[0].size; o=Image.new('RGB',(n*W,r*H))
    for k,i in enumerate(I): o.paste(i,((k%n)*W,(k//n)*H))
    s=min(1,2000/o.width); o.resize((int(o.width*s),int(o.height*s))).save(out,quality=85)
asyncio.run(main(*sys.argv[1:]))
