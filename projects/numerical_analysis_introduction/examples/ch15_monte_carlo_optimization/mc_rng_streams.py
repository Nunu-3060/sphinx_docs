"""NumPy の乱数生成器の使い方（シードと再現性、独立な乱数列）を確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt


def make_streams(seed: int, n_streams: int) -> list[np.random.Generator]:
    """1 つのシードから、互いに独立な乱数生成器を n_streams 個作る.

    Args:
        seed: 元になるシード（整数）。
        n_streams: 作る乱数生成器の個数。

    Returns:
        PCG64 を使う Generator のリスト。
    """
    # SeedSequence.spawn は、統計的に独立とみなせる子のシードを作る
    children = np.random.SeedSequence(seed).spawn(n_streams)
    return [np.random.default_rng(child) for child in children]


def stream_means(streams: list[np.random.Generator], n: int) -> npt.NDArray[np.float64]:
    """各乱数生成器で [0, 1) の一様乱数を n 個作り、その標本平均を返す.

    Args:
        streams: 乱数生成器のリスト。
        n: 各生成器で作る乱数の個数。

    Returns:
        標本平均の配列（長さ len(streams)）。
    """
    return np.array([g.random(n).mean() for g in streams])


def main() -> None:
    """シードの固定、ビット生成器の種類、独立な乱数列の作り方を示す."""
    # 1. 既定の生成器（PCG64）。同じシードなら同じ乱数列になる
    rng_a = np.random.default_rng(2026)
    rng_b = np.random.default_rng(2026)
    print("ビット生成器:", type(rng_a.bit_generator).__name__)
    print("シード 2026 (1 回目):", np.array2string(rng_a.random(3), precision=6))
    print("シード 2026 (2 回目):", np.array2string(rng_b.random(3), precision=6))

    # 2. メルセンヌ・ツイスタ（MT19937）を明示して使う
    rng_mt = np.random.Generator(np.random.MT19937(2026))
    print("MT19937, シード 2026:", np.array2string(rng_mt.random(3), precision=6))

    # 3. SeedSequence.spawn で並列計算用の独立な乱数列を作る
    streams = make_streams(2026, 4)
    means = stream_means(streams, 1_000_000)
    print()
    print("spawn で作った 4 本の乱数列の標本平均（期待値 0.5、標準誤差 2.89e-04）")
    for k, m in enumerate(means):
        print(f"  列 {k}: {m:.6f}  (0.5 との差 {m - 0.5:+.2e})")

    # 異なる列どうしの相関係数（独立なら 0 の近くに散らばる）
    g0, g1 = make_streams(2026, 2)
    x = g0.random(1_000_000)
    y = g1.random(1_000_000)
    print(f"列 0 と列 1 の相関係数: {np.corrcoef(x, y)[0, 1]:+.2e}")


if __name__ == "__main__":
    main()
