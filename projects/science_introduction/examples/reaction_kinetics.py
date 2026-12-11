"""可逆反応と化学平衡.

目的:
    可逆反応 A ⇌ B の濃度の時間変化を計算し、十分時間がたつと濃度が変わらなくなり、
    そのとき [B]/[A] が平衡定数 K = k_f/k_b に等しくなることを確かめる。
方法:
    正反応 A → B の速さを k_f [A]、逆反応 B → A の速さを k_b [B] とする (1 次反応)。
    d[A]/dt = -k_f [A] + k_b [B]、d[B]/dt = k_f [A] - k_b [B] を
    scipy.integrate.solve_ivp で数値的に解く。
実行方法:
    python reaction_kinetics.py           # グラフをウィンドウに表示する
    python reaction_kinetics.py --save    # reaction_kinetics.png に保存する
関連する章:
    第 11 章 化学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]

K_FORWARD = 0.3  # 正反応の速度定数 k_f [1/s]
K_BACKWARD = 0.1  # 逆反応の速度定数 k_b [1/s]


def derivative(t: float, conc: FloatArray, k_f: float, k_b: float) -> FloatArray:
    """濃度 ([A], [B]) の時間微分を返す."""
    a, b = conc
    rate = k_f * a - k_b * b  # 正味の反応の速さ (A が B に変わる速さ)
    return np.array([-rate, rate])


def simulate(k_f: float, k_b: float, conc0: tuple[float, float],
             t_end: float) -> tuple[FloatArray, FloatArray]:
    """初期濃度 conc0 から計算し、時刻と濃度 (2 行の配列: [A], [B]) を返す."""
    t_eval = np.linspace(0.0, t_end, 501)
    solution = solve_ivp(derivative, (0.0, t_end), np.array(conc0), args=(k_f, k_b),
                         t_eval=t_eval, rtol=1e-8, atol=1e-10)
    return solution.t, solution.y


def main() -> None:
    parser = argparse.ArgumentParser(description='可逆反応と化学平衡')
    parser.add_argument('--save', action='store_true', help='reaction_kinetics.png に保存する')
    args = parser.parse_args()

    k_eq = K_FORWARD / K_BACKWARD
    t, conc = simulate(K_FORWARD, K_BACKWARD, (1.0, 0.0), 20.0)
    _, conc2 = simulate(K_FORWARD, K_BACKWARD, (0.2, 0.8), 20.0)  # 別の初期濃度
    print(f'K = k_f / k_b = {k_eq:.3f}')
    print(f'[B]/[A] at t = {t[-1]:.0f} s: start A only = {conc[1, -1] / conc[0, -1]:.3f}, '
          f'start mixed = {conc2[1, -1] / conc2[0, -1]:.3f}')

    fig, (ax_conc, ax_ratio) = plt.subplots(1, 2, figsize=(10, 4))
    ax_conc.plot(t, conc[0], label='[A] (start: A only)')
    ax_conc.plot(t, conc[1], label='[B] (start: A only)')
    ax_conc.plot(t, conc2[0], ':', color='tab:blue', label='[A] (start: mixed)')
    ax_conc.plot(t, conc2[1], ':', color='tab:orange', label='[B] (start: mixed)')
    ax_conc.set_xlabel('t [s]')
    ax_conc.set_ylabel('concentration [mol/L]')
    ax_conc.set_title(f'A <=> B (k_f = {K_FORWARD}, k_b = {K_BACKWARD})')
    ax_conc.legend(fontsize='small')
    ax_conc.grid(True)

    ax_ratio.plot(t[1:], conc[1, 1:] / conc[0, 1:], label='start: A only')
    ax_ratio.plot(t, conc2[1] / conc2[0], ':', label='start: mixed')
    ax_ratio.axhline(k_eq, color='black', linestyle='--', linewidth=1, label=f'K = k_f / k_b = {k_eq:.0f}')
    ax_ratio.set_xlabel('t [s]')
    ax_ratio.set_ylabel('[B] / [A]')
    ax_ratio.set_title('Approach to equilibrium')
    ax_ratio.set_ylim(0.0, 5.0)
    ax_ratio.legend(fontsize='small')
    ax_ratio.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('reaction_kinetics.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
