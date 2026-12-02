.. _ch06:

連立一次方程式（反復法）
========================

この章では、大規模な疎行列を係数に持つ連立一次方程式 :math:`A\bm{x} = \bm{b}` を\ **反復法**\ で解く方法を学ぶ。:ref:`5 章 <ch05>`\ の直接法（ガウスの消去法・LU 分解・コレスキー分解）は有限回の演算で解を求めるが、未知数が数十万を超える偏微分方程式の離散化では、記憶容量と計算量の両面で行き詰まる。反復法は近似解を少しずつ改良していく方法で、行列とベクトルの積さえ計算できれば使えるため、疎行列の構造をそのまま生かせる。本章では、2 次元ポアソン方程式の係数行列を共通の例題として、ヤコビ法・ガウス・ザイデル法・SOR 法という古典的な反復法と、その収束条件（反復行列のスペクトル半径）を説明する。続いて、対称正定値行列の連立方程式を 2 次形式の最小化と見て、最急降下法から共役勾配法を導き、反復回数が条件数で決まることと、前処理でそれを改善する方法を示す。最後に、非対称行列のための GMRES 法を紹介し、直接法と反復法の使い分けをまとめる。

.. _ch06-motivation:

反復法が必要な理由
------------------

反復法が活躍する典型的な場面は、偏微分方程式の離散化である。単位正方形 :math:`\Omega = (0, 1) \times (0, 1)` で、境界で :math:`u = 0` となる\ **ポアソン方程式**

.. math::
   :label: eq-ch06-poisson

   -\left(\frac{\partial^2 u}{\partial x^2} + \frac{\partial^2 u}{\partial y^2}\right) = f(x, y)

を考える。これは定常の熱伝導（:math:`u` が温度、:math:`f` が熱源）や、膜のたわみ、静電ポテンシャルなどを表す方程式である。各方向に :math:`n` 個の内部の格子点を間隔 :math:`h = 1/(n+1)` でとり、格子点 :math:`(x_i, y_j) = (ih, jh)` での近似値を :math:`u_{i,j}` とする。2 階微分を中心差分で近似すると、各格子点で

.. math::
   :label: eq-ch06-5point

   \frac{4u_{i,j} - u_{i-1,j} - u_{i+1,j} - u_{i,j-1} - u_{i,j+1}}{h^2} = f_{i,j}

という式が得られる。これを **5 点差分**\ という。差分近似の導出と誤差は :ref:`14 章 <ch14>`\ で扱うので、ここでは結果として得られる行列だけに注目する。格子点に :math:`x` 方向を先にして :math:`k = (j-1)n + (i-1)` と通し番号を付け（:numref:`fig-ch06-sparsity` の左）、未知数を 1 本のベクトル :math:`\bm{u}` に並べると、式 :eq:`eq-ch06-5point` は :math:`N = n^2` 元の連立一次方程式 :math:`A\bm{u} = \bm{b}` になる。1 次元の 2 階差分の行列 :math:`T = \mathrm{tridiag}(-1, 2, -1)`\ （:math:`n \times n`）と単位行列 :math:`I` のクロネッカー積を使うと、係数行列は

.. math::
   :label: eq-ch06-kron

   A = \frac{1}{h^2}\left(I \otimes T + T \otimes I\right)

と書ける。:math:`I \otimes T` が :math:`x` 方向、:math:`T \otimes I` が :math:`y` 方向の差分を表す。

.. figure:: _generated/images/fig_ch06_sparsity.svg
   :name: fig-ch06-sparsity
   :width: 95%

   格子点の番号付けと 5 点差分（左）、:math:`n = 8` の係数行列の非零要素の配置（右）

:numref:`fig-ch06-sparsity` の右に示すように、:math:`A` の各行には高々 5 個の非零要素しかない。対角とその両隣の 3 本の帯（:math:`x` 方向の隣接点）と、対角から :math:`n` だけ離れた 2 本の帯（:math:`y` 方向の隣接点）である。このようにほとんどの要素が 0 の行列を\ **疎行列**\ （sparse matrix）という。:math:`A` は対称正定値でもある。次のサンプルは、この行列を SciPy の疎行列として作る。

.. literalinclude:: ../examples/ch06_linear_iterative/sparse_poisson_matrix.py
   :language: python
   :pyobject: poisson_matrix_2d
   :linenos:
   :caption: sparse_poisson_matrix.py（2 次元ポアソン方程式の係数行列）

:download:`sparse_poisson_matrix.py をダウンロード <../examples/ch06_linear_iterative/sparse_poisson_matrix.py>`

右辺には、厳密解が :math:`u = g(x)g(y)`、:math:`g(t) = t(1-t)e^t` となる :math:`f` を使う（関数 ``poisson_rhs_2d``）。厳密解が分かっているので、後で離散化の誤差と反復法の誤差を比べられる。サンプルを実行すると、行列の大きさ・非零要素の数・記憶容量・条件数が表示される。

.. literalinclude:: _generated/outputs/sparse_poisson_matrix.txt
   :language: text

この表から、直接法が大規模な問題で行き詰まる理由が読み取れる。第 1 に\ **記憶容量**\ である。:math:`n = 1000`\ （未知数 100 万）の行列を密行列として持つと 8 TB 必要だが、疎行列なら約 64 MB で済む。第 2 に\ **フィルイン**\ （fill-in）である。ガウスの消去法を行うと、もともと 0 だった位置に非零要素が生じる。この行列の非零要素は対角から :math:`n` 以内の帯の中にあるので、帯行列として LU 分解すれば帯の外にはフィルインが生じないが、帯の内側（幅 :math:`2n+1`）はほぼ埋まってしまう。すると記憶容量は :math:`O(Nn) = O(N^{3/2})`、計算量は :math:`O(Nn^2) = O(N^2)` となる。番号の付け方を工夫する（入れ子分割など）と改善できるが、3 次元の問題ではフィルインはさらに深刻になる。

これに対して反復法は、行列とベクトルの積 :math:`A\bm{x}` を繰り返し計算するだけなので、記憶容量は行列そのもの（:math:`O(N)`）と数本のベクトルで済み、1 回の反復の計算量も :math:`O(N)` である。問題は\ **何回反復すれば十分な精度になるか**\ であり、これが本章の中心的な話題になる。表の最後の列の条件数 :math:`\cond_2(A)` は :math:`n` の 2 乗に比例して大きくなっている（:math:`\cond_2(A) \approx 4/(\pi^2 h^2)`）。後で見るように、反復回数はこの条件数で決まる。なお、5 点差分の行列の固有値は

.. math::
   :label: eq-ch06-eigs

   \lambda_{jk} = \frac{4}{h^2}\left(\sin^2\frac{j\pi h}{2} + \sin^2\frac{k\pi h}{2}\right), \quad j, k = 1, \dots, n

と陽に書ける。最小固有値は :math:`\lambda_{11} \approx 2\pi^2`、最大固有値は :math:`\lambda_{nn} \approx 8/h^2` である。表の最後の行のとおり、固有値を数値計算した結果と公式は一致する。本章では、条件数（:ref:`5 章 <ch05>`）を :math:`\kappa(A) = \cond_2(A) = \lambda_{\max}/\lambda_{\min}`\ （対称正定値行列の場合）と略記することがある。

.. _ch06-sparse:

疎行列の格納形式
----------------

疎行列は、非零要素の値と位置だけを記憶する。SciPy の ``scipy.sparse`` には目的の異なる複数の格納形式がある。代表的なものを次の表にまとめる。

