反応
====

本章では、反応拡散系のもう一方の要素である反応を、拡散と切り離して調べる。拡散がなければ、各場所の濃度は隣の場所と無関係に変化し、常微分方程式に従う。ここで導く「平衡点の安定性」の判定方法は、7 章のチューリング不安定性の解析でそのまま使う。

反応速度論
----------

質量作用の法則
^^^^^^^^^^^^^^

化学反応の速さ（単位時間・単位体積あたりに反応する量）は、反応に関わる分子が出会う頻度に比例する。分子が十分に多く、よく混ざっているとすれば、出会う頻度は各物質の濃度の積に比例する。これを質量作用の法則という。たとえば反応 :math:`\mathrm{A} + \mathrm{B} \to \mathrm{C}` の速さは :math:`k[\mathrm{A}][\mathrm{B}]` である（:math:`k` は速度定数、:math:`[\cdot]` は濃度）。

反応式の左辺に同じ物質が 2 つあれば、その濃度の 2 乗が現れる。本書で特に重要なのは、生成物が自分自身の生成を促進する自己触媒反応である。たとえば

.. math::

   \mathrm{U} + 2\mathrm{V} \to 3\mathrm{V}

では、V が 2 分子あると U を V に変える。反応の速さは :math:`k u v^2`\ （:math:`u = [\mathrm{U}]`、:math:`v = [\mathrm{V}]`）で、V が多いほど V が速く増える。10 章の Gray-Scott モデルはこの反応を含む。同じ形の項 :math:`u^2 v` は、9 章の Schnakenberg モデルや Brusselator にも現れる。

反応項を常微分方程式として扱う
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

2 種類の物質の濃度 :math:`u, v` が反応だけで変化するとき、その変化は

.. math::
   :label: eq-ode

   \frac{du}{dt} = f(u, v), \qquad \frac{dv}{dt} = g(u, v)

と書ける。反応拡散系 :eq:`eq-rd` から拡散項を除いたもの、あるいは濃度が空間的に一様な場合の反応拡散系がこれに当たる。式 :eq:`eq-ode` の解は、:math:`(u, v)` 平面（相平面）上の曲線（軌道）として表せる。

平衡点と線形化
--------------

:math:`f(u^*, v^*) = 0` かつ :math:`g(u^*, v^*) = 0` となる点 :math:`(u^*, v^*)` を平衡点（定常状態）という。平衡点では濃度が変化しない。問題は、平衡点から少しずれたときに元に戻るか（安定）、離れていくか（不安定）である。

平衡点からのずれを :math:`\delta u = u - u^*`、:math:`\delta v = v - v^*` とし、:math:`f` を平衡点の周りでテイラー展開する。

.. math::

   f(u^* + \delta u, v^* + \delta v) = \underbrace{f(u^*, v^*)}_{=0} + f_u \, \delta u + f_v \, \delta v + O(\delta^2)

ここで :math:`f_u = \partial f/\partial u` などは平衡点での値である。:math:`g` も同様に展開し、2 次以上の項を無視すると、ずれは線形の方程式

.. math::
   :label: eq-linearized

   \frac{d}{dt}\begin{pmatrix} \delta u \\ \delta v \end{pmatrix} = J \begin{pmatrix} \delta u \\ \delta v \end{pmatrix}, \qquad
   J = \begin{pmatrix} f_u & f_v \\ g_u & g_v \end{pmatrix}

に従う。:math:`J` をヤコビ行列という。ずれが十分に小さい間は、平衡点の安定性はこの線形の方程式で決まる。

固有値による安定性の判定
^^^^^^^^^^^^^^^^^^^^^^^^

式 :eq:`eq-linearized` の解を :math:`(\delta u, \delta v) = \mathbf{e}\, e^{\lambda t}` の形で探すと、:math:`J\mathbf{e} = \lambda\mathbf{e}` となる。つまり :math:`\lambda` は :math:`J` の固有値、:math:`\mathbf{e}` は固有ベクトルである。一般の解は 2 つの固有値 :math:`\lambda_1, \lambda_2` に対応する解の重ね合わせになるので、ずれが時間とともに 0 に近づく（平衡点が安定である）のは、2 つの固有値の実部がどちらも負のときである。

