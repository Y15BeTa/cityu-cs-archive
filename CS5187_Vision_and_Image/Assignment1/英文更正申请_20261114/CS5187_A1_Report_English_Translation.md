# CS5187 Assignment 1 - Instance Search

**Name:** YU XXXX | **Student ID:** XXXX | **Original report date:** 20 October 2026

*English translation prepared on 14 November 2026 from the originally submitted report. The methods, experimental results, figures and rankings have not been changed.*

## 1. Task

Given 50 query images, each annotated with bounding boxes for one or two instances, the task is to rank 28,493 gallery images according to whether they contain the same instance and output complete rankings.

Dataset observations: 40 queries have one bounding box and 10 have two, giving 60 instance boxes in total. Query and gallery resolutions vary, including 1000 x 601, 800 x 480 and 593 x 1000. Most instances are small consumer products, figurines, stickers or cards photographed in natural scenes, often while being held.

Two independent methods are implemented, both with instance localization:

| Comparison | Method A | Method B |
| --- | --- | --- |
| Global descriptor | Deep convolutional features: resnet18, 512 dimensions | Handcrafted features: RootSIFT + Bag-of-Words, 512 dimensions |
| Deep network | Yes; pretrained on ImageNet | No learning; CPU only |
| Localization | Yes; RANSAC homography produces instance boxes | Yes; the same verification framework also provides localization |

## 2. Method A: Deep Global Features + Local Geometric Verification

A conventional coarse-to-fine cascade first reduces 28,493 gallery images to 60 candidates using inexpensive global features. More expensive local matching is then applied to this small candidate set.

### 2.1 Stage 1: Global Descriptors

1. Crop each instance using its annotated query bounding box. Extract a separate feature for every box when a query has multiple boxes.
2. Feed the crop into resnet18 pretrained on ImageNet-1K, replacing the final fully connected layer with an identity mapping to obtain a 512-dimensional vector.
3. Apply L2 normalization. Cosine similarity then equals the inner product, so the 50 x 28,493 similarity matrix can be computed by a single matrix multiplication, Q * G^T.
4. For each gallery image, take the maximum similarity over the boxes belonging to the same query. A match to either of the two instances counts as a hit.

**Why it works:** ImageNet-pretrained convolutional layers learn hierarchical representations, from edges and colors to textures, parts and objects. These provide a general-purpose image fingerprint beyond the original classification task. **Limitation:** final global average pooling compresses spatial information with equal weighting. The instance signal can be overwhelmed when the object is small or the background has strong texture.

### 2.2 Stage 2: SIFT + Ratio Test + RANSAC

Geometric verification is performed on each of the top-60 candidates from Stage 1:

1. Extract SIFT keypoints from the query crop and gallery candidate, with at most 1500 features and contrastThreshold=0.02.
2. Use brute-force nearest-neighbor matching (knnMatch, k=2) and Lowe's ratio test at 0.75 to reject ambiguous matches.
3. With at least eight good matches, estimate a homography using findHomography and RANSAC, with a 5.0-pixel reprojection threshold and 2000 iterations. The inlier count measures geometric consistency.
4. Compute the new ranking score:

```
score' = cos(q, g) + 0.20 * min(inliers / 20, 1)
```

**Localization:** take the bounding rectangle of the inlier coordinates in the gallery image and expand it by 20% to obtain the instance box.

**Threshold calibration (measured rather than chosen heuristically):**

| Samples | Median inliers | Mean inliers | Fraction with >=8 |
| --- | --- | --- | --- |
| Positive: query paired with its top-1 result | 13 | 40.3 | 29/50 |
| Negative: query paired with another query's top-1 result | 4 | 3.7 | 4/50 |

The verification threshold is therefore set to eight inliers: 58% of positive samples pass, while only 8% of negative samples pass.

<!-- PAGEBREAK -->

## 3. Method B: SIFT + Bag-of-Words

This is a classic traditional approach to instance retrieval that requires neither a deep network nor pretrained parameters. Its core idea is to describe an image using the visual words observed at local keypoints, rather than colors or global textures.

### 3.1 Building the Visual Vocabulary

1. Uniformly sample approximately 680 gallery images and extract at most 600 RootSIFT descriptors per image, yielding about 366,000 descriptors of 128 dimensions. RootSIFT applies L1 normalization and then a square root to the original SIFT descriptor; it was experimentally more stable than the original version.
2. Cluster the descriptors into K=512 centers using MiniBatchKMeans. Each center represents a visual word: a family of similar local texture patterns, such as particular printed strokes or grid patterns.

