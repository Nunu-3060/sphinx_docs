.. _ch15:

第 15 章 Python による対称パターン生成
======================================

これまでの章では、対称性を分類し、タイリングの性質を調べてきた。この章では向きを逆にして、群から模様を「作る」方法を扱う。最初に、基本領域に置いた図形に群の元を作用させて模様を作る素直な方法を示す。次に、複素関数の和で対称な模様を作る Farris の手法を説明する。この方法では、関数の式の形だけで対称性が決まり、係数を変えるだけで無数の模様が得られる。さらに、色の入れ替えを伴う\ :term:`カラー対称性`\ を紹介し、最後に逆の問題として、与えられた画像の対称性を FFT で調べる方法を示す。

.. _ch15-generator:

基本領域と生成元による模様生成器
--------------------------------

壁紙群の模様は、基本領域に置いた図形（モチーフ）に群のすべての元を作用させれば得られる。壁紙群は無限群なので、すべての元を作用させることはできないが、壁紙群の元は「回転の中心を固定する変換」と「格子の平行移動」の組み合わせで書けることが多い。そこで次の手順で模様を作る。

1. 回転の中心を固定する対称変換の群（\ :term:`点群`\ ）の\ :term:`生成元`\ から、群の元をすべて求める。これには\ :ref:`第 3 章 <ch03>`\ で使った ``symmetry.generate_group`` を使う。
2. モチーフに点群の各元を作用させて、1 つの格子の点のまわりの模様を作る。
3. それを格子の各点へ平行移動して並べる。

.. literalinclude:: ../examples/ch15_generator.py
   :language: python
   :pyobject: make_pattern
   :linenos:

``symmetry.apply`` は\ :term:`同次座標`\ の行列で点を変換する関数、``tiling.lattice_offsets`` は格子の点（平行移動のベクトル）の一覧を返す関数である。:numref:`fig-ch15-generator` は、同じモチーフから 4 つの壁紙群の模様を作ったものである。点群の生成元として、p4 では 90° の回転、p4m ではそれに鏡映を加え、p6・p6m では 60° の回転（と鏡映）を使い、格子は p4・p4m では正方格子、p6・p6m では六方格子にした。色は、モチーフを移した点群の元ごとに変えてある。

.. figure:: images/ch15_generator.svg
   :name: fig-ch15-generator

   モチーフ（灰色の三角形は p6m の基本領域）と、それから作った p4・p4m・p6・p6m の模様

モチーフが基本領域からはみ出すと、像どうしが重なってしまう。:numref:`fig-ch15-generator` のモチーフは、4 つの群のうち基本領域が最も小さい p6m の基本領域（内角 30°・60°・90° の三角形）に収まるように作ってある。また、モチーフ自身が鏡像と区別できる形（鉤の形）なので、鏡映を含む群（p4m・p6m）では、向きの異なるモチーフが現れる。

この方法がそのまま使えるのは、点群の元と格子の平行移動の組み合わせですべての元が書ける群（p4、p4m、p6、p6m など）である。映進を含む群（pg、pgg、p4g など）では、点群の元に格子の長さの半分の平行移動を組み合わせた変換を使う必要がある。壁紙群の各元の具体的な形は\ :ref:`第 10 章 <ch10>`\ を参照してほしい。

.. _ch15-farris:

複素関数による対称パターン
--------------------------

Farris は、複素関数の和を使って、ロゼット・フリーズ・壁紙の対称性を持つ模様を作る方法を体系的にまとめた\ [Farris2015]_。考え方は「対称性を持つ関数を作り、その値を色で表す」というものである。

**色の付け方**　平面の点を複素数 :math:`z` で表し、関数 :math:`f` の値 :math:`f(z)`\ （複素数）を色に変換して点 :math:`z` を塗る。本書では、:math:`f(z)` の偏角を色相に、絶対値を明るさに対応させる（絶対値が 0 に近いほど暗い）。この描き方を domain coloring という。:math:`f` がある変換 :math:`T` について :math:`f(T(z)) = f(z)` を満たせば、点 :math:`z` と点 :math:`T(z)` は同じ色になり、模様は :math:`T` の対称性を持つ。

**ロゼット**　次の形の関数を考える。

.. math::
   :label: eq-ch15-rosette

   f(z) = \sum_{(n, m)} a_{n,m} \, z^n \bar{z}^m

:math:`\omega = e^{2\pi i/p}` とすると、:math:`z` を :math:`\omega z`\ （:math:`2\pi/p` の回転）に置き換えたとき、項 :math:`z^n \bar{z}^m` は :math:`\omega^n \bar{\omega}^m = \omega^{n - m}` 倍になる。したがって

