# 【CS6382 算法分析与博弈论 / Algorithm Analysis and Game Theory】 生词表

## Introduction（课程介绍）

> 来源文件：Introduction.pptx

### 一、课程范围（Course Scope）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **algorithm** | /ˈælɡərɪðəm/ | 算法 | 考研 | algorithm analysis 算法分析；本课核心词 |
| **greedy** | /ˈɡriːdi/ | 贪心的 | CET-6 | greedy algorithm 贪心算法；非"贪婪"字面义 |
| ⭐ **dynamic programming** | /daɪˈnæmɪk ˈprəʊɡræmɪŋ/ | 动态规划 | 科研 | 缩写 DP；不是"动态编程" |
| **divide and conquer** | /dɪˈvaɪd ənd ˈkɒŋkə/ | 分治（分而治之） | 科研 | 缩写 D&C；算法设计范式 |
| ⭐ **approximation** | /əˌprɒksɪˈmeɪʃn/ | 近似 | 考研 | approximation algorithm 近似算法 |
| **randomized** | /ˈrændəmaɪzd/ | 随机化的 | 科研 | randomized algorithm 随机算法 |
| **streaming** | /ˈstriːmɪŋ/ | 流式（处理） | CET-6 | streaming algorithm 流算法 |
| **amortized analysis** | /əˈmɔːtaɪzd əˈnæləsɪs/ | 摊还分析 | 科研 | 与"平均分析 average-case"不同 |
| ⭐ **game theory** | /ɡeɪm ˈθɪəri/ | 博弈论 | 科研 | 本课后半段主题 |
| ⭐ **Nash equilibrium** | /næʃ ˌiːkwɪˈlɪbriəm/ | 纳什均衡 | 科研 | 复数 equilibria；缩写 NE |
| **cooperative** | /kəʊˈɒpərətɪv/ | 合作的 | CET-6 | cooperative game 合作博弈 |
| ⭐ **mechanism design** | /ˈmekənɪzəm dɪˈzaɪn/ | 机制设计 | 科研 | 反向博弈论 |
| **auction** | /ˈɔːkʃn/ | 拍卖 | CET-6 | 搭配 hold/win an auction |
| **matching** | /ˈmætʃɪŋ/ | 匹配 | CET-6 | 图论义：边的配对 |
| **fair division** | /feə dɪˈvɪʒn/ | 公平分配 | 科研 | 公平切分资源 |
| **facility location** | /fəˈsɪləti ləʊˈkeɪʃn/ | 设施选址（博弈） | 科研 | 常与博弈论结合 |
| **scheduling** | /ˈʃedjuːlɪŋ/ | 调度 | 考研 | job scheduling 作业调度 |

### 二、考核与作业（Assessment）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| **assessment** | /əˈsesmənt/ | 考核，评估 | CET-6 | course assessment 课程考核 |
| **bonus** | /ˈbəʊnəs/ | 加分，额外奖励 | CET-4 | bonus marks 加分 |
| ⭐ **ad hoc** | /ˌæd ˈhɒk/ | 临时的，即席的 | 考研 | ad hoc questions 即席提问 |
| **assignment** | /əˈsaɪnmənt/ | 作业，任务 | CET-4 | 缩写 asgmt |
| **deadline** | /ˈdedlaɪn/ | 截止日期 | CET-4 | meet/miss the deadline |
| ⭐ **theorem** | /ˈθɪərəm/ | 定理 | 考研 | proving theorems 证明定理 |
| **quiz** | /kwɪz/ | 小测，测验 | CET-4 | 复数 quizzes |

## 1. Review of Algorithms（算法复习）

> 来源文件：1. Review of Algorithms.pptx

### 一、算法设计方法（Algorithm Design Techniques）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **enumeration** | /ɪˌnjuːməˈreɪʃn/ | 枚举 | 考研 | 最朴素的方法；enumerate 动词 |
| **greedy** | /ˈɡriːdi/ | 贪心的 | CET-6 | 每次取当前"最优"选择 |
| **optimal** | /ˈɒptɪməl/ | 最优的 | 考研 | optimal solution 最优解 |
| **brute force** | /bruːt fɔːs/ | 暴力（枚举）法 | 科研 | brute force solution 暴力解 |
| **recursive** | /rɪˈkɜːsɪv/ | 递归的 | 考研 | recursive algorithm 递归算法 |
| **recurrence relation** | /rɪˈkʌrəns rɪˈleɪʃn/ | 递归关系（式） | 科研 | 常简写 recurrence |
| ⭐ **memoize** | /ˈmeməwaɪz/ | 记忆化 | 科研 | memoization 记忆化搜索 |
| **top-down** | /ˌtɒp ˈdaʊn/ | 自顶向下 | 科研 | top-down approach |
| **bottom-up** | /ˌbɒtəm ˈʌp/ | 自底向上 | 科研 | 通常更高效 |