2 × 2 行列の固有値は、特性方程式

.. math::

   \det(J - \lambda I) = (f_u - \lambda)(g_v - \lambda) - f_v g_u = \lambda^2 - \tau \lambda + \Delta = 0

の解である。ここで :math:`\tau = \operatorname{tr} J = f_u + g_v`\ （トレース）、:math:`\Delta = \det J = f_u g_v - f_v g_u`\ （行列式）とおいた。解の公式から

.. math::
   :label: eq-eigen

   \lambda = \frac{\tau}{2} \pm \sqrt{\frac{\tau^2}{4} - \Delta}

となる。2 つの解について :math:`\lambda_1 + \lambda_2 = \tau`、:math:`\lambda_1 \lambda_2 = \Delta` が成り立つ（解と係数の関係）。これを使って場合分けする。

* :math:`\Delta < 0` のとき、根号の中は正で、2 つの実数解の積が負なので、一方は正、他方は負である。正の固有値の方向にずれが増大するので不安定である。このような平衡点を鞍点という。
* :math:`\Delta > 0` かつ :math:`\tau^2 \ge 4\Delta` のとき、2 つの実数解の積は正なので同符号であり、和 :math:`\tau` の符号と一致する。:math:`\tau < 0` なら安定、:math:`\tau > 0` なら不安定である。このような平衡点を結節点という。
* :math:`\Delta > 0` かつ :math:`\tau^2 < 4\Delta` のとき、2 つの解は共役な複素数で、実部はどちらも :math:`\tau/2` である。ずれは回転しながら、:math:`\tau < 0` なら減衰し、:math:`\tau > 0` なら増大する。このような平衡点を渦状点という。

まとめると、平衡点が安定であるための必要十分条件は

.. math::
   :label: eq-stability

   \tau = f_u + g_v < 0 \quad \text{かつ} \quad \Delta = f_u g_v - f_v g_u > 0

である。この 2 つの条件は、7 章のチューリング不安定化の 4 条件のうちの 2 つになる。

.. figure:: _generated/ch04_reaction/trace_det.png
   :width: 65%

   トレースと行列式による平衡点の分類。緑色の領域が安定。

.. figure:: _generated/ch04_reaction/phase_portraits.png
   :width: 100%

   線形な系 :math:`d\mathbf{x}/dt = A\mathbf{x}` の相平面図の例

相平面とヌルクライン
--------------------

非線形な系 :eq:`eq-ode` の振る舞いを相平面上で調べるには、ヌルクラインが便利である。:math:`f(u, v) = 0` となる曲線を :math:`u` のヌルクライン、:math:`g(u, v) = 0` となる曲線を :math:`v` のヌルクラインという。:math:`u` のヌルクラインの上では :math:`du/dt = 0` なので、軌道はそこを縦（:math:`v` 方向）に横切る。:math:`v` のヌルクラインの上では軌道は横に横切る。2 本のヌルクラインの交点が平衡点である。

例として、Brusselator と呼ばれる反応を調べる。これは Prigogine と Lefever が提案した仮想的な化学反応

.. math::

   \mathrm{A} \to \mathrm{X}, \quad 2\mathrm{X} + \mathrm{Y} \to 3\mathrm{X}, \quad \mathrm{B} + \mathrm{X} \to \mathrm{Y} + \mathrm{D}, \quad \mathrm{X} \to \mathrm{E}

で、A と B の濃度を一定に保つと、X と Y の濃度 :math:`u, v` は適当に単位をとって

.. math::
   :label: eq-brusselator-ode

   \frac{du}{dt} = a - (b + 1)u + u^2 v, \qquad \frac{dv}{dt} = bu - u^2 v

に従う（:math:`a, b` は A、B の濃度に比例する正の定数）。右辺を 0 とおくと、2 つ目の式から :math:`uv = b`\ （:math:`u \ne 0` のとき）、これを 1 つ目の式に代入して :math:`a - (b+1)u + bu = a - u = 0` となるので、平衡点はただ 1 つ :math:`(u^*, v^*) = (a, b/a)` である。平衡点では :math:`u^*v^* = b`、:math:`(u^*)^2 = a^2` なので、ヤコビ行列は

