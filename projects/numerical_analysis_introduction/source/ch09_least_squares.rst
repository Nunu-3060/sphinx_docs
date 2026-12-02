.. _ch09:

最小二乗法と関数近似
====================

測定データにモデルを当てはめる、多数の観測から少数のパラメータを推定する、複雑な関数を扱いやすい多項式で置き換える、といった作業は、未知数より方程式の多い連立方程式を「最もよく」満たす解を求める問題に帰着する。本章では、その代表的な方法である\ **最小二乗法**\ （method of least squares）を扱う。まず問題を定式化し、教科書で最初に習う正規方程式が数値的には条件数を 2 乗してしまうことを確かめる。続いて、QR 分解と特異値分解（SVD）による安定な解法、ランク落ちへの対処を学ぶ。応用として、多項式近似の次数の選び方と過学習、正則化（リッジ回帰）、チェビシェフ多項式などの直交多項式による関数近似を扱い、最後にパラメータについて非線形なモデルをガウス・ニュートン法と SciPy の ``curve_fit``・``least_squares`` で当てはめる。

.. _ch09-formulation:

最小二乗問題の定式化
--------------------

データ :math:`(x_i, y_i)`\ （:math:`i = 1, \ldots, m`）に、既知の関数 :math:`\phi_1, \ldots, \phi_n` の 1 次結合

.. math::
   :label: eq-ch09-model

   y \approx c_1 \phi_1(x) + c_2 \phi_2(x) + \cdots + c_n \phi_n(x)

を当てはめることを考える。たとえば :math:`\phi_j(x) = x^{j-1}` とすれば :math:`n - 1` 次の多項式による近似である。:math:`A_{ij} = \phi_j(x_i)` を成分とする :math:`m \times n` 行列 :math:`A`、係数のベクトル :math:`\bm{c} = (c_1, \ldots, c_n)^{\mathrm{T}}`、データのベクトル :math:`\bm{b} = (y_1, \ldots, y_m)^{\mathrm{T}}` を使うと、当てはめの条件は :math:`A\bm{c} \approx \bm{b}` と書ける。データの数 :math:`m` が未知数の数 :math:`n` より多い（:math:`m > n`）ので、一般にすべての式を同時に満たす :math:`\bm{c}` は存在しない。そこで、残差 :math:`\bm{r} = \bm{b} - A\bm{c}` の 2 乗和を最小にする

.. math::
   :label: eq-ch09-ls

   \min_{\bm{c}} \|A\bm{c} - \bm{b}\|_2^2 = \min_{\bm{c}} \sum_{i=1}^{m} \left( \sum_{j=1}^{n} A_{ij} c_j - b_i \right)^2

を\ **線形最小二乗問題**\ という。「線形」は、モデルが係数 :math:`\bm{c}` について線形であることを指す。:math:`\phi_j` 自体は :math:`x` について非線形でもかまわない。

2 乗和を使う理由はいくつかある。目的関数が :math:`\bm{c}` について微分可能な 2 次関数になるので、解が連立一次方程式で求まる。また、データの誤差が互いに独立で同じ分散の正規分布に従うとき、最小二乗解は最尤推定量に一致する。一方で、2 乗するために大きく外れたデータ（外れ値）の影響を強く受けるという弱点もある。外れ値がある場合は、残差の絶対値の和を最小にする方法や、SciPy の ``least_squares`` の ``loss`` 引数で使えるロバストな損失関数を検討する。測定ごとに精度が異なる場合は、各式に重み（標準偏差の逆数）を掛けてから最小二乗問題を解く（重み付き最小二乗法）。

本章を通して、:math:`A` は\ **列フルランク**\ （列ベクトルが 1 次独立、:math:`\operatorname{rank} A = n`）であると仮定する。そうでない場合（ランク落ち）は :numref:`ch09-svd`\ で扱う。

.. _ch09-normal:

正規方程式とその問題点
----------------------

正規方程式の導出
^^^^^^^^^^^^^^^^

目的関数 :math:`F(\bm{c}) = \|A\bm{c} - \bm{b}\|_2^2 = \bm{c}^{\mathrm{T}} A^{\mathrm{T}} A \bm{c} - 2 \bm{c}^{\mathrm{T}} A^{\mathrm{T}} \bm{b} + \bm{b}^{\mathrm{T}} \bm{b}` の勾配を 0 とおくと、

.. math::
   :label: eq-ch09-normal

   A^{\mathrm{T}} A \, \bm{c} = A^{\mathrm{T}} \bm{b}

が得られる。これを\ **正規方程式**\ （normal equations）という。:math:`A` が列フルランクなら :math:`A^{\mathrm{T}} A` は対称正定値なので、解はただ 1 つで、それが最小値を与える。

式 :eq:`eq-ch09-normal` は :math:`A^{\mathrm{T}}(\bm{b} - A\bm{c}) = \bm{0}`、つまり「残差 :math:`\bm{r}` が :math:`A` のすべての列と直交する」ことを表している。:numref:`fig-ch09-projection` のように、:math:`A\bm{c}` は :math:`A` の列ベクトルが張る空間（列空間）の中で :math:`\bm{b}` に最も近い点、すなわち :math:`\bm{b}` の列空間への\ **直交射影**\ であり、残差はその空間に垂直である。この幾何学的な見方は、後で QR 分解による解法を理解する鍵になる。

.. figure:: _generated/images/fig_ch09_projection.svg
   :name: fig-ch09-projection
   :width: 60%

   最小二乗解と直交射影（淡い青の平面が :math:`A` の列空間。残差 :math:`\bm{r}` は平面に垂直）

正規方程式は、:math:`A^{\mathrm{T}} A`\ （:math:`n \times n`）を作るのに約 :math:`mn^2` 回、コレスキー分解（:ref:`5 章 <ch05>`）で解くのに約 :math:`n^3/3` 回の演算で済み、最も計算量の少ない解法である。:math:`m \gg n` なら主な費用は :math:`A^{\mathrm{T}} A` を作る部分である。

条件数が 2 乗になる
^^^^^^^^^^^^^^^^^^^

