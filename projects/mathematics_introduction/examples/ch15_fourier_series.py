"""矩形波のフーリエ級数とギブズ現象.

目的:
    不連続な関数でも三角関数の和で近似できること、ただし不連続点の近くには
    項数を増やしても消えない約 9 % の行き過ぎ (ギブズ現象) が残ることを確かめる。
方法:
    周期 2π で、0 < x < π で 1、-π < x < 0 で -1 をとる矩形波のフーリエ級数
    (4/π) Σ sin((2k-1)x) / (2k-1) の部分和を描く。部分和の最大値から行き過ぎの量を測る。
    フーリエ係数は内積 (積分) を数値計算して求め、理論値 4/(πn) と比べる。
実行方法:
    python ch15_fourier_series.py          # 図をウィンドウに表示する
    python ch15_fourier_series.py --save   # 図を ch15_fourier_series.png に保存する
関連する章:
    第 15 章 関数解析とフーリエ解析
"""

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

from plot_utils import parse_save_flag, show_or_save

FloatArray = npt.NDArray[np.float64]


def square_wave(x: FloatArray) -> FloatArray:
    """周期 2π の矩形波 (0 < x < π で 1、-π < x < 0 で -1)."""
    return np.sign(np.sin(x))


def fourier_coefficient(n: int, samples: int = 200000) -> float:
    """矩形波の sin(nx) の係数 b_n = (1/π) ∫ f(x) sin(nx) dx を中点則で数値計算する."""
    dx = 2 * np.pi / samples
    x = np.linspace(-np.pi + dx / 2, np.pi - dx / 2, samples)  # 各小区間の中点
    return float(np.sum(square_wave(x) * np.sin(n * x)) * dx / np.pi)


def partial_sum(x: FloatArray, terms: int) -> FloatArray:
    """矩形波のフーリエ級数の、奇数次の項を terms 個足した部分和."""
    result = np.zeros_like(x)
    for k in range(1, terms + 1):
        n = 2 * k - 1
        result += 4 / np.pi * np.sin(n * x) / n
    return result


def main() -> None:
    save = parse_save_flag('矩形波のフーリエ級数とギブズ現象')

    print('フーリエ係数 b_n（数値積分と理論値 4/(πn)、n が偶数なら 0）')
    for n in range(1, 7):
        theory = 4 / (np.pi * n) if n % 2 == 1 else 0.0
        value = fourier_coefficient(n)
        value = 0.0 if abs(value) < 1e-12 else value  # 丸め誤差による -0.000000 の表示を避ける
        print(f'n = {n}: 数値 {value:+.6f}, 理論 {theory:+.6f}')

    print('部分和の最大値と行き過ぎ（跳びの幅 2 に対する割合）')
    for terms in (1, 3, 9, 49, 199, 999):
        x_fine = np.linspace(1e-9, np.pi / terms, 20001)  # 最大値は x = π/(2 × 項数) の近くにある
        peak = float(np.max(partial_sum(x_fine, terms)))
        overshoot = (peak - 1) / 2
        print(f'項数 {terms:>4}: 最大値 {peak:.5f}, 行き過ぎ {overshoot * 100:.3f} %')

    x = np.linspace(-np.pi, np.pi, 4001)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
    ax1.plot(x, square_wave(x), color='black', lw=2.5, label='矩形波')
    for ax in (ax1, ax2):
        for terms in (1, 3, 9, 49):
            ax.plot(x, partial_sum(x, terms), lw=1.2, label=f'{terms} 項')
        ax.set_xlabel('$x$')
    ax1.set_title('矩形波のフーリエ級数の部分和')
    ax1.legend(loc='upper left', fontsize=9)
    ax2.plot(x, square_wave(x), color='black', lw=2.5)
    ax2.axhline(1.179, color='gray', ls='--', lw=1, label='約 1.179（ギブズ現象）')
    ax2.set_xlim(-0.1, 0.8)
    ax2.set_ylim(0.6, 1.3)
    ax2.set_title('不連続点 $x = 0$ の近くの拡大')
    ax2.legend(loc='lower right', fontsize=9)
    fig.tight_layout()
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
