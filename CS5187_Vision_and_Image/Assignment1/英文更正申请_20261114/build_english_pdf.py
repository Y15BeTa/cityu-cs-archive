"""Render the English translation without altering the original submission."""

from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, PageBreak, PageTemplate, Paragraph,
    Spacer, Table, TableStyle,
)
import reportlab

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "CS5187_A1_Report_English_Translation.md"
OUTPUT = ROOT / "CS5187_A1_Report_English_Translation_XXXX.pdf"
FONT_DIR = Path(reportlab.__file__).parent / "fonts"
for name, filename in [
    ("Vera", "Vera.ttf"), ("Vera-Bold", "VeraBd.ttf"),
    ("Vera-Italic", "VeraIt.ttf"), ("Vera-BoldItalic", "VeraBI.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily(
    "Vera", normal="Vera", bold="Vera-Bold", italic="Vera-Italic",
    boldItalic="Vera-BoldItalic",
)

WIDTH, HEIGHT = A4
MARGIN = 36
CONTENT_WIDTH = WIDTH - 2 * MARGIN
INK = colors.HexColor("#182330")
BLUE = colors.HexColor("#1c4566")

STYLES = {
    "body": ParagraphStyle(
        "body", fontName="Vera", fontSize=8.5, leading=11.0,
        textColor=INK, spaceAfter=5.0, alignment=TA_LEFT,
        allowWidows=0, allowOrphans=0,
    ),
    "title": ParagraphStyle(
        "title", fontName="Vera-Bold", fontSize=15, leading=19,
        textColor=BLUE, spaceAfter=7, keepWithNext=True,
    ),
    "h2": ParagraphStyle(
        "h2", fontName="Vera-Bold", fontSize=10.8, leading=13.5,
        textColor=BLUE, spaceBefore=8, spaceAfter=5, keepWithNext=True,
    ),
    "h3": ParagraphStyle(
        "h3", fontName="Vera-Bold", fontSize=9.4, leading=12.0,
        textColor=BLUE, spaceBefore=6, spaceAfter=4, keepWithNext=True,
    ),
    "caption": ParagraphStyle(
        "caption", fontName="Vera", fontSize=7.6, leading=10,
        textColor=colors.HexColor("#414d58"), spaceAfter=8,
    ),
    "note": ParagraphStyle(
        "note", fontName="Vera-Italic", fontSize=7.6, leading=10,
        textColor=colors.HexColor("#52606d"), spaceAfter=7,
    ),
    "cell": ParagraphStyle(
        "cell", fontName="Vera", fontSize=7.4, leading=9.5,
        textColor=INK,
    ),
    "headcell": ParagraphStyle(
        "headcell", fontName="Vera-Bold", fontSize=7.4, leading=9.5,
        textColor=BLUE,
    ),
    "code": ParagraphStyle(
        "code", fontName="Courier", fontSize=8.4, leading=11,
        leftIndent=9, borderPadding=6, backColor=colors.HexColor("#f1f4f7"),
        spaceBefore=3, spaceAfter=7,
    ),
}


def inline(text):
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    return text


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#d6dde4"))
    canvas.line(MARGIN, 29, WIDTH - MARGIN, 29)
    canvas.setFont("Vera", 7)
    canvas.setFillColor(colors.HexColor("#627180"))
    canvas.drawString(MARGIN, 18, "CS5187 Assignment 1 | XXXX | English translation")
    canvas.drawRightString(WIDTH - MARGIN, 18, f"{doc.page}")
    canvas.restoreState()


def make_table(rows, index):
    # Fractions of the available width. Column layouts follow each original table.
    ratios = [
        [0.22, 0.39, 0.39],
        [0.51, 0.15, 0.16, 0.18],
        [0.43, 0.12, 0.12, 0.10, 0.10, 0.13],
        [0.71, 0.29],
        [0.35, 0.31, 0.34],
        [0.85, 0.15],
        [0.28, 0.36, 0.36],
    ][index]
    cells = [
        [Paragraph(inline(c), STYLES["headcell" if i == 0 else "cell"])
         for c in row]
        for i, row in enumerate(rows)
    ]
    table = Table(cells, colWidths=[CONTENT_WIDTH * r for r in ratios],
                  repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9f0f6")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f7f9fb")]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#c8d2dc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return [Spacer(1, 3), table, Spacer(1, 7)]


def parse_markdown():
    from PIL import Image as PILImage
    lines = SOURCE.read_text().splitlines()
    story = []
    table_index = 0
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line == "<!-- PAGEBREAK -->":
            story.append(PageBreak())
        elif line.startswith("# "):
            story.append(Paragraph(inline(line[2:]), STYLES["title"]))
        elif line.startswith("## "):
            story.append(Paragraph(inline(line[3:]), STYLES["h2"]))
        elif line.startswith("### "):
            story.append(Paragraph(inline(line[4:]), STYLES["h3"]))
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            story.extend(make_table(rows, table_index))
            table_index += 1
            continue
        elif line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            story.append(Paragraph("<br/>".join(escape(x) for x in code), STYLES["code"]))
        elif line.startswith("!["):
            path = ROOT / re.search(r"\]\(([^)]+)\)", line).group(1)
            with PILImage.open(path) as image:
                w, h = image.size
            story.append(Image(str(path), width=CONTENT_WIDTH,
                               height=CONTENT_WIDTH * h / w))
            story.append(Spacer(1, 5))
        elif line.startswith("*") and not line.startswith("**") and line.endswith("*"):
            name = "caption" if line.startswith("*Figure ") else "note"
            story.append(Paragraph(inline(line[1:-1]), STYLES[name]))
        else:
            story.append(Paragraph(inline(line), STYLES["body"]))
        i += 1
    if table_index != 7:
        raise ValueError(f"Expected seven original tables; got {table_index}")
    return story


doc = BaseDocTemplate(
    str(OUTPUT), pagesize=A4,
    title="CS5187 Assignment 1 - Instance Search (English Translation)",
    author="YU XXXX (XXXX)",
    subject="English translation of the report submitted on 20 October 2026",
    leftMargin=MARGIN, rightMargin=MARGIN, topMargin=31, bottomMargin=38,
)
frame = Frame(MARGIN, 38, CONTENT_WIDTH, HEIGHT - 31 - 38,
              leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="report", frames=[frame], onPage=footer)])
doc.build(parse_markdown())
print(OUTPUT)
