"""第 11 章 位相幾何学の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # type: ignore[import-untyped]
from mpl_toolkits.mplot3d.axes3d import Axes3D  # type: ignore[import-untyped]
from scipy.spatial import ConvexHull

from figures import common  # noqa: F401

Array = npt.NDArray[np.float64]

PHI = (1 + np.sqrt(5)) / 2


def signed_permutations(base: list[tuple[float, float, float]]) -> Array:
    """座標の符号をすべて変えた点を集める (重複は除く)."""
    points: set[tuple[float, float, float]] = set()
    for x, y, z in base:
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    points.add((round(sx * x, 9), round(sy * y, 9), round(sz * z, 9)))
    return np.array(sorted(points), dtype=np.float64)


def cyclic(x: float, y: float, z: float) -> list[tuple[float, float, float]]:
    """(x, y, z) とその巡回置換."""
    return [(x, y, z), (y, z, x), (z, x, y)]


def platonic_solids() -> dict[str, Array]:
    """5 つの正多面体の頂点座標."""
    return {
        '正四面体': np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], dtype=np.float64),
        '立方体': signed_permutations([(1, 1, 1)]),
        '正八面体': signed_permutations(cyclic(1, 0, 0)),
        '正十二面体': signed_permutations([(1, 1, 1)] + cyclic(0, 1 / PHI, PHI)),
        '正二十面体': signed_permutations(cyclic(0, 1, PHI)),
    }


def faces_of(points: Array) -> list[Array]:
    """凸多面体の面 (頂点を周回順に並べた配列) のリストを返す.

    凸包の三角形分割のうち、同じ平面上にある三角形をまとめて 1 つの面とする。
    """
    hull = ConvexHull(points)
    planes: dict[tuple[float, ...], set[int]] = {}
    for simplex, eq in zip(hull.simplices, hull.equations):
        key = tuple(np.round(eq, 6))
        planes.setdefault(key, set()).update(int(i) for i in simplex)
    faces = []
    for key, idx in planes.items():
        normal = np.array(key[:3])
        pts = points[sorted(idx)]
        center = pts.mean(axis=0)
        e1 = pts[0] - center
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(normal, e1)
        angles = np.arctan2((pts - center) @ e2, (pts - center) @ e1)
        faces.append(pts[np.argsort(angles)])
    return faces


def count_vef(points: Array, faces: list[Array]) -> tuple[int, int, int]:
    """頂点・辺・面の数を数える (辺は面の周の辺を重複なく数える)."""
    index = {tuple(np.round(p, 9)): k for k, p in enumerate(points)}
    edges: set[tuple[int, int]] = set()
    for face in faces:
        ids = [index[tuple(np.round(p, 9))] for p in face]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            edges.add((min(a, b), max(a, b)))
    return len(points), len(edges), len(faces)


def polyhedra() -> Figure:
    """正多面体の V, E, F と V - E + F."""
    fig = plt.figure(figsize=(13, 4.4))
    for k, (name, points) in enumerate(platonic_solids().items()):
        ax = fig.add_subplot(1, 5, k + 1, projection='3d')
        assert isinstance(ax, Axes3D)
        faces = faces_of(points)
        v, e, f = count_vef(points, faces)
        ax.add_collection3d(Poly3DCollection(faces, facecolor='#aec7e8', edgecolor='#1f4e79',
                                             linewidth=1.2, alpha=0.85))
        r = float(np.abs(points).max())
        for setter in (ax.set_xlim, ax.set_ylim, ax.set_zlim):
            setter(-r, r)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=18, azim=30)
        ax.axis('off')
        ax.set_title(name, fontsize=14, y=1.0)
        ax.text2D(0.5, -0.08, f'V = {v},  E = {e},  F = {f}\nV − E + F = {v - e + f}',
                  transform=ax.transAxes, ha='center', va='top', fontsize=12)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.2, wspace=0.05)
    return fig


def surfaces() -> Figure:
    """トーラスとメビウスの帯."""
    fig = plt.figure(figsize=(11, 5))
    ax1 = fig.add_subplot(1, 2, 1, projection='3d')
    assert isinstance(ax1, Axes3D)
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 80), np.linspace(0, 2 * np.pi, 40))
    big, small = 2.0, 0.8
    ax1.plot_surface((big + small * np.cos(v)) * np.cos(u), (big + small * np.cos(v)) * np.sin(u),
                     small * np.sin(v), cmap='viridis', edgecolor='k', linewidth=0.15, alpha=0.9)
    ax1.set_zlim(-2, 2)
    ax1.set_xlim(-2.8, 2.8)
    ax1.set_ylim(-2.8, 2.8)
    ax1.set_box_aspect((1, 1, 0.75))
    ax1.view_init(elev=35, azim=30)
    ax1.axis('off')
    ax1.set_title('トーラス（種数 1、オイラー標数 0）', fontsize=13)

    ax2 = fig.add_subplot(1, 2, 2, projection='3d')
    assert isinstance(ax2, Axes3D)
    s, w = np.meshgrid(np.linspace(0, 2 * np.pi, 120), np.linspace(-0.5, 0.5, 12))
    radius = 1 + w * np.cos(s / 2)  # 1 周する間に帯が半回転 (180°) ねじれる
    ax2.plot_surface(radius * np.cos(s), radius * np.sin(s), w * np.sin(s / 2),
                     cmap='plasma', edgecolor='k', linewidth=0.15, alpha=0.9)
    ax2.set_xlim(-1.3, 1.3)
    ax2.set_ylim(-1.3, 1.3)
    ax2.set_zlim(-1.0, 1.0)
    ax2.set_box_aspect((1, 1, 0.75))
    ax2.view_init(elev=35, azim=-60)
    ax2.axis('off')
    ax2.set_title('メビウスの帯（表裏の区別がない：向き付け不可能）', fontsize=13)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.92, bottom=0.0, wspace=0.0)
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch11_polyhedra': polyhedra,
    'ch11_surfaces': surfaces,
}
