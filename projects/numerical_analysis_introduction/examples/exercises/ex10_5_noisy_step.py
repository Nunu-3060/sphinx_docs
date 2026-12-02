"""問 10.5: ノイズを含むデータの中心差分で、誤差を最小にする刻み幅を実験と理論で比べる."""

from __future__ import annotations

import numpy as np


def main() -> None:
    """差を取る点の間隔 k を変えて、中心差分の誤差（RMS）を調べる."""
    sigma = 0.01  # ノイズの標準偏差
    n = 2001
    rng = np.random.default_rng(1)
    x = np.linspace(0.0, 2.0 * np.pi, n)
    dx = float(x[1] - x[0])
    y = np.sin(x) + sigma * rng.standard_normal(n)
    kmax = 200
    inner = slice(kmax, n - kmax)  # どの k でも計算できる範囲で比べる

    hs = []
    errors = []
    for k in range(1, kmax + 1):
        d = np.full(n, np.nan)
        d[k:n - k] = (y[2 * k:] - y[:n - 2 * k]) / (2.0 * k * dx)
        err = d[inner] - np.cos(x[inner])
        hs.append(k * dx)
        errors.append(float(np.sqrt(np.mean(err**2))))

    i = int(np.argmin(errors))
    # 誤差の見積もり（RMS）: 打ち切り誤差 h^2 M3 / 6 とノイズ sigma / (sqrt(2) h) は独立なので、
    # 2 乗和の平方根 sqrt((h^2 M3 / 6)^2 + (sigma / (sqrt(2) h))^2) を最小にする（M3 は f''' の RMS）
    m3 = 1.0 / np.sqrt(2.0)
    h_theory = (3.0 * sigma / m3) ** (1.0 / 3.0)
    e_theory = np.sqrt((h_theory**2 * m3 / 6.0) ** 2 + (sigma / (np.sqrt(2.0) * h_theory)) ** 2)
    print(f"{'h':>8} {'誤差 (RMS)':>12}")
    for k in (1, 5, 10, 20, 40, 80, 160):
        print(f"{hs[k - 1]:8.4f} {errors[k - 1]:12.5f}")
    print(f"実験で誤差が最小の h = {hs[i]:.3f}（誤差 {errors[i]:.5f}）")
    print(f"理論の最適な h* = (3 sigma / M3)^(1/3) = {h_theory:.3f}（誤差の見積もり {e_theory:.5f}）")


if __name__ == "__main__":
    main()
