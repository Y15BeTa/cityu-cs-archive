# CS5481 Assignment 1 - Q1 验收脚本
# 逐条对照作业 PDF 检查 Q1 的交付物是否合格。
# 用法：python q1_audit.py
import csv
import os
import re
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
ok, bad = [], []


def chk(cond, label, detail=""):
    (ok if cond else bad).append(f"{label}" + (f"  [{detail}]" if detail else ""))


# ---------- 小问2：8 个字段 ----------
rows = list(csv.DictReader(open(os.path.join(BASE, "data/books.csv"), encoding="utf-8")))
FIELDS = ["upc", "title", "category", "price_gbp", "rating",
          "stock_count", "source_url", "collected_at"]
chk(list(rows[0].keys()) == FIELDS, "字段齐全且命名正确", str(list(rows[0].keys())))

# ---------- 小问3：清洗与校验 ----------
chk(len(rows) == 50, "恰好 50 条记录", f"实际 {len(rows)}")
chk(len({r['upc'] for r in rows}) == 50, "UPC 全部唯一")

ws_bad = []
for r in rows:
    for k in ("title", "category", "upc"):
        v = r[k]
        if v != v.strip() or "  " in v or "\t" in v or "\n" in v:
            ws_bad.append(f"{k}={v!r}")
chk(not ws_bad, "文本字段无多余空白（首尾/内部）", "; ".join(ws_bad[:3]))

chk(all(isinstance(r["upc"], str) and r["upc"] for r in rows), "upc 是非空字符串")
chk(all(1 <= int(r["rating"]) <= 5 for r in rows), "rating 都是 1-5 的整数")
chk(all(int(r["stock_count"]) >= 0 for r in rows), "stock_count 都是非负整数")
chk(all(float(r["price_gbp"]) > 0 for r in rows), "price_gbp 都是正数且不带符号")
chk(all(r["source_url"].startswith("https://books.toscrape.com/catalogue/") for r in rows),
    "source_url 是绝对 URL")

tz_bad = []
for r in rows:
    try:
        dt = datetime.fromisoformat(r["collected_at"])
        if dt.tzinfo is None:
            tz_bad.append(r["collected_at"])
    except Exception:
        tz_bad.append(r["collected_at"])
chk(not tz_bad, "collected_at 是 ISO 8601 且带时区", "; ".join(tz_bad[:2]))

# ---------- 小问4：文档与提交 ----------
log = list(csv.DictReader(open(os.path.join(BASE, "logs/request_log.csv"), encoding="utf-8")))
chk(list(log[0].keys()) == ["url", "timestamp", "status", "error"], "请求日志字段正确")
chk(all(l["url"] and l["timestamp"] for l in log), "日志每条都有 URL + 时间戳")
chk(any(l["status"] for l in log), "日志包含 HTTP 状态码")

final_fail = [l for l in log if "attempt 3/3" in l["error"]]
chk(not final_fail, "无最终失败（重试后全部成功）", f"{len(final_fail)} 条最终失败")
retried = {l["url"] for l in log if l["error"]}
recovered = [u for u in retried if any(l["url"] == u and l["status"] for l in log)]
chk(all(u in recovered for u in retried), "所有重试最终都恢复成功",
    f"{len(retried)} 个 URL 触发过重试，全部恢复")

ts = sorted(datetime.fromisoformat(l["timestamp"]) for l in log)
gaps = [(ts[i + 1] - ts[i]).total_seconds() for i in range(len(ts) - 1)]
chk(min(gaps) >= 1.0, "每次请求间隔 ≥1 秒", f"最小间隔 {min(gaps):.2f}s")

for name in ("listing_page.html", "detail_page.html"):
    p = os.path.join(BASE, "html_samples", name)
    ext = os.path.exists(p)
    cnt = open(p, encoding="utf-8", errors="ignore").read() if ext else ""
    chk(ext and len(cnt) > 1000 and ("<html" in cnt.lower()), f"HTML 样本存在且是网页: {name}",
        f"{len(cnt)} 字符")

md = open(os.path.join(BASE, "README.md"), encoding="utf-8").read()
body = "\n".join(l for l in md.splitlines() if not l.strip().startswith("#"))
n = len([w for w in re.split(r"\s+", body) if re.search(r"[A-Za-z0-9]", w)])
chk(150 <= n <= 250, "说明文 150-250 词", f"{n} 词")
chk("crawling" in md.lower() and "scraping" in md.lower(), "说明文覆盖 crawling 与 scraping")

# ---------- 代码：不许硬编码 URL 列表 ----------
code = open(os.path.join(BASE, "q1_scraper.py"), encoding="utf-8").read()
urls = re.findall(r"https?://[^\s\"')]+", code)
chk(len(urls) <= 2, "代码里没有硬编码 50 个 URL", f"发现 {len(urls)} 个 URL 字面量")
chk("next" in code, "翻页靠 next 链接（非硬编码页码）")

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
    print("全部通过，Q1 无缺口")
