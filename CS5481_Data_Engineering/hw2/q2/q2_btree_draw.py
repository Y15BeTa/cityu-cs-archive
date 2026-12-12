#!/usr/bin/env python3
"""Q2 —— 按题面规则模拟 B+ 树（p=3），校验 + 出图。

规则（题面原文）：
  p = 内部节点最多孩子数；每节点最多 p-1 个键
  非根内部节点最少 ceil(p/2) 孩子；非根叶子最少 ceil((p-1)/2) 个键
  separator = 右孩子子树里的最小键
  叶子溢出：排序后左 floor(p/2) 个键，右边剩下的；复制右边最小到父节点
  内部溢出：p+1 个孩子，左 floor((p+1)/2) 个，右边剩下的；提升中间的 separator

用法：cd ~/Documents/CS5481/hw2/q2 && ../../.venv/bin/python q2_btree_draw.py
"""

import copy
from bisect import bisect_right

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

P = 3                              # 阶
MAXK = P - 1                       # 每节点最多键数 = 2
MIN_LEAF_KEYS = -(-(P - 1) // 2)   # ceil((p-1)/2) = 1
MIN_INT_CHILD = -(-P // 2)         # ceil(p/2) = 2
DPI = 130


class Node:
    def __init__(self, leaf=True):
        self.keys = []
        self.children = []
        self.leaf = leaf

    def __repr__(self):
        return f"{'leaf' if self.leaf else 'int '}{self.keys}"


# ---------------- 插入 ----------------
def _split_leaf(node):
    right = Node(leaf=True)
    right.keys = node.keys[P // 2:]          # 左 floor(p/2)=1 个，右边剩下的
    node.keys = node.keys[: P // 2]
    return right.keys[0], right              # 复制右边最小上去


def _split_internal(node):
    m = (P + 1) // 2                         # floor((p+1)/2) = 2
    right = Node(leaf=False)
    right.children = node.children[m:]
    right.keys = node.keys[m:]
    promoted = node.keys[m - 1]              # 中间的 separator 提升
    node.children = node.children[:m]
    node.keys = node.keys[: m - 1]
    return promoted, right


def insert(node, key):
    """返回 (promoted_key, new_right) 或 None（本层没分裂）。"""
    if node.leaf:
        node.keys.insert(bisect_right(node.keys, key), key)
        return _split_leaf(node) if len(node.keys) == P else None

    i = bisect_right(node.keys, key)         # separator 本身在右子树 → 用 right
    res = insert(node.children[i], key)
    if res is None:
        return None
    promoted, new_right = res
    node.keys.insert(i, promoted)
    node.children.insert(i + 1, new_right)
    return _split_internal(node) if len(node.children) == P + 1 else None


def insert_root(root, key):
    res = insert(root, key)
    if res is None:
        return root
    promoted, new_right = res
    new_root = Node(leaf=False)
    new_root.keys, new_root.children = [promoted], [root, new_right]
    return new_root


# ---------------- 校验 ----------------
def subtree_min(node):
    while not node.leaf:
        node = node.children[0]
    return node.keys[0]


def check_separators(node):
    if node.leaf:
        return
    if len(node.children) != len(node.keys) + 1:
        raise AssertionError(f"孩子数 != 键数+1：{node}")
    for idx, child in enumerate(node.children):
        if idx > 0 and node.keys[idx - 1] != subtree_min(child):
            raise AssertionError(f"separator 错误：{node.keys} 第 {idx} 个孩子最小键 {subtree_min(child)}")
        check_separators(child)


def check_occupancy(node, is_root=True):
    if node.leaf:
        lo = MIN_LEAF_KEYS if not is_root else 0
        assert lo <= len(node.keys) <= MAXK, f"叶子占用非法：{node}"
    else:
        if is_root:
            assert len(node.children) >= 2, f"根只有 {len(node.children)} 个孩子"
        else:
            assert MIN_INT_CHILD <= len(node.children) <= P, f"内部孩子数非法：{node}"
        for c in node.children:
            check_occupancy(c, False)


def leaves_in_order(root):
    out, stack = [], [root]
    while stack:
        n = stack.pop(0)
        if n.leaf:
            out.append(n)
        else:
            stack = n.children + stack
    return out


def levels(root):
    out, cur = [], [root]
    while cur:
        out.append(cur)
        cur = [c for n in cur for c in n.children]
    return out


def dump(root, title):
    print(f"\n=== {title} ===")
    for d, lv in enumerate(levels(root), 1):
        print(f"  L{d}: " + " | ".join(str(n.keys) for n in lv))
    print("  leaf chain: " + " -> ".join(str(l.keys) for l in leaves_in_order(root)))


# ---------------- 画图 ----------------
BW, BH = 1.5, 0.52


def collect(node, depth, xs):
    if node.leaf:
        x = xs["next"]
        xs["next"] += BW + 0.6
        xs["items"].append((node, x, depth))
        return x
    child_x = [collect(c, depth + 1, xs) for c in node.children]
    x = sum(child_x) / len(child_x)
    xs["items"].append((node, x, depth))
    return x


def draw(root, title, path, ax=None):
    xs = {"next": 0.0, "items": []}
    collect(root, 0, xs)
    items = xs["items"]
    maxdepth = max(d for _, _, d in items)
    xmax = max(x for _, x, _ in items)

    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(max(7.0, (xmax + BW) * 0.58), 1.9 + maxdepth * 0.85))
    pos = {id(n): (x, d) for n, x, d in items}

    for n, x, d in items:
        if n.leaf:
            continue
        k = len(n.children)
        for i, c in enumerate(n.children):
            cx, cd = pos[id(c)]
            ax.plot([x + (i - (k - 1) / 2) * (BW / (k + 1)), cx],
                    [-d - BH / 2, -cd + BH / 2], color="#666", lw=0.9, zorder=1)

    for n, x, d in items:
        y = -d
        ax.add_patch(mpatches.FancyBboxPatch(
            (x - BW / 2, y - BH / 2), BW, BH, boxstyle="square,pad=0",
            fc="#f7fbff" if not n.leaf else "#ffffff",
            ec="#2f4f7a" if not n.leaf else "#1f6b3a", lw=1.2, zorder=3))
        ax.plot([x, x], [y - BH / 2, y + BH / 2], color="#9bb", lw=1.0, zorder=4)
        for i in range(MAXK):                       # 永远画满 p-1 = 2 格
            cx = x - BW / 2 + BW * (i + 0.5) / MAXK
            ax.text(cx, y, str(n.keys[i]) if i < len(n.keys) else "·",
                    ha="center", va="center", fontsize=11, zorder=5,
                    color="black" if i < len(n.keys) else "#ccc")

    leaves = sorted([it for it in items if it[0].leaf], key=lambda t: t[1])
    for a, b in zip(leaves, leaves[1:]):
        ax.annotate("", xy=(b[1] - BW / 2 - 0.02, -a[2]),
                    xytext=(a[1] + BW / 2 + 0.02, -a[2]),
                    arrowprops=dict(arrowstyle="->", color="#1f6b3a", lw=1.1))

    for d in range(maxdepth + 1):
        ax.text(-1.05, -d, f"L{d + 1}", ha="right", va="center", fontsize=9, color="#888")

    ax.set_xlim(-1.25, xmax + BW / 2 + 0.4)
    ax.set_ylim(-maxdepth - 0.5, 0.55)
    ax.set_title(f"{title}   ({maxdepth + 1} levels, p = {P})", fontsize=11)
    ax.axis("off")

    if own:
        fig.tight_layout()
        fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        print(f"  saved {path}")


def build_given():
    """原图那棵树：3 层，5 片叶子。"""
    root = Node(leaf=False); root.keys = [63]
    n51 = Node(leaf=False); n51.keys = [51]
    l31 = Node(); l31.keys = [31, 44]
    l51 = Node(); l51.keys = [51, 61]
    n51.children = [l31, l51]
    n8795 = Node(leaf=False); n8795.keys = [87, 95]
    l63 = Node(); l63.keys = [63]
    l87 = Node(); l87.keys = [87, 93]
    l95 = Node(); l95.keys = [95, 96]
    n8795.children = [l63, l87, l95]
    root.children = [n51, n8795]
    return root


if __name__ == "__main__":
    print(f"p={P}  最多键={MAXK}  叶子最少键={MIN_LEAF_KEYS}  内部最少孩子={MIN_INT_CHILD}")

    # ---------- (b) ----------
    print("\n########## (b) 空树插入 31,44,51,61,63,87,93,95,96 ##########")
    root, prev, n_lv = Node(leaf=True), 0, 0
    for k in [31, 44, 51, 61, 63, 87, 93, 95, 96]:
        root = insert_root(root, k)
        check_separators(root)
        n_lv = len(levels(root))
        dump(root, f"(b) after {k}  ({n_lv} levels)")
        if n_lv > prev:                      # 层数增加 → 出图
            draw(root, f"(b) after inserting {k}", f"q2_b_after_{k}.png")
            prev = n_lv
    check_occupancy(root)

    # ---------- (c) ----------
    print("\n########## (c) 原图插入 42, 94, 29 ##########")
    root = build_given()
    check_separators(root); check_occupancy(root)
    dump(root, "(c) given")
    for k in [42, 94, 29]:
        before = copy.deepcopy(root)
        root = insert_root(root, k)
        check_separators(root); check_occupancy(root)
        dump(root, f"(c) after {k}")
        draw(root, f"(c) after inserting {k}", f"q2_c_{k}.png")

    # ---------- (c) 三张图合成一览 ----------
    trees = []
    root = build_given()
    for k in [42, 94, 29]:
        root = insert_root(root, k)
        trees.append((k, copy.deepcopy(root)))
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 12))
    for ax, (k, t) in zip(axes, trees):
        draw(t, f"(c) after inserting {k}", None, ax=ax)
    fig.tight_layout()
    fig.savefig("q2_c_all.png", dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  saved q2_c_all.png")

    print("\n全部结构校验通过（separator / 占用 / 层数）。")
