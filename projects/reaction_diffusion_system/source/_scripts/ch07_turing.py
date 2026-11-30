"""7 章（チューリング不安定性）の図・表・動画を作る。"""

from __future__ import annotations

import numpy as np

from common import log, output_dir, plt, save, write_table
from laplacian import FloatArray
from models import GiererMeinhardt, ReactionDiffusionModel, Schnakenberg
from render import VideoWriter, to_rgb, upscale
from solver import SpectralSolver, random_perturbation
from turing_analysis import critical_diffusion_ratio, critical_wavenumber, fastest_wavenumber, growth_rates

OUT = output_dir(__file__)
BASE = Schnakenberg()
STATE = BASE.homogeneous_state()
JAC = BASE.jacobian(*STATE)


def dispersion() -> None:
    """dv を変えたときの分散関係。"""
    dv_c = critical_diffusion_ratio(JAC)
    k = np.linspace(0.0, 1.2, 600)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for dv in (4.0, dv_c, 20.0, 40.0):
        label = f"dv = {dv:.2f}（臨界値）" if dv == dv_c else f"dv = {dv:g}"
        ax.plot(k, growth_rates(JAC, 1.0, dv, k), label=label)
    kc = critical_wavenumber(JAC, 1.0, dv_c)
    ax.plot([kc], [0.0], "ko", ms=4)
    ax.annotate("kc", (kc, 0.0), xytext=(kc + 0.03, -0.12), fontsize=9)
    ax.axhline(0.0, color="k", lw=0.7)
    ax.set_ylim(-0.6, 0.5)
    ax.set_xlabel("波数 k")
    ax.set_ylabel("成長率 Re λ(k)")
    ax.legend(fontsize=8)
    save(fig, OUT / "dispersion.png")


def run_1d(model: ReactionDiffusionModel, state: tuple[float, float], n: int, dx: float, dt: float,
           t_end: float, record: float, amplitude: float = 0.01, seed: int = 0
           ) -> tuple[list[float], list[FloatArray], FloatArray, FloatArray]:
    """1 次元の計算。record ごとの u と、最後の u・v を返す。"""
    u, v = random_perturbation(state, (n,), amplitude, seed)
    solver = SpectralSolver(model, (n,), dx, dt)
    times: list[float] = []
    rows: list[FloatArray] = []
    every = int(round(record / dt))
    steps = int(round(t_end / dt))
    for i in range(steps + 1):
        if i % every == 0:
            times.append(i * dt)
            rows.append(u.copy())
        if i < steps:
            u, v = solver.step(u, v)
    return times, rows, u, v


def linear_growth() -> None:
    """初期の成長率を波数ごとに測り、分散関係と比べる。"""
    n = 1024
    dx = 0.5
    dt = 0.01
    times, rows, _, _ = run_1d(BASE, STATE, n, dx, dt, t_end=12.0, record=0.5, amplitude=1e-6, seed=1)
    k = 2.0 * np.pi * np.fft.rfftfreq(n, d=dx)
    spectra = np.array([np.abs(np.fft.rfft(row - STATE[0])) for row in rows])
    t = np.array(times)
    mask = (t >= 4.0) & (t <= 12.0)
    # 隣り合う波数をまとめて平均し、ばらつきを抑えてから傾き（成長率）を求める。
    group = 8
    usable = (len(k) // group) * group
    k_mean = k[:usable].reshape(-1, group).mean(axis=1)
    log_amp = np.log(spectra[:, :usable] + 1e-30).reshape(len(t), -1, group).mean(axis=2)
    slopes = np.polyfit(t[mask], log_amp[mask], 1)[0]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    kk = np.linspace(0.0, 1.2, 400)
    ax.plot(kk, growth_rates(JAC, BASE.du, BASE.dv, kk), "k-", lw=1.2, label="線形解析（分散関係）")
    sel = k_mean <= 1.2
    ax.plot(k_mean[sel], slopes[sel], "o", ms=4, label="数値計算で測った成長率")
    ax.axhline(0.0, color="0.6", lw=0.6)
    ax.set_ylim(-1.0, 0.6)
    ax.set_xlabel("波数 k")
    ax.set_ylabel("成長率")
    ax.legend(fontsize=8)
    save(fig, OUT / "linear_growth.png")


def turing_1d() -> None:
    """1 次元の Schnakenberg モデルの時空間図と、最後の u・v の分布。"""
    n = 400
    dx = 0.5
    times, rows, u, v = run_1d(BASE, STATE, n, dx, 0.02, t_end=100.0, record=0.5)
    x = np.arange(n) * dx
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 3.8), gridspec_kw={"width_ratios": [1, 1.3]})
    ax1.imshow(np.array(rows), aspect="auto", cmap="viridis", origin="lower",
               extent=(0.0, n * dx, times[0], times[-1]))
    ax1.set_xlabel("位置 x")
    ax1.set_ylabel("時間 t")
    ax1.set_title("u の時空間図", fontsize=10)
    ax2.plot(x, u, label="u")
    ax2.plot(x, v, label="v")
    ax2.set_xlabel("位置 x")
    ax2.set_title("t = 100 の分布", fontsize=10)
    ax2.legend(fontsize=8)
    fig.tight_layout()
    save(fig, OUT / "turing_1d.png")


