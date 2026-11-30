チューリング不安定性
====================

本章は本書の中心である。3 章で見たように、拡散は濃度の差をならす働きしか持たない。4 章で見たように、反応だけの系で安定な平衡点は、少し乱しても元に戻る。ところが、安定な反応と、ならす働きしか持たない拡散を組み合わせると、一様な状態が不安定になり、一定の間隔を持つパターンが自発的に現れることがある。1952 年に Turing が示したこの現象を、チューリング不安定性という。本章ではその条件を省略せずに導き、数値計算で確かめる。

拡散が安定な状態を不安定にする
------------------------------

2 種類の物質の反応拡散系

.. math::

   \frac{\partial u}{\partial t} = D_u \nabla^2 u + f(u, v), \qquad
   \frac{\partial v}{\partial t} = D_v \nabla^2 v + g(u, v)

が、一様な定常状態 :math:`(u^*, v^*)`\ （:math:`f(u^*, v^*) = g(u^*, v^*) = 0`）を持つとする。どこでも :math:`u = u^*`、:math:`v = v^*` なら、ラプラシアンは 0 で反応項も 0 なので、この状態は時間が経っても変わらない。

この一様な状態は、拡散がなければ安定であるとする。つまり、4 章の条件 :eq:`eq-stability` が成り立つ。

.. math::

   f_u + g_v < 0, \qquad f_u g_v - f_v g_u > 0

これは、空間的に一様な乱れ（どこでも同じだけ :math:`u, v` がずれる乱れ）が減衰することを意味する。一様な乱れに対してはラプラシアンが 0 なので、拡散は何の働きもしない。問題は、空間的に一様でない乱れに対して何が起こるかである。

線形安定性解析
--------------

ずれのフーリエモード展開
^^^^^^^^^^^^^^^^^^^^^^^^

一様な状態からの小さなずれを :math:`\delta u(\mathbf{x}, t)`、:math:`\delta v(\mathbf{x}, t)` とし、4 章と同じように反応項を線形化する。拡散項はもともと線形なので、ずれは

.. math::

   \frac{\partial}{\partial t}\begin{pmatrix} \delta u \\ \delta v \end{pmatrix}
   = J \begin{pmatrix} \delta u \\ \delta v \end{pmatrix}
   + \begin{pmatrix} D_u & 0 \\ 0 & D_v \end{pmatrix} \nabla^2 \begin{pmatrix} \delta u \\ \delta v \end{pmatrix}

に従う。:math:`J` は一様な状態でのヤコビ行列である。この方程式は線形で係数が場所によらないので、3 章と同じようにフーリエモードごとに独立に扱える。ずれを

.. math::

   \begin{pmatrix} \delta u \\ \delta v \end{pmatrix} = \mathbf{e}\, e^{\lambda t} e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}}

の形で探す。:math:`\mathbf{k}` は波数ベクトル、:math:`k = |\mathbf{k}|` は波数で、このずれは波長 :math:`2\pi/k` の正弦波の形をしている。:math:`\nabla^2 e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}} = -k^2 e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}}` なので、代入して :math:`e^{\lambda t} e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}}` で割ると

.. math::
   :label: eq-turing-matrix

   \lambda \mathbf{e} = A(k)\,\mathbf{e}, \qquad
   A(k) = J - k^2 \begin{pmatrix} D_u & 0 \\ 0 & D_v \end{pmatrix}
   = \begin{pmatrix} f_u - D_u k^2 & f_v \\ g_u & g_v - D_v k^2 \end{pmatrix}

を得る。:math:`\lambda` は行列 :math:`A(k)` の固有値である。波数 :math:`k` の成分は、:math:`A(k)` の固有値の実部が正なら成長し、負なら減衰する。:math:`k = 0` は一様な乱れに当たり、:math:`A(0) = J` である。

分散関係
^^^^^^^^

固有値 :math:`\lambda` を波数 :math:`k` の関数として表したものを分散関係という。4 章の式 :eq:`eq-eigen` と同じく、:math:`\lambda` は :math:`A(k)` のトレースと行列式で決まる。

.. math::

   \lambda(k) = \frac{\operatorname{tr}A(k)}{2} \pm \sqrt{\frac{(\operatorname{tr}A(k))^2}{4} - \det A(k)}

トレースと行列式は

