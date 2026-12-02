.. _ans-ch09:

最小二乗法と関数近似
--------------------

.. _ans-ch09-1:

**問 9.1**\ （:ref:`問題に戻る <ex-ch09-1>`）

:math:`F(\bm{c}) = (A\bm{c} - \bm{b})^{\mathrm{T}}(A\bm{c} - \bm{b}) = \bm{c}^{\mathrm{T}}A^{\mathrm{T}}A\bm{c} - 2\bm{b}^{\mathrm{T}}A\bm{c} + \bm{b}^{\mathrm{T}}\bm{b}` である。:math:`A^{\mathrm{T}}A` が対称なので、2 次形式の勾配は :math:`\nabla(\bm{c}^{\mathrm{T}}A^{\mathrm{T}}A\bm{c}) = 2A^{\mathrm{T}}A\bm{c}`、1 次の項の勾配は :math:`\nabla(\bm{b}^{\mathrm{T}}A\bm{c}) = A^{\mathrm{T}}\bm{b}` となる。よって :math:`\nabla F = 2A^{\mathrm{T}}A\bm{c} - 2A^{\mathrm{T}}\bm{b} = \bm{0}` から正規方程式 :math:`A^{\mathrm{T}}A\bm{c} = A^{\mathrm{T}}\bm{b}` が得られる。ヘッセ行列 :math:`2A^{\mathrm{T}}A` は列フルランクなら正定値なので、この点は最小点である。

:math:`A = U\Sigma V^{\mathrm{T}}`\ （:math:`U^{\mathrm{T}}U = I`、:math:`V` は直交行列）を代入すると :math:`A^{\mathrm{T}}A = V\Sigma U^{\mathrm{T}}U\Sigma V^{\mathrm{T}} = V\Sigma^2V^{\mathrm{T}}` となる。これは :math:`A^{\mathrm{T}}A` の固有値分解であり、固有値（= 特異値）は :math:`\sigma_k^2` である。したがって :math:`\cond(A^{\mathrm{T}}A) = \sigma_1^2/\sigma_n^2 = (\sigma_1/\sigma_n)^2 = \cond(A)^2` となる。

QR 分解 :math:`A = QR` では、:math:`Q^{\mathrm{T}}Q = I` より任意の :math:`\bm{x}` について :math:`\|A\bm{x}\|_2^2 = \bm{x}^{\mathrm{T}}R^{\mathrm{T}}Q^{\mathrm{T}}QR\bm{x} = \|R\bm{x}\|_2^2` が成り立つ。特異値は :math:`\|A\bm{x}\|/\|\bm{x}\|` の最大値・最小値などで特徴付けられるので、:math:`A` と :math:`R` の特異値は一致し、:math:`\cond(R) = \cond(A)` となる。あるいは :math:`R^{\mathrm{T}}R = A^{\mathrm{T}}A` から :math:`R` の特異値の 2 乗が :math:`A^{\mathrm{T}}A` の固有値に等しい、と見てもよい。QR 分解による解法は、:math:`\cond(A)` の行列 :math:`R` の三角方程式を解くだけなので、条件数を 2 乗しない。

.. _ans-ch09-2:

**問 9.2**\ （:ref:`問題に戻る <ex-ch09-2>`）

係数行列と右辺は

.. math::

   A = \begin{pmatrix} 1 & 0 \\ 1 & 1 \\ 1 & 2 \\ 1 & 3 \end{pmatrix}, \qquad \bm{b} = \begin{pmatrix} 1 \\ 2 \\ 2 \\ 4 \end{pmatrix}

である。:math:`A^{\mathrm{T}}A` の成分は :math:`\sum 1 = 4`、:math:`\sum x_i = 6`、:math:`\sum x_i^2 = 14`、:math:`A^{\mathrm{T}}\bm{b}` の成分は :math:`\sum y_i = 9`、:math:`\sum x_i y_i = 0 + 2 + 4 + 12 = 18` なので、正規方程式は

