"""オイラー法で微分方程式を解き、刻み幅と誤差の関係を調べる.

目的:
    最も単純な数値解法であるオイラー法の誤差が、刻み幅 h にほぼ比例すること (1 次の方法であること) を確かめる。
方法:
    dy/dt = -y, y(0) = 1 (厳密解 y = e^(-t)) を t = 0 から 2 までオイラー法で解く。
    刻み幅 h を変えて t = 2 での誤差を測り、両対数グラフに描く。傾きが 1 なら誤差は h に比例する。
実行方法:
    python ch13_euler_method.py          # 図をウィンドウに表示する
    python ch13_euler_method.py --save   # 図を ch13_euler_method.png に保存する
関連する章:
    第 13 章 微分方程式と力学系、第 19 章 計算の数学
"""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

from plot_utils import parse_save_flag, show_or_save

FloatArray = npt.NDArray[np.float64]


def euler(f: Callable[[float, float], float], y0: float, t_end: float, h: float) -> tuple[FloatArray, FloatArray]:
    """dy/dt = f(t, y), y(0) = y0 をオイラー法で t_end まで解き、時刻と近似解の配列を返す."""
    steps = round(t_end / h)
    t = np.linspace(0.0, steps * h, steps + 1)
    y = np.empty(steps + 1)
    y[0] = y0
    for k in range(steps):
        y[k + 1] = y[k] + h * f(float(t[k]), float(y[k]))  # 接線の方向に h だけ進む
    return t, y


def decay(t: float, y: float) -> float:
    """指数的減衰 dy/dt = -y の右辺."""
    return -y


def main() -> None:
    save = parse_save_flag('オイラー法の誤差を調べる')
    t_end = 2.0
    exact_end = float(np.exp(-t_end))

    hs = [0.4, 0.2, 0.1, 0.05, 0.025, 0.0125, 0.00625]
    errors = []
    print('h: 刻み幅、approx: y(2) の近似値、error: 誤差 (厳密値 e^(-2) との差)')
    print(f'{"h":>9} {"approx":>14} {"error":>10} {"error/h":>8}')
    for h in hs:
        _, y = euler(decay, 1.0, t_end, h)
        error = abs(float(y[-1]) - exact_end)
        errors.append(error)
        print(f'{h:>9.5f} {y[-1]:>14.10f} {error:>10.3e} {error / h:>8.4f}')
    slope = np.polyfit(np.log(hs), np.log(errors), 1)[0]
    print(f'両対数グラフの傾き: {slope:.3f}')

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    tt = np.linspace(0, t_end, 200)
    ax1.plot(tt, np.exp(-tt), color='black', lw=2.5, label='厳密解 $e^{-t}$')
    for h in (0.4, 0.2, 0.1):
        t, y = euler(decay, 1.0, t_end, h)
        ax1.plot(t, y, 'o-', ms=4, label=f'オイラー法 $h = {h}$')
    ax1.set_xlabel('$t$')
    ax1.set_ylabel('$y$')
    ax1.set_title(r'$dy/dt = -y,\ y(0) = 1$ の近似解')
    ax1.legend()

    ax2.loglog(hs, errors, 'o-', label='$t = 2$ での誤差')
    ax2.loglog(hs, [errors[0] * h / hs[0] for h in hs], '--', color='gray', label='傾き 1（誤差 $\\propto h$）')
    ax2.set_xlabel('刻み幅 $h$')
    ax2.set_ylabel('誤差')
    ax2.set_title(f'誤差と刻み幅（傾き {slope:.2f}）')
    ax2.legend()
    ax2.grid(True, which='both', alpha=0.3)
    fig.tight_layout()
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
