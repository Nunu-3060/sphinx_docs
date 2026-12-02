.. _ch05:

連立一次方程式（直接法）
========================

この章では、連立一次方程式 :math:`A\bm{x} = \bm{b}` を有限回の演算で解く\ **直接法**\ を学ぶ。連立一次方程式は数値計算で最も頻繁に解かれる問題であり、偏微分方程式の離散化（:ref:`14 章 <ch14>`）、最小二乗法（:ref:`9 章 <ch09>`）、多変数のニュートン法（:ref:`4 章 <ch04>`）、陰解法（:ref:`12 章 <ch12>`）など、本書の多くの手法が内部でこれを解いている。本章では、ガウスの消去法とその行列による表現である LU 分解を出発点に、ピボット選択が必要な理由、対称正定値行列のためのコレスキー分解、三重対角行列を :math:`O(n)` で解くトーマス法を説明する。後半では、解の誤差を評価する道具である行列のノルムと条件数を詳しく扱い、「逆行列を求めずに解く」べき理由を誤差と計算量の両面から確かめる。大規模な疎行列に向く反復法は :ref:`6 章 <ch06>`\ で扱う。

.. _ch05-setting:

問題の設定と計算量
------------------

:math:`A` を :math:`n \times n` の正則な行列、:math:`\bm{b}` を長さ :math:`n` のベクトルとし、:math:`A\bm{x} = \bm{b}` を満たす :math:`\bm{x}` を求める。:math:`A` が正則なら解はただ 1 つ存在する。線形代数の授業で習うクラメルの公式は解を行列式の比で表すが、行列式を定義どおり計算すると :math:`n!` 個の項の和になり、:math:`n = 20` でも約 :math:`2.4 \times 10^{18}` 項と、計算機では到底扱えない。数値計算では、次節以降のように行列を三角行列に変形する方法を使う。

直接法の手間は\ **浮動小数点演算の回数**\ （加減乗除の回数。flop と数える）で見積もる。演算回数は実行時間の目安になり、計算機によらず比べられる。実際の実行時間はメモリアクセスやキャッシュ、BLAS・LAPACK の最適化に大きく左右されるので、本章では時間ではなく演算回数で比べる。:numref:`tab-ch05-cost` に本章で扱う手法の演算回数をまとめる（:math:`n` が大きいときの主要項）。

.. list-table:: 直接法の演算回数（主要項）
   :name: tab-ch05-cost
   :header-rows: 1
   :widths: 40 25 35

   * - 計算
     - 演算回数
     - 備考
   * - LU 分解（ガウスの消去法の前進消去）
     - :math:`\frac{2}{3} n^3`
     - 密行列
   * - 前進代入 + 後退代入
     - :math:`2 n^2`
     - 右辺 1 本あたり
   * - コレスキー分解
     - :math:`\frac{1}{3} n^3`
     - 対称正定値行列
   * - トーマス法
     - :math:`8 n`
     - 三重対角行列
   * - 逆行列の計算
     - :math:`2 n^3`
     - LU 分解を含む

演算回数を数えるサンプルを実行すると、実際の回数と主要項の比は :math:`n` が大きくなるにつれて 1 に近づく。:numref:`fig-ch05-operation-count` は同じ結果を両対数グラフに描いたもので、傾き 3・2・1 の直線に沿っている（傾きの読み方は :ref:`3 章 <ch03>`）。:math:`n` を 10 倍にすると、LU 分解の手間は 1000 倍、代入は 100 倍、トーマス法は 10 倍になる。目安として、:math:`n = 1000` の密行列の LU 分解は約 :math:`6.7 \times 10^8` 回の演算であり、最近の PC では 1 秒もかからないが、:math:`n = 10^5` になると :math:`10^{15}` 回を超え、記憶容量（:math:`n^2` 個の成分で 80 GB）も含めて密行列の直接法は現実的でなくなる。

.. literalinclude:: _generated/outputs/operation_count.txt
   :language: text

:download:`operation_count.py をダウンロード <../examples/ch05_linear_direct/operation_count.py>`

.. figure:: _generated/images/fig_ch05_operation_count.svg
   :name: fig-ch05-operation-count
   :width: 80%

   LU 分解・前進後退代入・トーマス法の演算回数

.. _ch05-gauss:

ガウスの消去法と後退代入
------------------------

前進消去
^^^^^^^^

**ガウスの消去法**\ （Gaussian elimination）は、方程式の行の定数倍を他の行から引く操作を繰り返して、係数行列を上三角行列に変形する方法である。第 :math:`k` 段（:math:`k = 1, \dots, n-1`）では、第 :math:`k` 行を使って第 :math:`k+1` 行以下の第 :math:`k` 列の成分を 0 にする。対角成分 :math:`a_{kk}^{(k)}` を\ **ピボット**\ と呼び、:math:`i > k` の各行について

.. math::
   :label: eq-ch05-elimination

   \begin{aligned}
   l_{ik} &= \frac{a_{ik}^{(k)}}{a_{kk}^{(k)}}, \\
   a_{ij}^{(k+1)} &= a_{ij}^{(k)} - l_{ik}\, a_{kj}^{(k)} \quad (j = k, \dots, n), \\
   b_{i}^{(k+1)} &= b_{i}^{(k)} - l_{ik}\, b_{k}^{(k)}
   \end{aligned}

と更新する。:math:`l_{ik}` を\ **乗数**\ という。:math:`n - 1` 段の後、係数行列は上三角行列 :math:`U` になり、方程式は :math:`U\bm{x} = \bm{y}` の形になる。この段階を\ **前進消去**\ と呼ぶ。

第 :math:`k` 段では、:math:`m = n - k` 行のそれぞれについて乗数の計算に除算 1 回、行の更新に乗算と減算を :math:`m` 回ずつ行う（第 :math:`k` 列は 0 になることが分かっているので計算しない）。したがって係数行列の前進消去の演算回数は

.. math::
   :label: eq-ch05-lu-count

   \sum_{m=1}^{n-1} (2m^2 + m) = \frac{2}{3} n^3 + O(n^2)

である。右辺の更新は :math:`n^2` 回程度で、主要項には影響しない。

後退代入
^^^^^^^^

上三角の方程式 :math:`U\bm{x} = \bm{y}` は、最後の行から順に

.. math::
   :label: eq-ch05-back-substitution

   x_i = \frac{1}{u_{ii}} \left( y_i - \sum_{j=i+1}^{n} u_{ij} x_j \right), \qquad i = n, n-1, \dots, 1

