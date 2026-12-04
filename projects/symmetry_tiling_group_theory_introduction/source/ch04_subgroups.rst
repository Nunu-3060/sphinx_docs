.. _ch04:

第 4 章 部分群と生成元
======================

群の中には、それ自身が群になっている小さな集まりがある。例えば正方形の対称変換群 :math:`D_4` の 8 つの元のうち、4 つの回転だけを集めても群になる。この章では、このような\ :term:`部分群`\ と、群を少数の元から組み立てる\ :term:`生成元`\ の考え方を学ぶ。生成元と関係式で群を表す方法（\ :term:`群の表示`\ ）と、群の構造を図にする\ :term:`ケーリーグラフ`\ を紹介し、最後に部分群の位数についての基本的な定理である\ :term:`ラグランジュの定理`\ を説明する。

本章では\ :ref:`第 3 章 <ch03>`\ と同じく、:math:`D_4` の元を 90° の回転 :math:`r` と :math:`x` 軸に関する鏡映 :math:`s` を使って :math:`e, r, r^2, r^3, s, rs, r^2s, r^3s` と書く。積 :math:`gh` は合成 :math:`g \circ h` （:math:`h` を先に作用させる）である。:math:`r^k s` は、:math:`x` 軸と角度 :math:`45^\circ \times k` をなす直線に関する鏡映になる。

部分群
------

群 :math:`G` の部分集合 :math:`H` が、:math:`G` と同じ積について群になっているとき、:math:`H` を :math:`G` の\ :term:`部分群`\ といい、:math:`H \le G` と書く。:math:`H` が部分群であるためには、次の 3 つが成り立てばよい（結合法則は :math:`G` で成り立っているので、:math:`H` でも自動的に成り立つ）。

* 積について閉じている：:math:`a, b \in H` ならば :math:`ab \in H`
* 単位元を含む：:math:`e \in H`
* 逆元について閉じている：:math:`a \in H` ならば :math:`a^{-1} \in H`

:math:`G` が有限群なら、:math:`H` が空でない限り、1 つ目の条件だけで十分である。:math:`a \in H` の累乗 :math:`a, a^2, a^3, \dots` はすべて :math:`H` に入るが、有限個しかないのでいつか :math:`a^i = a^j` （:math:`i < j`）となり、:math:`a^{j-i} = e` が得られる。したがって :math:`e \in H` であり、:math:`a^{-1} = a^{j-i-1} \in H` となる。

どの群にも、単位元だけからなる :math:`\{e\}` と、群全体 :math:`G` という 2 つの部分群がある。これらを自明な部分群という。:math:`D_4` の自明でない部分群の例を挙げる。

* 回転の部分群 :math:`C_4 = \{e, r, r^2, r^3\}`：回転どうしを合成しても回転なので、積について閉じている。
* :math:`\{e, s\}`：:math:`s^2 = e` なので、積について閉じている。1 本の鏡映の軸を持つ図形（左右対称な図形）の対称変換群と同じ形である。
* :math:`\{e, r^2, s, r^2s\}`：:math:`x` 軸と :math:`y` 軸に関する鏡映と、180° の回転からなる。長方形の対称変換群と同じである。

一方、:math:`\{e, r\}` は部分群ではない。:math:`r \cdot r = r^2` が含まれていないからである。

無限群の例として、整数の加法群 :math:`\ZZ` の中の偶数全体 :math:`2\ZZ = \{\dots, -4, -2, 0, 2, 4, \dots\}` は部分群である。偶数どうしの和は偶数で、0 を含み、偶数 :math:`a` の逆元 :math:`-a` も偶数だからである。同様に、:math:`n` の倍数全体 :math:`n\ZZ` も :math:`\ZZ` の部分群である。

対称性の言葉でいえば、部分群は「対称性の一部」である。正方形の模様に色を塗って対称性を減らすと、残った対称変換の集まりは :math:`D_4` の部分群になる。例えば、正方形の向かい合う 2 辺だけを赤く塗ると、残る対称変換は :math:`\{e, r^2, s, r^2s\}` になる。

生成元と群の表示
----------------

群 :math:`G` の元 :math:`g` の累乗 :math:`g^k` （:math:`k` は負の数も含む整数）全体は、:math:`G` の部分群になる。これを :math:`g` が生成する部分群といい、:math:`\langle g \rangle` と書く。:math:`\langle g \rangle` は\ :term:`巡回群`\ であり、その位数は :math:`g` の\ :term:`位数`\ に等しい。例えば :math:`D_4` では :math:`\langle r \rangle = C_4`、:math:`\langle s \rangle = \{e, s\}`、:math:`\langle r^2 \rangle = \{e, r^2\}` である。