* すべての項で :math:`n - m` が :math:`p` の倍数なら、:math:`f(\omega z) = f(z)` となり、模様は :math:`p` 回回転の対称性（巡回群 :math:`C_p`）を持つ。
* さらに、すべての :math:`(n, m)` について :math:`a_{n,m} = a_{m,n}` なら、:math:`f(\bar{z}) = \sum a_{n,m} \bar{z}^n z^m = \sum a_{m,n} z^m \bar{z}^n = f(z)` となり、実軸に関する鏡映の対称性も持つ（二面体群 :math:`D_p`）。

:numref:`fig-ch15-rosette` は、この条件を満たす係数を選んで描いたロゼットである（\ :download:`ch15_farris.py <../examples/ch15_farris.py>`\ ）。例えば左の :math:`C_5` の関数は :math:`z^5 + 0.6i\,\bar{z}^5 - z\bar{z} + 0.5\,z^6\bar{z}` で、どの項も :math:`n - m` が 5 の倍数（5、−5、0、5）である。:math:`z\bar{z} = |z|^2` の項は回転に関係なく、中心からの距離に応じた変化を与える。

.. figure:: images/ch15_rosette.png
   :name: fig-ch15-rosette

   複素関数の和で作ったロゼット（左から :math:`C_5`、:math:`D_5`、:math:`C_7`）

.. video:: _static/videos/ch15_farris.mp4

   5 回回転のロゼットで、項 :math:`\bar{z}^5` の係数 :math:`a e^{i\varphi}` の大きさと偏角を変化させた様子（対称性は保たれたまま模様が変わる）

**壁紙**　格子の平行移動で不変な関数を作るには、平面波 :math:`E_{\mathbf{k}}(\mathbf{x}) = e^{2\pi i \mathbf{k} \cdot \mathbf{x}}` を使う。格子の基本ベクトルを :math:`\mathbf{a}_1`、:math:`\mathbf{a}_2` とし、:math:`\mathbf{b}_i \cdot \mathbf{a}_j = \delta_{ij}`\ （:math:`i = j` なら 1、それ以外は 0）を満たすベクトル :math:`\mathbf{b}_1`、:math:`\mathbf{b}_2` を\ :term:`逆格子`\ の基本ベクトルという。波数ベクトルを :math:`\mathbf{k} = n\mathbf{b}_1 + m\mathbf{b}_2`\ （:math:`n`、:math:`m` は整数）とすると、:math:`\mathbf{k} \cdot \mathbf{a}_j` は整数なので、:math:`E_{\mathbf{k}}` は格子の平行移動で不変になる。

次に、回転の対称性を持たせるため、:math:`\mathbf{k}` を :math:`2\pi/N` ずつ回転させた波を平均する。

.. math::
   :label: eq-ch15-wave

   S_{\mathbf{k}}(\mathbf{x}) = \frac{1}{N} \sum_{j=0}^{N-1} E_{R^j \mathbf{k}}(\mathbf{x})

ここで :math:`R` は :math:`2\pi/N` の回転である。:math:`E_{R\mathbf{k}}(\mathbf{x}) = e^{2\pi i R\mathbf{k} \cdot \mathbf{x}} = e^{2\pi i \mathbf{k} \cdot R^{-1}\mathbf{x}} = E_{\mathbf{k}}(R^{-1}\mathbf{x})` なので、:math:`S_{\mathbf{k}}(R^{-1}\mathbf{x})` は和の順番が入れ替わるだけで :math:`S_{\mathbf{k}}(\mathbf{x})` に等しい。格子が :math:`R` で自分自身に移るなら（正方格子で :math:`N = 4`、六方格子で :math:`N = 3, 6`）、回転させた :math:`R^j\mathbf{k}` も逆格子のベクトルなので、:math:`S_{\mathbf{k}}` は平行移動でも不変である。こうして、:math:`S_{\mathbf{k}}` の線形結合は p4（:math:`N = 4`）、p3（:math:`N = 3`）、p6（:math:`N = 6`）の対称性を持つ。鏡映 :math:`(x, y) \mapsto (x, -y)` で移した波数ベクトルの項を同じ係数で加えると、p4m・p6m になる。

.. literalinclude:: ../examples/farris.py
   :language: python
   :pyobject: wave_sum
   :linenos:

.. figure:: images/ch15_wallpaper.png
   :name: fig-ch15-wallpaper

   平面波の和で作った壁紙群 p4・p4m・p6・p6m の模様

