"""問 13.5 の解答: ロバン条件 u'(1) + β u(1) = 0 を仮想点で扱い、2 次の収束を確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.linalg import solve_banded

Vector = npt.NDArray[np.float64]

M, BETA = 2.0, 1.5  # フィンのパラメータ m と、先端の熱伝達を表す係数 β


def solve_robin(n: int) -> tuple[Vector, Vector]:
    """-u'' + m^2 u = 0, u(0) = 1, u'(1) + β u(1) = 0 を差分法で解く.

    右端では仮想点 u_{n+1} = u_{n-1} - 2hβ u_n（中心差分 (u_{n+1} - u_{n-1}) / 2h = -β u_n から）を代入する。

    Args:
        n: 区間 [0, 1] の分割数。

    Returns:
        格子点 x と近似解 u（長さ n + 1）。
    """
    h = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    m = n  # 未知数 u_1, ..., u_n
    lower = np.full(m, -1.0 / h**2)
    diag = np.full(m, 2.0 / h**2 + M * M)
    upper = np.full(m, -1.0 / h**2)
    d = np.zeros(m)
    d[0] = 1.0 / h**2  # u_0 = 1 を右辺へ
    # 最後の行: (-2 u_{n-1} + (2 + 2hβ) u_n) / h^2 + m^2 u_n = 0
    lower[-1] = -2.0 / h**2
    diag[-1] = (2.0 + 2.0 * h * BETA) / h**2 + M * M
    ab = np.vstack([np.r_[0.0, upper[:-1]], diag, np.r_[lower[1:], 0.0]])
    u = np.empty(n + 1)
    u[0] = 1.0
    u[1:] = solve_banded((1, 1), ab, d)
    return x, u


def exact(x: Vector) -> Vector:
    """厳密解 u = [cosh(m(1-x)) + (β/m) sinh(m(1-x))] / [cosh m + (β/m) sinh m]."""
    num = np.cosh(M * (1.0 - x)) + BETA / M * np.sinh(M * (1.0 - x))
    result: Vector = num / (np.cosh(M) + BETA / M * np.sinh(M))
    return result


def main() -> None:
    """格子を細かくしたときの最大誤差と観測次数を表示する."""
    print(f"-u'' + {M * M:.0f} u = 0, u(0) = 1, u'(1) + {BETA} u(1) = 0")
    print(f"{'n':>6} {'最大誤差':>12} {'観測次数':>8}")
    prev = 0.0
    for n in [10, 20, 40, 80, 160, 320]:
        x, u = solve_robin(n)
        err = float(np.max(np.abs(u - exact(x))))
        p = f"{np.log2(prev / err):8.3f}" if prev else f"{'-':>8}"
        print(f"{n:6d} {err:12.4e} {p}")
        prev = err


if __name__ == "__main__":
    main()
