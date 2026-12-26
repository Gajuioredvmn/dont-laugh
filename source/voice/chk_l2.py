import sys,re,difflib,os,json; from asr import hear,pit; from script2 import L; from pypinyin import lazy_pinyin as py
N=lambda s:re.sub(r'\[.*?\]|[^\u4e00-\u9fff]','',s); ids=set(sys.argv[1].split(',')) if len(sys.argv)>1 else None
P=json.load(open('pick2.json')) if os.path.exists('pick2.json') else {}
for x in L:
    if ids and x['id'] not in ids: continue
    R=[]
    for sd in (1,2,3,4,5):
        f=f"out/{x['id']}_{sd}.wav"
        if not os.path.exists(f): continue
        t,l=hear(f); a,b=py(N(x['t'])),py(N(t).replace('38','三十八')); r=difflib.SequenceMatcher(None,a,b).ratio(); p=pit(f); n=max(2,len(a)); rt=p[2]/n
        sc=r-.25*max(0,rt-.50); R.append((round(sc,2),sd,round(r,2),round(p[2],1),int(p[0]),N(t)))
    if not R: continue
    R.sort(reverse=True); json.dump(P,open('pick2.json','w')); P[x['id']]=R[0][1]; print('  ' if R[0][0]>.80 else '!!',x['id'],N(x['t']),'|',*R,flush=True)
json.dump(P,open('pick2.json','w'))
