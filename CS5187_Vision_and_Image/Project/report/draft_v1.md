# Diagnosing Cross-Scale Failure in Instance Retrieval: A Controlled Study and a Training-Free Regional Pooling Fix

**[Your Name]**

> Draft v1, 2026-11-19. All numbers verified against `../out/*.json`. Section headings follow the eight parts required on the CS5187 project page. Figure/table tags at the end of each subsection indicate the intended IEEE placement; a page-budget recommendation is appended.

---

## Abstract

Instance retrieval must recognize the same physical object under uncontrolled changes in scale, background, and viewpoint. In an earlier assignment we observed that failures concentrate on small objects in cluttered scenes, but that observation was correlational and offered no control over *why* scale matters. This project separates three candidate causes — object-to-image area ratio, image resolution, and background clutter — in a synthetic benchmark with exact ground truth (1,000 composites), and then tests whether training-free interventions can recover the loss on real cluttered photographs. We find a strong ratio effect (R@10 rises from 0.00 to 0.96 as object height grows from 10% to 70% of the image), a compounding resolution effect, and that background clutter mainly degrades R@1. On real data, query-side reframing (tighter vs. context crop) and rank-level fusion produce no significant gain, while gallery-side 2×2 regional pooling improves a conservative RANSAC-based judge by +3.0 points and a human-verified P@10 by +5.4 points (95% CI [+0.002, +0.109], n=46). The gain is significant on average but driven by a subset of queries. A taxonomy of 104 false positives shows that 68.3% are appearance/colour-texture confusions rather than scale failures. We conclude that scale explains part of why instance search fails, but fixing it is worth only a few points; the remaining errors are instance-level semantic confusion, not resolution.

**Index Terms** — instance retrieval, cross-scale recognition, regional pooling, controlled benchmark, RANSAC verification

---

## 1. Introduction

Instance retrieval asks: given a photograph of an object, find photographs of the *same physical instance* in a large gallery. Unlike category-level recognition, the answer must distinguish two visually similar objects of the same type. The task is hard because the same instance can appear at very different scales, against different backgrounds, and under partial occlusion, while different instances of the same product can be nearly indistinguishable.

In a prior course assignment (A1) we built a retrieval baseline using ResNet-18 features with SIFT+RANSAC re-ranking and achieved 86% top-1 accuracy and 89.8% P@10 on a 28,493-image gallery with 50 queries. Examining the failures revealed a pattern: small objects embedded in cluttered backgrounds were the most likely to be missed. However, that was an observation from a single uncontrolled dataset. Object area ratio, image resolution, and background clutter co-vary in natural photographs, so the A1 data could not tell us which factor actually causes the failure, nor whether a simple fix would help.

This project asks three questions. **Q1:** Is object-to-image area ratio a genuine causal factor in cross-scale retrieval failure, once resolution is controlled? **Q2:** Is changing the query-side framing sufficient to recover the loss? **Q3:** How much can a gallery-side intervention recover, and where does the residual error come from?

Our contributions are threefold. First, we construct a controlled synthetic benchmark that factorially varies scale, resolution, and background with exact ground truth, providing causal evidence that natural photographs cannot. Second, we report a *negative* result honestly: query-side reframing and rank fusion do not improve retrieval, which localises the bottleneck. Third, we combine a human-verified relevance judgement (n=46) with a failure taxonomy to show that most residual errors are semantic, and provide a decision table that practitioners can apply.

*[Placement: page 1; no figure]*

---

## 2. Related Work

We group prior work into four lines and state the pros and cons of each, following the requirement to summarise representative works and their strengths and weaknesses.

**Hand-crafted local features and aggregation.** Bag-of-visual-words with local features [1] is simple and scalable but lacks spatial verification and suffers quantisation loss; adding spatial verification [2] improves accuracy and interpretability at the cost of speed. VLAD [3] gives a more compact aggregate than BoW but remains hand-crafted and semantically weak. These methods form the CPU-only baseline and the SIFT+RANSAC re-ranker of our pipeline.

**Regional and pooled descriptors.** R-MAC [4] uses multi-scale regional max-pooling and is robust to scale and translation, but multi-scale proposals are expensive; GeM [5] is a strong learned global descriptor, yet training is required and global pooling still averages away small objects. Our 2×2 regions are a deliberately minimal, single-forward-pass variant of this regional idea.

