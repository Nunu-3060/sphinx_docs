"""最適化の試験に使うローゼンブロック関数とその勾配・ヘッセ行列."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

# 最小点（x, y） = (1, 1)、最小値 0
X_STAR = np.array([1.0, 1.0])
# 最適化の試験でよく使う初期値
X0 = np.array([-1.2, 1.0])


def rosenbrock(x: FloatArray) -> float:
    """ローゼンブロック関数 f(x, y) = (1 - x)^2 + 100 (y - x^2)^2."""
    return float((1.0 - x[0]) ** 2 + 100.0 * (x[1] - x[0] ** 2) ** 2)


def rosenbrock_grad(x: FloatArray) -> FloatArray:
    """ローゼンブロック関数の勾配ベクトル."""
    return np.array([
        -2.0 * (1.0 - x[0]) - 400.0 * x[0] * (x[1] - x[0] ** 2),
        200.0 * (x[1] - x[0] ** 2),
    ])


def rosenbrock_hess(x: FloatArray) -> FloatArray:
    """ローゼンブロック関数のヘッセ行列."""
    return np.array([
        [2.0 - 400.0 * (x[1] - 3.0 * x[0] ** 2), -400.0 * x[0]],
        [-400.0 * x[0], 200.0],
    ])
