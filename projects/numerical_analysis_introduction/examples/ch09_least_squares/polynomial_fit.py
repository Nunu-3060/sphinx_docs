"""雑音のあるデータに多項式を当てはめ、次数と訓練誤差・検証誤差の関係を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]

NOISE = 0.15  # 観測の雑音の標準偏差
TRAIN_SEED = 4  # 訓練データの乱数のシード
VAL_SEED = 100  # 検証データの乱数のシード


def true_function(x: Array) -> Array:
    """データを生成する真の関数 f(x) = sin(2 pi x)."""
    y: Array = np.sin(2.0 * np.pi * x)
    return y


def make_data(m: int, seed: int) -> tuple[Array, Array]:
    """区間 [0, 1] の一様乱数の点に雑音を加えたデータを作る.

    Args:
        m: データの数。
        seed: 乱数のシード。

    Returns:
        (x, y)。x は昇順に並べる。
    """
    rng = np.random.default_rng(seed)
    x = np.sort(rng.uniform(0.0, 1.0, m))
    y = true_function(x) + NOISE * rng.standard_normal(m)
    return x, y


def load_datasets() -> tuple[Array, Array, Array, Array]:
    """本文で使う訓練データ（20 点）と検証データ（200 点）を返す.

    Returns:
        (x_train, y_train, x_val, y_val)。
    """
    x_train, y_train = make_data(20, seed=TRAIN_SEED)
    x_val, y_val = make_data(200, seed=VAL_SEED)
    return x_train, y_train, x_val, y_val


def design_matrix(x: Array, degree: int) -> Array:
    """x を [-1, 1] に写した t = 2x - 1 の単項式 1, t, ..., t^degree を列に並べた行列を返す.

    [0, 1] のままだと高次の列がほぼ平行になり条件数が大きくなるので、区間を [-1, 1] に写す。
    """
    t = 2.0 * x - 1.0
    return np.vander(t, degree + 1, increasing=True)


def fit_polynomial(x: Array, y: Array, degree: int) -> Array:
    """最小二乗法で degree 次の多項式を当てはめ、係数を返す（numpy.linalg.lstsq を使う）."""
    c, _res, _rank, _sv = np.linalg.lstsq(design_matrix(x, degree), y, rcond=None)
    return c


def predict(c: Array, x: Array) -> Array:
    """係数 c の多項式の値を返す."""
    y: Array = design_matrix(x, len(c) - 1) @ c
    return y


def rmse(y_pred: Array, y: Array) -> float:
    """二乗平均平方根誤差（RMSE）を返す."""
    return float(np.sqrt(np.mean((y_pred - y) ** 2)))


def main() -> None:
    """次数ごとの訓練誤差と検証誤差を表示する."""
    x_train, y_train, x_val, y_val = load_datasets()
    print(f"訓練データ {x_train.size} 点、検証データ {x_val.size} 点、雑音の標準偏差 {NOISE}")
    print(f"{'次数':>4s} {'訓練 RMSE':>10s} {'検証 RMSE':>10s} {'係数のノルム':>12s} {'cond(A)':>10s}")
    best = (0, np.inf)
    for degree in range(0, 16):
        c = fit_polynomial(x_train, y_train, degree)
        e_train = rmse(predict(c, x_train), y_train)
        e_val = rmse(predict(c, x_val), y_val)
        cond = np.linalg.cond(design_matrix(x_train, degree))
        print(f"{degree:4d} {e_train:10.4f} {e_val:10.4f} {np.linalg.norm(c):12.3e} {cond:10.2e}")
        if e_val < best[1]:
            best = (degree, e_val)
    print(f"検証 RMSE が最小の次数: {best[0]}（RMSE {best[1]:.4f}）")


if __name__ == "__main__":
    main()
