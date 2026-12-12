# -*- coding: utf-8 -*-
"""整段录音 -> 句级时间轴 + SRT。静音检测 + 词数插值 + 长句按逗号拆分。"""
import os, re, sys, csv, json, subprocess
D='/Users/user/Documents/CS5351/Project/demo视频制作'
WAV=os.path.join(D,'配音','处理后'); TL=os.path.join(D,'配音','时间轴'); SUB=os.path.join(D,'字幕')
MAN=os.path.join(D,'配音','句子清单.csv')
FF='/opt/homebrew/bin/ffmpeg'; FP='/opt/homebrew/bin/ffprobe'
os.makedirs(TL,exist_ok=True); os.makedirs(SUB,exist_ok=True)
def dur(p):
    return float(subprocess.run([FP,'-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip() or 0)
def sils(p):
    e=subprocess.run([FF,'-i',p,'-af','silencedetect=noise=-35dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
    return list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)],
                    [float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]))
def fmt(t):
    h=int(t//3600); m=int(t%3600)//60; s=t%60
    return f'{h:02d}:{m:02d}:{s:06.3f}'.replace('.',',')
def chunks(text, maxlen=72):
    parts=re.split(r'(?<=, |; |: )', text)
    out=[]; cur=''
    for p in parts:
        if cur and len(cur)+len(p) > maxlen: out.append(cur.strip()); cur=p
        else: cur+=p
    if cur.strip(): out.append(cur.strip())
    return out
def align(seg):
    wav=os.path.join(WAV,seg+'.wav')
    if not os.path.exists(wav): return None
    rows=[r for r in csv.DictReader(open(MAN,encoding='utf-8-sig')) if r['segment']==seg]
    if not rows: return None
    total=dur(wav); sil=sils(wav)
    start=0.0; end=total
    if sil and sil[0][0] < 0.5: start=sil[0][1]
    if sil and total-sil[-1][0] < 0.7: end=sil[-1][0]
    span=end-start
    words=[max(1,len(r['text'].split())) for r in rows]; tot=sum(words)
    sent=[]; t=start
    for r,w in zip(rows,words):
        d=span*w/tot
        sent.append({'sentence_id':r['sentence_id'],'text':r['text'],'start':round(t,3),'end':round(t+d,3)})
        t+=d
    cues=[]
    for s in sent:
        parts=chunks(s['text'])
        chars=sum(len(x) for x in parts); t=s['start']
        for x in parts:
            d=(s['end']-s['start'])*len(x)/chars
            cues.append({'sentence_id':s['sentence_id'],'text':x,'start':round(t,3),'end':round(t+d-0.04,3)})
            t+=d
    json.dump({'segment':seg,'total':round(total,3),'sentences':sent,'cues':cues},open(os.path.join(TL,seg+'.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    num=int(seg[1:])
    with open(os.path.join(SUB,f'S{num:02d}.srt'),'w',encoding='utf-8') as fh:
        for i,c in enumerate(cues,1):
            fh.write(f"{i}\n{fmt(c['start'])} --> {fmt(c['end'])}\n{c['text']}\n\n")
    return {'seg':seg,'total':total,'n':len(cues),'max':max(c['end']-c['start'] for c in cues),'sil':len(sil)}
for seg in (sys.argv[1:] or ['S'+str(i) for i in range(13)]):
    r=align(seg)
    if r: print(f"{r['seg']:4} {r['total']:6.1f}s  cue {r['n']:2}  最长 {r['max']:4.1f}s  静音 {r['sil']:2}")