### 二、算法分析与状态设计（Analysis & State Design）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **complexity** | /kəmˈpleksəti/ | 复杂度 | 考研 | time/space complexity |
| **instance** | /ˈɪnstəns/ | 实例 | CET-6 | 一个具体输入 |
| ⭐ **state** | /steɪt/ | 状态 | CET-6 | 本课为 DP 的"状态"义，非"国家/陈述" |
| **state space** | /steɪt speɪs/ | 状态空间 | 科研 | table entry definition 表项定义 |
| **state transition function** | /steɪt trænˈzɪʃn ˈfʌŋkʃn/ | 状态转移函数 | 科研 | 缩写 STF |
| **branch** | /brɑːntʃ/ | 分支 | CET-6 | 决策的分支数 |
| **subproblem** | /ˌsʌbˈprɒbləm/ | 子问题 | 科研 | 也写 sub-problem |
| **discrete** | /dɪˈskriːt/ | 离散的 | 考研 | discrete function 离散函数 |
| **substitution method** | /ˌsʌbstɪˈtjuːʃn ˈmeθəd/ | 代入法 | 科研 | 用于证明递归式上界 |

### 三、具体问题与结构（Problems & Structures）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| **matrix** | /ˈmeɪtrɪks/ | 矩阵 | CET-6 | 复数 matrices |
| **slope** | /sləʊp/ | 斜率 | CET-6 | slope of the line 直线斜率 |
| **curve** | /kɜːv/ | 曲线 | CET-6 | function curve 函数曲线 |
| **median** | /ˈmiːdiən/ | 中位数 | 考研 | median of medians 中位数的中位数 |
| ⭐ **pivot** | /ˈpɪvət/ | 枢轴，基准元素 | 科研 | 快排选 pivot |
| **partition** | /pɑːˈtɪʃn/ | 划分，分区 | 考研 | partition algorithm 划分算法 |
| **descending order** | /dɪˈsendɪŋ ˈɔːdə/ | 降序 | CET-6 | 反义 ascending order |
| **contiguous** | /kənˈtɪɡjuəs/ | 连续的 | 考研 | contiguous subarray 连续子数组 |
| **subarray** | /ˈsʌbəreɪ/ | 子数组 | 科研 | 也写 sub-array |
| ⭐ **maximum-subarray problem** | /ˈmæksɪməm ˈsʌbəreɪ ˈprɒbləm/ | 最大子数组问题 | 科研 | 经典分治/DP 例题 |
| **net change** | /net tʃeɪndʒ/ | 净变化 | CET-6 | 股票问题中的每日变化 |
| **sub-sequence** | /ˈsʌb ˌsiːkwəns/ | 子序列 | 科研 | 注意与 substring（子串）区别 |
| ⭐ **longest common sub-sequence (LCS)** | /ˈlɒŋɡɪst ˈkɒmən ˈsʌb ˌsiːkwəns/ | 最长公共子序列 | 科研 | 经典 DP 问题 |

## 2. Approximation Algorithms（近似算法）

> 来源文件：2. Approximation Algorithms (new).pptx

