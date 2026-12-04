"""ペンローズタイリング（菱形の P3）を作る補助モジュール.

2 つの方法を扱う。

* 置換（インフレーション）：ロビンソンの三角形を、相似な小さい三角形に分割する操作を繰り返す。
  2 枚の三角形が 1 枚の菱形になる。
* ド・ブラウンの五重格子法：5 方向の平行線の族を重ね、その交点ごとに菱形を 1 枚置く。

* PHI                    黄金比
* initial_wheel()        中心のまわりに 10 枚の三角形を並べた初期配置を返す
* subdivide()            三角形の一覧を 1 段階分割する
* pentagrid_tiles()      五重格子法で、点 x を含む菱形を求める（numpy で多数の点をまとめて処理する）
"""

import cmath
import math

import numpy as np
from numpy.typing import NDArray

PHI = (1.0 + math.sqrt(5.0)) / 2.0

# 三角形は (種類, A, B, C) で表す。種類 0 は細い菱形の半分（頂角 36°）、
# 種類 1 は太い菱形の半分（頂角 108°）。A が頂角の頂点、BC が菱形を作るときに
# もう 1 枚と共有する辺である。
Triangle = tuple[int, complex, complex, complex]


def initial_wheel() -> list[Triangle]:
    """原点を頂点とする細い三角形 10 枚を、車輪のように並べた初期配置を返す."""
    triangles: list[Triangle] = []
    for i in range(10):
        b = cmath.rect(1.0, (2 * i - 1) * math.pi / 10.0)
        c = cmath.rect(1.0, (2 * i + 1) * math.pi / 10.0)
        if i % 2 == 0:
            b, c = c, b  # 隣どうしが鏡像になるように向きをそろえる
        triangles.append((0, 0j, b, c))
    return triangles


def subdivide(triangles: list[Triangle]) -> list[Triangle]:
    """各三角形を、辺の長さが 1/φ 倍の三角形に分割する.

    細い三角形（種類 0）は細い三角形 1 枚と太い三角形 1 枚に、
    太い三角形（種類 1）は細い三角形 1 枚と太い三角形 2 枚に分かれる。
    """
    result: list[Triangle] = []
    for kind, a, b, c in triangles:
        if kind == 0:
            p = a + (b - a) / PHI
            result += [(0, c, p, b), (1, p, c, a)]
        else:
            q = b + (a - b) / PHI
            r = b + (c - b) / PHI
            result += [(1, r, c, a), (1, q, r, b), (0, r, q, a)]
    return result


def generations(n: int) -> list[list[Triangle]]:
    """初期配置から n 回分割するまでの、各段階の三角形の一覧を返す."""
    result = [initial_wheel()]
    for _ in range(n):
        result.append(subdivide(result[-1]))
    return result


def triangle_points(t: Triangle) -> NDArray[np.float64]:
    """三角形の頂点 A、B、C の座標の配列（形は (3, 2)）を返す."""
    return np.array([[z.real, z.imag] for z in t[1:]])


# 五重格子の 5 つの方向（単位ベクトル）
DIRECTIONS = np.array([[math.cos(2.0 * math.pi * j / 5.0), math.sin(2.0 * math.pi * j / 5.0)] for j in range(5)])

# 各方向の平行線の位置のずれ γ_j. 和を 0 にするとペンローズタイリングになる
DEFAULT_GAMMA = np.array([0.1, 0.2, -0.3, -0.15, 0.15])


def pentagrid_tiles(x: NDArray[np.float64], gamma: NDArray[np.float64] = DEFAULT_GAMMA, search: int = 2
                    ) -> tuple[NDArray[np.int64], NDArray[np.float64], NDArray[np.float64]]:
    """タイリングの平面の点 x（形は (m, 2)）ごとに、その点を含む菱形を五重格子法で求める.

    方向 j の平行線は「y · e_j + γ_j が整数」となる直線 y である。方向 r と s の
    平行線の交点 y ごとに、まわりの 4 つの区画の番号 K（各 j について
    floor(y · e_j + γ_j)）から、頂点が Σ K_j e_j の菱形が 1 枚決まる。
    点 x の近くの交点を調べ、x を含む菱形を見つける。

    戻り値は、菱形の種類（方向の差 s - r が 1 か 4 なら太い菱形 1、2 か 3 なら細い菱形 0、
    見つからなければ -1）と、菱形の中での x の座標 (u, v)（0〜1）である。
    """
    m = len(x)
    kind = np.full(m, -1, dtype=np.int64)
    u_out = np.zeros(m)
    v_out = np.zeros(m)
    y0 = 0.4 * x  # 菱形の平面の点 x は、格子の平面のおよそ 2/5 倍の位置に対応する
    for r in range(5):
        for s in range(r + 1, 5):
            er, es = DIRECTIONS[r], DIRECTIONS[s]
            det = er[0] * es[1] - er[1] * es[0]
            base_r = np.round(y0 @ er + gamma[r])
            base_s = np.round(y0 @ es + gamma[s])
            for dr in range(-search, search + 1):
                for ds in range(-search, search + 1):
                    kr = base_r + dr
                    ks = base_s + ds
                    # 2 本の直線 y·e_r = kr - γ_r、y·e_s = ks - γ_s の交点
                    cr, cs = kr - gamma[r], ks - gamma[s]
                    y = np.column_stack([(cr * es[1] - cs * er[1]) / det, (er[0] * cs - es[0] * cr) / det])
                    vertex = np.zeros((m, 2))
                    for j in range(5):
                        if j == r:
                            k = kr - 1.0
                        elif j == s:
                            k = ks - 1.0
                        else:
                            k = np.floor(y @ DIRECTIONS[j] + gamma[j])
                        vertex += np.outer(k, DIRECTIONS[j])
                    # x - vertex = u e_r + v e_s を解く
                    d = x - vertex
                    u = (d[:, 0] * es[1] - d[:, 1] * es[0]) / det
                    v = (er[0] * d[:, 1] - er[1] * d[:, 0]) / det
                    inside = (u >= 0.0) & (u <= 1.0) & (v >= 0.0) & (v <= 1.0) & (kind < 0)
                    kind[inside] = 1 if (s - r) in (1, 4) else 0
                    u_out[inside] = u[inside]
                    v_out[inside] = v[inside]
    return kind, u_out, v_out
