<template>
  <view class="page">
    <view class="hdr">
      <text class="title">原理与操作规范</text>
      <text class="sub">斜体变量含义见各节 · 公式中 V 均为有效值</text>
    </view>

    <view class="card">
      <view class="sec">一 · 量测链路</view>
      <text class="p">灯丝热时间常数约 40–100 ms，远大于 50 Hz 市电的 10 ms 半周期，因此灯丝温度跟随的是一个周期内的平均功率，而不是瞬时电压。灯丝在单个周期内近似为定值电阻 R(T)，于是：</text>
      <view class="eq">P̄ = ⟨u²(t) / R(T)⟩ ≈ Vrms² / R(T)</view>
      <text class="p">额定点附近的白炽灯经验关系（标准手册与 IEC 相关资料通用取值）：</text>
      <view class="eq">Φ / Φn = (Vrms / Vn)^k ,  k ≈ 3.4</view>
      <view class="eq">I ∝ V^0.55   P ∝ V^1.6   Tcolor ∝ V^0.42</view>
      <text class="p">固定灯泡与手机的相对几何后，传感器处的照度 E 与光通量 Φ 成正比。扣除暗场 Ed：</text>
      <view class="eq">e = E测 − Ed</view>
      <view class="eq hi">Vx = V0 · ( ex / e0 )^(1/k)</view>
      <text class="p">其中 V0 是灯直连市电时的有效值，e0 是对应净照度。程序对每次采样取均值并给出变异系数，指数区间 [k−Δk, k+Δk] 换算成电压上下限。</text>
    </view>

    <view class="card">
      <view class="sec">二 · 为什么是有效值</view>
      <text class="p">可控硅相位斩波后，输出不再是正弦。平均值、峰值、整流平均值都不对应灯丝的发热，只有 Vrms 与平均功率等价。这一点对校准本身有利：由光强反演得到的就是功率等效真有效值，而普通非真有效值万用表在斩波波形下反而会读错。</text>
      <text class="p">若手上是接触式自耦调压器，输出仍是正弦，刻度标称值与真有效值一致；同一套比值公式照样成立，只是不存在波形误差。</text>
      <text class="p">两种情形在程序里共用一套计算，差别体现在「刻度类型」和误差来源上。</text>
    </view>

    <view class="card">
      <view class="sec">三 · 基准比值与暗场</view>
      <text class="p">手机环境光传感器的绝对精度通常在 ±20% 量级，光谱响应与 CIE 明视觉 V(λ) 曲线不完全吻合，安装位置、灯罩、电网波动、灯泡老化都会改变比例系数。把这些因素当作常数，用同一台设备、同一位置、同一量程的比值即可约掉：</text>
      <view class="eq">ex / e0 = Φx / Φ0</view>
      <text class="p">暗场必须在灯灭、其余条件不变时单独测。若暗场占基准读数超过 10%，低压段的相对误差会被明显放大，程序会给出提示。</text>
      <text class="p">前提：手机固定、距离与角度不变、无其他光源变化、传感器不触及量程上限。</text>
    </view>

    <view class="card">
      <view class="sec">四 · 模型边界与标定</view>
      <text class="p">k = 3.4 是额定电压附近几％变化范围内的经验指数。降压到额定的 70% 以下时，钨丝电阻随温度下降、光谱红移，指数不再是常数，直接套单一 k 会产生系统性偏差。</text>
      <text class="p">程序提供两种修正，按精度排序：</text>
      <view class="li">· 实测拟合 k：配合万用表取 2–4 个已知电压点，在 ln E – ln V 上做最小二乘，用拟合值替换理论值</view>
      <view class="li">· 分段插值：不假设单一指数，在标定点的 (ln E, ln V) 上线性插值，标定范围覆盖待测段时最稳</view>
      <text class="p">基准点 (V0, E0) 自动计入标定点集合。拟合结果会给出 k、R² 与点数；点数不足时程序自动退回幂律模型并标注。</text>
    </view>

    <view class="card">
      <view class="sec">五 · 误差量级</view>
      <view class="kv"><text class="k">照度随机噪声</text><text class="v">1–2% → 电压 0.3–0.6%</text></view>
      <view class="kv"><text class="k">δV / V 传播</text><text class="v">≈ (1/k) · (δe / e)</text></view>
      <view class="kv"><text class="k">k 取 3.0–3.8</text><text class="v">光强比 0.1 时电压差约 ±8%</text></view>
      <view class="kv"><text class="k">低压段综合</text><text class="v">±10% 量级，需用标定点收敛</text></view>
      <text class="p">光强比低于 0.02 时幂律模型已不可用，程序会标注。电压区间只反映指数的不确定度，不含光感光谱失配等系统误差。</text>
    </view>

    <view class="card">
      <view class="sec">六 · 频闪、饱和与稳定性</view>
      <view class="li">· 斩波后光输出含 100 Hz 脉动，传感器积分时间与采样率可能与之混叠，采样时长不少于 2 s</view>
      <view class="li">· 采样变异系数 CV 超过 5% 时视为不稳定，先延长采样再读数</view>
      <view class="li">· 环境光传感器上限常见 10 k–100 k lx，近距离正对灯丝会饱和；加磨砂罩或拉远距离，并让基准与所有刻度共用同一衰减条件</view>
      <view class="li">· 每次调压后等 5 s 再采样，灯预热 30 s；变压器全导通刻度应接近基准读数，用这一条检查漂移</view>
    </view>

    <view class="card">
      <view class="sec">七 · 摄像头为何不作定量</view>
      <text class="p">手机摄像头的自动曝光会随场景亮度反向调整增益与快门，恰好抵消待测的亮度变化；JPEG 还经过 gamma、色调曲线与 HDR 处理，短快门与 100 Hz 脉动叠加会产生混叠。在没有 RAW 与锁定 ISO / 快门的前提下，画面灰度与照度之间没有稳定的单调线性关系。</text>
      <text class="p">本程序把摄像头用于现场留证，照片路径写入该次记录，不参与计算。定量通道只有环境光传感器与手动录入；后者可接入外部照度计，或锁定了曝光的相机读数（灰度通道按 gamma 2.2 线性化）。</text>
    </view>

    <view class="card">
      <view class="sec">八 · 操作顺序</view>
      <view class="li">1. 固定手机与灯泡位置，遮挡其他光源，断电状态下完成接线</view>
      <view class="li">2. 灯灭，测暗场 Ed</view>
      <view class="li">3. 灯直连市电，预热 30 s，测基准 E0；有万用表则填入实测 V0</view>
      <view class="li">4. 接入斩波调压器，从低到高逐刻度调压，每点稳定 5 s 后采样</view>
      <view class="li">5. 查看刻度对照表与偏差列；刻度标称线为虚线，推算曲线为实线</view>
      <view class="li">6. 需要更高精度时，用万用表补 2–4 个已知电压点，切换到拟合或插值模型</view>
      <view class="li">7. 导出 CSV，或复制剪贴板内容到表格软件</view>
    </view>

    <view class="card danger">
      <view class="sec">九 · 安全</view>
      <text class="p">220 V 市电与调压器一次侧带电，接线与改线必须断电。灯泡与灯座工作温度高，测量过程中不要触碰。调压器输出端在斩波状态下不是隔离电源，示波器与万用表接地夹不可随意搭接。</text>
    </view>

    <view class="foot">参考：白炽灯电压重定标经验指数（Standard Handbook for Electrical Engineers）、TRIAC 相位调光与 Vrms 关系</view>
  </view>
