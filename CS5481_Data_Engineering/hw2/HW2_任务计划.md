# CS5481 Assignment 2 — 任务计划

> 来源：`CS5481_HW2_2026Fall.pdf`（5 页，4 题，100 分）
> Canvas 作业 id：`337128` ｜ 提交类型：`online_upload`（只收文件）
> **DDL：2026-10-27（周二）23:59 HKT**（Canvas 原始值 `2026-10-27T15:59:59Z`）
> 建立日期：2026-10-23

---

## 0. 一页速览

| 题 | 主题 | 分值 | 形式 | 预估工时 | 难度 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | LLM for Data Engineering | 20 | 跑 LLM + pandas | 3.5 h | ⭐⭐ | ⬜ |
| Q2 | Data Indexing（B+ 树） | 25 | **纯手算 + 画图** | 4.0 h | ⭐⭐⭐⭐ | ⬜ |
| Q3 | Data Querying（SQL） | 25 | 写 5 条 SQL | 2.5 h | ⭐⭐⭐ | ⬜ |
| Q4 | Recommender System | 30 | 概念 + 跑模型 | 4.5 h | ⭐⭐⭐⭐ | ⬜ |
| — | 环境准备 | — | 下载 + 装包 | ~~0.5 h~~ | ⭐ | ✅ **2026-10-23 完成** |
| — | 汇总与自检 | — | 拼 notebook | 1.5 h | ⭐ | ⬜ |

**合计约 16.5 h / 4 天 ≈ 每天 4 h**（含 20% 缓冲后约 5 h/天，留足摸鱼余量）

---

## 1. 基本信息

| 项 | 内容 |
| --- | --- |
| 课程 | CS5481 Data Engineering, Semester A 2026/27 |
| 总分 | 100 |
| 截止 | **2026-10-27（周二）23:59** |
| 剩余 | 10-23 起算 **4 天多** |
| 数据集 | MovieLens 100K（`u.user` / `u.data`）、MovieLens 1M（`ratings.dat` / `movies.dat`） |
| 数据许可 | 必须读 README 的格式说明与 terms of use |
| 依赖关系 | **四题完全独立**，可任意顺序做 |
| GPU | 不需要 |

---

## 2. 提交物清单（硬性，逐条打勾）

**形式二选一：**

```
□ 方案 A：单个 Jupyter Notebook（答案 + 代码 + 已执行输出，全在一个 .ipynb 里）
□ 方案 B：单个 PDF（书面答案 + 代码 + 输出） + 一个代码包
```

> 📌 **本次选方案 A（notebook）**——与 HW1 一致，Canvas 接受 `.ipynb`，且 Q1/Q4 天然需要代码与图。

**无论哪种都必须包含：**

```
□ 所有题目要求的输出文件（数据文件 / 图 / 结果表）
□ Python 版本、依赖包版本
□ random seed（Q4 要求 seed = 42）
□ 编程题：主要工作流步骤说明 + 结果简要分析
□ Q1：模型名 / 访问日期 / 每个 prompt 原文 / 输入 / 输出 ★
□ Q2：树图 + 每一步中间步骤 ★
□ Q3：所用 SQL 方言声明（MySQL / PostgreSQL / SQLite）
□ Q4：数据选择说明 / 划分规则 / 模型设置 / HR@10 / macro F1@10 /
        一个用户的实际推荐列表（含 movie_id、title、预测分）
```

---

## 3. 注意事项（红线 + 易扣分点）

### 3.1 全卷红线

```
🔴 notebook 提交前必须「全部 cell 重跑一遍」，输出要嵌进文件。空输出 = 没交。
🔴 Q1 的 LLM 使用记录缺一项就扣分（模型名/日期/prompt/输入/输出）
🔴 Q2 只画最终树、不画中间步骤 → 过程分全丢
🔴 Q3(c) 用了窗口函数（ROW_NUMBER / RANK / DENSE_RANK）→ 该小问 0 分
🔴 Q4(c) 用 RMSE 代替 HR@10 / F1@10 → 明确禁止，直接扣
🔴 Q1(c) 把 user_id / movie_id 当作连续数值特征 → 禁止
```

### 3.2 各题专属易错点

