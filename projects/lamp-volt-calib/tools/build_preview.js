/*
 * node tools/build_preview.js
 * 把 common/*.js 注入 preview.html 的 INJECT 标记之间，使预览页自包含，
 * 在 file:// 或任意静态托管下都能运行；单一真源仍是 common 目录下的算法文件。
 */
const fs = require('fs')
const path = require('path')

const root = path.resolve(__dirname, '..')
const target = path.join(root, 'preview.html')
let html = fs.readFileSync(target, 'utf8')

const re = /<!-- BEGIN INJECT ([\w/.-]+) -->[\s\S]*?<!-- END INJECT -->/g
let count = 0
html = html.replace(re, function (_, rel) {
  const src = fs.readFileSync(path.join(root, rel), 'utf8')
  count++
  return '<!-- BEGIN INJECT ' + rel + ' -->\n<script>\n' + src + '\n</script>\n<!-- END INJECT -->'
})
fs.writeFileSync(target, html, 'utf8')
console.log('injected ' + count + ' modules into ' + target)
