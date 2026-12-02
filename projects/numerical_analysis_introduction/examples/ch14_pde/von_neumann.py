"""フォン・ノイマンの安定性解析で差分スキームの増幅率を調べる.

格子上のフーリエモード u_j^n = G^n exp(i j theta)（theta = k dx）を差分スキームに代入すると、
1 ステップあたりの倍率 G(theta) が得られる。すべての theta で |G| <= 1 なら安定である。
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]
ComplexArray = npt.NDArray[np.complex128]


def g_heat_ftcs(theta: FloatArray, r: float) -> ComplexArray:
    """熱方程式の FTCS の増幅率 G = 1 - 4 r sin^2(theta / 2)."""
    return (1.0 - 4.0 * r * np.sin(theta / 2.0) ** 2).astype(np.complex128)


def g_heat_theta(theta: FloatArray, r: float, th: float) -> ComplexArray:
    """熱方程式の θ 法の増幅率 G = (1 - 4 (1 - th) r s) / (1 + 4 th r s)、s = sin^2(theta / 2).

    th = 1 で後退オイラー法、th = 1/2 でクランク・ニコルソン法になる。
    """
    s = np.sin(theta / 2.0) ** 2
    return ((1.0 - 4.0 * (1.0 - th) * r * s) / (1.0 + 4.0 * th * r * s)).astype(np.complex128)


def g_advection_ftcs(theta: FloatArray, nu: float) -> ComplexArray:
    """移流方程式の FTCS（空間に中心差分）の増幅率 G = 1 - i nu sin(theta)."""
    return np.asarray(1.0 - 1j * nu * np.sin(theta), dtype=np.complex128)


def g_upwind(theta: FloatArray, nu: float) -> ComplexArray:
    """移流方程式の風上差分（c > 0）の増幅率 G = 1 - nu (1 - exp(-i theta))."""
    return np.asarray(1.0 - nu * (1.0 - np.exp(-1j * theta)), dtype=np.complex128)


def g_lax_wendroff(theta: FloatArray, nu: float) -> ComplexArray:
    """ラックス・ヴェンドロフ法の増幅率 G = 1 - i nu sin(theta) - 2 nu^2 sin^2(theta / 2)."""
    return np.asarray(1.0 - 1j * nu * np.sin(theta) - 2.0 * nu**2 * np.sin(theta / 2.0) ** 2, dtype=np.complex128)


def max_abs_g(g: ComplexArray) -> float:
    """増幅率の絶対値の最大値を返す."""
    return float(np.max(np.abs(g)))


def main() -> None:
    """各スキームについて max |G| を表示する."""
    theta = np.linspace(0.0, np.pi, 2001)
    print("熱方程式（r = alpha dt / dx^2）")
    print("（BE: 後退オイラー法、CN: クランク・ニコルソン法。値は max |G|）")
    print(f"{'r':>6s} {'FTCS':>10s} {'BE':>10s} {'CN':>10s}")
    for r in (0.25, 0.5, 0.55, 1.0, 10.0):
        print(f"{r:6.2f} {max_abs_g(g_heat_ftcs(theta, r)):10.4f} "
              f"{max_abs_g(g_heat_theta(theta, r, 1.0)):10.4f} {max_abs_g(g_heat_theta(theta, r, 0.5)):10.4f}")
    print()
    print("移流方程式（nu = c dt / dx）")
    print("（upwind: 風上差分、LW: ラックス・ヴェンドロフ法。値は max |G|）")
    print(f"{'nu':>6s} {'FTCS':>10s} {'upwind':>10s} {'LW':>10s}")
    for nu in (0.5, 0.8, 1.0, 1.1):
        print(f"{nu:6.2f} {max_abs_g(g_advection_ftcs(theta, nu)):10.4f} "
              f"{max_abs_g(g_upwind(theta, nu)):10.4f} {max_abs_g(g_lax_wendroff(theta, nu)):10.4f}")


if __name__ == "__main__":
    main()
