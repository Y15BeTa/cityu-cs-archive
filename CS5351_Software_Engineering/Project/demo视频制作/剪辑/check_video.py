# -*- coding: utf-8 -*-
"""出片自检：时长 / 静默 / 抽帧。用法：python3 check_video.py <成片.mp4> [抽帧数]"""
import re, subprocess, sys, os
FF='/opt/homebrew/bin/ffmpeg'; FP='/opt/homebrew/bin/ffprobe'
def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)
path=sys.argv[1]
n=int(sys.argv[2]) if len(sys.argv)>2 else 12
d=float(run([FP,'-v','error','-show_entries','format=duration','-of','csv=p=0',path]).stdout.strip())
print(f'时长 {d:.2f}s  ({int(d)//60}:{int(d)%60:02d})')
print('  时长检查:', 'PASS' if abs(d-590)<=0.6 else 'FAIL（目标 590s）')
err=run([FF,'-v','error','-i',path,'-af','silencedetect=noise=-45dB:d=1.2','-f','null','-']).stderr
spans=re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', err)
long=[(float(a),float(b)) for a,b in spans if float(b)-float(a)>=1.2]
print(f'  ≥1.2s 静默: {len(long)} 段', 'PASS' if not long else 'FAIL '+str([(round(a,1),round(b-a,1)) for a,b in long[:6]]))
outdir='/tmp/checkframes'; os.makedirs(outdir, exist_ok=True)
for f in os.listdir(outdir): os.remove(os.path.join(outdir,f))
for i in range(n):
    t=d*(i+0.5)/n
    run([FF,'-y','-loglevel','error','-ss',f'{t:.2f}','-i',path,'-frames:v','1',f'{outdir}/f{i:02d}.png'])
print(f'  抽帧 {n} 张 → {outdir}')
print('  逐帧人工确认：终端顶部是否完整、字幕是否压页脚、高亮是否在、有无缩放跳变')