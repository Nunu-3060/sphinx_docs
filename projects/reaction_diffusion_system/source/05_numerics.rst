数値計算の基礎
==============

反応拡散系は、ごく簡単な場合を除いて解析的に解けない。本章では、反応拡散系を計算機で解くための基本的な方法を説明する。空間を格子で区切る差分法、時間を進める陽的オイラー法とその安定条件、そして大きな時間の刻みを使える半陰的スペクトル法である。7 章以降の計算はすべて本章の方法で行う。

空間の離散化
------------

1 次元の差分近似
^^^^^^^^^^^^^^^^

区間を間隔 :math:`\Delta x` の格子点 :math:`x_i = i\Delta x` で区切り、格子点での濃度 :math:`c_i = c(x_i)` だけを扱う。2 階微分は、両隣の値を使って

.. math::
   :label: eq-fd-1d

   \frac{\partial^2 c}{\partial x^2}\bigg|_{x_i} \approx \frac{c_{i+1} - 2c_i + c_{i-1}}{\Delta x^2}

と近似する。この近似の誤差は、:math:`c_{i \pm 1}` を :math:`x_i` の周りでテイラー展開すると分かる。

.. math::

   c_{i \pm 1} = c_i \pm \Delta x\, c' + \frac{\Delta x^2}{2} c'' \pm \frac{\Delta x^3}{6} c''' + \frac{\Delta x^4}{24} c'''' \pm \cdots

2 つを足すと奇数階の項が消え、

.. math::

   \frac{c_{i+1} - 2c_i + c_{i-1}}{\Delta x^2} = c'' + \frac{\Delta x^2}{12} c'''' + O(\Delta x^4)

となる。真の値との差（打ち切り誤差）が :math:`\Delta x^2` に比例するので、この近似を 2 次精度という。格子の間隔を半分にすると、誤差はおよそ 1/4 になる。

2 次元のステンシル
^^^^^^^^^^^^^^^^^^

2 次元では、:math:`x` 方向と :math:`y` 方向の近似 :eq:`eq-fd-1d` を足し合わせる。

.. math::

   \nabla^2 c \approx \frac{c_{i+1,j} + c_{i-1,j} + c_{i,j+1} + c_{i,j-1} - 4c_{i,j}}{\Delta x^2}

使う格子点の配置と重みを図にしたものをステンシルという。上の式は 5 点のステンシルである。斜めの 4 点も使う 9 点のステンシル

.. math::

   \nabla^2 c \approx \frac{4(c_{i\pm1,j} + c_{i,j\pm1}) + (c_{i\pm1,j\pm1}) - 20c_{i,j}}{6\Delta x^2}

もよく使われる。ここで :math:`c_{i\pm1,j}` は :math:`c_{i+1,j} + c_{i-1,j}` のように、複号のすべての組み合わせについての和を表す（:math:`c_{i\pm1,j\pm1}` は斜めの 4 点の和）。

.. figure:: _generated/ch05_numerics/stencils.png
   :width: 65%

   5 点と 9 点のステンシルの重み

2 つのステンシルはどちらも 2 次精度だが、誤差の性質が異なる。テイラー展開を 4 階まで進めると、打ち切り誤差の主要な項は

.. math::

   \text{5 点}: \frac{\Delta x^2}{12}\left(\frac{\partial^4 c}{\partial x^4} + \frac{\partial^4 c}{\partial y^4}\right), \qquad
   \text{9 点}: \frac{\Delta x^2}{12}\nabla^2\nabla^2 c

となる（9 点の方は、上下左右の 4 点の和と斜めの 4 点の和をそれぞれ展開して組み合わせると得られる）。9 点の誤差は :math:`\nabla^2\nabla^2` という回転しても変わらない演算子で書けるので、どの方向にも同じように現れる。5 点の誤差は :math:`x, y` 軸の向きに依存する。

次の図は、回転対称な関数（ガウス関数）にそれぞれのステンシルを適用したときの誤差を、:math:`x` 軸に沿った方向と 45° 方向で比べたものである。5 点では 2 つの方向で誤差が異なるが、9 点ではほぼ重なる。誤差の大きさそのものは 9 点の方が小さいとは限らない。9 点のステンシルの利点は精度ではなく、格子の向きによる偏りが小さいことにある。格子の軸にそろったパターンが不自然に現れるのを防ぎたいときに使う。

.. figure:: _generated/ch05_numerics/isotropy.png
   :width: 100%

   回転対称な関数に対する誤差。5 点のステンシルは方向によって誤差が異なる。

NumPy による実装
^^^^^^^^^^^^^^^^

NumPy では、格子点ごとのループを書かずに、配列全体をずらして足し合わせることでラプラシアンを計算できる。:download:`laplacian.py <../examples/laplacian.py>` では、隣の格子点の値を並べた配列を次の関数で作る。

