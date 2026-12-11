"""第 7 章 線形代数 の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Polygon

from figures import common  # noqa: F401


def arrow(ax: Axes, start: tuple[float, float], end: tuple[float, float], color: str) -> None:
    """start から end への矢印を描く."""
    ax.annotate('', xy=end, xytext=start,
                arrowprops={'arrowstyle': '-|>', 'color': color, 'linewidth': 2, 'mutation_scale': 14})


def determinant_area() -> Figure:
    """単位正方形が行列 A で平行四辺形に移り、面積が |det A| 倍になる様子."""
    a = np.array([[2.0, 1.0], [0.5, 1.5]])
    square = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=float)
    image = square @ a.T

    fig, axes = plt.subplots(1, 2, figsize=(9, 4.4))
    for ax, points, title, e1, e2 in [
        (axes[0], square, '単位正方形（面積 1）', (1.0, 0.0), (0.0, 1.0)),
        (axes[1], image, f'像の平行四辺形（面積 $|\\det A| = {abs(np.linalg.det(a)):.2f}$）',
         (a[0, 0], a[1, 0]), (a[0, 1], a[1, 1])),
    ]:
        ax.add_patch(Polygon(points, closed=True, facecolor='tab:blue', alpha=0.25, edgecolor='tab:blue'))
        arrow(ax, (0, 0), e1, 'tab:red')
        arrow(ax, (0, 0), e2, 'tab:green')
        ax.set_xlim(-0.5, 3.5)
        ax.set_ylim(-0.5, 2.5)
        ax.set_aspect('equal')
        ax.grid(alpha=0.3)
        ax.axhline(0, color='black', linewidth=0.8)
        ax.axvline(0, color='black', linewidth=0.8)
        ax.set_title(title, fontsize=11)
    axes[0].text(1.05, -0.3, r'$\mathbf{e}_1$', color='tab:red', fontsize=13)
    axes[0].text(-0.4, 1.05, r'$\mathbf{e}_2$', color='tab:green', fontsize=13)
    axes[1].text(2.05, 0.3, r'$A\mathbf{e}_1$', color='tab:red', fontsize=13)
    axes[1].text(0.6, 1.6, r'$A\mathbf{e}_2$', color='tab:green', fontsize=13)
    fig.suptitle(r'行列 $A$ の列は $A\mathbf{e}_1 = (2, 0.5)$ と $A\mathbf{e}_2 = (1, 1.5)$', fontsize=12)
    fig.tight_layout()
    return fig


def least_squares() -> Figure:
    """データ点への直線の当てはめ (最小二乗法) と残差."""
    rng = np.random.default_rng(7)
    x = np.linspace(0, 10, 12)
    y = 0.8 * x + 1.5 + rng.normal(0, 1.0, size=x.size)
    design = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    fitted = design @ coef

    fig, ax = plt.subplots(figsize=(7, 4.6))
    for xi, yi, fi in zip(x, y, fitted):
        ax.plot([xi, xi], [yi, fi], color='gray', linewidth=1)
    ax.scatter(x, y, color='tab:blue', zorder=3, label='データ $(x_i, y_i)$')
    grid = np.linspace(-0.5, 10.5, 100)
    ax.plot(grid, coef[0] + coef[1] * grid, color='tab:red',
            label=f'最小二乗直線 $y = {coef[0]:.2f} + {coef[1]:.2f}x$')
    ax.plot([], [], color='gray', label='残差（縦線の長さの二乗和を最小にする）')
    ax.set_xlabel('$x$')
    ax.set_ylabel('$y$')
    ax.legend(loc='upper left')
    ax.grid(alpha=0.3)
    ax.set_title('最小二乗法：観測ベクトルを列空間へ直交射影する')
    fig.tight_layout()
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch07_determinant_area': determinant_area,
    'ch07_least_squares': least_squares,
}
