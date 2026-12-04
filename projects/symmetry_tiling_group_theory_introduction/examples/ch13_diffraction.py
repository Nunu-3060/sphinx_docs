"""ペンローズタイリングの頂点に原子を置いたときの回折像を、2 次元フーリエ変換で計算する（第 13 章）.

結晶に X 線や電子線を当てると、原子の配置のフーリエ変換の大きさ（の 2 乗）に
対応する回折像が得られる。周期的な配置なら格子の対称性（2・3・4・6 回）を持つ
鋭い点の並びになる。ペンローズタイリングの頂点の配置は周期的ではないが、
10 回対称の鋭い点の並びが現れる。これが準結晶の回折像の特徴である。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray

import plot_utils
from penrose import PHI, generations, triangle_points

# 回折像を計算する波数ベクトル k の格子の点の数（1 辺）
SIZE = 361


def penrose_vertices(level: int = 7, radius: float = 0.9) -> NDArray[np.float64]:
    """分割を level 回行ったペンローズタイリングの、半径 radius 以内の頂点の座標を返す.

    座標は、菱形の辺の長さが 1 になるように拡大して返す。
    """
    points = np.vstack([triangle_points(t) for t in generations(level)[-1]])
    points = np.unique(np.round(points, 9), axis=0)
    points = points[np.linalg.norm(points, axis=1) < radius]
    edge = PHI ** (-level)  # level 回の分割で辺の長さは 1/φ 倍ずつになる
    result: NDArray[np.float64] = points / edge
    return result


def diffraction_image(points: NDArray[np.float64], k_max: float = 9.0, size: int = SIZE) -> NDArray[np.float64]:
    """点の配置の回折像 I(k) = |Σ_j w_j exp(-i k·x_j)|^2 の対数を、-k_max〜k_max の範囲で返す.

    各点にはガウス関数の重み w_j を掛け、配置の端の影響（縞模様）を弱める。
    """
    k = np.linspace(-k_max, k_max, size)
    kx, ky = np.meshgrid(k, k)
    scale = np.abs(points).max()
    weight = np.exp(-np.sum(points ** 2, axis=1) / (2.0 * (0.4 * scale) ** 2))
    amplitude = np.zeros(kx.shape, dtype=complex)
    for start in range(0, len(points), 200):  # メモリを節約するため、点を 200 個ずつ足し合わせる
        p = points[start:start + 200]
        w = weight[start:start + 200]
        phase = np.multiply.outer(kx, p[:, 0]) + np.multiply.outer(ky, p[:, 1])
        amplitude += np.sum(w * np.exp(-1j * phase), axis=-1)
    intensity = np.abs(amplitude) ** 2
    result: NDArray[np.float64] = np.log10(intensity / intensity.max() + 1e-6)
    return result


def create_figure() -> Figure:
    """頂点の配置と回折像を並べた図を作る."""
    points = penrose_vertices()
    spectrum = diffraction_image(points)
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 4.0))
    axes[0].plot(points[:, 0], points[:, 1], ".", color=plot_utils.PALETTE[0], markersize=1.2)
    plot_utils.setup_plane(axes[0], (-8.0, 8.0), (-8.0, 8.0), title="頂点の配置（中心付近）")
    axes[1].imshow(spectrum, cmap="gray_r", origin="lower", vmin=-3.0, vmax=0.0)
    axes[1].set_title("回折像（10 回対称）")
    axes[1].axis("off")
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を作る."""
    plot_utils.save_figure(create_figure(), images / "ch13_diffraction.png", dpi=110)


def main() -> None:
    """回折像の図を表示する."""
    points = penrose_vertices()
    print(f"頂点の数: {len(points)}")
    plot_utils.setup_font()
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
