"""落下実験のモデルの当てはめ.

目的:
    物体の落下距離の模擬データに 2 つのモデルを当てはめ、
    どちらのモデルがデータをよく説明するかを残差で比べる。
方法:
    t = 0.1〜1.0 s の 10 点で、落下距離 s = g t^2 / 2 に標準偏差 0.02 m の雑音を加えた模擬データを作る。
    モデル s = a t (速さ一定) と s = b t^2 (加速度一定) を最小二乗法で当てはめ、
    残差平方和 (RSS) を比べる。
実行方法:
    python falling_body_fit.py           # グラフをウィンドウに表示する
    python falling_body_fit.py --save    # falling_body_fit.png に保存する
関連する章:
    第 3 章 科学の方法
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

GRAVITY = 9.8  # 重力加速度 [m/s^2]
NOISE_STD = 0.02  # 測定の雑音の標準偏差 [m]
SEED = 1


def make_data(rng: np.random.Generator) -> tuple[FloatArray, FloatArray]:
    """落下時間 t [s] と、雑音を含む落下距離 s [m] の模擬データを返す."""
    t = np.linspace(0.1, 1.0, 10)
    s = 0.5 * GRAVITY * t**2 + rng.normal(0.0, NOISE_STD, t.size)
    return t, s


def fit_through_origin(x: FloatArray, s: FloatArray) -> tuple[float, float]:
    """モデル s = c x の係数 c を最小二乗法で求め、(c, 残差平方和) を返す."""
    c = float(np.sum(x * s) / np.sum(x * x))
    rss = float(np.sum((s - c * x) ** 2))
    return c, rss


def fit_models(t: FloatArray, s: FloatArray) -> dict[str, tuple[float, float]]:
    """2 つのモデルを当てはめ、モデル名ごとに (係数, 残差平方和) を返す.

    'linear' は s = a t、'quadratic' は s = b t^2 である。
    """
    return {
        'linear': fit_through_origin(t, s),
        'quadratic': fit_through_origin(t**2, s),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description='落下実験のモデルの当てはめ')
    parser.add_argument('--save', action='store_true', help='falling_body_fit.png に保存する')
    args = parser.parse_args()

    t, s = make_data(np.random.default_rng(SEED))
    results = fit_models(t, s)
    a, rss_a = results['linear']
    b, rss_b = results['quadratic']
    print(f's = a t  : a = {a:.3f} m/s,   RSS = {rss_a:.5f} m^2')
    print(f's = b t^2: b = {b:.3f} m/s^2, RSS = {rss_b:.5f} m^2 (g = 2b = {2 * b:.2f} m/s^2)')

    fig, (ax_fit, ax_res) = plt.subplots(1, 2, figsize=(10, 4))
    t_fine = np.linspace(0.0, 1.05, 200)
    ax_fit.plot(t, s, 'o', color='black', label='data')
    ax_fit.plot(t_fine, a * t_fine, label=f's = a t (RSS = {rss_a:.4f})')
    ax_fit.plot(t_fine, b * t_fine**2, label=f's = b t^2 (RSS = {rss_b:.4f})')
    ax_fit.set_xlabel('t [s]')
    ax_fit.set_ylabel('s [m]')
    ax_fit.set_title('Data and fitted models')
    ax_fit.legend(fontsize='small')
    ax_fit.grid(True)

    ax_res.axhline(0.0, color='gray', linewidth=1)
    ax_res.plot(t, s - a * t, 'o-', label='s = a t')
    ax_res.plot(t, s - b * t**2, 's-', label='s = b t^2')
    ax_res.set_xlabel('t [s]')
    ax_res.set_ylabel('residual [m]')
    ax_res.set_title('Residuals (data - model)')
    ax_res.legend(fontsize='small')
    ax_res.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('falling_body_fit.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