複数の元 :math:`g_1, \dots, g_m` についても同様に、それらと逆元を何回でも掛け合わせてできる元全体を :math:`\langle g_1, \dots, g_m \rangle` と書く。これが群 :math:`G` 全体に一致するとき、:math:`g_1, \dots, g_m` を :math:`G` の\ :term:`生成元`\ という。:math:`D_4` は :math:`r` と :math:`s` で生成される。:math:`D_4 = \langle r, s \rangle` である。

生成元だけでは群は決まらない。生成元がどのような関係を満たすかも必要である。:math:`D_n` の生成元 :math:`r` （:math:`2\pi/n` の回転）と :math:`s` （鏡映）は、次の関係式を満たす。

.. math::

   r^n = e, \qquad s^2 = e, \qquad srs^{-1} = r^{-1}

3 つ目の式は「鏡に映した世界で反時計回りに回すことは、元の世界で時計回りに回すことと同じ」という意味である。これを :math:`sr = r^{-1}s` と書き直すと、:math:`s` を :math:`r` の右側へ移すたびに :math:`r` の指数の符号が変わることが分かる。この規則を繰り返し使うと、:math:`r` と :math:`s` をどのように並べた積も :math:`r^k` か :math:`r^k s` （:math:`0 \le k < n`）のどちらかの形にまとめられる。したがって :math:`D_n` の元はちょうど :math:`2n` 個である。

このように、生成元と関係式で群を表す方法を\ :term:`群の表示`\ といい、次のように書く。

.. math::

   D_n = \langle r, s \mid r^n = s^2 = e,\ srs^{-1} = r^{-1} \rangle, \qquad \ZZ/n\ZZ = \langle a \mid a^n = e \rangle

群の表示は、無限群も扱える。例えば :math:`\ZZ = \langle a \mid \ \rangle` （関係式なし）であり、第 8 章以降で扱うフリーズ群や壁紙群も、少数の生成元と関係式で表示できる。

生成元から群の元をすべて求めるには、単位元から始めて、すでに見つかった元に生成元を掛ける操作を、新しい元が出なくなるまで繰り返せばよい。共通モジュール ``symmetry.py`` の ``generate_group()`` はこの方法で群を求める（\ :ref:`第 3 章 <ch03>`\ ）。

.. code-block:: python
   :linenos:

   import math
   from symmetry import generate_group, reflection, rotation

   r = rotation(math.pi / 2.0)  # 90° の回転
   s = reflection(0.0)          # x 軸に関する鏡映
   print(len(generate_group([r, s])))     # 8（D_4 全体）
   print(len(generate_group([r])))        # 4（C_4）
   print(len(generate_group([r @ r, s])))  # 4（{e, r^2, s, r^2 s}）

.. _ch04-cayley:

ケーリーグラフ
--------------

生成元を使うと、群の構造を図にできる。群の元を頂点とし、各元 :math:`g` と各生成元 :math:`t` について、:math:`g` から :math:`gt` へ辺を引いたグラフを\ :term:`ケーリーグラフ`\ という。:numref:`fig-ch04-cayley-d4` は、:math:`D_4` の生成元 :math:`r` （青い矢印）と :math:`s` （赤い線）によるケーリーグラフである。:math:`s^2 = e` なので、:math:`g` から :math:`gs` への辺と :math:`gs` から :math:`g` への辺をまとめて、向きのない 1 本の線で描いている。

.. figure:: images/ch04_cayley_d4.svg
   :name: fig-ch04-cayley-d4
   :width: 340px

   :math:`D_4` のケーリーグラフ（青：右から :math:`r` を掛ける、赤：右から :math:`s` を掛ける）

ケーリーグラフでは、群の性質が図形の性質として見える。

* 単位元 :math:`e` から辺をたどる経路は、生成元の積に対応する。例えば :math:`e` から :math:`r` の矢印を 2 回たどり、次に :math:`s` の線をたどると、:math:`r^2s` に着く。
* 閉じた経路は関係式に対応する。外側の 4 つの矢印の閉路は :math:`r^4 = e` を表し、:math:`r, s, r, s` の順にたどる四角形の閉路は :math:`(rs)^2 = e` を表す（:math:`srs^{-1} = r^{-1}` と同じ内容の関係式である）。
* 内側の 4 頂点（鏡映）では、:math:`r` の矢印が外側と逆向きに回る。これは :math:`(r^k s) r = r^{k-1} s` であり、鏡映の後の回転は向きが逆になることを表している。

:numref:`fig-ch04-cayley-d3` は :math:`D_3` のケーリーグラフである。:math:`D_n` のケーリーグラフは、どれも 2 つの :math:`n` 角形を赤い線でつないだ同じ形をしている。

.. figure:: images/ch04_cayley_d3.svg
   :name: fig-ch04-cayley-d3
   :width: 300px

   :math:`D_3` のケーリーグラフ

