"""ポアンカレ円板での双曲タイリングの計算をまとめた補助モジュール.

双曲平面の点を、単位円板 |z| < 1 の中の複素数 z で表す（ポアンカレ円板）。

* triangle_mirrors()    {p, q} タイリングの基本三角形を囲む 3 つの鏡（2 本の直線と 1 つの円）を求める
* invert()              円に関する鏡映（反転）
* mobius()              円板を円板に移すメビウス変換（双曲平面の等長変換）
* distance()            2 点間の双曲距離
* geodesic()            2 点を通る測地線（円弧）の点列
* fold()                点を基本三角形に折り畳み、使った鏡映の回数を数える
* render_tiling()       {p, q} タイリングを画素ごとに色を決めて描いた画像を返す
"""

import math

import numpy as np
from numpy.typing import NDArray

Complex = NDArray[np.complex128]
Floats = NDArray[np.float64]


def is_hyperbolic(p: int, q: int) -> bool:
    """{p, q} が双曲平面のタイリングになるか（(p - 2)(q - 2) > 4 か）を返す."""
    return (p - 2) * (q - 2) > 4


def triangle_mirrors(p: int, q: int) -> tuple[float, float]:
    """{p, q} タイリングの基本三角形の 3 つ目の鏡（円）の中心の x 座標 d と半径 r を返す.

    基本三角形は、原点で角 π/p、正 p 角形の頂点で角 π/q、辺の中点で角 π/2 をなす
    直角三角形である。3 つの鏡は次のとおり。

    * 鏡 1：実軸（y = 0）
    * 鏡 2：原点を通り、実軸と角 π/p をなす直線
    * 鏡 3：中心 (d, 0)、半径 r の円（単位円に直交する。正 p 角形の辺を含む）

    単位円に直交する条件 d² = r² + 1 と、鏡 2 とのなす角が π/q になる条件
    d sin(π/p) = r cos(π/q) から d と r が決まる。
    """
    if not is_hyperbolic(p, q):
        raise ValueError(f"{{{p}, {q}}} は双曲平面のタイリングではない")
    s = math.sin(math.pi / p)
    c = math.cos(math.pi / q)
    denominator = math.sqrt(c * c - s * s)
    return c / denominator, s / denominator


def invert(z: Complex, center: complex, radius: float) -> Complex:
    """中心 center、半径 radius の円に関する鏡映（反転） z ↦ center + radius² / conj(z - center) を返す."""
    result: Complex = (center + radius * radius / np.conj(z - center)).astype(np.complex128)
    return result


def mobius(z: Complex, a: complex) -> Complex:
    """原点を点 a に移す、円板を保つメビウス変換 z ↦ (z + a) / (1 + conj(a) z) を返す（|a| < 1）."""
    result: Complex = (z + a) / (1.0 + np.conj(a) * z)
    return result


def distance(z: complex, w: complex) -> float:
    """ポアンカレ円板での 2 点 z、w の双曲距離 2 artanh(|z - w| / |1 - conj(w) z|) を返す."""
    return 2.0 * math.atanh(abs(z - w) / abs(1.0 - w.conjugate() * z))


def geodesic(z: complex, w: complex, n: int = 100) -> Complex:
    """2 点 z、w を結ぶ測地線（単位円に直交する円の弧、または直径）の点列を返す.

    z を原点に移すメビウス変換で w を移すと、測地線は原点を通る直線になる。
    その線分を逆の変換で戻して求める。
    """
    w0 = complex((w - z) / (1.0 - z.conjugate() * w))
    t = np.linspace(0.0, 1.0, n)
    # 原点から w0 までの双曲的に等間隔な点（tanh で並べる）
    length = 2.0 * math.atanh(abs(w0))
    segment = np.tanh(t * length / 2.0) * (w0 / abs(w0)) if abs(w0) > 0 else np.zeros(n, dtype=complex)
    return mobius(segment.astype(np.complex128), z)


