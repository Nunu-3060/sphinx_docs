"""正多角形によるタイリング（正則タイリングとアルキメデスタイリング）を扱う補助モジュール.

* polygon_on_edge()        有向線分の左側に正多角形を作る
* UNIFORM_TILINGS          11 種類のタイリングの格子と基本となる多角形（モチーフ）
* make_patch()             格子の平行移動でモチーフを並べ、タイリングの一部（パッチ）を作る
* vertex_configuration()   パッチの頂点のまわりに集まる多角形の辺数の並びを求める
* same_configuration()     2 つの頂点配置が、回転と裏返しで一致するかを調べる
* polygon_area()           多角形の面積を求める
* dual_tiles()             タイリングの双対（多角形の中心を結んでできるタイル）を求める

すべての多角形の辺の長さは 1 とする。
"""

import math
from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from tiling import regular_polygon, tile_by_lattice

Points = NDArray[np.float64]

SQRT3 = math.sqrt(3.0)


def polygon_on_edge(p: Sequence[float], q: Sequence[float], n: int) -> Points:
    """有向線分 p→q を 1 辺とし、その左側にある正 n 角形の頂点を反時計回りに返す."""
    p_arr = np.asarray(p, dtype=float)
    q_arr = np.asarray(q, dtype=float)
    vertices = [p_arr, q_arr]
    direction = q_arr - p_arr
    turn = 2.0 * math.pi / n  # 外角
    c, s = math.cos(turn), math.sin(turn)
    for _ in range(n - 2):
        direction = np.array([c * direction[0] - s * direction[1], s * direction[0] + c * direction[1]])
        vertices.append(vertices[-1] + direction)
    return np.array(vertices)


def polygon_area(points: Points) -> float:
    """多角形の面積を返す（頂点が反時計回りなら正、時計回りなら負）."""
    x, y = points[:, 0], points[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def _rotated_square(center: Sequence[float], angle: float) -> Points:
    """中心 center、辺の長さ 1 で、辺の向きが角度 angle の正方形を返す."""
    return regular_polygon(4, (center[0], center[1]), 1.0 / math.sqrt(2.0), angle + math.pi / 4.0)


def _apothem(n: int) -> float:
    """辺の長さ 1 の正 n 角形の内接円の半径（中心から辺までの距離）を返す."""
    return 0.5 / math.tan(math.pi / n)


def _circumradius(n: int) -> float:
    """辺の長さ 1 の正 n 角形の外接円の半径を返す."""
    return 0.5 / math.sin(math.pi / n)


def _triangular_lattice_tiling(d: float, center_motif: Sequence[Points],
                               up_motif: Sequence[Points], down_motif: Sequence[Points]
                               ) -> tuple[tuple[float, float], tuple[float, float], list[Points]]:
    """中心が間隔 d の三角格子に並ぶタイリングの、格子とモチーフを組み立てる.

    up_motif と down_motif は、上向きと下向きの三角形の重心を原点とした多角形である。
    """
    a = (d, 0.0)
    b = (d / 2.0, d * SQRT3 / 2.0)
    up = np.array([d / 2.0, d / (2.0 * SQRT3)])
    down = np.array([d, d / SQRT3])
    motif = list(center_motif) + [p + up for p in up_motif] + [p + down for p in down_motif]
    return a, b, motif


def _build_tilings() -> dict[str, tuple[tuple[float, float], tuple[float, float], list[Points]]]:
    """11 種類のタイリングの格子の基本ベクトル a、b とモチーフを作る."""
    h = SQRT3 / 2.0
    tilings: dict[str, tuple[tuple[float, float], tuple[float, float], list[Points]]] = {}

    # 正則タイリング 3 種類
    tilings["3.3.3.3.3.3"] = ((1.0, 0.0), (0.5, h),
                              [np.array([[0.0, 0.0], [1.0, 0.0], [0.5, h]]),
                               np.array([[1.0, 0.0], [1.5, h], [0.5, h]])])
    tilings["4.4.4.4"] = ((1.0, 0.0), (0.0, 1.0), [np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])])
    tilings["6.6.6"] = ((SQRT3, 0.0), (SQRT3 / 2.0, 1.5), [regular_polygon(6, rotation=math.pi / 6.0)])

    # 3.6.3.6：正六角形のすき間に正三角形
    tilings["3.6.3.6"] = ((2.0, 0.0), (1.0, SQRT3),
                          [regular_polygon(6),
                           np.array([[1.0, 0.0], [1.5, h], [0.5, h]]),
                           np.array([[1.0, 0.0], [0.5, -h], [1.5, -h]])])

    # 4.8.8：正八角形のすき間に、45°傾いた正方形
    w = 1.0 + math.sqrt(2.0)
    tilings["4.8.8"] = ((w, 0.0), (0.0, w),
                        [regular_polygon(8, radius=_circumradius(8), rotation=math.pi / 8.0),
                         _rotated_square((w / 2.0, w / 2.0), math.pi / 4.0)])

    # 3.12.12：正十二角形のすき間に正三角形
    r3 = 1.0 / SQRT3  # 辺の長さ 1 の正三角形の外接円の半径
    tilings["3.12.12"] = _triangular_lattice_tiling(
        2.0 * _apothem(12),
        [regular_polygon(12, radius=_circumradius(12), rotation=math.pi / 12.0)],
        [regular_polygon(3, radius=r3, rotation=math.pi / 6.0)],
        [regular_polygon(3, radius=r3, rotation=math.pi / 2.0)])

    # 4.6.12：正十二角形どうしの間に正方形、3 つの正十二角形の間に正六角形
    d = 2.0 * _apothem(12) + 1.0
    squares = [_rotated_square((d / 2.0 * math.cos(phi), d / 2.0 * math.sin(phi)), phi)
               for phi in (0.0, math.pi / 3.0, 2.0 * math.pi / 3.0)]
    tilings["4.6.12"] = _triangular_lattice_tiling(
        d, [regular_polygon(12, radius=_circumradius(12), rotation=math.pi / 12.0)] + squares,
        [regular_polygon(6)], [regular_polygon(6)])

    # 3.4.6.4：正六角形どうしの間に正方形、3 つの正六角形の間に正三角形
    d = 2.0 * _apothem(6) + 1.0
    squares = [_rotated_square((d / 2.0 * math.cos(phi), d / 2.0 * math.sin(phi)), phi)
               for phi in (0.0, math.pi / 3.0, 2.0 * math.pi / 3.0)]
    tilings["3.4.6.4"] = _triangular_lattice_tiling(
        d, [regular_polygon(6, rotation=math.pi / 6.0)] + squares,
        [regular_polygon(3, radius=r3, rotation=math.pi / 2.0)],
        [regular_polygon(3, radius=r3, rotation=math.pi / 6.0)])

    # 3.3.3.4.4：正方形の列と正三角形の列を交互に重ねる
    tilings["3.3.3.4.4"] = ((1.0, 0.0), (0.5, 1.0 + h),
                            [np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]),
                             np.array([[0.0, 1.0], [1.0, 1.0], [0.5, 1.0 + h]]),
                             np.array([[1.0, 1.0], [1.5, 1.0 + h], [0.5, 1.0 + h]])])

    # 3.3.4.3.4：傾いた正方形の各辺に正三角形を付け、それを正方格子で並べる
    side = math.sqrt(2.0 + SQRT3)
    square_a = _rotated_square((0.0, 0.0), math.pi / 12.0)
    square_b = _rotated_square((side / 2.0, side / 2.0), -math.pi / 12.0)
    triangles = [polygon_on_edge(square_a[(i + 1) % 4], square_a[i], 3) for i in range(4)]
    tilings["3.3.4.3.4"] = ((side, 0.0), (0.0, side), [square_a, square_b] + triangles)

    # 3.3.3.3.6：単位の三角格子の三角形のうち、間隔 √7 の格子点のまわりの 6 枚を正六角形にまとめる
    tilings["3.3.3.3.6"] = ((2.5, h), (0.5, 3.0 * h), _snub_hexagonal_motif())
    return tilings


