// 用 @resvg/resvg-js 渲染 SVG 为 PNG
const fs = require('fs');
const { Resvg } = require('@resvg/resvg-js');

const svg = fs.readFileSync(process.argv[2], 'utf8');
const scale = parseFloat(process.argv[3] || '1.0');
const out = process.argv[4] || 'out.png';

const r = new Resvg(svg, {
  fitTo: { mode: 'width', value: 1400 * scale },
  background: 'rgba(255,255,255,1)',
  font: { fontFiles: [], loadSystemFonts: true, defaultFontFamily: 'Microsoft YaHei' },
});
const png = r.render().asPng();
fs.writeFileSync(out, png);
console.log('saved', out, png.length, 'bytes');
