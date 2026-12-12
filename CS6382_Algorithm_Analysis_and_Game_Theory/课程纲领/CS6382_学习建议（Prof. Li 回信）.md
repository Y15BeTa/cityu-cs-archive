# CS6382 学习建议（据 Prof. Minming LI 回信）

> **来源**：Prof. Minming LI（CS6382 授课老师）2026-10-13 09:12 的邮件回复
> **背景**：2026-10-12 22:55 你去信请教「如何为 CS6382 做准备」（自述竞赛背景 + 想学好这门课）
> **整理**：2026-10-13

---

## 一、老师原话（英文原文）

> Dear XXXX,
>
> Thank you for reaching out to me!
>
> I believe **Tim Roughgarden** might have online lectures on **algorithmic game theory**.
>
> **Data Structures and Discrete mathematics** are basic courses so no worry about missing the teaching materials. You may want to take a look at **"Concrete Mathematics"** to see some proofs on fundamental concepts as well.
>
> **Proof based thing is training logical thinking.** You can read that book written by Edith to see some of the details we didn't cover in the lecture.

---

## 二、逐条解读 + 具体资源

### 建议 1｜看 Tim Roughgarden 的算法博弈论网课

**为什么**：Roughgarden 是算法博弈论（Algorithmic Game Theory）这个方向的奠基人之一，他 Stanford 的课基本就是这门课的"上游"。

**具体资源**（都已核对）：

| 资源 | 链接 / 说明 |
|---|---|
| YouTube 频道 | **Tim Roughgarden Lectures** — <https://www.youtube.com/@timroughgardenlectures1861/playlists> |
| 对应播放列表 | 该频道下 **"Algorithmic Game Theory (Stanford CS364A, Fall 2013)"** |
| 讲义 PDF（免费） | <https://timroughgarden.org/f13/f13.pdf> |
| 他的书 | *Twenty Lectures on Algorithmic Game Theory*（就是 CS364A 的教材） |

**怎么用**：CS364A 的**前半段**（机制设计之前的博弈基础、势博弈、无政府代价 PoA）和你课上"Game Theory Basics / Cooperative Games"最贴。

---

### 建议 2｜数据结构 / 离散数学是基础课，不用焦虑

**老师的意思**：这两门是基本课，**缺了也不用怕**——教学材料随时能补，不构成障碍。

**行动**：不用专门去补整门课；遇到课上用到的具体概念（如组合计数、递推、图论基础）再去查即可。

---

### 建议 3｜读《Concrete Mathematics》（具体数学）练证明

**书名**：*Concrete Mathematics: A Foundation for Computer Science*（Graham, Knuth, Patashnik，第 2 版）
**中文版**：《具体数学：计算机科学基础》

**为什么**：这本书有大量**基础的证明**（母函数、递推、求和、二项式系数、渐进），正好覆盖课上"没讲但要用"的细节。

**怎么读**（结合你的情况）：不要通读。挑与课程相关的章节：
- 第 1 章 递归问题（递推）
- 第 2 章 求和（`Σ` 的运算）
- 第 5 章 二项式系数
- 第 7 章 生成函数
- 第 9 章 渐近（`O` 记号）

> ✅ **已查明（2026-10-13 核对课件原文）**：老师说的就是 **Edith Elkind** 参与合著的那本 ——
> **《Computational Aspects of Cooperative Game Theory》**（Chalkiadakis, **Elkind**, Wooldridge，Morgan & Claypool，2011）。
>
> **依据**：本课课件 `6-7 Cooperative Games (new).pptx` 首页原文即写着 ——
> *"adapted from **Edith Elkind**'s slides. **Main Reference**: 《Computational Aspects of Cooperative Game Theory》, Chalkiadakis, Elkind, Wooldridge, 2011. **Available online**."*
> 而老师原话是"看 **我们课上没讲到**的那些细节"，正对应 **Cooperative Games** 这一讲的补充阅读。
>
> **怎么用**：只当**字典**查 Cooperative Games（core / Shapley / GS）相关章节，**不必通读**。

---

### 建议 4｜"证明是在训练逻辑思维"（心态层面，最重要）

> *Proof based thing is training logical thinking.*

**老师亲口承认**：这门课的证明**不是让你"记住答案"，而是在训练逻辑思维**。

**对你的意义**：
- 你之前说"看得懂但写不出来"——**这正是这门课要练的东西**，不是你的缺陷；
- 目标从"看懂"改成"**能复现**"：读 → **合上书默写** → 改参数 → 换新题。

---

## 三、给你的行动清单（可直接打勾）

- [ ] 订阅 / 打开 Roughgarden 的 CS364A 播放列表，先看**前 3 讲**（博弈基础）
- [ ] 下载 CS364A 讲义 PDF，**只看课上讲过的那几讲**
- [ ] 买 / 借《具体数学》，读第 1、2 章（递推 + 求和）
- [ ] 把课上 PPT 里的每个定理做成「**证明骨架卡**」（3–5 行）
- [ ] 用"**三遍法**"练：读懂 → 合上书默写 → 只补卡住的地方
- [ ] 回信时确认书名：「是 Chalkiadakis–Elkind–Wooldridge 的 *Computational Aspects of Cooperative Game Theory* 吗？」

---

## 四、与你已经做的功课的关系

| 已经有的 | 在这里怎么用 |
|---|---|
| `CS6382/CS6382_Assignment1_参考解答.md` | 每个证明抽出**骨架**（3–5 行）背下来 |
| 之前的「证明骨架 / 三遍法 / 改参数练习」 | 就是应对"证明题"的正确练法 |
| 期末**半开卷 + 一张小抄** | 小抄放：连接词 + 句型模板 + 三种题型骨架 + 关键不等式 |

---

## 五、参考链接速查

```
Roughgarden YouTube 频道
  https://www.youtube.com/@timroughgardenlectures1861/playlists
  → 播放列表：Algorithmic Game Theory (Stanford CS364A, Fall 2013)

CS364A 讲义 PDF
  https://timroughgarden.org/f13/f13.pdf

Concrete Mathematics（Graham / Knuth / Patashnik）
  中文版《具体数学：计算机科学基础》

Elkind 等《Computational Aspects of Cooperative Game Theory》（2011）
  ← CS6382「Cooperative Games」一讲的官方主参考书（PPT 标注 Available online，当字典查）
```

---

*整理自 Prof. Minming LI 邮件（2026-10-13）*
