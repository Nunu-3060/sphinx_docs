"""7 章: ハウスホルダー変換（鏡映）の幾何学的な意味の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from householder_qr import householder_vector
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """2 次元のベクトル x を、v に垂直な直線に関して鏡映して -||x|| e1 に移す様子を描く."""
    x = np.array([1.2, 1.6])  # ||x|| = 2
    v = householder_vector(x)
    Hx = x - 2.0 * v * (v @ x) / (v @ v)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, fig_common.WIDTH * 0.7))

    def arrow(p: np.typing.NDArray[np.float64], color: str, text: str, offset: tuple[float, float]) -> None:
        ax.annotate("", xy=(p[0], p[1]), xytext=(0, 0),
                    arrowprops={"arrowstyle": "->", "color": color, "linewidth": 2})
        ax.annotate(text, (p[0], p[1]), textcoords="offset points", xytext=offset, color=color, fontsize=12)

    # 鏡（v に垂直な直線）
    u = np.array([-v[1], v[0]]) / np.linalg.norm(v)
    ax.plot([-2.5 * u[0], 2.5 * u[0]], [-2.5 * u[1], 2.5 * u[1]], color=fig_common.GRAY, linestyle="--",
            label=r"鏡: $\mathbf{v}$ に垂直な直線（超平面）")
    arrow(x, fig_common.BLUE, r"$\mathbf{x}$", (5, 5))
    arrow(Hx, fig_common.RED, r"$H\mathbf{x} = -\|\mathbf{x}\|\mathbf{e}_1$", (-30, 10))
    arrow(v / np.linalg.norm(v) * 1.2, fig_common.GREEN, r"$\mathbf{v} = \mathbf{x} + \|\mathbf{x}\|\mathbf{e}_1$"
          r"（向き）", (5, -5))
    ax.plot([x[0], Hx[0]], [x[1], Hx[1]], color=fig_common.ORANGE, linestyle=":", linewidth=1.5)
    # x 軸上の +||x|| e1（符号を逆に選んだ場合の行き先）
    ax.plot([2.0], [0.0], "o", color=fig_common.GRAY, markersize=5)
    ax.annotate(r"$+\|\mathbf{x}\|\mathbf{e}_1$", (2.0, 0.0), textcoords="offset points", xytext=(-10, -18),
                color=fig_common.GRAY)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.axvline(0, color="black", linewidth=0.6)
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(-1.3, 2.0)
    ax.set_aspect("equal")
    ax.set_title(r"ハウスホルダー変換 $H = I - 2\mathbf{v}\mathbf{v}^{\top} / \mathbf{v}^{\top}\mathbf{v}$ は鏡映")
    ax.legend(loc="lower left", fontsize=8)
    return fig
