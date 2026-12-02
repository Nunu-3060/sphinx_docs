付録 B トラブルシューティング
=============================

uv を使っていてよく出会う問題と、その対処方法をまとめる。

uv コマンドが見つからない
-------------------------

**症状**：``uv`` と入力すると、``The term 'uv' is not recognized ...`` というエラーになる。

**原因と対処**：

* インストール直後で、PATH の変更が反映されていない。ターミナルを開き直す。VS Code の統合ターミナルの場合は、VS Code 自体を再起動する。
* pip で入れたため、``uv.exe`` が PATH に無い ``Scripts`` フォルダーに置かれている。``python -m uv`` で実行するか、``Scripts`` フォルダーを PATH に追加する（:doc:`02_installation`）。
* ``uv tool install`` で入れたツールや、``uv python install`` で入れた ``python3.13`` などが見つからない場合は、``uv tool update-shell`` または ``uv python update-shell`` で ``%USERPROFILE%\.local\bin`` を PATH に追加する。

uv self update が失敗する
-------------------------

**症状**：``error: Self-update is only available for uv binaries installed via the standalone installation scripts.`` と表示される。

**対処**：スタンドアロンインストーラー以外で入れた uv は、入れた方法で更新する。pip なら ``pip install --upgrade uv``、winget なら ``winget upgrade --id=astral-sh.uv -e`` である（:doc:`02_installation`）。

Python について警告やエラーが出る
---------------------------------

**症状 1**：``warning: Failed to inspect Python interpreter from first executable in the search path at ...`` と表示される。

**原因と対処**：PATH 上に、壊れた（実体の無い）Python の実行ファイルがある。たとえば、アンインストールした Python を参照するショートカット（パッケージマネージャーが作るシムなど）が残っている場合に起こる。警告に示されたファイルを削除するか、そのフォルダーを PATH から外す。

**症状 2**：意図したものと異なるバージョンの Python が使われる。

**原因と対処**：uv は既定で、uv が管理する Python をシステムの Python より優先する。``uv python pin`` で ``.python-version`` を作り、使うバージョンを明示する。``uv python find`` で、どの Python が選ばれるかを確認できる（:doc:`03_python_versions`）。

依存関係を解決できない
----------------------

**症状**：``No solution found when resolving dependencies`` と表示される。

**原因と対処**：パッケージの条件が互いに矛盾している。エラーメッセージには、どの条件が衝突しているかが説明される。例を示す。

.. code-block:: text
   :linenos:
   :caption: エラーの例（抜粋）

   error: No solution found when resolving dependencies
     cause: Because your project depends on rich>=15 and rich==14.0.0, we can conclude that your project's requirements are unsatisfiable.

この例では、``pyproject.toml`` の ``rich>=15`` と、コマンドで指定した ``rich==14.0.0`` が衝突している。次の点を確認する。

* ``pyproject.toml`` の条件が厳しすぎないか
* ``requires-python`` の範囲が広すぎないか。uv はその範囲のすべての Python で動く組み合わせを探すため、古い Python に対応しないパッケージがあると解決できないことがある
* ワークスペースのメンバー間で、同じパッケージに矛盾する条件が付いていないか（:doc:`13_workspaces`）

ロックファイルが古いと言われる
------------------------------

**症状**：``The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.`` と表示される。

**原因と対処**：``pyproject.toml`` を変更した後、``uv lock`` を実行せずにコミットした。手元で ``uv lock`` を実行し、更新された ``uv.lock`` をコミットする（:doc:`06_lock_and_sync`）。

ハードリンクの警告が出る
------------------------

**症状**：``warning: Failed to hardlink files; falling back to full copy.`` と表示される。

**原因と対処**：キャッシュとプロジェクトが別のドライブにある。動作には問題ない。警告を消すには、環境変数 ``UV_LINK_MODE`` を ``copy`` にするか、``UV_CACHE_DIR`` でキャッシュをプロジェクトと同じドライブに置く（:doc:`14_configuration`）。

Activate.ps1 を実行できない
---------------------------

**症状**：``.venv\Scripts\Activate.ps1`` を実行すると、「このシステムではスクリプトの実行が無効になっているため」というエラーになる。

**対処**：``uv run`` を使えば有効化は不要である。どうしても有効化したい場合は、``Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`` で、現在のユーザーに限ってスクリプトの実行を許可する（:doc:`07_run`）。

mypy が setup.cfg を読めない
----------------------------

**症状**：mypy を実行すると、``UnicodeDecodeError: 'cp932' codec can't decode byte ...`` というエラーになる。

**原因と対処**：日本語版の Windows では、mypy が設定ファイル（``setup.cfg`` など）を cp932 として読むことがある。設定ファイルに日本語のコメントがあると、このエラーになる。設定ファイルには ASCII 文字だけを使うか、mypy の設定を ``pyproject.toml`` の ``[tool.mypy]`` に移す（TOML は UTF-8 として読まれる）。

パスが長すぎる
--------------

**症状**：深いフォルダーにあるプロジェクトで、パッケージのインストールが ``The filename or extension is too long`` などのエラーで失敗する。

**原因と対処**：Windows には、既定でパスの長さを 260 文字までに制限する仕組みがある。プロジェクトを浅いフォルダー（``C:\work`` など）に移すか、Windows の設定で長いパスを有効にする（グループポリシーの「Win32 の長いパスを有効にする」、またはレジストリの ``LongPathsEnabled`` を ``1`` にする）。

キャッシュが壊れた
------------------

**症状**：特定のパッケージのインストールだけが、不可解なエラーで失敗する。

**対処**：そのパッケージのキャッシュを削除してから再実行する。

.. code-block:: ps1con
   :linenos:

   PS> uv cache clean <パッケージ名>

それでも直らない場合は、``uv cache clean`` でキャッシュをすべて削除する。

Docker に接続できない
---------------------

**症状**：``docker`` コマンドを実行すると、``failed to connect to the docker API at npipe:////./pipe/docker_engine`` と表示される。

**原因と対処**：Docker Desktop が起動していない。Docker Desktop を起動し、起動が完了してから実行する（:doc:`15_ci_container`）。

社内ネットワークで証明書のエラーになる
--------------------------------------

**症状**：パッケージのダウンロードが、``invalid peer certificate`` などの証明書のエラーで失敗する。

**原因と対処**：プロキシサーバーなどが独自の証明書を使っている。その証明書が Windows の証明書ストアに登録されていれば、``--system-certs`` を付けるか、環境変数 ``UV_SYSTEM_CERTS`` を ``1`` にする。プロキシサーバーの設定は、環境変数 ``HTTPS_PROXY`` で行う（:doc:`14_configuration`）。
