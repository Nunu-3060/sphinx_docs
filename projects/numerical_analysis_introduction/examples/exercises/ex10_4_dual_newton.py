"""問 10.4: 双対数の自動微分で導関数を求めながらニュートン法を実行する."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Dual:
    """双対数 val + der ε（ε^2 = 0）. この問題で必要な演算だけを定義する."""

    val: float
    der: float = 0.0

    def __add__(self, other: Dual | float) -> Dual:
        o = other if isinstance(other, Dual) else Dual(float(other))
        return Dual(self.val + o.val, self.der + o.der)

    def __radd__(self, other: float) -> Dual:
        return self + other

    def __sub__(self, other: Dual | float) -> Dual:
        o = other if isinstance(other, Dual) else Dual(float(other))
        return Dual(self.val - o.val, self.der - o.der)

    def __rsub__(self, other: float) -> Dual:
        return Dual(float(other)) - self

    def __mul__(self, other: Dual | float) -> Dual:
        o = other if isinstance(other, Dual) else Dual(float(other))
        return Dual(self.val * o.val, self.val * o.der + self.der * o.val)

    def __rmul__(self, other: float) -> Dual:
        return self * other


def cos(x: Dual) -> Dual:
    """双対数の cos."""
    return Dual(math.cos(x.val), -math.sin(x.val) * x.der)


def exp(x: Dual) -> Dual:
    """双対数の exp."""
    e = math.exp(x.val)
    return Dual(e, e * x.der)


def newton_ad(f: Callable[[Dual], Dual], x0: float, tol: float = 1e-14,
              max_iter: int = 50) -> tuple[float, list[float]]:
    """導関数を自動微分で求めるニュートン法.

    Args:
        f: 双対数の演算で書いた関数。
        x0: 初期値。
        tol: 更新量の大きさがこれ以下になったら止める。
        max_iter: 反復回数の上限。

    Returns:
        (近似解, 各反復での |f(x)| の履歴) の組。
    """
    x = x0
    history: list[float] = []
    for _ in range(max_iter):
        y = f(Dual(x, 1.0))  # 1 回の評価で f(x) と f'(x) が同時に得られる
        history.append(abs(y.val))
        dx = y.val / y.der
        x -= dx
        if abs(dx) <= tol * max(1.0, abs(x)):
            break
    return x, history


def f(x: Dual) -> Dual:
    """例題の方程式 f(x) = x cos x - e^(-x) = 0."""
    return x * cos(x) - exp(-1.0 * x)


def main() -> None:
    """ニュートン法の反復の様子を表示する."""
    root, history = newton_ad(f, x0=0.5)
    print("反復  |f(x_k)|")
    for k, r in enumerate(history):
        print(f"{k:4d}  {r:.3e}")
    print(f"近似解 x = {root:.15f}")
    print(f"検算 f(x) = {f(Dual(root)).val:.1e}")


if __name__ == "__main__":
    main()
