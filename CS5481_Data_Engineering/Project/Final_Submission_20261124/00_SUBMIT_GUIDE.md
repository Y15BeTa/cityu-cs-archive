# 【内部说明·不要上传】CS5481 Group 33 最终提交清单

更新：2026-11-27 17:05（HKT）。本文件只给组内看，**不要作为提交物上传**。

## 当前版本（唯一准绳）

**规则：文件夹里只保留一套「当前版」文件名，历史版本一律进 `_history/`。改之前先把当前版复制进 `_history/`，再改同名文件。**

| 文件（当前版） | 内容 | SHA256 |
| --- | --- | --- |
| `CS5481_Report_Group33.pdf` | 28 页：正文 6 + References 1 + Appendix A 3 + Appendix B 2 + 贡献页 1 + slides 15 | `f05976ed…` |
| `CS5481_Report_Group33.docx` | 同内容可编辑版（改进就改这个，再导出 PDF） | `7ee72429…` |
| `CS5481_Source_Group33.zip` | 142 文件，v3 基线 + 英文化 + 切块消融 + 20 条二次评分记录 | `7274c9bd…` |
| `CS5481_Slides_Group33.pptx` | 15 页，第 15 页五栏贡献表 | `15d27602…` |
| `CS5481_Contribution_Form_Group33.docx` | 官方模板贡献表 1 页 | `40441788…` |

### 变更记录（2026-11-27 报告润色）

- 10 张表加编号题注（Table 1–10），正文补 9 处交叉引用；新增 Table 11。
- §3.1 补 Hit@5 与 candidate recall@100 的定义、n = 24 时 1 题 = 4.2 pp 的提示。
- §4.4 补下一步方向（切块重叠与段落边界，而不是扩大候选池）。
- A.2 补全索引的延迟代价（A 约 3.2 倍、B 约 1.8 倍）。
- 新增 A.3「Candidate pool versus top five」：A 池外 0 / 池内未进前五 1 / 命中 19；B 池外 4 / 池内未进前五 6 / 命中 10，并指出全索引只救回 B 的 2 题。
- 续页标题（"2 Methodology continued" ×2、Appendix B continued）移出 PDF 大纲，避免重复条目。
- 2026-11-27 追加 A.4「Chunk boundaries versus chunk size」：固定密集排序、只改 B 的边界设置，overlap 0/300 与段落对齐最多变 1 题 → 排除“切在交界处”这一解释；块大小无法用同一套 gold 跨度比较（gold 写在特定切块网格上），需要答案级标注，所以下一步写为 small-to-big 检索。结果与可复跑脚本在源码包 `results/ablation_chunking/`，7 个冻结哈希不变。
- 验证：28 页、正文仍 6 页（References 第 7 页）、0 中日韩字符、20 张签名图与改前逐字节相同、源码包 110 项测试通过、7 个冻结哈希一致。

### 改版流程（每次照做）

1. 先读本文件「当前版本」表 + [M4 当前交接](../20261117_M4进度与下一步.md)；
2. 把要改的当前版复制到 `_history/`，命名 `原名_YYYYMMDD_HHMM_说明.扩展名`；
3. **直接改当前版文件**，不要另存成 `_v2` / `_final` / `_updated` 这类新名字；
4. 改完重跑验证（报告导出 PDF 核对页数；源码改了就重跑 110 测试 + 校验器）；
5. 回本文件更新「当前版本」表，并刷新校验清单：

   ```bash
   shasum -a 256 CS5481_Report_Group33.docx CS5481_Report_Group33.pdf CS5481_Source_Group33.zip CS5481_Slides_Group33.pptx CS5481_Contribution_Form_Group33.docx > SHA256SUMS
   ./check_current.sh        # 全 OK 才算定版
   ```

6. 交接文档只写「当前版本见 Final_Submission_20261124/00_SUBMIT_GUIDE.md」，不再重复列 hash。

### 发群用（只有源码）

发群只发 `CS5481_Source_Group33.zip`（1.3 MB，136 文件），与交 Canvas 的源码件是同一个文件。

整合包（14 MB，报告+源码捆在一起）已退役到 `_history/`，不再用于发群或提交：报告本来就要单独作为 PDF 交，捆进 zip 反而让 TA 无法直接预览。

### 历史版本

`_history/`：24 页版报告（docx 00:30 / pdf 12:29，97 项测试时期）；26 页版报告（2026-11-27 16:57 润色前，`*_pre_polish.*`）；已退役的 14 MB 整合包。源码 v1/v2/v3 与解压目录在 `提交准备_20261122/源码包历史_20261125/`。

## 一、要交到 Canvas 的两个入口

| 入口 | 截止 | 交什么 |
| --- | --- | --- |
| **Group Project**（id 337819，100 分） | 2026-11-30 23:59（老师 PDF 写 Nov 24，建议今晚前交） | 报告 PDF、修正版源码 ZIP |
| **Group project slides**（id 341028） | 2026-11-24 23:59 | 已交（11-24 00:05 第 3 次）：slider pptx + 贡献表 docx |

Canvas 实测设置：仅文件上传、不限扩展名、不限提交次数、无 rubric、未绑定小组（按个人提交）。源码没有单独入口，必须和报告一起交在 337819。

## 二、文件夹里的东西

