"""14 章: 有限要素法の帽子関数と、粗い格子での差分法・有限体積法・有限要素法の解の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from fvm_fem_1d import f_rhs, fdm_system, fem_system, fvm_system, u_exact  # examples/ch14_pde/fvm_fem_1d.py
from matplotlib.figure import Figure
from scipy.sparse.linalg import spsolve

import fig_common


def create_figure() -> Figure:
    """左に帽子関数と検査体積、右に N = 5 の各手法の解を描く."""
    n = 5
    h = 1.0 / n
    nodes = np.linspace(0.0, 1.0, n + 1)
    xf = np.linspace(0.0, 1.0, 501)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.2, 3.4))

    for i in range(1, n):
        phi = np.clip(1.0 - np.abs(xf - nodes[i]) / h, 0.0, None)
        ax1.plot(xf, phi, color=fig_common.COLORS[(i - 1) % len(fig_common.COLORS)],
                 label=rf"$\varphi_{i}$")
    # 有限体積法の検査体積（節点 2 のまわり）
    ax1.axvspan(nodes[2] - h / 2, nodes[2] + h / 2, color=fig_common.GRAY, alpha=0.15)
    ax1.text(nodes[2], 1.08, "検査体積", ha="center", fontsize=8)
    ax1.plot(nodes, np.zeros_like(nodes), "ko", markersize=4)
    ax1.set_ylim(-0.05, 1.2)
    ax1.set_title(f"帽子関数（N = {n}）", fontsize=10)
    ax1.legend(fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.18))

    ax2.plot(xf, u_exact(xf), color=fig_common.GRAY, label="厳密解")
    markers = {"差分法": ("o", fdm_system), "有限体積法": ("s", fvm_system), "有限要素法": ("^", fem_system)}
    for k, (name, (marker, system)) in enumerate(markers.items()):
        a, b = system(f_rhs, n)
        u = np.concatenate([[0.0], np.asarray(spsolve(a.tocsc(), b), dtype=np.float64), [0.0]])
        style = "-" if name == "有限要素法" else "none"
        ax2.plot(nodes, u, marker=marker, linestyle=style, markersize=6, fillstyle="none",
                 color=fig_common.COLORS[k], label=name)
    ax2.set_xlabel("x")
    ax2.set_ylabel("u")
    ax2.set_title(r"$-u'' = f$ の解（$N = 5$）", fontsize=10)
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
