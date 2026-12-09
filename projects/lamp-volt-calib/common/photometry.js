/*
 * photometry.js
 * 白炽灯照度 → 供电有效值电压的反演模型与标定算法。
 *
 * 模型：灯丝热时间常数远大于 10 ms 半周期，灯丝响应的是周期平均功率，
 *       对近似纯阻负载 P = Vrms^2 / R(T)，因此斩波波形下决定亮度的是 RMS 而非平均值或峰值。
 *       额定附近光通量经验关系 Phi ~ (Vrms/Vn)^3.4；固定几何下照度与光通量成正比。
 *       扣除暗场后：Vx = V0 * ((Ex - Ed) / (E0 - Ed))^(1/k)
 *
 * 本文件为普通脚本，挂到 globalThis.Photometry；同时兼容 node 的 require。
 * uni-app 侧用副作用导入 `import '@/common/photometry.js'` 后取全局对象，
 * 桌面 preview.html 用 <script src> 直接引，file:// 下同样可用。
 */
;(function (root) {
  'use strict'

  var DEFAULT_K = 3.4
  var DEFAULT_DK = 0.4
  var DEFAULT_V0 = 220.0

  function isNum(x) { return typeof x === 'number' && isFinite(x) }
  function num(x, fallback) { return isNum(x) ? x : fallback }
  function clamp(x, lo, hi) { return Math.min(hi, Math.max(lo, x)) }
  function fmt(x, digits) {
    if (!isNum(x)) return '--'
    var d = isNum(digits) ? digits : 2
    return x.toFixed(d)
  }

  /* 传感器原始读数扣暗场。允许负净照度存在，由上层判定无效。 */
  function netIlluminance(raw, dark) {
    if (!isNum(raw)) return NaN
    return raw - num(dark, 0)
  }

  /* 一组采样的描述统计。cv 用于判断 100 Hz 光脉动与采样混叠。 */
  function describe(samples) {
    var a = (samples || []).filter(isNum)
    var n = a.length
    if (!n) return { n: 0, mean: NaN, sd: NaN, cv: NaN, min: NaN, max: NaN }
    var sum = 0, i
    for (i = 0; i < n; i++) sum += a[i]
    var mean = sum / n
    var sq = 0
    for (i = 0; i < n; i++) sq += (a[i] - mean) * (a[i] - mean)
    var sd = n > 1 ? Math.sqrt(sq / (n - 1)) : 0
    return {
      n: n,
      mean: mean,
      sd: sd,
      cv: mean > 0 ? sd / mean : NaN,
      min: Math.min.apply(null, a),
      max: Math.max.apply(null, a)
    }
  }

  /* ln(E) = a + k * ln(V) 的最小二乘拟合。points: [{v, e}]，e 为原始读数。 */
  function fitLogLog(points, dark) {
    var d = num(dark, 0)
    var pts = (points || []).filter(function (p) {
      return p && isNum(p.v) && p.v > 0 && isNum(p.e) && (p.e - d) > 0
    }).map(function (p) {
      return { x: Math.log(p.v), y: Math.log(p.e - d) }
    })
    var n = pts.length
    if (n < 2) return null
    var sx = 0, sy = 0, i
    for (i = 0; i < n; i++) { sx += pts[i].x; sy += pts[i].y }
    var mx = sx / n, my = sy / n
    var sxx = 0, sxy = 0, syy = 0, r
    for (i = 0; i < n; i++) {
      sxx += (pts[i].x - mx) * (pts[i].x - mx)
      sxy += (pts[i].x - mx) * (pts[i].y - my)
      syy += (pts[i].y - my) * (pts[i].y - my)
    }
    if (sxx <= 0) return null
    var k = sxy / sxx
    var a = my - k * mx
    var sse = 0
    for (i = 0; i < n; i++) {
      r = pts[i].y - (a + k * pts[i].x)
      sse += r * r
    }
    var seK = n > 2 && sse > 0 ? Math.sqrt((sse / (n - 2)) / sxx) : NaN
    return {
      n: n,
      k: k,
      a: a,
      r2: syy > 0 ? 1 - sse / syy : 1,
      seK: seK,
      maxResidualRatio: Math.exp(Math.sqrt(sse / n)),
      valid: k > 0.5 && k < 12
    }
  }

  /* 在 (ln E, ln V) 上按已知标定点分段线性插值，不假设单一指数。 */
  function interpVoltage(points, eNet, dark) {
    var d = num(dark, 0)
    var pts = (points || []).filter(function (p) {
      return p && isNum(p.v) && p.v > 0 && isNum(p.e) && (p.e - d) > 0
    }).map(function (p) {
      return { e: p.e - d, v: p.v }
    }).sort(function (p, q) { return p.e - q.e })
    if (pts.length < 2 || !isNum(eNet) || eNet <= 0) return null
    var y = Math.log(eNet)
    var xs = pts.map(function (p) { return Math.log(p.e) })
    var vs = pts.map(function (p) { return Math.log(p.v) })
    var i, extrapolated = false
    if (y <= xs[0]) { i = 0; extrapolated = y < xs[0] }
    else if (y >= xs[xs.length - 1]) { i = xs.length - 2; extrapolated = y > xs[xs.length - 1] }
    else {
      i = 0
      while (i < xs.length - 2 && y > xs[i + 1]) i++
    }
    var slope = (vs[i + 1] - vs[i]) / (xs[i + 1] - xs[i])
    return { v: Math.exp(vs[i] + slope * (y - xs[i])), extrapolated: extrapolated }
  }

  /*
   * 单点反演。
   * cfg: { v0, e0, dark, k, dk, mode, points }
   *      mode: 'power' | 'fit' | 'interp'
   * e: 传感器原始读数（内部统一扣暗场）
   */
  function estimate(cfg, e) {
    var c = cfg || {}
    var v0 = num(c.v0, DEFAULT_V0)
    var e0 = num(c.e0, NaN)
    var dark = num(c.dark, 0)
    var k = num(c.k, DEFAULT_K)
    var dk = Math.abs(num(c.dk, DEFAULT_DK))
    var e0n = netIlluminance(e0, dark)
    var en = netIlluminance(e, dark)
    var out = {
      e: e,
      eNet: en,
      ratio: (isNum(en) && isNum(e0n) && e0n > 0) ? en / e0n : NaN,
      v: NaN,
      low: NaN,
      high: NaN,
      mode: c.mode || 'power',
      kUsed: k,
      warnings: []
    }
    if (!(e0n > 0)) {
      out.warnings.push('基准净照度无效')
      return out
    }
    if (!(en > 0)) {
      out.warnings.push('净照度不高于暗场')
      return out
    }
    if (dark > 0 && dark / e0 > 0.1) out.warnings.push('暗场占基准读数 ' + fmt(dark / e0 * 100, 1) + '%')
    if (out.ratio > 1.05) out.warnings.push('高于基准光强，检查位置与市电波动')

    var fit = null
    if (out.mode === 'fit' || out.mode === 'interp') {
      fit = fitLogLog(c.points, dark)
    }
    if (out.mode === 'interp') {
      var r = interpVoltage(c.points, en, dark)
      if (r) {
        out.v = r.v
        out.interpExtrapolated = r.extrapolated
        if (r.extrapolated) out.warnings.push('超出标定点范围，结果为外推')
        var rel = 1 / (fit && fit.valid ? fit.k : k)
        out.low = out.v * (1 - rel * 0.03)
        out.high = out.v * (1 + rel * 0.03)
        return out
      }
      out.mode = 'power'
      out.warnings.push('标定点不足，已退回幂律模型')
    }
    if (out.mode === 'fit' && fit && fit.valid) {
      k = fit.k
      out.kUsed = k
      out.fit = { n: fit.n, r2: fit.r2, seK: fit.seK, maxResidualRatio: fit.maxResidualRatio }
      dk = isNum(fit.seK) && fit.seK > 0 ? Math.max(0.05, 1.96 * fit.seK) : dk
    } else if (out.mode === 'fit') {
      out.mode = 'power'
      out.warnings.push('拟合不可用，已退回幂律模型')
    }
    out.v = v0 * Math.pow(out.ratio, 1 / k)
    /* k 的不确定度传播：r<1 时 k 越大推算电压越高 */
    var lo = v0 * Math.pow(out.ratio, 1 / Math.max(0.5, k - dk))
    var hi = v0 * Math.pow(out.ratio, 1 / (k + dk))
    out.low = Math.min(lo, hi)
    out.high = Math.max(lo, hi)
    out.kLow = k - dk
    out.kHigh = k + dk
    if (out.mode === 'power' && out.ratio < 0.02) out.warnings.push('光强比低于 0.02，单一幂律外推，建议补标定点')
    return out
  }

  /* 刻度盘标称电压。scaleMode: 'volt' | 'percent' | 'raw' */
  function nominalVoltage(cfg, scale) {
    var c = cfg || {}
    if (!isNum(scale)) return NaN
    if (c.scaleMode === 'volt') return scale
    if (c.scaleMode === 'percent') {
      var max = num(c.scaleMax, 100)
      if (!(max > 0)) return NaN
      return num(c.v0, DEFAULT_V0) * scale / max
    }
    return NaN
  }

  /*
   * 汇总表。rows: [{ scale, e, cv, saturated, note }]
   */
  function buildTable(cfg, rows) {
    return (rows || []).map(function (row) {
      var est = estimate(cfg, row.e)
      var nominal = nominalVoltage(cfg, row.scale)
      var t = {
        scale: row.scale,
        e: row.e,
        cv: row.cv,
        saturated: !!row.saturated,
        note: row.note || '',
        eNet: est.eNet,
        ratio: est.ratio,
        v: est.v,
        low: est.low,
        high: est.high,
        nominal: nominal,
        delta: (isNum(est.v) && isNum(nominal)) ? est.v - nominal : NaN,
        mode: est.mode,
        kUsed: est.kUsed,
        warnings: est.warnings.slice()
      }
      if (t.saturated) t.warnings.push('读数接近传感器上限')
      if (isNum(t.cv) && t.cv > 0.05) t.warnings.push('采样变异系数 ' + fmt(t.cv * 100, 1) + '%，检查频闪混叠')
      return t
    })
  }

  function toCSV(rows) {
    var head = ['刻度', '标称电压(V)', '原始照度', '净照度', '光强比', '推算Vrms(V)', '下限(V)', '上限(V)', '偏差(V)', '采样CV', '模型', '提示']
    var quote = function (s) {
      var v = s === null || s === undefined ? '' : String(s)
      if (!isNum(s) && isNaN(Number(s)) === false && typeof s === 'number') v = String(s)
      return '"' + v.replace(/"/g, '""') + '"'
    }
    var lines = [head.map(quote).join(',')]
    ;(rows || []).forEach(function (t) {
      lines.push([
        t.scale,
        fmt(t.nominal, 2),
        fmt(t.e, 3),
        fmt(t.eNet, 3),
        fmt(t.ratio, 6),
        fmt(t.v, 2),
        fmt(t.low, 2),
        fmt(t.high, 2),
        fmt(t.delta, 2),
        isNum(t.cv) ? fmt(t.cv, 5) : '',
        t.mode,
        t.warnings.join(' / ')
      ].map(quote).join(','))
    })
    return '\uFEFF' + lines.join('\r\n')
  }

  /*
   * 演示数据：假定刻度盘标称线性、实际输出偏高的非线性响应，
   * 叠加 1.2% 高斯噪声，用来验证反演与表格链路。
   */
  function simulate(cfg, scales) {
    var c = cfg || {}
    var v0 = num(c.v0, DEFAULT_V0)
    var e0 = num(c.e0, 4200)
    var dark = num(c.dark, 12)
    var k = num(c.k, DEFAULT_K)
    var max = num(c.scaleMax, 100)
    var list = scales || [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    var seed = 20261112
    function rnd() {
      seed = (seed * 1664525 + 1013904223) % 4294967296
      return seed / 4294967296
    }
    function gauss() {
      return Math.sqrt(-2 * Math.log(Math.max(1e-9, rnd()))) * Math.cos(2 * Math.PI * rnd())
    }
    return list.map(function (s) {
      var fraction = clamp(s / max, 0, 1)
      /* 真实输出：存在零点偏移与弓形失真 */
      var trueV = v0 * (0.045 + 0.955 * Math.pow(fraction, 1.32))
      var e = dark + (e0 - dark) * Math.pow(trueV / v0, k) * (1 + 0.012 * gauss())
      return { scale: s, e: e, cv: 0.008 + 0.004 * rnd(), saturated: false, trueV: trueV }
    })
  }

  var api = {
    DEFAULT_K: DEFAULT_K,
    DEFAULT_DK: DEFAULT_DK,
    DEFAULT_V0: DEFAULT_V0,
    netIlluminance: netIlluminance,
    describe: describe,
    fitLogLog: fitLogLog,
    interpVoltage: interpVoltage,
    estimate: estimate,
    nominalVoltage: nominalVoltage,
    buildTable: buildTable,
    toCSV: toCSV,
    simulate: simulate,
    fmt: fmt
  }
  root.Photometry = api
  if (typeof module === 'object' && module.exports) module.exports = api
})(typeof globalThis !== 'undefined' ? globalThis : typeof window !== 'undefined' ? window : this)