### 一、近似算法基础（Approximation Basics）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **approximation algorithm** | /əˌprɒksɪˈmeɪʃn ˈælɡərɪðəm/ | 近似算法 | 科研 | 缩写 approx. algo. |
| ⭐ **approximation ratio** | /əˌprɒksɪˈmeɪʃn ˈreɪʃiəʊ/ | 近似比 | 科研 | 也称 approximation factor |
| ⭐ **feasible solution** | /ˈfiːzəbl səˈluːʃn/ | 可行解 | 科研 | feasible 可行的 |
| **optimal solution** | /ˈɒptɪməl səˈluːʃn/ | 最优解 | 科研 | 缩写 OPT |
| ⭐ **polynomial time** | /ˌpɒlɪˈnəʊmiəl taɪm/ | 多项式时间 | 科研 | poly-time；反义 exponential time |
| **pseudo-polynomial** | /ˌsjuːdəʊ ˌpɒlɪˈnəʊmiəl/ | 伪多项式 | 科研 | 与输入数值大小有关 |
| ⭐ **NP-hard** | /ˌen piː ˈhɑːd/ | NP 难（的） | 科研 | 也用于优化问题 |
| **NP-complete** | /ˌen piː kəmˈpliːt/ | NP 完全（的） | 科研 | 判定问题类 |
| ⭐ **reduction** | /rɪˈdʌkʃn/ | 归约 | 科研 | reduce A to B 把 A 归约到 B |
| **strong NP-completeness** | /strɒŋ ˌen piː kəmˈpliːtnəs/ | 强 NP 完全性 | 科研 | 即使数值小也 NP 难 |
| **decision problem** | /dɪˈsɪʒn ˈprɒbləm/ | 判定问题 | 科研 | 输出 Yes/No |
| **optimization problem** | /ˌɒptɪmaɪˈzeɪʃn ˈprɒbləm/ | 优化问题 | 科研 | 求最大/最小值 |
| **exponentially** | /ˌekspəˈnenʃəli/ | 指数级地 | 科研 | exponentially large integers |
| **integer** | /ˈɪntɪdʒə/ | 整数 | CET-4 | 缩写 int |

### 二、经典 NP 难问题（Classic NP-hard Problems）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **Vertex Cover** | /ˈvɜːteks ˈkʌvə/ | 顶点覆盖（问题） | 科研 | 本讲重点例题 |
| ⭐ **Set Cover** | /set ˈkʌvə/ | 集合覆盖（问题） | 科研 | 贪心近似 log n |
| ⭐ **Independent Set** | /ˌɪndɪˈpendənt set/ | 独立集（问题） | 科研 | 与顶点覆盖互补 |
| ⭐ **Knapsack** | /ˈnæpsæk/ | 背包（问题） | 科研 | 0-1 knapsack / fractional |
| **Subset-Sum** | /ˈsʌbset sʌm/ | 子集和（问题） | 科研 | 数值型 NP 完全 |
| **Partition** | /pɑːˈtɪʃn/ | 划分（问题） | 科研 | PARTITION problem |
| ⭐ **Travelling Salesman Problem (TSP)** | /ˈtrævlɪŋ ˈseɪlzmən ˈprɒbləm/ | 旅行商问题 | 科研 | 缩写 TSP |
| ⭐ **Hamiltonian Cycle / Path** | /ˌhæmɪlˈtəʊniən ˈsaɪkl/ | 哈密顿回路／路径 | 科研 | NP 完全 |
| **metric TSP** | /ˈmetrɪk/ | 度量 TSP（满足三角不等式） | 科研 | 可有常数近似 |
| **spanning tree** | /ˈspænɪŋ triː/ | 生成树 | 科研 | MST 最小生成树 |
| **depth-first search (DFS)** | /depθ fɜːst sɜːtʃ/ | 深度优先搜索 | 科研 | depth-first ordering |
| **tour** | /tʊə/ | 巡回路线 | 考研 | TSP tour |
| **triangle inequality** | /ˈtraɪæŋɡl ˌɪnɪˈkwɒləti/ | 三角不等式 | 科研 | 度量空间性质 |
| **vertex** | /ˈvɜːteks/ | 顶点 | 考研 | 复数 vertices；缩写 v |
| **endpoint** | /ˈendpɔɪnt/ | 端点 | CET-6 | edge endpoint 边的端点 |
| **degree** | /dɪˈɡriː/ | 度（数） | CET-6 | 图论义，非"程度/学位" |
| **disjoint** | /dɪsˈdʒɔɪnt/ | 不相交的 | 考研 | edge disjoint 边不相交 |
| **incident** | /ˈɪnsɪdənt/ | 关联的 | 考研 | edge incident to vertex 边关联于顶点 |
| **matching** | /ˈmætʃɪŋ/ | 匹配 | CET-6 | 无公共端点的边集 |