正規方程式の問題は精度にある。:math:`A` の特異値（後述）を :math:`\sigma_1 \ge \cdots \ge \sigma_n > 0` とすると、2 ノルムの条件数（:ref:`5 章 <ch05>`）は :math:`\cond(A) = \sigma_1/\sigma_n` である。一方、:math:`A^{\mathrm{T}} A` の固有値は :math:`\sigma_j^2` なので、

.. math::
   :label: eq-ch09-cond-squared

   \cond(A^{\mathrm{T}} A) = \frac{\sigma_1^2}{\sigma_n^2} = \cond(A)^2

となる。連立一次方程式を後退安定な方法で解いたときの相対誤差は、おおよそ「条件数 × 計算機イプシロン」である（:ref:`3 章 <ch03>`）。したがって、正規方程式を経由すると誤差は :math:`\cond(A)^2 \eps` 程度になる。:math:`\cond(A) = 10^8` なら :math:`\cond(A)^2 = 10^{16}` となり、倍精度（:math:`\eps \approx 2.2 \times 10^{-16}`）では有効数字がほとんど残らない。

最小二乗問題そのものの感度（問題の条件数）は、残差が小さいときは :math:`\cond(A)` 程度、残差が大きいときは :math:`\cond(A)^2 \tan\theta` 程度の項が加わることが知られている（:math:`\theta` は :math:`\bm{b}` と列空間のなす角）。つまり、残差の大きい問題では、どの解法を使っても :math:`\cond(A)^2` に比例する誤差は避けられない。正規方程式の問題は、残差が小さく問題自体は :math:`\cond(A)` 程度の感度しか持たない場合にも、常に :math:`\cond(A)^2` の誤差を生んでしまう点にある。これは :ref:`3 章 <ch03>`\ でいう「悪い問題」ではなく「悪い解き方」の典型例である。

数値実験で確かめる。区間 :math:`[0, 1]` の等間隔の 100 点で、多項式の係数行列（ヴァンデルモンド行列、:ref:`8 章 <ch08>`）\ :math:`A_{ij} = x_i^{j}` を作り、係数の真値をすべて 1 として :math:`\bm{b} = A\bm{c}_{\text{true}}` とする。残差 0 のデータなので、求めた係数の誤差はすべて計算の過程で生じたものである。3 つの解法は次のように書ける。

.. literalinclude:: ../examples/ch09_least_squares/least_squares.py
   :language: python
   :pyobject: solve_normal
   :linenos:
   :caption: least_squares.py（正規方程式による解法）

:download:`least_squares.py をダウンロード <../examples/ch09_least_squares/least_squares.py>`

.. literalinclude:: _generated/outputs/least_squares.txt
   :language: text

次数とともに :math:`\cond(A)` は 1 次増えるごとに約 5.5 倍に増え、:math:`\cond(A^{\mathrm{T}} A)` はその 2 乗で増えている（14 次で :math:`\cond(A^{\mathrm{T}} A)` が :math:`\cond(A)^2 \approx 5 \times 10^{20}` より小さく表示されるのは、計算した :math:`A^{\mathrm{T}} A` 自体が丸め誤差で崩れ、:math:`1/\eps` 程度で頭打ちになるためである）。正規方程式の誤差は :math:`\cond(A)^2 \eps` を目安（上限）として同じ速さで増え、12 次で誤差が 100 % を超えて係数が 1 桁も合わなくなる。QR 分解と ``lstsq``\ （SVD）の誤差は :math:`\cond(A) \eps` 程度以下で、同じ 12 次でも :math:`10^{-8}` 程度にとどまる。:numref:`fig-ch09-cond-squared` は同じ実験を 16 次までグラフにしたものである。

.. figure:: _generated/images/fig_ch09_cond_squared.svg
   :name: fig-ch09-cond-squared
   :width: 100%

   左: ヴァンデルモンド行列の条件数、右: 3 つの解法による係数の相対誤差

正規方程式は、:math:`A` の条件数が小さいことが分かっている場合（列がほぼ直交している、直交多項式を基底に使っている、など）には速くて十分な方法である。条件数が分からない一般の場合は、次の QR 分解か SVD を使う。

.. _ch09-qr:

QR 分解による解法
-----------------

:math:`m \times n` 行列 :math:`A`\ （:math:`m \ge n`、列フルランク）は、列が正規直交な :math:`m \times n` 行列 :math:`Q`\ （:math:`Q^{\mathrm{T}} Q = I`）と対角成分が 0 でない :math:`n \times n` の上三角行列 :math:`R` の積 :math:`A = QR` に分解できる（縮約 QR 分解）。分解の計算法はハウスホルダー変換として :ref:`7 章 <ch07>`\ で説明した。

:math:`Q` の列は :math:`A` の列空間の正規直交基底なので、:math:`\bm{b}` を列空間の成分 :math:`QQ^{\mathrm{T}}\bm{b}` とそれに垂直な成分 :math:`(I - QQ^{\mathrm{T}})\bm{b}` に分けると、三平方の定理から

.. math::
   :label: eq-ch09-qr-split

   \|A\bm{c} - \bm{b}\|_2^2 = \|R\bm{c} - Q^{\mathrm{T}}\bm{b}\|_2^2 + \|(I - QQ^{\mathrm{T}})\bm{b}\|_2^2

となる。第 2 項は :math:`\bm{c}` によらないので、最小値は第 1 項を 0 にする

.. math::
   :label: eq-ch09-qr

   R\bm{c} = Q^{\mathrm{T}} \bm{b}

で達成される。これは上三角の連立方程式なので後退代入で解ける。:math:`\|(I - QQ^{\mathrm{T}})\bm{b}\|_2` は最小の残差ノルムである。式 :eq:`eq-ch09-qr` を正規方程式と比べると、:math:`A^{\mathrm{T}}A = R^{\mathrm{T}}R`\ （:math:`R` は :math:`A^{\mathrm{T}}A` のコレスキー因子）でありながら、:math:`A^{\mathrm{T}}A` を作らずに直接 :math:`R` を求めている点が違う。:math:`\cond(R) = \cond(A)` なので、条件数は 2 乗されない。

