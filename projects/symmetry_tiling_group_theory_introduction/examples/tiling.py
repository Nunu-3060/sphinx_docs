"""多角形と格子を扱う共通モジュール.

* regular_polygon()       正多角形の頂点の座標を求める
* interior_angle()        正多角形の内角を求める
* LATTICES                平面のブラベー格子 5 種の基本ベクトルの例
* lattice_offsets()       格子の点（平行移動のベクトル）の一覧を求める
* translate()             多角形を平行移動する
* tile_by_lattice()       多角形の一覧を、格子の平行移動で並べる
"""

import math
from collections.abc import Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray

Points = NDArray[np.float64]


def regular_polygon(n: int, center: tuple[float, float] = (0.0, 0.0), radius: float = 1.0,
                    rotation: float = 0.0) -> Points:
    """中心 center、外接円の半径 radius の正 n 角形の頂点を反時計回りに返す（形は (n, 2)）.

    rotation は最初の頂点の偏角（ラジアン）である。
    """
    angles = rotation + 2.0 * math.pi * np.arange(n) / n
    return np.column_stack([center[0] + radius * np.cos(angles), center[1] + radius * np.sin(angles)])


def interior_angle(n: int) -> float:
    """正 n 角形の内角（ラジアン）を返す."""
    return (n - 2) * math.pi / n


# 平面のブラベー格子 5 種の基本ベクトル (a, b) の例
LATTICES: dict[str, tuple[tuple[float, float], tuple[float, float]]] = {
    "斜方格子": ((1.0, 0.0), (0.3, 0.8)),
    "長方格子": ((1.0, 0.0), (0.0, 0.6)),
    "面心長方格子": ((1.0, 0.0), (0.5, 0.8)),
    "正方格子": ((1.0, 0.0), (0.0, 1.0)),
    "六方格子": ((1.0, 0.0), (0.5, math.sqrt(3.0) / 2.0)),
}


def lattice_offsets(a: tuple[float, float], b: tuple[float, float], n: int, m: int | None = None) -> Points:
    """基本ベクトル a、b の整数係数の組み合わせ i a + j b（-n <= i <= n、-m <= j <= m）の一覧を返す."""
    m = n if m is None else m
    a_arr = np.asarray(a, dtype=float)
    b_arr = np.asarray(b, dtype=float)
    offsets = [i * a_arr + j * b_arr for i in range(-n, n + 1) for j in range(-m, m + 1)]
    return np.array(offsets)


def translate(points: ArrayLike, offset: ArrayLike) -> Points:
    """点の配列 points をベクトル offset だけ平行移動した配列を返す."""
    result: Points = np.asarray(points, dtype=float) + np.asarray(offset, dtype=float)
    return result


def tile_by_lattice(motif: Sequence[ArrayLike], a: tuple[float, float], b: tuple[float, float],
                    n: int, m: int | None = None) -> list[Points]:
    """多角形の一覧 motif を、基本ベクトル a、b の格子の各点へ平行移動して並べた一覧を返す."""
    return [translate(p, offset) for offset in lattice_offsets(a, b, n, m) for p in motif]
