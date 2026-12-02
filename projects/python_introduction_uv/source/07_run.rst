コマンドの実行
==============

この章では、プロジェクトの環境でコマンドを実行する ``uv run`` を説明する。uv を使った開発では、プログラムもテストもツールも、基本的に ``uv run`` を通して実行する。

uv run の基本
-------------

``uv run`` の後ろに、実行したいコマンドを書く。

.. code-block:: ps1con
   :linenos:

   PS> uv run python -c "import sys; print(sys.prefix)"
   C:\work\hello\.venv

``uv run`` は、プロジェクトの仮想環境 ``.venv`` を使ってコマンドを実行する。この例では、``sys.prefix`` が ``.venv`` を指しており、仮想環境の Python で実行されたことが分かる。

``uv run`` に指定できるものは、主に次の 4 種類である。

.. list-table:: uv run で実行できるもの
   :header-rows: 1
   :widths: 40 60

   * - 例
     - 意味
   * - ``uv run main.py``
     - Python のスクリプトファイルを実行する（``uv run python main.py`` と同じ）
   * - ``uv run -m http.server``
     - モジュールを実行する（``python -m`` と同じ）
   * - ``uv run pytest``
     - ``.venv`` にインストールされたコマンドを実行する
   * - ``uv run wordcount sample.txt``
     - ``[project.scripts]`` で定義したプロジェクトのコマンドを実行する

uv run の仕組み
---------------

``uv run`` は、コマンドを実行する前に、環境が最新であることを確認する（:numref:`fig-uv-run`）。

.. _fig-uv-run:

.. graphviz::
   :caption: uv run の処理の流れ
   :align: center

   digraph uvrun {
       rankdir=TB;
       node [shape=box, style="rounded,filled", fillcolor="#f5f5f5", fontsize=11];
       edge [fontsize=10, color="#666666"];

       find [label="1. プロジェクトを探す\n（カレントフォルダーから親へ pyproject.toml を探す）"];
       lock [label="2. uv.lock が pyproject.toml と合っているか確認する\n合っていなければ更新する（uv lock）", fillcolor="#fef7e0"];
       sync [label="3. .venv が uv.lock と合っているか確認する\n合っていなければ更新する（uv sync）", fillcolor="#e6f4ea"];
       exec [label="4. .venv の環境でコマンドを実行する", fillcolor="#e8f0fe"];

       find -> lock -> sync -> exec;
   }

#. カレントフォルダーから親フォルダーへ向かって ``pyproject.toml`` を探し、プロジェクトを見つける。
#. ``uv.lock`` が ``pyproject.toml`` と合っているか確認し、合っていなければ更新する。
#. ``.venv`` が ``uv.lock`` と合っているか確認し、合っていなければ更新する。
#. ``.venv`` の ``Scripts`` フォルダー（macOS と Linux では ``bin``）を PATH の先頭に加え、コマンドを実行する。

環境が既に最新であれば、2 と 3 の確認は数ミリ秒で終わる。そのため、毎回 ``uv run`` を通して実行しても待たされることはない。

この仕組みにより、次のような場面でも環境の更新を忘れることがない。

* ``git pull`` で、他の人が追加した依存パッケージを取り込んだとき
* ``pyproject.toml`` を手で編集したとき
* ブランチを切り替えて、依存パッケージが変わったとき

サンプルコードの実行
--------------------

``examples/ch05_wordcount`` を実行してみる。このプロジェクトは ``[project.scripts]`` で ``wordcount`` コマンドを定義している。

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch05_wordcount
   PS> uv run wordcount sample.txt --limit 5
      sample.txt（53 語）
   ┌──────┬─────────┬──────┐
   │ 順位 │ 単語    │ 回数 │
   ├──────┼─────────┼──────┤
   │    1 │ and     │    4 │
   │    2 │ uv      │    3 │
   │    3 │ pip     │    2 │
   │    4 │ project │    2 │
   │    5 │ python  │    2 │
   └──────┴─────────┴──────┘

初めて実行したときは、この前に ``.venv`` の作成とパッケージのインストールの表示が出る。``.venv`` が無くても、``uv run`` だけで実行まで進む。

ソースコードは次のとおりである。``main`` 関数が ``[project.scripts]`` から呼ばれる。

.. literalinclude:: ../examples/ch05_wordcount/src/wordcount/__init__.py
   :language: python
   :linenos:
   :caption: examples/ch05_wordcount/src/wordcount/__init__.py

