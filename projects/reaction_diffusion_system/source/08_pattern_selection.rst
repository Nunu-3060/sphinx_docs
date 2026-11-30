パターンの選択
==============

7 章の線形解析で分かるのは、どの波数の成分が成長し始めるかである。しかし、7 章の最後で見たように、同じ波数の成分の組み合わせ方には自由度がある。1 方向の波だけなら縞、3 方向の波を組み合わせれば斑点（六方格子）になる。どちらが現れるかは線形解析では決まらず、非線形の項によって決まる。本章では、この「パターンの選択」の問題を、最も簡単なモデルである Swift-Hohenberg 方程式を使って調べる。

線形解析で分かることと分からないこと
------------------------------------

線形解析の結果をまとめると、次のようになる。

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 線形解析で分かること
     - 線形解析では分からないこと
   * - 一様な状態が不安定になる条件
     - 成長した後のパターンの振幅
   * - 成長する波数の範囲と、最も速く成長する波数
     - 最終的なパターンの波長（成長が速い波数とは少し異なる）
   * - 成長率（パターンができるまでの時間の目安）
     - 縞・斑点・穴などのパターンの種類

線形の範囲では、波数ベクトルの大きさが同じであれば、向きの異なる成分はすべて同じ速さで成長する。2 次元の場合、成長する成分の組み合わせとして代表的なのは次の 2 つである。

* 縞: 1 方向の波 :math:`u \propto \cos(\mathbf{k}_1\cdot\mathbf{x})`
* 六方格子: 互いに 120° をなす 3 方向の波の和 :math:`u \propto \cos(\mathbf{k}_1\cdot\mathbf{x}) + \cos(\mathbf{k}_2\cdot\mathbf{x}) + \cos(\mathbf{k}_3\cdot\mathbf{x})`。:math:`|\mathbf{k}_j| = k` で、:math:`\mathbf{k}_1 + \mathbf{k}_2 + \mathbf{k}_3 = \mathbf{0}` を満たす。

六方格子では、3 つの余弦がすべて 1 になる点が三角格子状に並び、そこが斑点になる。振幅が負なら、同じ点が穴（周囲より値が低い点）になる。

Swift-Hohenberg 方程式
----------------------

反応拡散系のパターンの選択を直接調べるのは計算が複雑なので、まず次の方程式で考える。

.. math::
   :label: eq-sh

   \frac{\partial u}{\partial t} = \varepsilon u - (1 + \nabla^2)^2 u + g u^2 - u^3

これは Swift と Hohenberg が流体の対流の模様を調べるために導いた方程式に、2 次の項 :math:`gu^2` を加えたものである。反応拡散系ではないが、チューリング不安定性の近くで起こることを最も簡単な形で表した方程式（標準形）として広く使われている。

線形の部分を調べよう。:math:`u = e^{\sigma t} e^{\mathrm{i}\mathbf{k}\cdot\mathbf{x}}` を線形の項だけの方程式に代入すると、:math:`\nabla^2 \to -k^2` なので

.. math::

   \sigma(k) = \varepsilon - (1 - k^2)^2

を得る。成長率は :math:`k = 1` で最大値 :math:`\varepsilon` をとり、:math:`\varepsilon > 0` で :math:`k = 1` の近くの成分が不安定になる。つまり :math:`\varepsilon` は、7 章の :math:`d - d_c` に当たる「しきい値からの距離」を表す。最も不安定な波長は :math:`2\pi` に固定されている。

非線形の項は 2 つある。:math:`-u^3` は振幅が大きくなりすぎないように抑える項である。:math:`gu^2` は :math:`u` と :math:`-u` の対称性を破る項で、:math:`g = 0` なら方程式は :math:`u \to -u` と置き換えても変わらない。

次の図は、:math:`\varepsilon` と :math:`g` を変えて、小さな乱れから計算した結果である。

.. figure:: _generated/ch08_selection/sh_patterns.png
   :width: 100%

   Swift-Hohenberg 方程式のパターン。左から、縞（:math:`g = 0`）、斑点（:math:`g = 0.3`）、穴（:math:`g = -0.3`）、縞（:math:`g = 0.3`、しきい値から遠い場合）。