### 三、线性规划与证明技巧（Linear Programming & Proof）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **linear programming (LP)** | /ˈlɪniə ˈprəʊɡræmɪŋ/ | 线性规划 | 科研 | 缩写 LP |
| **integer programming** | /ˈɪntɪdʒə ˈprəʊɡræmɪŋ/ | 整数规划 | 科研 | ILP；NP 难 |
| ⭐ **LP relaxation** | /ˌriːlækˈseɪʃn/ | 线性规划松弛 | 科研 | relax 放宽整数约束 |
| **rounding** | /ˈraʊndɪŋ/ | 取整（舍入） | 科研 | LP rounding 舍入法 |
| **simplex algorithm** | /ˈsɪmpleks ˈælɡərɪðəm/ | 单纯形算法 | 科研 | Dantzig 1947 |
| **ellipsoid algorithm** | /ɪˈlɪpsɔɪd ˈælɡərɪðəm/ | 椭球算法 | 科研 | Khachiyan 1979 |
| **interior point** | /ɪnˈtɪəriə pɔɪnt/ | 内点（法） | 科研 | 多项式时间解 LP |
| **local search** | /ˈləʊkl sɜːtʃ/ | 局部搜索 | 科研 | 设计技巧之一 |
| ⭐ **lemma** | /ˈlemə/ | 引理 | 科研 | 复数 lemmas/lemmata |
| **theorem** | /ˈθɪərəm/ | 定理 | 考研 | Theorem/Claim/Lemma 递进 |
| **claim** | /kleɪm/ | 断言，命题 | 考研 | Claim 1/2 分点陈述 |
| **observation** | /ˌɒbzəˈveɪʃn/ | 观察（结论） | CET-6 | Observation: … 引出小结论 |
| **tight** | /taɪt/ | 紧的（界） | 考研 | tight bound 紧界 |
| **conjecture** | /kənˈdʒektʃə/ | 猜想 | 考研 | 未证命题 |
| **disprove** | /dɪsˈpruːv/ | 反驳，证伪 | 考研 | 反义 prove |
| **hardness** | /ˈhɑːdnəs/ | 困难性 | 科研 | hardness of approximation 近似困难性 |
| **fractional** | /ˈfrækʃənl/ | 可分割的，分数的 | 科研 | fractional view 分数视角 |
| **arbitrary** | /ˈɑːbɪtrəri/ | 任意的 | CET-6 | pick an arbitrary vertex |
| **formulation** | /ˌfɔːmjuˈleɪʃn/ | 形式化，建模 | 科研 | vertex cover formulation |

## 3. Online Algorithms（在线算法）

> 来源文件：3. Online Algorithms (new).pptx

### 一、在线算法基础（Online Algorithm Basics）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **online algorithm** | /ˌɒnˈlaɪn ˈælɡərɪðəm/ | 在线算法 | 科研 | 输入逐块到达 |
| **offline** | /ˌɒfˈlaɪn/ | 离线的 | 科研 | offline optimal 离线最优 |
| ⭐ **competitive ratio** | /kəmˈpetətɪv ˈreɪʃiəʊ/ | 竞争比 | 科研 | 与 approximation ratio 类比 |
| **worst-case guarantee** | /wɜːst keɪs ˌɡærənˈtiː/ | 最坏情况保证 | 科研 | 在线算法的性能承诺 |
| **benchmark** | /ˈbentʃmɑːk/ | 基准 | 考研 | benchmark = 最优离线算法 |
| ⭐ **deterministic** | /dɪˌtɜːmɪˈnɪstɪk/ | 确定性的 | 科研 | deterministic algorithm |
| **randomized** | /ˈrændəmaɪzd/ | 随机化的 | 科研 | 可突破确定性下界 |
| ⭐ **adversary** | /ˈædvəsəri/ | 对手，对抗者 | 科研 | adversary argument 对抗论证 |
| **revoke** | /rɪˈvəʊk/ | 撤销 | 考研 | decisions cannot be revoked |
| **reveal** | /rɪˈviːl/ | 揭示，披露 | CET-6 | input is revealed piece by piece |
| **interactively** | /ˌɪntərˈæktɪvli/ | 交互地 | CET-6 | operate interactively over time |
| **tradeoff** | /ˈtreɪdɒf/ | 权衡 | CET-6 | make a tradeoff 做权衡 |
| **threshold** | /ˈθreʃhəʊld/ | 阈值 | 考研 | 决策切换的临界值 |
| **in advance** | /ɪn ədˈvɑːns/ | 事先，预先 | CET-6 | know the input in advance |
| **strategy** | /ˈstrætədʒi/ | 策略 | CET-4 | 复数 strategies |