.. list-table:: 疎行列の主な格納形式（scipy.sparse）
   :name: tab-ch06-formats
   :header-rows: 1
   :widths: 18 40 42

   * - 形式
     - 記憶するもの
     - 向いている用途
   * - COO（座標形式）
     - 非零要素ごとの（行番号、列番号、値）の 3 つ組
     - 行列の組み立て。同じ位置の要素は変換時に足し合わされる
   * - CSR（圧縮行格納）
     - 値、列番号、各行の開始位置
     - 行列とベクトルの積、行の取り出し。反復法の標準
   * - CSC（圧縮列格納）
     - 値、行番号、各列の開始位置
     - 列の取り出し。疎行列の LU 分解（``splu``）の入力
   * - LIL・DOK
     - 行ごとのリスト、位置をキーとする辞書
     - 要素を 1 つずつ追加・変更する組み立て
   * - DIA（対角格納）
     - 対角線ごとの値とその位置
     - 帯行列の作成（``diags_array``）

最もよく使う **CSR 形式**\ （compressed sparse row）を小さな例で見ておく。CSR 形式は、非零要素の値を行の順に並べた ``data``、それぞれの列番号 ``indices``、各行の要素が ``data`` のどこから始まるかを表す ``indptr``\ （長さは行数 + 1）の 3 つの配列で行列を表す。

.. code-block:: python
   :linenos:

   import numpy as np
   import scipy.sparse as sp

   A = sp.csr_array(np.array([[4.0, -1.0, 0.0, 0.0],
                              [-1.0, 4.0, -1.0, 0.0],
                              [0.0, -1.0, 4.0, -1.0],
                              [0.0, 0.0, -1.0, 4.0]]))
   print(A.data)     # [ 4. -1. -1.  4. -1. -1.  4. -1. -1.  4.]
   print(A.indices)  # [0 1 0 1 2 1 2 3 2 3]
   print(A.indptr)   # [ 0  2  5  8 10]

第 :math:`i` 行の非零要素は ``data[indptr[i]:indptr[i+1]]`` にあり、その列番号は ``indices`` の同じ範囲にある。行列とベクトルの積 :math:`\bm{y} = A\bm{x}` は、各行について :math:`y_i = \sum a_{ij} x_j` をこの範囲だけで計算すればよいので、計算量は非零要素の数 :math:`\mathrm{nnz}` に比例する。記憶容量は値（8 バイト）と列番号（4 または 8 バイト）を非零要素ごとに持つので、およそ :math:`12\,\mathrm{nnz}` 〜 :math:`16\,\mathrm{nnz}` バイトである。

行列の組み立てには、上のように密行列から変換するのではなく、``sp.diags_array``・``sp.kron``・``sp.eye_array`` などで疎行列のまま作るか、COO 形式で（行、列、値）を並べてから ``tocsr()`` で変換するのがよい。CSR 形式の行列の要素を 1 つずつ書き換えるのは遅い（配列の挿入が起きる）ので避ける。

SciPy には ``csr_matrix`` などの「疎行列（matrix）」と、``csr_array`` などの「疎配列（array）」の 2 系統がある。現在は NumPy の配列と同じ振る舞いをする疎配列が推奨されている。疎配列では ``*`` は要素ごとの積なので、行列の積には必ず ``@`` を使う（古い ``csr_matrix`` では ``*`` が行列の積だったので、古いコードを読むときは注意する）。本書のサンプルはすべて疎配列と ``@`` を使っている。

.. _ch06-jacobi-gs:

ヤコビ法とガウス・ザイデル法
----------------------------

最も素朴な反復法は、:math:`i` 番目の方程式を :math:`x_i` について解いた形

.. math::

   x_i = \frac{1}{a_{ii}}\left(b_i - \sum_{j \ne i} a_{ij} x_j\right)

の右辺に現在の近似値を代入して、新しい近似値を作る方法である。右辺のすべての :math:`x_j` に前の反復の値 :math:`x_j^{(k)}` を使うものを\ **ヤコビ法**\ （Jacobi method）という。

.. math::
   :label: eq-ch06-jacobi

   x_i^{(k+1)} = \frac{1}{a_{ii}}\left(b_i - \sum_{j \ne i} a_{ij} x_j^{(k)}\right), \quad i = 1, \dots, N

これに対して、:math:`i` の小さい順に更新するとき、すでに更新した :math:`x_1, \dots, x_{i-1}` には新しい値を使うものを\ **ガウス・ザイデル法**\ （Gauss-Seidel method）という。

.. math::
   :label: eq-ch06-gs

   x_i^{(k+1)} = \frac{1}{a_{ii}}\left(b_i - \sum_{j < i} a_{ij} x_j^{(k+1)} - \sum_{j > i} a_{ij} x_j^{(k)}\right)

ガウス・ザイデル法は新しい情報をすぐに使うので速く収束することが期待でき、さらに古い値を残しておく必要がないので 1 本のベクトルを上書きしながら計算できる。成分ごとの書き方をそのまま実装すると次のようになる。

.. literalinclude:: ../examples/ch06_linear_iterative/jacobi_gauss_seidel.py
   :language: python
   :pyobject: gauss_seidel_componentwise
   :linenos:
   :caption: jacobi_gauss_seidel.py（成分ごとのガウス・ザイデル法）

この 2 重ループを Python で書くと遅いので、行列の形に書き直しておく。:math:`A` を対角部分 :math:`D`、狭義下三角部分 :math:`L`、狭義上三角部分 :math:`U` に分けて :math:`A = D + L + U` と書く（:ref:`5 章 <ch05>`\ の LU 分解の :math:`L, U` とは別物であることに注意する）。すると、式 :eq:`eq-ch06-jacobi` と式 :eq:`eq-ch06-gs` はそれぞれ

.. math::
   :label: eq-ch06-matrix-form

   \begin{aligned}
   \text{Jacobi:} \quad & D\bm{x}^{(k+1)} = \bm{b} - (L + U)\bm{x}^{(k)}, \\
   \text{Gauss-Seidel:} \quad & (D + L)\bm{x}^{(k+1)} = \bm{b} - U\bm{x}^{(k)}
   \end{aligned}

と書ける。ヤコビ法は対角行列の連立方程式なので割り算だけで解け、:math:`\bm{x}^{(k+1)} = \bm{x}^{(k)} + D^{-1}\bm{r}^{(k)}`\ （:math:`\bm{r}^{(k)} = \bm{b} - A\bm{x}^{(k)}` は\ **残差**）と書き直せる。ガウス・ザイデル法は下三角行列の連立方程式で、前進代入で解ける。前進代入の中身は式 :eq:`eq-ch06-gs` の成分ごとの更新そのものである。

.. literalinclude:: ../examples/ch06_linear_iterative/jacobi_gauss_seidel.py
   :language: python
   :pyobject: jacobi
   :linenos:
   :caption: jacobi_gauss_seidel.py（ヤコビ法）

.. literalinclude:: ../examples/ch06_linear_iterative/jacobi_gauss_seidel.py
   :language: python
   :pyobject: gauss_seidel
   :linenos:
   :caption: jacobi_gauss_seidel.py（ガウス・ザイデル法）

:download:`jacobi_gauss_seidel.py をダウンロード <../examples/ch06_linear_iterative/jacobi_gauss_seidel.py>`

前進代入には ``scipy.sparse.linalg.spsolve_triangular`` を使った。停止条件は相対残差 :math:`\|\bm{r}^{(k)}\|_2 / \|\bm{b}\|_2 < 10^{-8}` である。残差は誤差 :math:`\bm{e}^{(k)} = \bm{x}^{(k)} - \bm{x}^*` と :math:`\bm{r}^{(k)} = -A\bm{e}^{(k)}` で結び付いており、:ref:`5 章 <ch05>`\ の評価式により相対誤差は相対残差の :math:`\cond(A)` 倍以下である。残差は解を知らなくても計算できるので停止条件に使いやすいが、条件数が大きい問題では残差が小さくても誤差が小さいとは限らない（:ref:`3 章 <ch03>`）。2 次元ポアソン方程式で格子を細かくしながら反復回数を数えると、次のようになる。

.. literalinclude:: _generated/outputs/jacobi_gauss_seidel.txt
   :language: text