**Strong self-supervised representations and segmentation.** DINOv2 [6] offers strong transfer without fine-tuning but is heavier and still produces a global descriptor; Segment Anything [7] can isolate the object but is compute-heavy and needs prompts. We use DINOv2 only as a backbone sensitivity check and leave mask pooling to future work.

**Diagnosing the scale failure.** The closest work to ours is [9], which diagnoses object-to-image ratio mismatch with a causal decomposition and training-free fixes, but validates mainly on synthetic Objaverse renders and emphasises the query side. Patchify [8] provides spatially grounded, training-free patch-wise retrieval with a localisation score, at the cost of a larger index. **Our difference:** we measure the ratio effect on *real cluttered photographs* with human-verified relevance judgements, and compare query-side against gallery-side interventions under one protocol.

Table I summarises these works. The synthesis is that the first line pushes geometric verification to its limit but remains hand-crafted; the second line improves robustness but global pooling still loses small objects, which is why regional methods exist; and the most recent line asks *where* the failure comes from, but with mainly synthetic evidence. We position this project at that gap.

*[Placement: pages 1–2; Table I]*

---

## 3. Description

### 3.1 Pipeline

Figure 1 shows the retrieval pipeline. Two branches feed a shared embedding space. The *query branch* takes a query image with its annotated bounding box, crops the object region, resizes it to 224×224, and encodes it with an ImageNet-pretrained ResNet-18 (final fully-connected layer removed) into a 512-dimensional descriptor, L2-normalised. The *gallery branch* encodes each of the 28,493 gallery images into the same 512-d space, either as a single global descriptor or as four overlapping 2×2 region descriptors. The two branches meet at a cosine-similarity step that retrieves the top-40 candidates; for queries with two boxes, the maximum similarity over boxes is taken. The 40 candidates are then re-ranked by SIFT feature matching with RANSAC geometric verification, and the top-10 are returned.

### 3.2 Configurations under study

We define four retrieval configurations by crossing two factors. On the query side, **tight** uses the bounding-box crop; **context** expands the box by a factor of two. On the gallery side, **global** uses one descriptor per image; **regions** uses 2×2 average pooling on the 7×7 ResNet-18 feature map and takes the maximum similarity over the four region descriptors. We additionally test **RRF fusion**, a rank-level combination of two rankings with no learned parameters.

### 3.3 Evaluation judge

For real data, where no exact ground truth exists, we use geometric verification as a *judge*: a retrieved candidate is counted as a match if its top-1 RANSAC inlier count is at least 8. This threshold was calibrated in A1, where the median inlier count was 13 for true matches and 4 for false ones. On a calibration set of 334 pooled candidates (230 true positives), the judge at t=8 has precision 0.907 and recall 0.635 (F1 0.747); the F1-optimal threshold is t=6 (F1 0.788), but we keep t=8 to favour precision, so a "pass" is almost certainly a true instance. Consequently the resulting rate8 metric is a *conservative lower bound*, and we report human-verified P@10 alongside it. The judge is used **only for evaluation** and never inside the retrieval pipeline.

### 3.4 Synthetic benchmark construction

To separate scale from resolution and clutter, we build a controlled benchmark from 50 clearly segmented query objects. Each object is composited at five object-to-image height ratios (0.10, 0.20, 0.35, 0.50, 0.70), on two backgrounds (uniform grey and real clutter), and at two resolutions (native and a low-resolution condition where the object is downsampled to roughly 15% of its native height before being pasted back), giving 1,000 composites. The positive for each composite is the same object at the same scale and background; the index contains *only* the composites, because the real gallery holds the same objects and would act as unlabelled positives. All composites use fixed JPEG quality and a fixed resize kernel, so measured differences reflect the intended factors rather than compression artefacts.

*[Placement: pages 2–3; Fig. 1 (F0), Fig. 2 (F5), Table I (Related Work)]*

---

## 4. Evaluation

### 4.1 Setup

The real experiments use the A1 data: 28,493 gallery images, 50 queries, and 60 bounding boxes (ten queries have two instances). The 50 queries are sorted by object-to-image ratio r_q and split odd/even into 25 development and 25 test queries; the synthetic benchmark is used only to select the fusion rule, and the test half is never used for tuning. We report R@1, R@10, mAP@10 on the synthetic set with exact ground truth, and rate8 plus human-verified P@10 on the real set. All means carry a 95% bootstrap confidence interval from 1,000 resamples, and paired comparisons use the per-query difference Δ with its own interval. Hardware is an Apple M5 with 16 GB and MPS; latency is measured on the same machine.

### 4.2 Reproducing the baseline

