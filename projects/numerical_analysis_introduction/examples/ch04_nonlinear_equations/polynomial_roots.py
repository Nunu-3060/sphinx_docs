"""コンパニオン行列の固有値として多項式の根を求め、ウィルキンソンの多項式の悪条件を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt


def companion(coeffs: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """多項式 c_0 x^n + c_1 x^(n-1) + ... + c_n のコンパニオン行列を作る.

    固有多項式が（モニックにした）元の多項式に一致する n x n 行列を返す。
    1 行目に -c_1/c_0, ..., -c_n/c_0 を並べ、その下の副対角に 1 を並べる（numpy.roots と同じ形）。

    Args:
        coeffs: 次数の高い順に並べた係数（c_0 != 0）。

    Returns:
        コンパニオン行列。
    """
    c = np.asarray(coeffs, dtype=np.float64)
    n = len(c) - 1
    C = np.zeros((n, n))
    C[0, :] = -c[1:] / c[0]
    C[1:, :-1] = np.eye(n - 1)
    return C


def roots_by_companion(coeffs: npt.NDArray[np.float64]) -> npt.NDArray[np.complex128]:
    """コンパニオン行列の固有値として多項式の根を求める.

    Args:
        coeffs: 次数の高い順に並べた係数。

    Returns:
        根（複素数の配列）。
    """
    return np.linalg.eigvals(companion(coeffs)).astype(np.complex128)


def main() -> None:
    """3 次多項式とウィルキンソンの多項式の根を求める."""
    # 例 1: (x - 1)(x - 2)(x - 3) = x^3 - 6x^2 + 11x - 6
    coeffs = np.array([1.0, -6.0, 11.0, -6.0])
    print("例 1: x^3 - 6x^2 + 11x - 6")
    print("コンパニオン行列:")
    print(companion(coeffs))
    print("固有値として求めた根:", np.sort(roots_by_companion(coeffs).real))
    print("numpy.roots の結果:   ", np.sort(np.roots(coeffs).real))
    print()

    # 例 2: ウィルキンソンの多項式 (x - 1)(x - 2)...(x - 20)
    exact = np.arange(1.0, 21.0)
    w = np.poly(exact)  # 係数（次数の高い順）
    computed = np.sort_complex(np.roots(w))
    print("例 2: ウィルキンソンの多項式 (x - 1)(x - 2)...(x - 20)")
    print(f"x^19 の係数: {w[1]:.1f}, 定数項: {w[-1]:.6e}")
    print(f"係数から求めた根の最大誤差: {np.max(np.abs(computed - exact)):.3e}")
    # x^19 の係数を 2^-23 だけ変える（Wilkinson の古典的な実験）
    perturbed = w.copy()
    perturbed[1] -= 2.0**-23
    roots_p = np.sort_complex(np.roots(perturbed))
    print("x^19 の係数を 2^-23（約 1.19e-07）だけ減らしたときの根:")
    for r in roots_p:
        print(f"  {r.real:10.6f} {r.imag:+10.6f}i")


if __name__ == "__main__":
    main()
