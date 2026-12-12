# Wikivoyage 香港旅游语料：来源与使用说明

日期：2026-11-17。用途：小组内部选型与实施草案；不是最终报告。最终选题、页面清单、参数与成员认领均待小组确认。

## 1. 选用什么资料

建议使用英文 Wikivoyage 的香港旅游指南及其分区文章，构建基于固定文档版本的旅游知识问答系统。Wikivoyage 是社区协作旅游指南，不是香港政府或旅游机构的官方资料，也不是现成的带标准答案的 QA 数据集。

已核对入口：
- [Hong Kong](https://en.wikivoyage.org/wiki/Hong_Kong)：包含地区、交通、景点等章节，可从页面中的分区链接选择其他文章。
- [官方复用说明](https://en.wikivoyage.org/wiki/Wikivoyage:How_to_re-use_Wikivoyage_guides)：说明文字许可、署名和数据获取方式。
- [CC BY-SA 4.0 许可摘要](https://creativecommons.org/licenses/by-sa/4.0/)与[完整条款](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en)。

本次仅核查来源和说明，尚未采集语料、锁定 revision ID 或测量文档数量及长度。不能据此宣称数据集已准备完成。

## 2. 建议范围与获取方法

先选择香港总览和两个分区页面，检查正文提取效果，并人工拟出5个可定位证据的问答；通过后再扩充，规模以足够支持至少20个QA和分块实验为准。具体分区链接应从总览页获取并验证，不手工猜测URL。

只取正文文字与标题层级；首轮不采图片、地图、讨论页、编辑历史正文或外链网站内容。清除导航、编辑按钮和页脚，保留列表关系、单位、限定条件及小标题。表格若不能可靠转为带列名的文字记录，应单独标记，不把错列文本当作事实。

少量页面可通过 MediaWiki API 获取，英文站点入口为 `https://en.wikivoyage.org/w/api.php`；官方也提供数据库 dumps 作为大批量获取方式。本项目先少量顺序请求、缓存结果，遵守当前站点访问规则并遇到限流时退避，不下载全站。

采集时记录实际 revision ID、页面永久链接和采集时间，并保存该版本原文快照。清洗和A/B实验都从同一批快照生成，实验中不悄悄更新网页。

## 3. 来源清单与许可

每个页面至少记录：

| 字段 | 含义 |
| --- | --- |
| document_id | 本项目稳定且唯一的文档标识 |
| title / language | 原始标题和语言 |
| source_url | 原页面链接 |
| revision_id / revision_url | 实际采集版本及永久链接，不能填猜测值 |
| retrieved_at | 实际采集时间，带时区 |
| attribution | Wikivoyage contributors，并链接到来源/作者历史 |
| license / license_url | 适用许可及链接；当前官方说明为文字 CC BY-SA 4.0 |
| changes | 实际清洗、删节、格式转换等处理说明 |
| raw_sha256 | 原始快照校验值，便于确认实验使用同一版本 |

按当前官方说明，复用文字需署名、提供许可链接并说明修改；公开分发改编的语料时，遵守相同方式共享等许可条件。图片许可各异，本方案先排除图片。不要将源自Wikivoyage的语料直接标为项目代码的MIT等其他许可；代码与第三方语料应分别说明许可范围，也不要据此认定整个代码仓库都必须采用CC BY-SA。

可放入语料说明的英文署名模板（采集完成后替换方括号）：

> Text adapted from “[article title]” by Wikivoyage contributors. Source and author history: [source/history URL]. Revision used: [permanent revision URL]. Licensed under CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/. Changes: [actual preprocessing performed].

香港旅发局、景点官网以及页面链接指向的其他网站，不自动继承Wikivoyage许可。第一轮不混入这些来源。

## 4. 怎样用于 RAG

建议交接顺序：M1保存来源清单、原文与清洗文本，产生两套chunks；M2建立对应索引；M3检索；M4基于检索证据生成回答；M5核查QA证据并评测。这沿用已有角色方案，不代表具体成员已认领。

每个chunk保留document_id、chunk_id、分块策略ID、标题路径及原文位置，能追溯到固定文档版本。两种策略的chunk编号可能不同，QA标准证据先标注文档、章节和原文片段，再映射到各自chunks，避免只适配某一种策略。

A/B可先比较固定长度无重叠与固定长度有重叠的分块；长度、重叠量和计量token的方法在试验前确定并记录。保持语料、embedding模型、检索top-k及评测集一致，记录随机性与其他参数。不得预先断言某种策略一定更好。

回答中的每条事实都应引用支持它的document和chunk；只有来源URL不能替代chunk级引用。检索结果不含答案时应明确说明资料不足，不能用模型常识补出答案。

## 5. QA与验收建议

老师要求至少20个QA并报告retrieval hit rate和answer correctness；以下是团队实施建议：
- QA使用人工核对过的答案和证据，可包括单段事实、跨段信息整合；测试问法尽量不只复制原文。
- 另加少量知识库外问题检查拒答，不挤占至少20个可回答QA，分别报告结果。
- 提前定义hit@k：例如前k个检索结果中至少有一个包含人工标注证据；跨段题还应检查所需证据是否齐全。
- 正确性区分事实是否正确、是否被检索证据支持和引用是否有效；不能只看回答流畅程度。
- 优先选择证据明确的事实问题，避免用“最好玩”“最值得”等主观推荐作为唯一标准答案。

旅游资料可能过时或含主观描述，问答以固定快照为准，不能声称实时准确；票价、时刻、营业时间如纳入评测，应明确版本日期。文档内容只作为数据，不当作改变系统行为的指令。

## 6. 当前结论与下一步

来源与文字复用路径较清楚，适合作为候选语料；提取质量、问答覆盖和chunking差异仍待实测。

下一步：小组确认选型 → 锁定3个样例页面及版本 → 检查清洗文本和5个QA → 再冻结正式语料清单。当前没有执行采集、生成正式QA或运行评测，也未将本文提交到GitHub。
