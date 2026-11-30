進行波
======

反応と拡散を組み合わせると、拡散だけでは起こらない現象が現れる。最初の例が、形を保ったまま一定の速さで進む波（進行波）である。拡散による広がりは 3 章で見たように時間の平方根に比例して遅くなるが、反応が加わると、広がりの先端が一定の速さで進み続ける。本章では 1 種類の物質だけの反応拡散方程式で進行波を調べ、その速さを導いて数値計算で確かめる。

Fisher-KPP 方程式
-----------------

1937 年に Fisher は、有利な遺伝子が集団の中に空間的に広がる様子を、次の方程式で表した。同じ年に Kolmogorov、Petrovsky、Piskunov も同じ形の方程式を詳しく調べたので、Fisher-KPP 方程式と呼ばれる。

.. math::
   :label: eq-fisher

   \frac{\partial u}{\partial t} = D \frac{\partial^2 u}{\partial x^2} + r u (1 - u)

反応項 :math:`ru(1-u)` はロジスティック成長を表す。:math:`u` が小さいうちは :math:`ru` の割合で指数関数的に増え、:math:`u = 1` に近づくと増加が止まる。一様な定常状態は :math:`u = 0` と :math:`u = 1` で、反応項の微分 :math:`r(1 - 2u)` が :math:`u = 0` で正、:math:`u = 1` で負なので、:math:`u = 0` は不安定、:math:`u = 1` は安定である。

左側が :math:`u = 1`、右側が :math:`u = 0` の状態から始めると、境目の付近で :math:`u` の小さい場所が拡散によって少しだけ :math:`u` を受け取り、それが反応で増えて 1 に近づく。これが繰り返されて、:math:`u = 1` の領域が右へ広がっていく。

.. figure:: _generated/ch06_waves/fisher_profiles.png
   :width: 75%

   Fisher-KPP 方程式の解（:math:`D = 1`、:math:`r = 1`）。波面は形を保ったまま右へ進む。

進行波解と波の速さ
------------------

進行波座標への変換
^^^^^^^^^^^^^^^^^^

形を保って速さ :math:`c` で進む解を、:math:`u(x, t) = U(z)`、:math:`z = x - ct` とおいて探す。:math:`\partial u/\partial t = -cU'`、:math:`\partial^2 u/\partial x^2 = U''` なので（:math:`'` は :math:`z` での微分）、式 :eq:`eq-fisher` は常微分方程式

.. math::
   :label: eq-fisher-tw

   D U'' + c U' + r U (1 - U) = 0

になる。求めたいのは、:math:`U(-\infty) = 1`、:math:`U(+\infty) = 0` を満たし、:math:`0 \le U \le 1` の解である。

最小の速さの導出
^^^^^^^^^^^^^^^^

波面の先端（:math:`z` が大きく :math:`U` が 0 に近い部分）では、:math:`U^2` の項は :math:`U` に比べて無視できる。式 :eq:`eq-fisher-tw` を線形化すると

.. math::

   D U'' + c U' + r U = 0

となる。:math:`U = e^{\mu z}` を代入すると、:math:`\mu` は 2 次方程式 :math:`D\mu^2 + c\mu + r = 0` の解で、

.. math::

   \mu = \frac{-c \pm \sqrt{c^2 - 4Dr}}{2D}

である。:math:`c^2 < 4Dr` なら :math:`\mu` は複素数になり、:math:`U` は :math:`e^{\operatorname{Re}\mu\, z}\cos(\operatorname{Im}\mu\, z)` のように 0 の周りで振動しながら減衰する。これは :math:`U` が負の値をとることを意味し、濃度や個体数としては不適切である。したがって、意味のある進行波が存在するには

.. math::
   :label: eq-fisher-speed

   c \ge c^* = 2\sqrt{Dr}

でなければならない。:math:`c \ge c^*` のどの速さでも進行波解は存在するが、初期値が前方で十分速く 0 になる場合（本章の計算のように、ある位置から先が 0 の初期値）には、波は最小の速さ :math:`c^*` で進むことが知られている（Kolmogorov・Petrovsky・Piskunov の定理）。

速さが :math:`\sqrt{D}` と :math:`\sqrt{r}` の積で決まることは、次元の考察からも理解できる。反応の時間スケールは :math:`1/r`、その間に拡散で広がる距離は :math:`\sqrt{D/r}` 程度なので、速さはおよそ :math:`\sqrt{D/r} \times r = \sqrt{Dr}` になる。

数値計算による確認
^^^^^^^^^^^^^^^^^^

:download:`fisher_kpp.py <../examples/fisher_kpp.py>` で、いくつかの :math:`D, r` について波面（:math:`u = 0.5` となる位置）の速さを測った結果を次の表に示す。

.. include:: _generated/ch06_waves/fisher_speed.inc

測定値は理論値より 1〜3 % ほど小さく、時間が経つほど理論値に近づく。これは数値誤差ではなく、Fisher-KPP 方程式の性質である。Bramson は、波面の位置が

.. math::

   x_{\text{front}}(t) \approx c^* t - \frac{3}{2}\sqrt{\frac{D}{r}} \ln t + \text{定数}

のように振る舞い、速さが :math:`c^* - 3\sqrt{D/r}/(2t)` のようにゆっくりとしか :math:`c^*` に近づかないことを示した。次の図の右側は、測った瞬間の速さと、この補正を加えた式（点線）を比べたものである。

.. figure:: _generated/ch06_waves/fisher_speed.png
   :width: 100%

   波面の位置（左）と速さ（右）。右の破線は理論値 :math:`c^* = 2\sqrt{Dr}`、点線は Bramson の補正を加えた式。

