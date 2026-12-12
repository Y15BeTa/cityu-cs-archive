# 报告骨架（IEEE 双栏，目标 6 页）

> 2026-11-19。数字全部来自 `out/*.json`，图在 `figs/`。**这是骨架与证据映射，不是成稿**；正文请你用自己的话写，尤其 Intro/Discussion。

## 0. 一句话主线

> Scale explains part of why instance search fails, but fixing it is worth only a few points; the remaining errors are appearance-driven, not resolution-driven.

## 1. 页预算与章节

| 页 | 章节 | 内容 | 图表 |
| --- | --- | --- | --- |
| 1 | Title + Abstract + Intro | 问题、A1 观察、本文三个问题 | — |
| 1–2 | Related Work | 8–9 篇，逐项优缺点 | Table 1（可选并入正文） |
| 2–3 | Method | pipeline、四种配置、判官、基准构造 | Fig. 1 pipeline, Fig. 2 基准网格 |
| 3 | Experimental Setup | 数据、指标、划分、CI | — |
| 3–5 | Results | E2 / E3q / E3g+GT / 错误分类 / 成本 | Fig. 3 尺度曲线, Fig. 4 Δ 散点, Table 2, Table 3 |
| 5 | Discussion & Limitations | 为什么只有 5 个点；边界 | — |
| 6 | Conclusion + References | — | — |

## 2. 每节写什么（按段）

### Abstract（150–200 词）
1. 问题：实例检索在目标占比变化时失效。
2. 做法：控制基准（比例 × 分辨率 × 背景）+ 真值判读（n=46）+ 三种 training-free 干预。
3. 结果：比例效应强（R@10 0→0.96）；query 取景无效；gallery 区域池化 +5.4 pt（显著）。
4. 结论：剩余错误 68% 是外观诱导，不是尺度。

### Introduction（4 段）
1. 实例检索的定义与难点（同款不同物、尺度、背景）。
2. A1 的观察：小目标 + 强背景失败；但当时没有控制实验。
3. 本文三问：比例是不是主因？query 侧改取景够不够？gallery 侧值多少？
4. 贡献三条（基准、证伪、真值 + 错误分类）。

### Related Work（按族写，不按时间）
1. BoW / VLAD / R-MAC / GeM：手工与池化路线；优点与“全局池化丢小目标”的局限。
2. Patchify / R-MAC：区域与分块路线；与本文 regions 的关系（我们只做 2×2、单次前向）。
3. O2I mismatch（arXiv 2610.11489）：最接近的工作；差异是我们用真实杂乱场景 + 人工 GT + 融合实验。
4. DINOv2 / SAM：更强表示与分割；我们只把 DINOv2 当敏感性检验。

### Method
1. Pipeline（Fig. 1）：query 裁剪 → ResNet18 → cosine top-40 → SIFT+RANSAC 重排。
2. 四种配置：tight/context × global/regions；RRF 融合定义。
3. 判官：内点 ≥8，阈值来自 A1 标定；明确“判官只用于评估”。
4. 基准构造（Fig. 2）：50 物体 × 5 比例 × 2 背景 × 2 分辨率；正样本定义；为什么索引只含合成图。

### Experimental Setup
数据（28,493 / 50 / 60 框）、划分（25/25 按 r_q）、指标（rate8、P@10、mAP@10、R@10）、统计（paired bootstrap 1000 次）、硬件。

### Results
1. **E2**：Table 2 + Fig. 3；比例单调、低分辨率再降；背景主要伤 R@1。
2. **E3-query**：Table 3 上半；context 不改变 rate8（Δ+0.006, CI 跨 0），但 top-1 内点 54→72；RRF 变差。
3. **E3-gallery + GT**：regions +3.0 pt（代理）、+5.4 pt（真值，显著）；added-item precision 0.744 vs 0.656。
4. **异质性**：Fig. 4；16 好 / 11 差 / 19 平，sign test p=0.44。
5. **错误分类**：Table 4；B 68.3% / A 27.9% / C 1.9% / D 1.9%。
6. **成本**：Table 5；重排 7.9 s/query 是瓶颈；regions +175 MB。

### Discussion
1. 为什么只有 5 个点：错误是外观诱导，区域池化只解决“小目标被平均掉”。
2. 与 O2I 论文一致与不一致的地方。
3. 决策表（5 行）。
4. 局限：单数据集、无训练、真值为单标注者、区域粒度粗（7×7 上 2×2）。

### Conclusion
三句话：比例是真实因素；简单取景不够；剩余错误是语义/外观，需要更好的表示或区域提议。

## 3. Claim → Evidence 映射（写的时候逐条对照）

| Claim | 证据 | 位置 |
| --- | --- | --- |
| 比例是主因之一 | E2 0.1→0.7，R@10 0→0.96 | Table 2, Fig. 3 |
| 分辨率叠加 | 同比例 low-res 0.96→0.66 | Table 2 |
| query 取景不够 | Δ+0.006 [−0.062,+0.076] | Table 3 |
| 融合有害 | Δ−0.048 [−0.076,−0.022] | Table 3 |
| gallery 侧有效 | +3.0 pt 代理；+5.4 pt 真值 | Table 3 |
| 错误是外观驱动 | B 68.3% | Table 4, Fig. 5 |
| 重排是瓶颈 | 7.9 s/query | Table 5 |

## 4. 写作时不要做

- 不要把 rate8 写成 accuracy/P@10。
- 不要只报均值：Δ 的分布必须出现。
- 不要说“outperform SOTA”：没有对比 SOTA。
- 不要把 A1 的句子搬过来：Turnitin 敏感。
