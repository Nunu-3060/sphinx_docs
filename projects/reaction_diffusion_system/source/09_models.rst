代表的なモデル
==============

本章では、反応拡散系のパターン形成の研究でよく使われる 5 つのモデルを紹介する。いずれも 2 種類の物質の濃度 :math:`u, v` についての方程式

.. math::

   \frac{\partial u}{\partial t} = D_u\nabla^2 u + f(u, v), \qquad \frac{\partial v}{\partial t} = D_v\nabla^2 v + g(u, v)

の形をしており、反応項 :math:`f, g` だけが異なる。各モデルについて、一様な定常状態とヤコビ行列を求め、7 章の 4 条件を当てはめる。

.. figure:: _generated/ch09_models/gallery.png
   :width: 100%

   5 つのモデルが作るパターン（Gray-Scott は :math:`v`、他は :math:`u` を表示）

.. list-table:: 本章で扱うモデル
   :header-rows: 1
   :widths: 20 40 15 25

   * - モデル
     - 反応項 :math:`f, g`
     - 型
     - 主なパターン
   * - Schnakenberg
     - :math:`a - u + u^2v`、:math:`b - u^2v`
     - 基質枯渇型
     - 斑点
   * - Brusselator
     - :math:`a - (b+1)u + u^2v`、:math:`bu - u^2v`
     - 基質枯渇型
     - 縞・斑点、振動
   * - Gierer-Meinhardt
     - :math:`u^2/v - \mu u`、:math:`u^2 - \nu v`
     - 活性因子・抑制因子型
     - 斑点（飽和を入れると縞）
   * - Gray-Scott
     - :math:`-uv^2 + F(1-u)`、:math:`uv^2 - (F+k)v`
     - 基質枯渇型
     - 多様（10 章）
   * - FitzHugh-Nagumo 型
     - :math:`u - u^3 - v`、:math:`\epsilon(u - a_1v - a_0)`
     - 活性因子・抑制因子型
     - 縞・迷路

無次元化
--------

化学反応のモデルは、もともと速度定数や拡散係数など、単位を持つ多くのパラメータを含む。変数の単位を適切に選び直して、パラメータの数を減らすことを無次元化という。Schnakenberg モデルを例に、その手順を示す。

Schnakenberg は、次の仮想的な化学反応を考えた。

.. math::

   \mathrm{A} \underset{k_{-1}}{\overset{k_1}{\rightleftharpoons}} \mathrm{X}, \qquad
   \mathrm{B} \xrightarrow{k_2} \mathrm{Y}, \qquad
   2\mathrm{X} + \mathrm{Y} \xrightarrow{k_3} 3\mathrm{X}

A と B の濃度 :math:`A, B` を一定とし、X と Y の濃度を :math:`X, Y` とすると、質量作用の法則から

.. math::

   \frac{\partial X}{\partial t} &= D_X\nabla^2 X + k_1 A - k_{-1}X + k_3 X^2 Y \\
   \frac{\partial Y}{\partial t} &= D_Y\nabla^2 Y + k_2 B - k_3 X^2 Y

を得る。パラメータは :math:`k_1A, k_{-1}, k_2B, k_3, D_X, D_Y` の 6 つである。ここで、濃度・時間・長さの単位をそれぞれ :math:`C, T, L` として、:math:`X = Cu`、:math:`Y = Cv`、:math:`t = T\tau`、:math:`\mathbf{x} = L\boldsymbol{\xi}` と置き換える。1 つ目の式は

.. math::

   \frac{C}{T}\frac{\partial u}{\partial \tau} = \frac{D_X C}{L^2}\nabla_\xi^2 u + k_1A - k_{-1}Cu + k_3C^3u^2v

となる。両辺を :math:`k_{-1}C` で割ると

.. math::

   \frac{1}{k_{-1}T}\frac{\partial u}{\partial \tau} = \frac{D_X}{k_{-1}L^2}\nabla_\xi^2 u + \frac{k_1A}{k_{-1}C} - u + \frac{k_3C^2}{k_{-1}}u^2v

である。そこで、係数が 1 になるように単位を選ぶ。

.. math::

   T = \frac{1}{k_{-1}}, \qquad C = \sqrt{\frac{k_{-1}}{k_3}}, \qquad L = \sqrt{\frac{D_X}{k_{-1}}}

