"""問 4.4 の解答: 重根に対する修正ニュートン法で 2 次収束を取り戻す."""

from __future__ import annotations

from collections.abc import Callable


def newton_multiplicity(
    f: Callable[[float], float],
    df: Callable[[float], float],
    x0: float,
    m: int = 1,
    n_iter: int = 40,
) -> list[float]:
    """修正ニュートン法 x_{k+1} = x_k - m f(x_k) / f'(x_k) の近似値の列を返す.

    m = 1 なら通常のニュートン法である。f(x_k) = 0 または f'(x_k) = 0 になったら打ち切る。

    Args:
        f: 解を求める関数。
        df: f の導関数。
        x0: 初期値。
        m: 根の重複度（修正の倍率）。
        n_iter: 反復回数の上限。

    Returns:
        初期値を含む近似値の列。
    """
    xs = [x0]
    x = x0
    for _ in range(n_iter):
        fx = f(x)
        d = df(x)
        if fx == 0.0 or d == 0.0:
            break
        x_new = x - m * fx / d
        xs.append(x_new)
        if abs(x_new - x) <= 1e-15 * max(1.0, abs(x_new)):
            break
        x = x_new
    return xs


def f(x: float) -> float:
    """x = 1 が 2 重根の関数 f(x) = (x - 1)^2 (x + 2)."""
    return (x - 1.0) ** 2 * (x + 2.0)


def df(x: float) -> float:
    """f の導関数."""
    return 2.0 * (x - 1.0) * (x + 2.0) + (x - 1.0) ** 2


def main() -> None:
    """通常のニュートン法（m = 1）と修正ニュートン法（m = 2）の誤差を比べる."""
    for m in (1, 2):
        xs = newton_multiplicity(f, df, 2.0, m=m)
        print(f"m = {m}: 反復回数 {len(xs) - 1}（上限 40 回）")
        print(" k   誤差 e_k     e_k / e_(k-1)   e_k / e_(k-1)^2")
        for k, x in enumerate(xs[:8]):
            e = abs(x - 1.0)
            if k == 0:
                print(f"{k:2d}  {e:.3e}")
                continue
            prev = abs(xs[k - 1] - 1.0)
            if e == 0.0:
                print(f"{k:2d}  {e:.3e}   （真の解に一致した）")
                break
            print(f"{k:2d}  {e:.3e}   {e / prev:.4f}          {e / prev**2:.4f}")
        print()


if __name__ == "__main__":
    main()
