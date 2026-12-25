import sys,asyncio,urllib.parse
from playwright.async_api import async_playwright
ARGS=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run','--disable-features=Translate,OptimizationHints,MediaRouter','--disable-default-apps','--disable-extensions','--proxy-server=direct://']
# snap.py 輸出 寬 高 路徑 [路徑...]  → 多張橫排
async def main(out,w,h,*us):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); fs=[]
        for i,u in enumerate(us):
            pg=await b.new_page(viewport={'width':int(w),'height':int(h)}); pg.on('pageerror',lambda e:print('ERR',str(e)[:300])); pg.on('console',lambda m:print('LOG',m.text[:400]) if m.type in('error',) and '404' not in m.text else 0)
            await pg.goto('http://127.0.0.1:8123/'+u)
            try: await pg.wait_for_function("document.title=='ok'",timeout=50000)
            except Exception: print('timeout',u[:60])
            f=f'{out}.{i}.png'; await pg.screenshot(path=f); fs.append(f); await pg.close()
        await b.close()
    from PIL import Image
    ims=[Image.open(f).convert('RGB') for f in fs]; o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(out,quality=88)
if __name__=='__main__': asyncio.run(main(*sys.argv[1:]))