すると、2 つ目の式も同じように変形でき、無次元化された方程式

.. math::

   \frac{\partial u}{\partial \tau} = \nabla^2 u + a - u + u^2v, \qquad
   \frac{\partial v}{\partial \tau} = d\,\nabla^2 v + b - u^2v

を得る。ここで

.. math::

   a = \frac{k_1A}{k_{-1}C}, \qquad b = \frac{k_2B}{k_{-1}C}, \qquad d = \frac{D_Y}{D_X}

である。6 つのパラメータが 3 つ（:math:`a, b, d`）にまとまった。パターンの形はこの 3 つだけで決まり、残りは濃度・時間・長さの単位を決めるだけである。たとえば、パターンの実際の間隔は、無次元の間隔に :math:`L = \sqrt{D_X/k_{-1}}` を掛けたものになる。本書の Schnakenberg モデルの式（7 章）は、この無次元化された形で :math:`D_u = 1`、:math:`D_v = d` としたものである。

Schnakenberg モデル
-------------------

前節の無次元化された方程式で、反応項は

.. math::

   f(u, v) = a - u + u^2v, \qquad g(u, v) = b - u^2v

である。7 章で求めたように、一様な定常状態は :math:`(u^*, v^*) = (a + b, b/(a+b)^2)` で、:math:`b > a` のとき基質枯渇型になる。本書では :math:`a = 0.1`、:math:`b = 0.9`、:math:`d = 40` を使う。

自己触媒反応 :math:`2\mathrm{X} + \mathrm{Y} \to 3\mathrm{X}` で、X（:math:`u`）は Y（:math:`v`）を消費して増える。X が多い場所では Y が使い尽くされて X の増加が止まり、周囲から拡散してくる Y で山が維持される。拡散の速い Y が周囲に供給されないと X は増えられないので、X の山どうしは Y を奪い合い、一定の間隔を保つ。

サンプルコードでは、モデルを次のようなクラスで表す。``reaction`` は反応項を、``homogeneous_state`` と ``jacobian`` は線形解析に必要な量を計算する。

.. literalinclude:: ../examples/models.py
   :pyobject: Schnakenberg
   :linenos:

Brusselator
-----------

4 章で扱った Brusselator に拡散を加えたものである。

.. math::

   f(u, v) = a - (b + 1)u + u^2v, \qquad g(u, v) = bu - u^2v

4 章で求めたように、一様な定常状態は :math:`(a, b/a)`、ヤコビ行列は

.. math::

   J = \begin{pmatrix} b - 1 & a^2 \\ -b & -a^2 \end{pmatrix}

で、:math:`b > 1` のとき基質枯渇型の符号になる。このモデルは、ホップ分岐とチューリング不安定性の両方を起こしうるのが特徴である。

**ホップ分岐。** 4 章で見たように、:math:`\operatorname{tr}J = b - 1 - a^2 > 0`、つまり :math:`b > 1 + a^2` で一様な状態が振動的に不安定になる。

**チューリング不安定性。** 7 章の条件 (3)・(4) に当てはめる。:math:`\eta = \sqrt{D_u/D_v}` とおく。:math:`\det J = a^2` なので、条件 (4) は

.. math::

   \left(D_v(b-1) - D_ua^2\right)^2 > 4D_uD_va^2

である。条件 (3) から左辺の括弧の中は正なので、両辺の平方根をとり :math:`D_v` で割ると

.. math::

   b - 1 - \eta^2a^2 > 2\eta a \quad \Longleftrightarrow \quad b > (1 + \eta a)^2

を得る。この不等式が成り立てば条件 (3) も成り立つ。条件 (1) は :math:`b < 1 + a^2` である。

2 つの境界 :math:`b = 1 + a^2`\ （ホップ）と :math:`b = (1 + \eta a)^2`\ （チューリング）の大小関係は :math:`a` によって変わる。:math:`\eta < 1` なら、:math:`a` が大きいほどチューリングの境界の方が低くなる。具体的には、:math:`(1 + \eta a)^2 < 1 + a^2` は :math:`a > 2\eta/(1 - \eta^2)` と同値で、:math:`D_u = 2`、:math:`D_v = 16`\ （:math:`\eta \approx 0.354`）ではおよそ :math:`a > 0.81` である。このとき、:math:`b` を大きくしていくとまずチューリング不安定性が起こる。:math:`a` が小さいと、ホップ分岐が先に起こる。

