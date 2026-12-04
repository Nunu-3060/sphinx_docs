"""第 15 章：画像の自己相関を FFT で求め、模様の格子と回転の対称性を調べる.

画像 f の自己相関 A(s) = Σ_x f(x) f(x + s) は、ずらし量 s の関数である。
模様が平行移動 t で不変なら A(t) は A(0) と同じ大きさの山になり、
模様が回転 R（と平行移動）で不変なら A(Rs) = A(s) となる。自己相関は
回転の中心がどこにあっても原点のまわりで同じ対称性を持つので、
画像の中で回転の中心を探さなくても、回転の対称性を調べられる。

自己相関は、ウィーナー・ヒンチンの定理により、フーリエ変換の絶対値の 2 乗
（パワースペクトル）を逆フーリエ変換して求める。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray
from scipy import ndimage

import farris
import plot_utils

Floats = NDArray[np.float64]


def make_test_image(group: str, size: int = 256, periods: int = 4, noise: float = 0.3,
                    seed: int = 1) -> Floats:
    """壁紙群 group の模様（Farris の手法の関数の実部）に雑音を加えた濃淡画像を返す.

    画像の幅に格子の周期がちょうど periods 個入るようにする（正方格子の場合）。
    """
    xs = np.arange(size) / size * periods
    x, y = np.meshgrid(xs, xs)
    z = (x + 1j * y).astype(np.complex128)
    terms = [(1.0, 1, 0), (0.6 + 0.4j, 2, 1)] if group in ("p4", "p4m") else [(1.0, 1, 0), (0.6 + 0.4j, 3, 1)]
    image = farris.wallpaper(z, group, terms).real
    rng = np.random.default_rng(seed)
    result: Floats = image + noise * rng.standard_normal(image.shape)
    return result


def autocorrelation(image: Floats) -> Floats:
    """画像の自己相関を FFT で求め、ずらし量 0 が中央に来るように並べ替えて返す（最大値で正規化する）."""
    f = image - image.mean()
    spectrum = np.fft.fft2(f)
    corr = np.fft.ifft2(np.abs(spectrum) ** 2).real
    corr = np.fft.fftshift(corr)
    result: Floats = corr / corr.max()
    return result


def rotation_score(corr: Floats, degrees: float, radius: int = 60) -> float:
    """自己相関を中央のまわりに degrees 度回転させたものと元との相関係数を返す（中央の円の内側だけを比べる）."""
    rotated = ndimage.rotate(corr, degrees, reshape=False, order=1)
    n = corr.shape[0]
    yy, xx = np.mgrid[:n, :n]
    mask = (xx - n / 2) ** 2 + (yy - n / 2) ** 2 < radius ** 2
    a = corr[mask] - corr[mask].mean()
    b = rotated[mask] - rotated[mask].mean()
    return float(np.dot(a, b) / math.sqrt(np.dot(a, a) * np.dot(b, b)))


ANGLES = (60.0, 90.0, 120.0, 180.0)


def create_figure() -> Figure:
    """p4 と p6 の画像、パワースペクトル、自己相関を並べた図を返す."""
    fig, axes = plt.subplots(2, 3, figsize=(10.0, 6.8))
    for row, group in enumerate(("p4", "p6")):
        image = make_test_image(group)
        spectrum = np.fft.fftshift(np.abs(np.fft.fft2(image - image.mean())))
        corr = autocorrelation(image)
        n = image.shape[0]
        panels = [(image, f"{group} の模様（雑音を加えたもの）"),
                  (np.log1p(spectrum)[n // 2 - 32:n // 2 + 32, n // 2 - 32:n // 2 + 32], "パワースペクトル（中央部）"),
                  (corr[n // 2 - 64:n // 2 + 64, n // 2 - 64:n // 2 + 64], "自己相関（中央部）")]
        for ax, (data, title) in zip(axes[row], panels):
            ax.imshow(data, cmap="gray", origin="lower")
            ax.set_title(title, fontsize=10)
            ax.axis("off")
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を保存する."""
    plot_utils.save_figure(create_figure(), images / "ch15_detect.png", dpi=100)


def main() -> None:
    """p4 と p6 の模様について、自己相関の回転に対する相関係数を表示する."""
    plot_utils.setup_font()
    print("群   " + "  ".join(f"{a:5.0f}°" for a in ANGLES))
    for group in ("p4", "p6"):
        corr = autocorrelation(make_test_image(group))
        scores = [rotation_score(corr, a) for a in ANGLES]
        print(f"{group:4} " + "  ".join(f"{s:6.3f}" for s in scores))
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