.. math::

   \operatorname{tr}A(k) &= f_u + g_v - (D_u + D_v)k^2 \\
   \det A(k) &= (f_u - D_u k^2)(g_v - D_v k^2) - f_v g_u = D_u D_v k^4 - (D_v f_u + D_u g_v) k^2 + \det J

である。

チューリング不安定化の 4 条件
-----------------------------

導出
^^^^

ある :math:`k > 0` で固有値の実部が正になる条件を求める。4 章の議論から、2 × 2 行列の固有値の実部が正になるのは、トレースが正か、行列式が負のときである。

まずトレースを見る。:math:`f_u + g_v < 0`\ （拡散がないときの安定性）で、拡散係数は正なので、

.. math::

   \operatorname{tr}A(k) = f_u + g_v - (D_u + D_v)k^2 < f_u + g_v < 0

が、すべての :math:`k` で成り立つ。トレースは決して正にならない。したがって、不安定になるのは :math:`\det A(k) < 0` となる :math:`k` があるときに限られる。このとき 2 つの固有値は実数で、その積が負なので、一方が正になる。

:math:`q = k^2` とおくと、:math:`\det A` は :math:`q` の 2 次関数

.. math::

   h(q) = D_u D_v q^2 - p\,q + \det J, \qquad p = D_v f_u + D_u g_v

である。:math:`q^2` の係数 :math:`D_u D_v` は正で、:math:`h(0) = \det J > 0` である。この放物線が :math:`q > 0` の範囲で負になるには、次の 2 つが必要である。

* 頂点が :math:`q > 0` の側にあること。頂点は :math:`q_m = p/(2D_uD_v)` なので、:math:`p > 0`。
* 頂点での値が負であること。:math:`h(q_m) = \det J - p^2/(4D_uD_v) < 0`、すなわち :math:`p^2 > 4D_uD_v\det J`。

拡散がないときの安定性の 2 条件と合わせて、チューリング不安定化の 4 条件を得る。

.. math::
   :label: eq-turing-conditions

   \begin{aligned}
   &\text{(1)}\quad f_u + g_v < 0 \\
   &\text{(2)}\quad f_u g_v - f_v g_u > 0 \\
   &\text{(3)}\quad D_v f_u + D_u g_v > 0 \\
   &\text{(4)}\quad (D_v f_u + D_u g_v)^2 > 4 D_u D_v (f_u g_v - f_v g_u)
   \end{aligned}

条件 (1)・(2) は拡散がないときに一様な状態が安定であること、条件 (3)・(4) は拡散によってある波数の範囲で不安定になることを表す。不安定になる波数の範囲（不安定な帯域）は、:math:`h(q) = 0` の 2 つの解の間

.. math::

   q_\pm = \frac{p \pm \sqrt{p^2 - 4D_uD_v\det J}}{2D_uD_v}, \qquad \sqrt{q_-} < k < \sqrt{q_+}

である。

条件が意味すること
^^^^^^^^^^^^^^^^^^

条件 (1) と (3) を比べる。(1) は :math:`f_u + g_v < 0`、(3) は :math:`D_v f_u + D_u g_v > 0` である。もし :math:`f_u` と :math:`g_v` がどちらも負なら (3) は成り立たず、どちらも正なら (1) が成り立たないので、:math:`f_u` と :math:`g_v` は異符号でなければならない。:math:`u` を :math:`f_u > 0` の方とすると、:math:`u` は自分自身を増やす物質（自己活性化する物質）で、:math:`g_v < 0` である。

さらに、(3) を :math:`D_u f_u` で割ると :math:`D_v/D_u > -g_v/f_u` となる。(1) より :math:`-g_v > f_u` なので :math:`-g_v/f_u > 1` であり、

.. math::

   \frac{D_v}{D_u} > -\frac{g_v}{f_u} > 1

を得る。つまり、自己活性化しない方の物質 :math:`v` は、自己活性化する物質 :math:`u` より速く拡散しなければならない。拡散係数が等しい場合（:math:`D_u = D_v`）には、チューリング不安定性は決して起こらない。

この結論は 2 章の直観的な説明と一致する。:math:`u` が少し多い場所では :math:`u` の自己活性化によって :math:`u` がさらに増える。:math:`u` は :math:`v` の量にも影響するが、:math:`v` は速く拡散するので、その影響は広い範囲に及ぶ。結果として、:math:`u` の山は近くでは自分を強め、遠くでは他の山ができるのを妨げる。これを「近距離の活性化と遠距離の抑制（local activation and long-range inhibition）」という。

