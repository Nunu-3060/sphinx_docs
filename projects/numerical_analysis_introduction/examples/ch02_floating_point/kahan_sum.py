"""単純な総和・カハンの総和・np.sum・math.fsum の誤差を比べる."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np


def naive_sum(x: Sequence[float]) -> float:
    """先頭から順に足していく単純な総和.

    Args:
        x: 足し合わせる数の列。

    Returns:
        総和の計算値。
    """
    s = 0.0
    for xi in x:
        s += xi
    return s


def kahan_sum(x: Sequence[float]) -> float:
    """カハンの総和（補償付き総和）.

    足し算で失われた下位の桁を補正項 c に保存し、次の足し算で加え戻す。

    Args:
        x: 足し合わせる数の列。

    Returns:
        総和の計算値。
    """
    s = 0.0
    c = 0.0  # これまでに失われた下位の桁（の符号を反転したもの）
    for xi in x:
        y = xi - c  # 前回失われた分を加えて足す
        t = s + y  # ここで y の下位の桁が失われる
        c = (t - s) - y  # (t - s) は実際に足された量。y との差が失われた量
        s = t
    return s


def compare(x: Sequence[float], exact: float) -> dict[str, float]:
    """各方法で総和を計算し、厳密値に対する相対誤差を返す.

    Args:
        x: 足し合わせる数の列。
        exact: 総和の厳密値（または十分正確な値）。

    Returns:
        方法の名前から相対誤差への辞書。
    """
    results = {
        "naive": naive_sum(x),
        "kahan": kahan_sum(x),
        "np.sum": float(np.sum(np.asarray(x))),
        "math.fsum": math.fsum(x),
    }
    return {name: abs(value - exact) / abs(exact) for name, value in results.items()}


def main() -> None:
    """0.1 を n 回足す計算と、乱数の総和で誤差を比べる."""
    print("0.1 を n 回足す（厳密値 n / 10 との相対誤差）")
    print(f"{'n':>9s} {'naive':>11s} {'kahan':>11s} {'np.sum':>11s} {'math.fsum':>11s}")
    for n in [10, 1000, 100_000, 1_000_000]:
        errors = compare([0.1] * n, n / 10)
        print(f"{n:9d} " + " ".join(f"{e:11.3e}" for e in errors.values()))
    print()
    print("[0, 1) の一様乱数 n 個の総和（math.fsum の値との相対誤差、シード 0）")
    print(f"{'n':>9s} {'naive':>11s} {'kahan':>11s} {'np.sum':>11s}")
    rng = np.random.default_rng(0)
    for n in [1000, 100_000, 1_000_000]:
        x = rng.random(n).tolist()
        errors = compare(x, math.fsum(x))
        print(f"{n:9d} " + " ".join(f"{errors[k]:11.3e}" for k in ["naive", "kahan", "np.sum"]))
    print()
    print("0.1 を 10 回足す")
    print(f"naive_sum([0.1] * 10) = {naive_sum([0.1] * 10)!r}")
    print(f"sum([0.1] * 10)       = {sum([0.1] * 10)!r}（Python 3.12 以降の sum は補償付き総和）")
    print(f"math.fsum([0.1] * 10) = {math.fsum([0.1] * 10)!r}")


if __name__ == "__main__":
    main()
