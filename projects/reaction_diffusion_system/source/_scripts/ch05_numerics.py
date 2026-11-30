"""5 章（数値計算の基礎）の図を作る。"""

from __future__ import annotations

from typing import Literal

import numpy as np
from matplotlib.patches import Circle

from common import log, output_dir, plt, save
from diffusion import simulate
from laplacian import FloatArray, laplacian_1d, laplacian_2d

OUT = output_dir(__file__)


def stencils() -> None:
    """5 点と 9 点のステンシルの重み。"""
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.3))
    weights5 = {(0, 0): "-4", (1, 0): "1", (-1, 0): "1", (0, 1): "1", (0, -1): "1"}
    weights9 = {(0, 0): "-20", (1, 0): "4", (-1, 0): "4", (0, 1): "4", (0, -1): "4",
                (1, 1): "1", (-1, 1): "1", (1, -1): "1", (-1, -1): "1"}
    for ax, weights, title in ((axes[0], weights5, "5 点（× 1/Δx²）"), (axes[1], weights9, "9 点（× 1/(6Δx²)）")):
        for i in range(-1, 2):
            ax.plot([-1.5, 1.5], [i, i], color="0.8", lw=0.8)
            ax.plot([i, i], [-1.5, 1.5], color="0.8", lw=0.8)
        for (x, y), w in weights.items():
            color = "tab:red" if (x, y) == (0, 0) else "tab:blue"
            ax.add_patch(Circle((x, y), 0.28, color=color, alpha=0.85))
            ax.text(x, y, w, ha="center", va="center", color="white", fontsize=11)
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-1.6, 1.6)
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(title, fontsize=11)
    save(fig, OUT / "stencils.png")


def isotropy() -> None:
    """回転対称な関数に差分のラプラシアンを適用し、軸方向と斜め方向の誤差を比べる。"""
    n = 64
    dx = 0.5
    c = (np.arange(n) - n // 2) * dx
    x, y = np.meshgrid(c, c)
    r2 = x**2 + y**2
    sigma2 = 2.0
    f = np.exp(-r2 / (2.0 * sigma2))
    exact = f * (r2 / sigma2**2 - 2.0 / sigma2)
    center = n // 2
    index = np.arange(center, n - 4)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.2), sharey=True)
    choices: tuple[Literal[5, 9], ...] = (5, 9)
    for ax, stencil in zip(axes, choices):
        error = laplacian_2d(f, dx, "periodic", stencil=stencil) - exact
        axis_r = (index - center) * dx
        ax.plot(axis_r, error[center, index], "o-", ms=3, label="軸方向（x 軸に沿って）")
        ax.plot(axis_r * np.sqrt(2.0), error[index, index], "s-", ms=3, label="斜め方向（45°）")
        ax.axhline(0.0, color="k", lw=0.6)
        ax.set_xlim(0, 7)
        ax.set_xlabel("中心からの距離 r")
        ax.set_title(f"{stencil} 点のステンシルの誤差", fontsize=10)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("近似値 - 厳密値")
    fig.tight_layout()
    save(fig, OUT / "isotropy.png")


def stability() -> None:
    """安定条件を満たす場合（r = 0.4）と満たさない場合（r = 0.6）。"""
    n = 100
    dx = 1.0
    x = np.arange(n) * dx
    c0 = np.where(np.abs(x - 50) < 10, 1.0, 0.0)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.2), sharey=True)
    for ax, r, step_list in zip(axes, (0.4, 0.6), ((0, 10, 40, 80), (0, 4, 8, 12))):
        for steps in step_list:
            c = simulate(c0, 1.0, dx, r * dx**2, steps)
            ax.plot(x, c, lw=1.0, label=f"{steps} ステップ")
        ax.set_ylim(-1.5, 2.5)
        ax.set_title(f"r = DΔt/Δx² = {r}", fontsize=10)
        ax.set_xlabel("位置 x")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("濃度 c")
    fig.tight_layout()
    save(fig, OUT / "stability.png")


def amplification() -> None:
    """陽的オイラー法の増幅率 G = 1 - 4r sin²(kΔx/2)。"""
    theta = np.linspace(0.0, np.pi, 300)
    fig, ax = plt.subplots(figsize=(6.0, 3.4))
    for r in (0.25, 0.5, 0.6):
        ax.plot(theta, 1.0 - 4.0 * r * np.sin(theta / 2.0) ** 2, label=f"r = {r}")
    ax.axhline(1.0, color="k", lw=0.8, ls="--")
    ax.axhline(-1.0, color="k", lw=0.8, ls="--")
    ax.set_xlabel("kΔx")
    ax.set_ylabel("増幅率 G")
    ax.set_xticks([0, np.pi / 2, np.pi], ["0", "π/2", "π"])
    ax.legend(fontsize=9)
    save(fig, OUT / "amplification.png")


def spectral_laplacian(f: FloatArray, dx: float) -> FloatArray:
    """FFT によるラプラシアン（周期境界）。"""
    k = 2.0 * np.pi * np.fft.rfftfreq(len(f), d=dx)
    result: FloatArray = np.fft.irfft(-(k**2) * np.fft.rfft(f), n=len(f))
    return result


def convergence() -> None:
    """格子を細かくしたときのラプラシアンの誤差（差分法とスペクトル法）。"""
    ns = np.array([8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256])
    errors_fd = []
    errors_sp = []
    for n in ns:
        dx = 2.0 * np.pi / n
        x = np.arange(n) * dx
        f = np.exp(np.sin(x))
        exact = f * (np.cos(x) ** 2 - np.sin(x))
        errors_fd.append(np.max(np.abs(laplacian_1d(f, dx) - exact)))
        errors_sp.append(max(np.max(np.abs(spectral_laplacian(f, dx) - exact)), 1e-16))
    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    ax.loglog(ns, errors_fd, "o-", label="差分法（3 点）")
    ax.loglog(ns, errors_sp, "s-", label="スペクトル法（FFT）")
    ax.loglog(ns, 20.0 * ns.astype(float) ** -2, "k--", lw=0.8, label="傾き -2（誤差 ∝ Δx²）")
    ax.set_xlabel("格子点の数 n")
    ax.set_ylabel("最大誤差")
    ax.legend(fontsize=9)
    save(fig, OUT / "convergence.png")


if __name__ == "__main__":
    stencils()
    isotropy()
    stability()
    amplification()
    convergence()
    log("5 章の図を作った")
