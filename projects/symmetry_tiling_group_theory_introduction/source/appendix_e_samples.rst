.. _appendix-e:

付録 E サンプルコード一覧
=========================

本書で使ったサンプルコードの一覧である。ファイル名をクリックすると、そのファイルをダウンロードできる。すべてのファイルをまとめた :download:`examples.zip <../build/extra/examples.zip>` もある。ZIP ファイルを展開すると、``examples`` フォルダーの中に次の構成でファイルが配置される。

.. code-block:: text
   :linenos:

   examples/
   ├── setup.cfg          flake8 と mypy の設定
   ├── make_figures.py    本文の図と動画をまとめて作り直す
   ├── plot_utils.py      図と動画の描画の補助（共通モジュール）
   ├── symmetry.py        等長変換と変換の群（共通モジュール）
   ├── tiling.py          多角形と格子（共通モジュール）
   ├── perm.py など       章ごとの補助モジュール
   ├── ch00_*.py 〜 ch17_*.py  各章のサンプル
   └── glsl/
       └── *.frag         WebGL デモのフラグメントシェーダー

実行と検査の方法
----------------

サンプルは ``examples`` フォルダーで実行する。図を描くサンプルは画面に図を表示し、計算をするサンプルは結果を表示する。多くのサンプルは共通モジュールや補助モジュールを import するので、個別にダウンロードした場合は、一覧の「必要なもの」の列に示したファイルも同じフォルダーに置く。必要なパッケージは\ :ref:`はじめに <ch00>`\ を参照。

.. code-block:: console
   :linenos:

   $ cd examples
   $ python ch08_frieze_groups.py

サンプルは、flake8（PEP 8 などのコーディング規約の検査）と mypy（型ヒントの検査）で違反がないことを確認している。``examples`` フォルダーで次のコマンドを実行すると、``setup.cfg`` の設定（行長 120 文字まで、mypy の strict モード）で検査できる。

.. code-block:: console
   :linenos:

   $ cd examples
   $ python -m flake8 .
   $ python -m mypy .

本文の図と動画の作り直し
------------------------

本文の図（``source/images``）と動画（``source/_static/videos``）は、各章のサンプルが持つ関数 ``make_figures()`` で作ったものである。文書のビルドでは図を作らず、作っておいたものをそのまま使う。図を作り直すときは、プロジェクトの直下にある ``make_figures.bat`` を実行するか、``examples`` フォルダーで ``make_figures.py`` を実行する。グラフの図には Graphviz（``dot`` コマンド）、動画には ffmpeg が必要である。

.. code-block:: console
   :linenos:

   $ cd examples
   $ python make_figures.py              # すべての図と動画を作り直す
   $ python make_figures.py ch08 ch10    # 第 8 章と第 10 章の図と動画だけを作り直す
   $ python make_figures.py --no-video   # 動画を作らない（時間を短くする）


共通モジュール
--------------

.. list-table:: 共通モジュール
   :header-rows: 1
   :widths: 28 47 25

   * - ファイル
     - 内容
     - 必要なもの
   * - :download:`plot_utils.py <../examples/plot_utils.py>`
     - 本書のサンプルで共通に使う、図と動画の描画の補助関数。
     - NumPy、matplotlib
   * - :download:`symmetry.py <../examples/symmetry.py>`
     - 平面の等長変換と、変換の群を扱う共通モジュール。
     - NumPy
   * - :download:`tiling.py <../examples/tiling.py>`
     - 多角形と格子を扱う共通モジュール。
     - NumPy
   * - :download:`make_figures.py <../examples/make_figures.py>`
     - 本文で使う図と動画を、各章のサンプルから生成する。
     - ``plot_utils.py``、matplotlib
   * - :download:`setup.cfg <../examples/setup.cfg>`
     - flake8 と mypy の設定。
     - なし

補助モジュール
--------------

特定の章のサンプルで使う補助モジュールである。

