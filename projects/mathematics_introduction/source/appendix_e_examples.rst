付録 E サンプルコード一覧
==================================================

本書のサンプルコードの一覧である。ファイル名のリンクからダウンロードできる。各ファイルの冒頭の docstring に、目的・方法・実行方法・関連する章を書いた。

実行方法
--------------------------------------------------

Python 3.12 以上と、numpy・matplotlib・scipy が必要である。図を作るサンプルは、共通の補助モジュール ``plot_utils.py``\ （:download:`ダウンロード <../examples/plot_utils.py>`）を同じフォルダーに置いて実行する。

.. code-block:: text
   :linenos:

   python ch09_primes.py          # 図をウィンドウに表示する
   python ch09_primes.py --save   # 図を ch09_primes.png としてカレントディレクトリーに保存する

「図」の列が「なし」のサンプルは、結果を文字で出力するだけである。本文に載せた実行結果は、Windows 上の Python 3.14 で実行したものである。乱数を使うサンプルはシードを固定しているので、同じ環境なら同じ結果になる。ライブラリーの版によっては、表示される桁が少し異なることがある。

静的検査
--------------------------------------------------

すべてのサンプルは、flake8（行長 120 文字まで）と mypy（strict）の検査を通している。設定ファイルは ``setup.cfg``\ （:download:`ダウンロード <../examples/setup.cfg>`）である。examples フォルダーで次のように実行する。

.. code-block:: text
   :linenos:

   python -m flake8 .
   python -m mypy .

一覧
--------------------------------------------------

.. list-table:: サンプルコードの一覧
   :header-rows: 1
   :widths: 28 22 42 8

   * - ファイル
     - 関連する章
     - 内容
     - 図
   * - :download:`ch03_truth_table.py <../examples/ch03_truth_table.py>`
     - :doc:`ch03_language_and_proof`
     - 命題論理の式の真理値表を総当たりで作り、ド・モルガンの法則や対偶の同値性を確かめる
     - なし
   * - :download:`ch05_continued_fraction.py <../examples/ch05_continued_fraction.py>`
     - :doc:`ch05_number_systems`
     - √2 の連分数展開で有理数近似を作り、誤差の減り方と浮動小数点数の限界を調べる
     - あり
   * - :download:`ch06_enumerate_rationals.py <../examples/ch06_enumerate_rationals.py>`
     - :doc:`ch06_foundations`
     - カルキン・ウィルフ列で正の有理数をもれなく重複なく数え上げる
     - あり
   * - :download:`ch07_linear_map.py <../examples/ch07_linear_map.py>`
     - :doc:`ch07_linear_algebra`
     - 2×2 行列による平面の線形変換を描き、固有ベクトルの方向のベクトルだけは像が同じ直線上にあることを確かめる
     - あり
   * - :download:`ch08_dihedral_group.py <../examples/ch08_dihedral_group.py>`
     - :doc:`ch08_algebra`
     - 正三角形の対称性を置換で表し、群表を作って群の公理と非可換性を確かめる
     - あり
   * - :download:`ch09_primes.py <../examples/ch09_primes.py>`
     - :doc:`ch09_number_theory`
     - エラトステネスの篩で素数を求め、素数の個数を素数定理の近似と比べる
     - あり
   * - :download:`ch09_toy_rsa.py <../examples/ch09_toy_rsa.py>`
     - :doc:`ch09_number_theory`
     - 小さな素数で RSA 暗号の鍵生成・暗号化・復号を試す（教育用。安全ではない）
     - なし
   * - :download:`ch12_taylor.py <../examples/ch12_taylor.py>`
     - :doc:`ch12_calculus_and_real_analysis`
     - sin x のテイラー多項式による近似と、次数による誤差の変化を調べる
     - あり
   * - :download:`ch13_euler_method.py <../examples/ch13_euler_method.py>`
     - :doc:`ch13_differential_equations`
     - オイラー法で微分方程式を解き、誤差が刻み幅に比例することを確かめる
     - あり
   * - :download:`ch13_logistic_map.py <../examples/ch13_logistic_map.py>`
     - :doc:`ch13_differential_equations`
     - ロジスティック写像の分岐図を描き、初期値鋭敏性を確かめる
     - あり
   * - :download:`ch14_domain_coloring.py <../examples/ch14_domain_coloring.py>`
     - :doc:`ch14_complex_analysis`
     - 複素関数を定義域彩色で描き、零点と極を見る
     - あり
   * - :download:`ch15_fourier_series.py <../examples/ch15_fourier_series.py>`
     - :doc:`ch15_functional_and_fourier_analysis`
     - 矩形波のフーリエ級数の部分和を描き、ギブズ現象を数値で確かめる
     - あり
   * - :download:`ch16_counting.py <../examples/ch16_counting.py>`
     - :doc:`ch16_discrete_mathematics`
     - 二項係数・カタラン数・完全順列の数を、総当たりと公式の 2 通りで求めて照合する
     - なし
   * - :download:`ch17_monte_carlo_clt.py <../examples/ch17_monte_carlo_clt.py>`
     - :doc:`ch17_probability`
     - モンテカルロ法で円周率を推定し、中心極限定理を数値実験で確かめる
     - あり
   * - :download:`ch19_newton_gradient.py <../examples/ch19_newton_gradient.py>`
     - :doc:`ch19_computational_mathematics`
     - ニュートン法の 2 次収束を確かめ、勾配降下法とニュートン法の軌跡を比べる
     - あり
