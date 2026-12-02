"""埋め込み型ルンゲ・クッタ法（ボガツキ・シャンピーヌ 3(2) 法）で刻み幅を自動制御する."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
from scipy.special import erf

Vector = npt.NDArray[np.float64]
RHS = Callable[[float, Vector], Vector]

# ボガツキ・シャンピーヌ 3(2) 法のブッチャー表
BS_C = np.array([0.0, 0.5, 0.75, 1.0])
BS_A = np.array(
    [
        [0.0, 0.0, 0.0, 0.0],
        [0.5, 0.0, 0.0, 0.0],
        [0.0, 0.75, 0.0, 0.0],
        [2.0 / 9.0, 1.0 / 3.0, 4.0 / 9.0, 0.0],
    ]
)
BS_B3 = np.array([2.0 / 9.0, 1.0 / 3.0, 4.0 / 9.0, 0.0])  # 3 次の重み（解を進める）
BS_B2 = np.array([7.0 / 24.0, 0.25, 1.0 / 3.0, 0.125])  # 2 次の重み（誤差の推定だけに使う）


@dataclass
class AdaptiveResult:
    """刻み幅を自動制御した解法の結果.

    Attributes:
        t: 受理したステップの時刻（初期時刻を含む）。
        Y: 各時刻の解（形状 (len(t), 次元)）。
        n_accept: 受理したステップの数。
        n_reject: 棄却したステップの数。
        nfev: 右辺 f の評価回数。
    """

    t: Vector
    Y: Vector
    n_accept: int
    n_reject: int
    nfev: int


def bs23(
    f: RHS,
    t0: float,
    t_end: float,
    y0: Vector,
    rtol: float = 1e-6,
    atol: float = 1e-9,
    h0: float | None = None,
) -> AdaptiveResult:
    """ボガツキ・シャンピーヌ 3(2) 法で刻み幅を自動制御しながら解く.

    Args:
        f: 右辺の関数 f(t, y)。
        t0: 初期時刻。
        t_end: 終了時刻。
        y0: 初期値（1 次元配列）。
        rtol: 相対許容誤差。
        atol: 絶対許容誤差。
        h0: 最初に試す刻み幅。None なら初期値と傾きの大きさから決める。

    Returns:
        結果をまとめた AdaptiveResult。
    """
    safety, fac_min, fac_max = 0.9, 0.2, 5.0
    t, y = t0, y0.astype(float)
    ts, ys = [t], [y.copy()]
    n_accept = n_reject = 0
    k1 = f(t, y)
    nfev = 1
    if h0 is None:
        # 「解が 1 % 変わる程度の時間」を最初の刻み幅の目安にする
        scale0 = atol + rtol * np.abs(y)
        d0 = float(np.sqrt(np.mean((y / scale0) ** 2)))
        d1 = float(np.sqrt(np.mean((k1 / scale0) ** 2)))
        h0 = 0.01 * d0 / d1 if min(d0, d1) > 1e-5 else 1e-6
    h = h0
    while t < t_end:
        h = min(h, t_end - t)  # 終了時刻を越えないようにする
        k2 = f(t + BS_C[1] * h, y + h * BS_A[1, 0] * k1)
        k3 = f(t + BS_C[2] * h, y + h * BS_A[2, 1] * k2)
        y_new = y + h * (BS_B3[0] * k1 + BS_B3[1] * k2 + BS_B3[2] * k3)
        k4 = f(t + h, y_new)  # FSAL: 受理すれば次のステップの k1 になる
        nfev += 3
        # 3 次と 2 次の解の差を局所誤差の推定値とする
        e = h * ((BS_B3[0] - BS_B2[0]) * k1 + (BS_B3[1] - BS_B2[1]) * k2
                 + (BS_B3[2] - BS_B2[2]) * k3 + (BS_B3[3] - BS_B2[3]) * k4)
        scale = atol + rtol * np.maximum(np.abs(y), np.abs(y_new))
        err = float(np.sqrt(np.mean((e / scale) ** 2)))
        if err <= 1.0:
            # 受理: 3 次の解で進める（局所補外）
            t, y, k1 = t + h, y_new, k4
            ts.append(t)
            ys.append(y.copy())
            n_accept += 1
        else:
            n_reject += 1
        # 誤差の推定値は O(h^3) なので、次の刻み幅は err^(-1/3) に比例させる
        factor = fac_max if err == 0.0 else safety * err ** (-1.0 / 3.0)
        h *= min(fac_max, max(fac_min, factor))
    return AdaptiveResult(np.array(ts), np.array(ys), n_accept, n_reject, nfev)


# 試験問題: パルス入力を受ける 1 次遅れ系 y' = -a y + A exp(-((t - c) / w)^2)
PULSE_A, PULSE_AMP, PULSE_C, PULSE_W = 0.5, 10.0, 5.0, 0.1


def f_pulse(t: float, y: Vector) -> Vector:
    """パルス入力を受ける 1 次遅れ系の右辺."""
    result: Vector = -PULSE_A * y + PULSE_AMP * np.exp(-(((t - PULSE_C) / PULSE_W) ** 2))
    return result


def exact_pulse(t: Vector, y0: float = 1.0) -> Vector:
    """パルス入力を受ける 1 次遅れ系の厳密解（誤差関数で表せる）."""
    a, amp, c, w = PULSE_A, PULSE_AMP, PULSE_C, PULSE_W
    shift = c + a * w * w / 2.0
    integral: Vector = (
        amp * w * np.sqrt(np.pi) / 2.0 * np.exp(a * c + (a * w) ** 2 / 4.0)
        * (erf((t - shift) / w) - erf(-shift / w))
    )
    result: Vector = np.exp(-a * t) * (y0 + integral)
    return result


def main() -> None:
    """許容誤差を変えて、誤差・ステップ数・関数評価回数を表示する."""
    print("パルス入力を受ける 1 次遅れ系 y' = -0.5y + 10 exp(-((t-5)/0.1)^2), y(0) = 1, 0 <= t <= 10")
    print(f"{'rtol':>8} {'受理':>6} {'棄却':>6} {'f 評価':>7} {'最大誤差':>11} {'最小 h':>10} {'最大 h':>10}")
    for rtol in [1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8]:
        res = bs23(f_pulse, 0.0, 10.0, np.array([1.0]), rtol=rtol, atol=rtol * 1e-3)
        err = float(np.max(np.abs(res.Y[:, 0] - exact_pulse(res.t))))
        h = np.diff(res.t)
        print(f"{rtol:8.0e} {res.n_accept:6d} {res.n_reject:6d} {res.nfev:7d} {err:11.3e} "
              f"{h.min():10.3e} {h.max():10.3e}")


if __name__ == "__main__":
    main()