:math:`g = 0` では縞が、:math:`g \ne 0` でしきい値に近い（:math:`\varepsilon` が小さい）ときは六方格子が現れる。:math:`g` の符号によって、:math:`u` の高い点が並ぶか（斑点）、低い点が並ぶか（穴）が変わる。しきい値から遠い（:math:`\varepsilon` が大きい）ときは、:math:`g \ne 0` でも縞になる。この振る舞いを振幅方程式で説明する。

振幅方程式
----------

振幅方程式の形
^^^^^^^^^^^^^^

しきい値の近く（:math:`\varepsilon` が小さい）では、成長するのは :math:`|\mathbf{k}| = 1` の近くの成分だけで、振幅も小さい。そこで解を、:math:`|\mathbf{k}_j| = 1`、:math:`\mathbf{k}_1 + \mathbf{k}_2 + \mathbf{k}_3 = \mathbf{0}` を満たす 3 つの波の重ね合わせ

.. math::

   u = \sum_{j=1}^{3}\left(A_j e^{\mathrm{i}\mathbf{k}_j\cdot\mathbf{x}} + \bar{A}_j e^{-\mathrm{i}\mathbf{k}_j\cdot\mathbf{x}}\right)

と仮定する（:math:`\bar{A}_j` は :math:`A_j` の複素共役で、これで :math:`u` は実数になる）。振幅 :math:`A_j` は時間とともにゆっくり変化する。これを方程式 :eq:`eq-sh` に代入し、両辺の :math:`e^{\mathrm{i}\mathbf{k}_1\cdot\mathbf{x}}` の係数を比べて :math:`A_1` の時間変化を求める。

**線形の項。** :math:`(1 + \nabla^2)^2 e^{\mathrm{i}\mathbf{k}_1\cdot\mathbf{x}} = (1 - |\mathbf{k}_1|^2)^2 e^{\mathrm{i}\mathbf{k}_1\cdot\mathbf{x}} = 0` なので、線形の項からは :math:`\varepsilon A_1` だけが残る。

**2 次の項。** :math:`u^2` は 6 つの項の和の 2 乗で、各項は 2 つの指数関数の積 :math:`e^{\mathrm{i}(\pm\mathbf{k}_j \pm \mathbf{k}_l)\cdot\mathbf{x}}` である。このうち波数が :math:`\mathbf{k}_1` になるのは、:math:`-\mathbf{k}_2 - \mathbf{k}_3 = \mathbf{k}_1` より、:math:`\bar{A}_2 e^{-\mathrm{i}\mathbf{k}_2\cdot\mathbf{x}}` と :math:`\bar{A}_3 e^{-\mathrm{i}\mathbf{k}_3\cdot\mathbf{x}}` の積である。2 乗を展開すると、この積は掛ける順序を入れ替えた 2 通りで現れるので、係数は :math:`2\bar{A}_2\bar{A}_3` である。

**3 次の項。** :math:`u^3` を展開して波数が :math:`\mathbf{k}_1` になる組み合わせは、:math:`\mathbf{k}_1 + \mathbf{k}_1 - \mathbf{k}_1` と :math:`\mathbf{k}_1 + \mathbf{k}_j - \mathbf{k}_j`\ （:math:`j = 2, 3`）である（他に :math:`\mathbf{k}_1` になる組み合わせはない）。3 つの因子の並べ方を数えると、前者は :math:`A_1, A_1, \bar{A}_1` の並べ方で 3 通り、後者は :math:`A_1, A_j, \bar{A}_j` がすべて異なるので 6 通りある。したがって係数は :math:`3|A_1|^2 A_1 + 6(|A_2|^2 + |A_3|^2)A_1` である。

以上をまとめると、振幅方程式

.. math::
   :label: eq-amplitude

   \frac{dA_1}{dt} = \varepsilon A_1 + \gamma\bar{A}_2\bar{A}_3 - g_1|A_1|^2 A_1 - g_2(|A_2|^2 + |A_3|^2)A_1

