# CS5187 Lecture 3 —— Deep Learning 笔记

> 根据课程 PPT `Lecture/Lecture3.pptx`（共 55 页）整理。
> 讲者：Dr. Dapeng Oliver Wu，Semester A, 2026/27。
> 目标：理清深度学习的整体脉络，掌握核心术语、关键公式的含义，以及各知识点之间的因果联系。
> 说明：本文按 PPT 板块顺序组织，每节标注对应页码；PPT 之外的补充一律标「补充」。

---

## 全篇结构总览

| 板块 | 页码 | 主题 | 在整篇里的作用 |
| --- | --- | --- | --- |
| ① | S1–S6 | 为什么深度学习 + DNN/MLP 结构 | 定义对象：神经网络长什么样 |
| ② | S7–S12 | 反向传播（BP）算法 | 解决「怎么训练」——最核心的算法 |
| ③ | S13–S19 | MLP 的困境 + 早期深度学习 | 提出问题（三个病）并给出第一代解法 |
| ④ | S20–S30 | Dropout 与 Batch Normalization | 第二代解法：治过拟合、治训练慢 |
| ⑤ | S31–S34 | CNN | 针对图像数据的专用架构 |
| ⑥ | S35–S43 | RNN / LSTM / Seq2seq / E2E | 针对序列数据的专用架构 |
| ⑦ | S44–S55 | Attention 与 Transformer | 统一架构，终结 RNN 时代 |

**整篇主线**：

```
MLP（万能但不实用）
  → 发现三个病：局部极小、梯度消失、过拟合
  → 开药：无监督预训练 → Dropout + Batch Norm
  → 但图像/序列需要专门架构：CNN / RNN
  → RNN 也有梯度病 → LSTM
  → 干脆不用 RNN，只用 Attention → Transformer
```

> **提示**：S2、S4、S31、S35、S44 是重复出现的目录页（进度条），S3、S20、S31 是过渡页，这些页只有标题或目录，正文中不再单独展开。

---

## 一、为什么需要深度学习 + DNN 的结构（S1–S6）

### 1.1 三种叫法指的是同一个东西（S5）

PPT 先做术语澄清。同一个模型有三个名字：

| 英文 | 全称 | 中文 | 命名角度 |
| --- | --- | --- | --- |
| **FFNN** | feedforward neural network | 前馈神经网络 | `feed`（喂）+ `forward`（向前）：信息**只向前流**，没有回路 |
| **FCNN** | fully connected neural network | 全连接神经网络 | 相邻两层**任意两个神经元都相连** |
| **MLP** | multi-layer perceptron | 多层感知机 | `perceptron`（感知机）是最早的单层分类器，加多层即 MLP |

**广义与狭义**（PPT 原文口径）：

- **狭义 DNN**（Deep Neural Network）= FFNN（即 MLP）；
- **广义 DNN** 还包括 CNN、RNN。

> **作用**：这一页先划定讨论范围——本篇后面讲 CNN、RNN 时，它们是「广义 DNN」的成员，但结构已不是全连接。

### 1.2 MLP 的结构（S6）

PPT 给的网络有 5 层：输入层 $L_1$ → 隐藏层 $L_2, L_3, L_4$ → 输出层 $L_5$。

> **注意层号约定**：PPT 把**输入层也算作 $L_1$**，所以 $a^{(1)}$ 表示「第一隐藏层的输出」，而不是输入 $x$ 本身。数层数时容易错，要记住这一点。

**核心公式（递归形式）**：

$$
a^{(l)} = \sigma^{(l)}\!\left(W^{(l)} a^{(l-1)}\right)
$$

**逐符号剖析**：

| 符号 | 含义 |
| --- | --- |
| $x$ | 输入向量 |
| $W^{(l)}$ | 第 $l$ 层的权重矩阵 |
| $a^{(l-1)}$ | 第 $l$ 层的**输入**（即上一层的输出激活） |
| $\sigma^{(l)}$ | 第 $l$ 层的**非线性激活函数** |
| $a^{(l)}$ | 第 $l$ 层的输出 |
| $L$ | 总层数 |

**展开形式**（PPT 下方公式）：

$$
y = a^{(L)} = \sigma^{(L)}\!\left(W^{(L)} \sigma^{(L-1)}\!\left(\cdots \sigma^{(1)}\!\left(W^{(1)} x\right)\cdots\right)\right)
$$

**含义**：整个网络就是「线性变换 + 非线性激活」这一组操作**反复套用**。

**为什么强调「递归」？** 因为 $a^{(l)}$ 只依赖 $a^{(l-1)}$ 和 $W^{(l)}$——每层形式完全相同。这种「同一套操作反复套用」的结构，正是后面 BP 算法能高效求梯度的根本原因。如果每层形式各不相同，就无法写出递归式，也就无法复用中间结果。

> **补充（为什么必须有非线性）**：如果 $\sigma$ 是线性的，多层叠加等价于一次线性变换（$W_2 W_1 x$ 仍是一个矩阵），深度就失去意义。非线性激活是「深度」能带来表达力提升的前提。

---

## 二、反向传播算法（S7–S12）

**这是本篇最核心的一段**：它回答了「神经网络的权重到底怎么学出来」。

### 2.1 问题的框架：MoCA（S7）

PPT 先给出一个通用框架——任何机器学习系统都可以拆成三部分：

| 字母 | 英文 | 中文 | 在本讲中对应什么 |
| --- | --- | --- | --- |
| **M** | Model | 模型 | 网络结构（层数、每层神经元数） |
| **C** | Criterion | 准则 | 损失函数 $C(y_d, y)$ |
| **A** | Algorithm | 算法 | 反向传播 + 梯度下降 |

**训练神经网络 = 在权重空间里找一组 $W$，使损失函数最小。**

- **损失函数** $C(y_d, y)$：$y_d$ = desired（期望输出），$y$ = 网络实际输出；
  - 分类任务 → **cross entropy（交叉熵）**；
  - 回归任务 → **mean squared error（MSE，均方误差）**。
- **优化目标**：$\min C(y_d, y)$ over 所有权重 $w^{(l)}_{j,k}$。
- **权重更新**（PPT 原文）：

$$
\Delta w^{(l)}_{j,k} = \eta \times \frac{\partial C}{\partial w^{(l)}_{j,k}}
$$

其中 $\eta$（读 eta）是 **learning rate（学习率）**，控制每步走多大。

> **补充（符号提醒）**：PPT 这里写的是 $+\eta\,\partial C/\partial w$。但**最小化**损失时，标准梯度下降是**减去**梯度（梯度指向上升方向）：
> $$
> w \leftarrow w - \eta\,\frac{\partial C}{\partial w}
> $$
> 考试与作业按减号写。PPT 这个写法大概率是在强调「用梯度去更新」这一动作。

### 2.2 为什么不能逐个求导（S8）

**问题**：每个梯度 $\partial C/\partial w^{(l)}_{j,k}$ 都能用 **chain rule（链式法则）** 算出来，那逐个算不就行了？

**答案：不行，太低效。** 原因是**重复计算**——算不同层的梯度时，中间有一大段连乘是完全相同的。

**BP 的做法**：从后往前**递归地**计算，复用已算好的中间结果，避免重复计算、不计算无用的中间值。

**PPT 给的类比**：BP 的思想类似 **FFT（快速傅里叶变换）** 和 **dynamic programming（动态规划）**。

| 类比对象 | 共同点 |
| --- | --- |
| FFT | 朴素 DFT 是 $O(N^2)$，FFT 靠复用旋转因子降到 $O(N\log N)$ |
| 动态规划 | 靠记录子问题的解，避免重复求解 |

> **作用**：这一页是「为什么要发明 BP」的动机页。BP 的本质可以概括为**「梯度计算上的动态规划」**。

### 2.3 BP 的递归推导（S9，全篇技术核心）

**第一步**：写出要最小化的完整复合函数：

$$
\min\ C\!\left(y_d,\ \sigma^{(L)}\!\left(W^{(L)} \sigma^{(L-1)}\!\left(\cdots \sigma^{(1)}\!\left(W^{(1)} x\right)\cdots\right)\right)\right)
$$

**第二步**：用链式法则展开（PPT 使用 **Einstein notation**，即 $c^i x_i \triangleq \sum_i c^i x_i$，重复指标自动求和）：

$$
\frac{\partial C}{\partial w^{(l)}_{j,k}}
= \frac{dC}{da^{(L)}_{i_L}} \cdot \frac{da^{(L)}_{i_L}}{dz^{(L)}_{i_L}}
\cdot \frac{dz^{(L)}_{i_L}}{da^{(L-1)}_{i_{L-1}}} \cdots
\frac{da^{(l)}_{i_l}}{dz^{(l)}_{i_l}} \cdot \frac{dz^{(l)}_{i_l}}{dw^{(l)}_{j,k}}
$$

其中：

$$
z^{(l)} = W^{(l)} a^{(l-1)}
$$

