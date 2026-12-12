# Tutorial 9：规范作答与解题速查

整理日期：2026-11-15。依据今年 Tutorial 9 题目及 solution；以下为自用整理，不是官方答案原文。英文段落可作为作答格式参考，中文用于理解。

## Problem 1 — Dijkstra’s algorithm

**要写什么：初始化 → 每轮选点和松弛表 → 最短路径与代价 → 最短路径树。**

### Suggested answer

Let N′ be the set of nodes whose shortest-path costs from x have been finalized. Let D(a) be the current tentative cost from x to a, and p(a) its predecessor. Initialize N′ = {x}, D(a) = c(x,a) for directly connected nodes, and D(a) = ∞ otherwise.

At each step, select a node b outside N′ with the smallest tentative cost, add b to N′, and update each unselected neighbor a using

**D(a) ← min{D(a), D(b) + c(b,a)}.**

When an update strictly reduces D(a), set p(a) = b. Ties may be broken arbitrarily; here the order among the nodes at cost 6 is u, w, y.

| Step | N′ | D(t),p(t) | D(u),p(u) | D(v),p(v) | D(w),p(w) | D(y),p(y) | D(z),p(z) |
|---|---|---|---|---|---|---|---|
| 0 | {x} | ∞,– | ∞,– | 3,x | 6,x | 6,x | 8,x |
| 1 | {x,v} | 7,v | 6,v | — | 6,x | 6,x | 8,x |
| 2 | {x,v,u} | 7,v | — | — | 6,x | 6,x | 8,x |
| 3 | {x,v,u,w} | 7,v | — | — | — | 6,x | 8,x |
| 4 | {x,v,u,w,y} | 7,v | — | — | — | — | 8,x |
| 5 | {x,v,u,w,y,t} | — | — | — | — | — | 8,x |
| 6 | {x,v,u,w,y,t,z} | — | — | — | — | — | — |

Here “—” denotes a finalized entry that is no longer updated; it does not mean unreachable.

After selecting v, the two improved entries are D(u) = 3 + 3 = 6 and D(t) = 3 + 4 = 7. No subsequent step produces a smaller cost for any remaining node.

| Destination | Shortest path from x | Cost | Next hop from x |
|---|---|---:|---|
| v | x → v | 3 | v |
| u | x → v → u | 6 | v |
| w | x → w | 6 | w |
| y | x → y | 6 | y |
| t | x → v → t | 7 | v |
| z | x → z | 8 | z |

The shortest-path tree rooted at x contains the edges **{(x,v), (v,u), (v,t), (x,w), (x,y), (x,z)}**, with weights 3, 3, 4, 6, 6, and 8, respectively.

```mermaid
graph LR
  x ---|3| v
  v ---|3| u
  v ---|4| t
  x ---|6| w
  x ---|6| y
  x ---|8| z
```

**写题提醒：**p(t)=v 是 t 的前驱；下一跳是从源点出发的第一站。本题 t 的下一跳碰巧也是 v，但两种概念不能混用。等距选点顺序不同可同样正确，不必硬背官方顺序。

## Problem 2 — Synchronous distance-vector updates

**要写什么：说明表格行列 → 三个初始化表 → 第一轮三个表 → 说明是否收敛。**

### Suggested answer

Use the destination order (x,y,z). Each node stores its own distance vector and the vectors last received from its neighbors. In the tables below, rows identify the node reporting the vector, and columns identify the destination. Initially, unreceived neighbor entries are set to ∞.

**Initialization (round 0)**

At node x:

| From / To | x | y | z |
|---|---:|---:|---:|
| x | 0 | 3 | 4 |
| y | ∞ | ∞ | ∞ |
| z | ∞ | ∞ | ∞ |

At node y:

| From / To | x | y | z |
|---|---:|---:|---:|
| x | ∞ | ∞ | ∞ |
| y | 3 | 0 | 6 |
| z | ∞ | ∞ | ∞ |

At node z:

| From / To | x | y | z |
|---|---:|---:|---:|
| x | ∞ | ∞ | ∞ |
| y | ∞ | ∞ | ∞ |
| z | 4 | 6 | 0 |

**First synchronous iteration (round 1)**

Each node receives its neighbors’ round-0 vectors and updates its own vector. The two non-self destination entries at each node are:

| Node | Destination | Calculation | Updated cost |
|---|---|---|---:|
| x | y | min{3+0, 4+6} | 3 |
| x | z | min{3+6, 4+0} | 4 |
| y | x | min{3+0, 6+4} | 3 |
| y | z | min{3+4, 6+0} | 6 |
| z | x | min{4+0, 6+3} | 4 |
| z | y | min{4+3, 6+0} | 6 |

The distance to the node itself remains 0. After round 1, the stored table at **each of x, y, and z** is:

| From / To | x | y | z |
|---|---:|---:|---:|
| x | 0 | 3 | 4 |
| y | 3 | 0 | 6 |
| z | 4 | 6 | 0 |

Thus, **Dx=(0,3,4), Dy=(3,0,6), Dz=(4,6,0)**. No node changes its own distance vector in round 1, so the algorithm has converged. Further rounds would leave all entries unchanged.

**写题提醒：**此表每一行是某节点报告的距离向量，不是“本节点经过该行节点的总路径代价”。例如 x 保存的 y 行、z 列为6；x 经 y 到 z 的候选代价另算3+6=9。邻居缓存由未知变已知，并不意味着本节点的最短距离发生更新。同步更新统一读取上一轮邻居信息。

## Problem 3 — One distance-vector iteration

**要写什么：列两种下一跳的候选代价 → 取最小 → 按题目指定顺序写向量。**

### Suggested answer

Node x has two directly connected neighbors, w and y, with c(x,w)=2 and c(x,y)=5. The given costs are c(w,y)=2, Dw(u)=5, and Dy(u)=6. Using the Bellman–Ford update:

**Dx(d) = min{c(x,w)+Dw(d), c(x,y)+Dy(d)}.**

- Dx(w) = min{2+0, 5+2} = **2**.
- Dx(y) = min{2+2, 5+0} = **4**.
- Dx(u) = min{2+5, 5+6} = **7**.

Therefore, after the first iteration, x’s distance vector for destinations **(w,y,u)** is **(2,4,7)**. The next hop is w for all three destinations.

For the calculation of Dx(w), 2 is the visible direct y–w link cost used in the first exchange. Even if an unshown path gave y a smaller nonnegative cost to w, a route starting with x–y would cost at least 5 and could not beat the direct x–w cost of 2.

**写题提醒：**算经邻居 y 去 u 时，第一段用直接链路代价c(x,y)=5，而不是本轮刚算出的Dx(y)=4。Dw(u)=5 是 w 到 u 的完整最小代价，不是说图上有一条权重5的 w–u 直连边。

## 三题速查

| 题型 | 规范步骤 | 最易错点 |
|---|---|---|
| P1 Dijkstra | 初始化 → 选最小未确定节点 → 松弛 → 表格 → 路径树 | 把前驱当下一跳；选点后漏更新 |
| P2 同步DV | 初始化各节点表 → 交换上一轮向量 → 每个目的地取最小 → 检查是否变化 | 表格行列读反；将邻居距离直接当自己的距离 |
| P3 单轮DV | 对每个目的地比较“直接到邻居＋邻居报告的剩余代价” → 按指定顺序写向量 | 用本轮新值替换直接链路代价 |

词汇：attached = 连接着的；attached neighbors = 直接相连的邻居。iteration = 一轮迭代；predecessor = 前驱；next hop = 下一跳；converged = 已收敛。
