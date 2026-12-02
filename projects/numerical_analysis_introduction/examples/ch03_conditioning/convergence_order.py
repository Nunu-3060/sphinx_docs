"""1 次収束・超 1 次収束・2 次収束の反復の誤差を比べ、収束次数を推定する."""

from __future__ import annotations

import math

import numpy as np
import numpy.typing as npt

SQRT2 = math.sqrt(2.0)


def fixed_point_cos(x0: float, n_iter: int) -> list[float]:
    """不動点反復 x_{k+1} = cos x_k の反復列を返す（x = cos x の解に 1 次収束する）."""
    xs = [x0]
    for _ in range(n_iter):
        xs.append(math.cos(xs[-1]))
    return xs


def secant_sqrt2(x0: float, x1: float, n_iter: int) -> list[float]:
    """割線法で f(x) = x^2 - 2 の根 sqrt(2) を求める反復列を返す（超 1 次収束）."""
    xs = [x0, x1]
    for _ in range(n_iter):
        a, b = xs[-2], xs[-1]
        fa, fb = a * a - 2.0, b * b - 2.0
        if fb == fa:  # 収束して差が 0 になったら打ち切る
            break
        x = b - fb * (b - a) / (fb - fa)
        if x == b:  # 値が変わらなくなったら打ち切る
            break
        xs.append(x)
    return xs


def newton_sqrt2(x0: float, n_iter: int) -> list[float]:
    """ニュートン法で f(x) = x^2 - 2 の根 sqrt(2) を求める反復列を返す（2 次収束）."""
    xs = [x0]
    for _ in range(n_iter):
        x = xs[-1]
        x_new = x - (x * x - 2.0) / (2.0 * x)
        if x_new == x:  # 値が変わらなくなったら打ち切る
            break
        xs.append(x_new)
    return xs


def estimate_orders(errors: list[float], floor: float = 1e-14) -> npt.NDArray[np.float64]:
    """連続する 3 つの誤差から収束次数を推定する.

    p_k = log(e_{k+1} / e_k) / log(e_k / e_{k-1}) を計算する。
    丸め誤差の影響を受けた誤差（floor 以下）は使わない。

    Args:
        errors: 誤差の列 e_0, e_1, ...。
        floor: これ以下の誤差は丸め誤差の水準とみなして除く。

    Returns:
        推定した収束次数の配列（p_1, p_2, ...）。
    """
    e = [x for x in errors if x > floor]
    return np.array([math.log(e[k + 1] / e[k]) / math.log(e[k] / e[k - 1]) for k in range(1, len(e) - 1)])


def fixed_point_solution() -> float:
    """x = cos x の解を、十分な回数の不動点反復で求める（誤差の基準にする）."""
    return fixed_point_cos(0.7, 200)[-1]


def main() -> None:
    """各反復の誤差と推定した収束次数を表示する."""
    x_star = fixed_point_solution()
    cases = {
        "fixed point (x = cos x)": [abs(x - x_star) for x in fixed_point_cos(1.0, 12)],
        "secant (x^2 = 2)": [abs(x - SQRT2) for x in secant_sqrt2(1.0, 1.5, 6)],
        "Newton (x^2 = 2)": [abs(x - SQRT2) for x in newton_sqrt2(1.0, 5)],
    }
    for name, errors in cases.items():
        print(name)
        print("  k  error      e_k / e_(k-1)")
        for k, e in enumerate(errors):
            ratio = f"{e / errors[k - 1]:.3e}" if k > 0 and errors[k - 1] > 0 else "-"
            print(f"  {k:<2d} {e:.3e}  {ratio}")
        orders = ", ".join(f"{p:.3f}" for p in estimate_orders(errors))
        print(f"  推定した収束次数 p_k: {orders}")
        print()
    print(f"x = cos x の解 = {x_star:.15f}, |sin(x*)| = {abs(math.sin(x_star)):.6f}")
    print(f"黄金比 (1 + sqrt(5)) / 2 = {(1 + math.sqrt(5)) / 2:.6f}")


if __name__ == "__main__":
    main()