.. math::

   \begin{pmatrix} 4 & 6 \\ 6 & 14 \end{pmatrix} \begin{pmatrix} c_0 \\ c_1 \end{pmatrix} = \begin{pmatrix} 9 \\ 18 \end{pmatrix}

となる。行列式は :math:`4 \cdot 14 - 6 \cdot 6 = 20` で、クラメルの公式より :math:`c_0 = (14 \cdot 9 - 6 \cdot 18)/20 = 0.9`、:math:`c_1 = (4 \cdot 18 - 6 \cdot 9)/20 = 0.9` である。当てはめた直線は :math:`y = 0.9 + 0.9x` となる。

残差 :math:`\bm{r} = \bm{b} - A\bm{c}` は :math:`(1 - 0.9, 2 - 1.8, 2 - 2.7, 4 - 3.6) = (0.1, 0.2, -0.7, 0.4)` である。1 列目との内積は :math:`0.1 + 0.2 - 0.7 + 0.4 = 0`、2 列目との内積は :math:`0 + 0.2 - 1.4 + 1.2 = 0` で、残差は両方の列と直交している。1 列目との直交は「残差の和が 0」、つまり最小二乗の直線がデータの重心 :math:`(1.5, 2.25)` を通ることを意味する（:math:`0.9 + 0.9 \times 1.5 = 2.25`）。

.. _ans-ch09-3:

**問 9.3**\ （:ref:`問題に戻る <ex-ch09-3>`）

(1) :math:`k` 次の多項式全体は :math:`k + 1` 次の多項式全体に含まれる（最高次の係数を 0 にすればよい）。最小二乗法はその集合の中で訓練データの残差を最小にするので、集合が広がれば最小値は増えない。したがって訓練 RMSE は次数について単調に減少する（増えない）。19 次（20 個の係数）にすれば補間になり、訓練 RMSE は 0 になる。

(2) 検証データの :math:`y` は真の関数の値に標準偏差 0.15 の雑音を加えたものである。検証データの雑音は訓練データと独立なので、どんなモデルでも予測できず、完全なモデル（真の関数そのもの）を使っても RMSE は雑音の標準偏差 0.15 程度になる。これが検証 RMSE の下限であり、3 次の 0.165 はその近くに達している。

(3) 訓練データの :math:`x` は 0.081 から 0.984 の範囲にしかなく、特に :math:`x = 0` の近くにデータが無い。検証データにはこの範囲の外の点もあり、そこでは多項式を外挿していることになる。高次の多項式は、データの無い区間の端で値が急激に大きくなりやすい（係数のノルムが :math:`10^5` 程度まで大きくなっているのは、大きな項どうしが打ち消し合ってデータに合わせているためで、データの外では打ち消し合いが崩れる）。これは :ref:`8 章 <ch08>`\ のルンゲ現象と同じく、高次の多項式が区間の端で暴れる性質の表れである。訓練データの範囲の内側でも、15 次の多項式はデータ点の間で雑音に合わせて振動しており、検証誤差を大きくしている。

.. _ans-ch09-4:

**問 9.4**\ （:ref:`問題に戻る <ex-ch09-4>`）

式 :eq:`eq-ch09-ridge-svd` をそのまま実装し、拡大行列による解と比べる。

.. literalinclude:: ../examples/exercises/ex09_4_ridge_svd.py
   :language: python
   :pyobject: ridge_svd
   :linenos:
   :caption: ex09_4_ridge_svd.py（フィルター係数によるリッジ回帰）

:download:`ex09_4_ridge_svd.py をダウンロード <../examples/exercises/ex09_4_ridge_svd.py>`

.. literalinclude:: _generated/outputs/ex09_4_ridge_svd.txt
   :language: text

どの :math:`\lambda` でも 2 つの解は丸め誤差の範囲で一致し、係数のノルムも :numref:`ch09-ridge`\ の実行結果と同じである（:math:`\lambda = 10^{-8}` で差がやや大きいのは、拡大行列の条件数 :math:`\sqrt{\sigma_1^2 + \lambda}/\sqrt{\sigma_n^2 + \lambda} \approx 6 \times 10^4` が大きいためである）。

