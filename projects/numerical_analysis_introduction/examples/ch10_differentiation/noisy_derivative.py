"""ノイズを含む測定データを微分し、差分がノイズを増幅することと平滑化の効果を確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.interpolate import make_smoothing_spline
from scipy.signal import savgol_filter

Array = npt.NDArray[np.float64]


def make_data(n: int = 201, sigma: float = 0.01, seed: int = 0) -> tuple[Array, Array, Array]:
    """y = sin x に正規分布のノイズを加えた等間隔のデータを作る.

    Args:
        n: データの点数。
        sigma: ノイズの標準偏差。
        seed: 乱数のシード。

    Returns:
        (x, ノイズを含む y, 導関数の厳密値 cos x) の組。
    """
    rng = np.random.default_rng(seed)
    x = np.linspace(0.0, 2.0 * np.pi, n)
    y = np.sin(x) + sigma * rng.standard_normal(n)
    return x, y, np.cos(x)


def central_diff_data(y: Array, dx: float, k: int = 1) -> Array:
    """等間隔のデータに幅 k 点の中心差分 (y[i+k] - y[i-k]) / (2 k dx) を適用する（両端の k 点は NaN）.

    Args:
        y: データの値。
        dx: データの間隔。
        k: 差を取る点の間隔（k が大きいほど刻み幅 h = k dx が大きい）。

    Returns:
        導関数の近似値の配列。
    """
    d = np.full_like(y, np.nan)
    d[k:-k] = (y[2 * k:] - y[:-2 * k]) / (2.0 * k * dx)
    return d


def savgol_derivative(y: Array, dx: float, window: int = 31, order: int = 3) -> Array:
    """サビツキー・ゴレイ法（局所的な多項式の最小二乗近似）で導関数を求める."""
    return np.asarray(savgol_filter(y, window_length=window, polyorder=order, deriv=1, delta=dx), dtype=np.float64)


def spline_derivative(x: Array, y: Array) -> Array:
    """平滑化スプライン（平滑化の強さは一般化交差検証で自動選択）を当てはめてから微分する."""
    spline = make_smoothing_spline(x, y)
    return np.asarray(spline.derivative()(x), dtype=np.float64)


def rms(a: Array) -> float:
    """NaN を除いた二乗平均平方根を返す."""
    return float(np.sqrt(np.nanmean(a**2)))


def main() -> None:
    """各方法で求めた導関数の誤差（二乗平均平方根）を比較する."""
    sigma = 0.01
    x, y, dy = make_data(sigma=sigma)
    dx = float(x[1] - x[0])
    inner = slice(15, -15)  # 端の影響を除いて比較する範囲
    print(f"データ: y = sin x + ノイズ（標準偏差 {sigma}）、点数 {x.size}、間隔 {dx:.4f}")
    print("導関数の誤差 (RMS)  方法")
    for k in (1, 3, 10):
        err = central_diff_data(y, dx, k) - dy
        print(f"{rms(err[inner]):18.4f}  中心差分（h = {k * dx:.3f}）")
    print(f"{rms((np.gradient(y, dx) - dy)[inner]):18.4f}  numpy.gradient")
    print(f"{rms((savgol_derivative(y, dx) - dy)[inner]):18.4f}  サビツキー・ゴレイ法（31 点、3 次）")
    print(f"{rms((spline_derivative(x, y) - dy)[inner]):18.4f}  平滑化スプライン")
    print()
    # 中心差分のノイズ成分の標準偏差の理論値 sigma / (sqrt(2) h)
    for k in (1, 3, 10):
        print(f"h = {k * dx:.3f} でのノイズ成分の理論値 sigma/(sqrt(2) h) = {sigma / (np.sqrt(2) * k * dx):.4f}")


if __name__ == "__main__":
    main()
