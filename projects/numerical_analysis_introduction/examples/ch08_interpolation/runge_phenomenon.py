"""ルンゲ関数を等間隔の節点とチェビシェフ点で補間し、誤差を比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

from lagrange import barycentric_eval, barycentric_weights, chebyshev_nodes

Array = npt.NDArray[np.float64]


def runge(x: Array) -> Array:
    """ルンゲ関数 f(x) = 1 / (1 + 25 x^2) を返す."""
    y: Array = 1.0 / (1.0 + 25.0 * x**2)
    return y


def equispaced_nodes(n: int, a: float = -1.0, b: float = 1.0) -> Array:
    """区間 [a, b] の等間隔の節点 n + 1 個を返す."""
    return np.linspace(a, b, n + 1)


def node_polynomial(xn: Array, x: Array) -> Array:
    """節点多項式 w(x) = prod_k (x - x_k) を返す（補間誤差の式に現れる）."""
    w = np.ones_like(x)
    for xk in xn:
        w *= x - xk
    return w


def interpolate(xn: Array, x: Array) -> Array:
    """節点 xn でルンゲ関数を補間し、点 x での値を返す（重心形式を使う）."""
    w = barycentric_weights(xn)
    return barycentric_eval(xn, runge(xn), w, x)


def max_errors(degrees: list[int], x: Array) -> tuple[Array, Array]:
    """次数ごとに等間隔の節点とチェビシェフ点での最大誤差を求める.

    Args:
        degrees: 補間多項式の次数のリスト。
        x: 誤差を評価する細かい点の配列。

    Returns:
        (等間隔の節点での最大誤差, チェビシェフ点での最大誤差)。
    """
    err_eq = np.empty(len(degrees))
    err_ch = np.empty(len(degrees))
    for i, n in enumerate(degrees):
        err_eq[i] = np.max(np.abs(interpolate(equispaced_nodes(n), x) - runge(x)))
        err_ch[i] = np.max(np.abs(interpolate(chebyshev_nodes(n), x) - runge(x)))
    return err_eq, err_ch


def main() -> None:
    """次数を上げたときの最大誤差と節点多項式の大きさを表示する."""
    x = np.linspace(-1.0, 1.0, 4001)
    degrees = [4, 8, 12, 16, 20, 24, 32, 40, 60, 80]
    err_eq, err_ch = max_errors(degrees, x)
    print("ルンゲ関数 1/(1+25x^2) の補間の最大誤差と max|w(x)|")
    print(f"{'次数 n':>6s} {'誤差（等間隔）':>14s} {'誤差（チェビシェフ）':>16s} {'max|w|（等間隔）':>16s} {'max|w|（チェビ）':>16s}")
    for n, e1, e2 in zip(degrees, err_eq, err_ch):
        w_eq = np.max(np.abs(node_polynomial(equispaced_nodes(n), x)))
        w_ch = np.max(np.abs(node_polynomial(chebyshev_nodes(n), x)))
        print(f"{n:6d} {e1:14.3e} {e2:16.3e} {w_eq:16.3e} {w_ch:16.3e}")
    print(f"参考: チェビシェフ点の max|w| の理論値 2^(-n) (n = 20): {2.0**-20:.3e}")


if __name__ == "__main__":
    main()
