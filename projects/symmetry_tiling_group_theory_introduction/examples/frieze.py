"""フリーズ群（帯状模様の対称変換群）を扱うモジュール.

壁紙群（wallpaper.py）と共通に使う、次の処理もこのモジュールに置く。

* MOTIF                    模様の元にする非対称な図形（文字 F の形）
* place_motif()            基本領域の中にモチーフを置く
* linear_classes()         変換を、線形部分（回転・鏡映の部分）の違いで分類する
* find_symmetry_elements() 群の変換から、鏡映の軸・映進の軸・回転の中心を求める
* draw_symmetry_elements() 鏡映の軸・映進の軸・回転の中心を描く
* render_graphviz()        Graphviz の dot 言語で書いた図を SVG に変換する

フリーズ群については、次のものを置く。

* FriezeGroup              フリーズ群の定義（名前、変換、基本領域）
* FRIEZE_GROUPS            7 種類のフリーズ群
* frieze_polygons()        フリーズ模様を構成する多角形の一覧を求める

帯は x 軸に沿って伸び、y の範囲は -STRIP_HALF_WIDTH〜STRIP_HALF_WIDTH とする。
平行移動の周期は 1 である。
"""

import math
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import Polygon
from numpy.typing import NDArray

import plot_utils
from symmetry import Matrix, apply, classify, compose, glide_reflection, identity, reflection, rotation, translation

Points = NDArray[np.float64]

# 模様の元にするモチーフ（文字 F の形）。鏡映でも回転でも自分に重ならないので、
# 変換の種類が模様から読み取れる。原点を中心に、半径 1.1 程度の円に収まる。
MOTIF: Points = np.array([
    [-0.5, -0.9], [-0.1, -0.9], [-0.1, 0.0], [0.35, 0.0], [0.35, 0.35],
    [-0.1, 0.35], [-0.1, 0.55], [0.6, 0.55], [0.6, 0.9], [-0.5, 0.9],
])
MOTIF_RADIUS = 1.1

# 帯の半分の幅
STRIP_HALF_WIDTH = 0.5


def polygon_centroid(points: Points) -> NDArray[np.float64]:
    """多角形の重心を返す."""
    x, y = points[:, 0], points[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    area = cross.sum() / 2.0
    cx = ((x + x1) * cross).sum() / (6.0 * area)
    cy = ((y + y1) * cross).sum() / (6.0 * area)
    return np.array([cx, cy])


def _distance_to_segment(p: NDArray[np.float64], a: NDArray[np.float64], b: NDArray[np.float64]) -> float:
    """点 p と線分 ab の距離を返す."""
    ab = b - a
    t = float(np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0.0, 1.0))
    return float(np.linalg.norm(p - (a + t * ab)))


def place_motif(domain: Points, fill: float = 0.95) -> Matrix:
    """凸多角形 domain（基本領域）の中にモチーフを置くための変換（拡大と平行移動）を返す.

    基本領域の重心を中心とし、重心から各辺までの距離の最小値に fill を掛けた半径の
    円にモチーフが収まるように縮小する。基本領域の像どうしは重ならないので、
    モチーフの像どうしも重ならない。
    """
    c = polygon_centroid(domain)
    r = min(_distance_to_segment(c, domain[i], domain[(i + 1) % len(domain)]) for i in range(len(domain)))
    s = fill * r / MOTIF_RADIUS
    scale = np.diag([s, s, 1.0])
    return compose(translation(float(c[0]), float(c[1])), scale)


def linear_classes(ops: Sequence[Matrix]) -> list[int]:
    """各変換の線形部分（左上の 2 行 2 列）が、何番目に現れた線形部分と等しいかの一覧を返す.

    線形部分が等しい変換どうしは、平行移動の違いしかない。模様をこの番号で
    色分けすると、点群（回転と鏡映の向き）の違いが色で分かる。
    """
    seen: list[Matrix] = []
    result: list[int] = []
    for m in ops:
        for i, s in enumerate(seen):
            if np.allclose(m[:2, :2], s[:2, :2], atol=1e-7):
                result.append(i)
                break
        else:
            seen.append(m)
            result.append(len(seen) - 1)
    return result


@dataclass
class SymmetryElements:
    """鏡映の軸・映進の軸・回転の中心の一覧."""

    mirrors: list[tuple[Points, Points]] = field(default_factory=list)  # (軸上の点, 軸の向き)
    glides: list[tuple[Points, Points]] = field(default_factory=list)   # (軸上の点, 軸の向き)
    rotations: list[tuple[Points, int]] = field(default_factory=list)   # (中心, 位数)


