# config（冻结于 2026-11-19）

## 数据
- gallery 28,493 张；query 50 张；bbox 60 个（10 个 query 有 2 个实例）
- 来源：A1 Canvas 作业页 Google Drive（gallery.zip 2.34 GB + query_txt/）
- 解压位置：`Project/data/full/{gallery,query}`

## 表示（baseline）
- ResNet18（ImageNet-1K 预训练），去掉 fc，512-d，输入 224×224，L2 归一化
- 相似度 = 余弦（内积）；同一 query 多框取 max
- 缓存：A1 `features_full/gallery_feats.npy`（28,493×512，58 MB），**已复现 stage-1 排名 50/50 完全一致**

## 评估
- 合成集：精确 GT（R@1、mAP@10）
- 真实集：RANSAC 内点裁判（≥8 记成功，阈值由 A1 标定：正样本中位 13 / 负样本 4）
- 人工判读子集：pooled top-10，25 test queries；判据 = 同一物理实例
- 均值一律带 bootstrap 95% CI（1000 次）
- 划分：按 `r_q` 排序后奇偶分半，奇数 = dev（25），偶数 = test（25）

## 变量定义
- `r_q` = 主实例 bbox 面积 / query 图像面积（多框取面积最大者）
- `texture` = 主实例裁剪内 SIFT 关键点数 / 百万像素
- `clutter` = bbox 外区域的 Canny 边缘密度
- `outcome` = top-1 RANSAC 内点数；`rate8` = top-10 中内点 ≥8 的比例

## 固定项
- seed = 0；JPEG 质量 95；resize 用 cv2.INTER_AREA（缩小）/ INTER_LINEAR（放大）
- 机器：Apple M5 / 16 GB / MPS；时延在同一机器测
- A1 基线数字（报告）：top-1 86%（43/50）、P@10 89.8%（449/500）、≥8 内点率 74.2%、中位内点 16
