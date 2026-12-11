付録 C 物理で使う数学
=====================

本書で使う数学の要点をまとめる。厳密な説明ではなく、本文を読むときの手がかりとして使ってほしい。各項目の右側に、その数学を主に使う章を示す。

ベクトル
--------

使う章：第 5 章、第 9 章、第 11 章

大きさと向きを持つ量をベクトルと呼ぶ。3 次元のベクトルは 3 つの成分で表す。

.. math::

   \boldsymbol{a} = (a_x, a_y, a_z), \qquad |\boldsymbol{a}| = \sqrt{a_x^2 + a_y^2 + a_z^2}

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - 演算
     - 定義
     - 意味と物理での例
   * - 内積
     - :math:`\boldsymbol{a}\cdot\boldsymbol{b} = a_x b_x + a_y b_y + a_z b_z = |\boldsymbol{a}||\boldsymbol{b}|\cos\theta`
     - 一方の向きの成分の大きさ。結果はスカラー。仕事 :math:`W = \boldsymbol{F}\cdot\Delta\boldsymbol{r}`
   * - 外積
     - :math:`\boldsymbol{a}\times\boldsymbol{b} = (a_y b_z - a_z b_y,\ a_z b_x - a_x b_z,\ a_x b_y - a_y b_x)`
     - 両方に垂直なベクトルで、大きさは平行四辺形の面積。角運動量 :math:`\boldsymbol{L} = \boldsymbol{r}\times\boldsymbol{p}`、ローレンツ力 :math:`q\boldsymbol{v}\times\boldsymbol{B}`

NumPy では、内積は ``np.dot(a, b)`` または ``a @ b``、外積は ``np.cross(a, b)`` で計算できる。

微分と積分
----------

使う章：すべての章

微分 :math:`df/dx` は、:math:`x` を少し変えたときの :math:`f` の変化の割合を表す。物理では、時間微分（速度 :math:`v = dx/dt`、加速度 :math:`a = dv/dt`）が特に重要である。積分は、微分の逆の操作であり、小さな量の足し合わせを表す（移動距離 :math:`x = \int v\,dt`、仕事 :math:`W = \int F\,dx`）。

よく使う関数の微分を次に示す。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 関数 :math:`f(x)`
     - 導関数 :math:`f'(x)`
   * - :math:`x^n`
     - :math:`n x^{n-1}`
   * - :math:`e^{ax}`
     - :math:`a e^{ax}`
   * - :math:`\sin ax`
     - :math:`a\cos ax`
   * - :math:`\cos ax`
     - :math:`-a\sin ax`
   * - :math:`\ln x`
     - :math:`1/x`

テイラー展開
~~~~~~~~~~~~

関数 :math:`f(x)` を、点 :math:`x_0` の近くで多項式で近似する方法をテイラー展開と呼ぶ。

.. math::

   f(x) = f(x_0) + f'(x_0)(x - x_0) + \frac{1}{2}f''(x_0)(x - x_0)^2 + \cdots

物理では、最初の数項だけで近似することが非常に多い。:math:`|x| \ll 1` のとき、次の近似がよく使われる。

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 近似
     - 使う場面
   * - :math:`\sin x \approx x`、:math:`\cos x \approx 1 - x^2/2`
     - 振り子の小さな振動（第 6 章）
   * - :math:`(1 + x)^n \approx 1 + nx`
     - 相対論の :math:`v \ll c` の近似（第 11 章、第 12 章）
   * - :math:`e^x \approx 1 + x`
     - 小さな変化の近似
   * - :math:`U(x) \approx U(x_0) + \tfrac{1}{2}U''(x_0)(x - x_0)^2`
     - つり合いの近くの振動が単振動になること（第 6 章）

常微分方程式
------------

使う章：第 5 章、第 6 章、第 17 章