.. literalinclude:: ../examples/ch09_least_squares/least_squares.py
   :language: python
   :pyobject: solve_qr
   :linenos:
   :caption: least_squares.py（QR 分解による解法）

``numpy.linalg.qr`` の既定（``mode="reduced"``）は縮約 QR 分解を返す。後退代入には ``scipy.linalg.solve_triangular`` を使っている（``numpy.linalg.solve`` でも解けるが、三角行列であることを使わないので無駄が多い）。ハウスホルダー変換による QR 分解の計算量は約 :math:`2mn^2 - 2n^3/3` 回で、:math:`m \gg n` なら正規方程式の約 2 倍である。精度の面では、ハウスホルダー変換による QR 分解は後退安定であり、前節の実験のとおり誤差は :math:`\cond(A)\eps` 程度に収まる。

.. _ch09-svd:

特異値分解と擬似逆行列、ランク落ち
----------------------------------

特異値分解による最小二乗解
^^^^^^^^^^^^^^^^^^^^^^^^^^

任意の :math:`m \times n` 行列 :math:`A` は、

.. math::
   :label: eq-ch09-svd

   A = U \Sigma V^{\mathrm{T}} = \sum_{k=1}^{r} \sigma_k \bm{u}_k \bm{v}_k^{\mathrm{T}}

と分解できる。これを\ **特異値分解**\ （singular value decomposition、SVD）という。:math:`U = (\bm{u}_1, \ldots)` と :math:`V = (\bm{v}_1, \ldots)` は列が正規直交な行列、:math:`\Sigma` は\ **特異値** :math:`\sigma_1 \ge \sigma_2 \ge \cdots \ge \sigma_r > 0` を対角に並べた行列で、:math:`r` は :math:`A` のランクである。:math:`\sigma_k^2` は :math:`A^{\mathrm{T}}A` の固有値、:math:`\bm{v}_k` はその固有ベクトルである（:ref:`7 章 <ch07>`）。

:math:`\bm{c} = \sum_k \gamma_k \bm{v}_k` と展開して式 :eq:`eq-ch09-ls` に代入すると、:math:`\|A\bm{c} - \bm{b}\|^2 = \sum_{k \le r} (\sigma_k \gamma_k - \bm{u}_k^{\mathrm{T}}\bm{b})^2 + (\text{const})` となるので、最小二乗解は

.. math::
   :label: eq-ch09-svd-solution

   \bm{c} = \sum_{k=1}^{r} \frac{\bm{u}_k^{\mathrm{T}} \bm{b}}{\sigma_k} \bm{v}_k = A^{+} \bm{b}

である。:math:`A^{+} = V \Sigma^{+} U^{\mathrm{T}}`\ （:math:`\Sigma^{+}` は 0 でない特異値の逆数を並べたもの）を\ **擬似逆行列**\ （ムーア・ペンローズ逆行列、Moore-Penrose pseudoinverse）という。:math:`A` が列フルランクなら :math:`A^{+} = (A^{\mathrm{T}}A)^{-1}A^{\mathrm{T}}` であり、式 :eq:`eq-ch09-svd-solution` は正規方程式の解と同じものを、条件数を 2 乗せずに求める。

ランク落ちと最小ノルム解
^^^^^^^^^^^^^^^^^^^^^^^^

:math:`A` の列が 1 次従属（**ランク落ち**、rank deficiency）のとき、正規方程式の :math:`A^{\mathrm{T}}A` は正則でなく、QR 分解の :math:`R` の対角に 0 が現れるので、どちらの方法も破綻する。このとき最小二乗解は無数にあり、零空間 :math:`\{\bm{z} : A\bm{z} = \bm{0}\}` の任意のベクトルを足しても残差は変わらない。式 :eq:`eq-ch09-svd-solution` は :math:`\sigma_k > 0` の成分だけを使うので、零空間の成分を含まない、ノルムが最小の解（**最小ノルム解**）を与える。NumPy の ``numpy.linalg.lstsq`` と ``numpy.linalg.pinv`` は SVD に基づいており、ランク落ちの場合も最小ノルム解を返す。

計算機の上では、特異値がちょうど 0 になることはまれで、「ほとんど 0」の特異値が現れる。:math:`\sigma_k` が小さいと式 :eq:`eq-ch09-svd-solution` で :math:`1/\sigma_k` 倍に拡大されるので、データのわずかな誤差が解を大きく乱す。そこで、:math:`\sigma_k \le \tau \sigma_1` の特異値を 0 とみなして捨てる（**打ち切り SVD**）。このとき使った特異値の数を\ **数値的なランク**\ という。``lstsq`` の ``rcond`` 引数と ``pinv`` の ``rtol`` 引数（NumPy 2.x）がこのしきい値 :math:`\tau` であり、``lstsq`` で ``rcond=None`` とすると計算機イプシロン × :math:`\max(m, n)` が使われる。

.. literalinclude:: ../examples/ch09_least_squares/rank_deficiency.py
   :language: python
   :pyobject: truncated_svd_solve
   :linenos:
   :caption: rank_deficiency.py（打ち切り SVD による最小二乗解）

:download:`rank_deficiency.py をダウンロード <../examples/ch09_least_squares/rank_deficiency.py>`

次の実験では、列が :math:`(1, t, 1 + 2t)` の行列を使う。3 列目は 1 列目 + 2 × 2 列目なので、ちょうどランク 2 である。後半では 3 列目に :math:`10^{-10}` 程度の揺らぎを加え、「ほぼランク落ち」の行列にしている。

.. literalinclude:: _generated/outputs/rank_deficiency.txt
   :language: text