活性因子・抑制因子型と基質枯渇型
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

条件 (2) から :math:`f_u g_v - f_v g_u > 0` で、:math:`f_u g_v < 0` なので :math:`f_v g_u < 0` でなければならない。つまり :math:`f_v` と :math:`g_u` も異符号である。ヤコビ行列の符号のパターンは、次の 2 種類に限られる。

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - 型
     - :math:`J` の符号
     - 意味
   * - 活性因子・抑制因子型
     - :math:`\begin{pmatrix} + & - \\ + & - \end{pmatrix}`
     - :math:`u` は自分と :math:`v` を増やし（活性因子）、:math:`v` は :math:`u` を減らす（抑制因子）。例: Gierer-Meinhardt モデル
   * - 基質枯渇型
     - :math:`\begin{pmatrix} + & + \\ - & - \end{pmatrix}`
     - :math:`u` は :math:`v` を消費して自分を増やす。:math:`v` は :math:`u` の材料（基質）で、:math:`v` が多いほど :math:`u` が増える。例: Schnakenberg モデル、Gray-Scott モデル

2 つの型では、パターンの中での :math:`u` と :math:`v` の位置関係が異なる。不安定な波数では、成長する固有ベクトル :math:`\mathbf{e} = (e_u, e_v)` について、式 :eq:`eq-turing-matrix` の 1 行目から

.. math::

   \frac{e_v}{e_u} = \frac{\lambda - (f_u - D_uk^2)}{f_v}

が成り立つ。不安定な帯域では :math:`\det A(k) = (f_u - D_uk^2)(g_v - D_vk^2) - f_vg_u < 0` で、:math:`-f_v g_u > 0`、:math:`g_v - D_vk^2 < 0` なので、:math:`f_u - D_uk^2 > 0` でなければならない。さらに、固有値 :math:`\lambda` は :math:`(\lambda - a_{11})(\lambda - a_{22}) = f_v g_u < 0`\ （:math:`a_{11} = f_u - D_uk^2`、:math:`a_{22} = g_v - D_vk^2`）を満たすので、成長する固有値 :math:`\lambda` は :math:`a_{22}` と :math:`a_{11}` の間にあり、:math:`\lambda < f_u - D_uk^2` である。つまり分子は常に負になる。したがって :math:`e_v/e_u` の符号は :math:`-f_v` の符号と一致する。

* 活性因子・抑制因子型（:math:`f_v < 0`）では :math:`e_v/e_u > 0` で、:math:`u` の山と :math:`v` の山が同じ場所にある。
* 基質枯渇型（:math:`f_v > 0`）では :math:`e_v/e_u < 0` で、:math:`u` の山の場所では :math:`v` が谷になる（:math:`u` が :math:`v` を使い尽くしている）。

次の図は、9 章で詳しく扱う 2 つのモデルの 1 次元のパターンで、この違いを確かめたものである。

.. figure:: _generated/ch07_turing/phase_relation.png
   :width: 100%

   基質枯渇型（左）では :math:`u` と :math:`v` の山が互い違いに、活性因子・抑制因子型（右）では同じ場所に並ぶ。

臨界波数とパターンの間隔
------------------------

拡散係数の比 :math:`d = D_v/D_u` を大きくしていくと、ある値 :math:`d_c` で初めて条件 (4) が等号で成り立つ。このとき :math:`h(q)` の頂点がちょうど 0 になり、波数

.. math::

   k_c^2 = q_m = \frac{p}{2D_uD_v} = \sqrt{\frac{\det J}{D_u D_v}}

の成分だけが、成長も減衰もしない（2 つ目の等号は、等号 :math:`p^2 = 4D_uD_v\det J` から :math:`p = 2\sqrt{D_uD_v\det J}` を代入して得る）。:math:`k_c` を臨界波数という。:math:`d` がわずかに :math:`d_c` を超えると、:math:`k_c` の近くの成分だけが成長し始め、波長 :math:`2\pi/k_c` 程度のパターンができる。

パターンの間隔は、拡散係数と反応の速さで決まり、領域の大きさにはよらない（領域が十分に大きければ）。これがチューリングパターンの重要な性質である。:math:`D_u, D_v` を両方とも :math:`s` 倍にすると、:math:`k_c` は :math:`1/\sqrt{s}` 倍になり、パターンの間隔は :math:`\sqrt{s}` 倍になる。反応を速くする（:math:`J` を :math:`\gamma` 倍にする）と、間隔は :math:`1/\sqrt{\gamma}` 倍になる。13 章では、この性質を使って場所によって間隔の異なるパターンを作る。