def _snub_hexagonal_motif() -> list[Points]:
    """3.3.3.3.6 のモチーフ（正六角形 1 枚と正三角形 8 枚）を作る."""
    h = SQRT3 / 2.0
    a = np.array([2.5, h])  # 隣の正六角形の中心へのベクトル（長さ √7）
    b = np.array([0.5, 3.0 * h])
    motif: list[Points] = [regular_polygon(6, rotation=0.0)]
    # 基本平行四辺形の中にある、正六角形に含まれない単位三角形を集める
    m = np.array([a, b]).T
    for i in range(-4, 5):
        for j in range(-4, 5):
            origin = np.array([i + 0.5 * j, j * h])
            for tri in (np.array([origin, origin + [1.0, 0.0], origin + [0.5, h]]),
                        np.array([origin + [1.0, 0.0], origin + [1.5, h], origin + [0.5, h]])):
                centroid = tri.mean(axis=0)
                coef = np.linalg.solve(m, centroid)
                if not (0.0 <= coef[0] < 1.0 and 0.0 <= coef[1] < 1.0):
                    continue
                # 正六角形の中心（格子点）の近くにある三角形は、正六角形の一部なので除く
                nearest = m @ np.round(coef)
                corners = [m @ np.array(c) for c in ((0, 0), (1, 0), (0, 1), (1, 1))]
                if min(np.linalg.norm(centroid - c) for c in corners + [nearest]) < 0.9:
                    continue
                motif.append(tri)
    return motif


# 頂点配置の名前 → (格子の基本ベクトル a, b, モチーフ)
UNIFORM_TILINGS = _build_tilings()

# 正則タイリング 3 種類とアルキメデスタイリング 8 種類の頂点配置
REGULAR = ["3.3.3.3.3.3", "4.4.4.4", "6.6.6"]
ARCHIMEDEAN = ["3.12.12", "4.6.12", "4.8.8", "3.6.3.6", "3.4.6.4", "3.3.3.4.4", "3.3.4.3.4", "3.3.3.3.6"]