ちょうどランク落ちの場合、最小の特異値は :math:`3 \times 10^{-16}`\ （本来は 0 で、丸め誤差の程度）であり、``lstsq`` はランクを 2 と判定して最小ノルム解を返している。``pinv`` の結果も同じである。零空間の方向 :math:`(1, 2, -1)` を足した解も残差は同じだが、ノルムは大きい。ほぼランク落ちの場合、最小の特異値 :math:`7.9 \times 10^{-11}` は既定のしきい値より大きいので ``rcond=None`` ではランク 3 と判定され、係数が :math:`10^8` 程度の無意味な解になる。残差はわずかに小さくなっているが、これは :math:`10^{-10}` の揺らぎを使って雑音に合わせ込んだ結果にすぎない。しきい値を :math:`10^{-8}` にして小さい特異値を捨てると、ちょうどランク落ちの場合とほぼ同じ解が得られる。

最小二乗問題の 3 つの解法の特徴を\ :numref:`tab-ch09-methods` にまとめる。

.. list-table:: 線形最小二乗問題の解法の比較
   :name: tab-ch09-methods
   :header-rows: 1
   :widths: 18 27 27 28

   * - 解法
     - 計算量（:math:`m \gg n`）
     - 誤差の目安
     - ランク落ち
   * - 正規方程式
     - :math:`mn^2`\ （最も少ない）
     - :math:`\cond(A)^2 \eps`
     - 破綻する
   * - QR 分解
     - :math:`2mn^2`\ （約 2 倍）
     - :math:`\cond(A) \eps`\ （残差が小さいとき）
     - 破綻する（列の入れ替え付き QR なら対処できる）
   * - SVD（``lstsq``）
     - QR 分解の数倍
     - :math:`\cond(A) \eps`\ （残差が小さいとき）
     - 最小ノルム解を返す。数値的なランクを判定できる

実務では、まず ``numpy.linalg.lstsq``\ （または ``scipy.linalg.lstsq``）を使えばよい。行列が非常に大きく、計算量が問題になる場合に QR 分解や（条件数が小さいと分かっていれば）正規方程式を検討する。

.. _ch09-polyfit:

多項式近似と過学習
------------------

最小二乗法の代表的な応用が、データへの多項式の当てはめである。ここでは、:math:`f(x) = \sin 2\pi x` に標準偏差 0.15 の雑音を加えた 20 点の訓練データ（:math:`x` は区間 :math:`[0, 1]` の一様乱数）に、0 次から 15 次の多項式を当てはめる。精度の評価には、同じ方法で別に作った 200 点の\ **検証データ**\ を使う。

.. literalinclude:: ../examples/ch09_least_squares/polynomial_fit.py
   :language: python
   :pyobject: design_matrix
   :linenos:
   :caption: polynomial_fit.py（係数行列）

.. literalinclude:: ../examples/ch09_least_squares/polynomial_fit.py
   :language: python
   :pyobject: fit_polynomial
   :linenos:
   :caption: polynomial_fit.py（多項式の当てはめ）

:download:`polynomial_fit.py をダウンロード <../examples/ch09_least_squares/polynomial_fit.py>`

係数行列を作る前に、:math:`x \in [0, 1]` を :math:`t = 2x - 1 \in [-1, 1]` に写している。:math:`[0, 1]` の単項式 :math:`x^j` は次数が上がるとどれも :math:`x = 1` の近くだけで大きくなる似た形になり、列がほとんど平行になって条件数が大きくなる（前節の実験）。区間を原点について対称にすると、偶数次と奇数次の列が直交に近くなり、条件数はかなり改善する。実行結果は次のとおりである（RMSE は二乗平均平方根誤差）。

.. literalinclude:: _generated/outputs/polynomial_fit.txt
   :language: text

訓練データでの誤差（訓練 RMSE）は、次数を上げるほど単調に減っていく。自由度が増えれば、訓練データにはいくらでも近づけられるからである。ところが、検証データでの誤差（検証 RMSE）は 3 次で最小になり、4〜7 次では 0.17〜0.22 程度で推移した後、8 次以上で急激に悪化する。:numref:`fig-ch09-overfit` の左を見ると、3 次の多項式は真の関数をよく再現しているが、12 次の多項式はデータ点の間や端で大きく振れている。このように、モデルが訓練データの雑音にまで合わせ込んでしまい、新しいデータでの予測が悪くなる現象を\ **過学習**\ （overfitting）という。逆に 1 次・2 次では、そもそもモデルが真の関数の形を表せないので、どちらの誤差も大きい。

.. figure:: _generated/images/fig_ch09_overfit.svg
   :name: fig-ch09-overfit
   :width: 100%

   左: 次数 1・3・12 の多項式の当てはめ、右: 次数と訓練誤差・検証誤差

検証 RMSE は雑音の標準偏差 0.15 より小さくはならない。検証データ自体に雑音が含まれているためで、3 次の 0.165 はほぼこの下限に達している。高次の多項式の検証誤差が極端に大きくなるのは、訓練データが :math:`x = 0.081` から :math:`0.984` の範囲にしか無く、:math:`x = 0` の近くの検証データでは実質的に外挿になっているためでもある。:ref:`8 章 <ch08>`\ のルンゲ現象と同様、高次の多項式は区間の端で暴れやすい。また、次数とともに係数のノルムが急激に大きくなっていることにも注目したい。大きな係数どうしが打ち消し合って訓練データに合わせているのが、過学習の典型的な兆候である。

次数の選び方の基本は、このように\ **訓練に使っていないデータ**\ で誤差を測ることである。データが少なく検証用に分けられない場合は、データを :math:`K` 個に分けて順に検証に回す :math:`K` 分割交差検証（cross-validation）を使う。どの場合も、訓練誤差だけを見て次数を決めてはならない。

.. _ch09-ridge:

正則化（リッジ回帰）
--------------------

次数を下げる代わりに、係数が大きくなること自体に罰則を課して過学習を抑える方法がある。

.. math::
   :label: eq-ch09-ridge

   \min_{\bm{c}} \left( \|A\bm{c} - \bm{b}\|_2^2 + \lambda \|\bm{c}\|_2^2 \right) \qquad (\lambda > 0)

