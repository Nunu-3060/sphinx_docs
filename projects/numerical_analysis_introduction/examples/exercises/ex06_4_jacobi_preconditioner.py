"""問 6.4: 係数が場所によって大きく変わる拡散方程式で、ヤコビ前処理の効果を調べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp

FloatArray = npt.NDArray[np.float64]


def difference_matrix(n: int) -> sp.csr_array:
    """内部 n 点の値から、両端（値 0）を含む n + 1 個の区間の前進差分を作る行列（(n+1) x n）.

    Args:
        n: 1 方向の内部の格子点の数。

    Returns:
        前進差分の行列（1/h 倍は含まない）。
    """
    return sp.csr_array(sp.diags_array([[1.0] * n, [-1.0] * n], offsets=[0, -1], shape=(n + 1, n)))


def variable_diffusion_matrix(n: int, a: Callable[[FloatArray, FloatArray], FloatArray]) -> sp.csr_array:
    """-∇·(a ∇u) の 5 点差分の行列 A = Gx^T diag(a) Gx + Gy^T diag(a) Gy を作る.

    係数 a は格子点の間（辺の中点）で評価する。A は対称正定値になる。

    Args:
        n: 1 方向の内部の格子点の数。
        a: 拡散係数 a(x, y)（配列を受け取り配列を返す正の関数）。

    Returns:
        (n*n) x (n*n) の疎行列。
    """
    h = 1.0 / (n + 1)
    D = difference_matrix(n) / h
    In = sp.eye_array(n)
    Gx = sp.kron(In, D)  # x 方向の差分（辺は (n+1) x n 個）
    Gy = sp.kron(D, In)  # y 方向の差分（辺は n x (n+1) 個）
    xi = h * np.arange(1, n + 1)  # 格子点の座標
    xm = h * (np.arange(n + 1) + 0.5)  # 辺の中点の座標
    # x 方向の辺: y = xi[j]、x = xm[i]（x の添字が先に進む順に並べる）
    ax = a(*np.meshgrid(xm, xi)).ravel()
    ay = a(*np.meshgrid(xi, xm)).ravel()
    A = Gx.T @ sp.diags_array(ax) @ Gx + Gy.T @ sp.diags_array(ay) @ Gy
    return sp.csr_array(A)


def pcg_iterations(A: sp.csr_array, b: FloatArray, d_inv: FloatArray | None, rtol: float = 1e-8) -> int:
    """（ヤコビ前処理付き）共役勾配法で解き、相対残差が rtol 未満になるまでの反復回数を返す.

    Args:
        A: 対称正定値行列。
        b: 右辺のベクトル。
        d_inv: 対角成分の逆数（ヤコビ前処理）。None なら前処理なし。
        rtol: 停止条件の相対残差。

    Returns:
        反復回数。
    """
    x = np.zeros_like(b)
    r = b.copy()
    z = r if d_inv is None else d_inv * r
    p = z.copy()
    rz = float(r @ z)
    bnorm = float(np.linalg.norm(b))
    for k in range(1, 20 * len(b)):
        Ap = A @ p
        alpha = rz / float(p @ Ap)
        x += alpha * p
        r -= alpha * Ap
        if np.linalg.norm(r) < rtol * bnorm:
            return k
        z = r if d_inv is None else d_inv * r
        rz_new = float(r @ z)
        p = z + (rz_new / rz) * p
        rz = rz_new
    return -1


def main() -> None:
    """係数の変化の大きさを変えて、前処理の有無で反復回数を比べる."""
    n = 32
    b = np.ones(n * n)
    print(f"n = {n}（未知数 {n * n}）、a(x, y) = 10^(p x)、停止条件: 相対残差 < 1e-8")
    print(f"{'p':>3} {'a の範囲':>14} {'κ(A)':>10} {'κ(D^-1 A)':>10} {'前処理なし':>10} {'ヤコビ前処理':>12}")
    for p in (0, 2, 4, 6):
        def a(x: FloatArray, y: FloatArray, p: int = p) -> FloatArray:
            return np.asarray(10.0 ** (p * x), dtype=np.float64)  # x 方向に 10^p 倍まで変わる係数

        A = variable_diffusion_matrix(n, a)
        d = A.diagonal()
        dense = A.toarray()
        lam = np.linalg.eigvalsh(dense)
        # D^{-1/2} A D^{-1/2} は D^{-1} A と同じ固有値を持つ対称行列
        lam_p = np.linalg.eigvalsh(dense / np.sqrt(np.outer(d, d)))
        k0 = pcg_iterations(A, b, None)
        k1 = pcg_iterations(A, b, 1.0 / d)
        print(f"{p:3d} {'1 〜 10^' + str(p):>14} {lam[-1] / lam[0]:10.2e} {lam_p[-1] / lam_p[0]:10.2e} "
              f"{k0:10d} {k1:12d}")


if __name__ == "__main__":
    main()
