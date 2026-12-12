# CS6382 Fair Division 复习笔记

> 材料：`10-11 Fair Division.pptx`（第 1--93 页；第 94--99 页为参考文献）  
> 整理日期：2026-11-12  
> 用途：开卷考试时快速判断“题目处在哪个条件下，应使用哪个公平标准、算法或结论”。

## 0. 先看这张考场路线图

```mermaid
flowchart TD
  A[公平分配问题] --> B{资源能切开吗？}
  B -->|可分 cake| C[PROP / EF
精确公平可实现]
  B -->|不可分| D{是 goods 还是 chores？}
  D -->|goods 好东西| E[EF 常不存在
用 EF1 / EFX / MNW]
  D -->|chores 麻烦任务| F[不等式方向反过来
删自己的一件任务]
  F --> G{目标是什么？}
  G -->|相对总量| H[PROP / PROP1 / PROPX]
  G -->|自己分包、最后挑| I[MMS / alpha-MMS]
  F --> J{信息与约束？}
  J -->|完整具体成本| K[PROPX、11/9-MMS]
  J -->|只知排序| L[Ordinal MMS：两人 4/3，三人 7/5]
  J -->|必须防撒谎| M[Strategyproof：Consecutive Picking]
  J -->|份额不同| N[Weighted fairness]
```

==做题时先填五个空：资源能否切开？是 goods 还是 chores？目标是 PROP/EF/MMS 中哪一个？知道具体数值还是只知道排序？份额是否相同、是否要求诚实？确认这些条件后，再查结论。==

## 1. 核心词：先分清在问什么

### 1.1 PROP：比例公平（proportionality）

对于玩家 $i$，令 $c_i(X_i)$ 是她承担 bundle $X_i$ 的成本，$M$ 是全部任务。

$$
c_i(X_i) \le \frac{1}{n}c_i(M).
$$

==意思：按玩家 $i$ 自己的感受，她承担的成本不超过“所有任务平均分给 $n$ 人”时的那一份。对 chores，成本越小越好。不可分任务下，严格 PROP 可能做不到。==

### 1.2 EF：无嫉妒（envy-freeness）

$$
c_i(X_i) \le c_i(X_j) \quad \text{对所有 }j.
$$

==意思：从 $i$ 的视角，她不觉得任何别人的任务包比自己的更轻。EF 比 PROP 强：若谁都不羡慕别人，则每个人也不会比平均负担更重。==

### 1.3 EF1 与 EFX：不可分时“删一件后公平”

| 标准 | chores 中删哪边？ | 含义 |
|---|---|---|
| EF1 | 从**自己**的 bundle 删掉某一件任务 | 删掉一件最重任务后，不再羡慕别人 |
| EFX | 从**自己**的 bundle 删掉任意一件任务 | 即使删掉最轻任务后，也不羡慕别人 |

==任务是坏东西，所以为了减轻嫉妒，要从“觉得自己更惨的人”手里删任务；这与 goods 的方向相反。EFX 比 EF1 强。==

### 1.4 PROP1 与 PROPX：比例公平的同类放宽

| 标准 | chores 中的意思 |
|---|---|
| PROP1 | 从自己 bundle 删掉某一件任务后，成本不超过比例份额 |
| PROPX | 删掉自己 bundle 的任意一件任务后，成本都不超过比例份额 |

==检查 chores 的 PROPX 时，最难的删除是“删掉最轻任务”，因为它让成本下降得最少；若这也能回到比例份额，删其他任务当然也可以。==

### 1.5 MMS：maximin share，最小最大份额

$$
MMS_i=\min_{(X_1,\ldots,X_n)}\max_j c_i(X_j).
$$

==想象玩家 $i$ 亲自把任务分成 $n$ 包，但她最后一个选。她会把最重的一包尽量压低；这个最小可保证的最重成本，就是 $MMS_i$。若 $c_i(X_i)\le MMS_i$，称为精确 MMS。==

$$
c_i(X_i) \le \alpha\cdot MMS_i
$$

==称为 $\alpha$-MMS。$\alpha$ 越小越公平；$\alpha=1$ 是精确 MMS。==

### 1.6 MNW：maximum Nash welfare，最大 Nash welfare

==MNW 是不可分 goods 的算法/目标：在所有分配中，选择让各玩家效用乘积最大的分配。它兼顾效率与均衡，课程中要记住的结论是：对 additive goods，MNW 分配一定 Pareto optimal（PO），并且一定 EF1。它不等于 chores 的 MMS 算法。==

