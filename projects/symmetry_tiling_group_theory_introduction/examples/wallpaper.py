"""壁紙群（平面の周期模様の対称変換群）17 種類を扱うモジュール.

各群は、格子の基本ベクトル a、b と、単位胞の中での変換の代表で定義する。
変換は分数座標（点を x a + y b と表したときの (x, y)）で
「(x, y) を W (x, y) + w に移す」と書き、整数の行列 W とベクトル w で表す。
代表の選び方と分数座標の式は、結晶学の標準的な表（International Tables for
Crystallography）と同じである。面心長方格子の群（cm、cmm）は、長方形の単位胞と、
(1/2, 1/2) の平行移動を含む代表で表す。

* WallpaperGroup           壁紙群の定義
* WALLPAPER_GROUPS         17 種類の壁紙群（国際記法をキーとする辞書）
* cartesian_ops()          変換の代表を、通常の座標の 3 行 3 列の行列にする
* wallpaper_polygons()     壁紙模様を構成するモチーフの像の一覧を求める
* shift_into_cell()        基本領域の像が単位胞の中に来るように、変換に格子の平行移動を合成する
* wallpaper_elements()     鏡映の軸・映進の軸・回転の中心を求める
* check_group()            代表が群になっていること（閉じていること）を確かめる
* check_domain()           基本領域の像が平面をすき間なく重なりなく覆うことを確かめる
* WALLPAPER_COLORS         模様の色分けに使う 12 色
"""

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from frieze import MOTIF, SymmetryElements, find_symmetry_elements, linear_classes, place_motif
from symmetry import Matrix, apply, compose, translation

Points = NDArray[np.float64]

# 色分けに使う 12 色（p6m の点群の 12 個の元を塗り分けられる数）
WALLPAPER_COLORS = [
    "#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00",
    "#F0E442", "#999999", "#8C564B", "#7F7FFF", "#2CA02C", "#FF9DA7",
]

SQRT3_2 = math.sqrt(3.0) / 2.0

# 格子の基本ベクトル (a, b) の例
OBLIQUE = ((1.0, 0.0), (0.3, 0.85))
RECTANGULAR = ((1.0, 0.0), (0.0, 0.75))
CENTERED = ((1.0, 0.0), (0.0, 1.4))  # 長方形の単位胞（中心にも格子点がある）
SQUARE = ((1.0, 0.0), (0.0, 1.0))
HEXAGONAL = ((1.0, 0.0), (-0.5, SQRT3_2))  # a と b のなす角は 120°


@dataclass
class WallpaperGroup:
    """壁紙群の定義.

    ops は分数座標での変換 (W, w) の一覧、domain は分数座標での基本領域の頂点である。
    """

    name: str        # 国際記法（短縮形）
    full_name: str   # 国際記法（完全な形）
    orbifold: str    # オービフォールド記法
    lattice: str     # 格子の種類
    basis: tuple[tuple[float, float], tuple[float, float]]
    ops: list[tuple[tuple[tuple[int, int], tuple[int, int]], tuple[float, float]]]
    domain: list[tuple[float, float]]

    @property
    def basis_matrix(self) -> NDArray[np.float64]:
        """基本ベクトルを列に並べた 2 行 2 列の行列 B を返す（通常の座標 = B × 分数座標）."""
        return np.array(self.basis, dtype=float).T

    def to_cartesian(self, frac: Points) -> Points:
        """分数座標の点の配列を通常の座標に直す."""
        result: Points = np.asarray(frac, dtype=float) @ self.basis_matrix.T
        return result