をリッジ回帰（ridge regression）またはチホノフ正則化（Tikhonov regularization）という。:math:`\lambda` を\ **正則化パラメータ**\ という。勾配を 0 とおくと :math:`(A^{\mathrm{T}}A + \lambda I)\bm{c} = A^{\mathrm{T}}\bm{b}` が得られる。:math:`A^{\mathrm{T}}A + \lambda I` の固有値は :math:`\sigma_k^2 + \lambda` なので、条件数は :math:`(\sigma_1^2 + \lambda)/(\sigma_n^2 + \lambda)` に下がり、ランク落ちしていても解が一意に決まる。

SVD を使うと、正則化の働きがはっきり分かる。式 :eq:`eq-ch09-svd-solution` と同様に計算すると、リッジ回帰の解は

.. math::
   :label: eq-ch09-ridge-svd

   \bm{c}_\lambda = \sum_{k=1}^{n} f_k \frac{\bm{u}_k^{\mathrm{T}} \bm{b}}{\sigma_k} \bm{v}_k, \qquad f_k = \frac{\sigma_k^2}{\sigma_k^2 + \lambda}

となる。**フィルター係数** :math:`f_k` は、:math:`\sigma_k^2 \gg \lambda` の成分ではほぼ 1、:math:`\sigma_k^2 \ll \lambda` の成分ではほぼ 0 である。つまりリッジ回帰は、雑音を大きく拡大する小さい特異値の成分を滑らかに弱めている。打ち切り SVD が成分を 0 か 1 で切り捨てるのに対し、リッジ回帰は連続的に重みを付ける方法といえる（:ref:`問 9.4 <ex-ch09-4>` で確かめる）。

数値計算では、正規方程式の形を作ると条件数が 2 乗されるので、:math:`\lambda` が小さいときに精度が落ちる。代わりに、式 :eq:`eq-ch09-ridge` が

.. math::
   :label: eq-ch09-ridge-aug

   \min_{\bm{c}} \left\| \begin{pmatrix} A \\ \sqrt{\lambda} I \end{pmatrix} \bm{c} - \begin{pmatrix} \bm{b} \\ \bm{0} \end{pmatrix} \right\|_2^2

という通常の最小二乗問題と同じであることを使い、拡大した行列に ``lstsq`` を適用すればよい。

.. literalinclude:: ../examples/ch09_least_squares/ridge_regression.py
   :language: python
   :pyobject: ridge_solve
   :linenos:
   :caption: ridge_regression.py（拡大行列によるリッジ回帰）

:download:`ridge_regression.py をダウンロード <../examples/ch09_least_squares/ridge_regression.py>`

前節と同じデータで、15 次の多項式に正則化を加えた結果は次のとおりである。

.. literalinclude:: _generated/outputs/ridge_regression.txt
   :language: text

:math:`\lambda = 0`\ （正則化なし）では検証 RMSE が 269 と破綻しているが、:math:`\lambda` を大きくすると係数のノルムが小さくなり、:math:`\lambda = 10^{-2}` で検証 RMSE は 0.166 まで下がる。これは前節で最もよかった 3 次の多項式（0.165）とほぼ同じである。さらに :math:`\lambda` を大きくすると、今度はモデルが真の関数に合わせきれなくなり、訓練誤差・検証誤差とも増える。:numref:`fig-ch09-ridge` のように、:math:`\lambda` は「データへの当てはまり」と「解の滑らかさ（係数の小ささ）」の釣り合いを決めるつまみである。:math:`\lambda` の選び方には、検証データや交差検証のほか、L 曲線法や一般化交差検証（GCV）などの方法がある。実行結果の末尾は、正規方程式で解いた場合との差である。:math:`\lambda = 10^{-10}` では :math:`A^{\mathrm{T}}A + \lambda I` の条件数が大きいため、相対差が :math:`3 \times 10^{-6}` と大きく、拡大行列による解法のほうが信頼できる。

.. figure:: _generated/images/fig_ch09_ridge.svg
   :name: fig-ch09-ridge
   :width: 100%

   左: 15 次の多項式のリッジ回帰（:math:`\lambda` ごと）、右: :math:`\lambda` と訓練誤差・検証誤差

なお、ここでは簡単のため定数項 :math:`c_0` も罰則に含めた。統計の回帰分析では、データの平均を引いてから定数項を除いて正則化するのが普通である。機械学習のライブラリ（scikit-learn など）のリッジ回帰もその流儀に従っている。

.. _ch09-orthogonal:

直交多項式による近似
--------------------

関数の内積と直交多項式
^^^^^^^^^^^^^^^^^^^^^^

これまでは離散的なデータへの当てはめを考えたが、関数 :math:`f` そのものを区間 :math:`[a, b]` 全体で多項式に近似したい場合もある。このときは、データの 2 乗和の代わりに、重み関数 :math:`w(x) > 0` を使った関数の\ **内積**\ とノルム

.. math::
   :label: eq-ch09-inner-product

   \langle f, g \rangle = \int_a^b f(x) g(x) w(x) \, dx, \qquad \|f\| = \sqrt{\langle f, f \rangle}

を使って :math:`\|f - p\|` を最小にする。:math:`p = \sum_k c_k \phi_k` とおくと、正規方程式は :math:`\sum_j \langle \phi_i, \phi_j \rangle c_j = \langle \phi_i, f \rangle` になる。基底に単項式 :math:`1, x, x^2, \ldots` を使うと、係数行列 :math:`\langle x^i, x^j \rangle` は（区間 :math:`[0, 1]`、:math:`w = 1` なら）悪名高いヒルベルト行列（:ref:`5 章 <ch05>`）になり、極めて悪条件である。

そこで、基底を互いに直交する多項式 :math:`\langle \phi_i, \phi_j \rangle = 0`\ （:math:`i \ne j`）に取り替える。これを\ **直交多項式**\ （orthogonal polynomials）という。直交多項式を使うと正規方程式の係数行列が対角になり、連立方程式を解かずに

.. math::
   :label: eq-ch09-orthogonal-coef

   c_k = \frac{\langle f, \phi_k \rangle}{\langle \phi_k, \phi_k \rangle}

で係数が求まる。しかも、次数を上げて項を追加しても、それまでの係数は変わらない。代表的な直交多項式は次の 2 つである。

