付録 C サンプルコード一覧
==========================

本書のサンプルコード 12 本の一覧を示す。いずれも Python のスクリプトで、単独で実行できる。引数なしで実行するとグラフをウィンドウに表示し、``--save`` を付けると同じ名前の PNG ファイルとして保存する。本文では各章の「サンプルコード」の節で、要となる関数を行番号付きで引用している。

動作環境
--------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 項目
     - 内容
   * - Python
     - 3.10 以降（``float | FloatArray`` のような型ヒントの書き方を使うため）
   * - ライブラリ
     - NumPy、SciPy、matplotlib
   * - 乱数
     - ``np.random.default_rng`` に固定の種を与えているので、何度実行しても同じ結果になる
   * - 図の文字
     - フォントの環境に左右されないよう、図中のラベルは英語で書いている

一覧
----

.. list-table::
   :header-rows: 1
   :widths: 24 46 18 12

   * - ファイル
     - 内容
     - 関連する章
     - 実行時間の目安
   * - :download:`falling_body_fit.py <../examples/falling_body_fit.py>`
     - 落下距離の模擬データに、モデル :math:`s = at` と :math:`s = bt^2` を最小二乗法で当てはめ、残差で比べる
     - :doc:`03_scientific_method`
     - 数秒
   * - :download:`measurement_error.py <../examples/measurement_error.py>`
     - 指数分布の母集団からとった標本平均の分布が正規分布に近づくこと（中心極限定理）と、95 % 信頼区間が真の平均を含む割合
     - :doc:`04_measurement_statistics`
     - 数秒
   * - :download:`p_hacking.py <../examples/p_hacking.py>`
     - 差がない 2 群を k 個の指標で検定し、どれか 1 つでも有意なら報告するときの偽陽性率と理論値 :math:`1 - 0.95^k`
     - :doc:`04_measurement_statistics`、:doc:`05_practice_of_science`
     - 数秒
   * - :download:`bayes_update.py <../examples/bayes_update.py>`
     - 硬貨の表が出る確率についての事後分布が、試行回数とともに更新される様子（グリッド計算）
     - :doc:`04_measurement_statistics`
     - 数秒
   * - :download:`regression_to_mean.py <../examples/regression_to_mean.py>`
     - 1 回目の成績が下位 10 % の人が、介入なしで 2 回目に改善して見える（平均への回帰）
     - :doc:`04_measurement_statistics`、:doc:`26_pseudoscience`
     - 数秒
   * - :download:`monte_carlo_pi.py <../examples/monte_carlo_pi.py>`
     - モンテカルロ法による円周率の推定と、誤差が :math:`1/\sqrt{N}` で小さくなること
     - :doc:`09_statistics_computer_science`
     - 数秒
   * - :download:`kepler_third_law.py <../examples/kepler_third_law.py>`
     - 8 惑星の軌道長半径と公転周期の両対数グラフと、傾き約 1.5（ケプラーの第 3 法則）
     - :doc:`10_physics`、:doc:`14_astronomy`、:doc:`20_scientific_revolution`
     - 数秒
   * - :download:`reaction_kinetics.py <../examples/reaction_kinetics.py>`
     - 可逆反応 A ⇌ B の濃度の時間変化と、平衡での :math:`[\mathrm{B}]/[\mathrm{A}] = k_f/k_b`
     - :doc:`11_chemistry`
     - 数秒
   * - :download:`lotka_volterra.py <../examples/lotka_volterra.py>`
     - ロトカ＝ヴォルテラ方程式による被食者と捕食者の個体数の周期的な変動（時系列と相図）
     - :doc:`12_biology`
     - 数秒
   * - :download:`sir_model.py <../examples/sir_model.py>`
     - SIR モデルで基本再生産数 :math:`R_0` を 1.5、2.5、4.0 と変えたときの流行の違い
     - :doc:`17_applied_science`
     - 数秒
   * - :download:`random_walk_diffusion.py <../examples/random_walk_diffusion.py>`
     - 2 次元格子上のランダムウォークの軌跡と、平均二乗変位が歩数に比例すること（拡散）
     - :doc:`23_connections`
     - 数秒
   * - :download:`logistic_chaos.py <../examples/logistic_chaos.py>`
     - ロジスティック写像の分岐図と、初期値の差 :math:`10^{-10}` が指数関数的に拡大する様子（カオス）
     - :doc:`28_limits_open_problems`
     - 数秒

実行時間は一般的なノートパソコンでの目安で、Python と matplotlib の起動の時間を含む。

実行方法
--------

ダウンロードしたファイルを置いたフォルダーで、次のように実行する。

.. code-block:: bash
   :linenos:

   python falling_body_fit.py           # グラフをウィンドウに表示する
   python falling_body_fit.py --save    # falling_body_fit.png に保存する

``--save`` を付けると、PNG ファイルはカレントディレクトリーに保存される。多くのスクリプトは、図のほかに推定した係数や割合などの数値も標準出力に表示する。ライブラリが入っていない場合は、``python -m pip install numpy scipy matplotlib`` で入れる。

各スクリプトは同じ構成で書かれている。先頭の docstring に目的・方法・実行方法・関連する章を書き、計算を行う短い関数（本文で引用しているもの）と、グラフを描く ``main`` 関数を分けている。パラメーターはファイルの先頭近くに定数として置いているので、値を変えて結果がどう変わるかを試すとよい。

静的検査
--------

すべてのスクリプトには型ヒントを付けており、次の 2 つの静的検査で違反がないことを確認している。設定ファイルは :download:`setup.cfg <../examples/setup.cfg>` である。

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - ツール
     - 設定
   * - flake8
     - PEP 8 に沿っているかを検査する。行の長さは 120 文字まで許容する
   * - mypy
     - ``strict = True`` で型を検査する

サンプルコードのフォルダーで次のように実行する。

.. code-block:: bash
   :linenos:

   python -m flake8 .
   python -m mypy --strict .