## 2. PPT 的主线：从容易到困难

| 模块 | 资源与条件 | 主要问题 | 应记结论 |
|---|---|---|---|
| Cake cutting | 可分 cake | 能否做到精确公平？ | 两人 Cut-and-Choose 直观保证 EF；Moving Knife 处理多人比例公平 |
| Indivisible goods | 不可分好东西 | EF 往往不可能 | 用 EF1/EFX；MNW 给出 PO + EF1 |
| Mixed goods | 同时有好东西与坏东西 | 如何同时控制嫉妒 | 使用 EFM 等混合标准；细节按题目给定条件查 PPT |
| Chores | 不可分坏东西 | EF/PROP/MMS 是否还存在？ | 精确标准经常失败，需要 EF1、PROPX、近似 MMS |
| 信息受限 | 只知道排序 | 少信息下公平能多强？ | 两人最优 4/3-MMS，三人最优 7/5-MMS |
| 激励约束 | 玩家可谎报 | 怎样保证诚实？ | Round-Robin 不 SP；Consecutive Picking 是 SP，但近似较弱 |
| 权重不同 | $s_i\ne1/n$ | 如何按责任比例分担？ | Weighted PROPX 存在；Weighted EF1 / MMS 仍有未知问题 |

## 3. Chores：本讲最重要的结论地图

### 3.1 存在性与算法

| 条件 | 可得到的结果 | 算法 / 备注 |
|---|---|---|
| 单调组合成本 | EF1 存在 | Top-Envy-Cycle-Elimination |
| additive chores | PROPX 存在 | Top-Envy-Cycle-Elimination、Moving Knife、Bid-and-Take |
| additive chores | PROPX $\Rightarrow$ 2-MMS | 因此上述算法也是 2-MMS 算法 |
| additive chores | 精确 MMS 未必存在 | 必须允许近似 |
| additive chores | $11/9$-MMS 存在 | Huang--Lu 的存在性结果；$11/9$ 不是 PPT 中要求推导的常数 |
| additive chores | EFX 是否总存在仍开放 | 某些特殊情形已知存在，例如两人、IDO 等 |

### 3.2 三个算法怎么区分

| 算法 | 一句话过程 | 需要什么信息 | 要记住什么 |
|---|---|---|---|
| Round-Robin | 轮流从剩余任务中挑自己成本最小的一件 | 只需 ordinal 排序 | EF1；也有近似 MMS 保证；但不 strategyproof |
| Top-Envy-Cycle-Elimination | 给当前不羡慕别人者加入任务；出现 top-envy cycle 时交换 bundle | cardinal 成本 | 返回 EF1；IDO 下可用于更强结论 |
| Moving Knife | 按 IDO 共同顺序累积一个 bag，接近阈值后给合适玩家 | cardinal 成本 | PROPX；进而 2-MMS |
| Bid-and-Take | 按 IDO 顺序，把任务交给当前成本最低的 active player，达到阈值后移出 | cardinal 成本 | PROPX；加权时把 $1/n$ 替换为 $s_i$ |

### 3.3 IDO 与一般实例

==IDO（identical ordinal）表示所有玩家同意同一个“从最糟到最轻”的任务排序：$c_{i1}\ge c_{i2}\ge\cdots\ge c_{im}$。实际成本数值可以不同，只要求排序相同。PPT 使用 IDO reduction：先在共同排序的辅助实例上证明算法，再映射回原实例。因此分析 Moving Knife 或 Bid-and-Take 时，“从较重任务开始”指的是 IDO 共同排序，而不是任意原题都天然存在的全局排序。==

### 3.4 一个需要会看懂的短证明：EFX $\Rightarrow$ PROPX

==固定玩家 $i$，从她自己的 bundle 删任意任务 $e$。EFX 给出 $c_i(X_i\setminus\{e\})\le c_i(X_j)$ 对每个其他玩家 $j$ 成立；又因为删任务不会增加成本，也有 $c_i(X_i\setminus\{e\})\le c_i(X_i)$。把 $n$ 条不等式相加，就得到 $n\cdot c_i(X_i\setminus\{e\})\le c_i(M)$，也就是删任意一件后不超过比例份额。因此 EFX 必然推出 PROPX。==

## 4. MMS 与信息量：为什么条件越少，保证越弱

### 4.1 完整信息：cardinal valuations

==Cardinal valuation（基数/数值估值）给出具体成本，如 $(10,7,3)$。算法可以比较一个 bundle 的总成本，因此能实现 PROPX、$11/9$-MMS 等较强保证。==