* **ルジャンドル多項式**\ （Legendre polynomials）\ :math:`P_k(x)`: 区間 :math:`[-1, 1]`、重み :math:`w(x) = 1`。:math:`P_0 = 1`、:math:`P_1 = x`、:math:`(k+1)P_{k+1} = (2k+1)xP_k - kP_{k-1}`。
* **チェビシェフ多項式**\ （Chebyshev polynomials）\ :math:`T_k(x)`: 区間 :math:`[-1, 1]`、重み :math:`w(x) = 1/\sqrt{1 - x^2}`。:math:`T_0 = 1`、:math:`T_1 = x`、:math:`T_{k+1} = 2xT_k - T_{k-1}`。

どちらも 3 項の漸化式で次々に計算できる。これは直交多項式に共通の性質である。また、:math:`k` 次の直交多項式は区間内に :math:`k` 個の異なる実数の零点を持つ。ルジャンドル多項式の零点は :ref:`11 章 <ch11>`\ のガウス求積（ガウス・ルジャンドル公式）の節点として使われる。

チェビシェフ多項式
^^^^^^^^^^^^^^^^^^

チェビシェフ多項式は、:math:`x = \cos\theta` とおくと

.. math::
   :label: eq-ch09-chebyshev

   T_k(\cos\theta) = \cos k\theta

という簡単な形になる。漸化式は三角関数の加法定理 :math:`\cos(k+1)\theta + \cos(k-1)\theta = 2\cos\theta\cos k\theta` そのものである。:numref:`fig-ch09-chebyshev-polys` のように、:math:`T_k` は区間 :math:`[-1, 1]` で :math:`-1` と :math:`1` の間を振動し、:math:`|T_k(x)| \le 1` を満たす。最高次の係数は :math:`2^{k-1}`\ （:math:`k \ge 1`）である。:ref:`8 章 <ch08>`\ でルンゲ現象を抑えたチェビシェフ点は :math:`T_{n+1}` の零点であり、節点多項式が :math:`T_{n+1}/2^n` になることが :math:`\max|w| = 2^{-n}` の理由であった。

.. figure:: _generated/images/fig_ch09_chebyshev_polys.svg
   :name: fig-ch09-chebyshev-polys
   :width: 85%

   チェビシェフ多項式 :math:`T_0, \ldots, T_5`

関数 :math:`f` を :math:`f(x) = \sum_k c_k T_k(x)` とチェビシェフ多項式で展開したものを\ **チェビシェフ級数**\ という。:math:`x = \cos\theta` と置換すれば、これは :math:`f(\cos\theta)` のフーリエ余弦級数にほかならない。そのため、係数の減り方は :math:`f` の滑らかさで決まる。区間の近くに特異点を持たない解析的な関数では係数が指数関数的に減り、:math:`k` 回微分できる程度の関数では :math:`k` に応じた多項式の速さで減る。

係数を式 :eq:`eq-ch09-orthogonal-coef` の積分で求める代わりに、チェビシェフ点で補間しても、ほぼ同じ（最良の近似に近い）多項式が得られる。NumPy の ``numpy.polynomial.Chebyshev.interpolate`` はこの方法で、関数を渡すとチェビシェフ点（第 1 種、:ref:`8 章 <ch08>`\ の式 :eq:`eq-ch08-chebyshev-nodes` と同じ）で補間したチェビシェフ級数を返す。

.. literalinclude:: ../examples/ch09_least_squares/chebyshev_approx.py
   :language: python
   :pyobject: chebyshev_approx
   :linenos:
   :caption: chebyshev_approx.py（チェビシェフ近似）

:download:`chebyshev_approx.py をダウンロード <../examples/ch09_least_squares/chebyshev_approx.py>`

性質の異なる 3 つの関数、解析的な :math:`e^x`、極を区間の近く（:math:`\pm i/5`）に持つルンゲ関数 :math:`1/(1 + 25x^2)`、:math:`x = 0` で微分できない :math:`|x|` で調べた結果は次のとおりである。ルンゲ関数と :math:`|x|` は偶関数なので、奇数番目の係数は 0 である。そこで表と図には偶数番目の係数を示した（:math:`e^x` の奇数番目の係数も偶数番目と同様の速さで減る）。係数は 1024 次の補間の係数の先頭を使って求めた。補間の係数には高次の成分が折り返して加わる（エイリアシング）が、次数を十分高くすればその影響は小さく、チェビシェフ級数の係数のよい近似になる。

.. literalinclude:: _generated/outputs/chebyshev_approx.txt
   :language: text

.. figure:: _generated/images/fig_ch09_chebyshev_coef.svg
   :name: fig-ch09-chebyshev-coef
   :width: 100%

   左: チェビシェフ係数 :math:`|c_k|`\ （偶数番目）、右: 次数と最大誤差

:math:`e^x` の係数は非常に速く減り、16 次で計算機イプシロンの程度に達する。それ以上次数を上げても誤差は :math:`10^{-14}` 程度から減らず、むしろ丸め誤差の蓄積でわずかに増えていく。ルンゲ関数の係数も指数関数的に減るが、極が区間に近いぶん減り方は遅い。誤差の値は :ref:`8 章 <ch08>`\ のチェビシェフ点での補間の表と一致している（同じ節点で同じ多項式を作っているため）。:math:`|x|` は微分できない点を持つので、係数は :math:`O(k^{-2})` でしか減らず、最大誤差は :math:`O(1/n)`\ （:numref:`fig-ch09-chebyshev-coef` の右の傾き :math:`-1`）でゆっくり減る。このように、係数の減り方を見れば、近似がどの程度の次数で十分か、関数に特異な点が無いかを判断できる。