単語を数える処理は、表示と分けて ``core.py`` に置いた。

.. literalinclude:: ../examples/ch05_wordcount/src/wordcount/core.py
   :language: python
   :linenos:
   :caption: examples/ch05_wordcount/src/wordcount/core.py

一時的にパッケージを追加して実行する（--with）
----------------------------------------------

``--with`` を使うと、プロジェクトに追加していないパッケージを、その実行のときだけ使える。

.. code-block:: ps1con
   :linenos:

   PS> uv run --with cowsay python -c "import cowsay; cowsay.cow('uv')"
   Installed 1 package in 112ms
     __
   | uv |
     ==
     \
      \
        ^__^
        (oo)\_______
        (__)\       )\/\
            ||----w |
            ||     ||

``--with`` で指定したパッケージは、``.venv`` には入らない。uv はキャッシュの中に一時的な環境を作り、それを ``.venv`` に重ねて実行する。``pyproject.toml`` も ``uv.lock`` も変わらないため、ちょっと試したいパッケージがある場合に便利である。

uv run の主なオプション
-----------------------

.. list-table:: uv run の主なオプション
   :header-rows: 1
   :widths: 30 70

   * - オプション
     - 意味
   * - ``--with <パッケージ>``
     - その実行のときだけパッケージを追加する
   * - ``--no-sync``
     - ``uv.lock`` と ``.venv`` の確認・更新を行わずに実行する
   * - ``--locked``
     - ``uv.lock`` が最新でなければエラーにする（:doc:`06_lock_and_sync`）
   * - ``--frozen``
     - ``uv.lock`` を確認せず、そのまま使う
   * - ``--group <名前>`` / ``--no-dev``
     - 入れる依存グループを選ぶ（:doc:`05_dependencies`）
   * - ``--python <バージョン>``
     - 使う Python を指定する（:doc:`03_python_versions`）
   * - ``--env-file <ファイル>``
     - ``.env`` 形式のファイルから環境変数を読み込んで実行する
   * - ``--no-project``
     - プロジェクトを探さずに実行する
   * - ``--directory <フォルダー>``
     - 指定したフォルダーに移動してから実行する
   * - ``--package <名前>``
     - ワークスペースのメンバーを指定する（:doc:`13_workspaces`）

仮想環境を有効化する方法との比較
--------------------------------

uv で作った ``.venv`` は、通常の仮想環境である。従来どおり有効化して使うこともできる。

.. code-block:: ps1con
   :linenos:

   PS> .venv\Scripts\Activate.ps1
   (hello) PS> python main.py
   Hello from hello!
   (hello) PS> deactivate

PowerShell で ``Activate.ps1`` を実行するには、スクリプトの実行が許可されている必要がある。許可されていない場合は、「このシステムではスクリプトの実行が無効になっているため」というエラーになる。この場合は、現在のユーザーに限って実行ポリシーを変更する。

.. code-block:: ps1con
   :linenos:

   PS> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

有効化した状態では ``python`` や ``pytest`` を直接実行できるが、``uv run`` と違って環境の確認・更新は行われない。``git pull`` の後などには、自分で ``uv sync`` を実行する必要がある。本書では、常に ``uv run`` を使う方法を勧める。

.. list-table:: uv run と有効化の比較
   :header-rows: 1
   :widths: 30 35 35

   * - 項目
     - ``uv run``
     - 有効化（``Activate.ps1``）
   * - 環境の自動更新
     - ある
     - ない（``uv sync`` が必要）
   * - 実行ポリシーの変更
     - 不要
     - 必要な場合がある
   * - 入力の手間
     - 毎回 ``uv run`` を付ける
     - 一度有効化すれば短く書ける

VS Code との連携
----------------

VS Code の Python 拡張機能は、プロジェクトのフォルダーにある ``.venv`` を自動で見つける。見つからない場合は、コマンドパレットの「Python: Select Interpreter」（Python: インタープリターを選択）で ``.venv\Scripts\python.exe`` を選ぶ。

VS Code でコードの補完や型検査を正しく働かせるには、先に ``uv sync`` を実行して ``.venv`` にパッケージを入れておく。VS Code の統合ターミナルでは、選んだ仮想環境が自動で有効化されることがある。その場合も、``uv run`` を使えば環境の更新漏れが起こらない。
