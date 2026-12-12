#!/usr/bin/env python3
"""Build the four-page reference from the Markdown content source using LaTeX."""
from pathlib import Path
import re, subprocess, shutil
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'20261201_B+树与SQL速查表.md'
OUTPUT=SOURCE.with_suffix('.pdf')
Path('/tmp/cs5481-quickref-20261201').mkdir(parents=True,exist_ok=True)

def plain(s):
    esc={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','→':r'\ensuremath{\rightarrow}','≥':r'\ensuremath{\ge}','≤':r'\ensuremath{\le}','−':r'\ensuremath{-}','｜':' | ','–':'-'}
    return ''.join(esc.get(c,c) for c in s)

def inline(s):
    out=[]
    for t in re.split(r'(\$[^$]+\$|`[^`]+`)',s):
        if t.startswith('$') and t.endswith('$'):out.append(t)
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
\hypersetup{colorlinks=true,urlcolor=accent,linkcolor=accent,pdftitle={CS5481 B+树、SQL、Regex与必背英文四页速查表},pdfauthor={Personal study reference}}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\fontsize{8}{10}\selectfont\color{navy}CS5481 · B+ / SQL / Regex / Key terms}
\fancyhead[R]{\fontsize{8}{10}\selectfont\color{muted}2026-12-03}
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
lines=SOURCE.read_text().splitlines(); i=0; page_index=1; memory_group=False
while i<len(lines):
    line=lines[i].strip(); i+=1
    if not line:continue
    if line=='<!-- PAGEBREAK -->':
        tex.append(r'\newpage');page_index+=1
        if page_index==4:
            memory_group=True
            tex.append(r'\begingroup\fontsize{10}{13.2}\selectfont\setlength{\parskip}{1.8pt}\renewcommand{\arraystretch}{1.12}')
            tex.append(r'\renewcommand{\stitle}[1]{\par\vspace{2pt}{\fontsize{11}{14}\selectfont\bfseries\color{navy}#1}\par\vspace{1pt}}')
        continue
    if line.startswith('<!--'):continue
    if line.startswith('# '):tex.append(r'\ptitle{'+inline(line[2:])+'}');continue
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
            cells=[x.strip() for x in re.split(r'\|(?=(?:[^`]*`[^`]*`)*[^`]*$)',line.strip('|'))]
            if not all(re.fullmatch(r'[-: ]+',x) for x in cells):rows.append(cells)
            if i>=len(lines) or not lines[i].strip().startswith('|'):break
            line=lines[i].strip();i+=1
        n=len(rows[0])
        specs={6:r'>{\raggedright\arraybackslash}p{36mm}>{\raggedright\arraybackslash}p{32mm}>{\raggedright\arraybackslash}p{19mm}*{3}{>{\raggedright\arraybackslash}X}',3:r'>{\raggedright\arraybackslash}p{36mm}>{\raggedright\arraybackslash}p{50mm}>{\raggedright\arraybackslash}X',2:r'>{\raggedright\arraybackslash}p{44mm}>{\raggedright\arraybackslash}X'}
        if n==4:
            specs[4]=r'>{\raggedright\arraybackslash}p{30mm}>{\raggedright\arraybackslash}p{44mm}>{\centering\arraybackslash}p{65mm}>{\centering\arraybackslash}X'
        if page_index==4 and n==3:
            specs[3]=r'>{\raggedright\arraybackslash}p{54mm}>{\raggedright\arraybackslash}p{30mm}>{\raggedright\arraybackslash}X'
        table_size=r'\fontsize{9.2}{12.2}\selectfont' if page_index==4 else r'\fontsize{9}{12}\selectfont'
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
(ROOT/'main.tex').write_text('\n'.join(tex))
subprocess.run(['tectonic','--keep-logs','--outdir','/tmp/cs5481-quickref-20261201',str(ROOT/'main.tex')],check=True)
from pypdf import PdfReader
built=Path('/tmp/cs5481-quickref-20261201/main.pdf')
r=PdfReader(built)
assert len(r.pages)==4,f'Expected 4 pages, got {len(r.pages)}'
text=re.sub(r'\s+','', ''.join(p.extract_text() or '' for p in r.pages))
for phrase in ['COUNT(a.aid)','为什么分组两列','Regex','re.fullmatch','counterexample','content-basedrecommendation','collaborativefiltering','coldstart','completeness','Accuracy','Precision','Recall','F1-score']:
    assert phrase in text,phrase
shutil.copy2(built,OUTPUT)
print('OUTPUT:',OUTPUT,'PAGES:',len(r.pages))
