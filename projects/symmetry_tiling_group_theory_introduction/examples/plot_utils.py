"""本書のサンプルで共通に使う、図と動画の描画の補助関数.

* setup_font()        matplotlib で日本語を表示できるようにする
* setup_plane()       縦横の目盛りを等しくし、軸を消した描画領域にする
* draw_polygon()      多角形を塗りつぶして描く
* draw_polygons()     多角形の一覧をまとめて描く
* draw_mirror()       鏡映の軸（鏡）を描く
* save_figure()       図をファイルに保存する（SVG は毎回同じ内容になるようにする）
* save_video()        アニメーションを mp4 の動画として保存する（ffmpeg を使う）
* videos_enabled()    動画を作るかどうか（make_figures.py の --no-video）を返す
* PALETTE             本書の図で使う色の一覧
"""

import os
from collections.abc import Callable, Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Polygon
from numpy.typing import ArrayLike

# Windows、macOS、Linux で日本語を表示できる代表的なフォント
FONT_CANDIDATES = [
    "Yu Gothic",
    "Meiryo",
    "Hiragino Sans",
    "Noto Sans CJK JP",
    "Noto Sans JP",
    "IPAexGothic",
]

# 本書の図で使う色（色覚の多様性に配慮した Okabe-Ito の配色をもとにしている）
PALETTE = [
    "#0072B2",  # 青
    "#E69F00",  # 橙
    "#009E73",  # 緑
    "#CC79A7",  # 赤紫
    "#56B4E9",  # 空色
    "#D55E00",  # 朱
    "#F0E442",  # 黄
    "#999999",  # 灰
]

# 動画を作らない場合に設定される環境変数（make_figures.py の --no-video）
NO_VIDEO_ENV = "SYMMETRY_NO_VIDEO"

# 鏡映の軸、映進の軸、回転の中心を描く色
MIRROR_COLOR = "#D55E00"
GLIDE_COLOR = "#0072B2"


def setup_font() -> None:
    """日本語を表示できるフォントを matplotlib に設定する.

    候補のフォントのうち、最初に見つかったものを使う。どれも見つからない
    場合は既定のフォントのままになり、日本語の文字は豆腐（□）で表示される。
    """
    available = {font.name for font in font_manager.fontManager.ttflist}
    for name in FONT_CANDIDATES:
        if name in available:
            plt.rcParams["font.family"] = name
            break
    # 日本語フォントの多くはマイナス記号（U+2212）を持たないため、負の数の目盛りにハイフンを使う
    plt.rcParams["axes.unicode_minus"] = False
    # 数式の文字は、本文の数式に近い STIX フォントで描く
    plt.rcParams["mathtext.fontset"] = "stix"


def setup_plane(ax: Axes, xlim: tuple[float, float], ylim: tuple[float, float], title: str | None = None) -> None:
    """表示範囲を設定し、縦横の目盛りを等しくして軸を消す."""
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    if title is not None:
        ax.set_title(title)


def draw_polygon(ax: Axes, points: ArrayLike, facecolor: str = PALETTE[0], edgecolor: str = "0.2",
                 linewidth: float = 0.8, alpha: float = 1.0, zorder: float = 1.0) -> Polygon:
    """頂点の座標の配列 points（形は (n, 2)）を多角形として塗りつぶして描く."""
    patch = Polygon(np.asarray(points, dtype=float), closed=True, facecolor=facecolor, edgecolor=edgecolor,
                    linewidth=linewidth, alpha=alpha, zorder=zorder)
    ax.add_patch(patch)
    return patch


def draw_polygons(ax: Axes, polygons: Sequence[ArrayLike], colors: Sequence[str] | None = None,
                  edgecolor: str = "0.2", linewidth: float = 0.8) -> None:
    """多角形の一覧を描く. colors を省略すると PALETTE の色を順に使う."""
    for i, points in enumerate(polygons):
        color = colors[i % len(colors)] if colors is not None else PALETTE[i % len(PALETTE)]
        draw_polygon(ax, points, facecolor=color, edgecolor=edgecolor, linewidth=linewidth)


def draw_mirror(ax: Axes, p: ArrayLike, q: ArrayLike, glide: bool = False, linewidth: float = 1.5) -> None:
    """点 p と点 q を結ぶ線分を、鏡映の軸（実線）または映進の軸（破線）として描く."""
    p_arr = np.asarray(p, dtype=float)
    q_arr = np.asarray(q, dtype=float)
    color = GLIDE_COLOR if glide else MIRROR_COLOR
    style = "--" if glide else "-"
    ax.plot([p_arr[0], q_arr[0]], [p_arr[1], q_arr[1]], color=color, linestyle=style, linewidth=linewidth,
            zorder=5)


def videos_enabled() -> bool:
    """動画を作るかどうかを返す（make_figures.py に --no-video を指定すると False になる）."""
    return os.environ.get(NO_VIDEO_ENV) is None


def save_figure(fig: Figure, path: Path, dpi: int = 150) -> None:
    """図を path に保存して閉じる.

    拡張子が .svg の場合は、図の中の ID と作成日時を固定し、同じ図からは
    毎回同じ内容のファイルができるようにする（バージョン管理での差分を減らすため）。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".svg":
        plt.rcParams["svg.hashsalt"] = path.stem
        fig.savefig(path, bbox_inches="tight", metadata={"Date": None})
    else:
        fig.savefig(path, bbox_inches="tight", dpi=dpi)
    plt.close(fig)


def save_video(fig: Figure, update: Callable[[int], Sequence[Artist] | None], frames: int, path: Path,
               fps: int = 24, crf: int = 28) -> None:
    """update(i) で i 番目のコマを描くアニメーションを、mp4（H.264）の動画として保存する.

    crf は画質の指定で、値が大きいほど画質が下がりファイルが小さくなる（18〜32 程度）。
    ffmpeg が PATH にある必要がある。
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    def draw(i: int) -> Sequence[Artist]:
        artists = update(i)
        return list(artists) if artists is not None else []

    animation = FuncAnimation(fig, draw, frames=frames, blit=False)
    writer = FFMpegWriter(fps=fps, codec="libx264",
                          extra_args=["-pix_fmt", "yuv420p", "-crf", str(crf), "-preset", "slow",
                                      "-movflags", "+faststart"])
    animation.save(str(path), writer=writer)
    plt.close(fig)