で解ける。これを\ **後退代入**\ という。第 :math:`i` 行の計算は乗算と減算が :math:`n - i` 回ずつと除算 1 回なので、合計は :math:`n^2` 回である。前進消去の :math:`\frac{2}{3}n^3` に比べれば無視できる。

実装は次のとおりである。後退代入の内側の和は NumPy の内積 ``@`` で計算している。前進消去では、引数 ``pivoting`` で次節の部分ピボット選択の有無を切り替えられるようにした。

.. literalinclude:: ../examples/ch05_linear_direct/gauss_elimination.py
   :language: python
   :pyobject: back_substitution
   :linenos:
   :caption: gauss_elimination.py（後退代入）

.. literalinclude:: ../examples/ch05_linear_direct/gauss_elimination.py
   :language: python
   :pyobject: gauss_elimination
   :linenos:
   :caption: gauss_elimination.py（ガウスの消去法）

:download:`gauss_elimination.py をダウンロード <../examples/ch05_linear_direct/gauss_elimination.py>`

.. _ch05-pivot:

ピボット選択
------------

ピボットが 0 や小さい値になる場合
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

式 :eq:`eq-ch05-elimination` はピボット :math:`a_{kk}^{(k)}` で割るので、ピボットが 0 になると計算できない。例えば :math:`A = \begin{pmatrix} 0 & 1 \\ 1 & 1 \end{pmatrix}` は正則（行列式は :math:`-1`）なのに、そのままでは第 1 段で 0 で割ることになる。行を入れ替えれば問題なく解けるので、これは行列ではなく解き方の問題である。

より深刻なのは、ピボットが 0 ではないが非常に小さい場合である。:math:`\delta` を小さな正の数として

.. math::
   :label: eq-ch05-pivot-example

   \begin{pmatrix} \delta & 1 \\ 1 & 1 \end{pmatrix}
   \begin{pmatrix} x_1 \\ x_2 \end{pmatrix}
   = \begin{pmatrix} 1 \\ 2 \end{pmatrix}

を考える。厳密解は :math:`x_1 = 1/(1 - \delta)`、:math:`x_2 = (1 - 2\delta)/(1 - \delta)` で、:math:`\delta` が小さければどちらもほぼ 1 である。この行列の条件数（:numref:`ch05-condition`）は約 2.6 と小さく、問題自体は全く難しくない。ところがピボット選択をせずに消去すると、乗数は :math:`l_{21} = 1/\delta` となり、

.. math::

   u_{22} = 1 - \frac{1}{\delta}, \qquad y_2 = 2 - \frac{1}{\delta}

を計算することになる。:math:`\delta = 10^{-20}` なら、:math:`1/\delta = 10^{20}` に比べて 1 や 2 は計算機イプシロン :math:`\eps \approx 2.2 \times 10^{-16}` より小さな相対量なので、丸めによって失われ（:ref:`2 章 <ch02>`\ の情報落ち）、:math:`u_{22} = -10^{20}`、:math:`y_2 = -10^{20}` となる。後退代入で :math:`x_2 = y_2/u_{22} = 1` は正しく求まるが、続く

.. math::

   x_1 = \frac{1 - x_2}{\delta}

では、:math:`x_2` の小さな誤差が :math:`1 - x_2` の桁落ちで相対的に大きくなり、さらに :math:`1/\delta` 倍に拡大される。:math:`x_2` がちょうど 1 に丸められた場合は :math:`x_1 = 0` となり、真の値 1 とは全く違う解になる。サンプルの実行結果を示す。

.. literalinclude:: _generated/outputs/gauss_elimination.txt
   :language: text

ピボット選択をしない場合、誤差はおよそ :math:`\eps/\delta` に比例して増え、:math:`\delta \le 10^{-16}` では解が全く信用できなくなる（:math:`\delta = 10^{-16}` では :math:`x_1 \approx 2.22` という値さえ出ている）。一方、行を入れ替えてから解くと、:math:`\delta` によらず誤差は :math:`\eps` 程度である（:numref:`fig-ch05-pivot-error`。誤差がちょうど 0 の点は下端に描いた）。条件数の小さい問題で解が壊れているので、これは :ref:`3 章 <ch03>`\ で述べた「悪い問題」ではなく「悪い解き方」の典型例である。

.. figure:: _generated/images/fig_ch05_pivot_error.svg
   :name: fig-ch05-pivot-error
   :width: 80%

   ピボット選択の有無による解の誤差（:math:`A = [[\delta, 1], [1, 1]]`）

部分ピボット選択
^^^^^^^^^^^^^^^^

小さなピボットを避けるため、第 :math:`k` 段の消去の前に、第 :math:`k` 列の第 :math:`k` 行以下で絶対値が最大の成分をもつ行を探し、第 :math:`k` 行と入れ替える。これを\ **部分ピボット選択**\ （partial pivoting）という。上の例では第 1 段で 2 行を入れ替え、ピボットは 1、乗数は :math:`l_{21} = \delta` となる。

部分ピボット選択をすると、すべての乗数が :math:`|l_{ik}| \le 1` を満たす。乗数が大きいと、式 :eq:`eq-ch05-elimination` の更新で行列の成分が大きくなり、その大きな値に対する相対誤差 :math:`\eps` が元の成分にとっては大きな誤差になる。乗数を 1 以下に抑えれば、消去の途中で成分が大きく成長することを（ほとんどの場合）防げる。消去の途中に現れる成分の最大値と元の行列の成分の最大値の比を\ **増大因子**\ という。部分ピボット選択付きのガウスの消去法で計算した解 :math:`\hat{\bm{x}}` は、増大因子が小さければ、ある小さな摂動 :math:`\delta A`\ （:math:`\|\delta A\| / \|A\|` が :math:`\eps` の数倍程度）について :math:`(A + \delta A)\hat{\bm{x}} = \bm{b}` を正確に満たす。つまり\ **後退安定**\ （:ref:`3 章 <ch03>`）である。

部分ピボット選択の増大因子は最悪の場合 :math:`2^{n-1}` まで大きくなる行列が作れるが、実際の問題でそのような行列に出会うことは極めてまれであり、部分ピボット選択は LAPACK（したがって NumPy・SciPy）の標準になっている。行と列の両方を入れ替えて残り全体の最大成分を選ぶ\ **完全ピボット選択**\ はより安全だが、探索に :math:`O(n^3)` の比較が加わるため、ほとんど使われない。なお、ある行だけを :math:`10^{10}` 倍するなど、行ごとの尺度が極端に違う方程式では部分ピボット選択の判定が尺度に引きずられる。方程式の各行を同程度の大きさにそろえる（スケーリング）ことも、問題を立てる段階で考えておくとよい。