### 4.2 只知道排序：ordinal valuations

==Ordinal valuation（序数估值）只知道任务谁更糟，如 $e_1\succeq e_2\succeq e_3$，不知道“糟多少”。同一排序可能对应 $(100,99,2,1)$，也可能对应 $(4,3,2,1)$；算法无法区分。==

| 人数 | 最优 deterministic ordinal MMS 保证 | 固定 picking sequence |
|---|---|---|
| $n=2$ | $4/3$-MMS | $[1,2,2]^*$ |
| $n=3$ | $7/5$-MMS | $[1,2,3,3,2]^*$ |
| $n\ge4$ | 已知 $5/3$-MMS；下界约 $1.405$，尚有 gap | 见 PPT 第 82 页 |

==星号表示整个顺序块重复。例如 $[1,2,3,3,2]^*$ 展开为 $1,2,3,3,2,1,2,3,3,2,\ldots$。这些 sequence 不要求推导；要能把“两人 $4/3$、三人 $7/5$、多人仍有 gap”与 ordinal 条件对应起来。==

## 5. Strategyproof：玩家会不会靠撒谎占便宜

==Strategyproof（SP，策略无关/诚实）表示：无论别人如何报告，玩家如实报告偏好都是 dominant strategy；谎报无法降低自己的真实成本。==

| 结论 | 为什么 |
|---|---|
| Round-Robin 不 SP | 玩家可故意把当前较轻任务报得较重，改变后续人拿走什么，使自己最终总成本更低 |
| Consecutive Picking 是 SP | 每位玩家只有一个连续的选择区间；轮到她时，选择真实最轻的剩余任务不会吃亏 |
| SP 的公平近似较弱 | deterministic Consecutive Picking 只有对数级近似；随机 SP 算法可在期望下做到 $O(\log n)$ |

==这里不用背大 $O$ 的证明。核心故事是：允许玩家操纵报告后，“公平”之外还要付出“防撒谎”的代价，因此可保证的近似变弱。==

## 6. Asymmetric Agents：份额不同

### 6.1 Weighted PROP / PROPX

令各玩家责任份额为 $s_i$，满足 $\sum_i s_i=1$。例如：

$$
s_1=0.5,\qquad s_2=s_3=0.25.
$$

==普通比例公平中的 $1/n$ 被替换成每个人的 $s_i$。若课件把总成本归一化为 1，则 weighted PROP 写成 $c_i(X_i)\le s_i$；未归一化时应理解为 $c_i(X_i)\le s_i c_i(M)$。==

==Weighted PROPX 的意思：删掉自己 bundle 的任意一件任务后，玩家的成本不超过自己的责任份额。PPT 结论：Weighted PROPX 总存在，并可由调整阈值后的 Bid-and-Take 算法找到。==

### 6.2 Weighted EF1

$$
\frac{c_i(X_i\setminus\{e\})}{s_i}
\le
\frac{c_i(X_j)}{s_j}.
$$

==比较时不能只看 raw cost，而要看“每单位份额的负担”。例如份额分别为 $0.5$ 与 $0.25$ 的两人，成本为 $4$ 与 $2$ 时，归一化后都是 $8$，因此相对份额而言一样重。==

==结论：goods 中 weighted EF1 已知存在；chores 中 weighted EF1 是否总存在仍是 open question。只需记结论和条件，不需证明原因。==

### 6.3 Weighted MMS

==Weighted MMS 允许不同份额对应不同大小的任务包：份额大的玩家可以合理承担更高 raw cost。它把“任务包成本”按预定份额归一化后，再定义每位玩家的保底。PPT 的研究边界是：对 chores，尚不知道统一的常数近似保证。==

## 7. 术语小表

| 术语 | 中文 | 最短理解 |
|---|---|---|
| goods | 好东西 | 多拿通常更好 |
| chores | 麻烦任务 | 少拿通常更好 |
| cardinal | 基数/数值信息 | 知道具体成本是多少 |
| ordinal | 序数/排序信息 | 只知道谁更糟，不知道差多少 |
| deterministic | 确定性 | 同样输入必有同样输出，不随机 |
| consecutive | 连续的 | 一个人一次连着选若干项 |
| strategyproof | 策略无关/诚实 | 谎报不能获利 |
| social cost | 社会总成本 | $\sum_i c_i(X_i)$，越小越好 |
| Pareto optimal (PO) | 帕累托最优 | 不能让某人更好且不让任何人更差 |
| open question | 开放问题 | 当前课程材料中尚无完整结论 |

