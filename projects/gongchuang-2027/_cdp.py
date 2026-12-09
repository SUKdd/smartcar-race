#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""最小 CDP 客户端：驱动本机 Edge（非 headless，带 --remote-debugging-port）抓取渲染后的页面文本。

oshwhub 的 CloudWAF 会识别 headless 指纹直接返回「访问被拦截」，
所以必须用有界面的 Edge。CDP 走 websocket，这里手写 RFC6455 客户端，避免装依赖。

用法:
    python _cdp.py text  <url>            # 打开并输出 body.innerText
    python _cdp.py links <url>            # 输出页面上所有链接的文本与 href
    python _cdp.py shot  <url> <out.png>  # 截图
"""
import base64
import json
import os
import socket
import struct
import sys
import time
import urllib.parse
import urllib.request

HOST, PORT = "127.0.0.1", 9222

# 系统装了代理时 urllib 会把 127.0.0.1 也塞进隧道，导致 502，必须显式禁用
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http_json(path):
    with _OPENER.open("http://%s:%d%s" % (HOST, PORT, path), timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def pick_page():
    """Edge 的 /json/new 在新版返回 502，改为复用已有的 page target 再导航。"""
    targets = http_json("/json/list")
    for t in targets:
        if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
            return t
    raise RuntimeError("没有可用的 page target，先手动打开一次 Edge")


class WS:
    def __init__(self, url):
        assert url.startswith("ws://")
        rest = url[5:]
        hostport, path = rest.split("/", 1)
        path = "/" + path
        host, _, port = hostport.partition(":")
        port = int(port or 80)
        self.sock = socket.create_connection((host, port), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        hs = (
            "GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\n"
            "Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n" % (path, host, port, key)
        )
        self.sock.sendall(hs.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            d = self.sock.recv(4096)
            if not d:
                raise RuntimeError("握手失败")
            buf += d
        self.buf = buf.split(b"\r\n\r\n", 1)[1]
        self._id = 0

    def _read(self, n):
        while len(self.buf) < n:
            d = self.sock.recv(65536)
            if not d:
                raise EOFError
            self.buf += d
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send(self, text):
        data = text.encode()
        head = bytearray([0x81])
        n = len(data)
        if n < 126:
            head.append(0x80 | n)
        elif n < 65536:
            head.append(0x80 | 126)
            head += struct.pack(">H", n)
        else:
            head.append(0x80 | 127)
            head += struct.pack(">Q", n)
        mask = os.urandom(4)
        head += mask
        self.sock.sendall(bytes(head) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def recv_msg(self):
        parts = []
        while True:
            b1, b2 = self._read(2)
            fin, op = b1 & 0x80, b1 & 0x0F
            masked, ln = b2 & 0x80, b2 & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", self._read(2))[0]
            elif ln == 127:
                ln = struct.unpack(">Q", self._read(8))[0]
            mask = self._read(4) if masked else None
            payload = self._read(ln)
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if op == 0x8:
                raise EOFError
            if op == 0x9:
                continue
            parts.append(payload)
            if fin:
                break
        return b"".join(parts).decode("utf-8", "replace")

    def call(self, method, params=None, timeout=40):
        self._id += 1
        mid = self._id
        self.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        t0 = time.time()
        while time.time() - t0 < timeout:
            msg = json.loads(self.recv_msg())
            if msg.get("id") == mid:
                return msg
        raise TimeoutError(method)


def eval_js(ws, expr):
    r = ws.call("Runtime.evaluate", {
        "expression": expr, "returnByValue": True, "awaitPromise": True,
    })
    res = r.get("result", {})
    if "exceptionDetails" in r:
        raise RuntimeError(json.dumps(r["exceptionDetails"])[:300])
    return res.get("result", {}).get("value")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    mode, url = sys.argv[1], sys.argv[2]

    tab = pick_page()
    ws = WS(tab["webSocketDebuggerUrl"])
    try:
        ws.call("Page.enable")
        ws.call("Runtime.enable")
        ws.call("Page.navigate", {"url": url})
        # 等 document.readyState=complete 且等一会儿让 XHR 回来
        deadline = time.time() + 25
        while time.time() < deadline:
            try:
                st = eval_js(ws, "document.readyState")
            except Exception:
                st = None
            if st == "complete":
                break
            time.sleep(0.5)
        time.sleep(4)

        if mode == "text":
            print(eval_js(ws, "document.body.innerText"))
        elif mode == "links":
            data = eval_js(ws, """
                Array.from(document.querySelectorAll('a'))
                  .map(a => (a.innerText || '').trim() + '\\t' + a.href)
                  .filter(s => s.length > 5)
            """)
            for line in data or []:
                print(line)
        elif mode == "shot":
            out = sys.argv[3]
            r = ws.call("Page.captureScreenshot", {"format": "png"})
            with open(out, "wb") as f:
                f.write(base64.b64decode(r["result"]["data"]))
            print("saved", out)
        elif mode == "title":
            print(eval_js(ws, "document.title + ' | ' + location.href"))
    finally:
        ws.sock.close()


if __name__ == "__main__":
    main()
