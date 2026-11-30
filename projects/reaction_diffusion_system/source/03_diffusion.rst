拡散
====

反応拡散系の片方の要素である拡散を、まず単独で調べる。本章では拡散方程式を 2 通りの方法で導き、その解の性質を確かめる。最後に「拡散は濃度の差をならす働きしか持たない」ことを示す。これは 7 章で「それでも拡散が模様を作る」という逆説を理解するための出発点になる。

ランダムウォークから拡散方程式へ
--------------------------------

1 次元の格子の上を動く粒子を考える。格子の間隔を :math:`h` とし、粒子は時間 :math:`\tau` ごとに、確率 1/2 で右へ、確率 1/2 で左へ 1 格子だけ動くとする。時刻 :math:`t` に粒子が位置 :math:`x` にいる確率を :math:`P(x, t)` とすると、時刻 :math:`t + \tau` に :math:`x` にいるのは、直前に :math:`x - h` か :math:`x + h` にいて、そこから :math:`x` へ動いた場合である。したがって

.. math::

   P(x, t + \tau) = \frac{1}{2} P(x - h, t) + \frac{1}{2} P(x + h, t)

が成り立つ。両辺をテイラー展開する。左辺は :math:`\tau` について、右辺は :math:`h` について展開すると

.. math::

   P + \tau \frac{\partial P}{\partial t} + O(\tau^2)
   = \frac{1}{2}\left(P - h \frac{\partial P}{\partial x} + \frac{h^2}{2} \frac{\partial^2 P}{\partial x^2} - \cdots\right)
   + \frac{1}{2}\left(P + h \frac{\partial P}{\partial x} + \frac{h^2}{2} \frac{\partial^2 P}{\partial x^2} + \cdots\right)

となる。右辺では 1 階微分の項が打ち消し合い（3 階微分の項も同様に打ち消し合う）、

.. math::

   \tau \frac{\partial P}{\partial t} + O(\tau^2) = \frac{h^2}{2} \frac{\partial^2 P}{\partial x^2} + O(h^4)

を得る。両辺を :math:`\tau` で割り、:math:`D = h^2 / (2\tau)` を一定に保ったまま :math:`h \to 0`、:math:`\tau \to 0` の極限をとると、1 次元の拡散方程式

.. math::
   :label: eq-diffusion-1d

   \frac{\partial P}{\partial t} = D \frac{\partial^2 P}{\partial x^2}

が得られる。:math:`D` を拡散係数という。単位は「長さ² / 時間」である。

:math:`d` 次元の格子で、粒子が :math:`2d` 個の隣の格子へ等しい確率 :math:`1/(2d)` で動く場合も、同じ計算で :math:`D = h^2/(2d\tau)` として

.. math::

   \frac{\partial P}{\partial t} = D \nabla^2 P, \qquad \nabla^2 = \frac{\partial^2}{\partial x_1^2} + \cdots + \frac{\partial^2}{\partial x_d^2}

となる。:math:`\nabla^2` をラプラシアンという。

次の図は、原点から出発した 20000 個の粒子に 1 次元のランダムウォークをさせた結果である。:math:`h = 1`、:math:`\tau = 1` なので :math:`D = 1/2` であり、ステップ数を :math:`t` とすれば、粒子の分布は次節で求める解析解（ガウス関数）とよく一致する。

.. figure:: _generated/ch03_diffusion/random_walk.png
   :width: 75%

   ランダムウォークする粒子の分布（ヒストグラム）と拡散方程式の解（曲線）

フィックの法則と保存則
----------------------

拡散方程式は、物質の量の収支からも導ける。濃度 :math:`c(\mathbf{x}, t)` の物質が、単位時間に単位面積を通って流れる量（流束）を :math:`\mathbf{J}` とする。フィックの第 1 法則は、流束が濃度の勾配に比例し、濃度の低い方へ向かうことを表す。

.. math::

   \mathbf{J} = -D \nabla c

一方、物質が作られも消されもしなければ、ある領域 :math:`V` の中の物質の量の変化は、境界 :math:`\partial V` を通って出入りする量に等しい。

.. math::

   \frac{d}{dt} \int_V c \, dV = -\oint_{\partial V} \mathbf{J} \cdot \mathbf{n} \, dS = -\int_V \nabla \cdot \mathbf{J} \, dV