## 8. 为考试掌握到什么程度

### 必须会解释和套用

1. ==PROP、EF、EF1、EFX、PROP1、PROPX、MMS 的中文含义，以及 chores 中“删自己任务”的方向。==
2. ==区分 goods / chores、divisible / indivisible、cardinal / ordinal、symmetric / weighted。==
3. ==给定一个小例子，判断它满足或不满足 PROP、EF1、PROPX、MMS 中的哪一个。==
4. ==知道 Round-Robin、Top-Envy-Cycle-Elimination、Moving Knife、Bid-and-Take 的一句话过程与适用条件。==
5. ==看到条件时能匹配结论：完整成本下 $11/9$-MMS；ordinal 两人 $4/3$、三人 $7/5$；weighted PROPX 存在。==
6. ==能解释为什么 Round-Robin 不 strategyproof：谎报可能改变后续选择。==

### 需要看懂，但不必从零推导

1. ==EFX $\Rightarrow$ PROPX 的加和证明。==
2. ==Cut-and-Choose 为什么两人 EF。==
3. ==MMS 的“我分包、我最后选”解释。==
4. ==IDO reduction 的作用：把共同排序实例的结论带回一般实例。==

### 开卷时查即可，不用硬背

1. ==$11/9$ 为什么恰好足够。==
2. ==所有 impossibility / lower-bound 的构造反例。==
3. ==$[1,2,2]^*$、$[1,2,3,3,2]^*$ 的理论证明。==
4. ==每篇论文的作者、年份与完整大 $O$ 推导。==
5. ==Weighted EF1、Weighted MMS 等开放问题为什么尚未解决。==

## 9. 你的易混点回看

| 你问过的问题 | 应记答案 |
|---|---|
| 为什么 chores 的 EF1 从自己删任务？ | 因为任务是坏东西；删自己的任务才能降低自己的负担和嫉妒 |
| 为什么 PROPX 要删最轻任务也成立？ | 删最轻任务带来的减负最少；这都能过阈值时，删其他任务更容易 |
| 为什么 $11/9$？ | 是论文的充分性证明给出的 slack，不是定义中能直接算出的常数 |
| 为什么 ordinal 条件更弱？ | 相同排序可能对应非常不同的具体成本，算法缺少“差多少”的信息 |
| social cost 是什么？ | 所有玩家实际成本之和，目标是越低越好 |
| weighted fairness 是什么？ | 不再强求每人 $1/n$，而是按预定责任份额 $s_i$ 比较 |

## 10. 考前两分钟检查

==看到一道题时，先圈出资源类型、估值类型、是否可分、目标公平标准、是否有权重和是否要求诚实。再到本笔记第 3--6 节找相同条件。若题目要求证明，优先使用定义展开、单调性，以及 EFX 推 PROPX 的“对所有 bundle 比较后求和”套路。==

## 11. 真题显示的考法与练习优先级

==2025/26 Sem A 期末的第 5 题是 Fair Division，20 分。题目把不可分 goods 放在图上，定义 additive local utility 和 MMS；先用 5 分要求证明一个特殊图类中 MMS 分配存在，再用 15 分要求证明一般 multigraph 情况。因此这章可能考“给一个新模型后，从 MMS 定义和图结构出发完成证明”，不只是默写定理。==

| 可能题型 | 题面会给什么 | 你要输出什么 | 练习优先级 |
|---|---|---|---|
| 定义判断题 | 成本表 + 一个分配 | 判断 PROP、EF1、PROPX 或 MMS 是否成立，并写不等式 | 高 |
| 算法执行题 | 任务成本表、玩家顺序或 IDO 排序 | 逐步跑 Round-Robin、Moving Knife 或 Bid-and-Take | 高 |
| 短证明题 | 明确的性质与定义 | 写清每一步不等式，例如 EFX 推 PROPX | 高 |
| 特殊情形到一般情形 | 图、约束或某类估值 | 先抓特殊结构，再说明归纳/构造/交换为何能推广 | 高 |
| 比较或反例题 | 两种信息模型或两个公平标准 | 指出条件差异；必要时给小反例 | 中 |
| 背诵 theorem 常数 | 要求陈述已知界 | 写正确的条件和结论，不写论文证明 | 中 |

==答题顺序建议：先把“资源、估值、目标、公平标准、附加条件”写成一行；随后写定义；最后才开始计算或证明。这样能避免把 goods 的 $u_i(X_i)\ge u_i(X_j)$ 和 chores 的 $c_i(X_i)\le c_i(X_j)$ 写反。==
