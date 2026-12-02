.. _ch08:

補間
====

実験や数値計算で得られるのは、とびとびの点での関数の値だけであることが多い。測定点の間の値を知りたい、表で与えられた物性値を滑らかな関数として微分方程式に組み込みたい、粗い格子の計算結果を細かい格子に写したい、といった場面では、与えられた点をすべて通る関数を作る\ **補間**\ （interpolation）が必要になる。本章では、多項式による補間（ラグランジュ形式・重心形式・ニュートン形式）と補間誤差の式から始め、次数を上げると誤差が爆発するルンゲ現象と、節点の選び方（チェビシェフ点）による対策を学ぶ。続いて、実用上もっとも重要な区分的な補間（区分線形補間・エルミート補間・3 次スプライン）を導き、3 次スプラインが :ref:`5 章 <ch05>`\ の三重対角行列の連立一次方程式に帰着することを示す。最後に、多次元の補間と SciPy の ``scipy.interpolate`` の使い方をまとめる。

.. _ch08-interp-vs-approx:

補間と近似の違い
----------------

:math:`n + 1` 個の互いに異なる点 :math:`x_0, x_1, \ldots, x_n`\ （**節点**、node）と、そこでの値 :math:`y_0, y_1, \ldots, y_n` が与えられたとき、すべての点で :math:`p(x_i) = y_i` を満たす関数 :math:`p` を求めることを補間という。これに対して、:math:`p(x_i)` と :math:`y_i` が一致することは求めず、全体として差が小さくなる関数を求めることを\ **近似**\ （approximation）という。近似の代表例は、残差の 2 乗和を最小にする最小二乗法である（:ref:`9 章 <ch09>`）。

どちらを使うかは、データの性質で決まる。データが正確な関数値（数式で計算した値や、高精度の数値計算の結果）であれば、すべての点を通る補間が自然である。一方、測定値のように雑音を含むデータを補間すると、雑音まで忠実に再現した波打つ曲線になってしまう。:numref:`fig-ch08-interp-vs-approx` は、直線に雑音を加えた 9 点のデータを 8 次の多項式で補間した結果と、最小二乗法で 2 次式を当てはめた結果である。補間多項式はすべての点を通るが、データの間で大きく振動しており、元の直線の傾向を表しているのは近似のほうである。

.. figure:: _generated/images/fig_ch08_interp_vs_approx.svg
   :name: fig-ch08-interp-vs-approx
   :width: 85%

   雑音のあるデータの補間（8 次多項式）と近似（最小二乗法の 2 次式）

補間に使う関数の候補はいろいろあるが、本章では主に多項式と区分多項式を扱う。多項式は計算が四則演算だけで済み、微分・積分も簡単なので、数値計算の部品として使いやすい。:math:`n + 1` 個の節点が互いに異なれば、それらを通る :math:`n` 次以下の多項式はただ 1 つ存在する。実際、:math:`p(x) = a_0 + a_1 x + \cdots + a_n x^n` とおいて条件 :math:`p(x_i) = y_i` を並べると、係数 :math:`a_j` についての連立一次方程式

.. math::
   :label: eq-ch08-vandermonde

   \begin{pmatrix} 1 & x_0 & \cdots & x_0^n \\ 1 & x_1 & \cdots & x_1^n \\ \vdots & \vdots & & \vdots \\ 1 & x_n & \cdots & x_n^n \end{pmatrix} \begin{pmatrix} a_0 \\ a_1 \\ \vdots \\ a_n \end{pmatrix} = \begin{pmatrix} y_0 \\ y_1 \\ \vdots \\ y_n \end{pmatrix}

が得られる。この係数行列を\ **ヴァンデルモンド行列**\ （Vandermonde matrix）という。その行列式は :math:`\prod_{i<j}(x_j - x_i)` であり、節点が互いに異なれば 0 にならないので、解はただ 1 つに決まる。

ただし、式 :eq:`eq-ch08-vandermonde` を数値的に解いて係数を求める方法は勧められない。ヴァンデルモンド行列は次数が上がると急速に悪条件になる（:ref:`9 章 <ch09>`\ で条件数を実際に計算する）ため、係数 :math:`a_j` に大きな誤差が入る。しかも、補間で欲しいのは係数ではなく多項式の値である。以下の節では、連立方程式を解かずに補間多項式を表す方法を順に見ていく。

.. _ch08-lagrange:

ラグランジュ補間と補間誤差の式
------------------------------

ラグランジュの補間公式
^^^^^^^^^^^^^^^^^^^^^^

補間多項式を直接書き下すには、節点 :math:`x_k` でだけ 1 になり、他の節点では 0 になる :math:`n` 次多項式

.. math::
   :label: eq-ch08-lagrange-basis

   \ell_k(x) = \prod_{j \ne k} \frac{x - x_j}{x_k - x_j} \qquad (k = 0, 1, \ldots, n)

を用意すればよい。これを\ **ラグランジュの基底多項式**\ という。:math:`\ell_k(x_i)` は :math:`i = k` のとき 1、:math:`i \ne k` のとき 0 なので、

.. math::
   :label: eq-ch08-lagrange

   p(x) = \sum_{k=0}^{n} y_k \ell_k(x)

は :math:`p(x_i) = y_i` を満たす :math:`n` 次以下の多項式であり、一意性から求める補間多項式そのものである。これを\ **ラグランジュ補間**\ （Lagrange interpolation）という。:numref:`fig-ch08-lagrange-basis` は等間隔の 5 点での基底多項式である。各 :math:`\ell_k` は自分の節点で 1、他の節点で 0 になっているが、節点の間では 1 を超えたり負になったりしている。この「はみ出し」が、後で見るルンゲ現象の原因の 1 つになる。

.. figure:: _generated/images/fig_ch08_lagrange_basis.svg
   :name: fig-ch08-lagrange-basis
   :width: 80%

   等間隔の 5 点でのラグランジュの基底多項式

式 :eq:`eq-ch08-lagrange` をそのまま計算すると、1 点の値を求めるのに :math:`O(n^2)` 回の演算がかかる。理論的な道具としては便利だが、計算の手順としては次に述べる重心形式のほうが優れている。

