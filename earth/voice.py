import json, subprocess, wave, numpy as np, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
V=os.environ.get('PIPER_VOICE', os.path.join(HERE, 'voices', 'en_US-ryan-high.onnx'))
S=json.load(open('script.json'))
only=[int(x) for x in sys.argv[1:]] or range(len(S))
for i in only:
    subprocess.run(['python3','-m','piper','-m',V,'-f',f'audio/vo{i}.wav','--length-scale','1.12','--sentence-silence','0.55'],input=S[i].encode(),check=True,capture_output=True)
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=2)
try: W=json.load(open('audio/words.json'))
except Exception: W=[None]*len(S)
for i in only:
    w=wave.open(f'audio/vo{i}.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    sr=w.getframerate(); a16=np.interp(np.arange(0,len(a)*16000/sr)*sr/16000,np.arange(len(a)),a).astype(np.float32)
    segs,_=m.transcribe(a16,language='en',word_timestamps=True)
    W[i]=[{'w':x.word.strip(),'s':x.start,'e':x.end} for s in segs for x in s.words]
    print(i, round(len(a)/sr,1), ' '.join(x['w'] for x in W[i]), flush=True)
json.dump(W,open('audio/words.json','w'))