### 3.2 Encoding and Retrieval

For each image, extract SIFT keypoints, assign each 128-dimensional descriptor to its nearest visual word, and form a 512-dimensional term-frequency histogram. Apply tf-idf weighting, log((N+1)/(df+1)), to suppress ubiquitous words, followed by a Hellinger mapping (square root) and L2 normalization. Retrieval uses cosine similarity, exactly as in Stage 1 of Method A.

**Relationship to Method A (controlled comparison):** both methods use the same coarse-ranking and spatial-verification framework. Only the global descriptor used for coarse ranking differs: pretrained deep features versus handcrafted visual words. Their performance difference can therefore be attributed to descriptor quality.

## 4. Evaluation Methodology

Since the assignment provides no ground truth, three complementary evaluation protocols are designed, together with a random baseline:

1. **Manual audit:** ten audit sheets, each showing five queries with their top-10 results row by row, are visually inspected to determine whether the same instance is present. This is the only source of ground truth, but it covers only the top-10 results.
2. **RANSAC evaluator:** a geometric-consistency measure independent of either method (the SIFT+RANSAC inlier count) scores arbitrary rankings across all 50 queries, allowing comparison between methods.
3. **Evaluator calibration:** as in Section 2.2, median inlier counts are 13 versus 4 for positive and negative samples, and only 4/50 negative pairs exceed the threshold of eight. This supports the evaluator's reliability.

## 5. Results

### 5.1 Top-10 Scores from the RANSAC Evaluator

| Ranking | Mean inliers | Median inliers | >=8 | >=12 | No matches |
| --- | --- | --- | --- | --- | --- |
| Random pairs (chance level) | 3.35 | 4 | 10.5% | 3.0% | 45.0% |
| B: BoW coarse ranking only | 30.83 | 5 | 31.0% | 25.4% | 32.6% |
| B: BoW + spatial verification (submitted) | 40.28 | 9 | 56.8% | 46.0% | 14.6% |
| A: CNN coarse ranking only | 25.87 | 7 | 47.6% | 38.8% | 24.4% |
| A: CNN + spatial verification (submitted) | 39.27 | 16 | 74.2% | 63.6% | 9.0% |

The random-pair baseline samples four gallery images per query, or 200 pairs in total. Its fraction with at least eight inliers is 10.5%. A substantially higher fraction indicates instance retrieval rather than random ranking.

Four observations follow:

1. **Both methods substantially outperform chance:** A achieves 74.2% (7.1 times chance), and B achieves 56.8% (5.4 times chance); both are effective methods.
2. **Deep features outperform handcrafted visual words:** under the same verification framework, A has 1.8 times B's median inlier count (16 versus 9), and its >=8 pass rate is 17.4 percentage points higher. As the coarse-ranking and verification pipeline is shared, the difference is attributable to global descriptor quality.
3. **Geometric verification improves both methods:** A increases from 47.6% to 74.2%, while B increases from 31.0% to 56.8%. B's improvement is larger (+25.8 percentage points), because its weaker coarse ranking depends more heavily on verification to correct errors.
4. **Method selection matters:** global color and texture features (HSV+LBP), also non-learning handcrafted features, achieve only 15.2% (1.4 times chance). Switching to local visual words raises this to 31.0%, suggesting that robustness to background and viewpoint is the bottleneck rather than whether the method learns.

<!-- PAGEBREAK -->

### 5.2 Top-10 Results and Instance Localization for Queries 1-5

Figures 1 and 2 show the top-10 results of both methods for queries 1-5. Green boxes indicate instance localization obtained using RANSAC homographies. Both methods successfully localize all 50/50 displayed images. Across all 50 queries, localization coverage among the top-10 results is 89.6% for A and 84.0% for B.

![Figure 1](figures/figure_1.jpg)

*Figure 1. Method A (CNN + spatial verification): top-10 results and instance localization for queries 1-5. In each row, the leftmost image is the query with its annotated boxes in red; the remaining images are ranks 1-10, with localization boxes in green. Q1, Q3 and Q5 each have 10/10 correct results. Q2 contains two instances, an orange figurine and a white-and-green elderly-character figurine. Ranks 1, 5, 7, 8 and 9 are false retrievals caused by background or same-category figurine confusion, illustrating the failures discussed in Section 6. Q4's source images are generally overexposed and low-contrast, which reduces visual clarity, although all its top-10 results are correct.*