| 题 | 易错点 | 正确做法 |
| --- | --- | --- |
| Q1(b) | `zip_code` 被 pandas 读成数字，丢掉前导 0 | `dtype={'zip_code': str}` |
| Q1(b) | `user_id` 被改写 | 保持原值，不做任何映射 |
| Q1(c) | join 后行数变多（一对多） | 显式检查 join 基数，报告行数 |
| Q1(c) | 20 个用户里有人的评分在 `u.data` 中为空 | 说明「缺 user ID」检查结果，别硬凑 |
| Q1(c) | 生成的代码一次就成功 | **如实描述你的检查，不要编造 bug** |
| Q2 | 画节点时漏画空槽 | 每个节点画满 `p-1 = 2` 格 |
| Q2 | 没标层级 | 图旁标「3 层」或 L1/L2/L3 |
| Q2 | 叶子链箭头漏画 | 插入/删除后顺序会变，必须重画箭头 |
| Q3(a) | 漏掉 0 次参赛的人 | `LEFT JOIN`，不是 `JOIN` |
| Q3(c) | 先取「每人最佳」再按日期筛 | 题目明确：**先筛日期，再取最高分** |
| Q4(c) | 候选集搞错 | 只排「训练集出现过 且 该用户训练集没评过」的电影 |
| Q4(c) | 并列不按 movie_id 升序 | 排序键写成 `(-score, movie_id)` |
| Q4(c) | 忘记报「纳入 / 排除的用户数」 | 单独打印 |

---

## 4. 环境准备 ✅ 已完成（2026-10-23）

> 自检脚本：`~/Documents/CS5481/hw2/check_env.py`
> 任何时候想确认环境，跑一次：`cd ~/Documents/CS5481/hw2 && source ../.venv/bin/activate && python check_env.py`

### 4.1 实际安装结果

| 项 | 实际值 |
| --- | --- |
| Python | **3.12.15**（venv：`~/Documents/CS5481/.venv`） |
| numpy | 2.5.3 |
| pandas | 3.0.6 |
| scipy | **1.18.1**（新装） |
| matplotlib | 3.11.2 |
| **scikit-surprise** | **1.1.5**（新装，arm64 wheel，无需编译） |
| joblib / cloudpickle | 1.6.0 / 3.1.2（surprise 依赖，自动装） |
| sqlite3 | 3.54.0（Q3 自测用，窗口函数可用） |

### 4.2 数据

```
~/Documents/CS5481/hw2/data/
├── ml-100k/      u.data(100,000) · u.user(943) · u.item · u.occupation ...
└── ml-1m/        ratings.dat(1,000,209) · movies.dat(3,883) · users.dat
```

- `u.data`：tab 分隔，列 `user_id, movie_id, rating, timestamp`
- `u.user`：`|` 分隔，列 `user_id, age, gender, occupation, zip_code`（**zip_code 读成 str**）
- `ratings.dat`：`::` 分隔（用 `sep="::", engine="python"`）
- `movies.dat`：`::` 分隔，**编码用 `latin-1`**（否则会报 UnicodeDecodeError）

### 4.3 Notebook 内核

```
已注册内核：cs5481  →  显示名 "Python (CS5481 venv)"
打开 notebook 时选这个，不要选系统自带的 python3
```

### 4.4 目录结构

```
~/Documents/CS5481/hw2/
├── HW2_任务计划.md      ← 本文件
├── check_env.py         ← 环境自检
├── data/                ← 两个数据集
├── q1/ q2/ q3/ q4/      ← 各题工作区
└── submission/          ← 最终提交物
```

### 4.5 自检结果

```
✅ 包版本
✅ MovieLens 100K 读取       u.data (100000, 4) / u.user (943, 5)
✅ MovieLens 1M 读取         ratings.dat (1000209, 4) / movies.dat (3883, 3)
✅ Surprise load_from_df + build_full_trainset   943 users × 1682 items
✅ SVD 拟合（5000 条样本）    预测示例 r_ui=4.345
✅ sqlite3 3.54.0
```

**环境就绪，可以直接写作业。**

---

## 5. 四题任务拆解

---

### Q1 · LLM for Data Engineering（20 分）

**一句话**：让 LLM 干三件活（造数据 / 洗数据 / 写集成脚本），并把全过程记录下来。

