"""1 種類の多角形で平面をタイリングする例を描く（第 12 章）.

* 任意の三角形：辺の中点のまわりの 180° 回転で平行四辺形を作り、格子で並べる
* 任意の四角形：辺の中点のまわりの 180° 回転を繰り返す（凹四角形でもよい）
* 凸六角形のタイプ 3：120° の頂点のまわりの 120° 回転で並べる
* 凸五角形のタイプ 1：家の形の五角形を、向きを交互に変えて並べる
* カイロ・タイリング：アルキメデスタイリング 3.3.4.3.4 の双対として作る

いずれも、頂点のまわりの内角の和が 360° になることを数値で確かめる。
"""

import math
from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from numpy.typing import NDArray

import plot_utils
from polytiles import dual_tiles, interior_angle_sum, make_patch, polygon_area, unique_vertices
from symmetry import Matrix, apply, rotation
from tiling import tile_by_lattice

Points = NDArray[np.float64]


def half_turn(points: Points, center: Points) -> Points:
    """点の配列を、点 center のまわりに 180° 回転する."""
    result: Points = 2.0 * center - points
    return result


def triangle_tiling(tri: Points, n: int = 4) -> list[Points]:
    """三角形 ABC と、辺 BC の中点のまわりに 180° 回転した三角形を、格子 AB、AC で並べる."""
    a, b, c = tri
    partner = half_turn(tri, (b + c) / 2.0)
    return tile_by_lattice([tri, partner], tuple(b - a), tuple(c - a), n)


def quadrilateral_tiling(quad: Points, n: int = 4) -> list[Points]:
    """四角形 ABCD と、辺 AB の中点のまわりに 180° 回転した四角形を、格子 AC、BD で並べる.

    辺 AB の中点と辺 BC の中点のまわりの 180° 回転を続けて行うと、ベクトル C - A の
    平行移動になる。同様に、辺 AB と辺 DA の中点の組からはベクトル D - B の平行移動が得られる。
    """
    a, b, c, d = quad
    partner = half_turn(quad, (a + b) / 2.0)
    return tile_by_lattice([quad, partner], tuple(c - a), tuple(d - b), n)


def type3_hexagon(a: Sequence[float], b: Sequence[float], c: Sequence[float]) -> Points:
    """A = C = E = 120°、AB = AF、CB = CD、EF = ED を満たす六角形 ABCDEF を、A、B、C から作る."""
    a_arr, b_arr, c_arr = (np.asarray(p, dtype=float) for p in (a, b, c))
    r = rotation(2.0 * math.pi / 3.0)[:2, :2]
    f = a_arr + r @ (b_arr - a_arr)          # A のまわりに B を 120° 回すと F
    d = c_arr + r.T @ (b_arr - c_arr)        # C のまわりに B を -120° 回すと D
    # E は、F を 120° 回すと D に移るような回転の中心：D - E = R(F - E)、つまり F - E = R^T (D - E)
    e = np.linalg.solve(np.eye(2) - r.T, f - r.T @ d)
    return np.array([a_arr, b_arr, c_arr, d, e, f])


def group_orbit(tile: Points, generators: Sequence[Matrix], radius: float) -> list[Points]:
    """生成元 generators を繰り返し作用させて、重心が半径 radius 以内にあるタイルの像を集める."""
    tiles = [tile]
    seen = {tuple(np.round(tile.mean(axis=0), 6))}
    frontier = [tile]
    while frontier:
        next_frontier: list[Points] = []
        for t in frontier:
            for g in generators:
                image = apply(g, t)
                key = tuple(np.round(image.mean(axis=0), 6))
                if key in seen or np.linalg.norm(image.mean(axis=0)) > radius:
                    continue
                seen.add(key)
                tiles.append(image)
                next_frontier.append(image)
        frontier = next_frontier
    return tiles


def hexagon_tiling(hexagon: Points, radius: float = 6.0) -> list[Points]:
    """タイプ 3 の六角形を、頂点 A、C、E のまわりの 120° 回転で並べる."""
    gens = [rotation(2.0 * math.pi / 3.0, (float(p[0]), float(p[1]))) for p in hexagon[[0, 2, 4]]]
    return group_orbit(hexagon, gens, radius)


HOUSE = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.5, 1.5], [0.0, 1.0]])


def house_tiling(n: int = 4) -> list[Points]:
    """家の形の五角形（タイプ 1）を、上向きの列と下向きの列を交互に重ねて並べる."""
    down = half_turn(HOUSE, np.array([0.75, 1.25]))
    return tile_by_lattice([HOUSE, down], (1.0, 0.0), (0.0, 2.5), n)


def cairo_tiling() -> list[Points]:
    """3.3.4.3.4 のタイリングの各頂点のまわりの多角形の中心を結び、カイロ・タイリングを作る."""
    polygons = make_patch("3.3.4.3.4", 4)
    vertices = [v for v in unique_vertices(polygons) if np.linalg.norm(v) < 4.5]
    return dual_tiles(polygons, vertices)


def max_angle_error(tiles: Sequence[Points], radius: float) -> float:
    """半径 radius 以内の頂点で、内角の和と 360° の差の最大値（ラジアン）を返す."""
    errors = [abs(interior_angle_sum(tiles, v) - 2.0 * math.pi)
              for v in unique_vertices(tiles) if np.linalg.norm(v) < radius]
    return max(errors)


