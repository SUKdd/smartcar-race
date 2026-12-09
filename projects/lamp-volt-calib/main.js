import App from './App'
import { createSSRApp } from 'vue'

/* 两个 common 模块为普通脚本，副作用导入后挂到 globalThis，H5 / App / preview.html 共用一份算法 */
import '@/common/photometry.js'
import '@/common/lightSensor.js'

export function createApp() {
  const app = createSSRApp(App)
  return { app }
}