次の図は、:math:`D_u = 2`、:math:`D_v = 16` で 3 つの場合を計算したものである。「ホップのみ」では、静止したパターンはできず、中央の点の :math:`u` が周期的に鋭く立ち上がる振動が続く（右上のグラフの青い線）。この場合も空間的に完全に一様にはならず、ゆっくり変化する大きな濃淡が残っている。「チューリングのみ」では縞のパターンが、「両方」では斑点のパターンができ、どちらも振動は見られない。2 つの不安定性が同時に起こる場合に、どちらの性質が現れるか、あるいは振動するパターンになるかは、パラメータによって異なる。

.. figure:: _generated/ch09_models/brusselator_regions.png
   :width: 100%

   Brusselator のホップ分岐とチューリング不安定性（:math:`D_u = 2`、:math:`D_v = 16`）

Gierer-Meinhardt モデル
-----------------------

Gierer と Meinhardt が 1972 年に提案した、活性因子・抑制因子型の代表的なモデルである。ヒドラ（淡水に住む小さな動物）の頭部が再生する位置が決まる仕組みを説明するために考えられた。

.. math::

   f(u, v) = \frac{u^2}{v} - \mu u, \qquad g(u, v) = u^2 - \nu v

活性因子 :math:`u` は自分自身の 2 乗に比例して作られ、その生成は抑制因子 :math:`v` によって妨げられる（:math:`v` で割る）。抑制因子は活性因子によって作られる。:math:`\mu, \nu` はそれぞれの分解の速さである（式を簡単にするため、生成の速さの係数は 1 とした）。

:math:`g = 0` から :math:`v = u^2/\nu`、これを :math:`f = 0` に代入して :math:`\nu - \mu u = 0` なので、一様な定常状態は

.. math::

   u^* = \frac{\nu}{\mu}, \qquad v^* = \frac{\nu}{\mu^2}

である。:math:`u^*/v^* = \mu` を使うと、ヤコビ行列は

.. math::

   J = \begin{pmatrix} 2u^*/v^* - \mu & -(u^*/v^*)^2 \\ 2u^* & -\nu \end{pmatrix}
     = \begin{pmatrix} \mu & -\mu^2 \\ 2\nu/\mu & -\nu \end{pmatrix}

となる。符号のパターンは :math:`\begin{pmatrix} + & - \\ + & - \end{pmatrix}` で、活性因子・抑制因子型である。:math:`\operatorname{tr}J = \mu - \nu`、:math:`\det J = -\mu\nu + 2\mu\nu = \mu\nu > 0` なので、条件 (1) は :math:`\nu > \mu`\ （抑制因子の方が速く分解する）である。条件 (3)・(4) は

.. math::

   D_v\mu - D_u\nu > 0, \qquad (D_v\mu - D_u\nu)^2 > 4D_uD_v\mu\nu

となる。本書では :math:`\mu = 1`、:math:`\nu = 1.5`、:math:`D_u = 1`、:math:`D_v = 30` を使う。:math:`D_u = 1`、:math:`\mu = 1` のとき条件 (4) は :math:`D_v^2 - 6\nu D_v + \nu^2 > 0`、つまり :math:`D_v > (3 + 2\sqrt{2})\nu \approx 5.83\nu = 8.74` で、:math:`D_v = 30` はこれを満たす。

Gierer-Meinhardt モデルには、次のような拡張がよく使われる。

* **基礎生成。** 活性因子が場所によらず少しずつ作られる項 :math:`\rho_0` を :math:`f` に加える。山と山の間が離れすぎると、そこで新しい山が生まれやすくなる（13 章）。
* **飽和。** :math:`u^2/v` を :math:`u^2/(v(1 + \kappa u^2))` に置き換えると、活性因子が多くなると自己活性化が頭打ちになる。8 章で見たように、これによって斑点ではなく縞が現れるようになる。

サンプルコードの ``GiererMeinhardt`` クラスは、どちらの拡張も扱える。一様な定常状態は、:math:`v = u^2/\nu` を :math:`f = 0` に代入した 3 次方程式を ``np.roots`` で解いて求める。

Gray-Scott モデル
-----------------

