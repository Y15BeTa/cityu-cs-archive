
# -*- coding: utf-8 -*-
"""字幕渲染：单行、无黑条、位置固定，过宽必缩小。"""
import re, os
from PIL import Image, ImageDraw, ImageFont
D = "/Users/user/Documents/CS5351/Project/demo视频制作"
OUT = "/tmp/subburn"
MENLO = "/System/Library/Fonts/Menlo.ttc"
SIZE_MAX, SIZE_MIN = 38, 26
STROKE = 5
BOTTOM = 972
MAX_W = 1760
def font(sz): return ImageFont.truetype(MENLO, sz)
def parse(p):
    out=[]; tc=re.compile(r'(\d+):(\d+):([\d,]+) --> (\d+):(\d+):([\d,]+)')
    for blk in open(p,encoding='utf-8').read().strip().split('\n\n'):
        ls=blk.strip().split('\n')
        if len(ls)<3: continue
        m=tc.match(ls[1])
        a=int(m.group(1))*3600+int(m.group(2))*60+float(m.group(3).replace(',','.'))
        b=int(m.group(4))*3600+int(m.group(5))*60+float(m.group(6).replace(',','.'))
        out.append((a,b,' '.join(ls[2:])))
    return out
def main():
    os.makedirs(OUT, exist_ok=True); n=0
    for fn in sorted(x for x in os.listdir(os.path.join(D,'字幕')) if re.match(r'^S\d\d\.srt$',x)):
        seg="S"+str(int(fn[1:3]))
        for i,(a,b,txt) in enumerate(parse(os.path.join(D,'字幕',fn))):
            im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im)
            sz=SIZE_MAX
            while sz>SIZE_MIN and d.textlength(txt,font=font(sz))>MAX_W: sz-=1
            f=font(sz); w=d.textlength(txt,font=f); x=(1920-w)/2
            y=BOTTOM-sz*1.28
            d.text((x+2,y+3),txt,font=f,fill=(0,0,0,110))
            d.text((x,y),txt,font=f,fill=(255,255,255,255),stroke_width=STROKE,stroke_fill=(0,0,0,210))
            im.save(os.path.join(OUT,f'c_{seg}_{i:02d}.png')); n+=1
    print('rendered',n)
if __name__=='__main__': main()