def _line_key(point: Points, direction: Points) -> tuple[float, float]:
    """直線を、向きの角度（0 以上 π 未満）と原点からの符号付き距離の組で表す."""
    angle = math.atan2(float(direction[1]), float(direction[0])) % math.pi
    if abs(angle - math.pi) < 1e-6:
        angle = 0.0
    normal = np.array([-math.sin(angle), math.cos(angle)])
    return (round(angle, 5), round(float(np.dot(normal, point)) + 0.0, 5))


def find_symmetry_elements(ops: Sequence[Matrix], translations: Sequence[Points],
                           window: tuple[float, float, float, float]) -> SymmetryElements:
    """群の変換から、範囲 window = (xmin, xmax, ymin, ymax) にある対称要素を求める.

    ops は群の変換の代表（平行移動の違いを除いたもの）、translations は群に
    含まれる平行移動のベクトルの一覧（十分広い範囲のもの）である。代表と
    平行移動を合成したすべての変換について、次のように判定する。

    * 向きを反転する変換：軸の向きは線形部分の固有値 1 の固有ベクトル。
      2 回合成したときの平行移動が 0 なら鏡映、0 でなければ映進である。
    * 恒等変換以外の向きを保つ変換：回転の中心は (I - L)c = v の解である。
    """
    xmin, xmax, ymin, ymax = window
    center = np.array([(xmin + xmax) / 2.0, (ymin + ymax) / 2.0])
    half_diagonal = math.hypot(xmax - xmin, ymax - ymin) / 2.0
    mirrors: dict[tuple[float, float], tuple[Points, Points]] = {}
    glides: dict[tuple[float, float], tuple[Points, Points]] = {}
    rotations: dict[tuple[float, float], tuple[Points, int]] = {}
    for g in ops:
        for t in translations:
            h = compose(translation(float(t[0]), float(t[1])), g)
            lin, v = h[:2, :2], h[:2, 2]
            if np.linalg.det(lin) < 0.0:
                angle = math.atan2(lin[1, 0], lin[0, 0]) / 2.0
                d = np.array([math.cos(angle), math.sin(angle)])
                u = np.dot(v, d) * d  # 軸の向きの平行移動の成分
                p = (v - u) / 2.0     # 軸上の点
                n = np.array([-d[1], d[0]])
                if abs(float(np.dot(n, p - center))) > half_diagonal:
                    continue
                key = _line_key(p, d)
                if np.linalg.norm(u) < 1e-7:
                    mirrors[key] = (p, d)
                else:
                    glides[key] = (p, d)
            elif not np.allclose(lin, np.eye(2), atol=1e-7):
                theta = abs(math.atan2(lin[1, 0], lin[0, 0]))
                order = round(2.0 * math.pi / theta) if theta > 1e-7 else 1
                c = np.linalg.solve(np.eye(2) - lin, v)
                if not (xmin - 1e-6 <= c[0] <= xmax + 1e-6 and ymin - 1e-6 <= c[1] <= ymax + 1e-6):
                    continue
                key2 = (round(float(c[0]) + 0.0, 5), round(float(c[1]) + 0.0, 5))
                if key2 not in rotations or rotations[key2][1] < order:
                    rotations[key2] = (c, order)
    # 鏡映の軸と同じ直線上の映進（平行移動との合成で得られるもの）は除く
    glide_list = [g for k, g in glides.items() if k not in mirrors]
    return SymmetryElements(list(mirrors.values()), glide_list, list(rotations.values()))


def _rotation_marker(center: Points, order: int, size: float) -> Points:
    """回転の中心を表す記号（2 回は横長の菱形、n 回は正 n 角形）の頂点を返す.

    4 回回転の正方形は、2 回回転の菱形と見分けやすいように辺を水平・垂直にする。
    """
    if order == 2:
        return np.array([[center[0] - size, center[1]], [center[0], center[1] + 0.55 * size],
                         [center[0] + size, center[1]], [center[0], center[1] - 0.55 * size]])
    start = math.pi / 4.0 if order == 4 else math.pi / 2.0
    angles = start + 2.0 * math.pi * np.arange(order) / order
    return np.column_stack([center[0] + size * np.cos(angles), center[1] + size * np.sin(angles)])