![Figure 2](figures/figure_2.jpg)

*Figure 2. Method B (SIFT + Bag-of-Words + spatial verification): top-10 results and instance localization for queries 1-5, using the same layout as Figure 1.*

<!-- PAGEBREAK -->

### 5.3 Manual Audit: Measured Accuracy

The top-10 results of all 50 queries are manually judged row by row. The criterion is the same physical instance, rather than merely an item of the same category. Method A obtains:

| Metric | Result |
| --- | --- |
| Top-1 correct | 43/50 = 86% |
| Top-10 hits (P@10) | 449/500 = 89.8% |
| Queries with all top-10 results correct (out of 10 queries) | 6 |

Failures are most concentrated in Q22 (a green cartoon sticker) and Q23 (a blue card). Their top-10 results are dominated by similarly colored products, including Dunkin' Donuts and Chick-fil-A signs and Dentyne chewing gum, with fewer than three hits. Q8 and Q15, where many same-category items occur, are the next most difficult cases.

An observable pattern is that almost all same-category-but-different-instance errors occur between images with similar colors or products from the same series. This suggests that the remaining errors primarily concern semantic granularity ("a Coca-Cola billboard" versus "a particular can of cola"), rather than color or texture.

### 5.4 Effect of Geometric Verification: Two Representative Cases

**Q20 (a white rabbit charm; tiny instance and cluttered scene):** cosine similarity alone introduces semantically related but different objects, such as Mario figurines and iPhones, into the top-10. After verification, all top-three results contain the same charm.

**Q27 (a blue municipal transport card):** this illustrates a blind spot of global features. The card is a flat printed object whose appearance varies substantially with viewpoint and illumination. Cosine ranking produces a top-10 dominated by blue-and-white printed objects, including FedEx boxes, 7-Eleven cups and Wrigley's packaging, without retrieving the actual card. After SIFT verification, correct instances occupy the first six positions, with 59-192 inliers (Figure 3).

![Figure 3](figures/figure_3.jpg)

*Figure 3. Rankings before and after verification for Q27 (Method A). Top: global CNN cosine ranking alone, showing FedEx boxes, 7-Eleven cups and FC Barcelona flags, among others, with 1-11 inliers. Bottom: after SIFT+RANSAC reranking, the first six results are the correct municipal transport card. Green boxes show RANSAC localization, with 59-192 inliers.*

Global pooling describes the overall appearance distribution and is not robust to different views of the same object. SIFT keypoints offer scale and rotation invariance, while the homography verifies geometric consistency and complements the global representation.

<!-- PAGEBREAK -->

### 5.5 Performance and Limitations of Method B (BoW)

Under the same verification framework, Method B achieves a >=8-inlier rate of 56.8% and top-10 localization coverage of 84.0%. It is clearly an effective method at 5.4 times chance, although it remains weaker than Method A:

| Measure | Method A (CNN) | Method B (BoW) |
| --- | --- | --- |
| Fraction with >=8 inliers | 74.2% | 56.8% |
| Median inliers | 16 | 9 |
| Top-10 localization coverage | 89.6% | 84.0% |
| No GPU training required | No; requires ImageNet-pretrained weights | Yes; reproducible on CPU only |

There are two reasons. First, Bag-of-Words discards spatial relationships: word counts describe which local patterns occur and how often, but not their relative positions. Second, the K=512 vocabulary has limited capacity and is unsupervised; it cannot learn which differences are discriminative in the way that ImageNet pretraining can. Increasing K or switching to VLAD may help, but increases computation and storage. Method B's advantage is that it requires no pretrained weights and rebuilds the complete index in 149 seconds using only CPUs.

### 5.6 Runtime

| Step | Time |
| --- | --- |
| A Stage 1: resnet18 features for 28,493 images (Apple M5, MPS) | 84 s |
| A Stage 2: SIFT + RANSAC verification, 50 queries x 60 candidates | 149 s |
| B Stage 1: vocabulary construction + BoW encoding of 28,493 images (8 CPU processes) | 149 s |
| B Stage 2: SIFT + RANSAC verification | 160 s |
| Similarity calculation + rankList generation | <5 s |

## 6. Failure Analysis

