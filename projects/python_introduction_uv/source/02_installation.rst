インストールと初期設定
======================

この章では、uv をインストールし、使える状態にするまでを説明する。

インストール方法の比較
----------------------

uv は 1 つの実行ファイルなので、インストール方法がいくつかある。Windows で使える主な方法を\ :numref:`table-install-methods` に示す。

.. _table-install-methods:

.. list-table:: Windows での主なインストール方法
   :header-rows: 1
   :widths: 25 35 20 20

   * - 方法
     - コマンド
     - 更新方法
     - 特徴
   * - スタンドアロンインストーラー（公式）
     - ``powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"``
     - ``uv self update``
     - 公式が推奨する方法。Python が無くても入れられる
   * - winget
     - ``winget install --id=astral-sh.uv -e``
     - ``winget upgrade``
     - Windows の標準のパッケージマネージャーで管理できる
   * - pip
     - ``pip install uv``
     - ``pip install --upgrade uv``
     - 既に Python がある場合に手軽に入れられる
   * - pipx
     - ``pipx install uv``
     - ``pipx upgrade uv``
     - pip と同様だが、uv を専用の仮想環境に入れる

このほか、Scoop（``scoop install main/uv``）でも入れられる。macOS と Linux では、スタンドアロンインストーラー（``curl -LsSf https://astral.sh/uv/install.sh | sh``）や Homebrew（``brew install uv``）を使う。

どの方法で入れても、uv の機能は同じである。違いは、主に置き場所と更新方法である。特にこだわりが無ければ、スタンドアロンインストーラーを使うとよい。本書の動作確認では、既にあった Python に pip で入れた。

スタンドアロンインストーラーで入れる
------------------------------------

PowerShell で次のコマンドを実行する。

.. code-block:: ps1con
   :linenos:

   PS> powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

インターネット上のスクリプトを実行するため、``-ExecutionPolicy ByPass`` で実行ポリシーをこのコマンドに限って緩めている。スクリプトの中身を事前に確認したい場合は、``irm https://astral.sh/uv/install.ps1 | more`` で表示できる。

インストーラーは、``uv.exe``、``uvx.exe``、``uvw.exe`` を ``%USERPROFILE%\.local\bin`` に置き、このフォルダーをユーザーの PATH に追加する。PATH の変更は新しく開いたターミナルから有効になるため、インストール後はターミナルを開き直す。

特定のバージョンを入れたい場合は、URL にバージョンを含める。

.. code-block:: ps1con
   :linenos:

   PS> powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.13.12/install.ps1 | iex"

pip で入れる
------------

既に Python がある場合は、pip でも入れられる。

.. code-block:: ps1con
   :linenos:

   PS> pip install uv

pip で入れた場合、``uv.exe`` は Python の ``Scripts`` フォルダーに置かれる。このフォルダーが PATH に含まれていないと、``uv`` コマンドが見つからない。本書の動作確認環境でも、最初は次のようになった（エラーの 2 行目以降は省略した）。

.. code-block:: ps1con
   :linenos:

   PS> uv --version
   uv : The term 'uv' is not recognized as the name of a cmdlet, function, script file, or operable program.

この場合は、次のどちらかで対処する。

* ``python -m uv`` の形で実行する。uv の Python パッケージは、モジュールとしても実行できる。
* ``uv.exe`` のあるフォルダーを PATH に追加する。

``uv.exe`` の場所は、次のコマンドで調べられる。

.. code-block:: ps1con
   :linenos:

   PS> python -c "import uv; print(uv.find_uv_bin())"
   C:\Users\user\AppData\Local\Python\pythoncore-3.14-64\Scripts\uv.exe

このフォルダー（この例では ``...\pythoncore-3.14-64\Scripts``）を、「システムの詳細設定」→「環境変数」から、ユーザーの環境変数 ``Path`` に追加する。追加した後はターミナルを開き直す。

.. note::

   Python インストールマネージャー（新しい ``py`` コマンド）で入れた Python では、pip で入れたコマンドが PATH に出てこないことがある。上記の方法で ``Scripts`` フォルダーを PATH に追加すれば使えるようになる。

インストールの確認
------------------

ターミナルを開き直して、次のコマンドを実行する。バージョンが表示されれば、インストールは完了である。

.. code-block:: ps1con
   :linenos:

   PS> uv --version
   uv 0.13.12 (093e301bd 2026-12-01 x86_64-pc-windows-msvc)
   PS> uvx --version
   uvx 0.13.12 (093e301bd 2026-12-01 x86_64-pc-windows-msvc)
   PS> (Get-Command uv).Source
   C:\Users\user\AppData\Local\Python\pythoncore-3.14-64\Scripts\uv.exe

``uvx`` は、ツールを実行するための ``uv tool run`` の短縮形である（:doc:`09_tools`）。

コマンドの一覧と詳しい説明は、``uv help`` で表示できる。サブコマンドの説明は ``uv help add`` や ``uv add --help`` のようにして表示する。

uv の更新
---------

uv は頻繁に更新されるため、時々新しいバージョンに更新するとよい。更新方法は、インストール方法によって異なる。

スタンドアロンインストーラーで入れた場合は、``uv self update`` で更新できる。それ以外の方法で入れた場合、``uv self update`` は使えない。pip で入れた環境で実行すると、次のようになる。

.. code-block:: ps1con
   :linenos:

   PS> uv self update
   error: Self-update is only available for uv binaries installed via the standalone installation scripts.

   If you installed uv with pip, brew, or another package manager, update uv with `pip install --upgrade`, `brew upgrade`, or similar.

この場合は、メッセージのとおり ``pip install --upgrade uv`` で更新する。

シェル補完の設定
----------------

PowerShell でサブコマンドやオプションを Tab キーで補完できるようにするには、PowerShell のプロファイルに補完の設定を追加する。

.. code-block:: ps1con
   :linenos:

   PS> if (-not (Test-Path $PROFILE)) { New-Item -ItemType File -Path $PROFILE -Force }
   PS> Add-Content -Path $PROFILE -Value '(& uv generate-shell-completion powershell) | Out-String | Invoke-Expression'
   PS> Add-Content -Path $PROFILE -Value '(& uvx --generate-shell-completion powershell) | Out-String | Invoke-Expression'

1 行目は、プロファイルのファイルが無い場合に作成する。設定は、新しく開いた PowerShell から有効になる。プロファイルの読み込みには、スクリプトの実行が許可されている必要がある（:doc:`appendix_b_troubleshooting`）。

アンインストール
----------------

uv をアンインストールする場合は、まず uv が作成したデータを削除する。

.. code-block:: ps1con
   :linenos:

   PS> uv cache clean
   PS> Remove-Item -Recurse -Force "$(uv python dir)"
   PS> Remove-Item -Recurse -Force "$(uv tool dir)"

それぞれ、キャッシュ、uv がインストールした Python、uv でインストールしたツールを削除する。その後、インストール方法に応じて uv 本体を削除する。

* スタンドアロンインストーラーの場合：``%USERPROFILE%\.local\bin`` の ``uv.exe``、``uvx.exe``、``uvw.exe`` を削除する。
* pip の場合：``pip uninstall uv`` を実行する。
* winget の場合：``winget uninstall --id=astral-sh.uv -e`` を実行する。

プロジェクトのフォルダーにある ``.venv`` は、プロジェクトごとに削除する。
