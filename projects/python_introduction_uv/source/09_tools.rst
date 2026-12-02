ツールの利用
============

ruff（リンター）、httpie（HTTP クライアント）のように、Python で書かれたコマンドラインツールは多い。この章では、このようなツールを uv で実行・インストールする方法を説明する。pipx を使ったことがあれば、その代わりになる機能である。

uvx でツールを実行する
----------------------

``uvx`` は、ツールを一時的な環境に入れて実行する。``uv tool run`` の短縮形である。

.. code-block:: ps1con
   :linenos:

   PS> uvx ruff@0.17.6 --version
   Installed 1 package in 88ms
   ruff 0.17.6

``uvx`` は、指定したツールのパッケージを、キャッシュの中の専用の環境に入れてから実行する。プロジェクトの ``.venv`` やシステムの Python には何も入らない。2 回目以降はキャッシュの環境を再利用するため、すぐに実行される。

バージョンの指定
^^^^^^^^^^^^^^^^

``<ツール名>@<バージョン>`` の形でバージョンを指定できる。

.. list-table:: uvx でのバージョンの指定
   :header-rows: 1
   :widths: 40 60

   * - 書き方
     - 意味
   * - ``uvx ruff``
     - 初回は最新を使い、2 回目以降はキャッシュにあるバージョンを使う。``uv tool install`` でインストール済みなら、そのバージョンを使う
   * - ``uvx ruff@0.17.6``
     - 0.17.6 を使う
   * - ``uvx ruff@latest``
     - 最新バージョンを確認して使う
   * - ``uvx --from "ruff>=0.17,<0.18" ruff``
     - 条件を満たすバージョンを使う

コマンド名とパッケージ名が異なる場合
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``uvx`` は、コマンド名と同じ名前のパッケージを探す。httpie パッケージの ``http`` コマンドのように、名前が異なる場合は ``--from`` でパッケージ名を指定する。

.. code-block:: ps1con
   :linenos:

   PS> uvx --from httpie http --version
   Installed 17 packages in 2.80s
   3.2.4

ツールが追加のパッケージ（プラグインなど）を必要とする場合は、``--with`` で指定する。たとえば、``uvx --with mkdocs-material mkdocs serve`` は、mkdocs にテーマの mkdocs-material を加えて実行する。

uvx と uv run の使い分け
------------------------

``uvx`` はプロジェクトとは独立した環境で実行するため、プロジェクトの依存パッケージを読み込めない。次のように使い分ける。

.. list-table:: uvx と uv run の使い分け
   :header-rows: 1
   :widths: 20 40 40

   * - コマンド
     - 向いているツール
     - 例
   * - ``uvx``
     - プロジェクトのコードを読み込まずに動くツール
     - ruff、black、httpie、cookiecutter
   * - ``uv run``
     - プロジェクトのコードや依存パッケージを読み込むツール
     - pytest、mypy（依存パッケージの型情報を読む）

たとえば、pytest はテスト対象のプロジェクトのコードを import するため、プロジェクトの環境で動かす必要がある。``uvx pytest`` では、プロジェクトの依存パッケージが見つからずに失敗することが多い。このようなツールは、開発用の依存グループに追加して ``uv run pytest`` で実行する（:doc:`10_dev_tools`）。

ツールのインストール
--------------------

よく使うツールは、``uv tool install`` でインストールしておくと、``uvx`` を付けずにコマンド名だけで実行できる。

.. code-block:: ps1con
   :linenos:

   PS> uv tool install ruff
   Resolved 1 package in 15ms
   Installed 1 package in 104ms
    + ruff==0.17.6
   Installed 1 executable: ruff
   warning: `C:\Users\user\.local\bin` is not on your PATH. To use installed tools, run `$env:PATH = "C:\Users\user\.local\bin;$env:PATH"` or `uv tool update-shell`.

ツールは専用の仮想環境に入れられ、実行ファイル（``ruff.exe``）が ``%USERPROFILE%\.local\bin`` に置かれる。このフォルダーが PATH に無い場合は、6 行目のような警告が出る。``uv tool update-shell`` を実行すると、このフォルダーがユーザーの PATH に追加される。追加した後はターミナルを開き直す。

なお、スタンドアロンインストーラーで uv を入れた場合は、uv 自体も同じフォルダーに置かれるため、このフォルダーは既に PATH に入っている。

ツールの管理
------------

.. code-block:: ps1con
   :linenos:

   PS> uv tool list
   ruff v0.17.6
   - ruff
   PS> uv tool upgrade ruff
   Nothing to upgrade
   PS> uv tool dir --bin
   C:\Users\user\.local\bin
   PS> uv tool uninstall ruff
   Uninstalled 1 executable: ruff

.. list-table:: uv tool の主なコマンド
   :header-rows: 1
   :widths: 40 60

   * - コマンド
     - 意味
   * - ``uv tool install <パッケージ>``
     - ツールをインストールする
   * - ``uv tool list``
     - インストール済みのツールと、そのコマンドを表示する
   * - ``uv tool upgrade <パッケージ>`` / ``uv tool upgrade --all``
     - ツールを更新する
   * - ``uv tool uninstall <パッケージ>``
     - ツールを削除する
   * - ``uv tool dir``
     - ツールの仮想環境の置き場所を表示する（``--bin`` で実行ファイルの置き場所）
   * - ``uv tool update-shell``
     - 実行ファイルの置き場所を PATH に追加する

``uv tool install`` でも、``uvx`` と同じく ``ruff@0.17.6`` のようなバージョンの指定や、``--from``、``--with`` が使える。

pipx との比較
-------------

.. list-table:: pipx と uv の対応
   :header-rows: 1
   :widths: 50 50

   * - pipx
     - uv
   * - ``pipx run ruff``
     - ``uvx ruff``
   * - ``pipx install ruff``
     - ``uv tool install ruff``
   * - ``pipx list``
     - ``uv tool list``
   * - ``pipx upgrade-all``
     - ``uv tool upgrade --all``
   * - ``pipx uninstall ruff``
     - ``uv tool uninstall ruff``
   * - ``pipx ensurepath``
     - ``uv tool update-shell``

機能はほぼ同じだが、uv の方がインストールが速く、ツールを動かす Python も uv が自動で用意する。
