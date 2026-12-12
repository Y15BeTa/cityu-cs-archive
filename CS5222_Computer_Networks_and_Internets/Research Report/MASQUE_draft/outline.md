# MASQUE 选题原型（结构 + 样段 + 图）

日期：2026-11-16｜状态：原型，未替换现有提交稿

## 题目候选

- **A**（推荐）：*When a VPN Breaks HTTP/3: UDP Blocking, Tunnels, and Proxying UDP in HTTP*
- B：*The VPN That Removed HTTP/3: UDP Blocking and the Case for MASQUE*

钩子句（全文最该被记住的一句）：
> Turning on my VPN did not make the web slower; it removed a transport protocol.

## 全文结构（4 页 + 参考页）

| 节 | 内容 | 页预算 | 关键句 |
|---|---|---|---|
| 1 | The observation | 0.5 | 四轮对照：QUIC 关 / QUIC 开 / QUIC 开 + VPN 开；同一页面，只有网络路径变了 |
| 2 | Why QUIC dies behind a TCP-only tunnel | 0.6 | QUIC 只走 UDP；隧道只承载 TCP 或代理只懂 HTTP CONNECT，UDP/443 就过不去；浏览器回落 TCP+TLS |
| 3 | The workaround: MASQUE | 0.9 | 客户端请代理替它开 UDP 流；CONNECT-UDP（RFC 9298）+ HTTP Datagram（RFC 9297）+ QUIC DATAGRAM（RFC 9221） |
| 4 | What the relay costs | 0.6 | 两套拥塞控制串联、MTU 与分片、代理解析得到对端地址、QUIC 被挡时中继自己回退 h2 |
| 5 | What my measurement shows（含 Table 1） | 0.6 | 三条件矩阵 + 边界：没有注入丢包、没有测吞吐 |
| 6 | Assessment | 0.3 | 封 QUIC 是否合理；MASQUE 会不会成为默认 |

图：Figure 1（三条路径）+ Figure 2（封装剖面），已出草图。
表：三条件对照表（协议分布 × 配置）。

## 样段（§1，约 115 词）

> On 16 November 2026 I repeated the same page load four times with the cache disabled and the Service Worker bypassed. With Chrome's QUIC setting disabled, every font response was h2. With it enabled, the same files were h3. With QUIC still enabled but a commercial VPN client running, they were h2 again — including requests that had been h3 minutes earlier. Nothing about the page had changed except the client's network path. That is where this report starts: a VPN does not make HTTP/3 slower, it can make HTTP/3 unavailable, and the browser falls back to TCP without saying so.

## §2 关键句

> QUIC runs over UDP and nothing else. A tunnel that carries IP can carry UDP; a tunnel that carries only TCP cannot, and neither can a proxy that understands only the HTTP CONNECT method. When UDP/443 is refused, the browser does not wait: after a failed handshake it falls back to TCP plus TLS, which the Protocol column reports as h2.

## §3 关键句

> MASQUE reverses the direction of the problem. Instead of asking the network to carry UDP, the client asks an HTTP proxy to open the UDP flow on its behalf. RFC 9298 defines CONNECT-UDP: a request whose target is the UDP endpoint, followed by HTTP Datagrams carrying the payload. Because the tunnel itself runs over HTTP/3, the outer connection is a QUIC connection, and the payload is only a datagram inside it.

## §4 代价（四条）

1. 两套拥塞控制串联：隧道的、内层的；内层把隧道拥塞当成自身丢包
2. MTU 与分片：外层头 + 内层包，容易触发分片或丢包
3. 代理可见性：中继知道对端地址
4. 递归回退：Apple 的 MASQUE 中继在 QUIC 被网络阻挡时回退到 HTTP/2（WWDC23），也就是说"修 QUIC 的方案自己也会退回 QUIC 之前的状态"

## 引用

- RFC 9298 (CONNECT-UDP), RFC 9297 (HTTP Datagrams), RFC 9221 (QUIC DATAGRAM)
- RFC 9308 §2 (UDP blocking), RFC 9000 §2, RFC 9114 §1
- Apple WWDC23 "Prepare, set up, and relay"（MASQUE 是 iCloud Private Relay 的基础；QUIC 被挡则回退 HTTP/2）
- 自己的三条件测量（附录截图已有）

## 与第 1–7 章的连接

- Ch.3：UDP、可靠传输、拥塞控制（内层/外层两套）
- Ch.4：隧道与封装、MTU
- Ch.1：时延与吞吐的区分（VPN 不改变带宽，改变可用性）
- Ch.7：可提一句移动网络切换时 UDP 策略变化（可选）

## 风险与对策

| 风险 | 对策 |
|---|---|
| 封装讲不清 → 全文读不懂 | Figure 2 必须占 1/5 页，配 3 句解释 |
| 4 页装不下 6 节 | §2 与 §3 合并为"为什么坏、怎么修" |
| 变成安全/隐私话题（Ch.8 被排除） | 只讲隧道与传输，不讲加密与匿名性 |
| 你自己的 VPN 细节说不清 | 只写"a commercial VPN client"，不点名 |

## 与现稿的取舍

- 保留：三条件测量、附录截图、VPN 排查故事
- 放弃：Service Worker 那段、QPACK、包级阻塞、连接迁移
- 重写：Reflection 全部
