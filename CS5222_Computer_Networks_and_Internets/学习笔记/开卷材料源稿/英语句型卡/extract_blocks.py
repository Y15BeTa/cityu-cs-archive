import re, json, pathlib, sys
src = pathlib.Path(sys.argv[1]).read_text()
body = src.split("</style></head><body>")[1].rsplit("</body></html>")[0]
pages = re.findall(r'<div class="page">(.*?)<div class="foot">.*?</div>\s*</div>', body, re.S)
out = []
for pi, p in enumerate(pages, 1):
    h1 = re.search(r'<h1>.*?</h1>', p, re.S).group(0)
    meta = re.search(r'<p class="meta">.*?</p>', p, re.S).group(0)
    cols = re.search(r'<div class="cols">(.*)</div>\s*$', p, re.S).group(1)
    parts = re.split(r'(?=<h2>)', cols)
    parts = [x for x in parts if x.strip()]
    blocks = []
    for bi, b in enumerate(parts):
        blocks.append({"id": "p%d-b%d" % (pi, bi), "html": b.strip()})
    out.append({"page": pi, "h1": h1, "meta": meta, "blocks": blocks})
pathlib.Path("/tmp/blocks.json").write_text(json.dumps(out, ensure_ascii=False))
for pg in out:
    print("page", pg["page"], "blocks", len(pg["blocks"]), [b["id"] for b in pg["blocks"]])