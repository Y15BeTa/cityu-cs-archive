# CS5481 Assignment 1 - Q4 验收脚本
# 逐条对照作业 PDF 检查 Q4 的交付物是否合格。
# 用法：python q4_audit.py
import os
import re

import nbformat as nbf
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(BASE, "q4_visualization.ipynb")
CSV = os.path.join(BASE, "students.csv")
ok, bad = [], []


def chk(cond, label, detail=""):
    (ok if cond else bad).append(f"{label}" + (f"  [{detail}]" if detail else ""))


nb = nbf.read(NB, as_version=4)
src_all = "\n".join(c.source for c in nb.cells)

# ---------- 交付物存在 ----------
chk(os.path.exists(NB), "notebook 存在")
chk(os.path.exists(CSV), "生成的学生数据已保存（students.csv）",
    f"{os.path.getsize(CSV):,} bytes" if os.path.exists(CSV) else "缺失")

# ---------- Part 1：选图说明 ----------
p1 = next((c.source for c in nb.cells
           if c.cell_type == "markdown" and "Part 1. Choice of visualization" in c.source), "")
for kw in ["histogram", "bar", "box plot"]:
    chk(kw.lower() in p1.lower(), f"Part 1 提到 {kw}")
chk("Student ID" in p1 and "not applicable" in p1.lower(),
    "Part 1 说明 Student ID 的分布不适用")
chk(not re.search(r"_\(write your answer here\)_", p1), "Part 1 答案已填写")

# ---------- 数据本身 ----------
df = pd.read_csv(CSV)
chk(len(df) == 500, "500 条记录", f"实际 {len(df)}")
chk(set(df["student_id"]) == set(range(1, 501)), "Student ID 为 1-500 且不重复")
chk(sorted(df["major"].unique()) == ["Computer Science", "Mathematics", "Physics"],
    "Major 只有规定三类")
chk(sorted(df["gender"].unique()) == ["Female", "Male"], "Gender 只有 Male/Female")
chk(df["gpa"].between(0.0, 4.0).all(), "GPA 全部落在 0.0-4.0",
    f"范围 {df['gpa'].min():.3f}-{df['gpa'].max():.3f}")

# ---------- Part 2：可视化 ----------
cell_viz = next((c for c in nb.cells if c.cell_type == "code" and "subplots" in c.source), None)
chk(cell_viz is not None, "Part 2 有可视化代码")
img = [o for o in cell_viz.outputs if o.get("output_type") == "display_data"] if cell_viz else []
chk(len(img) > 0, "Part 2 图像输出已嵌入")
for kw in ["countplot", "histplot", "boxplot"]:
    chk(kw in cell_viz.source, f"Part 2 使用了 {kw}")
chk(cell_viz.source.count("ax=axes[") >= 6, "6 张图都指定了各自的位置（ax=axes[...]）",
    f"出现 {cell_viz.source.count('ax=axes[')} 次")

# ---------- Part 3：人数柱状图 ----------
c3 = next((c for c in nb.cells if c.cell_type == "code" and "Part 3. Count students" in c.source), None)
chk(c3 is not None, "Part 3 有代码")
chk("value_counts" in c3.source, "Part 3 计算了各专业人数")
chk("barplot" in c3.source or "plt.bar" in c3.source, "Part 3 使用柱状图")
chk(any(o.get("output_type") == "display_data" for o in c3.outputs), "Part 3 图像输出已嵌入")

# ---------- Part 4：相似度热力图 ----------
c4 = next((c for c in nb.cells if c.cell_type == "code" and "Part 4. Similarity heatmap" in c.source), None)
chk(c4 is not None, "Part 4 有代码")
for kw in ["np.random", "V.T", "np.sqrt", "np.exp", "heatmap"]:
    chk(kw in c4.source, f"Part 4 包含 {kw}")
chk("axis=1" in c4.source, "Part 4 明确按行（axis=1）做 softmax")
chk(any(o.get("output_type") == "display_data" for o in c4.outputs), "Part 4 图像输出已嵌入")

note = next((c.source for c in nb.cells
             if c.cell_type == "markdown" and "Note on the softmax axis" in c.source), "")
chk(len(note) > 50, "Part 4 用文字说明了归一化轴的选择")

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
    print("全部通过，Q4 无缺口")