.. _ch05-lu:

LU 分解
-------

消去を行列の分解として見る
^^^^^^^^^^^^^^^^^^^^^^^^^^

ガウスの消去法の前進消去は、行列の分解として書き直せる。ピボット選択をしない場合、乗数を並べた単位下三角行列

.. math::

   L = \begin{pmatrix}
   1 & & & \\
   l_{21} & 1 & & \\
   \vdots & \ddots & \ddots & \\
   l_{n1} & \cdots & l_{n,n-1} & 1
   \end{pmatrix}

と、消去で得た上三角行列 :math:`U` について :math:`A = LU` が成り立つ。これを **LU 分解**\ （LU decomposition）という。部分ピボット選択をする場合は、行の入れ替えを表す置換行列 :math:`P` を使って

.. math::
   :label: eq-ch05-plu

   PA = LU

となる。:math:`A\bm{x} = \bm{b}` は :math:`LU\bm{x} = P\bm{b}` と同値なので、

1. :math:`L\bm{y} = P\bm{b}` を\ **前進代入**\ で解く（:math:`y_i = (P\bm{b})_i - \sum_{j<i} l_{ij} y_j`）。
2. :math:`U\bm{x} = \bm{y}` を後退代入で解く。

の 2 段階で解が得られる。どちらも :math:`n^2` 回程度の演算である。

LU 分解の利点は、:math:`O(n^3)` の分解と :math:`O(n^2)` の代入を分離できることである。同じ係数行列で右辺だけが異なる方程式を何本も解く場合（陰解法の時間発展で毎ステップ同じ行列を使う場合など。:ref:`14 章 <ch14>`）、分解は 1 回だけ行い、右辺ごとに代入だけを行えばよい。右辺が :math:`r` 本なら手間は :math:`\frac{2}{3}n^3 + 2rn^2` で、:math:`r` 回消去をやり直す :math:`\frac{2}{3}rn^3` に比べて大幅に少ない。

実装
^^^^

部分ピボット選択付きの LU 分解の実装を示す。行を入れ替えるときは、:math:`U` の行に加えて、すでに確定した :math:`L` の部分（第 :math:`k` 列より左）も入れ替える必要がある。行の並びは置換行列ではなく添字の配列 ``perm`` で表し、:math:`PA` を ``A[perm]`` で表す。内側のループは外積 ``np.outer`` を使ってベクトル化した。

.. literalinclude:: ../examples/ch05_linear_direct/lu.py
   :language: python
   :pyobject: lu_decompose
   :linenos:
   :caption: lu.py（部分ピボット選択付きの LU 分解）

.. literalinclude:: ../examples/ch05_linear_direct/lu.py
   :language: python
   :pyobject: lu_solve
   :linenos:
   :caption: lu.py（LU 分解を使った求解）

:download:`lu.py をダウンロード <../examples/ch05_linear_direct/lu.py>`

LU 分解から\ **行列式**\ も得られる。:math:`\det P \cdot \det A = \det L \cdot \det U` で、:math:`\det L = 1`、:math:`\det U = \prod_i u_{ii}`、:math:`\det P = \pm 1`\ （行の入れ替えの回数が偶数なら :math:`+1`、奇数なら :math:`-1`）なので

.. math::
   :label: eq-ch05-det

   \det A = (\det P) \prod_{i=1}^{n} u_{ii}

である。``numpy.linalg.det`` もこの方法で計算している。ただし、:math:`n` が大きいと積がオーバーフローやアンダーフローを起こしやすいので、対数をとって和にする ``numpy.linalg.slogdet`` を使うほうが安全である。また、行列式の大きさは行列が特異に近いかどうかの目安にならない（問 5.4）。その目安は :numref:`ch05-condition`\ の条件数である。

実行結果は次のとおりである。:math:`3 \times 3` の例では 1 行目と 2 行目が入れ替わり、:math:`L` の成分の絶対値はすべて 1 以下になっている。1 回の分解で 3 本の右辺を解き、:math:`n = 200` のランダム行列では SciPy の結果と :math:`10^{-14}` 程度の差で一致した。相対残差 :math:`\|\bm{b} - A\hat{\bm{x}}\| / (\|A\|\,\|\hat{\bm{x}}\|)` は :math:`10^{-15}` 程度で、後退安定性から期待されるとおり :math:`\eps` の数倍に収まっている。

.. literalinclude:: _generated/outputs/lu.txt
   :language: text

:numref:`fig-ch05-lu-structure` の上段は、:math:`10 \times 10` の密行列の :math:`PA`・:math:`L`・:math:`U` の非零成分の位置を示している。:math:`L` と :math:`U` を合わせると元の行列と同じ :math:`n^2` 個の成分になり、実際の実装（LAPACK の ``getrf``）では :math:`L` と :math:`U` を元の行列の領域に上書きして格納する。下段については :numref:`ch05-thomas`\ で説明する。

.. figure:: _generated/images/fig_ch05_lu_structure.svg
   :name: fig-ch05-lu-structure
   :width: 85%

   LU 分解の因子の非零構造（上: 密行列、下: 三重対角行列）

.. _ch05-cholesky:

コレスキー分解
--------------

:math:`A` が\ **対称正定値**\ （symmetric positive definite）、つまり :math:`A^\top = A` で、零でないすべての :math:`\bm{x}` について :math:`\bm{x}^\top A \bm{x} > 0` が成り立つとき、:math:`A` は対角成分が正の下三角行列 :math:`L` を使って

.. math::
   :label: eq-ch05-cholesky

   A = L L^\top

と一意に分解できる。これを\ **コレスキー分解**\ （Cholesky decomposition）という。対称正定値行列は、拡散や弾性の問題の離散化（:ref:`13 章 <ch13>`、:ref:`14 章 <ch14>`）、最小二乗法の正規方程式（:ref:`9 章 <ch09>`）、共分散行列など、応用で非常によく現れる。

両辺の成分を比べると、:math:`L` の第 :math:`j` 列は左の列から順に

.. math::
   :label: eq-ch05-cholesky-formula

   \begin{aligned}
   l_{jj} &= \sqrt{a_{jj} - \sum_{k=1}^{j-1} l_{jk}^2}, \\
   l_{ij} &= \frac{1}{l_{jj}} \left( a_{ij} - \sum_{k=1}^{j-1} l_{ik} l_{jk} \right) \quad (i > j)
   \end{aligned}

