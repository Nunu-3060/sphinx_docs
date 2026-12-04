"""非周期タイリングの例と、アインシュタイン・タイル「ハット」の形を描く（第 13 章）.

* 正方形を対角線で 2 つの直角二等辺三角形に分け、対角線の向きを正方形ごとにランダムに選ぶと、
  周期を持たないタイリングになる（直角二等辺三角形は周期的なタイリングも作れるので、
  非周期的なタイルではない）。
* ハットは、正六角形を 6 枚のカイト（凧形）に分けたタイリングのカイト 8 枚からなる。
  頂点の座標は六角格子の座標で与え、カイト 8 枚の和になっていることを main() で確かめる。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.path import Path as MplPath
from numpy.typing import NDArray

import plot_utils
from polytiles import polygon_area

Points = NDArray[np.float64]
SQRT3 = math.sqrt(3.0)


def hex_point(x: float, y: float) -> tuple[float, float]:
    """六角格子の座標 (x, y) を平面の座標に変換する（基本ベクトルは (1, 0) と (1/2, √3/2)）."""
    return (x + 0.5 * y, SQRT3 / 2.0 * y)


# ハットの頂点（13 個）
HAT = np.array([hex_point(*p) for p in [(0, 0), (-1, -1), (0, -2), (2, -2), (2, -1), (4, -2), (5, -1),
                                        (4, 0), (3, 0), (2, 2), (0, 3), (0, 2), (-1, 2)]])


def kites(origin: tuple[float, float], n: int = 4) -> list[Points]:
    """正六角形（外接円の半径 2）を中心と辺の中点を結んで 6 枚のカイトに分けたタイリングのカイトを返す.

    カイトの頂点は、六角形の中心、辺の中点、六角形の頂点、隣の辺の中点の順である。
    六角形の中心は、間隔 2√3 の三角格子に並ぶ。
    """
    a = np.array(hex_point(2, 2))
    b = np.array(hex_point(-2, 4))
    o = np.array(origin)
    result: list[Points] = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            c = o + i * a + j * b
            for k in range(6):
                t1, t2 = math.radians(60 * k), math.radians(60 * k + 60)
                tm = math.radians(60 * k + 30)
                m1 = c + SQRT3 * np.array([math.cos(t1), math.sin(t1)])
                m2 = c + SQRT3 * np.array([math.cos(t2), math.sin(t2)])
                v = c + 2.0 * np.array([math.cos(tm), math.sin(tm)])
                result.append(np.array([c, m1, v, m2]))
    return result


KITE_ORIGIN = hex_point(0, 2)


def hat_kites() -> list[Points]:
    """ハットに含まれるカイトの一覧を返す."""
    path = MplPath(HAT)
    return [k for k in kites(KITE_ORIGIN) if path.contains_point((float(k[:, 0].mean()), float(k[:, 1].mean())))]


def create_hat_figure() -> Figure:
    """カイトのタイリングの上に、ハットとその鏡像を描いた図を作る."""
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.6))
    # 六角形の中心を通る縦の直線 x = KITE_ORIGIN[0] で折り返す（カイトのタイリングはこの直線について対称）
    mirrored = HAT * [-1.0, 1.0] + [2.0 * KITE_ORIGIN[0], 0.0]
    for ax, shape, title, color in ((axes[0], HAT, "ハット", plot_utils.PALETTE[4]),
                                    (axes[1], mirrored, "ハットの鏡像", plot_utils.PALETTE[1])):
        for k in kites(KITE_ORIGIN, 3):
            plot_utils.draw_polygon(ax, k, facecolor="none", edgecolor="0.75", linewidth=0.5)
        plot_utils.draw_polygon(ax, shape, facecolor=color, edgecolor="0.1", linewidth=1.4, alpha=0.9, zorder=3)
        center = shape.mean(axis=0)
        plot_utils.setup_plane(ax, (center[0] - 4.2, center[0] + 4.2), (center[1] - 3.4, center[1] + 3.4),
                               title=title)
    return fig


def create_nonperiodic_figure(seed: int = 3) -> Figure:
    """正方形を対角線で 2 つの三角形に分け、対角線の向きをランダムに選んだタイリングの図を作る."""
    rng = np.random.default_rng(seed)
    fig, ax = plt.subplots(figsize=(5.0, 2.6))
    for j in range(-2, 2):
        for i in range(-4, 4):
            p00, p10, p11, p01 = [i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]
            if rng.integers(2) == 0:
                halves = [[p00, p10, p11], [p00, p11, p01]]  # 左下から右上への対角線
            else:
                halves = [[p00, p10, p01], [p10, p11, p01]]  # 右下から左上への対角線
            for color, tri in zip((plot_utils.PALETTE[4], plot_utils.PALETTE[1]), halves):
                plot_utils.draw_polygon(ax, tri, facecolor=color)
    plot_utils.setup_plane(ax, (-4.0, 4.0), (-2.0, 2.0))
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を作る."""
    plot_utils.save_figure(create_nonperiodic_figure(), images / "ch13_nonperiodic.svg")
    plot_utils.save_figure(create_hat_figure(), images / "ch13_hat.svg")


def main() -> None:
    """ハットがカイト 8 枚からなることを確かめ、図を表示する."""
    parts = hat_kites()
    kite_area = polygon_area(parts[0])
    print(f"ハットの頂点の数: {len(HAT)}")
    print(f"ハットの面積: {polygon_area(HAT):.6f}")
    print(f"ハットに含まれるカイトの数: {len(parts)}、カイト 1 枚の面積: {kite_area:.6f}")
    print(f"カイトの面積の和: {sum(polygon_area(k) for k in parts):.6f}")
    lengths = np.linalg.norm(np.roll(HAT, -1, axis=0) - HAT, axis=1)
    print("辺の長さ:", " ".join(f"{x:.3f}" for x in lengths))
    plot_utils.setup_font()
    create_hat_figure()
    plt.show()


if __name__ == "__main__":
    main()
