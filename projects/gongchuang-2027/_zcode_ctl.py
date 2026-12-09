#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""ZCode 桌面端控制器（CDP）。

ZCode 必须以 --remote-debugging-port=9223 启动。用法：

    python _zcode_ctl.py eval "<js 表达式>"
    python _zcode_ctl.py info                 # 标题、URL、DOM 概况
    python _zcode_ctl.py find                # 找输入框和发送按钮
    python _zcode_ctl.py send "提示词"        # 输入并发送
    python _zcode_ctl.py read [N]            # 读最近 N 条消息文本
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

HOST, PORT = "127.0.0.1", 9223
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http_json(path):
    with _OPENER.open("http://%s:%d%s" % (HOST, PORT, path), timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


class WS:
    def __init__(self, url):
        rest = url[5:]
        hostport, path = rest.split("/", 1)
        path = "/" + path
        host, _, port = hostport.partition(":")
        port = int(port or 80)
        self.sock = socket.create_connection((host, port), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        hs = ("GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\n"
              "Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\n"
              "Sec-WebSocket-Version: 13\r\n\r\n" % (path, host, port, key))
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


def pick_page():
    for t in http_json("/json/list"):
        if t.get("type") == "page" and "index.html" in (t.get("url") or ""):
            return t
    for t in http_json("/json/list"):
        if t.get("type") == "page":
            return t
    raise RuntimeError("找不到渲染进程 target")


def evaluate(ws, expr):
    r = ws.call("Runtime.evaluate", {
        "expression": expr, "returnByValue": True, "awaitPromise": True,
        "userGesture": True,
    })
    if "exceptionDetails" in r:
        d = r["exceptionDetails"]
        raise RuntimeError(str(d.get("exception", {}).get("description") or d)[:400])
    return r.get("result", {}).get("result", {}).get("value")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    tab = pick_page()
    ws = WS(tab["webSocketDebuggerUrl"])
    try:
        ws.call("Runtime.enable")
        if cmd == "eval":
            print(evaluate(ws, sys.argv[2]))
        elif cmd == "info":
            print("title:", evaluate(ws, "document.title"))
            print("url  :", evaluate(ws, "location.href")[:120])
            print("body :", evaluate(ws, "document.body.innerText.length"), "字符")
            print("editable:", evaluate(ws, """
                JSON.stringify(Array.from(document.querySelectorAll(
                  'textarea,[contenteditable="true"],[role="textbox"],input[type="text"]'))
                  .map(function(e){return {tag:e.tagName, cls:(e.className||'').toString().slice(0,60),
                    ce:e.getAttribute('contenteditable'), ph:e.getAttribute('placeholder')||'',
                    vis:e.offsetParent!==null}}))
            """))
        elif cmd == "find":
            print(evaluate(ws, """
                (function(){
                  var out = [];
                  document.querySelectorAll('textarea,[contenteditable="true"],[role="textbox"]').forEach(function(e){
                    if (e.offsetParent===null) return;
                    var r = e.getBoundingClientRect();
                    out.push({tag:e.tagName, cls:(e.className||'').toString().slice(0,70),
                      ce:e.getAttribute('contenteditable'), ph:e.getAttribute('placeholder')||'',
                      rect:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]});
                  });
                  return JSON.stringify(out, null, 1);
                })()
            """))
        elif cmd == "send":
            text = sys.argv[2]
            # 找可编辑元素，聚焦后插入文本
            ok = evaluate(ws, """
                (function(){
                  var el = document.querySelector('textarea,[contenteditable="true"],[role="textbox"]');
                  if (!el) return 'no-input';
                  el.focus();
                  window.__zcEl = el;
                  return 'focused:' + el.tagName;
                })()
            """)
            print("focus:", ok)
            ws.call("Input.insertText", {"text": text})
            time.sleep(0.6)
            print("当前输入框内容:", str(evaluate(ws, "window.__zcEl ? (window.__zcEl.value || window.__zcEl.innerText || '').slice(0,120) : '?'")))
        elif cmd == "press":
            key = sys.argv[2] if len(sys.argv) > 2 else "Enter"
            codes = {"Enter": 13, "Tab": 9, "Escape": 27}
            vk = codes.get(key, 0)
            base = {"windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk,
                    "key": key, "code": key}
            ws.call("Input.dispatchKeyEvent", dict(base, type="rawKeyDown"))
            ws.call("Input.dispatchKeyEvent", dict(base, type="char", text="\r" if key == "Enter" else key))
            ws.call("Input.dispatchKeyEvent", dict(base, type="keyUp"))
            print("pressed", key)
        elif cmd == "clear":
            evaluate(ws, """
                (function(){
                  var el = document.querySelector('textarea,[contenteditable="true"],[role="textbox"]');
                  if(!el) return 'no-input';
                  el.focus();
                  if (el.tagName === 'TEXTAREA' || el.tagName === 'INPUT') { el.value = ''; }
                  else { el.innerHTML = '<p><br></p>'; }
                  el.dispatchEvent(new Event('input', {bubbles:true}));
                  return 'cleared';
                })()
            """)
            print("cleared")
        elif cmd == "read":
            n = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
            txt = evaluate(ws, "document.body.innerText")
            print(txt[-n:])
        else:
            print(__doc__)
    finally:
        ws.sock.close()


if __name__ == "__main__":
    main()