で計算できる。対称性を使って下三角部分だけを計算するので、演算回数は LU 分解の約半分の :math:`\frac{1}{3}n^3` で、記憶領域も半分で済む（このほかに :math:`n` 回の平方根がある）。

コレスキー分解には\ **ピボット選択が不要**\ という利点もある。式 :eq:`eq-ch05-cholesky-formula` の第 1 式から :math:`a_{jj} = \sum_{k \le j} l_{jk}^2` なので、すべての :math:`k` について :math:`|l_{jk}| \le \sqrt{a_{jj}}` が成り立つ。:math:`L` の成分が元の対角成分で抑えられ、消去の途中で成分が成長しないので、ピボット選択なしで後退安定である。逆に、平方根の中身が 0 以下になったら :math:`A` は正定値ではない。この性質を利用して、コレスキー分解は行列が正定値かどうかの判定にも使われる。

.. literalinclude:: ../examples/ch05_linear_direct/cholesky.py
   :language: python
   :pyobject: cholesky
   :linenos:
   :caption: cholesky.py（コレスキー分解）

:download:`cholesky.py をダウンロード <../examples/ch05_linear_direct/cholesky.py>`

対角成分が 2、隣が :math:`-1` の三重対角行列（1 次元の拡散方程式の差分近似で現れる行列）を分解した結果を示す。:math:`L` は対角とその 1 つ下だけに非零成分をもつ。後半の :math:`\begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}` は対称だが固有値 :math:`-1` をもつので正定値ではなく、第 2 列（添字 1）で平方根の中身が負になって分解が止まっている。

.. literalinclude:: _generated/outputs/cholesky.txt
   :language: text

.. _ch05-thomas:

三重対角行列とトーマス法
------------------------

三重対角行列と LU 分解
^^^^^^^^^^^^^^^^^^^^^^

対角成分とその 1 つ上・1 つ下の成分だけが非零の行列を\ **三重対角行列**\ という。区間 :math:`[0, 1]` で :math:`-u''(t) = f(t)` を :math:`n` 個の内部の格子点（間隔 :math:`h = 1/(n+1)`）で差分近似すると、:math:`u''(t_i) \approx (u_{i-1} - 2u_i + u_{i+1})/h^2` から

.. math::
   :label: eq-ch05-poisson-1d

   -u_{i-1} + 2u_i - u_{i+1} = h^2 f(t_i), \qquad i = 1, \dots, n

という三重対角の連立一次方程式が得られる。境界値問題の差分法（:ref:`13 章 <ch13>`）、熱方程式の陰解法やクランク・ニコルソン法（:ref:`14 章 <ch14>`）、3 次スプライン（:ref:`8 章 <ch08>`）など、三重対角の方程式は本書の多くの場面で現れる。

三重対角行列を密行列として LU 分解すると :math:`\frac{2}{3}n^3` 回の演算が必要だが、ほとんどは 0 に対する無駄な計算である。ピボット選択をしなければ、三重対角行列の LU 分解の :math:`L` は対角とその 1 つ下だけ、:math:`U` は対角とその 1 つ上だけに非零成分をもつ（:numref:`fig-ch05-lu-structure` の下段）。分解によって元々 0 だった位置に非零成分が生まれる現象を\ **フィルイン**\ というが、三重対角行列ではフィルインが起こらない。これを利用すると、分解と代入をあわせて :math:`O(n)` の演算で解ける。

トーマス法
^^^^^^^^^^

方程式を :math:`i = 0, \dots, n-1` について

.. math::
   :label: eq-ch05-tridiagonal

   a_{i-1} x_{i-1} + b_i x_i + c_i x_{i+1} = d_i

と書く（:math:`a` は下副対角で長さ :math:`n-1`、:math:`b` は対角で長さ :math:`n`、:math:`c` は上副対角で長さ :math:`n-1`。:math:`a_{-1} = c_{n-1} = 0` とみなす）。第 :math:`i` 行を、対角成分が 1 で下副対角が 0 の形 :math:`x_i + c'_i x_{i+1} = d'_i` に順に変形していく。第 :math:`i-1` 行が :math:`x_{i-1} = d'_{i-1} - c'_{i-1} x_i` の形になっていれば、これを第 :math:`i` 行に代入して