補間誤差の式
^^^^^^^^^^^^

補間多項式が元の関数 :math:`f` をどれだけよく表すかは、次の\ **補間誤差の式**\ で表される。:math:`f` が :math:`n + 1` 回連続微分可能で :math:`p` が節点 :math:`x_0, \ldots, x_n` での補間多項式のとき、区間内の任意の :math:`x` に対して、節点と :math:`x` を含む区間のある点 :math:`\xi` が存在して

.. math::
   :label: eq-ch08-interp-error

   f(x) - p(x) = \frac{f^{(n+1)}(\xi)}{(n+1)!} w(x), \qquad w(x) = \prod_{k=0}^{n} (x - x_k)

が成り立つ。:math:`w(x)` を\ **節点多項式**\ と呼ぶ。

導出の要点を示す。:math:`x` が節点と一致すれば両辺とも 0 なので、節点でない :math:`x` を固定する。定数 :math:`K` を :math:`f(x) - p(x) = K w(x)` となるように選び、補助関数 :math:`g(t) = f(t) - p(t) - K w(t)` を考える。:math:`g` は :math:`n + 1` 個の節点と :math:`t = x` の合計 :math:`n + 2` 点で 0 になる。ロルの定理を繰り返し使うと、:math:`g'` は少なくとも :math:`n + 1` 点で、:math:`g''` は :math:`n` 点で、…、:math:`g^{(n+1)}` は少なくとも 1 点 :math:`\xi` で 0 になる。:math:`p` は :math:`n` 次以下なので :math:`p^{(n+1)} = 0`、:math:`w` は最高次の係数が 1 の :math:`n + 1` 次多項式なので :math:`w^{(n+1)} = (n+1)!` である。よって :math:`0 = g^{(n+1)}(\xi) = f^{(n+1)}(\xi) - K (n+1)!` となり、:math:`K = f^{(n+1)}(\xi) / (n+1)!` が得られる。

式 :eq:`eq-ch08-interp-error` は、誤差が「関数の高階導関数の大きさ」と「節点の配置で決まる :math:`w(x)` の大きさ」の積で決まることを示している。前者は関数の性質であり、後者は節点の選び方で制御できる。この見方は :numref:`ch08-runge`\ で重要になる。

例として、1 次の補間（区間 :math:`[x_0, x_1]` を直線で結ぶ、:math:`h = x_1 - x_0`）を考える。:math:`|w(x)| = |(x - x_0)(x - x_1)|` の区間内の最大値は中点での :math:`h^2/4` なので、

.. math::
   :label: eq-ch08-linear-error

   |f(x) - p(x)| \le \frac{h^2}{8} \max_{x_0 \le t \le x_1} |f''(t)|

となる。区間の幅を半分にすれば誤差は約 1/4 になる。この評価は :numref:`ch08-piecewise`\ の区分線形補間の誤差の次数 :math:`O(h^2)` の根拠であり、:ref:`11 章 <ch11>`\ の台形則の誤差の導出にも使われる。

重心形式
^^^^^^^^

ラグランジュ補間を効率よく安定に計算する方法が\ **重心形式**\ （barycentric form）である。重み

.. math::
   :label: eq-ch08-bary-weights

   w_k = \frac{1}{\prod_{j \ne k} (x_k - x_j)}

を使うと、基底多項式は :math:`\ell_k(x) = w(x) \, w_k / (x - x_k)` と書ける。これを式 :eq:`eq-ch08-lagrange` に代入すると :math:`p(x) = w(x) \sum_k w_k y_k / (x - x_k)` となる（第 1 形式）。さらに、定数関数 1 の補間は 1 そのものなので :math:`1 = w(x) \sum_k w_k / (x - x_k)` が成り立つ。両者の比をとって :math:`w(x)` を消すと

.. math::
   :label: eq-ch08-barycentric

   p(x) = \frac{\displaystyle\sum_{k=0}^{n} \frac{w_k}{x - x_k} y_k}{\displaystyle\sum_{k=0}^{n} \frac{w_k}{x - x_k}}

が得られる（第 2 形式、真の重心形式）。重み :math:`w_k` はデータ :math:`y_k` によらないので、節点を決めたら 1 回だけ :math:`O(n^2)` の計算で求めておけばよく、以後は 1 点あたり :math:`O(n)` で値が求まる。また、分子と分母に同じ誤差が入るため打ち消し合い、丸め誤差に強いことが知られている（Higham による解析）。:math:`x` が節点に一致すると 0 除算になるので、その場合は :math:`y_k` をそのまま返す。

.. literalinclude:: ../examples/ch08_interpolation/lagrange.py
   :language: python
   :pyobject: barycentric_weights
   :linenos:
   :caption: lagrange.py（重心形式の重み）

.. literalinclude:: ../examples/ch08_interpolation/lagrange.py
   :language: python
   :pyobject: barycentric_eval
   :linenos:
   :caption: lagrange.py（重心形式による補間）

:download:`lagrange.py をダウンロード <../examples/ch08_interpolation/lagrange.py>`

:math:`\sin x` を区間 :math:`[0, \pi]` の等間隔の 6 点で補間し、素朴なラグランジュの公式、重心形式、SciPy の ``scipy.interpolate.BarycentricInterpolator`` を比べた結果は次のとおりである。3 つの計算法の差は丸め誤差の程度であり、どれも同じ多項式を計算していることが分かる。補間誤差 :math:`1.3 \times 10^{-3}` は、式 :eq:`eq-ch08-interp-error` で :math:`|f^{(6)}| \le 1` としたときの上限 :math:`\max|w(x)|/6!` の範囲に収まっている。

.. literalinclude:: _generated/outputs/lagrange.txt
   :language: text

.. _ch08-newton:

ニュートン補間と差分商
----------------------

ラグランジュ形式には、節点を 1 つ追加するとすべての基底多項式が変わってしまうという不便さがある。データを順に追加しながら次数を上げたい場合には、**ニュートン補間**\ （Newton interpolation）の形が便利である。

差分商
^^^^^^

