# CS6382 — In-class Exercise Part II（英文答案草稿）

> 状态：**可提交草稿**，2026-12-01 生成。题面与素材见 [Part II 原题与素材](CS6382_In-class_Exercise_Part_II.md)。
> 用法：下面两段英文可直接用；建议改成自己的话（改两三处即可）。文末「给本人的说明」是中文批注，**提交前整段删掉**。
> 依据：Q1 = [10-11 Fair Division.pptx](../Lecture/10-11 Fair Division.pptx) p86–90（定义、Bid-and-Take、Theorem 9）；Q2 = 最后一课教师给的方向清单（[笔记 §5.4](../学习笔记/20261123_Facility_Location_Game_最后一课笔记.md)）。

---

## Question 1 — Does moving knife generate a weighted proportional allocation?

**Answer.** No. With unequal shares the moving-knife procedure fails, and it fails for a structural reason. The tool that does work is Bid-and-Take.

### 1. Notation (following the lecture, p86–87)

The cake is $M$. Agent $i$ has a cost measure $c_i$ with $c_i(M)=1$, and a share $s_i\ge 0$ with $\sum_i s_i=1$. An allocation $(X_1,\dots,X_n)$ is **weighted proportional** if $c_i(X_i)\le s_i$ for every $i$.

**Weighted moving knife.** Fix one common order of $M$. A knife sweeps from left to right, and $B(x)$ denotes the part left of the knife. Agent $i$ shouts when $c_i(B(x))\ge s_i$. The first agent to shout leaves with $B(x)$, and the same rule restarts on $M\setminus B(x)$ with the remaining agents.

### 2. Why it works when all shares are equal

When $s_i=1/n$ for all $i$, everybody has the *same* threshold, so one knife position carries all $n$ conditions at once. If agent $j$ shouts first, then

$$c_j(B)=1/n,\qquad c_i(B)<1/n\ \text{ for every } i\ne j,$$

because the others did not shout earlier. So agent $j$ is exactly satisfied, and every other agent keeps a cake of cost

$$1-c_i(B)>1-\tfrac1n=\tfrac{n-1}{n},$$

which is more than the share $1/n$ he still needs; the argument repeats on the remainder with $n-1$ agents. The single number $1/n$ is what makes one knife enough.

### 3. Why unequal shares break it

Let agent $j$ shout first and look at another agent $i$. His leftover has cost $1-c_i(B)$, so he is satisfied only if

$$c_i(B)\ge 1-s_i,$$

while the procedure guarantees nothing beyond the opposite inequality $c_i(B)<s_i$. The two requirements can be met simultaneously only if $1-s_i\le s_i$, i.e. $s_i\le\tfrac12$. As long as every remaining share is at most $\tfrac12$ — in particular in the unweighted case — the induction survives; once some agent's share exceeds $\tfrac12$, the knife position says nothing about the block he still needs, and a single shared coordinate cannot serve both him and a small-share agent.

### 4. Counterexample ($n=3$)

Let $s=(0.9,\ 0.05,\ 0.05)$ and $M=[0,1]$. Normalise every cost to $c_i(M)=1$:

- $c_1$: cost $0$ on $[0,\tfrac12]$, and uniform with total $1$ on $(\tfrac12,1]$ (density $2$);
- $c_2=c_3$: uniform on $[0,1]$ (density $1$).

Run the knife from $0$:

1. Agent $2$'s accumulated cost reaches $s_2=0.05$ at $x=0.05$ (agent $3$ reaches it there as well; agent $1$ still has cost $0$). Agent $2$ leaves with $[0,0.05]$ and cost $0.05=s_2$: satisfied.
2. Agent $3$ restarts and reaches $0.05$ at $x=0.10$; he leaves with $[0.05,0.10]$, again cost $0.05$: satisfied.
3. Agent $1$ is left with $[0.10,1]$, which contains the whole interval $(\tfrac12,1]$, so

$$c_1\big([0.10,1]\big)=1>0.9=s_1 .$$

The outcome is **not** weighted proportional. The obstruction is procedural, not existential: the allocation

$$X_1=[0,\tfrac12]\cup[0.6,1],\qquad X_2=[0.5,0.55],\qquad X_3=[0.55,0.6]$$

is weighted proportional, since $c_1(X_1)=2\times0.4=0.8\le0.9$ and $c_2(X_2)=c_3(X_3)=0.05$. Intuitively, agent $1$ needs **somebody else to absorb $0.1$ of his cost**; the moving knife instead hands the early, for him free, part to the two agents who need almost nothing, and he keeps the whole expensive half.