1 行目は、成分ごとの実装と行列の形の実装が丸め誤差の範囲で一致することの確認である。表から 2 つのことが分かる。第 1 に、ガウス・ザイデル法の反復回数はヤコビ法のちょうど半分である。第 2 に、:math:`n` を 2 倍にすると反復回数は約 4 倍になる。未知数 :math:`N = n^2` に対して反復回数が :math:`O(n^2) = O(N)`、1 回の反復が :math:`O(N)` なので、全体の計算量は :math:`O(N^2)` となり、直接法（帯行列の LU 分解）と比べても得をしていない。この遅さの理由を次節で調べる。

.. _ch06-convergence:

収束条件
--------

ヤコビ法やガウス・ザイデル法は、どちらも :math:`A = M - N` と分解して

.. math::
   :label: eq-ch06-splitting

   M\bm{x}^{(k+1)} = N\bm{x}^{(k)} + \bm{b}

と反復する方法である（ヤコビ法は :math:`M = D`、ガウス・ザイデル法は :math:`M = D + L`）。:math:`M` は「:math:`A` に近く、しかも連立方程式が簡単に解ける行列」として選ぶ。解 :math:`\bm{x}^*` は :math:`M\bm{x}^* = N\bm{x}^* + \bm{b}` を満たすので、式 :eq:`eq-ch06-splitting` から引き算すると、誤差は

.. math::
   :label: eq-ch06-error-iter

   \bm{e}^{(k+1)} = G\bm{e}^{(k)}, \quad G = M^{-1}N = I - M^{-1}A

に従って変化する。:math:`G` を\ **反復行列**\ という。これは :ref:`4 章 <ch04>`\ の不動点反復の多次元版であり、:math:`\bm{e}^{(k)} = G^k\bm{e}^{(0)}` となる。:math:`G` が対角化可能で固有値 :math:`\mu_i`、固有ベクトル :math:`\bm{v}_i` を持つなら、初期誤差を :math:`\bm{e}^{(0)} = \sum_i c_i\bm{v}_i` と展開して :math:`\bm{e}^{(k)} = \sum_i c_i\mu_i^k\bm{v}_i` となる。したがって、任意の初期値で収束するための必要十分条件は

.. math::
   :label: eq-ch06-spectral-radius

   \rho(G) = \max_i |\mu_i| < 1

である（対角化できない場合も同じ結論が成り立つ）。:math:`\rho(G)` を :math:`G` の\ **スペクトル半径**\ （spectral radius）という。十分反復した後は、誤差は 1 回あたりおよそ :math:`\rho(G)` 倍になる（1 次収束、収束率 :math:`\rho(G)`）。誤差を :math:`\varepsilon` 倍に減らすのに必要な反復回数の目安は

.. math::
   :label: eq-ch06-iter-count

   k \approx \frac{\ln \varepsilon}{\ln \rho(G)}

である。:math:`\rho(G)` が 1 に近いと、分母が 0 に近づいて反復回数が非常に多くなる。

スペクトル半径を直接計算するのは大変なので、収束を保証する扱いやすい十分条件が知られている。

- **狭義優対角行列**：すべての行で :math:`|a_{ii}| > \sum_{j \ne i}|a_{ij}|` ならば、ヤコビ法もガウス・ザイデル法も収束する。ヤコビ法については、:math:`G_J = -D^{-1}(L + U)` の行和ノルム :math:`\|G_J\|_\infty = \max_i \sum_{j \ne i}|a_{ij}|/|a_{ii}|` が 1 未満になり、:math:`\rho(G_J) \le \|G_J\|_\infty < 1` となることからすぐに分かる。
- **対称正定値行列**：ガウス・ザイデル法は必ず収束する（次節の SOR 法も :math:`0 < \omega < 2` で収束する）。ヤコビ法は対称正定値でも収束するとは限らない。

ポアソン方程式の行列は、境界に接しない行では :math:`4 = |-1| \times 4` と等号になるので狭義優対角ではないが、対称正定値なのでガウス・ザイデル法は収束する。ヤコビ法も、この行列では収束することが固有値から確かめられる。:math:`D = (4/h^2)I` なので :math:`G_J = I - (h^2/4)A` であり、式 :eq:`eq-ch06-eigs` から :math:`G_J` の固有値は

.. math::

   \mu_{jk} = 1 - \sin^2\frac{j\pi h}{2} - \sin^2\frac{k\pi h}{2} = \frac{\cos j\pi h + \cos k\pi h}{2}

となる。最大の絶対値は :math:`j = k = 1`\ （と :math:`j = k = n`）でとり、

.. math::
   :label: eq-ch06-rho-jacobi

   \rho(G_J) = \cos \pi h \approx 1 - \frac{\pi^2 h^2}{2}

である。式 :eq:`eq-ch06-iter-count` に代入すると、反復回数は :math:`k \approx 2\ln(1/\varepsilon)/(\pi^2h^2)` となり、:math:`h^{-2}` に比例する。:math:`n = 32`\ （:math:`h = 1/33`）、:math:`\varepsilon = 10^{-8}` では約 4060 回で、実験の 3987 回とよく合う。収束が遅いのは、:math:`j = k = 1` の最も滑らかな誤差の成分がほとんど減らないためである。ヤコビ法やガウス・ザイデル法は隣の格子点の値で平均をとる操作なので、細かく振動する誤差はすぐに消えるが、格子全体にわたるなだらかな誤差は 1 回に 1 格子ずつしか情報が伝わらず、なかなか減らない。この性質を逆に利用して、粗い格子で滑らかな誤差を消すのが多重格子法（マルチグリッド法）である。

ガウス・ザイデル法については、ポアソン方程式の行列のような「整合順序」を持つ行列で :math:`\rho(G_{GS}) = \rho(G_J)^2` が成り立つことが知られている（ヤングの理論）。:math:`\ln \rho` が 2 倍になるので反復回数は半分になり、表のちょうど 2 倍の比と一致する。とはいえ、反復回数が :math:`h^{-2}` に比例するという本質は変わらない。

.. _ch06-sor:

SOR 法と最適な緩和係数
----------------------

ガウス・ザイデル法の 1 回の更新量 :math:`x_i^{GS} - x_i^{(k)}` は、滑らかな誤差に対しては小さすぎる。そこで更新量を :math:`\omega` 倍に拡大して

.. math::
   :label: eq-ch06-sor

   x_i^{(k+1)} = (1 - \omega)x_i^{(k)} + \omega x_i^{GS}

とする方法を **SOR 法**\ （successive over-relaxation、逐次過緩和法）という。:math:`x_i^{GS}` は式 :eq:`eq-ch06-gs` の右辺（新しい値を使って計算した値）で、:math:`\omega` を\ **緩和係数**\ という。:math:`\omega = 1` ならガウス・ザイデル法そのものである。行列の形では

.. math::
   :label: eq-ch06-sor-matrix

   (D + \omega L)\bm{x}^{(k+1)} = \omega\bm{b} - \left(\omega U + (\omega - 1)D\right)\bm{x}^{(k)}

となり、やはり下三角行列の連立方程式を前進代入で解けばよい。

.. literalinclude:: ../examples/ch06_linear_iterative/sor.py
   :language: python
   :pyobject: sor
   :linenos:
   :caption: sor.py（SOR 法）

:download:`sor.py をダウンロード <../examples/ch06_linear_iterative/sor.py>`

SOR 法の反復行列 :math:`G_\omega` について、次のことが知られている。まず、どんな行列でも :math:`\rho(G_\omega) \ge |\omega - 1|` が成り立つ（カハンの定理）ので、収束するには :math:`0 < \omega < 2` が必要である。対称正定値行列ならこの範囲で必ず収束する。さらに、整合順序を持つ行列では、ヤコビ法のスペクトル半径 :math:`\rho_J` を使って最適な緩和係数とそのときのスペクトル半径が

.. math::
   :label: eq-ch06-omega-opt

   \omega_{\mathrm{opt}} = \frac{2}{1 + \sqrt{1 - \rho_J^2}}, \quad \rho(G_{\omega_{\mathrm{opt}}}) = \omega_{\mathrm{opt}} - 1

