# CS6382 Assignment 1 · 参考解答

> 公式为 LaTeX，用支持 KaTeX/MathJax 的预览打开（VS Code / Typora / Obsidian）。
> 每题格式：**原题 → 中文解释（详细）→ 解答（精简）**。

---

# Q1 · Knapsack with two resource constraints

**原题（题干）**

> There are $n\ge 1$ items. Item $i$ has value $v_i>0$ and consumes $a_i,b_i\ge 0$ units of two resources. The respective budgets are $A,B>0$. Assume $a_i\le A$ and $b_i\le B$ for every item, so every singleton is feasible. All values, resource requirements, and budgets are rational and explicitly given.
> Find a subset $S$ maximizing $v(S)=\sum_{i\in S}v_i$ subject to $\sum_{i\in S}a_i\le A$ and $\sum_{i\in S}b_i\le B$.

## Q1 (a)

**原题**

> Using $x_i$ to indicate whether item $i$ is selected, write an integer programming formulation and its LP relaxation. Explain why $\mathrm{OPT}\le \mathrm{OPT}_{\mathrm{LP}}$.

**中文解释**

题目要你把问题**写成数学式子，并写两遍**：严格版和放宽版。

- **第一步：严格版（整数规划 IP）。** 设 $x_i$ 表示"物品 $i$ 拿不拿"：拿 $=1$，不拿 $=0$。于是：
  - 目标：总价值最大，即 $\max\sum_i v_i x_i$；
  - 约束：两种资源都不能超，即 $\sum_i a_i x_i\le A$、$\sum_i b_i x_i\le B$；
  - 最后加一句"$x_i$ 只能是 0 或 1"。
  这就是整数规划（IP）。
- **第二步：放宽版（LP 松弛）。** 把上面最后那句"只能是 0 或 1"改成"**0 到 1 之间随便取**"，即 $0\le x_i\le1$。这就是 LP 松弛。
- **为什么要放宽？** 因为"只能 0/1"很难解（NP-hard），而"允许小数"很好解（多项式时间）。放宽是为了能算。
- **为什么 $\mathrm{OPT}\le\mathrm{OPT}_{\mathrm{LP}}$？** 因为"允许小数"以后，**能选的方案变多了**（原来合法的 0/1 方案现在照样合法，但还多出了像 0.37 这种方案）。**选项更多，最好的那个只会更好或不变**，绝不会更差。所以放宽版的最优值一定 ≥ 严格版的最优值。

> 一句话：**放宽 = 把限制松开 = 可行域变大 = 最优值只能变大**。

**解答**

$$
\text{(IP)}\quad \max\ \sum_{i=1}^{n} v_i x_i
\quad\text{s.t.}\quad
\sum_{i=1}^{n} a_i x_i \le A,\quad \sum_{i=1}^{n} b_i x_i \le B,\quad x_i \in \{0,1\}.
$$

LP relaxation: replace $x_i\in\{0,1\}$ by $0\le x_i\le 1$.

Since $F_{\mathrm{IP}}\subseteq F_{\mathrm{LP}}$ and the objective is the same,

$$
\mathrm{OPT}\le \mathrm{OPT}_{\mathrm{LP}}. \qquad\blacksquare
$$

---

## Q1 (b)

**原题**

> Consider $A=B=1$ and two unit-value items with resource requirements $(a_1,b_1)=(1,\delta)$ and $(a_2,b_2)=(\delta,1)$, where $0<\delta<1$. Find the optimal integral solution and the unique optimal LP solution. What happens if every fractional variable is rounded down to zero?

**中文解释**

这是一个**只有两个物品的极小例子**，目的是让你亲眼看到"放宽"会带来什么麻烦。

设定：两种资源各只有 **1 单位**；两个物品**都值 1 分**；物品 1 消耗 $(1,\delta)$（把资源 1 用满、资源 2 只用一点点），物品 2 消耗 $(\delta,1)$（反过来）。

**① 整数最优是多少？**
想两个一起拿，就要用 $1+\delta>1$ 的资源 1（超了），资源 2 同理也超。所以**最多只能拿一个**，整数最优 $=1$。（拿任意一个都合法。）

**② LP 最优是多少？**
现在允许"各拿一点点"。把两条约束**相加**：

$$
(x_1+\delta x_2)+(\delta x_1+x_2)\le 2
\;\Longrightarrow\;
(1+\delta)(x_1+x_2)\le 2
\;\Longrightarrow\;
x_1+x_2\le\frac{2}{1+\delta}.
$$

这个上界**能取到**：取 $x_1=x_2=\frac{1}{1+\delta}$ 时，两条约束**都正好取等号**（各恰好用满 1 单位资源）。所以 $\mathrm{OPT}_{\mathrm{LP}}=\frac{2}{1+\delta}$。

