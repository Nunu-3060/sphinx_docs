付録 A サンプルコード一覧
=========================

本書のサンプルコードは :download:`examples.zip <_generated/downloads/examples.zip>` にまとめてある。個々のファイルは、下の表のリンクからダウンロードできる。また、本付録の後半に全文を掲載した。

ファイルの一覧
--------------

.. list-table::
   :header-rows: 1
   :widths: 30 50 20

   * - ファイル
     - 内容
     - 主に使う章
   * - :download:`setup.cfg <../examples/setup.cfg>`
     - flake8（行長 120 文字まで）と mypy（``strict = True``）の設定
     - ―
   * - :download:`laplacian.py <../examples/laplacian.py>`
     - 差分によるラプラシアン（1 次元・2 次元、5 点・9 点、3 種類の境界条件、任意の形の領域）
     - 3、5、13 章
   * - :download:`models.py <../examples/models.py>`
     - 各モデルの反応項・一様な定常状態・ヤコビ行列
     - 7〜10 章
   * - :download:`solver.py <../examples/solver.py>`
     - 陽的オイラー法と半陰的スペクトル法
     - 5 章以降
   * - :download:`render.py <../examples/render.py>`
     - 配列を画像（PNG）や動画（MP4）として保存する
     - 全般
   * - :download:`diffusion.py <../examples/diffusion.py>`
     - 拡散方程式の数値解と解析解の比較、安定条件を破ったときの発散
     - 3、5 章
   * - :download:`reaction_ode.py <../examples/reaction_ode.py>`
     - 反応項だけの常微分方程式、平衡点の分類
     - 4 章
   * - :download:`fisher_kpp.py <../examples/fisher_kpp.py>`
     - 進行波の計算と速さの測定
     - 6 章
   * - :download:`turing_analysis.py <../examples/turing_analysis.py>`
     - 分散関係、チューリング不安定化の 4 条件の判定
     - 7 章
   * - :download:`swift_hohenberg.py <../examples/swift_hohenberg.py>`
     - Swift-Hohenberg 方程式、振幅方程式による安定性の境界
     - 8 章
   * - :download:`gray_scott.py <../examples/gray_scott.py>`
     - Gray-Scott モデルの計算と画像・動画の出力
     - 10 章
   * - :download:`parameter_map.py <../examples/parameter_map.py>`
     - Gray-Scott モデルのパラメータマップ
     - 10 章
   * - :download:`live_view.py <../examples/live_view.py>`
     - matplotlib のウィンドウで Gray-Scott モデルの計算をその場で表示する
     - 10 章
   * - :download:`spiral_wave.py <../examples/spiral_wave.py>`
     - Barkley モデルと Bär-Eiswirth のモデルによる螺旋波
     - 11 章
   * - :download:`growing_domain.py <../examples/growing_domain.py>`
     - 成長する 1 次元の領域上のパターン
     - 13 章
   * - :download:`webgl/gray_scott.html <../examples/webgl/gray_scott.html>`
     - Gray-Scott モデルの WebGL 版
     - 14 章
   * - :download:`webgl/spiral_wave.html <../examples/webgl/spiral_wave.html>`
     - 螺旋波の WebGL 版
     - 14 章

実行のしかた
------------

``examples`` フォルダで ``python <ファイル名>`` と実行する。``laplacian.py``、``models.py``、``solver.py``、``render.py`` は他のファイルから使う部品だが、``laplacian.py`` は単独で実行すると近似の精度を表示する。画像や動画は ``out`` フォルダに保存される。コマンドライン引数を受け取るファイルは、``--help`` を付けて実行すると使い方が表示される。

.. code-block:: console
   :linenos:

   python gray_scott.py --help

動画を保存するには ffmpeg が必要である。WebGL 版の HTML ファイルは、ブラウザで直接開けば動く。

コードの検査
------------

すべての Python ファイルは、次のコマンドで flake8 と mypy の検査を通ることを確認している。

.. code-block:: console
   :linenos:

   cd examples
   python -m flake8 --config setup.cfg .
   python -m mypy --config-file setup.cfg .

本書の図を作るスクリプト（``source/_scripts``）も、同じ ``setup.cfg`` で検査している。

ソースコード
------------

laplacian.py
^^^^^^^^^^^^

.. literalinclude:: ../examples/laplacian.py
   :linenos:

models.py
^^^^^^^^^

.. literalinclude:: ../examples/models.py
   :linenos:

solver.py
^^^^^^^^^

.. literalinclude:: ../examples/solver.py
   :linenos:

render.py
^^^^^^^^^

.. literalinclude:: ../examples/render.py
   :linenos:

diffusion.py
^^^^^^^^^^^^

.. literalinclude:: ../examples/diffusion.py
   :linenos:

reaction_ode.py
^^^^^^^^^^^^^^^

.. literalinclude:: ../examples/reaction_ode.py
   :linenos:

fisher_kpp.py
^^^^^^^^^^^^^

.. literalinclude:: ../examples/fisher_kpp.py
   :linenos:

turing_analysis.py
^^^^^^^^^^^^^^^^^^

.. literalinclude:: ../examples/turing_analysis.py
   :linenos:

swift_hohenberg.py
^^^^^^^^^^^^^^^^^^

.. literalinclude:: ../examples/swift_hohenberg.py
   :linenos:

gray_scott.py
^^^^^^^^^^^^^

.. literalinclude:: ../examples/gray_scott.py
   :linenos:

parameter_map.py
^^^^^^^^^^^^^^^^

.. literalinclude:: ../examples/parameter_map.py
   :linenos:

live_view.py
^^^^^^^^^^^^

.. literalinclude:: ../examples/live_view.py
   :linenos:

spiral_wave.py
^^^^^^^^^^^^^^

.. literalinclude:: ../examples/spiral_wave.py
   :linenos:

growing_domain.py
^^^^^^^^^^^^^^^^^

.. literalinclude:: ../examples/growing_domain.py
   :linenos:

webgl/gray_scott.html
^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: ../examples/webgl/gray_scott.html
   :language: html
   :linenos:

webgl/spiral_wave.html
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: ../examples/webgl/spiral_wave.html
   :language: html
   :linenos:

setup.cfg
^^^^^^^^^

.. literalinclude:: ../examples/setup.cfg
   :language: ini
   :linenos:
