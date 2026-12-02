"""7 章: シフトなし QR 法とシフト付き QR 法の副対角成分の収束の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from qr_algorithm import qr_shifted_symmetric, qr_unshifted, test_matrix

import fig_common


def create_figure() -> Figure:
    """左にシフトなし QR 法の各副対角成分、右にシフト付き QR 法の注目する副対角成分の推移を描く."""
    A = test_matrix()  # 固有値 6, 5, 4, 3, 2, 1
    _, hist = qr_unshifted(A, 200)
    sub = np.array(hist)  # 形は (反復回数 + 1, 5)
    lam = np.array([6.0, 5.0, 4.0, 3.0, 2.0, 1.0])
    k = np.arange(sub.shape[0])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, fig_common.HEIGHT))
    for i in range(5):
        color = fig_common.COLORS[i]
        ax1.semilogy(k, np.maximum(sub[:, i], 1e-17), color=color,
                     label=rf"$|a_{{{i + 2},{i + 1}}}|$（比 {lam[i + 1]:.0f}/{lam[i]:.0f}）")
        ax1.semilogy(k, sub[0, i] * (lam[i + 1] / lam[i]) ** k, color=color, linestyle="--", linewidth=0.8)
    ax1.set_ylim(1e-17, 10)
    ax1.set_xlabel("反復回数 k")
    ax1.set_ylabel("副対角成分の絶対値")
    ax1.set_title(r"シフトなし（破線は $|\lambda_{i+1}/\lambda_i|^k$ の目安）", fontsize=10)
    ax1.legend(fontsize=7, loc="lower left")

    res = qr_shifted_symmetric(A)
    ax2.semilogy(np.maximum(res.last_subdiag, 1e-17), "o-", color=fig_common.RED, markersize=4)
    # 減次した位置（固有値が 1 つ求まった位置）に縦線を引く
    pos = -1
    for it in res.iterations[:-2]:
        pos += it + 1
        ax2.axvline(pos, color=fig_common.GRAY, linestyle=":", linewidth=1.0)
    ax2.set_ylim(1e-17, 10)
    ax2.set_xlabel("通し番号（反復と判定の回数）")
    ax2.set_ylabel(r"右下の副対角成分 $|h_{m,m-1}|$")
    ax2.set_title("ウィルキンソンのシフト付き（縦線で減次）", fontsize=10)
    fig.tight_layout()
    return fig
