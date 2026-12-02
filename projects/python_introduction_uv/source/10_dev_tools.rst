開発ツールとの連携
==================

テスト（pytest）、型検査（mypy）、リンター・フォーマッター（ruff）などの開発ツールは、品質を保つために欠かせない。この章では、これらのツールを uv のプロジェクトで管理し、実行する方法を説明する。最後に、uv に組み込まれた実験的な開発支援コマンドを紹介する。

開発ツールを依存グループで管理する
----------------------------------

開発ツールは、開発用の依存グループ（:doc:`05_dependencies`）に追加する。

.. code-block:: ps1con
   :linenos:

   PS> uv add --dev pytest mypy ruff

この方法には、次の利点がある。

* **バージョンがそろう**：ツールのバージョンも ``uv.lock`` に記録されるため、チームの全員と CI が同じバージョンを使う。ツールのバージョンが違うために「手元では通るが CI で失敗する」ということが起こらない。
* **準備が要らない**：``uv sync`` や ``uv run`` を実行するだけで、ツールも入る。
* **本番環境に入らない**：``uv sync --no-dev`` で、開発用のツールを除いて環境を作れる。

ツールは ``uv run`` で実行する。

.. list-table:: 開発ツールの実行
   :header-rows: 1
   :widths: 40 60

   * - コマンド
     - 内容
   * - ``uv run pytest``
     - テストを実行する
   * - ``uv run mypy src tests``
     - 型検査を行う
   * - ``uv run ruff check``
     - リンターでコードを検査する
   * - ``uv run ruff format``
     - コードを整形する

テストの実行
------------

``examples/ch05_wordcount`` には、単語を数える処理のテストがある。

.. literalinclude:: ../examples/ch05_wordcount/tests/test_core.py
   :language: python
   :linenos:
   :caption: examples/ch05_wordcount/tests/test_core.py

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch05_wordcount
   PS> uv run pytest
   ============================= test session starts =============================
   platform win32 -- Python 3.14.6, pytest-9.2.0, pluggy-1.7.0
   rootdir: C:\work\examples\ch05_wordcount
   configfile: pyproject.toml
   testpaths: tests
   collected 4 items

   tests\test_core.py ....                                                  [100%]

   ============================== 4 passed in 0.13s ==============================

このプロジェクトは src レイアウトだが、``uv run`` はプロジェクト自体を ``.venv`` にインストールしてから実行するため、テストから ``from wordcount.core import ...`` で読み込める。``sys.path`` を書き換えたり、``conftest.py`` で工夫したりする必要はない。

型検査とリンター
----------------

.. code-block:: ps1con
   :linenos:

   PS> uv run mypy src tests
   Success: no issues found in 3 source files
   PS> uv run ruff check
   All checks passed!

mypy は、``.venv`` に入っている rich などの型情報も読んで検査する。そのため、mypy はプロジェクトの環境で動かす必要がある。``uvx mypy`` では、依存パッケージの型情報が見つからない。

ツールの設定は pyproject.toml にまとめる
----------------------------------------

多くのツールは、``pyproject.toml`` の ``[tool.<ツール名>]`` テーブルから設定を読む。``examples/ch05_wordcount/pyproject.toml`` では、次の設定を書いている。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（抜粋）

   [tool.pytest]
   testpaths = ["tests"]

   [tool.ruff]
   line-length = 120

``[tool.pytest]`` はテストを探すフォルダー、``[tool.ruff]`` は 1 行の最大文字数を指定している。ruff の既定の最大文字数は 88 文字である。mypy の設定も ``[tool.mypy]`` に書ける。

.. note::

   本書のサンプルコードでは、flake8 と mypy の設定を ``examples/setup.cfg`` に共通の設定として置いている（:doc:`appendix_c_examples`）。flake8 は ``pyproject.toml`` から設定を読めないためである。mypy は、プロジェクトのフォルダーから親フォルダーへ向かって設定ファイルを探すため、このファイルが使われる。日本語版の Windows では、mypy が ``setup.cfg`` を cp932 として読むことがあるため、このファイルには ASCII 文字だけを使っている。

uv に組み込まれた開発支援コマンド（実験的）
-------------------------------------------

uv 0.13.12 には、開発ツールを呼び出す次の 3 つのコマンドがある。いずれも実験的な機能であり、実行すると警告が表示される。今後、仕様が変わる可能性があるため、ここでは紹介にとどめる。

.. list-table:: 実験的な開発支援コマンド
   :header-rows: 1
   :widths: 20 30 50

   * - コマンド
     - 使うツール
     - 内容
   * - ``uv format``
     - ruff
     - プロジェクトのコードを整形する
   * - ``uv check``
     - ty（Astral 社の型検査ツール）
     - プロジェクトのコードの型を検査する
   * - ``uv audit``
     - なし（uv 自身）
     - 依存パッケージに既知の脆弱性がないか調べる

これらのコマンドは、必要なツールを自動でダウンロードして実行する。依存グループに追加する必要はない。

uv format
^^^^^^^^^

.. code-block:: ps1con
   :linenos:

   PS> uv format --check
   warning: `uv format` is experimental and may change without warning. Pass `--preview-features format-command` to disable this warning.
   Would reformat: src\wordcount\__init__.py
   1 file would be reformatted, 2 files already formatted

``--check`` を付けると、ファイルを変更せずに、整形が必要なファイルを報告する。``--diff`` を付けると変更内容を表示し、オプションを付けなければ実際に整形する。この例は、``[tool.ruff]`` で行の長さを設定する前に実行したもので、既定の 88 文字を超える行が見つかった。設定は ruff と同じく ``[tool.ruff]`` から読まれる。

uv check
^^^^^^^^

.. code-block:: ps1con
   :linenos:

   PS> uv check
   warning: `uv check` is experimental and may change without warning. Pass `--preview-features check-command` to disable this warning.
   All checks passed!

ty は、Astral 社が開発している Rust 製の型検査ツールである。mypy と同じく型ヒントを検査するが、検査の基準が完全に同じとは限らない。

uv audit
^^^^^^^^

.. code-block:: ps1con
   :linenos:

   PS> uv audit
   warning: `uv audit` is experimental and may change without warning. Pass `--preview-features audit-command` to disable this warning.
   Resolved 17 packages in 2ms
   Found no known vulnerabilities and no adverse project statuses in 16 packages

``uv.lock`` に記録されたパッケージについて、脆弱性のデータベースに登録されたものがないかを調べる。この例では問題は見つからなかった。インストール済みのツールを調べる ``uv tool audit`` もある。

.. note::

   警告を表示したくない場合は、警告の文にあるとおり ``--preview-features format-command`` のようにオプションを付ける。実験的な機能を CI などで使う場合は、uv のバージョンを固定し、更新時に動作を確認するとよい。
