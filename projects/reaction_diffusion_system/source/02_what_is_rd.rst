反応拡散系とは
==============

反応と拡散
----------

インクを水に 1 滴落とすと、インクはしだいに広がり、最後には水全体が一様に薄く色づく。このように、濃度の高いところから低いところへ物質が移動して濃度の差がならされる現象を拡散という。拡散だけが起こる系では、どんな初期状態から始めても最終的には一様な状態になる。

一方、化学反応では物質が作られたり消費されたりする。反応の速さは、その場所にある物質の濃度で決まる。反応だけが起こる系では、各場所は隣の場所と無関係に、それぞれ独立に時間変化する。

反応拡散系は、この 2 つを組み合わせたものである。2 種類の物質の濃度を :math:`u(\mathbf{x}, t)`、:math:`v(\mathbf{x}, t)` とすると、反応拡散系は次の連立偏微分方程式で表される。

.. math::
   :label: eq-rd

   \frac{\partial u}{\partial t} = D_u \nabla^2 u + f(u, v), \qquad
   \frac{\partial v}{\partial t} = D_v \nabla^2 v + g(u, v)

右辺の第 1 項が拡散、第 2 項が反応を表す。拡散は濃度の差をならし、反応は場所ごとの濃度を変える。どちらか一方だけでは模様は生まれない。ところが、両者を組み合わせると、一様な状態から自発的に斑点や縞が現れることがある。これが本書の主題である。

「ならす」働きしか持たない拡散が、なぜ模様を作るのに役立つのか。直観的には次のように説明できる。ある物質 :math:`u` が自分自身の生成を促進し（自己活性化）、同時に :math:`u` の生成を妨げる物質 :math:`v` も作るとする。:math:`v` が :math:`u` よりずっと速く拡散するなら、:math:`u` が少し多い場所では :math:`u` がさらに増える一方、そこで作られた :math:`v` は周囲に広がって、周囲での :math:`u` の生成を抑える。その結果、:math:`u` の多い場所と少ない場所が一定の間隔で並ぶ。この「近くでは活性化し、遠くでは抑制する」という仕組みは 7 章で数式を使って正確に説明する。

.. graphviz::
   :caption: 活性因子と抑制因子の相互作用

   digraph activator_inhibitor {
     rankdir=LR;
     node [shape=circle, style=filled, fontsize=14, width=1.2];
     u [label="活性因子 u\n（拡散が遅い）", fillcolor="#f8c9a0"];
     v [label="抑制因子 v\n（拡散が速い）", fillcolor="#a9c8ee"];
     u -> u [label="自分を増やす", fontsize=11];
     u -> v [label="v を作る", fontsize=11];
     v -> u [label="u を減らす", fontsize=11, arrowhead=tee];
   }

自然界のパターン
----------------

反応拡散系で説明できる、あるいは説明が試みられている現象には次のようなものがある。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 現象
     - 概要
   * - 動物の体表の模様
     - 熱帯魚の縞、ネコ科の動物の斑点など。ゼブラフィッシュでは、色素細胞の相互作用が反応拡散系と同じ構造を持つことが実験で示されている（:doc:`12_biology_cases`）。
   * - 貝殻の模様
     - 貝殻の縁で模様が少しずつ描き足されていくため、時間変化がそのまま 2 次元の模様として記録される。Meinhardt が多くの模様を反応拡散系で再現した。
   * - 化学反応の波
     - Belousov-Zhabotinsky 反応（BZ 反応）では、皿の中に同心円や螺旋の波が現れる（:doc:`11_excitable`）。
   * - 細胞の集団の波
     - 細胞性粘菌は、飢餓状態になると cAMP という物質の螺旋波を作り、それに導かれて集合する。
   * - 心臓の興奮の波
     - 心筋を伝わる興奮の波が螺旋状に回り続けると、頻脈性の不整脈の原因になる（:doc:`11_excitable`）。
   * - 発生の過程
     - 指の本数、毛包の間隔、口蓋のひだなどの周期的な構造の形成に、反応拡散系と同じ仕組みが関わることが示されている（:doc:`12_biology_cases`）。

研究の歴史
----------

反応拡散系の研究の主な出来事を次の表にまとめる。