**③ 题目说这个 LP 最优解"唯一"，为什么？**
要想总和取到最大值，前面那个不等式必须取等号；而"两条约束相加取等号"意味着**两条约束必须各自都取等号**（都紧）。把这两条等式相减：

$$
x_1+\delta x_2=\delta x_1+x_2
\;\Longrightarrow\;
(1-\delta)(x_1-x_2)=0
\;\Longrightarrow\;
x_1=x_2=\frac{1}{1+\delta}.
$$

因为 $0<\delta<1$，所以 $1-\delta\ne0$，只能 $x_1=x_2$。**解只有这一个点，所以叫"唯一"。**

**④ 最后问：如果所有分数变量都向下取整成 0 会怎样？**
两个变量都是分数 $\frac{1}{1+\delta}$，向下取整全变成 **0** ⇒ 总价值 **0**。可是整数最优是 **1**，比值 $\frac{1}{0}$ 是**无穷大** —— **算法彻底失败**。

> 这就是这一问的目的：**告诉你"LP 解可能是分数，而且无脑取整会灾难性失败"**，所以必须找更聪明的取整方式（见 (c)(d)）。
> 顺带一提：当 $\delta\to0$ 时 $\frac{2}{1+\delta}\to2$，说明 **LP 与整数最优最多能差 2 倍**（这叫整数间隙）。

**解答**

- **Integral:** $1+\delta>1$ so both items cannot be chosen; $\mathrm{OPT}=1$.
- **LP:** adding the two constraints gives $x_1+x_2\le\frac{2}{1+\delta}$, attained at $x_1=x_2=\frac{1}{1+\delta}$. Hence $\mathrm{OPT}_{\mathrm{LP}}=\frac{2}{1+\delta}$.
  *Uniqueness:* equality forces both constraints tight; subtracting gives $(1-\delta)(x_1-x_2)=0$, hence $x_1=x_2=\frac{1}{1+\delta}$.
- **Rounding down:** $x_1=x_2=0$, value $0$ while $\mathrm{OPT}=1$ — unbounded ratio. $\blacksquare$

---

## Q1 (c)

**原题**

> Prove that every extreme point of the LP feasible region has at most two fractional variables.
> *Hint:* If at least three variables are fractional, find a nonzero perturbation $d$, supported on those variables, satisfying $\sum_i a_i d_i=0$ and $\sum_i b_i d_i=0$.

**中文解释**

**要证什么**：LP 的每个**极点**（尖角）上，**最多只有 2 个"分数变量"**（取值既不是 0 也不是 1 的变量）。

**为什么重要**：LP 解可能有分数，但"最多只有 2 个分数"意味着**其余变量全是干净的 0 或 1**——(d) 就靠这一点来造算法。

**先建立直觉**：LP 有 $n$ 个变量，却只有 **2 条资源约束**。一个点要成为"尖角"，就必须被 $n$ 个独立条件**钉死**（没有任何方向可以挪动）。其中资源约束最多贡献 **2** 个，剩下 $n-2$ 个只能靠"变量自己被顶到 0 或 1"来完成。所以**最多剩 2 个变量停在中间（分数）**。

**证明（反证法，题目提示的思路）**：

1. **假设**有至少 3 个分数变量，把它们记为集合 $F$。
2. **找一个"挪动方向" $d$**：要求 $d$ 只在这几个分数变量上非零，而且
   $\sum_{i\in F}a_i d_i=0$、$\sum_{i\in F}b_i d_i=0$。
   这两个式子表示"**资源 1 的总消耗不变、资源 2 的总消耗也不变**"。
   这是一个**2 个方程、至少 3 个未知数**的齐次方程组 ⇒ **一定有非零解**。
3. **验证挪一点还是合法的**（这里要逐条检查，是拿分点）：
   - 资源约束：因为上面那两个和都是 0，两条资源约束的数值**一点没变**，仍满足；
   - 边界约束：分数变量本来就在 $(0,1)$ 内部，只要 $\varepsilon$ 取得足够小，$x_i^{\ast}\pm\varepsilon d_i$ 仍在 $[0,1]$ 内；
   - 整数变量：它们身上 $d_i=0$，**完全没动**，仍是 0 或 1。
   所以 $x^{\ast}+\varepsilon d$ 和 $x^{\ast}-\varepsilon d$ **都是可行解**。
4. **引出矛盾**：而

$$
x^{\ast}=\tfrac12(x^{\ast}+\varepsilon d)+\tfrac12(x^{\ast}-\varepsilon d),
$$

   即 $x^{\ast}$ 是**两个不同可行点的平均**。按"极点"的定义，**能被写成两点平均的就不是极点**。矛盾！
