# CS5222 Canvas 课程信息摘要

> 抓取日期：2026-11-17。来源：Canvas API（course id 70590，`202609CS5222`）＋课程页面＋官方大纲文件。
> Canvas 课程对象的 `syllabus_body` 本次为空；本文件不是照抄空壳页，而是把 Canvas 上实际存在的作业、页面与官方大纲整理成文。

评分与课程结构来自教师 `cs5222_overview_semA2026.pdf`（Canvas 文件）；上课时间与每周材料来自 Canvas 页面 `Lecture` / `Tutorial`。

## 基本信息

| 项 | 内容 |
| --- | --- |
| 课程 | CS5222 Computer Networks & Internets |
| 学期 | 2026/27 Semester A |
| 教师 | Man Hon Michael CHEUNG |
| Canvas | https://canvas.cityu.edu.hk/courses/70590 |

## 评分构成（教师 overview，2026/27 Sem A）

| 项目 | 比例 | 说明 |
| --- | --- | --- |
| 三次作业 | 15% | Problem sets & paper reading |
| Wireshark assignment | 10% | |
| Research report | 5% | 与第 1–7 章相关的网络技术调研 |
| Final exam | 70% | 考试至少拿到 30% 才能 pass |

- 迟交记 0 分；抄袭相关题目直接 0 分，不警告。
- 成绩异议须在公布后一周内邮件 TA。

## Canvas 作业与截止（HKT）

| 作业/项目 | 截止（HKT） | Canvas 分值 |
| --- | --- | --- |
| Assignment 1 | 10-09 23:59 | 100 |
| Assignment 2 | 11-16 23:59 | 100 |
| Research report | 11-20 23:59 | 100 |
| Wireshark assignment | 11-27 23:59 | 100 |
| Assignment 3 | 12-02 23:59 | 100 |

## 每周材料（Canvas > Lecture 页面）

- 上课：周二 19:00–20:50、周三 11:00–12:50，YEUNG LT-1；面授，另有 Zoom 录制/答疑。
- 教材：Kurose & Ross,《Computer Networking: A Top-Down Approach》7th ed.（required readings），部分内容取自 6th ed.。
- 章节：1 Introduction → 2 Application → 3 Transport → 4 Network data plane → 5 Control plane（含 Dijkstra）→ 6 Link → 7 Wireless。
- 每章有 Part 分段版与 Overall 整章版；Q&A 文件对应第 1–5 章。

## Q&A 材料：在哪、有没有题面（2026-11-25 核对）

- 位置：Canvas `Pages > Lecture` 表格的「Q&A」列；同名文件也在 `Files`。共 4 份，合计 23 题：`Q&A_cha1`（5 题）、`Q&A_cha2`（6 题）、`Q&A_cha3`（7 题）、`Q&A_cha4&5`（5 题）。
- 题面完整：幻灯片正文就是题干＋选项；**答案写在 PowerPoint 的演讲者备注里**，不在正文。打印时须勾「打印备注」，否则只得到裸题面。
- Chapter 6 / 7 今年还没有 Q&A。往年 cha6 那份在 `Lecture/往年讲义/Q&A_cha6_2025_student.pptx`（4 题）。
- 本地 4 份与 Canvas 版本字节数一致，是同源原件，不需要重下。
- 用途：期末公告把 “Q&As” 列进可带纸质材料；题型是每章概念选择＋小计算，适合快速自测，但老师明确提示主线精力放在 tutorials。

## 回放在哪里（2026-11-25 核对）

- 唯一渠道：`Canvas > Zoom`（左侧 Zoom 标签）→ `Cloud Recordings`，按开始时间倒序列出周二/周三 lecture 与 tutorial 各场。
- `Panopto Recordings` 标签下 "2026/27 Semester A - CS5222" 文件夹为空，不是本课回放渠道；Canvas `Files` 里也没有录像文件。
- 延迟：Zoom 云端转码一般约为录制时长的 2 倍，高峰或故障时可到 24–48 小时才出现在列表里（Zoom 官方 troubleshooting KB0057720）。2 小时的课当天夜里查不到属正常，没有邮件通知学生。
- 判断录失败的可靠信号：下一节同渠道的录像已经出现，而缺的那场仍长期不出现。
- **2026-11-25 22:20 实测**：Cloud Recordings 列表（截止日期框显示 2026-11-25）最新一条是 **11-18**（Wed tutorial 12:38 PM、Wed lecture 10:57 AM），其下为 11-17、11-11、11-10。**11-24（周二晚）与 11-25（周三上午）两场都没有**。按常规转码时间，11-24 那场已过约 25 小时，仍未出现。
- 复查安排：11-26、11-27 每晚 20:00 在本会话自动复查一次（DSH 定时任务 schedule-64da8593）；若机器休眠错过，下次启动只补最近一次。
- **2026-11-26 18:50 复查**：本周四场已上架——11-24 Tue lectures 19:00（Recording-1，332 MB，19:00:16–20:35:28）、11-24 Tue tutorials 20:40、11-25 Wed lectures 10:54、11-25 Wed tutorials 12:29。
- **播放仍被拒**：点 11-24 那场的播放，跳 `cityu.zoom.us/rec/component-page?componentName=play-forbidden&message=未获准`；LTI 详情页只有播放、无下载按钮。同一环境下 `ai.zoom.us` 报“无法从此IP地址登录”。待查：录制是否设为「仅认证用户/仅参会者可看」、学校是否开了录制 IP 访问控制。
- 下载试验（2026-11-26）：本机 yt-dlp 2026.08.19 支持 zoom rec/play，但直连报 `No video formats found!`；加 `--cookies-from-browser chrome` 得到 `Extracted 0 cookies from chrome (1914 could not be decrypted)`，Chrome cookie 解不开。要绕过需先导出 cookies.txt 再喂给 yt-dlp，且前提是播放链接本身能打开。

## Tutorial 安排（Canvas > Tutorial 页面）

| 周 | 讲师 | 题目 |
| --- | --- | --- |
| 2 | Lei | tutorial-1 |
| 3 | Lei | tutorial-2 |
| 4 | Kean | tutorial-3 |
| 5 | Lei | Tutorial-4 |
| 6 | Kean | tutorial-5 |
| 7 | Lei | tutorial-6 |
| 8 | Kean | tutorial-7 |
| 9 | Kean | tutorial-8 |
| 10 | Lei | tutorial-9 |
| 11 | Lei | tutorial-10 |
| 12 | — | tutorial-11 |

> 第 1 周无 tutorial。答案文件在 Canvas 同名页面对应列。

## 考试

见 [期末考试信息.md](期末考试信息.md)。
