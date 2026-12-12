# Related Work (English table, ready to paste)

> 表内英文可直接进 IEEE 稿；引用编号按正文出现顺序重排。中文说明在文末。

| # | Work | Core idea | Strength | Limitation | Relation to this work |
| --- | --- | --- | --- | --- | --- |
| 1 | Sivic & Zisserman, ICCV 2003 | Local features + bag of visual words | Simple, scalable | No spatial verification; quantization loss | Used as the CPU-only baseline in our A1 |
| 2 | Philbin et al., CVPR 2007 | BoW + spatial verification | Accurate, interpretable | Slow; hand-crafted | Our SIFT+RANSAC re-ranker follows this line |
| 3 | Jégou et al., CVPR 2010 | VLAD aggregation | Compact, stronger than BoW | Still hand-crafted; no semantics | Referenced as an aggregation-layer alternative |
| 4 | Tolias et al., ICLR 2016 | R-MAC: multi-scale regional max-pooling | Robust to scale and translation | Multi-scale proposals are expensive | Direct ancestor of our 2x2 regions; we use a single forward pass |
| 5 | Radenović et al., TPAMI 2018 | GeM pooling + whitening | Strong global descriptor | Requires training; global pooling still loses small objects | Shows pooling is a mature lever |
| 6 | Oquab et al., TMLR 2024 | DINOv2 self-supervised ViT features | Strong transfer, no fine-tuning | Heavier; still global | Used only as a sensitivity check (E2) |
| 7 | Kirillov et al., ICCV 2023 | Segment Anything (class-agnostic masks) | Can isolate the object | Compute-heavy; needs prompts | Future work: mask pooling |
| 8 | Choi et al., WACV 2026 | Patchify: patch-wise retrieval + LocScore | Spatially grounded, training-free | Larger index; patch selection | Our regions are a minimal version; LocScore is a future metric |
| 9 | Meivar et al., arXiv 2610.11489, 2026 | Diagnoses object-to-image ratio mismatch | Causal decomposition; training-free fixes | Synthetic Objaverse renders; query-side focus | Closest work; we test on real cluttered photos with human GT |

## Synthesis paragraph (skeleton)

- The first line pushes local features with geometric verification to its limit [1, 2], but the descriptors remain hand-crafted and recall collapses on smooth or printed objects.
- The second line improves robustness with stronger global representations or regional pooling [3–6]; the cost is training or index size, and **global pooling averages away small objects**, which is precisely why regional methods [4, 8] exist.
- Recent work asks where the failure comes from [9], but the evidence is mainly synthetic; **we differ by using real cluttered photos, human-verified relevance judgments, and a single 2x2 protocol that compares query-side and gallery-side interventions**.

## Positioning sentence

> Unlike [9], which isolates object-to-image ratio on rendered objects, we measure it on real cluttered photos with human-verified relevance judgments, and we compare query-side and gallery-side interventions under the same protocol.

## 中文说明

- 表里“Relation”一列是审稿人最想看的：不要只列文献，要说明“它和你的差别”。
- 引用格式：IEEE 数字引用；arXiv 写 “arXiv:2610.11489, 2026”；WACV 写 “in Proc. WACV, 2026”。
- 不要写“outperform SOTA”，我们没跑 SOTA。
