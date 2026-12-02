"""問 8.4: 微分できない関数 |x| をチェビシェフ点で補間し、誤差の減り方を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


def chebyshev_nodes(n: int) -> Array:
    """[-1, 1] のチェビシェフ点（T_{n+1} の零点）n + 1 個を返す."""
    k = np.arange(n + 1)
    x: Array = np.cos((2 * k + 1) * np.pi / (2 * (n + 1)))[::-1]
    return x


def barycentric_interp(xn: Array, yn: Array, x: Array) -> Array:
    """重心形式（第 2 形式）で補間多項式の値を求める."""
    diff = xn[:, None] - xn[None, :]
    np.fill_diagonal(diff, 1.0)
    w = 1.0 / np.prod(diff, axis=1)
    d = x[:, None] - xn[None, :]
    exact = d == 0.0
    d[exact] = 1.0
    c = w[None, :] / d
    p: Array = (c @ yn) / np.sum(c, axis=1)
    rows, cols = np.nonzero(exact)
    p[rows] = yn[cols]
    return p


def main() -> None:
    """次数 n と最大誤差、n × 誤差を表示する（誤差が O(1/n) なら n × 誤差がほぼ一定）."""
    x = np.linspace(-1.0, 1.0, 20001)
    print(f"{'次数 n':>6s} {'最大誤差':>11s} {'n × 誤差':>10s} {'等間隔での誤差':>14s}")
    for n in [8, 16, 32, 64, 128, 256]:
        xn = chebyshev_nodes(n)
        err = float(np.max(np.abs(barycentric_interp(xn, np.abs(xn), x) - np.abs(x))))
        if n <= 32:  # 等間隔の節点は次数が高いと重みが桁あふれするので 32 次までにする
            xe = np.linspace(-1.0, 1.0, n + 1)
            err_eq = float(np.max(np.abs(barycentric_interp(xe, np.abs(xe), x) - np.abs(x))))
            print(f"{n:6d} {err:11.3e} {n * err:10.4f} {err_eq:14.3e}")
        else:
            print(f"{n:6d} {err:11.3e} {n * err:10.4f} {'-':>14s}")


if __name__ == "__main__":
    main()
