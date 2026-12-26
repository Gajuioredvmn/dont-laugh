# 組裝：source/src → 最外層的 index.html 和 js/（字型子集內嵌）。素材直接放在最外層，不用搬。
# 用法：python3 source/build.py   要有 fonttools、brotli；改到新的字時還要有 Noto Serif CJK 字型
import os,re,json,base64,shutil,subprocess,sys,glob
R=os.path.dirname(os.path.abspath(__file__))+'/'; D=os.path.dirname(R[:-1])+'/'
html=open(R+'src/index.html',encoding='utf-8').read(); js=['three','film','head','prop','stage','actor','face','audio','ui','core','story','direct','panel','close','camp','drill','acts2','army','main']
chars=set(html)|set(open(R+'build/lines.json',encoding='utf-8').read())|set(open(R+'build/lines2.json',encoding='utf-8').read())
for j in js[1:]: chars|=set(open(R+f'src/{j}.js',encoding='utf-8').read())
chars|=set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz，。！？：；「」、…（）・ ')
key=''.join(sorted(c for c in chars if ord(c)>31)); kf=R+'build/font.key'; wf=R+'build/font.woff2'
if not os.path.exists(wf) or not os.path.exists(kf) or open(kf,encoding='utf-8').read()!=key:
    from fontTools import subset; from fontTools.ttLib import TTCollection
    fp='/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'; fp=fp if os.path.exists(fp) else fp.replace('Black','Bold'); c=TTCollection(fp); i=[k for k,f in enumerate(c.fonts) if 'TC' in f['name'].getDebugName(1)][0]; c.fonts[i].save('/tmp/tc.otf'); subprocess.run(['pyftsubset','/tmp/tc.otf','--text='+key,'--flavor=woff2','--layout-features=','--no-hinting','--desubroutinize',f'--output-file={wf}'],check=True); open(kf,'w',encoding='utf-8').write(key); print('font',len(key),'glyphs',os.path.getsize(wf)//1024,'KB')
b=base64.b64encode(open(wf,'rb').read()).decode(); html=html.replace('/*FONT*/','@font-face{font-family:"Noto Serif TC";font-weight:900;font-display:block;src:url(data:font/woff2;base64,'+b+') format("woff2")}')
html=html.replace('<!--SCRIPTS-->',''.join(f'<script src="js/{j}.js"></script>\n' for j in js)+"<script>boot('').catch(e=>{console.error(e.stack||e);document.querySelector('#load h1').textContent='讀不到檔案，請重新整理'})</script>")
os.makedirs(D+'js',exist_ok=True)
for j in js[1:]: shutil.copy(R+f'src/{j}.js',D+f'js/{j}.js')
open(D+'index.html','w',encoding='utf-8').write(html)
print('好了',len(js),'支程式')