def draw_symmetry_elements(ax: Axes, elements: SymmetryElements, marker_size: float = 0.06,
                           linewidth: float = 1.4, extent: float = 50.0) -> None:
    """鏡映の軸（朱の実線）、映進の軸（青の破線）、回転の中心（黒の記号）を描く."""
    for p, d in elements.mirrors:
        plot_utils.draw_mirror(ax, p - extent * d, p + extent * d, linewidth=linewidth)
    for p, d in elements.glides:
        plot_utils.draw_mirror(ax, p - extent * d, p + extent * d, glide=True, linewidth=linewidth)
    for c, order in elements.rotations:
        ax.add_patch(Polygon(_rotation_marker(c, order, marker_size), closed=True, facecolor="0.1",
                             edgecolor="white", linewidth=0.6, zorder=6))


def render_graphviz(source: str, path: Path) -> None:
    """dot 言語で書いた図 source を、Graphviz の dot コマンドで SVG にして path に保存する."""
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["dot", "-Tsvg", "-o", str(path)], input=source.encode("utf-8"), check=True)


@dataclass
class FriezeGroup:
    """フリーズ群の定義.

    ops は群の変換の代表（周期 1 の平行移動の違いを除いたもの）、domain は
    基本領域（周期の範囲 0 <= x < 1 の帯の中で選んだもの）である。
    """

    name: str          # 国際記法
    orbifold: str      # オービフォールド記法
    nickname: str      # コンウェイの愛称
    ops: list[Matrix]
    domain: Points


def _strip_rect(x0: float, x1: float, y0: float, y1: float) -> Points:
    """長方形の頂点を返す."""
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])


W = STRIP_HALF_WIDTH
FRIEZE_GROUPS: dict[str, FriezeGroup] = {
    "p1": FriezeGroup("p1", "∞∞", "hop", [identity()], _strip_rect(0.0, 1.0, -W, W)),
    "p11g": FriezeGroup("p11g", "∞x", "step", [identity(), glide_reflection(0.0, 0.5)],
                        _strip_rect(0.0, 1.0, 0.0, W)),
    "p1m1": FriezeGroup("p1m1", "*∞∞", "sidle", [identity(), reflection(math.pi / 2.0)],
                        _strip_rect(0.0, 0.5, -W, W)),
    "p2": FriezeGroup("p2", "22∞", "spinning hop", [identity(), rotation(math.pi)],
                      _strip_rect(0.0, 0.5, -W, W)),
    "p2mg": FriezeGroup("p2mg", "2*∞", "spinning sidle",
                        [identity(), reflection(math.pi / 2.0), glide_reflection(0.0, 0.5),
                         rotation(math.pi, (0.25, 0.0))],
                        _strip_rect(0.0, 0.5, 0.0, W)),
    "p11m": FriezeGroup("p11m", "∞*", "jump", [identity(), reflection(0.0)], _strip_rect(0.0, 1.0, 0.0, W)),
    "p2mm": FriezeGroup("p2mm", "*22∞", "spinning jump",
                        [identity(), reflection(math.pi / 2.0), reflection(0.0), rotation(math.pi)],
                        _strip_rect(0.0, 0.5, 0.0, W)),
}


def frieze_translations(n: int) -> list[Points]:
    """周期 1 の平行移動のベクトル (k, 0)（-n <= k <= n）の一覧を返す."""
    return [np.array([float(k), 0.0]) for k in range(-n, n + 1)]


def frieze_polygons(group: FriezeGroup, x_range: tuple[int, int]) -> list[tuple[Points, int]]:
    """フリーズ模様を構成するモチーフの像と、色分けの番号（線形部分の番号）の一覧を返す.

    x_range = (k0, k1) の範囲の周期 k について、平行移動 (k, 0) と群の各変換の
    合成をモチーフに作用させる。
    """
    motif = apply(place_motif(group.domain), MOTIF)
    classes = linear_classes(group.ops)
    result: list[tuple[Points, int]] = []
    for k in range(x_range[0], x_range[1] + 1):
        for g, c in zip(group.ops, classes):
            result.append((apply(compose(translation(float(k), 0.0), g), motif), c))
    return result


def main() -> None:
    """7 種類のフリーズ群について、変換の代表とその種類を表示する."""
    for group in FRIEZE_GROUPS.values():
        kinds = "、".join(classify(g) for g in group.ops)
        print(f"{group.name:5s} {group.orbifold:5s} {group.nickname:15s} {kinds}")


if __name__ == "__main__":
    main()
