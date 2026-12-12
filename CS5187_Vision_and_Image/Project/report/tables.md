## Table 1 — Controlled benchmark (ResNet18, R@10)

| object height / image height | gray, native | gray, low-res | clutter, native | clutter, low-res |
| --- | --- | --- | --- | --- |
| 0.10 | 0.00 | 0.00 | 0.00 | 0.00 |
| 0.20 | 0.02 | 0.00 | 0.00 | 0.00 |
| 0.35 | 0.64 | 0.02 | 0.24 | 0.02 |
| 0.50 | 0.86 | 0.30 | 0.66 | 0.34 |
| 0.70 | 0.96 | 0.66 | 0.92 | 0.64 |

Overall: mAP 0.392, R@1 0.044, R@10 0.314.

## Table 2 — Real data, fixed judge (50 queries)

| configuration | rate8 (95% CI) | delta vs baseline | top-1 inliers |
| --- | --- | --- | --- |
| global | 0.710 [0.604, 0.804] | — | 54.2 |
| context query | 0.716 [0.602, 0.816] | +0.006 [-0.062, +0.076] vs tight | 71.8 |
| 2x2 regions (gallery) | 0.740 [0.634, 0.834] | +0.030 [+0.002, +0.062] vs global | 57.8 |
| RRF fusion | 0.662 [0.552, 0.760] | -0.048 [-0.076, -0.022] vs global | 55.5 |

## Table 3 — Human-verified ground truth (n=46)

| method | P@10 (95% CI) | mAP@10 |
| --- | --- | --- |
| global | 0.737 [0.646, 0.826] | 0.723 |
| 2x2 regions | 0.791 [0.707, 0.874] | 0.785 |
| paired delta | +0.054 [+0.002, +0.109] | — |

Added-item precision: 0.744 (regions) vs 0.656 (global), 226 items each.

## Table 4 — False-positive taxonomy (104)

| type | count | share |
| --- | --- | --- |
| B appearance / colour-texture match | 71 | 68.3% |
| A same category, different instance | 29 | 27.9% |
| C same print, different copy | 2 | 1.9% |
| D ambiguous | 2 | 1.9% |

By method: global-only 50, regions-only 33, both 21.

## Table 5 — Cost (M5, 16 GB)

| stage | time | note |
| --- | --- | --- |
| similarity matrix | 10.4 ms | 50 x 28,493 x 512 |
| top-40 selection | 130 ms | argsort, 50 queries |
| SIFT+RANSAC re-rank | 7.9 s/query | 40 candidates |
| judge | 1.8 s/query | evaluation only |
| index, global | 84 s / 58 MB | ResNet18, 28,493 |
| index, 2x2 regions | 241 s / 233 MB | single pass |
| index, DINOv2-S | ~540 s / 84 MB | measured |

## Table 6 — Judge calibration (334 candidates, 230 positives)

| threshold | precision | recall | F1 |
| --- | --- | --- | --- |
| 2 | 0.758 | 0.817 | 0.787 |
| 4 | 0.763 | 0.813 | 0.787 |
| 6 | 0.861 | 0.726 | 0.788 |
| 8 | 0.907 | 0.635 | 0.747 |
| 10 | 0.925 | 0.591 | 0.721 |
| 12 | 0.936 | 0.570 | 0.708 |
| 16 | 0.940 | 0.474 | 0.630 |
| 20 | 0.940 | 0.409 | 0.570 |

## Table 7 — Backbone sensitivity (E2, R@10)

| ratio | condition | ResNet18 | DINOv2-S |
| --- | --- | --- | --- |
| 0.10 | gray | 0.00 | 0.00 |
| 0.10 | gray, low-res | 0.00 | 0.00 |
| 0.10 | clutter | 0.00 | 0.00 |
| 0.20 | gray | 0.02 | 0.22 |
| 0.20 | gray, low-res | 0.00 | 0.02 |
| 0.20 | clutter | 0.00 | 0.00 |
| 0.35 | gray | 0.64 | 0.94 |
| 0.35 | gray, low-res | 0.02 | 0.46 |
| 0.35 | clutter | 0.24 | 0.30 |
| 0.50 | gray | 0.86 | 1.00 |
| 0.50 | gray, low-res | 0.30 | 0.80 |
| 0.50 | clutter | 0.66 | 0.58 |
| 0.70 | gray | 0.96 | 1.00 |
| 0.70 | gray, low-res | 0.66 | 0.98 |
| 0.70 | clutter | 0.92 | 0.80 |

Overall R@10: ResNet18 0.314, DINOv2-S 0.380.