.. list-table::
   :header-rows: 1
   :widths: 12 88

   * - 年
     - 出来事
   * - 1937
     - Fisher、および Kolmogorov・Petrovsky・Piskunov が、有利な遺伝子が集団に広がる様子を反応拡散方程式で表し、進行波の速さを求めた（:doc:`06_traveling_waves`）。
   * - 1951
     - Belousov が、色が周期的に変わる化学反応を発見した。論文はなかなか受理されず、研究は 1960 年代に Zhabotinsky に引き継がれた。
   * - 1952
     - Turing が論文「The Chemical Basis of Morphogenesis」で、拡散によって一様な状態が不安定になり、パターンが自発的に生じうることを示した（:doc:`07_turing`）。
   * - 1961〜1962
     - FitzHugh と南雲らが、神経の興奮を表す簡単なモデルを提案した（:doc:`11_excitable`）。
   * - 1970〜1972
     - Zaikin と Zhabotinsky が BZ 反応で同心円状の波を、Winfree が螺旋波を報告した。
   * - 1972
     - Gierer と Meinhardt が、活性因子と抑制因子による生物のパターン形成の理論を発表した（:doc:`09_models`）。
   * - 1979〜1984
     - Schnakenberg が簡単な化学反応のモデルを、Gray と Scott が自己触媒反応のモデルを提案した（:doc:`09_models`）。
   * - 1990〜1991
     - Castets らと Ouyang・Swinney が、化学反応でチューリングパターンを実験的に初めて観察した。
   * - 1993
     - Pearson が Gray-Scott モデルの数値計算で多様なパターンを示した（:doc:`10_gray_scott`）。
   * - 1995
     - 近藤と浅井が、成長する熱帯魚の縞の変化が反応拡散系の予測と一致することを示した（:doc:`12_biology_cases`）。
   * - 2000 年代以降
     - ゼブラフィッシュの色素細胞、毛包、指などで、チューリング型の仕組みを担う分子や細胞が特定され始めた。

Turing の論文は発表当時から理論として注目されたが、生物の現実の模様を本当に説明するのかは長く議論が続いた。化学反応で実際にチューリングパターンが観察されたのは、論文から 40 年近く後のことである。生物での証拠が積み上がったのは 1990 年代以降であり、議論は現在も続いている。

本書で扱うモデル
----------------

本書で扱う主なモデルと章の関係を次の図に示す。

.. graphviz::
   :caption: 本書で扱うモデルと章の関係

   digraph models {
     rankdir=LR;
     node [shape=box, style="rounded,filled", fillcolor="#eef3fb", fontsize=12];
     edge [fontsize=10];
     diffusion [label="拡散方程式\n（3 章）"];
     reaction [label="反応の常微分方程式\n（4 章）"];
     fisher [label="Fisher-KPP 方程式\n（6 章）"];
     turing [label="チューリング不安定性\n（7 章）", fillcolor="#fde3c8"];
     sh [label="Swift-Hohenberg 方程式\n（8 章）"];
     models [label="Schnakenberg / Brusselator\nGierer-Meinhardt / FitzHugh-Nagumo\n（9 章）"];
     gs [label="Gray-Scott\n（10 章）"];
     excitable [label="Barkley モデル\n（11 章）"];
     bio [label="生物のモデル\n（12〜13 章）"];
     diffusion -> fisher;
     reaction -> fisher;
     diffusion -> turing;
     reaction -> turing;
     turing -> sh [label="パターンの選択"];
     turing -> models;
     models -> gs;
     reaction -> excitable [label="興奮性"];
     models -> bio;
     gs -> bio [style=dashed];
   }

次の図は、9 章で扱う 5 つのモデルが作るパターンである。式の形は少しずつ異なるが、いずれも一様な状態に小さな乱れを加えただけの初期値から、ほぼ一定の間隔を持つ模様が自発的に現れる。

.. figure:: _generated/ch09_models/gallery.png
   :width: 100%

   5 つのモデルが作るパターン（:doc:`09_models`）

興奮系では、静止した模様ではなく、動き続ける波が現れる。

.. figure:: _generated/ch11_excitable/spiral_snapshots.png
   :width: 100%

   途切れた波の端が巻き込んで螺旋波になる様子（:doc:`11_excitable`）
