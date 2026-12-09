#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""从文件读长 prompt 发给 ZCode（清空 → 插入 → 回车）。

用法：
    python _zsend.py prompt.txt          发送
    python _zsend.py --peek             只看输入框现状
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _zcode_ctl as zc


def focus_input(ws):
    return zc.evaluate(ws, """
        (function(){
          var els = document.querySelectorAll('div[contenteditable="true"],textarea,[role="textbox"]');
          var el = null;
          for (var i=0;i<els.length;i++){ if (els[i].offsetParent!==null){ el = els[i]; break; } }
          if (!el) return 'no-input';
          el.focus();
          window.__zcEl = el;
          return 'focused:' + el.tagName;
        })()
    """)


def clear_input(ws):
    return zc.evaluate(ws, """
        (function(){
          var el = window.__zcEl;
          if (!el) return 'no-el';
          if (el.tagName === 'TEXTAREA' || el.tagName === 'INPUT') { el.value = ''; }
          else { el.innerHTML = '<p><br></p>'; }
          el.dispatchEvent(new Event('input', {bubbles:true}));
          return 'cleared';
        })()
    """)


def content_len(ws):
    return zc.evaluate(ws, "(window.__zcEl ? ((window.__zcEl.value!==undefined?window.__zcEl.value:window.__zcEl.innerText)||'').length : -1)")


def press_enter(ws):
    base = {"windowsVirtualKeyCode": 13, "nativeVirtualKeyCode": 13,
            "key": "Enter", "code": "Enter"}
    ws.call("Input.dispatchKeyEvent", dict(base, type="rawKeyDown"))
    ws.call("Input.dispatchKeyEvent", dict(base, type="char", text="\r"))
    ws.call("Input.dispatchKeyEvent", dict(base, type="keyUp"))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    text = None if sys.argv[1] == "--peek" else open(sys.argv[1], encoding="utf-8").read().strip()

    tab = zc.pick_page()
    ws = zc.WS(tab["webSocketDebuggerUrl"])
    try:
        ws.call("Runtime.enable")
        print("focus:", focus_input(ws))
        if text is None:
            print("当前输入框字符数:", content_len(ws))
            print("预览:", str(zc.evaluate(ws, "(window.__zcEl ? (window.__zcEl.innerText||'') : '')"))[:300])
            return
        print("clear:", clear_input(ws))
        time.sleep(0.3)
        ws.call("Input.insertText", {"text": text})
        time.sleep(1.0)
        n = content_len(ws)
        print(f"插入完成: {n} 字符 / 目标 {len(text)}")
        if n < len(text) * 0.9:
            print("!! 字符数明显偏少，可能被截断或含不可插入字符，已中止发送")
            return
        press_enter(ws)
        print("已按回车发送")
    finally:
        ws.sock.close()


if __name__ == "__main__":
    main()
