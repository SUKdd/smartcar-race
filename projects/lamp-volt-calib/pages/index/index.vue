<template>
  <view class="page">
    <view class="hdr">
      <view class="hdr-line">
        <text class="title">灯压校准</text>
        <navigator class="link" url="/pages/principle/principle">原理与操作规范</navigator>
      </view>
      <text class="sub">白炽灯照度反演供电有效值电压 · 刻度盘对照</text>
    </view>

    <!-- 通道状态 -->
    <view class="card">
      <view class="sec">采集通道</view>
      <picker class="picker" :range="channelLabels" :value="channelIndex" @change="onChannelChange">
        <view class="picker-inner">
          <text>{{ currentChannel.name }}</text>
          <text class="picker-arrow">切换</text>
        </view>
      </picker>
      <text class="note">{{ currentChannel.note }}</text>
      <view class="kv"><text class="k">量程上限</text><text class="v">{{ ceilingText }}</text></view>
      <view v-if="sensorName" class="kv"><text class="k">传感器</text><text class="v small">{{ sensorName }}</text></view>
      <view class="kv"><text class="k">线性输出</text><text class="v">{{ currentChannel.linear ? '是' : '需 gamma 校正' }}</text></view>
      <view v-if="errText" class="err">{{ errText }}</view>
    </view>

    <!-- 参数 -->
    <view class="card">
      <view class="sec">测量参数</view>
      <view class="field">
        <text class="lab">基准电压 V0</text>
        <input class="inp" type="digit" v-model.number="v0" placeholder="220" />
        <text class="unit">V</text>
      </view>
      <text class="note">灯直连市电时的实测值 · 市电常在 215–230 V 波动</text>
      <view class="field">
        <text class="lab">光通量指数 k</text>
        <input class="inp" type="digit" v-model.number="k" placeholder="3.4" />
        <text class="unit">± {{ dk }}</text>
      </view>
      <view class="field">
        <text class="lab">指数不确定度 Δk</text>
        <input class="inp" type="digit" v-model.number="dk" placeholder="0.4" />
        <text class="unit">—</text>
      </view>
      <text class="note">额定附近 k ≈ 3.4 · 宽范围需实测标定</text>
      <view class="field">
        <text class="lab">刻度类型</text>
        <picker class="picker-inline" :range="scaleModeLabels" :value="scaleModeIndex" @change="onScaleModeChange">
          <text class="picker-text">{{ scaleModeLabel }} ›</text>
        </picker>
      </view>
      <view class="field" v-if="scaleMode !== 'raw'">
        <text class="lab">满刻度值</text>
        <input class="inp" type="digit" v-model.number="scaleMax" placeholder="100" />
        <text class="unit">{{ scaleMode === 'volt' ? 'V' : '%' }}</text>
      </view>
      <view class="field">
        <text class="lab">采样时长</text>
        <input class="inp" type="digit" :value="durationSec" @input="onDurationInput" />
        <text class="unit">s</text>
      </view>
      <view class="field">
        <text class="lab">饱和阈值</text>
        <input class="inp" type="digit" v-model.number="ceiling" placeholder="0 表示取传感器量程" />
        <text class="unit">lx</text>
      </view>
      <view class="field">
        <text class="lab">反演模型</text>
        <picker class="picker-inline" :range="modeLabels" :value="modeIndex" @change="onModeChange">
          <text class="picker-text">{{ modeLabel }} ›</text>
        </picker>
      </view>
      <text class="note">{{ modeNote }}</text>
    </view>

    <!-- 基准与暗场 -->
    <view class="card">
      <view class="sec">暗场与基准</view>
      <view class="kv"><text class="k">暗场照度 Ed</text><text class="v num">{{ fmt(dark, 2) }} lx</text></view>
      <view class="kv"><text class="k">基准照度 E0</text><text class="v num">{{ hasBase ? fmt(e0, 2) + ' lx' : '未测' }}</text></view>
      <view class="kv"><text class="k">基准采样 CV</text><text class="v num">{{ e0cv !== null && e0cv === e0cv ? fmt(e0cv * 100, 2) + '%' : '--' }}</text></view>
      <view class="btnrow">
        <button class="btn" @click="startMeasure('dark')" :disabled="sampling">测暗场</button>
        <button class="btn primary" @click="startMeasure('base')" :disabled="sampling">测 220V 基准</button>
      </view>
      <text class="note">同一位置、同一几何 · 灯预热 30 s 后采样</text>
    </view>

    <!-- 采样状态 -->
    <view v-if="sampling" class="card sampling">
      <view class="kv"><text class="k">正在采样</text><text class="v num">{{ liveText }}</text></view>
      <view class="bar"><view class="bar-fill" :style="{ width: progress + '%' }"></view></view>
      <view class="kv"><text class="k">已采样本</text><text class="v num">{{ samples.length }}</text></view>
      <view class="btnrow"><button class="btn" @click="cancelSampling">取消采样</button></view>
    </view>

    <!-- 逐刻度测量 -->
    <view class="card">
      <view class="sec">逐刻度测量</view>
      <view class="field">
        <text class="lab">当前刻度</text>
        <input class="inp" type="digit" v-model="scaleInput" placeholder="例如 40" />
        <text class="unit">{{ scaleMode === 'volt' ? 'V' : scaleMode === 'percent' ? '%' : '' }}</text>
      </view>
      <view class="btnrow">
        <button class="btn" @click="takePhoto" :disabled="sampling">现场留证</button>
        <button class="btn primary" @click="startMeasure('point')" :disabled="sampling">开始采样</button>
      </view>
      <text class="note">留证照片不参与计算 · 同一刻度重复测量会覆盖前值</text>
      <view v-if="lastPoint" class="result">
        <view class="result-head">本次结果 · 刻度 {{ lastPoint.scale }}</view>
        <view class="result-main">{{ fmt(lastPoint.v, 2) }} <text class="result-unit">V rms</text></view>
        <view class="kv"><text class="k">指数区间对应</text><text class="v num">{{ fmt(lastPoint.low, 2) }} – {{ fmt(lastPoint.high, 2) }} V</text></view>
        <view class="kv"><text class="k">刻度标称</text><text class="v num">{{ fmt(lastPoint.nominal, 2) }} V</text></view>
        <view class="kv"><text class="k">偏差</text><text class="v num">{{ fmt(lastPoint.delta, 2) }} V</text></view>
        <view class="kv"><text class="k">光强比</text><text class="v num">{{ fmt(lastPoint.ratio, 4) }}</text></view>
        <view v-if="lastPoint.photo" class="kv"><text class="k">留证照片</text><text class="v small">已挂载</text></view>
        <view v-if="lastPoint.warnings.length" class="warn">{{ lastPoint.warnings.join(' · ') }}</view>
      </view>
    </view>

    <!-- 手动录入 -->
    <view v-if="manualPending" class="card">
      <view class="sec">手动录入 · {{ manualTitle }}</view>
      <text class="note">{{ manualGray ? '灰度 0-255 · 按 gamma 2.2 线性化 · 需锁定曝光' : '外部照度计或固定曝光相机的读数 · 单位 lx' }}</text>
      <view class="field">
        <text class="lab">读数</text>
        <input class="inp" type="digit" v-model="manualValue" :placeholder="manualGray ? '0-255' : 'lx'" />
        <text class="unit">{{ manualGray ? 'gray' : 'lx' }}</text>
      </view>
      <view class="btnrow">
        <button class="btn" @click="manualPending = ''">取消</button>
        <button class="btn primary" @click="submitManual">确认录入</button>
      </view>
    </view>

    <!-- 已知电压标定 -->
    <view class="card">
      <view class="sec">已知电压标定 · 可选</view>
      <text class="note">配合万用表取 2–4 个电压点，拟合该灯泡与传感器的实际指数</text>
      <view class="field">
        <text class="lab">已知电压</text>
        <input class="inp" type="digit" v-model="calV" placeholder="V rms" />
        <text class="unit">V</text>
      </view>
      <view class="btnrow">
        <button class="btn" @click="addCalManual" :disabled="sampling">手动填照度</button>
        <button class="btn primary" @click="startMeasure('cal')" :disabled="sampling">测该点照度</button>
      </view>
      <view v-if="calPoints.length" class="mini-table">
        <view class="mini-row mini-head"><text>V</text><text>E</text><text>操作</text></view>
        <view class="mini-row" v-for="(p, i) in calPoints" :key="'cal' + i">
          <text>{{ fmt(p.v, 1) }}</text><text>{{ fmt(p.e, 1) }}</text>
          <text class="mini-del" @click="removeCal(i)">删除</text>
        </view>
      </view>
      <view v-if="fitInfo" class="kv">
        <text class="k">拟合 k / R² / 点数</text>
        <text class="v num">{{ fmt(fitInfo.k, 3) }} / {{ fmt(fitInfo.r2, 4) }} / {{ fitInfo.n }}</text>
      </view>
      <text class="note">基准点 (V0, E0) 自动计入 · 拟合模式需至少 2 点</text>
    </view>

    <!-- 结果 -->
    <view class="card">
      <view class="sec">刻度对照表 · {{ table.length }} 点</view>
      <scroll-view v-if="table.length" class="table-wrap" scroll-x="true">
        <view class="trow thead">
          <text class="c1">刻度</text><text class="c2">标称 V</text><text class="c3">推算 V</text><text class="c4">区间</text><text class="c5">偏差</text><text class="c6"></text>
        </view>
        <view class="trow" v-for="(t, i) in table" :key="'row' + i">
          <text class="c1">{{ fmt(t.scale, 0) }}</text>
          <text class="c2">{{ fmt(t.nominal, 1) }}</text>
          <text class="c3 strong">{{ fmt(t.v, 1) }}</text>
          <text class="c4">{{ fmt(t.low, 0) }}–{{ fmt(t.high, 0) }}</text>
          <text class="c5">{{ fmt(t.delta, 1) }}</text>
          <text class="c6" @click="removeRow(i)">删</text>
        </view>
      </scroll-view>
      <text v-else class="note">尚无记录 · 先测暗场与基准，再逐刻度采样</text>

      <view class="chart-box">
        <canvas canvas-id="chart" id="chart" :style="{ width: chartW + 'px', height: chartH + 'px' }"></canvas>
      </view>
      <view class="legend"><text class="lg-a">推算 Vrms</text><text class="lg-b">刻度标称</text></view>

      <view class="btnrow">
        <button class="btn" @click="clearRows">清空结果</button>
        <button class="btn primary" @click="exportCSV">导出 CSV</button>
      </view>
      <view v-if="exportPath" class="kv"><text class="k">导出文件</text><text class="v small">{{ exportPath }}</text></view>
    </view>

    <view class="foot">220 V 市电带电作业需断电接线 · 灯泡表面高温<br />参数与记录保存在本机，退出后不清空</view>
  </view>
