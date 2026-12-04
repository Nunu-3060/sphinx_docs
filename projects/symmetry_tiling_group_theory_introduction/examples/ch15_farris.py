"""第 15 章：複素関数の和で、ロゼット・壁紙・カラー対称性の模様を描く（Farris の手法）.

関数の値 f(z) を、偏角を色相、絶対値を明るさとして色にする（farris.domain_color）。
"""

import math
from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.artist import Artist
from matplotlib.figure import Figure
from PIL import Image

import farris
import plot_utils
from farris import Term


# WebGL デモの表示範囲（画面の高さの半分が |z| = 1.3 にあたる）
DEMO_EXTENT = 1.3


def demo_rosette_terms(n: int, a: float, phase: float) -> list[Term]:
    """WebGL デモ（farris.frag）のロゼットと同じ項を返す.

    f(z) = z^n + a e^{iφ} conj(z)^n - z conj(z) + 0.4 z^{2n} conj(z)^n
    """
    coef = a * complex(math.cos(phase), math.sin(phase))
    return [(1.0, n, 0), (coef, 0, n), (-1.0, 1, 1), (0.4, 2 * n, n)]


# ロゼットの例：名前と項（係数, n, m）。どの項も n - m が回転の位数の倍数になっている
ROSETTES: list[tuple[str, list[Term]]] = [
    ("C5（5 回回転）", [(1.0, 5, 0), (0.6j, 0, 5), (-1.0, 1, 1), (0.5, 6, 1)]),
    ("D5（5 回回転と鏡映）", [(1.0 + 0.3j, 5, 0), (1.0 + 0.3j, 0, 5), (-1.2, 1, 1), (0.5j, 6, 1), (0.5j, 1, 6)]),
    ("C7（7 回回転）", [(1.0, 7, 0), (0.5 - 0.5j, 0, 7), (-1.0, 1, 1), (0.4j, 8, 1)]),
]

# 壁紙の例：群と項（係数, 逆格子の基本ベクトルの係数 n, m）
WALLPAPER_TERMS: list[Term] = [(1.0, 1, 0), (0.6 + 0.4j, 2, 1)]
HEX_TERMS: list[Term] = [(1.0, 1, 0), (0.6 + 0.4j, 3, 1)]
WALLPAPERS: list[tuple[str, list[Term]]] = [("p4", WALLPAPER_TERMS), ("p4m", WALLPAPER_TERMS),
                                            ("p6", HEX_TERMS), ("p6m", HEX_TERMS)]


def rosette_image(terms: Sequence[Term], size: int = 360, extent: float = 1.15) -> np.ndarray:
    """ロゼットの関数を domain coloring で描いた RGB 画像を返す."""
    return farris.domain_color(farris.rosette(farris.grid(size, extent), terms))


def create_rosette_figure() -> Figure:
    """3 つのロゼットを並べた図を返す."""
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.8))
    for ax, (name, terms) in zip(axes, ROSETTES):
        ax.imshow(rosette_image(terms))
        ax.set_title(name)
        ax.axis("off")
    return fig


def create_wallpaper_figure(size: int = 300) -> Figure:
    """4 つの壁紙群の模様を並べた図を返す."""
    fig, axes = plt.subplots(1, 4, figsize=(12.0, 3.4))
    z = farris.grid(size, 1.5)
    for ax, (group, terms) in zip(axes, WALLPAPERS):
        ax.imshow(farris.domain_color(2.0 * farris.wallpaper(z, group, terms)))
        ax.set_title(group)
        ax.axis("off")
    return fig


def create_color_figure() -> Figure:
    """普通の 4 回回転の対称性と、色を反転する 4 回回転の対称性を比べる図を返す.

    右の関数の項は、どれも n - m を 4 で割った余りが 2 である。z を i 倍する（90° 回転）と
    各項は i^{n - m} = -1 倍になるので、f(iz) = -f(z) となる。-1 倍は偏角に π を足すことなので、
    90° 回転すると色相が反対の色（補色）に入れ替わる。
    """
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.9))
    normal: list[Term] = [(1.0, 4, 0), (0.5j, 0, 4), (-0.8, 1, 1), (0.4, 5, 1)]
    reversing: list[Term] = [(1.0, 2, 0), (0.5j, 0, 2), (-0.6, 3, 1), (0.4, 6, 0)]
    for ax, terms, title in ((axes[0], normal, "4 回回転"), (axes[1], reversing, "色を反転する 4 回回転")):
        ax.imshow(rosette_image(terms))
        ax.set_title(title)
        ax.axis("off")
    return fig


def save_png(image: np.ndarray, path: Path) -> None:
    """値が 0〜1 の RGB 配列を PNG で保存する."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(image, 0.0, 1.0) * 255).astype(np.uint8)).save(path, optimize=True)


def save_coefficient_video(path: Path, size: int = 400, seconds: float = 10.0, fps: int = 24) -> None:
    """5 回回転のロゼットで、2 つ目の項の係数 a e^{iφ} を変化させる動画を保存する."""
    fig = plt.figure(figsize=(size / 100.0, size / 100.0), dpi=100)
    ax = fig.add_axes((0.0, 0.0, 1.0, 1.0))
    ax.axis("off")
    picture = ax.imshow(rosette_image(demo_rosette_terms(5, 0.0, 0.0), size, DEMO_EXTENT))
    frames = int(seconds * fps)

    def update(i: int) -> list[Artist]:
        t = i / frames
        a = 0.2 + 0.8 * math.sin(math.pi * t) ** 2   # 大きさ a を 0.2 から 1.0 まで変えて戻す
        phase = 2.0 * math.pi * t                    # 偏角 φ を 1 周させる
        picture.set_data(rosette_image(demo_rosette_terms(5, a, phase), size, DEMO_EXTENT))
        return [picture]

    plot_utils.save_video(fig, update, frames, path, fps=fps, crf=30)


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図、WebGL デモの代わりの静止画、動画を保存する."""
    plot_utils.save_figure(create_rosette_figure(), images / "ch15_rosette.png", dpi=110)
    plot_utils.save_figure(create_wallpaper_figure(), images / "ch15_wallpaper.png", dpi=110)
    plot_utils.save_figure(create_color_figure(), images / "ch15_color_symmetry.png", dpi=110)
    save_png(rosette_image(demo_rosette_terms(5, 0.5, 0.0), 420, DEMO_EXTENT), images / "ch15_farris_demo.png")
    if plot_utils.videos_enabled():
        save_coefficient_video(videos / "ch15_farris.mp4")


def main() -> None:
    """5 回回転のロゼットを表示する."""
    plot_utils.setup_font()
    fig, ax = plt.subplots(figsize=(6.0, 6.0))
    ax.imshow(rosette_image(ROSETTES[0][1], 500))
    ax.set_title(ROSETTES[0][0])
    ax.axis("off")
    plt.show()


if __name__ == "__main__":
    main()
