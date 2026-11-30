"""3 章（拡散）の図を作る。"""

from __future__ import annotations

import numpy as np

from common import image_panels, log, output_dir, plt, save
from diffusion import gaussian, simulate
from laplacian import Boundary, FloatArray, laplacian_2d

OUT = output_dir(__file__)


def random_walk() -> None:
    """ランダムウォークする粒子の分布が、拡散方程式の解（ガウス関数）に近づく様子。"""
    rng = np.random.default_rng(0)
    walkers = 20000
    position = np.zeros(walkers)
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = np.linspace(-60, 60, 400)
    colors = ["tab:blue", "tab:orange", "tab:green"]
    done = 0
    for steps, color in zip((25, 100, 400), colors):
        position += rng.choice([-1.0, 1.0], size=(steps - done, walkers)).sum(axis=0)
        done = steps
        # 1 ステップで ±1 動き、偶数・奇数の位置にしか来ないので、幅 2 の区間で数える。
        bins = np.arange(-61, 62, 2)
        ax.hist(position, bins=bins.tolist(), density=True, alpha=0.35, color=color, label=f"{steps} ステップ後（粒子）")
        # h = 1、τ = 1 なので D = h² / (2τ) = 1/2
        ax.plot(x, gaussian(x, float(steps), 0.5), color=color, lw=1.8, label=f"{steps} ステップ後（理論）")
    ax.set_xlabel("位置 x")
    ax.set_ylabel("密度")
    ax.legend(fontsize=8, ncol=2)
    save(fig, OUT / "random_walk.png")


def diffusion_1d() -> None:
    """差分法による数値解と解析解の比較。"""
    n = 400
    length = 40.0
    dx = length / n
    x = (np.arange(n) + 0.5) * dx - length / 2.0
    d = 1.0
    dt = 0.4 * dx**2 / d
    c = gaussian(x, 0.5, d)
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    t = 0.5
    for target in (0.5, 2.0, 8.0, 32.0):
        steps = int(round((target - t) / dt))
        c = simulate(c, d, dx, dt, steps)
        t += steps * dt
        ax.plot(x, c, lw=2.5, alpha=0.5, label=f"t = {target:g}（数値解）")
        ax.plot(x, gaussian(x, t, d), "k--", lw=0.9)
    ax.plot([], [], "k--", lw=0.9, label="解析解")
    ax.set_xlabel("位置 x")
    ax.set_ylabel("濃度 c")
    ax.legend(fontsize=8)
    save(fig, OUT / "diffusion_1d.png")


def fourier_decay() -> None:
    """波数が大きい（細かい）成分ほど速く減衰する。"""
    n = 512
    x = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    dx = x[1] - x[0]
    d = 1.0
    modes = ((1, 1.0), (4, 0.5), (12, 0.3))
    c: FloatArray = sum((a * np.sin(k * x) for k, a in modes), np.zeros(n))
    dt = 0.4 * dx**2 / d
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.4))
    t = 0.0
    for target in (0.0, 0.005, 0.03, 0.3):
        steps = int(round((target - t) / dt))
        c = simulate(c, d, dx, dt, steps, "periodic")
        t += steps * dt
        ax1.plot(x, c, label=f"t = {target:g}")
    ax1.set_xlabel("位置 x")
    ax1.set_ylabel("濃度 c")
    ax1.legend(fontsize=8)
    ax1.set_title("濃度の分布")
    times = np.linspace(0.0, 0.3, 200)
    for k, a in modes:
        ax2.semilogy(times, a * np.exp(-d * k**2 * times), label=f"k = {k}")
    ax2.set_ylim(1e-4, 2.0)
    ax2.set_xlabel("時間 t")
    ax2.set_ylabel("振幅 a exp(-Dk²t)")
    ax2.legend(fontsize=8)
    ax2.set_title("各成分の振幅")
    fig.tight_layout()
    save(fig, OUT / "fourier_decay.png")


def diffusion_2d() -> None:
    """2 次元の拡散。角や細い部分ほど早くならされる。"""
    n = 128
    yy, xx = np.mgrid[0:n, 0:n]
    c: FloatArray = np.zeros((n, n))
    c[(xx // 16 + yy // 16) % 2 == 0] = 1.0
    c[40:88, 40:88] = 0.0
    c[56:72, 20:108] = 1.0
    d = 1.0
    dt = 0.2
    fields = [c.copy()]
    titles = ["t = 0"]
    t = 0.0
    for target in (2.0, 10.0, 50.0):
        while t < target - 1e-9:
            c += dt * d * laplacian_2d(c, 1.0, "neumann")
            t += dt
        fields.append(c.copy())
        titles.append(f"t = {target:g}")
    image_panels(fields, titles, OUT / "diffusion_2d.png", cmap="magma", vmin=0.0, vmax=1.0)


def boundary_conditions() -> None:
    """3 種類の境界条件による違い。"""
    n = 200
    length = 20.0
    dx = length / n
    x = (np.arange(n) + 0.5) * dx
    c0 = np.exp(-((x - 3.0) ** 2))
    d = 1.0
    dt = 0.4 * dx**2 / d
    labels: dict[Boundary, str] = {"periodic": "周期境界", "neumann": "ノイマン境界", "dirichlet": "ディリクレ境界"}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.4))
    times = np.arange(0, 41) * 0.5
    for boundary, label in labels.items():
        c = c0.copy()
        masses = [float(np.sum(c) * dx)]
        for _ in times[1:]:
            c = simulate(c, d, dx, dt, int(round(0.5 / dt)), boundary)
            masses.append(float(np.sum(c) * dx))
        ax1.plot(x, c, label=label)
        ax2.plot(times, masses, label=label)
    ax1.plot(x, c0, "k:", lw=1, label="初期値")
    ax1.set_xlabel("位置 x")
    ax1.set_ylabel("濃度 c")
    ax1.set_title("t = 20 の分布")
    ax1.legend(fontsize=8)
    ax2.set_xlabel("時間 t")
    ax2.set_ylabel("総量 ∫c dx")
    ax2.set_title("総量の変化")
    ax2.set_ylim(0.0, 2.0)
    ax2.legend(fontsize=8)
    fig.tight_layout()
    save(fig, OUT / "boundary.png")


if __name__ == "__main__":
    random_walk()
    diffusion_1d()
    fourier_decay()
    diffusion_2d()
    boundary_conditions()
    log("3 章の図を作った")