### 二、在线问题（Online Problems）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| ⭐ **Ski-Rental Problem** | /ˈskiː rentl ˈprɒbləm/ | 滑雪租赁问题 | 科研 | 在线算法入门范例 |
| **rent-or-buy** | /rent ɔː baɪ/ | 租或买（问题） | 科研 | rent-or-buy problem |
| ⭐ **Secretary Problem** | /ˈsekrətri ˈprɒbləm/ | 秘书问题 | 科研 | 最优停止，阈值约 1/e |
| ⭐ **Prophet Inequality** | /ˈprɒfɪt ˌɪnɪˈkwɒləti/ | 先知不等式 | 科研 | 先知 vs 在线，1/2 界 |
| **Pandora's Box** | /pænˈdɔːrəz bɒks/ | 潘多拉魔盒（问题） | 科研 | 在线信息获取模型 |
| ⭐ **Multi-armed Bandit** | /ˌmʌlti ɑːmd ˈbændɪt/ | 多臂老虎机（问题） | 科研 | 探索-利用权衡 |
| ⭐ **Online Bipartite Matching** | /ˌɒnˈlaɪn baɪˈpɑːtaɪt ˈmætʃɪŋ/ | 在线二分匹配 | 科研 | 顶点逐个到达 |
| **bipartite** | /baɪˈpɑːtaɪt/ | 二分的 | 科研 | bipartite graph 二分图 |
| **online dispatching** | /ˌɒnˈlaɪn dɪˈspætʃɪŋ/ | 在线调度分发 | 科研 | dispatch 分派 |
| **ridesharing** | /ˈraɪdʃeərɪŋ/ | 拼车，共乘 | CET-6 | 在线调度应用 |
| **online learning** | /ˌɒnˈlaɪn ˈlɜːnɪŋ/ | 在线学习 | 科研 | 机器学习交叉方向 |
| **combinatorial optimization** | /kəmˌbaɪnəˈtɔːriəl ˌɒptɪmaɪˈzeɪʃn/ | 组合优化 | 科研 | 缩写 CO |
| **stochasticity** | /ˌstɒkəˈstɪsəti/ | 随机性 | 科研 | stochastic 随机的 |

### 三、在线调度与匹配应用（Scheduling & Matching）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| ---- | ---- | -------- | ---- | ---- |
| **least-loaded algorithm** | /liːst ˈləʊdɪd ˈælɡərɪðəm/ | 最小负载算法 | 科研 | 缩写 LLA |
| **load** | /ləʊd/ | 负载 | CET-6 | smallest load 最小负载 |
| **assign** | /əˈsaɪn/ | 分配，指派 | CET-4 | assign a job to a machine |
| **arrival** | /əˈraɪvl/ | 到达 | CET-6 | vertex arrival 顶点到达 |
| **applicant** | /ˈæplɪkənt/ | 申请者 | CET-6 | job applicant 求职者 |
| **advertiser** | /ˈædvətaɪzə/ | 广告商 | CET-6 | online advertising 在线广告 |
| **candidate** | /ˈkændɪdət/ | 候选人 | CET-6 | best candidate 最佳候选人 |
| **lease** | /liːs/ | 租赁 | CET-6 | rent, lease, or buy |
| **multislope** | /ˌmʌltiˈsləʊp/ | 多斜率 | 科研 | multislope ski rental |
| **acknowledgement** | /əkˈnɒlɪdʒmənt/ | 确认 | CET-6 | TCP acknowledgement |
| **instance** | /ˈɪnstəns/ | 实例 | CET-6 | worst instance 最坏实例 |

## 附录：推荐记忆的高频核心词

- ⭐ algorithm（算法）
- ⭐ approximation ratio / competitive ratio（近似比／竞争比）
- ⭐ optimal / feasible solution（最优解／可行解）
- ⭐ polynomial time / NP-hard / NP-complete（多项式时间／NP 难／NP 完全）
- ⭐ reduction（归约）
- ⭐ greedy（贪心）
- ⭐ state / state space / subproblem（状态／状态空间／子问题）
- ⭐ complexity（复杂度）
- ⭐ deterministic / randomized / adversary（确定性／随机化／对手）
- ⭐ online / offline（在线／离线）
- ⭐ matching / bipartite（匹配／二分图）
- ⭐ vertex / vertex cover（顶点／顶点覆盖）
- ⭐ linear programming / relaxation / rounding（线性规划／松弛／取整）
- ⭐ scheduling（调度）
- ⭐ theorem / lemma / claim（定理／引理／断言）
- ⭐ instance（实例）

---

