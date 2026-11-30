// テンプレート一式の設定ファイル。このディレクトリで次のように実行する。
//   marp --no-stdin --input-dir slides --output dist
//   marp --no-stdin --input-dir slides --output dist --pdf

/** @type {import('@marp-team/marp-cli').Config} */
export default {
  themeSet: './themes',
  pdfOutlines: true,
}
