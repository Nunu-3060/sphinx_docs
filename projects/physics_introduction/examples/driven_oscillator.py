"""減衰振動・強制振動と共振曲線.

目的:
    ばねにつながれたおもりの減衰振動を計算し、
    周期的な外力を加えたときの振幅が外力の振動数によってどう変わるか (共振) を調べる。
扱う物理法則:
    運動方程式 m x'' + c x' + k x = F0 cos(omega t)。
    固有角振動数 omega0 = sqrt(k / m)、減衰の強さ zeta = c / (2 sqrt(m k))。
実行方法:
    python driven_oscillator.py           # グラフをウィンドウに表示する
    python driven_oscillator.py --save    # driven_oscillator.png に保存する
関連する章:
    第 6 章 振動と波動
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]

OMEGA0 = 2.0 * np.pi  # 固有角振動数 [rad/s] (周期 1 s)


def free_oscillation(zeta: float, t: FloatArray) -> FloatArray:
    """外力なしで x(0) = 1, v(0) = 0 から放したときの変位を数値積分で求める."""
    def rhs(_: float, s: FloatArray) -> FloatArray:
        x, v = s
        return np.array([v, -2.0 * zeta * OMEGA0 * v - OMEGA0**2 * x])

    solution = solve_ivp(rhs, (float(t[0]), float(t[-1])), np.array([1.0, 0.0]), t_eval=t, rtol=1e-9)
    return np.asarray(solution.y[0], dtype=np.float64)


def amplitude(zeta: float, omega: FloatArray) -> FloatArray:
    """定常状態での振幅 (外力だけで静かに押したときの変位 F0 / k を 1 とした比)."""
    ratio = omega / OMEGA0
    return 1.0 / np.sqrt((1.0 - ratio**2) ** 2 + (2.0 * zeta * ratio) ** 2)


def main() -> None:
    parser = argparse.ArgumentParser(description='減衰振動・強制振動と共振曲線')
    parser.add_argument('--save', action='store_true', help='driven_oscillator.png に保存する')
    args = parser.parse_args()

    fig, (ax_free, ax_res) = plt.subplots(1, 2, figsize=(11, 4))

    t = np.linspace(0.0, 5.0, 1001)
    for zeta in (0.05, 0.2, 1.0):
        ax_free.plot(t, free_oscillation(zeta, t), label=f'zeta = {zeta}')
    ax_free.set_xlabel('t [s]')
    ax_free.set_ylabel('x')
    ax_free.set_title('damped oscillation')
    ax_free.grid(True)
    ax_free.legend(fontsize='small')

    omega = np.linspace(0.01, 2.5, 1000) * OMEGA0
    for zeta in (0.05, 0.1, 0.2, 0.5):
        ax_res.plot(omega / OMEGA0, amplitude(zeta, omega), label=f'zeta = {zeta}')
    ax_res.set_xlabel('omega / omega0')
    ax_res.set_ylabel('amplitude ratio')
    ax_res.set_title('resonance curve')
    ax_res.set_ylim(0.0, 11.0)
    ax_res.grid(True)
    ax_res.legend(fontsize='small')
    fig.tight_layout()

    if args.save:
        fig.savefig('driven_oscillator.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
