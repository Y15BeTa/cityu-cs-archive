
"""重新生成「状态依赖」卡片。集成完成或有新合并后跑一次即可。

用法:
  PYTHONSAFEPATH=1 python3 剪辑/regen_state_cards.py
"""
import json, re, subprocess, pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path("/Users/user/Documents/CS5351/Project")
REPO = ROOT / "PaperTrace"
OUT  = ROOT / "demo视频制作/素材/卡片"
MENLO="/System/Library/Fonts/Menlo.ttc"
def F(s,b=False): return ImageFont.truetype(MENLO,s,index=1 if b else 0)
BG=(11,15,20); FG=(238,242,247); DIM=(150,162,176); ACC=(120,200,255); OK=(126,214,160); BAD=(255,120,120); WARN=(255,176,92)
W,H=1920,1080

def gh(args):
    out = subprocess.run(["gh"]+args, cwd=REPO, capture_output=True, text=True)
    return out.stdout if out.returncode==0 else ""

def fetch_state():
    head = gh(["api","repos/537Lab/PaperTrace/commits/main","--jq",".sha"]).strip()[:8]
    checks = json.loads(gh(["api",f"repos/537Lab/PaperTrace/commits/main/check-runs","--jq",
                            "[.check_runs[] | {name:.name, conclusion:.conclusion, status:.status}]"]) or "[]")
    required = json.loads(gh(["api","repos/537Lab/PaperTrace/branches/main","--jq",
                              ".protection.required_status_checks.contexts"]) or "[]")
    return head, checks, required

def frame(title, sub):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle([0,0,12,H], fill=ACC)
    d.text((70,66), title, font=F(44,True), fill=FG)
    if sub: d.text((70,132), sub, font=F(21), fill=DIM)
    d.line((70,190,1850,190), fill=(52,64,80), width=2)
    return im,d

def regen_n14(head, checks, required):
    order=["test-approval","static-analysis","schema","ai-use-log","semantic-evaluation","regression"]
    by={c["name"]:c for c in checks}
    rows=[]
    for name in order:
        c=by.get(name)
        if not c: st,col="NOT RUN",DIM
        elif c["conclusion"]=="success": st,col="PASS",OK
        elif c["conclusion"]=="failure": st,col="FAIL",BAD
        else: st,col=str(c["status"] or "pending").upper(),WARN
        rows.append((name, st, col, "required" if name in required else "not required yet"))
    npass=sum(1 for r in rows if r[1]=="PASS"); nfail=len(rows)-npass
    im,d=frame(f"Six blocking checks, actual status on main ({head})",
               f"{npass} pass, {nfail} not passing. We show the board as it is.")
    y=250
    for name,st,col,req in rows:
        d.rounded_rectangle([70,y,1850,y+92], radius=14, fill=(22,28,36), outline=(52,64,80), width=1)
        d.text((110,y+30), name, font=F(30,True), fill=FG)
        d.text((900,y+30), st, font=F(30,True), fill=col)
        d.text((1400,y+32), req, font=F(22), fill=DIM)
        y+=108
    d.text((70,918), f"{len(required)} required status checks on main; {6-len(required)} implemented but not required.", font=F(24), fill=WARN)
    d.text((70,952), "regression runs as a separate job and is not a required check.", font=F(22), fill=DIM)
    im.save(OUT/"N14_six_gates.png"); print("N14 ->", npass, "pass /", nfail, "not passing; required:", len(required))

def regen_n16():
    tm=(REPO/"docs/architecture/trace-matrix.md")
    text=tm.read_text(encoding="utf-8", errors="ignore") if (REPO/"docs").exists() else ""
    if not text:
        r=subprocess.run(["git","show","origin/main:docs/architecture/trace-matrix.md"], cwd=REPO, capture_output=True, text=True)
        text=r.stdout
    row=next((l for l in text.split("\n") if l.startswith("| FR-D-03")), "")
    cells=[c.strip() for c in row.strip().strip("|").split("|")] if row else []
    test_col = cells[3] if len(cells)>3 else ""
    status="planned, not passed" if re.search(r"^\s*P\b|\bP T-", test_col) else "evidence recorded"
    test_name = (re.search(r"(T-[A-Z]+-\d+)", test_col).group(1) if re.search(r"(T-[A-Z]+-\d+)", test_col) else "T-D-03")
    labels=[("requirement","FR-D-03"),
            ("enforcing component", cells[2] if len(cells)>2 else "D call plan + B transport"),
            ("test", test_name),
            ("evidence","unexpected outbound attempts = 0"),
            ("status", status)]
    im,d=frame("One requirement, one ledger of evidence","Traceability is a row you can follow, not a diagram you can admire.")
    y=250
    for k,v in labels:
        d.rounded_rectangle([70,y,1850,y+110], radius=14, outline=(70,82,100), width=2)
        d.text((110,y+20), k, font=F(22), fill=DIM)
        d.text((110,y+52), v[:110], font=F(28 if len(v)>40 else 30,True), fill=(WARN if k=="status" else FG))
        y+=130
    im.save(OUT/"N16_trace_row.png"); print("N16 -> status:", status)

if __name__=="__main__":
    head, checks, required = fetch_state()
    print("main:", head, "| checks:", len(checks), "| required:", required)
    if checks: regen_n14(head, checks, required)
    regen_n16()