**差分商**\ （divided difference）を次のように再帰的に定義する。

.. math::
   :label: eq-ch08-divided-difference

   \begin{aligned}
   f[x_i] &= f(x_i), \\
   f[x_i, x_{i+1}, \ldots, x_{i+k}] &= \frac{f[x_{i+1}, \ldots, x_{i+k}] - f[x_i, \ldots, x_{i+k-1}]}{x_{i+k} - x_i}.
   \end{aligned}

1 階の差分商 :math:`f[x_0, x_1] = (f(x_1) - f(x_0))/(x_1 - x_0)` は 2 点を結ぶ直線の傾きであり、:math:`k` 階の差分商は :math:`k` 階導関数を差分で近似したものに相当する。実際、平均値の定理を一般化すると、:math:`f[x_0, \ldots, x_k] = f^{(k)}(\xi)/k!` を満たす :math:`\xi` が節点の間にあることが示せる。

ニュートン形式
^^^^^^^^^^^^^^

差分商を係数とする

.. math::
   :label: eq-ch08-newton-form

   p(x) = f[x_0] + f[x_0, x_1](x - x_0) + f[x_0, x_1, x_2](x - x_0)(x - x_1) + \cdots + f[x_0, \ldots, x_n] \prod_{k=0}^{n-1} (x - x_k)

は、節点 :math:`x_0, \ldots, x_n` での補間多項式に一致する。これを\ **ニュートン形式**\ という。:math:`k` 番目の項は :math:`x_0, \ldots, x_{k-1}` で 0 になるので、最初の :math:`k` 項だけで :math:`x_0, \ldots, x_{k-1}` の補間多項式になっている。したがって、節点 :math:`x_{n+1}` を追加しても、それまでの係数は変わらず、項 :math:`f[x_0, \ldots, x_{n+1}] \prod_{k=0}^{n} (x - x_k)` を 1 つ足すだけでよい。同じ考え方から、補間誤差の式 :eq:`eq-ch08-interp-error` は :math:`f(x) - p(x) = f[x_0, \ldots, x_n, x] \, w(x)` とも書ける。

係数は差分商の表を作って求める。表の各列は前の列から求まるので、配列を 1 本だけ用意して後ろから上書きしていけばよく、計算量は :math:`O(n^2)` である。多項式の値は、ホーナー法（Horner's method）と同じ入れ子の形 :math:`p(x) = c_0 + (x - x_0)(c_1 + (x - x_1)(c_2 + \cdots))` で、1 点あたり :math:`O(n)` で計算できる。

.. literalinclude:: ../examples/ch08_interpolation/newton_interp.py
   :language: python
   :pyobject: divided_differences
   :linenos:
   :caption: newton_interp.py（差分商）

.. literalinclude:: ../examples/ch08_interpolation/newton_interp.py
   :language: python
   :pyobject: newton_eval
   :linenos:
   :caption: newton_interp.py（ニュートン形式の値）

:download:`newton_interp.py をダウンロード <../examples/ch08_interpolation/newton_interp.py>`

4 点 :math:`(0, 1), (1, 3), (2, 2), (3, 5)` で係数を求め、さらに点 :math:`(4, 4)` を追加した結果は次のとおりである。追加後の係数の先頭 4 つは追加前と同じで、末尾に 1 つ増えただけである。単項式の係数（``numpy.polyfit`` で求めたもの）との対応は、ニュートン形式を展開すれば確かめられる（:ref:`問 8.2 <ex-ch08-2>`）。

.. literalinclude:: _generated/outputs/newton_interp.txt
   :language: text

ラグランジュ形式（重心形式）とニュートン形式は同じ多項式の異なる表し方であり、どちらを使っても値は（丸め誤差を除いて）同じである。節点が固定でデータだけが変わるなら重心形式、節点を順に追加するならニュートン形式が向いている。ニュートン形式は節点の並べ方によって丸め誤差の大きさが変わるので、次数が高い場合は重心形式のほうが扱いやすい。

.. _ch08-runge:

ルンゲ現象とチェビシェフ点
--------------------------

ルンゲ現象
^^^^^^^^^^

節点を増やして補間多項式の次数を上げれば、補間の精度は上がるように思える。ところが、等間隔の節点では必ずしもそうならない。有名な例が、ルンゲ（Runge）が示した関数

.. math::
   :label: eq-ch08-runge

   f(x) = \frac{1}{1 + 25 x^2} \qquad (-1 \le x \le 1)

である。この関数は実数の範囲では何回でも微分でき、グラフも滑らかな山形をしている。しかし、:numref:`fig-ch08-runge` の左のように等間隔の節点で補間すると、区間の両端の近くで補間多項式が大きく振動し、次数を 10 次から 16 次に上げると振動はかえって大きくなる。この現象を\ **ルンゲ現象**\ （Runge phenomenon）という。

.. figure:: _generated/images/fig_ch08_runge.svg
   :name: fig-ch08-runge
   :width: 100%

   ルンゲ関数の補間。左: 等間隔の節点、右: チェビシェフ点（点は節点）

原因は補間誤差の式 :eq:`eq-ch08-interp-error` の 2 つの因子から説明できる。第 1 に、ルンゲ関数は複素平面の :math:`x = \pm i/5` に極を持つため、高階導関数が :math:`|f^{(n+1)}| \sim (n+1)! \cdot 5^{n+1}` 程度の速さで大きくなり、:math:`|f^{(n+1)}|/(n+1)!` は次数とともに指数関数的に増える。第 2 に、等間隔の節点では節点多項式 :math:`|w(x)|` が区間の両端の近くで中央より桁違いに大きくなる（:numref:`fig-ch08-runge-error` の左）。両端では「大きな導関数 × 大きな :math:`w(x)`」となり、:math:`w(x)` が次数とともに小さくなる速さを導関数の増え方が上回るため、誤差が発散する。

チェビシェフ点
^^^^^^^^^^^^^^

節点の配置で制御できるのは :math:`w(x)` のほうである。区間 :math:`[-1, 1]` で :math:`\max |w(x)|` を最小にする節点は、**チェビシェフ多項式** :math:`T_{n+1}(x) = \cos((n+1)\arccos x)` の零点

