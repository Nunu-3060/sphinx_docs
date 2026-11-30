// marp-cli の設定ファイル。このディレクトリで marp を実行すると自動で読み込まれる。
// コマンドラインで同じオプションを指定した場合は、コマンドラインの値が優先される。

/** @type {import('@marp-team/marp-cli').Config} */
export default {
  // テーマ CSS を置いたディレクトリ（この設定ファイルからの相対パス）
  themeSet: './themes',

  // すべての HTML 要素を使えるようにする（自分で書いた原稿だけを変換する場合に限る）
  html: true,

  // PDF に発表者ノートを注釈として入れ、しおり（アウトライン）を付ける
  pdfNotes: true,
  pdfOutlines: true,

  // HTML 出力で、画面下部に進捗バーを表示する
  bespoke: {
    progress: true,
  },
}