def draw_tiles(ax: Axes, tiles: Sequence[Points], first: Points, title: str, lim: float = 3.0) -> None:
    """タイルを 2 色で塗り分けて描き、元のタイル first を強調する."""
    for t in tiles:
        # 元のタイルと同じ向き（面積の符号と辺の向きが同じ）なら色 0、そうでなければ色 1 で塗る
        same = np.allclose(t[1] - t[0], first[1] - first[0])
        plot_utils.draw_polygon(ax, t, facecolor=plot_utils.PALETTE[4] if same else plot_utils.PALETTE[1],
                                linewidth=0.6)
    plot_utils.draw_polygon(ax, first, facecolor=plot_utils.PALETTE[0], linewidth=1.2, zorder=2)
    plot_utils.setup_plane(ax, (-lim, lim), (-lim * 0.8, lim * 0.8), title=title)


def create_triangle_quadrilateral_figure() -> Figure:
    """任意の三角形、凸四角形、凹四角形のタイリングの図を作る."""
    tri = np.array([[0.0, 0.0], [1.3, 0.2], [0.4, 0.9]])
    convex = np.array([[0.0, 0.0], [1.2, -0.1], [1.4, 0.9], [0.2, 0.7]])
    concave = np.array([[0.0, 0.0], [1.3, 0.0], [0.7, 0.35], [0.4, 1.0]])
    fig, axes = plt.subplots(1, 3, figsize=(10.0, 2.9))
    draw_tiles(axes[0], triangle_tiling(tri, 5), tri, "任意の三角形")
    draw_tiles(axes[1], quadrilateral_tiling(convex, 5), convex, "凸四角形")
    draw_tiles(axes[2], quadrilateral_tiling(concave, 6), concave, "凹四角形")
    return fig


HEXAGON = type3_hexagon((0.0, 0.0), (1.1, -0.45), (1.5, 0.45))


def create_hexagon_pentagon_figure() -> Figure:
    """タイプ 3 の凸六角形と、タイプ 1 の凸五角形（家の形）のタイリングの図を作る."""
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.2))
    hex_tiles = hexagon_tiling(HEXAGON, 7.0)
    colors = [plot_utils.PALETTE[4], plot_utils.PALETTE[1], plot_utils.PALETTE[2]]
    for t in hex_tiles:
        # 120° 回転で移り合う 3 つの向きを、辺 AB の向きで区別して塗り分ける
        v = t[1] - t[0]
        k = int(round(math.atan2(v[1], v[0]) / (2.0 * math.pi / 3.0))) % 3
        plot_utils.draw_polygon(axes[0], t, facecolor=colors[k], linewidth=0.6)
    for i, label in zip((0, 2, 4), ("A", "C", "E")):
        axes[0].plot(*HEXAGON[i], "o", color="black", markersize=3, zorder=6)
        axes[0].annotate(label, HEXAGON[i], (4, 4), textcoords="offset points", fontsize=9, zorder=6)
    plot_utils.setup_plane(axes[0], (-2.0, 3.6), (-1.8, 2.2), title="凸六角形（タイプ 3）")
    draw_tiles(axes[1], house_tiling(4), HOUSE, "凸五角形（タイプ 1）", lim=2.5)
    return fig


def create_cairo_figure() -> Figure:
    """3.3.4.3.4 のタイリングと、その双対のカイロ・タイリングを重ねた図を作る."""
    fig, ax = plt.subplots(figsize=(4.6, 3.6))
    for t in cairo_tiling():
        plot_utils.draw_polygon(ax, t, facecolor=plot_utils.PALETTE[2], edgecolor="white", linewidth=1.4)
    for poly in make_patch("3.3.4.3.4", 3):
        plot_utils.draw_polygon(ax, poly, facecolor="none", edgecolor="0.2", linewidth=0.5, zorder=3)
    plot_utils.setup_plane(ax, (-2.6, 2.6), (-2.0, 2.0))
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を作る."""
    plot_utils.save_figure(create_triangle_quadrilateral_figure(), images / "ch12_triangle_quadrilateral.svg")
    plot_utils.save_figure(create_hexagon_pentagon_figure(), images / "ch12_hexagon_pentagon.svg")
    plot_utils.save_figure(create_cairo_figure(), images / "ch12_cairo.svg")


def main() -> None:
    """各タイリングで頂点のまわりの内角の和を確かめ、図を表示する."""
    tri = np.array([[0.0, 0.0], [1.3, 0.2], [0.4, 0.9]])
    concave = np.array([[0.0, 0.0], [1.3, 0.0], [0.7, 0.35], [0.4, 1.0]])
    angles = []
    for i in range(6):
        p = HEXAGON[i - 1] - HEXAGON[i]
        q = HEXAGON[(i + 1) % 6] - HEXAGON[i]
        angles.append(math.degrees(math.acos(float(np.dot(p, q) / (np.linalg.norm(p) * np.linalg.norm(q))))))
    print("タイプ 3 の六角形の内角:", " ".join(f"{a:.1f}" for a in angles))
    print(f"六角形の面積: {polygon_area(HEXAGON):.4f}")
    checks = [("三角形", triangle_tiling(tri, 5)), ("凹四角形", quadrilateral_tiling(concave, 6)),
              ("六角形（タイプ 3）", hexagon_tiling(HEXAGON, 8.0)), ("五角形（タイプ 1）", house_tiling(4))]
    for label, tiles in checks:
        print(f"{label}: 内角の和と 360° の差の最大値 = {math.degrees(max_angle_error(tiles, 2.0)):.2e}°")
    plot_utils.setup_font()
    create_triangle_quadrilateral_figure()
    create_hexagon_pentagon_figure()
    plt.show()


if __name__ == "__main__":
    main()
