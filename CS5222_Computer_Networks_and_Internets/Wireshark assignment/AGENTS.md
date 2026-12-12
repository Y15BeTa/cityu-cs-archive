# CS5222 Wireshark Assignment — 项目存档（AGENTS.md）

> 本文件是该作业的“交接说明”：给未来的自己/别的 agent 看，读完就能接着做。
> 最后更新：2026-11-19 01:50 HKT

## 1. 学生与课程

| 项 | 值 |
|---|---|
| 姓名 | YU XXXX（英文名，文档里只写英文，不带中文和括号） |
| 学号 | XXXX |
| 课程 | CS5222 Computer Networks |
| 作业 | Wireshark Hands-on Assignment（100 分，占总评 10%） |
| 截止 | 2026-11-27 23:59 HKT（来自本机 Canvas 摘要，未在 Canvas 上二次核实） |
| 提交 | Canvas 上传，逾期不收；正文需含姓名与学号 |

## 2. 交付物（都在这里）

| 文件 | 说明 |
|---|---|
| `CS5222_Wireshark_Assignment_Answers.docx` | **最终提交稿**，12 页，9 张插图已嵌入，首页已填姓名学号 |
| `CS5222_Wireshark_Assignment_Answers.pdf` | 同内容 PDF；担心 Word 排版跑版就交这个 |
| `screenshots/` | 9 张 Wireshark 截图（2940×1912 原图），文件名见第 5 节 |
| `problem_1.pcapng` | P1 使用的课程备用抓包（319 包） |
| `P2-dns-capture.pcapng` | P2 实抓（en0，4494 包） |
| `P3-tls-capture.pcapng` | P3 实抓（lo0，2532 包，TLS 1.2） |
| `pcattcp_retrans_t.cap` | P4 课程抓包（82 包） |
| `P1-loopback.pcapng` | P1 失败尝试的留档（证据链用） |
| `P1-capture-attempt-1/2.pcapng`、`111.pcapng` | 早期 en0 失败尝试 |

源文件（可改字后重新生成）：

- `~/Documents/deepseek-harness/default-workspace/CS5222_Wireshark_Assignment_Answers_EN.md`（英文答案 Markdown）
- `~/Documents/deepseek-harness/default-workspace/build_docx.py`（md → docx 生成脚本）
- `~/Documents/deepseek-harness/default-workspace/CS5222_证据文本.txt`（每题字段原文，306 行）

## 3. 题目结构与得分点

| 题 | 分值 | 内容 |
|---|---|---|
| P1 | 30 | HTTP：GET 字段、请求/响应配对、304 |
| P2 | 20 | DNS：UDP/TCP、A 查询、应答、本机 DNS |
| P3 | 35 | SSL/TLS：8 帧表、record 头、cipher suite、nonce、session ID、证书 |
| P4 | 15 | TCP：三次握手、首段长度、RTT |

## 4. 关键结论与决策（别重做，原因在此）

### P1
- 浏览器（Chrome）对 `gaia.cs.umass.edu` 命中 **HSTS**，`http://` 在本地即被改写为 `https://`，线上永远只有 `CONNECT gaia.cs.umass.edu:443`。
- **因此 P1 使用课程提供的 `problem_1.pcapng`**（题目第 5 页明确允许）。
- 证据：frame 247 GET（`Accept-Language: zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7,zh-CN;q=0.6`，`Seq=1 Len=457` → next seq 458）；frame 298 `200 OK` + `Content-Length: 20146`；frame 309 带 `If-Modified-Since: Tue, 27 Jan 2004 21:48:52 GMT`；frame 310 `304 Not Modified`。
- ⚠️ 不要再尝试自抓 P1 明文 GET，已试 4 次全部为 0 条。

### P2
- `nslookup www.openrice.com`，en0 抓包；查询 frame 3068（`0xace2`，Type A，Answer 0，→ 8.8.8.8:53），响应 frame 3076（源端口 53，Answer RRs 3：CNAME `www.openrice.com.bplslb.com` + A `139.177.246.196` / `101.47.80.246`）。
- 本机 DNS：8.8.8.8 / 8.8.4.4 / 144.214.2.33（第一顺位与查询目的地址相同）。
- `tcp.port==53` 命中 0 个包，用来证明 DNS 走 UDP。

### P3
- HKTVmall、Zalora、百老匯、759、莎莎、HKT 均为 **TLS 1.3**（证书加密，看不到）。
- **选用豐澤 `www.fortress.com.hk`：只支持 TLS 1.2**（强制 TLS1.3 会收到 `protocol version` alert），证书明文可见。
- 会话：`tcp.stream == 81`，SNI `www.fortress.com.hk`；无丢包提示（仅一条 `[TCP Window Update]`）。
- 关键字段：ClientHello frame 608（16 套件，首个真实套件 `TLS_AES_128_GCM_SHA256`）；ServerHello frame 709（`TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 (0xc030)`，Random 32 B，Session ID 长度 0）；Certificate frame 713（record 长 4730 B，跨帧分片）。
- 环回口上两端都是 `127.0.0.1`（浏览器 59523 ↔ 本机代理 12450）；真实服务器 `www.fortress.com.hk → 23.66.149.221`（Akamai）。

### P4
- `tcp.port == 4480 && tcp.port == 5001`；握手帧 1/2/3 = 62/62/54 bytes；首个数据段 frame 4（帧长 1054，TCP payload 1000）；ACK frame 6（`Ack=1001`，t=0.146431）→ RTT = 0.146431 − 0.004006 = **0.142425 s**。

## 5. 截图清单（`screenshots/`）

