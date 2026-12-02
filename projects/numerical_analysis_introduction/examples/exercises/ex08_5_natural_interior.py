"""問 8.5: 自然スプラインの誤差を区間全体と内側の部分区間で測り、収束次数を比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.interpolate import CubicSpline

Array = npt.NDArray[np.float64]


def f(x: Array) -> Array:
    """本文と同じ関数 f(x) = exp(x) sin(3x)（f''(0) = 6、f''(2) ≠ 0）."""
    y: Array = np.exp(x) * np.sin(3.0 * x)
    return y


def main() -> None:
    """区間 [0, 2] 全体と内側 [0.5, 1.5] での最大誤差と収束次数を表示する."""
    a, b = 0.0, 2.0
    x = np.linspace(a, b, 40001)
    inner = (x >= 0.5) & (x <= 1.5)
    print(f"{'区間数':>6s} {'全体の誤差':>11s} {'次数':>5s} {'内側の誤差':>11s} {'次数':>5s}")
    prev: tuple[float, float] | None = None
    for n in [8, 16, 32, 64, 128, 256]:
        xn = np.linspace(a, b, n + 1)
        s = CubicSpline(xn, f(xn), bc_type="natural")
        err = np.abs(s(x) - f(x))
        e_all, e_in = float(err.max()), float(err[inner].max())
        if prev is None:
            print(f"{n:6d} {e_all:11.3e} {'-':>5s} {e_in:11.3e} {'-':>5s}")
        else:
            print(f"{n:6d} {e_all:11.3e} {np.log2(prev[0] / e_all):5.2f} {e_in:11.3e} {np.log2(prev[1] / e_in):5.2f}")
        prev = (e_all, e_in)


if __name__ == "__main__":
    main()