5. 所以假设不成立，**每个极点最多 2 个分数变量**。

> 核心思想一句话：**"能往两边挪一点还不出界" ⇒ 不是尖角**。

**解答**

Let $x^{\ast}$ be an extreme point and $F=\{i:0<x_i^{\ast}<1\}$. Suppose $|F|\ge 3$.

**Perturbation.** The system $\sum_{i\in F}a_i d_i=\sum_{i\in F}b_i d_i=0$ has $2$ equations and $\ge 3$ unknowns, so it has a nonzero solution $d$; set $d_i=0$ for $i\notin F$.

**Feasibility.** Resource constraints are unchanged since $\sum_i a_i d_i=\sum_i b_i d_i=0$; for $i\in F$, $0\le x_i^{\ast}\pm\varepsilon d_i\le1$ for small $\varepsilon$; for $i\notin F$, $d_i=0$.

**Contradiction.** $x^{\ast}=\frac12(x^{\ast}+\varepsilon d)+\frac12(x^{\ast}-\varepsilon d)$ is a convex combination of two distinct feasible points, so $x^{\ast}$ is not extreme. Hence $|F|\le 2$. $\blacksquare$

---

## Q1 (d)

**原题**

> Let $x^{\ast}$ be an optimal extreme point and define $S=\{i:x_i^{\ast}=1\}$. Let $j$ be an item of maximum value. Consider the algorithm that returns the better of $S$ and $\{j\}$. Prove feasibility and show that this is a polynomial-time 3-approximation.
> *You may use the fact that an optimal extreme point of a nonempty bounded rational LP can be found in polynomial time.*

**中文解释**

**算法（三步）**：
1. 求出 LP 的一个**最优极点** $x^{\ast}$；
2. 把 $x_i^{\ast}=1$ 的物品全收进来，得到集合 $S$（这些是"整拿"的物品）；
3. 再找出**价值最大的单个物品** $j$；
4. **比较 `S` 的总价值和 `j` 的价值，返回更大的那个**。

**为什么这么设计（结合前面）**：由 (c)，$x^{\ast}$ 里**最多 2 个分数变量**，其余不是 0 就是 1。也就是说，LP 答案**几乎已经是个整数解了**，只差最多两个"半吊子"。那两个"半吊子"每个最多值 $v_j$（因为 $j$ 是最贵的），所以**用一个最贵的单品就能把这点差距兜住**。

**证明可行性**（两个候选都要查）：
- $S$：$S$ 里的物品在 LP 中都取 1，而 LP 解不超预算，所以 $S$ 也不超预算，合法；
- $\{j\}$：单个物品。题目开头假设了"**每个单件都放得下**"，所以也合法。

**证明 3-近似**（核心一串不等式）：

$$
\mathrm{OPT}\;\le\;\mathrm{OPT}_{\mathrm{LP}}\;=\;\underbrace{v(S)}_{\text{取1的部分}}+\underbrace{\sum_{i\in F}x_i^{\ast}v_i}_{\text{最多2个分数变量}}\;\le\;v(S)+2v_j .
$$

最后一步用了两件事：$|F|\le2$（来自 (c)）和 $v_i\le v_j$。
于是分两种情况：
- 若 $v(S)\ge v_j$：右端 $\le v(S)+2v(S)=3v(S)$；
- 若 $v(S)<v_j$：右端 $<3v_j$。
两种情况下都有 $\mathrm{ALG}=\max\{v(S),v_j\}\ge \mathrm{OPT}/3$。

**证明多项式时间**：题目允许我们直接"调用"一个能在多项式时间内求出 LP 最优极点的算法；剩下的收集 $S$、找 $j$ 都是 $O(n)$。

> 结论：这是一个**多项式时间的 3-近似算法**。

**解答**

**Algorithm.** Find an optimal extreme point $x^{\ast}$; set $S=\{i:x_i^{\ast}=1\}$; let $j=\arg\max_i v_i$; return $\max\{v(S),v_j\}$.

**Feasibility.** $\sum_{i\in S}a_i=\sum_{i\in S}a_ix_i^{\ast}\le A$ (similarly $b$); $\{j\}$ is feasible by the singleton assumption.

**Ratio.** By (c), $|F|\le2$, so

$$
\mathrm{OPT}\le v(S)+\sum_{i\in F}x_i^{\ast}v_i\le v(S)+2v_j .
$$

If $v(S)\ge v_j$ then $\le 3v(S)$; otherwise $<3v_j$. Hence $\mathrm{ALG}\ge\mathrm{OPT}/3$.