で与えられる（ヤングの理論）。ポアソン方程式では :math:`\rho_J = \cos\pi h` なので :math:`\omega_{\mathrm{opt}} = 2/(1 + \sin\pi h)` となり、

.. math::

   \rho(G_{\omega_{\mathrm{opt}}}) = \frac{1 - \sin\pi h}{1 + \sin\pi h} \approx 1 - 2\pi h

である。1 からのずれが :math:`h^2` から :math:`h` のオーダーに改善されるので、反復回数は :math:`h^{-2}` ではなく :math:`h^{-1}` に比例するようになる。サンプルの実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/sor.txt
   :language: text

:math:`n = 32` で、ガウス・ザイデル法の 1998 回が最適な :math:`\omega` では 126 回に減っている。下の表では、ガウス・ザイデル法の反復回数が :math:`n` を 2 倍にするごとに約 4 倍になるのに対し、SOR 法は約 2 倍で、理論どおり :math:`O(h^{-1})` になっている。なお、式 :eq:`eq-ch06-iter-count` に :math:`\rho = 0.8264` を入れると約 97 回となり、実験の 126 回より少ない。最適な :math:`\omega` では :math:`G_\omega` の固有値が重なって対角化できなくなり、誤差が :math:`\rho^k` ではなく :math:`k\rho^{k}` 程度でしか減らないためである。

.. figure:: _generated/images/fig_ch06_sor_omega.svg
   :name: fig-ch06-sor-omega
   :width: 80%

   SOR 法の緩和係数と反復回数（:math:`n = 16, 32`、破線は理論上の最適値）

:numref:`fig-ch06-sor-omega` は、緩和係数を細かく変えたときの反復回数である。反復回数は最適値で鋭い谷を作り、谷の左側（:math:`\omega < \omega_{\mathrm{opt}}`）では緩やかに、右側では直線的に増える。実験の表でも、最適値より 0.026 小さい :math:`\omega = 1.8` で 182 回、0.074 大きい :math:`\omega = 1.9` で 198 回であり、最適値が正確に分からないときは、小さめよりも大きめに見積もるほうが損が少ない。また、格子が細かいほど谷が鋭くなり、:math:`\omega` の選び方に敏感になる。一般の問題では :math:`\rho_J` が分からないので、:math:`\omega_{\mathrm{opt}}` を事前に求めることは難しい。これが SOR 法の実用上の弱点である。

ガウス・ザイデル法と SOR 法には、成分を順番に更新するため並列化しにくいという弱点もある。格子点を市松模様の 2 色に塗り分け、同じ色の点を同時に更新する\ **赤黒順序付け**\ （red-black ordering）を使うと、各色の中では並列に計算できる。現在では、SOR 法を単独の解法として使うことは少なく、次節以降の共役勾配法の前処理や、多重格子法の平滑化（滑らかでない誤差を消す操作）として使われることが多い。

.. _ch06-cg:

最急降下法と共役勾配法
----------------------

ここからは :math:`A` が対称正定値である場合を考える。このとき、連立一次方程式を解くことは、2 次形式

.. math::
   :label: eq-ch06-quadratic

   \phi(\bm{x}) = \frac{1}{2}\bm{x}^{\mathrm{T}}A\bm{x} - \bm{b}^{\mathrm{T}}\bm{x}

を最小化することと同値である。実際、勾配は :math:`\nabla\phi(\bm{x}) = A\bm{x} - \bm{b} = -\bm{r}` なので、停留点は :math:`A\bm{x} = \bm{b}` の解 :math:`\bm{x}^*` であり、:math:`A` が正定値なのでそこで最小になる。さらに、:math:`\bm{e} = \bm{x} - \bm{x}^*` とすると

.. math::
   :label: eq-ch06-energy

   \phi(\bm{x}) - \phi(\bm{x}^*) = \frac{1}{2}\bm{e}^{\mathrm{T}}A\bm{e} = \frac{1}{2}\|\bm{e}\|_A^2

が成り立つ。:math:`\|\bm{e}\|_A = \sqrt{\bm{e}^{\mathrm{T}}A\bm{e}}` を **A ノルム**\ （エネルギーノルム）という。:math:`\phi` を小さくすることは、誤差の A ノルムを小さくすることにほかならない。:math:`\phi` の等高線は、:math:`A` の固有ベクトルを軸とし、軸の長さの比が :math:`\sqrt{\lambda_{\max}/\lambda_{\min}} = \sqrt{\kappa(A)}` の楕円（高次元では楕円体）になる。

最急降下法
^^^^^^^^^^

最小化の最も自然な方法は、関数が最も速く減る方向、つまり勾配の逆向き :math:`-\nabla\phi = \bm{r}_k` に進む\ **最急降下法**\ （steepest descent method）である。方向 :math:`\bm{p}` に沿った 1 次元の最小化（直線探索）は 2 次関数なので厳密に解ける。:math:`\phi(\bm{x}_k + \alpha\bm{p})` を :math:`\alpha` で微分して 0 とおくと

.. math::
   :label: eq-ch06-line-search

   \alpha = \frac{\bm{p}^{\mathrm{T}}\bm{r}_k}{\bm{p}^{\mathrm{T}}A\bm{p}}

となる。最急降下法では :math:`\bm{p} = \bm{r}_k` なので :math:`\alpha_k = \bm{r}_k^{\mathrm{T}}\bm{r}_k / \bm{r}_k^{\mathrm{T}}A\bm{r}_k` であり、

.. math::

   \bm{x}_{k+1} = \bm{x}_k + \alpha_k\bm{r}_k, \quad \bm{r}_{k+1} = \bm{r}_k - \alpha_k A\bm{r}_k

と更新する（残差の更新式は :math:`\bm{r}_{k+1} = \bm{b} - A\bm{x}_{k+1}` を展開したもので、行列とベクトルの積 :math:`A\bm{r}_k` を使い回せる）。直線探索が厳密なので、新しい残差（勾配）は進んできた方向と直交する（:math:`\bm{r}_{k+1}^{\mathrm{T}}\bm{r}_k = 0`）。

最急降下法の誤差は、1 回の反復で

.. math::
   :label: eq-ch06-sd-rate

   \|\bm{e}_{k+1}\|_A \le \frac{\kappa - 1}{\kappa + 1}\|\bm{e}_k\|_A, \quad \kappa = \kappa(A)

だけ減ることが知られている。:math:`\kappa` が大きいと収束率は :math:`1 - 2/\kappa` に近く、反復回数は :math:`\kappa` に比例する。ポアソン方程式では :math:`\kappa \propto h^{-2}` なので、ヤコビ法と同じく :math:`O(h^{-2})` 回の反復が必要になる。

:numref:`fig-ch06-sd-cg-path` は、:math:`\kappa = 10` の :math:`2 \times 2` 行列で近似解の動きを等高線の上に描いたものである。最急降下法（橙）は、細長い楕円の谷を左右の壁に当たりながらジグザグに進み、71 回反復してようやく相対残差が :math:`10^{-6}` を下回る。ジグザグになるのは、毎回の方向が直前の方向と直交するためで、谷の向きに進む成分を毎回少しずつしか稼げない。

.. figure:: _generated/images/fig_ch06_sd_cg_path.svg
   :name: fig-ch06-sd-cg-path
   :width: 75%

   2 次形式の等高線上での最急降下法と共役勾配法の近似解の動き

共役な方向
^^^^^^^^^^

ジグザグの原因は、ある方向で最小化しても、次の方向での最小化がその成果を壊してしまうことにある。そこで、「一度最小化した方向については、以後の更新で最小性が崩れない」ような方向の組を考える。:math:`N` 本の零でないベクトル :math:`\bm{p}_0, \dots, \bm{p}_{N-1}` が

.. math::
   :label: eq-ch06-conjugate

   \bm{p}_i^{\mathrm{T}}A\bm{p}_j = 0 \quad (i \ne j)