Schnakenberg モデルでの具体的な計算
-----------------------------------

具体的なモデルで 4 条件を確かめる。9 章で扱う Schnakenberg モデルは

.. math::

   f(u, v) = a - u + u^2 v, \qquad g(u, v) = b - u^2 v

である（:math:`a, b > 0`）。:math:`f + g = a + b - u = 0` から :math:`u^* = a + b`、:math:`g = 0` から :math:`v^* = b/(a+b)^2` を得る。ヤコビ行列は

.. math::

   J = \begin{pmatrix} -1 + 2u^*v^* & (u^*)^2 \\ -2u^*v^* & -(u^*)^2 \end{pmatrix}
     = \begin{pmatrix} \dfrac{b - a}{a + b} & (a+b)^2 \\ -\dfrac{2b}{a+b} & -(a+b)^2 \end{pmatrix}

である。符号のパターンは :math:`b > a` のとき :math:`\begin{pmatrix} + & + \\ - & - \end{pmatrix}` で、基質枯渇型になる。:math:`a = 0.1`、:math:`b = 0.9` とすると :math:`u^* = 1`、:math:`v^* = 0.9` で、

.. math::

   J = \begin{pmatrix} 0.8 & 1 \\ -1.8 & -1 \end{pmatrix}, \qquad \operatorname{tr}J = -0.2, \qquad \det J = -0.8 + 1.8 = 1

となり、条件 (1)・(2) を満たす。:math:`D_u = 1`、:math:`D_v = d` とすると、条件 (3) は :math:`0.8d - 1 > 0`、条件 (4) は

.. math::

   (0.8d - 1)^2 > 4d \quad \Longleftrightarrow \quad 0.64d^2 - 5.6d + 1 > 0

である。2 次方程式 :math:`0.64d^2 - 5.6d + 1 = 0` の解は :math:`d = 0.182` と :math:`d = 8.568` で、条件 (3) も満たすのは大きい方なので、:math:`d_c = 8.568` である。つまり :math:`v` が :math:`u` の 8.6 倍より速く拡散すれば、一様な状態は不安定になる。このときの臨界波数は :math:`k_c^2 = \sqrt{1/8.568} = 0.342` から :math:`k_c = 0.584` で、波長は :math:`2\pi/k_c = 10.8` である。

次の図は、:math:`d` を変えたときの分散関係（固有値の実部の大きい方）である。:math:`d = 4` ではすべての波数で負、:math:`d = d_c` では :math:`k_c` でちょうど 0 に接し、:math:`d = 20, 40` では正になる波数の帯域が現れる。小さい波数で曲線が折れ曲がっているのは、そこで 2 つの固有値が複素共役になり、実部が :math:`\operatorname{tr}A(k)/2` に等しくなるからである。

.. figure:: _generated/ch07_turing/dispersion.png
   :width: 75%

   Schnakenberg モデル（:math:`a = 0.1`、:math:`b = 0.9`、:math:`D_u = 1`）の分散関係

この計算は :download:`turing_analysis.py <../examples/turing_analysis.py>` で行える。成長率を計算する関数は次のとおりである。

.. literalinclude:: ../examples/turing_analysis.py
   :pyobject: growth_rates
   :linenos:

``python turing_analysis.py`` を実行すると、4 条件の判定結果と、最も速く成長する波数が表示される。

.. code-block:: text
   :linenos:

   一様な定常状態: u = 1.000, v = 0.900
   ヤコビ行列:
   [[ 0.8  1. ]
    [-1.8 -1. ]]
   条件 1  tr J = -0.200 < 0: True
   条件 2  det J = 1.000 > 0: True
   条件 3  p = 31.000 > 0: True
   条件 4  p^2 - 4 du dv det J = 801.000 > 0: True
   dv の下限（du = 1）: 8.568
   最も速く成長する波数: k = 0.4205（波長 14.94、成長率 0.4110）


数値計算による確認
------------------

成長率の測定
^^^^^^^^^^^^