**Time.** The LP extreme point is polynomial-time; the rest is $O(n)$. $\blacksquare$

---

# Q2 · Weighted dominating set

**原题（题干）**

> Let $G=(V,E)$ be a simple undirected graph of maximum degree $\Delta$. Each vertex $v$ has positive rational cost $c_v$. Define its closed neighborhood by $N[v]=\{v\}\cup\{u:uv\in E\}$. A set $D\subseteq V$ is a dominating set if every vertex belongs to $N[v]$ for some $v\in D$. The objective is to minimize $c(D)$.
> Consider the following algorithm. Initially $U=V$ and $D=\emptyset$. While $U\ne\emptyset$, choose a vertex $v$ minimizing $\dfrac{c_v}{|N[v]\cap U|}$ among vertices with positive denominator. Add $v$ to $D$ and remove $N[v]$ from $U$.

**中文解释（题干）**

- **闭邻域 $N[v]$** = 点 $v$ **自己**加上**所有与它相邻的点**。
- **支配集 $D$** = 一个点集，使得**图上每个点**都被 $D$ 中某个点的闭邻域**覆盖**到。直觉：$D$ 是"摄像头安装点"，每个摄像头能覆盖自己和所有邻居。
- **目标**：花最少的钱（$\min c(D)$）。
- **算法**：每轮在所有"还能覆盖到新东西"的点里，挑 $\dfrac{c_v}{|N[v]\cap U|}$ **最小**的那个。这个比值的意思是"**平均每覆盖一个新点要花多少钱**"，所以是在贪心地选**性价比最高**的。选中后，把它能覆盖的点从待覆盖集 $U$ 里删掉。

## Q2 (a)

**原题**

> A simpler heuristic chooses the vertex that dominates the largest number of currently undominated vertices, ignoring costs. Construct an instance on three vertices for which this heuristic has an arbitrarily large approximation ratio.

**中文解释**

**要证**：如果贪心时**只看"能覆盖几个点"、完全不看成本**，会差到没边。

**构造**：三个点 $a,b,c$，边只有 $ab$、$ac$（$a$ 是中心，$b,c$ 是叶子）。
- 闭邻域：$N[a]=\{a,b,c\}$ 覆盖 **3** 个；$N[b]=\{a,b\}$、$N[c]=\{a,c\}$ 各覆盖 **2** 个。
- 成本：$a$ 很贵，设为 $X$；$b,c$ 各为 $1$。

**启发式的表现**：第一步 $U$ 里有 3 个点，$a$ 覆盖 3 个 > $b,c$ 各 2 个 ⇒ **选 $a$** ⇒ 全覆盖，结束。花费 $X$。
**最优解**：选 $b$ 和 $c$，两者合起来覆盖 $\{a,b\}\cup\{a,c\}=\{a,b,c\}$，花费 $2$。

$$\text{近似比}=\frac{X}{2}\xrightarrow{X\to\infty}\infty .$$

**意义**：**光看覆盖数不看成本，会被"覆盖多但极贵"的中心点骗死**。这正是原算法用 $c_v/|N[v]\cap U|$ 排序的理由。

**解答**

$V=\{a,b,c\}$, edges $ab,ac$; $c_a=X$, $c_b=c_c=1$. The heuristic picks $a$ (dominates $3$ vs $2$), cost $X$; the optimum $\{b,c\}$ costs $2$. Ratio $=X/2\to\infty$. $\blacksquare$

---

## Q2 (b)

**原题**

> Whenever the stated algorithm selects $v$, assign a price $p_u=\dfrac{c_v}{|N[v]\cap U|}$ to each vertex $u$ newly dominated at that step, using $U$ immediately before the selection. Prove that $c(D)=\sum_{u\in V}p_u$.

**中文解释**

**要证**："算法总共花的钱" = "所有点收到的定价总和"。

**关键观察**：当算法选了 $v$ 时，**新被支配的点数正好等于 $|N[v]\cap U|$**（因为 $U$ 是选前的"还没被覆盖"的集合，而 $N[v]\cap U$ 恰好就是这一步新覆盖到的那些点）。

所以这一步收的钱：

$$
\underbrace{|N[v]\cap U|}_{\text{点数}}\times\underbrace{\frac{c_v}{|N[v]\cap U|}}_{\text{每点单价}}=c_v
$$

**正好等于这一步花的钱**。又因为每个点一旦被覆盖就移出 $U$，**每个点只会被收一次价**。于是把所有步骤加起来：收的总价 = 花的总钱 = $c(D)$。

**这一问的作用**：把"算法花了多少钱"这个难比较的量，**换成"每个点被收多少钱"**，方便后面按"最优解"去分摊、做上界。

**解答**