</template>

<script>
/* 算法与传感器适配层由 main.js 副作用导入后挂在 globalThis，避免 ESM / CJS 双模式冲突 */
function P() { return globalThis.Photometry }
function HUB() { return globalThis.LightSensorHub }

const SCALE_MODES = [
  { value: 'percent', label: '百分比刻度' },
  { value: 'volt', label: '电压刻度' },
  { value: 'raw', label: '无量纲刻度' }
]
const MODES = [
  { value: 'power', label: '幂律模型 k=常数', note: '单点基准即可 · 低电压区存在模型偏差' },
  { value: 'fit', label: '实测拟合 k', note: '用已知电压点做 log-log 最小二乘拟合' },
  { value: 'interp', label: '标定点分段插值', note: '不假设单一指数 · 标定范围覆盖时最稳' }
]
const STORE_KEY = 'lampvolt_state_v1'

export default {
  data() {
    return {
      channels: [],
      channelIndex: 0,
      scaleModes: SCALE_MODES,
      scaleModeIndex: 0,
      scaleMode: 'percent',
      modes: MODES,
      modeIndex: 0,
      mode: 'power',
      v0: 220.0,
      k: 3.4,
      dk: 0.4,
      dark: 0,
      e0: null,
      e0cv: null,
      ceiling: 0,
      durationMs: 2000,
      gamma: 2.2,
      scaleMax: 100,
      scaleInput: '',
      calV: '',
      calPoints: [],
      rows: [],
      sampling: false,
      currentKind: '',
      samples: [],
      liveValue: null,
      progress: 0,
      errText: '',
      pendingPhoto: '',
      manualPending: '',
      manualValue: '',
      manualGray: false,
      exportPath: '',
      sensorMax: NaN,
      sensorName: '',
      lastScale: null,
      chartW: 300,
      chartH: 180,
      _handle: null,
      _timer: null,
      _tick: null
    }
  },
  computed: {
    channelLabels() { return this.channels.map(c => c.name + (c.available ? '' : ' · 不可用')) },
    scaleModeLabels() { return SCALE_MODES.map(m => m.label) },
    scaleModeLabel() { return SCALE_MODES[this.scaleModeIndex].label },
    modeLabels() { return MODES.map(m => m.label) },
    modeLabel() { return MODES[this.modeIndex].label },
    modeNote() { return MODES[this.modeIndex].note },
    currentChannel() { return this.channels[this.channelIndex] || { name: '未检测到通道', note: '', linear: true, streaming: false, available: false } },
    hasBase() { return typeof this.e0 === 'number' && isFinite(this.e0) && this.e0 > 0 },
    ceilingText() {
      const c = Number(this.ceiling)
      if (c > 0) return this.fmt(c, 0) + ' lx · 手动'
      if (isFinite(this.sensorMax)) return this.fmt(this.sensorMax, 0) + ' lx · 传感器'
      return '取传感器量程'
    },
    liveText() { return this.liveValue === null ? '等待读数' : this.fmt(this.liveValue, 2) + ' lx' },
    durationSec() { return (this.durationMs / 1000).toFixed(1) },
    allPoints() {
      const pts = []
      const v0 = Number(this.v0)
      const e0 = Number(this.e0)
      if (v0 > 0 && isFinite(e0) && e0 > 0) pts.push({ v: v0, e: e0 })
      return pts.concat(this.calPoints)
    },
    cfg() {
      const e0 = Number(this.e0)
      return {
        v0: Number(this.v0) > 0 ? Number(this.v0) : 220,
        e0: isFinite(e0) && e0 > 0 ? e0 : NaN,
        dark: Number(this.dark) || 0,
        k: Number(this.k) > 0 ? Number(this.k) : 3.4,
        dk: Math.abs(Number(this.dk)) || 0,
        mode: this.mode,
        points: this.allPoints,
        scaleMode: this.scaleMode,
        scaleMax: Number(this.scaleMax) > 0 ? Number(this.scaleMax) : 100
      }
    },
    table() { return P() ? P().buildTable(this.cfg, this.rows) : [] },
    /* 单点结果改为派生值：改 k、改基准或换模型后立即同步，不与表格脱节 */
    lastPoint() {
      const t = this.table
      if (!t.length) return null
      /* buildTable 与 rows 同序，按最近一次测量的刻度定位，避免表格排序后错位 */
      let idx = -1
      for (let i = t.length - 1; i >= 0; i--) {
        if (t[i].scale === this.lastScale) { idx = i; break }
      }
      if (idx < 0) idx = t.length - 1
      const row = this.rows[idx] || {}
      const x = t[idx]
      const cvw = isFinite(row.cv) && row.cv > 0.05 ? ['采样 CV ' + this.fmt(row.cv * 100, 1) + '%'] : []
      return {
        scale: x.scale, v: x.v, low: x.low, high: x.high, ratio: x.ratio,
        nominal: x.nominal, delta: x.delta, photo: row.note ? row.note : '',
        warnings: x.warnings.concat(cvw)
      }
    },
    manualTitle() {
      if (this.manualPending === 'dark') return '暗场'
      if (this.manualPending === 'base') return '基准'
      if (this.manualPending === 'cal') return '标定点照度'
      if (this.manualPending === 'calm') return '标定点照度'
      return '刻度 ' + (this.scaleInput || '--')
    },
    fitInfo() { return P() ? P().fitLogLog(this.allPoints, Number(this.dark) || 0) : null }
  },
  watch: {
    table() { this.$nextTick(() => this.drawChart()) },
    scaleMode() { this.$nextTick(() => this.drawChart()) },
    rows: { handler() { this.saveState() }, deep: true },
    calPoints: { handler() { this.saveState() }, deep: true },
    e0() { this.saveState() },
    dark() { this.saveState() },
    v0() { this.saveState() },
    k() { this.saveState() },
    dk() { this.saveState() },
    scaleMax() { this.saveState() },
    mode() { this.saveState() },
    channelIndex() { this.saveState() }
  },
  created() {
    const hub = HUB()
    this.channels = hub ? hub.probe() : []
    /* 原生通道是否可用由系统传感器表决定，探到量程则直接作为饱和阈值 */
    if (hub && hub.probeNative) {
      const n = hub.probeNative()
      if (n && n.available) {
        this.sensorMax = n.maxRange
        this.sensorName = n.name || ''
      }
    }
    this.loadState()
    const first = this.channels.findIndex(c => c.available && c.streaming && c.id !== 'demo')
    const saved = this.channels.findIndex(c => c.id === this._savedChannel && c.available)
    this.channelIndex = saved >= 0 ? saved : (first >= 0 ? first : Math.max(0, this.channels.findIndex(c => c.id === 'demo')))
    try {
      /* 画布宽度 = 750rpx 减去页面与卡片各 24rpx 的内边距 */
      this.chartW = Math.max(240, Math.floor(uni.upx2px(750 - 96)))
    } catch (e) {
      try { this.chartW = Math.max(240, Math.floor(uni.getSystemInfoSync().windowWidth - 48)) } catch (e2) { this.chartW = 300 }
    }
  },
  onReady() { this.$nextTick(() => this.drawChart()) },
  onHide() { this.cancelSampling() },
  onUnload() { this.cancelSampling() },
  methods: {
    fmt(x, d) { return P() ? P().fmt(x, d) : String(x) },
    onChannelChange(e) { this.channelIndex = Number(e.detail.value) || 0; this.errText = '' },
    onScaleModeChange(e) {
      this.scaleModeIndex = Number(e.detail.value) || 0
      this.scaleMode = SCALE_MODES[this.scaleModeIndex].value
      if (this.scaleMode === 'volt') this.scaleMax = 250
      if (this.scaleMode === 'percent') this.scaleMax = 100
    },
    onModeChange(e) { this.modeIndex = Number(e.detail.value) || 0; this.mode = MODES[this.modeIndex].value },
    onDurationInput(e) {
      const s = parseFloat(e.detail.value)
      if (isFinite(s) && s > 0) this.durationMs = Math.round(Math.min(30, Math.max(0.5, s)) * 1000)
    },
    toast(msg) { uni.showToast({ title: msg, icon: 'none', duration: 1600 }) },

    /* 参数与记录落本地存储，App 被杀进程后重新打开仍在 */
    saveState() {
      if (this._saveTimer) clearTimeout(this._saveTimer)
      this._saveTimer = setTimeout(() => {
        this._saveTimer = null
        try {
          uni.setStorageSync(STORE_KEY, {
            ver: 1,
            v0: this.v0, k: this.k, dk: this.dk, dark: this.dark,
            e0: this.e0, e0cv: this.e0cv,
            scaleMode: this.scaleMode, scaleMax: this.scaleMax, mode: this.mode,
            rows: this.rows, calPoints: this.calPoints,
            channel: this.currentChannel.id
          })
        } catch (e) { /* 存储不可用时忽略 */ }
      }, 400)
    },
    loadState() {
      let s = null
      try { s = uni.getStorageSync(STORE_KEY) } catch (e) { s = null }
      if (!s || typeof s !== 'object') return
      if (s.v0 > 0) this.v0 = s.v0
      if (s.k > 0) this.k = s.k
      if (isFinite(s.dk)) this.dk = s.dk
      if (isFinite(s.dark)) this.dark = s.dark
      if (isFinite(s.e0) && s.e0 > 0) this.e0 = s.e0
      if (isFinite(s.e0cv)) this.e0cv = s.e0cv
      if (s.scaleMax > 0) this.scaleMax = s.scaleMax
      if (Array.isArray(s.rows)) this.rows = s.rows
      if (Array.isArray(s.calPoints)) this.calPoints = s.calPoints
      const mi = MODES.findIndex(m => m.value === s.mode)
      if (mi >= 0) { this.modeIndex = mi; this.mode = s.mode }
      const si = SCALE_MODES.findIndex(m => m.value === s.scaleMode)
      if (si >= 0) { this.scaleModeIndex = si; this.scaleMode = s.scaleMode }
      this._savedChannel = s.channel || ''
      if (this.rows.length) this.lastScale = this.rows[this.rows.length - 1].scale
    },

    demoTarget(kind) {
      const c = this.cfg
      const base = isFinite(c.e0) && c.e0 > 0 ? c.e0 : 4200
      const v0 = c.v0
      const k = c.k
      const dark = c.dark
      if (kind === 'dark') return 12
      if (kind === 'base') return base
      let v = v0
      if (kind === 'cal') v = Number(this.calV) > 0 ? Number(this.calV) : v0
      if (kind === 'point') {
        const f = Math.min(1, Math.max(0, Number(this.scaleInput) / c.scaleMax || 0))
        v = v0 * (0.045 + 0.955 * Math.pow(f, 1.32))
      }
      return dark + (base - dark) * Math.pow(v / v0, k)
    },
    effectiveCeiling() {
      const c = Number(this.ceiling)
      if (c > 0) return c
      if (this._handle && isFinite(this._handle.info.maximumRange)) return this._handle.info.maximumRange
      return this.sensorMax
    },

    startMeasure(kind) {
      if (this.sampling) return
      const hub = HUB()
      if (!hub) { this.errText = '采集模块未加载'; return }
      const ch = this.currentChannel
      if (!ch.available) { this.errText = '当前通道不可用，切换到演示数据或手动录入'; return }
      if (kind === 'point' && !(parseFloat(this.scaleInput) >= 0)) { this.toast('先填当前刻度'); return }
      if (kind === 'cal' && !(parseFloat(this.calV) > 0)) { this.toast('先填已知电压'); return }
      if (kind === 'point' && !this.hasBase) { this.toast('先测 220V 基准'); return }

      /* 非流式通道走页面内联录入，不依赖 showModal 的可编辑输入 */
      if (!ch.streaming) {
        this.errText = ''
        this.manualPending = kind
        this.manualValue = ''
        this.manualGray = ch.id === 'gray'
        return
      }

      this.errText = ''
      this.samples = []
      this.liveValue = null
      this.progress = 0
      this.currentKind = kind
      this.sampling = true
      this._handle = hub.open(ch.id, {
        onSample: it => { this.samples.push(it); this.liveValue = it.value },
        onError: e => {
          this.errText = '采样失败 · ' + (e && e.message ? e.message : String(e))
          this.finishSampling(true)
        }
      }, { demoTarget: this.demoTarget(kind), gamma: Number(this.gamma) || 2.2 })

      /* 打开失败时 onError 已同步把 sampling 置回 false，此处必须早退，否则残留定时器 */
      if (!this.sampling) return

      const t0 = Date.now()
      this._tick = setInterval(() => {
        const dt = Date.now() - t0
        this.progress = Math.min(100, dt / this.durationMs * 100)
      }, 80)
      this._timer = setTimeout(() => this.finishSampling(false), this.durationMs)
    },

    finishSampling(failed) {
      if (this._timer) { clearTimeout(this._timer); this._timer = null }
      if (this._tick) { clearInterval(this._tick); this._tick = null }
      if (this._handle) this._handle.stop()
      this.sampling = false
      this.progress = 100
      if (failed) return
      const hub = HUB()
      const a = hub.analyze(this.samples, {
        ceiling: this.effectiveCeiling(),
        channel: this.currentChannel.id,
        unit: this.currentChannel.unit
      })
      if (!a.n) { this.errText = '没有有效采样 · 检查通道与权限'; return }
      if (a.saturated) this.errText = '读数接近量程上限 · 增加距离或加中性衰减片，重新测基准'
      if (this.currentKind === 'dark') {
        this.dark = a.mean
        this.toast('暗场已记录')
      } else if (this.currentKind === 'base') {
        this.e0 = a.mean
        this.e0cv = a.cv
        if (this.dark > a.mean * 0.3) {
          this.errText = '暗场占基准 ' + this.fmt(this.dark / a.mean * 100, 0) + '% · 测暗场时确认灯已熄灭'
        }
        this.toast('基准已记录')
      } else if (this.currentKind === 'cal') {
        this.calPoints.push({ v: Number(this.calV), e: a.mean })
        this.toast('标定点已添加')
      } else if (this.currentKind === 'point') {
        const scale = Number(this.scaleInput)
        const rec = { scale: scale, e: a.mean, cv: a.cv, saturated: a.saturated, note: this.pendingPhoto }
        const at = this.rows.findIndex(r => r.scale === scale)
        if (at >= 0) {
          this.rows.splice(at, 1, rec)
          this.toast('刻度 ' + scale + ' 已更新')
        } else {
          this.rows.push(rec)
          this.toast('已记录刻度 ' + scale)
        }
        this.rows = this.rows.slice().sort((p, q) => p.scale - q.scale)
        this.lastScale = scale
        this.pendingPhoto = ''
      }
      this.$nextTick(() => this.drawChart())
    },

    cancelSampling() {
      if (this._timer) { clearTimeout(this._timer); this._timer = null }
      if (this._tick) { clearInterval(this._tick); this._tick = null }
      if (this._handle) { this._handle.stop(); this._handle = null }
      this.sampling = false
      this.progress = 0
    },

    submitManual() {
      const kind = this.manualPending
      const v = parseFloat(this.manualValue)
      if (!isFinite(v)) { this.toast('请输入数值'); return }
      if (v < 0) { this.toast('数值不能为负'); return }
      const hub = HUB()
      const ch = this.currentChannel
      if (!hub || !ch.available) { this.errText = '采集模块不可用'; return }
      this.samples = []
      this.currentKind = kind === 'calm' ? 'cal' : kind
      this.manualPending = ''
      this.errText = ''
      this._handle = hub.open(ch.id, {
        onSample: it => this.samples.push(it),
        onError: e => { this.errText = '录入失败 · ' + (e && e.message ? e.message : String(e)) }
      }, { gamma: Number(this.gamma) || 2.2 })
      this._handle.push(v)
      this.finishSampling(false)
    },

    /* 照度录入走页面内联输入，不依赖 showModal 的可编辑输入 */
    addCalManual() {
      const v = parseFloat(this.calV)
      if (!(v > 0)) { this.toast('先填已知电压'); return }
      this.errText = ''
      this.manualPending = 'calm'
      this.manualValue = ''
      this.manualGray = this.currentChannel.id === 'gray'
    },
    removeCal(i) { this.calPoints.splice(i, 1) },

    takePhoto() {
      uni.chooseImage({
        count: 1,
        sourceType: ['camera'],
        success: res => {
          this.pendingPhoto = res.tempFilePaths[0] || ''
          this.toast('留证已挂载到下一条记录')
        },
        fail: () => this.toast('未取得照片')
      })
    },

    removeRow(i) {
      uni.showModal({
        title: '删除该记录',
        content: '· 刻度 ' + this.fmt(this.rows[i].scale, 0) + ' 的测量值将被移除',
        cancelText: '取消',
        confirmText: '确定',
        success: res => { if (res.confirm) this.rows.splice(i, 1) }
      })
    },
    clearRows() {
      if (!this.rows.length) return
      uni.showModal({
        title: '清空结果',
        content: '· 全部刻度记录将被删除\n· 基准值、暗场值与标定点保留',
        cancelText: '取消',
        confirmText: '确定',
        success: res => {
          if (res.confirm) { this.rows = []; this.toast('结果已清空') }
        }
      })
    },
    /* 先写公共下载目录（文件管理器可见），失败退私有目录，再失败退剪贴板 */
    exportCSV() {
      if (!this.table.length) { this.toast('尚无结果'); return }
      const csv = P().toCSV(this.table)
      const stamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14)
      const name = 'lampvolt_' + stamp + '.csv'
      this.exportPath = ''
      if (typeof plus === 'undefined' || !plus.io) { this.clipboardCSV(csv); return }
      const tries = [
        { type: plus.io.PUBLIC_DOWNLOADS, label: '下载/' },
        { type: plus.io.PRIVATE_DOC, label: '_doc/' }
      ]
      const step = i => {
        if (i >= tries.length) { this.clipboardCSV(csv); return }
        const t = tries[i]
        let settled = false
        const next = () => { if (!settled) { settled = true; step(i + 1) } }
        try {
          plus.io.requestFileSystem(t.type, fs => {
            fs.root.getFile(name, { create: true }, entry => {
              entry.createWriter(w => {
                w.onwrite = () => {
                  if (settled) return
                  settled = true
                  this.exportPath = t.label + name
                  this.toast('已保存 ' + name)
                }
                w.onerror = next
                w.write(csv)
              }, next)
            }, next)
          }, next)
        } catch (e) { next() }
      }
      step(0)
    },
    clipboardCSV(csv) {
      uni.setClipboardData({ data: csv, success: () => this.toast('CSV 已复制到剪贴板') })
    },

    drawChart() {
      const W = this.chartW, H = this.chartH
      try {
        const ctx = uni.createCanvasContext('chart', this)
        const L = 34, R = 8, T = 10, B = 22
        const pw = W - L - R, ph = H - T - B
        const v0ref = Number(this.v0) || 220
        const smax = Number(this.scaleMax) > 0 ? Number(this.scaleMax) : 100
        const vmax = Math.max(50, v0ref, this.scaleMode === 'volt' ? smax : 0) * 1.05
        const X = s => L + pw * Math.min(1, Math.max(0, s / smax))
        const Y = v => T + ph * (1 - v / vmax)
        ctx.clearRect(0, 0, W, H)
        ctx.setFillStyle('#ffffff')
        ctx.fillRect(0, 0, W, H)
        ctx.setStrokeStyle('#e5e7eb')
        ctx.setLineWidth(1)
        for (let i = 0; i <= 4; i++) {
          const y = T + ph * i / 4
          ctx.beginPath(); ctx.moveTo(L, y); ctx.lineTo(W - R, y); ctx.stroke()
          ctx.setFillStyle('#9ca3af'); ctx.setFontSize(9)
          ctx.fillText(String(Math.round(vmax * (1 - i / 4))), 2, y + 3)
        }
        /* 标称参考线：电压刻度即刻度值本身，百分比按满刻度线性换算 */
        const nominalAt = s => this.scaleMode === 'volt' ? s : v0ref * s / smax
        if (this.scaleMode !== 'raw') {
          ctx.setStrokeStyle('#c7d2fe'); ctx.setLineWidth(1.5)
          const seg = smax / 24
          for (let s = 0; s < smax; s += seg * 2) {
            const s1 = s, s2 = Math.min(smax, s + seg)
            ctx.beginPath()
            ctx.moveTo(X(s1), Y(nominalAt(s1)))
            ctx.lineTo(X(s2), Y(nominalAt(s2)))
            ctx.stroke()
          }
        }
        const pts = this.table.filter(t => isFinite(t.v)).slice().sort((a, b) => a.scale - b.scale)
        if (pts.length > 1) {
          ctx.setStrokeStyle('#1d4ed8'); ctx.setLineWidth(2)
          ctx.beginPath()
          pts.forEach((t, i) => { if (i === 0) ctx.moveTo(X(t.scale), Y(t.v)); else ctx.lineTo(X(t.scale), Y(t.v)) })
          ctx.stroke()
        }
        ctx.setFillStyle('#1d4ed8')
        pts.forEach(t => { ctx.beginPath(); ctx.arc(X(t.scale), Y(t.v), 3, 0, 2 * Math.PI); ctx.fill() })
        ctx.setFillStyle('#6b7280'); ctx.setFontSize(9)
        ctx.fillText('0', L - 2, H - 6)
        ctx.fillText(String(smax), W - R - 16, H - 6)
        if (!pts.length) { ctx.setFillStyle('#9ca3af'); ctx.fillText('尚无测量点', L + 12, T + ph / 2) }
        ctx.draw()
      } catch (e) { /* 图表失败不影响测量与导出 */ }
    }
  }
}
</script>

