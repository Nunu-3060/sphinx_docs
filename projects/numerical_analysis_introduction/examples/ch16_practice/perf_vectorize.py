"""Python のループ・NumPy のベクトル化・疎行列による 5 点差分の計算時間を比べ、cProfile で遅い所を探す."""

from __future__ import annotations

import cProfile
import pstats
import timeit

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp

FloatArray = npt.NDArray[np.float64]


def laplace_loop(U: FloatArray) -> FloatArray:
    """5 点差分（h = 1 とした U[j+1,i] + U[j-1,i] + U[j,i+1] + U[j,i-1] - 4 U[j,i]）を二重ループで計算する."""
    m = U.shape[0]
    V = np.zeros_like(U)
    for j in range(1, m - 1):
        for i in range(1, m - 1):
            V[j, i] = U[j + 1, i] + U[j - 1, i] + U[j, i + 1] + U[j, i - 1] - 4.0 * U[j, i]
    return V


def laplace_slice(U: FloatArray) -> FloatArray:
    """同じ計算を配列のスライスでまとめて行う（ベクトル化）."""
    V = np.zeros_like(U)
    V[1:-1, 1:-1] = U[2:, 1:-1] + U[:-2, 1:-1] + U[1:-1, 2:] + U[1:-1, :-2] - 4.0 * U[1:-1, 1:-1]
    return V


def laplace_sparse_matrix(m: int) -> sp.csr_array:
    """内部の (m - 2)^2 点に作用する 5 点差分の疎行列（h = 1）."""
    n = m - 2
    T = sp.diags_array([1.0, -2.0, 1.0], offsets=[-1, 0, 1], shape=(n, n))
    eye = sp.eye_array(n)
    return sp.csr_array(sp.kron(eye, T) + sp.kron(T, eye))


def best_time(stmt: str, namespace: dict[str, object], number: int) -> float:
    """timeit で number 回の実行を 5 組くり返し、1 回あたりの最短時間（秒）を返す."""
    times = timeit.repeat(stmt, globals=namespace, number=number, repeat=5)
    return min(times) / number


def simulation(m: int, n_steps: int) -> float:
    """プロファイルの対象: ループ版の 5 点差分を使った陽解法の時間発展."""
    U = np.zeros((m, m))
    U[-1, :] = 1.0
    for _ in range(n_steps):
        U = U + 0.2 * laplace_loop(U)
        U[-1, :] = 1.0
    return float(U[m // 2, m // 2])


def main() -> None:
    """3 つの実装の結果が一致することを確かめ、計算時間を比べる."""
    rng = np.random.default_rng(16)
    m = 202  # 境界を含む格子の大きさ（内部は 200 × 200）
    U = rng.random((m, m))
    A = laplace_sparse_matrix(m)
    ref = laplace_slice(U)
    v_loop = laplace_loop(U)
    v_sparse = (A @ U[1:-1, 1:-1].ravel()).reshape(m - 2, m - 2)
    # 疎行列版は内部の点だけを扱うので、境界の値の寄与を足してから比べる
    b = np.zeros((m - 2, m - 2))
    b[0, :] += U[0, 1:-1]
    b[-1, :] += U[-1, 1:-1]
    b[:, 0] += U[1:-1, 0]
    b[:, -1] += U[1:-1, -1]
    v_sparse += b
    print(f"格子 {m} × {m}（内部 {m - 2} × {m - 2}）")
    print(f"ループ版とスライス版の最大差: {np.max(np.abs(v_loop - ref)):.1e}")
    print(f"疎行列版とスライス版の最大差: {np.max(np.abs(v_sparse - ref[1:-1, 1:-1])):.1e}")

    ns: dict[str, object] = {"U": U, "A": A, "u": U[1:-1, 1:-1].ravel(),
                             "laplace_loop": laplace_loop, "laplace_slice": laplace_slice}
    t_loop = best_time("laplace_loop(U)", ns, 1)
    t_slice = best_time("laplace_slice(U)", ns, 50)
    t_sparse = best_time("A @ u", ns, 50)
    print("1 回あたりの計算時間（目安。環境によって大きく変わる）")
    print(f"  Python の二重ループ  {t_loop * 1e3:9.3f} ms")
    print(f"  NumPy のスライス     {t_slice * 1e3:9.3f} ms （ループの約 {t_loop / t_slice:.0f} 分の 1）")
    print(f"  疎行列とベクトルの積 {t_sparse * 1e3:9.3f} ms")

    # cProfile で、どの関数に時間がかかっているかを調べる
    profiler = cProfile.Profile()
    profiler.enable()
    simulation(102, 20)
    profiler.disable()
    stats = pstats.Stats(profiler).get_stats_profile()
    rows = sorted(stats.func_profiles.items(), key=lambda kv: kv[1].cumtime, reverse=True)
    print()
    print("cProfile の結果（累積時間の多い順に 3 件。時間は目安）")
    print(f"  {'関数':<16} {'呼び出し回数':>12} {'累積時間 [s]':>12}")
    for name, prof in rows[:3]:
        print(f"  {name:<16} {prof.ncalls:>12} {prof.cumtime:>12.3f}")


if __name__ == "__main__":
    main()