未知の関数とその導関数を含む方程式を微分方程式と呼ぶ。1 つの変数（多くは時間 :math:`t`）の関数についての微分方程式を常微分方程式と呼ぶ。物理で最も重要な 2 つの例を示す。

.. list-table::
   :header-rows: 1
   :widths: 35 30 35

   * - 方程式
     - 解
     - 例
   * - :math:`\dfrac{dN}{dt} = -\lambda N`
     - :math:`N = N_0 e^{-\lambda t}`
     - 放射性崩壊（第 17 章）、コンデンサの放電、ニュートンの冷却則
   * - :math:`\dfrac{d^2x}{dt^2} = -\omega^2 x`
     - :math:`x = A\cos(\omega t + \phi)`
     - 単振動（第 6 章）、LC 回路

2 階の微分方程式は、新しい変数（速度 :math:`v = dx/dt`）を導入すると、1 階の連立微分方程式に書き直せる。数値計算ではこの形で解く（第 5 章の ``projectile.py``）。SciPy では ``scipy.integrate.solve_ivp`` が使える。

偏微分とベクトル解析
--------------------

使う章：第 6〜9 章、第 12 章、第 13 章

偏微分
~~~~~~

複数の変数の関数で、1 つの変数だけを変えたときの変化の割合を偏微分と呼び、:math:`\partial f / \partial x` と書く。波動方程式（第 6 章）、熱伝導方程式（第 8 章）、シュレーディンガー方程式（第 13 章）、マクスウェル方程式（第 9 章）は、偏微分を含む偏微分方程式である。

勾配・発散・回転
~~~~~~~~~~~~~~~~

空間の各点に値が割り当てられたもの（場）に対して、次の 3 つの微分演算を使う。:math:`\nabla = (\partial/\partial x,\ \partial/\partial y,\ \partial/\partial z)` はナブラと呼ばれる記号である。

.. list-table::
   :header-rows: 1
   :widths: 15 35 50

   * - 演算
     - 式
     - 意味と例
   * - 勾配
     - :math:`\nabla\phi`
     - スカラー場 :math:`\phi` が最も急に増える向きと、その増え方を表すベクトル。電場 :math:`\boldsymbol{E} = -\nabla\phi`
   * - 発散
     - :math:`\nabla\cdot\boldsymbol{A}`
     - ベクトル場がその点から湧き出す量。ガウスの法則 :math:`\nabla\cdot\boldsymbol{E} = \rho/\varepsilon_0`
   * - 回転
     - :math:`\nabla\times\boldsymbol{A}`
     - ベクトル場がその点のまわりで渦を巻く強さと軸の向き。ファラデーの法則 :math:`\nabla\times\boldsymbol{E} = -\partial\boldsymbol{B}/\partial t`
   * - ラプラシアン
     - :math:`\nabla^2\phi = \dfrac{\partial^2\phi}{\partial x^2} + \dfrac{\partial^2\phi}{\partial y^2} + \dfrac{\partial^2\phi}{\partial z^2}`
     - 周囲の平均との差。波動方程式、熱伝導方程式、シュレーディンガー方程式に現れる

差分による近似
~~~~~~~~~~~~~~

数値計算では、微分を格子点の値の差で近似する（差分法）。

.. math::

   \frac{df}{dx} \approx \frac{f(x + h) - f(x - h)}{2h}, \qquad
   \frac{d^2f}{dx^2} \approx \frac{f(x + h) - 2f(x) + f(x - h)}{h^2}

本書の ``wave_1d.py``、``heat_diffusion.py``、``schrodinger_1d.py`` は、この 2 階微分の近似を使っている。

複素数とオイラーの公式
----------------------

使う章：第 6 章、第 9 章、第 13 章

虚数単位 :math:`i`\ （:math:`i^2 = -1`）を使った数 :math:`z = x + iy` を複素数と呼ぶ。指数関数と三角関数は、**オイラーの公式** で結びついている。

.. math::

   e^{i\theta} = \cos\theta + i\sin\theta

