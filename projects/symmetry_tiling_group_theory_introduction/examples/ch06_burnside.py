"""群作用による数え上げ：バーンサイドの補題を総当たりで確かめる（第 6 章）.

* 正方形の 4 つの頂点を白と黒の 2 色で塗る方法（2^4 = 16 通り）に D_4 を作用させ、
  軌道（回転や裏返しで重なる塗り方の集まり）を総当たりで求める。
* 各元で動かない塗り方の個数の平均（バーンサイドの補題）が、軌道の個数に一致することを確かめる。
* 各軌道で、軌道の大きさと固定部分群の位数の積が |D_4| = 8 になること（軌道・固定部分群定理）を確かめる。
* 黒の個数ごとの軌道の個数を、ポリアの数え上げ定理の式と総当たりで比べる。
* n 個の玉を k 色で塗ったネックレス（回転だけで同じとみなす）とブレスレット
  （裏返しも同じとみなす）の個数を、総当たりと公式で比べる。
"""

import math
from collections.abc import Sequence
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Circle

import perm
import plot_utils
from rosette import dihedral_group
from symmetry import apply
from tiling import regular_polygon

Coloring = tuple[int, ...]

# 正方形の頂点（45°, 135°, 225°, 315° の位置に反時計回りに番号 0, 1, 2, 3）
SQUARE = regular_polygon(4, radius=math.sqrt(2.0), rotation=math.pi / 4.0)


def square_group() -> list[tuple[str, perm.Perm]]:
    """D_4 の各元が正方形の頂点をどう並べ替えるかを、名前と置換の組の一覧で返す."""
    result = []
    for name, g in dihedral_group(4):
        moved = apply(g, SQUARE)
        p = tuple(int(np.argmin(np.linalg.norm(SQUARE - q, axis=1))) for q in moved)
        result.append((name, p))
    return result


def act(p: perm.Perm, coloring: Coloring) -> Coloring:
    """置換 p を塗り方に作用させる. 頂点 v の色を、p で移った先の頂点 p(v) に運ぶ."""
    result = [0] * len(coloring)
    for v, color in enumerate(coloring):
        result[p[v]] = color
    return tuple(result)


def orbits(colorings: Sequence[Coloring], group: Sequence[perm.Perm]) -> list[list[Coloring]]:
    """塗り方の集合を軌道に分けて返す（総当たり）."""
    remaining = list(colorings)
    result: list[list[Coloring]] = []
    while remaining:
        x = remaining[0]
        orbit = sorted({act(p, x) for p in group}, reverse=True)
        result.append(orbit)
        remaining = [c for c in remaining if c not in orbit]
    return result


def fixed_count(p: perm.Perm, colorings: Sequence[Coloring]) -> int:
    """置換 p で動かない塗り方の個数を返す."""
    return sum(1 for c in colorings if act(p, c) == c)


def burnside(group: Sequence[perm.Perm], colorings: Sequence[Coloring]) -> float:
    """バーンサイドの補題の右辺（動かない塗り方の個数の平均）を返す."""
    return sum(fixed_count(p, colorings) for p in group) / len(group)


def polya_by_black(group: Sequence[perm.Perm], n: int) -> list[int]:
    """ポリアの数え上げ定理で、黒が j 個（j = 0, ..., n）の軌道の個数を求める.

    各元の巡回置換の分解で、長さ ℓ の巡回 1 つを (b^ℓ + w^ℓ) に置き換えて掛け合わせ、
    群の元について平均する。多項式は「b の次数 → 係数」の配列で表す。
    """
    total = np.zeros(n + 1)
    for p in group:
        poly = np.zeros(n + 1)
        poly[0] = 1.0
        for cycle in perm.cycles(p):
            length = len(cycle)
            shifted = np.zeros(n + 1)
            shifted[length:] = poly[:n + 1 - length]  # b^ℓ を掛ける
            poly = poly + shifted  # w^ℓ を掛けた項（b の次数は変わらない）と足す
        total += poly
    return [int(round(x)) for x in total / len(group)]