ここで注意がある。式の形が保証するのは「少なくともその対称性を持つ」ことであり、選んだ項によっては、意図したより対称性が高くなる。例えば、六方格子で波数ベクトルを :math:`\mathbf{k} = \mathbf{b}_1` だけにすると、:math:`\mathbf{b}_1` の方向が鏡映の軸の方向と重なるため、p6 のつもりで作った模様が鏡映の対称性も持ち、p6m になってしまう。:numref:`fig-ch15-wallpaper` の p6 では、鏡映の軸の方向から外れた :math:`\mathbf{k} = 3\mathbf{b}_1 + \mathbf{b}_2` の項を加えて、鏡映の対称性を壊している。作った模様の対称性は、:math:`f(T(z)) = f(z)` を数値で確かめるとよい（\ :download:`farris.py <../examples/farris.py>` の ``main`` 関数を参照）。

次のデモでは、ロゼットと 4 つの壁紙群を切り替え、2 つ目の項の係数 :math:`a e^{i\varphi}` を変えられる。ドラッグで移動、ホイールで拡大・縮小できる。

.. glsl-demo:: ../examples/glsl/farris.frag
   :height: 400
   :pan:
   :fallback: images/ch15_farris_demo.png
   :controls:
      select type 0 ロゼット|p4|p4m|p6|p6m 種類
      slider n 2 9 5 1 ロゼットの回転の位数 n
      slider a 0 1.5 0.5 0.01 係数の大きさ a
      slider phase 0 6.283 0 0.01 係数の偏角 φ

   Farris の手法による対称パターンの WebGL デモ。ロゼットは :math:`f(z) = z^n + a e^{i\varphi}\bar{z}^n - z\bar{z} + 0.4 z^{2n}\bar{z}^n`、壁紙は :math:`f = S_{\mathbf{k}_1} + a e^{i\varphi} S_{\mathbf{k}_2}`

.. _ch15-color:

カラー対称性の紹介
------------------

市松模様を 1 マスずらすと、模様の形は重なるが、白と黒が入れ替わる。このように、変換の後で色を入れ替えると元の模様に一致する性質をカラー対称性という。2 色の場合は、色を入れ替える変換と入れ替えない変換に分かれ、入れ替えない変換の全体は、対称変換群の指数 2 の部分群になる。色の数を増やしたカラー対称性の分類は、タイリングの理論の重要な話題の 1 つである\ [Grunbaum1987]_ [Conway2008]_。

Farris の手法では、カラー対称性も式の形で作れる。domain coloring では、値を :math:`-1` 倍すると偏角に :math:`\pi` が加わり、色相が反対の色（補色）に変わる。そこで、ロゼットの関数のすべての項で :math:`n - m` を 4 で割った余りを 2 にすると、:math:`z` を :math:`iz`\ （90° の回転）に置き換えたとき各項は :math:`i^{n-m} = -1` 倍になり

.. math::

   f(iz) = -f(z)

が成り立つ。つまり、模様を 90° 回転すると、形は重なるが色が補色に入れ替わる。180° 回転では :math:`(-1)^2 = 1` 倍なので、色も含めて元に戻る。:numref:`fig-ch15-color` の右がその例で、関数は :math:`z^2 + 0.5i\,\bar{z}^2 - 0.6\,z^3\bar{z} + 0.4\,z^6` である（:math:`n - m` は 2、−2、2、6）。

.. figure:: images/ch15_color_symmetry.png
   :name: fig-ch15-color
   :width: 560px

   普通の 4 回回転の対称性（左）と、90° 回転で色が補色に入れ替わるカラー対称性（右）

.. _ch15-detect:

画像の対称性の検出
------------------

最後に、逆の問題を考える。与えられた模様の画像から、格子と回転の対称性を調べたい。画像の中で回転の中心がどこにあるかは分からないので、画像そのものを回転させて比べるのは難しい。そこで、画像 :math:`f` の\ :term:`自己相関`

.. math::
   :label: eq-ch15-autocorrelation

   A(\mathbf{s}) = \sum_{\mathbf{x}} f(\mathbf{x})\, f(\mathbf{x} + \mathbf{s})

を使う。:math:`A(\mathbf{s})` は、画像を :math:`\mathbf{s}` だけずらして元の画像と重ねたときの「似ている度合い」である。自己相関には、次の 2 つの性質がある。