を得る。Swift-Hohenberg 方程式では :math:`\gamma = 2g`、:math:`g_1 = 3`、:math:`g_2 = 6` である。:math:`A_2, A_3` についても添字を入れ替えた同じ形の式が成り立つ。

ここでは振幅が場所によらないと仮定した。厳密には、振幅が場所によってゆっくり変わることを許す多重尺度法によって導く必要があり、そうすると空間微分の項が加わる。また、反応拡散系では 2 種類の物質を扱うため、係数 :math:`\gamma, g_1, g_2` を求める計算はかなり長くなる。しかし、得られる振幅方程式の形は式 :eq:`eq-amplitude` と同じで、モデルの違いは係数の値にだけ現れる。以下では、この形から分かることを調べる。

定常解
^^^^^^

振幅方程式 :eq:`eq-amplitude` の時間変化しない解（定常解）を求める。

**縞。** :math:`A_1 = R`、:math:`A_2 = A_3 = 0` とおくと、:math:`0 = \varepsilon R - g_1R^3` から

.. math::

   R^2 = \frac{\varepsilon}{g_1}

で、:math:`\varepsilon > 0` で存在する。

**六方格子。** :math:`A_1 = A_2 = A_3 = R`\ （実数）とおくと、:math:`0 = \varepsilon R + \gamma R^2 - (g_1 + 2g_2)R^3` から

.. math::

   R = \frac{\gamma \pm \sqrt{\gamma^2 + 4\varepsilon(g_1 + 2g_2)}}{2(g_1 + 2g_2)}

で、根号の中が正になる :math:`\varepsilon > -\gamma^2/(4(g_1 + 2g_2))` で存在する。:math:`\gamma \ne 0` なら、六方格子は :math:`\varepsilon < 0`\ （一様な状態が線形には安定な範囲）でも存在できる。これは、2 次の項 :math:`\gamma\bar{A}_2\bar{A}_3` によって 3 つの波が互いに強め合うからである。:math:`\varepsilon > 0` では、振幅の大きい（安定になりうる）方の解の符号が :math:`\gamma` の符号と同じになり、:math:`\gamma > 0` なら斑点、:math:`\gamma < 0` なら穴になる。

安定性
^^^^^^

それぞれの定常解に小さな乱れを加えて線形化すると（計算は長くなるので省略する）、次の結果が得られる。

.. math::

   \text{縞が安定}: \varepsilon > \frac{\gamma^2 g_1}{(g_2 - g_1)^2}, \qquad
   \text{六方格子が安定}: \varepsilon < \frac{\gamma^2 (2g_1 + g_2)}{(g_2 - g_1)^2}

Swift-Hohenberg 方程式の係数を代入すると、六方格子が存在するのは :math:`\varepsilon > -g^2/15`、縞が安定なのは :math:`\varepsilon > 4g^2/3`、六方格子が安定なのは :math:`\varepsilon < 16g^2/3` となる。

.. figure:: _generated/ch08_selection/amplitude_branches.png
   :width: 75%

   :math:`g = 0.3` のときの定常解の振幅。縦の破線は縞が安定になる :math:`\varepsilon = 0.12` と、六方格子が不安定になる :math:`\varepsilon = 0.48`。

.. figure:: _generated/ch08_selection/sh_diagram.png
   :width: 75%

   :math:`(g, \varepsilon)` 平面での安定領域。赤い領域では六方格子が、青い領域では縞が安定（重なった部分ではどちらも安定）。黒い点は前の図の 4 つの計算。

この結果から、次のことが分かる。

* :math:`\gamma = 0`\ （:math:`u \to -u` の対称性がある）なら、六方格子が安定な範囲はなく、縞が現れる。
* :math:`\gamma \ne 0` なら、しきい値のすぐ近くでは六方格子（斑点か穴）が現れる。
* しきい値から離れると縞も安定になり、2 つが共に安定な範囲では、初期値によってどちらが現れるかが変わる。さらに離れると縞だけが安定になる。