**$z$ 与 $a$ 的区别（重要）**：

- $z^{(l)}$ = 第 $l$ 层**激活前**的线性结果；
- $a^{(l)} = \sigma^{(l)}(z^{(l)})$ = 第 $l$ 层**激活后**的输出。

这个区分是后面定义 $\delta$ 的基础。

**第三步**：写成矩阵形式：

$$
\nabla_{W^{(l)}} C = \nabla_{a^{(L)}} C \cdot (\sigma^{(L)})' \cdot W^{(L)} \cdots (\sigma^{(l)})' \cdot a^{(l-1)}
$$

**第四步**：定义**误差信号** $\delta^{(l)}$ = 损失对第 $l$ 层**激活前值 $z$** 的梯度：

$$
\delta^{(l)} = \nabla_{z^{(l)}} C = \nabla_{a^{(L)}} C \cdot (\sigma^{(L)})' \cdot W^{(L)} \cdots (\sigma^{(l)})'
$$

**第五步**：得到**递归关系**（这是 BP 高效的关键）：

$$
\delta^{(l-1)} = W^{(l)} \cdot (\sigma^{(l-1)})' \cdot \delta^{(l)}
$$

**第六步**：每层权重的梯度：

$$
\nabla_{W^{(l)}} C = \delta^{(l)} \left(a^{(l-1)}\right)^{\!\top}
$$

**怎么理解递归式** $\delta^{(l-1)} = W^{(l)} (\sigma^{(l-1)})' \delta^{(l)}$**？**

误差像一份「责任报告」，从输出层往前面各层追责：

- $W^{(l)}$ 把责任**反向传播**回上一层（权重越大，该负的责任越多）；
- $(\sigma^{(l-1)})'$ 表示这一层的神经元当时激活得越平坦，传过去的误差被压缩得越厉害。

**这就是「反向传播（back-propagation）」名字的由来**：把误差从输出层一层层往回传。

**流程时序**：

```
前向（forward）：x → z(1)→a(1) → z(2)→a(2) → ... → z(L)→a(L) → C
                                                              ↓
反向（backward）：δ(1) ← δ(2) ← ... ← δ(L-1) ← δ(L) ←───────┘
                 ↓
        ∇_{W(l)}C = δ(l)(a(l-1))ᵀ  → 更新 W(l)
```

> **作用与联系**：这一页的 $\delta$ 递归是整份讲义的技术核心。后面 S14（MLP 梯度消失）、S38（RNN 梯度消失）都是在分析这个递归式里的连乘项会出什么问题。理解了它，后面两张「为什么梯度消失」的页面就都是它的推论。

### 2.4 例 1：交叉熵 + Softmax 的梯度（S10–S11）

这一部分是把 2.3 的抽象公式代入一个具体例子。

**（1）交叉熵的定义（S10）**

$$
H(P, Q) = -\,\mathbb{E}_{P_X}\!\left[\log Q(X)\right] = -\sum_x P(x)\log Q(x)
$$

- $P$ = 真实分布，$Q$ = 模型预测分布；
- PPT 的通俗解释：**交叉熵 = 用分布 $Q$ 去编码服从 $P$ 的随机变量时，平均多花的 bit 数**。

**（2）本讲使用的损失函数形式**

$$
\text{Loss:}\quad C(y_d, y) = -\log p_\sigma(a) = -\log p_a
$$

- $a$ = $y_d(x)$ 中**非零那一维的下标**（即正确答案所属类别）；
- $p_a$ = 模型给正确类别分配的概率。

**为什么只剩一项？** 因为 $y_d$ 是 one-hot 编码，只有 $P(a)=1$，其余 $P=0$，求和式中只剩 $-1 \cdot \log Q(a)$。

**（3）输出层激活用 softmax**

$$
\sigma(z)_j = \frac{e^{z_j}}{\sum_i e^{z_i}}
$$

`soft`（软的）+ `max`（最大）→ 「软化的取最大」：不硬选一个类别，而是给每个类别一个概率。

**（4）计算** $\nabla_{a^{(L)}} C$**（S11）**

只有一项非零：

$$
\frac{\partial C}{\partial p_a} = \frac{\partial}{\partial p_a}(-\log p_a) = -\frac{1}{p_a}
\qquad\text{其余}\quad \frac{\partial C}{\partial p_i}\ (i \neq a) = 0
$$

**（5）计算 softmax 的导数** $(\sigma^{(L)})'$**（S11）**

$$
\frac{\partial \sigma_a(z)}{\partial z_j} =
\begin{cases}
(1 - p_a)\,p_a, & j = a \\[4pt]
-\,p_j\,p_a, & j \neq a
\end{cases}
$$

**含义**：

- 正确类别 $a$ 的导数 $p_a(1-p_a)$ 为正——「离 1 越远，修正越猛」；
- 错误类别是负的 $-p_j p_a$——「把它的概率往下压」。

> **补充（重要结论）**：交叉熵 + softmax 组合后，输出层的误差信号化简为
> $$
> \delta^{(L)} = p - y_d
> $$
> 即「预测减标签」，形式极其简洁。这是它们俩被绑定使用的根本原因。这也是为什么框架里 `CrossEntropyLoss` 通常自带 softmax，不需要再手动加一次。

### 2.5 例 1：logistic 激活的导数（S12）

隐藏层（$l \neq L$）使用 **logistic function（逻辑函数，即 sigmoid）**：

$$
\sigma(z) = \frac{1}{1 + e^{-z}}
$$

其导数有一个「自指」形式：

$$
\frac{d\sigma_j(z_j)}{dz_j} = \sigma_j(z_j)\left(1 - \sigma_j(z_j)\right)
$$

**含义**：sigmoid 的导数 = **输出值 × (1 − 输出值)**。

**关键性质**：由于 $\sigma \in (0,1)$，乘积 $\sigma(1-\sigma)$ 的**最大值只有 0.25**（在 $\sigma = 0.5$ 时取得）。

> **作用与联系**：这个「$\le 0.25$」正是 S14「为什么梯度消失」的直接原因，也是 S39「LSTM 为什么要引入门控」的动机来源。它是贯穿全篇的一条隐线。

### 本节收束

- ① 定义：$\delta^{(l)} = \dfrac{\partial C}{\partial z^{(l)}}$
- ② 递归：$\delta^{(l-1)} = W^{(l)}(\sigma^{(l-1)})'\delta^{(l)}$
- ③ 权重梯度：$\nabla_{W^{(l)}}C = \delta^{(l)}\left(a^{(l-1)}\right)^{\!\top}$
- ④ 更新：$W \leftarrow W - \eta\,\nabla_W C$
- 特例（softmax + 交叉熵）：$\delta^{(L)} = p - y_d$
- 特例（sigmoid）：$\sigma' = \sigma(1-\sigma) \le 0.25$

---

## 三、MLP 的困境与早期深度学习（S13–S19）

### 3.1 MLP 的三大挑战（S13）

PPT 列出三个问题：

| 病症 | 英文 | 含义 |
| --- | --- | --- |
| ① 卡在坏位置 | **local minima（局部极小）/ plateaus（平台）** | 随机初始化下可能陷入较差的局部最优，或走到梯度接近 0 的平坦区域 |
| ② 梯度消失 | **vanishing gradient** | 越靠近输入的层，梯度越小 |
| ③ 过拟合 | **overfitting** | 训练表现极好但测试表现差 |

**PPT 配图说明**：

- 左图：一个 MLP，从输出层往输入层，标注了 `large gradient` → `medium gradient` → `small gradient`，直观展示梯度逐层衰减；
- 右图：**Underfitting and Overfitting** 三连图——
  - `too simple`（欠拟合）：边界太简单，两类都分不好；
  - `too complex`（过拟合）：边界过于曲折，把每个训练点都圈进去，新样本反而判错；
  - `tradeoff`（折中）：边界平滑但基本能分开。

### 3.2 梯度消失的原因（S14）

**核心原因（PPT 原话）**：`Both sigmoid and its derivative < 1`（sigmoid 及其导数都小于 1）。

PPT 用一个 4 层网络举例：

$$
Y = \sigma\!\left(W_4\,\sigma\!\left(W_3\,\sigma\!\left(W_2\,\sigma(W_1 X)\right)\right)\right)
$$

逐层梯度（$\mathrm{in}_k$ 表示第 $k$ 层的输入）：

$$
\begin{aligned}
\frac{\partial Y}{\partial W_4} &= \sigma'(\mathrm{in}_4)\,\sigma(\mathrm{in}_3) \\[4pt]
\frac{\partial Y}{\partial W_3} &= \sigma'(\mathrm{in}_4)\,W_4\,\sigma'(\mathrm{in}_3)\,\sigma(\mathrm{in}_2) &&\le \frac{\partial Y}{\partial W_4} \\[4pt]
\frac{\partial Y}{\partial W_2} &= \sigma'(\mathrm{in}_4)\,W_4\,\sigma'(\mathrm{in}_3)\,W_3\,\sigma'(\mathrm{in}_2)\,\sigma(\mathrm{in}_1) &&\le \frac{\partial Y}{\partial W_3} \\[4pt]
\frac{\partial Y}{\partial W_1} &= \sigma'(\mathrm{in}_4)\,W_4\,\sigma'(\mathrm{in}_3)\,W_3\,\sigma'(\mathrm{in}_2)\,W_2\,\sigma'(\mathrm{in}_1)\,X &&\le \frac{\partial Y}{\partial W_2}
\end{aligned}
$$

