"""試験方程式 y' = λy に対する各手法の安定性関数と安定領域を調べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy.optimize import brentq

from ode_multistep import AB_COEFFS
from ode_runge_kutta import EULER, HEUN, RK4, ButcherTableau

Complex = npt.NDArray[np.complex128]
Amplification = Callable[[Complex], npt.NDArray[np.float64]]


def rk_stability_coeffs(tab: ButcherTableau) -> npt.NDArray[np.float64]:
    """陽的ルンゲ・クッタ法の安定性関数 R(z) の多項式の係数 gamma_0, ..., gamma_s を返す.

    R(z) = 1 + z b^T (I - zA)^{-1} 1 で、陽的な手法では A が狭義下三角行列（A^s = 0）なので
    (I - zA)^{-1} = I + zA + ... + (zA)^{s-1} となり、gamma_0 = 1, gamma_j = b^T A^{j-1} 1 である。

    Args:
        tab: ブッチャー表。

    Returns:
        係数の配列（長さ s + 1、z の次数の低い順）。
    """
    s = len(tab.b)
    gamma = np.empty(s + 1)
    gamma[0] = 1.0
    v = np.ones(s)
    for j in range(1, s + 1):
        gamma[j] = tab.b @ v
        v = tab.A @ v
    return gamma


def rk_stability(tab: ButcherTableau, z: Complex) -> Complex:
    """陽的ルンゲ・クッタ法の安定性関数 R(z) を計算する（試験方程式で y_1 = R(z) y_0）.

    Args:
        tab: ブッチャー表。
        z: 複素数 z = hλ の配列。

    Returns:
        各 z での R(z) の値。
    """
    gamma = rk_stability_coeffs(tab)
    result: Complex = np.polynomial.polynomial.polyval(np.asarray(z, dtype=complex), gamma)
    return result


def backward_euler_stability(z: Complex) -> Complex:
    """後退オイラー法の安定性関数 R(z) = 1 / (1 - z)."""
    with np.errstate(divide="ignore", invalid="ignore"):  # z = 1 では極（R = inf）になる
        result: Complex = 1.0 / (1.0 - z)
    return result


def trapezoid_stability(z: Complex) -> Complex:
    """台形則（クランク・ニコルソン法）の安定性関数 R(z) = (1 + z/2) / (1 - z/2)."""
    with np.errstate(divide="ignore", invalid="ignore"):  # z = 2 では極（R = inf）になる
        result: Complex = (1.0 + z / 2.0) / (1.0 - z / 2.0)
    return result


def ab_max_root(z: Complex, steps: int) -> npt.NDArray[np.float64]:
    """アダムス・バッシュフォース法の特性方程式の根の絶対値の最大値を返す.

    試験方程式に適用すると y_{n+1} = y_n + z (beta_0 y_n + beta_1 y_{n-1} + ...) となり、
    特性方程式 zeta^k - zeta^{k-1} - z (beta_0 zeta^{k-1} + ... + beta_{k-1}) = 0 の根がすべて
    |zeta| <= 1 なら安定である。

    Args:
        z: 複素数 z = hλ の配列。
        steps: 段数 k。

    Returns:
        各 z での根の絶対値の最大値。
    """
    beta = AB_COEFFS[steps]
    zf = np.asarray(z, dtype=complex).ravel()
    k = steps
    # 特性多項式 zeta^k + c_1 zeta^{k-1} + ... + c_k のコンパニオン行列の固有値として根を求める
    coeffs = np.zeros((len(zf), k), dtype=complex)
    coeffs[:, 0] = -(1.0 + zf * beta[0])
    for j in range(1, k):
        coeffs[:, j] = -zf * beta[j]
    C = np.zeros((len(zf), k, k), dtype=complex)
    C[:, 0, :] = -coeffs
    for j in range(1, k):
        C[:, j, j - 1] = 1.0
    roots = np.linalg.eigvals(C)
    result: npt.NDArray[np.float64] = np.max(np.abs(roots), axis=1).reshape(np.shape(z))
    return result


def amplification_functions() -> dict[str, Amplification]:
    """手法の名前と、|R(z)|（多段法では根の絶対値の最大値）を返す関数の辞書を返す."""
    return {
        "オイラー法": lambda z: np.abs(rk_stability(EULER, z)),
        "ホイン法（RK2）": lambda z: np.abs(rk_stability(HEUN, z)),
        "RK4": lambda z: np.abs(rk_stability(RK4, z)),
        "AB2": lambda z: ab_max_root(z, 2),
        "AB3": lambda z: ab_max_root(z, 3),
        "後退オイラー法": lambda z: np.abs(backward_euler_stability(z)),
        "台形則": lambda z: np.abs(trapezoid_stability(z)),
    }


def stability_limit(amp: Amplification, direction: complex, x_max: float = 10.0) -> float:
    """原点から direction の向きに進んだとき、安定（|R| <= 1）でなくなる位置までの距離を返す.

    Args:
        amp: |R(z)| を返す関数。
        direction: 調べる向き（実軸の負の向きなら -1、虚軸なら 1j）。
        x_max: 調べる距離の上限。この範囲がすべて安定なら inf を返す。

    Returns:
        安定な区間の長さ。
    """
    tol = 1e-14  # 丸め誤差で |R| がわずかに 1 を超えるのを無視する
    xs = np.linspace(1e-3, x_max, 10000)
    vals = amp((xs * direction).astype(np.complex128)) - 1.0
    bad = np.nonzero(vals > tol)[0]
    if len(bad) == 0:
        return float("inf")
    i = int(bad[0])
    if i == 0:
        return 0.0

    def excess(x: float) -> float:
        return float(amp(np.array([x * direction], dtype=np.complex128))[0]) - 1.0 - tol

    # 安定と不安定の境目を brentq で精密に求める
    return float(brentq(excess, xs[i - 1], xs[i]))


def main() -> None:
    """各手法の実軸・虚軸上の安定区間を表示する."""
    print("陽的ルンゲ・クッタ法の安定性関数 R(z) の係数（z^0, z^1, ...）")
    for tab in [EULER, HEUN, RK4]:
        coeffs = ", ".join(f"{g:.6f}" for g in rk_stability_coeffs(tab))
        print(f"  {tab.name}: {coeffs}")
    print()
    print("試験方程式 y' = λy、z = hλ。安定な区間（|R(z)| <= 1）")
    for name, amp in amplification_functions().items():
        re = stability_limit(amp, -1.0)
        im = stability_limit(amp, 1j)
        re_s = "全体" if np.isinf(re) else f"{-re:.4f} <= z <= 0"
        if np.isinf(im):
            im_s = "全体"
        elif im == 0.0:
            im_s = "原点のみ"
        else:
            im_s = f"|Im z| <= {im:.4f}"
        print(f"  {name}: 負の実軸 {re_s}、虚軸 {im_s}")


if __name__ == "__main__":
    main()
