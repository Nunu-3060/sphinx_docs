"""Gray-Scott モデルの (F, k) パラメータマップを作る。

横軸に k、縦軸に F を割り当て、場所ごとにパラメータが少しずつ違う 1 枚の格子で計算する。
パラメータの変化はゆるやかなので、各点の周りには、ほぼその点のパラメータで
できるパターンが現れる。多数の計算を別々に行う代わりに、1 回の計算で全体を見渡せる。

あわせて、一様な定常状態についての 2 本の曲線を計算する。

* サドル・ノード曲線: 4 (F + k)² = F。この曲線より下では非自明な定常状態が 2 つある。
* ホップ曲線: 非自明な定常状態のうち v が大きい方が、振動的に不安定になる境目。
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np

from gray_scott import step
from laplacian import FloatArray

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

F_RANGE = (0.0, 0.08)
K_RANGE = (0.03, 0.07)


def parameter_grid(ny: int, nx: int) -> tuple[FloatArray, FloatArray]:
    """縦方向に F、横方向に k が変わる配列を作る（上が F の大きい側）。"""
    feed = np.linspace(F_RANGE[1], F_RANGE[0], ny, dtype=np.float32)[:, None] * np.ones((1, nx), np.float32)
    kill = np.linspace(K_RANGE[0], K_RANGE[1], nx, dtype=np.float32)[None, :] * np.ones((ny, 1), np.float32)
    return feed, kill


def compute_map(ny: int = 256, nx: int = 256, steps: int = 15000, seed: int = 0) -> FloatArray:
    """パラメータマップを計算し、最後の v を返す。"""
    feed, kill = parameter_grid(ny, nx)
    rng = np.random.default_rng(seed)
    u = np.ones((ny, nx), np.float32)
    v = np.zeros((ny, nx), np.float32)
    # 全体に小さな種をばらまく。種がない場所ではパターンが始まらないため。
    for _ in range(ny * nx // 400):
        y = int(rng.integers(0, ny - 4))
        x = int(rng.integers(0, nx - 4))
        u[y:y + 4, x:x + 4] = 0.5
        v[y:y + 4, x:x + 4] = 0.25
    for _ in range(steps):
        step(u, v, feed, kill)
    return v


def saddle_node_curve(k: FloatArray) -> tuple[FloatArray, FloatArray]:
    """4 (F + k)² = F を F について解いた 2 つの解（k <= 1/16 の範囲）。"""
    k = k[k <= 1.0 / 16.0]
    root = np.sqrt(1.0 - 16.0 * k)
    upper: FloatArray = (1.0 - 8.0 * k + root) / 8.0
    lower: FloatArray = (1.0 - 8.0 * k - root) / 8.0
    return k, np.stack([upper, lower])


def hopf_curve(k: FloatArray) -> tuple[FloatArray, FloatArray]:
    """ホップ曲線 F² + (2k - √k) F + k² = 0 の解のうち小さい方。

    非自明な定常状態ではトレースが k - v² になるので、v = √k で符号が変わる。
    これを定常状態の式に代入すると上の 2 次方程式が得られる。
    大きい方の解は、もう一方の定常状態（鞍点）で v = √k となる点であり、安定性は変わらない。
    """
    s = np.sqrt(k)
    disc = (s - 2.0 * k) ** 2 - 4.0 * k * k
    valid = disc >= 0.0
    f: FloatArray = ((s - 2.0 * k) - np.sqrt(np.where(valid, disc, 0.0))) / 2.0
    return k[valid], f[valid]


def plot_map(v: FloatArray, path: Path) -> None:
    """パラメータマップに 2 本の曲線を重ねて保存する。"""
    fig, ax = plt.subplots(figsize=(6.4, 6.0))
    extent = (K_RANGE[0], K_RANGE[1], F_RANGE[0], F_RANGE[1])
    ax.imshow(v, cmap="magma", vmin=0.0, vmax=0.4, extent=extent, aspect="auto", interpolation="nearest")
    k = np.linspace(K_RANGE[0], K_RANGE[1], 400)
    ks, fs = saddle_node_curve(k)
    ax.plot(ks, fs[0], color="white", lw=1.2, label="サドル・ノード曲線")
    ax.plot(ks, fs[1], color="white", lw=1.2)
    kh, fh = hopf_curve(k)
    ax.plot(kh, fh, color="cyan", lw=1.2, ls="--", label="ホップ曲線")
    ax.set_xlim(*K_RANGE)
    ax.set_ylim(*F_RANGE)
    ax.set_xlabel("k")
    ax.set_ylabel("F")
    ax.legend(loc="lower right", fontsize=9, framealpha=0.9)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    plt.rcParams["font.family"] = ["Meiryo", "Yu Gothic", "sans-serif"]
    plot_map(compute_map(), Path("out/parameter_map.png"))
    print("out/parameter_map.png を保存した")