.. literalinclude:: ../examples/laplacian.py
   :pyobject: shift
   :linenos:

周期境界では ``np.roll`` で配列を巡回的にずらす。ノイマン境界とディリクレ境界では、配列の両端に 1 点ずつ値を付け足して（``np.pad``）からずらす。ノイマン境界では端の値をそのまま付け足すので、境界をはさんだ 2 点の差が 0、つまり境界を横切る流れが 0 になる。ディリクレ境界では 0 を付け足す。これを使うと、2 次元のラプラシアンは次のように書ける。

.. literalinclude:: ../examples/laplacian.py
   :pyobject: laplacian_2d
   :linenos:

配列の最後の 2 軸を空間の軸とし、それより前の軸はそのまま残すので、複数の計算を 1 つの配列にまとめて同時に進めることもできる（10 章で使う）。同じ計算は ``scipy.ndimage.convolve`` で、ステンシルの重みを畳み込みの核として行うこともできる。筆者の環境で 256 × 256 の格子の Gray-Scott モデルを計算した範囲では、``np.roll`` を使う方法が最も速かった。また、配列の型を ``float64`` から ``float32`` にすると 3 倍程度速くなった。速さは環境によって異なるので、大きな計算をする前に試してみるとよい。

時間の離散化
------------

陽的オイラー法
^^^^^^^^^^^^^^

空間を離散化すると、反応拡散系は格子点の数だけの連立常微分方程式 :math:`d\mathbf{c}/dt = \mathbf{F}(\mathbf{c})` になる。最も簡単な解き方は、時間の刻み :math:`\Delta t` ごとに

.. math::

   \mathbf{c}^{n+1} = \mathbf{c}^n + \Delta t\, \mathbf{F}(\mathbf{c}^n)

と進める陽的オイラー法である（上付きの :math:`n` は時刻 :math:`n\Delta t` の値を表す）。1 ステップの誤差は :math:`O(\Delta t^2)` で、一定の時間まで進めたときの誤差は :math:`O(\Delta t)` になる（1 次精度）。:download:`solver.py <../examples/solver.py>` では次のように実装している。

.. literalinclude:: ../examples/solver.py
   :pyobject: euler_step
   :linenos:

フォン・ノイマンの安定性解析
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

陽的オイラー法には、:math:`\Delta t` を大きくしすぎると数値解が発散するという問題がある。1 次元の拡散方程式で調べよう。差分の式は

.. math::

   c_i^{n+1} = c_i^n + r\,(c_{i+1}^n - 2c_i^n + c_{i-1}^n), \qquad r = \frac{D\Delta t}{\Delta x^2}

である。3 章で見たように、拡散方程式の解はフーリエモードに分けて考えられる。そこで :math:`c_i^n = G^n e^{\mathrm{i} k i \Delta x}` という形の解を代入する（:math:`\mathrm{i}` は虚数単位、:math:`G` は 1 ステップあたりの増幅率）。:math:`G^n e^{\mathrm{i} k i \Delta x}` で両辺を割ると

.. math::

   G = 1 + r\left(e^{\mathrm{i}k\Delta x} - 2 + e^{-\mathrm{i}k\Delta x}\right) = 1 - 2r\left(1 - \cos k\Delta x\right) = 1 - 4r\sin^2\frac{k\Delta x}{2}

を得る。数値解が発散しないためには、すべての波数で :math:`|G| \le 1` でなければならない。:math:`\sin^2` は 0 から 1 の値をとるので :math:`G` は :math:`1 - 4r` から 1 の範囲にあり、条件は :math:`1 - 4r \ge -1`、すなわち

.. math::
   :label: eq-cfl

   r = \frac{D\Delta t}{\Delta x^2} \le \frac{1}{2}

となる。最も危険なのは :math:`k\Delta x = \pi`、つまり格子点ごとに符号が反転する最も細かい成分である。:math:`d` 次元では各方向の寄与が足し合わされるので :math:`G = 1 - 4r\sum_j \sin^2(k_j\Delta x/2)` となり、条件は :math:`r \le 1/(2d)` になる。2 次元なら :math:`r \le 1/4` である。

.. figure:: _generated/ch05_numerics/amplification.png
   :width: 65%

   陽的オイラー法の増幅率。:math:`r = 0.6` では細かい成分で :math:`|G| > 1` になる。

次の図は、:math:`r = 0.4` と :math:`r = 0.6` で同じ初期値（矩形）から計算した結果である。:math:`r = 0.4` では解析解と同じように矩形がなめらかに広がる。:math:`r = 0.6` では、角の部分から格子点ごとに符号が反転するギザギザが現れ、ステップごとに約 1.4 倍に増幅されて発散する。

.. figure:: _generated/ch05_numerics/stability.png
   :width: 100%

   安定条件を満たす場合（左）と満たさない場合（右）

