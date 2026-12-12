# CS5481 Assignment 1 — 任务总览

> 来源：`cs5481_hw1.pdf`（5 页，4 题，共 100 分）
> Due date: 以 Canvas 公布为准（**待填**）
> 创建日期：2026-09-17 ｜ 最后更新：2026-09-25

---

## 进度总表

| 题 | 分值 | 状态 | 产物 | 验收 |
|---|---|---|---|---|
| **Q1** | 20 | ✅ **完成** | `q1_scraper.py` · `q1_audit.py` · `README.md` · `data/books.csv` · `logs/request_log.csv` · `html_samples/×2` | **22/22 通过**（跑 `q1_audit.py`） |
| **Q2** | 30 | ✅ **完成** | `q2_regex/q2_regex.ipynb`（22 格，输出已嵌入） | **10/10 题输出正确** |
| Q3 | 20 | ✅ **完成** | `q3_planning/q3_planning.ipynb` · `q3_audit.py` | **29/29 通过**（跑 `q3_audit.py`） |
| **Q4** | 30 | ✅ **完成** | `q4_visualization/q4_visualization.ipynb` · `students.csv` · `q4_audit.py` | **32/32 通过**（跑 `q4_audit.py`） |

**Q1 实测结果**：50 条唯一记录 · 8 字段齐全 · 56 条请求日志 · 0 最终失败（1 次超时经重试恢复）· 最小请求间隔 1.82s · 说明文 225 词。

**Q2 实测结果**：10 题全部输出正确（含最难的第 10 题 IPv4，三个非法用例全部正确判否）。

**Q4 实测结果**：500 条学生数据（ID 唯一、取值合法）· 6 张分布/关系图 · 专业人数柱状图（168/167/165）· 5×5 相似度热力图（每行和为 1）。

**Q3 实测结果**：四小问全覆盖 · 总字数 **577 词**（要求 400–600）· 覆盖 HTML 与自由文本的区分、`book_id` 合并、两个数据质量检查、不臆造分类。

> **四题全部完成：100 / 100** · 提交包已生成：`~/Documents/CS5481/hw1/submission/`

### 提交包结构

```
submission\
├── CS5481_Assignment1.ipynb    主 notebook（45 格：Q1 说明 + Q2 + Q3 + Q4，输出与图已嵌入）
├── Q1\
│   ├── q1_scraper.py           采集代码
│   ├── books.csv               50 条数据集
│   ├── request_log.csv         请求日志
│   ├── listing_page.html       原始 HTML 样本
│   ├── detail_page.html        原始 HTML 样本
│   └── explanation.md          150–250 词说明文
└── Q4\
    └── students.csv            500 条生成的学生数据
```

**提交自检：23/23 通过**（交付物齐全、四章完整、3 张图已嵌入、无报错、无脚手架）

---

## 0. 提交形式与硬性要求

**二选一：**
- 单个 PDF（书面答案）+ 一个代码包，或
- **单个 Jupyter Notebook**（答案与代码在同一 notebook 内）

**无论选哪种，都必须包含：** 题目要求的数据集与输出文件。

**全卷通用要求：**
- 必须用 Python 完成编程题。
- 必须**写明 Python 版本、所需包、复现结果的命令**。
- 编程题要**说明主要步骤**并附上要求的输出。
- Q2 必须展示：正则表达式、对应的 Python 调用、以及所有给定测试用例的结果。

> 建议直接交**单个 Notebook**——省去 PDF 转换与代码包打包的麻烦，输出天然内嵌。

---

## 1. 环境（2026-09-17 已完成）

| 项 | 值 |
|---|---|
| 虚拟环境 | `~/Documents/CS5481/.venv` |
| Python | 3.12.8 (64-bit) |
| 解释器 | `~/Documents/CS5481/.venv/bin/python` |
| Jupyter kernel | `cs5481`，显示名 `Python (CS5481 .venv)` |
| 依赖清单 | `~/Documents/CS5481/requirements.txt` |