.. math::
   :label: eq-ch08-chebyshev-nodes

   x_k = \cos\left(\frac{(2k+1)\pi}{2(n+1)}\right) \qquad (k = 0, 1, \ldots, n)

であることが知られている。これを\ **チェビシェフ点**\ （Chebyshev nodes）という。このとき :math:`w(x) = T_{n+1}(x)/2^n` となり、:math:`|T_{n+1}(x)| \le 1` から :math:`\max|w(x)| = 2^{-n}` が成り立つ。チェビシェフ点は区間の両端に近いほど密に並び、等間隔の節点で :math:`w(x)` が大きくなっていた両端を押さえ込む。一般の区間 :math:`[a, b]` では、:math:`x = (a+b)/2 + (b-a)t/2` で :math:`[-1, 1]` の点 :math:`t` を写せばよい（チェビシェフ多項式の性質は :ref:`9 章 <ch09>`\ で詳しく扱う）。

.. literalinclude:: ../examples/ch08_interpolation/lagrange.py
   :language: python
   :pyobject: chebyshev_nodes
   :linenos:
   :caption: lagrange.py（チェビシェフ点）

次数を上げたときの最大誤差と :math:`\max|w(x)|` を、等間隔の節点とチェビシェフ点で比べた結果は次のとおりである。

.. literalinclude:: ../examples/ch08_interpolation/runge_phenomenon.py
   :language: python
   :pyobject: max_errors
   :linenos:
   :caption: runge_phenomenon.py（最大誤差の計算）

:download:`runge_phenomenon.py をダウンロード <../examples/ch08_interpolation/runge_phenomenon.py>`

.. literalinclude:: _generated/outputs/runge_phenomenon.txt
   :language: text

等間隔の節点では 4 次の 0.44 から 80 次の :math:`6 \times 10^{14}` まで誤差が増え続ける（高次では丸め誤差の拡大も加わっている）。チェビシェフ点の :math:`\max|w|` は理論値 :math:`2^{-n}` に一致しており、誤差は次数とともに減っていく。減り方は指数関数的で、20 次から 40 次で誤差は約 1/53 になっている。これは、極 :math:`\pm i/5` の位置から決まる定数 :math:`\rho = 1/5 + \sqrt{1 + 1/25} \approx 1.22` を使った理論的な見積もり「誤差 :math:`\approx C \rho^{-n}`」の :math:`\rho^{20} \approx 53` とよく合う。一般に、区間の近くに特異点を持たない滑らかな関数ほど :math:`\rho` が大きく、チェビシェフ点での補間は速く収束する。

.. figure:: _generated/images/fig_ch08_runge_error.svg
   :name: fig-ch08-runge-error
   :width: 100%

   左: 12 次の節点多項式 :math:`|w(x)|`、右: ルンゲ関数の補間の最大誤差と次数

誤差の伝わりやすさからも、等間隔の節点は不利である。データ :math:`y_k` に誤差 :math:`\delta_k` が入ると、補間多項式の誤差は :math:`\sum_k \delta_k \ell_k(x)` となり、最大で :math:`\Lambda_n = \max_x \sum_k |\ell_k(x)|` 倍に拡大される。この :math:`\Lambda_n` を\ **ルベーグ定数**\ （Lebesgue constant）といい、補間という操作の条件数にあたる（:ref:`3 章 <ch03>`）。チェビシェフ点では :math:`\Lambda_n` が :math:`(2/\pi)\log n` 程度にしか増えないのに対し、等間隔の節点ではおよそ :math:`2^{n+1}/(e\, n \log n)` の速さで指数関数的に増える。:numref:`fig-ch08-lagrange-basis` で見た基底多項式のはみ出しが、次数とともに急速に大きくなるためである。

実用上の結論は次のとおりである。

* 節点を自由に選べるなら、チェビシェフ点で補間すれば高次の多項式補間も安全に使える（:ref:`9 章 <ch09>`\ のチェビシェフ近似、``numpy.polynomial.Chebyshev.interpolate``）。
* 等間隔のデータしか無いなら、高次の多項式で補間してはならない。区分的な補間（次節以降）を使うか、低次の多項式で近似する（:ref:`9 章 <ch09>`）。

.. _ch08-piecewise:

区分線形補間とエルミート補間
----------------------------

区分線形補間
^^^^^^^^^^^^

ルンゲ現象を避けるもう 1 つの方法は、次数を上げる代わりに区間を細かく分け、小区間ごとに低次の多項式を使うことである。もっとも簡単なのは、隣り合う節点を直線で結ぶ\ **区分線形補間**\ （piecewise linear interpolation）である。小区間 :math:`[x_i, x_{i+1}]` で :math:`t = (x - x_i)/h_i`\ （:math:`h_i = x_{i+1} - x_i`）とおけば、

.. math::
   :label: eq-ch08-piecewise-linear

   p(x) = (1 - t) y_i + t \, y_{i+1}

である。NumPy の ``numpy.interp`` がこの計算を行う。各小区間で式 :eq:`eq-ch08-linear-error` が成り立つので、最大の刻み幅を :math:`h` とすれば誤差は :math:`h^2 \max|f''|/8` 以下であり、:math:`O(h^2)` で減る。区分線形補間は値がデータの最小値と最大値の範囲からはみ出さず、振動もしないという利点がある。一方、節点で折れ曲がるので導関数が不連続であり、精度も 2 次にとどまる。

エルミート補間
^^^^^^^^^^^^^^

各節点で関数値 :math:`y_i` に加えて導関数の値 :math:`d_i = f'(x_i)` も分かっている場合は、小区間ごとに値と傾きの 4 つの条件を満たす 3 次式を使える。これを\ **区分 3 次エルミート補間**\ （piecewise cubic Hermite interpolation）という。:math:`t = (x - x_i)/h_i` として、

.. math::
   :label: eq-ch08-hermite

   p(x) = h_{00}(t) y_i + h_{10}(t) h_i d_i + h_{01}(t) y_{i+1} + h_{11}(t) h_i d_{i+1}