を満たすとき、これらは互いに **A 共役**\ （A-conjugate）であるという。A 共役なベクトルは 1 次独立なので、初期誤差を :math:`\bm{x}^* - \bm{x}_0 = \sum_j c_j\bm{p}_j` と展開できる。両辺に左から :math:`\bm{p}_k^{\mathrm{T}}A` をかけると、共役性から :math:`c_k = \bm{p}_k^{\mathrm{T}}A(\bm{x}^* - \bm{x}_0)/\bm{p}_k^{\mathrm{T}}A\bm{p}_k` となる。一方、:math:`\bm{x}_k = \bm{x}_0 + \sum_{j<k}\alpha_j\bm{p}_j` から方向 :math:`\bm{p}_k` へ直線探索したときの :math:`\alpha_k` は、式 :eq:`eq-ch06-line-search` と :math:`\bm{r}_k = A(\bm{x}^* - \bm{x}_k)` から

.. math::

   \alpha_k = \frac{\bm{p}_k^{\mathrm{T}}A(\bm{x}^* - \bm{x}_k)}{\bm{p}_k^{\mathrm{T}}A\bm{p}_k} = \frac{\bm{p}_k^{\mathrm{T}}A(\bm{x}^* - \bm{x}_0)}{\bm{p}_k^{\mathrm{T}}A\bm{p}_k} = c_k

となる（2 つ目の等号で :math:`\bm{p}_k^{\mathrm{T}}A\bm{p}_j = 0`、:math:`j < k` を使った）。つまり、A 共役な方向に順に直線探索すると、展開係数が 1 つずつ正確に求まり、**高々** :math:`N` **回で厳密解に到達する**。:math:`\bm{x}_k` は、:math:`\bm{x}_0` に :math:`\bm{p}_0, \dots, \bm{p}_{k-1}` の 1 次結合を加えた点のうちで :math:`\phi` を最小にする点になっている。これは、A ノルムで見れば直交する座標軸に沿って 1 軸ずつ誤差を消していくことにあたる。

共役勾配法
^^^^^^^^^^

残る問題は、A 共役な方向をどう作るかである。:math:`A` の固有ベクトルは A 共役だが、求めるのに連立方程式より手間がかかる。**共役勾配法**\ （conjugate gradient method、CG 法）は、各反復で得られる残差（最急降下の方向）\ :math:`\bm{r}_{k}` を、それまでの方向と A 共役になるように修正して次の方向を作る。グラム・シュミットの直交化と同じ考え方で、:math:`\bm{p}_k = \bm{r}_k + \sum_{j<k}\beta_{kj}\bm{p}_j` とおいて共役性から :math:`\beta_{kj}` を決めればよい。ここで共役勾配法の要となる事実がある。残差と方向は :math:`\bm{r}_0, A\bm{r}_0, A^2\bm{r}_0, \dots` で張られる\ **クリロフ部分空間**

.. math::
   :label: eq-ch06-krylov

   \mathcal{K}_k(A, \bm{r}_0) = \mathrm{span}\{\bm{r}_0, A\bm{r}_0, \dots, A^{k-1}\bm{r}_0\}

の中にあり、:math:`\bm{r}_k` は :math:`\mathcal{K}_k` と直交する。:math:`j < k - 1` なら :math:`A\bm{p}_j \in \mathcal{K}_{j+2} \subset \mathcal{K}_k` なので :math:`\bm{r}_k^{\mathrm{T}}A\bm{p}_j = 0` となり、:math:`\beta_{kj} = 0` になる。つまり、**直前の方向 1 本と共役にするだけで、それより前のすべての方向とも自動的に共役になる**。これにより、過去の方向をすべて覚えておく必要がなく、1 回の反復の手間と記憶容量が一定になる。整理すると、共役勾配法は次の漸化式になる。

.. math::
   :label: eq-ch06-cg

   \begin{aligned}
   \alpha_k &= \frac{\bm{r}_k^{\mathrm{T}}\bm{r}_k}{\bm{p}_k^{\mathrm{T}}A\bm{p}_k}, &
   \bm{x}_{k+1} &= \bm{x}_k + \alpha_k\bm{p}_k, &
   \bm{r}_{k+1} &= \bm{r}_k - \alpha_k A\bm{p}_k, \\
   \beta_k &= \frac{\bm{r}_{k+1}^{\mathrm{T}}\bm{r}_{k+1}}{\bm{r}_k^{\mathrm{T}}\bm{r}_k}, &
   \bm{p}_{k+1} &= \bm{r}_{k+1} + \beta_k\bm{p}_k &&
   \end{aligned}

初期値は :math:`\bm{p}_0 = \bm{r}_0 = \bm{b} - A\bm{x}_0` である。:math:`\alpha_k` の分子が式 :eq:`eq-ch06-line-search` の :math:`\bm{p}_k^{\mathrm{T}}\bm{r}_k` と同じになること、:math:`\beta_k` が :math:`\bm{p}_{k+1}^{\mathrm{T}}A\bm{p}_k = 0` から得られる :math:`-\bm{r}_{k+1}^{\mathrm{T}}A\bm{p}_k/\bm{p}_k^{\mathrm{T}}A\bm{p}_k` と等しくなることは、残差の直交性 :math:`\bm{r}_{k+1}^{\mathrm{T}}\bm{r}_k = 0` などを使って確かめられる。1 回の反復に必要なのは、行列とベクトルの積 1 回、内積 2 回、ベクトルの足し算 3 回だけで、記憶するベクトルは :math:`\bm{x}, \bm{r}, \bm{p}, A\bm{p}` の 4 本である。次の実装には、後で使う前処理（引数 ``M_inv``）も含めている。前処理が無い場合（``M_inv=None``）は :math:`\bm{z} = \bm{r}` となり、式 :eq:`eq-ch06-cg` そのものになる。

.. literalinclude:: ../examples/ch06_linear_iterative/conjugate_gradient.py
   :language: python
   :pyobject: conjugate_gradient
   :linenos:
   :caption: conjugate_gradient.py（前処理付き共役勾配法）

:download:`conjugate_gradient.py をダウンロード <../examples/ch06_linear_iterative/conjugate_gradient.py>`

:numref:`fig-ch06-sd-cg-path` の共役勾配法（青）は、1 回目は最急降下法と同じ方向に進むが、2 回目は谷の中心に向かう共役な方向をとり、:math:`N = 2` 回で解に到達している。

ただし、「:math:`N` 回で厳密解」という性質は、丸め誤差の無い世界での話である。浮動小数点数で計算すると、方向の共役性や残差の直交性は少しずつ失われ、:math:`N` 回では終わらないことがある。一方で、実用上の問題では :math:`N` よりはるかに少ない回数で十分な精度に達する。そのため、共役勾配法は有限回で終わる直接法としてではなく、残差を見ながら止める反復法として使う。

.. _ch06-cg-convergence:

共役勾配法の収束と条件数、前処理
--------------------------------

反復法の比較
^^^^^^^^^^^^

ここまでの手法を、:math:`n = 32`\ （未知数 1024）のポアソン方程式で比べる。:numref:`fig-ch06-residuals` は相対残差の推移である（SSOR 前処理付き共役勾配法は後で説明する）。

.. figure:: _generated/images/fig_ch06_residuals.svg
   :name: fig-ch06-residuals
   :width: 100%

   各反復法の相対残差の推移（2 次元ポアソン方程式、:math:`n = 32`）。左は全体、右は最初の 300 回の拡大

ヤコビ法と最急降下法の線はほぼ重なり、約 4000 回かかっている。ガウス・ザイデル法はその半分、SOR 法は約 130 回である。共役勾配法は 95 回で、最適な緩和係数を知っている SOR 法よりもさらに少なく、しかも緩和係数のような調整の必要な値を持たない。共役勾配法の残差は単調には減らず、細かく上下しながら減っていく。共役勾配法が最小化しているのは A ノルムの誤差であり、残差の 2 ノルムではないためである。実行結果を数値で見ておく。

.. literalinclude:: _generated/outputs/conjugate_gradient.txt
   :language: text

