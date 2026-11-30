---
marp: true
theme: my-theme
paginate: true
title: marp-cli の設定ファイルの例
author: Nunu_3060
transition: fade
---

<!-- _class: title -->
<!-- _paginate: skip -->

# marp-cli を使いこなす

設定ファイルで変換の方法をまとめる

<!-- 表紙。PDF ではこのノートが注釈になる。 -->

---

<!-- _transition: slide -->

## 設定ファイルの役割

- 毎回同じオプションを書かずに済む
- チームで変換の方法をそろえられる

<!-- 設定ファイルは marp.config.mjs という名前で置く。 -->

---

## ページの切り替え効果

HTML で発表するとき、`transition` ディレクティブの効果が使われる。
2 枚目から 3 枚目へは 2 枚目で指定した `slide`、1 枚目から 2 枚目へは `fade` で切り替わる。

<details>
<summary>補足（クリックで開く）</summary>
View Transition API に対応したブラウザで動く。
</details>
