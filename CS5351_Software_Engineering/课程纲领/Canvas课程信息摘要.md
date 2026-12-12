# CS5351 Canvas 课程信息摘要

> 抓取日期：2026-11-17。来源：Canvas API（course id 70607，`202609CS5351`）＋课程页面＋官方大纲文件。
> Canvas 课程对象的 `syllabus_body` 本次为空；本文件不是照抄空壳页，而是把 Canvas 上实际存在的作业、页面与官方大纲整理成文。

Canvas 课程对象没有 syllabus 正文，也没有独立大纲 PDF；下面用 Canvas 页面 `Course Scehdule`、Canvas 作业组、11-09 考试公告，以及本学期官方 introduction 课件整理。

> 补充（2026-11-20）：评分比例已在教师课件 `Lecture/cs5351-2026-2027-introduction.pdf`（第 5 页 "Course Assessment"）中找到，本文件原先"没有公开评分比例文件"的表述已更正。

## 基本信息

| 项 | 内容 |
| --- | --- |
| 课程 | CS5351 Software Engineering |
| 学期 | 2026/27 Semester A |
| 教师 | Wing Kwong CHAN, Xiaona LI, Zhuo WANG, Tianyi XIANG, Shanzhi YIN, Xiangrui ZENG |
| Canvas | https://canvas.cityu.edu.hk/courses/70607 |

## 评分构成（官方 introduction 课件，2026/27）

评分比例来自本学期教师课件 [`cs5351-2026-2027-introduction.pdf`](../Lecture/cs5351-2026-2027-introduction.pdf) 第 5 页；Canvas 本身未配置作业组权重（`group_weight` 全为 0），但课件已给出官方口径。

| 项目 | 比例 | 说明（课件原文） |
| --- | --- | --- |
| Course Work | 60% | 其中 Assignment 20% + Quiz 20% + Team-Based Project 20% |
| Final Exam | 40% | 见下方「考试」 |

- Assessment 1（20%）：Quiz（Week 10）。
- Assessment 2（20%）：Agent Generation，Phase 1 与 Phase 2 各 10%。
- Assessment 3（20%）：Team-Based Project（N 人小组，作品 + 10 分钟 demo video）。
- 所有评估基于 OpenCode 作为 AI coding agent；课件明确用其他 harness（如 Codex）可能得到非预期结果、从而拉低成绩。
- 课件第 6 页：评分演示与讲义使用 `deepseek-v4-flash` 模型。

可确认的评估项与 Canvas 截止：

- Quiz 1（Week 10，11-02 21:15 HKT）；
- Assignment Phase 1（Week 6，10-07 23:59 HKT）；
- Assignment Phase 2（Week 10，11-04 23:59 HKT）；
- Project Demo Video（11-25 23:59 HKT）；
- Exam（见下）。

> 更新说明：U:F = 60:40 现由本学期官方课件确证（Course Work 60% / Final Exam 40%），不再是仅有的规划口径；Canvas 作业组的 0 权重只是 Canvas 未配置，不代表没有评分比例。

## Canvas 作业与截止（HKT）

| 作业/项目 | 截止（HKT） | Canvas 分值 |
| --- | --- | --- |
| Requirement Interview Submission [non-mark bearing] | 09-29 23:59 | 0 |
| Assignment (Phase 1): Markdown Report | 10-07 23:59 | 0 |
| Assignment (Phase 1): Program  | 10-07 23:59 | 0 |
| Assignment (Phase 1): Summary of Session Transcript | 10-07 23:59 | 0 |
| Quiz 1 for Evening | 11-02 21:15 | 100 |
| Quiz [late] | 11-02 23:59 | 100 |
| Your Trial and Error to Click and Submit | 11-02 23:59 | 0 |
| Assignment (Phase 2): Program | 11-04 23:59 | 0 |
| Assignment (Phase 2): Summary of Session Transcript | 11-04 23:59 | 0 |
| Assignment (Phsae 2): Markdown Report | 11-04 23:59 | 0 |
| Assignment (Phase 2): Additional Document [Optional] | 11-06 23:59 | 0 |
| Project (Demo Video) | 11-25 23:59 | 0 |
| Project (Zip file) | 11-25 23:59 | 0 |

## 课程安排（Canvas > Course Scehdule 页面）

- 上课：下午班周一 15:00，LI 2505；晚班周一 19:00，LT-5。
- 工具：Week 1 安装 OpenCode；Week 2 起每次课使用；作业基于 OpenCode + DeepSeek V4 Flash（`deepseek-v4-flash`）。
- 周次：1 Introduction / Software Process；2 VHIS Code Lab（fuzzing、metamorphic testing、delta debugging）；3–5 Requirement Engineering；6–7 Software Design（Phase 1 due Week 6）；8 Holiday；9 Software Design 继续；10 Quiz（Phase 2 due Week 10）；11–13 Software Quality（只覆盖 QA 的一部分）。
- 课程页明确：AI 工具与 agent 迭代很快，前几周可能调整作业要求。

## 考试

见 [期末考试信息.md](期末考试信息.md)。

## 来源

- Canvas：https://canvas.cityu.edu.hk/courses/70607
- `20261109_期末考试公告与画图准备.md`
- 本学期官方课件：[`cs5351-2026-2027-introduction.pdf`](../Lecture/cs5351-2026-2027-introduction.pdf)（评分比例、评估项、工具与模型），另 `cs5351-introduction.pdf` / `.pptx` 为同内容版本。`../Lecture/往年讲义/` 下有 2024 年的 introduction，仅作历史对照，不用于本季口径。
