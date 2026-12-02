.. _ch12:

常微分方程式（初期値問題）
==========================

物体の運動、電気回路、化学反応、個体数の変化など、時間とともに変わる量の多くは常微分方程式で表される。解析的に解ける方程式はごく一部であり、実務では数値的に解くことになる。本章では、初期値を与えて時間方向に解を進める\ **初期値問題**\ の数値解法を扱う。最も簡単なオイラー法から始め、局所打ち切り誤差と大域誤差の関係、ルンゲ・クッタ法と線形多段法、誤差を推定して刻み幅を自動で調整する方法を学ぶ。続いて、刻み幅を小さくしても精度ではなく安定性の理由で計算が破綻する現象を\ **安定領域**\ の考え方で説明し、それに対処する陰解法と、エネルギーなどの保存量を長時間にわたって保つシンプレクティック積分法を紹介する。最後に、実務で使う ``scipy.integrate.solve_ivp`` の手法・許容誤差・イベント検出の使い方をまとめる。本章の安定領域と陰解法の考え方は、:ref:`14 章 <ch14>`\ の偏微分方程式の時間発展でも中心的な役割を果たす。

.. _ch12-ivp:

初期値問題と高階方程式の 1 階化
-------------------------------

初期値問題とは、未知関数 :math:`\bm{y}(t) \in \mathbb{R}^m` について

.. math::
   :label: eq-ch12-ivp

   \bm{y}'(t) = \bm{f}(t, \bm{y}(t)), \qquad \bm{y}(t_0) = \bm{y}_0

を満たす解を :math:`t \ge t_0` で求める問題である。右辺 :math:`\bm{f}` が :math:`\bm{y}` についてリプシッツ連続（ある定数 :math:`L` があって :math:`\|\bm{f}(t, \bm{y}) - \bm{f}(t, \bm{z})\| \le L \|\bm{y} - \bm{z}\|`）なら、解はただ 1 つ存在する（:ref:`付録 A <app-a>`）。この定数 :math:`L` は後で誤差の評価にも現れる。

数値解法は、時刻 :math:`t_n = t_0 + nh` での近似値 :math:`\bm{y}_n \approx \bm{y}(t_n)` を順に計算する。:math:`h` を刻み幅と呼ぶ。本章の手法はすべて 1 階の連立方程式 :eq:`eq-ch12-ivp` を対象とするので、高階の方程式は 1 階の連立方程式に書き直してから解く。例えば減衰振動の方程式 :math:`x'' + 2\zeta x' + x = 0` は、速度 :math:`v = x'` を新しい未知数として :math:`\bm{y} = (x, v)^{\mathsf{T}}` とおけば

.. math::
   :label: eq-ch12-first-order

   \begin{pmatrix} x \\ v \end{pmatrix}' = \begin{pmatrix} v \\ -x - 2\zeta v \end{pmatrix}

となる。一般に :math:`m` 階の方程式 :math:`u^{(m)} = g(t, u, u', \dots, u^{(m-1)})` は、:math:`\bm{y} = (u, u', \dots, u^{(m-1)})^{\mathsf{T}}` とおけば :math:`m` 元の 1 階の連立方程式になる。初期条件も :math:`u(t_0), u'(t_0), \dots` の値がそのまま :math:`\bm{y}_0` になる。

本章のサンプルでは、右辺を「時刻 :math:`t` と 1 次元配列 :math:`\bm{y}` を受け取り、:math:`\bm{f}` の値の 1 次元配列を返す関数」として書く。これは SciPy の ``solve_ivp`` と同じ約束である。次のリストは、:math:`\zeta = 0.1` の減衰振動を 1 階化した右辺と、比較に使う厳密解である。以降の収束次数の実験では主にこの問題を使う。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_runge_kutta.py
   :language: python
   :pyobject: f_oscillator
   :linenos:
   :caption: ode_runge_kutta.py（減衰振動の右辺）

.. _ch12-euler:

オイラー法
----------

考え方と導出
^^^^^^^^^^^^

最も簡単な方法は、現在の点での傾き :math:`\bm{f}(t_n, \bm{y}_n)` が 1 ステップの間変わらないと考えて、接線に沿って進むことである。これは解のテイラー展開 :math:`\bm{y}(t_n + h) = \bm{y}(t_n) + h\bm{y}'(t_n) + O(h^2)` の 1 次の項までを使うことに当たる。

.. math::
   :label: eq-ch12-euler

   \bm{y}_{n+1} = \bm{y}_n + h\,\bm{f}(t_n, \bm{y}_n)

これを（前進）オイラー法（Euler method）と呼ぶ。右辺が既知の値だけで計算できるので陽解法である。:numref:`fig-ch12-euler-steps` は :math:`y' = -2ty`、:math:`y(0) = 1`\ （厳密解 :math:`e^{-t^2}`）を :math:`h = 0.4` で解いた様子である。各ステップで少しずつ厳密解からずれ、ずれた点からは「その点を通る別の解曲線」の接線に沿って進む。誤差はこのように各ステップで生じる誤差と、それまでの誤差が運ばれていく効果の両方からなる。

.. figure:: _generated/images/fig_ch12_euler_steps.svg
   :name: fig-ch12-euler-steps
   :width: 80%

   オイラー法の折れ線（:math:`h = 0.4`）。点線は各点を通る別の解曲線である。

実装は数行で済む。解の配列 ``Y`` は行が時刻、列が成分である。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_euler.py
   :language: python
   :pyobject: euler
   :linenos:
   :caption: ode_euler.py（オイラー法）

:download:`ode_euler.py をダウンロード <../examples/ch12_ode_ivp/ode_euler.py>`

局所打ち切り誤差と大域誤差
^^^^^^^^^^^^^^^^^^^^^^^^^^

誤差を 2 種類に分けて考える。**局所打ち切り誤差**\ は、厳密解の上から 1 ステップだけ進めたときに生じる誤差である。オイラー法では、テイラー展開から

.. math::
   :label: eq-ch12-euler-local

   \bm{\tau}_{n+1} = \bm{y}(t_{n+1}) - \bigl[\bm{y}(t_n) + h\,\bm{f}(t_n, \bm{y}(t_n))\bigr] = \frac{h^2}{2}\bm{y}''(t_n) + O(h^3)

となり、:math:`O(h^2)` である。一方、**大域誤差** :math:`\bm{e}_n = \bm{y}_n - \bm{y}(t_n)` は、:math:`t_0` から :math:`t_n` まで計算したときの実際の誤差である。オイラー法の式から厳密解の式を引くと

.. math::

   \bm{e}_{n+1} = \bm{e}_n + h\bigl[\bm{f}(t_n, \bm{y}_n) - \bm{f}(t_n, \bm{y}(t_n))\bigr] - \bm{\tau}_{n+1}

であり、リプシッツ条件から :math:`\|\bm{e}_{n+1}\| \le (1 + hL)\|\bm{e}_n\| + Ch^2`\ （:math:`C = \max\|\bm{y}''\|/2`）が成り立つ。これを :math:`\bm{e}_0 = \bm{0}` から繰り返し使い、:math:`(1 + hL)^n \le e^{nhL}` を用いると

.. math::
   :label: eq-ch12-global-bound

   \|\bm{e}_n\| \le \frac{Ch}{L}\left(e^{L(t_n - t_0)} - 1\right)

を得る。区間 :math:`[t_0, T]` を進むには :math:`(T - t_0)/h` 回のステップが要るので、:math:`O(h^2)` の局所誤差が :math:`O(1/h)` 回たまって大域誤差は :math:`O(h)` になる。一般に、局所打ち切り誤差が :math:`O(h^{p+1})` の 1 段法は大域誤差が :math:`O(h^p)` であり、これを **p 次の手法**\ と呼ぶ。オイラー法は 1 次である。式 :eq:`eq-ch12-global-bound` の因子 :math:`e^{L(t_n - t_0)}` は、誤差が解の不安定性によって増幅されうることを表している。この評価は最悪の場合であり、減衰する問題では実際の誤差はずっと小さい。

