"""ロゼット模様（C_n と D_n の対称性を持つ模様）を描く（第 7 章）.

* 対称性を持たない花びらの形に、巡回群 C_n または二面体群 D_n のすべての元を
  作用させ、像を重ねてロゼット模様を作る。
* WebGL の万華鏡のデモ（glsl/kaleidoscope.frag）と同じ計算を NumPy で行い、
  デモが動かない環境で代わりに表示する静止画を作る。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from numpy.typing import NDArray
from PIL import Image

import plot_utils
from rosette import cyclic_group, dihedral_group, orbit_polygons, petal_motif
from symmetry import apply, rotation

FloatArray = NDArray[np.float64]


def rosette_group(n: int, mirror: bool) -> list[NDArray[np.float64]]:
    """C_n（mirror=False）または D_n（mirror=True）の元の行列の一覧を返す."""
    named = dihedral_group(n) if mirror else cyclic_group(n)
    return [m for _, m in named]


def draw_rosette(ax: Axes, n: int, mirror: bool) -> None:
    """ax に、C_n または D_n の対称性を持つロゼット模様を描く."""
    # 花びらを基本領域（中心角 π/n の扇形）の中に収まるように細くし、扇形の中央の向きに回す。
    # 花びらの各点の偏角の絶対値が、扇形の半分の角度の 85% 以下になるように縦方向を縮める
    half = math.pi / (2.0 * n)
    petal = petal_motif()
    widest = float(np.max(np.abs(petal[:, 1]) / petal[:, 0]))
    scale = min(1.0, math.tan(0.85 * half) / widest)
    motif = apply(rotation(half), petal * np.array([1.0, scale]))
    group = rosette_group(n, mirror)
    for i, polygon in enumerate(orbit_polygons(motif, group)):
        # 回転で移った像は青、鏡映で移った像は橙で塗る
        color = plot_utils.PALETTE[0] if i < n else plot_utils.PALETTE[1]
        plot_utils.draw_polygon(ax, polygon, facecolor=color, edgecolor="0.2", linewidth=0.6, alpha=0.9)
    if mirror:
        for k in range(n):
            angle = math.pi * k / n
            d = 1.35 * np.array([math.cos(angle), math.sin(angle)])
            plot_utils.draw_mirror(ax, -d, d, linewidth=0.8)
    name = f"$D_{{{n}}}$" if mirror else f"$C_{{{n}}}$"
    plot_utils.setup_plane(ax, (-1.4, 1.4), (-1.4, 1.4), title=name)


def create_figure() -> Figure:
    """C_3、C_4、C_6 と D_3、D_4、D_6 のロゼット模様を並べた図を作る."""
    fig, axes = plt.subplots(2, 3, figsize=(7.5, 5.2))
    for col, n in enumerate((3, 4, 6)):
        draw_rosette(axes[0][col], n, mirror=False)
        draw_rosette(axes[1][col], n, mirror=True)
    fig.subplots_adjust(wspace=0.05, hspace=0.2)
    return fig


def smoothstep(edge0: float, edge1: float, x: FloatArray) -> FloatArray:
    """GLSL の smoothstep と同じ計算（edge0 から edge1 へなめらかに 0 から 1 に変わる）."""
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    result: FloatArray = t * t * (3.0 - 2.0 * t)
    return result


def mix(a: FloatArray, b: tuple[float, float, float], w: FloatArray) -> FloatArray:
    """GLSL の mix と同じ計算（色 a と色 b を重み w で混ぜる）."""
    result: FloatArray = a * (1.0 - w[..., None]) + np.asarray(b) * w[..., None]
    return result


def kaleidoscope_image(width: int, height: int, n: int, mirror: bool, lines: bool) -> FloatArray:
    """glsl/kaleidoscope.frag と同じ模様を、時刻 0 の状態で計算して RGB の配列（0〜1）で返す."""
    y, x = np.mgrid[0:height, 0:width] + 0.5
    px = (x - 0.5 * width) / height
    py = ((height - y) - 0.5 * height) / height  # 画像は上から下へ、GLSL は下から上へ数える
    sector = 2.0 * math.pi / n
    r = np.hypot(px, py)
    a = np.mod(np.arctan2(py, px), sector)
    if mirror:
        a = np.minimum(a, sector - a)
    qx, qy = r * np.cos(a), r * np.sin(a)

    color = np.ones((height, width, 3)) * np.array([0.97, 0.96, 0.93])
    aa = 0.004
    circles = [((0.30, 0.09), 0.075, (0.0, 0.447, 0.698)),
               ((0.20, 0.10), 0.045, (0.902, 0.624, 0.0)),
               ((0.40, 0.17), 0.05, (0.0, 0.620, 0.451)),
               ((0.08, 0.02), 0.03, (0.800, 0.475, 0.655))]
    for (cx, cy), radius, rgb in circles:
        color = mix(color, rgb, smoothstep(radius + aa, radius, np.hypot(qx - cx, qy - cy)))
    arc = np.abs(np.hypot(qx - 0.25, qy + 0.05) - 0.2)
    color = mix(color, (0.15, 0.15, 0.15), smoothstep(0.007 + aa, 0.007, arc))

    if lines:
        pixel = 1.0 / height
        step = sector * 0.5 if mirror else sector
        b = np.mod(np.arctan2(py, px), step)
        d = r * np.sin(np.minimum(b, step - b))
        line_color = (0.835, 0.369, 0.0) if mirror else (0.4, 0.4, 0.4)
        color = mix(color, line_color, smoothstep(1.5 * pixel, 0.5 * pixel, d))
    return color


def save_image(color: FloatArray, path: Path) -> None:
    """RGB の配列（0〜1）を PNG 画像として保存する."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.uint8(np.clip(color, 0.0, 1.0) * 255.0 + 0.5)).save(path, optimize=True)


def make_figures(images: Path, videos: Path) -> None:
    """ロゼット模様の図と、万華鏡のデモの代わりの静止画を作る."""
    plot_utils.save_figure(create_figure(), images / "ch07_rosettes.svg")
    save_image(kaleidoscope_image(800, 360, n=6, mirror=True, lines=True), images / "ch07_kaleidoscope.png")


def main() -> None:
    """ロゼット模様の図と、万華鏡の静止画を表示する."""
    plot_utils.setup_font()
    create_figure()
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    ax.imshow(kaleidoscope_image(800, 360, n=6, mirror=True, lines=True))
    ax.axis("off")
    plt.show()


if __name__ == "__main__":
    main()
