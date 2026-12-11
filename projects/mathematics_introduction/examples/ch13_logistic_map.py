"""ロジスティック写像の分岐図と初期値鋭敏性.

目的:
    単純な規則 x_(n+1) = r x_n (1 - x_n) から、周期倍分岐を経てカオスが現れることと、
    カオスでは初期値のわずかな違いが急速に拡大すること (初期値鋭敏性) を確かめる。
方法:
    r を 2.5 から 4 まで動かし、過渡的な部分を捨てたあとの x_n の値を描いて分岐図を作る。
    r = 4 で初期値が 1e-10 だけ違う 2 つの系列を計算し、差の絶対値の推移を出力・描画する。
実行方法:
    python ch13_logistic_map.py          # 図をウィンドウに表示する
    python ch13_logistic_map.py --save   # 図を ch13_logistic_map.png に保存する
関連する章:
    第 13 章 微分方程式と力学系、第 20 章 応用数学と数理モデル
"""

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

from plot_utils import parse_save_flag, show_or_save

FloatArray = npt.NDArray[np.float64]


def logistic_orbit(r: float, x0: float, steps: int) -> FloatArray:
    """ロジスティック写像の軌道 x_0, x_1, ..., x_steps を返す."""
    xs = np.empty(steps + 1)
    xs[0] = x0
    for n in range(steps):
        xs[n + 1] = r * xs[n] * (1.0 - xs[n])
    return xs


def bifurcation(rs: FloatArray, transient: int, keep: int) -> tuple[FloatArray, FloatArray]:
    """各 r について過渡部分を捨てたあとの keep 個の x を求め、散布図用の (r, x) を返す."""
    x = np.full_like(rs, 0.5)
    for _ in range(transient):
        x = rs * x * (1.0 - x)
    r_points = np.empty((keep, rs.size))
    x_points = np.empty((keep, rs.size))
    for k in range(keep):
        x = rs * x * (1.0 - x)
        r_points[k] = rs
        x_points[k] = x
    return r_points.ravel(), x_points.ravel()


def main() -> None:
    save = parse_save_flag('ロジスティック写像の分岐図と初期値鋭敏性')

    steps = 60
    a = logistic_orbit(4.0, 0.2, steps)
    b = logistic_orbit(4.0, 0.2 + 1e-10, steps)
    diff = np.abs(a - b)
    print('r = 4, x0 = 0.2 と 0.2 + 1e-10 の 2 系列の差')
    for n in range(0, steps + 1, 5):
        print(f'n = {n:>2}: |差| = {diff[n]:.3e}')
    first = int(np.argmax(diff > 0.1))
    print(f'差が初めて 0.1 を超えるのは n = {first}')

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    rs = np.linspace(2.5, 4.0, 1500)
    r_pts, x_pts = bifurcation(rs, transient=500, keep=200)
    ax1.plot(r_pts, x_pts, ',', color='black', alpha=0.4)
    ax1.set_xlim(2.5, 4.0)
    ax1.set_ylim(0, 1)
    ax1.set_xlabel('$r$')
    ax1.set_ylabel('$x_n$（十分時間が経ったあと）')
    ax1.set_title('ロジスティック写像の分岐図')

    ax2.semilogy(range(steps + 1), np.maximum(diff, 1e-17), 'o-', ms=3)
    ax2.axhline(1e-10, color='gray', ls='--', lw=1, label='初期値の差 $10^{-10}$')
    ax2.set_xlabel('$n$')
    ax2.set_ylabel(r'$|x_n - x^{\prime}_n|$')
    ax2.set_title('$r = 4$ での初期値鋭敏性（縦軸は対数）')
    ax2.legend(loc='lower right')
    ax2.grid(True, alpha=0.3)
    fig.tight_layout()
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