次の実行結果は、:math:`t = 1` から 1 ステップ進めたときの局所誤差と、:math:`t = 2` での大域誤差を、刻み幅を半分にしながら調べたものである。

.. literalinclude:: _generated/outputs/ode_euler.txt
   :language: text

刻み幅が半分になると局所誤差は約 1/4、大域誤差は約 1/2 になり、それぞれ 2 次・1 次であることが確かめられる。:numref:`fig-ch12-local-global` は同じ結果を両対数グラフに描いたもので、傾きから次数が読み取れる（:ref:`3 章 <ch03>`）。

.. figure:: _generated/images/fig_ch12_local_global.svg
   :name: fig-ch12-local-global
   :width: 75%

   オイラー法の局所打ち切り誤差（傾き 2）と大域誤差（傾き 1）

なお、刻み幅を極端に小さくすると、ステップ数に比例して丸め誤差がたまり、大域誤差はある所から減らなくなる（:ref:`2 章 <ch02>`）。倍精度で 1 次の手法を使う場合、この下限に届く前に計算時間が問題になることが多い。精度を上げるには刻み幅を小さくするより、次数の高い手法を使うほうが効率がよい。

.. _ch12-rk:

ルンゲ・クッタ法
----------------

2 次の手法
^^^^^^^^^^

オイラー法の精度が低いのは、ステップの始点の傾きだけを使うからである。区間 :math:`[t_n, t_{n+1}]` の中の複数の点で傾きを評価し、それらを平均すればもっと良い近似が得られる。例えば、厳密な関係 :math:`\bm{y}(t_{n+1}) = \bm{y}(t_n) + \int_{t_n}^{t_{n+1}} \bm{f}(t, \bm{y}(t))\,dt` の積分を台形則で近似し、終点の未知の値をオイラー法で予測すると

.. math::
   :label: eq-ch12-heun

   \bm{k}_1 = \bm{f}(t_n, \bm{y}_n), \quad \bm{k}_2 = \bm{f}(t_n + h, \bm{y}_n + h\bm{k}_1), \quad \bm{y}_{n+1} = \bm{y}_n + \frac{h}{2}(\bm{k}_1 + \bm{k}_2)

となる。これをホイン法（Heun's method）と呼ぶ。積分を中点則で近似すれば、中点法 :math:`\bm{y}_{n+1} = \bm{y}_n + h\bm{f}(t_n + h/2, \bm{y}_n + (h/2)\bm{k}_1)` が得られる。

これらが 2 次であることは次のように確かめられる。一般形 :math:`\bm{y}_{n+1} = \bm{y}_n + h(b_1\bm{k}_1 + b_2\bm{k}_2)`、:math:`\bm{k}_2 = \bm{f}(t_n + c_2h, \bm{y}_n + a_{21}h\bm{k}_1)` を :math:`h` についてテイラー展開し、厳密解の展開 :math:`\bm{y} + h\bm{f} + (h^2/2)(\bm{f}_t + \bm{f}_{\bm{y}}\bm{f}) + O(h^3)` と比べると、:math:`h^2` の項まで一致する条件は

.. math::
   :label: eq-ch12-rk2-conditions

   b_1 + b_2 = 1, \qquad b_2 c_2 = \frac{1}{2}, \qquad b_2 a_{21} = \frac{1}{2}

である。ホイン法（:math:`b_1 = b_2 = 1/2`、:math:`c_2 = a_{21} = 1`）と中点法（:math:`b_1 = 0`、:math:`b_2 = 1`、:math:`c_2 = a_{21} = 1/2`）はどちらもこれを満たすので、局所誤差が :math:`O(h^3)`、大域誤差が :math:`O(h^2)` になる。

一般のルンゲ・クッタ法とブッチャー表
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

この考え方を一般化したものがルンゲ・クッタ法（Runge–Kutta method）である。:math:`s` 段の陽的ルンゲ・クッタ法は

.. math::
   :label: eq-ch12-rk-general

   \bm{k}_i = \bm{f}\Bigl(t_n + c_i h,\ \bm{y}_n + h\sum_{j=1}^{i-1} a_{ij}\bm{k}_j\Bigr) \quad (i = 1, \dots, s), \qquad \bm{y}_{n+1} = \bm{y}_n + h\sum_{i=1}^{s} b_i\bm{k}_i

と書ける。係数 :math:`a_{ij}`、:math:`b_i`、:math:`c_i` を次の形に並べたものを\ **ブッチャー表**\ （Butcher tableau）と呼ぶ。陽解法では :math:`a_{ij}` は対角を含めて上側が 0（狭義下三角）であり、:math:`\bm{k}_i` を順に計算できる。

.. math::

   \begin{array}{c|c} \bm{c} & A \\ \hline & \bm{b}^{\mathsf{T}} \end{array}
   \qquad
   \text{Heun: }
   \begin{array}{c|cc} 0 & & \\ 1 & 1 & \\ \hline & 1/2 & 1/2 \end{array}
   \qquad
   \text{RK4: }
   \begin{array}{c|cccc} 0 & & & & \\ 1/2 & 1/2 & & & \\ 1/2 & 0 & 1/2 & & \\ 1 & 0 & 0 & 1 & \\ \hline & 1/6 & 1/3 & 1/3 & 1/6 \end{array}

右の表は最もよく使われる\ **古典的な 4 次のルンゲ・クッタ法**\ （RK4）であり、式で書くと次のようになる。

.. math::
   :label: eq-ch12-rk4

   \begin{aligned}
   \bm{k}_1 &= \bm{f}(t_n, \bm{y}_n), & \bm{k}_2 &= \bm{f}\bigl(t_n + \tfrac{h}{2}, \bm{y}_n + \tfrac{h}{2}\bm{k}_1\bigr), \\
   \bm{k}_3 &= \bm{f}\bigl(t_n + \tfrac{h}{2}, \bm{y}_n + \tfrac{h}{2}\bm{k}_2\bigr), & \bm{k}_4 &= \bm{f}(t_n + h, \bm{y}_n + h\bm{k}_3), \\
   \bm{y}_{n+1} &= \bm{y}_n + \tfrac{h}{6}(\bm{k}_1 + 2\bm{k}_2 + 2\bm{k}_3 + \bm{k}_4)
   \end{aligned}

:math:`f` が :math:`t` だけの関数なら、RK4 は区間の積分にシンプソン則（:ref:`11 章 <ch11>`）を使うことに当たる。:math:`p` 次の条件（次数条件）の数は :math:`p` とともに急に増え、4 次までは段数 :math:`s = p` で達成できるが、5 次には 6 段、6 次には 7 段が必要になる。RK4 が「評価回数あたりの精度」の点で好まれるのはこのためである。

ブッチャー表を与えれば、どのルンゲ・クッタ法も同じ関数で計算できる。次の ``rk_step`` は式 :eq:`eq-ch12-rk-general` をそのまま実装したものである。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_runge_kutta.py
   :language: python
   :pyobject: rk_step
   :linenos:
   :caption: ode_runge_kutta.py（ブッチャー表による 1 ステップ）

:download:`ode_runge_kutta.py をダウンロード <../examples/ch12_ode_ivp/ode_runge_kutta.py>`

ブッチャー表は ``ButcherTableau`` というデータクラスにまとめてある（例えば RK4 は ``A``・``b``・``c`` に上の表の値を入れる）。減衰振動を :math:`t = 10` まで解き、刻み幅を半分にしたときの誤差の比の対数 :math:`\log_2(e_{2h}/e_h)` を観測された次数として表示した結果は次のとおりである。