前の図の 4 つの計算は、いずれもこの予測と一致している。:math:`(g, \varepsilon) = (0.3, 0.8)` は六方格子が不安定な範囲なので縞になる。

反応拡散系でのパターンの選択
----------------------------

反応拡散系でも、同じ考え方で斑点と縞の選択を理解できる。鍵になるのは、一様な状態の周りで展開したときの 2 次の項である。

* 9 章の FitzHugh-Nagumo 型のモデル :math:`f = u - u^3 - v`、:math:`g = \epsilon(u - a_1 v)` は、:math:`(u, v) \to (-u, -v)` と置き換えても形が変わらない。そのため振幅方程式の :math:`\gamma` は 0 になり、縞（迷路）が現れる。
* Schnakenberg モデルや Gierer-Meinhardt モデルの反応項は :math:`u^2 v` や :math:`u^2/v` を含み、一様な状態の周りで展開すると 2 次の項が残る。そのため斑点が現れやすい。
* Gierer-Meinhardt モデルで、活性因子の自己活性化に飽和（:math:`u^2/v` を :math:`u^2/(v(1 + \kappa u^2))` に置き換える）を入れると、山の高さが抑えられ、縞が現れるようになる。

.. figure:: _generated/ch08_selection/rd_selection.png
   :width: 100%

   反応拡散系のパターン。Schnakenberg と Gierer-Meinhardt（:math:`\kappa = 0`）は斑点、FitzHugh-Nagumo 型と飽和のある Gierer-Meinhardt（:math:`\kappa = 0.1`）は縞になる。

初期値・領域の大きさ・境界条件の影響
------------------------------------

パターンの種類が同じでも、細部は初期値や境界条件によって変わる。次の図は、FitzHugh-Nagumo 型のモデルを、乱数の種（初期値の乱れ）と境界条件を変えて計算した結果である。縞の幅はどれも同じだが、縞の曲がり方や分岐点の位置は異なる。ノイマン境界では、縞が壁にほぼ垂直に接する傾向がある。

.. figure:: _generated/ch08_selection/initial_boundary.png
   :width: 100%

   初期値と境界条件による違い（FitzHugh-Nagumo 型、96 × 96）

領域の大きさも影響する。長さ :math:`L` の周期境界の領域では、波数は :math:`k = 2\pi m/L`\ （:math:`m` は整数）に限られる。不安定な帯域の中にこの形の波数が 1 つもなければ、一様な状態は安定なままで、パターンは現れない。たとえば 7 章の Schnakenberg モデル（:math:`d = 40`）で不安定になる波長は約 7.3 から約 34 までなので、長さ 5 の周期境界の領域では、どの波数の成分も成長せず、パターンは生じない。領域が波長の数倍程度のときは、領域に収まる山の数が整数に限られるので、パターンの波長は領域の大きさに応じて少しずつ変わる。13 章では、領域が成長するとこの山の数がどう変わるかを調べる。

縞の波長にも選択の問題がある。7 章で見たように、最終的なパターンの波長は最も速く成長する波長と少し異なる。また、ある範囲の波長の縞はそのまま安定に存在できるが、その範囲から外れた波長の縞は不安定になり、縞が途中で途切れたり、新しい縞が割り込んだりして波長が調整される（Eckhaus 不安定性、ジグザグ不安定性）。13 章では、縞の間隔が狭すぎるときに分岐点が移動して縞の本数が減る様子を観察する。

サンプルコード
--------------

:download:`swift_hohenberg.py <../examples/swift_hohenberg.py>` は、Swift-Hohenberg 方程式を 5 章と同じ半陰的スペクトル法で解く。線形の項 :math:`\varepsilon - (1 - k^2)^2` はフーリエ空間で掛け算になるので、まとめて陰的に扱う。

.. literalinclude:: ../examples/swift_hohenberg.py
   :pyobject: simulate
   :linenos:

``python swift_hohenberg.py --eps 0.05 --g 0.3`` のように実行すると、振幅方程式から求めた安定性の境界が表示され、計算結果が ``out/swift_hohenberg.png`` に保存される。