どの手法も直接法（``spsolve``）の解と :math:`10^{-9}` 以下の差で一致している。一方、直接法の解と微分方程式の厳密解の差（離散化の誤差）は :math:`8.5 \times 10^{-5}` であり、反復法の誤差よりはるかに大きい。偏微分方程式を解くときは、反復法の許容誤差を離散化の誤差より十分小さくすれば足り、それ以上厳しくしても全体の精度は上がらない。最後の行は SciPy の ``scipy.sparse.linalg.cg`` の結果で、自作の実装と同じ 95 回で収束している。

条件数と反復回数
^^^^^^^^^^^^^^^^

共役勾配法の :math:`k` 回目の近似解は、:math:`\bm{x}_0 + \mathcal{K}_k(A, \bm{r}_0)` の中で :math:`\|\bm{e}\|_A` を最小にする点である。:math:`\mathcal{K}_k` の要素は :math:`A` の :math:`k-1` 次以下の多項式を :math:`\bm{r}_0` にかけたものなので、誤差は :math:`P(0) = 1` を満たす :math:`k` 次以下の多項式 :math:`P` を使って :math:`\bm{e}_k = P(A)\bm{e}_0` と書け、共役勾配法はその中で最良の :math:`P` を自動的に選んでいることになる。:math:`A` の固有値を :math:`\lambda_i` とすると

.. math::

   \frac{\|\bm{e}_k\|_A}{\|\bm{e}_0\|_A} \le \min_{P(0) = 1}\max_i |P(\lambda_i)|

である。区間 :math:`[\lambda_{\min}, \lambda_{\max}]` で絶対値が小さい多項式としてチェビシェフ多項式を使うと、次の評価が得られる。

.. math::
   :label: eq-ch06-cg-bound

   \|\bm{e}_k\|_A \le 2\left(\frac{\sqrt{\kappa} - 1}{\sqrt{\kappa} + 1}\right)^k\|\bm{e}_0\|_A

最急降下法の式 :eq:`eq-ch06-sd-rate` の :math:`\kappa` が :math:`\sqrt{\kappa}` に置き換わっている。:math:`\kappa` が大きいとき収束率は約 :math:`1 - 2/\sqrt{\kappa}` なので、誤差を :math:`\varepsilon` 倍にする反復回数は :math:`k \approx \frac{1}{2}\sqrt{\kappa}\ln(2/\varepsilon)` で、:math:`\sqrt{\kappa}` に比例する。ポアソン方程式では :math:`\sqrt{\kappa} \propto h^{-1}` なので、反復回数は :math:`O(h^{-1})` となり、最適な SOR 法と同じオーダーである。

また、多項式による見方から、固有値の\ **分布**\ も重要であることが分かる。異なる固有値が :math:`m` 個しかなければ、それらすべてを根に持つ :math:`m` 次多項式を選べるので、共役勾配法は :math:`m` 回で収束する。固有値がいくつかの塊に集まっている場合も、条件数から予想されるより速く収束する（:ref:`問 6.5 <ex-ch06-5>`）。

格子を細かくしながら、条件数と反復回数の関係を調べた結果が次の表と\ :numref:`fig-ch06-cg-kappa` である。

.. literalinclude:: _generated/outputs/cg_condition_number.txt
   :language: text

.. figure:: _generated/images/fig_ch06_cg_kappa.svg
   :name: fig-ch06-cg-kappa
   :width: 80%

   条件数と反復回数の関係（両対数グラフ）

格子を 2 倍に細かくすると条件数は約 4 倍になり、最急降下法の反復回数も約 4 倍（傾き 1）、共役勾配法は約 2 倍（傾き 1/2）になっている。表の「上界の式」は式 :eq:`eq-ch06-cg-bound` が :math:`10^{-8}` 以下になる :math:`k` で、実際の反復回数の約 2 倍である。評価式は最悪の場合の上界なので悲観的だが、:math:`\sqrt{\kappa}` に比例するという傾向は正しく表している（停止条件が残差で、評価式が A ノルムの誤差である違いもある）。

前処理
^^^^^^

反復回数が :math:`\sqrt{\kappa}` に比例するなら、条件数を小さくした等価な問題を解けばよい。:math:`A` に近く、しかも :math:`M\bm{z} = \bm{r}` を簡単に解ける対称正定値行列 :math:`M` を用意し、

.. math::

   M^{-1}A\bm{x} = M^{-1}\bm{b}

を解くことを考える。:math:`M^{-1}A` の固有値が 1 の近くに集まれば、少ない反復で収束する。これを\ **前処理**\ （preconditioning）といい、:math:`M` を\ **前処理行列**\ という。:math:`M^{-1}A` は一般に対称ではないが、:math:`M = CC^{\mathrm{T}}` と分解して :math:`C^{-1}AC^{-\mathrm{T}}` に共役勾配法を適用し、変数を元に戻して整理すると、:math:`C` を陽に使わない次の\ **前処理付き共役勾配法**\ （preconditioned CG、PCG）が得られる。

.. math::
   :label: eq-ch06-pcg

   \begin{aligned}
   \bm{z}_k &= M^{-1}\bm{r}_k, &
   \alpha_k &= \frac{\bm{r}_k^{\mathrm{T}}\bm{z}_k}{\bm{p}_k^{\mathrm{T}}A\bm{p}_k}, &
   \bm{x}_{k+1} &= \bm{x}_k + \alpha_k\bm{p}_k, \\
   \bm{r}_{k+1} &= \bm{r}_k - \alpha_k A\bm{p}_k, &
   \beta_k &= \frac{\bm{r}_{k+1}^{\mathrm{T}}\bm{z}_{k+1}}{\bm{r}_k^{\mathrm{T}}\bm{z}_k}, &
   \bm{p}_{k+1} &= \bm{z}_{k+1} + \beta_k\bm{p}_k
   \end{aligned}

:math:`\bm{p}_0 = \bm{z}_0 = M^{-1}\bm{r}_0` から始める。前処理がしていることは、各反復で残差 :math:`\bm{r}` を「:math:`A^{-1}` の近似」\ :math:`M^{-1}` で変換してから方向を作ることである。:math:`M = A` なら 1 回で収束するが、それでは :math:`M\bm{z} = \bm{r}` を解くことが元の問題と同じ難しさになる。:math:`M = I` なら前処理なしである。良い前処理は、この両極端の間で、:math:`M^{-1}\bm{r}` の計算の手間と反復回数の減少のバランスをとったものである。代表的な前処理を挙げる。

- **ヤコビ前処理**\ （対角スケーリング）：:math:`M = D`。手間はほぼ無いが、効果があるのは対角成分の大きさが行ごとに大きく異なる場合である。ポアソン方程式の行列は対角成分がすべて :math:`4/h^2` なので、:math:`M^{-1}A` は :math:`A` の定数倍にすぎず、反復回数は変わらない（実行結果の「ヤコビ前処理付き」が 95 回のまま）。係数が場所によって大きく変わる問題では効果がある（:ref:`問 6.4 <ex-ch06-4>`）。
- **SSOR 前処理**：SOR 法を前向きと後ろ向きに 1 回ずつ行う操作に対応する :math:`M = \frac{\omega}{2-\omega}\left(\frac{D}{\omega} + L\right)\left(\frac{D}{\omega}\right)^{-1}\left(\frac{D}{\omega} + U\right)`。:math:`A` が対称なら :math:`U = L^{\mathrm{T}}` なので :math:`M` も対称正定値になる。:math:`M^{-1}\bm{r}` は前進代入と後退代入を 1 回ずつ行えば計算できる。
- **不完全コレスキー分解**\ （incomplete Cholesky、IC）：コレスキー分解 :math:`A = LL^{\mathrm{T}}`\ （:ref:`5 章 <ch05>`）を、フィルインを捨てながら（例えば :math:`A` の非零要素の位置だけで）計算した :math:`M = \tilde{L}\tilde{L}^{\mathrm{T}}`。対称正定値行列の前処理として広く使われるが、SciPy には不完全コレスキー分解の関数は無い。非対称行列向けの不完全 LU 分解（ILU）は ``scipy.sparse.linalg.spilu`` として使える（GMRES 法の節で使う）。
- **多重格子法**\ （マルチグリッド法）：粗い格子での補正を組み合わせ、反復回数を格子の細かさにほとんど依存しないようにする前処理。ポアソン方程式のような楕円型の問題で最も効果的で、外部のパッケージ（PyAMG など）で使える。本書では扱わない。