Selecting $v$ newly dominates $|N[v]\cap U|$ vertices, each charged $c_v/|N[v]\cap U|$, so the step collects $c_v$. Each vertex is charged once, hence $\sum_{u\in V}p_u=\sum_{\text{steps}}c_v=c(D)$. $\blacksquare$

---

## Q2 (c)

**原题**

> Fix a vertex $v$, and list $N[v]=\{u_1,\dots,u_s\}$ in the order these vertices become dominated, breaking simultaneous ties arbitrarily. Prove that $p_{u_j}\le \dfrac{c_v}{s-j+1}$. Consequently, show that $\sum_{u\in N[v]}p_u\le H_s c_v$, where $H_s=\sum_{j=1}^{s}\dfrac1j$.

**中文解释**

**要证**：固定一个点 $v$，它邻域里第 $j$ 个被覆盖的点，价格不超过 $\frac{c_v}{s-j+1}$；于是整个邻域的价格总和不超过 $c_v H_s$。**调和数 $H_s$ 就是在这里冒出来的。**

**第 1 步（关键观察）**：把 $N[v]$ 里的 $s$ 个点按**被覆盖的先后**排成 $u_1,\dots,u_s$。当轮到 $u_j$ 被覆盖时，$u_j,u_{j+1},\dots,u_s$ **全都还没被覆盖**，所以它们都还在 $U$ 里，于是

$$
|N[v]\cap U|\;\ge\;s-j+1 .
$$

**第 2 步（用算法"选最小比值"这条性质）**：设覆盖 $u_j$ 的那一步算法选了 $v'$，那么 $p_{u_j}$ 就是 $v'$ 的比值。而此刻**点 $v$ 也是一个合法候选**（它至少能覆盖 $u_j$，分母 $\ge1$）。算法选的是比值**最小**的，所以

$$
p_{u_j}=\frac{c_{v'}}{|N[v']\cap U|}
\;\le\;\frac{c_v}{|N[v]\cap U|}
\;\le\;\frac{c_v}{s-j+1}.
$$

**第 3 步（求和）**：把 $j=1..s$ 加起来，

$$
\sum_{u\in N[v]}p_u\;\le\;\sum_{j=1}^{s}\frac{c_v}{s-j+1}
= c_v\Big(\frac1s+\frac1{s-1}+\cdots+\frac11\Big)=c_vH_s .
$$

> 直觉：**排到越靠后的点，分母越大、价格越便宜**，价格被"摊"成 $1/j$ 的样子，加起来就是调和数。

**解答**

Order $N[v]=\{u_1,\dots,u_s\}$ by domination time. When $u_j$ is dominated, $u_j,\dots,u_s$ are still in $U$, so $|N[v]\cap U|\ge s-j+1$. The chosen $v'$ satisfies

$$
p_{u_j}=\frac{c_{v'}}{|N[v']\cap U|}\le\frac{c_v}{|N[v]\cap U|}\le\frac{c_v}{s-j+1}.
$$

Summing: $\sum_{u\in N[v]}p_u\le c_v\sum_{j=1}^{s}\frac1{s-j+1}=c_vH_s$. $\blacksquare$

---

## Q2 (d)

**原题**

> Use an optimal dominating set to prove that the algorithm is an $H_{\Delta+1}$-approximation. Explain why it terminates in polynomial time.

**中文解释**

**思路**：拿一个**最优支配集 $D^{\ast}$** 当"参照物"，用它把"我们收的全部价格"分摊回去，就能把总花费和最优花费联系起来。

**第 1 步（覆盖）**：因为 $D^{\ast}$ 能支配全图，$D^{\ast}$ 中每个点的闭邻域并起来就能盖住所有点：

$$
V\;\subseteq\;\bigcup_{v\in D^{\ast}}N[v] .
$$

于是

$$
\underbrace{c(D)=\sum_{u\in V}p_u}_{\text{(b)}}
\;\le\;\sum_{v\in D^{\ast}}\sum_{u\in N[v]}p_u .
$$

> 注意为什么是 $\le$：$N[v]$ 之间会**重叠**，同一个点的价格可能被算好几次，所以右边的和只会**偏大**——而我们是在做上界，**放大是安全的**。

**第 2 步（用 (c)）**：