**规律**：每往前进一层，就**多乘一个 $\sigma'$**。而 $\sigma' \le 0.25$，乘 4 次后 $0.25^4 \approx 0.004$——缩小了约 250 倍。

> **补充（严谨性说明）**：PPT 写「$\le$」其实略松，因为中间还乘了权重 $W$，$W > 1$ 时可能放大。严格结论是「取决于 $\sigma' W$ 连乘的结果」，只是 sigmoid 让这个乘积大概率小于 1。

**右图**：sigmoid 曲线在两端非常平坦（饱和区），导数趋近 0；只有中间一小段导数较大（峰值 0.25）。神经元一旦落入饱和区，梯度就消失了。

**后果**：`Lower layers remain under-trained`（低层训练不足）——低层本应学习边缘、纹理这类基础特征，没学好则整个网络受损。

### 3.3 早期解法：无监督预训练（S15）

**思路**：

```
Step 1  无监督预训练（unsupervised pre-training）：让数据自己说话，学出初始 W
Step 2  再用传统监督 BP 微调
```

**PPT 给出的三条理由（为什么有效）**：

1. 预训练帮助建立一个 **data-dependent prior（依赖数据的先验）**，从而有更好的正则化效果；
2. 给出了一组**更好的初始 $W$**（不是随机乱猜的起点）；
3. **低层被优化得更好**，于是梯度消失的影响不那么严重。

**PPT 提到的技术**：**RBM（Restricted Boltzmann Machine，受限玻尔兹曼机）** 可以实现无监督预训练。

**金句**：`Let the data speak for itself`（让数据自己说话）——尝试导出输入数据的内在特征。

> **补充**：这条路线后来被「ReLU + 更好的初始化 + Batch Norm」取代，现在基本不再使用 RBM 预训练。但「好的初始化很重要」这个洞见一直保留下来。

### 3.4 Deep Belief Network（DBN，S16）

**机制**：

- 每一层初始化为一个 **RBM**；
- 由**条件分布（conditional distributions）**和**联合分布（joint distributions）**刻画；
- 训练**逐层贪心、自底向上**（layer-by-layer greedily from bottom up）；
- 预训练完成后，再喂给一个常规 NN。

**图中符号解释**：

| 符号 | 方向 | 含义 |
| --- | --- | --- |
| $Q(h^1 \mid x)$ | 向上 ↑ | 从数据推断隐藏层（编码 / 推断） |
| $P(x \mid h^1)$ | 向下 ↓ | 从隐藏层重建数据（生成） |
| $P(h^1 \mid h^2)$ | 向下 ↓ | 相邻两层间的生成方向 |
| $Q(h^2 \mid h^1)$ | 向上 ↑ | 相邻两层间的推断方向 |
| $P(h^2, h^3) \sim \mathrm{RBM}$ | — | 相邻两层构成一个 RBM |

> **作用**：DBN 是「无监督预训练」路线的具体实现。理解到「逐层预训练 + 整体微调」这个范式即可，RBM 的数学细节本课不展开。

### 3.5 Deep Auto-Encoder（AE，S17）

**机制**：让网络**先编码自己，再重建自己**：

```
输入 x → [Encoder 编码] → 低维 code → [Decoder 解码] → 重建 x̂ ≈ x
```

- 图中的 **"bottleneck" hidden layer（瓶颈层）** 即压缩后的低维表示；
- 训练目标：重建输出尽量等于输入——**标签就是输入自己**，因此是无监督；
- 也可以**逐层堆叠**，形成类似 DBN 的结构；
- 训练过程同样逐层进行；
- 差别在于：**最后一步可以是监督的，也可以是无监督的**（与反向传播一致）。

**三种变体**（PPT 列出名称）：

| 变体 | 含义 |
| --- | --- |
| **Denoising AE**（去噪自编码器） | 对输入加噪，要求重建干净输出 |
| **Contractive AE**（收缩自编码器） | 约束对输入的敏感度 |
| **Regularized AE**（正则化自编码器） | 加入正则项（如稀疏约束） |

### 3.6 用 AE 做降维与性能（S18–S19）

**S18 图（三阶段流程）**：

```
Pretraining（预训练）          Unrolling（展开）              Fine-tuning（微调）
30-500-1000-2000               对称展开为编码器 + 解码器        在每层权重上加小扰动 ε
的 RBM 栈                      其中 30 是 Code layer          （W + ε₁, W + ε₂ ...）
```

- 中间列的 $30$ 即 **Code layer（编码层）**——把 2000 维压到 30 维，这就是降维；
- 右列 $W + \epsilon$ 表示微调时从预训练权重出发做小幅度调整。

**S19 图（效果对比）**：MNIST 手写数字，四行对比：

```
Original        原图
AE              自编码器重建
Logistic PCA    逻辑 PCA
Just PCA        普通 PCA
```

**结论**：AE 重建的数字明显更清晰（尤其笔画复杂的数字），普通 PCA 较模糊。

> **原因**：PCA 只能做**线性**降维；AE 有非线性激活，能学习非线性表示。这是「深度学习优于传统方法」的一个直观证据，也呼应了 S3「Why Deep Learning?」这一问题。

### 本节收束

- MLP 三病：局部极小 / 梯度消失（$\sigma' \le 0.25$）/ 过拟合
- 2006 路线：无监督预训练（RBM → DBN，AE）→ 好初始化 → 再监督微调
- 被取代原因：ReLU + 好初始化 + Batch Norm 更简单有效

---

## 四、Dropout 与 Batch Normalization（S20–S30）

### 4.1 Dropout 是什么（S21）

**定义**：Dropout 是一种 **regularization technique（正则化技术）**，用于缓解神经网络的**过拟合**。

**两个名称**：

- **dilution（稀释）**：指**权重的稀疏化（thinning of the weights）**；
- **dropout**：指在训练过程中**随机「丢弃」节点**（隐藏层节点和可见层节点都包括）。

**关键限定**：是「训练过程中」随机丢弃，不是永久删除；测试时不丢弃。

**引用**：Srivastava, Hinton, Krizhevsky, Sutskever, Salakhutdinov, *"Dropout: a simple way to prevent neural networks from overfitting"*, JMLR 15(1): 1929-1958, 2014。

> **类比**：一个团队写方案，每次开会随机抽几个人缺席。这样没人能依赖某个「大腿」，每个人都必须能独立工作——逼网络学出冗余、鲁棒的表示。

### 4.2 Dropout 的模型与数学形式（S22–S24）

**S22 图**：左侧 (a) 标准神经网络（全连接）；右侧 (b) 应用 dropout 后，打叉的单元被丢弃，连接数显著减少。

**S23 图（训练时 vs 测试时）**：

| 阶段 | 单元 | 权重 |
| --- | --- | --- |
| (a) 训练时（training time） | 以概率 $p$ 保留（present with probability $p$） | $w$ |
| (b) 测试时（test time） | 永远保留（always present） | $p\,w$ |

**为什么要乘 $p$？** 为了让**期望输出一致**：

$$
\text{训练时的期望输出} = p\,(w \cdot x) + (1-p)\cdot 0 = p\,w\,x
$$
$$
\text{测试时的输出} = (p\,w)\cdot x
$$

两者相等，所以 PPT 说 *"The output at test time is same as the expected output at training time."*

**S24 图（数学形式对比）**：

- (a) 标准网络：

$$
z_i^{(l+1)} = f\!\left(\sum_j w_{i,j}\,y_j^{(l)} + b_i^{(l+1)}\right)
$$

- (b) Dropout 网络：在每层输出后乘一个随机开关 $r_j^{(l)}$：

$$
\tilde{y}_j^{(l)} = r_j^{(l)}\,y_j^{(l)}
$$
$$
z_i^{(l+1)} = f\!\left(\sum_j w_{i,j}\,\tilde{y}_j^{(l)} + b_i^{(l+1)}\right)
$$

其中 $r_j$ 服从 **Bernoulli（伯努利）分布**：以概率 $p$ 取 1，以概率 $1-p$ 取 0。

> **补充（现代实现）**：现在框架常用 **inverted dropout**——训练时把保留的权重除以 $p$（放大），测试时不做任何处理。两种写法数学等价，但 inverted 版本测试阶段零开销，是标准做法。PyTorch 的 `nn.Dropout(p)` 即此版本。

### 4.3 Dropout 的两个洞见（S25）

