"""弦の振動の固有値問題 -u'' = λu, u(0) = u(1) = 0 を差分法で三重対角行列の固有値問題にして解く."""

from __future__ import annotations

import numpy as np
from scipy.linalg import eigh_tridiagonal

from bvp_finite_difference import Vector


def string_eigen(n: int) -> tuple[Vector, Vector, Vector]:
    """区間 [0, 1] を n 等分した差分近似の固有値と固有ベクトルを求める.

    行列は (1/h^2) tridiag(-1, 2, -1)（大きさ n - 1 の対称三重対角行列）。

    Args:
        n: 区間の分割数。

    Returns:
        内部の格子点 x（長さ n - 1）、固有値（小さい順）、固有ベクトル（列ごと）。
    """
    h = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)[1:-1]
    diag = np.full(n - 1, 2.0 / h**2)
    off = np.full(n - 2, -1.0 / h**2)
    lam, V = eigh_tridiagonal(diag, off)
    return x, lam, V


def discrete_eigenvalues(n: int) -> Vector:
    """差分近似の固有値の厳密な式 λ_k = (4/h^2) sin^2(kπh/2)（k = 1, ..., n - 1）."""
    h = 1.0 / n
    k = np.arange(1, n)
    result: Vector = 4.0 / h**2 * np.sin(k * np.pi * h / 2.0) ** 2
    return result


def main() -> None:
    """固有値を厳密解 (kπ)^2 と比べ、モードの番号による精度の違いを表示する."""
    n = 50
    x, lam, V = string_eigen(n)
    exact = (np.arange(1, n) * np.pi) ** 2
    print(f"-u'' = λu, u(0) = u(1) = 0 を n = {n} 分割の差分法で解いた固有値")
    print(f"{'k':>4} {'差分近似':>14} {'厳密 (kπ)^2':>14} {'相対誤差':>10} {'-(kπh)^2/12':>12}")
    h = 1.0 / n
    for k in [1, 2, 3, 5, 10, 20, 30, 40, 49]:
        rel = (lam[k - 1] - exact[k - 1]) / exact[k - 1]
        print(f"{k:4d} {lam[k - 1]:14.4f} {exact[k - 1]:14.4f} {rel:10.2e} {-(k * np.pi * h) ** 2 / 12:12.2e}")
    print(f"\n数値計算の固有値と式 (4/h^2) sin^2(kπh/2) の差の最大値: {np.max(np.abs(lam - discrete_eigenvalues(n))):.3e}")
    # 固有ベクトルは sin(kπx) を格子点で標本化したものになる（符号と大きさは任意）
    for k in [1, 2, 3]:
        s = np.sin(k * np.pi * x)
        v = V[:, k - 1] * np.sign(V[0, k - 1]) * np.linalg.norm(s)
        print(f"第 {k} モードの固有ベクトルと sin({k}πx) の差の最大値: {np.max(np.abs(v - s)):.3e}")
    print("\n第 1 固有値の誤差と格子の細かさ")
    print(f"{'n':>6} {'相対誤差':>12} {'次数':>6}")
    prev = 0.0
    for n in [10, 20, 40, 80, 160]:
        _, lam, _ = string_eigen(n)
        rel = abs(lam[0] - np.pi**2) / np.pi**2
        p = f"{np.log2(prev / rel):6.2f}" if prev else f"{'-':>6}"
        print(f"{n:6d} {rel:12.4e} {p}")
        prev = rel


if __name__ == "__main__":
    main()
