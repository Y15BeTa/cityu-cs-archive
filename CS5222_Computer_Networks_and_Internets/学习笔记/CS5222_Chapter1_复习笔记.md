# CS5222 Chapter 1 —— Introduction 复习笔记

> 根据课程 PPT `cs5222_cha1_2026_student.pptx` 整理。
> 目标：掌握计算机网络第一章的整体框架、核心术语、常用公式和易混概念。

---

## 1. Internet 的基本组成

### 1.1 Host / End System

- **Host（主机）= End System（端系统）**
- 例如：电脑、手机、服务器。
- 网络应用主要运行在端系统上。

### 1.2 Communication Link

通信链路，用来传输数据，例如：

- fiber：光纤
- copper：铜线
- radio：无线
- satellite：卫星

### 1.3 Packet

- **Packet = 数据包 / 分组**
- 网络通常把较大的应用数据拆成较小的数据包进行传输。

### 1.4 Router / Switch

- **Router：路由器**，帮助数据包在不同网络之间转发。
- **Switch：交换机**，常用于局部网络中的设备连接和转发。

### 1.5 Access Network

**接入网络**：把 end system 接入 Internet 的网络。

常见：

- Residential access network：家庭接入网络
- Institutional access network：学校 / 公司网络
- Mobile access network：移动网络

---

## 2. Protocol（协议）

**Protocol = 通信双方必须遵守的一套规则。**

协议规定：

1. 消息的格式
2. 消息发送和接收的顺序
3. 发送 / 收到消息后采取什么动作

例如：

- HTTP
- TCP
- IP

可以把它理解成人类交流中的规则：

> 打招呼 → 回应 → 提问 → 回答

---

## 3. 家庭网络常见术语

| 英文          | 中文        | 含义                              |
| ------------- | ----------- | --------------------------------- |
| Modem         | 调制解调器  | 将数据转换成适合接入线路传输的信号 |
| Router        | 路由器      | 转发数据、连接家庭设备与外部网络    |
| Ethernet      | 以太网      | 常见有线局域网技术                |
| Wi-Fi         | 无线局域网  | 无线连接网络                      |
| Firewall      | 防火墙      | 网络安全控制                      |
| Access Point  | 接入点      | 提供无线网络接入                  |

> **注意：Modem ≠ Router ≠ Wi-Fi**
>
> 现实中的家庭网络设备经常把多个功能集成在一个盒子里。

---

## 4. Bandwidth（带宽）

- 单位通常为 **bps = bits per second**
- 表示链路的数据传输速率 / 能力。

例如：

```text
100 Mbps
```

表示每秒理论上可以传输约 100 Mbit。

注意：

```text
8 bits = 1 Byte
```

因此理论上：

```text
100 Mbps ≈ 12.5 MB/s
```

---

## 5. Circuit Switching vs Packet Switching

### 5.1 Circuit Switching（电路交换）

核心：

> **提前为通信预留资源。**

特点：

- 用户拥有固定资源。
- 即使暂时不用，这部分资源也不能随意被别人使用。
- 传统电话网络是典型例子。

#### FDM

**Frequency Division Multiplexing = 频分复用**

不同用户使用不同频率。

#### TDM

**Time Division Multiplexing = 时分复用**

不同用户轮流使用不同时间片。

记忆：

- FDM → 分 Frequency
- TDM → 分 Time

### 5.2 Packet Switching（分组交换）

核心：

> **数据拆成 packet，多个用户动态共享网络资源。**

优点：

- 适合 bursty data（突发数据）
- 资源共享效率高
- 不需要预先为每个用户固定资源

缺点：

- 流量过大时可能 congestion（拥塞）
- 产生 queueing delay（排队延迟）
- 可能 packet loss（丢包）

记忆：

> Circuit：先占位置。
> Packet：需要时共享资源。

---

## 6. Store-and-Forward

**Store-and-Forward = 存储转发**

Router 必须先收到完整 packet，然后才能向下一条 link 发送。

如果一个 packet：

- 长度 = `L bits`
- transmission rate = `R bits/s`

一条链路的 transmission delay：

```text
d_trans = L / R
```

如果：

```text
Source → Router → Destination
```

有两条相同链路，并忽略其他 delay，则：

```text
end-to-end delay = 2L/R
```

---

## 7. Forwarding vs Routing

### Forwarding

**转发**

局部问题：

> Router 收到 packet 后，从哪个 output link 发出去？

### Routing

**路由**

全局问题：

> 从 Source 到 Destination 整体应该走哪条路线？

记忆：

> **Routing = 规划整条路线**
> **Forwarding = 到当前路口后具体往哪转**

---

## 8. 四种 Packet Delay【重点】⭐

总延迟：

```text
d_nodal = d_proc + d_queue + d_trans + d_prop
```

可以用“游乐园缆车”记：

