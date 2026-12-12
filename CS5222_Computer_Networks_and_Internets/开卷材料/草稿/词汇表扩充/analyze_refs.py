# -*- coding: utf-8 -*-
import re, json, os, collections

BASE = os.path.dirname(os.path.abspath(__file__))

def pages_of(path):
    txt = open(path, encoding="utf-8").read()
    parts = re.split(r"\[\[PAGE (\d+)\]\]", txt)
    return {int(parts[i]): parts[i+1] for i in range(1, len(parts), 2)}

X = pages_of("/tmp/xiti.txt")
Z = pages_of("/tmp/zhishi.txt")
def norm(s): return re.sub(r"\s+", " ", s.lower())

p1 = Z[1]
cut = p1.find("A1 Chapter 1")
P0 = p1[:cut] if cut > 0 else ""
Z_BODY = {1: p1[cut:] if cut > 0 else p1}
for p, t in Z.items():
    if p != 1: Z_BODY[p] = t
Z_TEXT = {p: norm(t) for p, t in Z_BODY.items()}

SEC_PAGE = {}
for p, t in Z.items():
    for m in re.finditer(r"^(A\d{1,2})\b", t, flags=re.M):
        SEC_PAGE.setdefault(m.group(1), p)

# --- 题型索引：逐行解析 ---
lines = [l.strip() for l in P0.split("\n")]
SEC_KEYS = collections.defaultdict(set)
for i, ln in enumerate(lines):
    m = re.search(r"A(\d{1,2})\s*$", ln)
    if not m: continue
    sec = "A" + m.group(1)
    row = ln[:m.start()]
    if not re.search(r"[a-z]", row.lower()):
        j = i - 1
        if j >= 0: row += " " + lines[j]
        k = i + 1
        while k < len(lines) and k <= i + 3 and not re.search(r"A\d{1,2}\s*$", lines[k]):
            row += " " + lines[k]; k += 1
    for w in set(re.findall(r"[a-z][a-z\-']+", row.lower())):
        if len(w) > 2: SEC_KEYS[w].add(sec)

X_TEXT = {p-1: norm(t) for p, t in X.items() if p > 1}
X_HEAD = collections.defaultdict(set)
for p, t in X.items():
    if p == 1: continue
    for line in t.split("\n"):
        if re.match(r"Q-\d\d\s", line.strip()):
            for w in set(re.findall(r"[a-z][a-z\-']+", line.lower())):
                X_HEAD[w].add(p-1)

Z_HEAD = collections.defaultdict(set)
for p, t in Z_BODY.items():
    for line in t.split("\n"):
        if re.match(r"^A\d{1,2}\s", line.strip()):
            for w in set(re.findall(r"[a-z][a-z\-']+", line.lower())):
                Z_HEAD[w].add(p)

def pc(text, ph):
    return len(re.findall(r"(?<![a-z])" + re.escape(ph) + r"(?![a-z])", text))

def variants(word):
    w = re.sub(r"^[^a-z0-9]+", "", word.lower())
    out = [w]
    if " " in w or "-" in w:
        parts = w.replace("-", " ").split()
        out += [" ".join(parts[-2:]), parts[-1], parts[0]]
    if w.endswith("s") and len(w) > 4: out.append(w[:-1])
    return out

def score(word):
    for ph in variants(word):
        zs, ts = {}, {}
        for sec in SEC_KEYS.get(ph, ()):
            pg = SEC_PAGE.get(sec)
            if pg: zs[pg] = zs.get(pg, 0) + 25
        for p, t in Z_TEXT.items():
            n = pc(t, ph)
            if n: zs[p] = zs.get(p, 0) + min(n, 3)
        for p in Z_HEAD.get(ph, ()): zs[p] = zs.get(p, 0) + 6
        for b, t in X_TEXT.items():
            n = pc(t, ph)
            if n: ts[b] = ts.get(b, 0) + min(n, 6)
        for b in X_HEAD.get(ph, ()): ts[b] = ts.get(b, 0) + 8
        if not zs and not ts: continue
        def pick(d):
            if not d: return None
            r = sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))
            return r[0]
        return pick(zs), pick(ts), ph
    return None, None, None

rows = []
for fn in sorted(f for f in os.listdir(BASE) if re.match(r"part\d\.py$", f)):
    ns = {}
    exec(open(os.path.join(BASE, fn), encoding="utf-8").read(), ns)
    rows += ns["ENTRIES"]

seen, out = set(), {}
for e in rows:
    w, pos, cn, note, tag = e[:5]
    k = re.sub(r"^[^a-z0-9#]+", "", w.lower())
    if k in seen or not cn: continue
    seen.add(k)
    z, t, ph = score(w)
    out[k] = {"z": z[0] if z else None, "t": t[0] if t else None}
json.dump(out, open(os.path.join(BASE, "refs.json"), "w"), ensure_ascii=False)
print("entries", len(out), "z", sum(1 for v in out.values() if v["z"]), "t", sum(1 for v in out.values() if v["t"]))
for k in ["appropriate","zoom in","delay","dijkstra","checksum","nat","slotted aloha","tcp","crc","hidden terminal","subnet","bgp","fragmentation","slow start","longest prefix match","mss","ttl","vlan","arp","dhcp","p2p","cookie","routing","ethernet","parity"]:
    print(k, out.get(k))
