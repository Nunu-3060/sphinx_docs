"""2×2 行列による平面の線形変換と固有ベクトル.

目的:
    行列が平面をどう変形するかを、格子と単位円の像で見る。
    固有ベクトルの方向だけは、変換しても向き (直線) が変わらないことを確かめる。

方法:
    行列 A = [[2, 1], [1, 2]] の固有値と固有ベクトルを numpy.linalg.eig で求める。
    格子・単位円・単位正方形と、いくつかのベクトル v とその像 Av を矢印で描く。
    固有ベクトル方向の矢印は、像も同じ直線上にあり、長さが固有値倍になる。

実行方法:
    python ch07_linear_map.py          # 結果を表示し、図をウィンドウに表示する
    python ch07_linear_map.py --save   # 図を ch07_linear_map.png に保存する

関連する章:
    第 7 章 線形代数
"""

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.axes import Axes

from plot_utils import parse_save_flag, show_or_save

Array = npt.NDArray[np.float64]

A: Array = np.array([[2.0, 1.0], [1.0, 2.0]])


def real_eig(matrix: Array) -> tuple[Array, Array]:
    """numpy.linalg.eig で固有値・固有ベクトルを求め、実数であることを確かめて実数の配列で返す."""
    eigenvalues, eigenvectors = np.linalg.eig(matrix)
    assert np.allclose(np.imag(eigenvalues), 0) and np.allclose(np.imag(eigenvectors), 0)
    return np.real(eigenvalues).astype(np.float64), np.real(eigenvectors).astype(np.float64)


def draw_grid(ax: Axes, matrix: Array, color: str) -> None:
    """格子線 x = k, y = k (k = -2, ..., 2) を matrix で移した像を描く."""
    t = np.linspace(-2, 2, 50)
    for k in range(-2, 3):
        for line in (np.vstack([np.full_like(t, k), t]), np.vstack([t, np.full_like(t, k)])):
            image = matrix @ line
            ax.plot(image[0], image[1], color=color, linewidth=0.6, alpha=0.6)


def draw_shapes(ax: Axes, matrix: Array, title: str) -> None:
    """格子・単位円・単位正方形を matrix で移した像と、ベクトルの矢印を描く."""
    draw_grid(ax, matrix, 'darkgray')
    theta = np.linspace(0, 2 * np.pi, 200)
    circle = matrix @ np.vstack([np.cos(theta), np.sin(theta)])
    ax.plot(circle[0], circle[1], color='tab:blue', linewidth=1.5)
    square = matrix @ np.array([[0, 1, 1, 0, 0], [0, 0, 1, 1, 0]], dtype=float)
    ax.fill(square[0], square[1], color='tab:orange', alpha=0.3)

    _, eigenvectors = real_eig(A)
    others = [np.array([1.0, 0.0]), np.array([0.0, 1.0])]
    for v in others:
        w = matrix @ v
        ax.annotate('', xy=(w[0], w[1]), xytext=(0, 0),
                    arrowprops={'arrowstyle': '-|>', 'color': 'tab:gray', 'linewidth': 1.5})
    for i in range(2):
        v = eigenvectors[:, i]
        w = matrix @ v
        ax.annotate('', xy=(w[0], w[1]), xytext=(0, 0),
                    arrowprops={'arrowstyle': '-|>', 'color': 'tab:red', 'linewidth': 2.2})
        direction = 4 * v
        ax.plot([-direction[0], direction[0]], [-direction[1], direction[1]], color='tab:red', linestyle=':',
                linewidth=1)
    ax.set_xlim(-3.5, 3.5)
    ax.set_ylim(-3.5, 3.5)
    ax.set_aspect('equal')
    ax.axhline(0, color='black', linewidth=0.6)
    ax.axvline(0, color='black', linewidth=0.6)
    ax.set_title(title)


def main() -> None:
    save = parse_save_flag('2×2 行列による線形変換と固有ベクトルを描く')
    eigenvalues, eigenvectors = real_eig(A)
    print('A =')
    print(A)
    for i in range(2):
        v = eigenvectors[:, i]
        print(f'固有値 {eigenvalues[i]:.4f}, 固有ベクトル {np.round(v, 4)}, A v = {np.round(A @ v, 4)}')
    print(f'det A = {np.linalg.det(A):.4f}（= 固有値の積 {np.prod(eigenvalues):.4f}）')
    e1 = np.array([1.0, 0.0])
    print(f'固有ベクトルでない例: e1 = {e1}, A e1 = {A @ e1}（向きが変わる）')

    fig, axes = plt.subplots(1, 2, figsize=(10, 5.4))
    draw_shapes(axes[0], np.eye(2), '変換前（単位円・単位正方形・格子）')
    draw_shapes(axes[1], A, '変換後 $A = [[2, 1], [1, 2]]$')
    fig.text(0.5, 0.02, '赤：固有ベクトル（像も点線の直線上にとどまる）　灰：$\\mathbf{e}_1, \\mathbf{e}_2$（像は向きが変わる）',
             ha='center', fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