.. literalinclude:: _generated/outputs/ode_runge_kutta.txt
   :language: text

いずれも理論どおりの次数が観測される。オイラー法は刻み幅が大きいと誤差が大きすぎて、次数が漸近値（1）に近づくまでに時間がかかる。ホイン法と中点法の結果が完全に一致しているのは偶然ではない。右辺が定数係数の線形関数 :math:`\bm{f} = A\bm{y}` なら、どちらも :math:`\bm{y}_{n+1} = (I + hA + h^2A^2/2)\bm{y}_n` になるからである（次数条件 :eq:`eq-ch12-rk2-conditions` を満たす 2 段の手法はすべてこうなる）。非線形の問題では両者の結果は異なる。

:numref:`fig-ch12-order` の左は刻み幅に対する誤差、右は右辺 :math:`f` の評価回数（計算量の目安）に対する誤差である。右の図では、同じ計算量なら RK4 の誤差が桁違いに小さいことが分かる。後述の線形多段法の結果もここに含めている。

.. figure:: _generated/images/fig_ch12_order.svg
   :name: fig-ch12-order
   :width: 100%

   各手法の大域誤差（減衰振動、:math:`t = 10`）。左: 刻み幅に対する誤差、右: :math:`f` の評価回数に対する誤差

.. _ch12-adaptive:

誤差推定と刻み幅の自動制御
--------------------------

埋め込み型ルンゲ・クッタ法
^^^^^^^^^^^^^^^^^^^^^^^^^^

実際の問題では、解が急に変わる区間と穏やかな区間が混在することが多い。全区間で同じ刻み幅を使うと、急な区間に合わせて刻み幅を小さくしなければならず、穏やかな区間で無駄な計算をすることになる。そこで、各ステップの局所誤差を推定し、それが許容誤差に収まるように刻み幅を自動で変える。

局所誤差を推定する代表的な方法が\ **埋め込み型ルンゲ・クッタ法**\ （embedded Runge–Kutta method）である。同じ段 :math:`\bm{k}_i` を使い、重みだけが異なる 2 つの公式 :math:`\bm{y}_{n+1} = \bm{y}_n + h\sum b_i\bm{k}_i`\ （:math:`p` 次）と :math:`\hat{\bm{y}}_{n+1} = \bm{y}_n + h\sum \hat{b}_i\bm{k}_i`\ （:math:`p - 1` 次）を同時に計算する。両者の差

.. math::
   :label: eq-ch12-embedded-error

   \bm{E}_{n+1} = \bm{y}_{n+1} - \hat{\bm{y}}_{n+1} = h\sum_{i=1}^{s}(b_i - \hat{b}_i)\bm{k}_i

は、低い方の公式の局所誤差 :math:`O(h^p)` の良い推定値になる。追加の :math:`f` の評価はほとんど要らない。本書では 3 次と 2 次の組であるボガツキ・シャンピーヌ法（Bogacki–Shampine method、BS3(2) 法）を実装する。ブッチャー表は次のとおりで、最後の行が 3 次の重み :math:`\bm{b}`、その下が 2 次の重み :math:`\hat{\bm{b}}` である。

.. math::

   \begin{array}{c|cccc}
   0 & & & & \\
   1/2 & 1/2 & & & \\
   3/4 & 0 & 3/4 & & \\
   1 & 2/9 & 1/3 & 4/9 & \\ \hline
   & 2/9 & 1/3 & 4/9 & 0 \\
   & 7/24 & 1/4 & 1/3 & 1/8
   \end{array}

4 段目は :math:`\bm{k}_4 = \bm{f}(t_{n+1}, \bm{y}_{n+1})` であり、ステップを受理すれば次のステップの :math:`\bm{k}_1` としてそのまま使える。この工夫を FSAL（first same as last）と呼び、1 ステップあたりの実質の評価回数は 3 回になる。

刻み幅の制御
^^^^^^^^^^^^

誤差の大きさは、成分ごとに許容幅 :math:`\mathrm{sc}_i = \mathrm{atol} + \mathrm{rtol}\cdot\max(|y_{n,i}|, |y_{n+1,i}|)` で割って正規化し、

.. math::
   :label: eq-ch12-err-norm

   \mathrm{err} = \sqrt{\frac{1}{m}\sum_{i=1}^{m}\left(\frac{E_{n+1,i}}{\mathrm{sc}_i}\right)^2}

とする。:math:`\mathrm{rtol}` は相対許容誤差、:math:`\mathrm{atol}` は絶対許容誤差であり、解が 0 に近い成分では :math:`\mathrm{atol}` が効く。:math:`\mathrm{err} \le 1` ならステップを受理し、そうでなければ棄却して刻み幅を小さくしてやり直す。どちらの場合も、次に試す刻み幅は誤差の推定値が :math:`O(h^{q+1})`\ （:math:`q` は低い方の次数、BS3(2) 法では :math:`q = 2`）であることから

.. math::
   :label: eq-ch12-step-control

   h_{\mathrm{new}} = h \cdot \min\Bigl(f_{\max},\ \max\bigl(f_{\min},\ 0.9\,\mathrm{err}^{-1/(q+1)}\bigr)\Bigr)

で決める。:math:`\mathrm{err}^{-1/(q+1)}` は「次のステップで誤差がちょうど許容値になる刻み幅」の倍率であり、0.9 は棄却を減らすための安全係数、:math:`f_{\min} = 0.2` と :math:`f_{\max} = 5` は刻み幅の急変を防ぐ制限である。解は精度の高い 3 次の :math:`\bm{y}_{n+1}` で進める。誤差を推定したのは 2 次の方なので、実際の誤差は推定値より小さいことが期待できる。これを局所補外と呼ぶ。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_adaptive_rk.py
   :language: python
   :pyobject: bs23
   :linenos:
   :caption: ode_adaptive_rk.py（BS3(2) 法による刻み幅の自動制御）

:download:`ode_adaptive_rk.py をダウンロード <../examples/ch12_ode_ivp/ode_adaptive_rk.py>`

試験問題として、:math:`t = 5` 付近に幅 0.1 程度の鋭いパルス入力がある 1 次遅れ系 :math:`y' = -0.5y + 10\exp(-((t-5)/0.1)^2)` を解く（厳密解は誤差関数で表せる）。:numref:`fig-ch12-adaptive` のように、刻み幅はパルスの付近で数十分の 1 まで自動的に小さくなり、それ以外では大きく保たれる。

.. figure:: _generated/images/fig_ch12_adaptive.svg
   :name: fig-ch12-adaptive
   :width: 80%

   刻み幅の自動制御。上: 受理したステップの点、下: 刻み幅の推移（:math:`\mathrm{rtol} = 10^{-4}`、:math:`\mathrm{atol} = 10^{-7}`）

許容誤差を変えたときの結果は次のとおりである（:math:`\mathrm{atol} = 10^{-3}\,\mathrm{rtol}`）。

.. literalinclude:: _generated/outputs/ode_adaptive_rk.txt
   :language: text

最大誤差はおおむね ``rtol`` に比例しており、許容誤差で精度を指定できていることが分かる。ステップ数は ``rtol`` を 1/10 にするごとに約 2.1 倍になる。これは 3 次の手法で局所誤差 :math:`O(h^3)` を 1/10 にするには刻み幅を :math:`10^{-1/3} \approx 0.46` 倍にすればよいことと合っている。ただし、許容誤差が制御するのは\ **各ステップの局所誤差**\ であって、大域誤差が許容誤差以下になる保証はない。大域誤差は問題の性質（式 :eq:`eq-ch12-global-bound` の増幅因子）によって許容誤差より大きくも小さくもなりうるので、重要な計算では許容誤差を変えて結果が変わらないことを確かめる。

