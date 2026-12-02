"""ガウス・ニュートン法で非線形モデル y = a exp(-b t) + c をデータに当てはめる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
VectorFunc = Callable[[Array], Array]

TRUE_PARAMS = np.array([2.0, 1.3, 0.5])  # データを作る真のパラメータ (a, b, c)


def model(t: Array, a: float, b: float, c: float) -> Array:
    """減衰のモデル y = a exp(-b t) + c."""
    y: Array = a * np.exp(-b * t) + c
    return y


def make_data(seed: int = 0) -> tuple[Array, Array]:
    """真のパラメータのモデルに雑音（標準偏差 0.05）を加えた 30 点のデータを作る."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 4.0, 30)
    y = model(t, *TRUE_PARAMS) + 0.05 * rng.standard_normal(t.size)
    return t, y


def residual_and_jacobian(t: Array, y: Array) -> tuple[VectorFunc, VectorFunc]:
    """残差 r(p) = model(t; p) - y とそのヤコビ行列 J(p) を返す関数の組を作る.

    Args:
        t: 説明変数（時刻）。
        y: 観測値。

    Returns:
        (r, J)。r(p) は長さ m のベクトル、J(p) は m x 3 の行列を返す。
    """
    def r(p: Array) -> Array:
        return model(t, p[0], p[1], p[2]) - y

    def J(p: Array) -> Array:
        e = np.exp(-p[1] * t)
        # 各列は ∂r/∂a, ∂r/∂b, ∂r/∂c
        return np.column_stack([e, -p[0] * t * e, np.ones_like(t)])

    return r, J


def gauss_newton(
    r: VectorFunc, J: VectorFunc, p0: Array, tol: float = 1e-10, max_iter: int = 50
) -> tuple[Array, list[tuple[float, float]]]:
    """ガウス・ニュートン法で min ||r(p)||^2 を解く.

    各反復で線形化した最小二乗問題 min ||J(p_k) d + r(p_k)|| を lstsq で解き、p_{k+1} = p_k + d とする
    （正規方程式 J^T J d = -J^T r を作らない）。

    Args:
        r: 残差ベクトルを返す関数。
        J: ヤコビ行列を返す関数。
        p0: パラメータの初期値。
        tol: 更新量の相対的な大きさがこれ未満になったら停止する。
        max_iter: 反復回数の上限。

    Returns:
        (推定したパラメータ, 各反復の (残差ノルム, 更新量のノルム) のリスト)。
    """
    p = p0.astype(np.float64).copy()
    history: list[tuple[float, float]] = []
    for _ in range(max_iter):
        rk = r(p)
        d, _res, _rank, _sv = np.linalg.lstsq(J(p), -rk, rcond=None)
        p = p + d
        history.append((float(np.linalg.norm(rk)), float(np.linalg.norm(d))))
        if np.linalg.norm(d) < tol * (1.0 + np.linalg.norm(p)):
            break
    return p, history


def main() -> None:
    """ガウス・ニュートン法の反復の様子と推定結果を表示する."""
    t, y = make_data()
    r, J = residual_and_jacobian(t, y)
    p0 = np.array([1.0, 0.5, 0.0])
    p, history = gauss_newton(r, J, p0)
    print(f"初期値 (a, b, c) = {p0}")
    print(f"{'反復':>4s} {'||r(p_k)||':>12s} {'||d_k||':>10s}")
    for k, (rn, dn) in enumerate(history):
        print(f"{k:4d} {rn:12.6e} {dn:10.3e}")
    print(f"推定値 (a, b, c) = {np.array2string(p, precision=6)}")
    print(f"真値   (a, b, c) = {TRUE_PARAMS}")
    print(f"最終的な残差ノルム: {np.linalg.norm(r(p)):.6f}")


if __name__ == "__main__":
    main()
