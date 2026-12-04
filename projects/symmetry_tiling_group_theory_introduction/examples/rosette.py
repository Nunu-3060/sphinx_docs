"""巡回群・二面体群と、ロゼット模様を扱う補助モジュール.

二面体群 D_n の元を、角度 2π/n の回転 r と、x 軸に関する鏡映 s を使って
e, r, r^2, ..., r^(n-1), s, rs, r^2 s, ..., r^(n-1) s と名付ける。
r^k s は「s を先に作用させ、次に r^k を作用させる」変換で、x 軸と角度 πk/n を
なす直線に関する鏡映になる。

* cyclic_group()      巡回群 C_n の元と名前
* dihedral_group()    二面体群 D_n の元と名前
* name_of()           変換の行列から、その名前を探す
* tex_name()          名前を matplotlib の数式の書式に直す
* flag_motif()        向きが分かる旗の形（対称性を持たない図形）
* petal_motif()       ロゼット模様に使う、対称性を持たない花びらの形
* orbit_polygons()    図形に群のすべての元を作用させた像の一覧
"""

import math
from collections.abc import Sequence

import numpy as np

from symmetry import Matrix, apply, compose, identity, index_of, reflection, rotation
from tiling import Points


def _power_name(k: int) -> str:
    """r^k の名前を返す（k = 0 なら空文字列、k = 1 なら r）."""
    if k == 0:
        return ""
    return "r" if k == 1 else f"r^{k}"


def cyclic_group(n: int) -> list[tuple[str, Matrix]]:
    """巡回群 C_n（原点のまわりの 2πk/n の回転、k = 0, ..., n-1）の元と名前の一覧を返す."""
    r = rotation(2.0 * math.pi / n)
    result: list[tuple[str, Matrix]] = []
    m = identity()
    for k in range(n):
        result.append((_power_name(k) or "e", m))
        m = compose(r, m)
    return result


def dihedral_group(n: int) -> list[tuple[str, Matrix]]:
    """二面体群 D_n の元と名前の一覧を返す（先頭の n 個が回転、残りの n 個が鏡映）."""
    s = reflection(0.0)
    rotations = cyclic_group(n)
    reflections = [("s" if k == 0 else "rs" if k == 1 else f"r^{k} s", compose(m, s))
                   for k, (_, m) in enumerate(rotations)]
    return rotations + reflections


def name_of(m: Matrix, named: Sequence[tuple[str, Matrix]]) -> str:
    """変換 m と等しい元の名前を named から探して返す（見つからなければ ValueError）."""
    return named[index_of([g for _, g in named], m)][0]


def tex_name(name: str) -> str:
    """'r^2 s' のような名前を、matplotlib の数式の書式 '$r^{2}s$' に直す."""
    body = name.replace(" ", "")
    for k in range(9, 1, -1):
        body = body.replace(f"r^{k}", f"r^{{{k}}}")
    return f"${body}$"


def flag_motif() -> Points:
    """原点を中心とする正方形の中に置く、向きが分かる旗の形（対称性を持たない多角形）を返す."""
    return np.array([
        [-0.15, -0.6], [0.0, -0.6], [0.0, 0.1], [0.55, 0.25], [0.0, 0.6], [-0.15, 0.6],
    ])


def petal_motif(radius: float = 1.0) -> Points:
    """ロゼット模様に使う、対称性を持たない花びらの形を返す（原点の近くから外へ伸びる）."""
    t = np.linspace(0.0, 1.0, 40)
    # 外側の縁は大きく膨らみ、内側の縁は小さく膨らむので、鏡映の対称性を持たない
    outer = np.column_stack([radius * t, radius * 0.45 * np.sin(math.pi * t) * (1.0 - 0.3 * t)])
    inner = np.column_stack([radius * t[::-1], -radius * 0.12 * np.sin(math.pi * t[::-1])])
    shape: Points = np.vstack([outer, inner]) + np.array([0.12 * radius, 0.0])
    return shape


def orbit_polygons(motif: Points, group: Sequence[Matrix]) -> list[Points]:
    """図形 motif に、群 group のすべての元を作用させた像の一覧を返す."""
    return [apply(g, motif) for g in group]