SciPy の ``solve_ivp`` の既定の手法 ``RK45`` は、5 次と 4 次の組であるドルマン・プリンス法（Dormand–Prince method、DOPRI5）である。``RK23`` は本節の BS3(2) 法、``DOP853`` は 8 次の手法であり、考え方は本節と同じである。

.. _ch12-multistep:

線形多段法
----------

アダムス・バッシュフォース法
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

ルンゲ・クッタ法は 1 ステップの中で何回も :math:`f` を評価し、ステップが終わるとそれらを捨ててしまう。過去のステップで計算した :math:`f` の値を再利用すれば、1 ステップあたり 1 回の評価で高い次数が得られる。このように過去の複数の値を使う手法を\ **線形多段法**\ と呼ぶ。

:math:`\bm{f}_n = \bm{f}(t_n, \bm{y}_n)` と書く。厳密な関係 :math:`\bm{y}(t_{n+1}) = \bm{y}(t_n) + \int_{t_n}^{t_{n+1}}\bm{f}\,dt` の被積分関数を、過去の :math:`k` 点 :math:`(t_n, \bm{f}_n), \dots, (t_{n-k+1}, \bm{f}_{n-k+1})` を通る補間多項式（:ref:`8 章 <ch08>`）で置き換えて積分すると、:math:`k` 段のアダムス・バッシュフォース法（Adams–Bashforth method、AB 法）が得られる。例えば :math:`k = 2` では、:math:`\bm{f}_{n-1}` と :math:`\bm{f}_n` を結ぶ 1 次式 :math:`\bm{p}(t) = \bm{f}_n + (t - t_n)(\bm{f}_n - \bm{f}_{n-1})/h` を :math:`[t_n, t_{n+1}]` で積分して

.. math::
   :label: eq-ch12-ab2

   \bm{y}_{n+1} = \bm{y}_n + \frac{h}{2}\bigl(3\bm{f}_n - \bm{f}_{n-1}\bigr)

となる（AB2）。同様に 3 段では :math:`\bm{y}_{n+1} = \bm{y}_n + \frac{h}{12}(23\bm{f}_n - 16\bm{f}_{n-1} + 5\bm{f}_{n-2})`\ （AB3）である。補間誤差が :math:`O(h^k)` なので局所誤差は :math:`O(h^{k+1})`、:math:`k` 段の AB 法は :math:`k` 次になる。AB2 の局所打ち切り誤差の係数は確認問題で導く。

アダムス・ムルトン法と予測子・修正子法
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

補間に未来の点 :math:`(t_{n+1}, \bm{f}_{n+1})` も含めると、アダムス・ムルトン法（Adams–Moulton method、AM 法）になる。:math:`\bm{f}_{n+1}, \bm{f}_n` の 2 点を使えば台形則 :math:`\bm{y}_{n+1} = \bm{y}_n + \frac{h}{2}(\bm{f}_{n+1} + \bm{f}_n)`\ （2 次）、3 点を使えば

.. math::
   :label: eq-ch12-am3

   \bm{y}_{n+1} = \bm{y}_n + \frac{h}{12}\bigl(5\bm{f}_{n+1} + 8\bm{f}_n - \bm{f}_{n-1}\bigr)

（3 次、AM3）である。右辺に未知の :math:`\bm{y}_{n+1}` が現れるので、これは陰解法である。同じ次数なら AM 法の誤差定数は AB 法より小さく（3 次では AB3 の :math:`3/8` に対して AM3 は :math:`1/24`）、安定性も良い。

陰的な式を解く代わりに、AB 法で :math:`\bm{y}_{n+1}` を予測し（Predict）、その値で :math:`\bm{f}` を評価し（Evaluate）、AM 法の右辺に代入して修正し（Correct）、もう一度評価する（Evaluate）方法を\ **予測子・修正子法**\ （PECE 法）と呼ぶ。1 ステップの評価は 2 回で、陽解法として計算できる。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_multistep.py
   :language: python
   :pyobject: abm3_pece
   :linenos:
   :caption: ode_multistep.py（AB3 と AM3 の PECE 法）

:download:`ode_multistep.py をダウンロード <../examples/ch12_ode_ivp/ode_multistep.py>`

出発値
^^^^^^

:math:`k` 段法は過去の :math:`k` 個の値を必要とするので、最初の :math:`k - 1` ステップは別の方法で計算しなければならない。これを出発値と呼び、通常は同じ次数以上の 1 段法（ルンゲ・クッタ法）で作る。出発値の精度が低いと、その誤差が最後まで残る。次の実行結果では、AB3 の出発値を RK4 で作った場合と、1 次のオイラー法で作った場合を比べている。

.. literalinclude:: _generated/outputs/ode_multistep.txt
   :language: text

RK4 で出発させた AB2・AB3 は理論どおり 2 次・3 次になる。一方、オイラー法で出発させた AB3 は 2 次に落ちる。オイラー法の局所誤差 :math:`O(h^2)` の 2 ステップ分は、後のステップで減らずにそのまま大域誤差に残るからである。PECE 法は AB3 と同じ 3 次だが、誤差は約 1/9 であり、:math:`f` の評価回数が 2 倍になることを考えても有利である（:numref:`fig-ch12-order` の右）。

線形多段法は 1 ステップの計算量が小さいが、刻み幅を変えると係数を作り直す必要があり、ルンゲ・クッタ法ほど刻み幅の制御が簡単ではない。また、多段法には差分方程式としての\ **零安定性**\ の条件がある。試験的に :math:`\bm{f} = \bm{0}` としたとき、漸化式の特性多項式 :math:`\rho(\zeta)` の根がすべて :math:`|\zeta| \le 1` で、:math:`|\zeta| = 1` の根が単根であることが必要であり（根の条件）、これを満たさない多段法は :math:`h \to 0` でも収束しない。アダムス法は :math:`\rho(\zeta) = \zeta^k - \zeta^{k-1}` なので常にこの条件を満たす。実用のソルバー（``LSODA`` など）は、刻み幅と次数の両方を自動で変える多段法を実装している。

.. _ch12-stability:

安定性
------

試験方程式と安定領域
^^^^^^^^^^^^^^^^^^^^

ここまでの誤差の議論は「:math:`h \to 0` の極限での振る舞い」であった。実際には有限の :math:`h` で計算するので、:math:`h` がある値より大きいと誤差が爆発的に増える現象が問題になる。これを調べるために、**試験方程式**

.. math::
   :label: eq-ch12-test-equation

   y' = \lambda y, \qquad \lambda \in \mathbb{C}, \quad \mathrm{Re}\,\lambda < 0

を考える。厳密解 :math:`y = e^{\lambda t}y_0` は :math:`t \to \infty` で 0 に減衰する。数値解も減衰してほしい。オイラー法を適用すると :math:`y_{n+1} = (1 + h\lambda)y_n` なので、:math:`z = h\lambda` とおいて

.. math::
   :label: eq-ch12-stability-function

   y_{n+1} = R(z)\,y_n, \qquad R(z) = 1 + z

となる。:math:`R(z)` を\ **安定性関数**\ と呼び、:math:`|R(z)| \le 1` となる複素数 :math:`z` の集合を\ **安定領域**\ と呼ぶ。オイラー法の安定領域は中心 :math:`-1`、半径 1 の円板であり、:math:`\lambda` が負の実数なら :math:`h \le 2/|\lambda|` が安定の条件になる。この条件を破ると、精度とは無関係に、数値解が :math:`|R(z)|^n` で増大する。

試験方程式は単純すぎるように見えるが、線形の連立方程式 :math:`\bm{y}' = A\bm{y}` は、:math:`A` が対角化できれば固有ベクトルの座標で :math:`m` 本の独立な試験方程式 :math:`w_i' = \lambda_i w_i` に分解できる（:ref:`7 章 <ch07>`）。したがって、**すべての固有値について** :math:`h\lambda_i` が安定領域に入ることが安定の条件になる。非線形の方程式でも、解の近くで線形化したヤコビ行列 :math:`\partial\bm{f}/\partial\bm{y}` の固有値が同じ役割を果たす。

