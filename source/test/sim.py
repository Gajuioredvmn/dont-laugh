# 模擬玩家從頭玩到尾，量每一段的難度：sim.py 'name:{cfg}' ... [ACTS=0-5] [HARD=1]
import sys,asyncio,time,json,os
from playwright.async_api import async_playwright
HERE=__import__('os').path.dirname(__import__('os').path.abspath(__file__));sys.path.insert(0,HERE); from snap import ARGS
RUN="""async([cfg,a0,a1,hard])=>{document.querySelector('#title').className='';S.hard=hard;window.__tu=cfg.tu||{};newRun();S.seen={};S.cp=0;start(a0);let bot=mkBot(cfg);const out=[];let su=0,cur=a0,mx=0,sum=0,n=0,t0=0,fails=0,strikes=0,T=0,ls=0,why=[],pk=[];const G2=(n)=>document.querySelector(n);const M=80*60*30;Object.assign(TU,cfg.tu||{});for(let i=0;i<M;i++){bot(1/30);step(1/30);UI.ps.length=0;for(let k=0;k<6;k++)await 0;T+=1/30;if(S.watch){su=Math.max(su,S.watch.sus)}if(S.st==='play'){mx=Math.max(mx,F.L);sum+=F.L;n++;if(S.strikes>ls){strikes++;why.push('x'+S.progT.toFixed(2))}ls=S.strikes;if(i%90===0)pk.push(F.L.toFixed(1).slice(1))}
 if(S.act!==cur||S.st==='rel0'||S.st==='rel'){out.push({act:cur,sec:Math.round(T-t0),su:+su.toFixed(2),mx:+mx.toFixed(2),avg:+(sum/n).toFixed(2),fails,strikes,why:why.join(' '),tis:S.tissue,mf:window.__mf,ma:window.__ma,L:pk.join('')});cur=S.act;window.__mf=window.__ma=0;su=0;mx=sum=n=fails=strikes=0;why=[];pk=[];t0=T;ls=0;if(S.st[0]==='r'||cur>a1){Clk.cancel();return out}}
 if(S.st==='boom'&&G2('#fail').className.includes('on')){fails++;why.push(S.why+'@'+S.progT.toFixed(2));ls=0;if(fails>7){out.push({act:cur,stuck:1,why:why.join(' ')});Clk.cancel();return out}G2('#fail').className='sheet';start(S.act,S.cp);bot=mkBot(cfg)}
 if(i%2000===0)await new Promise(r=>setTimeout(r))}return out}"""
async def main(*cs):
    a=os.environ.get('ACTS','0-5').split('-')
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=.5,has_touch=True,is_mobile=True)
        for q in cs:
            nm,_,cf=q.partition(':'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('ERR',str(e)[:300])); pg.on('console',lambda m:print('LOG',m.text[:300]) if m.type=='error' and '404' not in m.text else 0)
            await pg.add_init_script('window.__manual=true'); await pg.goto('http://127.0.0.1:8123/index.html?keep'); await pg.wait_for_function("window.S0||typeof S!=='undefined'&&S.st==='title'",timeout=120000); await pg.add_script_tag(path=HERE+'/bot.js'); t=time.time(); r=await pg.evaluate(RUN,[json.loads(cf),int(a[0]),int(a[-1]),int(os.environ.get('HARD','0'))]); print('──',nm,cf,round(time.time()-t),'s')
            for x in r: print('  ',json.dumps(x,ensure_ascii=False),flush=True)
            await pg.close()
        await b.close()
asyncio.run(main(*sys.argv[1:]))