**关键包版本**

| 包 | 版本 | 用途 |
|---|---|---|
| requests | 2.34.2 | Q1 HTTP 请求 |
| beautifulsoup4 | 4.15.0 | Q1 HTML 解析 |
| lxml | 6.1.3 | bs4 的解析后端 |
| pandas | 3.0.5 | Q1 数据整理、Q4 造数 |
| numpy | 2.5.3 | Q4 随机数与矩阵运算 |
| matplotlib | 3.11.2 | Q4 可视化 |
| seaborn | 0.13.2 | Q4 热力图等 |
| jupyter / ipykernel | 1.1.1 / 7.3.0 | Notebook 运行 |

**激活与自检**

```powershell
source ~/Documents/CS5481/.venv/bin/activate
python -c "import pandas as pd, requests, bs4, seaborn; print('ok')"
```

**自检结果（已验证通过）**
- 8 个包全部 import 成功
- `tutorial/movie_metadata.csv` shape = `(5043, 28)` ✅ 与 tutorial 预期一致
- `https://books.toscrape.com/` → HTTP 200，首页解析出 20 个书籍链接 ✅

**环境注意事项**
- macOS 自带 `python3` 是 **3.9.6**（偏旧），**不要**用它装包；课程 setup 文档建议 3.10–3.12。本环境固定用 **3.12**（由 Homebrew 安装）。
- 本环境 `pandas` 是 **3.0.x**（大版本），与网上多数 2.x 教程在少数 API 上有差异（如 copy-on-write、默认字符串 dtype）。遇到诡异行为先怀疑版本。
- VS Code 打开 notebook 后，右上角 Select Kernel 选 `Python (CS5481 .venv)`；若报 `ModuleNotFoundError`，八成是 kernel 选错了。
- **`.venv` 不要放进提交物**。

---

## 1.5 目录结构

作业工作区：`~/Documents/CS5481/hw1/`（题目原件 `cs5481_hw1.pdf` 也已移入此目录）

```
~/Documents/CS5481/hw1/
├── cs5481_hw1.pdf               题目原件
├── HW1_任务总览.md              本文件
├── q1_web_acquisition\
│   ├── q1_scraper.py            ✅ 采集代码（可运行）
│   ├── q1_audit.py              ✅ 验收脚本（22 项自动检查）
│   ├── README.md                ✅ 说明文（225 词）
│   ├── data\books.csv           ✅ 50 条 × 8 字段
│   ├── logs\request_log.csv     ✅ 56 条请求记录
│   └── html_samples\            ✅ 列表页 + 详情页原始 HTML
├── q2_regex\
│   └── q2_regex.ipynb            ✅ 10 道正则（22 格，输出已嵌入）
├── q3_planning\
│   ├── q3_planning.ipynb         ✅ 四小问书面答案（577 词）
│   └── q3_audit.py               ✅ 验收脚本（29 项自动检查）
├── q4_visualization\
│   ├── q4_visualization.ipynb    ✅ 造数 + 可视化（12 格，图已嵌入）
│   ├── students.csv              ✅ 生成的 500 条学生数据
│   └── q4_audit.py               ✅ 验收脚本（32 项自动检查）
└── submission\                  最终打包提交物
```

**约定**
- 所有文件名与路径只用英文、数字、下划线、连字符，不含空格。
- 各题产物留在各自子目录，最终由 `submission\` 汇总。
- 代码里的相对路径以 `hw1\` 为基准，或统一用绝对路径，避免换机器后找不到文件。

---

## 2. 四题拆解

### Q1 · Web Data Acquisition — 20 分

**目标**：从 `https://books.toscrape.com/` 采集**前 50 本**不重复书籍。