ルンゲ・クッタ法と多段法の安定領域
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

陽的ルンゲ・クッタ法を試験方程式に適用すると、各段は :math:`k_i = \lambda(y_n + h\sum_j a_{ij}k_j)` となり、まとめると

.. math::
   :label: eq-ch12-rk-stability

   R(z) = 1 + z\,\bm{b}^{\mathsf{T}}(I - zA)^{-1}\bm{1} = 1 + \sum_{j=1}^{s} z^j\,\bm{b}^{\mathsf{T}}A^{j-1}\bm{1}

を得る（:math:`A` は狭義下三角なので :math:`A^s = O` であり、ノイマン級数が有限で切れる）。:math:`p` 次の手法は :math:`R(z)` が :math:`e^z` と :math:`z^p` の項まで一致するので、:math:`s = p \le 4` の手法では :math:`R(z)` は :math:`e^z` のテイラー多項式そのものになる。ホイン法は :math:`R(z) = 1 + z + z^2/2`、RK4 は :math:`R(z) = 1 + z + z^2/2 + z^3/6 + z^4/24` である。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_stability.py
   :language: python
   :pyobject: rk_stability_coeffs
   :linenos:
   :caption: ode_stability.py（ブッチャー表から安定性関数の係数を求める）

:download:`ode_stability.py をダウンロード <../examples/ch12_ode_ivp/ode_stability.py>`

線形多段法の場合は、試験方程式に適用すると定数係数の線形漸化式になる。例えば AB2 では :math:`y_{n+1} = y_n + \frac{z}{2}(3y_n - y_{n-1})` であり、:math:`y_n = \zeta^n` とおくと特性方程式 :math:`\zeta^2 - (1 + \frac{3}{2}z)\zeta + \frac{z}{2} = 0` を得る。この方程式の根がすべて :math:`|\zeta| \le 1` となる :math:`z` が安定領域である。サンプルでは、特性多項式のコンパニオン行列の固有値として根を求めている（:ref:`4 章 <ch04>`\ の多項式の根の求め方と同じ）。

各手法の安定領域を\ :numref:`fig-ch12-stability` の左に示す。境界は :math:`|R(z)| = 1`\ （多段法では根の絶対値の最大値が 1）の等高線である。実軸と虚軸の上での安定な区間を数値的に求めた結果は次のとおりである。

.. literalinclude:: _generated/outputs/ode_stability.txt
   :language: text

.. figure:: _generated/images/fig_ch12_stability.svg
   :name: fig-ch12-stability
   :width: 100%

   安定領域（:math:`z = h\lambda`）。左: 陽解法（境界の内側が安定）、右: 陰解法

いくつか重要な点を読み取ろう。第 1 に、陽解法の安定領域はすべて有界である。陽的ルンゲ・クッタ法の :math:`R(z)` は多項式なので :math:`|z| \to \infty` で必ず無限大になり、:math:`|\lambda|` が大きい問題では刻み幅を :math:`|\lambda|` に反比例して小さくしなければならない。第 2 に、次数が高い手法ほど安定領域が広いとは限らない。RK4 の負の実軸上の区間は :math:`[-2.785, 0]` で、1 回の評価あたりに直せばオイラー法より狭い。AB2 は :math:`[-1, 0]`、AB3 は :math:`[-0.545, 0]` と、段数が増えるほど狭くなる。第 3 に、虚軸の扱いが手法によって大きく異なる。オイラー法・ホイン法・AB2 は虚軸上の原点以外で不安定であり、減衰の無い振動（:math:`\lambda` が純虚数）を解くと振幅がわずかずつ増える。RK4 は :math:`|\mathrm{Im}\,z| \le 2\sqrt{2} \approx 2.83` の範囲で安定であり、振動の問題や、:ref:`14 章 <ch14>`\ で扱う波動・移流の方程式を線の方法で解く場合に適している。

陰解法と A 安定
^^^^^^^^^^^^^^^

後退オイラー法（backward Euler method）

.. math::
   :label: eq-ch12-backward-euler

   \bm{y}_{n+1} = \bm{y}_n + h\,\bm{f}(t_{n+1}, \bm{y}_{n+1})

は、終点の傾きを使う 1 次の陰解法である。試験方程式では :math:`y_{n+1} = y_n + zy_{n+1}` から :math:`R(z) = 1/(1 - z)` となる。台形則 :math:`\bm{y}_{n+1} = \bm{y}_n + \frac{h}{2}(\bm{f}_n + \bm{f}_{n+1})`\ （2 次）では :math:`R(z) = (1 + z/2)/(1 - z/2)` である。:numref:`fig-ch12-stability` の右のとおり、後退オイラー法の安定領域は中心 1、半径 1 の円の外側全体、台形則の安定領域はちょうど左半平面 :math:`\mathrm{Re}\,z \le 0` である。

安定領域が左半平面全体を含む手法を **A 安定**\ （A-stable）と呼ぶ。A 安定な手法は、:math:`\mathrm{Re}\,\lambda < 0` であればどんな刻み幅でも数値解が減衰する。上で述べたとおり陽解法は A 安定になりえない。また、線形多段法では A 安定なものの次数は 2 以下であることが知られている（ダールキストの第 2 障壁）。

A 安定の中でも、:math:`z \to -\infty` で :math:`R(z) \to 0` となる性質を **L 安定**\ と呼ぶ。後退オイラー法は L 安定だが、台形則は :math:`R(z) \to -1` なので L 安定ではない。台形則では、非常に速く減衰すべき成分が符号を反転しながらほとんど減衰せずに残る。この違いは確認問題で実験する。

.. _ch12-stiff:

硬い問題と陰解法
----------------

硬い問題とは
^^^^^^^^^^^^

解の中に時間スケールが大きく異なる成分が含まれ、速い成分はすぐに減衰して見えなくなるのに、陽解法では速い成分の安定条件のために極端に小さな刻み幅を強いられる問題を\ **硬い問題**\ （stiff problem）と呼ぶ。次の例を考える。

.. math::
   :label: eq-ch12-stiff-example

   y' = -1000\,(y - \cos t) - \sin t, \qquad y(0) = 0

厳密解は :math:`y(t) = \cos t - e^{-1000t}` であり、:math:`e^{-1000t}` の成分は :math:`t = 0.01` 程度で消え、その後は穏やかな :math:`\cos t` だけが残る。精度の点では、:math:`\cos t` を表すのに刻み幅 0.1 程度で十分なはずである。しかし :math:`\lambda = -1000` なので、前進オイラー法の安定条件は :math:`h \le 2/1000 = 0.002` である。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_stiff.py
   :language: python
   :pyobject: f_stiff
   :linenos:
   :caption: ode_stiff.py（硬い試験問題の右辺）

:download:`ode_stiff.py をダウンロード <../examples/ch12_ode_ivp/ode_stiff.py>`

:numref:`fig-ch12-stiff` の左は初期の速い変化の部分である。前進オイラー法は安定条件をぎりぎり満たす :math:`h = 0.001875`\ （:math:`z = -1.875`、:math:`R(z) = -0.875`）では、符号を反転しながらゆっくり減衰する。右は誤差の時間変化で、:math:`h = 0.00205`\ （:math:`|R| = 1.05`）では :math:`\cos t` がとっくに滑らかになった後も誤差が指数関数的に増え続ける。後退オイラー法は 20 倍の刻み幅 :math:`h = 0.04` でも安定である。

.. figure:: _generated/images/fig_ch12_stiff.svg
   :name: fig-ch12-stiff
   :width: 100%

   硬い問題での前進オイラー法と後退オイラー法。左: 初期の速い変化、右: 誤差の時間変化

