"""11 章: tanh-sinh 公式の変換後の被積分関数と、端点の特異性に対する収束."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from improper_integrals import gauss_legendre, inv_sqrt, log_x, tanh_sinh, tanh_sinh_points
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """左: 変換後の被積分関数 f(x(t)) x'(t)、右: 評価回数と誤差."""
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 3.9))
    ax = axes[0]
    h = 0.01
    x, w = tanh_sinh_points(h, t_max=4.0)
    t = h * np.arange(-(x.size // 2), x.size // 2 + 1)
    keep = (x > 0.0) & (x < 1.0)  # 丸めで端点と一致した点は除く
    ax.semilogy(t[keep], inv_sqrt(x[keep]) * w[keep] / h, label=r"$f(x)=1/\sqrt{x}$")
    ax.semilogy(t[keep], np.abs(log_x(x[keep])) * w[keep] / h, label=r"$f(x)=|\log x|$")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"$|f(x(t))\,x'(t)|$")
    ax.set_title("変換後の被積分関数", fontsize=10)
    ax.legend(loc="lower center", fontsize=8)

    ax = axes[1]
    floor = 1e-17
    for name, f, exact, color in ((r"$1/\sqrt{x}$", inv_sqrt, 2.0, fig_common.BLUE),
                                  (r"$\log x$", log_x, -1.0, fig_common.ORANGE)):
        evals, e_ts, e_gl = [], [], []
        for k in range(0, 7):
            value, n = tanh_sinh(f, 0.0, 1.0, 2.0**-k)
            evals.append(n)
            e_ts.append(max(abs(value - exact), floor))
            e_gl.append(max(abs(gauss_legendre(f, 0.0, 1.0, n) - exact), floor))
        ax.loglog(evals, e_ts, "o-", color=color, markersize=4, label=f"tanh-sinh（{name}）")
        ax.loglog(evals, e_gl, "s--", color=color, markersize=4, label=f"ガウス・ルジャンドル（{name}）")
    ax.set_xlabel("関数の評価回数")
    ax.set_ylabel("絶対誤差")
    ax.set_ylim(1e-17, 1)
    ax.set_title(r"$\int_0^1 f(x)\,dx$ の誤差", fontsize=10)
    ax.legend(loc="lower left", fontsize=7)
    fig.tight_layout()
    return fig
