"""複素平面でのニュートン法の吸引領域（z^3 = 1）を計算する."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

# z^3 = 1 の 3 つの根（1, exp(2πi/3), exp(-2πi/3)）
ROOTS = np.exp(2j * np.pi * np.arange(3) / 3)


def newton_basin(
    re_min: float,
    re_max: float,
    im_min: float,
    im_max: float,
    n: int,
    max_iter: int = 60,
    tol: float = 1e-8,
) -> tuple[npt.NDArray[np.int_], npt.NDArray[np.int_]]:
    """格子上の各点を初期値としてニュートン法を行い、どの根に収束したかを調べる.

    z^3 - 1 = 0 に対するニュートン法 z_{k+1} = z_k - (z_k^3 - 1) / (3 z_k^2) を、
    格子のすべての点について同時に（配列演算で）反復する。

    Args:
        re_min: 実部の最小値。
        re_max: 実部の最大値。
        im_min: 虚部の最小値。
        im_max: 虚部の最大値。
        n: 各方向の格子点の数。
        max_iter: 反復回数の上限。
        tol: 根との距離がこれより小さくなったら収束したとみなす。

    Returns:
        各点が収束した根の番号（0, 1, 2。収束しなければ -1）の配列と、
        収束までの反復回数の配列。どちらも形は (n, n) で、行が虚部、列が実部に対応する。
    """
    re = np.linspace(re_min, re_max, n)
    im = np.linspace(im_min, im_max, n)
    z = re[np.newaxis, :] + 1j * im[:, np.newaxis]
    root_index = np.full(z.shape, -1, dtype=np.int_)
    iterations = np.full(z.shape, max_iter, dtype=np.int_)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        for k in range(1, max_iter + 1):
            z = z - (z**3 - 1) / (3 * z**2)
            for j, r in enumerate(ROOTS):
                # まだ収束していない点のうち、根 r の近くに来た点を記録する
                hit = (root_index == -1) & (np.abs(z - r) < tol)
                root_index[hit] = j
                iterations[hit] = k
    return root_index, iterations


def main() -> None:
    """[-2, 2] x [-2, 2] の格子で吸引領域を計算し、各根に収束した割合を表示する."""
    root_index, iterations = newton_basin(-2.0, 2.0, -2.0, 2.0, 401)
    total = root_index.size
    print(f"格子点の数: {total}")
    for j, r in enumerate(ROOTS):
        share = np.count_nonzero(root_index == j) / total
        print(f"根 {j}: z = {r.real:+.4f} {r.imag:+.4f}i  収束した割合 = {share:.4f}")
    print(f"収束しなかった点の数 = {np.count_nonzero(root_index == -1)}")
    converged = root_index >= 0
    print(f"収束までの反復回数: 平均 {iterations[converged].mean():.2f}, 最大 {iterations[converged].max()}")
    # 実軸上の初期値（虚部 0 の行）はすべて実根 1 に収束するか
    middle = root_index[root_index.shape[0] // 2]
    print(f"実軸上の {middle.size} 点のうち根 1 に収束した点の数 = {np.count_nonzero(middle == 0)}")


if __name__ == "__main__":
    main()