陰解法とニュートン法
^^^^^^^^^^^^^^^^^^^^

後退オイラー法では、各ステップで :math:`\bm{y}_{n+1}` についての（一般に非線形の）方程式

.. math::
   :label: eq-ch12-implicit-equation

   \bm{G}(\bm{Y}) = \bm{Y} - h\,\bm{f}(t_{n+1}, \bm{Y}) - \bm{y}_n = \bm{0}

を解かなければならない。これには多変数のニュートン法（:ref:`4 章 <ch04>`）を使う。:math:`\bm{G}` のヤコビ行列は :math:`I - hJ`\ （:math:`J = \partial\bm{f}/\partial\bm{y}`）なので、反復は

.. math::
   :label: eq-ch12-implicit-newton

   (I - hJ(\bm{Y}^{(k)}))\,\Delta\bm{Y} = -\bm{G}(\bm{Y}^{(k)}), \qquad \bm{Y}^{(k+1)} = \bm{Y}^{(k)} + \Delta\bm{Y}

となる。初期値には前のステップの値 :math:`\bm{y}_n` を使えば、刻み幅が適切なら数回で収束する。なお、不動点反復 :math:`\bm{Y} \leftarrow \bm{y}_n + h\bm{f}(t_{n+1}, \bm{Y})` は :math:`h\|J\| < 1` でないと収束せず、陽解法と同じ刻み幅の制限が戻ってきてしまうので、硬い問題には使えない。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_stiff.py
   :language: python
   :pyobject: newton_implicit
   :linenos:
   :caption: ode_stiff.py（陰解法の各ステップの方程式をニュートン法で解く）

この関数は「:math:`\bm{Y} - \gamma\bm{f}(t, \bm{Y}) = \bm{g}`」の形の方程式を解くように書いてあり、後退オイラー法（:math:`\gamma = h`、:math:`\bm{g} = \bm{y}_n`）と次の BDF2 で共用する。

2 次の\ **後退微分公式**\ （backward differentiation formula、BDF）は、:math:`(t_{n-1}, \bm{y}_{n-1})`、:math:`(t_n, \bm{y}_n)`、:math:`(t_{n+1}, \bm{y}_{n+1})` を通る補間多項式の :math:`t_{n+1}` での微分係数を :math:`\bm{f}_{n+1}` に等しいとおいて得られる。

.. math::
   :label: eq-ch12-bdf2

   \bm{y}_{n+1} - \frac{4}{3}\bm{y}_n + \frac{1}{3}\bm{y}_{n-1} = \frac{2}{3}h\,\bm{f}(t_{n+1}, \bm{y}_{n+1})

左辺は :ref:`10 章 <ch10>`\ の 3 点の後退差分公式そのものである。BDF は 1 次（後退オイラー法）から 6 次まであり、1・2 次は A 安定、3〜6 次は A 安定ではないが負の実軸の近くを広く含む安定領域を持つ（7 次以上は零安定でなくなる）。BDF は硬い問題の標準的な解法であり、``solve_ivp`` の ``BDF`` と ``LSODA`` の硬い問題用の部分はこれを可変次数・可変刻み幅で実装したものである。

.. literalinclude:: _generated/outputs/ode_stiff.txt
   :language: text

前進オイラー法は :math:`h = 0.002`\ （:math:`R = -1`）を境に結果が一変する。:math:`h = 0.002` ちょうどでは初期の成分が振幅 1 のまま振動し続けて誤差が 1 になり、:math:`h = 0.00222` では :math:`10^{78}` まで発散する。一方、後退オイラー法と BDF2 は :math:`h = 0.2`\ （前進オイラー法の安定限界の 100 倍）でも安定で、誤差はそれぞれ 1 次・2 次で減っている。誤差が非常に小さいのは、この問題の滑らかな成分 :math:`\cos t` に対する誤差が :math:`1/|\lambda|` 倍に抑えられるためである。

陰解法の代償は 1 ステップの計算量である。:math:`m` 元の方程式では、ニュートン法の各反復で :math:`m \times m` の連立一次方程式を解く必要があり、密行列なら :math:`O(m^3)` かかる（:ref:`5 章 <ch05>`）。実用のソルバーは、ヤコビ行列と LU 分解を複数のステップで使い回す簡易ニュートン法を使い、大規模な問題ではヤコビ行列の疎性（:ref:`6 章 <ch06>`）を利用する。それでも、硬い問題では刻み幅を何桁も大きくできる効果のほうがはるかに大きい。

硬い化学反応系
^^^^^^^^^^^^^^

硬い問題の典型例が化学反応の速度式である。反応速度定数が桁違いに異なる 3 種の物質の反応を表す Robertson の問題

.. math::
   :label: eq-ch12-robertson

   \begin{aligned}
   y_1' &= -0.04\,y_1 + 10^4\,y_2 y_3, \\
   y_2' &= 0.04\,y_1 - 10^4\,y_2 y_3 - 3 \times 10^7\,y_2^2, \\
   y_3' &= 3 \times 10^7\,y_2^2
   \end{aligned}

（:math:`\bm{y}(0) = (1, 0, 0)^{\mathsf{T}}`）を ``solve_ivp`` の陽解法 ``RK45`` と陰解法 ``Radau``・``BDF``、自動切り替えの ``LSODA`` で解いた結果は次のとおりである（計算時間は環境に依存する目安である）。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_robertson.py
   :language: python
   :pyobject: f_robertson
   :linenos:
   :caption: ode_robertson.py（Robertson の問題の右辺）

:download:`ode_robertson.py をダウンロード <../examples/ch12_ode_ivp/ode_robertson.py>`

.. literalinclude:: _generated/outputs/ode_robertson.txt
   :language: text

``RK45`` のステップ数は積分区間の長さにほぼ比例して増え、:math:`T = 100` では約 10 万ステップを要する。解は :math:`t` が大きくなるとほとんど変化しないのに刻み幅を大きくできないのは、ヤコビ行列に :math:`-4 \times 10^3` 程度の固有値が残り、安定条件で刻み幅が :math:`10^{-3}` 程度に制限されるからである（ステップ数約 10 万 :math:`\times` 刻み幅 :math:`10^{-3}` = 区間の長さ 100 とつじつまが合う）。陰解法のステップ数は 100 程度にとどまる。``RK45`` のように陽解法が許容誤差をきつくしていないのに異常に多くのステップを使うことが、問題が硬いことの実用的な目安になる。

.. _ch12-symplectic:

保存量とシンプレクティック積分
------------------------------

ハミルトン系とエネルギーの保存
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

摩擦の無い力学系は、位置 :math:`q` と運動量 :math:`p` についての\ **ハミルトン系**

.. math::
   :label: eq-ch12-hamilton

   q' = \frac{\partial H}{\partial p}, \qquad p' = -\frac{\partial H}{\partial q}, \qquad H(q, p) = \frac{p^2}{2} + V(q)

で表される（質量を 1 とした）。:math:`H` は全エネルギーであり、厳密解では :math:`dH/dt = H_q q' + H_p p' = 0` なので保存される。さらに、ハミルトン系の流れは相空間 :math:`(q, p)` の面積を保つ（**シンプレクティック**\ である）という性質を持つ。惑星の軌道や分子の運動のように非常に長い時間を計算する場合、毎ステップの誤差は小さくても、エネルギーが一方向に少しずつずれていく（ドリフトする）と、結果が定性的に誤ったものになる。

最も簡単な例として調和振動子 :math:`H = (p^2 + q^2)/2`\ （:math:`q' = p`、:math:`p' = -q`）を考える。前進オイラー法は

.. math::

   \begin{pmatrix} q_{n+1} \\ p_{n+1} \end{pmatrix} = \begin{pmatrix} 1 & h \\ -h & 1 \end{pmatrix}\begin{pmatrix} q_n \\ p_n \end{pmatrix}

