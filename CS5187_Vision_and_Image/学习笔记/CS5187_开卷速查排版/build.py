#!/usr/bin/env python3
"""Build the sole Markdown content source with real LaTeX (Tectonic)."""
from pathlib import Path
import re, subprocess, shutil
from pypdf import PdfWriter, Transformation
from pypdf.generic import ArrayObject, FloatObject, NameObject
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'CS5187_开卷速查_源稿.md'
OUTPUT=ROOT.parents[1]/'开卷材料/CS5187_知识点汇编.pdf'
DRAFT=OUTPUT.parent/'草稿/CS5187_知识点汇编_无装订边.pdf'
# Match the current print copy: 96.5% scale with its existing print inset.
PRINT_MATRIX=(0.965, 0, 0, 0.965, 12.876378, 2.83464567)

def plain(s):
    esc={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    return ''.join(esc.get(c,c) for c in s)

def inline(s):
    tokens=re.split(r'(\$[^$]+\$|\*\*.+?\*\*|`[^`]+`)',s)
    out=[]
    for t in tokens:
        if t.startswith('$') and t.endswith('$'):out.append(t)
        elif t.startswith('**'):
            key=t[2:-2]; value=r'\textbf{'+inline(key)+'}'
            out.append(r'{\color{danger}'+value+'}' if any(w in key for w in ['非整数','独立','满列秩','仅当','向上取整','易错']) else value)
        elif t.startswith('`'):out.append(r'\texttt{'+plain(t[1:-1])+'}')
        else:out.append(plain(t))
    return ''.join(out)

NAV=[('Harris / eigenvalue / rank','角点、判据、特征值',1),('convolution / LoG / Canny / aliasing','滤波、边缘、采样',2),('LBP / histogram / co-occurrence','颜色与纹理',3),('CNN / pooling / receptive field','尺寸、参数、感受野',4),('SIFT / scale / BoW / ratio','局部特征与检索',5),('homography / RANSAC / warping','变换、插值、鲁棒拟合',6),('camera / K / R / t / vanishing','相机投影与消失点',7),('stereo / E / F / SfM','对极、校正、重建',8),('LK / affine motion / illumination','光流与两种仿射模型',9),('median / Nyquist / color match','滤波与颜色补充',10),('BatchNorm / dropout / DLT','训练、矩阵与单应模板',11),('eight-point / triangulation / NCC','双目估计与匹配模板',12),('backprop / LSTM / attention','反传、网络结构比较',13),('poster / single-view / proof','单目测高、几何证明',14),('FCN / R-CNN / integral / cascade','范围待核与历史附录',15),('CLIP / contrastive / zero-shot','Week13 待核图文专题',16),('DDPM / diffusion / flow / video','Week13 待核生成专题',17)]
COV=[('Filtering p2–14','卡 2、补卡 A','基础公式、性质、中值与边界'),('Edges p15–24','卡 2','Sobel、导数、LoG、Canny'),('Sampling p25–27','卡 2、5、补卡 A','Nyquist、金字塔、插值'),('Color/Texture p28–35','卡 3、补卡 A','LBP、共生、直方图、filter bank'),('CNN p36–44','卡 4、补卡 B/D','尺寸/参数/RF；反传见补卡D'),('Segmentation p45–52','附录','简表；范围冲突待核'),('Corners/Blobs p53–64','卡 1、5','Harris 与多尺度极值'),('SIFT p65–73','卡 5','流程、描述子、不变性条件'),('BoW p74–82','卡 5、补卡 A','TF-IDF、倒排、空间金字塔'),('Transform p83–92','卡 6、补卡 B','DOF、DLT、线/无穷远点'),('Camera p93–103','卡 7、补卡 B','投影、内外参、中心/消失点'),('Stereo/SfM p104–112','卡 8、补卡 C','E/F、校正、八点法、BA'),('Flow p113–120','卡 9','LK、迭代、仿射运动/光照')]

def table(rows,widths):
    spec='|'.join('>{\\raggedright\\arraybackslash}p{'+w+'}' for w in widths)
    r=[r'\begingroup\tablefont\setlength{\tabcolsep}{2pt}\renewcommand{\arraystretch}{1.08}',r'\arrayrulecolor{tableline}\setlength{\arrayrulewidth}{0.3pt}',r'\begin{tabular}{'+spec+'}']
    for i,row in enumerate(rows):
        r.append((r'\rowcolor{tagfill}' if i==0 else '')+' & '.join(row)+r' \\ \noalign{\color{tableline}\hrule height 0.45pt}')
    r.extend([r'\end{tabular}\endgroup'])
    return '\n'.join(r)

sections=re.split(r'^## ',SOURCE.read_text(),flags=re.M)[1:]
coverage_index=next(i for i,s in enumerate(sections) if s.startswith('覆盖核对'))
tex=[r'''\documentclass[a4paper,landscape,10pt]{article}
\usepackage[top=12mm,bottom=11mm,left=10mm,right=10mm,headheight=20pt,headsep=4mm,footskip=6mm]{geometry}
\usepackage{fontspec,xeCJK,amsmath,amssymb,multicol,xcolor,enumitem,needspace,booktabs,array,fancyhdr,lastpage,hyperref,graphicx,colortbl}
\setmainfont{Times New Roman}
\setCJKmainfont{Songti SC}[BoldFont={Heiti SC Medium}]
\setsansfont{Heiti SC}
\setCJKsansfont{Heiti SC Light}[BoldFont={Heiti SC Medium}]
% Single style definitions shared by every section, table and navigation element.
\newcommand{\bodyfont}{\rmfamily\fontsize{10}{13.0}\selectfont}
\newcommand{\tablefont}{\sffamily\fontsize{8.6}{10.6}\selectfont}
\newcommand{\sourcefont}{\sffamily\fontsize{8.3}{10.2}\selectfont}
\newcommand{\runningfont}{\sffamily\fontsize{8.5}{10}\selectfont}
\definecolor{navy}{HTML}{1B4F8A}
\definecolor{titlefill}{HTML}{DCE9F7}
\definecolor{danger}{HTML}{B03A2E}
\definecolor{ink}{HTML}{1A2430}
\definecolor{rulegray}{HTML}{5D6B79}
\definecolor{tagfill}{HTML}{F2F7FC}
\definecolor{tableline}{HTML}{C9D7E5}
\hypersetup{colorlinks=true,linkcolor=navy,urlcolor=navy,pdftitle={CS5187 开卷速查 V5 宋黑统一稿},pdfauthor={Personal study reference}}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\runningfont\color{navy}\textbf{CS5187}\quad 开卷速查}
\fancyhead[R]{\runningfont V5 宋黑统一稿 · 2026-12-03}
\fancyfoot[L]{\runningfont\color{rulegray}关键词定位 → 核对条件 → 代入与自检}
\fancyfoot[C]{\runningfont\thepage\,/\,\pageref*{LastPage}}
\renewcommand{\footrulewidth}{0.45pt}
\renewcommand{\footrule}{\hbox to\headwidth{\color{tableline}\leaders\hrule height \footrulewidth\hfill}}
\renewcommand{\headrulewidth}{0.45pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{tableline}\leaders\hrule height \headrulewidth\hfill}}
\setlength{\parindent}{0pt}\setlength{\parskip}{2.8pt}
\setlength{\columnsep}{5.5mm}\setlength{\columnseprule}{0.2pt}
\def\columnseprulecolor{\color{tableline}}
\setlist[itemize]{leftmargin=1.2em,itemsep=1.2pt,topsep=2pt,parsep=0pt}
\setlist[enumerate]{leftmargin=1.5em,itemsep=1.2pt,topsep=2pt,parsep=0pt}
\setlength{\emergencystretch}{2em}
\newcommand{\cardtitle}[1]{\par\needspace{8\baselineskip}\vspace{4pt}\noindent\colorbox{titlefill}{\parbox{\dimexpr\linewidth-2\fboxsep}{\vspace{2pt}\color{navy}\sffamily\fontsize{11}{13}\selectfont\textbf{#1}\vspace{2pt}}}\par\vspace{2pt}}
\newcommand{\subhead}[2]{\par\needspace{3\baselineskip}\vspace{3pt}{\color{#1}\sffamily\bfseries\fontsize{10.4}{13}\selectfont #2}\par\vspace{1pt}}
\newcommand{\quicklabel}[1]{{\setlength{\fboxsep}{1.6pt}\colorbox{tagfill}{\color{navy}\sffamily\bfseries\fontsize{8.4}{10}\selectfont #1}}\nobreak\hspace{0.35em}}
\begin{document}\color{ink}\bodyfont
\setlength{\abovedisplayskip}{3pt}\setlength{\belowdisplayskip}{3pt}
\begin{multicols*}{3}\raggedcolumns\raggedright
\clubpenalty=8000\widowpenalty=8000\displaywidowpenalty=2000
''']
for idx,section in enumerate(sections):
    title,body=section.split('\n',1)
    tex.append(r'\cardtitle{'+inline(title)+'}')
    tex.append(r'\phantomsection\label{card'+str(idx)+'}')
    tex.append(r'\pdfbookmark[0]{'+plain(title)+'}{bookmark'+str(idx)+'}')
    cols=False
    lines=body.splitlines();i=0;env=None
    def close():
        global env
        if env:tex.append(r'\end{'+env+'}');env=None
    while i<len(lines):
        line=lines[i].strip();i+=1
        if not line:continue
        if line.startswith('<!--'):
            close()
            diagram=re.fullmatch(r'<!-- diagram:([a-z_]+) -->',line)
            if diagram:
                tex.append(r'\par\noindent\includegraphics[width=\linewidth]{figures/'+diagram.group(1)+r'.pdf}\par')
                continue
            if line=='<!-- wide -->' and cols:
                tex.append(r'\end{multicols}');cols=False
            elif line=='<!-- navigation -->':
                rows=[[r'\textbf{English / 关键词}',r'\textbf{查什么}',r'\textbf{页}']]
                for en,cn,n in NAV:rows.append([plain(en),plain(cn),r'\hyperref[card'+str(n)+r']{\pageref*{card'+str(n)+'}}'])
                rows.append(['Coverage / 范围核对','主题覆盖与未收入内容',r'\hyperref[card'+str(coverage_index)+r']{\pageref*{card'+str(coverage_index)+'}}'])
                tex.append(table(rows,['40mm','34mm','6mm']))
            elif line=='<!-- coverage -->':
                rows=[[r'\textbf{Revision 段}',r'\textbf{本版入口}',r'\textbf{覆盖程度}']]
                rows.extend([[plain(x) for x in row] for row in COV]);tex.append(table(rows,['29mm','18mm','33mm']))
            continue
        if line=='$$':
            close();math=[]
            while i<len(lines) and lines[i].strip()!='$$':math.append(lines[i]);i+=1
            i+=1
            tex.append('\\[\n'+'\n'.join(math)+'\n\\]');continue
        if line.startswith('### '):
            close();h=line[4:];color='danger' if '易错' in h else 'navy'
            tex.append(r'\subhead{'+color+'}{'+inline(h)+'}');continue
        if line.startswith('>'):line=line.lstrip('> ')
        m=re.match(r'^(\d+)\. (.*)',line)
        typ='enumerate' if m else ('itemize' if line.startswith('- ') else None)
        if typ:
            if env!=typ:
                close();env=typ
                tex.append(r'\begin{'+env+'}'+('[start='+m.group(1)+']' if m else ''))
            tex.append(r'\item '+inline(m.group(2) if m else line[2:]))
        else:
            close()
            if line.startswith('来源：') or line.startswith('整合来源：'):tex.append(r'{\sourcefont\color{rulegray} '+inline(line)+r'\par}')
            else:
                tagged=re.match(r'^【([^】]+)】\s*(.*)',line)
                if tagged:
                    tex.append(r'\quicklabel{'+plain(tagged.group(1))+'}'+inline(tagged.group(2))+r'\par')
                else:tex.append(inline(line)+r'\par')
    close()
    if cols:tex.append(r'\end{multicols}')
tex.append(r'\end{multicols*}\end{document}')
(ROOT/'main.tex').write_text('\n'.join(tex))
subprocess.run(['tectonic','--keep-logs','--keep-intermediates','main.tex'],cwd=ROOT,check=True)
OUTPUT.parent.mkdir(exist_ok=True)
DRAFT.parent.mkdir(exist_ok=True)
shutil.copy2(ROOT/'main.pdf',DRAFT)
writer=PdfWriter(clone_from=str(ROOT/'main.pdf'))
for page in writer.pages:
    page.add_transformation(Transformation(PRINT_MATRIX))
    annotations=page.get('/Annots')
    if annotations:
        for reference in annotations.get_object():
            annotation=reference.get_object()
            if '/Rect' in annotation:
                x0,y0,x1,y1=map(float,annotation['/Rect'])
                scale,_,_,_,dx,dy=PRINT_MATRIX
                annotation[NameObject('/Rect')]=ArrayObject([
                    FloatObject(scale*x0+dx),FloatObject(scale*y0+dy),
                    FloatObject(scale*x1+dx),FloatObject(scale*y1+dy)])
with OUTPUT.open('wb') as handle:
    writer.write(handle)
print('OUTPUT',OUTPUT)
print('DRAFT',DRAFT)
