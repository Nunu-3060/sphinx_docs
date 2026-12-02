単体スクリプトの実行
====================

ちょっとした作業の自動化などで、1 つのファイルだけからなる Python のスクリプトを書くことは多い。このようなスクリプトが外部のパッケージを使う場合、従来は「どのパッケージが必要か」を別のファイルや口頭で伝える必要があった。この章では、スクリプト自身に必要なパッケージを書き込み、uv で実行する方法を説明する。

インラインスクリプトメタデータ（PEP 723）
-----------------------------------------

PEP 723 は、スクリプトの先頭のコメントに、必要な Python のバージョンと依存パッケージを書く方法を定めている。これをインラインスクリプトメタデータと呼ぶ。

.. code-block:: python
   :linenos:

   # /// script
   # requires-python = ">=3.14"
   # dependencies = [
   #     "httpx>=0.29.0",
   #     "rich>=15.0.0",
   # ]
   # ///

``# /// script`` から ``# ///`` までの各行は、先頭の ``#`` と空白を取り除くと TOML になる。書ける項目は ``pyproject.toml`` の ``[project]`` の一部と同じで、主に ``requires-python`` と ``dependencies`` を使う。

コメントなので、Python 自体はこの部分を無視する。uv などの対応したツールがこの部分を読み、必要な環境を用意する。

スクリプトの作成
----------------

``uv init --script`` で、メタデータ付きのスクリプトの雛形を作れる。

.. code-block:: ps1con
   :linenos:

   PS> uv init --script pypi_latest.py --python 3.14
   Initialized script at `pypi_latest.py`
   PS> Get-Content pypi_latest.py
   # /// script
   # requires-python = ">=3.14"
   # dependencies = []
   # ///


   def main() -> None:
       print("Hello from pypi_latest.py!")


   if __name__ == "__main__":
       main()

依存パッケージは ``uv add --script`` で追加する。メタデータの ``dependencies`` が書き換えられる。

.. code-block:: ps1con
   :linenos:

   PS> uv add --script pypi_latest.py httpx rich
   Resolved 11 packages in 272ms
   PS> Get-Content pypi_latest.py -TotalCount 7
   # /// script
   # requires-python = ">=3.14"
   # dependencies = [
   #     "httpx>=0.29.0",
   #     "rich>=15.0.0",
   # ]
   # ///

既存のスクリプトにメタデータを追加する場合も、``uv add --script`` を使える。メタデータが無ければ、先頭に追加される。もちろん、エディターで直接書いてもよい。

スクリプトの実行
----------------

メタデータ付きのスクリプトは、``uv run`` で実行する。サンプルコード ``examples/ch08_script/pypi_latest.py`` は、PyPI に公開されているパッケージの最新バージョンを調べて表示する。

.. literalinclude:: ../examples/ch08_script/pypi_latest.py
   :language: python
   :linenos:
   :caption: examples/ch08_script/pypi_latest.py

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch08_script
   PS> uv run pypi_latest.py
      PyPI の最新バージョン
   ┌────────────┬────────────┐
   │ パッケージ │ バージョン │
   ├────────────┼────────────┤
   │ uv         │    0.13.12 │
   │ ruff       │     0.17.6 │
   │ httpx      │     0.29.0 │
   │ rich       │     15.0.0 │
   └────────────┴────────────┘

初めて実行したときは、この前にパッケージのインストールの表示が出る。

``uv run`` は、メタデータを読んで httpx と rich が入った環境を用意し、その環境でスクリプトを実行する。この環境はキャッシュの中に作られ、2 回目以降は再利用される。スクリプトのフォルダーには ``.venv`` などのファイルは作られない。

次の例は、スクリプトの中で ``sys.prefix`` を表示して、実行に使われた環境の場所を調べたものである。

.. code-block:: ps1con
   :linenos:

   PS> uv run info.py
   Installed 4 packages in 1.75s
   C:\Users\user\AppData\Local\uv\cache\environments-v2\info-ae2a24fb8a86fbd8

スクリプトをプロジェクトのフォルダーの中で実行した場合も、メタデータがあれば、プロジェクトの依存パッケージは使われない。スクリプトはメタデータだけに基づいて、プロジェクトとは独立した環境で実行される。

