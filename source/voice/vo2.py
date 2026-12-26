# 第二關台詞後製
import sys; sys.path.insert(0,'/home/claude/tts')
src=open('/home/claude/game/audio/vo.py',encoding='utf-8').read(); src=src.replace("from script import L","from script2 import L").replace("B='/home/claude/game/build/'","B='/home/claude/game/build2/'").replace("pick.json","pick2.json").replace("('main.js','story.js','close.js','direct.js','core.js','panel.js')","('acts2.js','army.js','drill.js')").replace("x['id'] not in SRC","x['id'] not in SRC and x['id'][:2] not in('s1','s2','s3','s4')").replace("i.startswith('me_')","i.startswith('am_') and i not in LOUD").replace("else 1); y=np.tanh","else 1)*(1.0 if i not in LOUD else 1.12); y=np.tanh")
src="LOUD={'am_08','am_12','am_13','am_14','am_43','am_44','am_50','am_51'}\n"+src.replace("who.setdefault(x['who'],[])","who.setdefault('me2' if x['who']=='me' else x['who'],[])")
exec(src)