$$
\le\;\sum_{v\in D^{\ast}}H_{|N[v|}\,c_v
\;\le\;H_{\Delta+1}\sum_{v\in D^{\ast}}c_v
\;=\;H_{\Delta+1}\,\mathrm{OPT}.
$$

第二个 $\le$ 用了：$|N[v]|=$ 度数 $+1\le\Delta+1$，而调和数 $H_s$ 随 $s$ **递增**，所以 $H_{|N[v]|}\le H_{\Delta+1}$。

**第 3 步（多项式时间）**：每一轮算法至少覆盖掉一个点（选中的 $v$ 至少覆盖它自己），所以 $|U|$ 每轮至少减 1 ⇒ 循环**最多 $n$ 轮**；每轮找性价比最高的点是 $O(n+m)$。总时间多项式。

> 结论：贪心算法是 $H_{\Delta+1}$-近似。

**解答**

Since $V\subseteq\bigcup_{v\in D^{\ast}}N[v]$,

$$
c(D)\le\sum_{v\in D^{\ast}}\sum_{u\in N[v]}p_u
\le\sum_{v\in D^{\ast}}H_{|N[v]|}c_v
\le H_{\Delta+1}\,c(D^{\ast}).
$$

**Time:** each step removes $\ge1$ vertex, so the loop runs $\le n$ times, each $O(n+m)$. $\blacksquare$

---

# Q3 · Rent-or-buy with changing rental prices

**原题（题干）**

> You need a machine on each of $T\ge 1$ consecutive days. The horizon $T$ is unknown: at the beginning of a day you know that service is required that day, but do not know whether another day will follow. Buying the machine permanently costs $B>0$.
> At the beginning of day $t$, its rental price $r_t>0$ is revealed. If you have not bought the machine, you may rent it for $r_t$ or buy it for $B$. Buying occurs before that day's service and avoids that day's rental payment; all future service is then free. All prices are rational. The offline optimum knows $T$ and all prices in advance. Here $c$-competitive means $\mathrm{ALG}\le c\,\mathrm{OPT}$ on every finite input, with no additive constant.
> Consider the following threshold algorithm. Let $R$ be the total rental payments made so far. Before buying, on each active day: **buy** if $R+r_t\ge B$; otherwise **rent** and update $R\leftarrow R+r_t$.

**中文解释（题干）**

- 你要连续用机器 $T$ 天，但**每天开始时才知道今天多少钱、也不知道明天还要不要**（这就是"在线"）。
- 你可以**租**（花 $r_t$）或**买**（花 $B$，之后永久免费）。买的动作发生在当天服务之前，所以买了就省下当天的租金。
- **$\mathrm{OPT}$** 是"离线最优"：它**提前知道 $T$ 和所有价格**，是神仙视角。
- **$c$-竞争** = 不管什么输入，都有 $\mathrm{ALG}\le c\cdot\mathrm{OPT}$（没有额外加数）。$c$ **越小越好**。
- **阈值算法**：记已付租金总额为 $R$。每天判断：**如果"再租这一天"就会让累计租金 ≥ 买断价，那就直接买**；否则先租，并把 $R$ 加上今天的租金。

## Q3 (a)

**原题**

> Prove that $\mathrm{OPT}=\min\left\{B,\ \sum_{t=1}^{T}r_t\right\}$.

**中文解释**

**要证**：离线最优只有两种形态，取更便宜的那个。

**理由**：离线最优其实也只有两类选择——
- **从不买**：每天租，花费 $\sum_{t=1}^{T}r_t$；
- **某天买**：设第 $k$ 天买，那么之前已经付了 $\sum_{t<k}r_t$ 的租金，再加上 $B$，总花费 $\ge B$。既然"要买"，那**第 1 天就买**最省（花 $B$，还能省掉所有租金）。

所以最优就是"**一路租**"和"**第一天就买**"里更便宜的那个。

**解答**

Never buy $\Rightarrow\sum_t r_t$. Buy on day $k\Rightarrow\sum_{t<k}r_t+B\ge B$, best at $k=1$. Hence $\mathrm{OPT}=\min\{B,\sum_{t=1}^{T}r_t\}$. $\blacksquare$

---

## Q3 (b)

**原题**

> Let $B=10$ and $(r_1,r_2,r_3,r_4)=(3,4,5,1)$. Determine the threshold algorithm's decisions, its cost, and $\mathrm{OPT}$. A different rule rents until its accumulated rental payments are at least $B$, and then buys on the next active day. Show that this rule has no finite competitive ratio when rental prices can vary.

**中文解释**

**第一部分：按阈值算法走一遍**（$B=10$，租金 $3,4,5,1$）

| 天 | 买前 $R$ | $R+r_t$ | 判断 | 决策 |
|---|---|---|---|---|
| 1 | 0 | 3 | $<10$ | 租，$R=3$ |
| 2 | 3 | 7 | $<10$ | 租，$R=7$ |
| 3 | 7 | 12 | $\ge10$ | **买** |

总花费 = 已付租金 $7$ + 买断 $10$ = **17**。
而 $\mathrm{OPT}=\min\{10,\ 3+4+5+1=13\}=10$。比值 $17/10=1.7\le2$，符合 2-竞争。

**第二部分：另一种规则为什么不行**
那种规则是"**先租，攒够 $B$ 再买**"——它**完全不看当天租金多大**。于是给它一个**天价单日租金**就能击穿它：
取 $T=2$，$r_1=X$（$X$ 比 $B$ 大得多）。它第 1 天累计是 0（$<B$）所以**照样租**，付掉 $X$；第 2 天才买，再付 $B$。总花费 $X+B$，而 $\mathrm{OPT}=\min\{B,\ X+r_2\}=B$。
比值 $\frac{X+B}{B}$，让 $X\to\infty$ 就**无界**。

> 对比：阈值算法当天的判断是 $R+r_t\ge B$，**天价租金会立刻触发买入**（花 $B$ 而不是 $X$）——这就是它比那种规则强的地方。

**解答**

| day | $R$ | $R+r_t$ | action |
|---|---|---|---|
| 1 | 0 | 3 | rent |
| 2 | 3 | 7 | rent |
| 3 | 7 | 12 | **buy** |

$\mathrm{ALG}=7+10=17$, $\mathrm{OPT}=\min\{10,13\}=10$.

**Other rule:** take $T=2$, $r_1=X>B$; it rents day $1$ (pays $X$) and buys day $2$, so $\mathrm{ALG}=X+B$ while $\mathrm{OPT}=B$ — unbounded ratio. $\blacksquare$

---

## Q3 (c)

**原题**

> Prove that the threshold algorithm maintains $R<B$ before buying. Show that if it never buys, its cost equals $\mathrm{OPT}$; if it buys, then $\mathrm{OPT}=B$ and $\mathrm{ALG}<2B$. Deduce that it is $2$-competitive.

**中文解释**

**① 不变量：做"买不买"的判断之前，永远有 $R<B$。**
因为算法**只在 $R+r_t<B$ 时才租**，租完 $R$ 变成 $R+r_t$，仍然 $<B$。初始 $R=0<B$，所以一直成立。

**② 分两种情况算比值**：

- **从不买**：每天都满足 $R+r_t<B$，最后 $R=\sum_t r_t<B$。既然总租金 $<B$，那么 $\mathrm{OPT}=\min\{B,\sum r_t\}=\sum r_t$，**正好等于算法花费**，比值 $=1$。
- **买了**：买的那天有 $R+r_t\ge B$。花费 $=R+B$，而由 ① 知 $R<B$，所以
  $$\mathrm{ALG}=R+B<2B.$$
  另外，如果把每天都租，总租金至少是"买前的 $R$ 加上那天若租要付的 $r_t$"，即 $\sum_t r_t\ge R+r_t\ge B$，所以 $\mathrm{OPT}=\min\{B,\sum r_t\}=B$。
  于是 $\mathrm{ALG}<2B=2\,\mathrm{OPT}$。

**③ 结论**：任何输入下都有 $\mathrm{ALG}\le2\,\mathrm{OPT}$，即 **2-竞争**。

**解答**

Rent only if $R+r_t<B$, hence $R<B$ before every decision.

- Never buys: $R=\sum_t r_t<B$ ⇒ $\mathrm{ALG}=\mathrm{OPT}$.
- Buys: $\mathrm{ALG}=R+B<2B$, and $\sum_t r_t\ge R+r_t\ge B$ ⇒ $\mathrm{OPT}=B$, so $\mathrm{ALG}<2\,\mathrm{OPT}$. $\blacksquare$

---

## Q3 (d)

**原题**

> Fix an integer $M\ge 2$ and restrict attention to inputs with $r_t=B/M$ every day. Determine when the threshold algorithm buys, and show that its exact competitive ratio on this family is $2-\frac1M$. Deduce that its competitive ratio on the full variable-price problem is exactly $2$.

**中文解释**

**① 什么时候买？**
现在每天租金都是 $B/M$。买的条件是 $R+r_t\ge B$，即

$$
R+\frac BM\ge B
\;\Longleftrightarrow\;
R\ge B\Big(1-\frac1M\Big)=\frac{(M-1)B}{M}.
$$

而每租一天，$R$ 就增加 $B/M$。租满 $M-1$ 天后 $R=\frac{(M-1)B}{M}$，**正好触发下一天（第 $M$ 天）买入**。
所以：**租第 $1\sim M-1$ 天，第 $M$ 天买。**

**② 精确比值**
取输入长度 $T=M$（正好让它买）：

$$
\mathrm{ALG}=\underbrace{\frac{(M-1)B}{M}}_{\text{租金}}+\underbrace{B}_{\text{买断}}
=B\Big(2-\frac1M\Big),\qquad
\mathrm{OPT}=\min\Big\{B,\ M\cdot\frac BM\Big\}=B .
$$

比值**恰好等于** $2-\frac1M$。

**③ 让 $M$ 变大**：$2-\frac1M\to2$。也就是说这个算法的竞争比**能任意逼近 2**；结合 (c) 的上界 2，说明**它在整个变价问题上的竞争比恰好是 2**（2 是紧的、不能再改进）。

**解答**

With $r_t=B/M$: rents while $R<B(1-1/M)$, i.e. days $1,\dots,M-1$, and buys on day $M$. For $T=M$,

$$
\mathrm{ALG}=B\frac{M-1}{M}+B=B\Big(2-\frac1M\Big),\qquad \mathrm{OPT}=B,
$$

so the ratio is exactly $2-\frac1M\to2$. $\blacksquare$

---

## Q3 (e)

**原题**

> Prove that no deterministic online algorithm has competitive ratio smaller than $2$ for the full problem.
> *Hint:* First prove a lower bound of $2-\frac1M$ on the family in part (d). Simulate the algorithm on an indefinite constant-price sequence. If its first buying day is $\tau$, stop on day $\tau$ and distinguish $\tau\le M$ from $\tau>M$. Also handle an algorithm that never buys. Finally let $M$ increase.

**中文解释**

**要证**：**任何**确定性在线算法都不可能好过 2 倍。（这是全卷最难的一问，考"对抗论证"。）

**思路**：站在**对抗者**的角度——我（对抗者）**根据你的行为**决定输入什么时候停。

**第 1 步：把算法放到"无穷长的常数价序列"上跑**（每天都是 $B/M$），看它**第一次买**是第几天，记为 $\tau$。

**第 2 步：分情况收工**

- **如果它从不买**：我就在第 $T$ 天停下（$T$ 取很大）。它花了 $T\cdot\frac BM$，而 $\mathrm{OPT}=B$（因为总租金早就超过 $B$ 了），比值 $=\frac{T}{M}\to\infty$。
  ⇒ **所以任何有竞争比的算法都必须买**（不买就直接出局）。

- **如果它第 $\tau$ 天首次买**：我**就在第 $\tau$ 天收工**（输入到这天为止）。
  - **情形 A：$\tau\le M$**
    它的花费 $=(\tau-1)\frac BM+B$（租了 $\tau-1$ 天，第 $\tau$ 天买）；
    而此时输入只有 $\tau$ 天，$\mathrm{OPT}=\min\{B,\ \tau\frac BM\}=\tau\frac BM$（因为 $\tau\le M$）。
    比值 $=1+\dfrac{M-1}{\tau}$。这个式子对 $\tau$ **越小越大**，最小在 $\tau=M$，得

    $$\text{比值}\;\ge\;1+\frac{M-1}{M}=2-\frac1M .$$

  - **情形 B：$\tau>M$**
    此时总租金 $\tau\frac BM>B$，所以 $\mathrm{OPT}=B$；而花费 $=(\tau-1)\frac BM+B$。
    比值 $=1+\dfrac{\tau-1}{M}\ge1+\dfrac{M}{M}=2\;\ge\;2-\frac1M$。

**第 3 步：让 $M\to\infty$**：下界 $2-\frac1M\to2$。
所以**任何确定性在线算法的竞争比都 ≥ 2**。

**第 4 步：合起来**：由 (c) 阈值算法达到 2，(e) 又说不可能低于 2 ⇒ **最优竞争比恰好是 2**。

**解答**

Constant prices $r_t=B/M$. If the algorithm never buys, stopping at day $T$ gives ratio $T/M\to\infty$; so it must buy on some day $\tau$. Stop the input at day $\tau$:

- $\tau\le M$: $\mathrm{ALG}=(\tau-1)\frac BM+B$, $\mathrm{OPT}=\tau\frac BM$, so ratio $=1+\frac{M-1}{\tau}\ge2-\frac1M$.
- $\tau>M$: $\mathrm{OPT}=B$, so ratio $=1+\frac{\tau-1}{M}\ge2$.

Hence the ratio is $\ge2-\frac1M$; letting $M\to\infty$ gives the lower bound $2$. $\blacksquare$

---

## 一句话记忆卡

| 题 | 结论 |
|---|---|
| Q1 | LP 极点 $\le 2$ 个分数变量 ⇒ 用"最贵单品"兜底 ⇒ **3-近似** |
| Q2 | 贪心的性价比 ⇒ 调和数 $H_{\Delta+1}$ ⇒ **$H_{\Delta+1}$-近似** |
| Q3 | "再租就够买"就买 ⇒ **2-竞争**；下界也是 **2** |
