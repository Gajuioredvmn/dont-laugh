import sys,json; sys.path.insert(0,'/home/claude/tts'); from script import L
d=dict(x.rstrip('\n').split('|',1) for x in open('/home/claude/game/tools/disp.txt',encoding='utf-8') if '|' in x)
json.dump({x['id']:{'t':x['t'].replace('[laughing]',''),'w':x['who'],**({'d':d[x['id']]} if x['id'] in d else {})} for x in L},open('/home/claude/game/build/lines.json','w'),ensure_ascii=False); print(len(L))