| Delay               | 中文       | 缆车类比           |
| ------------------- | ---------- | ------------------ |
| Processing Delay    | 处理延迟   | 门口检票           |
| Queueing Delay      | 排队延迟   | 排队等缆车         |
| Transmission Delay  | 传输延迟   | 把这一批游客送上缆车 |
| Propagation Delay   | 传播延迟   | 缆车在线路上运行   |

口诀：

> **检票 → 排队 → 上车 → 运行**
> **Processing → Queueing → Transmission → Propagation**

### 8.1 Transmission Delay

公式：

```text
d_trans = L / R
```

其中：

- `L` = packet **Length**，单位 bits
- `R` = transmission **Rate**，单位 bits/s

> 注意：**R 来自 Rate，不是 bandwidth 的首字母。**

理解：

> 需要多长时间才能把整个 packet 的 bits 全部“推入”链路。

缆车类比：

> 一个旅游团的人全部进入缆车系统需要多久。

### 8.2 Propagation Delay

公式：

```text
d_prop = d / s
```

其中：

- `d` = distance，链路长度
- `s` = propagation speed，信号传播速度

理解：

> 一个 bit 已经进入链路之后，在物理线路上跑到另一端需要多久。

缆车类比：

> 缆车已经出发后，在线路上运行到下一站需要多久。

#### Transmission vs Propagation

**Transmission 看：**

- packet 多大 `L`
- transmission rate 多大 `R`

**Propagation 看：**

- 距离多远 `d`
- 信号传播速度 `s`

---

## 9. Traffic Intensity（流量强度）【重点】⭐

公式：

```text
Traffic Intensity = La / R
```

其中：

- `L` = packet length
- `a` = average packet arrival rate
- `R` = transmission rate / link bandwidth

### 缆车类比

- **packet** = 一个旅游团
- `L` = 一个旅游团有多少人
- `a` = 每秒来了多少个旅游团
- `La` = 每秒总共来了多少游客
- `R` = 缆车系统每秒最多能处理多少游客

所以：

```text
La/R = 需求速度 / 处理能力
```

### 三种情况

| 情况       | 含义                                         |
| ---------- | -------------------------------------------- |
| `La/R ≈ 0` | 网络很空，queueing delay 很小                |
| `La/R → 1` | 接近满负荷，queueing delay 会快速增加        |
| `La/R > 1` | 到达速度大于处理速度，队伍会越来越长，理论模型下平均延迟趋于无穷大 |

### 单位为什么会消失？

```text
L: bits/packet
a: packets/sec
La: bits/sec

再除以
R: bits/sec

最终没有单位。
```

---

## 10. Packet Loss

Router 的 **buffer（缓冲区）** 用于暂存等待发送的 packet。

如果：

```text
Packet 到达 → Buffer 已满 → Packet dropped/lost
```

就发生：

**Packet Loss = 丢包**

缆车类比：

> 排队区最多容纳 100 人，现在已经满了，新来的游客无法进入。

---

## 11. Traceroute

**Traceroute** 用来观察：

- Source 到 Destination 中间经过哪些 router
- 到各个 router 的延迟大概是多少

### Hop

**Hop = 一跳**

packet 每经过一个 router，可以理解为又经过一个 hop。

Traceroute 中出现：

```text
* * *
```

通常表示没有收到该次 probe 的回复，例如 probe 丢失或 router 没有回复。

---

## 12. Throughput（吞吐量）【重点】⭐

**Throughput = sender 和 receiver 之间实际的数据传输速率。**

### Bandwidth vs Throughput

**Bandwidth：** 链路理论上的传输能力。

**Throughput：** 实际成功传输数据的速度。

类比：

- Bandwidth = 公路理论最大通行能力
- Throughput = 现在实际每秒通过多少辆车

### 12.1 Bottleneck Link

**Bottleneck Link = 瓶颈链路**

例如：

```text
100 Mbps → 50 Mbps → 10 Mbps → 80 Mbps
```

整个路径最终受到：

```text
10 Mbps
```

限制。

所以：

> **最慢的链路限制 end-to-end throughput。**

如果只有：

- server rate = `Rs`
- client rate = `Rc`

则：

```text
Throughput = min(Rs, Rc)
```

如果 10 个 connection 公平共享一个容量为 `R` 的 bottleneck：

```text
Throughput = min(Rs, Rc, R/10)
```

---

## 13. Internet Protocol Stack 五层【必背】⭐

从上到下：

1. **Application**
2. **Transport**
3. **Network**
4. **Link**
5. **Physical**

### 每层做什么？

| Layer       | 中文     | 核心作用                           | PPT 示例         |
| ----------- | -------- | ---------------------------------- | ---------------- |
| Application | 应用层   | 支持网络应用                       | HTTP、FTP、SMTP  |
| Transport   | 传输层   | process-to-process data transfer   | TCP、UDP         |
| Network     | 网络层   | source 到 destination 的 routing   | IP               |
| Link        | 链路层   | 相邻网络设备之间传输               | Ethernet、Wi-Fi  |
| Physical    | 物理层   | 真正传输 bits                      | 物理信号         |

