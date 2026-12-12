# -*- coding: utf-8 -*-
"""配音一键处理：把 配音/原始 里的录音规范成 48k 单声道、-16 LUFS、首尾裁剪，
并用本地 ASR 核对每句是否读到，输出 配音/核对记录.csv。

用法：
  python3 剪辑/ingest_voice.py            # 处理 原始/ 下全部文件
  python3 剪辑/ingest_voice.py S6         # 只处理 S6 开头的文件
"""
import os, re, sys, csv, subprocess
D='/Users/user/Documents/CS5351/Project/demo视频制作'
RAW=os.path.join(D,'配音','原始'); OUT=os.path.join(D,'配音','处理后')
MAN=os.path.join(D,'配音','句子清单.csv'); LOG=os.path.join(D,'配音','核对记录.csv')
HEX='/Applications/Hex.app/Contents/MacOS/hex'
FF='/opt/homebrew/bin/ffmpeg'; FP='/opt/homebrew/bin/ffprobe'
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def dur(p):
    return float(subprocess.run([FP,'-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip() or 0)

def norm(src, dst):
    af=('silenceremove=start_periods=1:start_silence=0.2:start_threshold=-45dB,'
        'areverse,silenceremove=start_periods=1:start_silence=0.3:start_threshold=-45dB,areverse,'
        'afftdn=nr=12,loudnorm=I=-16:TP=-1.5:LRA=11')
    subprocess.run([FF,'-y','-loglevel','error','-i',src,'-af',af,'-ac','1','-ar','48000','-c:a','pcm_s16le',dst],check=True)
    return dur(dst)

def transcribe(p):
    if not os.path.exists(HEX): return ''
    r=subprocess.run([HEX,'transcribe',p],capture_output=True,text=True)
    return r.stdout.strip()

def load_manifest():
    if not os.path.exists(MAN): return {}
    rows=list(csv.DictReader(open(MAN,encoding='utf-8-sig')))
    m={}
    for r in rows: m.setdefault(r['segment'],[]).append(r)
    return m

def overlap(sentence, transcript):
    w=[x.lower() for x in re.findall(r"[A-Za-z0-9']+", sentence)]
    t=set(x.lower() for x in re.findall(r"[A-Za-z0-9']+", transcript))
    if not w: return 0.0
    return sum(1 for x in w if x in t)/len(w)

targets=sys.argv[1:]
files=sorted(f for f in os.listdir(RAW) if f.lower().endswith(('.wav','.m4a','.mp3','.caf')))
if targets: files=[f for f in files if any(f.startswith(t) for t in targets)]
if not files:
    print('配音/原始/ 下没有新录音。把录音丢进去再运行本脚本。'); sys.exit(0)
man=load_manifest()
rows=[]
for f in files:
    base=os.path.splitext(f)[0]
    dst=os.path.join(OUT, base+'.wav')
    d=norm(os.path.join(RAW,f), dst)
    seg=base.split('-')[0].split('_')[0]
    text=transcribe(dst)
    exp=man.get(seg,[])
    print(f'\n== {base}  {d:.1f}s  -> 处理后/{base}.wav')
    if text: print('   转写：', text[:120])
    for r in exp:
        score=overlap(r['text'], text) if text else 0.0
        verdict='读到' if score>=0.6 else ('部分' if score>=0.35 else '未读到/待确认')
        rows.append([r['sentence_id'], base, verdict, f'{score:.2f}', text[:160]])
        print(f"   {r['sentence_id']}  {verdict:8s} {score:.2f}  {r['text'][:60]}")
with open(LOG,'w',encoding='utf-8-sig',newline='') as fh:
    w=csv.writer(fh); w.writerow(['sentence_id','文件','结论','词覆盖率','转写'])
    w.writerows(rows)
print('\n核对记录 ->', LOG)