.. math::
   :label: eq-ch05-thomas

   \begin{aligned}
   c'_0 &= \frac{c_0}{b_0}, \qquad d'_0 = \frac{d_0}{b_0}, \\
   c'_i &= \frac{c_i}{b_i - a_{i-1} c'_{i-1}}, \qquad
   d'_i = \frac{d_i - a_{i-1} d'_{i-1}}{b_i - a_{i-1} c'_{i-1}} \quad (i = 1, \dots, n-1)
   \end{aligned}

を得る（前進消去）。最後の行は :math:`x_{n-1} = d'_{n-1}` となるので、あとは

.. math::
   :label: eq-ch05-thomas-back

   x_i = d'_i - c'_i x_{i+1}, \qquad i = n-2, \dots, 0

と後退代入すればよい。この方法を\ **トーマス法**\ （Thomas algorithm、三重対角行列アルゴリズム、TDMA とも呼ぶ）という。中身はピボット選択をしない LU 分解そのものである。演算回数は 1 行あたり前進消去で 6 回、後退代入で 2 回の約 :math:`8n` 回であり、記憶領域も 4 本のベクトル分の :math:`O(n)` で済む。:math:`n = 10^6` の方程式でも一瞬で解ける。

本書の後の章（:ref:`13 章 <ch13>`・:ref:`14 章 <ch14>`\ など）で三重対角の方程式を解くときは、次の ``thomas(a, b, c, d)`` と同じ引数の約束（下副対角・対角・上副対角・右辺の順。副対角の長さは :math:`n-1`）を使う。

.. literalinclude:: ../examples/ch05_linear_direct/thomas.py
   :language: python
   :pyobject: thomas
   :linenos:
   :caption: thomas.py（トーマス法）

:download:`thomas.py をダウンロード <../examples/ch05_linear_direct/thomas.py>`

式 :eq:`eq-ch05-poisson-1d` で :math:`f = 1` とした方程式を解き、SciPy の ``scipy.linalg.solve_banded`` の結果、および厳密解 :math:`u(t) = t(1-t)/2` と比べた結果を示す。:math:`u` は 2 次式なので 2 階差分は :math:`u''` に一致し、離散化の誤差は無い。したがって差は丸め誤差だけである。

.. literalinclude:: _generated/outputs/thomas.txt
   :language: text

:math:`n = 10^5` で誤差が :math:`5 \times 10^{-11}` まで増えているのは、この行列の条件数が :math:`n^2` に比例して大きくなる（:math:`n = 10^5` で約 :math:`4 \times 10^9`）ためである。:numref:`ch05-condition`\ の評価式から誤差の上界は :math:`\kappa \eps \approx 10^{-6}` 程度で、実際の誤差はそれよりずっと小さい。

トーマス法が安全に使える条件
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

トーマス法はピボット選択をしないので、式 :eq:`eq-ch05-thomas` の分母 :math:`b_i - a_{i-1} c'_{i-1}` が 0 や小さい値になると破綻する（:numref:`ch05-pivot`\ と同じ理由）。次のどちらかが成り立てば、分母が 0 にならず、誤差も成長しないことが示せる。

- **優対角**: すべての行で :math:`|b_i| \ge |a_{i-1}| + |c_i|` が成り立ち、少なくとも 1 行で不等号が厳密に成り立つ（かつ行列が既約である）。このとき :math:`|c'_i| \le 1` が保たれる。
- **対称正定値**: このとき LU 分解はコレスキー分解と本質的に同じで、ピボット選択なしで安定である。

式 :eq:`eq-ch05-poisson-1d` の行列（対角 2、隣が :math:`-1`）は両方を満たし、拡散方程式の陰解法で現れる :math:`I + \alpha \cdot \operatorname{tridiag}(-1, 2, -1)` も同様である。このため、本書で扱う三重対角の方程式の多くはトーマス法で安全に解ける。どちらの条件も満たさない三重対角行列（移流が強い問題の中心差分など）では、部分ピボット選択付きの帯行列ソルバーである ``scipy.linalg.solve_banded`` を使う（問 5.5）。

.. _ch05-condition:

ノルムと条件数
--------------

ベクトルと行列のノルム
^^^^^^^^^^^^^^^^^^^^^^

解の誤差を評価するには、ベクトルや行列の「大きさ」を測る\ **ノルム**\ が必要である（定義は\ :ref:`付録 A <app-a>` を参照）。ベクトルのノルムとしては次の 3 つがよく使われる。

.. math::

   \|\bm{x}\|_1 = \sum_i |x_i|, \qquad
   \|\bm{x}\|_2 = \sqrt{\sum_i x_i^2}, \qquad
   \|\bm{x}\|_\infty = \max_i |x_i|

行列のノルムには、ベクトルのノルムから誘導される\ **作用素ノルム** :math:`\|A\| = \max_{\bm{x} \ne \bm{0}} \|A\bm{x}\| / \|\bm{x}\|` を使う。行列が最大で何倍にベクトルを引き伸ばすかを表す量であり、定義から :math:`\|A\bm{x}\| \le \|A\|\,\|\bm{x}\|` と :math:`\|AB\| \le \|A\|\,\|B\|` が成り立つ。各ノルムは次のように計算できる。

.. math::

   \|A\|_1 = \max_j \sum_i |a_{ij}|, \qquad
   \|A\|_\infty = \max_i \sum_j |a_{ij}|, \qquad
   \|A\|_2 = \sigma_{\max}(A)

:math:`\|A\|_1` は列の絶対値の和の最大値、:math:`\|A\|_\infty` は行の絶対値の和の最大値、:math:`\|A\|_2` は最大特異値（:math:`A^\top A` の最大固有値の平方根）である。

条件数と誤差の評価式
^^^^^^^^^^^^^^^^^^^^

:ref:`3 章 <ch03>`\ では、入力の相対的な変化が出力の相対的な変化に何倍に拡大されるかを表す量として、問題の条件数を一般的に定義した。連立一次方程式についてこれを具体的に求める。右辺 :math:`\bm{b}` に誤差 :math:`\delta\bm{b}` が加わり、解が :math:`\bm{x} + \delta\bm{x}` に変わったとする。:math:`A(\bm{x} + \delta\bm{x}) = \bm{b} + \delta\bm{b}` と :math:`A\bm{x} = \bm{b}` の差をとると :math:`A\,\delta\bm{x} = \delta\bm{b}`、つまり :math:`\delta\bm{x} = A^{-1}\delta\bm{b}` なので

.. math::

   \|\delta\bm{x}\| \le \|A^{-1}\|\,\|\delta\bm{b}\|

である。一方、:math:`\bm{b} = A\bm{x}` から :math:`\|\bm{b}\| \le \|A\|\,\|\bm{x}\|`、すなわち :math:`1/\|\bm{x}\| \le \|A\| / \|\bm{b}\|` である。2 つの不等式を掛け合わせると

.. math::
   :label: eq-ch05-error-bound

   \frac{\|\delta\bm{x}\|}{\|\bm{x}\|} \le \kappa(A)\, \frac{\|\delta\bm{b}\|}{\|\bm{b}\|}, \qquad
   \kappa(A) = \|A\|\,\|A^{-1}\|

を得る。:math:`\kappa(A)`\ （:math:`\cond(A)` とも書く）を行列 :math:`A` の\ **条件数**\ （condition number）という。右辺の相対誤差が解では最大で :math:`\kappa(A)` 倍に拡大される。条件数は使うノルムによって値が変わるが、桁数はほぼ同じである。2 ノルムでは :math:`\kappa_2(A) = \sigma_{\max}/\sigma_{\min}`\ （最大特異値と最小特異値の比）となり、対称行列なら絶対値最大と最小の固有値の比である。:math:`I = AA^{-1}` から :math:`1 = \|I\| \le \|A\|\,\|A^{-1}\|` なので常に :math:`\kappa(A) \ge 1` であり、:math:`A` が特異に近いほど :math:`\kappa(A)` は大きくなる。

式 :eq:`eq-ch05-error-bound` の等号が成り立つのは、:math:`\bm{b}` が :math:`A` に最も引き伸ばされる方向（2 ノルムでは最大特異値の左特異ベクトル :math:`\bm{u}_1`）にあり、:math:`\delta\bm{b}` が最も縮められる方向（最小特異値の左特異ベクトル :math:`\bm{u}_n`）にある場合である。このとき :math:`\|\bm{x}\| = \|\bm{b}\|/\sigma_{\max}`、:math:`\|\delta\bm{x}\| = \|\delta\bm{b}\|/\sigma_{\min}` となり、比はちょうど :math:`\kappa_2(A)` になる。つまり式 :eq:`eq-ch05-error-bound` の評価式は、最悪の場合として達成される上界である。

係数行列 :math:`A` 自体に誤差 :math:`\delta A` がある場合も同様に、:math:`(A + \delta A)(\bm{x} + \delta\bm{x}) = \bm{b}` から

.. math::
   :label: eq-ch05-error-bound-matrix

   \frac{\|\delta\bm{x}\|}{\|\bm{x} + \delta\bm{x}\|} \le \kappa(A)\, \frac{\|\delta A\|}{\|A\|}

が導ける。部分ピボット選択付きの LU 分解は後退安定で、計算した解 :math:`\hat{\bm{x}}` は :math:`\|\delta A\|/\|A\|` が :math:`\eps` の数倍程度の摂動を加えた方程式の厳密解である。これと式 :eq:`eq-ch05-error-bound-matrix` を合わせると、計算した解の相対誤差はおよそ

.. math::
   :label: eq-ch05-rule-of-thumb

   \frac{\|\hat{\bm{x}} - \bm{x}\|}{\|\bm{x}\|} \lesssim \kappa(A)\, \eps

となる。倍精度では :math:`\eps \approx 10^{-16}` なので、\ **条件数が** :math:`10^k` **なら解の正しい桁数は約** :math:`16 - k` **桁**\ という目安が得られる。:math:`\kappa(A)` が :math:`1/\eps \approx 10^{16}` に達すると、解は 1 桁も信用できない。

残差による誤差の評価
^^^^^^^^^^^^^^^^^^^^

真の解が分からないとき、計算した解 :math:`\hat{\bm{x}}` の良さは\ **残差** :math:`\bm{r} = \bm{b} - A\hat{\bm{x}}` で確かめることが多い。:math:`A(\bm{x} - \hat{\bm{x}}) = \bm{r}` なので、式 :eq:`eq-ch05-error-bound` で :math:`\delta\bm{b}` を :math:`\bm{r}` に置き換えると

.. math::
   :label: eq-ch05-residual-bound

   \frac{\|\hat{\bm{x}} - \bm{x}\|}{\|\bm{x}\|} \le \kappa(A)\, \frac{\|\bm{r}\|}{\|\bm{b}\|}

が成り立つ。残差が小さくても、条件数が大きければ誤差は大きいことがある。残差が小さいことは「解き方が良い（後退安定）」ことを示すが、「答えが正しい」ことは条件数が小さいときにしか保証されない。

評価式を実験で確かめる
^^^^^^^^^^^^^^^^^^^^^^

ランダムな直交行列 :math:`U, V` と、1 から :math:`1/\kappa` まで等比的に並ぶ特異値から :math:`A = U\Sigma V^\top` を作ると、条件数がちょうど :math:`\kappa` の行列が得られる。この行列でランダムな :math:`\bm{b}` と :math:`\delta\bm{b}` について比 :math:`(\|\delta\bm{x}\|/\|\bm{x}\|)/(\|\delta\bm{b}\|/\|\bm{b}\|)` を計算し、特異ベクトルの方向にとった最悪の場合と比べる。

.. literalinclude:: ../examples/ch05_linear_direct/condition_bound.py
   :language: python
   :pyobject: matrix_with_condition
   :linenos:
   :caption: condition_bound.py（条件数を指定した行列）

:download:`condition_bound.py をダウンロード <../examples/ch05_linear_direct/condition_bound.py>`

.. literalinclude:: _generated/outputs/condition_bound.txt
   :language: text

最悪の方向では比が条件数に一致し（:math:`\kappa = 10^{12}` で 1.00001 とわずかに 1 を超えるのは、解く計算そのものの丸め誤差のため）、式 :eq:`eq-ch05-error-bound` の評価式が最良の上界であることが確かめられる。一方、ランダムな方向の比は条件数によらず 1 前後で、最大でも数十にとどまっている（:numref:`fig-ch05-condition-bound`）。ランダムな摂動の成分のうち、:math:`\bm{u}_n` 方向の成分はごく一部だからである。条件数は「最悪の場合にどこまで悪くなりうるか」を表す量であり、実際の誤差がいつもその大きさになるわけではない。ただし丸め誤差の方向は選べないので、安全側の見積もりとして条件数を使う。

.. figure:: _generated/images/fig_ch05_condition_bound.svg
   :name: fig-ch05-condition-bound
   :width: 80%

   右辺の摂動に対する解の相対変化の拡大率と条件数（:math:`n = 20`）

ヒルベルト行列
^^^^^^^^^^^^^^

悪条件の行列の代表例が\ **ヒルベルト行列** :math:`H_n`\ （:math:`(i, j)` 成分が :math:`1/(i + j - 1)`）である。区間 :math:`[0, 1]` で単項式 :math:`1, x, \dots, x^{n-1}` による最小二乗近似を行うと現れる行列で、対称正定値だが、条件数は :math:`n` とともに指数的に増える。真の解を :math:`\bm{x} = (1, \dots, 1)^\top` として :math:`\bm{b} = H_n\bm{x}` を作り、``numpy.linalg.solve`` で解いた結果を示す。

.. literalinclude:: ../examples/ch05_linear_direct/hilbert_condition.py
   :language: python
   :pyobject: hilbert_experiment
   :linenos:
   :caption: hilbert_condition.py（ヒルベルト行列の実験）

:download:`hilbert_condition.py をダウンロード <../examples/ch05_linear_direct/hilbert_condition.py>`

.. literalinclude:: _generated/outputs/hilbert_condition.txt
   :language: text

条件数は :math:`n` が 1 増えるごとに約 30 倍になり、:math:`n = 10` で :math:`1.6 \times 10^{13}`、:math:`n = 12` で :math:`10^{16}` を超える。解の相対誤差は :math:`\kappa \eps` を上界としてそれと同じ傾きで増え、:math:`n = 10` で :math:`10^{-5}`\ （約 5 桁しか正しくない）、:math:`n = 13` では誤差が解そのものより大きくなった。一方、相対残差はどの :math:`n` でも :math:`10^{-16}` 程度と非常に小さい（:numref:`fig-ch05-hilbert`）。解き方は後退安定で、悪いのは問題のほうである。なお、:math:`\kappa` が :math:`1/\eps` を超えると ``numpy.linalg.cond`` で計算した条件数そのものも丸め誤差の影響で正確ではなくなる。

.. figure:: _generated/images/fig_ch05_hilbert.svg
   :name: fig-ch05-hilbert
   :width: 80%

   ヒルベルト行列の条件数と、解の相対誤差・相対残差

悪条件の方程式に出会ったときは、解き方を工夫するより問題の立て方を見直すほうが効果的である。ヒルベルト行列の例なら、単項式の代わりに直交多項式を基底に使えば条件数は劇的に改善する（:ref:`9 章 <ch09>`）。どうしても悪条件の方程式を解く必要がある場合は、正則化（:ref:`9 章 <ch09>`）や高い精度の演算を検討する。

.. _ch05-inverse:

逆行列を求めずに解く理由
------------------------

数式では :math:`\bm{x} = A^{-1}\bm{b}` と書くので、逆行列を計算してから :math:`\bm{b}` に掛ければよいように思える。しかし数値計算では、特別な理由が無い限り逆行列を計算せず、LU 分解などで方程式として解く。理由は計算量・精度・記憶容量の 3 つである。

**計算量**: 逆行列は :math:`A X = I` を :math:`n` 本の右辺について解くことに相当し、LU 分解の後に :math:`n` 本の代入を行う。単位行列の 0 を利用しても合計で約 :math:`2n^3` 回の演算が必要で、方程式を 1 本解く :math:`\frac{2}{3}n^3` の 3 倍である。右辺が何本あっても、LU 分解を 1 回して代入を繰り返すほうが速い（:math:`A^{-1}` を掛けるのも代入するのも 1 本あたり :math:`2n^2` 回で同じ）。

**精度**: 計算した逆行列にも丸め誤差があり、:math:`\widehat{A^{-1}}\bm{b}` は後退安定ではない。次のサンプルは、条件数を変えた :math:`n = 200` の行列で、逆行列を掛ける方法と ``numpy.linalg.solve``\ （LU 分解）を比べたものである。

.. literalinclude:: ../examples/ch05_linear_direct/inverse_vs_solve.py
   :language: python
   :pyobject: compare
   :linenos:
   :caption: inverse_vs_solve.py（逆行列と solve の比較）

:download:`inverse_vs_solve.py をダウンロード <../examples/ch05_linear_direct/inverse_vs_solve.py>`

.. literalinclude:: _generated/outputs/inverse_vs_solve.txt
   :language: text

相対誤差はどちらの方法も :math:`\kappa \eps` 程度に増えるが、逆行列を掛ける方法のほうが常に 10 倍前後大きい。違いがはっきり現れるのは相対残差 :math:`\|\bm{b} - A\hat{\bm{x}}\| / (\|A\|\,\|\hat{\bm{x}}\|)` で、``solve`` は条件数によらず :math:`10^{-16}` 程度（後退安定）なのに対し、逆行列を掛ける方法は条件数に比例して大きくなる（:numref:`fig-ch05-inverse-vs-solve`）。逆行列を掛けて得た解は「少しだけ違う方程式の正確な解」にすらなっていない。

.. figure:: _generated/images/fig_ch05_inverse_vs_solve.svg
   :name: fig-ch05-inverse-vs-solve
   :width: 95%

   逆行列を掛ける方法と solve（LU 分解）の比較（:math:`n = 100`）

**記憶容量**: 疎行列の逆行列は一般に密行列になる。例えば式 :eq:`eq-ch05-poisson-1d` の三重対角行列の逆行列は、すべての成分が非零である（:math:`(i, j)` 成分は :math:`i \le j` のとき :math:`i(n + 1 - j)/(n + 1)`）。:math:`n = 10^6` なら、三重対角行列は約 :math:`3 \times 10^6` 個の数で表せてトーマス法で :math:`O(n)` で解けるのに、逆行列は :math:`10^{12}` 個（8 TB）の数になる。大規模な疎行列（:ref:`6 章 <ch06>`）では、逆行列を作ることはそもそも不可能である。

逆行列が本当に必要な場面は、統計で推定値の共分散行列 :math:`(X^\top X)^{-1}` の成分そのものを知りたいときなど、限られている。:math:`A^{-1}B` のような積が必要な場合も、``scipy.linalg.lu_factor`` で分解してから ``lu_solve`` に :math:`B` を渡せばよい。数式の :math:`A^{-1}\bm{b}` は「:math:`A\bm{x} = \bm{b}` の解」と読み替える習慣をつけるとよい。

.. _ch05-scipy:

NumPy・SciPy による求解
-----------------------

実務では、NumPy・SciPy の関数（内部では LAPACK）を使う。行列の性質に応じて適切な関数を選ぶと、計算量と精度の両面で有利になる。

.. literalinclude:: ../examples/ch05_linear_direct/scipy_linear_solvers.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: scipy_linear_solvers.py（NumPy・SciPy による求解）

:download:`scipy_linear_solvers.py をダウンロード <../examples/ch05_linear_direct/scipy_linear_solvers.py>`

.. literalinclude:: _generated/outputs/scipy_linear_solvers.txt
   :language: text

どの関数でも、解の差は :math:`10^{-16}` 程度で一致している。主な関数を\ :numref:`tab-ch05-functions` にまとめる。

.. list-table:: 連立一次方程式を解く主な関数
   :name: tab-ch05-functions
   :header-rows: 1
   :widths: 35 30 35

   * - 関数
     - 対象
     - 備考
   * - ``numpy.linalg.solve(A, b)``
     - 一般の正方行列
     - 部分ピボット選択付き LU 分解（LAPACK ``gesv``）
   * - ``scipy.linalg.solve(A, b, assume_a=...)``
     - 一般・対称・正定値・帯行列など
     - ``assume_a`` で専用の解法を選ぶ。悪条件なら ``LinAlgWarning`` を出す
   * - ``scipy.linalg.lu_factor`` / ``lu_solve``
     - 同じ行列で右辺が多数
     - 分解を 1 回だけ行う
   * - ``scipy.linalg.cho_factor`` / ``cho_solve``
     - 対称正定値行列
     - LU 分解の約半分の演算回数
   * - ``scipy.linalg.solve_banded((l, u), ab, b)``
     - 帯行列（三重対角を含む）
     - 帯の部分だけを格納し、:math:`O(n)` で解く（部分ピボット選択付き）
   * - ``scipy.sparse.linalg.spsolve``
     - 大規模な疎行列
     - 疎行列用の直接法（:ref:`6 章 <ch06>`）

``solve_banded`` には、行列を帯の部分だけ詰めた :math:`(l + u + 1) \times n` の配列 ``ab`` を渡す。三重対角行列（:math:`l = u = 1`）では、1 行目に上副対角（先頭を空けて右詰め）、2 行目に対角、3 行目に下副対角（末尾を空けて左詰め）を置く。``scipy.linalg.solve`` は、推定した条件数の逆数が計算機イプシロンより小さいと ``LinAlgWarning``\ （ill-conditioned matrix）を出すので、悪条件に気付くきっかけになる。``numpy.linalg.solve`` はこの警告を出さず、行列が厳密に特異な場合にだけ ``LinAlgError`` を送出する。条件数そのものは ``numpy.linalg.cond`` で計算できるが、特異値分解を使うので :math:`O(n^3)` の手間がかかる。

関数の選び方を\ :numref:`fig-ch05-choice` に示す。

.. graphviz::
   :caption: 連立一次方程式の解法の選び方
   :name: fig-ch05-choice

   digraph choice {
     rankdir=TB;
     node [shape=box, style=rounded, fontsize=11];
     q1 [label="大規模な疎行列か", shape=diamond];
     q2 [label="帯行列（三重対角など）か", shape=diamond];
     q3 [label="対称正定値か", shape=diamond];
     q4 [label="同じ行列で右辺が多数か", shape=diamond];
     sparse [label="scipy.sparse.linalg\n（spsolve・反復法、6 章）"];
     band [label="solve_banded\n（優対角ならトーマス法も可）"];
     cho [label="cho_factor / cho_solve"];
     lu [label="lu_factor / lu_solve"];
     solve [label="numpy.linalg.solve"];
     q1 -> sparse [label="はい"];
     q1 -> q2 [label="いいえ"];
     q2 -> band [label="はい"];
     q2 -> q3 [label="いいえ"];
     q3 -> cho [label="はい"];
     q3 -> q4 [label="いいえ"];
     q4 -> lu [label="はい"];
     q4 -> solve [label="いいえ"];
   }

まとめ
------

- 連立一次方程式の直接法は、行列を三角行列に分解して代入で解く。手間は演算回数で見積もり、密行列の LU 分解は :math:`\frac{2}{3}n^3`、代入は :math:`2n^2` 回である。
- ガウスの消去法は小さなピボットで破綻する。:math:`[[\delta, 1], [1, 1]]` のように条件の良い問題でも、ピボット選択をしないと解が全く信用できなくなる。部分ピボット選択で乗数を 1 以下に抑えると、実用上は後退安定になる。
- LU 分解 :math:`PA = LU` は、分解（:math:`O(n^3)`）と代入（:math:`O(n^2)`）を分け、同じ行列で多数の右辺を効率よく解ける。行列式も得られる。
- 対称正定値行列はコレスキー分解 :math:`A = LL^\top` で、ピボット選択なしに LU 分解の半分の手間で解ける。
- 三重対角行列はトーマス法で :math:`O(n)` の手間で解ける。優対角または対称正定値ならピボット選択は不要で、そうでなければ ``solve_banded`` を使う。
- 条件数 :math:`\kappa(A) = \|A\|\,\|A^{-1}\|` は、右辺の相対誤差が解で何倍に拡大されうるかを表し、:math:`\|\delta\bm{x}\|/\|\bm{x}\| \le \kappa(A)\,\|\delta\bm{b}\|/\|\bm{b}\|` が成り立つ。後退安定な解法でも相対誤差は :math:`\kappa \eps` 程度になり、残差が小さくても誤差が小さいとは限らない。
- 逆行列は計算量が 3 倍で、後退安定でなく、疎行列では密になる。:math:`A^{-1}\bm{b}` は方程式として解く。

確認問題
--------

.. _ex-ch05-1:

**問 5.1**\ （計算・導出）\ :math:`n \times n` の上三角行列について、後退代入の演算回数（加減乗除の回数）がちょうど :math:`n^2` になることを示せ。また、LU 分解の演算回数 :eq:`eq-ch05-lu-count` の主要項が :math:`\frac{2}{3}n^3` になることを和の公式から確かめよ。:ref:`→ 解答 <ans-ch05-1>`

.. _ex-ch05-2:

**問 5.2**\ （計算・導出）\ :math:`A = \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}` を部分ピボット選択付きで LU 分解し、:math:`P`・:math:`L`・:math:`U` と :math:`\det A` を求めよ。さらに :math:`\infty` ノルムの条件数 :math:`\kappa_\infty(A)` を求めよ。:ref:`→ 解答 <ans-ch05-2>`

.. _ex-ch05-3:

**問 5.3**\ （考察）10 次のヒルベルト行列で方程式を解いたところ、相対残差は :math:`10^{-16}` 程度だった。この解は何桁くらい信用できるか。また、残差が小さいのに誤差が大きい理由を、後退安定と条件数の言葉を使って説明せよ。:ref:`→ 解答 <ans-ch05-3>`

.. _ex-ch05-4:

**問 5.4**\ （考察）\ :math:`A = 0.1 I`\ （:math:`I` は :math:`100 \times 100` の単位行列）の行列式と条件数を求めよ。この結果から、行列式の大きさで「行列が特異に近いか」を判定してはいけない理由を説明せよ。:ref:`→ 解答 <ans-ch05-4>`

.. _ex-ch05-5:

**問 5.5**\ （実装）対角成分が 1、副対角がすべて 1 の :math:`6 \times 6` 三重対角行列の左上の成分 :math:`b_0` を :math:`10^{-8}`、:math:`10^{-12}`、:math:`10^{-14}`、0 と変えて、トーマス法と ``scipy.linalg.solve_banded`` で解き、誤差を比べよ。条件数が小さいにもかかわらずトーマス法が失敗する理由を説明せよ。:ref:`→ 解答 <ans-ch05-5>`

.. _ex-ch05-6:

**問 5.6**\ （実装）8 次のヒルベルト行列について、右辺 :math:`\bm{b}` と摂動 :math:`\delta\bm{b}` をランダムに選んだ場合と、特異ベクトルを使って選んだ場合とで、拡大率 :math:`(\|\delta\bm{x}\|/\|\bm{x}\|)/(\|\delta\bm{b}\|/\|\bm{b}\|)` を計算せよ。式 :eq:`eq-ch05-error-bound` の評価式の等号が成り立つ例を作れ。:ref:`→ 解答 <ans-ch05-6>`