Re-running stage-1 ranking with the cached A1 features reproduces the A1 top-10 ranking for all 50 queries (50/50), confirming that the pipeline has not drifted. This establishes the baseline against which later comparisons are meaningful.

### 4.3 Scale effect on the synthetic benchmark

The synthetic benchmark shows a strong, monotonic scale effect. As object height grows from 0.10 to 0.70 of the image, native-resolution R@10 on the grey background rises from 0.00 to 0.96 (Table II, Fig. 3). Resolution compounds this: at ratio 0.70, low-resolution R@10 falls to 0.66, and at small ratios the two factors stack — at ratio 0.35, native grey R@10 is 0.64 while low-resolution grey is 0.02. Background clutter primarily hurts R@1 (at ratio 0.70, grey R@1 0.80 versus clutter 0.06) and has a smaller effect on R@10. Overall performance is modest (mAP 0.392, R@1 0.044, R@10 0.314), reflecting that most composites place the object well below half the image height.

On the real data, the same direction appears but weaker: r_q correlates with top-1 inlier count at ρ=0.40 (p=0.004), while the tertile means of rate8 are 0.54 / 0.69 / 0.83 from low to high ratio. However, r_q vs. rate8 is not significant (ρ=0.19, p=0.19), and r_q is itself confounded with image area (ρ=−0.46, p<0.001). Texture density (ρ=0.14, p=0.32) and background clutter (ρ=−0.03, p=0.82) show no significant relation to rate8. This motivates the controlled experiment: natural photographs cannot isolate the factor.

### 4.4 Query-side framing does not help

Changing the query crop alone yields no significant improvement (Table III, upper rows). The context crop raises rate8 from 0.710 to 0.716, a Δ of +0.006 with CI [−0.062, +0.076] crossing zero, although it does raise the top-1 inlier mean from 54.2 to 71.8 — more context makes the top match more geometrically stable without converting into top-10 pass rate. RRF fusion of tight and context rankings is slightly worse (0.666, Δ −0.044 [−0.098, +0.016]). We therefore reject the hypothesis that query-side reframing alone is sufficient.

### 4.5 Gallery-side regional pooling gives a small, real gain

Gallery-side 2×2 regional pooling improves the conservative judge from 0.710 to 0.740 (+3.0 points, CI [+0.002, +0.062]), while RRF fusion of global and regional rankings is significantly worse (0.662, Δ −0.048 [−0.076, −0.022]) — rank fusion dilutes a strong signal rather than helping it (Table III, lower rows).

On the human-verified ground truth (n=46, four ambiguous queries excluded), regional pooling raises P@10 from 0.737 [0.646, 0.826] to 0.791 [0.707, 0.874], a paired Δ of +0.054 [+0.002, +0.109] (Table IV). The added items contributed by regions have precision 0.744, versus 0.656 for the items added by global, confirming the gain is not a relabelling artefact. The improvement is nevertheless concentrated: 16 queries improve, 11 worsen, and 19 are unchanged, with a sign test of p=0.44 and only eight queries gaining three or more hits. We therefore describe the effect as *significant on average but driven by a subset of queries*, and show the per-query Δ scatter (Fig. 4) rather than hiding it.

### 4.6 Where the residual errors come from

To understand the remaining ~20% of errors, we labelled all 104 false positives in the pooled top-10 of 22 queries (Table V, Fig. 5). The largest class (71 cases, 68.3%) is *appearance/colour-texture confusion*: objects of different categories pulled together by similar colour or texture (a blue transit card matched to a FedEx box; a gold dragon card to a van Gogh sunflower). Same-category different-instance errors account for 29 cases (27.9%), and the remaining four are printed-copy or ambiguous cases. Regions introduce fewer new errors than global (33 versus 50 exclusive false positives), consistent with its higher P@10. This taxonomy explains why changing framing or adding regions recovers only a few points: the dominant failure occurs at the level of whether the descriptor recognises *identity*, not localisation.

### 4.7 Cost

Table VI reports latency and memory on the same M5 machine. Computing the 50×28,493×512 similarity matrix takes 10.4 ms and top-40 selection 130 ms, but SIFT+RANSAC re-ranking costs 7.9 s per query and is the absolute bottleneck; the judge adds 1.8 s per query but is evaluation-only. Indexing takes 84 s / 58 MB for global features, 241 s / 233 MB for 2×2 regions, and about 540 s / 84 MB for DINOv2-S.