#### (a) 造合成数据（5 分）

```
[25min] ▶ 打开 ChatGPT，先把 prompt 写进 notes_q1.md
```

**要做的：**

```
□ 让 LLM 生成恰好 20 条记录，列：user_id, movie_id, rating, timestamp
□ 约束：≥5 个用户、≥5 部电影、rating 为 1~5 整数、user-movie 对唯一
□ 同一轮让它给出画「rating 分布」的 Python 代码
□ 执行代码，保存图
□ 验证：记录数 == 20，rating 全在 [1,5]
```

**要交的**：prompt 原文 + LLM 输出 + 代码 + 图 + 验证结果

#### (b) 造脏数据 + 清洗（5 分）

**构造规则（必须精确照做）：**

```
取 u.user 前 20 条（按 user_id 排序）
字段：user_id, age, gender, occupation, zip_code

□ user 1、2 的 age → 缺失
□ user 3 的 gender → 缺失
□ user 4 的 occupation → 首字母大写（如 "student" → "Student"）
□ 追加 user 5、user 6 的完全副本（重复行）
```

```
[60min] ▶ 先用 pandas 把脏数据造出来并存成 dirty_users.csv
```

**让 LLM 做的**：

```
□ 缺失值处理
□ 重复行删除
□ occupation 标准化（统一大小写）
□ gender 与 occupation 的类别编码
```

**要交的**：脏输入 + prompt + 输出 + **你自己对缺失值策略的解释**

**验收：**

```
□ user_id 保持原值不变
□ zip_code 仍是字符串
□ 清洗后行数 = 20（副本被去掉）
□ gender 无缺失、occupation 全小写
```

#### (c) 集成 + 载入 Surprise（10 分）

```
[90min] ▶ 让 LLM 生成脚本的第一版，先只看它怎么读 u.data
```

**要做的：**

```
□ LLM 生成可运行脚本：
    · 读 u.data（列：user_id, movie_id, rating, timestamp）
    · 只保留 (b) 里那 20 个用户的评分
    · 与清洗后的用户元数据 join
□ 产出两张表：
    (i)  ratings + metadata 的集成表
    (ii) 只含 user_id, movie_id, rating 的三列表（给 Surprise 用）
□ 用 Reader(rating_scale=(1,5)) 载入 Surprise 的 Dataset
□ 展示两张表的前 5 行
□ 检查：join 基数、有没有缺 user_id / movie_id / rating
□ 不用训练模型
```

**要交的**：原始代码（LLM 第一版）+ 最终代码 + prompt + **change log（你改了什么、为什么）**

**验收：**

```
□ 两张表的前 5 行都贴在 notebook 里
□ 打印了「集成表行数 / u.data 中 20 用户的评分数」，能解释差异
□ 缺值检查三项各打印一次
□ Surprise Dataset 能成功构造（不报错）
```

---

### Q2 · Data Indexing（25 分）

**一句话**：从一张 B+ 树图出发，手算重建、插入、删除，全程画图。

#### 先确认参数（自己核一遍）

```
图中每个节点 2 格   →  p - 1 = 2  →  p = 3
（待你对照原图核实后再往下做）
```

#### (a) 反推 p（5 分）

```
[20min] ▶ 拿张纸，数一下图里每个节点有几个格子
```

```
□ 写出 p 是多少，以及从图上哪里看出来的
□ 非根叶子的最多键数 = p - 1
□ 非根叶子的最少键数 = ceil((p-1)/2)
□ 非根内部节点最少孩子数 = ceil(p/2)
```

#### (b) 重建更高的树（6 分）

```
[70min] ▶ 画空树 + 插入第一个键 31
```

```
插入顺序：31, 44, 51, 61, 63, 87, 93, 95, 96

□ 空叶子根开始，逐个插入
□ **每当层数增加**，画一张图
□ 画最终树
□ 每个节点画满 2 格（含空槽）
□ 叶子链箭头画出来
```

**分裂规则（题面原文的落地版）：**

```
叶子溢出（键数 = p = 3）：
   排序后 → 左边 floor(p/2) 个键，右边剩下的
   把右边的最小键复制到父节点

内部溢出（孩子数 = p+1 = 4）：
   左边 floor((p+1)/2) 个孩子，右边剩下的
   提升合适的分隔键
```

