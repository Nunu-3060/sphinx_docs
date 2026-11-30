"""4 章（反応）の図を作る。"""

from __future__ import annotations

import numpy as np

from common import log, output_dir, plt, save
from models import Brusselator
from reaction_ode import integrate

OUT = output_dir(__file__)


def phase_portraits() -> None:
    """線形な 2 変数系 dx/dt = A x の相平面図（4 種類）。"""
    cases = [
        ("安定な結節点", np.array([[-1.0, 0.3], [0.2, -2.0]])),
        ("安定な渦状点", np.array([[-0.3, -1.0], [1.0, -0.3]])),
        ("鞍点", np.array([[1.0, 0.0], [0.5, -1.0]])),
        ("不安定な渦状点", np.array([[0.2, -1.0], [1.0, 0.2]])),
    ]
    y, x = np.mgrid[-2:2:40j, -2:2:40j]
    fig, axes = plt.subplots(1, 4, figsize=(11.0, 3.0))
    for ax, (title, a) in zip(axes, cases):
        dx = a[0, 0] * x + a[0, 1] * y
        dy = a[1, 0] * x + a[1, 1] * y
        ax.streamplot(x, y, dx, dy, density=0.8, color="tab:blue", linewidth=0.8, arrowsize=0.8)
        ax.plot(0, 0, "ko", ms=4)
        tr = np.trace(a)
        det = np.linalg.det(a)
        ax.set_title(f"{title}\ntr = {tr:.1f}, det = {det:.2f}", fontsize=9)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
    fig.tight_layout()
    save(fig, OUT / "phase_portraits.png")


def trace_det_plane() -> None:
    """トレースと行列式による平衡点の分類。"""
    fig, ax = plt.subplots(figsize=(6.0, 4.2))
    tr = np.linspace(-3, 3, 300)
    ax.plot(tr, tr**2 / 4.0, "k-", lw=1.2, label="tr² = 4 det")
    ax.axhline(0.0, color="k", lw=1.2)
    ax.axvline(0.0, color="k", lw=1.2, ymin=0.33)
    ax.fill_between(tr[tr < 0], tr[tr < 0] ** 2 / 4.0, 3.0, color="tab:green", alpha=0.15)
    ax.fill_between(tr[tr < 0], 0.0, tr[tr < 0] ** 2 / 4.0, color="tab:green", alpha=0.3)
    ax.fill_between(tr, -1.5, 0.0, color="tab:red", alpha=0.12)
    texts = [
        (-1.9, 2.2, "安定な渦状点"),
        (-2.7, 0.6, "安定な\n結節点"),
        (1.1, 2.2, "不安定な渦状点"),
        (2.05, 0.6, "不安定な\n結節点"),
        (-0.3, -0.8, "鞍点"),
    ]
    for tx, ty, text in texts:
        ax.text(tx, ty, text, fontsize=10)
    ax.set_xlim(-3, 3)
    ax.set_ylim(-1.5, 3)
    ax.set_xlabel("トレース tr J")
    ax.set_ylabel("行列式 det J")
    ax.legend(loc="lower right", fontsize=9)
    save(fig, OUT / "trace_det.png")


def brusselator() -> None:
    """Brusselator の相平面図と時系列（a = 1）。"""
    a = 1.0
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
    fig2, axes2 = plt.subplots(1, 2, figsize=(9.6, 2.8), sharey=True)
    u = np.linspace(0.2, 4.0, 400)
    starts = [(0.5, 0.5), (3.0, 1.0), (1.0, 4.0), (2.2, 3.5)]
    for ax, ax2, b in zip(axes, axes2, (1.5, 2.5)):
        model = Brusselator(a=a, b=b)
        # ヌルクライン: f = 0 は v = ((b + 1) u - a) / u²、g = 0 は v = b / u
        ax.plot(u, ((b + 1.0) * u - a) / u**2, color="tab:red", lw=1.5, label="f = 0（u のヌルクライン）")
        ax.plot(u, b / u, color="tab:green", lw=1.5, label="g = 0（v のヌルクライン）")
        for start in starts:
            t, uu, vv = integrate(model, start, 40.0)
            ax.plot(uu, vv, color="tab:blue", lw=0.9)
            ax.plot(*start, "o", color="tab:blue", ms=3)
        ax.plot(a, b / a, "ko", ms=5)
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 5)
        ax.set_xlabel("u")
        ax.set_ylabel("v")
        kind = "平衡点に収束" if b < 1 + a * a else "リミットサイクル"
        ax.set_title(f"b = {b}（{kind}）", fontsize=10)
        ax.legend(fontsize=8, loc="upper right")
        t, uu, vv = integrate(model, (a + 0.1, b / a), 60.0)
        ax2.plot(t, uu, label="u")
        ax2.plot(t, vv, label="v")
        ax2.set_xlabel("時間 t")
        ax2.set_title(f"b = {b}", fontsize=10)
        ax2.legend(fontsize=8)
    fig.tight_layout()
    fig2.tight_layout()
    save(fig, OUT / "brusselator_phase.png")
    save(fig2, OUT / "brusselator_time.png")


if __name__ == "__main__":
    phase_portraits()
    trace_det_plane()
    brusselator()
    log("4 章の図を作った")
