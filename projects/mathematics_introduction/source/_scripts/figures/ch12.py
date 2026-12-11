"""第 12 章 微分積分と実解析 の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from figures import common  # noqa: F401


def epsilon_delta() -> Figure:
    """関数の連続性の ε-δ 定義を図解する (f(a)±ε の帯と a±δ の帯)."""
    def f(x: np.ndarray) -> np.ndarray:
        return 0.5 * x ** 2 + 0.5

    a = 1.2
    fa = float(f(np.array(a)))
    eps = 0.45
    # f は a の近くで単調増加なので、|f(x) - f(a)| < ε となる最大の δ を逆関数から求め、少し小さく取る
    delta = 0.9 * min(np.sqrt(2 * (fa + eps - 0.5)) - a, a - np.sqrt(2 * (fa - eps - 0.5)))

    fig, ax = plt.subplots(figsize=(7, 5))
    x = np.linspace(0, 2.2, 400)
    ax.axhspan(fa - eps, fa + eps, color='tab:orange', alpha=0.18)
    ax.axvspan(a - delta, a + delta, color='tab:blue', alpha=0.18)
    ax.plot(x, f(x), color='black', lw=2, label='$y = f(x)$')
    xs = np.linspace(a - delta, a + delta, 100)
    ax.plot(xs, f(xs), color='tab:red', lw=4, label=r'$|x - a| < \delta$ の部分')
    for y in (fa - eps, fa + eps):
        ax.axhline(y, color='tab:orange', ls='--', lw=1)
    for xv in (a - delta, a + delta):
        ax.axvline(xv, color='tab:blue', ls='--', lw=1)
    ax.plot([a], [fa], 'o', color='black')
    ax.plot([a, a], [0, fa], ':', color='gray')
    ax.plot([0, a], [fa, fa], ':', color='gray')

    ax.set_xticks([a - delta, a, a + delta])
    ax.set_xticklabels([r'$a - \delta$', '$a$', r'$a + \delta$'])
    ax.set_yticks([fa - eps, fa, fa + eps])
    ax.set_yticklabels([r'$f(a) - \varepsilon$', '$f(a)$', r'$f(a) + \varepsilon$'])
    ax.set_xlim(0, 2.2)
    ax.set_ylim(0, 2.9)
    ax.text(1.75, 0.25, r'先に $\varepsilon$ が与えられ、' '\n' r'それに応じて $\delta$ を選ぶ', fontsize=11,
            ha='center', bbox={'facecolor': 'white', 'edgecolor': 'gray'})
    ax.set_title(r'連続性の $\varepsilon$-$\delta$ 定義：$\delta$ の帯に入れば $\varepsilon$ の帯に入る')
    ax.legend(loc='upper left')
    fig.tight_layout()
    return fig


def riemann_lebesgue() -> Figure:
    """リーマン和 (定義域を分割) とルベーグ積分 (値域を分割) の違いを 2 パネルで示す."""
    def f(x: np.ndarray) -> np.ndarray:
        return 1.2 + np.sin(2.2 * x) * 0.8 + 0.3 * x

    x = np.linspace(0, 3, 600)
    y = f(x)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)

    # リーマン和：定義域を等分し、各小区間の左端の値で長方形を作る
    n = 10
    edges = np.linspace(0, 3, n + 1)
    width = edges[1] - edges[0]
    ax1.bar(edges[:-1], f(edges[:-1]), width=width, align='edge', color='tab:blue', alpha=0.35,
            edgecolor='tab:blue')
    ax1.plot(x, y, color='black', lw=2)
    ax1.set_title('リーマン積分：定義域（横軸）を分割する')
    ax1.set_xlabel('$x$\n' '各長方形の面積 =（小区間の幅）$\\times$（その区間での $f$ の値）')
    ax1.set_ylabel('$y$')

    # ルベーグ積分の考え方：値域を分割し、各層 {x : f(x) > y_k} の「長さ」(測度) を測る
    levels = np.linspace(0, 2.6, 14)
    colors = plt.get_cmap('viridis')(np.linspace(0.1, 0.9, len(levels) - 1))
    for k in range(len(levels) - 1):
        lo, hi = levels[k], levels[k + 1]
        mask = y > hi
        ax2.fill_between(x, lo, hi, where=mask, color=colors[k], alpha=0.6, step=None, linewidth=0)
        ax2.axhline(hi, color='gray', lw=0.5)
    ax2.plot(x, y, color='black', lw=2)
    ax2.set_title('ルベーグ積分：値域（縦軸）を分割する')
    ax2.set_xlabel('$x$\n' r'各層の面積 $\approx$（層の厚さ）$\times$（$f(x) > y_k$ となる $x$ の集合の測度）')
    for ax in (ax1, ax2):
        ax.set_xlim(0, 3)
        ax.set_ylim(0, 3.0)
    fig.tight_layout()
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch12_epsilon_delta': epsilon_delta,
    'ch12_riemann_lebesgue': riemann_lebesgue,
}