def make_patch(name: str, n: int = 4) -> list[Points]:
    """頂点配置 name のタイリングの一部（原点のまわりのパッチ）の多角形の一覧を返す."""
    a, b, motif = UNIFORM_TILINGS[name]
    return tile_by_lattice(motif, a, b, n)


def vertex_configuration(polygons: Sequence[Points], vertex: Sequence[float], tol: float = 1e-6) -> list[int]:
    """頂点 vertex を頂点に持つ多角形の辺数を、vertex のまわりの反時計回りの順に並べて返す."""
    v = np.asarray(vertex, dtype=float)
    found: list[tuple[float, int]] = []
    for poly in polygons:
        if np.min(np.linalg.norm(poly - v, axis=1)) < tol:
            c = poly.mean(axis=0) - v
            found.append((math.atan2(c[1], c[0]), len(poly)))
    return [n for _, n in sorted(found)]


def interior_angle_sum(polygons: Sequence[Points], vertex: Sequence[float], tol: float = 1e-6) -> float:
    """点 vertex のまわりで多角形が占める角度の和（ラジアン）を返す. すき間も重なりもなければ 2π になる.

    vertex が多角形の頂点なら、その内角（180° を超える角も正しく扱う）を加える。
    vertex が多角形の辺の途中にある場合（辺どうしで合わせていないタイリング）は π を加える。
    """
    total = 0.0
    v = np.asarray(vertex, dtype=float)
    for poly in polygons:
        ccw = polygon_area(poly) > 0.0
        d = np.linalg.norm(poly - v, axis=1)
        i = int(np.argmin(d))
        if d[i] < tol:
            nxt, prv = poly[(i + 1) % len(poly)] - v, poly[i - 1] - v
            if not ccw:
                nxt, prv = prv, nxt
            # 次の頂点の向きから前の頂点の向きまで、反時計回りに測った角度が内角である
            turn = math.atan2(nxt[0] * prv[1] - nxt[1] * prv[0], float(np.dot(nxt, prv)))
            total += turn if turn > 0.0 else turn + 2.0 * math.pi
            continue
        for j in range(len(poly)):
            p, q = poly[j], poly[(j + 1) % len(poly)]
            e = q - p
            t = float(np.dot(v - p, e) / np.dot(e, e))
            if 0.0 < t < 1.0 and np.linalg.norm(p + t * e - v) < tol:
                total += math.pi
                break
    return total


def same_configuration(x: Sequence[int], y: Sequence[int]) -> bool:
    """頂点配置 x と y が、巡回（回転）と逆順（裏返し）を許して一致するかを返す."""
    if len(x) != len(y):
        return False
    xs = list(x)
    for seq in (list(y), list(reversed(y))):
        for k in range(len(seq)):
            if seq[k:] + seq[:k] == xs:
                return True
    return False


def parse_configuration(name: str) -> list[int]:
    """'3.4.6.4' のような頂点配置の文字列を整数のリストに変換する."""
    return [int(s) for s in name.split(".")]


def dual_tiles(polygons: Sequence[Points], vertices: Sequence[Sequence[float]], tol: float = 1e-6) -> list[Points]:
    """指定した頂点ごとに、そのまわりの多角形の中心を順に結んだ多角形（双対のタイル）を返す."""
    tiles: list[Points] = []
    for vertex in vertices:
        v = np.asarray(vertex, dtype=float)
        centers: list[tuple[float, NDArray[np.float64]]] = []
        for poly in polygons:
            if np.min(np.linalg.norm(poly - v, axis=1)) < tol:
                c = poly.mean(axis=0)
                centers.append((math.atan2(c[1] - v[1], c[0] - v[0]), c))
        tiles.append(np.array([c for _, c in sorted(centers, key=lambda t: t[0])]))
    return tiles


def unique_vertices(polygons: Sequence[Points], digits: int = 6) -> Points:
    """多角形の頂点を重複なく集めて返す."""
    seen: dict[tuple[float, float], NDArray[np.float64]] = {}
    for poly in polygons:
        for p in poly:
            key = (round(float(p[0]), digits) + 0.0, round(float(p[1]), digits) + 0.0)
            seen.setdefault(key, p)
    return np.array(list(seen.values()))


def check_tiling(name: str) -> tuple[bool, bool]:
    """タイリング name について、(面積が基本平行四辺形と一致するか, 原点付近の頂点の配置が正しいか) を返す."""
    a, b, motif = UNIFORM_TILINGS[name]
    cell_area = abs(a[0] * b[1] - a[1] * b[0])
    area_ok = math.isclose(sum(abs(polygon_area(p)) for p in motif), cell_area, rel_tol=1e-9)
    polygons = make_patch(name, 4)
    expected = parse_configuration(name)
    vertices = [v for v in unique_vertices(polygons) if np.linalg.norm(v) < 3.0]
    config_ok = all(same_configuration(vertex_configuration(polygons, v), expected)
                    and math.isclose(interior_angle_sum(polygons, v), 2.0 * math.pi, abs_tol=1e-6)
                    for v in vertices)
    return area_ok, config_ok