As a backbone sensitivity check only, replacing ResNet-18 with DINOv2-S/14 on the synthetic benchmark raises overall R@10 from 0.314 to 0.380, with large gains on small objects and low-resolution conditions but slight losses on cluttered large objects. We do not claim this as a real-data improvement: the full-gallery DINOv2 embedding was not completed because MPS throughput collapsed late in the run.

*[Placement: pages 3–5; Fig. 3 (F2), Fig. 4 (F6), Fig. 5 (F4), Tables II–VI]*

---

## 5. Summary and Conclusions

### 5.1 Summary

We asked whether cross-scale failure in instance retrieval is caused by object-to-image ratio, resolution, or clutter, and whether training-free interventions can recover it. A controlled synthetic benchmark with exact ground truth shows that ratio is a real factor (R@10 0.00→0.96) and that low resolution compounds it, while clutter primarily harms R@1. On real photographs, query-side reframing and rank fusion do not help; gallery-side 2×2 regional pooling gives a small but significant gain (+5.4 points P@10, n=46). The residual errors are dominated by appearance-based semantic confusion, so the bottleneck is representation, not localisation. The practical lesson is that scale is worth fixing but worth only a few points.

### 5.2 Decision guidance

| Situation | Evidence | Recommendation |
| --- | --- | --- |
| r_q < 0.10 | Synthetic R@10 = 0 | Do not trust top-10; add regions or require manual check |
| 0.10 ≤ r_q < 0.30 | Largest regional gain | Apply 2×2 regional pooling |
| r_q ≥ 0.30, clean background | R@10 0.96–1.00 | Global features suffice |
| r_q ≥ 0.30, cluttered background | Regions drop 0.92→0.80 | Prefer SIFT verification or a stronger backbone |
| Textureless / printed object | Judge recall 0.635 | Do not rely on geometric verification |

### 5.3 Limitations

This study has four limitations. First, it uses a single dataset with 50 queries, so external validity is limited. Second, all interventions are training-free and use a coarse 2×2 partition on a 7×7 feature map; finer adaptive granularity was not evaluated. Third, the human relevance judgements were produced by a single annotator, so they carry individual bias. Fourth, the real-data gain, though significant on average, is driven by a subset of queries and a sign test does not reach significance. These limitations are honest boundaries of the current evidence, not reasons to discard the result.

---

## References

[1] Sivic and Zisserman, "Video Google: a text retrieval approach to object matching in videos," in *Proc. ICCV*, 2003.

[2] Philbin et al., "Object retrieval with large vocabularies and fast spatial matching," in *Proc. CVPR*, 2007.

[3] Jégou et al., "Aggregating local descriptors into a compact image representation," in *Proc. CVPR*, 2010.

[4] Tolias et al., "R-MAC: Regional max-convolution activation for image retrieval," in *Proc. ICLR*, 2016.

[5] Radenović et al., "Fine-tuning CNN image retrieval with no human annotation," *IEEE TPAMI*, 2018.

[6] Oquab et al., "DINOv2: Learning robust visual features without supervision," *TMLR*, 2024.

[7] Kirillov et al., "Segment Anything," in *Proc. ICCV*, 2023.

[8] Choi et al., "Patchify: patch-wise retrieval with localisation score," in *Proc. WACV*, 2026.

[9] Meivar et al., "On the object-to-image ratio mismatch in cross-scale instance retrieval," arXiv:2610.11489, 2026.

---

## Appendix: figure and table placement / page-budget note (not part of the report)

The draft references more figures and tables than a 6-page IEEE paper can hold. Recommended cut for the submitted version:

- **Keep as figures:** Fig. 1 pipeline (F0), Fig. 3 scale curve (F2), Fig. 4 per-query Δ (F6), Fig. 5 failure taxonomy (F4). The benchmark grid (F5) can be reduced to a single-row example strip or moved to a footnote.
- **Keep as tables:** Table I Related Work, Table II synthetic benchmark, Table III real data (merge the query-side and gallery-side blocks into one table), Table IV human-verified P@10, Table VI cost. Fold the judge calibration into a sentence in §3.3 and the backbone sensitivity into a sentence in §4.7 instead of full tables. Table V failure taxonomy can be represented by Fig. 5 plus one sentence.
- **Target six pages:** p1 Title/Abstract/Intro; p2 Related Work + Table I; p3 Description + Fig. 1; p4 Evaluation setup + Fig. 3 + Table II; p5 Tables III/IV + Fig. 4; p6 Fig. 5 + Summary/Conclusions + References.