これらの図は、サンプル ``ch04_cayley_graph.py`` が Graphviz の dot 言語でグラフを書き出して作っている。次の関数は、:math:`D_n` の各元 :math:`g` について :math:`gr` と :math:`gs` を求め、辺の一覧を作る部分である。

.. literalinclude:: ../examples/ch04_cayley_graph.py
   :language: python
   :linenos:
   :pyobject: cayley_graph_dot

ケーリーグラフは生成元の選び方で形が変わる。例えば :math:`D_4` は、2 つの鏡映 :math:`s` と :math:`rs` でも生成できる（:math:`(rs)s = r` なので :math:`r` が作れる）。このときのケーリーグラフは、:math:`s` の辺と :math:`rs` の辺が交互に並ぶ 8 角形になる。同じ群でも、生成元が違えば見え方が違う。

.. _ch04-subgroups:

正方形の対称変換群の部分群
--------------------------

:math:`D_4` の部分群をすべて求めてみる。:math:`D_4` の部分群は、どれも 2 個以下の元で生成できる。そこで、元の組 :math:`(a, b)` を 64 通りすべて試し、:math:`\langle a, b \rangle` を求めて重複を除けばよい。

.. literalinclude:: ../examples/ch04_subgroups.py
   :language: python
   :linenos:
   :pyobject: all_subgroups

``python ch04_subgroups.py`` を実行すると、次の 10 個の部分群が得られる。

.. code-block:: text

   D_4 の部分群は 10 個ある。
     位数 1（8 の約数）: {e}
     位数 2（8 の約数）: {e, r^2}
     位数 2（8 の約数）: {e, s}
     位数 2（8 の約数）: {e, rs}
     位数 2（8 の約数）: {e, r^2 s}
     位数 2（8 の約数）: {e, r^3 s}
     位数 4（8 の約数）: {e, r, r^2, r^3}
     位数 4（8 の約数）: {e, r^2, s, r^2 s}
     位数 4（8 の約数）: {e, r^2, rs, r^3 s}
     位数 8（8 の約数）: {e, r, r^2, r^3, s, rs, r^2 s, r^3 s}

:numref:`fig-ch04-subgroup-lattice` は、これらの部分群の包含関係を表した図（ハッセ図）である。下の部分群が上の部分群に含まれ、間に別の部分群がないときだけ線で結んでいる。

.. figure:: images/ch04_subgroup_lattice.svg
   :name: fig-ch04-subgroup-lattice
   :width: 520px

   :math:`D_4` の部分群の包含関係

位数 2 の部分群は、180° の回転 :math:`r^2` が生成するものと、4 本の鏡映の軸がそれぞれ生成するものの 5 個である。位数 4 の部分群は、回転の部分群 :math:`C_4` と、互いに直交する 2 本の鏡映の軸を持つもの 2 個（:math:`D_2` と同じ形）の 3 個である。この図は、正方形に模様を描き加えて対称性を減らしていくときに、どのような対称性が残りうるかの一覧でもある。

.. _ch04-lagrange:

剰余類とラグランジュの定理
--------------------------

上の一覧で、部分群の位数は 1、2、4、8 であり、どれも :math:`|D_4| = 8` の約数になっている。これは偶然ではない。このことを説明するために、剰余類を導入する。

群 :math:`G` の部分群 :math:`H` と元 :math:`g \in G` に対して、集合

.. math::

   gH = \{\, gh \mid h \in H \,\}

を、:math:`H` による :math:`g` の左\ :term:`剰余類`\ という。同様に :math:`Hg = \{\, hg \mid h \in H \,\}` を右剰余類という。本書では、特に断らない限り剰余類といえば左剰余類を指す。

:numref:`fig-ch04-cosets` は、:math:`D_4` の 8 つの元で旗の形を動かした像を、回転の部分群 :math:`C_4` （上の行）と剰余類 :math:`sC_4` （下の行）に分けて並べたものである。上の行の旗はどれも同じ向き（表向き）で、下の行の旗はどれも裏返っている。:math:`D_4` は、この 2 つの剰余類にちょうど分かれる。

.. figure:: images/ch04_cosets.svg
   :name: fig-ch04-cosets
   :width: 560px

   回転の部分群 :math:`C_4` と、その剰余類 :math:`sC_4`

剰余類には、次の性質がある。

1. 各剰余類 :math:`gH` の元の個数は :math:`|H|` に等しい。:math:`h \mapsto gh` は :math:`H` から :math:`gH` への全単射だからである（:math:`gh = gh'` なら左から :math:`g^{-1}` を掛けて :math:`h = h'`）。
2. 2 つの剰余類は、完全に一致するか、共通部分を持たないかのどちらかである。:math:`x \in aH \cap bH` なら :math:`x = ah = bh'` と書け、:math:`a = bh'h^{-1}` となるので :math:`aH = b(h'h^{-1}H) = bH` となるからである。
3. 各元 :math:`g` は自分の剰余類 :math:`gH` に含まれる（:math:`g = ge`）。

