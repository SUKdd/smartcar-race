/* node tools/gen_icons.js —— 从 logo.svg 生成 Android 启动图标 */
const fs = require('fs')
const path = require('path')
const { Resvg } = require('C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/node/workspace/node_modules/@resvg/resvg-js')

const root = path.resolve(__dirname, '..')
const svg = fs.readFileSync(path.join(root, 'static/icon/logo.svg'))
for (const size of [48, 72, 96, 144, 192, 1024]) {
  const png = new Resvg(svg, { fitTo: { mode: 'width', value: size } }).render().asPng()
  const out = path.join(root, 'static/icon', size + '.png')
  fs.writeFileSync(out, png)
  console.log(size + ' -> ' + out)
}
