付録 E 参考文献
===============

本書の執筆にあたって参照した資料と、さらに学ぶための資料を示す。いずれも執筆時点（2026 年 12 月）で確認した。

uv の公式資料
-------------

* `uv のドキュメント <https://docs.astral.sh/uv/>`_\ ：uv の公式ドキュメント。機能ごとの説明（Concepts）、手順の解説（Guides）、すべての設定とコマンドの一覧（Reference）がある。
* `uv の GitHub リポジトリ <https://github.com/astral-sh/uv>`_\ ：ソースコード、不具合の報告、変更履歴（CHANGELOG）。
* `Installing uv <https://docs.astral.sh/uv/getting-started/installation/>`_\ ：インストール方法とアンインストール方法。
* `Python versions <https://docs.astral.sh/uv/concepts/python-versions/>`_\ ：Python の探索順序と ``python-preference`` の説明。
* `Configuration files <https://docs.astral.sh/uv/concepts/configuration-files/>`_\ ：設定ファイルの場所と優先順位。
* `Package indexes <https://docs.astral.sh/uv/concepts/indexes/>`_\ ：インデックスの設定、認証、複数のインデックスの扱い。
* `Caching <https://docs.astral.sh/uv/concepts/cache/>`_\ ：キャッシュの仕組みと管理方法。
* `The uv build backend <https://docs.astral.sh/uv/concepts/build-backend/>`_\ ：uv_build の説明。
* `Using uv in Docker <https://docs.astral.sh/uv/guides/integration/docker/>`_\ ：Docker での使い方。
* `Using uv in GitHub Actions <https://docs.astral.sh/uv/guides/integration/github/>`_\ ：GitHub Actions での使い方。
* `astral-sh/setup-uv <https://github.com/astral-sh/setup-uv>`_\ ：GitHub Actions 用の公式アクション。

Python の標準仕様（PEP）
------------------------

* `PEP 440 – Version Identification and Dependency Specification <https://peps.python.org/pep-0440/>`_\ ：バージョン番号と、バージョンの条件の書き方。
* `PEP 517 – A build-system independent format for source trees <https://peps.python.org/pep-0517/>`_\ ：ビルドバックエンドの仕組み。
* `PEP 561 – Distributing and Packaging Type Information <https://peps.python.org/pep-0561/>`_\ ：``py.typed`` による型情報の配布。
* `PEP 621 – Storing project metadata in pyproject.toml <https://peps.python.org/pep-0621/>`_\ ：``pyproject.toml`` の ``[project]`` テーブル。
* `PEP 723 – Inline script metadata <https://peps.python.org/pep-0723/>`_\ ：インラインスクリプトメタデータ。
* `PEP 735 – Dependency Groups in pyproject.toml <https://peps.python.org/pep-0735/>`_\ ：依存グループ。
* `PEP 751 – A file format to record Python dependencies for installation reproducibility <https://peps.python.org/pep-0751/>`_\ ：共通のロックファイル形式 ``pylock.toml``。

その他
------

* `Python Packaging User Guide <https://packaging.python.org/ja/latest/>`_\ ：Python のパッケージングの公式ガイド（日本語訳あり）。
* `PyPI <https://pypi.org/>`_\ ：Python の公式のパッケージインデックス。
* `TestPyPI <https://test.pypi.org/>`_\ ：パッケージの公開を試すためのテスト用のパッケージインデックス。
* `Trusted Publishers（PyPI のドキュメント） <https://docs.pypi.org/trusted-publishers/>`_\ ：トークンを使わずに GitHub Actions などから公開する仕組み。
* `python-build-standalone <https://github.com/astral-sh/python-build-standalone>`_\ ：uv がダウンロードする Python のビルド。
* `migrate-to-uv <https://github.com/osprey-oss/migrate-to-uv>`_\ ：Poetry などから uv へ移行するツール。
* `ruff <https://docs.astral.sh/ruff/>`_\ ：Astral 社のリンター・フォーマッター。
* `ty <https://docs.astral.sh/ty/>`_\ ：Astral 社の型検査ツール。
