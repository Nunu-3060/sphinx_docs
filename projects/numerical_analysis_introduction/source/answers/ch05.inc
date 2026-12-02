.. _ans-ch05:

連立一次方程式（直接法）
------------------------

.. _ans-ch05-1:

**問 5.1**\ （:ref:`問題に戻る <ex-ch05-1>`）

後退代入の式 :eq:`eq-ch05-back-substitution` で第 :math:`i` 行（:math:`i = 1, \dots, n`）を計算するには、和 :math:`\sum_{j>i} u_{ij} x_j` に乗算 :math:`n - i` 回と、:math:`y_i` から引く減算 :math:`n - i` 回（和をとる加算と最後の減算を合わせて数える）、:math:`u_{ii}` での除算 1 回が必要である。したがって合計は

.. math::

   \sum_{i=1}^{n} \bigl(2(n - i) + 1\bigr) = 2 \cdot \frac{n(n-1)}{2} + n = n^2

となる。前進代入（単位下三角）は除算が無いので :math:`n^2 - n` 回であり、両方で約 :math:`2n^2` 回である。

LU 分解の演算回数は、:math:`\sum_{m=1}^{n-1} m^2 = (n-1)n(2n-1)/6` と :math:`\sum_{m=1}^{n-1} m = (n-1)n/2` を使うと

.. math::

   \sum_{m=1}^{n-1} (2m^2 + m) = \frac{(n-1)n(2n-1)}{3} + \frac{(n-1)n}{2} = \frac{2}{3}n^3 - \frac{1}{2}n^2 - \frac{1}{6}n

となり、主要項は :math:`\frac{2}{3}n^3` である。:math:`n = 10` を代入すると 615 となり、本文のサンプル ``operation_count.py`` の結果と一致する。

.. _ans-ch05-2:

**問 5.2**\ （:ref:`問題に戻る <ex-ch05-2>`）

第 1 列の絶対値が最大なのは第 2 行（3）なので、1 行目と 2 行目を入れ替える。:math:`P = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}`、:math:`PA = \begin{pmatrix} 3 & 4 \\ 1 & 2 \end{pmatrix}` である。乗数は :math:`l_{21} = 1/3` で、2 行目から 1 行目の :math:`1/3` 倍を引くと :math:`u_{22} = 2 - 4/3 = 2/3` となる。したがって

.. math::

   L = \begin{pmatrix} 1 & 0 \\ 1/3 & 1 \end{pmatrix}, \qquad
   U = \begin{pmatrix} 3 & 4 \\ 0 & 2/3 \end{pmatrix}

である。行の入れ替えが 1 回なので :math:`\det P = -1` で、式 :eq:`eq-ch05-det` から :math:`\det A = -1 \times 3 \times 2/3 = -2` となる（:math:`1 \cdot 4 - 2 \cdot 3 = -2` と一致する）。

逆行列は :math:`A^{-1} = \frac{1}{-2}\begin{pmatrix} 4 & -2 \\ -3 & 1 \end{pmatrix} = \begin{pmatrix} -2 & 1 \\ 1.5 & -0.5 \end{pmatrix}` である。行の絶対値の和の最大値は :math:`\|A\|_\infty = 3 + 4 = 7`、:math:`\|A^{-1}\|_\infty = 1.5 + 0.5 = 2` と :math:`2 + 1 = 3` の大きいほうで 3 なので、:math:`\kappa_\infty(A) = 7 \times 3 = 21` である。

.. _ans-ch05-3:

**問 5.3**\ （:ref:`問題に戻る <ex-ch05-3>`）

本文の実行結果から、10 次のヒルベルト行列の条件数は約 :math:`1.6 \times 10^{13}` である。式 :eq:`eq-ch05-rule-of-thumb` の目安では、相対誤差は :math:`\kappa \eps \approx 3.6 \times 10^{-3}` 程度まで大きくなりうるので、保証できるのは :math:`16 - 13 = 3` 桁程度である。実際の誤差は :math:`1.2 \times 10^{-5}`\ （約 5 桁正しい）で、評価式は最悪の場合の上界なのでこれより悲観的になっている。

残差が小さいのは、部分ピボット選択付きの LU 分解が\ **後退安定**\ で、計算した解 :math:`\hat{\bm{x}}` が :math:`(H + \delta H)\hat{\bm{x}} = \bm{b}`\ （:math:`\|\delta H\|/\|H\| \approx \eps`）を満たすからである。残差 :math:`\bm{b} - H\hat{\bm{x}} = \delta H\, \hat{\bm{x}}` は :math:`\eps \|H\|\,\|\hat{\bm{x}}\|` 程度にしかならない。しかし、行列のわずかな変化 :math:`\delta H` に対して解は式 :eq:`eq-ch05-error-bound-matrix` のとおり最大 :math:`\kappa` 倍に拡大されて変わるので、誤差は :math:`\kappa \eps` 程度になりうる。言い換えれば、解法は「ほぼ同じ問題」を正確に解いているが、問題が悪条件なので「ほぼ同じ問題」の解が真の解から大きく離れている。残差が小さいことは解法の良さを示すだけで、解の正しさは条件数が小さいときにしか保証されない。

.. _ans-ch05-4:

**問 5.4**\ （:ref:`問題に戻る <ex-ch05-4>`）

:math:`\det(0.1 I) = 0.1^{100} = 10^{-100}` であり、行列式は極めて小さい。一方、:math:`(0.1 I)^{-1} = 10 I` なので、どのノルムでも :math:`\kappa(0.1 I) = \|0.1 I\|\,\|10 I\| = 0.1 \times 10 = 1` であり、最も条件の良い行列である。方程式 :math:`0.1 I \bm{x} = \bm{b}` の解 :math:`\bm{x} = 10\bm{b}` は何の問題もなく正確に計算できる。

