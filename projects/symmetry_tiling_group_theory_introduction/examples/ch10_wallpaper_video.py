"""第 10 章 基本領域から平面が埋まる過程を動画にする（壁紙群 p4g）.

1. 基本領域とモチーフを示す。
2. 変換の代表による基本領域の像を 1 つずつ加えて、単位胞を埋める（変換の種類を表示する）。
3. 格子の平行移動で単位胞を並べ、平面を埋める。
4. 最後に、鏡映の軸・映進の軸・回転の中心を重ねて表示する。
"""

import math
from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.artist import Artist

import plot_utils
from frieze import MOTIF, draw_symmetry_elements, linear_classes
from symmetry import Matrix, apply, classify, compose, translation
from wallpaper import (WALLPAPER_COLORS, WALLPAPER_GROUPS, Points, cartesian_ops, cell_cartesian, domain_cartesian,
                       motif_transform, shift_into_cell, wallpaper_elements)

GROUP = "p4g"
FPS = 24
STEP = 24  # 1 段階に 1 秒
WINDOW = (-2.5, 3.5, -1.2, 2.2)


def describe(m: Matrix) -> str:
    """変換の種類（回転なら角度も）を文字列で返す."""
    kind = classify(m)
    if kind == "回転":
        angle = round(math.degrees(math.atan2(m[1, 0], m[0, 0]))) % 360
        return f"{angle}° の回転"
    return kind


def make_video(path: Path) -> None:
    """動画を path に保存する."""
    group = WALLPAPER_GROUPS[GROUP]
    # 基本領域の像が単位胞の中に来るように、代表に格子の平行移動を合成しておく
    ops = [shift_into_cell(group, m) for m in cartesian_ops(group)]
    classes = linear_classes(ops)
    domain = domain_cartesian(group)
    motif = apply(motif_transform(group), MOTIF)
    a = np.array(group.basis[0])
    b = np.array(group.basis[1])
    # 単位胞を並べる順：中心からの距離（チェビシェフ距離）の小さい順
    rings: list[list[tuple[int, int]]] = [[] for _ in range(4)]
    for i in range(-3, 4):
        for j in range(-3, 4):
            rings[max(abs(i), abs(j))].append((i, j))
    elements = wallpaper_elements(group, WINDOW)
    n_ops = len(ops)
    frames_ops = STEP * n_ops
    frames_tiles = frames_ops + STEP * 3
    total = frames_tiles + 2 * STEP

    fig, ax = plt.subplots(figsize=(8.0, 4.5), dpi=100)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.9, bottom=0.0)

    def draw_piece(g: Matrix, c: int, shift: Points, alpha: float) -> None:
        t = translation(float(shift[0]), float(shift[1]))
        m = compose(t, g)
        plot_utils.draw_polygon(ax, apply(m, domain), facecolor=WALLPAPER_COLORS[c], alpha=0.25 * alpha,
                                edgecolor="0.5", linewidth=0.5)
        plot_utils.draw_polygon(ax, apply(m, motif), facecolor=WALLPAPER_COLORS[c], alpha=alpha, linewidth=0.6)

    def update(frame: int) -> Sequence[Artist]:
        ax.clear()
        if frame < frames_ops:
            # 段階 1・2：単位胞の中の像を 1 つずつ加える
            k = frame // STEP
            fade = min(1.0, (frame % STEP) / 8.0)
            for i in range(k + 1):
                draw_piece(ops[i], classes[i], np.zeros(2), fade if i == k else 1.0)
            plot_utils.draw_polygon(ax, cell_cartesian(group), facecolor="none", edgecolor="0.3", linewidth=1.2)
            title = "基本領域とモチーフ" if k == 0 else f"{describe(ops[k])}による像（{k + 1}/{n_ops}）"
        elif frame < frames_tiles:
            # 段階 3：格子の平行移動で単位胞を並べる
            ring = (frame - frames_ops) // STEP + 1
            fade = min(1.0, ((frame - frames_ops) % STEP) / 8.0)
            for r in range(ring + 1):
                for i, j in rings[r]:
                    for g, c in zip(ops, classes):
                        draw_piece(g, c, i * a + j * b, fade if r == ring else 1.0)
            title = "格子の平行移動で単位胞を並べる"
        else:
            # 段階 4：対称要素を重ねる
            for r in range(4):
                for i, j in rings[r]:
                    for g, c in zip(ops, classes):
                        draw_piece(g, c, i * a + j * b, 0.5)
            draw_symmetry_elements(ax, elements, marker_size=0.06, linewidth=1.2)
            title = "鏡映の軸（実線）・映進の軸（破線）・回転の中心"
        plot_utils.setup_plane(ax, WINDOW[:2], WINDOW[2:])
        ax.set_title(f"{GROUP}：{title}", fontsize=15)
        return []

    plot_utils.save_video(fig, update, total, path, fps=FPS)


def make_figures(images: Path, videos: Path) -> None:
    """動画を書き出す."""
    if plot_utils.videos_enabled():
        make_video(videos / "ch10_fill_plane.mp4")


def main() -> None:
    """動画を作り、カレントフォルダーに ch10_fill_plane.mp4 として保存する（ffmpeg が必要）."""
    plot_utils.setup_font()
    make_video(Path("ch10_fill_plane.mp4"))
    print("ch10_fill_plane.mp4 を保存した")


if __name__ == "__main__":
    main()