と書ける。ここで :math:`h_{00} = (1 + 2t)(1 - t)^2`、:math:`h_{10} = t(1 - t)^2`、:math:`h_{01} = t^2(3 - 2t)`、:math:`h_{11} = t^2(t - 1)` はエルミートの基底関数で、たとえば :math:`h_{00}` は :math:`t = 0` で値 1、:math:`t = 1` で値 0、両端で傾き 0 となる。:math:`h_{10}` と :math:`h_{11}` に :math:`h_i` を掛けているのは、:math:`t` についての微分を :math:`x` についての微分に直すためである。節点で値と傾きの両方が一致するので、補間した関数は 1 階導関数まで連続になる。

.. literalinclude:: ../examples/ch08_interpolation/piecewise_hermite.py
   :language: python
   :pyobject: hermite_cubic
   :linenos:
   :caption: piecewise_hermite.py（区分 3 次エルミート補間）

:download:`piecewise_hermite.py をダウンロード <../examples/ch08_interpolation/piecewise_hermite.py>`

エルミート補間の誤差は、各節点を 2 重の節点とみなした補間誤差の式から :math:`|f(x) - p(x)| \le h^4 \max|f^{(4)}|/384` と評価でき、:math:`O(h^4)` で減る。:math:`f(x) = e^x \sin 3x` を区間 :math:`[0, 2]` で補間し、区間数を倍々にした結果は次のとおりである。表の「次数」は、区間数を 2 倍にしたときの誤差の比の :math:`\log_2` で、収束次数の推定値である（:ref:`3 章 <ch03>`）。区分線形補間は 2、エルミート補間は 4 に近づいており、理論どおりである。

.. literalinclude:: _generated/outputs/piecewise_hermite.txt
   :language: text

エルミート補間は精度が高いが、各節点の導関数の値が必要である。実際のデータでは導関数が分からないことが多く、その場合は導関数をデータから推定する。推定のしかたによって、次節の 3 次スプラインや、:numref:`ch08-scipy`\ で紹介する PCHIP・秋間（Akima）補間などの手法が生まれる。

.. _ch08-spline:

3 次スプライン
--------------

スプラインの条件
^^^^^^^^^^^^^^^^

**3 次スプライン**\ （cubic spline）は、各小区間で 3 次多項式であり、全体として 2 階導関数まで連続な関数 :math:`S(x)` である。名前は、製図で滑らかな曲線を引くのに使った細長い弾性体の定規（spline）に由来する。実際、自然スプライン（後述）は、データを通る 2 階連続微分可能な関数の中で曲げのエネルギーに相当する :math:`\int (S''(x))^2 \, dx` を最小にするという性質を持つ。

条件を数えてみる。小区間が :math:`n` 個あれば、各区間の 3 次式の係数は 4 個ずつ、合計 :math:`4n` 個ある。課す条件は、各区間の両端でデータを通る条件が :math:`2n` 個、内部の節点 :math:`x_1, \ldots, x_{n-1}` で 1 階導関数と 2 階導関数が連続という条件が :math:`2(n-1)` 個で、合計 :math:`4n - 2` 個である。残りの 2 個の条件を両端の\ **境界条件**\ で与えると、スプラインが決まる。

連立方程式の導出
^^^^^^^^^^^^^^^^

未知数として、各節点での 2 階導関数 :math:`M_i = S''(x_i)`\ （モーメントと呼ばれる）を選ぶと見通しがよい。:math:`S` は各区間で 3 次式なので :math:`S''` は 1 次式であり、:math:`[x_i, x_{i+1}]` では :math:`M_i` と :math:`M_{i+1}` を直線で結んだものになる。これを 2 回積分し、積分定数を :math:`S(x_i) = y_i`、:math:`S(x_{i+1}) = y_{i+1}` から決めると、

.. math::
   :label: eq-ch08-spline-piece

   \begin{aligned}
   S(x) = {} & M_i \frac{(x_{i+1} - x)^3}{6 h_i} + M_{i+1} \frac{(x - x_i)^3}{6 h_i} \\
   & + \left(\frac{y_i}{h_i} - \frac{M_i h_i}{6}\right)(x_{i+1} - x) + \left(\frac{y_{i+1}}{h_i} - \frac{M_{i+1} h_i}{6}\right)(x - x_i)
   \end{aligned}

が得られる。この形では、値の連続性と 2 階導関数の連続性は自動的に満たされている。残るのは 1 階導関数の連続性 :math:`S'(x_i^-) = S'(x_i^+)` で、式 :eq:`eq-ch08-spline-piece` を微分して隣り合う 2 区間で等しいとおくと、内部の節点 :math:`i = 1, \ldots, n-1` について

.. math::
   :label: eq-ch08-spline-system

   h_{i-1} M_{i-1} + 2(h_{i-1} + h_i) M_i + h_i M_{i+1} = 6 (d_i - d_{i-1}), \qquad d_i = \frac{y_{i+1} - y_i}{h_i}

が得られる。各式は隣り合う 3 つの未知数しか含まないので、係数行列は\ **三重対角行列**\ になる。しかも対角成分 :math:`2(h_{i-1} + h_i)` は非対角成分の和 :math:`h_{i-1} + h_i` より大きい（優対角）ので、ピボット選択をしなくても安定に解ける。したがって :ref:`5 章 <ch05>`\ のトーマス法（Thomas algorithm）を使えば、節点の数に比例する :math:`O(n)` の計算量でスプラインが求まる。

境界条件
^^^^^^^^

式 :eq:`eq-ch08-spline-system` は未知数 :math:`M_0, \ldots, M_n` の :math:`n + 1` 個に対して :math:`n - 1` 本しかない。よく使う境界条件は次の 3 種類である。

