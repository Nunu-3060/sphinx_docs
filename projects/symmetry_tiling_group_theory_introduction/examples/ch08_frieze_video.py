"""第 8 章 モチーフからフリーズ模様ができる過程を動画にする.

7 種類のフリーズ群について順に、次の過程を見せる。

1. 1 個のモチーフを置く。
2. 1 周期の中で、群の変換の代表による像を 1 個ずつ加える。
3. 周期 1 の平行移動で、左右に模様を広げる。
4. 最後に、鏡映の軸・映進の軸・回転の中心を重ねて表示する。
"""

from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.artist import Artist

import plot_utils
from frieze import (FRIEZE_GROUPS, STRIP_HALF_WIDTH, Points, draw_symmetry_elements, find_symmetry_elements,
                    frieze_polygons, frieze_translations)

FPS = 24
FRAMES_PER_GROUP = 84  # 1 つの群に 3.5 秒
X_RANGE = (-1.6, 2.6)
PERIODS = (-4, 4)


def ordered_pieces(name: str) -> list[tuple[Points, int]]:
    """模様の像を、表示する順（周期 0 の中の代表の順、次に周期 0 から近い順）に並べて返す."""
    group = FRIEZE_GROUPS[name]
    pieces = frieze_polygons(group, PERIODS)
    n_ops = len(group.ops)
    periods = list(range(PERIODS[0], PERIODS[1] + 1))
    indexed = [(periods[i // n_ops], i % n_ops, piece) for i, piece in enumerate(pieces)]
    indexed.sort(key=lambda item: (abs(item[0]), item[0] < 0, item[1]))
    return [piece for _, _, piece in indexed]


def make_video(path: Path) -> None:
    """動画を path に保存する."""
    fig, ax = plt.subplots(figsize=(8.0, 3.2), dpi=100)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.02)
    names = list(FRIEZE_GROUPS)
    pieces = {name: ordered_pieces(name) for name in names}
    w = STRIP_HALF_WIDTH
    elements = {name: find_symmetry_elements(FRIEZE_GROUPS[name].ops, frieze_translations(10),
                                             (X_RANGE[0], X_RANGE[1], -w, w)) for name in names}

    def update(frame: int) -> Sequence[Artist]:
        name = names[frame // FRAMES_PER_GROUP]
        local = frame % FRAMES_PER_GROUP
        group = FRIEZE_GROUPS[name]
        ax.clear()
        ax.fill_between(X_RANGE, -w, w, color="0.95", zorder=0)
        n_ops = len(group.ops)
        all_pieces = pieces[name]
        # 最初の 8 コマはモチーフ 1 個、次に周期 0 の代表を 8 コマごと、その後は残りを順に加える
        if local < 8:
            visible = 1
        elif local < 8 + 8 * (n_ops - 1):
            visible = 1 + (local - 8) // 8 + 1
        else:
            rest = local - 8 - 8 * (n_ops - 1)
            visible = min(len(all_pieces), n_ops + rest * 2)
        for i, (points, c) in enumerate(all_pieces[:visible]):
            newest = i == visible - 1 and visible < len(all_pieces)
            plot_utils.draw_polygon(ax, points, facecolor=plot_utils.PALETTE[c],
                                    linewidth=2.0 if newest else 0.6, edgecolor="black" if newest else "0.2")
        if local >= FRAMES_PER_GROUP - 22:
            draw_symmetry_elements(ax, elements[name], marker_size=0.05)
        plot_utils.setup_plane(ax, X_RANGE, (-0.6, 0.6))
        ax.set_title(f"{group.name}（{group.orbifold}、{group.nickname}）", fontsize=15)
        return []

    plot_utils.save_video(fig, update, FRAMES_PER_GROUP * len(names), path, fps=FPS)


def make_figures(images: Path, videos: Path) -> None:
    """動画を書き出す."""
    if plot_utils.videos_enabled():
        make_video(videos / "ch08_frieze_build.mp4")


def main() -> None:
    """動画を作り、カレントフォルダーに ch08_frieze_build.mp4 として保存する（ffmpeg が必要）."""
    plot_utils.setup_font()
    make_video(Path("ch08_frieze_build.mp4"))
    print("ch08_frieze_build.mp4 を保存した")


if __name__ == "__main__":
    main()