**洞见一：稀疏网络能获得更好的表示，类似 Occam's razor（奥卡姆剃刀）**

> 奥卡姆剃刀 = 「如无必要，勿增实体」——能简单解释就不要复杂化。dropout 迫使网络用更少的参数完成任务，天然更不容易过拟合。

**洞见二：统计平均类似博弈论中的混合策略（mixed strategy），优于纯策略（pure strategy）**

> - **pure strategy（纯策略）**：永远选同一个动作；
> - **mixed strategy（混合策略）**：按概率随机选择。
>
> dropout 相当于在网络内部执行混合策略：每次随机组一个子网络，最终相当于对所有子网络的预测做平均。平均比任何单个子网络都更稳健。
>
> **补充**：这也是「dropout ≈ 集成学习（ensemble）」视角的来源——训练时采样出的每个子网络，可以看作集成中的一个成员。

### 4.4 Batch Normalization 的动机（S26）

**PPT 原话**：不同样本集可能有不同的 **dynamic range（动态范围）**。为了让算法表现良好，在把 AI 算法应用于一组样本之前，应把各批样本**对齐到同一动态范围**。

**对齐的两个操作**：

| 操作 | 英文 | 做法 |
| --- | --- | --- |
| 中心化 | **centering** | 计算 batch 内所有样本的均值，从每个样本中减去 → 均值变为 0 |
| 归一化 | **normalization** | 计算样本标准差，每个样本除以标准差 → 方差变为 1 |

> **类比**：一次考试，A 班分数 0–100，B 班分数 0–10，两班平均分无法直接比较。要先对齐到同一尺度才能公平比较。
>
> **补充**：这与数据预处理中的 **z-score 标准化** $\dfrac{x-\mu}{\sigma}$ 是同一个操作。BN 的新意在于把它搬到网络**内部每一层**，并且在 **mini-batch** 上做。

### 4.5 Batch Normalization 的好处（S27）

PPT 列出三条：

1. **加速 DNN 的训练**（主要目的）；
2. **改善梯度在网络中的流动**：通过**降低梯度对参数尺度或其初始值的依赖**，从而**允许使用大得多的学习率而不发散**；
3. **对模型有正则化效果**，可**减少对 Dropout 的需求**。

**引用**：Ioffe & Szegedy, *"Batch normalization: Accelerating deep network training by reducing internal covariate shift"*, ICML 2015。

> **为什么归一化就能用大学习率？** 归一化后每层输入分布被固定在均值 0、方差 1，梯度大小不再随参数缩放剧烈变化，优化地形更平滑，步子迈大一点也不容易跑飞。

### 4.6 Batch Normalization 算法（S28，训练时）

PPT 给出完整伪代码：

- 输入：mini-batch $\mathcal{B} = \{x_1, \dots, x_m\}$；待学参数 $\gamma, \beta$
- 输出：$\{y_i = \mathrm{BN}_{\gamma,\beta}(x_i)\}$

