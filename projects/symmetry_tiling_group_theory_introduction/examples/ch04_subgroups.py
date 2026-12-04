"""二面体群 D_4 の部分群と剰余類を調べる（第 4 章）.

* D_4 の元の組 (a, b) のそれぞれについて、a と b が生成する部分群を求め、
  重複を除いて部分群をすべて列挙する（D_4 の部分群はどれも 2 個以下の元で生成できる）。
* 各部分群の位数が |D_4| = 8 の約数になっていること（ラグランジュの定理）を確かめる。
* 部分群 H = {e, s} による左剰余類 gH と右剰余類 Hg を求める。
* 部分群の包含関係の図（ハッセ図）を Graphviz で、剰余類の図を matplotlib で描く。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import plot_utils
from ch04_cayley_graph import html_name, render_dot
from rosette import dihedral_group, flag_motif, name_of, tex_name
from symmetry import Matrix, apply, generate_group

D4 = dihedral_group(4)


def names_of(elements: list[Matrix]) -> frozenset[str]:
    """元の一覧を、名前の集合に直す."""
    return frozenset(name_of(m, D4) for m in elements)


def sort_key(name: str) -> int:
    """名前を D_4 の元の並び順（e, r, r^2, r^3, s, rs, r^2 s, r^3 s）の番号に直す."""
    return [n for n, _ in D4].index(name)


def all_subgroups() -> list[frozenset[str]]:
    """D_4 の部分群をすべて求め、位数の小さい順に並べて返す."""
    found: set[frozenset[str]] = set()
    for _, a in D4:
        for _, b in D4:
            found.add(names_of(generate_group([a, b])))
    return sorted(found, key=lambda h: (len(h), sorted(sort_key(n) for n in h)))


def format_set(names: frozenset[str]) -> str:
    """名前の集合を、D_4 の元の並び順で {e, r^2, ...} の形の文字列にする."""
    return "{" + ", ".join(sorted(names, key=sort_key)) + "}"


def left_coset(g: Matrix, subgroup: list[Matrix]) -> frozenset[str]:
    """左剰余類 gH を返す."""
    return frozenset(name_of(g @ h, D4) for h in subgroup)


def right_coset(g: Matrix, subgroup: list[Matrix]) -> frozenset[str]:
    """右剰余類 Hg を返す."""
    return frozenset(name_of(h @ g, D4) for h in subgroup)


def subgroup_lattice_dot() -> str:
    """D_4 の部分群の包含関係（ハッセ図）を表す dot 言語のテキストを返す.

    上に大きい部分群を置き、H ⊂ K で間に別の部分群がないときだけ線で結ぶ。
    """
    subgroups = all_subgroups()
    lines = [
        "graph G {",
        '  graph [bgcolor="transparent", rankdir=BT, nodesep=0.25, ranksep=0.6];',
        '  node [shape=box, style="rounded,filled", fillcolor="#f4f4f4", fontname="serif", fontsize=13];',
        "  edge [penwidth=1.2];",
    ]
    for i, h in enumerate(subgroups):
        label = "{" + ", ".join(html_name(n) for n in sorted(h, key=sort_key)) + "}"
        lines.append(f"  h{i} [label=<{label}>];")
    for i, h in enumerate(subgroups):
        for j, k in enumerate(subgroups):
            if h < k and not any(h < m < k for m in subgroups):
                lines.append(f"  h{i} -- h{j};")
    # 位数が同じ部分群を同じ高さに並べる
    for size in sorted({len(h) for h in subgroups}):
        same = " ".join(f"h{i};" for i, h in enumerate(subgroups) if len(h) == size)
        lines.append(f"  {{ rank=same; {same} }}")
    lines.append("}")
    return "\n".join(lines) + "\n"


def create_coset_figure() -> Figure:
    """D_4 の 8 つの元で旗の形を動かした像を、回転の部分群 C_4 とその剰余類 sC_4 の 2 行に並べる."""
    fig, axes = plt.subplots(2, 4, figsize=(8.0, 4.4))
    square = np.array([[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]])
    motif = flag_motif()
    for i, (name, g) in enumerate(D4):
        ax = axes[i // 4][i % 4]
        plot_utils.draw_polygon(ax, square, facecolor="0.96", edgecolor="0.4")
        color = plot_utils.PALETTE[0] if i < 4 else plot_utils.PALETTE[1]
        plot_utils.draw_polygon(ax, apply(g, motif), facecolor=color)
        plot_utils.setup_plane(ax, (-1.2, 1.2), (-1.2, 1.2), title=tex_name(name))
    fig.text(0.02, 0.73, "$C_4$", fontsize=14, ha="left", va="center")
    fig.text(0.02, 0.27, "$sC_4$", fontsize=14, ha="left", va="center")
    fig.subplots_adjust(left=0.08, wspace=0.15, hspace=0.3)
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """部分群の包含関係の図と、剰余類の図を作る."""
    render_dot(subgroup_lattice_dot(), images / "ch04_subgroup_lattice.svg")
    plot_utils.save_figure(create_coset_figure(), images / "ch04_cosets.svg")


def main() -> None:
    """D_4 の部分群と剰余類を表示し、剰余類の図を表示する."""
    plot_utils.setup_font()
    subgroups = all_subgroups()
    print(f"D_4 の部分群は {len(subgroups)} 個ある。")
    for h in subgroups:
        divides = "約数" if 8 % len(h) == 0 else "約数ではない"
        print(f"  位数 {len(h)}（8 の{divides}）: {format_set(h)}")

    h_elements = [D4[0][1], D4[4][1]]  # H = {e, s}
    print("H = {e, s} の左剰余類 gH と右剰余類 Hg:")
    for name, g in D4:
        print(f"  g = {name:5s} gH = {format_set(left_coset(g, h_elements)):14s}"
              f" Hg = {format_set(right_coset(g, h_elements))}")
    lefts = {left_coset(g, h_elements) for _, g in D4}
    print(f"異なる左剰余類の個数（指数 [D_4 : H]）: {len(lefts)}")
    create_coset_figure()
    plt.show()


if __name__ == "__main__":
    main()