def phase_relation() -> None:
    """基質枯渇型（Schnakenberg）と活性因子・抑制因子型（Gierer-Meinhardt）の u・v の位置関係。"""
    n = 200
    dx = 0.5
    gm = GiererMeinhardt()
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 3.0))
    cases: list[tuple[str, ReactionDiffusionModel, tuple[float, float], float]] = [
        ("Schnakenberg（基質枯渇型）", BASE, STATE, 0.02),
        ("Gierer-Meinhardt（活性因子・抑制因子型）", gm, gm.homogeneous_state(), 0.01),
    ]
    for ax, (title, model, state, dt) in zip(axes, cases):
        _, _, u, v = run_1d(model, state, n, dx, dt, t_end=200.0, record=200.0, seed=3)
        x = np.arange(n) * dx
        ax.plot(x, u / np.max(u), label="u（最大値で正規化）")
        ax.plot(x, v / np.max(v), label="v（最大値で正規化）")
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("位置 x")
        ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    save(fig, OUT / "phase_relation.png")


def count_peaks(u: FloatArray) -> int:
    """周期境界の配列で、平均より上の山の数を数える。"""
    above = u > np.mean(u)
    return int(np.count_nonzero(above & ~np.roll(above, 1)))


def wavelength_table() -> None:
    """dv ごとに、最も速く成長する波長と、実際にできたパターンの波長を比べる。"""
    n = 1600
    dx = 0.5
    length = n * dx
    rows = []
    for dv in (15.0, 20.0, 40.0, 80.0):
        model = Schnakenberg(dv=dv)
        k_fast, _ = fastest_wavenumber(JAC, 1.0, dv)
        _, _, u, _ = run_1d(model, STATE, n, dx, 0.02, t_end=300.0, record=300.0, seed=2)
        peaks = count_peaks(u)
        # det(k) = du dv q² - h q + det J = 0（q = k²）の 2 つの解の間が不安定な波数の帯域になる。
        h = dv * JAC[0, 0] + JAC[1, 1]
        det = JAC[0, 0] * JAC[1, 1] - JAC[0, 1] * JAC[1, 0]
        root = np.sqrt(h * h - 4.0 * dv * det)
        k_low = np.sqrt((h - root) / (2.0 * dv))
        k_high = np.sqrt((h + root) / (2.0 * dv))
        rows.append([f"{dv:g}", f"{2 * np.pi / k_high:.1f}〜{2 * np.pi / k_low:.1f}", f"{2 * np.pi / k_fast:.1f}",
                     str(peaks), f"{length / peaks:.1f}"])
    write_table(OUT / "wavelength.inc",
                ["dv", "不安定な波長の範囲", "最も速く成長する波長 2π/k*", "山の数（長さ 800）", "パターンの波長"], rows)


def spectrum_and_video() -> None:
    """2 次元のパターンの形成（動画）と、最後のパターンのパワースペクトル。"""
    n = 128
    dx = 1.0
    dt = 0.05
    u, v = random_perturbation(STATE, (n, n), 0.01, 4)
    solver = SpectralSolver(BASE, (n, n), dx, dt)
    scale = 4
    with VideoWriter(OUT / "schnakenberg_2d.mp4", n * scale, n * scale, fps=30) as video:
        def record(_step: int, current: FloatArray, _v: FloatArray) -> None:
            video.write(upscale(to_rgb(current, "viridis", 0.0, 4.0), scale))

        u, v = solver.run(u, v, int(round(150.0 / dt)), every=int(round(0.5 / dt)), callback=record)
    k_fast, _ = fastest_wavenumber(JAC, BASE.du, BASE.dv)
    power = np.abs(np.fft.fftshift(np.fft.fft2(u - np.mean(u)))) ** 2
    k = 2.0 * np.pi * np.fft.fftshift(np.fft.fftfreq(n, d=dx))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.4, 3.8))
    ax1.imshow(u, cmap="viridis", interpolation="nearest")
    ax1.set_axis_off()
    ax1.set_title("t = 150 の u", fontsize=10)
    ax2.imshow(np.log10(power + 1e-6), cmap="magma", extent=(k[0], k[-1], k[-1], k[0]), vmin=0)
    theta = np.linspace(0.0, 2.0 * np.pi, 200)
    ax2.plot(k_fast * np.cos(theta), k_fast * np.sin(theta), "c--", lw=1.0, label="|k| = k*（線形解析）")
    ax2.set_xlim(-1.2, 1.2)
    ax2.set_ylim(-1.2, 1.2)
    ax2.set_xlabel("kx")
    ax2.set_ylabel("ky")
    ax2.set_title("パワースペクトル（対数）", fontsize=10)
    ax2.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    save(fig, OUT / "spectrum.png")


if __name__ == "__main__":
    dispersion()
    linear_growth()
    turing_1d()
    phase_relation()
    wavelength_table()
    spectrum_and_video()
    log("7 章の図を作った")
