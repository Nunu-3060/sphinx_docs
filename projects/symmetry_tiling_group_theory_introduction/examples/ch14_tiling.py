"""第 14 章：ポアンカレ円板に双曲タイリング {p, q} を描く.

画素ごとに、その点を基本三角形まで折り畳み（hyperbolic.fold）、使った鏡映の
回数の偶奇で色を決める。メビウス変換で円板の中を移動する動画も作る。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.artist import Artist
from matplotlib.figure import Figure
from PIL import Image

import hyperbolic
import plot_utils


def create_tilings_figure(size: int = 420) -> Figure:
    """4 つの双曲タイリングを並べた図を返す."""
    fig, axes = plt.subplots(1, 4, figsize=(12.0, 3.4))
    for ax, (p, q) in zip(axes, [(7, 3), (5, 4), (4, 5), (3, 8)]):
        ax.imshow(hyperbolic.render_tiling(p, q, size), extent=(-1.0, 1.0, -1.0, 1.0))
        plot_utils.setup_plane(ax, (-1.02, 1.02), (-1.02, 1.02), f"{{{p}, {q}}}")
    return fig


def create_triangle_figure(size: int = 520) -> Figure:
    """(2, 3, 7) 三角形群の三角形と、{7, 3} の正七角形の辺を描いた図を返す."""
    fig, ax = plt.subplots(figsize=(5.0, 5.0))
    ax.imshow(hyperbolic.render_tiling(7, 3, size, mirrors=True), extent=(-1.0, 1.0, -1.0, 1.0))
    plot_utils.setup_plane(ax, (-1.02, 1.02), (-1.02, 1.02))
    return fig


def save_png(image: np.ndarray, path: Path) -> None:
    """値が 0〜1 の RGB 配列を PNG で保存する."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(image, 0.0, 1.0) * 255).astype(np.uint8)).save(path, optimize=True)


def save_moving_video(path: Path, size: int = 480, seconds: float = 12.0, fps: int = 24) -> None:
    """{5, 4} タイリングの中を、メビウス変換で移動していく動画を保存する.

    円板の中心に表示する点 a を、円板の中の閉じた曲線に沿って動かす。
    """
    fig = plt.figure(figsize=(size / 100.0, size / 100.0), dpi=100)
    ax = fig.add_axes((0.0, 0.0, 1.0, 1.0))
    plot_utils.setup_plane(ax, (-1.0, 1.0), (-1.0, 1.0))
    picture = ax.imshow(hyperbolic.render_tiling(5, 4, size), extent=(-1.0, 1.0, -1.0, 1.0))
    frames = int(seconds * fps)

    def update(i: int) -> list[Artist]:
        t = 2.0 * math.pi * i / frames
        a = 0.6 * math.sin(t) + 0.35j * math.sin(2.0 * t)
        picture.set_data(hyperbolic.render_tiling(5, 4, size, a=a))
        return [picture]

    plot_utils.save_video(fig, update, frames, path, fps=fps, crf=30)


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図、WebGL デモの代わりの静止画、動画を保存する."""
    plot_utils.save_figure(create_tilings_figure(), images / "ch14_tilings.png", dpi=120)
    plot_utils.save_figure(create_triangle_figure(), images / "ch14_triangle_group.png", dpi=120)
    save_png(hyperbolic.render_tiling(7, 3, 480), images / "ch14_hyperbolic_demo.png")
    if plot_utils.videos_enabled():
        save_moving_video(videos / "ch14_moving.mp4")


def main() -> None:
    """{p, q} の分類と基本三角形の面積を表示し、{7, 3} のタイリングを表示する."""
    plot_utils.setup_font()
    for p, q in [(3, 3), (4, 4), (6, 3), (7, 3), (5, 4), (4, 5), (3, 8)]:
        value = (p - 2) * (q - 2)
        kind = "球面" if value < 4 else ("ユークリッド平面" if value == 4 else "双曲平面")
        line = f"{{{p}, {q}}}: (p - 2)(q - 2) = {value} → {kind}"
        if value > 4:
            area = math.pi * (0.5 - 1.0 / p - 1.0 / q)
            line += f"、基本三角形の面積 {area:.4f}、正 {p} 角形の面積 {2 * p * area:.4f}"
        print(line)
    fig, ax = plt.subplots(figsize=(6.0, 6.0))
    ax.imshow(hyperbolic.render_tiling(7, 3, 600), extent=(-1.0, 1.0, -1.0, 1.0))
    plot_utils.setup_plane(ax, (-1.02, 1.02), (-1.02, 1.02), "{7, 3}")
    plt.show()


if __name__ == "__main__":
    main()
