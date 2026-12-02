"""15 章: 最適化手法の誤差の推移の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from opt_gradient_descent import gradient_descent
from opt_newton_bfgs import bfgs, newton_minimize
from opt_rosenbrock import X0, X_STAR, rosenbrock, rosenbrock_grad, rosenbrock_hess


def create_figure() -> Figure:
    """最小点との距離を反復回数に対して描く（横軸は対数）."""
    runs = [
        ("勾配降下法", gradient_descent(rosenbrock, rosenbrock_grad, X0)[1]),
        ("ニュートン法", newton_minimize(rosenbrock, rosenbrock_grad, rosenbrock_hess, X0)[1]),
        ("BFGS 法", bfgs(rosenbrock, rosenbrock_grad, X0)[1]),
    ]
    fig, ax = plt.subplots()
    for name, path in runs:
        err = np.linalg.norm(path - X_STAR, axis=1)
        k = np.arange(1, len(err) + 1)
        mask = err > 0.0
        ax.loglog(k[mask], err[mask], label=name)
    ax.set_xlabel("反復回数 + 1")
    ax.set_ylabel(r"最小点との距離 $\|\mathbf{x}_k - \mathbf{x}^*\|$")
    ax.set_title("ローゼンブロック関数（初期値 $(-1.2, 1)$）")
    ax.legend()
    return fig