フィルター係数 :math:`f_k = \sigma_k^2/(\sigma_k^2 + \lambda)` は、:math:`\sigma_k \gg \sqrt{\lambda}` で 1、:math:`\sigma_k \ll \sqrt{\lambda}` で 0 に近く、:math:`\sigma_k = \sqrt{\lambda}` でちょうど 1/2 になる。:math:`\lambda = 10^{-8}`\ （:math:`\sqrt{\lambda} = 10^{-4}`）では、:math:`\sigma_k < 10^{-4}` の最後の 4 成分だけが弱められ、残りはほぼそのまま使われる。検証誤差が最小だった :math:`\lambda = 10^{-2}`\ （:math:`\sqrt{\lambda} = 0.1`）では、:math:`\sigma_k \ge 0.23` の最初の 6 成分がほぼ残り、:math:`\sigma_7 = 0.09` が約半分、それ以降はほぼ 0 になる。実質的に 6〜7 個の成分（自由度）だけを使った近似になり、3 次〜6 次程度の多項式と同程度の自由度に抑えられている。:math:`\lambda = 1` では最初の数成分しか残らず、モデルが単純になりすぎて訓練誤差も大きくなる。小さい特異値の成分は :math:`1/\sigma_k` 倍に拡大されて雑音を増幅するので、それを抑えることが過学習の防止になっている。

.. _ans-ch09-5:

**問 9.5**\ （:ref:`問題に戻る <ex-ch09-5>`）

更新量 :math:`\bm{d}_k` を求めた後、:math:`\|\bm{r}(\bm{p}_k + \alpha\bm{d}_k)\|^2 < \|\bm{r}(\bm{p}_k)\|^2` となるまで :math:`\alpha = 1, 1/2, 1/4, \ldots` と縮める（オーバーフローで ``inf`` や ``nan`` になった場合も縮める）。

.. literalinclude:: ../examples/exercises/ex09_5_damped_gauss_newton.py
   :language: python
   :pyobject: gauss_newton
   :linenos:
   :caption: ex09_5_damped_gauss_newton.py（減衰ガウス・ニュートン法）

:download:`ex09_5_damped_gauss_newton.py をダウンロード <../examples/exercises/ex09_5_damped_gauss_newton.py>`

.. literalinclude:: _generated/outputs/ex09_5_damped_gauss_newton.txt
   :language: text

本文の初期値 :math:`(1, 0.5, 0)` では 3 つの方法とも同じ解に収束する。初期値を :math:`(1, 3, 0)` などにすると、素のガウス・ニュートン法は :math:`a \approx 0`、:math:`b < 0` の点で止まり、残差ノルムは 3 前後と正しい解（0.218）よりはるかに大きい。初期値で :math:`b` が大きいと :math:`e^{-bt}` がすぐに 0 になり、線形化が大きくずれた更新量を与える。その結果 :math:`a` がほぼ 0 の点に飛ぶと、ヤコビ行列の :math:`b` についての列 :math:`-a t e^{-bt}` がほぼ 0 になってランク落ちし、モデルは実質的に定数 :math:`c` だけになる。そこでは更新量が小さくなるので、停止条件を満たして止まってしまう。これは最小値ではなく、反復が抜け出せない退化した点である。

減衰ガウス・ニュートン法は、残差の 2 乗和が減る場合だけ更新を受け入れるので、遠すぎる更新を縮めて退化した点への飛躍を防ぎ、どの初期値からも 10〜12 回の反復で正しい解に収束した。SciPy の LM 法（``least_squares(method="lm")``）も、:math:`(J^{\mathrm{T}}J + \mu I)\bm{d} = -J^{\mathrm{T}}\bm{r}` の :math:`\mu` を調整して更新量を制御するので、同程度の関数評価回数で収束している。ただし、どちらの方法も局所的な最小値に収束することしか保証しない。目的関数が複数の局所的な最小値を持つ場合に備えて、初期値をモデルの物理的な意味から見積もること、複数の初期値から試して結果を比べることが大切である。
