"""6 章（進行波）の図と表を作る。"""

from __future__ import annotations

import numpy as np

from common import image_panels, log, output_dir, plt, save, write_table
from fisher_kpp import simulate
from laplacian import FloatArray, laplacian_2d

OUT = output_dir(__file__)


def fisher_profiles() -> None:
    """Fisher-KPP 方程式の波面が形を保ったまま進む様子。"""
    result = simulate(1.0, 1.0, length=120.0, t_end=40.0, every=5.0)
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    for t, profile in zip(result.times, result.profiles):
        ax.plot(result.x, profile, lw=1.2, label=f"t = {t:g}")
    ax.set_xlabel("位置 x")
    ax.set_ylabel("u")
    ax.legend(fontsize=7, ncol=3, loc="upper right")
    save(fig, OUT / "fisher_profiles.png")


def fisher_speed() -> None:
    """波面の速さの測定と、理論値（2√(Dr)）への近づき方。"""
    cases = ((1.0, 1.0), (0.5, 1.0), (1.0, 0.5), (2.0, 2.0))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.4))
    rows = []
    for d, r in cases:
        result = simulate(d, r, length=400.0, t_end=80.0, every=0.5)
        t = np.array(result.times)
        p = np.array(result.positions)
        c_min = 2.0 * np.sqrt(d * r)
        line = ax1.plot(t, p, label=f"D = {d}, r = {r}")[0]
        # 瞬間の速さ（位置の差分）。最初の過渡的な部分は除く。
        speed = np.gradient(p, t)
        mask = t > 5.0
        ax2.plot(t[mask], speed[mask], color=line.get_color(), lw=1.0)
        # Bramson の補正: 位置 ≈ c t - (3/2) √(D/r) ln t、速さ ≈ c - (3/2) √(D/r) / t
        ax2.plot(t[mask], c_min - 1.5 * np.sqrt(d / r) / t[mask], "k:", lw=0.8)
        ax2.axhline(c_min, color=line.get_color(), lw=0.6, ls="--")
        rows.append([str(d), str(r), f"{c_min:.3f}", f"{result.speed(0.5):.3f}", f"{float(speed[-1]):.3f}"])
    ax1.set_xlabel("時間 t")
    ax1.set_ylabel("波面の位置")
    ax1.legend(fontsize=8)
    ax2.set_xlabel("時間 t")
    ax2.set_ylabel("波面の速さ")
    ax2.set_ylim(0.5, 4.5)
    ax2.plot([], [], "k:", lw=0.8, label="c - 3√(D/r)/(2t)")
    ax2.plot([], [], color="0.5", lw=0.6, ls="--", label="c = 2√(Dr)")
    ax2.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    save(fig, OUT / "fisher_speed.png")
    write_table(OUT / "fisher_speed.inc", ["D", "r", "理論値 2√(Dr)", "測定値（t = 40〜80 の平均）", "測定値（t = 80）"], rows)


def bistable() -> None:
    """双安定な方程式の進行波。a < 1/2 なら u = 1 が、a > 1/2 なら u = 0 が広がる。"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.4))
    for a, style in ((0.2, "-"), (0.7, "--")):
        result = simulate(1.0, 1.0, threshold=a, length=100.0, t_end=40.0, every=10.0, initial_width=50.0)
        for t, profile in zip(result.times, result.profiles):
            ax1.plot(result.x, profile, style, lw=1.0, color=plt.cm.viridis(t / 45.0))
        ax1.plot([], [], style, color="k", label=f"a = {a}")
    ax1.set_xlabel("位置 x")
    ax1.set_ylabel("u")
    ax1.set_title("t = 0, 10, 20, 30, 40（色が明るいほど後）", fontsize=9)
    ax1.legend(fontsize=8)
    a_values = np.linspace(0.05, 0.95, 10)
    measured = []
    rows = []
    for a in a_values:
        result = simulate(1.0, 1.0, threshold=float(a), length=200.0, t_end=40.0, initial_width=100.0)
        measured.append(result.speed())
    for a in (0.1, 0.3, 0.5, 0.7):
        result = simulate(1.0, 1.0, threshold=a, length=200.0, t_end=40.0, initial_width=100.0)
        rows.append([str(a), f"{np.sqrt(2.0) * (0.5 - a):.3f}", f"{result.speed():.3f}"])
    aa = np.linspace(0.0, 1.0, 100)
    ax2.plot(aa, np.sqrt(2.0) * (0.5 - aa), "k-", lw=1.0, label="理論値 √(2Dr)(1/2 - a)")
    ax2.plot(a_values, measured, "o", label="数値計算")
    ax2.axhline(0.0, color="0.6", lw=0.6)
    ax2.set_xlabel("a")
    ax2.set_ylabel("波面の速さ c")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    save(fig, OUT / "bistable.png")
    write_table(OUT / "bistable_speed.inc", ["a", "理論値", "測定値"], rows)


def front_2d() -> None:
    """2 次元の Fisher-KPP 方程式。でこぼこの初期領域から、波面はしだいに円に近づく。"""
    n = 200
    dx = 0.5
    c = (np.arange(n) - n / 2) * dx
    x, y = np.meshgrid(c, c)
    angle = np.arctan2(y, x)
    radius = np.hypot(x, y)
    u: FloatArray = np.where(radius < 8.0 + 5.0 * np.cos(5.0 * angle), 1.0, 0.0)
    dt = 0.05
    fields = [u.copy()]
    titles = ["t = 0"]
    t = 0.0
    for target in (5.0, 10.0, 20.0):
        while t < target - 1e-9:
            u += dt * (laplacian_2d(u, dx, "neumann") + u * (1.0 - u))
            t += dt
        fields.append(u.copy())
        titles.append(f"t = {target:g}")
    image_panels(fields, titles, OUT / "front_2d.png", cmap="viridis", vmin=0.0, vmax=1.0)


if __name__ == "__main__":
    fisher_profiles()
    fisher_speed()
    bistable()
    front_2d()
    log("6 章の図を作った")