.. math::

   J = \begin{pmatrix} -(b+1) + 2u^*v^* & (u^*)^2 \\ b - 2u^*v^* & -(u^*)^2 \end{pmatrix}
     = \begin{pmatrix} b - 1 & a^2 \\ -b & -a^2 \end{pmatrix}

となる。:math:`\Delta = -(b-1)a^2 + a^2 b = a^2 > 0` なので鞍点にはならず、安定性はトレース :math:`\tau = b - 1 - a^2` の符号だけで決まる。

* :math:`b < 1 + a^2` なら :math:`\tau < 0` で、平衡点は安定である。
* :math:`b > 1 + a^2` なら :math:`\tau > 0` で、平衡点は不安定である。

:math:`a = 1` として、:math:`b = 1.5`\ （安定）と :math:`b = 2.5`\ （不安定）の相平面図を次に示す。赤と緑の曲線がヌルクライン、青の曲線が 4 つの初期値から出発した軌道である。:math:`b = 1.5` ではすべての軌道が平衡点（黒い点）に渦を巻きながら吸い込まれる。:math:`b = 2.5` では平衡点の近くから出発した軌道も遠くから出発した軌道も、平衡点を囲む 1 本の閉曲線に近づく。

.. figure:: _generated/ch04_reaction/brusselator_phase.png
   :width: 100%

   Brusselator の相平面図（:math:`a = 1`）

.. figure:: _generated/ch04_reaction/brusselator_time.png
   :width: 100%

   :math:`u, v` の時間変化（:math:`a = 1`）

ホップ分岐とリミットサイクル
----------------------------

:math:`b = 2.5` で現れた閉曲線をリミットサイクルという。リミットサイクルの上では、濃度が一定の周期で振動し続ける。近くの軌道がリミットサイクルに引き寄せられるので、この振動は初期値によらず、乱れを加えても元に戻る。BZ 反応の色の周期的な変化は、このような振動の例である。

Brusselator では、:math:`b` を大きくしていくと :math:`b = 1 + a^2` でトレースが 0 になり、2 つの複素共役な固有値 :math:`\lambda = \tau/2 \pm i\sqrt{\Delta - \tau^2/4}` が、虚軸を左から右へ同時に横切る。このとき安定な平衡点が不安定になり、その周りに小さなリミットサイクルが生まれる。パラメータの変化によって振る舞いの質が変わることを分岐といい、特にこの型の分岐をホップ分岐という。ホップ分岐の直後の振動の周期は、およそ :math:`2\pi/\sqrt{\Delta} = 2\pi/a` である。

ホップ分岐では、空間的に一様なまま全体が振動を始める。これに対して 7 章で扱うチューリング不安定性では、一様な状態が空間的に周期的な模様へと変わる。9 章では、Brusselator で 2 つの不安定性がどのように競合するかを調べる。

サンプルコード
--------------

:download:`reaction_ode.py <../examples/reaction_ode.py>` は、反応項だけの常微分方程式を SciPy の ``solve_ivp`` で解く。``solve_ivp`` は、刻み幅を自動で調整する 4 次・5 次のルンゲ・クッタ法（RK45）を既定で使う。

.. literalinclude:: ../examples/reaction_ode.py
   :pyobject: integrate
   :linenos:

モデルの反応項 ``model.reaction`` は配列を受け取るように作ってあるので、内側の関数 ``rhs`` では長さ 1 の配列 ``y[0:1]`` を渡している。平衡点の分類は、式 :eq:`eq-eigen` の場合分けをそのまま書いた次の関数で行う。

.. literalinclude:: ../examples/reaction_ode.py
   :pyobject: classify
   :linenos:

``python reaction_ode.py`` を実行すると、:math:`b = 1.5` と :math:`b = 2.5` について平衡点の固有値と種類、および十分に時間が経った後の振動の振れ幅が表示される。
