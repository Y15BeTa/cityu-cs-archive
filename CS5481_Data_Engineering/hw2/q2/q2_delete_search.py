#!/usr/bin/env python3
"""Q2(d) —— 从 (b) 的最终树出发，搜索「最少的删除次数」把树压到正好 2 层。

删除规则（严格按题面）：
  1. 下溢时先向【左】兄弟借；左兄弟不在最少占用以上才试【右】兄弟
  2. 都借不到 → 与左兄弟合并（没有左兄弟则与右兄弟合并）
  3. 兄弟必须同父
  4. 内部节点递归套用同样的规则
  5. 根只剩一个孩子 → 用该孩子替代根

搜索：按删除次数 BFS + 状态去重；第一次出现 2 层树的那一层就是最少次数。
"""

import copy
from bisect import bisect_right
from pathlib import Path

P = 3
MAXK = P - 1
MIN_LEAF_KEYS = -(-(P - 1) // 2)   # 1
MIN_INT_CHILD = -(-P // 2)         # 2

EVENTS = []                        # 本次删除发生了哪些事（写作业用）


class Node:
    __slots__ = ("keys", "children", "leaf")

    def __init__(self, leaf=True):
        self.keys, self.children, self.leaf = [], [], leaf


# ---------------- 基础 ----------------
def subtree_min(node):
    while not node.leaf:
        node = node.children[0]
    return node.keys[0]


def levels(root):
    out, cur = [], [root]
    while cur:
        out.append(cur)
        cur = [c for n in cur for c in n.children]
    return out


def height(root):
    return len(levels(root))


def count_nodes(node):
    return 1 + sum(count_nodes(c) for c in node.children)


def leaf_chain(root):
    out, stack = [], [root]
    while stack:
        n = stack.pop(0)
        if n.leaf:
            out.append(n)
        else:
            stack = n.children + stack
    return out


def freeze(node):
    if node.leaf:
        return ("L", tuple(node.keys))
    return ("I", tuple(node.keys), tuple(freeze(c) for c in node.children))


def underfull(n):
    return len(n.keys) <= 0 if n.leaf else len(n.children) < MIN_INT_CHILD


def check(root):
    """separator / 占用 / 叶子链有序，全部断言。"""
    def walk(n, lo, hi):
        if n.leaf:
            assert n.keys, "空叶子"
            assert MIN_LEAF_KEYS <= len(n.keys) <= MAXK, f"叶子占用非法 {n.keys}"
            assert all(lo is None or k >= lo for k in n.keys), f"叶子越界 {n.keys}"
            assert all(hi is None or k < hi for k in n.keys), f"叶子越界 {n.keys}"
            return
        assert MIN_INT_CHILD <= len(n.children) <= P, f"内部孩子数非法 {n.keys}"
        assert len(n.keys) == len(n.children) - 1, "键数 != 孩子数-1"
        for i, c in enumerate(n.children):
            if i > 0:
                assert n.keys[i - 1] == subtree_min(c), "separator 错误"
            walk(c, n.keys[i - 1] if i else lo, n.keys[i] if i < len(n.keys) else hi)

    if not root.leaf:
        assert len(root.children) >= 2, "根只有一个孩子"
    walk(root, None, None)
    flat = [k for n in leaf_chain(root) for k in n.keys]
    assert flat == sorted(flat), "叶子链无序"


# ---------------- 删除 ----------------
def _borrow(parent, i):
    """先左后右；返回 True 表示借成功。"""
    node = parent.children[i]

    if i - 1 >= 0:                                   # 左兄弟
        left = parent.children[i - 1]
        if (left.leaf and len(left.keys) > MIN_LEAF_KEYS) or \
           (not left.leaf and len(left.children) > MIN_INT_CHILD):
            if node.leaf:
                moved = left.keys.pop()
                node.keys.insert(0, moved)
                parent.keys[i - 1] = node.keys[0]
                EVENTS.append(f"借左：键 {moved} 从 {left.keys} 移到 {node.keys}；"
                              f"父分隔键改 {parent.keys[i - 1]}")
            else:
                moved = left.children.pop()
                k = left.keys.pop()
                node.children.insert(0, moved)
                parent.keys[i - 1] = k
                EVENTS.append(f"借左(内部)：子节点 {moved.keys} 移到本节点，父分隔键改 {k}")
            return True

    if i + 1 < len(parent.children):                 # 右兄弟
        right = parent.children[i + 1]
        if (right.leaf and len(right.keys) > MIN_LEAF_KEYS) or \
           (not right.leaf and len(right.children) > MIN_INT_CHILD):
            if node.leaf:
                moved = right.keys.pop(0)
                node.keys.append(moved)
                parent.keys[i] = right.keys[0]
                EVENTS.append(f"借右：键 {moved} 从 {right.keys} 移到 {node.keys}；"
                              f"父分隔键改 {parent.keys[i]}")
            else:
                moved = right.children.pop(0)
                k = right.keys.pop(0)
                node.children.append(moved)
                parent.keys[i] = k
                EVENTS.append(f"借右(内部)：子节点 {moved.keys} 移到本节点，父分隔键改 {k}")
            return True

    return False


def _merge(parent, i):
    """与左兄弟合并（有左则左）；没有左兄弟才与右兄弟合并。"""
    node = parent.children[i]
    if i - 1 >= 0:
        left = parent.children[i - 1]
        if node.leaf:
            EVENTS.append(f"合并：叶子 {node.keys} 并入左兄弟 {left.keys}（父分隔键 "
                          f"{parent.keys[i - 1]} 删除）")
            left.keys += node.keys
        else:
            EVENTS.append(f"合并(内部)：{node.keys} 并入左兄弟 {left.keys}（父分隔键 "
                          f"{parent.keys[i - 1]} 下沉删除）")
            left.keys = left.keys + [parent.keys[i - 1]] + node.keys
            left.children += node.children
        parent.keys.pop(i - 1)
        parent.children.pop(i)
    else:
        right = parent.children[i + 1]
        if node.leaf:
            EVENTS.append(f"合并：叶子 {node.keys} 并入右兄弟 {right.keys}（父分隔键 "
                          f"{parent.keys[i]} 删除）")
            node.keys += right.keys
        else:
            EVENTS.append(f"合并(内部)：{right.keys} 并入本节点 {node.keys}（父分隔键 "
                          f"{parent.keys[i]} 下沉删除）")
            node.keys = node.keys + [parent.keys[i]] + right.keys
            node.children += right.children
        parent.keys.pop(i)
        parent.children.pop(i + 1)


def _fix(parent, i):
    if underfull(parent.children[i]):
        if not _borrow(parent, i):
            _merge(parent, i)


def _delete(node, key):
    if node.leaf:
        if key in node.keys:
            node.keys.remove(key)
            if not node.keys:
                EVENTS.append("叶子被删空 → 下溢")
            return True
        return False
    i = bisect_right(node.keys, key)
    if not _delete(node.children[i], key):
        return False
    _fix(node, i)
    return True


def refresh(node):
    """自底向上重算 separator：每个键 = 右孩子子树的最小键。

    删掉「某一棵子树的最小键」时，祖先的分隔键会变陈旧，必须跟着更新（题面：update separators）。
    """
    if node.leaf:
        return
    for c in node.children:
        refresh(c)
    node.keys = [subtree_min(node.children[j]) for j in range(1, len(node.children))]


def delete(root, key):
    """返回新的根（根只剩一个孩子时塌缩）。"""
    if not _delete(root, key):
        raise KeyError(f"树里没有键 {key}")
    while not root.leaf and len(root.children) == 1:
        EVENTS.append("根只剩 1 个孩子 → 用该孩子替代根（层数 -1）")
        root = root.children[0]
    refresh(root)
    return root


# ---------------- (b) 的最终树 ----------------
def build_b_final():
    def leaf(*ks):
        n = Node(True); n.keys = list(ks); return n

    def inner(*ks):
        n = Node(False); n.keys = list(ks); return n

    l44 = inner(44); l44.children = [leaf(31), leaf(44)]
    l61 = inner(61); l61.children = [leaf(51), leaf(61)]
    l87 = inner(87); l87.children = [leaf(63), leaf(87)]
    l95 = inner(95); l95.children = [leaf(93), leaf(95, 96)]
    l51 = inner(51); l51.children = [l44, l61]
    l93 = inner(93); l93.children = [l87, l95]
    root = inner(63); root.children = [l51, l93]
    return root


def dump(root, title=""):
    if title:
        print(f"\n=== {title} ===")
    for d, lv in enumerate(levels(root), 1):
        print(f"  L{d}: " + " | ".join(str(n.keys) for n in lv))
    print("  leaf chain: " + " -> ".join(str(n.keys) for n in leaf_chain(root)))


def main():
    root = build_b_final()
    check(root)
    dump(root, "(b) final tree")
    keys = sorted(k for n in leaf_chain(root) for k in n.keys)
    print(f"\n键 {keys} | 层数 {height(root)} | 节点 {count_nodes(root)}")

    # ---------- BFS 搜最少次数 ----------
    print("\n########## BFS ##########")
    frontier = {freeze(root): (copy.deepcopy(root), [])}
    solution, stats = None, {}
    for depth in range(1, len(keys) + 1):
        nxt, errors = {}, 0
        for _, (tree, seq) in frontier.items():
            for k in sorted(key for n in leaf_chain(tree) for key in n.keys):
                t = copy.deepcopy(tree)
                try:
                    t = delete(t, k)
                    check(t)
                except (AssertionError, KeyError, IndexError):
                    errors += 1
                    continue
                if height(t) == 2:
                    solution = (seq + [k], t)
                    break
                nxt.setdefault(freeze(t), (t, seq + [k]))
            if solution:
                break
        stats[depth] = (len(nxt), errors)
        print(f"  深度 {depth}: 新状态 {len(nxt)}，非法 {errors}"
              f"{'  ← 找到 2 层解' if solution else ''}")
        if solution:
            break
        frontier = nxt

    seq, final = solution
    print(f"\n★ 最少删除次数 = {len(seq)}；序列 = {seq}")
    dump(final, "final (2 levels)")

    # ---------- 逐步复现 + 事件 ----------
    print("\n########## 逐帧 ##########")
    root = build_b_final()
    rows = []
    for step, k in enumerate(seq, 1):
        EVENTS.clear()
        before = count_nodes(root)
        root = delete(root, k)
        check(root)
        after = count_nodes(root)
        dump(root, f"step {step}: delete {k}  (nodes {before}->{after})")
        print("  事件：" + "；".join(EVENTS))
        rows.append((step, k, before - after, list(EVENTS), height(root)))

    print("\n########## 汇总 ##########")
    for step, k, removed, ev, h in rows:
        print(f"  {step}. 删 {k:>2}  移除节点 {removed}  层数 {h}  | " + "；".join(ev))

    Path("q2_d_solution.txt").write_text(
        f"minimum = {len(seq)}\nsequence = {seq}\n"
        + "\n".join(f"{s}. delete {k} | nodes removed {r} | height {h} | {'; '.join(e)}"
                    for s, k, r, e, h in rows) + "\n",
        encoding="utf-8")
    print("\nsaved q2_d_solution.txt")
    return seq


if __name__ == "__main__":
    main()