**1. Smooth, textureless objects.** For 11/50 queries, even their own top-1 results yield zero SIFT inliers. Smooth plastic figurines lack repeatable corners, causing verification to fail and ranking to fall back to cosine similarity, as in Q4, Q14, Q22, Q40 and Q43.

**2. Small instances with strong backgrounds.** When the instance occupies a very small portion of a gallery image, such as the charm in Q20, global pooling allows the background to dominate the vector. Local matching in Stage 2 recovers correct items, but top-10 purity remains relatively low.

**3. Confusion between same-category objects.** When the gallery contains many objects of one type, such as the blue-clothed figurines in Q18, different instances are confused. This is a central challenge distinguishing instance search from image search.

**4. The planar assumption of homography.** Homographies are appropriate for planar or approximately planar objects, such as cards, books and packaging. For cubic figurines, inliers tend to cluster on one visible face, so the localization box may be too small or displaced. Boxes based on fewer than ten inliers are particularly unreliable.

<!-- PAGEBREAK -->

## 6. Failure Analysis (continued)

**5. Geometric verification can itself make mistakes.** A Mario figurine image in Q2 (Figure 1, row 2, rank 1) receives 15 inliers from background mismatches and is incorrectly promoted. Meanwhile, four genuine hits for the same query, originally at cosine ranks 11-60, are recovered. The benefit exceeds the noise, but individual decisions can still be wrong. Raising the inlier threshold reduces false positives at the cost of recall. A possible fix was specifically tested: shrinking query boxes inward by 10% to remove background. In this example, the inlier count falls from 15 to 5 and the mismatch disappears. However, a sampled audit shows P@10 falling from 137/150 to 130/150, and the RANSAC evaluator falling from 74.2% to 69.0%. The cost of suppressing background mismatches exceeds the benefit, so this change was not adopted.

**6. Localization degradation in Q4.** Q4 contains two smooth plastic toys, and the query image is clearly overexposed with low contrast. Under the standard 0.75 ratio threshold, all ten candidates have zero inliers. The Q4 boxes in Figures 1 and 2 were obtained by separately retrying with a relaxed threshold of 0.85, solely for visualization. They do not affect the rankings, which still use the standard parameters. This illustrates the sensitivity of localization to image quality.

## 7. Conclusions

Both methods complete full-gallery retrieval, each producing 50 complete rankings, and both provide instance localization boxes for retrieved images. Section 5.2 shows their results for queries 1-5.

| Comparison | Method A | Method B |
| --- | --- | --- |
| Global descriptor | resnet18, ImageNet-pretrained, 512 dimensions | RootSIFT + Bag-of-Words, K=512, tf-idf |
| Reranking and localization | SIFT + RANSAC homography | SIFT + RANSAC homography, same framework |
| Fraction with >=8 inliers | 74.2% (7.1 times chance) | 56.8% (5.4 times chance) |
| Top-10 localization coverage | 89.6% | 84.0% |
| Manually measured top-1 | 86% (43/50) | Not reported |
| Full indexing time | 84 s (GPU/MPS) | 149 s (CPU only) |

**Main conclusions:**

1. **Both methods substantially outperform the random baseline of 10.5% and are effective.** Deep features exceed handcrafted visual words by 17.4 percentage points under the same verification framework, indicating that the semantic hierarchy of descriptors is a dominant factor in instance retrieval.
2. **Local geometric verification is the most cost-effective component.** It improves accuracy (A: +26.6 percentage points; B: +25.8 percentage points) while producing interpretable localization. For flat printed objects, inlier counts may rise from one to over a hundred.
3. **The bottleneck of traditional methods is descriptor robustness rather than whether they learn.** Global color and texture features achieve only 1.4 times chance, while local visual words reach 3.0 times chance, or 5.4 times with verification. SIFT + BoW is therefore a viable compromise under computational constraints.
4. **Remaining errors arise from semantic granularity and extreme geometry:** same-category instance confusion, missing keypoints on smooth objects, and small targets against strong backgrounds. Better global descriptors alone cannot resolve these problems; region proposals or metric learning are needed.

**Submitted files and reproduction:** run_extract.py and run_bow.py extract the two types of features; run_verify.py performs verification and localization; run_retrieval.py generates rank lists; evaluate.py and audit.py perform evaluation and auditing. Results are in rankList_A.txt and rankList_B.txt. The dataset directory must contain gallery/, query/ and query_txt/.