.. list-table:: 補助モジュール
   :header-rows: 1
   :widths: 28 47 25

   * - ファイル
     - 内容
     - 必要なもの
   * - :download:`perm.py <../examples/perm.py>`
     - 置換（有限集合 {0, 1, ..., n-1} の並べ替え）を扱う補助モジュール。
     - なし
   * - :download:`rosette.py <../examples/rosette.py>`
     - 巡回群・二面体群と、ロゼット模様を扱う補助モジュール。
     - ``symmetry.py``、``tiling.py``、NumPy
   * - :download:`frieze.py <../examples/frieze.py>`
     - フリーズ群（帯状模様の対称変換群）を扱うモジュール。
     - ``plot_utils.py``、``symmetry.py``、NumPy、matplotlib
   * - :download:`wallpaper.py <../examples/wallpaper.py>`
     - 壁紙群（平面の周期模様の対称変換群）17 種類を扱うモジュール。
     - ``frieze.py``、``symmetry.py``、NumPy
   * - :download:`polytiles.py <../examples/polytiles.py>`
     - 正多角形によるタイリング（正則タイリングとアルキメデスタイリング）を扱う補助モジュール。
     - ``tiling.py``、NumPy
   * - :download:`penrose.py <../examples/penrose.py>`
     - ペンローズタイリング（菱形の P3）を作る補助モジュール。
     - NumPy
   * - :download:`hyperbolic.py <../examples/hyperbolic.py>`
     - ポアンカレ円板での双曲タイリングの計算をまとめた補助モジュール。
     - NumPy
   * - :download:`farris.py <../examples/farris.py>`
     - 複素関数の和で対称な模様を作る（Farris の手法）補助モジュール。
     - NumPy

はじめに・第 I 部
-----------------

.. list-table:: はじめに・第 I 部のサンプル
   :header-rows: 1
   :widths: 28 47 25

   * - ファイル
     - 内容
     - 必要なもの
   * - :download:`ch00_structure.py <../examples/ch00_structure.py>`
     - 本書の構成図（各章の主な前提の関係）を Graphviz で描く。
     - Graphviz
   * - :download:`ch01_patterns.py <../examples/ch01_patterns.py>`
     - 身の回りの対称性を持つ図形（雪の結晶、和柄の文様、3 種類の対称性）を描く。
     - ``plot_utils.py``、``symmetry.py``、NumPy、matplotlib
   * - :download:`ch02_isometries.py <../examples/ch02_isometries.py>`
     - 平面の等長変換（平行移動・回転・鏡映・映進）とその合成。
     - ``plot_utils.py``、``symmetry.py``、NumPy、matplotlib、ffmpeg（動画を作る場合）

第 II 部
--------

.. list-table:: 第 II 部のサンプル
   :header-rows: 1
   :widths: 28 47 25

   * - ファイル
     - 内容
     - 必要なもの
   * - :download:`ch03_groups.py <../examples/ch03_groups.py>`
     - 有限集合と演算の組が群かどうかを、群の公理に従って調べる。
     - なし
   * - :download:`ch03_square_group.py <../examples/ch03_square_group.py>`
     - 正方形の 8 つの対称変換と、そのケーリー表（二面体群 D4）。
     - ``plot_utils.py``、``symmetry.py``、NumPy、matplotlib、ffmpeg（動画を作る場合）
   * - :download:`ch04_cayley_graph.py <../examples/ch04_cayley_graph.py>`
     - 二面体群 D_n のケーリーグラフを Graphviz の dot 言語で書き出す。
     - ``rosette.py``、``symmetry.py``、Graphviz
   * - :download:`ch04_subgroups.py <../examples/ch04_subgroups.py>`
     - 二面体群 D_4 の部分群と剰余類を調べる。
     - ``ch04_cayley_graph.py``、``plot_utils.py``、``rosette.py``、``symmetry.py``、NumPy、matplotlib、Graphviz
   * - :download:`ch05_homomorphisms.py <../examples/ch05_homomorphisms.py>`
     - 準同型・同型・正規部分群・商群を、二面体群で確かめる。
     - ``ch04_subgroups.py``、``perm.py``、``plot_utils.py``、``rosette.py``、``symmetry.py``、``tiling.py``、NumPy、matplotlib
   * - :download:`ch06_burnside.py <../examples/ch06_burnside.py>`
     - 群作用による数え上げ：バーンサイドの補題を総当たりで確かめる。
     - ``perm.py``、``plot_utils.py``、``rosette.py``、``symmetry.py``、``tiling.py``、NumPy、matplotlib

