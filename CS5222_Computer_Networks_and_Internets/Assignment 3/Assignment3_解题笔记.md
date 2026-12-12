# CS5222 Assignment 3 · 解题笔记（中文，不提交）

> 用途：给自己看的思路、易错点和批改对照。提交件是 `CS5222_Assignment3.pdf`。

## 题目结构

| 位置 | 题 | 小问 |
| --- | --- | --- |
| Chapter 6 | P15（Figure 5.33 改成 S1 交换机 + R1 路由器） | a, b, c |
| Chapter 6 | P18（10 Mbps、τ=325 bit times 的 CSMA/CD） | 单问 |
| Chapter 6 | P31（开机到下载网页的全部协议步骤） | 单问 |
| Chapter 7 | P8（A–B–C–D 四节点的无线链） | a, b, c, d(i–iii), e(i–iii) |

## P15 的关键：S1 是交换机，不是路由器

题目把 1、2 子网之间的路由器换成交换机 S1。交换机不隔离广播域，所以**原来的 1、2 子网合并成一个 LAN（一个 IP 前缀）**，A/B/C/D 互相同网段；R1 是唯一路由器，连接"合并后的 LAN"和子网 3（E、F）。

| 小问 | 结论 | 理由一句话 |
| --- | --- | --- |
| a | 不找 R1 | E 与 F 同属子网 3，前缀相同 → 直接 ARP F 的 MAC 发帧；R1 根本收不到这一帧 |
| b | 不为 B 做 ARP | B 在另一个网段，ARP 广播出不了子网；E 需要的是**默认网关（R1 在子网 3 的接口）**的 MAC，IP 目的地址仍是 B |
| c | 广播→按 MAC 转发 | S1 对广播泛洪并学到 A 的位置；R1 收到但**不转发到子网 3**（路由器不转发链路层广播）；B 不需要再 ARP A（A 的 MAC 就在请求里）；回包是单播，Sw1 直接按学到的表项发给 A，S1 看不到回包 |

易错点：有人会答"E 会 ARP B，因为缓存里没有"——题目里的"缓存没有"是干扰项，跨网段根本不该 ARP 目的主机。

## P18 的关键：最坏情况的时间线

- 最短帧 512+64 = 576 bit times（512 位帧 + 64 位前导/头部）
- A 在 t=0 开始，t=576 发完
- B 最晚能在 t=324 开始（t=325 才听到 A 的载波，所以 324 是最后一刻）
- B 的首位回到 A：324+325 = 649 > 576 → **A 发完了还没检测到冲突**，误以为成功

判据：t_B + 325 < 576 → t_B < 251 才能检测到；B 可以晚到 324 才发，所以 [251, 324] 这段区间检测不到。本质是 2τ=650 > 576，违反了"帧时 ≥ 2τ"的规则。

## P31 的关键：谁提供什么

| 需要的信息 | 来源 |
| --- | --- |
| 自己的 IP、掩码 | DHCP |
| 网关 IP | DHCP（router 选项） |
| **网关 MAC** | ARP |
| DNS 服务器 IP | DHCP |
| 网页服务器 IP | DNS |
| 网页服务器 MAC | 客户端永远不需要（跨网段，帧的目的 MAC 一直是网关） |

顺序：DHCP DISCOVER → OFFER → REQUEST → ACK → ARP 网关 → DNS 查 A 记录 → TCP 三次握手 → HTTP GET/响应 →（可选）FIN 拆连接。

## P8 的关键：先建模，再排时隙

题目模型：单频、时隙化；一个节点每时隙只能"发/收/静默"三选一；两个发送同时到达同一接收者即冲突。所有速率用"消息/时隙"表示。

| 小问 | 答案 | 时隙安排 / 理由 |
| --- | --- | --- |
| a | 1/2 | C→B（1 格）、B→A（1 格）；B 不能同时收和发，转发占用额外一格 |
| b | 2 | A→B 与 D→C 同时：A 的覆盖只有 B，D 的只有 C，接收者不重叠 |
| c | 1 | A 与 C 同时发会在 B 处冲突，只能轮流 |
| d(i) | 1 | 有线全双工，B 可以边收 C 的下一帧边向 A 发上一帧（流水线） |
| d(ii)/(iii) | 2 | 两条流各占不同链路，互不干扰 |
| e(i) | 1/4 | B 每消息要独占 4 格：收数据、转数据、收 ACK、转 ACK |
| e(ii) | 2/3 | 第 1 格两条数据并行；两个 ACK 不能同格（B、C 互相在覆盖范围内） |
| e(iii) | 2/3 | 两条数据不能同格（B 处冲突）；但一条的 ACK 可与另一条的数据同格 |

关于 e(ii) 的 2/3：如果只用"接收端冲突"的判据，B→A 与 C→D 两个 ACK 其实没有共同接收者、可以同格（那就变成 2/2）。但本题（以及教材题解）用的是半双工约定——处于他人发送范围内的节点不能同时发送。正文里我按这个约定答 2/3，并加了一句说明。

## 与参考材料的对照

- **P15 / P18 / P31**：与课程往年材料 `Assignment 3/往年材料/CS5222 Assignment 3 Solution.pdf` 的答案一致（那份只含 Chapter 6）。
- **P8**：与 Kurose & Ross 第 7 版官方题解（`教材与配套解答/...配套答案英文版`，Chapter 7 Problem 8）一致：a) 1/2、b) 2、c) 1、d) 1/2/2、e) 1/4、2/3、2/3。

## 文件与重新生成

| 文件 | 说明 |
| --- | --- |
| `CS5222_Assignment3.md` | 答案源文件（改文字只改这里） |
| `build_html.py` | md → html（自带 md 转换器，无第三方依赖，用 .venv-report 的 python） |
| `print_pdf.mjs` | html → pdf（Chrome DevTools 协议，关掉页眉页脚） |
| `fig_ch6_topology.svg` | 图 1：改版后的 P15 拓扑 |
| `fig_ch7_wireless.svg` | 图 2：P8 的四个节点与覆盖范围 |
| `CS5222_Assignment3.html` / `.pdf` | 中间产物 / 提交件 |

```bash
cd ~/Documents/deepseek-harness/default-workspace/cs5222_a3
/Users/user/Documents/deepseek-harness/default-workspace/.venv-report/bin/python build_html.py
node print_pdf.mjs "$PWD/CS5222_Assignment3.html" "$PWD/CS5222_Assignment3.pdf"
```

## 提交提醒

- Canvas 截止 **2026-12-02 23:59 HKT**，逾期不收。
- 交 PDF；首页已写姓名 YU XXXX / 学号 XXXX。
