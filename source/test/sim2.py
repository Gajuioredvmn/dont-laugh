# 第二關：模擬玩家從頭玩到尾。sim2.py '名字:{cfg}' ... [ACTS=0-5] [HARD=1]
import sys,asyncio,time,json,os
from playwright.async_api import async_playwright
HERE=__import__('os').path.dirname(__import__('os').path.abspath(__file__));sys.path.insert(0,HERE); from snap import ARGS
RUN="""async([cfg,a0,a1,hard,seen])=>{Clk.cancel();document.querySelector('#title').className='';S.hard=hard;window.__tu=cfg.tu||{};S.lv=2;use(L2G);newRun();S.seen=seen?{sneak:1,stop:1,chin:1,shutm:1,six:1,blow:1,rally:1,fwd:1,ugly:1,mir:1}:{};S.cp=0;start(a0);let bot=mkBot2(cfg);const out=[];let cur=a0,mx=0,sum=0,n=0,t0=0,fails=0,strikes=0,T=0,ls=0,why=[],pk=[],hang=0,lp=-1;const Q=n=>document.querySelector(n);const M=40*60*30;for(let i=0;i<M;i++){bot(1/30);step(1/30);UI.ps.length=0;for(let k=0;k<8;k++)await 0;T+=1/30;if(S.st==='play'){mx=Math.max(mx,F.L);sum+=F.L;n++;if(S.strikes>ls){strikes++;why.push('x'+S.progT.toFixed(2))}ls=S.strikes;if(i%60===0)pk.push(F.L.toFixed(1).slice(1))}
 const key=S.act+'|'+S.progT+'|'+S.st+'|'+(S.duel?S.duel.v.toFixed(1):'');if(key===lp)hang+=1/30;else{hang=0;lp=key}if(hang>70){out.push({HANG:key,teach:S.teach,ask:S.ask,mos:S.mos,st:G.mos.st,eye:S.eye&&S.eye.st,order:S.order&&S.order.k,wr:window.__wl});Clk.cancel();return out}
 if(S.act!==cur||S.st==='chat'||S.st==='boom0'){out.push({act:cur,sec:Math.round(T-t0),mx:+mx.toFixed(2),avg:+(sum/n).toFixed(2),fails,strikes,miss:S.stats.miss||0,sneak:Math.round(S.stats.sneak||0),why:why.join(' '),mf:window.__mf,wr:window.__wl,L:pk.join('')});cur=S.act;window.__mf=0;window.__wl='';mx=sum=n=fails=strikes=0;why=[];pk=[];t0=T;ls=0;if(S.st==='chat'||cur>a1){Clk.cancel();return out}}
 if(S.st==='boom'&&Q('#fail').className.includes('on')){fails++;why.push(S.why+'@'+S.progT.toFixed(2));ls=0;if(fails>6){out.push({act:cur,stuck:1,why:why.join(' ')});Clk.cancel();return out}Q('#fail').className='sheet';start(S.act,S.cp);bot=mkBot2(cfg)}
 if(i%600===0)await new Promise(r=>setTimeout(r))}return out}"""
async def main(*cs):
    a=os.environ.get('ACTS','0-5').split('-')
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=.5,has_touch=True,is_mobile=True)
        pg=await c.new_page(); pg.on('pageerror',lambda e:print('ERR',str(e)[:700],flush=True)); pg.on('console',lambda m:print('LOG',m.text[:900],flush=True) if m.type=='error' and '404' not in m.text else 0)
        await pg.add_init_script('window.__manual=true'); await pg.goto('http://127.0.0.1:8123/index.html?keep'); await pg.wait_for_function("typeof S!=='undefined'&&S.st==='title'",timeout=120000); await pg.add_script_tag(path=HERE+'/bot2.js'); await pg.evaluate("camp().then(()=>window.RDY=1).catch(e=>{window.RDY=e.stack})"); await pg.wait_for_function('window.RDY',timeout=120000)
        for q in cs:
            nm,_,cf=q.partition(':'); t=time.time(); r=await pg.evaluate(RUN,[json.loads(cf or '{}'),int(a[0]),int(a[-1]),int(os.environ.get('HARD','0')),int(os.environ.get('SEEN','0'))]); print('──',nm,cf,round(time.time()-t),'s')
            for x in r: print('  ',json.dumps(x,ensure_ascii=False),flush=True)
        await b.close()
asyncio.run(main(*sys.argv[1:]))
