"""2 次元の熱伝導方程式を陽解法（FTCS）と陰解法（θ 法、疎行列の LU 分解）で解き、安定性と収束を確かめる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve, splu

FloatArray = npt.NDArray[np.float64]

# 無次元化した方程式 u_t = u_xx + u_yy を単位正方形 [0, 1]^2 で解く。
# 格子は各方向に n + 2 点（両端は境界）で、配列 U[j, i] の j が y 方向、i が x 方向の番号である。


def grid(n: int) -> tuple[FloatArray, float]:
    """内部の点が各方向 n 個の格子の座標（境界を含む n + 2 点）と格子幅 h を返す."""
    h = 1.0 / (n + 1)
    return np.linspace(0.0, 1.0, n + 2), h


def plate_initial(n: int) -> FloatArray:
    """例題の初期状態: 板全体が 0、上の辺（y = 1）だけ温度 1 に保つ."""
    U = np.zeros((n + 2, n + 2))
    U[-1, 1:-1] = 1.0  # 上の辺（角は 0 のまま）
    return U


def ftcs_step(U: FloatArray, r: float) -> FloatArray:
    """陽解法（FTCS）の 1 ステップ。r = Δt / h^2 で、安定条件は r <= 1/4 である.

    Args:
        U: 境界を含む温度の配列（形は (n + 2, n + 2)）。境界の値は変えない。
        r: Δt / h^2。

    Returns:
        1 ステップ後の配列（新しい配列）。
    """
    V = U.copy()
    V[1:-1, 1:-1] += r * (U[2:, 1:-1] + U[:-2, 1:-1] + U[1:-1, 2:] + U[1:-1, :-2] - 4.0 * U[1:-1, 1:-1])
    return V


def laplacian(n: int) -> sp.csr_array:
    """内部の n × n 点に対する 5 点差分のラプラシアン（疎行列、形は (n^2, n^2)）."""
    h = 1.0 / (n + 1)
    T = sp.diags_array([1.0, -2.0, 1.0], offsets=[-1, 0, 1], shape=(n, n))  # 1 次元の 2 階差分（h^2 倍）
    eye = sp.eye_array(n)
    return sp.csr_array((sp.kron(eye, T) + sp.kron(T, eye)) / h**2)


def boundary_term(U: FloatArray) -> FloatArray:
    """境界の値がラプラシアンに寄与する項（内部の点の順に並べたベクトル）."""
    n = int(U.shape[0]) - 2
    h = 1.0 / (n + 1)
    b = np.zeros((n, n))
    b[0, :] += U[0, 1:-1]
    b[-1, :] += U[-1, 1:-1]
    b[:, 0] += U[1:-1, 0]
    b[:, -1] += U[1:-1, -1]
    return b.ravel() / (h * h)


def theta_stepper(n: int, dt: float, theta: float) -> Callable[[FloatArray], FloatArray]:
    """θ 法（theta = 1: 後退オイラー法、theta = 1/2: クランク・ニコルソン法）の 1 ステップを返す.

    (I - θ Δt L) u^{k+1} = (I + (1 - θ) Δt L) u^k + Δt b を解く。左辺の行列は最初に 1 回だけ LU 分解する。
    境界の値は時間によらず一定とする。

    Args:
        n: 内部の点の数（各方向）。
        dt: 時間刻み。
        theta: θ（0 <= θ <= 1）。

    Returns:
        境界を含む配列 U を受け取り、1 ステップ後の配列を返す関数。
    """
    L = laplacian(n)
    eye = sp.eye_array(n * n, format="csc")
    A = sp.csc_array(eye - theta * dt * L)
    B = sp.csr_array(eye + (1.0 - theta) * dt * L)
    lu = splu(A)  # 疎行列の LU 分解（ステップごとには前進・後退代入だけ）

    def step(U: FloatArray) -> FloatArray:
        u = U[1:-1, 1:-1].ravel()
        rhs = B @ u + dt * boundary_term(U)
        V = U.copy()
        V[1:-1, 1:-1] = lu.solve(rhs).reshape(n, n)
        return V

    return step


def steady_state(U: FloatArray) -> FloatArray:
    """境界の値を U から取り、定常状態（ラプラス方程式 Δu = 0 の離散解）を疎行列の直接法で求める."""
    n = int(U.shape[0]) - 2
    V = U.copy()
    V[1:-1, 1:-1] = spsolve(sp.csc_array(-laplacian(n)), boundary_term(U)).reshape(n, n)
    return V


def exact_mode(n: int, t: float) -> FloatArray:
    """検証用の厳密解 u = sin(πx) sin(πy) exp(-2π^2 t)（境界で 0）を格子上で返す."""
    x, _ = grid(n)
    X, Y = np.meshgrid(x, x)
    u: FloatArray = np.sin(np.pi * X) * np.sin(np.pi * Y) * np.exp(-2.0 * np.pi**2 * t)
    return u


def mode_error(n: int, method: str, t_end: float = 0.05) -> float:
    """厳密解との最大誤差を返す（method は "ftcs"、"be"、"cn"）.

    時間刻みは FTCS では Δt = h^2 / 4（安定限界）、陰解法では Δt = h / 4 とする。
    """
    _, h = grid(n)
    U = exact_mode(n, 0.0)
    if method == "ftcs":
        n_steps = int(round(t_end / (0.25 * h * h)))
        dt = t_end / n_steps
        for _ in range(n_steps):
            U = ftcs_step(U, dt / h**2)
    else:
        n_steps = int(round(t_end / (0.25 * h)))
        dt = t_end / n_steps
        step = theta_stepper(n, dt, 1.0 if method == "be" else 0.5)
        for _ in range(n_steps):
            U = step(U)
    return float(np.max(np.abs(U - exact_mode(n, t_end))))


def main() -> None:
    """安定性、収束試験、定常状態の確認を行う."""
    n = 31
    _, h = grid(n)
    print(f"1. 陽解法の安定性（n = {n}、h = 1/{n + 1}、上の辺を温度 1 に保つ板、400 ステップ）")
    for r in [0.20, 0.25, 0.26, 0.30]:
        U = plate_initial(n)
        for _ in range(400):
            U = ftcs_step(U, r)
        print(f"  r = Δt/h^2 = {r:.2f}: 内部の最大値 {np.max(np.abs(U[1:-1, 1:-1])):.3e}")

    print()
    print("2. 収束試験（厳密解 sin(πx) sin(πy) exp(-2π^2 t)、t = 0.05 での最大誤差）")
    print(f"{'h':>8} {'FTCS (Δt=h²/4)':>15} {'後退オイラー (Δt=h/4)':>20} {'CN (Δt=h/4)':>13}")
    ns = [15, 31, 63, 127]
    table = {m: [mode_error(k, m) for k in ns] for m in ["ftcs", "be", "cn"]}
    for i, k in enumerate(ns):
        print(f"{'1/' + str(k + 1):>8} {table['ftcs'][i]:>15.3e} {table['be'][i]:>20.3e} {table['cn'][i]:>13.3e}")
    orders = [np.log2(table[m][-2] / table[m][-1]) for m in ["ftcs", "be", "cn"]]
    print(f"{'次数':>6} {orders[0]:>15.2f} {orders[1]:>20.2f} {orders[2]:>13.2f}")

    print()
    print(f"3. 定常状態（n = {n}）: 後退オイラー法で時間発展させた解とラプラス方程式の解の比較")
    U = plate_initial(n)
    Us = steady_state(U)
    dt = 0.01
    step = theta_stepper(n, dt, 1.0)
    for k in range(1, 301):
        U = step(U)
        if k in (10, 50, 100, 200, 300):
            print(f"  t = {k * dt:5.2f}: 定常解との最大差 {np.max(np.abs(U - Us)):.3e}")
    c = (n + 1) // 2
    print(f"  定常解の中心の温度 {Us[c, c]:.6f} （対称性から 1/4）")


if __name__ == "__main__":
    main()
