---
marp: true
---

# 画像と背景

![w:200](img/logo.png)

---

## 大きさを指定する

![width:150px](img/logo.png) ![w:100](img/logo.png) ![h:60](img/logo.png)

`width`（`w`）と `height`（`h`）で大きさを変える。

---

## CSS フィルタ

![w:150 grayscale](img/logo.png) ![w:150 sepia](img/logo.png) ![w:150 blur:4px](img/logo.png) ![w:150 hue-rotate:180deg](img/logo.png)

`grayscale`・`sepia`・`blur`・`hue-rotate` などを並べて書く。

---

![bg](img/landscape.png)

# 背景画像

`bg` を付けると背景になる

---

![bg contain](img/landscape.png)

---

![bg opacity:.4](img/landscape.png)

## 背景にもフィルタを使える

`opacity` で薄くすると文字が読みやすくなる。

---

![bg](img/landscape.png)
![bg](img/pattern.png)

---

![bg vertical](img/landscape.png)
![bg](img/pattern.png)

---

![bg left](img/pattern.png)

## 分割背景

`bg left` で左半分を背景に使い、本文は右側に寄る。

---

![bg right:35%](img/landscape.png)

## 幅を指定する

`bg right:35%` で右側 35% を背景にする。

- 本文の領域は残りの 65% になる
- 画像と説明を並べる構成に向く

---

![bg right:40% 60%](img/logo.png)

## 大きさを割合で指定する

`bg right:40% 60%` は、右側 40% の領域に、その 60% の大きさで画像を置く。
