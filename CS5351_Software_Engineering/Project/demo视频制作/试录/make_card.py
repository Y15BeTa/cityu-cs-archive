
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440
BG = (11, 15, 20)
FG = (232, 238, 244)
DIM = (138, 150, 163)
ACC = (120, 200, 255)
WARN = (255, 176, 92)
OK = (140, 220, 150)

MENLO = "/System/Library/Fonts/Menlo.ttc"
def f(size, bold=False):
    return ImageFont.truetype(MENLO, size, index=1 if bold else 0)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

L = 200
d.text((L, 130), "Synthetic offline regression  |  same input, two revisions", font=f(52, True), fill=FG)
d.text((L, 205), "archived run logs, 2026-11-24  |  no real model calls", font=f(38), fill=DIM)

d.line((L, 280, W - L, 280), fill=(45, 55, 68), width=3)

d.text((L, 330), "Input: one synthetic B response, the same evidence ID sent twice,", font=f(44), fill=ACC)
d.text((L, 390), "with valid diagnostics for one answer attempt.", font=f(44), fill=ACC)

y = 500
d.text((L, y), "Revision", font=f(40), fill=DIM)
d.text((L + 820, y), "Draft result", font=f(40), fill=DIM)
d.text((L + 1560, y), "Attempts", font=f(40), fill=DIM)
d.line((L, y + 62, W - L, y + 62), fill=(45, 55, 68), width=3)

y1 = 600
d.text((L, y1), "#43  c36ad0bf   before", font=f(56, True), fill=FG)
d.text((L + 820, y1), "RESULT_SHAPE_INVALID", font=f(56), fill=WARN)
d.text((L + 1560, y1), "lost", font=f(56), fill=WARN)

y2 = y1 + 110
d.text((L, y2), "#50  8f086667   after", font=f(56, True), fill=FG)
d.text((L + 820, y2), "RESULT_SHAPE_INVALID", font=f(56), fill=WARN)
d.text((L + 1560, y2), "1", font=f(56), fill=OK)

d.line((L, 900, W - L, 900), fill=(45, 55, 68), width=3)

d.text((L, 950), "Same behaviour: both revisions reject the malformed response.", font=f(46), fill=FG)
d.text((L, 1020), "Different behaviour: after the repair the failure is still traceable.", font=f(46), fill=FG)
d.text((L, 1120), "Module D  |  CS5351 Group 7  |  PaperTrace", font=f(38), fill=DIM)

out = "/Users/user/Documents/CS5351/Project/demo视频制作/试录/D_comparison_card.png"
img.save(out)
print("saved", out, os.path.getsize(out))
