"""感染症の SIR モデル.

目的:
    基本再生産数 R0 (1 人の感染者が、全員が感受性をもつ集団でうつす平均の人数) によって、
    流行の大きさと速さがどう変わるかを確かめる。
方法:
    集団を感受性者 S、感染者 I、回復者 R の割合に分け、SIR モデル
    dS/dt = -beta S I、dI/dt = beta S I - gamma I、dR/dt = gamma I を
    scipy.integrate.solve_ivp で数値的に解く。R0 = beta / gamma である。
    回復率 gamma = 0.1 /日 (平均の感染期間 10 日) とし、R0 = 1.5, 2.5, 4.0 で比べる。
実行方法:
    python sir_model.py           # グラフをウィンドウに表示する
    python sir_model.py --save    # sir_model.png に保存する
関連する章:
    第 17 章 応用科学 (工学・医学・農学)
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]

GAMMA = 0.1  # 回復率 [1/日]
I0 = 1e-4  # 最初の感染者の割合


def derivative(t: float, state: FloatArray, beta: float, gamma: float) -> FloatArray:
    """割合 (S, I, R) の時間微分を返す."""
    s, i, _ = state
    new_infections = beta * s * i
    recoveries = gamma * i
    return np.array([-new_infections, new_infections - recoveries, recoveries])


def simulate(r0: float, t_end: float) -> tuple[FloatArray, FloatArray]:
    """基本再生産数 r0 で計算し、時刻 [日] と割合 (3 行の配列: S, I, R) を返す."""
    t_eval = np.linspace(0.0, t_end, 1001)
    state0 = np.array([1.0 - I0, I0, 0.0])
    solution = solve_ivp(derivative, (0.0, t_end), state0, args=(r0 * GAMMA, GAMMA),
                         t_eval=t_eval, rtol=1e-8, atol=1e-10)
    return solution.t, solution.y


def main() -> None:
    parser = argparse.ArgumentParser(description='感染症の SIR モデル')
    parser.add_argument('--save', action='store_true', help='sir_model.png に保存する')
    args = parser.parse_args()

    fig, (ax_i, ax_r) = plt.subplots(1, 2, figsize=(10, 4))
    for r0 in (1.5, 2.5, 4.0):
        t, (_, i, r) = simulate(r0, 400.0)
        peak = int(np.argmax(i))
        print(f'R0 = {r0}: peak I = {i[peak]:.3f} on day {t[peak]:.0f}, final R = {r[-1]:.3f}')
        ax_i.plot(t, i, label=f'R0 = {r0}')
        ax_r.plot(t, r, label=f'R0 = {r0}')
    ax_i.set_xlabel('time [day]')
    ax_i.set_ylabel('fraction infected, I')
    ax_i.set_title('Infected')
    ax_i.legend()
    ax_i.grid(True)
    ax_r.set_xlabel('time [day]')
    ax_r.set_ylabel('fraction recovered, R')
    ax_r.set_title('Recovered (cumulative)')
    ax_r.legend()
    ax_r.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('sir_model.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
