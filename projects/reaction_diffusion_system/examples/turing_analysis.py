"""チューリング不安定性の線形解析。

一様な定常状態のヤコビ行列 J と拡散係数 du・dv から、
波数 k の摂動の成長率（分散関係）と、チューリング不安定化の条件を計算する。
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from laplacian import FloatArray
from models import Schnakenberg


def growth_rates(jacobian: FloatArray, du: float, dv: float, k: FloatArray) -> FloatArray:
    """波数 k の摂動の成長率（行列 J - k² diag(du, dv) の固有値の実部の大きい方）を返す。"""
    k2 = k**2
    a11 = jacobian[0, 0] - du * k2
    a22 = jacobian[1, 1] - dv * k2
    trace = a11 + a22
    det = a11 * a22 - jacobian[0, 1] * jacobian[1, 0]
    # λ = tr/2 ± sqrt(tr²/4 - det)。根号の中が負なら複素数になる。
    root = np.sqrt((trace**2 / 4.0 - det).astype(complex))
    rates: FloatArray = np.real(trace / 2.0 + root)
    return rates


@dataclass(frozen=True)
class TuringReport:
    """チューリング不安定化の 4 条件の判定結果。"""

    trace: float
    det: float
    p: float
    discriminant: float

    @property
    def stable_without_diffusion(self) -> bool:
        """条件 1・2: 拡散がなければ安定か。"""
        return self.trace < 0.0 and self.det > 0.0

    @property
    def turing_unstable(self) -> bool:
        """条件 1〜4 をすべて満たすか。"""
        return self.stable_without_diffusion and self.p > 0.0 and self.discriminant > 0.0


def check_turing(jacobian: FloatArray, du: float, dv: float) -> TuringReport:
    """チューリング不安定化の条件を判定する。

    1. fu + gv < 0
    2. fu gv - fv gu > 0
    3. p = dv fu + du gv > 0
    4. p² - 4 du dv (fu gv - fv gu) > 0
    """
    fu, fv = float(jacobian[0, 0]), float(jacobian[0, 1])
    gu, gv = float(jacobian[1, 0]), float(jacobian[1, 1])
    det = fu * gv - fv * gu
    p = dv * fu + du * gv
    return TuringReport(trace=fu + gv, det=det, p=p, discriminant=p * p - 4.0 * du * dv * det)


def critical_wavenumber(jacobian: FloatArray, du: float, dv: float) -> float:
    """不安定化が始まるときの波数 kc（kc⁴ = det J / (du dv)）。"""
    det = float(jacobian[0, 0] * jacobian[1, 1] - jacobian[0, 1] * jacobian[1, 0])
    return float((det / (du * dv)) ** 0.25)


def fastest_wavenumber(jacobian: FloatArray, du: float, dv: float, k_max: float = 5.0) -> tuple[float, float]:
    """成長率が最大になる波数とその成長率を、細かく区切った k の中から探す。"""
    k = np.linspace(0.0, k_max, 20001)
    rates = growth_rates(jacobian, du, dv, k)
    index = int(np.argmax(rates))
    return float(k[index]), float(rates[index])


def critical_diffusion_ratio(jacobian: FloatArray) -> float:
    """du = 1 としたとき、チューリング不安定化が起こる dv の下限。

    条件 4 の等号 (dv fu + gv)² = 4 dv det を dv の 2 次方程式として解き、
    条件 3 も満たす大きい方の解を返す。
    """
    fu, gv = float(jacobian[0, 0]), float(jacobian[1, 1])
    det = float(jacobian[0, 0] * jacobian[1, 1] - jacobian[0, 1] * jacobian[1, 0])
    # fu² dv² + (2 fu gv - 4 det) dv + gv² = 0
    roots = np.roots([fu * fu, 2.0 * fu * gv - 4.0 * det, gv * gv])
    return float(np.max(np.real(roots)))


if __name__ == "__main__":
    model = Schnakenberg()
    state = model.homogeneous_state()
    jac = model.jacobian(*state)
    report = check_turing(jac, model.du, model.dv)
    print(f"一様な定常状態: u = {state[0]:.3f}, v = {state[1]:.3f}")
    print(f"ヤコビ行列:\n{jac}")
    print(f"条件 1  tr J = {report.trace:.3f} < 0: {report.trace < 0}")
    print(f"条件 2  det J = {report.det:.3f} > 0: {report.det > 0}")
    print(f"条件 3  p = {report.p:.3f} > 0: {report.p > 0}")
    print(f"条件 4  p^2 - 4 du dv det J = {report.discriminant:.3f} > 0: {report.discriminant > 0}")
    print(f"dv の下限（du = 1）: {critical_diffusion_ratio(jac):.3f}")
    k_fast, rate = fastest_wavenumber(jac, model.du, model.dv)
    print(f"最も速く成長する波数: k = {k_fast:.4f}（波長 {2 * np.pi / k_fast:.2f}、成長率 {rate:.4f}）")