本章のサンプルでは SSOR 前処理を実装した。

.. literalinclude:: ../examples/ch06_linear_iterative/conjugate_gradient.py
   :language: python
   :pyobject: ssor_preconditioner
   :linenos:
   :caption: conjugate_gradient.py（SSOR 前処理）

前の表の「SSOR(1)」は :math:`\omega = 1`\ （対称ガウス・ザイデル前処理）、「SSOR(調整)」は :math:`\omega = 2/(1 + 2\sin\pi h)` とした結果である。:math:`\omega = 1` の SSOR 前処理は反復回数を約 1/3 に減らすが、格子を細かくしたときの増え方（約 2 倍）は前処理なしと同じである。前処理の 1 回の手間は行列とベクトルの積の 2 倍程度なので、計算時間の短縮は反復回数の比ほど大きくない。一方、:math:`\omega` を格子に合わせて 2 に近づけると、増え方が約 1.4 倍（:math:`\sqrt{2}` 倍）に下がり、反復回数が :math:`O(h^{-1/2})` になっている。これは、適切な :math:`\omega` を選んだ SSOR 前処理で :math:`\cond(M^{-1}A)` が :math:`O(h^{-2})` から :math:`O(h^{-1})` に改善されるという理論的な結果（アクセルソンによる）と合う。ここでの :math:`\omega` の式は実験で選んだもので、最適値の公式ではない。:numref:`fig-ch06-cg-kappa` の赤線の傾きが 1/4 に近いのはこのためである。

SciPy による求解
^^^^^^^^^^^^^^^^

実務では、SciPy の ``scipy.sparse.linalg.cg`` を使う。使い方は次のとおりである。

.. code-block:: python
   :linenos:

   import scipy.sparse.linalg as spla

   x, info = spla.cg(A, b, rtol=1e-8)              # 前処理なし
   M = spla.LinearOperator(A.shape, matvec=apply)  # apply(r) は M^{-1} r を返す関数
   x, info = spla.cg(A, b, rtol=1e-8, M=M)         # 前処理付き

戻り値の ``info`` は、0 なら収束、正の値なら反復回数の上限 ``maxiter`` に達して収束しなかったことを表す。**必ず info を確かめる**\ こと。停止条件は :math:`\|\bm{b} - A\bm{x}\| \le \max(\mathrm{rtol}\,\|\bm{b}\|, \mathrm{atol})` で、相対許容誤差のキーワードは ``rtol`` である（以前の版にあった ``tol`` は廃止された）。引数 ``M`` には、前処理行列 :math:`M` そのものではなく :math:`M^{-1}` の作用を表す ``LinearOperator`` を渡す。反復回数は ``callback`` に関数を渡して数えられる（サンプルの ``main`` を参照）。また、引数 ``A`` にも行列の代わりに ``LinearOperator`` を渡せるので、行列を作らずに積 :math:`A\bm{x}` だけを計算する関数で解くこともできる（行列フリー）。

.. _ch06-gmres:

非対称行列の解法（GMRES 法）
----------------------------

共役勾配法は :math:`A` が対称正定値であることを前提にしている。流れのある問題（移流拡散方程式など）を離散化すると対称でない行列が現れるが、これに共役勾配法を使うと収束は保証されない。非対称行列のための代表的な反復法が **GMRES 法**\ （generalized minimal residual method）である。

GMRES 法も、近似解を :math:`\bm{x}_k \in \bm{x}_0 + \mathcal{K}_k(A, \bm{r}_0)` から選ぶ。違いは選び方で、GMRES 法は\ **残差の 2 ノルム** :math:`\|\bm{b} - A\bm{x}_k\|_2` を最小にする点をとる。そのために、アーノルディ法と呼ばれるグラム・シュミットの直交化で :math:`\mathcal{K}_k` の正規直交基底 :math:`V_k = (\bm{v}_1, \dots, \bm{v}_k)` を作る。すると :math:`AV_k = V_{k+1}\bar{H}_k`\ （:math:`\bar{H}_k` は :math:`(k+1) \times k` の上ヘッセンベルグ行列）という関係が成り立ち、残差の最小化は :math:`\bm{x}_k = \bm{x}_0 + V_k\bm{y}` として

.. math::

   \min_{\bm{y}}\left\|\beta\bm{e}_1 - \bar{H}_k\bm{y}\right\|_2, \quad \beta = \|\bm{r}_0\|_2

という小さな :math:`(k+1) \times k` の最小二乗問題（:ref:`9 章 <ch09>`）に帰着する。残差は反復ごとに単調に減り、丸め誤差が無ければ高々 :math:`N` 回で解に到達する。

GMRES 法の弱点は、共役勾配法のような短い漸化式が無いことである。基底ベクトルをすべて記憶し、新しいベクトルをそのすべてと直交化するので、:math:`k` 回目の反復の手間と記憶容量が :math:`k` に比例して増える。そこで、:math:`m` 回反復したら近似解を新しい初期値として基底を捨て、最初からやり直す\ **リスタート**\ 付きの GMRES(:math:`m`) を使う。リスタートすると記憶容量は一定になるが、捨てた情報の分だけ収束が遅くなったり、停滞したりすることがある。そのため、非対称行列では前処理がいっそう重要になる。

サンプルでは、:math:`-\Delta u + \beta(\partial u/\partial x + \partial u/\partial y) = f` の移流項を中心差分で離散化した非対称行列を使い、``scipy.sparse.linalg.gmres`` で解いた。

.. literalinclude:: ../examples/ch06_linear_iterative/gmres_convection.py
   :language: python
   :pyobject: solve_with_gmres
   :linenos:
   :caption: gmres_convection.py（GMRES 法による求解）

.. literalinclude:: ../examples/ch06_linear_iterative/gmres_convection.py
   :language: python
   :pyobject: ilu_preconditioner
   :linenos:
   :caption: gmres_convection.py（不完全 LU 分解による前処理）

:download:`gmres_convection.py をダウンロード <../examples/ch06_linear_iterative/gmres_convection.py>`

``restart`` がリスタートまでの反復回数 :math:`m`\ （既定値は 20）、``maxiter`` はリスタートの回数の上限である。``callback_type="pr_norm"`` を指定すると、内側の反復ごとに（前処理した）相対残差がコールバックに渡される。前処理には ``spilu`` による不完全 LU 分解を使い、``drop_tol`` より小さい要素を捨てて疎性を保つ。実行結果と残差の推移を示す。

.. literalinclude:: _generated/outputs/gmres_convection.txt
   :language: text

.. figure:: _generated/images/fig_ch06_gmres.svg
   :name: fig-ch06-gmres
   :width: 80%

   GMRES 法の残差の推移（移流拡散方程式、:math:`n = 64`、:math:`\beta = 50`）

前処理なしの GMRES(20) は 243 回、リスタートを 200 回に延ばすと 139 回で収束する。リスタートが長いほど反復回数は減る傾向にあるが、その分だけ記憶容量と直交化の手間が増える。ILU 前処理は効果が大きく、``drop_tol=1e-1`` で 35 回、``drop_tol=1e-2`` で 9 回まで減る。``drop_tol`` を小さくするほど完全な LU 分解に近づいて反復回数は減るが、:math:`L` と :math:`U` の非零要素は :math:`A` の約 2.3 倍から約 4.3 倍に増え、分解の手間と記憶容量が増える。前処理付きの場合、:numref:`fig-ch06-gmres` の縦軸は前処理した残差なので、前処理なしの曲線と縦軸の値をそのまま比べることはできない。実行結果の表の「相対残差」は、前処理の有無によらず本来の残差 :math:`\|\bm{b} - A\bm{x}\|/\|\bm{b}\|` で計算し直した値である。