Gray と Scott が、連続的に原料を供給する反応槽の中の自己触媒反応

.. math::

   \mathrm{U} + 2\mathrm{V} \to 3\mathrm{V}, \qquad \mathrm{V} \to \mathrm{P}

を表すモデルとして調べたものである。

.. math::

   f(u, v) = -uv^2 + F(1 - u), \qquad g(u, v) = uv^2 - (F + k)v

:math:`F` は原料 U の供給（と、反応槽からの流出）の速さ、:math:`k` は V が反応しない物質 P に変わる速さである。:math:`F(1-u)` は U を濃度 1 の状態へ戻そうとする項で、:math:`-(F+k)v` は V の流出と分解を表す。:math:`(u, v) = (1, 0)` はどんな :math:`F, k` でも安定な一様な定常状態であり、V の「種」がなければ何も起こらない。

このモデルは、拡散係数の比が 2 程度と小さいにもかかわらず、パラメータによって斑点、縞、迷路、自己複製する斑点、波、カオスなど非常に多様なパターンを示す。その多くはチューリング不安定性ではなく、種から広がる波や、局在した構造の分裂によって生じる。10 章で詳しく観察する。

FitzHugh-Nagumo 型のモデル
--------------------------

FitzHugh と南雲らのモデルは、もともと神経の興奮を表すために作られた（11 章）。拡散係数と反応のパラメータを適切に選ぶと、チューリングパターンを作るモデルにもなる。本書では次の形を使う。

.. math::

   f(u, v) = u - u^3 - v, \qquad g(u, v) = \epsilon(u - a_1v - a_0)

:math:`a_0 = 0` のとき、:math:`(u^*, v^*) = (0, 0)` は一様な定常状態で、ヤコビ行列は

.. math::

   J = \begin{pmatrix} 1 & -1 \\ \epsilon & -\epsilon a_1 \end{pmatrix}

である。:math:`\operatorname{tr}J = 1 - \epsilon a_1`、:math:`\det J = \epsilon(1 - a_1)` なので、条件 (1)・(2) は :math:`\epsilon a_1 > 1` かつ :math:`a_1 < 1` である。本書では :math:`\epsilon = 4`、:math:`a_1 = 0.5` とする（:math:`\operatorname{tr}J = -1`、:math:`\det J = 2`）。:math:`D_u = 1` とすると、条件 (3) は :math:`D_v - 2 > 0`、条件 (4) は :math:`(D_v - 2)^2 > 8D_v`、つまり :math:`D_v^2 - 12D_v + 4 > 0` で、:math:`D_v > 6 + 4\sqrt{2} \approx 11.7` である。本書では :math:`D_v = 20` を使う。

8 章で説明したように、:math:`a_0 = 0` のこのモデルは :math:`(u, v) \to (-u, -v)` の対称性を持つので、斑点ではなく縞（迷路）を作る。:math:`a_0 \ne 0` にすると対称性が破れ、斑点も現れるようになる。

モデルの比較
------------

5 つのモデルの性質を次の表にまとめる。

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 40

   * - モデル
     - 本書のパラメータ
     - 一様な定常状態
     - 特徴
   * - Schnakenberg
     - :math:`a = 0.1, b = 0.9, d = 40`
     - :math:`(1, 0.9)`
     - 解析が最も簡単。7 章の例
   * - Brusselator
     - :math:`a = 4.5, b = 7.5, D_u = 2, D_v = 16`
     - :math:`(4.5, 1.67)`
     - ホップ分岐とチューリング不安定性が競合する
   * - Gierer-Meinhardt
     - :math:`\mu = 1, \nu = 1.5, D_u = 1, D_v = 30`
     - :math:`(1.5, 1.5)`
     - 活性因子・抑制因子型の代表。生物学で多く使われる
   * - Gray-Scott
     - :math:`D_u = 0.2, D_v = 0.1`、:math:`F, k` はさまざま
     - :math:`(1, 0)` ほか
     - 拡散係数の比が小さくても多様なパターン
   * - FitzHugh-Nagumo 型
     - :math:`\epsilon = 4, a_1 = 0.5, D_u = 1, D_v = 20`
     - :math:`(0, 0)`
     - 対称性があり縞を作る。興奮系にもなる

付録 B に、本書で使ったパラメータを章ごとにまとめた。