| 小问 | 分值 | 要求 |
|---|---|---|
| 1. Navigate and collect | 5 | 从首页出发，**顺着 next 链接**翻页；进入每本书详情页。**禁止硬编码 50 个 URL** |
| 2. Extract required fields | 6 | 见下方字段表 |
| 3. Clean and validate | 4 | 去空白、按 UPC 去重保首个、校验恰好 50 条唯一记录、校验类型与范围、报告缺失/非法字段 |
| 4. Document and submit | 5 | 存 CSV/JSON (UTF-8)、请求间隔 ≥1s、设 timeout、有界重试或明确报错、请求日志、存原始 HTML、写 150–250 词说明 |

**必含字段**

| 字段 | 要求 |
|---|---|
| `upc` | 字符串 |
| `title` | 详情页完整书名 |
| `category` | 书籍分类 |
| `price_gbp` | 含税价格，**数字，不带货币符号** |
| `rating` | 整数 1–5 |
| `stock_count` | 非负整数 |
| `source_url` | 详情页绝对 URL |
| `collected_at` | ISO 8601，**必须带时区** |

**提交清单**：可运行采集代码 · CSV/JSON 数据集 · 请求日志 · 1 个列表页 + 1 个详情页原始 HTML · 说明文

**已知站点事实**：每列表页 20 本书 → 前 50 本跨 **3 个列表页**。

**✅ 完成情况（2026-09-25）**

| 项 | 结果 |
|---|---|
| 代码 | `q1_scraper.py`，4 个函数：`fetch` / `get_books_from_listing` / `get_book_detail` / `get_next_page_url` |
| 数据 | `data/books.csv`，50 条唯一记录（UPC 去重后仍是 50） |
| 日志 | `logs/request_log.csv`，56 条；含 url / timestamp / status / error |
| HTML 样本 | `html_samples/listing_page.html`（51 KB）+ `detail_page.html`（9.3 KB） |
| 说明文 | `README.md`，225 词 |
| 验收 | `q1_audit.py` → **22/22 通过** |

**踩过的坑（都已在代码里解决）**

1. **相对链接基准**：第 2、3 页的书链接是相对 `catalogue/` 目录，`urljoin` 必须**用当前页网址**当基准，不能用 `BASE_URL`。
2. **价格乱码**：详情页价格是 `Â£51.77`（编码问题多出 `Â`），要同时去掉 `Â` 和 `£`。
3. **分类位置**：不在 `ul.nav`，在**面包屑** `ul.breadcrumb li a` 的**第 3 个**。
4. **评分是 class 单词**：`['star-rating', 'Three']` → 需字典转数字。
5. **网络超时**：一次运行有 2 个请求 `ReadTimeout` → 只报错会只剩 48 条，故给 `fetch()` 加了**有界重试**（3 次 + 退避）。

---

### Q2 · Data Cleaning with Regular Expressions — 30 分

每题 3 分 × 10 题。要求给出**正则 + Python 调用 + 所有测试用例结果**。
除非另有说明：输入为 ASCII、**区分大小写**；**验证类题目必须整串匹配**（`re.fullmatch`）。

| # | 任务 | 测试用例 | 难点 |
|---|---|---|---|
| 1 | 纯字母串（非空） | `Python`, `DataScience`, `Hello123` | 全串匹配 |
| 2 | 提取 hashtag（含 `#`） | `Follow #DataEngineering and #CS5481, not #123 or tag#hidden` | **负向后顾** `(?<![A-Za-z0-9_#])` |
| 3 | 域名校验 | `openai.org`, `invalid@site`, `my-site.net` | 中间标签允许内部连字符但不能首尾为连字符 |
| 4 | 提取所有非负整数 | `He scored 45 goals in 2022 and 10 goals in 2023.` | 顺序 `findall` |
| 5 | 数据文件名（小写 `.csv`/`.json`） | `reviews_2026.csv`, `book-data.json`, `image.jpg`, `/tmp/data.csv` | 禁路径、禁空格、首字符字母/数字/下划线 |
| 6 | 邮编格式 `A1A 1A1` | `K1A 0B1`, `123 456` | 恰好一个空格；大小写均可 |
| 7 | 首尾字符相同 | `level`, `stats`, `world` | **反向引用** `^(.).*\1$` |
| 8 | 空白清理 | `"  Data\tEngineering\n  is   useful.  "` | `re.sub(r'\s+', ' ', s).strip()` |
| 9 | 日期提取（双格式） | 有效 `07/04/2021`, `2022-12-31`, `01/01/2024`；无效 `2022/12/31`, `13-2020`, `07-04-21` | **一个表达式**覆盖 `mm/dd/yyyy` 与 `yyyy-mm-dd`；只查位数与分隔符 |
| 10 | IPv4 校验 | `192.168.1.1`, `0.0.0.0`, `255.255.255.255`, `256.1.1.1`, `192.168.01.1`, `1.2.3.` | **0–255 + 禁前导零**（最易错） |

