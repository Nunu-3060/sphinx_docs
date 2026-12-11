"""ニュートン法の 2 次収束と、勾配降下法とニュートン法の比較.

目的:
    1. ニュートン法で sqrt(2) を求め、反復ごとに誤差がおよそ 2 乗になる (正しい桁数がおよそ倍になる) ことを確かめる。
    2. 2 変数のローゼンブロック関数 f(x, y) = (1 - x)^2 + 100 (y - x^2)^2 の最小点 (1, 1) を、
       勾配降下法とニュートン法で探し、その軌跡を等高線の上に描いて比べる。

方法:
    1. f(x) = x^2 - 2 にニュートン法 x_{k+1} = x_k - f(x_k)/f'(x_k) を適用する。
       倍精度では 16 桁ほどしか見えないので、標準ライブラリの decimal で 60 桁の精度で計算する。
    2. 勾配降下法は x_{k+1} = x_k - eta * grad f(x_k)、ニュートン法は x_{k+1} = x_k - H(x_k)^{-1} grad f(x_k)
       (H はヘッセ行列) で更新する。

実行方法:
    python ch19_newton_gradient.py          # 結果を表示し、図をウィンドウに表示する
    python ch19_newton_gradient.py --save   # 図を ch19_newton_gradient.png に保存する

関連する章:
    第 19 章 計算の数学
"""

import decimal
from decimal import Decimal

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.figure import Figure

from plot_utils import parse_save_flag, show_or_save

Vector = npt.NDArray[np.float64]


def newton_sqrt2(steps: int) -> None:
    """ニュートン法で sqrt(2) を求め、各反復の誤差と正しい桁数を表示する."""
    decimal.getcontext().prec = 60
    exact = Decimal(2).sqrt()
    x = Decimal(1)
    print('Newton method for x^2 - 2 = 0 (x_0 = 1)')
    for k in range(1, steps + 1):
        x = x - (x * x - 2) / (2 * x)  # x_{k+1} = (x_k + 2 / x_k) / 2 と同じ
        err = abs(x - exact)
        digits = -err.log10() if err > 0 else Decimal(60)
        print(f'  k={k}: x = {str(x)[:22]}...  error = {float(err):.2e}  correct digits ~ {float(digits):5.1f}')


def rosenbrock(x: Vector) -> float:
    """ローゼンブロック関数の値."""
    return float((1 - x[0]) ** 2 + 100 * (x[1] - x[0] ** 2) ** 2)


def gradient(x: Vector) -> Vector:
    """ローゼンブロック関数の勾配."""
    return np.array([-2 * (1 - x[0]) - 400 * x[0] * (x[1] - x[0] ** 2), 200 * (x[1] - x[0] ** 2)])


def hessian(x: Vector) -> Vector:
    """ローゼンブロック関数のヘッセ行列."""
    return np.array([[2 - 400 * (x[1] - 3 * x[0] ** 2), -400 * x[0]], [-400 * x[0], 200.0]])


def gradient_descent(x0: Vector, eta: float, steps: int) -> Vector:
    """固定の学習率 eta で勾配降下法を行い、軌跡を返す."""
    path = [x0]
    x = x0
    for _ in range(steps):
        x = x - eta * gradient(x)
        path.append(x)
    return np.array(path)


def newton(x0: Vector, steps: int) -> Vector:
    """ニュートン法で停留点を探し、軌跡を返す."""
    path = [x0]
    x = x0
    for _ in range(steps):
        x = x - np.linalg.solve(hessian(x), gradient(x))
        path.append(x)
    return np.array(path)


def main() -> None:
    """ニュートン法の収束を表示し、2 つの方法の軌跡を描く."""
    save = parse_save_flag('ニュートン法と勾配降下法の比較')
    newton_sqrt2(6)

    x0 = np.array([-1.2, 1.0])
    gd = gradient_descent(x0, eta=0.001, steps=5000)
    nt = newton(x0, steps=10)
    print('Rosenbrock function, start (-1.2, 1.0), minimum (1, 1)')
    for name, path in [('gradient descent', gd), ('Newton', nt)]:
        print(f'  {name:16s}: {len(path) - 1:4d} steps -> ({path[-1][0]:.6f}, {path[-1][1]:.6f}), '
              f'f = {rosenbrock(path[-1]):.2e}')

    xs = np.linspace(-1.6, 1.6, 400)
    ys = np.linspace(-3.5, 2.0, 400)
    gx, gy = np.meshgrid(xs, ys)
    gz = (1 - gx) ** 2 + 100 * (gy - gx ** 2) ** 2
    fig: Figure
    fig, ax = plt.subplots(figsize=(8, 6.5), layout='constrained')
    ax.contour(gx, gy, gz, levels=np.logspace(-1, 3.5, 16), colors='0.6', linewidths=0.7)
    ax.plot(gd[:, 0], gd[:, 1], '.-', color='tab:blue', ms=2, lw=1, markevery=50,
            label=f'勾配降下法 ({len(gd) - 1} 回)')
    ax.plot(nt[:, 0], nt[:, 1], 'o-', color='tab:red', ms=5, lw=1.5, label=f'ニュートン法 ({len(nt) - 1} 回)')
    ax.plot([x0[0]], [x0[1]], 'ks', ms=8, label='出発点 (-1.2, 1)')
    ax.plot([1], [1], 'k*', ms=14, label='最小点 (1, 1)')
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-3.5, 2.0)
    ax.set_xlabel('$x$')
    ax.set_ylabel('$y$')
    ax.set_title('ローゼンブロック関数の最小化：勾配降下法とニュートン法の軌跡')
    ax.legend(loc='lower left')
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