線形解析の予測を、数値計算で直接確かめる。1 次元の Schnakenberg モデル（:math:`d = 40`）を、一様な状態に非常に小さな乱れ（振幅 :math:`10^{-6}`）を加えた初期値から計算する。乱れが小さい間は線形の方程式がよく成り立つので、各波数の成分の振幅は :math:`e^{\lambda(k)t}` で変化するはずである。そこで、各時刻の :math:`u` をフーリエ変換し、振幅の対数の傾きから波数ごとの成長率を測った。

.. figure:: _generated/ch07_turing/linear_growth.png
   :width: 75%

   線形解析による成長率（曲線）と、数値計算で測った成長率（点）

測った成長率は、分散関係の曲線とよく一致する。正の成長率を持つ波数の成分だけが増幅され、最も速く成長するのは :math:`k^* \approx 0.42` の成分である。

パターンの形成
^^^^^^^^^^^^^^

乱れの振幅を 0.01 にして、パターンができるまで計算する。次の図の左は、1 次元の計算の時空間図（横軸が位置、縦軸が時間）である。最初は一様に見えるが、:math:`t = 10` 程度から一定の間隔の縞が浮かび上がり、:math:`t = 30` 程度で山の位置がほぼ決まる。右は :math:`t = 100` の :math:`u` と :math:`v` の分布で、基質枯渇型なので :math:`u` の山と :math:`v` の谷が一致している。

.. figure:: _generated/ch07_turing/turing_1d.png
   :width: 100%

   1 次元の Schnakenberg モデル（:math:`d = 40`、長さ 200、周期境界）

次の表は、:math:`d` を変えて長さ 800 の領域で計算し、最終的にできたパターンの山の数から波長を求めた結果である。

.. include:: _generated/ch07_turing/wavelength.inc

パターンの波長は不安定な帯域の中にあり、最も速く成長する波長 :math:`2\pi/k^*` に近い。ただし、:math:`d` が大きいほど、実際の波長は :math:`2\pi/k^*` より長くなる傾向がある。線形解析が予測するのは乱れが小さいときの成長の速さだけで、パターンが大きく育った後には非線形の効果で山の間隔が調整されるからである。最終的な間隔がどう決まるかは、8 章で扱う非線形の問題である。

2 次元のパターン
^^^^^^^^^^^^^^^^

2 次元でも同じ計算をした。次の動画は、一様な状態に小さな乱れを加えた初期値から、斑点のパターンが現れる様子である。

.. video:: _generated/ch07_turing/schnakenberg_2d.mp4
   :width: 384

   2 次元の Schnakenberg モデル（:math:`d = 40`、128 × 128、周期境界、:math:`t = 0` から 150）

最後のパターンを 2 次元のフーリエ変換で調べると、パワーは波数ベクトルの大きさ :math:`|\mathbf{k}| \approx k^*` の円環の上に集中している。パターンの「向き」はさまざまだが、「間隔」は線形解析の予測どおりにそろっている。

.. figure:: _generated/ch07_turing/spectrum.png
   :width: 85%

   2 次元のパターン（左）と、そのパワースペクトル（右）。破線は最も速く成長する波数 :math:`k^*`。

この計算で現れたのは斑点であり、縞ではなかった。線形解析は :math:`|\mathbf{k}|` だけを決め、波数ベクトルの向きは決めない。どの向きの波をどう組み合わせるか（1 方向の波なら縞、3 方向の波の組み合わせなら斑点）は、非線形の項によって決まる。次の 8 章では、この「パターンの選択」の問題を扱う。

サンプルコード
--------------

2 次元の計算は、5 章の ``SpectralSolver`` を使って次のように書ける。

.. code-block:: python
   :linenos:

   from pathlib import Path

   from models import Schnakenberg
   from render import save_image
   from solver import SpectralSolver, random_perturbation

   model = Schnakenberg(a=0.1, b=0.9, du=1.0, dv=40.0)
   u, v = random_perturbation(model.homogeneous_state(), (128, 128), amplitude=0.01, seed=0)
   solver = SpectralSolver(model, (128, 128), dx=1.0, dt=0.05)
   u, v = solver.run(u, v, steps=3000)  # t = 150 まで計算する
   save_image(Path("out/schnakenberg.png"), u, scale=2)

8 行目の ``random_perturbation`` は、一様な定常状態に正規分布の乱れを加えた初期値を作る。10 行目で :math:`\Delta t = 0.05` の 3000 ステップ、つまり :math:`t = 150` まで計算する。
