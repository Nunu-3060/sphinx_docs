"""第 15 章：基本領域に置いた図形（モチーフ）と群の生成元から、対称な模様を作る.

1. 点群（回転の中心を固定する対称変換の群）の生成元から、群の元をすべて求める
   （symmetry.generate_group）。
2. モチーフに群の各元を作用させて、1 つの格子の点のまわりの模様を作る。
3. それを格子の平行移動で並べる。

この方法で作れるのは、点群の元と平行移動の組み合わせで書ける壁紙群
（p4、p4m、p6 など）である。映進を含む群（pg、pgg など）では、点群の元に
格子の長さの半分の平行移動を組み合わせる必要がある。
"""

import math
from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray

import plot_utils
import symmetry
import tiling

Points = NDArray[np.float64]

# モチーフ：鉤（かぎ）の形の多角形。p6m の基本領域（頂点 (0, 0)、(1/2, 0)、(1/2, √3/6) の
# 三角形）にも収まる大きさにしてある。鏡像と区別できる形なので、鏡映が使われたかが分かる
MOTIF = np.array([[0.18, 0.02], [0.46, 0.02], [0.46, 0.22], [0.40, 0.16], [0.40, 0.06],
                  [0.18, 0.06]])


def make_pattern(motif: Points, generators: Sequence[symmetry.Matrix], a: tuple[float, float],
                 b: tuple[float, float], n: int) -> list[tuple[Points, int]]:
    """モチーフに群の元と格子の平行移動を作用させた多角形と、使った群の元の番号の組の一覧を返す."""
    group = symmetry.generate_group(generators)
    pattern = []
    for offset in tiling.lattice_offsets(a, b, n):
        for index, g in enumerate(group):
            pattern.append((tiling.translate(symmetry.apply(g, motif), offset), index))
    return pattern


# 名前、点群の生成元、格子の基本ベクトル
SQUARE = tiling.LATTICES["正方格子"]
HEXAGONAL = tiling.LATTICES["六方格子"]
EXAMPLES = [
    ("p4", [symmetry.rotation(math.pi / 2.0)], SQUARE),
    ("p4m", [symmetry.rotation(math.pi / 2.0), symmetry.reflection(0.0)], SQUARE),
    ("p6", [symmetry.rotation(math.pi / 3.0)], HEXAGONAL),
    ("p6m", [symmetry.rotation(math.pi / 3.0), symmetry.reflection(0.0)], HEXAGONAL),
]


def create_figure() -> Figure:
    """モチーフと、それから作った 4 つの模様を並べた図を返す."""
    fig, axes = plt.subplots(1, 5, figsize=(13.0, 2.9))
    ax = axes[0]
    plot_utils.draw_polygon(ax, MOTIF, facecolor=plot_utils.PALETTE[0])
    # p6m の基本領域（30°・60°・90° の三角形）を参考に描く
    plot_utils.draw_polygon(ax, [[0.0, 0.0], [0.5, 0.0], [0.5, 0.5 / math.sqrt(3.0)]], facecolor="none",
                            edgecolor="0.5")
    plot_utils.setup_plane(ax, (-0.05, 0.55), (-0.15, 0.45), "モチーフ")
    for ax, (name, generators, (a, b)) in zip(axes[1:], EXAMPLES):
        for polygon, index in make_pattern(MOTIF, generators, a, b, 3):
            plot_utils.draw_polygon(ax, polygon, facecolor=plot_utils.PALETTE[index % len(plot_utils.PALETTE)],
                                    linewidth=0.4)
        plot_utils.setup_plane(ax, (-1.2, 1.2), (-1.2, 1.2), name)
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を保存する."""
    plot_utils.save_figure(create_figure(), images / "ch15_generator.svg")


def main() -> None:
    """各模様の点群の位数を表示し、図を表示する."""
    plot_utils.setup_font()
    for name, generators, _ in EXAMPLES:
        group = symmetry.generate_group(generators)
        kinds = [symmetry.classify(g) for g in group]
        print(f"{name}: 点群の位数 {len(group)}（回転 {kinds.count('回転')}、鏡映 {kinds.count('鏡映')}）")
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
