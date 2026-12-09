# -*- coding: utf-8 -*-
"""OCR 进度监控：本地 HTTP 服务，浏览器打开 http://127.0.0.1:8899 自动刷新。"""
import os
import time
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGES = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026\u5b66\u4e60\u2018/复习资料/考研/OCR/_pages"

# 每讲总页数（前面渲染时的统计）
TOTALS = {
    "L01": 14, "L02": 10, "L03": 13, "L04": 15, "L05": 11, "L06": 13,
    "L07": 8, "L08": 17, "L09": 20, "L10": 23, "L11": 11, "L12": 10,
    "L13": 17, "L14": 17, "L15": 13, "L16": 14, "L17": 11, "L18": 12,
    "L19": 24, "L20": 21, "L21": 15, "L22": 15, "L23": 19, "L24": 4, "L25": 12,
}
TOTAL_ALL = sum(TOTALS.values())

_T0 = time.time()
_last = {"t": time.time(), "n": 0, "rate": 0.0}


def collect():
    done = {}
    total_done = 0
    for k, tot in TOTALS.items():
        p = os.path.join(PAGES, k)
        n = 0
        if os.path.isdir(p):
            n = len([f for f in os.listdir(p) if f.endswith(".md")])
        n = min(n, tot)
        done[k] = n
        total_done += n

    now = time.time()
    # 用最早完成的页的 mtime 作为起始时间，算累计平均速率
    mtimes = []
    for k in TOTALS:
        pk = os.path.join(PAGES, k)
        if os.path.isdir(pk):
            for f in os.listdir(pk):
                if f.endswith(".md"):
                    try:
                        mtimes.append(os.path.getmtime(os.path.join(pk, f)))
                    except Exception:
                        pass
    if len(mtimes) >= 10:
        # 用最近 10 页的时间跨度算瞬时速率，排除停机
        recent = sorted(mtimes)[-10:]
        span = now - recent[0]
        if span > 60:
            _last["rate"] = 10.0 / span
    elif mtimes and total_done > 0:
        span = now - min(mtimes)
        if span > 120:
            _last["rate"] = total_done / span
    _last["t"] = now
    _last["n"] = total_done
    rate = _last["rate"]                     # 页/秒
    remain = TOTAL_ALL - total_done
    eta = remain / rate if rate > 0.001 else 0
    pct = total_done * 100.0 / TOTAL_ALL
    return done, total_done, pct, rate, eta, now, (min(mtimes) if mtimes else _T0)


PAGE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="5">
<title>OCR 进度 · 宋浩线性代数</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:"Microsoft YaHei",system-ui,sans-serif;background:#f6f7f9;color:#1f2328;padding:28px 22px}}
.wrap{{max-width:860px;margin:0 auto}}
h1{{font-size:19px;font-weight:600;letter-spacing:.4px;margin-bottom:4px}}
.sub{{color:#6b7280;font-size:12.5px;margin-bottom:22px}}
.card{{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:20px 22px;margin-bottom:14px}}
.big{{font-size:34px;font-weight:600;letter-spacing:-.5px}}
.big span{{font-size:15px;color:#6b7280;font-weight:400;margin-left:6px}}
.bar{{height:12px;background:#eceef1;border-radius:6px;overflow:hidden;margin:14px 0 10px}}
.fill{{height:100%;background:linear-gradient(90deg,#2563eb,#3b82f6);border-radius:6px;transition:width .4s}}
.meta{{display:flex;gap:26px;flex-wrap:wrap;font-size:12.5px;color:#4b5563}}
.meta b{{color:#111827;font-weight:600}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:8px}}
.lec{{background:#fafbfc;border:1px solid #e9ecef;border-radius:7px;padding:8px 10px;font-size:12px}}
.lec.done{{background:#eef7f1;border-color:#cfe8d8}}
.lec.part{{background:#fff8ec;border-color:#f0dfc0}}
.lec .n{{font-weight:600;color:#111827}}
.lec .s{{color:#6b7280;font-size:11px;margin-top:2px}}
.lec.done .s{{color:#15803d}}
.lec.part .s{{color:#b45309}}
.foot{{color:#9ca3af;font-size:11.5px;margin-top:16px;text-align:center}}
</style></head><body><div class="wrap">
<h1>宋浩线性代数 · 板书 OCR</h1>
<div class="sub">PaddleOCR-VL 1.6 · CPU 三进程 · 每 5 秒自动刷新</div>

<div class="card">
  <div class="big">{done}<span>/ {total} 页</span></div>
  <div class="bar"><div class="fill" style="width:{pct:.1f}%"></div></div>
  <div class="meta">
    <div>完成度 <b>{pct:.1f}%</b></div>
    <div>速率 <b>{rpm:.1f} 页/分</b></div>
    <div>剩余 <b>{eta}</b></div>
    <div>已跑 <b>{elapsed}</b></div>
  </div>
</div>

<div class="card">
  <div class="grid">{cells}</div>
</div>

<div class="foot">数据源 {pages} · 生成于 {ts}</div>
</div></body></html>"""


def render():
    done, total_done, pct, rate, eta, now, earliest = collect()
    cells = []
    for k, tot in TOTALS.items():
        n = done[k]
        cls = "done" if n >= tot else ("part" if n else "")
        cells.append(f'<div class="lec {cls}"><div class="n">{k}</div><div class="s">{n} / {tot}</div></div>')
    elapsed = now - earliest
    eta_s = ""
    if eta > 0:
        h, m = int(eta // 3600), int((eta % 3600) // 60)
        eta_s = f"{h} 小时 {m} 分" if h else f"{m} 分钟"
    elif pct >= 99.9:
        eta_s = "已完成"
    else:
        eta_s = "估算中"
    el_h, el_m = int(elapsed // 3600), int((elapsed % 3600) // 60)
    return PAGE.format(
        done=total_done, total=TOTAL_ALL, pct=pct,
        rpm=rate * 60, eta=eta_s,
        elapsed=(f"{el_h} 小时 {el_m} 分" if el_h else f"{el_m} 分钟"),
        cells="".join(cells), pages=PAGES.replace("C:/Users/SKDD.I5-14600KF-SKDD/Desktop/", ""),
        ts=time.strftime("%H:%M:%S"),
    )


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    collect()
    srv = ThreadingHTTPServer(("127.0.0.1", 8899), H)
    print("http://127.0.0.1:8899", flush=True)
    srv.serve_forever()
