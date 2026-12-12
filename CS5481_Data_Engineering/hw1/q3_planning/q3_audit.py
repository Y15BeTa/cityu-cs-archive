# CS5481 Assignment 1 - Q3 验收脚本
# 逐条对照作业 PDF 检查 Q3 的书面答案是否覆盖全部要求。
# 用法：python q3_audit.py
import os
import re

import nbformat as nbf

BASE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(BASE, "q3_planning.ipynb")
ok, bad = [], []


def chk(cond, label, detail=""):
    (ok if cond else bad).append(f"{label}" + (f"  [{detail}]" if detail else ""))


nb = nbf.read(NB, as_version=4)
cells = [c for c in nb.cells if c.cell_type == "markdown"]


def answer_of(num):
    for c in cells:
        if f"## {num}." in c.source and "**Answer:**" in c.source:
            return c.source.split("**Answer:**", 1)[1]
    return ""


a1, a2, a3, a4 = (answer_of(n) for n in (1, 2, 3, 4))
allans = a1 + a2 + a3 + a4

# ---------- 总览 ----------
chk(all(len(a) > 50 for a in (a1, a2, a3, a4)), "四个小问都已作答")
chk("_(write your answer here)_" not in allans, "无未填写的占位符")

words = len([w for w in re.split(r"\s+", allans) if re.search(r"[A-Za-z0-9]", w)])
chk(400 <= words <= 600, "总字数在 400-600 词", f"{words} 词")

# ---------- 小问1：分类 ----------
for src, label in [("Source A", "A"), ("Source B", "B"), ("Source C", "C"), ("Source D", "D")]:
    chk(src in a1, f"小问1 覆盖 {label}")
for kw in ["structured", "semi-structured", "unstructured"]:
    chk(kw in a1.lower(), f"小问1 使用了术语 {kw}")
chk("HTML" in a1 and ("free-form" in a1.lower() or "text inside" in a1.lower()),
    "小问1 区分了 HTML 文档与其中的自由文本")

# ---------- 小问2：选来源与方法 ----------
for need in ["(i)", "(ii)", "(iii)"]:
    chk(need in a2, f"小问2 覆盖需求 {need}")
chk("Source A" in a2 and "Source B" in a2 and "Source D" in a2,
    "小问2 为三个需求各指定了来源")
chk("scraping" in a2.lower() and "API" in a2,
    "小问2 比较了 API 与抓网站")
chk("no fields" in a2.lower() or "adds nothing" in a2.lower() or "no additional" in a2.lower(),
    "小问2 指出 C 没有额外字段")

# ---------- 小问3：pipeline ----------
chk("raw inputs" in a3.lower() and ("stored unchanged" in a3.lower() or "preserve" in a3.lower()),
    "小问3 包含原始输入留存")
chk("validate" in a3.lower() and "clean" in a3.lower(), "小问3 包含校验/清洗")
chk("book_id" in a3 and ("join" in a3.lower()), "小问3 指明用 book_id 合并")
chk(a3.count("(a)") >= 1 and a3.count("(b)") >= 1, "小问3 列出两个数据质量检查")
chk("Unknown" in a3, "小问3 未匹配书标为 Unknown")
chk(("never an invented" in a3.lower()) or ("guessed" in a3.lower()),
    "小问3 明确不臆造分类")
chk("dashboard" in a3.lower() and "feedback" in a3.lower(), "小问3 说明最终两个输出")

# ---------- 小问4：crawling vs scraping ----------
chk("Crawling" in a4 and "Scraping" in a4, "小问4 区分 crawling 与 scraping")
chk("next" in a4.lower(), "小问4 crawling 提到顺着 next 链接")
chk("Rate limiting" in a4 or "rate limit" in a4.lower(), "小问4 给出做法一（限速）")
chk("retr" in a4.lower() and "timeout" in a4.lower(), "小问4 给出做法二（重试+超时）")
chk("does not silently drop" in a4.lower() or "not silently" in a4.lower(),
    "小问4 说明了做法二的作用")

print("=" * 60)
print(f"通过 {len(ok)} 项")
print("=" * 60)
for x in ok:
    print("  [PASS]", x)
if bad:
    print()
    print(f"未通过 {len(bad)} 项：")
    for x in bad:
        print("  [FAIL]", x)
else:
    print()
    print("全部通过，Q3 无缺口")