第 III 部
---------

.. list-table:: 第 III 部のサンプル
   :header-rows: 1
   :widths: 28 47 25

   * - ファイル
     - 内容
     - 必要なもの
   * - :download:`ch07_polyhedral_groups.py <../examples/ch07_polyhedral_groups.py>`
     - 正多面体の回転の群を求め、元の個数と回転の種類を数える。
     - ``perm.py``、NumPy
   * - :download:`ch07_rosettes.py <../examples/ch07_rosettes.py>`
     - ロゼット模様（C_n と D_n の対称性を持つ模様）を描く。
     - ``plot_utils.py``、``rosette.py``、``symmetry.py``、NumPy、matplotlib、Pillow
   * - :download:`ch08_flowchart.py <../examples/ch08_flowchart.py>`
     - フリーズ群を判定するフローチャートを Graphviz で描く。
     - ``frieze.py``、Graphviz
   * - :download:`ch08_frieze_groups.py <../examples/ch08_frieze_groups.py>`
     - 7 種類のフリーズ群の模様を描く。
     - ``frieze.py``、``plot_utils.py``、``symmetry.py``、NumPy、matplotlib
   * - :download:`ch08_frieze_video.py <../examples/ch08_frieze_video.py>`
     - モチーフからフリーズ模様ができる過程を動画にする。
     - ``frieze.py``、``plot_utils.py``、matplotlib、ffmpeg（動画を作る場合）
   * - :download:`ch09_lattices.py <../examples/ch09_lattices.py>`
     - 格子と基本平行四辺形、平面のブラベー格子 5 種類を描く。
     - ``frieze.py``、``plot_utils.py``、``tiling.py``、``wallpaper.py``、NumPy、matplotlib
   * - :download:`ch09_restriction.py <../examples/ch09_restriction.py>`
     - 結晶学的制限定理（格子を保つ回転は 2・3・4・6 回に限る）を確かめる。
     - ``plot_utils.py``、``symmetry.py``、``tiling.py``、NumPy、matplotlib
   * - :download:`ch10_flowchart.py <../examples/ch10_flowchart.py>`
     - 壁紙群を判定するフローチャートを Graphviz で描く。
     - ``frieze.py``、Graphviz
   * - :download:`ch10_fundamental_domain.py <../examples/ch10_fundamental_domain.py>`
     - 壁紙群の基本領域を描き、その正しさを確かめる。
     - ``ch10_wallpaper_patterns.py``、``frieze.py``、``plot_utils.py``、``symmetry.py``、``wallpaper.py``、matplotlib
   * - :download:`ch10_orbifold_count.py <../examples/ch10_orbifold_count.py>`
     - オービフォールド記法の「値段」の合計が 2 になる記号を数え上げる。
     - なし
   * - :download:`ch10_wallpaper_patterns.py <../examples/ch10_wallpaper_patterns.py>`
     - 17 種類の壁紙群の模様を描く。
     - ``frieze.py``、``plot_utils.py``、``wallpaper.py``、NumPy、matplotlib
   * - :download:`ch10_wallpaper_video.py <../examples/ch10_wallpaper_video.py>`
     - 基本領域から平面が埋まる過程を動画にする（壁紙群 p4g）。
     - ``frieze.py``、``plot_utils.py``、``symmetry.py``、``wallpaper.py``、NumPy、matplotlib、ffmpeg（動画を作る場合）