.. note::

   メタデータが無いスクリプトをプロジェクトの中で ``uv run`` すると、プロジェクトの ``.venv`` で実行される。プロジェクトの外では、uv が見つけた Python（:doc:`03_python_versions`）でそのまま実行される。どちらの場合も、使えるパッケージはその環境に入っているものだけである。

スクリプトのロック
------------------

インラインスクリプトメタデータには、バージョンの条件しか書かない。そのため、時間がたつと、同じスクリプトでも入るパッケージのバージョンが変わる。バージョンを固定したい場合は、``uv lock --script`` でスクリプト用のロックファイルを作る。

.. code-block:: ps1con
   :linenos:

   PS> uv lock --script pypi_latest.py
   Resolved 11 packages in 21ms
   PS> Get-ChildItem -Name
   pypi_latest.py
   pypi_latest.py.lock
   README.md

ロックファイルは、スクリプトと同じフォルダーに ``<スクリプト名>.lock`` という名前で作られる。ロックファイルがある場合、次のように動作する。

* ``uv run`` は、ロックファイルのバージョンでスクリプトを実行する。
* ``uv add --script`` は、メタデータと一緒にロックファイルも更新する。

スクリプトを他の人に渡すときは、ロックファイルも一緒に渡す。

ロックファイルを作らずに再現性を高める方法として、``exclude-newer`` もある。メタデータの ``[tool.uv]`` に日時を書くと、その日時より後に公開されたパッケージを無視して依存関係を解決する。

.. code-block:: python
   :linenos:

   # /// script
   # requires-python = ">=3.14"
   # dependencies = ["rich"]
   #
   # [tool.uv]
   # exclude-newer = "2025-06-01T00:00:00Z"
   # ///

この例では、2025 年 6 月 1 日の時点で最新だった rich 14.0.0 が使われる（執筆時点の最新は 15.0.0 である）。

メタデータを書かずに実行する
----------------------------

使い捨てのスクリプトであれば、メタデータを書かずに ``--with`` で依存パッケージを指定して実行することもできる。

.. code-block:: ps1con
   :linenos:

   PS> uv run --with httpx --with rich pypi_latest.py

ただし、メタデータがあるスクリプトに ``--with`` を付けると、メタデータのパッケージに加えて ``--with`` のパッケージも使われる。何度も実行するスクリプトなら、メタデータを書いておく方が、後で読んだときに必要なパッケージが分かりやすい。

ファイル名だけで実行する（macOS と Linux）
------------------------------------------

macOS と Linux では、スクリプトの 1 行目に次のような shebang を書き、実行権限を付けると、ファイル名だけで実行できる。

.. code-block:: python
   :linenos:

   #!/usr/bin/env -S uv run --script
   # /// script
   # requires-python = ">=3.14"
   # dependencies = ["httpx", "rich"]
   # ///

.. code-block:: console
   :linenos:

   $ chmod +x pypi_latest.py
   $ ./pypi_latest.py

``--script`` は、ファイルの拡張子に関係なく、Python のスクリプトとして扱う指定である。Windows ではこの方法は使えないため、``uv run pypi_latest.py`` のように実行する。

スクリプトかプロジェクトか
--------------------------

.. list-table:: スクリプトとプロジェクトの使い分け
   :header-rows: 1
   :widths: 30 35 35

   * - 項目
     - スクリプト（PEP 723）
     - プロジェクト
   * - ファイル数
     - 1 つ（とロックファイル）
     - ``pyproject.toml``、``uv.lock`` など複数
   * - 向いている用途
     - 作業の自動化、使い捨ての処理、他の人への共有
     - 複数のモジュールからなるアプリケーション、テストを書くもの
   * - 仮想環境
     - キャッシュの中に自動で作られる
     - プロジェクトの ``.venv``
   * - 開発用の依存グループ
     - なし
     - あり

スクリプトが大きくなってきたら、プロジェクトに移行するとよい。``uv init`` でプロジェクトを作り、メタデータの ``dependencies`` を ``uv add`` で追加すればよい。