I2 = ((1, 0), (0, 1))
_ROT2 = ((-1, 0), (0, -1))
_MX = ((-1, 0), (0, 1))   # (x, y) → (-x, y)
_MY = ((1, 0), (0, -1))   # (x, y) → (x, -y)
_R4 = ((0, -1), (1, 0))   # (x, y) → (-y, x)
_R4I = ((0, 1), (-1, 0))  # (x, y) → (y, -x)
_D1 = ((0, 1), (1, 0))    # (x, y) → (y, x)
_D2 = ((0, -1), (-1, 0))  # (x, y) → (-y, -x)
# 六方格子の分数座標での回転と鏡映
_H3 = ((0, -1), (1, -1))    # (x, y) → (-y, x - y)
_H3I = ((-1, 1), (-1, 0))   # (x, y) → (-x + y, -x)
_H6 = ((1, -1), (1, 0))     # (x, y) → (x - y, x)
_H6I = ((0, 1), (-1, 1))    # (x, y) → (y, -x + y)
_HM1 = ((0, -1), (-1, 0))   # (x, y) → (-y, -x)
_HM2 = ((-1, 1), (0, 1))    # (x, y) → (-x + y, y)
_HM3 = ((1, 0), (1, -1))    # (x, y) → (x, x - y)
_HM4 = ((0, 1), (1, 0))     # (x, y) → (y, x)
_HM5 = ((1, -1), (0, -1))   # (x, y) → (x - y, -y)
_HM6 = ((-1, 0), (-1, 1))   # (x, y) → (-x, -x + y)

ZERO = (0.0, 0.0)
HALF = 0.5

WALLPAPER_GROUPS: dict[str, WallpaperGroup] = {g.name: g for g in [
    WallpaperGroup("p1", "p1", "o", "斜方格子", OBLIQUE, [(I2, ZERO)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)]),
    WallpaperGroup("p2", "p2", "2222", "斜方格子", OBLIQUE, [(I2, ZERO), (_ROT2, ZERO)],
                   [(0, 0), (0.5, 0), (0.5, 1), (0, 1)]),
    WallpaperGroup("pm", "p1m1", "**", "長方格子", RECTANGULAR, [(I2, ZERO), (_MX, ZERO)],
                   [(0, 0), (0.5, 0), (0.5, 1), (0, 1)]),
    WallpaperGroup("pg", "p1g1", "xx", "長方格子", RECTANGULAR, [(I2, ZERO), (_MX, (0.0, HALF))],
                   [(0, 0), (1, 0), (1, 0.5), (0, 0.5)]),
    WallpaperGroup("cm", "c1m1", "*x", "面心長方格子", CENTERED,
                   [(I2, ZERO), (_MX, ZERO), (I2, (HALF, HALF)), (_MX, (HALF, HALF))],
                   [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)]),
    WallpaperGroup("pmm", "p2mm", "*2222", "長方格子", RECTANGULAR,
                   [(I2, ZERO), (_ROT2, ZERO), (_MX, ZERO), (_MY, ZERO)],
                   [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)]),
    WallpaperGroup("pmg", "p2mg", "22*", "長方格子", RECTANGULAR,
                   [(I2, ZERO), (_ROT2, ZERO), (_MX, (HALF, 0.0)), (_MY, (HALF, 0.0))],
                   [(0.25, 0), (0.75, 0), (0.75, 0.5), (0.25, 0.5)]),
    WallpaperGroup("pgg", "p2gg", "22x", "長方格子", RECTANGULAR,
                   [(I2, ZERO), (_ROT2, ZERO), (_MX, (HALF, HALF)), (_MY, (HALF, HALF))],
                   [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)]),
    WallpaperGroup("cmm", "c2mm", "2*22", "面心長方格子", CENTERED,
                   [(I2, ZERO), (_ROT2, ZERO), (_MX, ZERO), (_MY, ZERO),
                    (I2, (HALF, HALF)), (_ROT2, (HALF, HALF)), (_MX, (HALF, HALF)), (_MY, (HALF, HALF))],
                   [(0, 0), (0.5, 0), (0, 0.5)]),
    WallpaperGroup("p4", "p4", "442", "正方格子", SQUARE,
                   [(I2, ZERO), (_ROT2, ZERO), (_R4, ZERO), (_R4I, ZERO)],
                   [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)]),
    WallpaperGroup("p4m", "p4mm", "*442", "正方格子", SQUARE,
                   [(I2, ZERO), (_ROT2, ZERO), (_R4, ZERO), (_R4I, ZERO),
                    (_MX, ZERO), (_MY, ZERO), (_D1, ZERO), (_D2, ZERO)],
                   [(0, 0), (0.5, 0), (0.5, 0.5)]),
    WallpaperGroup("p4g", "p4gm", "4*2", "正方格子", SQUARE,
                   [(I2, ZERO), (_ROT2, ZERO), (_R4, ZERO), (_R4I, ZERO),
                    (_MX, (HALF, HALF)), (_MY, (HALF, HALF)), (_D1, (HALF, HALF)), (_D2, (HALF, HALF))],
                   [(0, 0), (0.5, 0), (0, 0.5)]),
    WallpaperGroup("p3", "p3", "333", "六方格子", HEXAGONAL,
                   [(I2, ZERO), (_H3, ZERO), (_H3I, ZERO)],
                   [(0, 0), (2 / 3, 1 / 3), (1, 1), (1 / 3, 2 / 3)]),
    WallpaperGroup("p3m1", "p3m1", "*333", "六方格子", HEXAGONAL,
                   [(I2, ZERO), (_H3, ZERO), (_H3I, ZERO), (_HM1, ZERO), (_HM2, ZERO), (_HM3, ZERO)],
                   [(0, 0), (2 / 3, 1 / 3), (1 / 3, 2 / 3)]),
    WallpaperGroup("p31m", "p31m", "3*3", "六方格子", HEXAGONAL,
                   [(I2, ZERO), (_H3, ZERO), (_H3I, ZERO), (_HM4, ZERO), (_HM5, ZERO), (_HM6, ZERO)],
                   [(0, 0), (1, 0), (2 / 3, 1 / 3)]),
    WallpaperGroup("p6", "p6", "632", "六方格子", HEXAGONAL,
                   [(I2, ZERO), (_H3, ZERO), (_H3I, ZERO), (_ROT2, ZERO), (_H6I, ZERO), (_H6, ZERO)],
                   [(0, 0), (1, 0), (2 / 3, 1 / 3)]),
    WallpaperGroup("p6m", "p6mm", "*632", "六方格子", HEXAGONAL,
                   [(I2, ZERO), (_H3, ZERO), (_H3I, ZERO), (_ROT2, ZERO), (_H6I, ZERO), (_H6, ZERO),
                    (_HM1, ZERO), (_HM2, ZERO), (_HM3, ZERO), (_HM4, ZERO), (_HM5, ZERO), (_HM6, ZERO)],
                   [(0, 0), (0.5, 0), (2 / 3, 1 / 3)]),
]}


