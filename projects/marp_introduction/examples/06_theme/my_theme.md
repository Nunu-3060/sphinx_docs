---
marp: true
theme: my-theme
paginate: true
footer: 独自テーマの例
---

<!-- _class: title -->
<!-- _paginate: skip -->
<!-- _footer: '' -->

# 独自テーマの作り方

default テーマを継承して差分を書く

---

## 本文のスライド

- 見出し 2 の左にアクセントの線を引く
- ページ番号は「現在 / 総数」で表示する
- 色は CSS 変数にまとめてある

---

<!-- _class: chapter -->

## 第 2 章 応用

---

## 4:3 にも対応する

テーマで `@size` を定義すると、`size` ディレクティブで選べる。
