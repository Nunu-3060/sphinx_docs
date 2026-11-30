"""8 章（パターンの選択）の図を作る。"""

from __future__ import annotations

import numpy as np

from common import image_panels, log, output_dir, plt, save
from laplacian import FloatArray
from models import FitzHughNagumo, GiererMeinhardt, Schnakenberg
from solver import SpectralSolver, random_perturbation, simulate_euler
from swift_hohenberg import simulate, stability_limits

OUT = output_dir(__file__)
CASES = ((0.1, 0.0), (0.05, 0.3), (0.05, -0.3), (0.8, 0.3))


def sh_patterns() -> None:
    """Swift-Hohenberg 方程式の 4 つの例。"""
    fields = [simulate(eps, g) for eps, g in CASES]
    titles = [f"ε = {eps}, g = {g}" for eps, g in CASES]
    image_panels(fields, titles, OUT / "sh_patterns.png", cmap="viridis")


def sh_diagram() -> None:
    """(g, ε) 平面での縞と六方格子の安定領域（振幅方程式による）。"""
    g = np.linspace(-0.45, 0.45, 300)
    exists = np.array([stability_limits(x)["hexagon_exists"] for x in g])
    stripe = np.array([stability_limits(x)["stripe_stable"] for x in g])
    hexagon = np.array([stability_limits(x)["hexagon_stable"] for x in g])
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.plot(g, exists, "k-", lw=1.0, label="六方格子が現れる下限")
    ax.plot(g, stripe, "b--", lw=1.2, label="縞が安定になる下限")
    ax.plot(g, hexagon, "r-.", lw=1.2, label="六方格子が安定な上限")
    ax.fill_between(g, np.maximum(exists, 0.0), hexagon, color="tab:red", alpha=0.12)
    ax.fill_between(g, stripe, 1.2, color="tab:blue", alpha=0.10)
    ax.axhline(0.0, color="0.5", lw=0.6)
    for eps, gg in CASES:
        ax.plot(gg, eps, "ko", ms=5)
        ax.annotate(f"({gg}, {eps})", (gg, eps), xytext=(5, 4), textcoords="offset points", fontsize=8)
    ax.set_xlim(-0.45, 0.45)
    ax.set_ylim(-0.05, 1.0)
    ax.set_xlabel("2 次の項の係数 g")
    ax.set_ylabel("ε（しきい値からの距離）")
    ax.legend(fontsize=8, loc="upper center")
    save(fig, OUT / "sh_diagram.png")


def amplitude_branches() -> None:
    """振幅方程式の定常解（縞と六方格子）の振幅。g = 0.3 の場合。"""
    g = 0.3
    gamma, g1, g2 = 2.0 * g, 3.0, 6.0
    limits = stability_limits(g)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    eps = np.linspace(0.0, 0.8, 400)
    stripe = np.sqrt(eps / g1)
    stable = eps >= limits["stripe_stable"]
    ax.plot(eps[stable], stripe[stable], "b-", label="縞（安定）")
    ax.plot(eps[~stable], stripe[~stable], "b:", label="縞（不安定）")
    eps_h = np.linspace(limits["hexagon_exists"], 0.8, 400)
    root = np.sqrt(gamma**2 + 4.0 * eps_h * (g1 + 2.0 * g2))
    upper = (gamma + root) / (2.0 * (g1 + 2.0 * g2))
    lower = (gamma - root) / (2.0 * (g1 + 2.0 * g2))
    stable_h = eps_h <= limits["hexagon_stable"]
    ax.plot(eps_h[stable_h], upper[stable_h], "r-", label="六方格子（安定）")
    ax.plot(eps_h[~stable_h], upper[~stable_h], "r:", label="六方格子（不安定）")
    ax.plot(eps_h[lower > 0], lower[lower > 0], "r:", lw=0.8)
    ax.axhline(0.0, color="k", lw=0.8, label="一様な状態")
    for name, value in limits.items():
        if value > 0:
            ax.axvline(value, color="0.6", lw=0.6, ls="--")
    ax.set_xlim(-0.02, 0.8)
    ax.set_xlabel("ε")
    ax.set_ylabel("振幅 A")
    ax.legend(fontsize=8)
    save(fig, OUT / "amplitude_branches.png")


def rd_selection() -> None:
    """反応拡散系でも、2 次の非線形性の有無と飽和によって斑点と縞が分かれる。"""
    n = 128
    fields = []
    titles = []
    schnakenberg = Schnakenberg()
    gm0 = GiererMeinhardt()
    gm1 = GiererMeinhardt(kappa=0.1)
    fhn = FitzHughNagumo()
    cases = (
        ("Schnakenberg", schnakenberg, schnakenberg.homogeneous_state(), 0.05, 300.0),
        ("FitzHugh-Nagumo 型", fhn, (0.0, 0.0), 0.02, 300.0),
        ("Gierer-Meinhardt（κ = 0）", gm0, gm0.homogeneous_state(), 0.02, 300.0),
        ("Gierer-Meinhardt（κ = 0.1）", gm1, gm1.homogeneous_state(), 0.02, 600.0),
    )
    for title, model, state, dt, t_end in cases:
        u, v = random_perturbation(state, (n, n), 0.01, 1)
        u, v = SpectralSolver(model, (n, n), 1.0, dt).run(u, v, int(round(t_end / dt)))
        fields.append(u)
        titles.append(title)
    image_panels(fields, titles, OUT / "rd_selection.png", cmap="viridis")


def initial_and_boundary() -> None:
    """乱数の種（初期値）と境界条件を変えた FitzHugh-Nagumo 型のパターン。"""
    model = FitzHughNagumo()
    n = 96
    fields: list[FloatArray] = []
    titles = []
    for seed in (1, 2):
        u, v = random_perturbation((0.0, 0.0), (n, n), 0.01, seed)
        u, v = SpectralSolver(model, (n, n), 1.0, 0.02).run(u, v, 15000)
        fields.append(u)
        titles.append(f"周期境界（乱数の種 {seed}）")
    u, v = random_perturbation((0.0, 0.0), (n, n), 0.01, 1)
    u, v = simulate_euler(model, u, v, dt=0.01, dx=1.0, steps=30000, boundary="neumann")
    fields.append(u)
    titles.append("ノイマン境界（乱数の種 1）")
    image_panels(fields, titles, OUT / "initial_boundary.png", cmap="viridis")


if __name__ == "__main__":
    sh_patterns()
    sh_diagram()
    amplitude_branches()
    rd_selection()
    initial_and_boundary()
    log("8 章の図を作った")