第 IV 部
--------

.. list-table:: 第 IV 部のサンプル
   :header-rows: 1
   :widths: 28 47 25

   * - ファイル
     - 内容
     - 必要なもの
   * - :download:`ch11_uniform_tilings.py <../examples/ch11_uniform_tilings.py>`
     - 正則タイリング 3 種類とアルキメデスタイリング 8 種類を描き、頂点配置を確かめる。
     - ``plot_utils.py``、``polytiles.py``、matplotlib
   * - :download:`ch11_vertex_types.py <../examples/ch11_vertex_types.py>`
     - 1 つの頂点のまわりに正多角形をすき間なく集める方法（頂点配置）を列挙する。
     - ``plot_utils.py``、``polytiles.py``、NumPy、matplotlib
   * - :download:`ch12_escher.py <../examples/ch12_escher.py>`
     - 正方形のタイルの辺を曲線に置き換えて、エッシャー風のタイルを作る。
     - ``plot_utils.py``、``symmetry.py``、NumPy、matplotlib、ffmpeg（動画を作る場合）
   * - :download:`ch12_simple_tiles.py <../examples/ch12_simple_tiles.py>`
     - 1 種類の多角形で平面をタイリングする例を描く。
     - ``plot_utils.py``、``polytiles.py``、``symmetry.py``、``tiling.py``、NumPy、matplotlib
   * - :download:`ch13_diffraction.py <../examples/ch13_diffraction.py>`
     - ペンローズタイリングの頂点に原子を置いたときの回折像を、2 次元フーリエ変換で計算する。
     - ``penrose.py``、``plot_utils.py``、NumPy、matplotlib
   * - :download:`ch13_nonperiodic.py <../examples/ch13_nonperiodic.py>`
     - 非周期タイリングの例と、アインシュタイン・タイル「ハット」の形を描く。
     - ``plot_utils.py``、``polytiles.py``、NumPy、matplotlib
   * - :download:`ch13_penrose_substitution.py <../examples/ch13_penrose_substitution.py>`
     - 置換（インフレーション）を繰り返してペンローズタイリングを作る。
     - ``penrose.py``、``plot_utils.py``、NumPy、matplotlib、ffmpeg（動画を作る場合）
   * - :download:`ch13_pentagrid.py <../examples/ch13_pentagrid.py>`
     - ド・ブラウンの五重格子法でペンローズタイリングを描く。
     - ``penrose.py``、``plot_utils.py``、NumPy、matplotlib、Pillow
   * - :download:`ch14_disk.py <../examples/ch14_disk.py>`
     - ポアンカレ円板の測地線、距離、円に関する鏡映を描く。
     - ``hyperbolic.py``、``plot_utils.py``、NumPy、matplotlib
   * - :download:`ch14_spherical.py <../examples/ch14_spherical.py>`
     - 正多面体を球面に投影し、球面タイリング {p, q} として描く。
     - ``plot_utils.py``、NumPy、matplotlib
   * - :download:`ch14_tiling.py <../examples/ch14_tiling.py>`
     - ポアンカレ円板に双曲タイリング {p, q} を描く。
     - ``hyperbolic.py``、``plot_utils.py``、NumPy、matplotlib、Pillow、ffmpeg（動画を作る場合）

第 V 部・第 VI 部
-----------------

