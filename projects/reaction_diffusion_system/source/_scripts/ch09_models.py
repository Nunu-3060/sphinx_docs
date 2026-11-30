"""9 章（代表的なモデル）の図を作る。"""

from __future__ import annotations

import numpy as np

from common import image_panels, log, output_dir, plt, save
from gray_scott import initial_state, simulate
from laplacian import FloatArray
from models import Brusselator, FitzHughNagumo, GiererMeinhardt, GrayScott, ReactionDiffusionModel, Schnakenberg
from solver import SpectralSolver, random_perturbation

OUT = output_dir(__file__)


def spectral(model: ReactionDiffusionModel, state: tuple[float, float], n: int, dx: float, dt: float,
             t_end: float, seed: int = 1) -> FloatArray:
    u, v = random_perturbation(state, (n, n), 0.01, seed)
    u, v = SpectralSolver(model, (n, n), dx, dt).run(u, v, int(round(t_end / dt)))
    return u


def gallery() -> None:
    """5 つのモデルが作るパターン。"""
    schnakenberg = Schnakenberg()
    brusselator = Brusselator()
    gierer = GiererMeinhardt()
    fhn = FitzHughNagumo()
    fields = [
        spectral(schnakenberg, schnakenberg.homogeneous_state(), 128, 1.0, 0.05, 300.0),
        spectral(brusselator, brusselator.homogeneous_state(), 128, 0.5, 0.01, 150.0),
        spectral(gierer, gierer.homogeneous_state(), 128, 1.0, 0.02, 300.0),
    ]
    u, v = initial_state((128, 128), "random", seed=1)
    _, v = simulate(GrayScott(0.030, 0.062), u, v, 10000)
    fields.append(v)
    fields.append(spectral(fhn, (0.0, 0.0), 128, 1.0, 0.02, 300.0))
    titles = ["Schnakenberg", "Brusselator", "Gierer-Meinhardt", "Gray-Scott（v）", "FitzHugh-Nagumo 型"]
    image_panels(fields, titles, OUT / "gallery.png", cmap="viridis", size=2.2)


def brusselator_regions() -> None:
    """Brusselator のチューリング不安定とホップ不安定の領域と、各領域での計算例。"""
    du, dv = 2.0, 16.0
    eta = np.sqrt(du / dv)
    cases = (
        ("ホップのみ", 0.3, 1.2),
        ("チューリングのみ", 4.5, 7.5),
        ("両方", 1.5, 4.0),
    )
    fig = plt.figure(figsize=(10.0, 6.4))
    grid = fig.add_gridspec(2, 3, height_ratios=[1.15, 1.0])
    ax = fig.add_subplot(grid[0, :2])
    a = np.linspace(0.0, 5.0, 300)
    ax.plot(a, 1.0 + a**2, "r-", label="ホップ: b = 1 + a²")
    ax.plot(a, (1.0 + a * eta) ** 2, "b--", label="チューリング: b = (1 + a√(du/dv))²")
    for title, aa, bb in cases:
        ax.plot(aa, bb, "ko", ms=5)
        ax.annotate(title, (aa, bb), xytext=(6, -4), textcoords="offset points", fontsize=9)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 12)
    ax.set_xlabel("a")
    ax.set_ylabel("b")
    ax.set_title(f"du = {du:g}, dv = {dv:g}", fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    ax_time = fig.add_subplot(grid[0, 2])
    n = 96
    dx = 0.5
    dt = 0.005
    for i, (title, aa, bb) in enumerate(cases):
        model = Brusselator(a=aa, b=bb, du=du, dv=dv)
        u, v = random_perturbation(model.homogeneous_state(), (n, n), 0.01, 2)
        solver = SpectralSolver(model, (n, n), dx, dt)
        times = []
        center = []

        def record(step: int, uu: FloatArray, _v: FloatArray) -> None:
            times.append(step * dt)
            center.append(float(uu[n // 2, n // 2]))

        u, v = solver.run(u, v, int(round(200.0 / dt)), every=20, callback=record)
        ax_time.plot(times, center, lw=0.8, label=title)
        ax_img = fig.add_subplot(grid[1, i])
        ax_img.imshow(u, cmap="viridis", interpolation="nearest")
        ax_img.set_axis_off()
        ax_img.set_title(f"{title}（a = {aa}, b = {bb}）", fontsize=9)
    ax_time.set_xlabel("時間 t")
    ax_time.set_ylabel("中央の点の u")
    ax_time.legend(fontsize=7)
    fig.tight_layout()
    save(fig, OUT / "brusselator_regions.png")


if __name__ == "__main__":
    gallery()
    brusselator_regions()
    log("9 章の図を作った")