#### (c) 在给定树上依次插入（6 分）

```
[70min] ▶ 先只做插入 42，画完再继续
```

```
插入顺序：42, 94, 29
□ 每次插入后画一张树
□ 注意 94 可能引发内部节点分裂
```

#### (d) 用最少删除压成两层（8 分）★最难

```
[90min] ▶ 先数一下 (b) 的最终树有几层、几个节点
```

```
□ 从 (b) 的最终树出发（不是 (c) 的树！）
□ 设计一个删除序列，让树变成正好 2 层
□ 每删掉一个节点，画一张图
□ **论证为什么更少的删除次数不可能做到** ← 这是分数的大头
```

**删除下溢规则（题面原文的落地版）：**

```
1. 先向左兄弟借（若其高于最小占用）
2. 否则向右兄弟借（若可以）
3. 都借不到 → 合并（优先与左兄弟，否则右兄弟）
4. 兄弟必须同父
5. 内部节点递归应用
6. 根只剩一个孩子 → 用该孩子替代根
```

**验收（Q2 整体）：**

```
□ 所有树图都用「2 格 + 空槽」的画法
□ 每张图旁标了层数
□ 叶子链箭头随插入/删除更新
□ (d) 有明确的「为什么不能更少」的论证段落
```

---

### Q3 · Data Querying（25 分）

**一句话**：编程挑战赛的颁奖场景，写 5 条 SQL。**不要求实现，但要能跑通。**

#### 表结构

```
Participants(participant_id INT, name VARCHAR, email VARCHAR)
Challenges(challenge_id INT, title VARCHAR, prize INT)
Attempts(attempt_id INT, participant_id INT, challenge_id INT,
         score INT, attempt_date DATE)

主键：每个 *_id
外键：Attempts.participant_id → Participants
     Attempts.challenge_id   → Challenges
全非 NULL；score ∈ [0,100]；prize ≥ 0
```

#### 核心业务规则（所有小问共用）

```
① 每个挑战里，每人取「最高分」的那次；同分取 attempt_id 最小
② 把这些最佳成绩按 score 降序、attempt_id 升序排名
③ 前三名**不同的选手**各拿该挑战的**全额奖金**
④ 不足 3 人 → 全拿；无人参赛 → 不发钱
```

```
[150min] ▶ 先在纸上把 (a) 的 SQL 骨架写出来，别开电脑
```

**五个小问：**

```
□ (a) participant_id, name, 参赛的不同挑战数
       条件：> 全体选手（含 0 次的）的平均数
       排序：count DESC, participant_id ASC
       提示：LEFT JOIN + HAVING + 子查询算平均（含 0 的选手）

□ (b) challenge_id, title, 实际发出的总奖金
       要求：含无人参赛的挑战（发 0）
       排序：challenge_id ASC

□ (c) 2026-09-15 当天，每个挑战的最高分 attempt
       同分取 attempt_id 最小
       返回 attempt_id, participant_id, name, score
       排序：challenge_id ASC
       🔴 禁用窗口函数 → 用相关子查询 / NOT EXISTS
       🔴 先按日期筛，再取最高分（不是先取每人最佳）

□ (d) 参赛 ≥1 次的人：总分 / 挑战数 / 平均分
       只算每人每个挑战的「最佳成绩」
       平均分要返回小数
       排序：total DESC, participant_id ASC

□ (e) 从没提交过的人：participant_id, name, email
       排序：participant_id ASC
       提示：NOT EXISTS 或 LEFT JOIN ... IS NULL
```

**验收：**

```
□ 开头声明 SQL 方言（建议 SQLite 或 PostgreSQL，二选一并统一）
□ 每条 SQL 都在本地建表跑通了（自己造 10~20 行测试数据）
□ 每条 SQL 至少验证「含 0 情况的边界」一次
□ (c) 里 grep 一下没有 ROW_NUMBER / RANK
```

---

### Q4 · Recommender System（30 分）

#### (a) 内容推荐 vs 协同过滤（8 分）

```
[25min] ▶ 在纸上写「内容推荐，一句话 + 用什么信息」
```