| 图 | 文件 | 内容 |
|---|---|---|
| Fig.1 | P1-Q1-AcceptLanguage.png | 帧 247 的 Accept-Language + Response in frame |
| Fig.2 | P1-Q2-Q5-fields.png | 帧 247 的 HTTP/TCP 摘要 |
| Fig.3 | P1-Q8-200OK.png | 帧 298 的 200 OK + Content-Length |
| Fig.4 | P1-Q9-IfModifiedSince.png | 帧 309 的 If-Modified-Since |
| Fig.5 | P1-Q10-304.png | 帧 310 的 304 |
| Fig.6 | P2-DNS-query.png | 帧 3068 查询 |
| Fig.7 | P2-DNS-response.png | 帧 3076 响应 |
| Fig.8 | P3-ClientHello.png | 帧 608 Client Hello |
| Fig.9 | P4-Handshake.png | 帧 1–8 握手与首段 |

## 6. 本机环境要点

- Wireshark **4.6.9**（`/Applications/Wireshark.app`），已装 **ChmodBPF**（能抓包）。
- 本机有 HTTP 代理 `127.0.0.1:12450`，Chrome 走它：
  - **lo0** 抓 浏览器 ↔ 代理（能看到浏览器真实 ClientHello）；
  - **en0** 抓 代理 ↔ 服务器（能看到真实 IP，但 ClientHello 来自代理）。
- DSH 沙箱内 `tshark`/`dumpcap` 无法打开 BPF（`Operation not permitted`），
  实时抓包必须走 **Wireshark GUI**；分析用 `tshark` 读文件没问题（`/Applications/Wireshark.app/Contents/MacOS/tshark`）。
- macOS 全屏应用各自占一个 Space；自动化点击前需 `open -a Wireshark` 把窗口切到当前 Space，
  键盘事件发给“最前台应用”，不要在 Chrome 抢焦点时发快捷键。

## 7. 重新生成提交稿

```bash
cd ~/Documents/deepseek-harness/default-workspace
/Users/user/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 build_docx.py
cd "~/Documents/CS5222/Wireshark assignment"
/Applications/LibreOffice.app/Contents/MacOS/soffice --headless \
  --convert-to pdf --outdir . CS5222_Wireshark_Assignment_Answers.docx
```

改文字只改 `CS5222_Wireshark_Assignment_Answers_EN.md`，再跑上面两条即可。
图片路径写死在 `build_docx.py` 的 `FIGS` 与 `SHOTS` 常量里。

## 8. 待办 / 可选加分

- [ ] 上传 Canvas（截止 2026-11-27 23:59）。
- [ ] （可选）P3 在 **en0** 重抓同一连接，把 Q1 的 client/server IP 换成真实 IP 对（源＝本机 LAN IP，目的＝23.66.149.221）。做法：Wireshark 抓 en0 → Chrome 打开 `https://fortress.com.hk/zh-hk/`（不带 www，强制新建连接）→ 停止 → 存 `P3-en0.pcapng`。
- [ ] （可选）P2 补一张“系统设置 → 网络 → 详细信息 → DNS”的截图，作为 Q5 的可视证据。

## 8.5 独立评审结论（2026-11-19，独立 agent 盲评）

- 第三次盲评（含 Appendix C 与 Table 2）：**97/100**，P1 29/30、P2 20/20、P3 33/35、P4 15/15；评审结论「可交，数值全部经 tshark 复核」。
- 首次盲评为 **87/100**（P1 28、P2 19、P3 26、P4 14），第二轮 93。
- 已按评审修掉的：P1 措辞（不再声称与 index.html 逐字段相同）、Q10 补 `Connection`、Table 2 补 frame 711、Q4 GREASE 说明、Q7 session ID 措辞、P4 握手图改表格、四个 Problem 标题恢复、多余 `>` 与孤立表题清除、表格列宽与垂直居中。
- **仍未解决（P3 主要扣分点）**：P3 两端都是 127.0.0.1（本机代理），且抓的是 Null/Loopback 不是 Ethernet。评审建议在 en0 重抓，可救回 3 分。
- 已补两张图（Fig.10 `P3-tls-framelist.png`、Fig.11 `P3-Certificate-reassembly.png`），Table 2 与 Q8 的 711 矛盾已修：frame 711 只是 TCP 续段（无 TLS 层），证书由 #709(1099)+#711(2372)+#713(1264)=4735 B 重组。
- **2026-11-19 02:10 成功拿到 en0 直连会话**：Chrome 用 `--no-proxy-server --user-data-dir=/tmp/chrome-direct` 直连，抓到 `172.27.166.141:53953 ↔ 23.66.149.221:443`（Akamai）、Ethernet II、TLS 1.2、cipher 0xc030。已抽成 `P3-en0-session.pcapng`（2 MB，仅一条流），写成 **Appendix C + Fig.12**，P3 Q1 的 3 分（client/server IP）现在有直接证据。
- 旧记录：2026-11-19 02:05 试过 en0 重抓，但抓包从半途开始、出现 `[TCP Previous segment not captured]`，违反题目“无丢段”要求，已丢弃未保存。若要做：先关掉 Chrome 里 fortress 的所有连接，再开抓包，再打开 `https://fortress.com.hk/zh-hk/`。

## 9. 禁止 / 注意事项

- 不要修改系统代理设置，不要安装任何东西（除已装的 Wireshark/ChmodBPF）。
- 不要再用浏览器自抓 P1 的明文 GET（HSTS 已决定不可能）。
- 提交前不要改 `problem_1.pcapng`、`pcattcp_retrans_t.cap` 等原始数据。
