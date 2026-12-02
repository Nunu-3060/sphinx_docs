"""双対数による前進モードの自動微分を実装する."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Dual:
    """双対数 a + b ε（ε^2 = 0）. val が関数値、der が微分係数を表す."""

    val: float
    der: float = 0.0

    # ---- 四則演算: 微分の規則（和・積・商の微分）をそのまま書く ----
    def __add__(self, other: Dual | float) -> Dual:
        o = to_dual(other)
        return Dual(self.val + o.val, self.der + o.der)

    def __radd__(self, other: float) -> Dual:
        return self + other

    def __sub__(self, other: Dual | float) -> Dual:
        o = to_dual(other)
        return Dual(self.val - o.val, self.der - o.der)

    def __rsub__(self, other: float) -> Dual:
        return to_dual(other) - self

    def __mul__(self, other: Dual | float) -> Dual:
        o = to_dual(other)
        # (a + b ε)(c + d ε) = ac + (ad + bc) ε  （積の微分）
        return Dual(self.val * o.val, self.val * o.der + self.der * o.val)

    def __rmul__(self, other: float) -> Dual:
        return self * other

    def __truediv__(self, other: Dual | float) -> Dual:
        o = to_dual(other)
        # (a + b ε) / (c + d ε) = a/c + (bc - ad)/c^2 ε  （商の微分）
        return Dual(self.val / o.val, (self.der * o.val - self.val * o.der) / (o.val * o.val))

    def __rtruediv__(self, other: float) -> Dual:
        return to_dual(other) / self

    def __neg__(self) -> Dual:
        return Dual(-self.val, -self.der)

    def __pow__(self, p: float) -> Dual:
        # 指数が定数の場合: (u^p)' = p u^(p-1) u'
        return Dual(self.val**p, p * self.val ** (p - 1) * self.der)


def to_dual(x: Dual | float) -> Dual:
    """定数を微分係数 0 の双対数に変換する."""
    return x if isinstance(x, Dual) else Dual(float(x), 0.0)


# ---- 初等関数: f(a + b ε) = f(a) + f'(a) b ε （連鎖律）----
def sin(x: Dual) -> Dual:
    """双対数の sin."""
    return Dual(math.sin(x.val), math.cos(x.val) * x.der)


def cos(x: Dual) -> Dual:
    """双対数の cos."""
    return Dual(math.cos(x.val), -math.sin(x.val) * x.der)


def exp(x: Dual) -> Dual:
    """双対数の exp."""
    e = math.exp(x.val)
    return Dual(e, e * x.der)


def log(x: Dual) -> Dual:
    """双対数の自然対数."""
    return Dual(math.log(x.val), x.der / x.val)


def sqrt(x: Dual) -> Dual:
    """双対数の平方根."""
    r = math.sqrt(x.val)
    return Dual(r, x.der / (2.0 * r))


def derivative(f: Callable[[Dual], Dual], x: float) -> tuple[float, float]:
    """前進モードの自動微分で f(x) と f'(x) を同時に求める.

    Args:
        f: 双対数を受け取り双対数を返す関数（このモジュールの演算・関数で書かれたもの）。
        x: 微分する点。

    Returns:
        (f(x), f'(x)) の組。
    """
    y = f(Dual(x, 1.0))  # 入力の微分係数を 1 にして（dx/dx = 1）計算を流す
    return y.val, y.der


def h(x: Dual) -> Dual:
    """例題の関数 h(x) = x^2 sin(x) / (1 + e^(-x)) + log(1 + x^2)."""
    return x**2 * sin(x) / (1.0 + exp(-x)) + log(1.0 + x * x)


def h_prime(x: float) -> float:
    """h の導関数の厳密値（手で微分したもの）."""
    s = 1.0 / (1.0 + math.exp(-x))  # シグモイド関数
    ds = s * (1.0 - s)
    return (2 * x * math.sin(x) + x**2 * math.cos(x)) * s + x**2 * math.sin(x) * ds + 2 * x / (1 + x * x)


def babylonian_sqrt(a: Dual, iterations: int = 6) -> Dual:
    """反復（バビロニア法）で平方根を求めるプログラム. 自動微分は反復を含む計算もそのまま微分できる."""
    x = 0.5 * (a + 1.0)
    for _ in range(iterations):
        x = 0.5 * (x + a / x)
    return x


def main() -> None:
    """自動微分の結果を厳密な導関数と比較する."""
    x0 = 0.7
    val, der = derivative(h, x0)
    print(f"h({x0})  = {val:.16f}")
    print(f"h'({x0}) = {der:.16f}（自動微分）")
    print(f"h'({x0}) = {h_prime(x0):.16f}（手で求めた導関数）")
    print(f"差 = {abs(der - h_prime(x0)):.1e}")
    print()
    a = 2.0
    val, der = derivative(babylonian_sqrt, a)
    print("反復で平方根を求めるプログラムの微分（a = 2）")
    print(f"  値   = {val:.16f}（sqrt(2) = {math.sqrt(a):.16f}）")
    print(f"  微分 = {der:.16f}（1 / (2 sqrt(2)) = {1 / (2 * math.sqrt(a)):.16f}）")


if __name__ == "__main__":
    main()
