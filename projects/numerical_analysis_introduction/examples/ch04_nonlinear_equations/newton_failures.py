"""ニュートン法が失敗する例（振動・発散）を示す."""

from __future__ import annotations

import math
from collections.abc import Callable


def newton_iterates(f: Callable[[float], float], df: Callable[[float], float], x0: float, n: int) -> list[float]:
    """ニュートン法の反復を停止判定なしで n 回行い、近似値の列を返す.

    導関数が 0 になったり値が有限でなくなったりしたら、その時点で打ち切る。

    Args:
        f: 解を求める関数。
        df: f の導関数。
        x0: 初期値。
        n: 反復回数。

    Returns:
        初期値を含む近似値の列。
    """
    xs = [x0]
    x = x0
    for _ in range(n):
        d = df(x)
        if d == 0.0:
            break
        x = x - f(x) / d
        if not math.isfinite(x):
            break
        xs.append(x)
    return xs


def cbrt(x: float) -> float:
    """実数の 3 乗根（負の数にも対応する）."""
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def failure_cases() -> list[tuple[str, Callable[[float], float], Callable[[float], float], float]]:
    """失敗例の一覧（名前、関数、導関数、初期値）を返す."""
    return [
        ("x^3 - 2x + 2, x0 = 0（振動）", lambda x: x**3 - 2.0 * x + 2.0, lambda x: 3.0 * x**2 - 2.0, 0.0),
        ("arctan x, x0 = 1.5（発散）", math.atan, lambda x: 1.0 / (1.0 + x * x), 1.5),
        ("arctan x, x0 = 1.3（収束）", math.atan, lambda x: 1.0 / (1.0 + x * x), 1.3),
        ("x^(1/3), x0 = 0.1（発散）", cbrt, lambda x: cbrt(x) / (3.0 * x), 0.1),
    ]


def main() -> None:
    """各失敗例の最初の数回の反復を表示する."""
    for name, f, df, x0 in failure_cases():
        xs = newton_iterates(f, df, x0, 6)
        print(name)
        print("  " + ", ".join(f"{x:.4g}" for x in xs))


if __name__ == "__main__":
    main()