| 文件 | 用途 | 上传到 |
| --- | --- | --- |
| `CS5481_Report_Group33.pdf` | 28 页：正文 6 + References 1 + Appendix A 3 + Appendix B 2 + 贡献页 1 + slides 15 | Group Project（主件） |
| `CS5481_Report_Group33.docx` | 同内容可编辑版，备份/备选 | Group Project（可选） |
| `CS5481_Source_Group33.zip` | 139 个文件，含 M3 全索引实验实现、原始结果、CI 核验记录、复跑命令与 `results/ablation_chunking/`（A.4 用） | Group Project（必需） |
| `CS5481_Slides_Group33.pptx` | 15 页 slides，第 15 页五栏贡献表 | Group project slides |
| `CS5481_Contribution_Form_Group33.docx` | 官方模板贡献表，1 页 | Group project slides |

## 三、上传顺序建议

1. Group Project → Submit Assignment → File Upload：
   - `CS5481_Report_Group33.pdf`
   - `CS5481_Source_Group33.zip`
   - （可选）`CS5481_Report_Group33.docx`
2. Group project slides → 11 月 24 日 00:05 HKT 第 3 次提交成功，回执含 PPTX 和贡献表。
3. 交完检查 Canvas 回执：文件确实挂上、大小非 0、未标 late。

### 2026-11-28 二次评分（20 条）

- 由未参与原始标注的一名组员盲评 20 条（14 对该 / 6 对错），与原标签 **20/20 一致**，未改任何标签。
- 报告 §3.3 与附录 A.1 已改写：说明是“盲评 20 条全部一致”，并如实标注“对错比例事先已知，属一致性检查而非完全盲评”。
- 源码包新增 `results/human_review_round2/`（verdicts.csv、agreement.json、README），并更新 `scoring_provenance.md`；现在 142 文件，110 项测试通过。

### 2026-11-28 附录 B 补池外案例

- 新增 B.6「Evidence outside the candidate pool | M3_DIAG_10 and M3_DIAG_07」：两题 gold 都没进 dense top-100，其中 10 被全索引检索排到第 1 位、07 两轮都找不到；用一句话把 A.3 的“池外 4 题”落到具体证据上，并说明“4 题里 2 题能救、2 题救不回”。
- 页数仍 28 页，正文仍 6 页；B.6 落在第 12 页，未多出一页。

### 2026-11-27 复核修正（针对完整度的三处）

- §3.2 末补一句指向 A.3（原来附录 A.3 在主文里没有任何指路）。
- A.4 补一句说明：dense-only 的计数低于第 3 节的混合口径（关掉了 BM25 与位置项），Table 12 只在行内可比，避免把 10/24 与 15/24 看成矛盾。
- §4.4 末句改为 `Appendix A.4 rules out chunk boundaries in a fixed-ranker test; a size sweep needs answer-level labels.`，与实验能支持的范围一致。

### 提交前最后核对（2026-11-27 已完成）

| 项 | 结果 |
| --- | --- |
| 报告页数 | 28 页；正文 1–6，References 第 7 页，Appendix A 8–10，Appendix B 11–12，贡献页 13，slides 14–28 |
| 正文上限 | 6 页，符合老师要求 |
| 语言 | 全文 0 个中日韩字符（签名为图片，属允许例外） |
| 表格 | Table 1–12 均有题注；13 条参考文献全部被正文引用 |
| 签名 | 20 张图片与 11-27 改动前逐字节相同，贡献页五人姓名、学号、20% 齐全 |
| 报告 vs slides | slide 8 的 A 95%/85%、B 50%/80% 对应报告 19/20、17/20、10/20、16/20；slide 14 的 n=20 为 A 95%、B 55%，对应 Table 7 的 19/20、11/20；B 的 50%/55% 差异由 A.2 的两种 gold 映射解释，报告已写明 |
| 源码包 | 139 文件；110 项测试 OK；`validate_summary` PASS；7 个冻结哈希一致 |
| 一致性脚本 | `./check_current.sh` 五个文件全部 OK |

## 四、已验证的状态（2026-11-24）

- 报告 PDF：28 页。第 1–6 页正文，第 7 页 References，第 8–10 页 Appendix A（A.3 含 Table 11、A.4 含 Table 12），第 11–12 页 Appendix B，第 13 页五人签名，第 14–28 页附原展示 slides。正文仍为 6 页，符合上限。
- 源码包：解压后 136 个文件，110 项离线测试与 7 项冻结文件哈希校验通过（2026-11-25 英文化后重跑）。用包内数据重建真实索引并复现报告中的 M3 Hit@5（A 19/20→17/20，B 10/20→16/20）。
  `validate_eval_set` PASS（29 题：24 可答 + 5 不可答）；`validate_summary` PASS（指标可从 per_question.csv 复算）；`evaluate --mode mock` 正常出结果（合成数据，不可当实验结果）。
- 三份文档（报告/PPT/贡献表）包内无中日韩字符；签名是图片，属允许例外。
- 源码包内**我们写的内容全部为英文**：文档、注释、字段名、`per_question.csv` 的人工评分批注都已翻译。仅剩的中文出现在冻结语料原文与 `retrieved` 字段里（英文维基条目自带的中文地名，如「香港」「大嶼山」），属于数据。

- 源码基线来自 v3（同学版本的返回状态处理、FastEmbed 缓存追溯、全索引 CI 步骤与回归测试），保留 v2 可移植的配置参考及复跑命令。当前 ZIP SHA-256 为 `4b601a04401630457d18a6ca4f43a82c546df65540780f5ced549571a81f63a1`。

## 五、还没做/待确认

1. 谁负责上传（Canvas 未绑定小组，报告内有 Group 33 与五人学号，上传即可自证归属）。
2. 是否五个人各自也交一份同样的文件——建议问 TA，避免重复提交干扰评分。
3. 展示（11-24）的 slot/房间与展示电脑试放。