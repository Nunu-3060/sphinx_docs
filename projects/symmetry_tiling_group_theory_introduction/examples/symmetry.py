"""平面の等長変換と、変換の群を扱う共通モジュール.

平面の点 (x, y) を同次座標 (x, y, 1) で表し、等長変換を 3 行 3 列の行列で表す。
行列の積が変換の合成になる（右側の行列の変換が先に作用する）。

* identity()            恒等変換
* translation()         平行移動
* rotation()            点のまわりの回転
* reflection()          直線に関する鏡映
* glide_reflection()    直線に沿った映進
* compose()             変換の合成
* apply()               点の配列に変換を作用させる
* classify()            等長変換の種類（平行移動・回転・鏡映・映進）を判定する
* generate_group()      生成元から、それらが生成する有限群の元をすべて求める
* cayley_table()        有限群のケーリー表（積の表）を求める
"""

import math
from collections.abc import Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray

Matrix = NDArray[np.float64]

# 浮動小数点数の比較で同じとみなす許容誤差
TOLERANCE = 1e-9


def identity() -> Matrix:
    """恒等変換（何も動かさない変換）の行列を返す."""
    return np.eye(3)


def translation(tx: float, ty: float) -> Matrix:
    """ベクトル (tx, ty) だけ平行移動する行列を返す."""
    return np.array([[1.0, 0.0, tx],
                     [0.0, 1.0, ty],
                     [0.0, 0.0, 1.0]])


def rotation(theta: float, center: tuple[float, float] = (0.0, 0.0)) -> Matrix:
    """点 center のまわりに角度 theta（ラジアン、反時計回りが正）だけ回転する行列を返す."""
    c, s = math.cos(theta), math.sin(theta)
    r = np.array([[c, -s, 0.0],
                  [s, c, 0.0],
                  [0.0, 0.0, 1.0]])
    cx, cy = center
    return compose(translation(cx, cy), r, translation(-cx, -cy))


def reflection(angle: float, point: tuple[float, float] = (0.0, 0.0)) -> Matrix:
    """点 point を通り、x 軸と角度 angle（ラジアン）をなす直線に関する鏡映の行列を返す."""
    c, s = math.cos(2.0 * angle), math.sin(2.0 * angle)
    m = np.array([[c, s, 0.0],
                  [s, -c, 0.0],
                  [0.0, 0.0, 1.0]])
    px, py = point
    return compose(translation(px, py), m, translation(-px, -py))


def glide_reflection(angle: float, distance: float, point: tuple[float, float] = (0.0, 0.0)) -> Matrix:
    """点 point を通り x 軸と角度 angle をなす直線で鏡映し、その直線の向きに distance だけ平行移動する行列を返す."""
    shift = translation(distance * math.cos(angle), distance * math.sin(angle))
    return compose(shift, reflection(angle, point))


def compose(*matrices: Matrix) -> Matrix:
    """変換の合成 compose(a, b, c) = a ∘ b ∘ c を返す（c が最初に作用する）."""
    result = identity()
    for m in matrices:
        result = result @ m
    return result


def apply(m: Matrix, points: ArrayLike) -> NDArray[np.float64]:
    """点の配列 points（形は (n, 2) または (2,)）に変換 m を作用させた結果を返す."""
    p = np.asarray(points, dtype=float)
    single = p.ndim == 1
    p2 = np.atleast_2d(p)
    homogeneous = np.hstack([p2, np.ones((len(p2), 1))])
    moved = (m @ homogeneous.T).T[:, :2]
    result: NDArray[np.float64] = moved[0] if single else moved
    return result


def is_isometry(m: Matrix) -> bool:
    """行列 m が平面の等長変換を表すか（左上の 2 行 2 列が直交行列か）を返す."""
    a = m[:2, :2]
    return bool(np.allclose(a.T @ a, np.eye(2), atol=1e-7) and np.allclose(m[2], [0.0, 0.0, 1.0]))


def classify(m: Matrix) -> str:
    """等長変換 m の種類を「恒等変換」「平行移動」「回転」「鏡映」「映進」のいずれかで返す.

    行列式が +1 なら向きを保つ変換（恒等変換・平行移動・回転）、-1 なら向きを
    反転する変換（鏡映・映進）である。鏡映と映進は、2 回合成すると恒等変換に
    なるかどうかで区別する。
    """
    det = float(np.linalg.det(m[:2, :2]))
    if det > 0.0:
        if np.allclose(m[:2, :2], np.eye(2), atol=TOLERANCE):
            return "恒等変換" if np.allclose(m[:2, 2], 0.0, atol=TOLERANCE) else "平行移動"
        return "回転"
    return "鏡映" if np.allclose(m @ m, identity(), atol=1e-7) else "映進"


def _key(m: Matrix, digits: int = 6) -> tuple[float, ...]:
    """行列を丸めてタプルにする（浮動小数点数の誤差を吸収して、集合に記録できるようにするため）."""
    return tuple(float(x) + 0.0 for x in np.round(m[:2].ravel(), digits))


def generate_group(generators: Sequence[Matrix], max_size: int = 1000) -> list[Matrix]:
    """生成元 generators から、それらが生成する有限群の元をすべて求めて返す.

    恒等変換から始めて、既知の元に生成元を右から掛けて新しい元を探す操作を、
    新しい元が見つからなくなるまで繰り返す（幅優先探索）。返す一覧の先頭は
    恒等変換である。元の数が max_size を超えたら、有限群ではない（平行移動を
    含むなど）とみなして ValueError を送出する。
    """
    elements = [identity()]
    seen = {_key(elements[0])}
    frontier = [elements[0]]
    while frontier:
        next_frontier: list[Matrix] = []
        for g in frontier:
            for s in generators:
                h = g @ s
                k = _key(h)
                if k not in seen:
                    seen.add(k)
                    elements.append(h)
                    next_frontier.append(h)
                    if len(elements) > max_size:
                        raise ValueError(f"元の数が {max_size} を超えた（有限群ではない可能性がある）")
        frontier = next_frontier
    return elements


def index_of(elements: Sequence[Matrix], m: Matrix) -> int:
    """群の元の一覧 elements の中で、m と等しい元の番号を返す（見つからなければ ValueError）."""
    k = _key(m)
    for i, e in enumerate(elements):
        if _key(e) == k:
            return i
    raise ValueError("一覧に含まれない元である")


def cayley_table(elements: Sequence[Matrix]) -> list[list[int]]:
    """有限群のケーリー表を返す. table[i][j] は elements[i] ∘ elements[j] の番号である."""
    return [[index_of(elements, a @ b) for b in elements] for a in elements]


def order(m: Matrix, max_order: int = 1000) -> int:
    """元 m の位数（何回合成すると恒等変換になるか）を返す."""
    power = m.copy()
    for n in range(1, max_order + 1):
        if np.allclose(power, identity(), atol=1e-7):
            return n
        power = power @ m
    raise ValueError(f"位数が {max_order} を超えた（位数が無限の可能性がある）")


def main() -> None:
    """正方形の対称変換群 D4 を生成し、各元の種類と位数、ケーリー表を表示する."""
    r = rotation(math.pi / 2.0)
    s = reflection(0.0)
    group = generate_group([r, s])
    print(f"元の数: {len(group)}")
    for i, g in enumerate(group):
        print(f"{i}: {classify(g)}（位数 {order(g)}）")
    print("ケーリー表:")
    for row in cayley_table(group):
        print(" ".join(str(x) for x in row))


if __name__ == "__main__":
    main()