であり、:math:`q_{n+1}^2 + p_{n+1}^2 = (1 + h^2)(q_n^2 + p_n^2)` となるので、エネルギーは毎ステップ :math:`1 + h^2` 倍に増える。行列式が :math:`1 + h^2 > 1` であることは、面積が広がることに対応する。

シンプレクティック・オイラー法と Verlet 法
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

運動量を先に更新し、その\ **新しい**\ 運動量で位置を更新する

.. math::
   :label: eq-ch12-symplectic-euler

   p_{n+1} = p_n - h\,V'(q_n), \qquad q_{n+1} = q_n + h\,p_{n+1}

を\ **シンプレクティック・オイラー法**\ （symplectic Euler method）と呼ぶ。調和振動子では行列が :math:`\begin{pmatrix} 1 - h^2 & h \\ -h & 1 \end{pmatrix}` となり、行列式がちょうど 1 なので面積を保つ。この手法は 1 次であり、エネルギー :math:`H` 自体は保存しないが、少しずれた量 :math:`\tilde{H} = (p^2 + q^2 - hqp)/2` を厳密に保存する。そのため、エネルギーの誤差は :math:`O(h)` の範囲で振動するだけで、時間とともに増えていかない。

2 次のシンプレクティック積分法として最もよく使われるのが\ **速度 Verlet 法**\ （velocity Verlet method）である。

.. math::
   :label: eq-ch12-verlet

   \begin{aligned}
   p_{n+1/2} &= p_n + \frac{h}{2}F(q_n), \\
   q_{n+1} &= q_n + h\,p_{n+1/2}, \\
   p_{n+1} &= p_{n+1/2} + \frac{h}{2}F(q_{n+1})
   \end{aligned}

（:math:`F = -V'` は力）。:math:`p` を消去すると :math:`q_{n+1} - 2q_n + q_{n-1} = h^2F(q_n)` となり、これは :math:`q'' = F(q)` の 2 階微分を :ref:`10 章 <ch10>`\ の中心差分で近似した式（Störmer–Verlet 法）である。新しい位置での力 :math:`F(q_{n+1})` は次のステップの最初でも使えるので、力の評価は 1 ステップに 1 回で済む。また、:math:`h` を :math:`-h` にすると逆向きに正確にたどれる（時間反転について対称）。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_symplectic.py
   :language: python
   :pyobject: velocity_verlet
   :linenos:
   :caption: ode_symplectic.py（速度 Verlet 法）

:download:`ode_symplectic.py をダウンロード <../examples/ch12_ode_ivp/ode_symplectic.py>`

長時間のエネルギー誤差
^^^^^^^^^^^^^^^^^^^^^^

調和振動子を :math:`h = 0.25` で :math:`t = 10^4`\ （4 万ステップ）まで解き、区間内でのエネルギーの相対誤差の最大値と、終端での位置の誤差を比べた。

.. literalinclude:: _generated/outputs/ode_symplectic.txt
   :language: text

.. figure:: _generated/images/fig_ch12_energy.svg
   :name: fig-ch12-energy
   :width: 80%

   調和振動子のエネルギーの相対誤差（それまでの最大値、:math:`h = 0.25`）

:numref:`fig-ch12-energy` と実行結果から次のことが分かる。前進オイラー法はエネルギーが指数関数的に増え、:math:`t = 100` で :math:`10^{10}` 倍になる。シンプレクティック・オイラー法と Verlet 法のエネルギー誤差は、最初の 1 周期で決まる値（それぞれ約 0.14 と :math:`h^2/4 = 0.0156`）から先に増えない。RK4 は短時間では桁違いに正確だが、エネルギー誤差が時間に比例して増え続ける（図の傾き 1）。RK4 の安定性関数は虚軸上で :math:`|R(ih)|^2 = 1 - h^6/72 + h^8/576 < 1` であり、毎ステップわずかにエネルギーが失われるからである。:math:`h = 0.25` では 1 ステップあたり約 :math:`3.4 \times 10^{-6}` の割合で減り、4 万ステップで約 13 % になる。

一方で、終端の位置の誤差は RK4 のほうが小さい。Verlet 法は振動の周期がわずかにずれる（位相誤差が時間に比例して増える）ため、:math:`t = 1000` では位置の誤差が振幅と同程度になっている。シンプレクティック積分法の利点は「あらゆる意味で正確」なことではなく、**エネルギーのような保存量に系統的なずれが生じず、軌道の定性的な性質が長時間保たれる**\ ことである。分子動力学や天体力学の長時間の計算で Verlet 法やその高次版が使われるのはこのためである。なお、ここでは同じ刻み幅で比べたが、1 ステップの力の評価回数は RK4 が 4 回、Verlet 法が 1 回なので、同じ計算量なら Verlet 法は刻み幅を 1/4 にでき、エネルギー誤差は 1/16 になる。

非線形の振り子やケプラー問題（惑星の軌道）への応用は、:ref:`16 章 <ch16>`\ の総合演習で詳しく扱う。

.. _ch12-solve-ivp:

SciPy による求解
----------------

基本的な使い方と手法
^^^^^^^^^^^^^^^^^^^^

実務では ``scipy.integrate.solve_ivp`` を使う。基本的な呼び出しは次のとおりである。

.. code-block:: python
   :linenos:

   from scipy.integrate import solve_ivp

   sol = solve_ivp(f, (t0, t_end), y0, method="RK45", rtol=1e-6, atol=1e-9)
   sol.t      # 受理したステップの時刻（1 次元配列）
   sol.y      # 解（形状は (成分の数, 時刻の数)。本章の自作関数とは転置の関係）
   sol.nfev   # 右辺 f の評価回数

右辺 ``f(t, y)`` は本章のサンプルと同じ約束で書く。主な手法を\ :numref:`tab-ch12-solve-ivp` にまとめる。

.. list-table:: solve_ivp の主な手法
   :name: tab-ch12-solve-ivp
   :header-rows: 1
   :widths: 15 45 40

   * - 手法
     - 中身
     - 向いている問題
   * - ``RK45``
     - 陽的ルンゲ・クッタ法（ドルマン・プリンス 5(4) 法）。既定の手法
     - 硬くない問題の標準
   * - ``RK23``
     - 陽的ルンゲ・クッタ法（ボガツキ・シャンピーヌ 3(2) 法）
     - 許容誤差が緩い場合、右辺が滑らかでない場合
   * - ``DOP853``
     - 8 次の陽的ルンゲ・クッタ法
     - 硬くない問題で高い精度が必要な場合
   * - ``Radau``
     - 5 次の陰的ルンゲ・クッタ法（ラダウ IIA 法）。A 安定かつ L 安定
     - 硬い問題で精度が必要な場合
   * - ``BDF``
     - 1〜5 次の後退微分公式（次数と刻み幅を自動で変える）
     - 硬い問題、特に大規模な問題
   * - ``LSODA``
     - アダムス法と BDF を、硬さを判定して自動で切り替える（ODEPACK）
     - 硬いかどうか分からない問題

``Radau``・``BDF``・``LSODA`` はヤコビ行列を必要とする。引数 ``jac`` に関数を渡さなければ差分で近似されるが、大きな問題では解析的なヤコビ行列を与えるか、疎性のパターンを ``jac_sparsity`` で与えると大幅に速くなる。

許容誤差の選び方
^^^^^^^^^^^^^^^^

``rtol`` と ``atol`` は式 :eq:`eq-ch12-err-norm` の相対・絶対許容誤差である。**既定値は rtol = 1e-3、atol = 1e-6 と緩い**\ ので、多くの場合は明示的に指定する。``rtol`` は求めたい有効桁数（``1e-6`` なら 6 桁程度）から決め、``atol`` は各成分の「0 とみなしてよい大きさ」から決める。成分の大きさが桁違いに異なる場合（Robertson の問題の :math:`y_2` は :math:`10^{-5}` 程度）は、``atol`` を成分ごとの配列で与えるか十分小さくする。減衰振動を各手法と許容誤差で解いた結果は次のとおりである。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_solve_ivp_methods.py
   :language: python
   :pyobject: compare_methods
   :linenos:
   :caption: ode_solve_ivp_methods.py（手法と許容誤差の比較）