実行結果の後半は、区間 :math:`[-1, 1]` の 200 点での係数行列の条件数の比較である。単項式の基底では 40 次で :math:`10^{14}` を超えるのに対し、チェビシェフ多項式の基底（``numpy.polynomial.chebyshev.chebvander``）では 40 次でも 10 未満である。直交多項式の基底は、離散的なデータの最小二乗法でも条件数をほとんど悪化させない。雑音のあるデータへの当てはめには ``Chebyshev.fit(x, y, deg)`` が使え、内部で区間を :math:`[-1, 1]` に写してからチェビシェフ多項式の基底で最小二乗問題を解いている。高次の多項式で近似するときは、単項式ではなく ``numpy.polynomial`` のチェビシェフ多項式やルジャンドル多項式（``Legendre``）の基底を使うのがよい。

.. _ch09-nonlinear:

非線形最小二乗法
----------------

ガウス・ニュートン法
^^^^^^^^^^^^^^^^^^^^

モデルがパラメータについて非線形な場合、たとえば減衰の過程を表す

.. math::
   :label: eq-ch09-decay-model

   y = a e^{-bt} + c

のパラメータ :math:`\bm{p} = (a, b, c)` をデータ :math:`(t_i, y_i)` から推定する問題は、残差 :math:`r_i(\bm{p}) = a e^{-bt_i} + c - y_i` の 2 乗和 :math:`F(\bm{p}) = \|\bm{r}(\bm{p})\|_2^2` の最小化になる。これを\ **非線形最小二乗問題**\ という。:math:`b` が指数の中にあるので、もはや連立一次方程式では解けず、反復法が必要になる。

**ガウス・ニュートン法**\ （Gauss-Newton method）は、現在の近似 :math:`\bm{p}_k` のまわりで残差を 1 次まで展開し、

.. math::
   :label: eq-ch09-gauss-newton

   \bm{r}(\bm{p}_k + \bm{d}) \approx \bm{r}(\bm{p}_k) + J(\bm{p}_k) \bm{d}, \qquad \bm{d}_k = \arg\min_{\bm{d}} \|J(\bm{p}_k)\bm{d} + \bm{r}(\bm{p}_k)\|_2^2

として線形最小二乗問題を解き、:math:`\bm{p}_{k+1} = \bm{p}_k + \bm{d}_k` と更新する方法である。:math:`J_{ij} = \partial r_i / \partial p_j` は残差の\ **ヤコビ行列**\ である。各反復は前節までの線形最小二乗問題そのものなので、正規方程式 :math:`J^{\mathrm{T}}J\bm{d} = -J^{\mathrm{T}}\bm{r}` を作らずに ``lstsq`` で解くのがよい。

ニュートン法（:ref:`4 章 <ch04>`）との関係を見ておく。:math:`F` の勾配は :math:`2J^{\mathrm{T}}\bm{r}`、ヘッセ行列は :math:`2(J^{\mathrm{T}}J + \sum_i r_i \nabla^2 r_i)` である。ガウス・ニュートン法は、ヘッセ行列の第 2 項（残差 × 残差の 2 階微分）を無視したニュートン法にあたる。2 階微分が要らないのが利点で、無視した項は残差が小さいほど小さい。そのため、解での残差が 0 の問題では 2 次収束し、残差が 0 でない問題では 1 次収束になる。1 次収束の速さは、残差と非線形性が小さいほど速い。

.. literalinclude:: ../examples/ch09_least_squares/gauss_newton_fit.py
   :language: python
   :pyobject: gauss_newton
   :linenos:
   :caption: gauss_newton_fit.py（ガウス・ニュートン法）

:download:`gauss_newton_fit.py をダウンロード <../examples/ch09_least_squares/gauss_newton_fit.py>`

真のパラメータ :math:`(2, 1.3, 0.5)` のモデルに標準偏差 0.05 の雑音を加えた 30 点のデータに、初期値 :math:`(1, 0.5, 0)` から当てはめた結果は次のとおりである。

.. literalinclude:: _generated/outputs/gauss_newton_fit.txt
   :language: text

最初の 4 回ほどで残差ノルムが急に減り、その後は更新量 :math:`\|\bm{d}_k\|` が毎回ほぼ一定の比（約 0.036 倍）で減っている（:numref:`fig-ch09-gauss-newton`）。残差が 0 でない問題なので、理論どおり 1 次収束である。ただし比が小さいので、実用上は十分速い。推定値は真値に近く、ずれは雑音による推定の誤差である。

.. figure:: _generated/images/fig_ch09_gauss_newton.svg
   :name: fig-ch09-gauss-newton
   :width: 100%

   左: データと当てはめたモデル、右: ガウス・ニュートン法の更新量のノルム

レーベンバーグ・マーカート法と SciPy
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

ガウス・ニュートン法は、初期値が解から遠いと発散したり、意味の無い点に止まったりする（:ref:`問 9.5 <ex-ch09-5>`）。線形化 :eq:`eq-ch09-gauss-newton` が成り立つのは :math:`\bm{p}_k` の近くだけなのに、遠くまで一気に進もうとするためである。対策として、更新量を縮める直線探索や、**レーベンバーグ・マーカート法**\ （Levenberg-Marquardt method、LM 法）が使われる。LM 法は :math:`(J^{\mathrm{T}}J + \mu I)\bm{d} = -J^{\mathrm{T}}\bm{r}` を解く。:math:`\mu` が小さければガウス・ニュートン法、大きければ短い最急降下法の歩みになり、反復がうまく進めば :math:`\mu` を小さく、進まなければ大きくする。これは、線形化が信頼できる範囲（信頼領域）の中で更新量を決める\ **信頼領域法**\ の一種と見ることができる。リッジ回帰の式 :eq:`eq-ch09-ridge` と同じ形をしていることにも注意したい。

SciPy では次の 2 つの関数を使う。

* ``scipy.optimize.curve_fit(f, xdata, ydata, p0)``: モデル関数 ``f(x, *params)`` とデータを渡す。パラメータの範囲の制約（``bounds``）が無ければ既定で LM 法（MINPACK）を使う。戻り値は推定値と、推定値の共分散行列の推定 ``pcov`` である。``numpy.sqrt(numpy.diag(pcov))`` がパラメータの標準誤差の目安になる。
* ``scipy.optimize.least_squares(fun, x0, jac=...)``: 残差ベクトルを返す関数を渡す、より一般的な関数である。既定の手法は範囲の制約を扱える信頼領域法（``method="trf"``）で、ロバストな損失関数（``loss``）も使える。ヤコビ行列を与えなければ差分で近似する（差分の誤差は :ref:`10 章 <ch10>`）。