**✅ 完成情况（2026-09-25）**

| 项 | 结果 |
|---|---|
| 交付物 | `q2_regex/q2_regex.ipynb`，22 个单元格，全部已执行、输出已嵌入 |
| 环境信息 | 格 1 写明 Python 3.12.8 / 仅用标准库 `re` / 复现方式（作业要求） |
| 每题三要素 | pattern（`print` 显示）+ Python 调用 + 全部测试用例结果 |
| 验证 | 10/10 题输出与 PDF 期望一致 |

**十题的关键技巧**

| # | 技巧 |
|---|---|
| 1 | `[A-Za-z]+` + `fullmatch` |
| 2 | **负向后顾** `(?<![A-Za-z0-9_#])` + `#[A-Za-z]\w*` |
| 3 | 非末尾标签 `A-Za-z0-9?` 重复 + 末尾 `[A-Za-z]{2,}` |
| 4 | `\d+` |
| 5 | `\.` 转义 + `(?:csv\|json)` 交替 |
| 6 | 逐位写死 `[A-Za-z]\d[A-Za-z] \d[A-Za-z]\d` |
| 7 | **反向引用** `(.).*\1` |
| 8 | `re.sub(r"\s+", " ", s).strip()` |
| 9 | `\d{2}/\d{2}/\d{4}\|\d{4}-\d{2}-\d{2}`（一个表达式两格式） |
| 10 | 一段 `25[0-5]\|2[0-4]\d\|1\d\d\|[1-9]?\d`，`[1-9]?` 实现禁前导零，整体 `{3}` 重复 |

---

### Q3 · Data Sources and Acquisition Planning — 20 分

**场景**：大学图书馆要做「每日各分类借阅量」dashboard，同时要给员工看读者反馈。
**四个数据源**：A 每日 CSV 导出（`loan_id, book_id, loan_time`）· B 官方目录 API（JSON，含嵌套 `metadata` 可选字段）· C 公开目录网站（HTML，字段同 B）· D 反馈文本文件（自由格式 `.txt`）。
**前提**：A、B 已授权且信息足够；C 无额外字段；**不需要**登录自动化、真实 API 调用或实现数据库。

| 小问 | 分值 | 要求 |
|---|---|---|
| 1. Classify the data | 4 | 三个来源分别归为 structured / semi-structured / unstructured，各给一个理由；**要区分 HTML 文档的结构与其中可能包含的自由文本** |
| 2. Choose acquisition methods | 6 | 为 (i) 每日借阅记录 (ii) 书名与分类 (iii) 读者反馈 各选来源+方法并论证；**重点解释选 API 还是抓网站** |
| 3. Design a simple pipeline | 6 | 画图或编号流程，从采集到 dashboard 与反馈库。必须含：原始输入留存、校验/清洗、**关联借阅与目录数据的键**、最终输出。给出**两个具体的数据质量检查**并说明不合格记录怎么处理。**不得为未匹配的书臆造分类值** |
| 4. Explain crawling and scraping | 4 | 若 API 不可用改用 C：区分 **crawling** 与 **scraping** 两步；举**两个**礼貌/健壮性做法并说明各自达成什么 |

