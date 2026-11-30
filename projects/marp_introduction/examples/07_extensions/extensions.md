---
marp: true
math: mathjax
---

# <!-- fit --> Marp Core の拡張機能

---

## 数式

インラインの数式 $E = mc^2$ と、ブロックの数式を書ける。

$$
\int_{-\infty}^{\infty} e^{-x^2} \, dx = \sqrt{\pi}
$$

---

## 絵文字

ショートコード :rocket: も、Unicode の絵文字 🎉 も画像に置き換わる。

---

# <!-- fit --> 見出しを領域いっぱいに広げる

---

## 長いコードは自動で縮小される

```javascript
// コードブロックの横幅がスライドに収まらない場合、文字が自動で小さくなる
export default function formatDate(date, locale = 'ja-JP', options = { year: 'numeric', month: 'long', day: 'numeric' }) {
  return new Intl.DateTimeFormat(locale, options).format(date)
}
```

---

## Graphviz で描いた図を入れる

![h:420](flow.png)
