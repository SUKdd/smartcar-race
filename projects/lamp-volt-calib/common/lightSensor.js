/*
 * lightSensor.js
 * 照度采集适配层。统一输出 { value, raw, t }，value 一律为线性照度量纲。
 *
 * 通道优先级：
 *   als5    5+ App 通过 Native.js 读 android.hardware.Sensor TYPE_LIGHT，标准基座即可运行，线性、无自动曝光。
 *   alsWeb  W3C Generic Sensor 的 AmbientLightSensor，需安全上下文，多数 WebView 不提供。
 *   manual  手动录入外部照度计读数（任何设备可用，作为兜底基准）。
 *   gray    手动录入 0-255 灰度，按 gamma 2.2 线性化；仅在曝光锁定时有意义。
 *   demo    内置演示数据，无设备时验证流程。
 *
 * 摄像头不作为定量通道：自动曝光会抵消亮度变化，JPEG gamma / HDR / 色调曲线非线性，
 * 短快门还会与 100 Hz 光脉动混叠。摄像头仅用于现场留证，说明见「原理与操作规范」页。
 *
 * 本文件为普通脚本，挂到 globalThis.LightSensorHub，兼容 node require。
 */
;(function (root) {
  'use strict'

  var P = root.Photometry
  if (!P && typeof require === 'function') {
    try { P = require('./photometry.js') } catch (e) { P = null }
  }
  var describe = P ? P.describe : function () { return { n: 0, mean: NaN, cv: NaN } }

  function hasPlus() {
    try {
      return typeof plus !== 'undefined' && !!plus.android &&
        typeof plus.android.runtimeMainActivity === 'function' &&
        typeof plus.android.implements === 'function'
    } catch (e) { return false }
  }
  function hasWebALS() {
    try { return typeof window !== 'undefined' && !!(window.AmbientLightSensor || window.LightSensor) } catch (e) { return false }
  }
  function now() { return Date.now() }

  /*
   * 同步探测原生环境光传感器是否存在。probe() 用它决定通道是否可用，
   * 避免设备没有 TYPE_LIGHT 时通道仍显示可选、直到采样才报错。
   */
  function probeNative() {
    if (!hasPlus()) return { available: false, maxRange: NaN, name: '', reason: '非 5+ 运行环境' }
    try {
      var main = plus.android.runtimeMainActivity()
      var sm = main.getSystemService('sensor')
      if (!sm) return { available: false, maxRange: NaN, name: '', reason: 'SensorManager 不可用' }
      var sensor = sm.getDefaultSensor(5)
      if (!sensor) return { available: false, maxRange: NaN, name: '', reason: '设备无环境光传感器' }
      var max = NaN, name = ''
      try { max = Number(sensor.getMaximumRange()) } catch (e) { max = NaN }
      try { name = String(sensor.getName()) } catch (e) { name = '' }
      return { available: true, maxRange: max, name: name, reason: '' }
    } catch (e) {
      return { available: false, maxRange: NaN, name: '', reason: e && e.message ? e.message : String(e) }
    }
  }

  function probe() {
    var native = probeNative()
    return [
      {
        id: 'als5', name: '环境光传感器 · 5+ 原生', unit: 'lx', linear: true,
        available: native.available, streaming: true,
        maxRange: native.maxRange,
        note: native.available
          ? (native.name ? native.name : 'Android TYPE_LIGHT') + '，线性照度，标准基座可用'
          : '不可用 · ' + native.reason
      },
      {
        id: 'alsWeb', name: '环境光传感器 · Web', unit: 'lx', linear: true,
        available: hasWebALS(), streaming: true,
        note: '需 HTTPS 或 localhost，多数系统 WebView 不提供'
      },
      {
        id: 'manual', name: '手动录入照度', unit: 'lx', linear: true,
        available: true, streaming: false,
        note: '外部照度计或其他设备读数，任何环境可用'
      },
      {
        id: 'gray', name: '手动录入灰度', unit: '0-255', linear: false,
        available: true, streaming: false,
        note: '按 gamma 2.2 线性化，仅在曝光锁定时有效'
      },
      {
        id: 'demo', name: '演示数据', unit: 'lx', linear: true,
        available: true, streaming: true,
        note: '内置光源模型，无设备时验证流程'
      }
    ]
  }

  /* 摄像头画面灰度 → 相对线性照度。仅用于手动录入的灰度通道。 */
  function linearizeGray(gray, gamma) {
    var g = typeof gamma === 'number' && gamma > 0 ? gamma : 2.2
    if (typeof gray !== 'number' || !isFinite(gray)) return NaN
    return Math.pow(Math.min(255, Math.max(0, gray)) / 255, g)
  }

  /* 从 SensorEvent 里取 values[0]，Native.js 不同版本暴露方式不一致，逐一尝试。 */
  function readSensorEvent(event) {
    var arr = null, i
    var tries = [
      function () { return plus.android.getAttribute(event, 'values') },
      function () { return event.values },
      function () { return plus.android.invoke(event, 'values') },
      function () { return plus.android.getAttribute(event, 'getValues') }
    ]
    for (i = 0; i < tries.length; i++) {
      try { var r = tries[i](); if (r) { arr = r; break } } catch (e) { /* 换下一种 */ }
    }
    if (!arr) return NaN
    var v
    try { v = arr[0] } catch (e) { v = undefined }
    if (typeof v !== 'number') {
      try { v = plus.android.invoke(arr, 'get', 0) } catch (e) { v = undefined }
    }
    if (typeof v !== 'number') {
      try { v = Number(plus.android.getAttribute(arr, '0')) } catch (e) { v = undefined }
    }
    v = Number(v)
    return isFinite(v) ? v : NaN
  }

  /* Android 常量：TYPE_LIGHT = 5，SENSOR_DELAY_GAME = 1。避免依赖静态字段反射。 */
  function openNativeALS(onSample, onError) {
    if (!hasPlus()) { onError(new Error('当前不是 5+ App 运行环境')); return null }
    var sm = null, listener = null, sensor = null, maximumRange = NaN
    try {
      var main = plus.android.runtimeMainActivity()
      sm = main.getSystemService('sensor')
      if (!sm) throw new Error('SensorManager 不可用')
      sensor = sm.getDefaultSensor(5)
      if (!sensor) throw new Error('设备没有环境光传感器')
      try { maximumRange = Number(sensor.getMaximumRange()) } catch (e) { maximumRange = NaN }
      listener = plus.android.implements('android.hardware.SensorEventListener', {
        onSensorChanged: function (event) {
          var lux = readSensorEvent(event)
          if (isFinite(lux) && lux >= 0) onSample({ value: lux, raw: lux, t: now() })
        },
        onAccuracyChanged: function (s, accuracy) { /* 精度变化不中断采样 */ }
      })
      var ok = sm.registerListener(listener, sensor, 1)
      if (ok === false) throw new Error('registerListener 返回 false')
      return {
        maximumRange: maximumRange,
        stop: function () {
          try { sm.unregisterListener(listener) } catch (e) { /* 已注销 */ }
        }
      }
    } catch (e) {
      onError(e)
      return null
    }
  }

  function openWebALS(onSample, onError) {
    try {
      var Ctor = window.AmbientLightSensor || window.LightSensor
      var s = new Ctor({ frequency: 20 })
      var emit = function () {
        var lux = Number(s.illuminance)
        if (isFinite(lux) && lux >= 0) onSample({ value: lux, raw: lux, t: now() })
      }
      s.addEventListener('reading', emit)
      s.addEventListener('error', function (ev) { onError(new Error('Web ALS: ' + (ev && ev.error ? ev.error.name : 'unknown'))) })
      s.start()
      return { maximumRange: NaN, stop: function () { try { s.stop() } catch (e) {} } }
    } catch (e) {
      onError(e)
      return null
    }
  }

  function openDemo(onSample, onError, opts) {
    var target = typeof opts.demoTarget === 'number' ? opts.demoTarget : 4200
    var amp = typeof opts.demoRipple === 'number' ? opts.demoRipple : 0.018
    var seed = 97531
    function rnd() { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648 }
    var timer = setInterval(function () {
      /* 叠加 100 Hz 脉动经有限积分后的残余抖动 + 读出噪声 */
      var v = target * (1 + amp * (rnd() - 0.5) + 0.004 * Math.sin(now() / 37))
      onSample({ value: v, raw: v, t: now() })
    }, 25)
    return { maximumRange: 100000, stop: function () { clearInterval(timer) } }
  }

  /*
   * 打开采样通道。
   * handlers: { onSample(item), onError(Error) }
   * opts:     { demoTarget, demoRipple, gamma }
   * 返回 { stop, push, info }；push 供非流式通道提交数值，流式通道忽略。
   */
  function open(channel, handlers, opts) {
    var h = handlers || {}
    var o = opts || {}
    var onSample = typeof h.onSample === 'function' ? h.onSample : function () {}
    var onError = typeof h.onError === 'function' ? h.onError : function () {}
    var info = { channel: channel, maximumRange: NaN, startedAt: now() }
    var impl = null

    function push(raw) {
      var v = Number(raw)
      if (!isFinite(v)) { onError(new Error('录入值无效')); return }
      if (channel === 'gray') v = linearizeGray(v, o.gamma)
      onSample({ value: v, raw: Number(raw), t: now() })
    }

    if (channel === 'als5') impl = openNativeALS(onSample, onError)
    else if (channel === 'alsWeb') impl = openWebALS(onSample, onError)
    else if (channel === 'demo') impl = openDemo(onSample, onError, o)
    else if (channel === 'manual' || channel === 'gray') impl = { stop: function () {} }
    else { onError(new Error('未知采样通道: ' + channel)); impl = { stop: function () {} } }

    if (impl && isFinite(impl.maximumRange)) info.maximumRange = impl.maximumRange
    return {
      info: info,
      push: push,
      stop: function () { if (impl && impl.stop) impl.stop() }
    }
  }

  /* 采样批次统计。ceiling 由传感器量程或用户设置给出，用于饱和判定。 */
  function analyze(samples, opts) {
    var o = opts || {}
    var values = (samples || []).map(function (s) { return s && s.value }).filter(function (v) {
      return typeof v === 'number' && isFinite(v)
    })
    var st = describe(values)
    var ceiling = typeof o.ceiling === 'number' && o.ceiling > 0 ? o.ceiling : NaN
    var saturated = isFinite(ceiling) && st.max >= ceiling * 0.95
    return {
      n: st.n,
      mean: st.mean,
      sd: st.sd,
      cv: st.cv,
      min: st.min,
      max: st.max,
      ceiling: ceiling,
      saturated: saturated,
      channel: o.channel || '',
      unit: o.unit || 'lx'
    }
  }

  var api = {
    probe: probe,
    probeNative: probeNative,
    open: open,
    analyze: analyze,
    linearizeGray: linearizeGray,
    hasPlus: hasPlus,
    hasWebALS: hasWebALS
  }
  root.LightSensorHub = api
  if (typeof module === 'object' && module.exports) module.exports = api
})(typeof globalThis !== 'undefined' ? globalThis : typeof window !== 'undefined' ? window : this)
