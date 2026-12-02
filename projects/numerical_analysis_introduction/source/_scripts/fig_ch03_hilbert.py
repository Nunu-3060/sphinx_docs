"""3 章: ヒルベルト行列の連立一次方程式の前進誤差・後退誤差・条件数の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
from backward_error import errors_for_hilbert  # examples/ch03_conditioning/backward_error.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """次数 n に対して前進誤差、後退誤差、条件数 × 後退誤差を片対数で描く."""
    ns = list(range(2, 14))
    data = [errors_for_hilbert(n) for n in ns]
    kappa = [d[0] for d in data]
    forward = [d[1] for d in data]
    backward = [d[2] for d in data]
    fig, ax = plt.subplots()
    ax.semilogy(ns, [max(f, 1e-18) for f in forward], "o-", color=fig_common.BLUE, label="前進誤差")
    ax.semilogy(ns, backward, "s-", color=fig_common.GREEN, label="後退誤差")
    ax.semilogy(ns, [k * b for k, b in zip(kappa, backward)], "--", color=fig_common.ORANGE,
                label=r"$\mathrm{cond}(A) \times$ 後退誤差")
    ax.semilogy(ns, kappa, ":", color=fig_common.GRAY, label=r"$\mathrm{cond}(A)$")
    ax.set_xlabel("ヒルベルト行列の次数 n")
    ax.set_ylabel("相対誤差・条件数")
    ax.set_title("np.linalg.solve の前進誤差と後退誤差")
    ax.legend(fontsize=8)
    return fig
