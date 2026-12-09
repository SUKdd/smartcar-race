const { Resvg } = require('@resvg/resvg-js');
const fs = require('fs');
const jobs = [
  ['场地/赛道_训练版_6000x2000mm.svg', '场地/赛道_预览_900px.png', 900],
  ['场地/赛道_标注版_A2_1比20.svg', '场地/赛道_标注版_预览.png', 900],
];
for (const [src, dst, w] of jobs) {
  const svg = fs.readFileSync(src, 'utf8');
  const r = new Resvg(svg, { fitTo: { mode: 'width', value: w }, font: { fontDirs: ['C:/Windows/Fonts'], defaultFontFamily: 'Microsoft YaHei' } });
  fs.writeFileSync(dst, r.render().asPng());
  console.log('ok', dst);
}
