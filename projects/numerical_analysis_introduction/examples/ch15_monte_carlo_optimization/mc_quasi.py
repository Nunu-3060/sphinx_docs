"""準モンテカルロ法（ソボル列・ハルトン列）とモンテカルロ法の誤差を多次元の積分で比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.stats import qmc

FloatArray = npt.NDArray[np.float64]


def sine_product(x: FloatArray) -> FloatArray:
    """被積分関数 f(x) = Π_i (π/2) sin(π x_i)。[0, 1]^d での積分は 1 である.

    Args:
        x: 点の配列（形は (n, d)）。

    Returns:
        各点での関数値（長さ n）。
    """
    return np.prod(0.5 * np.pi * np.sin(np.pi * x), axis=1)


def points(kind: str, n: int, d: int, rng: np.random.Generator) -> FloatArray:
    """[0, 1)^d の点を n 個作る.

    Args:
        kind: "mc"（一様乱数）、"sobol"（スクランブルしたソボル列）、"halton"（スクランブルしたハルトン列）。
        n: 点の個数（ソボル列では 2 のべき乗にする）。
        d: 次元。
        rng: 乱数生成器（スクランブルにも使う）。

    Returns:
        形が (n, d) の配列。
    """
    if kind == "mc":
        return rng.random((n, d))
    if kind == "sobol":
        m = int(np.log2(n))
        if 2**m != n:
            raise ValueError("ソボル列の点数は 2 のべき乗にする")
        return qmc.Sobol(d, scramble=True, rng=rng).random_base2(m)
    if kind == "halton":
        return qmc.Halton(d, scramble=True, rng=rng).random(n)
    raise ValueError(f"未知の種類: {kind}")


def rms_errors(kind: str, d: int, ms: list[int], repeats: int, seed: int) -> FloatArray:
    """点数 N = 2^m ごとに、積分の誤差の二乗平均平方根を repeats 回の試行から求める.

    スクランブルによって準モンテカルロ法の結果も確率的になるので、くり返して平均できる。

    Args:
        kind: 点の種類（points を参照）。
        d: 次元。
        ms: 点数の指数 m のリスト。
        repeats: 試行回数。
        seed: シード。

    Returns:
        RMS 誤差の配列（長さ len(ms)）。
    """
    rng = np.random.default_rng(seed)
    errors = np.empty(len(ms))
    for i, m in enumerate(ms):
        est = np.array([sine_product(points(kind, 2**m, d, rng)).mean() for _ in range(repeats)])
        errors[i] = np.sqrt(np.mean((est - 1.0) ** 2))
    return errors


def main() -> None:
    """5 次元の積分で 3 種類の点列の誤差を比べる."""
    d = 5
    ms = list(range(6, 17, 2))
    print(f"{d} 次元の積分 ∫ Π (π/2) sin(π x_i) dx = 1 の RMS 誤差（20 回の試行）")
    table = {kind: rms_errors(kind, d, ms, 20, seed=15) for kind in ["mc", "sobol", "halton"]}
    print(f"{'N':>7} {'モンテカルロ':>12} {'ソボル':>12} {'ハルトン':>12}")
    for i, m in enumerate(ms):
        row = " ".join(f"{table[k][i]:>12.3e}" for k in ["mc", "sobol", "halton"])
        print(f"{2**m:>7d} {row}")
    for kind, label in [("mc", "モンテカルロ"), ("sobol", "ソボル"), ("halton", "ハルトン")]:
        slope = np.polyfit(np.log(2.0 ** np.array(ms)), np.log(table[kind]), 1)[0]
        print(f"{label}の傾き: {slope:.2f}")

    # ソボル列の点数を 2 のべき乗にしないと警告が出る（均一性が崩れるため）
    sampler = qmc.Sobol(2, scramble=True, rng=np.random.default_rng(0))
    sample = sampler.random_base2(4)
    print()
    print("2 次元のソボル列 16 点の食い違い量（discrepancy）:", f"{qmc.discrepancy(sample):.3e}")
    rand = np.random.default_rng(0).random((16, 2))
    print("一様乱数 16 点の食い違い量:", f"{qmc.discrepancy(rand):.3e}")


if __name__ == "__main__":
    main()
