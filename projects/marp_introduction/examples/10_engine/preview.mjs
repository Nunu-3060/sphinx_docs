// Marp を通さずに、markdown-it だけでプラグインの動作を確かめるスクリプト。
// 先にこのディレクトリで npm install を実行し、markdown-it を導入しておく。
//
//   npm install
//   node preview.mjs
import MarkdownIt from 'markdown-it'
import markPlugin from './plugins/mark.mjs'

const md = new MarkdownIt().use(markPlugin)

console.log(md.render('これは ==重要== な点である。'))
// 期待する出力: <p>これは <mark>重要</mark> な点である。</p>