<style>
.page { padding: 24rpx 24rpx 60rpx; }
.hdr { padding: 8rpx 4rpx 24rpx; }
.hdr-line { display: flex; align-items: baseline; justify-content: space-between; }
.title { font-size: 40rpx; font-weight: 600; letter-spacing: 1rpx; }
.link { font-size: 24rpx; color: #1d4ed8; }
.sub { display: block; margin-top: 8rpx; font-size: 23rpx; color: #6b7280; }
.card { background: #ffffff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx; box-shadow: 0 1rpx 4rpx rgba(15, 23, 42, 0.05); }
.sec { font-size: 27rpx; font-weight: 600; color: #111827; margin-bottom: 18rpx; padding-left: 14rpx; border-left: 5rpx solid #1d4ed8; }
.kv { display: flex; justify-content: space-between; align-items: center; padding: 9rpx 0; border-bottom: 1rpx solid #f1f2f4; }
.kv:last-child { border-bottom: none; }
.k { font-size: 24rpx; color: #6b7280; }
.v { font-size: 25rpx; color: #1f2329; }
.v.num { font-variant-numeric: tabular-nums; }
.v.small { font-size: 20rpx; max-width: 60%; text-align: right; }
.note { display: block; font-size: 21rpx; color: #8b909a; line-height: 1.6; margin: 8rpx 0 14rpx; }
.field { display: flex; align-items: center; min-height: 72rpx; border-bottom: 1rpx solid #f1f2f4; }
.lab { width: 210rpx; font-size: 24rpx; color: #374151; }
.inp { flex: 1; font-size: 26rpx; color: #111827; text-align: right; padding: 0 12rpx; }
.unit { width: 100rpx; text-align: right; font-size: 22rpx; color: #9ca3af; }
.picker { border: 1rpx solid #e5e7eb; border-radius: 10rpx; padding: 16rpx 20rpx; }
.picker-inner { display: flex; justify-content: space-between; font-size: 26rpx; }
.picker-arrow { color: #1d4ed8; font-size: 22rpx; }
.picker-inline { flex: 1; text-align: right; }
.picker-text { font-size: 25rpx; color: #1d4ed8; }
.btnrow { display: flex; margin-top: 20rpx; }
.btnrow .btn { margin-right: 16rpx; }
.btnrow .btn:last-child { margin-right: 0; }
.btn { flex: 1; font-size: 25rpx; line-height: 76rpx; height: 76rpx; background: #f3f4f6; color: #374151; border-radius: 10rpx; border: none; }
.btn.primary { background: #1d4ed8; color: #ffffff; }
.btn[disabled] { opacity: 0.45; }
.btn::after { border: none; }
.err { margin-top: 14rpx; font-size: 22rpx; color: #b45309; line-height: 1.5; }
.warn { margin-top: 12rpx; font-size: 21rpx; color: #b45309; line-height: 1.5; }
.sampling { border-left: 6rpx solid #1d4ed8; }
.bar { height: 8rpx; background: #eef0f4; border-radius: 4rpx; margin: 16rpx 0; overflow: hidden; }
.bar-fill { height: 100%; background: #1d4ed8; }
.result { margin-top: 24rpx; padding: 20rpx; background: #f8fafc; border-radius: 12rpx; }
.result-head { font-size: 22rpx; color: #6b7280; }
.result-main { font-size: 56rpx; font-weight: 600; color: #1d4ed8; margin: 10rpx 0 14rpx; font-variant-numeric: tabular-nums; }
.result-unit { font-size: 24rpx; font-weight: 400; color: #64748b; }
.mini-table { margin-top: 18rpx; border-top: 1rpx solid #eef0f4; }
.mini-row { display: flex; justify-content: space-between; padding: 12rpx 6rpx; border-bottom: 1rpx solid #f1f2f4; font-size: 23rpx; }
.mini-head { color: #9ca3af; font-size: 21rpx; }
.mini-del { color: #b45309; }
.table-wrap { width: 100%; white-space: nowrap; }
.trow { display: flex; width: 100%; min-width: 660rpx; padding: 14rpx 0; border-bottom: 1rpx solid #f1f2f4; font-size: 22rpx; }
.thead { color: #9ca3af; font-size: 20rpx; }
.c1 { width: 13%; } .c2 { width: 17%; } .c3 { width: 19%; } .c4 { width: 26%; } .c5 { width: 15%; text-align: right; } .c6 { width: 10%; text-align: right; color: #b45309; }
.strong { color: #1d4ed8; font-weight: 600; }
.chart-box { margin: 24rpx 0 8rpx; display: flex; justify-content: center; }
.legend { display: flex; font-size: 20rpx; color: #6b7280; }
.legend text { margin-right: 28rpx; }
.lg-a::before { content: ''; display: inline-block; width: 18rpx; height: 4rpx; background: #1d4ed8; vertical-align: middle; margin-right: 8rpx; }
.lg-b::before { content: ''; display: inline-block; width: 18rpx; height: 4rpx; background: #c7d2fe; vertical-align: middle; margin-right: 8rpx; }
.foot { font-size: 20rpx; color: #9ca3af; text-align: center; padding: 20rpx 0 40rpx; line-height: 1.6; }
</style>
