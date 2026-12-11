"""第 5 章 数の体系 の図."""

import math
from collections.abc import Callable
from fractions import Fraction

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Arc

from figures import common  # noqa: F401

SQRT2 = math.sqrt(2)


def sqrt2_convergents(count: int) -> list[Fraction]:
    """√2 の連分数 [1; 2, 2, ...] の近似分数を count 個返す."""
    result: list[Fraction] = []
    p_prev, p = 1, 1
    q_prev, q = 0, 1
    result.append(Fraction(p, q))
    for _ in range(count - 1):
        p_prev, p = p, 2 * p + p_prev
        q_prev, q = q, 2 * q + q_prev
        result.append(Fraction(p, q))
    return result


def rational_density() -> Figure:
    """[0, 2] の有理数 (分母が小さいもの) と √2 への有理数近似."""
    fig, (ax_top, ax_bottom) = plt.subplots(2, 1, figsize=(8, 6.4), gridspec_kw={'height_ratios': [3, 2]})

    max_q = 12
    for q in range(1, max_q + 1):
        xs = [p / q for p in range(0, 2 * q + 1) if math.gcd(p, q) == 1]
        ax_top.scatter(xs, [q] * len(xs), s=14, color='tab:blue', zorder=3)
    ax_top.axvline(SQRT2, color='tab:red', linewidth=1.5, label=r'$\sqrt{2}$ (無理数)')
    ax_top.set_xlim(-0.05, 2.05)
    ax_top.set_ylim(max_q + 0.7, 0.3)
    ax_top.set_yticks(range(1, max_q + 1))
    ax_top.set_xlabel('数直線上の位置 $p/q$')
    ax_top.set_ylabel('分母 $q$')
    ax_top.set_title('分母 12 以下の既約分数（分母を大きくするほど点は細かく詰まる）')
    ax_top.legend(loc='lower right')
    ax_top.grid(axis='x', alpha=0.3)

    convergents = sqrt2_convergents(5)[1:]
    label_positions = [(1.50, -0.6), (1.375, 0.6), (1.46, -0.6), (1.435, 0.6)]
    ax_bottom.axhline(0, color='black', linewidth=0.8)
    ax_bottom.axvline(SQRT2, color='tab:red', linewidth=1.5)
    for c, (tx, ty) in zip(convergents, label_positions):
        x = float(c)
        ax_bottom.plot([x], [0], 'o', color='tab:blue')
        ax_bottom.annotate(f'${c.numerator}/{c.denominator}$', xy=(x, 0), xytext=(tx, ty), ha='center',
                           va='center', fontsize=12, arrowprops={'arrowstyle': '-', 'color': 'gray'})
    ax_bottom.text(SQRT2 + 0.002, 0.95, r'$\sqrt{2} = 1.41421\ldots$', color='tab:red', fontsize=11)
    ax_bottom.set_xlim(1.35, 1.52)
    ax_bottom.set_ylim(-1.1, 1.2)
    ax_bottom.set_yticks([])
    ax_bottom.set_title(r'拡大図：$\sqrt{2}$ に左右から交互に近づく有理数 $3/2, 7/5, 17/12, 41/29, \ldots$')
    fig.tight_layout()
    return fig


def draw_vector(ax: Axes, z: complex, color: str, label: str, offset: tuple[float, float]) -> None:
    """原点から複素数 z への矢印を描き、ラベルを付ける."""
    ax.annotate('', xy=(z.real, z.imag), xytext=(0, 0),
                arrowprops={'arrowstyle': '-|>', 'color': color, 'linewidth': 2, 'mutation_scale': 16})
    ax.text(z.real + offset[0], z.imag + offset[1], label, color=color, fontsize=13)


def complex_rotation() -> Figure:
    """複素平面上の z, w, zw (積は偏角の和と絶対値の積)."""
    z = 1.4 * np.exp(1j * math.radians(25))
    w = 1.25 * np.exp(1j * math.radians(50))
    zw = z * w

    fig, ax = plt.subplots(figsize=(6.4, 6.0))
    theta = np.linspace(0, 2 * math.pi, 300)
    ax.plot(np.cos(theta), np.sin(theta), color='gray', linewidth=0.8, linestyle='--')
    ax.text(0.72, -0.82, '単位円', color='gray', fontsize=10)
    ax.axhline(0, color='black', linewidth=0.8)
    ax.axvline(0, color='black', linewidth=0.8)

    draw_vector(ax, complex(z), 'tab:blue', r'$z$', (0.05, -0.12))
    draw_vector(ax, complex(w), 'tab:green', r'$w$', (0.06, 0.02))
    draw_vector(ax, complex(zw), 'tab:red', r'$zw$', (0.06, 0.04))

    for radius, start, end, color, text, label_angle in [
        (0.45, 0, 25, 'tab:blue', r'$\arg z$', 8),
        (0.7, 0, 50, 'tab:green', r'$\arg w$', 8),
        (1.2, 25, 75, 'tab:red', r'$+\arg w$', 62),
    ]:
        ax.add_patch(Arc((0, 0), 2 * radius, 2 * radius, theta1=start, theta2=end, color=color, linewidth=1.5))
        angle = math.radians(label_angle)
        ax.text((radius + 0.04) * math.cos(angle), (radius + 0.04) * math.sin(angle), text, color=color,
                fontsize=10)

    ax.text(-1.15, 1.95, r'$|zw| = |z|\,|w|$', fontsize=12)
    ax.text(-1.15, 1.75, r'$\arg(zw) = \arg z + \arg w$', fontsize=12)
    ax.text(-1.15, 1.55, '（$w$ を掛けると回転と拡大）', fontsize=10)
    ax.set_xlim(-1.3, 2.1)
    ax.set_ylim(-1.1, 2.15)
    ax.set_aspect('equal')
    ax.set_xlabel('実部')
    ax.set_ylabel('虚部')
    ax.set_title('複素数の積：絶対値は掛け算、偏角は足し算')
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch05_rational_density': rational_density,
    'ch05_complex_rotation': complex_rotation,
}