### 5. What does work: Bid-and-Take (p89–90, Theorem 9)

Bid-and-Take drops the single shared knife and fixes a **per-agent** trigger: take the items in a common order, give the next item to a remaining agent of **lowest cost**, and remove agent $i$ as soon as $c_i(X_i)\ge s_i$. It yields a **weighted PROPX** allocation, which is the right notion when items are indivisible.

On the instance above it finds exactly the allocation displayed in Section 4: agent $1$ is cheapest on $[0,\tfrac12]$ and receives all of it; on $(\tfrac12,1]$ agents $2$ and $3$ are cheaper, so they receive items until each reaches $c_i=0.05$ and is removed; the rest goes to agent $1$, who ends with cost $0.8\le0.9$. Every agent is paid in his own currency, because the trigger $s_i$ is compared with *his* accumulated cost.

### 6. Conclusion

No: the moving knife does not generate a weighted proportional allocation. One knife position can encode the threshold of the agent who shouts, and nobody else's; the requirement $c_i(\text{leftover})\le s_i$ turns into a **lower** bound on the block taken away, and the procedure only ever gives upper bounds. The repair is to satisfy the agents one at a time — Bid-and-Take, which removes agent $i$ once $c_i(X_i)\ge s_i$.

---

## Question 2 — Other interesting directions for facility location games

### One agent, several locations

In the classical model each agent reports **one** location, so his cost $|x_i-y|$ is single-peaked; that is exactly what makes the one-dimensional analysis work — the median is optimal and truthful, and the truthful rules on single-peaked preferences are precisely the generalized-median (phantom) family (Moulin). Our lecture kept one location per agent and changed something else instead: the objective (max cost, fairness), the preference shape (double-peaked, altruism), the number of facilities, or the dimension.

A direction that changes the *agent* looks natural and is far less developed: **one agent may own several locations**. A household with two flats, a company with branches, a student living in hall on weekdays and at home at weekends — such an agent has no single ideal point. His cost becomes

$$c_i(y)=\sum_{j\in L_i}|x_{ij}-y|,$$

a sum of V-shaped functions, so his preference is no longer single-peaked and no single number describes "where he is". Two concrete questions follow.

1. **Optimisation.** The optimum is still a median, but of a different multiset: a median of $\bigcup_i L_i$, in which each of an agent's locations enters with its own vote. So a single agent with five flats casts five votes, and the number of votes each owner holds is itself private information that the mechanism needs.
2. **Incentives.** The phantom characterisation does not apply. The obvious fix — replace each agent by one representative point, say the median of his own locations, then run the classical median mechanism — is not obviously truthful: an agent may now gain by moving a location he **does not use**, because it shifts his representative point without changing the cost he actually pays.

The gap is therefore structural rather than computational: which single-peaked-like property survives when one agent carries many points, and whether truthfulness together with a bounded approximation ratio can be kept at all. A plausible first step is to check whether the classical proof still goes through — that a deviation can only push the facility away from the multiset of all reported locations — and, if it does not, to look for a two-instance indistinguishability lower bound in the style of the $2$-approximation lower bound for the max-cost objective.

---

## 给本人的说明（提交前整段删除）

**Q1 骨架**（口述版）：① 无权重时所有人共用 $1/n$ 一个阈值，一把刀够；② 有权重时刀口只说明"停刀的人刚好够了"，而别人需要的是"被拿走那块至少值 $1-s_i$"，两者只在 $s_i\le \tfrac12$ 时相容；③ 反例 $s=(0.9,0.05,0.05)$，两个小份额的人拿走对 agent 1 免费的前半段，agent 1 剩成本 $1>0.9$；④ 正解 Bid-and-Take：谁累计到 $s_i$ 谁出局。

**Q2 换方向备选**（一句话即可，套同样三段式：方向 → 已知到哪 → 缺口）：高维（中位数失去定义）；多设施 $k\ge3$；false-name（一人多号）；动态选址（设施可移动，目标＝服务距离＋移动距离）；只报候选点排序（distortion）。其中"动态选址"与本题最贴，缺口很清楚：把静态机制每个时段重跑一遍，agent 就有谎报来阻止或触发移动的动机。

**待核对**：Canvas 上 Part II 的条目、提交格式与截止时间本地未见（Part I 是 11-02 12:00 截止）。老师口径：合理即满分、不严格扣分。