def cartesian_op(group: WallpaperGroup, op: tuple[tuple[tuple[int, int], tuple[int, int]], tuple[float, float]]
                 ) -> Matrix:
    """分数座標の変換 (W, w) を、通常の座標の 3 行 3 列の行列 B W B^-1 と B w に直す."""
    b = group.basis_matrix
    w_mat = np.array(op[0], dtype=float)
    m = np.eye(3)
    m[:2, :2] = b @ w_mat @ np.linalg.inv(b)
    m[:2, 2] = b @ np.array(op[1], dtype=float)
    return m


def cartesian_ops(group: WallpaperGroup) -> list[Matrix]:
    """群の変換の代表を、通常の座標の 3 行 3 列の行列の一覧にして返す."""
    return [cartesian_op(group, op) for op in group.ops]


def lattice_vectors(group: WallpaperGroup, n: int) -> list[Points]:
    """格子の平行移動のベクトル i a + j b（-n <= i, j <= n）の一覧を返す."""
    a = np.array(group.basis[0])
    b = np.array(group.basis[1])
    return [i * a + j * b for i in range(-n, n + 1) for j in range(-n, n + 1)]


def domain_cartesian(group: WallpaperGroup) -> Points:
    """基本領域の頂点を通常の座標で返す."""
    return group.to_cartesian(np.array(group.domain, dtype=float))


def cell_cartesian(group: WallpaperGroup) -> Points:
    """単位胞（基本ベクトルが張る平行四辺形）の頂点を通常の座標で返す."""
    return group.to_cartesian(np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]))


def motif_transform(group: WallpaperGroup) -> Matrix:
    """モチーフを基本領域の中に置く変換を返す."""
    return place_motif(domain_cartesian(group))


def shift_into_cell(group: WallpaperGroup, m: Matrix) -> Matrix:
    """基本領域の像の重心が単位胞（分数座標で 0 以上 1 未満）に入るように、m に格子の平行移動を合成して返す."""
    center = apply(m, domain_cartesian(group)).mean(axis=0)
    frac = np.linalg.solve(group.basis_matrix, center)
    shift = group.basis_matrix @ -np.floor(frac + 1e-9)
    return compose(translation(float(shift[0]), float(shift[1])), m)


