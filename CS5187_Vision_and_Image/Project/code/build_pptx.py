"""Build the CS5187 project deck (11 slides, 16:9) with speaker notes."""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT = Path.home() / "Documents/CS5187/Project"
FIG = ROOT / "figs"
OUT = ROOT / "slides/CS5187_Project_YuXXXX.pptx"

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GREY = RGBColor(0x44, 0x44, 0x44)
LIGHT = RGBColor(0x88, 0x88, 0x88)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W = 13.333


def add_slide(title, bullets=None, image=None, image_w=None, notes="", kicker=None, table=None, callout=None):
    s = prs.slides.add_slide(BLANK)
    # accent bar
    bar = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(W), Inches(0.12))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()

    tb = s.shapes.add_textbox(Inches(0.7), Inches(0.35), Inches(W - 1.4), Inches(0.9))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = title
    r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = NAVY
    r.font.name = "Calibri"

    if kicker:
        kb = s.shapes.add_textbox(Inches(0.7), Inches(1.18), Inches(W - 1.4), Inches(0.35))
        kp = kb.text_frame.paragraphs[0]
        kr = kp.add_run(); kr.text = kicker
        kr.font.size = Pt(14); kr.font.color.rgb = LIGHT

    y = 1.62 if not kicker else 1.58
    if bullets:
        bb = s.shapes.add_textbox(Inches(0.75), Inches(y), Inches(W - 1.5), Inches(2.1))
        bf = bb.text_frame; bf.word_wrap = True
        for i, b in enumerate(bullets):
            p = bf.paragraphs[0] if i == 0 else bf.add_paragraph()
            p.space_after = Pt(10)
            r = p.add_run(); r.text = "•  " + b
            r.font.size = Pt(19); r.font.color.rgb = GREY; r.font.name = "Calibri"
        if image:
            y += 2.0

    if image:
        path = FIG / image
        pic = s.shapes.add_picture(str(path), Inches(0), Inches(0), width=Inches(image_w))
        pic.left = Inches((W - image_w) / 2)
        max_h = 7.5 - y - 0.55
        if pic.height > Inches(max_h):
            scale = Inches(max_h) / pic.height
            pic.width = int(pic.width * scale); pic.height = int(pic.height * scale)
            pic.left = Inches((W - pic.width / 914400) / 2)
        pic.top = Inches(y)

    if table:
        rows, cols = len(table), len(table[0])
        shp = s.shapes.add_table(rows, cols, Inches(0.75), Inches(3.35), Inches(11.6), Inches(2.6))
        tbl = shp.table
        for r_i, row in enumerate(table):
            for c_i, val in enumerate(row):
                cell = tbl.cell(r_i, c_i)
                cell.text = val
                for p in cell.text_frame.paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(15)
                        run.font.name = "Calibri"
                        run.font.color.rgb = NAVY if c_i == 0 else GREY
                        run.font.bold = (r_i == 0)

    if callout:
        cb = s.shapes.add_textbox(Inches(0.75), Inches(4.7), Inches(11.6), Inches(1.0))
        cf = cb.text_frame; cf.word_wrap = True
        cp = cf.paragraphs[0]
        cr = cp.add_run(); cr.text = callout
        cr.font.size = Pt(17); cr.font.bold = True; cr.font.color.rgb = NAVY

    # footer
    fb = s.shapes.add_textbox(Inches(0.7), Inches(7.02), Inches(9), Inches(0.3))
    fp = fb.text_frame.paragraphs[0]
    fr = fp.add_run(); fr.text = "CS5187 Vision and Image · Project · YU XXXX"
    fr.font.size = Pt(9); fr.font.color.rgb = LIGHT
    nb = s.shapes.add_textbox(Inches(W - 1.2), Inches(7.02), Inches(0.6), Inches(0.3))
    np_ = nb.text_frame.paragraphs[0]; np_.alignment = PP_ALIGN.RIGHT
    nr = np_.add_run(); nr.text = str(len(prs.slides.__iter__.__self__._sldIdLst))
    nr.font.size = Pt(9); nr.font.color.rgb = LIGHT

    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


add_slide(
    "Diagnosing Cross-Scale Failure in Instance Retrieval",
    bullets=["A controlled study of scale, resolution and clutter",
             "…and a modest training-free fix",
             "YU XXXX · CS5187 Vision and Image · 2026"],
    notes="Good morning. This project asks a simple question: when instance retrieval fails on small objects, is scale really the cause, or just a correlate? I build a controlled benchmark to separate scale from resolution and clutter, then test whether training-free fixes recover the loss on real photos.",
)

add_slide(
    "The problem",
    bullets=["Given a photo of an object, find the same physical instance in 28,493 gallery images",
             "Hard because the same object appears at different scales, backgrounds and viewpoints",
             "…and because two different instances of the same product look almost identical"],
    notes="Instance retrieval is not category recognition: the answer must be the same physical object, not another copy of the same product. That makes it sensitive to scale, background and viewpoint, and it makes same-category confusions the dominant failure mode.",
)

add_slide(
    "What Assignment 1 told us — and what it could not",
    bullets=["A1 baseline: ResNet-18 features + SIFT/RANSAC re-ranking; 86% top-1, 89.8% P@10",
             "Failures concentrated on small objects in cluttered scenes",
             "But that is correlational: ratio, resolution and clutter co-vary in natural photos"],
    notes="In the earlier assignment the failures were clearly concentrated on small objects in cluttered scenes. But the dataset could not tell us which factor causes the failure, or whether a simple fix would help. That is the gap this project addresses.",
)