反応拡散系では、:math:`D` として 2 つの拡散係数の大きい方を使う。7 章で扱う Schnakenberg モデルでは :math:`D_v = 40` なので、:math:`\Delta x = 1` の 2 次元の格子では :math:`\Delta t \le 1/160` が必要になる。チューリングパターンには拡散係数の比が大きいことが不可欠なので（7 章）、陽的オイラー法ではこの制限が厳しくなりやすい。

反応項も :math:`\Delta t` を制限する。反応だけの系のヤコビ行列の固有値 :math:`\lambda` に対して、陽的オイラー法は :math:`|1 + \lambda\Delta t| \le 1` でなければ安定にならない。反応が速い（:math:`|\lambda|` が大きい）系では、拡散とは無関係に :math:`\Delta t` を小さくする必要がある。11 章の興奮系はその例である。

ルンゲ・クッタ法
^^^^^^^^^^^^^^^^

時間方向の精度を上げるには、1 ステップの中で右辺を何度か評価するルンゲ・クッタ法を使う。古典的な 4 次のルンゲ・クッタ法は

.. math::

   \begin{aligned}
   \mathbf{k}_1 &= \mathbf{F}(\mathbf{c}^n), &
   \mathbf{k}_2 &= \mathbf{F}\left(\mathbf{c}^n + \tfrac{\Delta t}{2}\mathbf{k}_1\right), \\
   \mathbf{k}_3 &= \mathbf{F}\left(\mathbf{c}^n + \tfrac{\Delta t}{2}\mathbf{k}_2\right), &
   \mathbf{k}_4 &= \mathbf{F}\left(\mathbf{c}^n + \Delta t\,\mathbf{k}_3\right), \\
   \mathbf{c}^{n+1} &= \mathbf{c}^n + \tfrac{\Delta t}{6}(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4)
   \end{aligned}

で、一定の時間まで進めたときの誤差は :math:`O(\Delta t^4)` である（4 次精度）。4 章の常微分方程式は、これを発展させて刻み幅を自動調整する方法（SciPy の ``solve_ivp``）で解いた。

ただし、ルンゲ・クッタ法でも拡散による安定条件はほとんど緩くならない。4 次のルンゲ・クッタ法が安定なのは :math:`\lambda\Delta t` が実軸上でおよそ :math:`[-2.79, 0]` にある場合で、陽的オイラー法の :math:`[-2, 0]` と大差ない。拡散の固有値は、絶対値が最大のもので :math:`-4D/\Delta x^2`\ （1 次元）なので、条件は :math:`r \le 0.70` 程度になるだけである。1 ステップの計算量が 4 倍になることを考えると、反応拡散系のパターンの計算では、陽的オイラー法で :math:`\Delta t` を小さくとる方が手軽なことが多い。

半陰的スペクトル法
------------------

フーリエ変換による微分
^^^^^^^^^^^^^^^^^^^^^^

拡散による :math:`\Delta t` の制限を取り除く方法として、スペクトル法を使った半陰的（IMEX）解法を紹介する。周期境界の格子では、濃度の分布を離散フーリエ変換で波数ごとの成分 :math:`\hat{c}_\mathbf{k}` に分解できる。

.. math::

   c(\mathbf{x}) = \sum_{\mathbf{k}} \hat{c}_\mathbf{k}\, e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}}

一辺の長さ :math:`L` の領域では、各方向の波数は :math:`k = 2\pi m / L`\ （:math:`m` は整数）に限られる。NumPy では ``2 * np.pi * np.fft.fftfreq(n, d=dx)`` で求められる。:math:`e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}}` にラプラシアンを作用させると :math:`-|\mathbf{k}|^2 e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}}` になるので、フーリエ空間ではラプラシアンは :math:`-|\mathbf{k}|^2` を掛けるだけの演算になる。

.. math::

   \widehat{\nabla^2 c}_\mathbf{k} = -|\mathbf{k}|^2 \hat{c}_\mathbf{k}

この方法で計算した微分は、なめらかな周期関数に対して非常に精度が高い。次の図は、:math:`f(x) = e^{\sin x}` の 2 階微分を差分法とスペクトル法で計算した誤差である。差分法の誤差は :math:`\Delta x^2` に比例して減るが、スペクトル法の誤差は格子点が 30 点程度で計算機の丸め誤差の水準まで下がる。

.. figure:: _generated/ch05_numerics/convergence.png
   :width: 65%

   ラプラシアンの誤差（差分法とスペクトル法）

拡散を陰的に解く
^^^^^^^^^^^^^^^^

反応拡散系 :math:`\partial u/\partial t = D\nabla^2 u + f` の時間の離散化で、拡散項だけを新しい時刻の値で評価する（陰的）。

