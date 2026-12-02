付録 D 用語集
=============

本書で使った主な用語をまとめる。各用語の詳しい説明は、参照先の章を見てほしい。

.. glossary::
   :sorted:

   uv
      Astral 社が開発している、Rust 製の Python 用パッケージ・プロジェクト管理ツール。参照：:doc:`01_what_is_uv`

   uvx
      ツールを一時的な環境で実行するコマンド。``uv tool run`` の短縮形。参照：:doc:`09_tools`

   仮想環境
      Python の実行環境を、プロジェクトごとに分離する仕組み。uv のプロジェクトでは、``.venv`` フォルダーに作られる。

   管理対象の Python
      uv がダウンロードしてインストールした Python（managed Python）。uv 以外の方法で入れた Python は「システムの Python」と呼ぶ。参照：:doc:`03_python_versions`

   プロジェクト
      ``pyproject.toml`` を持ち、uv が依存関係と仮想環境を管理するフォルダー。参照：:doc:`04_create_project`

   pyproject.toml
      プロジェクトの名前、バージョン、依存パッケージなどを書く設定ファイル。``[project]`` テーブルの書き方は PEP 621 で定められている。

   依存パッケージ
      プロジェクトが動くために必要なパッケージ。直接使うものを「直接の依存パッケージ」、直接の依存パッケージが使うものを「間接的な依存パッケージ」と呼ぶ。参照：:doc:`05_dependencies`

   依存関係の解決
      パッケージの条件をすべて満たすように、各パッケージのバージョンを決めること。

   依存グループ
      開発用のツールなど、パッケージの利用者には不要な依存パッケージをまとめたもの。``[dependency-groups]`` に書く。PEP 735 で定められている。参照：:doc:`05_dependencies`

   オプションの依存関係
      パッケージの利用者が、必要に応じて追加で入れられる依存パッケージ。extras とも呼ぶ。``[project.optional-dependencies]`` に書く。参照：:doc:`05_dependencies`

   ロックファイル
      依存関係の解決結果（すべてのパッケージの正確なバージョンと入手先）を記録したファイル。uv のプロジェクトでは ``uv.lock``。参照：:doc:`06_lock_and_sync`

   同期
      仮想環境を、ロックファイルの内容に正確に一致させること。``uv sync`` で行う。参照：:doc:`06_lock_and_sync`

   インラインスクリプトメタデータ
      スクリプトの先頭のコメントに、必要な Python のバージョンと依存パッケージを書く方法。PEP 723 で定められている。参照：:doc:`08_scripts`

   ビルドバックエンド
      ソースコードから sdist や wheel を作るツール。``pyproject.toml`` の ``[build-system]`` で指定する。uv_build、hatchling、setuptools など。参照：:doc:`12_build_publish`

   sdist
      ソース配布物。ソースコード一式を ``.tar.gz`` にまとめたもの。参照：:doc:`12_build_publish`

   wheel
      ビルド済みの配布物。``.whl`` という拡張子の zip ファイルで、展開するだけでインストールできる。参照：:doc:`12_build_publish`

   編集可能なインストール
      パッケージのファイルをコピーせず、ソースコードを参照する形でインストールすること（editable install）。ソースコードの変更がすぐに反映される。

   src レイアウト
      パッケージのソースコードを ``src`` フォルダーの下に置く構成。参照：:doc:`04_create_project`

   ワークスペース
      複数のパッケージを、1 つのロックファイルでまとめて管理する仕組み。参照：:doc:`13_workspaces`

   パッケージインデックス
      パッケージを配布するサーバー。代表的なものは PyPI。参照：:doc:`14_configuration`

   PyPI
      Python Package Index。Python のパッケージを公開・配布する公式のパッケージインデックス。

   キャッシュ
      ダウンロードやビルドの結果を保存しておく場所。uv はユーザーごとに 1 つのキャッシュを持ち、すべてのプロジェクトで共有する。参照：:doc:`14_configuration`

   ハードリンク
      同じファイルの実体を、複数の場所から参照する仕組み。uv はキャッシュから仮想環境へハードリンクでファイルを配置し、インストールを速くする。同じドライブの中でしか作れない。

   PEP
      Python Enhancement Proposal。Python の言語や周辺の仕様を定める提案文書。

   マルチステージビルド
      Dockerfile で複数の段階（ステージ）を使い、最後のステージに必要なものだけをコピーしてイメージを小さくする方法。参照：:doc:`15_ci_container`
