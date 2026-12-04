"""第 14 章：正多面体を球面に投影し、球面タイリング {p, q} として描く.

正多面体の頂点を単位球面に置き、辺を大円の弧として描く。手前側の弧は
実線、奥側の弧は薄い線で描く。シュレーフリ記号 {p, q} と、
(p - 2)(q - 2) < 4 から求めた面の数 F = 4q / (4 - (p - 2)(q - 2)) も表示する。
"""

import itertools
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Circle
from numpy.typing import NDArray

import plot_utils

Points = NDArray[np.float64]
PHI = (1.0 + math.sqrt(5.0)) / 2.0  # 黄金比


def cyclic(points: list[tuple[float, float, float]]) -> list[tuple[float, float, float]]:
    """座標を巡回させた (x, y, z)、(y, z, x)、(z, x, y) をすべて返す."""
    result = []
    for x, y, z in points:
        result += [(x, y, z), (y, z, x), (z, x, y)]
    return result


def signs(x: float, y: float, z: float) -> list[tuple[float, float, float]]:
    """0 でない座標の符号をすべての組み合わせで変えた点の一覧を返す（重複は除く）."""
    result = set()
    for sx, sy, sz in itertools.product((1.0, -1.0), repeat=3):
        result.add((sx * x, sy * y, sz * z))
    return sorted(result)


def polyhedron_vertices(name: str) -> Points:
    """正多面体の頂点の座標を、単位球面上に正規化して返す."""
    if name == "正四面体":
        v = [(1.0, 1.0, 1.0), (1.0, -1.0, -1.0), (-1.0, 1.0, -1.0), (-1.0, -1.0, 1.0)]
    elif name == "立方体":
        v = signs(1.0, 1.0, 1.0)
    elif name == "正八面体":
        v = cyclic([(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)])
    elif name == "正十二面体":
        v = signs(1.0, 1.0, 1.0) + cyclic(signs(0.0, 1.0 / PHI, PHI))
    elif name == "正二十面体":
        v = cyclic(signs(0.0, 1.0, PHI))
    else:
        raise ValueError(name)
    points = np.array(sorted(set(v)))
    result: Points = points / np.linalg.norm(points, axis=1, keepdims=True)
    return result


def edges(vertices: Points) -> list[tuple[int, int]]:
    """最も近い頂点どうしを結んだ辺の一覧を返す."""
    n = len(vertices)
    d = np.linalg.norm(vertices[:, None, :] - vertices[None, :, :], axis=2)
    shortest = np.min(d[d > 1e-9])
    return [(i, j) for i in range(n) for j in range(i + 1, n) if abs(d[i, j] - shortest) < 1e-6]


def view_rotation() -> Points:
    """立体を斜めから見るための回転行列を返す."""
    a, b = math.radians(25.0), math.radians(-35.0)
    rx = np.array([[1.0, 0.0, 0.0], [0.0, math.cos(a), -math.sin(a)], [0.0, math.sin(a), math.cos(a)]])
    ry = np.array([[math.cos(b), 0.0, math.sin(b)], [0.0, 1.0, 0.0], [-math.sin(b), 0.0, math.cos(b)]])
    result: Points = rx @ ry
    return result


def great_arc(u: Points, v: Points, n: int = 40) -> Points:
    """単位ベクトル u、v を結ぶ大円の弧の点列を返す（球面線形補間）."""
    omega = math.acos(float(np.clip(np.dot(u, v), -1.0, 1.0)))
    t = np.linspace(0.0, 1.0, n)[:, None]
    result: Points = (np.sin((1.0 - t) * omega) * u + np.sin(t * omega) * v) / math.sin(omega)
    return result


# 名前、シュレーフリ記号 {p, q}
POLYHEDRA = [("正四面体", 3, 3), ("立方体", 4, 3), ("正八面体", 3, 4), ("正十二面体", 5, 3), ("正二十面体", 3, 5)]


def create_figure() -> Figure:
    """5 つの球面タイリングを並べた図を返す."""
    fig, axes = plt.subplots(1, 5, figsize=(12.5, 3.2))
    rotation = view_rotation()
    for ax, (name, p, q) in zip(axes, POLYHEDRA):
        vertices = polyhedron_vertices(name) @ rotation.T
        ax.add_patch(Circle((0.0, 0.0), 1.0, facecolor="#EAF2F8", edgecolor="0.3", linewidth=1.0))
        for i, j in edges(vertices):
            arc = great_arc(vertices[i], vertices[j])
            front = arc[:, 2] >= 0.0
            # 手前（z ≥ 0）と奥で線の種類を変える
            for mask, style in ((front, dict(color=plot_utils.PALETTE[0], linewidth=1.6)),
                                (~front, dict(color="0.7", linewidth=0.8))):
                segment = np.where(mask[:, None], arc, np.nan)
                ax.plot(segment[:, 0], segment[:, 1], **style)
        faces = 4 * q // (4 - (p - 2) * (q - 2))
        plot_utils.setup_plane(ax, (-1.1, 1.1), (-1.1, 1.1))
        ax.set_title(f"{{{p}, {q}}} {name}\n面の数 {faces}", fontsize=11)
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を保存する."""
    plot_utils.save_figure(create_figure(), images / "ch14_spherical.svg")


def main() -> None:
    """各正多面体の頂点・辺・面の数を表示し、図を表示する."""
    plot_utils.setup_font()
    for name, p, q in POLYHEDRA:
        vertices = polyhedron_vertices(name)
        e = len(edges(vertices))
        f = 2 * e // p
        print(f"{{{p}, {q}}} {name}: V = {len(vertices)}, E = {e}, F = {f}, V - E + F = {len(vertices) - e + f}")
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