**提交**：书面答案约 **400–600 词** + pipeline 图或编号流程。**无需代码。**

**✅ 完成情况（2026-09-25）**

| 项 | 结果 |
|---|---|
| 交付物 | `q3_planning.ipynb`，四小问全部作答，**577 词** |
| 小问1 | A→structured（固定列）、B→semi-structured（自描述但嵌套/可选）、C→semi-structured（标签有结构但每页不同）、D→unstructured |
| 小问1 加分点 | 明确区分 **HTML 文档**（semi-structured）与**其中的自由文本**（unstructured） |
| 小问2 | (i)→A（只有它有借阅）、(ii)→B、(iii)→D；论证段覆盖四点：C 无额外字段 / API 返回结构化 JSON / 抓 HTML 解析脆弱 / B 已授权无需限速重试 |
| 小问3 | 编号流程 6 步：采集留存 → 校验清洗 → 按 `book_id` 左连接 → 未匹配标 `Unknown` → 两个质量检查 → 看板 + 反馈仓库 |
| 小问4 | crawling（跟 next 收集 URL）vs scraping（从详情页抽字段）；限速 + 有界重试，并说明各自作用 |
| 验收 | `q3_audit.py` → **29/29 通过** |

---

### Q4 · Data Visualization — 30 分

**数据集设定**：500 名学生，字段 `Student ID`（整数 1–500）、`Major`（分类：CS / Math / Physics）、`Gender`（二值：Male/Female）、`GPA`（连续 0.0–4.0）。

| 小问 | 要求 |
|---|---|
| 1 | 为**每个属性的分布**和**属性间关系**选择合适可视化方法并说明理由 |
| 2 | 用 Python **随机生成 500 条**记录，并用 (1) 选中的方法可视化 |
| 3 | 统计**各专业人数**并用**柱状图**展示 |
| 4 | 给定 `U ∈ R^{5×8}`、`V ∈ R^{5×8}`，`Similarity = softmax(U Vᵀ / √d)`，`d = 8`。随机初始化 `U`、`V` 并用**热力图**可视化相似度 |

**提交**：可运行代码 + 生成的学生数据 + 要求的可视化。

**✅ 完成情况（2026-09-25）**

| 项 | 结果 |
|---|---|
| 交付物 | `q4_visualization.ipynb`（12 格，3 张图输出已嵌入）+ `students.csv` |
| Part 1 | 选图说明：分类→柱状/饼图、连续→直方图、关系→分组柱状/箱线图；说明 Student ID 为标识符无分布 |
| Part 2 | 500 条数据 + **6 张图**（3 分布 + 3 关系），`np.random.seed(42)` 保证可复现 |
| Part 3 | `value_counts()` → 柱状图（CS 168 / Math 167 / Physics 165） |
| Part 4 | `softmax(U Vᵀ/√d)` 手写实现，**按 `axis=1`（每行归一化）**，5×5 热力图，每行和为 1 |
| 验收 | `q4_audit.py` → **32/32 通过** |

**踩过的坑**

1. **`ax=axes[行,列]` 不能省**：6 次画图都没指定位置 → 全叠在右下角一格，前 5 格空白。（matplotlib 最经典的坑）
2. **`np.clip` 的副作用**：GPA 超出 4.0 的值全被夹成正好 4.0，直方图最右侧出现小尖峰。数据合法，可接受。
3. **softmax 的轴**：`U Vᵀ` 是 5×5（行=用户，列=物品），故按 `axis=1` 让**每个用户**的分数和为 1，符合推荐系统语义。

---

## 3. 建议执行顺序