# 附录二：答题与读题用语对照表（按用途分组）

整理日期：2026-11-19。用途：开卷材料／考场写答案。

来源：`CS6382/Lecture/` 下 9 份 PPT 提取文本、期中卷（Problem A–E）原文、作业与往年卷题型表述。作业与往年卷 PDF 为扫描件，文字提取为空，故这部分以 PPT 与试卷原文为准。

用法：答题时先看 A 组（骨架句），写证明时套 B/C/E 组的名词，读题时查 J 组动词。

## A. 答题骨架句（最该背）

| 英文 | 中文 | 用途 |
| --- | --- | --- |
| Take any … / Consider an arbitrary … | 任取一个… | 下界证明开头（“任意”＝对每个） |
| Let … denote / Let … be | 记…为 | 定义变量 |
| Suppose that … | 假设… | 分情形 |
| We claim that … | 我们断言… | 抛出中间结论 |
| It suffices to show that … | 只需证明… | 简化目标 |
| for every / for all | 对所有 | 全称 |
| there exists | 存在 | 特称 |
| without loss of generality (WLOG) | 不失一般性 | 用对称性时 |
| Summing over all bins | 对所有箱子求和 | 求和那一步 |
| since / because | 因为 | 给理由 |
| Hence / Therefore / Thus | 因此 | 结论 |
| This proves that … | 这就证明了… | 收口 |
| ∎ / Q.E.D. | 证毕 | 结尾 |
| tight | 紧的（界不可再改进） | Q5 之类 |
| counterexample | 反例 | 说明不成立 |
| feasible | 可行的 | 装法／分配 |
| optimal / optimum (OPT) | 最优的／最优值 | 与 ALG 对照 |
| strictly greater / at least | 严格大于／不少于 | 与 ≥ 区分 |

## B. 算法基础（Review + Approximation）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| running time | 运行时间 | 要写多项式 |
| polynomial time | 多项式时间 | 算法题常规要求 |
| input size n | 输入规模 | 复杂度记号 n 的依据 |
| upper bound / lower bound | 上界／下界 | 构造给上界，任意给下界 |
| approximation algorithm | 近似算法 | |
| approximation ratio | 近似比 | ALG/OPT |
| α-approximation | α-近似 | |
| greedy algorithm | 贪心算法 | |
| load / makespan | 负载／完工时间 | 调度、装箱 |
| bin packing | 装箱 | 期中 Problem E |
| LP relaxation / rounding | 线性松弛／取整 | |
| integer / rational | 整数／有理数 | 题面常限定 |

## C. 在线算法（期中 Problem A）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| online algorithm | 在线算法 | 不知道未来 |
| offline optimum | 离线最优 | 知道全部输入 |
| c-competitive | c-竞争比 | ALG ≤ c·OPT |
| competitive ratio | 竞争比 | 最坏情形 ALG/OPT |
| with no additive constant | 不含常数项 | 定义的严格性 |
| on every finite input | 对每份有限输入 | |
| adversarial input | 最坏输入 | |
| rent-or-buy | 租或买 | Problem A 背景 |
| threshold | 阈值 | 决策分界 |

## D. 博弈论基础（Game Theory Basics / Network Defending）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| player / agent | 参与人 | |
| strategy（pure / mixed） | 策略（纯／混合） | |
| payoff / utility | 收益／效用 | |
| best response | 最优反应 | |
| dominant strategy | 占优策略 | Problem C |
| Nash equilibrium | 纳什均衡 | 复数 equilibria |
| social welfare | 社会福利 | |
| price of anarchy | 无政府代价 | 均衡 vs 最优 |
| mechanism | 机制 | |
| truthful / incentive compatible | 如实报告／激励相容 | |
| attacker / defender | 攻击者／防御者 | 5.3 讲 |
| commitment (Stackelberg) | 承诺（斯塔克尔伯格） | |

## E. 合作博弈（期中 Problem B）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| coalition | 联盟 | |
| coalition structure | 联盟结构 | 要全列的情形 |
| characteristic function v(S) | 特征函数 | 题目给的 v 表 |
| payoff vector / allocation x | 收益分配 | 必须预算可行 |
| budget balance / efficiency | 预算平衡／效率 | Σx = v(N) |
| individual rationality | 个体理性 | x_i ≥ v({i}) |
| coalitional rationality | 联盟理性 | x_S ≥ v(S) |
| core | 核 | |
| core outcome | 核结果 | |
| blocking coalition | 阻挡联盟 | |
| imputation | 分配方案 | |
| Shapley value | 沙普利值 | |
| marginal contribution | 边际贡献 | |
| permutation / ordering | 排列／加入顺序 | |
| symmetry / dummy / additivity | 对称性／哑元／可加性 | |
| monotone (monotonic) | 单调 | 大联盟不低于子联盟 |
| superadditive | 超可加 | 允许取等号 |
| subadditive | 次可加 | |
| convex game | 凸博弈 | |

