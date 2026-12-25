import tts,soundfile as sf
T='欸，這個有在錄嗎？紅紅的，有在亮，就是有啦！今天，規矩只有一個，誰先笑，誰就輸！'
D=['七十八岁的台湾老阿公，老人嗓音，沙哑，中气十足，顽皮得意，边笑边讲，抑扬顿挫','八十岁的台湾老人，声音苍老沙哑，活泼搞笑，像在逗小孩，边讲边笑，台湾国语']
for i,s in enumerate((21,22,23,24,25,26)):
    y,sr,dt=tts.say(T,D[i%2],seed=s,maxlen=260); sf.write(f'out/c_go_{s}.wav',y,sr); print(s,f'{len(y)/sr:.1f}s {dt:.0f}s',flush=True)