したがって、群 :math:`G` は大きさ :math:`|H|` の剰余類に重なりなく分割される。剰余類の個数を、:math:`H` の :math:`G` における\ :term:`指数`\ といい、:math:`[G : H]` と書く。分割の結果を数えると、次の定理が得られる。

.. math::
   :label: eq-ch04-lagrange

   |G| = [G : H] \, |H|

**ラグランジュの定理**：有限群 :math:`G` の部分群 :math:`H` の位数は、:math:`G` の位数の約数である。

この定理から、次のことがすぐに分かる。

* 有限群の元 :math:`g` の位数は、群の位数の約数である。:math:`g` の位数は :math:`\langle g \rangle` の位数に等しいからである。例えば :math:`D_4` の元の位数は 1、2、4 のどれかであり、位数 3 の元はない。
* 位数が素数 :math:`p` の群は巡回群である。単位元以外の元 :math:`g` を 1 つとると、:math:`\langle g \rangle` の位数は 1 より大きい :math:`p` の約数、つまり :math:`p` なので、:math:`\langle g \rangle = G` となる。

ただし、逆は成り立たない。:math:`|G|` の約数 :math:`d` に対して、位数 :math:`d` の部分群があるとは限らない。例えば、位数 12 の交代群 :math:`A_4` （正四面体の回転の群、\ :ref:`第 7 章 <ch07>`\ ）には位数 6 の部分群がない。

最後に、左剰余類と右剰余類の違いを確かめておく。:math:`H = \{e, s\}` について、``ch04_subgroups.py`` で :math:`gH` と :math:`Hg` を求めると、次のようになる。

.. code-block:: text

   H = {e, s} の左剰余類 gH と右剰余類 Hg:
     g = e     gH = {e, s}         Hg = {e, s}
     g = r     gH = {r, rs}        Hg = {r, r^3 s}
     g = r^2   gH = {r^2, r^2 s}   Hg = {r^2, r^2 s}
     g = r^3   gH = {r^3, r^3 s}   Hg = {r^3, rs}
     g = s     gH = {e, s}         Hg = {e, s}
     g = rs    gH = {r, rs}        Hg = {r^3, rs}
     g = r^2 s gH = {r^2, r^2 s}   Hg = {r^2, r^2 s}
     g = r^3 s gH = {r^3, r^3 s}   Hg = {r, r^3 s}
   異なる左剰余類の個数（指数 [D_4 : H]）: 4

左剰余類も右剰余類も 4 個ずつあり、それぞれ :math:`D_4` を分割しているが、例えば :math:`rH = \{r, rs\}` と :math:`Hr = \{r, r^3s\}` は異なる。一方、:math:`H = C_4` の場合は、どの :math:`g` についても :math:`gC_4 = C_4 g` が成り立つ（:numref:`fig-ch04-cosets` の 2 行は、右剰余類で分けても同じになる）。左右の剰余類が一致する部分群は特別な性質を持ち、\ :ref:`第 5 章 <ch05>`\ で正規部分群として扱う。

なお、剰余類による分割は、模様を考えるうえでも役に立つ。例えば :math:`C_4` による 2 つの剰余類は、「表向きの像」と「裏返った像」に対応していた。\ :ref:`第 10 章 <ch10>`\ で扱う壁紙群では、平行移動の部分群による剰余類が、模様の 1 周期の中にある像の種類に対応する。

まとめ
------

* 群の部分集合が同じ積について群になるとき、部分群という。有限群では、積について閉じていれば部分群である。部分群は「対称性の一部」と見なせる。
* 群全体を生み出す元の集まりを生成元という。生成元と、それらが満たす関係式で群を表す方法を群の表示という。:math:`D_n = \langle r, s \mid r^n = s^2 = e,\ srs^{-1} = r^{-1} \rangle` である。
* ケーリーグラフは群の元を頂点とし、生成元を掛ける操作を辺としたグラフである。経路が積に、閉路が関係式に対応する。
* :math:`D_4` には 10 個の部分群がある。
* 部分群 :math:`H` の剰余類は群を同じ大きさの集まりに分割する。そのため :math:`|G| = [G : H]\,|H|` が成り立ち、部分群の位数は群の位数の約数になる（ラグランジュの定理）。

さらに学ぶには、ケーリーグラフを多用した入門書\ [Carter2009]_\ や、対称性を題材にした教科書\ [Armstrong1988]_\ が参考になる。
