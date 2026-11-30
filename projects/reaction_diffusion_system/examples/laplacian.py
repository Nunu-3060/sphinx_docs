"""格子上のラプラシアンを差分で近似する。

配列の最後の 1 軸（1 次元）または最後の 2 軸（2 次元）を空間の軸とみなす。
それより前の軸はバッチ（複数の計算をまとめて進めるための軸）として扱う。
"""

from __future__ import annotations

from typing import Any, Literal

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.floating[Any]]
Boundary = Literal["periodic", "neumann", "dirichlet"]


def shift(a: FloatArray, offset: int, axis: int, boundary: Boundary = "periodic") -> FloatArray:
    """隣の格子点の値を並べた配列を返す。

    offset = 1 なら result[i] = a[i - 1]、offset = -1 なら result[i] = a[i + 1] となる。
    領域の外側の値は境界条件で決める。

    * periodic: 反対側の端の値（周期境界）
    * neumann: 端の値そのもの（境界を横切る流れが 0）
    * dirichlet: 0（境界の外の濃度が 0）
    """
    if boundary == "periodic":
        return np.roll(a, offset, axis=axis)
    mode: Literal["edge", "constant"] = "edge" if boundary == "neumann" else "constant"
    pad_width = [(0, 0)] * a.ndim
    pad_width[axis] = (1, 1)
    padded: FloatArray = np.pad(a, pad_width, mode=mode)
    index: list[slice] = [slice(None)] * a.ndim
    n = a.shape[axis]
    index[axis] = slice(1 - offset, n + 1 - offset)
    return padded[tuple(index)]


def laplacian_1d(a: FloatArray, dx: float, boundary: Boundary = "periodic") -> FloatArray:
    """3 点の差分による 1 次元のラプラシアン。"""
    left = shift(a, 1, -1, boundary)
    right = shift(a, -1, -1, boundary)
    return (left + right - 2.0 * a) / dx**2


def laplacian_2d(a: FloatArray, dx: float, boundary: Boundary = "periodic", stencil: Literal[5, 9] = 5) -> FloatArray:
    """2 次元のラプラシアン。

    stencil = 5 は上下左右の 4 点を使う標準的な近似、
    stencil = 9 は斜めの 4 点も使い、方向による誤差の偏りを小さくした近似である。
    """
    up = shift(a, 1, -2, boundary)
    down = shift(a, -1, -2, boundary)
    left = shift(a, 1, -1, boundary)
    right = shift(a, -1, -1, boundary)
    sides = up + down + left + right
    if stencil == 5:
        return (sides - 4.0 * a) / dx**2
    corners = (
        shift(up, 1, -1, boundary)
        + shift(up, -1, -1, boundary)
        + shift(down, 1, -1, boundary)
        + shift(down, -1, -1, boundary)
    )
    return (4.0 * sides + corners - 20.0 * a) / (6.0 * dx**2)


def masked_laplacian_2d(a: FloatArray, mask: npt.NDArray[np.bool_], dx: float) -> FloatArray:
    """mask が True の領域だけで拡散させるラプラシアン。

    隣が領域の外（mask が False）なら、その方向の差を 0 とする。
    これは領域の縁で流れが 0 になるノイマン境界条件に相当する。
    """
    result = np.zeros_like(a)
    inside = mask.astype(a.dtype)
    for offset, axis in ((1, -2), (-1, -2), (1, -1), (-1, -1)):
        neighbor = shift(a, offset, axis, "neumann")
        neighbor_inside = shift(inside, offset, axis, "dirichlet")
        result += neighbor_inside * (neighbor - a)
    return result * inside / dx**2


if __name__ == "__main__":
    # 解析的にラプラシアンが分かる関数で、近似の精度を確かめる。
    # f(x, y) = sin(x) sin(y) のラプラシアンは -2 sin(x) sin(y) である。
    for n in (16, 32, 64, 128):
        dx = 2.0 * np.pi / n
        x = np.arange(n) * dx
        f = np.sin(x)[:, None] * np.sin(x)[None, :]
        exact = -2.0 * f
        for stencil in (5, 9):
            error = np.max(np.abs(laplacian_2d(f, dx, stencil=stencil) - exact))
            print(f"n = {n:4d}, {stencil} 点: 最大誤差 = {error:.3e}")
