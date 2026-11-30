// 自作の markdown-it プラグインを Marp に組み込む設定。
// marp.use() はプラグインに Marp 内部の markdown-it のインスタンスを渡すので、markdown-it を import する必要はない。
import markPlugin from './plugins/mark.mjs'

/** @type {import('@marp-team/marp-cli').Config} */
export default {
  engine: ({ marp }) => marp.use(markPlugin),
}
