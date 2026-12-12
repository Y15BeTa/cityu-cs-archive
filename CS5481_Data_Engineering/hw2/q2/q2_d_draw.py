#!/usr/bin/env python3
"""Q2(d) —— 把最优删除序列的每一帧画出来。

序列来自 q2_delete_search.py 的 BFS（最少 5 次）。
"""

import copy

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from q2_btree_draw import draw as draw_tree
from q2_delete_search import EVENTS, build_b_final, check, count_nodes, delete, dump, height

SEQ = [31, 44, 51, 61, 63]


def main():
    root = build_b_final()
    check(root)
    draw_tree(root, "(d) start = final tree of (b)", "q2_d_step0.png")

    frames = [(0, "start (4 levels)", copy.deepcopy(root), ["—"])]
    for step, k in enumerate(SEQ, 1):
        EVENTS.clear()
        before = count_nodes(root)
        root = delete(root, k)
        check(root)
        dump(root, f"step {step}: delete {k}")
        frames.append((step, f"delete {k}", copy.deepcopy(root),
                       [e for e in EVENTS]))
        print(f"  step {step}: nodes {before} -> {count_nodes(root)}, "
              f"levels {height(root)}")
        draw_tree(root, f"(d) step {step}: delete {k}", f"q2_d_step{step}.png")

    # ---- 总览图 ----
    fig, axes = plt.subplots(len(frames), 1, figsize=(9.0, 3.4 * len(frames)))
    for ax, (step, title, t, _) in zip(axes, frames):
        draw_tree(t, f"step {step}: {title}", None, ax=ax)
    fig.tight_layout()
    fig.savefig("q2_d_all.png", dpi=105, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  saved q2_d_all.png")

    print("\n最终：")
    dump(root, "2 levels")


if __name__ == "__main__":
    main()