* **自然スプライン**\ （natural）: 両端で :math:`M_0 = M_n = 0`\ （曲率 0）とする。導関数の情報が要らないので手軽だが、元の関数の 2 階導関数が端で 0 でなければ、端の近くの精度が落ちる。
* **クランプ**\ （clamped、完全スプラインともいう）: 両端の傾き :math:`S'(x_0) = s_0`、:math:`S'(x_n) = s_n` を指定する。式 :eq:`eq-ch08-spline-piece` を微分して条件を書くと :math:`2h_0 M_0 + h_0 M_1 = 6(d_0 - s_0)`、:math:`h_{n-1} M_{n-1} + 2h_{n-1} M_n = 6(s_n - d_{n-1})` となり、三重対角の形を保つ。端の傾きが分かっている場合に最も精度が高い。
* **not-a-knot**: 2 番目と最後から 2 番目の節点 :math:`x_1`、:math:`x_{n-1}` で 3 階導関数も連続とする。すると最初の 2 区間が 1 つの 3 次式になり、:math:`x_1` が実質的に区間の境目（knot）でなくなるのでこの名がある。条件 :math:`(M_1 - M_0)/h_0 = (M_2 - M_1)/h_1` は 3 つの未知数を含むが、これで :math:`M_0` を消去すれば :math:`M_1, \ldots, M_{n-1}` の三重対角の連立方程式になる。導関数の情報なしに高い精度が得られるので、SciPy の ``CubicSpline`` の既定の境界条件になっている。

この 3 つの境界条件を実装したのが次の関数である。三重対角の連立方程式は、:ref:`5 章 <ch05>`\ のトーマス法と同じ手順の関数 ``solve_tridiagonal`` で解いている（サンプルを単独で動かせるように同じファイルに書いた）。SciPy を使うなら ``scipy.linalg.solve_banded`` でもよい。

.. literalinclude:: ../examples/ch08_interpolation/cubic_spline.py
   :language: python
   :pyobject: spline_moments
   :linenos:
   :caption: cubic_spline.py（スプラインの 2 階導関数を求める）

:download:`cubic_spline.py をダウンロード <../examples/ch08_interpolation/cubic_spline.py>`

not-a-knot の場合の係数（43〜46 行目）は、:math:`M_0 = M_1 + (h_0/h_1)(M_1 - M_2)` を :math:`i = 1` の式に代入して整理したもので、右端も同様である。消去した :math:`M_0` と :math:`M_n` は、解を求めた後に 48〜49 行目で計算する。スプラインの値は式 :eq:`eq-ch08-spline-piece` で計算する（関数 ``spline_eval``）。実行すると、まず不等間隔の 11 点で SciPy の ``CubicSpline`` と比べ、3 つの境界条件のどれでも丸め誤差の範囲で一致することを確かめている。続いて、等間隔の節点で区間数を倍々にしたときの最大誤差と収束次数を表示する。

.. literalinclude:: _generated/outputs/cubic_spline.txt
   :language: text

clamped と not-a-knot は 4 次で収束し、自然スプラインは 2 次にとどまっている。:numref:`fig-ch08-spline-bc` は区間数 16 のときの誤差の分布である。自然スプラインの誤差は両端の近くで大きく、内部ではほかの境界条件と同程度である。:math:`f(x) = e^x \sin 3x` は :math:`f''(0) = 6 \ne 0` なので、:math:`M_0 = 0` という誤った条件が端の近くに :math:`O(h^2)` の誤差を生み、それが内側に向かって速やかに減衰していく。区間の内側だけで測れば自然スプラインも 4 次で収束する（:ref:`問 8.5 <ex-ch08-5>`）。

.. figure:: _generated/images/fig_ch08_spline_bc.svg
   :name: fig-ch08-spline-bc
   :width: 85%

   区間数 16 の 3 次スプラインの誤差 :math:`|S(x) - f(x)|`\ （境界条件による違い）

:numref:`fig-ch08-piecewise-order` は、本節と前節の手法の誤差を刻み幅 :math:`h` に対して両対数でまとめたものである。傾き 2 の区分線形補間と自然スプライン、傾き 4 のエルミート補間・clamped・not-a-knot のスプラインに分かれる。エルミート補間はすべての節点の導関数を使うのに対し、clamped スプラインは両端の傾きの 2 つだけで同程度の精度を得ている。スプラインは、導関数の情報をほとんど使わずに滑らかで高精度な補間を作れる手法といえる。clamped スプラインの誤差は :math:`(5/384) h^4 \max|f^{(4)}|` 以下になることが知られている。

.. figure:: _generated/images/fig_ch08_piecewise_order.svg
   :name: fig-ch08-piecewise-order
   :width: 85%

   区分的な補間の最大誤差と刻み幅 :math:`h`\ （両対数。clamped とエルミートはほぼ重なっている）

.. _ch08-multidim:

多次元の補間
------------

格子上のデータ
^^^^^^^^^^^^^^

2 次元以上のデータは、格子の上で与えられる場合と、ばらばらの位置（散布データ）で与えられる場合とで扱いが大きく異なる。格子上のデータでは、1 次元の補間を方向ごとに繰り返す\ **テンソル積**\ の補間が使える。たとえば 2 次元の\ **双線形補間**\ （bilinear interpolation）では、点 :math:`(x, y)` を囲む格子の四角形の 4 頂点の値から、まず :math:`x` 方向に 2 回の線形補間を行い、その 2 つの結果を :math:`y` 方向に線形補間する。誤差は 1 次元と同じく :math:`O(h^2)` である。3 次スプラインも同様に方向ごとに組み合わせられる。

SciPy では ``scipy.interpolate.RegularGridInterpolator`` が格子上の補間を行う。格子は各方向の座標の配列の組 ``(x, y)`` で与え、値の配列は ``values[i, j] = f(x[i], y[j])`` の順に並べる。``numpy.meshgrid`` の既定（``indexing="xy"``）では添字の順が逆になるので、``indexing="ij"`` を指定するのがよい。``method`` には ``"nearest"``、``"linear"``、``"cubic"`` などを指定できる。

.. literalinclude:: ../examples/ch08_interpolation/interp_multidim.py
   :language: python
   :pyobject: grid_errors
   :linenos:
   :caption: interp_multidim.py（格子上の補間）

:download:`interp_multidim.py をダウンロード <../examples/ch08_interpolation/interp_multidim.py>`

散布データの補間
^^^^^^^^^^^^^^^^