振動や波を :math:`e^{i\omega t}` の形で表すと、微分が :math:`i\omega` を掛けるだけになり、計算が簡単になる。交流回路のインピーダンスの計算もこの方法による。量子力学の波動関数は、本質的に複素数の値をとる（第 13 章）。Python では ``1 + 2j`` のように ``j`` を使って複素数を表し、``cmath`` モジュールや NumPy で扱える。

線形代数
--------

使う章：第 6 章、第 13 章、第 16 章

行列 :math:`A` とベクトル :math:`\boldsymbol{v}` が :math:`A\boldsymbol{v} = \lambda\boldsymbol{v}` を満たすとき、:math:`\lambda` を固有値、:math:`\boldsymbol{v}` を固有ベクトルと呼ぶ。固有値問題は物理の多くの場面に現れる。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 場面
     - 固有値と固有ベクトルの意味
   * - 連成振動（第 6 章）
     - 固有角振動数の 2 乗と、固有モードの形
   * - 量子力学（第 13 章）
     - エネルギーなどの物理量の測定値と、そのときの状態
   * - 応力テンソル（第 7 章）
     - 主応力と主応力の向き

NumPy では ``numpy.linalg.eig`` や ``numpy.linalg.eigh``\ （対称行列・エルミート行列用）、SciPy では ``scipy.linalg.eigh_tridiagonal``\ （三重対角行列用）で固有値問題を解ける。

確率と分布
----------

使う章：第 3 章、第 13 章、第 14 章、第 17 章

.. list-table::
   :header-rows: 1
   :widths: 25 40 35

   * - 概念
     - 内容
     - 例
   * - 確率密度
     - 連続的な量 :math:`x` が :math:`x` と :math:`x + dx` の間にある確率が :math:`p(x)\,dx`
     - 量子力学の :math:`|\psi|^2`\ （第 13 章）、速さの分布（第 14 章）
   * - 平均（期待値）
     - :math:`\langle x \rangle = \int x\,p(x)\,dx`
     - 平均エネルギー（第 14 章）
   * - 標準偏差
     - 平均からのばらつきの大きさ。:math:`\sigma = \sqrt{\langle x^2 \rangle - \langle x \rangle^2}`
     - 測定誤差（第 3 章）、不確定性関係の :math:`\Delta x`\ （第 13 章）
   * - 正規分布（ガウス分布）
     - :math:`p(x) \propto \exp\left(-\dfrac{(x - \mu)^2}{2\sigma^2}\right)`
     - 偶然誤差、ブラウン運動の変位、気体分子の速度の 1 成分
   * - 二項分布
     - 確率 :math:`p` で起こる事象が :math:`n` 回の試行で :math:`k` 回起こる確率
     - 放射性崩壊の個数（第 17 章）
   * - 指数分布
     - :math:`p(t) = \lambda e^{-\lambda t}`
     - 放射性原子核の寿命（第 17 章）

**大数の法則** により、独立な試行を多数繰り返すと、その平均は期待値に近づく。:math:`N` 個の独立な量の和の相対的なばらつきは :math:`1/\sqrt{N}` に比例して小さくなる。統計力学で、膨大な数の粒子からなる系のマクロな量が確定した値に見えるのはこのためである（第 14 章）。

対数と指数
----------

使う章：第 3 章、第 4 章、第 14 章

物理では、非常に広い範囲にわたる量（長さ、エネルギー、時間など）を扱うため、対数目盛りのグラフがよく使われる（第 4 章の図）。

* :math:`y = a x^n`\ （べき乗則）は、両対数グラフで傾き :math:`n` の直線になる（第 3 章の振り子の図）。
* :math:`y = a e^{bx}`\ （指数関数）は、片対数グラフで直線になる（第 5 章の二重振り子の差、第 13 章のトンネル効果の透過確率）。

グラフが直線になるかどうかで、データの背後にある関係を見分けられる。
