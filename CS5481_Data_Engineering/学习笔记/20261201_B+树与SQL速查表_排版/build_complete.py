#!/usr/bin/env python3
"""Build the reference or companion from the Markdown content source using LaTeX."""
from pathlib import Path
import re, subprocess, shutil, sys
ROOT=Path(__file__).resolve().parent
SOURCE=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT.parent/'CS5481 复习速查表.md'
IS_REFERENCE=SOURCE.name=='CS5481 复习速查表.md'
EXPECTED_PAGES=14 if IS_REFERENCE else 2
OUTPUT=SOURCE.with_suffix('.pdf')
BUILD=Path('/tmp/cs5481-final-audit-20261208')/('reference-build' if IS_REFERENCE else 'companion-build')
BUILD.mkdir(parents=True,exist_ok=True)

def plain(s):
    esc={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','→':r'\ensuremath{\rightarrow}','≥':r'\ensuremath{\ge}','≤':r'\ensuremath{\le}','−':r'\ensuremath{-}','｜':' | ','–':'-','≠':r'\ensuremath{\ne}','×':r'\ensuremath{\times}','≈':r'\ensuremath{\approx}','Ω':r'\ensuremath{\Omega}'}
    return ''.join(esc.get(c,c) for c in s)

def inline(s):
    out=[]
    for t in re.split(r'(\[[^\]]+\]\(#page-\d+\)|\$[^$]+\$|`[^`]+`)',s):
        if (link:=re.fullmatch(r'\[([^\]]+)\]\(#page-(\d+)\)',t)):
            out.append(r'\hyperlink{ref-page-'+link[2]+'}{'+plain(link[1])+'}')
        elif t.startswith('$') and t.endswith('$'):out.append(t)
        elif t.startswith('`'):out.append(r'{\color{accent}\texttt{'+plain(t[1:-1])+'}}')
        else:out.append(plain(t))
    return ''.join(out)

preamble=r'''\documentclass[a4paper,10pt]{article}
\usepackage[top=14mm,bottom=14mm,left=12mm,right=12mm,headheight=12pt,headsep=4mm,footskip=6mm]{geometry}
\usepackage{fontspec,xeCJK,amsmath,amssymb,array,tabularx,colortbl,xcolor,fancyhdr,lastpage,hyperref}
\setmainfont{Menlo}[Scale=0.92]
\setsansfont{Menlo}[Scale=0.92]
\setmonofont{Menlo}[Scale=0.92]
\setCJKmainfont{STHeiti Light.ttc}[Path=/System/Library/Fonts/,FontIndex=1,BoldFont={STHeiti Medium.ttc},BoldFeatures={FontIndex=1}]
\setCJKsansfont{STHeiti Light.ttc}[Path=/System/Library/Fonts/,FontIndex=1,BoldFont={STHeiti Medium.ttc},BoldFeatures={FontIndex=1}]
\setCJKmonofont{STHeiti Light.ttc}[Path=/System/Library/Fonts/,FontIndex=1,BoldFont={STHeiti Medium.ttc},BoldFeatures={FontIndex=1}]
\definecolor{navy}{HTML}{1B4F8A}
\definecolor{accent}{HTML}{1B5699}
\definecolor{pale}{HTML}{DFEAFA}
\definecolor{soft}{HTML}{F2F7FC}
\definecolor{lineblue}{HTML}{DBE7F2}
\definecolor{ink}{HTML}{1A2430}
\definecolor{muted}{HTML}{5D6B79}
\hypersetup{colorlinks=true,urlcolor=accent,linkcolor=accent,pdftitle={CS5481 复习材料},pdfauthor={Personal study reference}}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\fontsize{8}{10}\selectfont\color{navy}CS5481 · Data Engineering · Review}
\fancyhead[R]{\fontsize{8}{10}\selectfont\color{muted}2026-12-08}
\fancyfoot[L]{\fontsize{8}{10}\selectfont\color{muted}复习自用 · 本课闭卷}
\fancyfoot[R]{\fontsize{8}{10}\selectfont\color{navy}\thepage\,/\,\pageref*{LastPage}}
\renewcommand{\headrulewidth}{0.5pt}
\renewcommand{\footrulewidth}{0.3pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setlength{\emergencystretch}{2em}
\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.28}
\arrayrulecolor{lineblue}
\newcommand{\ptitle}[1]{{\fontsize{18}{23}\selectfont\bfseries\color{navy}#1}\par\vspace{2pt}}
\newcommand{\stitle}[1]{\par\vspace{4pt}{\fontsize{11.5}{15}\selectfont\bfseries\color{navy}#1}\par\vspace{2pt}}
\newcommand{\smallnote}[1]{{\fontsize{8}{10.5}\selectfont\color{muted}#1\par}}
\begin{document}\color{ink}\fontsize{10}{13.2}\selectfont\raggedright
'''
tex=[preamble]
assert not any(c<32 and c not in (9,10) for c in SOURCE.read_bytes()), 'Unexpected source control character'
lines=SOURCE.read_text().splitlines(); i=0; page_index=1; memory_group=False
if not IS_REFERENCE:
    tex.append(r'\fontsize{9.6}{12.6}\selectfont\setlength{\parskip}{2.8pt}\renewcommand{\arraystretch}{1.16}')
while i<len(lines):
    line=lines[i].strip(); i+=1
    if not line:continue
    if line=='<!-- PAGEBREAK -->':
        if memory_group:
            tex.append(r'\endgroup');memory_group=False
        tex.append(r'\newpage');page_index+=1
        if IS_REFERENCE and page_index==EXPECTED_PAGES:
            memory_group=True
            tex.append(r'\begingroup\fontsize{10}{13.2}\selectfont\setlength{\parskip}{1.8pt}\renewcommand{\arraystretch}{1.12}')
            tex.append(r'\renewcommand{\stitle}[1]{\par\vspace{2pt}{\fontsize{11}{14}\selectfont\bfseries\color{navy}#1}\par\vspace{1pt}}')
        if (IS_REFERENCE and 5<=page_index<EXPECTED_PAGES) or not IS_REFERENCE:
            memory_group=True
            tex.append(r'\begingroup\fontsize{9.6}{12.6}\selectfont\setlength{\parskip}{2.8pt}\renewcommand{\arraystretch}{1.16}')
            tex.append(r'\renewcommand{\stitle}[1]{\par\vspace{3pt}{\fontsize{11}{14}\selectfont\bfseries\color{navy}#1}\par\vspace{1.5pt}}')
        continue
    if line.startswith(('<!--','<a id="page-')):continue
    if line=='$$':
        formula=[]
        while i<len(lines) and lines[i].strip()!='$$':formula.append(lines[i]);i+=1
        i+=1
        tex.append(r'\['+' '.join(formula)+r'\]');continue
    if line.startswith('# '):
        tex.append(r'\hypertarget{ref-page-'+str(page_index)+r'}{}\pdfbookmark[0]{'+plain(line[2:])+r'}{bookmark-'+str(page_index)+'}')
        tex.append(r'\ptitle{'+inline(line[2:])+'}');continue
    if line.startswith('## '):tex.append(r'\stitle{'+inline(line[3:])+'}');continue
    if line.startswith('```'):
        code=[]
        while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
        i+=1
        tex.append(r'\par\begingroup\setlength{\fboxsep}{6pt}\noindent\colorbox{soft}{\parbox{\dimexpr\linewidth-12pt}{\fontsize{9}{12}\selectfont\ttfamily\raggedright')
        for n,c in enumerate(code):
            tex.append(r'\strut '+plain(c).replace(' ',r'\ ')+(r'\\' if n<len(code)-1 else ''))
        tex.append(r'}}\endgroup\par');continue
    if line.startswith('|'):
        rows=[]
        while True:
            cells=[]; cell=''
            for token in re.split(r'(`[^`]*`|\$[^$]*\$)',line.strip('|')):
                if token.startswith(('`','$')):cell+=token
                else:
                    chunks=token.split('|');cell+=chunks[0]
                    for chunk in chunks[1:]:cells.append(cell.strip());cell=chunk
            cells.append(cell.strip())
            if not all(re.fullmatch(r'[-: ]+',x) for x in cells):rows.append(cells)
            if i>=len(lines) or not lines[i].strip().startswith('|'):break
            line=lines[i].strip();i+=1
        n=len(rows[0])
        assert all(len(row)==n for row in rows),(page_index,rows)
        specs={6:r'>{\raggedright\arraybackslash}p{36mm}>{\raggedright\arraybackslash}p{32mm}>{\raggedright\arraybackslash}p{19mm}*{3}{>{\raggedright\arraybackslash}X}',3:r'>{\raggedright\arraybackslash}p{36mm}>{\raggedright\arraybackslash}p{50mm}>{\raggedright\arraybackslash}X',2:r'>{\raggedright\arraybackslash}p{44mm}>{\raggedright\arraybackslash}X'}
        if n==4:
            specs[4]=r'>{\raggedright\arraybackslash}p{30mm}>{\raggedright\arraybackslash}p{44mm}>{\centering\arraybackslash}p{65mm}>{\centering\arraybackslash}X'
        if IS_REFERENCE and page_index==EXPECTED_PAGES and n==3:
            specs[3]=r'>{\raggedright\arraybackslash}p{54mm}>{\raggedright\arraybackslash}p{30mm}>{\raggedright\arraybackslash}X'
        if (IS_REFERENCE and 5<=page_index<EXPECTED_PAGES) or not IS_REFERENCE:
            specs[2]=r'>{\raggedright\arraybackslash}p{40mm}>{\raggedright\arraybackslash}X'
            specs[3]=r'>{\raggedright\arraybackslash}p{32mm}>{\raggedright\arraybackslash}p{74mm}>{\raggedright\arraybackslash}X'
        if IS_REFERENCE and page_index==1 and n==3:
            specs[3]=r'>{\centering\arraybackslash}p{12mm}>{\raggedright\arraybackslash}p{57mm}>{\raggedright\arraybackslash}X'
        table_size=r'\fontsize{9.2}{12.2}\selectfont' if (IS_REFERENCE and page_index==EXPECTED_PAGES) else r'\fontsize{9}{12}\selectfont'
        if (IS_REFERENCE and 5<=page_index<EXPECTED_PAGES) or not IS_REFERENCE:table_size=r'\fontsize{9.2}{12.2}\selectfont'
        tex.append(r'\par\begingroup'+table_size+r'\begin{tabularx}{\linewidth}{'+specs[n]+'}')
        for k,row in enumerate(rows):
            if k==0:
                tex.append(r'\rowcolor{pale} '+' & '.join(r'\multicolumn{1}{c}{\color{navy}\bfseries '+inline(x)+'}' for x in row)+r' \\')
            else:
                if k%2:tex.append(r'\rowcolor{soft}')
                tex.append(' & '.join(inline(x) for x in row)+r' \\ \hline')
        tex.append(r'\end{tabularx}\endgroup\par');continue
    if line.startswith(('CS5481','依据：','L8 p31')):tex.append(r'\smallnote{'+inline(line)+'}')
    else:tex.append(inline(line)+r'\par')
if memory_group:tex.append(r'\endgroup')
tex.append(r'\end{document}')
(BUILD/'complete.tex').write_text('\n'.join(tex))
subprocess.run(['tectonic','--keep-logs','--outdir',str(BUILD),str(BUILD/'complete.tex')],check=True)
from pypdf import PdfReader
built=BUILD/'complete.pdf'
r=PdfReader(built)
assert len(r.pages)==EXPECTED_PAGES,f'Expected {EXPECTED_PAGES} pages, got {len(r.pages)}'
text=re.sub(r'\s+','', ''.join(p.extract_text() or '' for p in r.pages))
for phrase in ([] if not IS_REFERENCE else ['COUNT(a.aid)','为什么分组两列','Regex','re.fullmatch','counterexample','Randomizedresponse','BM25','Normalization','NOTEXISTS','Localdepth','content-basedrecommendation','collaborativefiltering','coldstart','completeness','Accuracy','Precision','Recall','F1-score','Bloomfilter','Perplexity','OLTP','BETWEEN']):
    assert phrase in text,phrase
log=(BUILD/'complete.log').read_text()
assert not re.search(r'Overfull|Missing character',log), 'PDF layout or missing glyph error'
for index,page in enumerate(r.pages,1):
    assert f'{index}/{EXPECTED_PAGES}' in re.sub(r'\s+','',page.extract_text() or ''), 'Incorrect page footer'
shutil.copy2(built,OUTPUT)
print('OUTPUT:',OUTPUT,'PAGES:',len(r.pages))
