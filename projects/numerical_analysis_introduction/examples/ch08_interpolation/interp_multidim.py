"""2 次元の補間（格子上のデータと散布データ）を SciPy で行い、誤差を比べる."""

from __future__ import annotations

from typing import Literal

import numpy as np
import numpy.typing as npt
from scipy.interpolate import RBFInterpolator, RegularGridInterpolator, griddata
from scipy.sparse.linalg import spsolve

Array = npt.NDArray[np.float64]
GridMethod = Literal["nearest", "linear", "cubic"]
ScatterMethod = Literal["nearest", "linear", "cubic"]


def surface(x: Array, y: Array) -> Array:
    """補間する 2 変数関数 f(x, y) = sin(pi x) cos(pi y / 2) + 0.5 x y."""
    z: Array = np.sin(np.pi * x) * np.cos(0.5 * np.pi * y) + 0.5 * x * y
    return z


def grid_errors(n: int, methods: list[tuple[GridMethod, bool]], xq: Array) -> list[float]:
    """[-1, 1]^2 の n x n の格子上の値から RegularGridInterpolator で補間した最大誤差を返す.

    use_spsolve が True のときは、スプラインの係数を求める連立一次方程式を
    既定の反復法（gcrotmk）ではなく直接法（spsolve）で解く。

    Args:
        n: 各方向の格子点の数。
        methods: (RegularGridInterpolator の method, use_spsolve) のリスト。
        xq: 誤差を評価する点（形状 (m, 2)）。

    Returns:
        method ごとの最大誤差のリスト。
    """
    g = np.linspace(-1.0, 1.0, n)
    X, Y = np.meshgrid(g, g, indexing="ij")  # 値の配列は Z[i, j] = f(g[i], g[j]) の順
    Z = surface(X, Y)
    exact = surface(xq[:, 0], xq[:, 1])
    errors = []
    for method, use_spsolve in methods:
        if use_spsolve:
            interp = RegularGridInterpolator((g, g), Z, method=method, solver=spsolve)
        else:
            interp = RegularGridInterpolator((g, g), Z, method=method)
        errors.append(float(np.max(np.abs(interp(xq) - exact))))
    return errors


def scattered_errors(m: int, xq: Array, seed: int = 0) -> dict[str, tuple[float, int]]:
    """m 個のランダムな散布点から補間し、手法ごとの最大誤差と NaN の個数を返す.

    Args:
        m: 散布点の数。
        xq: 誤差を評価する点（形状 (k, 2)）。
        seed: 乱数のシード。

    Returns:
        {手法の名前: (有限な値での最大誤差, NaN になった点の数)}。
    """
    rng = np.random.default_rng(seed)
    pts = rng.uniform(-1.0, 1.0, size=(m, 2))
    vals = surface(pts[:, 0], pts[:, 1])
    exact = surface(xq[:, 0], xq[:, 1])
    results: dict[str, tuple[float, int]] = {}
    scatter_methods: list[ScatterMethod] = ["nearest", "linear", "cubic"]
    for method in scatter_methods:
        z = griddata(pts, vals, xq, method=method)  # 凸包の外は NaN になる（nearest を除く）
        ok = np.isfinite(z)
        results[f"griddata({method})"] = (float(np.max(np.abs(z[ok] - exact[ok]))), int(np.sum(~ok)))
    rbf = RBFInterpolator(pts, vals, kernel="thin_plate_spline")
    z = rbf(xq)
    results["RBFInterpolator(TPS)"] = (float(np.max(np.abs(z - exact))), 0)
    return results


def main() -> None:
    """格子上の補間の収束と、散布データの補間の比較を表示する."""
    rng = np.random.default_rng(1)
    xq = rng.uniform(-1.0, 1.0, size=(5000, 2))  # 誤差を評価する点

    methods: list[tuple[GridMethod, bool]] = [("nearest", False), ("linear", False), ("cubic", False), ("cubic", True)]
    labels = ["nearest", "linear", "cubic", "cubic+spsolve"]
    print("格子上の補間（RegularGridInterpolator）の最大誤差")
    print(f"{'格子点数':>8s}" + "".join(f" {m:>14s}" for m in labels))
    for n in [11, 21, 41, 81]:
        errs = grid_errors(n, methods, xq)
        print(f"{n:>5d}^2 " + "".join(f" {e:14.3e}" for e in errs))

    print()
    print("散布データの補間（評価点 5000 個）")
    print(f"{'点の数':>6s} {'手法':<22s} {'最大誤差':>10s} {'NaN の数':>8s}")
    for m in [100, 400]:
        for name, (err, nan) in scattered_errors(m, xq).items():
            print(f"{m:6d} {name:<22s} {err:10.3e} {nan:8d}")


if __name__ == "__main__":
    main()