def wallpaper_polygons(group: WallpaperGroup, n: int) -> list[tuple[Points, int]]:
    """壁紙模様を構成するモチーフの像と、色分けの番号（線形部分の番号）の一覧を返す.

    格子の平行移動 i a + j b（-n <= i, j <= n）と変換の代表の合成をモチーフに作用させる。
    """
    motif = apply(motif_transform(group), MOTIF)
    ops = cartesian_ops(group)
    classes = linear_classes(ops)
    result: list[tuple[Points, int]] = []
    for t in lattice_vectors(group, n):
        for g, c in zip(ops, classes):
            result.append((apply(compose(translation(float(t[0]), float(t[1])), g), motif), c))
    return result


def wallpaper_elements(group: WallpaperGroup, window: tuple[float, float, float, float]) -> SymmetryElements:
    """範囲 window = (xmin, xmax, ymin, ymax) にある鏡映の軸・映進の軸・回転の中心を求める."""
    return find_symmetry_elements(cartesian_ops(group), lattice_vectors(group, 4), window)


def _key(m: Matrix) -> tuple[float, ...]:
    """分数座標の変換を、平行移動の部分を 0 以上 1 未満に揃えて、比較用のタプルにする."""
    w = np.round(np.mod(m[:2, 2], 1.0), 6) % 1.0
    return tuple(float(x) + 0.0 for x in np.concatenate([np.round(m[:2, :2].ravel(), 6), w]))


def check_group(group: WallpaperGroup) -> bool:
    """変換の代表の積が、格子の平行移動の違いを除いて、再び代表のどれかになることを確かめる."""
    mats = []
    for w_mat, w in group.ops:
        m = np.eye(3)
        m[:2, :2] = np.array(w_mat, dtype=float)
        m[:2, 2] = np.array(w, dtype=float)
        mats.append(m)
    keys = {_key(m) for m in mats}
    if len(keys) != len(mats):
        return False
    return all(_key(a @ b) in keys for a in mats for b in mats)


def _inside_convex(points: Points, polygon: Points) -> NDArray[np.bool_]:
    """点の配列 points が、反時計回りの凸多角形 polygon の内部にあるかを返す."""
    inside = np.ones(len(points), dtype=bool)
    for i in range(len(polygon)):
        a, b = polygon[i], polygon[(i + 1) % len(polygon)]
        cross = (b[0] - a[0]) * (points[:, 1] - a[1]) - (b[1] - a[1]) * (points[:, 0] - a[0])
        inside &= cross > 1e-9
    return inside


def check_domain(group: WallpaperGroup, samples: int = 4000, seed: int = 1) -> tuple[int, int]:
    """基本領域の像が平面をすき間なく重なりなく覆うかを、乱数で選んだ点で確かめる.

    単位胞の中の点を samples 個選び、各点が、基本領域の像（格子の平行移動と
    代表の合成による像）のいくつに含まれるかを数える。すべての点がちょうど
    1 つの像に含まれていれば正しい。(1 つにも含まれない点の数, 2 つ以上に含まれる点の数) を返す。
    """
    rng = np.random.default_rng(seed)
    points = group.to_cartesian(rng.random((samples, 2)))
    domain = domain_cartesian(group)
    counts = np.zeros(samples, dtype=int)
    for t in lattice_vectors(group, 2):
        for g in cartesian_ops(group):
            image = apply(compose(translation(float(t[0]), float(t[1])), g), domain)
            # 鏡映を含む変換では頂点の並びが時計回りになるので、反時計回りに直す
            if np.linalg.det(g[:2, :2]) < 0.0:
                image = image[::-1]
            counts += _inside_convex(points, image)
    return int((counts == 0).sum()), int((counts > 1).sum())


def main() -> None:
    """17 種類の壁紙群について、群になっていることと、基本領域が正しいことを確かめる."""
    for group in WALLPAPER_GROUPS.values():
        missing, overlap = check_domain(group)
        domain_area = abs(np.linalg.det(group.basis_matrix)) / len(group.ops)
        print(f"{group.name:5s} {group.orbifold:6s} {group.lattice:8s} 代表 {len(group.ops):2d} 個"
              f"  閉じている: {check_group(group)}  覆われない点: {missing}  重なる点: {overlap}"
              f"  基本領域の面積: {domain_area:.4f}")


if __name__ == "__main__":
    main()
