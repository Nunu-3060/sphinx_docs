// ==text== を <mark>text</mark> に変換する markdown-it プラグイン。
// 説明のための最小の実装で、== の内側の強調やリンクは解釈しない。

/**
 * @param {import('markdown-it').default} md markdown-it のインスタンス（Marp から使う場合は Marp 内部のもの）
 */
export default function markPlugin(md) {
  md.inline.ruler.before('emphasis', 'simple_mark', (state, silent) => {
    const start = state.pos
    if (!state.src.startsWith('==', start)) return false

    const end = state.src.indexOf('==', start + 2)
    if (end < 0 || end === start + 2 || end + 2 > state.posMax) return false

    // silent が true のときは「ここで一致するか」だけを答え、トークンは作らない
    if (!silent) {
      state.push('mark_open', 'mark', 1)
      const text = state.push('text', '', 0)
      text.content = state.src.slice(start + 2, end)
      state.push('mark_close', 'mark', -1)
    }
    state.pos = end + 2
    return true
  })
}
