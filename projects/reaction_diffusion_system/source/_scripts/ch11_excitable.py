"""11 章（興奮系と螺旋波）の図と動画を作る。"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp

from common import image_panels, log, output_dir, plt, save
from laplacian import FloatArray, laplacian_1d
from render import VideoWriter, to_rgb, upscale
from spiral_wave import ExcitableMedium, simulate

OUT = output_dir(__file__)
BARKLEY = ExcitableMedium()


def fhn_excitable() -> None:
    """FitzHugh-Nagumo モデル（拡散なし）の興奮性。小さな刺激は減衰し、しきい値を超えると大きく振れる。"""
    a, b, eps = 0.7, 0.8, 0.08

    def rhs(_t: float, y: FloatArray) -> list[float]:
        u, v = float(y[0]), float(y[1])
        return [u - u**3 / 3.0 - v, eps * (u + a - b * v)]

    # 平衡点: u - u³/3 = (u + a) / b の実数解
    roots = np.roots([-1.0 / 3.0, 0.0, 1.0 - 1.0 / b, -a / b])
    u0 = float(next(r.real for r in roots if abs(r.imag) < 1e-9))
    v0 = (u0 + a) / b
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 3.8))
    u = np.linspace(-2.3, 2.3, 300)
    ax1.plot(u, u - u**3 / 3.0, "tab:red", lw=1.2, label="u のヌルクライン v = u - u³/3")
    ax1.plot(u, (u + a) / b, "tab:green", lw=1.2, label="v のヌルクライン v = (u + a)/b")
    for kick, color in ((0.4, "tab:blue"), (0.7, "tab:orange")):
        sol = solve_ivp(rhs, (0.0, 60.0), [u0 + kick, v0], max_step=0.05)
        ax1.plot(sol.y[0], sol.y[1], color=color, lw=1.4, label=f"u を {kick} だけずらした場合")
        ax2.plot(sol.t, sol.y[0], color=color, label=f"u を {kick} だけずらした場合")
    ax1.plot(u0, v0, "ko", ms=4)
    ax1.set_xlim(-2.3, 2.3)
    ax1.set_ylim(-1.0, 1.6)
    ax1.set_xlabel("u")
    ax1.set_ylabel("v")
    ax1.legend(fontsize=7, loc="upper left")
    ax2.set_xlabel("時間 t")
    ax2.set_ylabel("u")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    save(fig, OUT / "fhn_excitable.png")


def pulses_1d() -> None:
    """1 次元の Barkley モデル。両端から出たパルスがぶつかって消える。"""
    n = 400
    dx = 0.5
    dt = 0.02
    u: FloatArray = np.zeros(n)
    v: FloatArray = np.zeros(n)
    u[:6] = 1.0
    u[-6:] = 1.0
    rows = []
    medium = BARKLEY
    for i in range(int(round(70.0 / dt))):
        if i % 10 == 0:
            rows.append(u.copy())
        threshold = (v + medium.b) / medium.a
        u = u + dt * (laplacian_1d(u, dx, "neumann") + u * (1.0 - u) * (u - threshold) / medium.eps)
        v = v + dt * (u - v)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.imshow(np.array(rows), aspect="auto", origin="lower", cmap="inferno", extent=(0.0, n * dx, 0.0, 70.0))
    ax.set_xlabel("位置 x")
    ax.set_ylabel("時間 t")
    save(fig, OUT / "pulses_1d.png")


def spiral_snapshots() -> None:
    """途切れた波の端が巻き込んで螺旋になる様子。"""
    fields: list[FloatArray] = []
    titles = []

    def record(step: int, u: FloatArray) -> None:
        fields.append(u.copy())
        titles.append(f"t = {step * 0.02:g}")

    simulate(BARKLEY, 256, 0.5, 0.02, 40.0, every=400, callback=record)
    image_panels(fields[::2] if len(fields) > 6 else fields, titles[::2] if len(fields) > 6 else titles,
                 OUT / "spiral_snapshots.png", cmap="inferno", vmin=0.0, vmax=1.0, size=2.0)


def target_wave(path_png: str, path_mp4: str) -> None:
    """中央の点を周期的に刺激して作る標的パターン。"""
    n = 256
    dx = 0.5
    dt = 0.02
    medium = BARKLEY
    u: FloatArray = np.zeros((n, n), np.float32)
    v: FloatArray = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n]
    pacemaker = (xx - n / 2) ** 2 + (yy - n / 2) ** 2 < 16
    period = int(round(8.0 / dt))
    steps = int(round(80.0 / dt))
    with VideoWriter(OUT / path_mp4, 512, 512, crf=30) as video:
        for i in range(steps):
            if i % period == 0:
                u[pacemaker] = 1.0
            if i % 25 == 0:
                video.write(upscale(to_rgb(u, "inferno", 0.0, 1.0), 2))
            medium.step(u, v, dt, dx)
    fig, ax = plt.subplots(figsize=(3.2, 3.2))
    ax.imshow(u, cmap="inferno", vmin=0.0, vmax=1.0)
    ax.set_axis_off()
    save(fig, OUT / path_png)


def spiral_video(path: str, medium: ExcitableMedium, time: float, every: int) -> FloatArray:
    with VideoWriter(OUT / path, 512, 512, crf=30) as video:
        def record(_step: int, u: FloatArray) -> None:
            video.write(upscale(to_rgb(u, "inferno", 0.0, 1.0), 2))

        return simulate(medium, 256, 0.5, 0.02, time, every=every, callback=record)


def breakup_pair() -> list[FloatArray]:
    """Bär-Eiswirth モデルで eps を変えた 2 つの計算（安定な螺旋と、破断した螺旋）。"""
    stable = simulate(ExcitableMedium(a=0.84, b=0.07, eps=0.06, variant="breakup"), 256, 0.5, 0.02, 200.0)
    broken = spiral_video("breakup.mp4", ExcitableMedium(a=0.84, b=0.07, eps=0.08, variant="breakup"), 200.0, 50)
    return [stable, broken]


def run_task(name: str) -> list[FloatArray]:
    if name == "spiral":
        spiral_video("spiral.mp4", BARKLEY, 80.0, 20)
    elif name == "target":
        target_wave("target.png", "target.mp4")
    elif name == "breakup":
        return breakup_pair()
    elif name == "small":
        fhn_excitable()
        pulses_1d()
        spiral_snapshots()
    return []


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as executor:
        results = dict(zip(("spiral", "target", "breakup", "small"),
                           executor.map(run_task, ("spiral", "target", "breakup", "small"))))
    image_panels(results["breakup"], ["ε = 0.06（安定な螺旋）", "ε = 0.08（螺旋の破断）"], OUT / "breakup.png",
                 cmap="inferno", vmin=0.0, vmax=1.0, size=3.2)
    log("11 章の図を作った")
