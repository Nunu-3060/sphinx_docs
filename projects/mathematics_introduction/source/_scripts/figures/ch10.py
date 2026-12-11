"""第 10 章 幾何学の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.axes3d import Axes3D  # type: ignore[import-untyped]

from figures import common  # noqa: F401

Array = npt.NDArray[np.float64]

TRIANGLE_COLOR = '#1f77b4'
FILL_COLOR = '#aec7e8'


# ---------------------------------------------------------------- ポアンカレ円板の測地線

def circumcenter(a: complex, b: complex, c: complex) -> complex:
    """3 点 a, b, c を通る円の中心を返す."""
    d = 2 * (a.real * (b.imag - c.imag) + b.real * (c.imag - a.imag) + c.real * (a.imag - b.imag))
    ux = (abs(a) ** 2 * (b.imag - c.imag) + abs(b) ** 2 * (c.imag - a.imag) + abs(c) ** 2 * (a.imag - b.imag)) / d
    uy = (abs(a) ** 2 * (c.real - b.real) + abs(b) ** 2 * (a.real - c.real) + abs(c) ** 2 * (b.real - a.real)) / d
    return complex(ux, uy)


def geodesic_circle(p: complex, q: complex) -> complex | None:
    """円板内の 2 点 p, q を通る測地線が円弧ならその中心を、直径なら None を返す.

    測地線は境界の単位円に直交する円 (または直径) である。p を通り単位円に直交する円は
    p の反転 p / |p|² も通るので、p, q, p / |p|² の 3 点を通る円を求めればよい。
    """
    if abs(p.real * q.imag - p.imag * q.real) < 1e-12:
        return None  # p, q, 原点が一直線上: 直径
    base = p if abs(p) > 1e-9 else q
    return circumcenter(p, q, base / abs(base) ** 2)


def geodesic_segment(p: complex, q: complex, num: int = 200) -> Array:
    """p から q までの測地線分上の点列 (2 × num の配列) を返す."""
    center = geodesic_circle(p, q)
    if center is None:
        t = np.linspace(0.0, 1.0, num)
        z = p + (q - p) * t
    else:
        a0 = np.angle(p - center)
        a1 = np.angle(q - center)
        delta = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi  # 短いほうの弧 (円板内の弧は 180° 未満)
        z = center + abs(p - center) * np.exp(1j * (a0 + delta * np.linspace(0.0, 1.0, num)))
    return np.vstack([z.real, z.imag])


def ideal_geodesic(alpha: float, beta: float, num: int = 300) -> Array:
    """境界上の 2 点 e^{iα}, e^{iβ} を結ぶ測地線 (円板内の部分) の点列を返す.

    両端の中央の方向 m、両端の角の差の半分を h とすると、測地線は中心 e^{im} / cos h、
    半径 |tan h| の円の円板内の部分である (h = 90° のときは直径)。
    """
    a, b = np.exp(1j * alpha), np.exp(1j * beta)
    h = ((beta - alpha) % (2 * np.pi)) / 2
    if abs(np.cos(h)) < 1e-9:
        t = np.linspace(0.0, 1.0, num)
        z = a + (b - a) * t
    else:
        center = np.exp(1j * (alpha + h)) / np.cos(h)
        a0, a1 = np.angle(a - center), np.angle(b - center)
        delta = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
        z = center + abs(a - center) * np.exp(1j * (a0 + delta * np.linspace(0.0, 1.0, num)))
    return np.vstack([z.real, z.imag])


def tangent(p: complex, q: complex) -> complex:
    """p から q へ向かう測地線の、p における単位接ベクトル."""
    center = geodesic_circle(p, q)
    if center is None:
        v = q - p
    else:
        v = (p - center) * 1j
        if (v.conjugate() * (q - p)).real < 0:
            v = -v
    return v / abs(v)


def vertex_angle(p: complex, q: complex, r: complex) -> float:
    """頂点 p で、測地線 pq と pr がなす角 (度)."""
    u, v = tangent(p, q), tangent(p, r)
    return float(np.degrees(np.arccos(np.clip((u.conjugate() * v).real, -1.0, 1.0))))


def mobius(z: complex | npt.NDArray[np.complex128], a: complex) -> npt.NDArray[np.complex128]:
    """原点を a に移す円板の等長変換 z ↦ (z + a) / (1 + ā z)."""
    return np.asarray((z + a) / (1 + np.conj(a) * z), dtype=np.complex128)


def draw_disk(ax: Axes) -> None:
    """ポアンカレ円板の境界を描き、軸を整える."""
    theta = np.linspace(0, 2 * np.pi, 400)
    ax.fill(np.cos(theta), np.sin(theta), color='#f4f4f4', zorder=0)
    ax.plot(np.cos(theta), np.sin(theta), color='black', linewidth=1.2)
    ax.set_aspect('equal')
    ax.set_xlim(-1.08, 1.08)
    ax.set_ylim(-1.08, 1.08)
    ax.axis('off')


# ---------------------------------------------------------------- 三角形の 3 パネル図

def mark_angle(ax: Axes, vertex: Array, centroid: Array, degrees: float, scale: float = 0.17) -> None:
    """頂点の内側 (重心の方向) に角度の値を書く."""
    pos = vertex + scale * (centroid - vertex) / np.linalg.norm(centroid - vertex)
    ax.text(pos[0], pos[1], f'{degrees:.1f}°', ha='center', va='center', fontsize=11)


def plane_panel(ax: Axes) -> None:
    """平面の三角形."""
    pts = np.array([[0.0, 0.0], [1.0, 0.0], [0.3, 0.8]])
    ax.fill(pts[:, 0], pts[:, 1], color=FILL_COLOR, alpha=0.6)
    ax.plot(*np.vstack([pts, pts[:1]]).T, color=TRIANGLE_COLOR, linewidth=2)
    centroid = pts.mean(axis=0)
    total = 0.0
    for i in range(3):
        p, q, r = pts[i], pts[(i + 1) % 3], pts[(i + 2) % 3]
        u, v = q - p, r - p
        ang = float(np.degrees(np.arccos(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))))
        total += ang
        mark_angle(ax, p, centroid, ang, 0.16)
    ax.set_aspect('equal')
    ax.set_xlim(-0.15, 1.15)
    ax.set_ylim(-0.25, 1.0)
    ax.axis('off')
    ax.set_title(f'平面（曲率 0）\n内角の和 = {total:.0f}°', fontsize=13)


def sphere_panel(ax: Axes3D) -> None:
    """球面の三角形 (北極と赤道上の 2 点を結ぶ、3 つの角が直角の三角形)."""
    ax.computed_zorder = False
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 60), np.linspace(0, np.pi, 30))
    ax.plot_surface(np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v),
                    color='#dddddd', alpha=0.25, linewidth=0, shade=False)
    ax.plot_wireframe(np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v),
                      color='gray', linewidth=0.3, alpha=0.4, rstride=5, cstride=5)
    corners = np.eye(3)
    s, t = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 30))
    edge = (1 - t)[..., None] * corners[1] + t[..., None] * corners[2]
    patch = (1 - s)[..., None] * corners[0] + s[..., None] * edge
    patch /= np.linalg.norm(patch, axis=-1, keepdims=True)
    ax.plot_surface(patch[..., 0], patch[..., 1], patch[..., 2], color=FILL_COLOR, alpha=0.8,
                    linewidth=0, shade=False)
    w = np.linspace(0, np.pi / 2, 100)
    for i in range(3):
        a, b = corners[i], corners[(i + 1) % 3]
        arc = np.outer(np.cos(w), a) + np.outer(np.sin(w), b)  # 大円の 4 分の 1
        ax.plot(arc[:, 0], arc[:, 1], arc[:, 2], color=TRIANGLE_COLOR, linewidth=2.5)
    for i in range(3):
        pos = 0.85 * corners[i] + 0.22 * (np.ones(3) - corners[i]) / np.sqrt(2)
        pos = 1.03 * pos / np.linalg.norm(pos)
        ax.text(pos[0], pos[1], pos[2], '90°', fontsize=11, ha='center', va='center', zorder=10)
    ax.view_init(elev=22, azim=40)
    ax.set_box_aspect((1, 1, 1))
    lim = 0.75
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-lim, lim)
    ax.axis('off')
    ax.set_title('球面（正の曲率）\n内角の和 = 270° > 180°', fontsize=13)


def hyperbolic_panel(ax: Axes) -> None:
    """ポアンカレ円板の三角形."""
    draw_disk(ax)
    vertices = [complex(-0.62, -0.42), complex(0.7, -0.38), complex(-0.02, 0.74)]
    region: list[Array] = []
    total = 0.0
    centroid = np.mean([[z.real, z.imag] for z in vertices], axis=0)
    for i in range(3):
        p, q, r = vertices[i], vertices[(i + 1) % 3], vertices[(i + 2) % 3]
        seg = geodesic_segment(p, q)
        region.append(seg)
        ax.plot(seg[0], seg[1], color=TRIANGLE_COLOR, linewidth=2)
        ang = vertex_angle(p, q, r)
        total += ang
        mark_angle(ax, np.array([p.real, p.imag]), centroid, ang, 0.36)
    boundary = np.hstack(region)
    ax.fill(boundary[0], boundary[1], color=FILL_COLOR, alpha=0.6)
    ax.set_title(f'双曲平面（負の曲率、ポアンカレ円板）\n内角の和 = {total:.1f}° < 180°', fontsize=13)


def triangles() -> Figure:
    """平面・球面・双曲平面の三角形と内角の和."""
    fig = plt.figure(figsize=(13, 4.8))
    plane_panel(fig.add_subplot(1, 3, 1))
    ax3d = fig.add_subplot(1, 3, 2, projection='3d')
    assert isinstance(ax3d, Axes3D)
    sphere_panel(ax3d)
    hyperbolic_panel(fig.add_subplot(1, 3, 3))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.03, wspace=0.08)
    return fig


# ---------------------------------------------------------------- 平行線が複数ある図

def in_arc(theta: float, start: float, end: float) -> bool:
    """角 theta が start から end への (反時計回りの) 弧の内側にあるか."""
    return (theta - start) % (2 * np.pi) < (end - start) % (2 * np.pi)


def poincare_disk() -> Figure:
    """ポアンカレ円板で、点 P を通り直線 ℓ と交わらない測地線が無数にあることを示す."""
    fig, ax = plt.subplots(figsize=(6.4, 6.4))
    draw_disk(ax)
    start, end = np.radians(-50.0), np.radians(50.0)  # ℓ の両端 (境界上の点)
    line = ideal_geodesic(start, end)
    ax.plot(line[0], line[1], color='#d62728', linewidth=2.8)
    ax.text(0.62, 0.0, 'ℓ', color='#d62728', fontsize=18, ha='center', va='center')

    point = complex(-0.3, 0.12)
    # P を通る測地線は、原点を通る直径を等長変換で移したもの。方向 φ の直径の両端の行き先を調べる。
    phis = np.linspace(0, np.pi, 3601)
    ends = [np.angle(mobius(np.exp(1j * phi) * np.array([1, -1]), point)) for phi in phis]
    parallel = np.array([not (in_arc(float(a), start, end) or in_arc(float(b), start, end)) for a, b in ends])
    idx = np.flatnonzero(parallel)
    # 交わらない方向は連続した区間をなす。その両端が極限平行線。
    first, last = idx[0], idx[-1]
    if last - first + 1 != len(idx):  # 区間が φ = 0 をまたぐ場合
        gaps = np.flatnonzero(np.diff(idx) > 1)
        first, last = idx[gaps[0] + 1], idx[gaps[0]]
    span = (last - first) % len(phis)
    choices = [first + span * k // 4 for k in range(5)]
    for k, j in enumerate(choices):
        a, b = ends[j % len(phis)]
        geo = ideal_geodesic(float(a), float(b))
        limiting = k in (0, 4)
        ax.plot(geo[0], geo[1], color='#1f77b4', linewidth=2.2 if limiting else 1.6,
                linestyle='-' if limiting else (0, (5, 2)))
    for phi in (np.radians(-15.0), np.radians(12.0)):
        a, b = np.angle(mobius(np.exp(1j * phi) * np.array([1, -1]), point))
        geo = ideal_geodesic(float(a), float(b))
        ax.plot(geo[0], geo[1], color='gray', linewidth=1.0, linestyle=':')
    ax.plot(point.real, point.imag, 'o', color='black', markersize=7, zorder=5)
    ax.text(point.real - 0.07, point.imag + 0.07, 'P', fontsize=16, ha='center', va='center')
    for theta in (start, end):
        ax.plot(np.cos(theta), np.sin(theta), 'o', color='#d62728', markersize=6)
    ax.plot([], [], color='#1f77b4', linewidth=2.2, label='極限平行線（ℓ と境界上の同じ点に向かう）')
    ax.plot([], [], color='#1f77b4', linewidth=1.6, linestyle=(0, (5, 2)), label='ℓ と交わらない測地線')
    ax.plot([], [], color='gray', linewidth=1.0, linestyle=':', label='ℓ と交わる測地線')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 0.0), fontsize=10, frameon=False)
    ax.set_title('ポアンカレ円板：P を通り ℓ と交わらない「直線」は無数にある', fontsize=12)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.93, bottom=0.17)
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch10_triangles': triangles,
    'ch10_poincare_disk': poincare_disk,
}
