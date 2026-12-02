"""差分法で境界値問題 -u'' + c u = f を三重対角行列の連立方程式に帰着して解く（ディリクレ条件・ノイマン条件）."""

from __future__ import annotations

from typing import Literal

import numpy as np
import numpy.typing as npt
from scipy.linalg import solve_banded

Vector = npt.NDArray[np.float64]
RightBC = Literal["dirichlet", "neumann_ghost", "neumann_onesided"]

M = 2.0  # フィンのパラメータ m（c = m^2）


def thomas(a: Vector, b: Vector, c: Vector, d: Vector) -> Vector:
    """三重対角行列の連立方程式をトーマス法（O(n) の消去法）で解く.

    Args:
        a: 下側の副対角成分（長さ n、a[0] は使わない）。
        b: 対角成分（長さ n）。
        c: 上側の副対角成分（長さ n、c[n-1] は使わない）。
        d: 右辺（長さ n）。

    Returns:
        解 x（長さ n）。
    """
    n = len(b)
    cp, dp = np.empty(n), np.empty(n)
    cp[0], dp[0] = c[0] / b[0], d[0] / b[0]
    for i in range(1, n):  # 前進消去
        den = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / den if i < n - 1 else 0.0
        dp[i] = (d[i] - a[i] * dp[i - 1]) / den
    x = np.empty(n)
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):  # 後退代入
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def solve_fin(n: int, right: RightBC, c: float = M * M) -> tuple[Vector, Vector]:
    """-u'' + c u = 0, u(0) = 1 と右端の条件を差分法で解く（区間 [0, 1] を n 等分）.

    右端の条件は right で選ぶ。
    "dirichlet": u(1) = 0、"neumann_ghost": u'(1) = 0 を仮想点で 2 次精度に、
    "neumann_onesided": u'(1) = 0 を片側差分（1 次精度）で近似する。

    Args:
        n: 区間の分割数。
        right: 右端の境界条件の種類。
        c: 係数 c（> 0）。

    Returns:
        格子点 x（長さ n + 1）と近似解 u（長さ n + 1、境界の値を含む）。
    """
    h = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    alpha = 1.0  # 左端 u(0) の値
    m = n - 1 if right == "dirichlet" else n  # 未知数の個数（u_1, ..., u_m）
    # 内部の点の式 (-u_{i-1} + 2 u_i - u_{i+1}) / h^2 + c u_i = f_i（ここでは f = 0）
    a = np.full(m, -1.0 / h**2)
    b = np.full(m, 2.0 / h**2 + c)
    cc = np.full(m, -1.0 / h**2)
    d = np.zeros(m)
    d[0] += alpha / h**2  # 既知の u_0 = alpha を右辺へ移す
    if right == "neumann_ghost":
        # 仮想点 u_{n+1} = u_{n-1} + 2h g（g = u'(1) = 0）を代入する
        a[-1] = -2.0 / h**2
    elif right == "neumann_onesided":
        # (u_n - u_{n-1}) / h = g（g = 0）を、他の行と大きさをそろえるため 1/h 倍して使う
        a[-1], b[-1] = -1.0 / h**2, 1.0 / h**2
    u_inner = thomas(a, b, cc, d)
    u = np.zeros(n + 1)
    u[0] = alpha
    u[1:m + 1] = u_inner
    return x, u


def exact_fin(x: Vector, right: RightBC) -> Vector:
    """フィンの問題の厳密解（右端がディリクレ条件 u(1) = 0 か、断熱 u'(1) = 0 か）."""
    if right == "dirichlet":
        r1: Vector = np.sinh(M * (1.0 - x)) / np.sinh(M)
        return r1
    r2: Vector = np.cosh(M * (1.0 - x)) / np.cosh(M)
    return r2


def main() -> None:
    """3 種類の右端の条件で誤差と収束次数を表示し、solve_banded との一致を確かめる."""
    print(f"-u'' + {M * M:.0f} u = 0, u(0) = 1（フィンの定常温度分布）")
    labels: dict[RightBC, str] = {
        "dirichlet": "ディリクレ u(1)=0",
        "neumann_ghost": "ノイマン（仮想点）",
        "neumann_onesided": "ノイマン（片側差分）",
    }
    for right, label in labels.items():
        print(f"\n右端: {label}")
        print(f"{'n':>6} {'h':>10} {'最大誤差':>12} {'観測次数':>8}")
        prev = 0.0
        for n in [10, 20, 40, 80, 160, 320]:
            x, u = solve_fin(n, right)
            err = float(np.max(np.abs(u - exact_fin(x, right))))
            p = f"{np.log2(prev / err):8.3f}" if prev else f"{'-':>8}"
            print(f"{n:6d} {1.0 / n:10.3e} {err:12.4e} {p}")
            prev = err
    # トーマス法と SciPy の帯行列ソルバーの結果を比べる
    rng = np.random.default_rng(0)
    n = 1000
    a, c, d = rng.random(n), rng.random(n), rng.random(n)
    b = 2.0 + a + c  # 優対角にしてピボット選択なしでも安定にする
    ab = np.vstack([np.r_[0.0, c[:-1]], b, np.r_[a[1:], 0.0]])  # solve_banded の帯形式
    diff = np.max(np.abs(thomas(a, b, c, d) - solve_banded((1, 1), ab, d)))
    print(f"\nトーマス法と scipy.linalg.solve_banded の解の差（n = {n}）: {diff:.3e}")


if __name__ == "__main__":
    main()