def necklace_group(n: int, flips: bool) -> list[perm.Perm]:
    """n 個の玉の位置の置換として、C_n（flips=False）または D_n（flips=True）の元を返す."""
    group = [tuple((v + k) % n for v in range(n)) for k in range(n)]
    if flips:
        group += [tuple((k - v) % n for v in range(n)) for k in range(n)]
    return group


def necklace_formula(n: int, k: int) -> int:
    """回転だけで同じとみなすネックレスの個数 (1/n) Σ_{d | n} φ(d) k^{n/d} を返す."""
    def phi(m: int) -> int:
        return sum(1 for i in range(1, m + 1) if math.gcd(i, m) == 1)
    total = sum(phi(d) * pow(k, n // d) for d in range(1, n + 1) if n % d == 0)
    return int(total) // n


def bracelet_formula(n: int, k: int) -> int:
    """裏返しも同じとみなすブレスレットの個数を返す（鏡映で動かない塗り方を加えて 2n で割る）."""
    if n % 2 == 1:
        reflections = n * int(pow(k, (n + 1) // 2))
    else:
        reflections = (n // 2) * int(pow(k, n // 2 + 1) + pow(k, n // 2))
    return (n * necklace_formula(n, k) + reflections) // (2 * n)


def draw_square_coloring(ax: Axes, coloring: Coloring, x: float, y: float, size: float = 0.32) -> None:
    """位置 (x, y) に、頂点を塗り分けた正方形を描く（1 が黒、0 が白）."""
    corners = SQUARE * size / math.sqrt(2.0) + np.array([x, y])
    plot_utils.draw_polygon(ax, corners, facecolor="none", edgecolor="0.5", linewidth=1.0)
    for (cx, cy), color in zip(corners, coloring):
        ax.add_patch(Circle((cx, cy), 0.07, facecolor="0.1" if color else "white", edgecolor="0.1", zorder=3))


def create_colorings_figure() -> Figure:
    """16 通りの塗り方を、D_4 の作用による 6 つの軌道ごとに 1 行ずつ並べた図を作る."""
    group = [p for _, p in square_group()]
    colorings = list(product([0, 1], repeat=4))
    orbit_list = sorted(orbits(colorings, group), key=lambda o: (sum(o[0]), len(o)))
    fig, ax = plt.subplots(figsize=(5.6, 5.0))
    for row, orbit in enumerate(orbit_list):
        y = -row
        ax.text(-0.75, y, f"軌道 {row + 1}（{len(orbit)} 通り）", ha="right", va="center", fontsize=11)
        for col, c in enumerate(orbit):
            draw_square_coloring(ax, c, col * 0.8, y)
    plot_utils.setup_plane(ax, (-2.9, 3.0), (-len(orbit_list) + 0.5, 0.5))
    return fig


def create_orbits_figure() -> Figure:
    """D_4 の作用による平面の点の軌道を描く（一般の点・鏡映の軸上の点・中心）."""
    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    plot_utils.draw_polygon(ax, SQUARE, facecolor="0.97", edgecolor="0.5")
    for k in range(4):
        angle = math.pi * k / 4.0
        d = 1.75 * np.array([math.cos(angle), math.sin(angle)])
        plot_utils.draw_mirror(ax, -d, d, linewidth=1.0)
    group = [g for _, g in dihedral_group(4)]
    points = [((0.95, 0.35), plot_utils.PALETTE[0], "o", "軌道の大きさ 8"),
              ((0.7, 0.0), plot_utils.PALETTE[2], "s", "軌道の大きさ 4"),
              ((0.0, 0.0), "0.1", "D", "軌道の大きさ 1")]
    for point, color, marker, label in points:
        orbit = np.unique(np.round([apply(g, np.array(point)) for g in group], 9), axis=0)
        ax.plot(orbit[:, 0], orbit[:, 1], linestyle="none", marker=marker, markersize=8, color=color,
                label=label, zorder=6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=9, frameon=False)
    plot_utils.setup_plane(ax, (-1.8, 1.8), (-1.8, 1.8))
    return fig


def create_bracelets_figure() -> Figure:
    """6 個の玉を白と黒で塗ったブレスレット（13 種類）を、軌道の代表で並べた図を作る."""
    n = 6
    group = necklace_group(n, flips=True)
    colorings = list(product([0, 1], repeat=n))
    orbit_list = sorted(orbits(colorings, group), key=lambda o: (sum(o[0]), -len(o)))
    fig, ax = plt.subplots(figsize=(7.4, 2.4))
    positions = regular_polygon(n, radius=0.32, rotation=math.pi / 2.0)
    for i, orbit in enumerate(orbit_list):
        cx, cy = (i % 7) * 1.0, -(i // 7) * 1.0
        ring = np.vstack([positions, positions[:1]]) + np.array([cx, cy])
        ax.plot(ring[:, 0], ring[:, 1], color="0.6", linewidth=1.0)
        for (x, y), color in zip(positions + np.array([cx, cy]), orbit[0]):
            ax.add_patch(Circle((x, y), 0.09, facecolor="0.1" if color else "white", edgecolor="0.1", zorder=3))
    plot_utils.setup_plane(ax, (-0.5, 6.5), (-1.5, 0.5))
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """塗り方の軌道、点の軌道、ブレスレットの図を作る."""
    plot_utils.save_figure(create_colorings_figure(), images / "ch06_square_colorings.svg")
    plot_utils.save_figure(create_orbits_figure(), images / "ch06_orbits.svg")
    plot_utils.save_figure(create_bracelets_figure(), images / "ch06_bracelets.svg")


def main() -> None:
    """数え上げの結果を表示し、塗り方の軌道の図を表示する."""
    plot_utils.setup_font()
    named = square_group()
    group = [p for _, p in named]
    colorings = list(product([0, 1], repeat=4))

    print("正方形の頂点の 2 色の塗り方（16 通り）と D_4 の作用")
    print("各元で動かない塗り方の個数:")
    for name, p in named:
        print(f"  {name:5s} 置換 {perm.cycle_notation(p):10s} 動かない塗り方 {fixed_count(p, colorings)} 通り")
    orbit_list = orbits(colorings, group)
    print(f"バーンサイドの補題による軌道の個数: {burnside(group, colorings):g}")
    print(f"総当たりで求めた軌道の個数: {len(orbit_list)}")

    print("軌道・固定部分群定理の確認（|軌道| × |固定部分群| = 8）:")
    for orbit in orbit_list:
        stabilizer = [p for p in group if act(p, orbit[0]) == orbit[0]]
        print(f"  代表 {orbit[0]}: {len(orbit)} × {len(stabilizer)} = {len(orbit) * len(stabilizer)}")

    by_black = [sum(1 for o in orbit_list if sum(o[0]) == j) for j in range(5)]
    print(f"黒の個数 0〜4 ごとの軌道の個数（総当たり）: {by_black}")
    print(f"黒の個数 0〜4 ごとの軌道の個数（ポリア）  : {polya_by_black(group, 4)}")

    print("ネックレス（C_n）とブレスレット（D_n）の個数（総当たり / 公式）:")
    for k in (2, 3):
        for n in range(3, 9):
            colorings_n = list(product(range(k), repeat=n))
            necklaces = len(orbits(colorings_n, necklace_group(n, flips=False)))
            bracelets = len(orbits(colorings_n, necklace_group(n, flips=True)))
            print(f"  k = {k}, n = {n}: ネックレス {necklaces} / {necklace_formula(n, k)}、"
                  f"ブレスレット {bracelets} / {bracelet_formula(n, k)}")
    create_colorings_figure()
    plt.show()


if __name__ == "__main__":
    main()
