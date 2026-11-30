"""13 章（生物のパターン形成：モデル化）の図と動画を作る。"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from common import image_panels, log, output_dir, plt, save
from growing_domain import grow
from laplacian import FloatArray, masked_laplacian_2d
from models import FitzHughNagumo, GiererMeinhardt, Schnakenberg
from render import VideoWriter, to_rgb, upscale
from solver import SpectralSolver, random_perturbation

OUT = output_dir(__file__)


def growing(name: str) -> tuple[str, FloatArray, list[int]]:
    """一様に成長する 1 次元領域での計算。時空間図と山の数を返す。"""
    if name == "schnakenberg":
        model: Schnakenberg | GiererMeinhardt = Schnakenberg()
    else:
        model = GiererMeinhardt(rho0=0.05)
    result = grow(model, model.homogeneous_state())
    image = result.kymograph()
    threshold = float(np.mean(result.rows[-1]))
    counts = result.peak_counts(threshold)
    # 最初は小さな乱れしかないので、パターンができた後（t = 200）から数える。
    start = next(i for i, t in enumerate(result.times) if t >= 200.0)
    return name, image, counts[start:]


def plot_growing(results: list[tuple[str, FloatArray, list[int]]]) -> None:
    titles = {"schnakenberg": "Schnakenberg（山が分裂する）", "gierer": "Gierer-Meinhardt（山の間に挿入される）"}
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 5.0))
    for ax, (name, image, counts) in zip(axes, results):
        masked = np.ma.masked_invalid(image)
        cmap = plt.get_cmap("magma").copy()
        cmap.set_bad("white")
        ax.imshow(masked, aspect="auto", cmap=cmap, origin="lower", extent=(0.0, image.shape[1], 0.0, 1400.0))
        ax.set_title(f"{titles[name]}\n山の数 {counts[0]} → {counts[-1]}", fontsize=10)
        ax.set_xlabel("位置（格子点）")
        ax.set_ylabel("時間 t")
    fig.tight_layout()
    save(fig, OUT / "growing_1d.png")


def tapered() -> FloatArray:
    """太い胴体と細い尾をもつ領域。胴体には斑点、尾には帯ができる。"""
    model = Schnakenberg()
    ny, nx = 72, 400
    dx = 1.25
    y = np.arange(ny)[:, None] + 0.5 - ny / 2
    x = np.arange(nx)[None, :]
    half = np.where(x < 150, 32.0, np.where(x < 210, 32.0 - (x - 150) * (32.0 - 4.0) / 60.0, 4.0))
    mask = np.abs(y) <= half
    u, v = random_perturbation(model.homogeneous_state(), (ny, nx), 0.01, 2)
    dt = 0.8 * dx**2 / (4.0 * model.dv)
    for _ in range(int(250.0 / dt)):
        fu, fv = model.reaction(u, v)
        u = u + dt * (model.du * masked_laplacian_2d(u, mask, dx) + fu)
        v = v + dt * (model.dv * masked_laplacian_2d(v, mask, dx) + fv)
    image = np.where(mask, u, np.nan)
    return image


def plot_tapered(image: FloatArray) -> None:
    fig, ax = plt.subplots(figsize=(10.0, 2.2))
    cmap = plt.get_cmap("viridis").copy()
    cmap.set_bad("white")
    ax.imshow(np.ma.masked_invalid(image), cmap=cmap, interpolation="nearest")
    ax.set_axis_off()
    save(fig, OUT / "tapered.png")


def gradient() -> FloatArray:
    """反応の速さ γ を左から右へ 1 から 0.25 まで減らすと、斑点の間隔が広がる。"""
    base = Schnakenberg()
    ny, nx = 128, 256
    gamma = np.linspace(1.0, 0.25, nx)[None, :] * np.ones((ny, 1))

    class Scaled:
        du = base.du
        dv = base.dv

        def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
            fu, fv = base.reaction(u, v)
            return gamma * fu, gamma * fv

    u, v = random_perturbation(base.homogeneous_state(), (ny, nx), 0.01, 3)
    u, v = SpectralSolver(Scaled(), (ny, nx), 1.0, 0.05).run(u, v, int(400.0 / 0.05))
    return u


def plot_gradient(u: FloatArray) -> None:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.0, 4.6), gridspec_kw={"height_ratios": [3, 1]}, sharex=True)
    ax1.imshow(u, cmap="viridis", interpolation="nearest", aspect="auto")
    ax1.set_axis_off()
    x = np.arange(u.shape[1])
    ax2.plot(x, np.linspace(1.0, 0.25, u.shape[1]), "k-")
    ax2.set_ylabel("γ")
    ax2.set_xlabel("位置（格子点）")
    ax2.set_xlim(0, u.shape[1] - 1)
    fig.tight_layout()
    save(fig, OUT / "gradient.png")


def young_model() -> None:
    """Young の局所活性・遠距離抑制のセル・オートマトン。"""
    n = 200
    yy, xx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n, indexing="ij")
    r = np.hypot(yy, xx)
    fields: list[FloatArray] = []
    titles = []
    for w in (0.25, 0.34, 0.45):
        rng = np.random.default_rng(0)
        kernel = np.where(r <= 3.0, 1.0, np.where(r <= 6.0, -w, 0.0))
        kernel_hat = np.fft.rfft2(kernel)
        state = (rng.random((n, n)) < 0.5).astype(float)
        for _ in range(30):
            activation = np.fft.irfft2(np.fft.rfft2(state) * kernel_hat, s=(n, n))
            state = np.where(activation > 1e-9, 1.0, np.where(activation < -1e-9, 0.0, state))
        fields.append(state)
        titles.append(f"w = {w}")
    image_panels(fields, titles, OUT / "young.png", cmap="gray_r", vmin=0.0, vmax=1.0, size=2.6)


def french_flag() -> None:
    """位置情報モデル（フランス国旗モデル）。濃度勾配としきい値で領域が決まる。"""
    x = np.linspace(0.0, 1.0, 400)
    c = np.exp(-x / 0.3)
    t1, t2 = 0.6, 0.25
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    x1 = -0.3 * np.log(t1)
    x2 = -0.3 * np.log(t2)
    ax.axvspan(0.0, x1, color="#2b4fa8", alpha=0.35)
    ax.axvspan(x1, x2, color="#dddddd", alpha=0.6)
    ax.axvspan(x2, 1.0, color="#d43a3a", alpha=0.35)
    ax.plot(x, c, "k-", lw=2.0, label="モルフォゲンの濃度")
    ax.axhline(t1, color="k", ls="--", lw=0.8)
    ax.axhline(t2, color="k", ls=":", lw=0.8)
    ax.text(0.98, t1 + 0.02, "しきい値 1", ha="right", fontsize=9)
    ax.text(0.98, t2 + 0.02, "しきい値 2", ha="right", fontsize=9)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.05)
    ax.set_xlabel("供給源からの距離")
    ax.set_ylabel("濃度")
    ax.legend(fontsize=9, loc="upper center")
    save(fig, OUT / "french_flag.png")


def dislocation() -> None:
    """縞の分岐点（転位）の移動。縞の間隔が狭すぎると、分岐点が動いて縞が 1 本減る。"""
    model = FitzHughNagumo()
    ny, nx = 128, 256
    dt = 0.05
    k = 2.0 * np.pi * 14 / ny
    yy, xx = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
    # 2 つの点の周りで位相が逆向きに 1 周すると、その間に縞が 1 本余分に挟まる。
    theta = np.arctan2(yy - ny / 2, xx - nx / 4) - np.arctan2(yy - ny / 2, xx - 3 * nx / 4)
    u: FloatArray = 0.6 * np.cos(k * yy + theta)
    v: FloatArray = u - u**3
    solver = SpectralSolver(model, (ny, nx), 1.0, dt)
    fields: list[FloatArray] = []
    titles = []
    with VideoWriter(OUT / "dislocation.mp4", nx * 2, ny * 2, crf=30) as video:
        def record(step: int, current: FloatArray, _v: FloatArray) -> None:
            video.write(upscale(to_rgb(current, "viridis", -1.0, 1.0), 2))
            if step % int(round(200.0 / dt)) == 0:
                fields.append(current.copy())
                titles.append(f"t = {step * dt:g}")

        solver.run(u, v, int(round(800.0 / dt)), every=int(round(4.0 / dt)), callback=record)
    image_panels(fields, titles, OUT / "dislocation.png", cmap="viridis", columns=5, vmin=-1.0, vmax=1.0, size=2.6)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as executor:
        schnakenberg = executor.submit(growing, "schnakenberg")
        gierer = executor.submit(growing, "gierer")
        taper = executor.submit(tapered)
        grad = executor.submit(gradient)
        moving = executor.submit(dislocation)
        young_model()
        french_flag()
        plot_growing([schnakenberg.result(), gierer.result()])
        plot_tapered(taper.result())
        plot_gradient(grad.result())
        moving.result()
    log("13 章の図を作った")
