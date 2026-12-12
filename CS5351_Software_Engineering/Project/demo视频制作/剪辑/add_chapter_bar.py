
# -*- coding: utf-8 -*-
"""块状章节进度条：每章一个色块，文字居中嵌在块内，已播放部分实心。
用法: python3 add_chapter_bar.py <in.mp4> <out.mp4> [总秒数=600]
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

FF = "/opt/homebrew/bin/ffmpeg"
W, H = 1920, 1080
BAR_H = 46
FONT = "/System/Library/Fonts/SFNSRounded.ttf"
FONT_VARIATION = "Bold"
FONT_SIZE = 27

# (起始秒, 结束秒, 标签)
def _load_timeline():
    """从 timeline.csv 读取段落起止，章节边界自动跟随，改时长后无需改这里的数字。"""
    import csv, pathlib
    p = pathlib.Path(__file__).parent / "timeline.csv"
    rows = []
    with open(p, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            def s(t):
                m, sec = t.split(":"); return int(m) * 60 + int(sec)
            rows.append((r["seg"], s(r["start"]), s(r["end"])))
    return rows

_TL = _load_timeline()
_START = {seg: st for seg, st, _ in _TL}
TOTAL = _TL[-1][2]

CHAPTERS = [
    (0,           _START["S03"], "01  Baseline"),
    (_START["S03"], _START["S09"], "02  Modules, with and without"),
    (_START["S09"], _START["S10"], "03  Engineering"),
    (_START["S10"], TOTAL,        "04  Traceability & governance"),
]
EMPTY = (35, 46, 58, 205)     # 未播放底色（提亮，更清透）
PLAYED = (76, 143, 191, 245)  # 已播放底色（白字对比 3.51:1）
SEP = (11, 15, 20, 190)
TXT = (255, 255, 255, 246)

def font(sz):
    f = ImageFont.truetype(FONT, sz)
    if FONT_VARIATION:
        try:
            f.set_variation_by_name(FONT_VARIATION)
        except Exception:
            pass
    return f

def seg_x(t): return int(t / TOTAL * W)

def block_layer(style, seps=False):
    im = Image.new("RGBA", (W, BAR_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (a, b, _) in enumerate(CHAPTERS):
        x0, x1 = seg_x(a), seg_x(b)
        d.rectangle([x0, 0, x1 - 1, BAR_H], fill=style)
        if seps and i > 0:
            d.line((x0, 0, x0, BAR_H), fill=SEP, width=2)
    return im

def label_layer():
    im = Image.new("RGBA", (W, BAR_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(FONT_SIZE)
    for i, (a, b, txt) in enumerate(CHAPTERS):
        x0, x1 = seg_x(a), seg_x(b)
        tw = d.textlength(txt, font=f)
        tx = x0 + max(10, int((x1 - x0 - tw) / 2))
        d.text((tx, (BAR_H - 24) // 2), txt, font=f, fill=TXT)
        if i > 0:
            d.line((x0, 0, x0, BAR_H), fill=SEP, width=2)
    return im

def main():
    src, dst = sys.argv[1], sys.argv[2]
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else float(TOTAL)
    tmp = tempfile.mkdtemp()
    empty_p = os.path.join(tmp, "empty.png"); played_p = os.path.join(tmp, "played.png"); label_p = os.path.join(tmp, "label.png")
    # 关键：只有静态层画分隔线；流动层不能带，否则线条会随进度扫过画面
    block_layer(EMPTY, seps=True).save(empty_p)
    block_layer(PLAYED, seps=False).save(played_p)
    label_layer().save(label_p)

    fc = []
    fc.append("[0:v][1:v]overlay=0:%d[e]" % (H - BAR_H))
    fc.append("[e][2:v]overlay=x='-%d+%d*t/%f':y=%d:eval=frame[p]" % (W, W, dur, H - BAR_H))
    fc.append("[p][3:v]overlay=0:%d,format=yuv420p[out]" % (H - BAR_H))
    cmd = [FF, "-y", "-loglevel", "error", "-i", src,
           "-loop", "1", "-framerate", "30", "-i", empty_p,
           "-loop", "1", "-framerate", "30", "-i", played_p,
           "-loop", "1", "-framerate", "30", "-i", label_p,
           "-filter_complex", ";".join(fc), "-map", "[out]", "-map", "0:a?",
           "-t", "%f" % dur, "-c:v", "libx264", "-crf", "18", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst]
    subprocess.run(cmd, check=True, timeout=600)
    print("OK ->", dst)

if __name__ == "__main__":
    main()
