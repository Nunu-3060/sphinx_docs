---
marp: true
theme: default
lang: ja
paginate: true
header: Marp 入門
footer: 第 5 章 ディレクティブ
---

<!-- _paginate: skip -->
<!-- _header: '' -->
<!-- _footer: '' -->
<!-- _class: invert -->

# ディレクティブ

フロントマターと HTML コメントで見た目を制御する

---

## グローバルとローカル

- フロントマターの `theme` はグローバルディレクティブ
- `paginate`・`header`・`footer` はローカルディレクティブ
- ローカルディレクティブをフロントマターに書くと、最初のスライドから適用される

---

<!-- backgroundColor: aliceblue -->

## ローカルディレクティブは引き継がれる

このスライドで `backgroundColor` を指定した。

---

## 引き継がれた背景色

次のスライド以降にも同じ背景色が付く。

---

<!-- _backgroundColor: lightyellow -->
<!-- _color: saddlebrown -->

## スポットディレクティブ

名前の前に `_` を付けると、このスライドだけに適用される。

---

## 元に戻った

前のスライドの `_backgroundColor` はここには効かない。

---

<!-- _paginate: hold -->

## ページ番号を進めない

`paginate: hold` のスライドでは番号を進めず、前のスライドと同じ番号を表示する。
