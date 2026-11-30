"""本書で扱う反応拡散系のモデル。

どのモデルも 2 つの物質（u と v）の濃度を扱い、次の形の方程式に従う。

    ∂u/∂t = du ∇²u + f(u, v)
    ∂v/∂t = dv ∇²v + g(u, v)

各クラスは拡散係数 du・dv と、反応項 f・g を計算する reaction メソッドを持つ。
解析できるモデルは、一様な定常状態とヤコビ行列も計算できる。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np

from laplacian import FloatArray


class ReactionDiffusionModel(Protocol):
    """ソルバが必要とするモデルのインターフェース。"""

    @property
    def du(self) -> float: ...

    @property
    def dv(self) -> float: ...

    def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        """反応項 (f(u, v), g(u, v)) を返す。"""
        ...


@dataclass(frozen=True)
class Schnakenberg:
    """Schnakenberg モデル（基質枯渇型）。

    f = a - u + u²v、g = b - u²v
    """

    a: float = 0.1
    b: float = 0.9
    du: float = 1.0
    dv: float = 40.0

    def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        u2v = u * u * v
        return self.a - u + u2v, self.b - u2v

    def homogeneous_state(self) -> tuple[float, float]:
        u = self.a + self.b
        return u, self.b / u**2

    def jacobian(self, u: float, v: float) -> FloatArray:
        return np.array([[-1.0 + 2.0 * u * v, u * u], [-2.0 * u * v, -u * u]])


@dataclass(frozen=True)
class Brusselator:
    """Brusselator モデル。

    f = a - (b + 1)u + u²v、g = bu - u²v
    """

    a: float = 4.5
    b: float = 7.5
    du: float = 2.0
    dv: float = 16.0

    def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        u2v = u * u * v
        return self.a - (self.b + 1.0) * u + u2v, self.b * u - u2v

    def homogeneous_state(self) -> tuple[float, float]:
        return self.a, self.b / self.a

    def jacobian(self, u: float, v: float) -> FloatArray:
        return np.array([[-(self.b + 1.0) + 2.0 * u * v, u * u], [self.b - 2.0 * u * v, -u * u]])


@dataclass(frozen=True)
class GiererMeinhardt:
    """Gierer-Meinhardt モデル（活性因子・抑制因子型）。

    f = u² / (v (1 + kappa u²)) - mu u + rho0、g = u² - nu v

    kappa は活性因子の自己活性化が飽和する強さで、0 なら飽和しない。
    rho0 は活性因子の基礎的な生成速度（どこでも少しずつ作られる量）である。
    """

    mu: float = 1.0
    nu: float = 1.5
    kappa: float = 0.0
    rho0: float = 0.0
    du: float = 1.0
    dv: float = 30.0

    def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        u2 = u * u
        # v が 0 に近づいたときに 0 で割らないよう、小さな下限を設ける。
        safe_v = np.maximum(v, 1e-6)
        return u2 / (safe_v * (1.0 + self.kappa * u2)) - self.mu * u + self.rho0, u2 - self.nu * v

    def homogeneous_state(self) -> tuple[float, float]:
        """一様な定常状態。

        g = 0 から v = u² / nu となり、これを f = 0 に代入すると
        nu / (1 + kappa u²) - mu u + rho0 = 0、つまり
        -mu kappa u³ + rho0 kappa u² - mu u + (rho0 + nu) = 0 を得る。
        nu / (1 + kappa u²) - mu u + rho0 は u > 0 で単調に減少し、u = 0 で正、u → ∞ で負になるので、
        正の解はちょうど 1 つある。
        """
        roots = np.roots([-self.mu * self.kappa, self.rho0 * self.kappa, -self.mu, self.rho0 + self.nu])
        u = float(max(r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0.0))
        return u, u * u / self.nu

    def jacobian(self, u: float, v: float) -> FloatArray:
        s = 1.0 + self.kappa * u * u
        return np.array([[2.0 * u / (v * s * s) - self.mu, -u * u / (v * v * s)], [2.0 * u, -self.nu]])


@dataclass(frozen=True)
class GrayScott:
    """Gray-Scott モデル。

    f = -uv² + F(1 - u)、g = uv² - (F + k)v
    """

    feed: float = 0.037
    kill: float = 0.06
    du: float = 0.2
    dv: float = 0.1

    def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        uvv = u * v * v
        return -uvv + self.feed * (1.0 - u), uvv - (self.feed + self.kill) * v

    def homogeneous_states(self) -> list[tuple[float, float]]:
        """一様な定常状態をすべて返す。(1, 0) は常に存在する。"""
        states = [(1.0, 0.0)]
        f, k = self.feed, self.kill
        discriminant = 1.0 - 4.0 * (f + k) ** 2 / f
        if discriminant >= 0.0:
            for sign in (1.0, -1.0):
                u = float(1.0 + sign * np.sqrt(discriminant)) / 2.0
                states.append((u, f * (1.0 - u) / (f + k)))
        return states

    def jacobian(self, u: float, v: float) -> FloatArray:
        f, k = self.feed, self.kill
        return np.array([[-v * v - f, -2.0 * u * v], [v * v, 2.0 * u * v - (f + k)]])


@dataclass(frozen=True)
class FitzHughNagumo:
    """チューリングパターンを作る FitzHugh-Nagumo 型のモデル。

    f = u - u³ - v、g = eps (u - a1 v - a0)
    """

    eps: float = 4.0
    a1: float = 0.5
    a0: float = 0.0
    du: float = 1.0
    dv: float = 20.0

    def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        return u - u**3 - v, self.eps * (u - self.a1 * v - self.a0)

    def jacobian(self, u: float, v: float) -> FloatArray:
        return np.array([[1.0 - 3.0 * u * u, -1.0], [self.eps, -self.eps * self.a1]])


@dataclass(frozen=True)
class Barkley:
    """興奮系の Barkley モデル（v は拡散しない）。

    f = u (1 - u) (u - (v + b) / a) / eps、g = u - v
    """

    a: float = 0.75
    b: float = 0.06
    eps: float = 0.02
    du: float = 1.0
    dv: float = 0.0

    def reaction(self, u: FloatArray, v: FloatArray) -> tuple[FloatArray, FloatArray]:
        threshold = (v + self.b) / self.a
        return u * (1.0 - u) * (u - threshold) / self.eps, u - v
