---
marp: true
theme: default
paginate: true
style: |
  section {
    font-family: 'Yu Gothic UI', 'Meiryo', sans-serif;
  }
  section::after {
    content: attr(data-marpit-pagination) ' / ' attr(data-marpit-pagination-total);
  }
---

# スタイルを調整する

`style` ディレクティブと `<style>` 要素

---

<style>
h2 {
  color: #2b6cb0;
  border-bottom: 4px solid #2b6cb0;
}
</style>

## `<style>` はスライド全体に効く

この見出しの色は、すべてのスライドの見出し 2 に適用される。

---

<style scoped>
h2 {
  color: #c05621;
  border-bottom: none;
}
section {
  background: #fffaf0;
}
</style>

## `<style scoped>` はこのスライドだけ

背景と見出しの色を、このスライドだけ変える。

---

## 次のスライドでは元に戻る

`scoped` の指定は前のスライドに閉じている。

---

<style scoped>
.columns {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1em;
}
</style>

## 2 段組み

<div class="columns">
<div>

### 左の段

- Markdown をそのまま書ける
- 段の中でもリストが使える

</div>
<div>

### 右の段

`div` の前後に空行を入れると、中身が Markdown として解釈される。

</div>
</div>