| 顺序 | 内容 | 理由 | 状态 |
|---|---|---|---|
| 0 | 环境搭建 + 任务总览 | 先把工具和地图备好 | ✅ 2026-09-17 |
| 1 | **Q1 写代码并跑起来** | 抓 50 本书有 ≥1s/请求的硬性限速，跑一次约 1–2 分钟；先启动，等待期间做别的 | ✅ 2026-09-25 |
| 2 | **Q2（1–5 题）** | 纯离线，可立即验证，正则需要手感 | ✅ 2026-09-25（1–10 题全部完成） |
| 3 | **Q4** | 纯离线，代码量大但套路固定 | ✅ 2026-09-25 |
| 4 | **Q2（6–10 题）** | 剩下的是硬骨头（日期、IPv4），单独留时间 | ⬜ 待做 |
| 5 | **Q3** | 纯写作，放到最后，此时对 crawling/scraping 已有 Q1 的实感 | ✅ 2026-09-25 |
| 6 | 打包提交 | 统一成单个 Notebook + 数据 + 日志 + HTML 样本 | ✅ 2026-09-29 |

**时间预估**：熟练 8–10 小时；正则/爬虫生手 15–20 小时。建议分 2–3 天。

---

## 4. 坑点备忘

**Q1**
- 翻页必须靠 HTML 里的 `next` 链接发现，硬编码 URL 直接扣分。
- `collected_at` 容易漏时区 → 用 `datetime.now(timezone.utc).isoformat()`。
- 请求日志要有 URL、时间戳、HTTP 状态码、失败时的错误信息。
- 价格字段要**去掉 `£` 符号**再转数字；评分在页面上是 CSS class（`star-rating Three`），不是数字文本。
- 库存文本形如 `In stock (22 available)`，要抽数字。

**Q2**
- 验证题一律 `re.fullmatch`，用 `re.match` 会漏掉尾部多余字符（如 `Hello123`）。
- 第 2 题 `tag#hidden` 里的 `#hidden` **不该**被提取 → 必须有负向后顾。
- 第 7 题 `.` 默认不匹配换行，但题干保证无换行，可直接用 `^(.).*\1$`。
- 第 9 题要**一个**表达式同时匹配两种格式 → 用 `|` 交替，别写两个 pattern。
- 第 10 题 `192.168.01.1` 必须判 **invalid**（前导零）；`1.2.3.` 必须 invalid（段数不足）。
- 正则建议用 raw string：`r"..."`。

**Q3**
- 「HTML 文档是 semi-structured」与「HTML 里的评论文本是 unstructured」是两回事，题干明确要求区分。
- 不能为未匹配到目录的书**编造 category**——要说明如何标记为 unknown 并单独报告。
- 关联键是 `book_id`。
- 字数 400–600 词，别写超。

**Q4**
- `GPA` 用 `np.random.uniform` 或截断正态；`Major`/`Gender` 用 `np.random.choice`。
- 第 4 题 `softmax` 要说明**按哪个轴归一化**（题面 `U Vᵀ` 是 5×5，通常对每行/最后一维做 softmax），热力图配文字说明。
- 属性分布：分类变量→柱状图/饼图，连续变量→直方图；关系：两个连续→散点，两个分类→分组柱状/热力图。

---

## 5. 提交前 Checklist

- [x] 写明 Python 版本（3.12.8）、包清单、复现命令（主 notebook 第 2 格）
- [x] Q1：代码 / 数据集(UTF-8) / 请求日志 / 1 列表页 HTML / 1 详情页 HTML / 150–250 词说明
- [x] Q1：恰好 50 条唯一记录，类型与范围校验有输出
- [x] Q2：10 题 × (正则 + Python 调用 + 全部测试用例结果)
- [x] Q3：400–600 词 + pipeline 图或编号流程
- [x] Q4：代码 + 生成的数据 + 所有可视化（含柱状图与热力图）
- [x] 未把 `.venv`、临时脚本、缓存文件打包进提交物（`q1/q3/q4_audit.py` 已排除，留在工作目录）
- [x] 文件名与路径**只用英文**，无空格

**⚠️ 提交前唯一要你手动做的事**：填主 notebook 第 0 格的 **姓名 / 学号 / 日期**（现在是 `(fill in)` 占位）。
**⚠️ 另需确认**：Canvas 上的 **Due date** 尚未查到。
