"""準同型・同型・正規部分群・商群を、二面体群で確かめる（第 5 章）.

* 行列式（向きを保つなら +1、反転するなら -1）が D_4 から {+1, -1} への準同型であり、
  その核が回転の部分群 C_4 であることを確かめる。
* D_3 の元が正三角形の頂点 1, 2, 3 をどう並べ替えるかを調べ、D_3 と対称群 S_3 が
  同型であることを確かめる。
* D_4 の部分群のうち正規部分群であるものを調べる。
* 中心 Z = {e, r^2} による商群 D_4/Z の積の表を作る。
"""

from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import perm
import plot_utils
from ch04_subgroups import all_subgroups, format_set
from rosette import dihedral_group, name_of, tex_name
from symmetry import Matrix, apply
from tiling import regular_polygon

D3 = dihedral_group(3)
D4 = dihedral_group(4)


def sign_of(m: Matrix) -> int:
    """等長変換の行列式（+1 または -1）を返す."""
    return 1 if np.linalg.det(m[:2, :2]) > 0.0 else -1


def check_sign_homomorphism() -> tuple[bool, list[str]]:
    """行列式が D_4 から {+1, -1} への準同型かを調べ、(準同型か, 核の元の名前) を返す."""
    ok = all(sign_of(a @ b) == sign_of(a) * sign_of(b) for (_, a), (_, b) in product(D4, D4))
    kernel = [name for name, g in D4 if sign_of(g) == 1]
    return ok, kernel


def triangle_vertices() -> np.ndarray:
    """正三角形の頂点 1, 2, 3 の座標を返す（頂点 1 を x 軸上に置く）."""
    return regular_polygon(3, radius=1.0)


def vertex_permutation(g: Matrix) -> perm.Perm:
    """D_3 の元 g が、正三角形の頂点（番号 0, 1, 2）をどこへ移すかを置換で返す."""
    vertices = triangle_vertices()
    moved = apply(g, vertices)
    result = []
    for p in moved:
        distances = np.linalg.norm(vertices - p, axis=1)
        result.append(int(np.argmin(distances)))
    return tuple(result)


def check_d3_s3() -> bool:
    """D_3 の元を頂点の置換に移す写像が、D_3 から S_3 への同型（全単射な準同型）かを返す."""
    images = {name: vertex_permutation(g) for name, g in D3}
    homomorphism = all(vertex_permutation(a @ b) == perm.compose(vertex_permutation(a), vertex_permutation(b))
                       for (_, a), (_, b) in product(D3, D3))
    bijective = set(images.values()) == set(perm.symmetric_group(3))
    return homomorphism and bijective


def is_normal(subgroup: frozenset[str]) -> bool:
    """D_4 の部分群（名前の集合）が正規部分群か（すべての g について gHg^{-1} = H か）を返す."""
    elements = {name: m for name, m in D4}
    for _, g in D4:
        g_inv = np.linalg.inv(g)
        conjugate = frozenset(name_of(g @ elements[h] @ g_inv, D4) for h in subgroup)
        if conjugate != subgroup:
            return False
    return True


def quotient_table() -> tuple[list[frozenset[str]], list[list[int]]]:
    """商群 D_4/Z（Z = {e, r^2}）の元（剰余類）と、その積の表を返す."""
    center = [D4[0][1], D4[2][1]]
    cosets: list[frozenset[str]] = []
    representatives: list[Matrix] = []
    for _, g in D4:
        coset = frozenset(name_of(g @ z, D4) for z in center)
        if coset not in cosets:
            cosets.append(coset)
            representatives.append(g)
    table = []
    for a in representatives:
        row = []
        for b in representatives:
            product_coset = frozenset(name_of(a @ b @ z, D4) for z in center)
            row.append(cosets.index(product_coset))
        table.append(row)
    return cosets, table


def create_figure() -> Figure:
    """D_3 の 6 つの元が正三角形の頂点の番号をどう並べ替えるかを描く."""
    fig, axes = plt.subplots(2, 3, figsize=(7.5, 5.2))
    vertices = triangle_vertices()
    for i, (name, g) in enumerate(D3):
        ax = axes[i // 3][i % 3]
        plot_utils.draw_polygon(ax, vertices, facecolor="#dceaf5" if i < 3 else "#fbe8c8", edgecolor="0.3")
        moved = apply(g, vertices)
        for k, p in enumerate(moved):
            # 頂点 k は g によって p の位置に移る。移った先に元の番号を書く
            ax.text(1.25 * p[0], 1.25 * p[1], str(k + 1), ha="center", va="center", fontsize=13)
        if i >= 3:
            # 鏡映の軸を描く
            angle = np.pi * (i - 3) / 3.0
            d = np.array([np.cos(angle), np.sin(angle)]) * 1.15
            plot_utils.draw_mirror(ax, -d, d)
        notation = perm.cycle_notation(vertex_permutation(g))
        title = f"{tex_name(name)}  :  {'恒等置換' if notation == 'e' else notation}"
        plot_utils.setup_plane(ax, (-1.4, 1.5), (-1.35, 1.35), title=title)
    fig.subplots_adjust(wspace=0.1, hspace=0.25)
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """D_3 と S_3 の対応の図を作る."""
    plot_utils.save_figure(create_figure(), images / "ch05_d3_s3.svg")


def main() -> None:
    """準同型・同型・正規部分群・商群を調べた結果を表示し、D_3 と S_3 の対応の図を表示する."""
    plot_utils.setup_font()
    ok, kernel = check_sign_homomorphism()
    print(f"行列式は D_4 → {{+1, -1}} の準同型か: {ok}")
    print(f"核: {{{', '.join(kernel)}}}")

    print("D_3 の元と、正三角形の頂点の置換:")
    for name, g in D3:
        print(f"  {name:5s} → {perm.cycle_notation(vertex_permutation(g))}")
    print(f"D_3 と S_3 は同型か: {check_d3_s3()}")

    print("D_4 の部分群と、正規部分群かどうか:")
    for h in all_subgroups():
        print(f"  {format_set(h):38s} {'正規' if is_normal(h) else '正規でない'}")

    cosets, table = quotient_table()
    labels = [format_set(c) for c in cosets]
    print("商群 D_4/Z の元: " + ", ".join(f"[{i}] = {s}" for i, s in enumerate(labels)))
    print("積の表（[i] と [j] の積の番号）:")
    for row in table:
        print("  " + " ".join(str(x) for x in row))
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
