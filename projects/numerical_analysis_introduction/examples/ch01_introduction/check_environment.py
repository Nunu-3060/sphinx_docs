"""実行環境（Python・NumPy・SciPy・matplotlib の版）を確認する."""

from __future__ import annotations

import platform
import sys

import matplotlib
import numpy as np
import scipy
from scipy import integrate


def library_versions() -> dict[str, str]:
    """本書で使うライブラリの版を辞書で返す.

    Returns:
        ライブラリ名から版の文字列への辞書。
    """
    return {
        "Python": platform.python_version(),
        "NumPy": np.__version__,
        "SciPy": scipy.__version__,
        "matplotlib": matplotlib.__version__,
    }


def small_computation() -> tuple[float, float]:
    """NumPy と SciPy が動くことを小さな計算で確かめる.

    連立一次方程式 A x = b を解いたときの残差のノルムと、
    積分 int_0^1 x^2 dx（厳密値 1/3）の数値積分の誤差を返す。

    Returns:
        (連立一次方程式の残差のノルム, 数値積分の誤差)
    """
    A = np.array([[4.0, 1.0], [1.0, 3.0]])
    b = np.array([1.0, 2.0])
    x = np.linalg.solve(A, b)
    residual = float(np.linalg.norm(A @ x - b))
    value, _ = integrate.quad(lambda t: t**2, 0.0, 1.0)
    return residual, abs(value - 1.0 / 3.0)


def main() -> None:
    """ライブラリの版と小さな計算の結果を表示する."""
    print("ライブラリの版（実行環境によって異なる）")
    for name, version in library_versions().items():
        print(f"  {name:<10s} {version}")
    if sys.version_info < (3, 12):
        print("注意: 本書のサンプルは Python 3.12 以降を想定している。")
    residual, error = small_computation()
    print("動作確認")
    print(f"  連立一次方程式の残差 = {residual:.3e}")
    print(f"  数値積分の誤差       = {error:.3e}")


if __name__ == "__main__":
    main()
