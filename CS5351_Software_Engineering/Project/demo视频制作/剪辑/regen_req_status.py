
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""需求状态一键更新：读 requirements.yaml -> 重画 N24 卡 -> 改写 S2/S9 相关旁白行。
用法：python3 剪辑/regen_req_status.py
"""
import os, re, subprocess, collections
from PIL import Image, ImageDraw, ImageFont

REPO = "/Users/user/Documents/CS5351/Project/PaperTrace"
DEMO = "/Users/user/Documents/CS5351/Project/demo视频制作"
CARD = os.path.join(DEMO, "素材", "卡片", "N24_req_status.png")
SCRIPT = os.path.join(DEMO, "脚本_v0.1.md")
MENLO = "/System/Library/Fonts/Menlo.ttc"

def F(s, b=False): return ImageFont.truetype(MENLO, s, index=1 if b else 0)

def counts():
    y = subprocess.run(["git", "-C", REPO, "show", "origin/main:docs/req/requirements.yaml"],
                       capture_output=True, text=True).stdout
    total = len(re.findall(r"^- id:", y, re.M))
    st = collections.Counter(re.findall(r"^\s+implementation_status:\s*([a-z-]+)", y, re.M))
    return total, st.get("implemented", 0), st.get("planned", 0)

def draw(total, impl, planned):
    W, H = 1920, 1080
    BG=(11,15,20); FG=(238,242,247); DIM=(150,162,176); ACC=(120,200,255); WARN=(255,176,92); OK=(126,214,160)
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0,0,12,H], fill=ACC)
    d.text((70,66), "Requirements are data, and the data is honest", font=F(44,True), fill=FG)
    d.text((70,132), "requirements.yaml · validated against req-schema.json on every change.", font=F(21), fill=DIM)
    d.line((70,190,1850,190), fill=(52,64,80), width=2)
    stats=[(str(total),"requirements in the registry",FG),
           (str(impl),"marked implemented",OK),
           (str(planned),"still planned",WARN if planned else OK),
           ("0","without a fit criterion",FG)]
    y=250
    for n,t,col in stats:
        d.text((110,y), n, font=F(84,True), fill=col)
        d.text((300,y+30), t, font=F(32,True), fill=FG)
        y+=160
    im.save(CARD)
    print("N24 ->", total, "total /", impl, "implemented /", planned, "planned")

def sentence(total, impl, planned):
    words = {0:"zero",1:"one",2:"two",3:"three",4:"four",5:"five",6:"six",7:"seven",8:"eight",9:"nine",10:"ten",11:"eleven",12:"twelve",13:"thirteen",14:"fourteen",15:"fifteen",16:"sixteen",17:"seventeen",18:"eighteen",19:"nineteen",20:"twenty",21:"twenty one",22:"twenty two",23:"twenty three",24:"twenty four",25:"twenty five",26:"twenty six",27:"twenty seven"}
    if planned == 0:
        return f"All {words.get(total,total)} are marked implemented today."
    return (f"{words.get(impl,impl).capitalize()} of {words.get(total,total)} are marked implemented today, "
            f"{words.get(planned,planned)} are still planned, and the file says so.")

def patch_script(new_sent):
    c = open(SCRIPT, encoding="utf-8").read()
    pat = re.compile(r"(?:Nineteen of twenty seven are marked implemented today, eight are still planned, and the file says so\.|All [a-z ]+ are marked implemented today\.)")
    if not pat.search(c):
        print("⚠️ 未找到可替换的需求状态句，请手动检查 S9")
        return
    c2 = pat.sub(new_sent, c, count=1)
    open(SCRIPT, "w", encoding="utf-8").write(c2)
    print("S9 句子 ->", new_sent)

if __name__ == "__main__":
    t, i, p = counts()
    draw(t, i, p)
    patch_script(sentence(t, i, p))
    print("下一步：重生成 S9 的音频与字幕，再重烧 S9（旁白变了，其余段不受影响）")