:download:`ode_solve_ivp_methods.py をダウンロード <../examples/ch12_ode_ivp/ode_solve_ivp_methods.py>`

.. literalinclude:: _generated/outputs/ode_solve_ivp_methods.txt
   :language: text

硬くない問題では、許容誤差をきつくするほど高次の ``DOP853`` が有利になる。``RK23`` は許容誤差が ``1e-9`` では評価回数が ``DOP853`` の約 40 倍になる。陰解法の ``Radau``・``BDF`` も解けるが、各ステップでヤコビ行列と LU 分解を扱うので、評価回数以上に計算が重い。手法の選び方の原則は、まず ``RK45`` を試し、ステップ数が異常に多い（硬い）ようなら ``Radau`` か ``BDF`` に、高い精度が必要なら ``DOP853`` に替えることである。

密出力
^^^^^^

``solve_ivp`` は刻み幅を自動で選ぶので、``sol.t`` は等間隔にならない。グラフを描くなどの目的で任意の時刻の値が必要なら、``dense_output=True`` を指定する。``sol.sol(t)`` が各ステップ内の補間式（ステップの段の値から作る、手法の次数に見合った精度の多項式）で値を返す。上の実行結果の最後の行のとおり、密出力の誤差はステップ点での誤差と同程度に保たれる。``t_eval`` に時刻の配列を渡す方法もあるが、これは内部で密出力を評価して出力を間引いているだけで、刻み幅の選び方は変わらない。

イベント検出
^^^^^^^^^^^^

「ボールが地面に着いた時刻」「振り子が最下点を通過した時刻」のように、解がある条件を満たす時刻を知りたいことがある。``solve_ivp`` は、時刻と状態の関数 :math:`g(t, \bm{y})` を ``events`` に渡すと、ステップごとに :math:`g` の符号の変化を調べ、変化があれば密出力の上で :math:`g = 0` となる時刻を根の探索（:ref:`4 章 <ch04>`）で精密に求める。関数の属性 ``terminal = True`` にすると、そのイベントで積分を止める。``direction`` は符号が変わる向き（``-1`` なら正から負）を指定する。

次の例は、速度の 2 乗に比例する空気抵抗を受けるボールの運動 :math:`\bm{v}' = -g\bm{e}_z - k|\bm{v}|\bm{v}` を解き、最高点（:math:`v_z = 0`）と着地（:math:`z = 0`）の時刻を求めるものである。

.. literalinclude:: ../examples/ch12_ode_ivp/ode_events.py
   :language: python
   :linenos:
   :caption: ode_events.py（イベント検出）

:download:`ode_events.py をダウンロード <../examples/ch12_ode_ivp/ode_events.py>`

.. literalinclude:: _generated/outputs/ode_events.txt
   :language: text

.. figure:: _generated/images/fig_ch12_events.svg
   :name: fig-ch12-events
   :width: 85%

   空気抵抗のあるボールの軌道と、イベント検出で求めた最高点（三角）と着地点（丸）

空気抵抗があると飛距離は 45 度ではなく 40 度付近で最大になり、空気抵抗が無い場合の半分以下になる。イベントの時刻は刻み幅の点に限られず、ステップの内部で精密に求まるので、着地点を正しく得るために刻み幅を細かくする必要はない。跳ね返りのように状態が不連続に変わる現象は、イベントで積分を止め、状態を書き換えてから積分を再開すれば扱える（確認問題）。

まとめ
------

- 初期値問題の数値解法は、高階の方程式を 1 階の連立方程式に直してから適用する。局所打ち切り誤差が :math:`O(h^{p+1})` の手法は、大域誤差が :math:`O(h^p)` の :math:`p` 次の手法になる。次数は両対数グラフで確かめる。
- ルンゲ・クッタ法は 1 ステップ内で複数回 :math:`f` を評価して次数を上げる。係数はブッチャー表で表され、RK4 が標準的である。埋め込み型の公式で局所誤差を推定し、許容誤差に合わせて刻み幅を自動制御できる。ただし制御されるのは局所誤差である。
- 線形多段法は過去の :math:`f` の値を再利用し、1 ステップの評価回数が少ない。出発値の精度と零安定性に注意する。
- 有限の刻み幅での振る舞いは、試験方程式 :math:`y' = \lambda y` の安定性関数 :math:`R(z)` と安定領域で調べる。陽解法の安定領域は有界であり、:math:`|\lambda|` の大きい成分があると刻み幅が安定条件で制限される。
- 時間スケールの大きく異なる成分を含む硬い問題には、A 安定な陰解法（後退オイラー法、BDF、Radau）を使い、各ステップの非線形方程式はニュートン法で解く。
- ハミルトン系の長時間の計算では、エネルギーが系統的にずれないシンプレクティック積分法（Verlet 法）が有利である。
- 実務では ``solve_ivp`` を使い、手法（硬いかどうか）と ``rtol``・``atol`` を明示的に選ぶ。密出力とイベント検出で任意の時刻の値や条件を満たす時刻が得られる。

確認問題
--------

.. _ex-ch12-1:

**問 12.1**\ （計算・導出）ホイン法 :eq:`eq-ch12-heun` を試験方程式 :math:`y' = \lambda y` に適用して安定性関数 :math:`R(z) = 1 + z + z^2/2` を導け。また、:math:`z` が負の実数のときの安定な区間と、:math:`z = iy`\ （:math:`y` は実数）のときの :math:`|R(z)|` を求め、ホイン法で減衰の無い振動を解くと振幅がどうなるかを述べよ。:ref:`→ 解答 <ans-ch12-1>`

.. _ex-ch12-2:

**問 12.2**\ （計算・導出）AB2 :eq:`eq-ch12-ab2` の局所打ち切り誤差が :math:`\frac{5}{12}h^3y'''(t_n) + O(h^4)` であることを、テイラー展開を使って示せ。:ref:`→ 解答 <ans-ch12-2>`

.. _ex-ch12-3:

**問 12.3**\ （実装）硬い試験問題 :eq:`eq-ch12-stiff-example` を刻み幅 :math:`h = 0.1` の後退オイラー法と台形則で解き、:math:`t = 0.1, 0.2, \dots` での誤差を比べよ。台形則は 2 次の A 安定な手法なのに、なぜこの問題で誤差が大きいのかを安定性関数を使って説明せよ。:ref:`→ 解答 <ans-ch12-3>`

.. _ex-ch12-4:

**問 12.4**\ （考察）次の (a)〜(c) の問題を ``solve_ivp`` で解くとき、どの手法を選ぶか。理由とともに答えよ。(a) 太陽系の惑星の軌道を 1 年分、相対誤差 :math:`10^{-10}` で求めたい。(b) 燃焼の化学反応を表す 50 元の方程式で、反応速度定数が :math:`10^{-2}` から :math:`10^{8}` まで分布している。(c) ``RK45`` で解いたところ、解はほとんど一定なのにステップ数が数十万になった。:ref:`→ 解答 <ans-ch12-4>`

.. _ex-ch12-5:

**問 12.5**\ （実装）初速 10 m/s で真上に投げたボールが、地面で反発係数 0.8 で跳ね返る（衝突のたびに速度が :math:`-0.8` 倍になる）。空気抵抗を無視し、``solve_ivp`` のイベント検出を使って最初の 6 回の衝突時刻を求め、解析解と比べよ。:ref:`→ 解答 <ans-ch12-5>`