理解口诀：

> **Application：我要做什么？**
> **Transport：两个程序之间怎么传？**
> **Network：从这台机器到另一台机器走哪条路？**
> **Link：这一跳怎么传给旁边设备？**
> **Physical：0 和 1 怎么真正在线路上传？**

---

## 14. OSI Model

OSI 七层：

1. Application
2. Presentation
3. Session
4. Transport
5. Network
6. Link
7. Physical

相比 Internet 五层，多了：

- **Presentation**
- **Session**

PPT 的核心结论：

- OSI model：idealized model（理想化模型）
- Internet protocol stack：practical implementation（实际实现）

当前优先掌握 Internet 五层。

---

## 15. Encapsulation（封装）【必会】⭐

**Encapsulation = 数据从高层往低层传递时，每层加入自己的 header。**

假设 Application 产生 message：

```text
M
```

Transport 加 Transport Header：

```text
Ht | M
```

Network 再加 Network Header：

```text
Hn | Ht | M
```

Link 再加 Link Header：

```text
Hl | Hn | Ht | M
```

所以可以理解为：

> **一层套一层。**

---

## 16. 不同 Layer 的数据名称【必背】⭐

| Layer       | 数据名称      |
| ----------- | ------------- |
| Application | **Message**   |
| Transport   | **Segment**   |
| Network     | **Datagram**  |
| Link        | **Frame**     |
| Physical    | **Bits**      |

顺序：

```text
Message → Segment → Datagram → Frame → Bits
```

缩写：

```text
M → S → D → F → B
```

口诀：

> **应用发消息 Message**
> **传输变成段 Segment**
> **网络变数据报 Datagram**
> **链路套个框 Frame**
> **物理只传 Bits**

---

## 17. Network Security 基础术语

| 英文              | 中文                   |
| ----------------- | ---------------------- |
| Malware           | 恶意软件               |
| Virus             | 病毒                   |
| Worm              | 蠕虫                   |
| Spyware           | 间谍软件               |
| Botnet            | 僵尸网络               |
| DoS               | 拒绝服务攻击           |
| DDoS              | 分布式拒绝服务攻击     |
| Packet Sniffing   | 数据包嗅探             |
| IP Spoofing       | IP 地址欺骗            |

### DoS / DDoS 基本思想

大量恶意流量占用：

- server resources
- bandwidth

导致正常用户无法正常使用服务。

---

## 18. Internet History：知道关键节点即可

不建议现在大量死背年份，先知道发展主线：

```text
ARPANET → Packet Switching → TCP/IP → DNS → Web/HTTP → Modern Internet
```

PPT 中的重要节点：

- **1969**：first ARPANET node operational
- **1983**：deployment of TCP/IP
- **1983**：DNS defined
- **1990s**：Web 兴起并逐渐商业化

---

## 19. 考前 2 分钟速记

### ① 两种 Switching

```text
Circuit Switching vs Packet Switching
```

- Circuit：提前预留资源
- Packet：动态共享资源

### ② 四种 Delay

```text
d_nodal = d_proc + d_queue + d_trans + d_prop
```

口诀：

**检票 → 排队 → 上车 → 运行**

### ③ 两个 Delay 公式

```text
d_trans = L/R
```

```text
d_prop = d/s
```

### ④ Traffic Intensity

```text
La/R
```

理解：

```text
需求速度 / 处理能力
```

- 接近 0：空闲
- 接近 1：拥堵严重
- 大于 1：来不及处理

### ⑤ Throughput

**最慢的 bottleneck link 限制 throughput。**

### ⑥ 五层协议栈

```text
Application → Transport → Network → Link → Physical
```

### ⑦ 五层数据名称

```text
Message → Segment → Datagram → Frame → Bits
```

记：

```text
M-S-D-F-B
```

### ⑧ Encapsulation

> **从上往下，每层添加自己的 Header。**

---

## 20. 本章最优先掌握程度

### ⭐⭐⭐⭐⭐ 必须熟练

- Packet Switching
- 四种 Delay
- `d_trans = L/R`
- `d_prop = d/s`
- Traffic Intensity `La/R`
- Throughput / Bottleneck
- Internet 五层协议栈
- Encapsulation
- Message → Segment → Datagram → Frame → Bits

### ⭐⭐⭐ 理解即可

- Protocol
- Access Network
- Router / Switch
- Forwarding vs Routing
- Packet Loss
- Traceroute
- FDM / TDM
- OSI 七层

### ⭐⭐ 认识术语即可

- Network Security 基础攻击名称
- Internet History 的具体年份

---

## 一句话串起 Chapter 1

> **应用产生 Message，经协议栈逐层封装后形成 Segment、Datagram、Frame 和 Bits，通过 packet switching 在共享网络中经 Router 转发；传输过程中会产生 processing、queueing、transmission、propagation delay，可能发生 packet loss，而端到端 throughput 往往受到 bottleneck link 的限制。**