</template>

<script>
export default {
  data() { return {} },
  methods: {}
}
</script>

<style>
.page { padding: 24rpx 24rpx 70rpx; }
.hdr { padding: 8rpx 4rpx 24rpx; }
.title { font-size: 36rpx; font-weight: 600; }
.sub { display: block; margin-top: 8rpx; font-size: 22rpx; color: #6b7280; }
.card { background: #ffffff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx; box-shadow: 0 1rpx 4rpx rgba(15, 23, 42, 0.05); }
.card.danger { border-left: 6rpx solid #b45309; }
.sec { font-size: 27rpx; font-weight: 600; color: #111827; margin-bottom: 18rpx; padding-left: 14rpx; border-left: 5rpx solid #1d4ed8; }
.p { display: block; font-size: 24rpx; line-height: 1.75; color: #374151; margin-bottom: 14rpx; }
.eq { background: #f8fafc; border-radius: 8rpx; padding: 16rpx 18rpx; margin: 12rpx 0; font-family: "Courier New", monospace; font-size: 24rpx; color: #1f2937; }
.eq.hi { background: #eef2ff; color: #1e3a8a; font-weight: 600; }
.li { display: block; font-size: 23rpx; line-height: 1.75; color: #374151; padding: 6rpx 0; }
.kv { display: flex; justify-content: space-between; align-items: center; padding: 12rpx 0; border-bottom: 1rpx solid #f1f2f4; }
.kv:last-of-type { border-bottom: none; }
.k { font-size: 23rpx; color: #6b7280; }
.v { font-size: 23rpx; color: #1f2329; }
.foot { font-size: 20rpx; color: #9ca3af; text-align: center; padding: 16rpx 0 40rpx; line-height: 1.6; }
</style>
