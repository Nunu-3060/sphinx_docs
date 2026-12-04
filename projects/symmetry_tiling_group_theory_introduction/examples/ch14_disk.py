"""第 14 章：ポアンカレ円板の測地線、距離、円に関する鏡映を描く.

* 左：いくつかの 2 点を結ぶ測地線（単位円に直交する円の弧、または直径）
* 中：原点から双曲距離 1, 2, 3, ... の点（境界に近づくほど詰まって見える）
* 右：単位円に直交する円に関する鏡映（反転）で、点と三角形が移る様子
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Circle

import hyperbolic
import plot_utils


def setup_disk(ax: Axes, title: str) -> None:
    """単位円板（双曲平面全体）を描き、表示範囲を整える."""
    ax.add_patch(Circle((0.0, 0.0), 1.0, facecolor="0.97", edgecolor="0.2", linewidth=1.2))
    plot_utils.setup_plane(ax, (-1.08, 1.08), (-1.08, 1.08), title)


def create_figure() -> Figure:
    """3 つの図を並べた Figure を返す."""
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 4.2))

    # 左：測地線
    ax = axes[0]
    setup_disk(ax, "測地線")
    pairs = [(-0.6 + 0.3j, 0.5 + 0.5j), (-0.7 - 0.2j, 0.6 - 0.4j), (0.1 - 0.8j, 0.2 + 0.85j),
             (-0.8 + 0.0j, 0.8 + 0.0j)]
    for k, (z, w) in enumerate(pairs):
        # 2 点を通る測地線全体（境界から境界まで）を薄く、2 点の間を濃く描く
        whole = hyperbolic.geodesic(z, w, 200)
        # z を原点に移すと測地線は直径になる。直径全体を逆の変換で戻すと測地線全体になる
        w0 = (w - z) / (1.0 - z.conjugate() * w)
        diameter = np.linspace(-0.9999, 0.9999, 400) * (w0 / abs(w0))
        ends = hyperbolic.mobius(diameter.astype(np.complex128), z)
        color = plot_utils.PALETTE[k]
        ax.plot(ends.real, ends.imag, color=color, linewidth=0.8, alpha=0.5)
        ax.plot(whole.real, whole.imag, color=color, linewidth=2.2)
        ax.plot([z.real, w.real], [z.imag, w.imag], "o", color=color, markersize=4)

    # 中：原点から等距離の点
    ax = axes[1]
    setup_disk(ax, "原点からの距離 1, 2, 3, …")
    for d in range(1, 8):
        radius = math.tanh(d / 2.0)  # d = 2 artanh(r) を r について解いた式
        ax.add_patch(Circle((0.0, 0.0), radius, fill=False, edgecolor=plot_utils.PALETTE[0], linewidth=0.8))
        if d <= 3:
            angle = 0.9 - 0.3 * d
            ax.text(radius * math.cos(angle) + 0.02, radius * math.sin(angle), str(d), fontsize=10)
    ax.plot([0.0], [0.0], "o", color="0.2", markersize=4)

    # 右：円に関する鏡映
    ax = axes[2]
    setup_disk(ax, "円に関する鏡映")
    center, radius = 1.2, math.sqrt(1.2 ** 2 - 1.0)  # 単位円に直交する円（d² = r² + 1）
    t = np.linspace(0.0, 2.0 * math.pi, 400)
    circle = center + radius * np.exp(1j * t)
    inside = np.abs(circle) <= 1.0
    ax.plot(np.where(inside, circle.real, np.nan), np.where(inside, circle.imag, np.nan),
            color=plot_utils.MIRROR_COLOR, linewidth=2.0)
    triangle = np.array([0.0 + 0.0j, 0.45 + 0.05j, 0.3 + 0.35j])
    for shape, color in ((triangle, plot_utils.PALETTE[0]),
                         (hyperbolic.invert(triangle, center, radius), plot_utils.PALETTE[2])):
        # 三角形の辺は測地線で描く
        sides = [hyperbolic.geodesic(complex(shape[i]), complex(shape[(i + 1) % 3]), 60) for i in range(3)]
        outline = np.concatenate(sides)
        plot_utils.draw_polygon(ax, np.column_stack([outline.real, outline.imag]), facecolor=color,
                                alpha=0.6)
    ax.text(0.2, -0.12, "元の三角形", fontsize=10, ha="center")
    image_center = complex(np.mean(hyperbolic.invert(triangle, center, radius)))
    ax.text(image_center.real + 0.05, image_center.imag - 0.2, "像", fontsize=10, ha="center")
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を保存する."""
    plot_utils.save_figure(create_figure(), images / "ch14_disk.svg")


def main() -> None:
    """双曲距離の例を表示し、図を表示する."""
    plot_utils.setup_font()
    for r in (0.5, 0.9, 0.99, 0.999):
        print(f"原点から |z| = {r} の点までの双曲距離: {hyperbolic.distance(0j, complex(r)):.3f}")
    a = 0.6 + 0.2j
    z, w = 0.1 + 0.3j, -0.4 + 0.1j
    before = hyperbolic.distance(z, w)
    after = hyperbolic.distance(complex(hyperbolic.mobius(np.array([z]), a)[0]),
                                complex(hyperbolic.mobius(np.array([w]), a)[0]))
    print(f"メビウス変換の前後の距離: {before:.6f} → {after:.6f}")
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
