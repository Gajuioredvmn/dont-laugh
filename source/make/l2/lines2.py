import sys,json; sys.path.insert(0,'/home/claude/tts'); from script2 import L
json.dump({x['id']:{'t':x['d'],'w':x['who']} for x in L},open('/home/claude/game/build2/lines.json','w'),ensure_ascii=False); print(len(L))