$$
\mu_{\mathcal{B}} \leftarrow \frac{1}{m}\sum_{i=1}^{m} x_i \qquad \text{// mini-batch mean（批均值）}
$$

$$
\sigma^2_{\mathcal{B}} \leftarrow \frac{1}{m}\sum_{i=1}^{m} (x_i - \mu_{\mathcal{B}})^2 \qquad \text{// mini-batch variance（批方差）}
$$

$$
\hat{x}_i \leftarrow \frac{x_i - \mu_{\mathcal{B}}}{\sqrt{\sigma^2_{\mathcal{B}} + \epsilon}} \qquad \text{// normalize（归一化）}
$$

$$
y_i \leftarrow \gamma\,\hat{x}_i + \beta \ \equiv\ \mathrm{BN}_{\gamma,\beta}(x_i) \qquad \text{// scale and shift（缩放平移）}
$$

**四个关键细节**：

| 细节 | 作用 |
| --- | --- |
| $\epsilon$（epsilon） | 防止方差为 0 时**除以零**，是一个很小的常数 |
| $\gamma$（gamma）**scale** | **缩放**参数，可学习 |
| $\beta$（beta）**shift** | **平移**参数，可学习 |
| 统计量在 **mini-batch** 上计算 | 名字中的 "Batch" 即由此而来 |

**为什么必须有 $\gamma$ 和 $\beta$？**

如果只做归一化，就强制每层输入必须是均值 0、方差 1——这可能反而是坏事（例如 sigmoid 在零附近导数最大，但某些任务需要非零输入）。因此 BN 先归一化，**再提供两个可学习参数，让网络自己决定要不要还原**。极端情况下 $\gamma = \sigma_{\mathcal{B}},\ \beta = \mu_{\mathcal{B}}$ 时完全等价于未归一化，网络因此永远有能力「撤销」BN 的副作用。

### 4.7 Batch Normalization 的反向传播（S29）

PPT 给出 6 个偏导：$\dfrac{\partial \ell}{\partial \hat{x}_i}$、$\dfrac{\partial \ell}{\partial \sigma^2_{\mathcal{B}}}$、$\dfrac{\partial \ell}{\partial \mu_{\mathcal{B}}}$、$\dfrac{\partial \ell}{\partial x_i}$、$\dfrac{\partial \ell}{\partial \gamma}$、$\dfrac{\partial \ell}{\partial \beta}$。

**要点**：这些梯度**不能拆开单独算**——因为 $x_i$ 同时影响 $\mu_{\mathcal{B}}$、$\sigma^2_{\mathcal{B}}$ 和归一化本身，三条路径都要计入（$\partial \ell/\partial x_i$ 表达式是三项相加即由此而来）。

**PPT 的态度（原话）**：*"Now, TensorFlow can automatically symbolically derive these formulas via end-to-end training."*（现在 TensorFlow 可以通过端到端训练自动符号推导这些公式。）

> **作用**：这一页的作用是让你知道「BN 的反向图比前向图复杂得多」，从而理解为什么需要自动微分（autograd）。**这 6 个公式不需要手推**，框架会自动处理。

### 4.8 推理阶段的 Batch Normalization（S30）

**问题**：训练时用 mini-batch 的均值/方差；推理时如果只来一个样本（batch size = 1），统计量怎么算？

**答案**：训练结束后，把训练过程中所有 mini-batch 的统计量**取平均存下来**：

$$
\mathbb{E}[x] \leftarrow \mathbb{E}_{\mathcal{B}}[\mu_{\mathcal{B}}]
\qquad\qquad
\mathrm{Var}[x] \leftarrow \frac{m}{m-1}\,\mathbb{E}_{\mathcal{B}}[\sigma^2_{\mathcal{B}}]
$$

推理时 BN 变成一个**固定的仿射变换**（不再依赖 batch）：

$$
y = \frac{\gamma}{\sqrt{\mathrm{Var}[x] + \epsilon}} \cdot x + \left(\beta - \frac{\gamma\,\mathbb{E}[x]}{\sqrt{\mathrm{Var}[x] + \epsilon}}\right)
$$

该式是把 $\hat{x} = \dfrac{x - \mathbb{E}[x]}{\sqrt{\mathrm{Var}[x] + \epsilon}}$ 与 $y = \gamma\hat{x} + \beta$ 合并化简的结果，它是关于 $x$ 的**仿射函数**。

**PPT 的完整算法流程**（S30）：

```
1   N_tr ← N                                    // 训练用 BN 网络
2   for k = 1 ... K do
3       加入变换 y(k) = BN(x(k)) 到 N_tr
4       修改 N_tr 中每一层，使其接收 y(k) 而非 x(k)
5   end for
6   训练 N_tr，优化参数 Θ ∪ {γ(k), β(k)}
7   N_inf ← N_tr                                // 冻结参数的推理网络
8   for k = 1 ... K do
10      处理多个训练 mini-batch，取平均：
            E[x]   ← E_B[μ_B]
            Var[x] ← (m/(m−1))·E_B[σ²_B]
11      在 N_inf 中把 y = BN(x) 替换为上面的仿射式
12  end for
```

> **作用**：这一页解释了「训练」与「推理」两个阶段 BN 行为不同的原因——训练时需要实时统计量，推理时必须用累积统计量。这是 PyTorch 中 `model.train()` / `model.eval()` 必须切换的根本原因。

### 本节收束

| 技术 | 针对问题 | 训练时 | 测试/推理时 |
| --- | --- | --- | --- |
| **Dropout** | 过拟合 | 随机丢弃，以概率 $p$ 保留 | 全保留，权重乘 $p$（或训练时已除 $p$） |
| **Batch Norm** | 训练慢 / 学习率不敢大 | 用 batch 统计量归一化 + $\gamma, \beta$ | 用累积统计量，变成固定仿射变换 |

**BN 公式（训练）**：

$$
\hat{x} = \frac{x - \mu_{\mathcal{B}}}{\sqrt{\sigma^2_{\mathcal{B}} + \epsilon}}
\qquad\qquad
y = \gamma\,\hat{x} + \beta
$$

---

## 五、Convolutional Neural Network（CNN，S31–S34）

### 5.1 CNN 的整体结构（S32）

**问题背景**：图像是高维数据。若用全连接网络，参数量巨大，且图像平移后网络无法识别。

**CNN 的两个核心设计**：

1. **卷积（convolution）**：局部连接 + 权值共享，显著减少参数；
2. **池化（pooling / subsampling）**：降采样，保留主要信息。

**PPT 图的流水线**：

```
Input → Convolutions（卷积）→ Subsampling（下采样/池化）→ Convolutions → Subsampling → Fully connected → Output
        提取局部特征           降维                          提取高层特征        降维          分类
```

图中还标注了 **Feature maps（特征图）** 和 **f.maps**——即每一层卷积的输出。

### 5.2 Max Pooling 算例（S32）

PPT 给出 **2×2 滤波器、stride = 2** 的 max pooling 例子：

```
输入（4×4）              2×2 窗口，stride=2      输出（2×2）
1  0 | 2  3                                    6  8
4  6 | 6  8      ──→  每个 2×2 块取最大值 ──→   3  4
─────┼─────
3  1 | 1  0
1  2 | 2  4
```

验算：左上块 $\{1,0,4,6\} \to 6$；右上块 $\{2,3,6,8\} \to 8$；左下 $\{3,1,1,2\} \to 3$；右下 $\{1,0,2,4\} \to 4$。

> **为什么用 max 而不是 average？** max 表示「这个区域里有没有出现该特征」——只要出现就保留，位置略微偏移也无妨。这正是**平移不变性**的来源。

### 5.3 特征可视化（S33）

📷 对应 PPT 第 33 页，来源标注为 *[From Yann LeCun slides]*，数据来自 *[Zeiler & Fergus 2013]*，在 ImageNet 上训练。

**结构**：

```
Low-Level Feature → Mid-Level Feature → High-Level Feature → Trainable Classifier
（低层特征）          （中层特征）          （高层特征）          （可训练分类器）
```

**三组卷积核可视化（5×5 方格）**：

| 层级 | 学到的内容 |
| --- | --- |
| **Low-Level** | 边缘、条纹、颜色块 |
| **Mid-Level** | 纹理、简单图案 |
| **High-Level** | 物体部件（车轮、车窗等） |

**结论**：网络**自己**从原始像素中学出了「边缘 → 纹理 → 部件 → 物体」的层次化表示。这些特征以前需要人类专家手工设计，现在网络端到端自己学会。

> **作用**：这一页正面回答了 S3「Why Deep Learning?」——不用手工设计特征，**让数据自己说话**。

### 5.4 经典 CNN 网络（S34）

PPT 列举五个：

| 网络 | 特点（按 PPT 顺序） |
| --- | --- |
| **AlexNet** | 早期代表性 CNN |
| **VGGNet** | 结构规整的深度网络 |
| **Inception** | 多尺度并行卷积结构 |
| **ResNet** | 引入残差结构 |
| **DenseNet** | 密集连接结构 |

**参考链接**（PPT 提供）：`https://towardsdatascience.com/architecture-comparison-of-alexnet-vggnet-resnet-inception-densenet-beb8b116866d`

> **作用**：这一页是「CNN 家族的索引」，只需记住名字与顺序。其中 ResNet 的**残差连接**思想在 S49 的 Transformer 中会再次出现，是本篇一条贯穿的线索。

### 本节收束

- CNN = 卷积（局部连接 + 权值共享）+ 池化（降采样）
- 好处：参数少、具有平移不变性
- 层次：边缘 → 纹理 → 部件 → 物体（网络自己学出来）

---

## 六、RNN / LSTM / Seq2seq / E2E（S35–S43）

### 6.1 Recurrent Neural Network（RNN，S36）

**问题背景**：图像有 CNN，但文本、语音、视频、天气这类**有时间顺序、有前后依赖**的数据怎么办？把整句话拍平输入会丢失词序信息。

**定义与用途**：

- RNN 用于处理 **time series data（时间序列数据）**，如 text（文本）、speech（语音）、video（视频）、weather data（天气数据）；
- RNN **has memory（有记忆）**，因此能处理具有 **short/long range dependence（短程/长程依赖）** 的 **stochastic process（随机过程）**。

**公式**：

$$
h_t = \theta\,\phi(h_{t-1}) + \theta_x\,x_t
\qquad\text{← 隐藏状态：上一步记忆 + 当前输入}
$$

$$
y_t = \theta_y\,\phi(h_t)
\qquad\text{← 输出：由当前隐藏状态决定}
$$

**逐符号剖析**：

| 符号 | 含义 |
| --- | --- |
| $x_t$ | 时刻 $t$ 的输入 |
| $h_t$ | 时刻 $t$ 的隐藏状态（记忆），是向量 |
| $h_{t-1}$ | 上一时刻的隐藏状态 |
| $\theta$ | 隐藏状态的权重（**在所有时间步复用**） |
| $\theta_x$ | 输入权重 |
| $\theta_y$ | 输出权重 |
| $\phi$ | 激活函数 |

**关键点**：$h_t$ 依赖 $h_{t-1}$，$h_{t-1}$ 又依赖 $h_{t-2}$……一直往回串。这就是「循环」——**同一组权重 $\theta$ 在所有时间步复用**（与 CNN 的权值共享异曲同工）。

> **类比**：读小说时，理解第 100 页靠的是前 99 页积累的记忆。$h_t$ 就是那个不断被更新的「剧情摘要」。

### 6.2 RNN 的梯度问题（S37）

**标题即核心结论**：`Vanishing/Exploding Gradient Both Temporally and Spatially`（梯度消失/爆炸在时间与空间两个维度上同时存在）。

| 维度 | 含义 |
| --- | --- |
| **spatially（空间）** | 沿**层数**方向的梯度消失（同 S14 的 MLP 问题） |
| **temporally（时间）** | 沿**时间步**方向，梯度穿越多步后衰减/爆炸 |

**PPT 列出的两个后果**：

1. 多层 RNN 的**低层训练不足**（lower layers undertrained）；
2. **先前输入的信息无法被正确传递**（information from previous input are not properly carried），即 chained gradients 断链。

**最关键的结论**：`cannot handle long range dependency`（**无法处理长程依赖**）。

**左图**：时间 1 到 7 的隐藏层，颜色从黑（梯度大）到白（梯度小），显示越早的时间步梯度越弱。

### 6.3 为什么？——数学分析（S38）

**PPT 原话**：`We cannot relate inputs from the distant past to the target output.`（无法把遥远过去的输入与目标输出关联起来。）

推导过程：

$$
\frac{\partial E_t}{\partial \theta} = \sum_{k=1}^{t}
\frac{\partial E_t}{\partial y_t}\cdot
\frac{\partial y_t}{\partial h_t}\cdot
\frac{\partial h_t}{\partial h_k}\cdot
\frac{\partial h_k}{\partial \theta}
$$

**关键在中间项** $\partial h_t/\partial h_k$**（从第 $k$ 步传到第 $t$ 步），它展开为连乘积：

$$
\frac{\partial h_t}{\partial h_k} = \prod_{i=k+1}^{t} \frac{\partial h_i}{\partial h_{i-1}}
= \prod_{i=k+1}^{t} \theta^{\!\top}\,\mathrm{diag}\!\left[\phi'(h_{i-1})\right]
$$

**取范数上界**：

$$
\left\|\frac{\partial h_i}{\partial h_{i-1}}\right\| \le
\left\|\theta^{\!\top}\right\|\cdot
\left\|\mathrm{diag}\!\left[\phi'(h_{i-1})\right]\right\| \le
\gamma_\theta\,\gamma_\phi
$$

$$
\text{于是：}\qquad
\left\|\frac{\partial h_t}{\partial h_k}\right\| \le
\left(\gamma_\theta\,\gamma_\phi\right)^{t-k}
$$

**结论**：这是一个**指数**，底数为 $\gamma_\theta\gamma_\phi$，指数为时间间隔 $t-k$：

- 若 $\gamma_\theta\gamma_\phi < 1$ → **指数衰减**（梯度消失），时间间隔越大越严重；
- 若 $\gamma_\theta\gamma_\phi > 1$ → **指数增长**（梯度爆炸）。

> **为什么说「temporally AND spatially」**：连乘的项数 $t-k$ 可以很大（时间跨度），而每一步都要再乘一遍权重矩阵（空间深度）。两个方向都在乘小于 1 的数，形成双重衰减。

### 6.4 Long Short Term Memory（LSTM，S39）

**核心思想（PPT 原话）**：

- `Error signals trapped within a memory cell cannot change.`（被关进记忆单元内的误差信号不会改变）；
- `Gates have to learn which error to trap and which ones to forget.`（门必须学会该留住哪些误差、该忘掉哪些）。

**公式**：

$$
\begin{aligned}
i_t &= \mathrm{Sigm}\!\left(\theta_{xi}\,x_t + \theta_{hi}\,h_{t-1} + b_i\right) &&\text{← Input Gate 输入门}\\[4pt]
f_t &= \mathrm{Sigm}\!\left(\theta_{xf}\,x_t + \theta_{hf}\,h_{t-1} + b_f\right) &&\text{← Forget Gate 遗忘门}\\[4pt]
o_t &= \mathrm{Sigm}\!\left(\theta_{xo}\,x_t + \theta_{ho}\,h_{t-1} + b_o\right) &&\text{← Output Gate 输出门}\\[4pt]
g_t &= \mathrm{Tanh}\!\left(\theta_{xg}\,x_t + \theta_{hg}\,h_{t-1} + b_g\right) &&\text{← 候选记忆（新内容）}\\[8pt]
c_t &= f_t \odot c_{t-1} + i_t \odot g_t &&\text{← Cell 更新：擦旧 + 写新}\\[4pt]
h_t &= o_t \odot \mathrm{Tanh}(c_t) &&\text{← 输出：从 cell 读出}
\end{aligned}
$$

**逐符号剖析**：

| 符号 | 含义 |
| --- | --- |
| $\odot$ | **element-wise product（逐元素相乘，Hadamard 积）** |
| $\mathrm{Sigm}$ | sigmoid，把值压到 $(0,1)$，**用作「门」** |
| $\mathrm{Tanh}$ | 把值压到 $(-1,1)$，**用作「内容」** |
| $c_t$ | **memory cell（记忆单元）**的状态 |
| $i_t, f_t, o_t$ | 输入门、遗忘门、输出门 |
| $g_t$ | 候选的新记忆内容 |

**为什么 LSTM 能缓解梯度消失？关键在 cell 更新式：**

$$
c_t = f_t \odot c_{t-1} + i_t \odot g_t
$$

看 $c_t$ 对 $c_{t-1}$ 的梯度：$\dfrac{\partial c_t}{\partial c_{t-1}} = f_t$。

而 $f_t$ 是 sigmoid 输出，网络**可以学会让它接近 1**（即「记住」）。此时梯度几乎原封不动地传回去，**不再指数衰减**。这正是 PPT 所说「误差信号被关进记忆单元后不会改变」的含义。

> **类比**：$c_t$ 是一本笔记本——
> - **遗忘门 $f$** 决定擦掉哪几行（$f_t \odot c_{t-1}$）；
> - **输入门 $i$** 决定写不写新笔记（$i_t \odot g_t$）；
> - **输出门 $o$** 决定要不要念出来（$o_t \odot \tanh(c_t)$）。
>
> $h_t$ 是「念出来的内容」，$c_t$ 是「笔记本本身」，两者分离，因此记忆能长期保存。

### 6.5 Sequence-to-sequence（Seq2seq，S40）

**定义（PPT 原话）**：Seq2seq 是一个**通用的 encoder-decoder（编码器-解码器）框架**，把**一个序列转换成另一个序列**（sequence transformation）。它由**两个级联的 RNN** 实现。

**图例（英译德）**：

```
Encoder（编码器）：把输入序列读一遍，压缩成一个向量 S
    "He loved to eat ."  → [Embed 词嵌入] → [Encoder RNN] → S

Decoder（解码器）：从 S 出发，一步步生成输出序列
    S → [Decoder RNN] → [Softmax] → "Er liebte zu essen ."
```

**图中细节**：Decoder 的输入为 `NULL, Er, liebte, zu, essen`——即把上一步的正确答案作为当前输入（**补充**：这种训练方式称为 teacher forcing）。

> **瓶颈问题**：把整句话压成一个固定向量 $S$，句子变长时信息会丢失。这正是 Attention 被发明的直接原因（见第七部分）。

### 6.6 Seq2seq 的应用（S41）

PPT 列出四类：

```
language translation（语言翻译）
image captioning（图像描述）
conversational models（对话模型）
text summarization（文本摘要）
```

**图例为 image captioning**：CNN 把图像编码成 $v$，再送入 seq2seq 生成文字，如 *"a man riding a wave on top of a surfboard"*。

**PPT 金句**：`Image captioning translates an image language into human language.`（图像描述把「图像语言」翻译成「人类语言」。）

### 6.7 End-to-end（E2E）Training（S42–S43）

**定义（S42，PPT 原话）**：End-to-end training/learning 指把整个（可能很复杂的）学习系统**作为一个整体**应用基于梯度的学习，**而不是**分别训练每个组件再组合起来。

**前提条件**：E2E 系统被特意设计成**所有模块都可微（differentiable）**。

**S43 的例子——自动语音识别（ASR）**：

```
传统 pipeline（每个模块在不同准则下分别优化）：
  Audio（音频）→ feature extraction（特征提取）→ phoneme detection（音素检测）
              → word composition（组词）→ text transcript（文本转写）
  局限：每个模块必须在不同标准下分别优化

E2E（单一优化准则）：
  Audio（输入）→ (NN) → transcript（输出）
```

**结论**：E2E 使用**单一优化准则**，取得了**更好的性能**。

> **为什么传统 pipeline 会输？** 每个模块的局部目标与最终目标并不完全一致，中间模块的小误差会累积，且无法回头修正。

### 本节收束

- RNN：$h_t = \theta\,\phi(h_{t-1}) + \theta_x x_t$ —— 有记忆，但梯度指数衰减 → 长程依赖失效
- LSTM：$c_t = f_t \odot c_{t-1} + i_t \odot g_t$ —— 靠 cell 通道保住梯度
- Seq2seq：Encoder 压成向量 $S$ → Decoder 生成 —— 瓶颈在 $S$
- E2E：所有模块可微，用单一损失整体训练

---

## 七、Attention 与 Transformer（S44–S55）

### 7.1 Attention 机制（S45）

**问题背景**：S40 留下的瓶颈——把整句话压成一个向量 $S$ 会丢失信息。能否让解码器「回头看」整个输入序列？

**定义（PPT 原话）**：在神经网络中，attention 是一种**模仿认知注意力（cognitive attention）**的技术：**聚焦于输入数据的重要部分，并让其余部分淡出（fades out the rest）**。

**关键性质**：哪些部分更重要，**取决于上下文（context）**，并且**是用训练数据学出来的**（而非人工规则）。

**两种主要技术**：

| 技术 | 含义 |
| --- | --- |
| **dot-product attention** | 用向量之间的**点积**来确定注意力 |
| **multi-head attention** | 组合多个不同的注意力机制，指导网络或子网络的整体注意力 |

### 7.2 英法翻译例子（S46）

📷 对应 PPT 第 46 页，右侧的注意力权重矩阵是关键。

左侧是带 attention 的 seq2seq 结构图（$E$ = Encoder，$D$ = Decoder，中间经 `softmax` + `score` 产生权重 $w$，$c = H w$ 为加权后的上下文）。

**右侧：翻译 "I love you" → "je t' aime" 的注意力权重矩阵**

| | **I** | **love** | **you** |
| --- | --- | --- | --- |
| **je** | **.94** | .02 | .04 |
| **t'** | .11 | .01 | **.88** |
| **aime** | .03 | **.95** | .02 |

**读法**：每一行是一个输出的法语词，每一列是一个输入的英语词，格中是注意力权重（每行加起来 = 1）。

- 生成 `je` 时，94% 的注意力放在 `I` 上；
- 生成 `t'` 时，88% 放在 `you` 上；
- 生成 `aime` 时，95% 放在 `love` 上。

**PPT 结论**：*Viewed as a matrix, the attention weights show how the network adjusts its focus according to context.*（作为矩阵看，注意力权重展示了网络如何根据上下文调整焦点。）

> **注意**：法语中 `je` 和 `t'` 的顺序与英语相反（法语「我 你 爱」，英语「我 爱 你」），但注意力矩阵仍显示出清晰的对应关系，说明 attention 学到的是**语义对齐**而非位置对齐。

### 7.3 Transformer 是什么（S47）

**定义（PPT 原话）**：Transformer 是一种采用 attention 机制、对输入数据各部分的重要性进行**差异化加权（differentially weighing）**的深度学习模型，主要用于 **NLP（自然语言处理）** 和 **computer vision（计算机视觉）**。

**历史脉络（PPT 原话）**：

- 在 Transformer 之前，大多数 state-of-the-art 的 NLP 系统依赖 **gated RNN（门控 RNN）**，如 **LSTM** 和 **GRU（gated recurrent units，门控循环单元）**，并附加 attention 机制；
- Transformer 建立在这些 attention 技术之上，**不使用 RNN 结构**，凸显了一个事实：**仅靠 attention 机制就能达到「RNN + attention」的性能**。

> **为什么去掉 RNN 是巨大进步？** RNN 必须按时间顺序逐步计算（$h_t$ 依赖 $h_{t-1}$），无法并行。Transformer 可一次看到整个序列（并行计算），因而能在更大的数据上训练（见 7.10）。

### 7.4 Encoder-Decoder 架构（S48）

**结构**：

- 与 seq2seq 一样采用 **encoder-decoder 架构**；
- **Encoder** 由多个 encoding layer 组成，逐层迭代处理输入；
- **Decoder** 由多个 decoding layer 组成，对 encoder 的输出做同样的事；
- **每个 encoder/decoder 层都使用 attention 机制**；
- 对每个输入，attention 权衡所有其他输入的相关性，并从中提取信息生成输出；
- **每个 decoder 层多一个 attention**：先从**前面 decoder 的输出**取信息，再从 **encodings** 取信息。

### 7.5 Transformer 的组成细节（S49）

encoder 和 decoder 层除了 attention，还包含：

```
① feed-forward NN（前馈神经网络）：对 attention 输出做进一步处理
② residual connections（残差连接）
③ layer normalization（层归一化）
```

> **联系**：残差连接与 S34 的 ResNet 是同一思想；层归一化与 S28 的 Batch Norm 同属归一化家族。

### 7.6 Q、K、V 三个权重矩阵（S50）

**核心概念**：**scaled dot-product attention（缩放点积注意力）**。

**对每个 attention 单元，模型学习三个权重矩阵**：

```
W_Q = query weights（查询权重）
W_K = key weights（键权重）
W_V = value weights（值权重）
```

**对每个 token $i$**，输入词嵌入 $x_i$ 分别乘以这三个矩阵：

$$
q_i = x_i W_Q
\qquad\text{← query vector（查询向量）}
$$

$$
k_i = x_i W_K
\qquad\text{← key vector（键向量）}
$$

$$
v_i = x_i W_V
\qquad\text{← value vector（值向量）}
$$

> **三个词的来源（补充）**：可用**数据库检索**类比——$Q$（Query）是搜索词，$K$（Key）是文档的索引标签，$V$（Value）是文档内容。检索时用 Query 与每个 Key 比对匹配度，匹配度高的文档 Value 被更多地带出来。
>
> 在 Transformer 中，「我这个词想找什么」由 $q_i$ 表达，「我这个词能提供什么」由 $k_i$ 表达，实际内容在 $v_i$。三个矩阵都是**学出来的**。

### 7.7 Attention 公式（S51）

**文字描述（PPT 原话）**：从 token $i$ 到 token $j$ 的注意力权重 $a_{ij}$ = $q_i$ 与 $k_j$ 的**点积**，**除以 key 向量维度的平方根**，再通过 **softmax** 归一化。

**公式**：

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{Q K^{\!\top}}{\sqrt{d_k}}\right) V
$$

**逐项剖析**：

| 项 | 含义 |
| --- | --- |
| $Q, K, V$ | 第 $i$ 行分别为 $q_i, k_i, v_i$ 的矩阵 |
| $d_k$ | **key 向量的维度** |
| $Q K^{\top}$ | $(n \times d_k)\cdot(d_k \times n) = n \times n$，得到 **$n \times n$ 的注意力分数矩阵**，第 $(i,j)$ 元素为 $q_i \cdot k_j$ |
| $\mathrm{softmax}$ | **按行**归一化，使每行权重之和为 1 |
| $\cdot\, V$ | 用权重对 value 向量做**加权求和** |

**流程**：

```
x_i ──×W_Q──→ q_i ─┐
x_j ──×W_K──→ k_j ─┴→ q_i·k_j ─→ ÷√d_k ─→ softmax ─→ a_ij ─→ Σ_j a_ij·v_j ─→ 输出
```

**为什么要除以 $\sqrt{d_k}$？**

若 $q$ 和 $k$ 的每个分量是均值 0、方差 1 的独立随机变量，则点积 $\sum_i q_i k_i$ 的**方差正比于 $d_k$**——$d_k$ 越大，点积绝对值越大。点积过大会使 softmax 输出分布极其尖锐（某一位置 $\approx 1$，其余 $\approx 0$），进入饱和区，梯度趋近 0，训练困难。除以 $\sqrt{d_k}$ 正好把方差拉回 1，使 softmax 处于梯度良好的区间。这就是名称中 **scaled（缩放）** 的由来。

### 7.8 Multi-head Attention（S52）

**定义**：**一组 $(W_Q, W_K, W_V)$ 矩阵称为一个 attention head（注意力头）**，每个 transformer 层有**多个 head**。

**作用**：每个 head 关注与各 token 相关的 token，而多个 head 可以让模型从**不同定义的「相关性（relevance）」**来做这件事。

**PPT 的例子**：

```
有的 head 主要关注「下一个词」（next word）
有的 head 主要关注「动词 → 其直接宾语」（verbs → their direct objects）
```

**输出处理**：attention 层的输出被**拼接（concatenated）**后，送入 feed-forward 神经网络层。

> **补充**：多头不会使计算量成倍增加，因为每个 head 的维度会相应缩小（$d_k = d_{\text{model}} / h$，$h$ 为头数），总计算量与单头基本持平。

### 7.9 Encoder 与 Decoder 的组件对比（S53）

| | Encoder（编码器） | Decoder（解码器） |
| --- | --- | --- |
| ① | **self-attention mechanism（自注意力）** | **self-attention mechanism（自注意力）** |
| ② | **feed-forward neural network（前馈网络）** | **attention mechanism over the encodings（对编码器输出的注意力）** |
| ③ | — | **feed-forward neural network（前馈网络）** |
| **合计** | **2 个主要组件** | **3 个主要组件** |

**关键差异**：**Decoder 比 Encoder 多一个 attention**——即 7.4 中说的「先从前面 decoder 的输出取信息，再从 encodings 取信息」。

### 7.10 Transformer vs. RNN（S54）

**结论（PPT 原话）**：在 NLP 中，transformer 的性能优于 RNN。

**原因**：**parallelization（并行化）** 允许 transformer 在**极大的数据集**上训练。

**因果链**：

```
可并行（不像 RNN 必须按时间顺序）
   ↓
能在超大数据集上训练
   ↓
催生预训练系统：BERT 和 GPT
   ↓
预训练后的 transformer 可以针对具体任务 fine-tune（微调）
```

**两个预训练模型**：

| 模型 | 全称 | 架构 |
| --- | --- | --- |
| **BERT** | **B**idirectional **E**ncoder **R**epresentations from **T**ransformers | 基于 Encoder |
| **GPT** | **G**enerative **P**re-trained **T**ransformer | 基于 Decoder |

### 7.11 Reading Assignment（S55）

PPT 指定的两本参考书（矩阵微分方向）：

```
Magnus, Jan R., and Heinz Neudecker, "Matrix differential calculus with
    applications in statistics and econometrics", John Wiley & Sons, 2019.
Xian-Da Zhang, "Matrix Analysis and Application", Cambridge University Press, 2017.
```

### 本节收束

- Attention：$\mathrm{softmax}\!\left(\dfrac{QK^{\top}}{\sqrt{d_k}}\right)V$；其中 $Q/K/V$ 由输入乘三个可学权重矩阵得到；除以 $\sqrt{d_k}$ 是为了控制点积方差，避免 softmax 饱和
- Transformer = Encoder（2 组件）+ Decoder（3 组件）
- 组件：self-attention / cross-attention / FFN / 残差连接 / Layer Norm
- 优势：可并行 → 大数据 → 预训练（BERT / GPT）→ 微调

---

## 附录 A：核心公式速查表

- ① MLP 递归：$a^{(l)} = \sigma^{(l)}\!\left(W^{(l)} a^{(l-1)}\right)$
- ② 展开：$y = \sigma^{(L)}\!\left(W^{(L)} \sigma^{(L-1)}\!\left(\cdots \sigma^{(1)}\!\left(W^{(1)} x\right)\cdots\right)\right)$
- ③ 权重更新：$w \leftarrow w - \eta\,\dfrac{\partial C}{\partial w}$
- ④ BP 递归：$\delta^{(l-1)} = W^{(l)}(\sigma^{(l-1)})'\delta^{(l)}$
- ⑤ 权重梯度：$\nabla_{W^{(l)}} C = \delta^{(l)}\left(a^{(l-1)}\right)^{\!\top}$
- ⑥ 交叉熵：$H(P,Q) = -\sum_x P(x)\log Q(x)$
- ⑦ 分类损失：$C = -\log p_a$
- ⑧ softmax：$\sigma(z)_j = \dfrac{e^{z_j}}{\sum_i e^{z_i}}$
- ⑨ softmax 导数：$\dfrac{\partial \sigma_a}{\partial z_j} = (1-p_a)p_a\ (j=a)\ ;\ -p_j p_a\ (j \neq a)$
- ⑩ sigmoid：$\sigma(z) = \dfrac{1}{1+e^{-z}}\ ;\quad \sigma' = \sigma(1-\sigma) \le 0.25$
- ⑪ Batch Norm：$\hat{x} = \dfrac{x-\mu_{\mathcal{B}}}{\sqrt{\sigma^2_{\mathcal{B}}+\epsilon}}\ ;\quad y = \gamma\hat{x}+\beta$
- ⑫ BN 推理：$\mathbb{E}[x] \leftarrow \mathbb{E}_{\mathcal{B}}[\mu_{\mathcal{B}}]\ ;\quad \mathrm{Var}[x] \leftarrow \dfrac{m}{m-1}\mathbb{E}_{\mathcal{B}}[\sigma^2_{\mathcal{B}}]$
- ⑬ RNN：$h_t = \theta\,\phi(h_{t-1}) + \theta_x x_t\ ;\quad y_t = \theta_y\,\phi(h_t)$
- ⑭ RNN 梯度上界：$\left\|\dfrac{\partial h_t}{\partial h_k}\right\| \le (\gamma_\theta \gamma_\phi)^{t-k}$
- ⑮ LSTM：$c_t = f_t \odot c_{t-1} + i_t \odot g_t\ ;\quad h_t = o_t \odot \mathrm{Tanh}(c_t)$
- ⑯ Attention：$\mathrm{Attention}(Q,K,V) = \mathrm{softmax}\!\left(\dfrac{QK^{\top}}{\sqrt{d_k}}\right)V$
- ⑰ Q/K/V：$q_i = x_i W_Q\ ;\quad k_i = x_i W_K\ ;\quad v_i = x_i W_V$

---

## 附录 B：名词汇总表

| 英文 | 中文 | 一句话理解 |
| --- | --- | --- |
| feedforward neural network (FFNN) | 前馈神经网络 | 信息只向前流 |
| fully connected neural network (FCNN) | 全连接神经网络 | 相邻两层全部相连 |
| multi-layer perceptron (MLP) | 多层感知机 | 狭义 DNN |
| back-propagation | 反向传播 | 误差从后往前递归传递 |
| chain rule | 链式法则 | 复合函数求导 |
| Einstein notation | 爱因斯坦记号 | 重复指标自动求和 |
| loss function / criterion | 损失函数 / 准则 | 衡量预测错得多离谱 |
| cross entropy | 交叉熵 | 比较两个概率分布 |
| softmax | 归一化指数函数 | 把实数向量压成概率分布 |
| logistic function / sigmoid | 逻辑函数 / S 型函数 | 把值压到 (0,1) |
| learning rate ($\eta$) | 学习率 | 每步更新走多大 |
| local minima | 局部极小 | 陷入较差的局部最优 |
| plateau | 平台 | 梯度接近 0 的平坦区 |
| vanishing gradient | 梯度消失 | 越靠前的层梯度越小 |
| exploding gradient | 梯度爆炸 | 梯度指数增长 |
| overfitting | 过拟合 | 训练好测试差 |
| regularization | 正则化 | 防止过拟合的手段 |
| unsupervised pre-training | 无监督预训练 | 先学初始权重再微调 |
| data-dependent prior | 依赖数据的先验 | 预训练带来的先验知识 |
| Restricted Boltzmann Machine (RBM) | 受限玻尔兹曼机 | 可用于无监督预训练 |
| Deep Belief Network (DBN) | 深度信念网络 | 逐层 RBM 堆叠 |
| auto-encoder (AE) | 自编码器 | 编码再重建 |
| bottleneck layer | 瓶颈层 | 压缩后的低维表示 |
| code layer | 编码层 | 降维后的表示 |
| denoising / contractive / regularized AE | 去噪/收缩/正则化自编码器 | AE 的三种变体 |
| dropout | 随机失活 | 训练时随机丢弃神经元 |
| dilution | 稀释 | dropout 的别名，指权重稀疏化 |
| Occam's razor | 奥卡姆剃刀 | 如无必要勿增实体 |
| pure / mixed strategy | 纯策略 / 混合策略 | 博弈论：随机化优于固定 |
| batch normalization (BN) | 批归一化 | 对齐各批样本的尺度 |
| centering | 中心化 | 减均值 |
| normalization | 归一化 | 除标准差 |
| scale and shift | 缩放与平移 | BN 的 $\gamma$ 与 $\beta$ |
| internal covariate shift | 内部协变量偏移 | BN 论文提出的问题 |
| affine transformation | 仿射变换 | 线性变换 + 平移 |
| convolution | 卷积 | 小核滑窗，权值共享 |
| feature map | 特征图 | 卷积层的输出 |
| pooling / subsampling | 池化 / 下采样 | 降采样 |
| max pooling | 最大池化 | 取窗口内最大值 |
| stride | 步长 | 滑窗移动的步幅 |
| filter / kernel | 滤波器 / 卷积核 | 滑窗本身 |
| recurrent neural network (RNN) | 循环神经网络 | 有记忆，处理序列 |
| time series | 时间序列 | 有先后顺序的数据 |
| stochastic process | 随机过程 | 随时间演化的随机现象 |
| short/long range dependence | 短程/长程依赖 | 相隔多远的元素仍相关 |
| hidden state | 隐藏状态 | RNN 的记忆向量 |
| gated RNN | 门控 RNN | LSTM / GRU 这一类 |
| LSTM (long short term memory) | 长短期记忆网络 | 用门控控制记忆 |
| memory cell | 记忆单元 | LSTM 中保存记忆的通道 |
| gate | 门 | 控制信息进出的 0–1 开关 |
| GRU (gated recurrent unit) | 门控循环单元 | LSTM 的简化版 |
| Hadamard product ($\odot$) | 逐元素乘积 | 对应位置相乘 |
| sequence-to-sequence (seq2seq) | 序列到序列 | 一个序列转成另一个序列 |
| encoder-decoder | 编码器-解码器 | 先编码压缩，再解码生成 |
| teacher forcing | 教师强制 | 训练时用正确答案作下一步输入 |
| image captioning | 图像描述 | 为图像生成文字说明 |
| end-to-end (E2E) training | 端到端训练 | 所有模块整体一起训练 |
| differentiable | 可微的 | 梯度能传过去 |
| attention mechanism | 注意力机制 | 动态聚焦输入的重要部分 |
| cognitive attention | 认知注意力 | 人类注意力的类比 |
| dot-product attention | 点积注意力 | 用点积决定注意力 |
| multi-head attention | 多头注意力 | 多组注意力并行 |
| attention head | 注意力头 | 一组 $(W_Q, W_K, W_V)$ |
| query / key / value | 查询 / 键 / 值 | 检索三件套 |
| scaled dot-product attention | 缩放点积注意力 | 除以 $\sqrt{d_k}$ 的点积注意力 |
| self-attention | 自注意力 | Q、K、V 来自同一序列 |
| transformer | 变换器 | 只用 attention 的序列模型 |
| feed-forward network (FFN) | 前馈网络 | Transformer 层内的 MLP |
| residual connection | 残差连接 | $y = F(x) + x$ |
| layer normalization | 层归一化 | 沿特征维度归一化 |
| parallelization | 并行化 | 同时计算而非按顺序 |
| BERT | 双向编码器表示 | 基于 Encoder 的预训练模型 |
| GPT | 生成式预训练 Transformer | 基于 Decoder 的预训练模型 |
| fine-tune | 微调 | 预训练后适配具体任务 |
| state-of-the-art (SOTA) | 最先进水平 | 当前最佳表现 |

---

## 附录 C：知识主线图

```
                              ┌─ 过拟合 ──→ Dropout（随机丢弃 ≈ 集成 / 混合策略）
MLP (S5–S6) ──→ 三大困境 ─────┼─ 训练慢 ──→ Batch Norm（归一化 + γ, β）
                              └─ 梯度消失 ─┬─ 早期：无监督预训练（RBM/DBN, AE）
                                          └─ 后续：残差连接 / ReLU / Layer Norm
    │
    ├─ 图像数据 ──→ CNN（卷积 + 池化）──→ 层次化特征（边缘→纹理→部件→物体）
    │
    └─ 序列数据 ──→ RNN（有记忆）
                      │
                      └─ 梯度指数衰减 (γ_θγ_φ)^(t−k)
                            │
                            └─ LSTM（门控 + cell 通道）
                                  │
                                  └─ Seq2seq（Encoder-Decoder）──→ 瓶颈：固定向量 S
                                        │
                                        └─ Attention（动态聚焦，解除瓶颈）
                                              │
                                              └─ Transformer（只用 attention，去掉 RNN）
                                                    │
                                                    └─ 可并行 → 大数据 → BERT / GPT（预训练 + 微调）
```

---

## 附：PPT 页码 ↔ 本笔记章节对照

| 页码 | 本笔记章节 |
| --- | --- |
| S1–S2 | 全篇结构总览 |
| S3–S6 | 一、为什么需要深度学习 + DNN 的结构 |
| S7–S12 | 二、反向传播算法 |
| S13–S19 | 三、MLP 的困境与早期深度学习 |
| S20–S30 | 四、Dropout 与 Batch Normalization |
| S31–S34 | 五、CNN |
| S35–S43 | 六、RNN / LSTM / Seq2seq / E2E |
| S44–S55 | 七、Attention 与 Transformer |