最後の行は、この非対称行列に共役勾配法を誤って使った結果である。2000 回反復しても収束せず（``info`` が 2000）、残差は初めより大きくなっている。行列の性質に合った解法を選ぶことが大切である。非対称行列の反復法には、GMRES 法のほかに、記憶容量が一定の BiCGSTAB 法（``scipy.sparse.linalg.bicgstab``）などもある。どれが速いかは問題によるので、いくつか試して比べるとよい。

.. _ch06-choice:

直接法と反復法の使い分け
------------------------

直接法と反復法の特徴を次の表にまとめる。

.. list-table:: 直接法と反復法の比較
   :name: tab-ch06-direct-iterative
   :header-rows: 1
   :widths: 20 40 40

   * - 観点
     - 直接法（``spsolve``、``splu``）
     - 反復法（``cg``、``gmres`` など）
   * - 記憶容量
     - フィルインのため行列より大きくなる。3 次元の問題で特に増える
     - 行列と数本のベクトル程度
   * - 計算量
     - 行列の構造と番号の付け方で決まる。事前に見積もりやすい
     - 1 回 :math:`O(\mathrm{nnz})` × 反復回数。反復回数は条件数と前処理で決まる
   * - 頑健さ
     - 正則なら（ピボット選択により）ほぼ確実に解ける
     - 収束しないことがある。行列の性質に合った手法と前処理の選択が必要
   * - 精度
     - 丸め誤差の範囲で解ける
     - 許容誤差で調整できる。粗い解で足りる場合は速い
   * - 右辺が多い場合
     - 分解を 1 回して使い回せる（``splu``、``factorized``）
     - 右辺ごとに反復が必要
   * - 行列を作れない場合
     - 使えない
     - 積 :math:`A\bm{x}` だけ計算できれば使える（``LinearOperator``）

おおまかな方針は次のとおりである。未知数が数万程度までの問題や、2 次元の偏微分方程式の多くでは、まず直接法の ``scipy.sparse.linalg.spsolve``\ （行列は CSC 形式または CSR 形式）を試すのがよい。調整の必要が無く、確実に解ける。同じ行列で右辺だけを変えて何度も解くなら（陰解法の時間発展など）、``splu`` や ``factorized`` で分解を一度だけ行う。3 次元の問題や未知数が非常に多い問題で、記憶容量や時間が足りなくなったら反復法に切り替える。対称正定値行列なら前処理付き共役勾配法、非対称行列なら前処理付き GMRES 法や BiCGSTAB 法が第一の候補である。反復法を使うときは、``info`` で収束を確かめ、許容誤差を問題に必要な精度（偏微分方程式なら離散化の誤差）に合わせて選ぶ。

.. code-block:: python
   :linenos:

   import scipy.sparse.linalg as spla

   x = spla.spsolve(A.tocsc(), b)    # 直接法（SuperLU）
   solve = spla.factorized(A.tocsc())  # 分解を 1 回だけ行い、
   x1, x2 = solve(b1), solve(b2)       # 複数の右辺に使い回す
   x, info = spla.cg(A, b, rtol=1e-8)  # 共役勾配法（対称正定値）
   x, info = spla.gmres(A, b, rtol=1e-8, restart=50)  # GMRES 法（非対称）

.. _ch06-summary:

まとめ
------

- 偏微分方程式の離散化から生じる大規模な疎行列の連立一次方程式では、直接法はフィルインによって記憶容量と計算量が増える。反復法は行列とベクトルの積だけで計算でき、疎性をそのまま生かせる。疎行列は ``scipy.sparse`` の CSR 形式などで格納する。
- ヤコビ法・ガウス・ザイデル法・SOR 法は :math:`A = M - N` の分解に基づく反復法で、反復行列のスペクトル半径 :math:`\rho(G) < 1` が収束の必要十分条件である。反復回数の目安は :math:`\ln\varepsilon/\ln\rho(G)`。ポアソン方程式では :math:`\rho(G_J) = \cos\pi h` で、反復回数は :math:`O(h^{-2})`、最適な緩和係数の SOR 法でも :math:`O(h^{-1})` である。
- 対称正定値行列の連立方程式は 2 次形式の最小化と同値である。最急降下法はジグザグに進み、反復回数は :math:`\kappa(A)` に比例する。A 共役な方向で直線探索すると高々 :math:`N` 回で解に達し、共役勾配法はその方向を直前の方向だけから作る。反復回数は :math:`\sqrt{\kappa(A)}` に比例し、固有値の分布にも依存する。
- 前処理は :math:`M^{-1}A` の条件数を下げて反復回数を減らす。ヤコビ前処理・SSOR 前処理・不完全コレスキー分解・多重格子法などがあり、前処理の手間と反復回数の減少のバランスで選ぶ。
- 非対称行列には、残差のノルムを最小にする GMRES 法（リスタートと ILU 前処理を組み合わせる）や BiCGSTAB 法を使う。共役勾配法を非対称行列に使ってはならない。
- 中規模までは直接法（``spsolve``）が手軽で確実である。大規模な問題では前処理付きの反復法を使い、``info`` と許容誤差を必ず確かめる。

.. _ch06-exercises:

確認問題
--------

.. _ex-ch06-1:

**問 6.1**\ （計算・導出）1 次元のポアソン方程式 :math:`-u'' = f`\ （:math:`0 < x < 1`、:math:`u(0) = u(1) = 0`）を内部 :math:`n` 点の中心差分で離散化した行列 :math:`A = T/h^2`\ （:math:`T = \mathrm{tridiag}(-1, 2, -1)`）について、ヤコビ法の反復行列のスペクトル半径を求めよ。:math:`T` の固有値は :math:`2 - 2\cos(j\pi h)`\ （:math:`j = 1, \dots, n`）である。さらに、誤差を :math:`10^{-8}` 倍にするのに必要な反復回数を :math:`n = 100` について見積もれ。:ref:`→ 解答 <ans-ch06-1>`

.. _ex-ch06-2:

**問 6.2**\ （計算・導出）最急降下法で、直線探索の係数が :math:`\alpha_k = \bm{r}_k^{\mathrm{T}}\bm{r}_k / \bm{r}_k^{\mathrm{T}}A\bm{r}_k` となることを導き、続く 2 つの残差が直交すること（:math:`\bm{r}_{k+1}^{\mathrm{T}}\bm{r}_k = 0`）を示せ。:ref:`→ 解答 <ans-ch06-2>`

.. _ex-ch06-3:

**問 6.3**\ （考察）2 次元ポアソン方程式の実験で、ヤコビ前処理付き共役勾配法の反復回数が前処理なしと同じ 95 回になった。その理由を説明せよ。また、反復回数がまったく同じになるだけでなく、近似解の列そのものが一致する理由も述べよ。:ref:`→ 解答 <ans-ch06-3>`

.. _ex-ch06-4:

**問 6.4**\ （実装）拡散係数が場所によって変わる方程式 :math:`-\nabla\cdot(a(x, y)\nabla u) = f` を、:math:`a = 10^{px}`\ （:math:`p = 0, 2, 4, 6`）として 5 点差分で離散化し、前処理なしとヤコビ前処理付きの共役勾配法の反復回数を比べよ。条件数 :math:`\kappa(A)` と :math:`\kappa(D^{-1}A)` も計算し、結果を説明せよ。:ref:`→ 解答 <ans-ch06-4>`

.. _ex-ch06-5:

**問 6.5**\ （実装）条件数がどれも約 100 で固有値の分布が異なる 3 つの対称正定値行列（固有値が 1〜100 に一様に分布、5 つの値に集中、1 付近に集中して外れ値が 3 個）を作り、共役勾配法の反復回数を比べよ。結果を、共役勾配法の多項式による見方から説明せよ。:ref:`→ 解答 <ans-ch06-5>`
