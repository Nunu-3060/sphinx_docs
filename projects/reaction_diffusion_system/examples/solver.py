"""反応拡散系の数値解法。

* euler_step / simulate_euler: 差分法 + 陽的オイラー法。境界条件を選べる。
* SpectralSolver: フーリエ変換を使う半陰的（IMEX）オイラー法。周期境界のみ。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

import numpy as np

from laplacian import Boundary, FloatArray, laplacian_1d, laplacian_2d
from models import ReactionDiffusionModel

# 途中経過を受け取る関数の型。引数は (ステップ数, u, v)。
Callback = Callable[[int, FloatArray, FloatArray], None]


def laplacian(a: FloatArray, dx: float, dims: Literal[1, 2], boundary: Boundary) -> FloatArray:
    """次元に応じたラプラシアン。"""
    if dims == 1:
        return laplacian_1d(a, dx, boundary)
    return laplacian_2d(a, dx, boundary)


def max_stable_dt(model: ReactionDiffusionModel, dx: float, dims: Literal[1, 2]) -> float:
    """拡散項だけを考えたときの陽的オイラー法の安定条件 dt <= dx² / (2 d D)。"""
    return dx**2 / (2.0 * dims * max(model.du, model.dv))


def euler_step(
    model: ReactionDiffusionModel,
    u: FloatArray,
    v: FloatArray,
    dt: float,
    dx: float,
    dims: Literal[1, 2] = 2,
    boundary: Boundary = "periodic",
) -> None:
    """陽的オイラー法で 1 ステップ進める（u と v を書き換える）。"""
    fu, fv = model.reaction(u, v)
    lu = laplacian(u, dx, dims, boundary)
    lv = laplacian(v, dx, dims, boundary) if model.dv != 0.0 else 0.0
    u += dt * (model.du * lu + fu)
    v += dt * (model.dv * lv + fv)


def simulate_euler(
    model: ReactionDiffusionModel,
    u: FloatArray,
    v: FloatArray,
    *,
    dt: float,
    dx: float,
    steps: int,
    dims: Literal[1, 2] = 2,
    boundary: Boundary = "periodic",
    every: int = 0,
    callback: Callback | None = None,
) -> tuple[FloatArray, FloatArray]:
    """陽的オイラー法で steps ステップ計算する。

    every > 0 なら、every ステップごと（と最初）に callback を呼ぶ。
    """
    limit = max_stable_dt(model, dx, dims)
    if dt > limit:
        raise ValueError(f"dt = {dt} は安定条件 dt <= {limit:.4g} を満たさない")
    u = u.copy()
    v = v.copy()
    for step in range(steps + 1):
        if callback is not None and every > 0 and step % every == 0:
            callback(step, u, v)
        if step < steps:
            euler_step(model, u, v, dt, dx, dims, boundary)
    return u, v


def wavenumbers(n: int, dx: float) -> FloatArray:
    """長さ n の格子に対応する角波数 k（rfft の最後の軸以外に使う）。"""
    return 2.0 * np.pi * np.fft.fftfreq(n, d=dx)


class SpectralSolver:
    """拡散項を陰的に、反応項を陽的に扱う半陰的オイラー法。

    フーリエ空間では ∇² が -|k|² 倍になるので、拡散項を陰的に解いても
    割り算をするだけで済む。

        û(n+1) = (û(n) + dt f̂(u(n), v(n))) / (1 + dt du |k|²)

    拡散による制限がないため、陽的オイラー法より大きな dt を使える。
    """

    def __init__(self, model: ReactionDiffusionModel, shape: tuple[int, ...], dx: float, dt: float) -> None:
        self.model = model
        self.shape = shape
        self.dt = dt
        # 最後の軸は rfft（実数の入力に対する FFT）なので、波数の数が半分程度になる。
        axes = [wavenumbers(n, dx) for n in shape[:-1]]
        axes.append(2.0 * np.pi * np.fft.rfftfreq(shape[-1], d=dx))
        grids = np.meshgrid(*axes, indexing="ij")
        k2 = sum((g**2 for g in grids), np.zeros_like(grids[0]))
        self.denominator_u = 1.0 + dt * model.du * k2
        self.denominator_v = 1.0 + dt * model.dv * k2

    def _transform(self, a: FloatArray) -> np.ndarray:
        return np.fft.rfftn(a, axes=range(-len(self.shape), 0))

    def _inverse(self, a: np.ndarray) -> FloatArray:
        result: FloatArray = np.fft.irfftn(a, s=self.shape, axes=range(-len(self.shape), 0))
        return result

    def step(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        """1 ステップ進めた (u, v) を返す。"""
        fu, fv = self.model.reaction(u, v)
        u_hat = (self._transform(u + self.dt * fu)) / self.denominator_u
        v_hat = (self._transform(v + self.dt * fv)) / self.denominator_v
        return self._inverse(u_hat), self._inverse(v_hat)

    def run(
        self,
        u: FloatArray,
        v: FloatArray,
        steps: int,
        every: int = 0,
        callback: Callback | None = None,
    ) -> tuple[FloatArray, FloatArray]:
        """steps ステップ計算する。every と callback の意味は simulate_euler と同じ。"""
        for step in range(steps + 1):
            if callback is not None and every > 0 and step % every == 0:
                callback(step, u, v)
            if step < steps:
                u, v = self.step(u, v)
        return u, v


def random_perturbation(
    state: tuple[float, float], shape: tuple[int, ...], amplitude: float, seed: int = 0
) -> tuple[FloatArray, FloatArray]:
    """一様な定常状態に小さな乱れを加えた初期値を作る。"""
    rng = np.random.default_rng(seed)
    u = state[0] + amplitude * rng.standard_normal(shape)
    v = state[1] + amplitude * rng.standard_normal(shape)
    return u, v