add_slide(
    "Existing approaches — and where this project sits",
    bullets=["BoW + spatial verification: accurate but hand-crafted and slow",
             "R-MAC / GeM: region or learned pooling — yet global pooling still loses small objects",
             "DINOv2 / SAM: stronger features and masks, heavier compute",
             "Closest work (2026) diagnoses ratio mismatch, but on synthetic renders — we use real photos with human GT"],
    notes="Four lines of prior work matter here. Bag-of-words with spatial verification is accurate but hand-crafted and slow. Regional and learned pooling improve robustness, but global pooling still averages away small objects. Strong self-supervised features and segmentation are heavier. The closest recent work diagnoses the same ratio mismatch, but on synthetic renders; this project measures it on real cluttered photos with human-verified judgements.",
    callout="Our difference: real cluttered photos + human-verified GT + one protocol for both query- and gallery-side fixes.",
)

add_slide(
    "Three questions",
    bullets=["Q1  Is object-to-image ratio a causal factor, once resolution is controlled?",
             "Q2  Is query-side reframing enough to recover the loss?",
             "Q3  How much can a gallery-side intervention recover — and where does the rest come from?"],
    notes="Three questions drive the design. Q1 needs a controlled benchmark. Q2 and Q3 need interventions on real data, with the same protocol so the comparison is fair.",
)

add_slide(
    "Method",
    bullets=["Four configurations: tight / context query × global / 2×2 region gallery",
             "Retrieve top-40 by cosine, re-rank with SIFT+RANSAC, return top-10",
             "RANSAC judge (inliers ≥ 8) is used for evaluation only"],
    image="F0_pipeline.png", image_w=11.6,
    notes="The pipeline is deliberately simple: one ResNet-18 embedding space, cosine retrieval, then SIFT+RANSAC re-ranking. The four configurations cross query framing with gallery encoding. The RANSAC judge is never used inside retrieval — it only measures whether a returned candidate is the same instance.",
)

add_slide(
    "A controlled benchmark",
    bullets=["50 objects × 5 height ratios × 2 backgrounds × 2 resolutions = 1,000 composites",
             "Index contains only composites — every positive is exact",
             "Low-resolution condition downsamples the object to 15% before pasting"],
    image="F5_benchmark_grid.png", image_w=9.8,
    notes="To isolate the factors I composite real objects at five ratios, on a flat and a cluttered background, with a native and a low-resolution variant. The gallery holds only composites, because the real gallery would introduce unlabelled positives. This is what makes the causal claim possible.",
)

add_slide(
    "Scale is real — resolution compounds it",
    bullets=["R@10 rises 0.00 → 0.96 as object height goes from 10% to 70%",
             "At ratio 0.70 low resolution drops to 0.66; at 0.35 it is 0.02 vs 0.64",
             "Clutter mainly hurts R@1: 0.80 vs 0.06 at ratio 0.70"],
    image="F2_scale_benchmark.png", image_w=5.6,
    notes="The effect is large and monotonic. Resolution adds a second loss on top, and the two stack at small ratios. Clutter has a smaller effect on R@10 but a dramatic one on R@1 — the top-1 answer is often a same-category object.",
)

add_slide(
    "Query side does not help; gallery side gives a little",
    bullets=["Query reframing: +0.006 [−0.062, 0.076] — no",
             "RRF fusion: −0.044 and −0.048 — worse",
             "2×2 regions: rate8 +3.0 pt; human P@10 0.737 → 0.791, Δ +0.054 [+0.002, 0.109] (n=46)"],
    image="F3b_regions_real.png", image_w=5.4,
    notes="This is the negative result that localises the bottleneck. Changing the query crop does nothing, and rank fusion actively hurts. Regional pooling on the gallery side gives a small but significant gain on the human-verified ground truth — about five points of P@10.",
)

add_slide(
    "The gain is real but concentrated",
    bullets=["16 queries improve, 11 worsen, 19 unchanged",
             "Sign test p = 0.44; only eight queries gain three or more hits",
             "Report the mean and the distribution — not one without the other"],
    image="F6_delta_per_query.png", image_w=9.6,
    notes="The paired bootstrap says the mean gain is significant, but the sign test does not. The honest reading is that a minority of queries drives the average. I show the per-query distribution rather than hiding it, because the same pattern would appear in any deployment.",
)

add_slide(
    "Where the remaining errors come from",
    bullets=["104 labelled false positives: 68.3% appearance / colour-texture confusion",
             "27.9% same category, different instance; 1.9% same print; 1.9% ambiguous",
             "Regions introduce fewer new errors than global (33 vs 50)"],
    image="F4_fp_taxonomy.png", image_w=9.8,
    notes="This is the key diagnostic. Most errors are not scale failures: they are objects of different categories pulled together by colour or texture. That explains why framing and pooling recover only a few points — the bottleneck is identity, not localisation.",
)

add_slide(
    "Conclusion",
    bullets=["Scale is real, but fixing it is worth only a few points",
             "Residual errors are appearance-driven, so representation is the bottleneck",
             "Practical: below 0.10 do not trust top-10; 0.10–0.30 use regions; cluttered large objects prefer SIFT or a stronger backbone"],
    notes="The practical takeaway is a small decision table. Below a ratio of 0.1 the top-10 is not trustworthy. In the 0.1 to 0.3 band regional pooling pays. For large objects in clutter, regional pooling can hurt, so prefer geometric verification or a stronger backbone. Limitations: one dataset, coarse 2×2 pooling, a single annotator, and a gain driven by a subset of queries.",
    table=[["Situation", "What to do"],
           ["r_q < 0.10", "do not trust the top-10; add regions or a manual check"],
           ["0.10 – 0.30", "apply 2×2 regional pooling"],
           ["≥ 0.30, cluttered", "prefer SIFT verification or a stronger backbone"]],
)

prs.save(str(OUT))
print("saved", OUT, len(prs.slides._sldIdLst), "slides")
