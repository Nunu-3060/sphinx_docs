"""ド・ブラウンの五重格子法でペンローズタイリングを描く（第 13 章）.

5 方向の平行線の族（五重格子）の図と、五重格子から作ったペンローズタイリングの
画像を作る。画像は WebGL デモ（glsl/penrose.frag）と同じ計算を numpy で行ったもので、
WebGL が使えない環境での代わりの画像にも使う。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray
from PIL import Image

import plot_utils
from penrose import DEFAULT_GAMMA, DIRECTIONS, pentagrid_tiles

THICK_RGB = np.array([0.34, 0.71, 0.91])
THIN_RGB = np.array([0.90, 0.62, 0.0])


def create_lines_figure() -> Figure:
    """五重格子（5 方向の平行線の族）の図を作る."""
    fig, ax = plt.subplots(figsize=(4.0, 4.0))
    t = np.array([-10.0, 10.0])
    for j, (e, g) in enumerate(zip(DIRECTIONS, DEFAULT_GAMMA)):
        normal = np.array([-e[1], e[0]])  # 直線の向き
        for k in range(-8, 9):
            # 直線 y・e_j + γ_j = k 上の点は (k - γ_j) e_j + t × (直線の向き)
            p = (k - g) * e
            ax.plot(p[0] + t * normal[0], p[1] + t * normal[1], color=plot_utils.PALETTE[j], linewidth=0.8)
    plot_utils.setup_plane(ax, (-3.0, 3.0), (-3.0, 3.0))
    return fig


def render(width: int, height: int, scale: float = 12.0, gamma: NDArray[np.float64] = DEFAULT_GAMMA) -> Image.Image:
    """WebGL デモの初期状態と同じ範囲のペンローズタイリングを、画像として描く."""
    px, py = np.meshgrid(np.arange(width) + 0.5, np.arange(height) + 0.5)
    # シェーダーと同じ座標の変換（高さが -0.5〜0.5、それを scale 倍する）
    x = np.column_stack([((px - 0.5 * width) / height).ravel(), ((py - 0.5 * height) / height).ravel()]) * scale
    kind, u, v = pentagrid_tiles(x, gamma, search=2)
    rgb = np.ones((len(x), 3))
    rgb[kind == 1] = THICK_RGB
    rgb[kind == 0] = THIN_RGB
    # 辺までの距離（菱形の角度の sin を掛けて垂直な距離にする）で、辺の近くを暗くする
    sin_angle = np.where(kind == 1, np.sin(np.radians(72.0)), np.sin(np.radians(36.0)))
    edge = np.minimum(np.minimum(u, 1.0 - u), np.minimum(v, 1.0 - v)) * sin_angle
    pixel = scale / height
    shade = 0.15 + 0.85 * np.clip((edge - 0.5 * pixel) / pixel, 0.0, 1.0)
    rgb *= shade[:, None]
    image = (rgb.reshape(height, width, 3)[::-1] * 255).astype(np.uint8)  # 画像は上が先頭の行
    return Image.fromarray(image)


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図と、WebGL デモの代わりの画像を作る."""
    plot_utils.save_figure(create_lines_figure(), images / "ch13_pentagrid_lines.svg")
    images.mkdir(parents=True, exist_ok=True)
    render(800, 400).save(images / "ch13_pentagrid.png", optimize=True)


def main() -> None:
    """五重格子の図と、ペンローズタイリングの画像を表示する."""
    plot_utils.setup_font()
    create_lines_figure()
    fig, ax = plt.subplots()
    ax.imshow(render(600, 300))
    ax.axis("off")
    plt.show()


if __name__ == "__main__":
    main()