散布データには、主に 2 つの方法がある。1 つは、点を頂点とする三角形（3 次元では四面体）に領域を分割し（ドロネー三角形分割、Delaunay triangulation）、三角形ごとに補間する方法である。``scipy.interpolate.griddata`` の ``method="linear"`` は三角形の中で 1 次式、``method="cubic"``\ （2 次元のみ）は三角形ごとの 3 次式を滑らかにつないだもの（Clough-Tocher 法）、``method="nearest"`` は最も近い点の値を使う。三角形分割はデータ点の凸包の内側しか覆わないので、凸包の外の点では ``nearest`` 以外は ``nan``\ （または ``fill_value`` に指定した値）を返す。

もう 1 つは\ **動径基底関数**\ （radial basis function、RBF）による補間で、

.. math::
   :label: eq-ch08-rbf

   s(\bm{x}) = \sum_{j=1}^{m} \lambda_j \, \phi(\|\bm{x} - \bm{x}_j\|) + (\text{low-degree polynomial})

の形の関数をデータ点で値が一致するように決める。:math:`\phi` には薄板スプライン（thin plate spline）\ :math:`\phi(r) = r^2 \log r` などを使う。係数 :math:`\lambda_j` は :math:`m` 元の密な連立一次方程式で決まるので、計算量は :math:`O(m^3)` であり、点の数が数千を超えると重くなる（``RBFInterpolator`` の ``neighbors`` 引数で近くの点だけを使うようにできる）。三角形分割と違って凸包の外でも値を返すが、データから離れた場所の値は信頼できない。

実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/interp_multidim.txt
   :language: text

格子上の補間では、``nearest`` は :math:`O(h)`、``linear`` は :math:`O(h^2)` で誤差が減っている。``cubic`` は 21 × 21 までは速く減るが、その先で減り方が鈍っている。これは、SciPy 1.13 以降の ``RegularGridInterpolator`` がスプラインの係数を求める連立一次方程式を、既定では反復法（``scipy.sparse.linalg.gcrotmk``）で解いており、その停止条件で決まる誤差が補間誤差より大きくなったためである。引数 ``solver=scipy.sparse.linalg.spsolve`` で直接法を指定すると（表の ``cubic+spsolve``）、81 × 81 で :math:`10^{-7}` まで誤差が下がり、4 次の収束が回復する。反復法（:ref:`6 章 <ch06>`）を内部で使う関数では、その停止条件が結果の精度を決めることがある。ライブラリの既定値をそのまま信じず、収束を確かめることが大切である。

散布データでは、100 点・400 点とも ``griddata`` の ``linear``・``cubic`` で評価点の一部が ``nan`` になっている（凸包の外の点）。表の誤差は ``nan`` を除いた点で測ったものである。凸包の内側では ``cubic`` が最も精度が高い。RBF は全域で値を返し、凸包の外での外挿を含んでも ``linear`` と同程度の誤差に収まっている。:numref:`fig-ch08-scattered` は 100 点のデータからの補間の様子で、``griddata`` の結果で色の無い部分が凸包の外である。

.. figure:: _generated/images/fig_ch08_scattered.png
   :name: fig-ch08-scattered
   :width: 100%

   100 点の散布データ（白い点）からの 2 次元の補間

.. _ch08-scipy:

SciPy による補間
----------------

SciPy の ``scipy.interpolate`` には多くの補間の道具があり、目的に合わせて選ぶ。主なものを\ :numref:`tab-ch08-scipy` にまとめる。

.. list-table:: 主な補間の関数・クラス
   :name: tab-ch08-scipy
   :header-rows: 1
   :widths: 32 68

   * - 関数・クラス
     - 内容と使いどころ
   * - ``numpy.interp``
     - 1 次元の区分線形補間。範囲外では端の値を返す。単調性が保たれ、振動しない。
   * - ``CubicSpline``
     - 3 次スプライン。``bc_type`` に ``"not-a-knot"``\ （既定）、``"natural"``、``"clamped"``、``"periodic"``、または ``((1, s0), (1, sn))`` のような導関数の指定を与える。``derivative()``・``integrate()`` で微分・積分もできる。
   * - ``PchipInterpolator``
     - 単調性を保つ区分 3 次エルミート補間（PCHIP）。導関数を、データが単調な区間で単調性を壊さないように推定する。振動させたくないデータに向く。
   * - ``Akima1DInterpolator``
     - 秋間の方法による区分 3 次補間。外れたデータの影響が局所的にとどまり、スプラインより振動が小さい。
   * - ``make_interp_spline``
     - 任意の次数 :math:`k` の補間 B スプライン。``k=3`` の既定は not-a-knot の 3 次スプラインと同じ。
   * - ``BarycentricInterpolator``
     - 重心形式による多項式補間。チェビシェフ点などの節点と組み合わせて使う。
   * - ``RegularGridInterpolator``
     - N 次元の格子上の補間（``nearest``・``linear``・``cubic`` など）。
   * - ``griddata``
     - N 次元の散布データの補間（三角形分割に基づく）。凸包の外は ``nan``。
   * - ``RBFInterpolator``
     - 動径基底関数による N 次元の散布データの補間。

古くからある ``scipy.interpolate.interp1d`` は、SciPy の文書で「legacy」（新しいコードでの使用は勧めない）と位置づけられている。線形補間なら ``numpy.interp``、3 次なら ``CubicSpline`` や ``make_interp_spline`` を使うとよい。``CubicSpline`` を使う最小の例を示す。

.. code-block:: python
   :linenos:

   import numpy as np
   from scipy.interpolate import CubicSpline

   x = np.linspace(0.0, 2.0, 11)
   s = CubicSpline(x, np.exp(x) * np.sin(3.0 * x), bc_type="not-a-knot")
   xq = np.linspace(0.0, 2.0, 5)
   print(s(xq))                 # 補間値
   print(s(xq, 1))              # 1 階導関数の値
   print(s.integrate(0.0, 2.0))  # 区間 [0, 2] の積分

