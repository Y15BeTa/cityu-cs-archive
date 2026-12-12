from pathlib import Path
import subprocess,wave,json,sys
import numpy as np
ROOT=Path('/Users/user/Documents/CS5187/Project')
SLIDES=ROOT/'slides'; WORK=ROOT/'.slides-build/audio-work'; WORK.mkdir(exist_ok=True)
OUT=SLIDES/'audio_clean'
IDS={1:[573,574],2:[579,581],3:[584,588],4:[590,593,596],5:[597,599,602],6:[603,604,605],7:[612,615,618],8:[620,621,622],9:[623,625,632],10:[634,636,639],11:[642,646,649],12:[651,653,659]}

def load(p):
 with wave.open(str(p),'rb') as w:
  assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==16000
  return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').copy()
def save(p,x):
 with wave.open(str(p),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(x.astype('<i2').tobytes())
def process(page):
 parts=[];logs=[]
 for j,hid in enumerate(IDS[page],1):
  src=Path.home()/f'Library/Application Support/hex/history-audio/{hid}.wav'
  dst=WORK/f'Slide{page:02}_part{j:02}_clean.wav'
  x=load(src);dur=len(x)/16000
  # Start prompt has two brief tones near .2-.4 s. Keep following speech.
  start=.43
  # Reduce tail crop if the endpoint still carries appreciable energy.
  tail=x[-3200:].astype(float)/32768
  tail_db=20*np.log10(np.sqrt(np.mean(tail*tail))+1e-9)
  endcut=.20 if tail_db < -30 else .08
  retained=dur-start-endcut
  af=f'atrim=start={start}:end={dur-endcut},asetpts=PTS-STARTPTS,highpass=f=80,afftdn=nr=6:nf=-40:tn=1:gs=6,afade=t=in:d=0.008,afade=t=out:st={retained-.012}:d=0.012'
  subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-i',str(src),'-af',af,'-c:a','pcm_s16le',str(dst)],check=True)
  y=load(dst);parts.append(y)
  logs.append({'hex_id':hid,'part':j,'original_seconds':dur,'trim_start_seconds':start,'trim_end_seconds':endcut,'raw_tail_rms_dbfs':float(tail_db),'processed_seconds':len(y)/16000,'peak':int(np.max(np.abs(y.astype(np.int32))))})
 pause=np.zeros(4800,dtype=np.int16)
 result=np.concatenate([np.zeros(1600,dtype=np.int16)]+[a for j,p in enumerate(parts) for a in (([p,pause] if j<len(parts)-1 else [p]))]+[np.zeros(2400,dtype=np.int16)])
 final=OUT/f'Slide{page:02}.wav';save(final,result)
 return {'slide':page,'path':str(final),'duration':len(result)/16000,'parts':logs,'filters':'80 Hz highpass, FFT denoise max 6 dB, 8/12 ms fades; no speech synthesis or word replacement','audition_status':'pending_user'}
if __name__=='__main__':
 pages=[int(a) for a in sys.argv[1:]] or list(range(1,13))
 result=[process(i) for i in pages]
 log=WORK/'cleaning_manifest.json'
 old=json.loads(log.read_text()) if log.exists() else []
 merged={x['slide']:x for x in old};merged.update({x['slide']:x for x in result})
 log.write_text(json.dumps([merged[k] for k in sorted(merged)],ensure_ascii=False,indent=2))
 print(json.dumps([{'slide':x['slide'],'seconds':round(x['duration'],3),'cuts':[(p['trim_start_seconds'],p['trim_end_seconds']) for p in x['parts']]} for x in result]))