.. literalinclude:: ../examples/ch09_least_squares/curve_fit_example.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: curve_fit_example.py（curve_fit と least_squares）

:download:`curve_fit_example.py をダウンロード <../examples/ch09_least_squares/curve_fit_example.py>`

.. literalinclude:: _generated/outputs/curve_fit_example.txt
   :language: text

3 つの方法は表示した桁まで同じ解に収束している。``curve_fit`` の標準誤差は、たとえば :math:`b` について 0.044 であり、真値 1.3 と推定値 1.323 の差はその範囲に収まっている。標準誤差は、残差から推定した雑音の大きさと、解での :math:`(J^{\mathrm{T}}J)^{-1}` から求めたもので、モデルが正しく雑音が独立な正規分布に従うという仮定のもとでの目安である。測定の誤差が既知なら ``sigma`` と ``absolute_sigma=True`` を指定する。

非線形最小二乗法では、どの方法を使っても\ **初期値の選び方**\ が重要である。目的関数が複数の局所的な最小値を持つことがあり、反復法は初期値の近くの最小値にしか収束しない。モデルの物理的な意味（:math:`c` は :math:`t \to \infty` での値、:math:`a + c` は :math:`t = 0` での値、など）からおおよその値を見積もって初期値にするのがよい。

まとめ
------

* 線形最小二乗問題 :math:`\min\|A\bm{c} - \bm{b}\|_2` の解では、残差が :math:`A` の列空間に直交する（直交射影）。
* 正規方程式 :math:`A^{\mathrm{T}}A\bm{c} = A^{\mathrm{T}}\bm{b}` は計算量が最も少ないが、条件数が :math:`\cond(A)^2` に 2 乗され、誤差は :math:`\cond(A)^2\eps` 程度になる。ヴァンデルモンド行列では 12 次で係数がまったく合わなくなった。
* QR 分解（:math:`R\bm{c} = Q^{\mathrm{T}}\bm{b}`）と SVD（``numpy.linalg.lstsq``）は条件数を 2 乗せず、残差が小さい問題では誤差 :math:`\cond(A)\eps` 程度で解ける。ランク落ちには SVD を使い、小さい特異値を捨てて最小ノルム解を求める。
* 多項式近似では、次数を上げると訓練誤差は減り続けるが、検証誤差はある次数から増える（過学習）。次数は訓練に使っていないデータで選ぶ。区間を :math:`[-1, 1]` に写すと条件数が改善する。
* リッジ回帰は係数のノルムに罰則を課し、小さい特異値の成分をフィルター係数 :math:`\sigma_k^2/(\sigma_k^2 + \lambda)` で弱める。拡大行列の最小二乗問題として解く。
* 直交多項式を基底にすると、係数が内積だけで求まり、条件数もほとんど悪化しない。チェビシェフ級数の係数の減り方は関数の滑らかさを反映し、解析的な関数では指数関数的に減る。
* 非線形最小二乗問題にはガウス・ニュートン法（残差 0 なら 2 次収束、そうでなければ 1 次収束）や LM 法を使う。SciPy では ``curve_fit`` と ``least_squares`` を使い、初期値を物理的な考察から選ぶ。

確認問題
--------

.. _ex-ch09-1:

**問 9.1**\ （計算・導出）\ :math:`F(\bm{c}) = \|A\bm{c} - \bm{b}\|_2^2` の勾配を計算して正規方程式（式 :eq:`eq-ch09-normal`）を導け。また、:math:`A = U\Sigma V^{\mathrm{T}}` を使って :math:`\cond(A^{\mathrm{T}}A) = \cond(A)^2` を示し、QR 分解 :math:`A = QR` では :math:`\cond(R) = \cond(A)` となることを示せ。:ref:`→ 解答 <ans-ch09-1>`

.. _ex-ch09-2:

**問 9.2**\ （計算・導出）4 点 :math:`(0, 1), (1, 2), (2, 2), (3, 4)` に直線 :math:`y = c_0 + c_1 x` を最小二乗法で当てはめよ。正規方程式を手で作って解き、残差のベクトルが係数行列の 2 つの列と直交していることを確かめよ。:ref:`→ 解答 <ans-ch09-2>`

.. _ex-ch09-3:

**問 9.3**\ （考察）\ :numref:`ch09-polyfit`\ の実験について、次の問いに答えよ。(1) 訓練 RMSE が次数とともに単調に減るのはなぜか。(2) 検証 RMSE が 0.15 程度より小さくならないのはなぜか。(3) 15 次の多項式の検証 RMSE が極端に大きくなる理由を、訓練データの :math:`x` の範囲と :ref:`8 章 <ch08>`\ のルンゲ現象に関連付けて説明せよ。:ref:`→ 解答 <ans-ch09-3>`

.. _ex-ch09-4:

**問 9.4**\ （実装）リッジ回帰の解を、SVD とフィルター係数を使う式 :eq:`eq-ch09-ridge-svd` で計算する関数を作り、:numref:`ch09-ridge`\ と同じデータ（20 点、15 次）で拡大行列による解と一致することを確かめよ。:math:`\lambda = 10^{-8}, 10^{-2}, 1` のフィルター係数を表示し、どの成分が弱められているかを考察せよ。:ref:`→ 解答 <ans-ch09-4>`

.. _ex-ch09-5:

**問 9.5**\ （実装）\ :numref:`ch09-nonlinear`\ の問題で、初期値を :math:`(1, 3, 0)`、:math:`(1, 5, 0)`、:math:`(1, 0, 1)` に変えてガウス・ニュートン法を実行し、結果を調べよ。次に、残差の 2 乗和が減るまで更新量を半分ずつ縮める直線探索を加えた「減衰ガウス・ニュートン法」を実装し、``least_squares(method="lm")`` と比べよ。:ref:`→ 解答 <ans-ch09-5>`