```
□ 内容推荐：用什么信息 / 一个优点 / 一个局限
□ 协同过滤：用什么信息 / 一个优点 / 一个局限
（建议做成对照表）
```

#### (b) 冷启动 + 缓解策略（8 分）

```
[25min] ▶ 写下「新用户冷启动」的定义
```

```
□ 新用户冷启动：问题是什么、如何影响推荐质量
□ 新物品冷启动：同上
□ ≥2 种缓解策略，各自说明解决哪一类冷启动
（例如：用人口统计信息 / 用内容特征 / 用热门兜底 / 主动询问偏好）
```

#### (c) 实现 top-10 推荐（14 分）★工作量最大

**先做选择：**

```
数据选项（二选一，同分）：
  ① 全量：ratings.dat 全部评分
  ② 子集：按评分次数取 top 1000 用户（并列按 user_id 升序），
          再在这些用户里取 top 1000 电影（并列按 movie_id 升序）

👉 建议选 ②（子集），并报告「剩余评分的条数」
```

```
[45min] ▶ 先把子集筛选那 10 行代码写出来，打印用户数/电影数/评分数
```

**必做流程：**

```
□ 每人 80% 训练 / 20% 测试，seed = 42
□ 每边至少留 1 条；写出你的取整规则（round / floor / ceil）
□ 少于 2 条保留评分的用户剔除，报告剔除人数
□ 模型三选一：user-CF / item-CF / 矩阵分解
□ 只用训练集拟合
□ 对每个用户：候选 = 训练集出现过 且 该用户训练集没评过的电影
□ 推荐 top-10，**并列按 movie_id 升序**
□ 定义 R_u = 该用户测试集里 rating ≥ 4 且出现在训练集电影目录中的电影
□ 评估对象：R_u 非空 且 候选电影 ≥ 10 的用户
□ 报告纳入用户数 / 排除用户数
```

**指标（公式照抄，别改）：**

```
h_u = |L_u ∩ R_u|                     L_u = top-10 列表

HR@10        = mean_u 1[h_u > 0]
P_u          = h_u / 10
Recall_u     = h_u / |R_u|
F1_u         = 2·P_u·Recall_u / (P_u + Recall_u)
               （h_u = 0 时 F1_u = 0）
macro F1@10  = mean_u F1_u
```

**要交的：**

```
□ 代码
□ 数据选择说明 + 划分描述 + 模型设置
□ HR@10 数值
□ macro F1@10 数值
□ 一个评估用户的实际推荐列表（movie_id + title + 预测分）
□ 指出列表里哪些命中了该用户的测试集相关电影
□ 结果讨论 + 一个模型局限
```

**验收：**

```
□ 打印了：用户数、电影数、评分数、剔除用户数、纳入/排除用户数
□ tie-break 用的是 (-score, movie_id)
□ 指标是手算代码算的，不是凭印象写的
□ 有 title 映射（读 movies.dat）
```

---

## 6. 四天规划（时间预算制，不排时段）

> 规则：**按「当前精力」从菜单里挑**，不按时间。
> 高精力 → 挑 Q2(d)；中等 → 45 min 块；低精力/碎片 → 20 min 块。
> **8–10 h 是上限，不是目标**；提前做完的时间归自己。

### Day 1 · 周五 10-23

```
✅ 环境已就绪（见 §4），今天直接从题目开始

□ [60min] ▶ 打开 PDF 第 3 页，盯着树数格子
   Q2(a) 写完 + Q2(b) 插入前 4 个键

□ [45min] ▶ 打开 notes_q1.md
   Q1(a) 生成 20 条数据 + 画分布图
```

**Day 1 目标：Q2 起个头 + Q1(a) 收掉**（约 1.75 h）

### Day 2 · 周六 10-24

```
□ [90min] ▶ 接着插 61
   Q2(b) 画完最终树 + Q2(c) 三次插入

□ [90min] ▶ 数一下 (b) 最终树有几层
   Q2(d) 删除序列 + 「为什么不能更少」的论证

□ [50min] ▶ 打开 Q4 题面，写「内容推荐，一句话」
   Q4(a)(b) 概念题全部写完
```

**Day 2 目标：Q2 全部收掉（这是最硬的骨头），Q4 概念部分完成**（约 3.8 h）

