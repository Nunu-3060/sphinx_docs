"""拡散を除いた反応項だけの常微分方程式を解く。

du/dt = f(u, v)、dv/dt = g(u, v)

実行すると、Brusselator の平衡点の安定性を調べ、
b < 1 + a² では平衡点に収束し、b > 1 + a² では振動（リミットサイクル）が
生じることを数値的に確かめる。
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.integrate import solve_ivp

from laplacian import FloatArray
from models import Brusselator, ReactionDiffusionModel


def integrate(model: ReactionDiffusionModel, start: tuple[float, float], t_end: float,
              samples: int = 2000) -> tuple[FloatArray, FloatArray, FloatArray]:
    """(u, v) = start から t_end まで解き、(t, u(t), v(t)) を返す。

    刻み幅を自動で調整する 4 次・5 次のルンゲ・クッタ法（RK45）を使う。
    """

    def rhs(_t: float, y: FloatArray) -> list[Any]:
        fu, fv = model.reaction(y[0:1], y[1:2])
        return [fu[0], fv[0]]

    t_eval = np.linspace(0.0, t_end, samples)
    solution = solve_ivp(rhs, (0.0, t_end), list(start), t_eval=t_eval, rtol=1e-8, atol=1e-10)
    return solution.t, solution.y[0], solution.y[1]


def eigenvalues(jacobian: FloatArray) -> FloatArray:
    """ヤコビ行列の固有値。"""
    values: FloatArray = np.linalg.eigvals(jacobian)
    return values


def classify(jacobian: FloatArray) -> str:
    """トレースと行列式から平衡点の種類を判定する。"""
    trace = float(np.trace(jacobian))
    det = float(np.linalg.det(jacobian))
    if det < 0.0:
        return "鞍点（不安定）"
    kind = "結節点" if trace**2 >= 4.0 * det else "渦状点"
    if trace < 0.0:
        return f"安定な{kind}"
    if trace > 0.0:
        return f"不安定な{kind}"
    return "中心（線形近似では判定できない）"


if __name__ == "__main__":
    a = 1.0
    for b in (1.5, 2.5):
        model = Brusselator(a=a, b=b)
        state = model.homogeneous_state()
        jac = model.jacobian(*state)
        print(f"a = {a}, b = {b}（1 + a^2 = {1 + a * a}）")
        print(f"  平衡点 {state}、固有値 {np.round(eigenvalues(jac), 4)}: {classify(jac)}")
        t, u, v = integrate(model, (state[0] + 0.1, state[1]), 100.0)
        late = u[t > 50.0]
        print(f"  t > 50 での u の振れ幅: {late.max() - late.min():.4f}")