行列式は行列全体を :math:`c` 倍すると :math:`c^n` 倍になり、方程式の尺度（単位の取り方）を変えるだけで大きさがいくらでも変わる。条件数は :math:`\kappa(cA) = \kappa(A)` で尺度によらない。逆に、:math:`\begin{pmatrix} 1 & 10^{10} \\ 0 & 1 \end{pmatrix}` は行列式がちょうど 1 なのに、2 ノルムの条件数は約 :math:`10^{20}` と極めて悪条件である。このように、行列式が小さいことは特異に近いことを意味せず、行列式が 1 程度でも特異に近いことがある。特異に近いかどうかは条件数（または最小特異値と最大特異値の比）で判定する。

.. _ans-ch05-5:

**問 5.5**\ （:ref:`問題に戻る <ex-ch05-5>`）

本文のトーマス法と同じアルゴリズムで、左上の成分 :math:`b_0` だけを変えて解く。比較のため、優対角の行列（対角 3）の結果も示す。

.. literalinclude:: ../examples/exercises/ex05_5_thomas_pivot.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: ex05_5_thomas_pivot.py（トーマス法が破綻する例）

:download:`ex05_5_thomas_pivot.py をダウンロード <../examples/exercises/ex05_5_thomas_pivot.py>`

.. literalinclude:: _generated/outputs/ex05_5_thomas_pivot.txt
   :language: text

条件数は :math:`b_0` によらず約 9.5 と小さく、問題自体は良条件である。``solve_banded`` は部分ピボット選択を行うので、どの場合も誤差は :math:`10^{-15}` 程度である。一方、トーマス法は :math:`b_0 = 10^{-12}` で誤差 :math:`2.4 \times 10^{-4}`、:math:`10^{-14}` で :math:`6.3 \times 10^{-2}` と精度が急に悪化し、:math:`b_0 = 0` では第 0 段で 0 で割って失敗した。

原因は :numref:`ch05-pivot`\ の :math:`2 \times 2` の例と同じである。トーマス法はピボット選択をしない LU 分解なので、:math:`c'_0 = c_0/b_0 = 1/b_0` が巨大になり、次の分母 :math:`b_1 - a_0 c'_0 = 1 - 1/b_0` では :math:`b_1 = 1` の情報が丸めで失われる。その後の後退代入で、:math:`x_0 = d'_0 - c'_0 x_1` の計算において :math:`x_1` の小さな誤差が :math:`1/b_0` 倍に拡大される。:math:`b_0` が小さいほど拡大率が大きくなり、誤差が急に増えていることがこれと合っている（:math:`b_0 = 10^{-8}` ではまだ失われる情報が少なく、誤差は目立たない）。この行列は対角が 1、非対角の和が 2 で優対角ではないので、本文で述べたトーマス法の安全条件を満たさない。優対角の行列（対角 3）ではトーマス法も ``solve_banded`` と同じ精度で解けている。三重対角でも優対角性や正定値性が保証されない行列では、ピボット選択をする ``solve_banded`` を使うべきである。

.. _ans-ch05-6:

**問 5.6**\ （:ref:`問題に戻る <ex-ch05-6>`）

特異値分解 :math:`H = U\Sigma V^\top` の左特異ベクトル :math:`\bm{u}_1`\ （最大特異値）と :math:`\bm{u}_n`\ （最小特異値）を使い、:math:`\bm{b} = \bm{u}_1`、:math:`\delta\bm{b} = \eta \bm{u}_n` とする。:math:`\delta\bm{x}` は線形性から :math:`H\,\delta\bm{x} = \delta\bm{b}` を解いて求める（:math:`\bm{b} + \delta\bm{b}` で解き直して差をとると、:math:`\delta\bm{x}` が :math:`\bm{x}` に比べて小さい場合に丸め誤差に埋もれてしまう）。

.. literalinclude:: ../examples/exercises/ex05_6_error_bound_hilbert.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: ex05_6_error_bound_hilbert.py（評価式の等号が成り立つ例）

:download:`ex05_6_error_bound_hilbert.py をダウンロード <../examples/exercises/ex05_6_error_bound_hilbert.py>`

.. literalinclude:: _generated/outputs/ex05_6_error_bound_hilbert.txt
   :language: text

:math:`\bm{b} = \bm{u}_1` のとき :math:`\bm{x} = \bm{v}_1/\sigma_1`、:math:`\delta\bm{b} = \eta\bm{u}_n` のとき :math:`\delta\bm{x} = \eta\bm{v}_n/\sigma_n` なので、拡大率は :math:`(\eta/\sigma_n)/(1/\sigma_1) / \eta = \sigma_1/\sigma_n = \kappa_2(H)` となり、実験でも :math:`\kappa` の 1.0000 倍になった。これが式 :eq:`eq-ch05-error-bound` の評価式の等号が成り立つ例である。逆に :math:`\bm{b} = \bm{u}_n`、:math:`\delta\bm{b} = \eta\bm{u}_1` とすると拡大率は :math:`1/\kappa` まで小さくなる。ランダムな :math:`\bm{b}` と :math:`\delta\bm{b}` では、:math:`\kappa \approx 1.5 \times 10^{10}` に対して最大でも 44 倍程度で、条件数よりはるかに小さい。ランダムな :math:`\bm{b}` は :math:`\bm{u}_n` 方向の成分ももつので :math:`\|\bm{x}\|` が大きくなり、拡大率が抑えられるからである。条件数は最悪の場合の拡大率であり、実際の右辺と摂動の方向によっては誤差はずっと小さくなる。