2 つ目の等号はガウスの発散定理である。これが任意の領域 :math:`V` で成り立つので、被積分関数どうしが等しく、保存則 :math:`\partial c / \partial t + \nabla \cdot \mathbf{J} = 0` を得る。これにフィックの法則を代入すると

.. math::
   :label: eq-diffusion

   \frac{\partial c}{\partial t} = \nabla \cdot (D \nabla c) = D \nabla^2 c

となる（最後の等号では :math:`D` が場所によらないとした）。反応がある場合は、単位時間・単位体積あたりの生成量 :math:`f` を保存則の右辺に加えればよい。こうして得られるのが反応拡散方程式 :eq:`eq-rd` である。

ラプラシアンの意味
------------------

ラプラシアンは「周囲の平均と自分との差」を表す。1 次元で、点 :math:`x` の両隣 :math:`x \pm h` の平均をテイラー展開すると

.. math::

   \frac{c(x - h) + c(x + h)}{2} - c(x) = \frac{h^2}{2} \frac{\partial^2 c}{\partial x^2} + O(h^4)

となる。つまり :math:`\partial^2 c / \partial x^2 > 0` の点は周囲より濃度が低く、拡散方程式によって濃度が増える。逆に周囲より濃度が高い点では濃度が減る。2 次元でも同様に、上下左右の 4 点の平均と自分との差がラプラシアンに比例する。

.. math::

   \frac{c(x+h, y) + c(x-h, y) + c(x, y+h) + c(x, y-h)}{4} - c(x, y) = \frac{h^2}{4} \nabla^2 c + O(h^4)

この式は、そのまま 5 章の差分法の式になる。

境界条件
--------

有限の領域で拡散方程式を解くには、境界での条件が必要である。本書では次の 3 種類を使う。

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - 名前
     - 条件
     - 意味
   * - 周期境界
     - 領域の両端がつながっている
     - 無限に広い領域の一部を切り出したものとみなす。端の影響がない。
   * - ノイマン境界
     - 境界で :math:`\partial c / \partial n = 0`
     - 境界を横切る流れがない（壁に囲まれた容器）。物質の総量は保存される。
   * - ディリクレ境界
     - 境界で :math:`c = 0`
     - 境界の外に物質を吸い取る場所がある。物質は境界から失われる。

次の図は、領域 :math:`0 \le x \le 20` の左寄りに置いた濃度の山が拡散する様子を、3 種類の境界条件で比べたものである。周期境界では左端から出た物質が右端から入ってくる。ノイマン境界では物質が左端で跳ね返され、全体の総量が保たれる。ディリクレ境界では物質が左端から失われ、総量が減り続ける。

.. figure:: _generated/ch03_diffusion/boundary.png
   :width: 100%

   3 種類の境界条件による違い（左: t = 20 の分布、右: 総量の時間変化）

解析解
------

ガウス関数の解
^^^^^^^^^^^^^^

1 次元の拡散方程式 :eq:`eq-diffusion-1d` で、時刻 0 に原点に量 :math:`M` の物質を集中して置いた場合の解は

.. math::
   :label: eq-gaussian

   c(x, t) = \frac{M}{\sqrt{4\pi D t}} \exp\left(-\frac{x^2}{4Dt}\right)

である。これが拡散方程式を満たすことは、微分して確かめられる。:math:`c = M (4\pi D t)^{-1/2} e^{-x^2/(4Dt)}` を :math:`t` で微分すると

.. math::

   \frac{\partial c}{\partial t} = c \left(-\frac{1}{2t} + \frac{x^2}{4Dt^2}\right)

となる。:math:`x` で 2 回微分すると

.. math::

   \frac{\partial c}{\partial x} = -\frac{x}{2Dt} c, \qquad
   \frac{\partial^2 c}{\partial x^2} = -\frac{1}{2Dt} c + \frac{x^2}{4D^2t^2} c

なので、:math:`D \, \partial^2 c / \partial x^2 = c\,(-1/(2t) + x^2/(4Dt^2))` となり、両者は一致する。また :math:`\int_{-\infty}^{\infty} c \, dx = M` がどの時刻でも成り立つ（ガウス積分 :math:`\int e^{-a x^2} dx = \sqrt{\pi/a}` で :math:`a = 1/(4Dt)` とおく）。

