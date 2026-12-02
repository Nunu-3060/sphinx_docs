# slugkit（ch12_slugkit）

「12 章 パッケージのビルドと公開」のサンプルである。
`uv init --lib` で作成したライブラリで、文字列を URL に使いやすい「スラッグ」に変換する。

```python
>>> from slugkit import slugify
>>> slugify("Hello, uv World!")
'hello-uv-world'
```

## ビルド方法

```powershell
uv build              # dist フォルダーに sdist（.tar.gz）と wheel（.whl）を作る
uv version            # 現在のバージョンを表示する
uv version --bump patch --dry-run   # バージョンを上げた場合の結果を確認する
```
