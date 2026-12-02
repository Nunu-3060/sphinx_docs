"""SciPy の quad・dblquad・tanhsinh・trapezoid・simpson による数値積分の使い方を示す."""

from __future__ import annotations

import math
import warnings

import numpy as np
import numpy.typing as npt
from scipy import integrate
from scipy.special import sici


def basic_quad() -> None:
    """quad の基本: 戻り値は (積分値, 誤差の推定値)。full_output で評価回数などが得られる."""
    # full_output=1 を指定すると、3 番目の戻り値に評価回数（neval）などの辞書が返る
    result = integrate.quad(math.exp, 0.0, 1.0, full_output=1)
    value, err_est, info = result[0], result[1], result[2]
    print("[1] ∫_0^1 e^x dx")
    print(f"  積分値 {value:.16f}  誤差の推定値 {err_est:.1e}  実際の誤差 {abs(value - (math.e - 1)):.1e}"
          f"  評価回数 {info['neval']}")


def infinite_and_singular() -> None:
    """無限区間と端点の特異性. quad は内部で変数変換・補外を行う."""
    v1, e1 = integrate.quad(lambda x: math.exp(-x) / math.sqrt(x), 0.0, np.inf)
    v2, e2 = integrate.quad(lambda x: math.log(x), 0.0, 1.0)
    print("[2] 無限区間・端点の特異性")
    print(f"  ∫_0^∞ e^(-x)/sqrt(x) dx: 誤差 {abs(v1 - math.sqrt(math.pi)):.1e}（推定値 {e1:.1e}）")
    print(f"  ∫_0^1 log x dx         : 誤差 {abs(v2 + 1.0):.1e}（推定値 {e2:.1e}）")


def narrow_peak() -> None:
    """細いピークを見落とす例と、points 引数による対処."""
    def f(x: float) -> float:
        return math.exp(-(((x - 3000.0) / 1.0) ** 2))

    exact = math.sqrt(math.pi)
    v1, e1 = integrate.quad(f, 0.0, 10000.0)
    v2, e2 = integrate.quad(f, 0.0, 10000.0, points=[2990.0, 3010.0])
    print("[3] 区間 [0, 10000] の x = 3000 にある幅 1 程度のピーク（正しい値 sqrt(pi)）")
    print(f"  そのまま     : 積分値 {v1:.6e}  誤差の推定値 {e1:.1e}")
    print(f"  points を指定: 積分値 {v2:.6e}  誤差の推定値 {e2:.1e}  実際の誤差 {abs(v2 - exact):.1e}")


def oscillatory() -> None:
    """激しく振動する被積分関数では IntegrationWarning が出る. 警告は必ず確認する."""
    exact = math.sin(1.0) - float(sici(1.0)[1])  # ∫_0^1 sin(1/x) dx = sin 1 - Ci(1)
    print("[4] ∫_0^1 sin(1/x) dx（x = 0 の近くで無限に振動する）")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        value, err_est = integrate.quad(lambda x: math.sin(1.0 / x), 0.0, 1.0)
    for w in caught:
        first_line = str(w.message).strip().splitlines()[0]
        print(f"  警告: {w.category.__name__}: {first_line}")
    print(f"  積分値 {value:.10f}  誤差の推定値 {err_est:.1e}  実際の誤差 {abs(value - exact):.1e}")
    # 置換 u = 1/x で ∫_1^∞ sin(u)/u^2 du に直し、振動用の重み（weight="sin"）を使う
    value2, err2 = integrate.quad(lambda u: 1.0 / u**2, 1.0, np.inf, weight="sin", wvar=1.0)
    print(f"  u = 1/x と weight='sin' を使うと: 積分値 {value2:.10f}  実際の誤差 {abs(value2 - exact):.1e}")


def fourier_integral() -> None:
    """フーリエ型の積分 ∫_0^∞ cos(ωx)/(1+x^2) dx = (π/2) e^(-ω) を weight='cos' で計算する."""
    omega = 5.0
    value, _ = integrate.quad(lambda x: 1.0 / (1.0 + x * x), 0.0, np.inf, weight="cos", wvar=omega)
    print("[5] ∫_0^∞ cos(5x)/(1+x^2) dx")
    print(f"  積分値 {value:.12f}  実際の誤差 {abs(value - 0.5 * math.pi * math.exp(-omega)):.1e}")


def double_integral() -> None:
    """dblquad で単位円板上の積分 ∫∫ exp(-(x^2+y^2)) dA = π (1 - e^(-1)) を計算する."""
    # dblquad(func, a, b, gfun, hfun) は ∫_a^b ∫_{g(x)}^{h(x)} func(y, x) dy dx（引数の順は y, x）
    def func(y: float, x: float) -> float:
        return math.exp(-(x * x + y * y))

    def lower(x: float) -> float:
        return -math.sqrt(1.0 - x * x)

    def upper(x: float) -> float:
        return math.sqrt(1.0 - x * x)

    value, err_est = integrate.dblquad(func, -1.0, 1.0, lower, upper)
    print("[6] 単位円板上の ∫∫ exp(-(x^2+y^2)) dx dy")
    print(f"  積分値 {value:.12f}  誤差の推定値 {err_est:.1e}  実際の誤差 {abs(value - math.pi * (1 - math.exp(-1))):.1e}")


def tanhsinh_example() -> None:
    """scipy.integrate.tanhsinh（二重指数関数型積分）. 配列を受け取る関数を渡す."""
    def f(x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
        return 1.0 / np.sqrt(x)

    res = integrate.tanhsinh(f, 0.0, 1.0)
    print("[7] tanhsinh で ∫_0^1 1/sqrt(x) dx")
    print(f"  積分値 {float(res.integral):.16f}  誤差の推定値 {float(res.error):.1e}  評価回数 {int(res.nfev)}")


def sampled_data() -> None:
    """関数ではなくデータ（標本値）しか無い場合は trapezoid と simpson を使う."""
    x = np.linspace(0.0, np.pi, 21)
    y = np.sin(x)
    print("[8] 標本値 sin x（21 点）から ∫_0^π sin x dx = 2 を求める")
    print(f"  trapezoid: 誤差 {abs(float(integrate.trapezoid(y, x=x)) - 2.0):.1e}")
    print(f"  simpson  : 誤差 {abs(float(integrate.simpson(y, x=x)) - 2.0):.1e}")


def main() -> None:
    """各例を順に実行する."""
    basic_quad()
    infinite_and_singular()
    narrow_peak()
    oscillatory()
    fourier_integral()
    double_integral()
    tanhsinh_example()
    sampled_data()


if __name__ == "__main__":
    main()