### Day 3 · 周日 10-25

```
□ [45min] ▶ 写子集筛选那 10 行
   Q4(c) 数据准备 + 划分（seed=42）

□ [90min] ▶ 先写一个 user-CF 的朴素版跑通
   Q4(c) 模型 + top-10 + 两个指标

□ [120min] ▶ 新建 q3.sql，先写 (a)
   Q3 五条 SQL + 本地建表自测
```

**Day 3 目标：Q4(c) 出数值，Q3 写完**（约 4.25 h）

### Day 4 · 周一 10-26

```
□ [90min] ▶ 打开 ChatGPT，先把 prompt 记进 notes
   Q1(b) 脏数据 + 清洗

□ [90min] ▶ 让 LLM 生成第一版集成脚本
   Q1(c) join + Surprise 载入 + change log

□ [60min] ▶ 新建 CS5481_HW2_YuXXXX.ipynb
   拼 notebook：四题按序整理 + 版本/seed + 重跑全部 cell
```

**Day 4 目标：Q1 收掉，整卷成稿**（约 4 h）

### Day 5 · 周二 10-27（缓冲）

```
□ [30min] 对照 §2 提交物清单 + §7 自检逐条过
□ [15min] 提交 Canvas，**提交后立刻重新下载自己的文件确认能打开**
```

---

## 7. 提交前自检清单

```
【形式】
□ 只有 1 个 .ipynb（或 PDF + 代码包）
□ 所有 cell 都重跑过一遍，输出已嵌入
□ 文件里没有本地绝对路径（/Users/user/...）
□ 没有报错信息残留在输出里

【全卷要求】
□ Python 版本写了吗
□ 包版本写了吗（pandas / numpy / surprise / matplotlib）
□ random seed 写了吗（Q4 = 42）

【Q1】
□ 20 条记录 + rating 分布图
□ 脏数据构造的 4 条规则逐条对得上
□ prompt 原文全在（a/b/c 三处）
□ change log 有
□ 两张表的前 5 行都贴了
□ join 基数 和 缺值检查 都打印了

【Q2】
□ p 的推导写出依据
□ 每个节点 2 格（含空槽）
□ (b) 层数增加的图都画了
□ (c) 三张插入图
□ (d) 有「为什么不能更少」的论证
□ 叶子箭头方向/顺序正确

【Q3】
□ 声明了 SQL 方言
□ 五条 SQL 都在本地跑通
□ (c) 没有窗口函数
□ (a)(b)(e) 处理了「0 次」的情况

【Q4】
□ 数据选项写清楚（全量 or 子集）
□ 划分规则 + 取整规则写了
□ 剔除用户数、纳入/排除用户数都报了
□ HR@10 和 macro F1@10 是两个独立数值
□ 一个用户的推荐列表含 title 和预测分
□ 有结果讨论 + 一个局限
```

---

## 8. 风险与应对

| 风险 | 概率 | 应对 |
| --- | --- | --- |
| `scikit-surprise` 装不上（需要编译） | 中 | 先试 `pip install scikit-surprise`；失败则 `brew install gcc` 后重试，或用 conda |
| Q2(d) 卡住推不出「最少次数」 | **高** | 先枚举「删 1 个 / 2 个 / 3 个」各自会发生什么，用排除法论证 |
| Q4(c) 跑太久 | 中 | 走子集（1000×1000）；若还慢，先用 100 用户验证管线通不通，再放大 |
| Q1 的 LLM 输出不能用 | 中 | 这是**允许发生**的——题目明确要求「修正错误并写 change log」，如实记录反而加分 |
| 最后一天才发现 notebook 输出丢了 | 中 | Day 4 就拼好稿，Day 5 只做检查 |

---

## 9. 进度追踪

| 日期 | 计划 | 实际完成 | 卡在哪 | 明天的第一件事 |
| --- | --- | --- | --- | --- |
| 10-23 | 环境 + Q2(a)(b)初 + Q1(a) | | | |
| 10-24 | Q2 全 + Q4(a)(b) | | | |
| 10-25 | Q4(c) + Q3 | | | |
| 10-26 | Q1 + 拼稿 | | | |
| 10-27 | 自检 + 提交 | | | |
