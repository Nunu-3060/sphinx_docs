"""成長する 1 次元の領域の上でパターンを計算する。

領域の長さ L は L(t) = L0 exp(rate t) のように一様に伸びる。
格子の間隔 dx は変えず、領域が 1 格子分伸びるたびに、配列を 1 点長い配列へ
補間し直す。こうすると、どの場所も同じ割合で引き伸ばされる（一様な成長）。

実行すると、Schnakenberg モデル（ピークが分裂する）と、
基礎生成のある Gierer-Meinhardt モデル（ピークの間に新しいピークが挿入される）の
時空間図（横軸が位置、縦軸が時間）を out フォルダに保存する。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from laplacian import FloatArray, laplacian_1d
from models import GiererMeinhardt, ReactionDiffusionModel, Schnakenberg
from render import save_image


@dataclass
class GrowthResult:
    """計算結果。rows は一定の時間ごとの u（長さは時刻とともに増える）。"""

    times: list[float] = field(default_factory=list)
    rows: list[FloatArray] = field(default_factory=list)

    def kymograph(self, fill: float = np.nan) -> FloatArray:
        """各時刻の u を中央にそろえて並べた 2 次元配列（時空間図）を作る。"""
        width = max(len(row) for row in self.rows)
        image = np.full((len(self.rows), width), fill)
        for i, row in enumerate(self.rows):
            start = (width - len(row)) // 2
            image[i, start:start + len(row)] = row
        return image

    def peak_counts(self, threshold: float) -> list[int]:
        """各時刻の、threshold を超える山の数。"""
        counts = []
        for row in self.rows:
            above = row > threshold
            # False から True に変わる場所の数を数える（左端が True ならそれも 1 つ）。
            counts.append(int(np.count_nonzero(above[1:] & ~above[:-1]) + int(above[0])))
        return counts


def resample(a: FloatArray, n: int) -> FloatArray:
    """配列を n 点に補間し直す（各点を区間の中央とみなす）。"""
    old = (np.arange(len(a)) + 0.5) / len(a)
    new = (np.arange(n) + 0.5) / n
    result: FloatArray = np.interp(new, old, a)
    return result


def grow(model: ReactionDiffusionModel, state: tuple[float, float], n0: int = 40, rate: float = 0.0015,
         t_end: float = 1400.0, dx: float = 1.0, record_every: float = 2.0, seed: int = 0) -> GrowthResult:
    """長さ n0 dx の領域から始め、t_end まで成長させながら計算する。"""
    rng = np.random.default_rng(seed)
    u: FloatArray = state[0] + 0.01 * rng.standard_normal(n0)
    v: FloatArray = state[1] + 0.01 * rng.standard_normal(n0)
    dt = 0.8 * dx**2 / (2.0 * max(model.du, model.dv))
    length = n0 * dx
    result = GrowthResult()
    record = int(round(record_every / dt))
    steps = int(round(t_end / dt))
    for i in range(steps):
        if i % record == 0:
            result.times.append(i * dt)
            result.rows.append(u.copy())
        fu, fv = model.reaction(u, v)
        u = u + dt * (model.du * laplacian_1d(u, dx, "neumann") + fu)
        v = v + dt * (model.dv * laplacian_1d(v, dx, "neumann") + fv)
        length *= np.exp(rate * dt)
        if length / dx >= len(u) + 1:
            u = resample(u, len(u) + 1)
            v = resample(v, len(v) + 1)
    return result


if __name__ == "__main__":
    out = Path("out")
    schnakenberg = Schnakenberg()
    gierer = GiererMeinhardt(rho0=0.05)
    for name, model, state in (
        ("schnakenberg", schnakenberg, schnakenberg.homogeneous_state()),
        ("gierer_meinhardt", gierer, gierer.homogeneous_state()),
    ):
        result = grow(model, state)
        image = result.kymograph()
        save_image(out / f"growing_{name}.png", np.nan_to_num(image, nan=float(np.nanmin(image))), "magma")
        mean = float(np.mean(result.rows[-1]))
        counts = result.peak_counts(mean)
        print(f"{name}: 山の数 {counts[0]} → {counts[len(counts) // 2]} → {counts[-1]}")
