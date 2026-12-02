"""ランダムウォークの平均二乗変位が時間に比例すること（拡散）を確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def random_walk(n_walkers: int, n_steps: int, dim: int, sigma: float, rng: np.random.Generator) -> FloatArray:
    """正規分布の歩幅をもつランダムウォークの軌跡を作る.

    各ステップで各座標に N(0, sigma^2) の変位を加える。原点から出発する。

    Args:
        n_walkers: 歩行者（粒子）の数。
        n_steps: ステップ数。
        dim: 空間の次元。
        sigma: 1 ステップ・1 座標あたりの変位の標準偏差。
        rng: 乱数生成器。

    Returns:
        位置の配列（形は (n_steps + 1, n_walkers, dim)、先頭は原点）。
    """
    steps = sigma * rng.standard_normal((n_steps, n_walkers, dim))
    path = np.zeros((n_steps + 1, n_walkers, dim))
    path[1:] = np.cumsum(steps, axis=0)  # 変位の累積和が位置
    return path


def mean_square_displacement(path: FloatArray) -> FloatArray:
    """各時刻の平均二乗変位 <|x(t) - x(0)|^2> を返す."""
    disp = path - path[0]
    return np.mean(np.sum(disp**2, axis=2), axis=1)


def main() -> None:
    """2 次元のランダムウォークから拡散係数を推定する."""
    rng = np.random.default_rng(1506)
    dt = 0.01  # 1 ステップの時間
    sigma = 0.1  # 1 ステップの変位の標準偏差
    dim = 2
    D = sigma**2 / (2.0 * dt)  # 理論上の拡散係数（MSD = 2 dim D t）
    path = random_walk(4000, 1000, dim, sigma, rng)
    msd = mean_square_displacement(path)
    t = dt * np.arange(path.shape[0])

    print(f"2 次元、粒子 4000 個、Δt = {dt}、σ = {sigma}、理論の拡散係数 D = {D:.4f}")
    print(f"{'時刻 t':>8} {'平均二乗変位':>12} {'4 D t':>10} {'比':>7}")
    for k in [10, 100, 300, 1000]:
        print(f"{t[k]:>8.2f} {msd[k]:>12.5f} {2 * dim * D * t[k]:>10.5f} {msd[k] / (2 * dim * D * t[k]):>7.4f}")
    # 平均二乗変位を t の 1 次式（原点を通る直線）で当てはめて D を推定する
    D_est = np.sum(msd * t) / np.sum(t * t) / (2 * dim)
    print(f"当てはめから推定した拡散係数: {D_est:.4f}")

    # 位置の分布は分散 2 D t の正規分布（熱方程式の基本解）に近づく
    x_final = path[-1, :, 0]
    print(f"t = {t[-1]:.0f} での x 座標の分散: {x_final.var():.4f} （理論値 2 D t = {2 * D * t[-1]:.4f}）")


if __name__ == "__main__":
    main()