.. math::

   \frac{u^{n+1} - u^n}{\Delta t} = D\nabla^2 u^{n+1} + f(u^n, v^n)

ふつう陰的な方法では連立一次方程式を解く必要があるが、フーリエ空間ではラプラシアンが掛け算なので、各波数について

.. math::

   \frac{\hat{u}^{n+1}_\mathbf{k} - \hat{u}^n_\mathbf{k}}{\Delta t} = -D|\mathbf{k}|^2\hat{u}^{n+1}_\mathbf{k} + \hat{f}^n_\mathbf{k}
   \quad \Longrightarrow \quad
   \hat{u}^{n+1}_\mathbf{k} = \frac{\hat{u}^n_\mathbf{k} + \Delta t\,\hat{f}^n_\mathbf{k}}{1 + \Delta t\,D|\mathbf{k}|^2}

と割り算だけで解ける。反応項がないときの増幅率は :math:`G = 1/(1 + \Delta t D|\mathbf{k}|^2)` で、どんな :math:`\Delta t` に対しても :math:`0 < G \le 1` となる。つまり拡散項は無条件に安定であり、:math:`\Delta t` の制限は反応項から来るものだけになる。

1 ステップの計算は次のようになる。

1. 反応項 :math:`f(u^n, v^n)` を実空間で計算する（非線形の項は実空間の方が簡単）。
2. :math:`u^n + \Delta t f` をフーリエ変換する。
3. 各波数の成分を :math:`1 + \Delta t D|\mathbf{k}|^2` で割る。
4. 逆フーリエ変換して :math:`u^{n+1}` を得る。

:download:`solver.py <../examples/solver.py>` の ``SpectralSolver`` はこれを実装したものである。実数の配列のフーリエ変換には、計算量が半分で済む ``np.fft.rfftn`` を使う。

.. literalinclude:: ../examples/solver.py
   :pyobject: SpectralSolver
   :linenos:

Schnakenberg モデル（:math:`D_v = 40`、:math:`\Delta x = 1`）では、陽的オイラー法の :math:`\Delta t \le 1/160` に対して、この方法では :math:`\Delta t = 0.05` で安定に計算できる。1 ステップの計算量は FFT の分だけ増えるが、ステップ数が 8 分の 1 になるので全体では速くなる。

この方法の制約は、周期境界に限られることである。ノイマン境界が必要な場合は、離散コサイン変換を使う方法もあるが、本書ではノイマン境界や複雑な形の領域では陽的オイラー法を使う。

計算の検証
----------

数値計算の結果を信頼するには、次のような確認をするとよい。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 確認の方法
     - 内容
   * - 解析解との比較
     - 拡散方程式のガウス関数の解（3 章）、進行波の速さ（6 章）、線形の成長率（7 章）など、答えが分かっている問題で確かめる。
   * - 収束の確認
     - :math:`\Delta x` や :math:`\Delta t` を半分にして、結果が変わらない（あるいは理論どおりの割合で誤差が減る）ことを確かめる。
   * - 保存量の確認
     - 拡散だけの系で、ノイマン境界や周期境界なら総量が変わらないことを確かめる。
   * - 統計量の比較
     - パターンの位置は初期値の乱れに敏感で、格子を変えると一致しない。斑点の間隔や縞の幅のような統計的な量で比べる。

``python diffusion.py`` は、:math:`r = 0.4` を保ったまま格子点を 100、200、400、800 と増やしたときの、解析解との最大誤差を表示する。誤差は格子点を 2 倍にするごとに約 1/4 になり、2 次精度であることが確かめられる。

.. code-block:: text
   :linenos:

   安定条件を満たす場合（r = 0.4）: 格子を細かくしたときの誤差
     格子点  100: 最大誤差 2.827e-04
     格子点  200: 最大誤差 7.052e-05
     格子点  400: 最大誤差 1.765e-05
     格子点  800: 最大誤差 4.415e-06
   安定条件を破る場合（r = 0.6）
       0 ステップ後の最大値: 2.814e-01
     100 ステップ後の最大値: 1.544e-01
     200 ステップ後の最大値: 7.353e+11
     300 ステップ後の最大値: 2.454e+26

:math:`r = 0.6` では、なめらかな初期値から始めても、計算機の丸め誤差に含まれる細かい成分がステップごとに増幅され、200 ステップ後には桁外れに大きな値になる。

方法の選び方
------------

本書で使う方法をまとめる。

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - 方法
     - 境界条件
     - 使う場面
   * - 差分法 + 陽的オイラー法
     - 周期・ノイマン・ディリクレ、任意の形の領域
     - 拡散係数の比が小さい系（Gray-Scott）、興奮系、ノイマン境界や複雑な形の領域
   * - 半陰的スペクトル法
     - 周期境界
     - 拡散係数の比が大きい系（Schnakenberg、Gierer-Meinhardt など）
