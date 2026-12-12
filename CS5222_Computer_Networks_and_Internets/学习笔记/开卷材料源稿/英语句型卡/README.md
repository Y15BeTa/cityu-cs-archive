# 英文作答句型卡 · 源稿

成品：[CS5222_英文作答句型卡_黑白横版.pdf](../../../开卷材料/CS5222_英文作答句型卡_黑白横版.pdf)（A4 横版 5 页：第 1 页目录，第 2–5 页正文；黑白高对比，2026-12-11）。

## 文件

| 文件 | 作用 |
| --- | --- |
| style.css | 版式（字体、字号、栏宽、表格、页脚） |
| blocks.json | 第 1–3 页内容块，由 extract_blocks.py 从卡片 HTML 按 h2 切出 |
| page4.html | 第 4 页内容（对比、判断陷阱、画图清单、流程、术语） |
| build_card.py | 组装：套 CSS、按显式三栏分配内容块、写页脚 |
| print_pdf.mjs | 用 Chrome DevTools Protocol 打印，关页眉页脚 |
| preview.mjs | 量每页每栏高度并截图（/tmp 下） |

## 重建

```
cd 此目录
python3 build_card.py
node print_pdf.mjs card.html ../../../开卷材料/CS5222_英文作答句型卡_黑白横版.pdf
```

## 目录页

第 1 页目录由 `build_card.py` 从正文各页的 `<h2>` 自动生成（页码＝内容页序号 + 2），增删小节后重跑即可，不用手改页码。

## 版式约束

- 纸张 A4 横版，页边 7mm，每页固定 196mm 高；正文 8.35pt（第 4 页 9.55pt），正文栏宽 90.6mm。
- 分栏用 flex 显式三栏，不用 CSS column，避免表格被拦腰截断。
- 校验：`node preview.mjs card.html /tmp/prev`，每栏高度须 ≤ 665px（页高 741 − 页眉/页脚）；超过就会压到页脚。
- 内容口径：例句取自 2021/22 官方卷、2025Fall 回忆版、Tutorial 1–12 与习题汇编 75 卡；「推断」处已注明，非官方考纲。
