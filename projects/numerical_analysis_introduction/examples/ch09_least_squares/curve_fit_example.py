"""SciPy の curve_fit と least_squares で非線形モデルを当てはめ、ガウス・ニュートン法と比べる."""

from __future__ import annotations

import numpy as np
from scipy.optimize import curve_fit, least_squares

from gauss_newton_fit import gauss_newton, make_data, model, residual_and_jacobian


def main() -> None:
    """3 つの方法の推定値と、curve_fit によるパラメータの標準誤差を表示する."""
    t, y = make_data()
    p0 = np.array([1.0, 0.5, 0.0])

    # 自作のガウス・ニュートン法
    r, J = residual_and_jacobian(t, y)
    p_gn, history = gauss_newton(r, J, p0)

    # curve_fit: モデル関数 f(t, a, b, c) とデータを渡す（制約が無ければ既定はレーベンバーグ・マーカート法）
    p_cf, pcov = curve_fit(model, t, y, p0=p0)
    stderr = np.sqrt(np.diag(pcov))  # パラメータの標準誤差の推定値

    # least_squares: 残差関数を渡す。ヤコビ行列を与えないと差分近似で求める
    sol = least_squares(r, p0, jac=J)

    print(f"{'方法':<20s} {'a':>10s} {'b':>10s} {'c':>10s} {'残差ノルム':>10s}")
    for name, p in [("ガウス・ニュートン法", p_gn), ("curve_fit", p_cf), ("least_squares", sol.x)]:
        print(f"{name:<20s} {p[0]:10.6f} {p[1]:10.6f} {p[2]:10.6f} {np.linalg.norm(r(p)):10.6f}")
    print(f"{'標準誤差 (curve_fit)':<20s} {stderr[0]:10.6f} {stderr[1]:10.6f} {stderr[2]:10.6f}")
    print(f"ガウス・ニュートン法の反復回数: {len(history)}、least_squares の関数評価回数: {sol.nfev}")


if __name__ == "__main__":
    main()