.. list-table:: 第 V 部・第 VI 部のサンプル
   :header-rows: 1
   :widths: 28 47 25

   * - ファイル
     - 内容
     - 必要なもの
   * - :download:`ch15_detect.py <../examples/ch15_detect.py>`
     - 画像の自己相関を FFT で求め、模様の格子と回転の対称性を調べる。
     - ``farris.py``、``plot_utils.py``、NumPy、matplotlib、SciPy
   * - :download:`ch15_farris.py <../examples/ch15_farris.py>`
     - 複素関数の和で、ロゼット・壁紙・カラー対称性の模様を描く（Farris の手法）。
     - ``farris.py``、``plot_utils.py``、NumPy、matplotlib、Pillow、ffmpeg（動画を作る場合）
   * - :download:`ch15_generator.py <../examples/ch15_generator.py>`
     - 基本領域に置いた図形（モチーフ）と群の生成元から、対称な模様を作る。
     - ``plot_utils.py``、``symmetry.py``、``tiling.py``、NumPy、matplotlib
   * - :download:`ch16_fold.py <../examples/ch16_fold.py>`
     - シェーダーと同じ「座標の折り畳み」を numpy で行い、模様を描く。
     - ``plot_utils.py``、NumPy、matplotlib、Pillow
   * - :download:`ch17_applications.py <../examples/ch17_applications.py>`
     - 対称性の応用（分子の対称性、ルービックキューブの群、対称性の破れ、セルオートマトン）。
     - ``plot_utils.py``、``symmetry.py``、NumPy、matplotlib

WebGL デモのシェーダー
----------------------

本文の WebGL デモで実行しているフラグメントシェーダーである。GLSL ES 3.00（WebGL 2）で書いてあり、\ :ref:`第 16 章 <ch16>`\ で説明する仕組みで html に埋め込んでいる。

.. list-table:: WebGL デモのシェーダー
   :header-rows: 1
   :widths: 28 52 20

   * - ファイル
     - 内容
     - 使用箇所
   * - :download:`farris.frag <../examples/glsl/farris.frag>`
     - 複素関数の和で対称な模様を描くフラグメントシェーダー（Farris の手法）。
     - :ref:`第 15 章 <ch15>`
   * - :download:`fold_p4m.frag <../examples/glsl/fold_p4m.frag>`
     - 鏡映による折り畳みで、壁紙群 p1・pm・pmm・p4m の模様を描くフラグメントシェーダー。
     - :ref:`第 16 章 <ch16>`
   * - :download:`hex_p6m.frag <../examples/glsl/hex_p6m.frag>`
     - 六角格子の座標と回転の折り畳みで、壁紙群 p6・p6m の模様を描くフラグメントシェーダー。
     - :ref:`第 16 章 <ch16>`
   * - :download:`hyperbolic.frag <../examples/glsl/hyperbolic.frag>`
     - ポアンカレ円板に双曲タイリング {p, q} を描くフラグメントシェーダー。
     - :ref:`第 14 章 <ch14>`、:ref:`第 16 章 <ch16>`
   * - :download:`kaleidoscope.frag <../examples/glsl/kaleidoscope.frag>`
     - 万華鏡：ロゼット群 :math:`C_n` と :math:`D_n` の模様を描くフラグメントシェーダー。
     - :ref:`第 7 章 <ch07>`
   * - :download:`penrose.frag <../examples/glsl/penrose.frag>`
     - ド・ブラウンの五重格子法で、ペンローズタイリング（太い菱形と細い菱形）を描く。
     - :ref:`第 13 章 <ch13>`
   * - :download:`rotate_fold.frag <../examples/glsl/rotate_fold.frag>`
     - 回転の折り畳みの仕組みを示すフラグメントシェーダー。
     - :ref:`第 16 章 <ch16>`
   * - :download:`translate.frag <../examples/glsl/translate.frag>`
     - fract による平行移動の繰り返し（壁紙群 p1）を描くフラグメントシェーダー。
     - :ref:`第 16 章 <ch16>`
   * - :download:`wallpaper.frag <../examples/glsl/wallpaper.frag>`
     - 壁紙群 17 種類の模様を描くフラグメントシェーダー。
     - :ref:`第 10 章 <ch10>`