## F. 拍卖与匹配（Problem C + Auction and matching）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| auction / bidder / item / bundle | 拍卖／竞拍者／物品／组合 | |
| valuation | 估值 | 不是 budget |
| allocation | 分配 | |
| welfare | 福利（总估值） | |
| payment | 支付 | |
| VCG mechanism | VCG 机制 | |
| externality | 外部性 | 对他人福利的损失 |
| dominant-strategy equilibrium | 占优策略均衡 | |
| second-price auction | 二价拍卖 | 组合拍卖不能拆开用 |
| reserve price | 保留价 | |
| matching / perfect matching | 匹配／完美匹配 | |
| maximum weight matching | 最大权匹配 | |
| stable matching | 稳定匹配 | |
| blocking pair | 破坏对 | |
| deferred acceptance | 延迟接受 | |
| Gale–Shapley | 盖尔–沙普利算法 | |

## G. 公平分配（Fair Division）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| fair division | 公平分配 | |
| indivisible / divisible | 不可分／可分 | 物品 vs 蛋糕 |
| envy-free (EF) | 无嫉妒 | |
| EF1 | 允许差一件的无嫉妒 | 不可分物品常用 |
| proportional | 比例公平 | |
| maximin share (MMS) | 最大最小份额 | |
| cake cutting | 切蛋糕 | |
| price of fairness | 公平的代价 | |

## H. 装箱专用（期中 Problem E）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| item / its size a_i | 物品／大小 | |
| bin of capacity 1 | 容量为 1 的箱子 | |
| load x | 装载量 | |
| nonempty bin | 非空箱 | 空箱不收费 |
| open a bin | 开一个新箱子 | 多付 1 元起步价 |
| load limit C | 负载上限（算法自设） | 不是硬容量 1 |
| feasible packing | 可行装法 | |
| first fit FF(I,C) | 首次适应 | |
| total size W | 总大小 | |
| number of bins m | 箱数 | |
| proportional share | 按比例分摊的份额 | 折算价 x·c(1) |
| tends to 2 | 趋近于 2 | 紧例构造 |

## I. 数学符号与说法

| 符号／说法 | 读法 | 备注 |
| --- | --- | --- |
| max{0, x−G} | 取正部分 | 0 与 x−G 中较大者 |
| ⌈x⌉ / ⌊x⌋ | 上取整／下取整 | |
| ⇒ / ⟺ | 推出／等价于 | 不要写成等号 |
| Σ_{i=1}^n | 求和 | |
| ε | 艾普西龙 | “for any ε > 0” |
| as k → ∞ | 当 k 趋于无穷 | 紧例 |
| non-negative / positive | 非负／正 | 0 算不算要写清 |

## J. 题面动词（读懂要求）

| 英文 | 中文 | 要交什么 |
| --- | --- | --- |
| Prove that | 证明 | 完整推理 |
| Show that | 说明／证明 | 完整推理 |
| Determine | 求出 | 结果＋理由 |
| Construct | 构造 | 具体例子 |
| Give an expression for | 给出表达式 | 式子＋证明 |
| Justify your answer | 说明理由 | 不能只给答案 |
| Explain why | 解释原因 | |
| Discuss why | 讨论原因 | 可以开放些 |
| Derive | 推导 | 要有步骤 |
| Find all | 求全部 | 别漏情形 |
| Hence show that | 由此证明 | 必须用到上一问 |
| You may use the results established in Q1–Q3 | 可用前几问的结论 | 提示你该用 |

## 三条易错提醒（写在此表最后，请牢记）

1. **构造 → 上界；任意 → 下界。** 证明“最少要花多少”时，不能靠“我找到一种便宜装法”。
2. **any / arbitrary 是“任意”**，不是“某一个”；题干说 every input 就不能只举一例。
3. **superadditive 允许等号**：v(S∪T) ≥ v(S)+v(T)，等号成立不算反例。

