"""3 章: 前進誤差と後退誤差の関係を示す概念図."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

import fig_common


def _point(ax: Axes, x: float, y: float, text: str, dy: float) -> None:
    """点を描き、その上（dy > 0）または下（dy < 0）に説明の文字を書く."""
    ax.plot([x], [y], "o", color="black", markersize=5)
    ax.text(x, y + dy, text, ha="center", va="bottom" if dy > 0 else "top", fontsize=12)


def _arrow(ax: Axes, start: tuple[float, float], end: tuple[float, float], color: str,
           style: str = "->", linestyle: str = "-") -> None:
    """点と点を結ぶ矢印を描く（点に重ならないように両端を少し縮める）."""
    ax.annotate("", xy=end, xytext=start,
                arrowprops={"arrowstyle": style, "color": color, "linewidth": 1.5, "linestyle": linestyle,
                            "shrinkA": 6, "shrinkB": 6})


def create_figure() -> Figure:
    """入力の空間と出力の空間を左右に描き、厳密な計算と実際の計算を矢印で結ぶ."""
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH * 1.2, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.add_patch(Rectangle((0.3, 0.3), 3.6, 5.0, fill=False, linestyle="--", color=fig_common.GRAY))
    ax.add_patch(Rectangle((8.1, 0.3), 3.6, 5.0, fill=False, linestyle="--", color=fig_common.GRAY))
    ax.text(2.1, 5.55, "入力（データ）", ha="center", fontsize=11)
    ax.text(9.9, 5.55, "出力（答え）", ha="center", fontsize=11)
    x, xd = (2.8, 4.0), (1.4, 1.6)
    y, yd = (9.0, 4.0), (10.4, 1.6)
    _point(ax, *x, "$x$", 0.25)
    _point(ax, *xd, r"$x + \Delta x$", -0.25)
    _point(ax, *y, "$y = f(x)$", 0.25)
    _point(ax, *yd, r"$\hat{y} = f(x + \Delta x)$", -0.25)
    _arrow(ax, x, y, fig_common.BLUE)
    ax.text(5.9, 4.15, "厳密な計算 f", ha="center", color=fig_common.BLUE, fontsize=10)
    _arrow(ax, x, yd, fig_common.RED)
    ax.text(6.4, 3.05, r"実際の計算 $\hat{f}$", ha="center", color=fig_common.RED, fontsize=10)
    _arrow(ax, xd, yd, fig_common.BLUE, linestyle=":")
    ax.text(5.9, 1.25, "厳密な計算 f", ha="center", color=fig_common.BLUE, fontsize=10)
    _arrow(ax, x, xd, fig_common.GREEN, style="<->")
    ax.text(1.0, 3.0, "後退誤差", ha="center", color=fig_common.GREEN, fontsize=10)
    _arrow(ax, y, yd, fig_common.ORANGE, style="<->")
    ax.text(10.9, 3.0, "前進誤差", ha="center", color=fig_common.ORANGE, fontsize=10)
    return fig