手法を選ぶうえで注意したいのは、滑らかさと「はみ出し」（オーバーシュート）の兼ね合いである。段差のあるデータを補間した結果を\ :numref:`fig-ch08-overshoot` と次の実行結果に示す。データの値は 0 から 1 の範囲にあるが、3 次スプラインと秋間補間は段差の前後で範囲を約 4 % はみ出し、10 次の多項式補間はさらに大きくはみ出している。濃度や確率のように負になってはならない量、単調に増えるべき量を補間するときは、このはみ出しが問題になる。PCHIP と区分線形補間は範囲を守っている。PCHIP は滑らかさを 1 階導関数の連続までに抑える代わりに、単調性を保証している。

.. literalinclude:: ../examples/ch08_interpolation/interp_scipy_tools.py
   :language: python
   :pyobject: interpolants
   :linenos:
   :caption: interp_scipy_tools.py（各手法の補間）

:download:`interp_scipy_tools.py をダウンロード <../examples/ch08_interpolation/interp_scipy_tools.py>`

.. literalinclude:: _generated/outputs/interp_scipy_tools.txt
   :language: text

.. figure:: _generated/images/fig_ch08_overshoot.svg
   :name: fig-ch08-overshoot
   :width: 85%

   段差のあるデータの補間（3 次スプラインと秋間補間ははみ出し、PCHIP ははみ出さない）

もう 1 つの注意は\ **外挿**\ （extrapolation）である。``CubicSpline`` や ``PchipInterpolator`` は既定で範囲外の点でも端の区間の 3 次式をそのまま延長した値を返すが、データの範囲から離れるほど値は信頼できなくなる。``numpy.interp`` は範囲外で端の値を返す。範囲外の点を誤って評価していないかを確かめたい場合は、``CubicSpline(..., extrapolate=False)`` として範囲外で ``nan`` を返すようにするとよい。

まとめ
------

* 補間はデータ点をすべて通る関数を作ることであり、雑音のあるデータには近似（:ref:`9 章 <ch09>`）を使う。補間多項式は一意に決まるが、ヴァンデルモンド行列の連立方程式を解いて求めてはならない。
* ラグランジュ補間の誤差は :math:`f^{(n+1)}(\xi) w(x)/(n+1)!` で表され、関数の高階導関数と節点多項式 :math:`w(x)` の積で決まる。計算には重心形式（1 点あたり :math:`O(n)`、丸め誤差に強い）を使う。ニュートン形式は差分商を係数とし、節点の追加が容易である。
* 等間隔の節点で次数を上げるとルンゲ現象が起き、誤差が発散する。チェビシェフ点では :math:`\max|w| = 2^{-n}` となり、滑らかな関数なら誤差は指数関数的に減る。
* 区分線形補間は :math:`O(h^2)`、区分 3 次エルミート補間は :math:`O(h^4)` の精度を持つ。
* 3 次スプラインは 2 階導関数まで連続な区分 3 次式で、三重対角の連立方程式（トーマス法で :math:`O(n)`）で求まる。clamped と not-a-knot の境界条件では :math:`O(h^4)`、自然スプラインは端の近くで :math:`O(h^2)` に落ちる。
* 多次元では、格子上のデータに ``RegularGridInterpolator``、散布データに ``griddata`` や ``RBFInterpolator`` を使う。``griddata`` は凸包の外で ``nan`` を返し、``RegularGridInterpolator`` の ``cubic`` は既定の反復法の許容誤差で精度が頭打ちになることがある。
* はみ出しが許されないデータには PCHIP や区分線形補間を使い、外挿には注意する。

確認問題
--------

.. _ex-ch08-1:

**問 8.1**\ （計算・導出）式 :eq:`eq-ch08-linear-error` を使って、:math:`f(x) = \sin x` を区間 :math:`[0, \pi]` で等間隔の区分線形補間するとき、最大誤差を :math:`10^{-6}` 以下にするには区間をいくつに分ければよいかを求めよ。また、同じ精度を区分 3 次エルミート補間（誤差 :math:`h^4 \max|f^{(4)}|/384` 以下）で得るにはいくつに分ければよいか。:ref:`→ 解答 <ans-ch08-1>`

.. _ex-ch08-2:

**問 8.2**\ （計算・導出）4 点 :math:`(0, 1), (1, 3), (2, 2), (3, 5)` の差分商の表を手で作り、ニュートン形式の補間多項式を求めよ。さらに、それを展開して単項式 :math:`a_0 + a_1 x + a_2 x^2 + a_3 x^3` の形に直し、:numref:`ch08-newton`\ の実行結果（``numpy.polyfit`` の係数）と一致することを確かめよ。:ref:`→ 解答 <ans-ch08-2>`

.. _ex-ch08-3:

**問 8.3**\ （考察）ある装置の出力を 1 秒ごとに 30 点測定したデータ（雑音は十分小さい）がある。同僚が「30 点を全部通る 29 次の多項式を作れば、間の時刻の値が正確に分かる」と提案した。この提案の問題点を補間誤差の式とルベーグ定数の観点から説明し、代わりの方法を述べよ。測定時刻を自由に選べる場合はどうか。:ref:`→ 解答 <ans-ch08-3>`

.. _ex-ch08-4:

**問 8.4**\ （実装）微分できない点を持つ関数 :math:`f(x) = |x|` を区間 :math:`[-1, 1]` のチェビシェフ点で補間し、次数 :math:`n = 8, 16, \ldots, 256` での最大誤差を求めよ。誤差は次数に対してどのような速さで減るか。ルンゲ関数の場合（:numref:`ch08-runge`）と比べ、違いの理由を述べよ。等間隔の節点の場合も調べよ。:ref:`→ 解答 <ans-ch08-4>`

.. _ex-ch08-5:

**問 8.5**\ （実装）\ :numref:`ch08-spline`\ の関数 :math:`f(x) = e^x \sin 3x` を区間 :math:`[0, 2]` で自然スプラインにより補間し、区間全体での最大誤差と、内側の区間 :math:`[0.5, 1.5]` での最大誤差の収束次数をそれぞれ求めよ。結果から、自然スプラインの境界条件の影響について何が言えるか。:ref:`→ 解答 <ans-ch08-5>`