式 :eq:`eq-gaussian` は平均 0、分散 :math:`\sigma^2 = 2Dt` の正規分布の形をしている。つまり、拡散で広がる幅（標準偏差）は :math:`\sqrt{2Dt}` で、時間の平方根に比例して広がる。距離を 2 倍広げるには 4 倍の時間がかかる。これは拡散の重要な性質で、7 章で「拡散の速い物質は遠くまで届く」という議論の基礎になる。

次の図は、5 章で説明する差分法で拡散方程式を解いた結果（太い線）と、解析解 :eq:`eq-gaussian`\ （破線）を比べたものである。両者はよく一致している。

.. figure:: _generated/ch03_diffusion/diffusion_1d.png
   :width: 75%

   差分法による数値解と解析解の比較

フーリエモードの減衰
^^^^^^^^^^^^^^^^^^^^

正弦波の形をした濃度分布 :math:`c(x, t) = a(t) \sin(kx)` を拡散方程式に代入すると、:math:`\partial^2 c/\partial x^2 = -k^2 c` なので

.. math::

   \frac{da}{dt} \sin(kx) = -Dk^2 a \sin(kx) \quad \Longrightarrow \quad a(t) = a(0)\, e^{-Dk^2 t}

となる。:math:`k` を波数という。波長は :math:`2\pi/k` である。正弦波は形を変えずに振幅だけが指数関数的に減衰し、その減衰率 :math:`Dk^2` は波数の 2 乗に比例する。

任意の濃度分布はフーリエ級数で正弦波の重ね合わせとして表せる。拡散方程式は線形なので、各成分は独立に :math:`e^{-Dk^2t}` で減衰する。つまり、細かい凸凹（波数の大きい成分）ほど速く消え、なだらかな成分ほど長く残る。次の図は、波数 1、4、12 の正弦波を重ねた分布が拡散する様子である。:math:`t = 0.03` では波数 12 の細かい成分がほぼ消え、:math:`t = 0.3` では波数 4 の成分も小さくなっている。

.. figure:: _generated/ch03_diffusion/fourier_decay.png
   :width: 100%

   細かい成分ほど速く減衰する（左: 濃度の分布、右: 各成分の振幅）

2 次元でも同じことが言える。次の図は、市松模様に横長の帯を重ねた初期値が拡散する様子である。細かい模様の角から順にならされていく。

.. figure:: _generated/ch03_diffusion/diffusion_2d.png
   :width: 100%

   2 次元の拡散（ノイマン境界、:math:`D = 1`）

拡散は濃度の差をならす
----------------------

拡散方程式の解が「ならされていく」ことは、次のように示せる。周期境界またはノイマン境界の領域 :math:`V` で、濃度の 2 乗の積分

.. math::

   E(t) = \int_V c^2 \, dV

を考える。:math:`E` は平均からのずれが大きいほど大きい量である。これを時間で微分して拡散方程式を代入し、部分積分（グリーンの第 1 恒等式）を使うと

.. math::

   \frac{dE}{dt} = \int_V 2c \frac{\partial c}{\partial t} dV = 2D \int_V c \nabla^2 c \, dV
   = 2D \oint_{\partial V} c \frac{\partial c}{\partial n} dS - 2D \int_V |\nabla c|^2 dV

となる。周期境界では境界の積分が打ち消し合い、ノイマン境界では :math:`\partial c/\partial n = 0` なので、境界の積分は 0 になる。したがって

.. math::

   \frac{dE}{dt} = -2D \int_V |\nabla c|^2 \, dV \le 0

であり、:math:`E` は時間とともに減り続け、:math:`\nabla c = 0`\ （一様な状態）のときだけ減少が止まる。一方、総量 :math:`\int_V c \, dV` は保存されるので、拡散は総量を変えずに濃度の差を減らし、最後には一様な状態に行き着く。

このように、拡散だけの系は必ず一様な状態に向かう。7 章では、拡散と反応を組み合わせると、この「ならす」働きがかえって一様な状態を不安定にし、模様を生み出すことを示す。

サンプルコード
--------------

数値解と解析解の比較は :download:`diffusion.py <../examples/diffusion.py>` で行える。拡散方程式を解く関数は次のとおりである。ラプラシアンを計算する ``laplacian_1d`` と、時間を進める陽的オイラー法は 5 章で詳しく説明する。

.. literalinclude:: ../examples/diffusion.py
   :pyobject: simulate
   :linenos:

``python diffusion.py`` を実行すると、格子を細かくしたときに誤差が小さくなる様子と、安定条件を破ったときに数値解が発散する様子が表示される。どちらも 5 章で扱う。
