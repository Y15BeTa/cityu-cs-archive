"""把 report.md 转成 A4 排版的 HTML，再交给 LibreOffice 转 PDF。

用法：
    python build_report.py                 # → report.html + report.pdf
    python build_report.py --no-pdf        # 只出 html
"""

import argparse
import base64
import mimetypes
import re
import subprocess
from pathlib import Path

import markdown


def embed_images(html: str, base: Path) -> str:
    """把 <img src="相对路径"> 换成 base64 data URI，并压缩到合适宽度。
    LibreOffice 转 HTML→PDF 时不可靠地加载相对路径，内嵌最稳。"""
    from PIL import Image
    import io

    def repl(m):
        raw = m.group(1)
        p = Path(raw) if Path(raw).is_absolute() else (base / raw)
        if not p.exists():
            print(f"[warn] 找不到图：{p}")
            return m.group(0)
        im = Image.open(p).convert("RGB")
        if im.width > 2400:
            im = im.resize((2400, max(1, int(im.height * 2400 / im.width))),
                           Image.LANCZOS)
        buf = io.BytesIO()
        # subsampling=0 关闭色度抽样，保住细线/小字的边缘
        im.save(buf, format="JPEG", quality=95, subsampling=0, dpi=(316, 316))
        b64 = base64.b64encode(buf.getvalue()).decode()
        print(f"[img ] {p.name}  {im.size[0]}×{im.size[1]}  "
              f"{len(buf.getvalue())/1024:.0f} KB")
        return (f'style="width:100%" '
                f'src="data:image/jpeg;base64,{b64}"')

    return re.sub(r'src="([^"]+)"', repl, html)

CSS = """
@page { size: A4; margin: 11mm 12mm 10mm 12mm; }
body {
  font-family: "PingFang SC", "Songti SC", "Helvetica Neue", Helvetica, sans-serif;
  font-size: 8.6pt; line-height: 1.28; color: #1a1a1a; margin: 0;
}
h1 { font-size: 14pt; margin: 0 0 5pt; border-bottom: 1.6pt solid #333;
     padding-bottom: 4pt; }
h2 { font-size: 10.6pt; margin: 8pt 0 3pt; color: #14395e;
     border-left: 3.5pt solid #14395e; padding-left: 6pt; }
h3 { font-size: 9.6pt; margin: 6pt 0 2pt; color: #2a2a2a; }
p { margin: 3pt 0; text-align: justify; }
ul, ol { margin: 3pt 0; padding-left: 16pt; }
li { margin: 1.5pt 0; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0;
        font-size: 8.1pt; page-break-inside: avoid; table-layout: auto; }
th { background: #eef2f7; border: 0.6pt solid #9aa8b8; padding: 3pt 5pt;
     text-align: left; font-weight: 600; }
td { border: 0.6pt solid #b9c4d0; padding: 2.6pt 5pt; vertical-align: top; }
tr:nth-child(even) td { background: #fafbfc; }
code { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 8.2pt;
       background: #f4f5f7; padding: 0.5pt 2pt; border-radius: 2pt; }
pre { background: #f7f8fa; border: 0.6pt solid #dde1e6; border-radius: 3pt;
      padding: 4pt 6pt; font-size: 7.5pt; line-height: 1.35; margin: 4pt 0;
      page-break-inside: avoid; white-space: pre-wrap; }
pre code { background: none; padding: 0; font-size: 8pt; }
blockquote { margin: 4pt 0; padding: 3pt 8pt; border-left: 2.5pt solid #c8d2dd;
             background: #f7f9fb; color: #333; font-size: 9pt; }
img { max-width: 76%; display: block; margin: 3pt auto; }
em { display: block; font-style: normal; font-size: 8.2pt; color: #555;
     text-align: center; margin: -2pt 0 6pt; }
hr { border: none; border-top: 0.7pt solid #d0d6dc; margin: 8pt 0; }
strong { color: #10233b; }
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", default="report.md")
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args()

    d = Path(__file__).parent
    md_path = d / args.md
    body = markdown.markdown(
        md_path.read_text(),
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
    )
    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>CS5187 Assignment 1 Report</title>
<style>{CSS}</style></head>
<body>{body}</body></html>"""
    html = embed_images(html, d)
    html_path = d / "report.html"
    html_path.write_text(html)
    print(f"[html] {html_path}")

    if not args.no_pdf:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "pdf",
             "--outdir", str(d), str(html_path)],
            check=True, capture_output=True,
        )
        pdf = d / "report.pdf"
        print(f"[pdf ] {pdf}  ({pdf.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
