#!/usr/bin/env python3
"""Convert CS5222_Assignment3.md into a print-ready HTML (then PDF via Chrome)."""
import html
import re
import sys

SRC = "/Users/user/Documents/deepseek-harness/default-workspace/cs5222_a3/CS5222_Assignment3.md"
OUT = "/Users/user/Documents/deepseek-harness/default-workspace/cs5222_a3/CS5222_Assignment3.html"

CSS = """
    @page { size: A4; margin: 15mm 24mm 15mm 24mm; }
    * { box-sizing: border-box; }
    body { color: #111827; font-family: Arial, Helvetica, sans-serif; font-size: 10.6pt; line-height: 1.43; margin: 0; }
    h1 { border-bottom: 1.5pt solid #1f4e79; color: #17365d; font-size: 19pt; margin: 0 0 8pt; padding-bottom: 5pt; }
    h2 { color: #17365d; font-size: 14.5pt; margin: 16pt 0 6pt; break-after: avoid; page-break-after: avoid; }
    h3 { color: #1f4e79; font-size: 12pt; margin: 9pt 0 3pt; break-after: avoid; page-break-after: avoid; }
    h4 { color: #1f4e79; font-size: 11pt; margin: 10pt 0 4pt; }
    p { margin: 0 0 6pt; text-align: justify; }
    strong { color: #0f2c47; }
    ol, ul { margin: 0 0 9pt; padding-left: 18pt; }
    li { margin: 0 0 4pt; }
    figure { margin: 8pt 0 12pt; page-break-inside: avoid; }
    figure img { display: block; width: 100%; height: auto; margin: 0 auto; }
    figcaption { color: #4b5563; font-size: 9.5pt; font-style: italic; margin-top: 4pt; text-align: center; }
    table { border-collapse: collapse; margin: 3pt 0 6pt; width: 100%; page-break-inside: avoid; font-size: 9.3pt; }
    th, td { border: 0.75pt solid #7f8c9a; padding: 2.8pt 6pt; text-align: left; vertical-align: top; }
    th { background: #dbeaf7; color: #17365d; font-weight: 700; }
    tbody tr:nth-child(even) { background: #f7fafd; }
    blockquote { background: #f4f7fa; border-left: 3pt solid #4f81bd; margin: 8pt 0 12pt; padding: 6pt 10pt; }
    blockquote p { margin: 0; }
    code { font-family: "Courier New", monospace; font-size: 9.6pt; background: #f2f4f7; padding: 0 1.5pt; }
    pre { background: #f4f7fa; border-left: 3pt solid #4f81bd; font-family: "Courier New", monospace; font-size: 9.4pt; margin: 7pt 0 11pt; padding: 7pt 10pt; white-space: pre-wrap; }
    .page-break { page-break-before: always; }
    .keep { break-inside: avoid; page-break-inside: avoid; }
"""


def inline(text: str) -> str:
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t


def parse_table(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
        i += 1
    if not rows:
        return "", i
    head = rows[0]
    body = rows[2:] if len(rows) > 1 and set(rows[1][0]) <= set("-: ") else rows[1:]
    out = ["<table>", "<thead><tr>"]
    out += ["<th>%s</th>" % inline(c) for c in head]
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>")
    out.append("</tbody></table>")
    return "\n".join(out), i


def convert(md: str) -> str:
    lines = md.split("\n")
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (level, inline(m.group(2)), level))
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(html.escape(lines[i]))
                i += 1
            i += 1
            out.append("<pre>%s</pre>" % "\n".join(buf))
            continue

        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m:
            alt, src = m.group(1), m.group(2)
            out.append('<figure><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>'
                       % (html.escape(src), html.escape(alt), inline(alt)))
            i += 1
            continue

        if stripped.startswith("|"):
            block, i = parse_table(lines, i)
            out.append(block)
            continue

        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % inline(" ".join(buf)))
            continue

        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m:
            out.append("<ol>")
            while i < n:
                mm = re.match(r"^(\d+)\.\s+(.*)$", lines[i].strip())
                if mm:
                    parts = [mm.group(2)]
                    i += 1
                    while i < n and lines[i].startswith("   ") and lines[i].strip():
                        parts.append(lines[i].strip())
                        i += 1
                    out.append("<li>%s</li>" % inline(" ".join(parts)))
                else:
                    break
            out.append("</ol>")
            continue

        if re.match(r"^[-*]\s+", stripped):
            out.append("<ul>")
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                item = re.sub(r"^[-*]\s+", "", lines[i].strip())
                i += 1
                parts = [item]
                while i < n and lines[i].startswith("   ") and lines[i].strip():
                    parts.append(lines[i].strip())
                    i += 1
                out.append("<li>%s</li>" % inline(" ".join(parts)))
            out.append("</ul>")
            continue

        # paragraph
        buf = [stripped]
        i += 1
        while i < n and lines[i].strip() and not re.match(
                r"^(#{1,4}\s|\||>\s*|\d+\.\s|[-*]\s|!\[)", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % inline(" ".join(buf)))

    body = "\n".join(out)

    # keep an answer paragraph and its table on the same page
    body = re.sub(r"(<p><strong>Answer:[^<]*</strong>(?:(?!</p>).)*?</p>)\s*(<table>.*?</table>)",
                  r'<div class="keep">\1\2</div>', body, count=0, flags=re.S)
    # chapters flow continuously; only keep the heading with its first block
    return body


def main():
    with open(SRC, encoding="utf-8") as f:
        md = f.read()
    body = convert(md)
    doc = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>CS5222 Assignment 3</title>
<style>%s</style>
</head>
<body>
%s
</body>
</html>
""" % (CSS, body)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(doc)
    print("wrote", OUT, len(doc), "chars")


if __name__ == "__main__":
    main()