* 模様が平行移動 :math:`\mathbf{t}` で不変なら、:math:`A(\mathbf{t}) = A(\mathbf{0})` となり、:math:`\mathbf{t}` の位置に原点と同じ高さの山ができる。山の並びから格子が分かる。
* 模様が等長変換 :math:`\mathbf{x} \mapsto R\mathbf{x} + \mathbf{c}`\ （:math:`R` は回転、:math:`\mathbf{c}` は平行移動）で不変なら、:math:`A(R\mathbf{s}) = A(\mathbf{s})` となる。回転の中心がどこにあっても、自己相関は\ **原点のまわりで**\ 同じ回転の対称性を持つ。

2 つ目の性質は次のように確かめられる。:math:`f(R\mathbf{x} + \mathbf{c}) = f(\mathbf{x})` のとき、:math:`\mathbf{y} = R\mathbf{x} + \mathbf{c}` と置き換えると :math:`A(R\mathbf{s}) = \sum_{\mathbf{y}} f(\mathbf{y}) f(\mathbf{y} + R\mathbf{s}) = \sum_{\mathbf{x}} f(R\mathbf{x} + \mathbf{c}) f(R(\mathbf{x} + \mathbf{s}) + \mathbf{c}) = \sum_{\mathbf{x}} f(\mathbf{x}) f(\mathbf{x} + \mathbf{s}) = A(\mathbf{s})` となる（和は画像全体にわたるので、変数を置き換えても範囲は変わらないとみなす）。

自己相関は、FFT を使うと高速に求められる。ウィーナー・ヒンチンの定理により、自己相関はパワースペクトル（フーリエ変換の絶対値の 2 乗）の逆フーリエ変換に等しい。

.. literalinclude:: ../examples/ch15_detect.py
   :language: python
   :pyobject: autocorrelation
   :linenos:

求めた自己相関を中央（ずらし量 0）のまわりに回転させ、元の自己相関との相関係数を計算すれば、その角度の回転の対称性があるかどうかが分かる（\ :download:`ch15_detect.py <../examples/ch15_detect.py>` の ``rotation_score``）。:numref:`fig-ch15-detect` は、p4 と p6 の模様に雑音を加えた画像と、そのパワースペクトル、自己相関である。

.. figure:: images/ch15_detect.png
   :name: fig-ch15-detect

   雑音を加えた p4（上）と p6（下）の模様、パワースペクトル、自己相関

自己相関を回転させたときの相関係数は次のようになった。p4 では 90° と 180° で、p6 では 60°・120°・180° で 1 に近く、それ以外の角度では小さい。雑音を加えた画像からでも、回転の対称性を正しく読み取れている。

.. list-table:: 自己相関を回転させたときの相関係数
   :header-rows: 1
   :widths: 20 20 20 20 20

   * - 模様
     - 60°
     - 90°
     - 120°
     - 180°
   * - p4
     - 0.038
     - 0.996
     - 0.036
     - 0.993
   * - p6
     - 0.961
     - 0.256
     - 0.955
     - 0.987

p6 のパワースペクトルには縦の筋が見える。FFT は画像が周期的につながっていると仮定するが、六方格子の周期は画素の正方形の並びと合わないため、画像の端で模様がずれて、スペクトルが周囲に漏れ出すからである。p4 の画像は、幅に格子の周期がちょうど 4 つ入るように作ったので、この漏れが起きない。実際の写真の解析では、窓関数を掛けて漏れを抑えるのが普通である。

なお、自己相関は :math:`A(-\mathbf{s}) = A(\mathbf{s})` を常に満たすので、180° の回転の対称性は、模様が持たなくても自己相関には必ず現れる。また、自己相関からは鏡映と映進の区別などの情報が失われる。壁紙群を完全に判定するには、\ :ref:`第 10 章 <ch10>`\ の判定フローチャートのように、鏡映の軸や映進の軸を個別に調べる必要がある。

.. _ch15-summary:

まとめ
------

* 点群の生成元から群の元をすべて求め、モチーフに作用させて格子で並べると、壁紙群の模様が作れる。映進を含む群では、格子の長さの半分の平行移動を組み合わせる。
* Farris の手法では、:math:`\sum a_{n,m} z^n\bar{z}^m` の項を :math:`n - m` が :math:`p` の倍数のものに限ると :math:`p` 回回転の対称性を持ち、:math:`a_{n,m} = a_{m,n}` なら鏡映の対称性も持つ。
* 逆格子のベクトルの平面波を回転で平均すると、壁紙群の対称性を持つ関数が作れる。項の選び方によっては、意図より対称性が高くなることに注意する。
* :math:`f(iz) = -f(z)` のような条件で、変換によって色が入れ替わるカラー対称性も作れる。
* 画像の自己相関（パワースペクトルの逆フーリエ変換）は、回転の中心の位置によらず、原点のまわりに模様と同じ回転の対称性を持つ。
