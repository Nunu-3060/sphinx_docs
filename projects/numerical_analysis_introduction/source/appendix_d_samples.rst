.. _app-d:

付録 D サンプル一覧
===================

本書のサンプルコードの一覧である。ファイル名のリンクから個別にダウンロードできる。すべてのサンプルをまとめた ZIP ファイルは次のリンクからダウンロードできる。

:download:`examples.zip（全サンプル） <_generated/examples.zip>`

使い方
------

- サンプルは章ごとのフォルダに分かれている。各フォルダのファイルは、同じフォルダの他のファイルだけを読み込むので、フォルダ単位で実行できる。
- 実行するには、サンプルのフォルダに移動して ``python ファイル名.py`` を実行する。グラフを描くサンプルは、PNG ファイルをカレントフォルダに保存する。
- exercises フォルダには、確認問題のうち実装の問題の解答がある。ファイル名の ``exNN_M`` は「NN 章の問 M」を表す。
- 必要なライブラリは NumPy・SciPy・matplotlib である（:ref:`1 章 <ch01>`\ を参照）。
- 型ヒントの検査（mypy）とコードの書き方の検査（flake8）の設定は ``setup.cfg`` にある。

.. code-block:: text
   :linenos:

   cd examples/ch04_nonlinear_equations
   python newton.py

一覧
----

.. include:: _generated/sample_list.inc