def fold(z: Complex, p: int, q: int, max_iter: int = 60) -> tuple[Complex, NDArray[np.int64]]:
    """点の配列 z を基本三角形の中へ折り畳み、折り畳んだ後の点と、使った鏡映の回数を返す.

    次の操作を、どの点も動かなくなるまで繰り返す。

    1. 偏角が 0〜2π/p の扇形に入るように回転する（回転は鏡映 2 回分なので回数に 2k を足す）
    2. 鏡 1（実軸）の下側にあれば、鏡 1 で鏡映する
    3. 鏡 2（角 π/p の直線）の外側にあれば、鏡 2 で鏡映する
    4. 鏡 3（円）の内側にあれば、鏡 3 で鏡映する（反転）
    """
    d, r = triangle_mirrors(p, q)
    sector = 2.0 * math.pi / p
    normal = np.exp(1j * (math.pi / p + math.pi / 2.0))  # 鏡 2 の法線（扇形の外向き）
    w = z.astype(np.complex128).copy()
    count = np.zeros(w.shape, dtype=np.int64)
    for _ in range(max_iter):
        # 1. 回転で扇形 [0, 2π/p) に入れる
        k = np.floor(np.angle(w) / sector)
        w = w * np.exp(-1j * k * sector)
        count += 2 * np.abs(k).astype(np.int64)
        # 2. 鏡 1 による鏡映
        below = w.imag < 0.0
        w = np.where(below, np.conj(w), w)
        count += below
        # 3. 鏡 2 による鏡映（法線方向の成分が正なら折り返す）
        side = (w * np.conj(normal)).real
        outside = side > 0.0
        w = np.where(outside, w - 2.0 * side * normal, w)
        count += outside
        # 4. 鏡 3（円）による鏡映
        inside = np.abs(w - d) < r
        w = np.where(inside, invert(w, d, r), w)
        count += inside
        if not (below.any() or outside.any() or inside.any()):
            break
    return w, count


def render_tiling(p: int, q: int, size: int = 600, a: complex = 0.0, mirrors: bool = False) -> Floats:
    """{p, q} タイリングをポアンカレ円板に描いた RGB 画像（形は (size, size, 3)、値は 0〜1）を返す.

    各画素の点にメビウス変換 mobius(z, a) を施してから基本三角形に折り畳む。
    鏡映の回数の偶奇で三角形を 2 色に塗り分け、鏡 3（正 p 角形の辺）の近くを
    濃い線にする。mirrors が True なら、鏡 1・鏡 2（基本三角形の残りの辺）も
    細い線で描く。円板の外は白にする。色と線の太さは WebGL デモ（hyperbolic.frag）と同じである。
    """
    xs = np.linspace(-1.0, 1.0, size)
    x, y = np.meshgrid(xs, -xs)
    z = (x + 1j * y).astype(np.complex128)
    disk = np.abs(z) < 1.0
    z = np.where(disk, z, 0.0)
    w, count = fold(mobius(z, a), p, q)
    d, r = triangle_mirrors(p, q)

    even = np.array([0.35, 0.62, 0.85])
    odd = np.array([0.95, 0.75, 0.40])
    image = np.where((count % 2 == 0)[..., None], even, odd)
    if mirrors:
        normal = np.exp(1j * (math.pi / p + math.pi / 2.0))
        mirror = np.minimum(np.abs(w.imag), np.abs((w * np.conj(normal)).real))
        image = np.where((mirror < 0.004)[..., None], 0.25, image)
    # 折り畳んだ後の点と鏡 3 との距離が小さい画素を線にする（双曲的にほぼ一定の太さになる）
    edge = np.abs(np.abs(w - d) - r) < 0.012
    image = np.where(edge[..., None], 0.1, image)
    image = np.where(disk[..., None], image, 1.0)
    result: Floats = image
    return result


def main() -> None:
    """{7, 3} の基本三角形の鏡と、角の大きさを確かめて表示する."""
    p, q = 7, 3
    d, r = triangle_mirrors(p, q)
    print(f"{{{p}, {q}}}: 鏡 3 の中心 d = {d:.6f}, 半径 r = {r:.6f}, d^2 - r^2 = {d * d - r * r:.6f}")
    # 鏡 2（角 π/p の直線）と鏡 3（円）の交点のうち、原点に近いほうを求めて、なす角を測る
    u = complex(math.cos(math.pi / p), math.sin(math.pi / p))
    # |t u - d|^2 = r^2 を t について解く
    b = -2.0 * d * u.real
    c = d * d - r * r
    t = (-b - math.sqrt(b * b - 4.0 * c)) / 2.0
    vertex = t * u
    radius_dir = (vertex - d) / abs(vertex - d)
    tangent = radius_dir * 1j
    angle = math.acos(abs((tangent * u.conjugate()).real))
    print(f"鏡 2 と鏡 3 のなす角 = {math.degrees(angle):.4f}°（π/q = {180.0 / q:.4f}°）")


if __name__ == "__main__":
    main()