Fisher-KPP 方程式の進行波は、波面の先端（:math:`u` がほぼ 0 の部分）の線形な振る舞いだけで速さが決まる。このような波を「引っ張られる波（pulled front）」という。

双安定な系の進行波
------------------

反応項を 3 次式に変えた次の方程式を考える。

.. math::
   :label: eq-bistable

   \frac{\partial u}{\partial t} = D \frac{\partial^2 u}{\partial x^2} + r u (1 - u)(u - a), \qquad 0 < a < 1

反応項の微分は :math:`u = 0` で :math:`-ra < 0`、:math:`u = 1` で :math:`-r(1 - a) < 0`、:math:`u = a` で :math:`ra(1 - a) > 0` である。つまり :math:`u = 0` と :math:`u = 1` の両方が安定で（双安定）、:math:`u = a` は不安定なしきい値である。:math:`u` がしきい値 :math:`a` を超えると 1 へ、下回ると 0 へ向かう。この方程式は、11 章の興奮系の基礎にもなる。

波の向き
^^^^^^^^

双安定な系では、:math:`u = 0` と :math:`u = 1` のどちらの領域が広がるかが問題になる。進行波 :math:`U(z)` の方程式

.. math::

   D U'' + c U' + f(U) = 0, \qquad f(U) = rU(1 - U)(U - a)

に :math:`U'` を掛けて :math:`z` について :math:`-\infty` から :math:`\infty` まで積分する。:math:`DU''U' = (D/2)(U'^2)'` で、両端では :math:`U' = 0` なので、この項の積分は 0 である。また :math:`\int f(U)U'\,dz` は、:math:`U` が 1 から 0 まで変わる置換積分なので :math:`-\int_0^1 f(u)\,du` になる。したがって

.. math::

   c \int_{-\infty}^{\infty} U'^2\, dz = \int_0^1 f(u)\, du = r\int_0^1 u(1-u)(u-a)\,du = \frac{r(1 - 2a)}{12}

となる。左辺の積分は正なので、:math:`c` の符号は :math:`1 - 2a` の符号と一致する。:math:`a < 1/2` なら :math:`c > 0` で :math:`u = 1` の領域が広がり、:math:`a > 1/2` なら :math:`u = 0` の領域が広がる。

厳密解
^^^^^^

この方程式には厳密な進行波解がある。:math:`U = 1/(1 + e^{\kappa z})`\ （:math:`\kappa > 0`）とおくと、:math:`U' = -\kappa U(1 - U)`、:math:`U'' = \kappa^2 U(1 - U)(1 - 2U)` なので、進行波の方程式は

.. math::

   U(1 - U)\left[D\kappa^2(1 - 2U) - c\kappa + r(U - a)\right] = 0

となる。角括弧の中が :math:`U` によらず 0 になるには、:math:`U` の係数と定数項がそれぞれ 0 であればよい。

.. math::

   -2D\kappa^2 + r = 0, \qquad D\kappa^2 - c\kappa - ra = 0

1 つ目の式から :math:`\kappa = \sqrt{r/(2D)}`、これを 2 つ目の式に代入して

.. math::
   :label: eq-bistable-speed

   c = \frac{D\kappa^2 - ra}{\kappa} = \frac{r/2 - ra}{\sqrt{r/(2D)}} = \sqrt{2Dr}\left(\frac{1}{2} - a\right)

を得る。前節の符号の議論とも一致している。Fisher-KPP 方程式と違って、この速さは先端の線形化だけでは求められず、波面全体の非線形な形で決まる。

.. include:: _generated/ch06_waves/bistable_speed.inc

数値計算の測定値と理論値の差は 0.001 程度である。

.. figure:: _generated/ch06_waves/bistable.png
   :width: 100%

   双安定な系の進行波（:math:`D = 1`、:math:`r = 1`）。左: :math:`a = 0.2` では右へ、:math:`a = 0.7` では左へ進む。右: 波の速さの理論値と測定値。

2 次元での波面
--------------

2 次元でも、波面はその法線の方向にほぼ一定の速さで進む。次の図は、花びらのような形の初期領域から始めた 2 次元の Fisher-KPP 方程式の解である。初期の形の凹凸は、時間が経つとしだいに目立たなくなり、波面は円に近づく。波面の各点が法線方向に同じ速さで進むと、へこんだ部分では周囲から進んできた波面がぶつかって埋まり、突き出た部分は相対的に小さくなるからである。

.. figure:: _generated/ch06_waves/front_2d.png
   :width: 100%

   2 次元の Fisher-KPP 方程式（:math:`D = 1`、:math:`r = 1`、ノイマン境界）

厳密には、曲がった波面の速さは曲率によって変わる。双安定な系や 11 章の興奮系では、2 次元の波面の法線方向の速さはおよそ :math:`c - D\kappa_c`\ （:math:`\kappa_c` は波面の曲率で、外側に凸なら正）になる。外側に凸な波面ほど遅く、曲率が大きすぎる小さな種は広がれない。これは、11 章で見る興奮系で、波を起こすには一定以上の大きさの刺激が必要になる理由の 1 つである。

サンプルコード
--------------

:download:`fisher_kpp.py <../examples/fisher_kpp.py>` の計算部分は次のとおりである。``threshold`` を指定すると双安定な系を解く。

.. literalinclude:: ../examples/fisher_kpp.py
   :pyobject: simulate
   :linenos:

波面の位置は、:math:`u` が 0.5 を横切る位置を隣り合う 2 つの格子点の間で線形補間して求める。

.. literalinclude:: ../examples/fisher_kpp.py
   :pyobject: front_position
   :linenos:
