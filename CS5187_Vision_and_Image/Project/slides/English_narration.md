# CS5187 English narration

作者：YU XXXX / XXXX。12 页，对应 PPT Notes；只读英文段落，不读 Sources。

建议先试读第 1 页，再逐页录制；停顿或口误时重录当前页即可。读数字时使用下面的英文读法。

## Slide 1 — Diagnosing Cross-Scale Failure in Instance Retrieval

Hello, I am YU XXXX. This project studies why image retrieval fails when an object occupies only a small part of a photograph. I use a controlled benchmark to examine scale, resolution and background clutter. I then compare simple changes to query framing and gallery pooling on real photographs. The main finding is that regional pooling improves average retrieval precision, but the gains vary across queries.

## Slide 2 — The retrieval problem

The task is to retrieve photographs that match a query object from a gallery of twenty-eight thousand, four hundred and ninety-three images. A category match alone may be insufficient, because visually different products can belong to the same category. I manually checked relevance using the visible characteristics of each query. However, the photographs cannot always establish whether two matching objects are the same physical item. This limits how strongly I can claim physical instance identification.

## Slide 3 — Motivation from Assignment 1

My earlier assignment used ResNet-eighteen descriptors with geometric re-ranking. Difficult examples motivated a closer look at small objects in clutter. Natural photographs alone cannot isolate the reason for failure, because object size, image detail and background content can change together. I therefore add a controlled compositing experiment. For the real-gallery comparison, I also distinguish manually assessed retrieval precision from a geometric evaluation proxy.

## Slide 4 — Related work and project scope

Several methods inform this project. R-MAC pools regions from a shared feature map, while GeM learns a pooling rule. Patch-wise Retrieval independently encodes structured patches, which differs from my inexpensive shared-map approach. Meivar examines object-to-image ratio mismatch and reports both controlled synthetic and real retrieval results. My contribution is a smaller diagnostic study using an existing ResNet-eighteen system, controlled composites and manually checked real-gallery errors. I do not claim to introduce regional retrieval or the first real-image study of ratio mismatch.

## Slide 5 — Research questions

The experiments address three questions. First, how does retrieval change when I vary the pasted object's height, background and resolution? Second, does a wider query crop improve the geometric proxy on real photographs? Third, does regional gallery pooling improve manually verified precision? These questions use different evaluation measures, so I interpret their results separately. The controlled experiment supports conclusions within its compositing setup, while the real-gallery comparisons remain exploratory.

## Slide 6 — Retrieval method and evaluation stages

I compare three base settings: a tight query with global gallery pooling, a context query with global pooling, and a tight query with regional pooling. I also test query and gallery rank fusion. The regions come from four overlapping windows on one shared feature map, so each gallery image needs only one forward pass. After cosine retrieval, SIFT and RANSAC re-rank the top forty candidates. Human precision at ten evaluates the original cosine ranking. The rate-eight proxy evaluates the re-ranked output using at least eight geometric inliers. Because it shares geometry with re-ranking, it is not an independent relevance measure.

## Slide 7 — Controlled composite benchmark

The benchmark contains fifty source crops. For each crop, I create twenty composites by combining five pasted height ratios, two backgrounds and two resolutions. The gallery therefore contains one thousand composites, and all twenty variants from the same source count as relevant. I paste rectangular crops without segmentation. In the low-resolution condition, I reduce the crop to fifteen percent of its target pasted dimensions before enlarging it again. This isolates the effect of lost detail within the controlled setup. The height ratio here differs from the area ratio used for natural query boxes.

## Slide 8 — Scale and resolution affect conditional inclusion

For each condition, I measure whether its designated composite appears in a query's top ten, then average this indicator over fifty queries. I call this conditional inclusion. The chart's older R-at-ten label refers to this quantity. With a gray background and native detail, inclusion rises from zero at a height ratio of point one to point nine six at point seven. At point seven, low resolution reduces it to point six six. Clutter can also change the top-ranked answer sharply: native top-one inclusion is point eight on gray but point zero six in clutter. These results describe this composite gallery and do not define thresholds for real photographs.

## Slide 9 — Real-gallery results

On forty-six manually checked queries, regional pooling raises precision at ten from point seven three seven to point seven nine one. This is an average gain of five point four three percentage points. The paired bootstrap interval ranges from zero point two two to ten point eight seven points. Separately, the post-re-ranking geometric proxy increases from point seven one to point seven four across fifty queries. The fused bar represents gallery rank fusion. Query context changes this proxy by only zero point zero zero six, with an interval crossing zero. Query fusion also has an interval crossing zero, while gallery fusion lowers this proxy in the tested setting.

## Slide 10 — The average gain varies across queries

The mean improvement does not mean every query benefits. Sixteen queries improve, eleven worsen and nineteen remain unchanged. The exact sign test gives a p-value of point four four two. That test asks about the balance of improvements and regressions, whereas the bootstrap interval concerns their average magnitude. The two results therefore answer different questions. I pool development and test queries for this diagnostic comparison, so I present the gain as exploratory evidence. A fresh held-out evaluation would provide stronger evidence of generalization.

## Slide 11 — Manual analysis of remaining errors

I manually classified one hundred and four false positives in the twenty-three-query test subset. Seventy-one involve appearance, colour or texture confusion. Twenty-nine involve a visibly different instance within the same category. Two share a print, and two are ambiguous. Fifty errors occur only with global pooling, thirty-three only with regional pooling, and twenty-one with both. This describes the observed errors and suggests useful directions for future work. It does not establish whether representation, localization or another mechanism caused each failure.

## Slide 12 — Conclusions and limitations

To conclude, the controlled benchmark shows strong sensitivity to pasted object height and available image detail. On real photographs, regional pooling improves average human-verified precision, with uneven effects across queries. This supports regional pooling as a useful baseline to investigate further. The study has important limits: one dataset, one annotator, synthetic rectangular crops and pooled development and test results. The geometric proxy shares machinery with re-ranking, and visual matches do not always establish physical identity. Next, I would evaluate independent labels on held-out data and compare finer regions with stronger features. Thank you.

---

英文旁白约 1019 词；按每分钟 110–130 词，约 8–10 分钟，另加换页停顿。这是排练估计，非老师时长要求。
